"""Tests for tooltip_walk_variable_audit (#918).

A button's or an option's tooltip walks its effect writing nothing, so a
variable the body sets and then reads is unset in the walk. The two Grand
Monument cases (`gm_com_drop` in the country refresh, `gm_rebuild_level` as a
switch's trigger) must flag; a guard, a click-only marker, `?=`, or other code
that keeps the name set must clear a read.
"""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout

import tooltip_walk_variable_audit as tva
from tooltip_walk_variable_audit import CHECK, audit, describe, main, render_report

SGUIS = "common/scripted_guis/x_sguis.txt"
EFFECTS = "common/scripted_effects/x_effects.txt"
TRIGGERS = "common/scripted_triggers/x_triggers.txt"
VALUES = "common/script_values/x_values.txt"
ON_ACTIONS = "common/on_actions/x_on_actions.txt"
EVENTS = "events/x_events.txt"
TAG = f"# REVIEWED 2026-11-12 ({CHECK}): "


LINKS = os.path.join("docs", "engine", "event_targets_summary.txt")


def _tree(root: str, files: dict[str, str]) -> str:
    # The scope-link catalog, so `owner` and `capital` read as scope changes.
    os.makedirs(os.path.join(root, os.path.dirname(LINKS)), exist_ok=True)
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), LINKS), os.path.join(root, LINKS))
    for rel, text in files.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8-sig") as fh:
            fh.write(text)
    return root


def _run(files: dict[str, str], **kw):
    with tempfile.TemporaryDirectory() as mod:
        return audit(mod_path=_tree(mod, files), **kw)


def _flags(result):
    return [(f.file, f.line, f.variable) for f in result.flags]


def _sgui(effect: str, name: str = "x_sgui") -> str:
    return f"{name} = {{\n\tscope = country\n\teffect = {{\n{effect}\n\t}}\n}}\n"


def _pulse(effect: str) -> dict[str, str]:
    """An on-action that runs `effect` every month: code outside a tooltip."""
    return {ON_ACTIONS: f"on_monthly_pulse_country = {{\n\teffect = {{ {effect} = yes }}\n}}\n"}


class SetThenReadTests(unittest.TestCase):
    def test_a_limit_read_after_a_set_in_a_button_flags(self):
        r = _run({SGUIS: _sgui(
            "\t\tset_variable = { name = x_tmp value = 5 }\n"
            "\t\tif = { limit = { var:x_tmp > 3 } add_treasury = 1 }\n"
            "\t\tremove_variable = x_tmp")})
        self.assertEqual(_flags(r), [(SGUIS, 5, "var:x_tmp")])
        f = r.flags[0]
        self.assertEqual((f.kind, f.set_at, f.roots), ("limit", f"{SGUIS}:4", ["scripted GUI `x_sgui`"]))
        self.assertEqual(len(r.failing), 1)

    def test_a_read_with_no_earlier_set_is_not_ours(self):
        r = _run({SGUIS: _sgui("\t\tif = { limit = { var:x_tmp > 3 } add_treasury = 1 }\n"
                               "\t\tset_variable = { name = x_tmp value = 5 }")})
        self.assertEqual(r.flags, [])

    def test_value_and_switch_trigger_reads_flag(self):
        r = _run({SGUIS: _sgui(
            "\t\tset_variable = { name = x_a value = 2 }\n"
            "\t\tadd_treasury = var:x_a\n"
            "\t\tswitch = {\n\t\t\ttrigger = var:x_a\n\t\t\t1 = { add_treasury = 1 }\n\t\t}")})
        self.assertEqual([(f.line, f.kind) for f in r.flags], [(5, "value"), (7, "switch trigger")])

    def test_a_question_equals_read_logs_nothing(self):
        r = _run({SGUIS: _sgui("\t\tset_variable = { name = x_a value = 2 }\n"
                               "\t\tif = { limit = { var:x_a ?= 2 } add_treasury = 1 }")})
        self.assertEqual(r.flags, [])

    def test_global_variables_are_read_too(self):
        r = _run({SGUIS: _sgui("\t\tset_global_variable = { name = x_g value = 2 }\n"
                               "\t\tcapital = { add_modifier = { name = m multiplier = global_var:x_g } }")})
        self.assertEqual(_flags(r), [(SGUIS, 5, "global_var:x_g")])


class SharedCallTests(unittest.TestCase):
    """A call is walked once and its walk shared by the calls it holds for: same arguments, scope and saved scopes read."""

    EFFECT = "x_read = {\n\tif = { limit = { scope:x_who.var:x_a > 1 } add_treasury = 1 }\n}\n"

    def flagged(self, first: str, second: str) -> list[int]:
        r = _run({SGUIS: _sgui(f"\t\t{first} = {{ save_scope_as = x_who }}\n"
                               "\t\tx_read = yes\n"
                               f"\t\t{second} = {{ save_scope_as = x_who }}\n"
                               "\t\tcapital = { set_variable = { name = x_a value = 2 } }\n"
                               "\t\tx_read = yes"), EFFECTS: self.EFFECT})
        return _flags(r)

    def test_a_walk_is_not_shared_across_another_saved_scope(self):
        self.assertEqual(self.flagged("owner", "capital"), [(EFFECTS, 2, "var:x_a")])
        self.assertEqual(self.flagged("capital", "owner"), [])

    def test_a_shared_walk_still_checks_what_its_caller_wrote(self):
        self.assertEqual(self.flagged("capital", "capital"), [(EFFECTS, 2, "var:x_a")])

    def test_a_scope_a_helper_saves_reaches_the_next_call_each_time(self):
        """The second x_mark walks nothing (its walk is shared), and must still move x_who off the owner."""
        r = _run({SGUIS: _sgui("\t\tcapital = { x_mark = yes }\n"
                               "\t\towner = { save_scope_as = x_who }\n"
                               "\t\tcapital = { x_mark = yes }\n"
                               "\t\tx_read = yes"),
                  EFFECTS: "x_mark = {\n\tset_variable = { name = x_a value = 2 }\n\tsave_scope_as = x_who\n}\n"
                           + self.EFFECT})
        self.assertEqual(_flags(r), [(EFFECTS, 6, "var:x_a")])


class GuardTests(unittest.TestCase):
    def test_a_has_variable_guard_holds(self):
        r = _run({SGUIS: _sgui("\t\tset_variable = { name = x_a value = 2 }\n"
                               "\t\tif = { limit = { has_variable = x_a var:x_a > 1 } add_treasury = 1 }")})
        self.assertEqual(r.flags, [])

    def test_a_guard_after_the_read_does_not(self):
        r = _run({SGUIS: _sgui("\t\tset_variable = { name = x_a value = 2 }\n"
                               "\t\tif = { limit = { var:x_a > 1 has_variable = x_a } add_treasury = 1 }")})
        self.assertEqual(_flags(r), [(SGUIS, 5, "var:x_a")])

    def test_a_guard_beside_the_read_in_a_not_does_not(self):
        r = _run({SGUIS: _sgui(
            "\t\tset_variable = { name = x_a value = 2 }\n"
            "\t\tif = { limit = { NOT = { has_variable = x_a var:x_a > 1 } } add_treasury = 1 }")})
        self.assertEqual(_flags(r), [(SGUIS, 5, "var:x_a")])

    def test_the_click_only_marker_hides_the_whole_body(self):
        r = _run({SGUIS: _sgui(
            "\t\tset_variable = x_click\n"
            "\t\tif = {\n\t\t\tlimit = { has_variable = x_click }\n\t\t\tremove_variable = x_click\n"
            "\t\t\tset_variable = { name = x_a value = 2 }\n"
            "\t\t\tadd_treasury = var:x_a\n\t\t}")})
        self.assertEqual(r.flags, [])

    def test_a_flag_a_click_sets_and_leaves_does_not_hide_its_block(self):
        """Once an option has set `x_open`, the walk enters what it guards
        every frame: a guard on it is no fence for a scratch name inside."""
        r = _run({
            EVENTS: ("x.1 = {\n\ttype = country_event\n\toption = {\n\t\tname = x.1.a\n"
                     "\t\tset_variable = x_open\n\t}\n}\n"),
            SGUIS: _sgui("\t\tif = {\n\t\t\tlimit = { has_variable = x_open }\n"
                         "\t\t\tset_variable = { name = x_tmp value = 2 }\n"
                         "\t\t\tadd_treasury = var:x_tmp\n\t\t\tremove_variable = x_tmp\n\t\t}"),
        })
        self.assertEqual(_flags(r), [(SGUIS, 7, "var:x_tmp")])

    GUARDED_BODY = ("\t\tif = {\n\t\t\tlimit = { has_variable = x_mode }\n"
                    "\t\t\tset_variable = { name = x_tmp value = 5 }\n"
                    "\t\t\tif = { limit = { var:x_tmp > 3 } add_treasury = 1 }\n"
                    "\t\t\tremove_variable = x_tmp\n\t\t}")

    def test_a_flag_one_option_sets_and_another_removes_persists(self):
        """Option b's removal is not on option a's path: once a is picked the
        flag stays, so a guard on it is no fence."""
        r = _run({
            EVENTS: ("x.1 = {\n\ttype = country_event\n\toption = {\n\t\tname = x.1.a\n"
                     "\t\tset_variable = x_mode\n\t}\n\toption = {\n\t\tname = x.1.b\n"
                     "\t\tremove_variable = x_mode\n\t}\n}\n"),
            SGUIS: _sgui(self.GUARDED_BODY),
        })
        self.assertEqual(_flags(r), [(SGUIS, 7, "var:x_tmp")])

    def test_a_toggle_that_removes_in_its_else_persists(self):
        r = _run({
            EFFECTS: ("x_toggle = {\n\tif = {\n\t\tlimit = { NOT = { has_variable = x_mode } }\n"
                      "\t\tset_variable = x_mode\n\t}\n\telse = {\n\t\tremove_variable = x_mode\n\t}\n}\n"),
            SGUIS: _sgui("\t\tx_toggle = yes", "t_sgui") + _sgui(self.GUARDED_BODY),
        })
        self.assertEqual(_flags(r), [(SGUIS, 13, "var:x_tmp")])

    def test_an_or_that_passes_when_unset_guards_its_later_children(self):
        """`OR = { NOT = { has_variable = x } … var:x … }` reads x only when x
        is set (`nd_taboo_effective_ceiling_value`)."""
        r = _run({SGUIS: _sgui(
            "\t\tset_variable = { name = x_cap value = 5 }\n"
            "\t\tif = { limit = { OR = { NOT = { has_variable = x_cap } var:x_cap > 3 } } add_treasury = 1 }\n"
            "\t\tif = { limit = { OR = { var:x_cap > 3 NOT = { has_variable = x_cap } } } add_treasury = 1 }")})
        # The guard holds for what follows it in the OR, not for what precedes it.
        self.assertEqual(_flags(r), [(SGUIS, 6, "var:x_cap")])

    def test_a_template_no_caller_fills_does_not_unmake_a_marker(self):
        """`x_d$J$` with no caller fits `x_dbg_click` only by accident."""
        r = _run({
            EFFECTS: "x_band = {\n\tset_variable = { name = x_d$J$ value = 1 }\n}\n",
            SGUIS: _sgui("\t\tset_variable = x_dbg_click\n\t\tif = {\n\t\t\tlimit = { has_variable = x_dbg_click }\n"
                         "\t\t\tremove_variable = x_dbg_click\n"
                         "\t\t\tset_variable = { name = x_tmp value = 5 }\n\t\t\tadd_treasury = var:x_tmp\n\t\t}"),
        })
        self.assertEqual(r.flags, [])

    def test_a_guard_on_the_name_read_holds_even_when_it_persists(self):
        r = _run({SGUIS: _sgui("\t\tset_variable = { name = x_level value = 2 }\n"
                               "\t\tif = { limit = { has_variable = x_level var:x_level > 1 } add_treasury = 1 }\n"
                               "\t\tif = { limit = { has_variable = x_level } add_treasury = var:x_level }")})
        self.assertEqual(r.flags, [])

    def test_a_guard_in_a_scripted_trigger_holds_for_the_block(self):
        r = _run({
            SGUIS: _sgui("\t\tset_variable = { name = x_level value = 2 }\n"
                         "\t\tif = { limit = { x_has_level = yes } add_treasury = var:x_level }"),
            TRIGGERS: "x_has_level = {\n\thas_variable = x_level\n}\n",
        })
        self.assertEqual(r.flags, [])

    def test_the_else_of_a_marker_is_walked(self):
        r = _run({SGUIS: _sgui(
            "\t\tset_variable = { name = x_a value = 2 }\n"
            "\t\tif = { limit = { has_variable = x_click } add_treasury = 1 }\n"
            "\t\telse = { add_treasury = var:x_a }")})
        self.assertEqual(_flags(r), [(SGUIS, 6, "var:x_a")])

    def test_an_iterator_limit_guards_its_body(self):
        r = _run({SGUIS: _sgui(
            "\t\tset_variable = { name = x_a value = 2 }\n"
            "\t\tevery_scope_state = {\n\t\t\tlimit = { root = { has_variable = x_a } }\n"
            "\t\t\tadd_modifier = { name = m multiplier = root.var:x_a }\n\t\t}")})
        self.assertEqual(r.flags, [])

    def test_a_set_in_one_branch_is_not_earlier_for_its_sibling(self):
        r = _run({SGUIS: _sgui(
            "\t\tif = { limit = { is_at_war = yes } set_variable = { name = x_a value = 2 } }\n"
            "\t\telse = { add_treasury = var:x_a }\n"
            "\t\tadd_treasury = var:x_a")})
        # The read after the chain may follow the `if` branch's set.
        self.assertEqual([f.line for f in r.flags], [6])

    def test_an_ai_only_branch_is_not_walked(self):
        r = _run({SGUIS: _sgui("\t\tset_variable = { name = x_a value = 2 }\n"
                               "\t\tif = { limit = { is_ai = yes } add_treasury = var:x_a }")})
        self.assertEqual(r.flags, [])

    def test_a_scope_saved_in_a_created_container_does_not_exist(self):
        r = _run({SGUIS: _sgui(
            "\t\tset_global_variable = { name = x_seq value = 1 }\n"
            "\t\tcreate_container = { tags = { t } save_scope_as = x_box }\n"
            "\t\tif = { limit = { exists = scope:x_box } scope:x_box = { set_variable = { name = s value = global_var:x_seq } } }")})
        self.assertEqual(r.flags, [])


class ScopeTests(unittest.TestCase):
    def test_a_read_on_the_scope_written_flags(self):
        r = _run({SGUIS: _sgui("\t\towner = { set_variable = { name = x_a value = 2 } }\n"
                               "\t\tadd_treasury = owner.var:x_a")})
        self.assertEqual(_flags(r), [(SGUIS, 5, "var:x_a")])

    def test_a_read_on_another_scope_does_not(self):
        r = _run({SGUIS: _sgui("\t\towner = { set_variable = { name = x_a value = 2 } }\n"
                               "\t\tadd_treasury = var:x_a")})
        self.assertEqual(r.flags, [])

    def test_prev_and_saved_scopes_resolve(self):
        r = _run({SGUIS: _sgui(
            "\t\tsave_scope_as = x_me\n"
            "\t\tset_variable = { name = x_a value = 2 }\n"
            "\t\tcapital = { set_variable = { name = x_b value = prev.var:x_a } }\n"
            "\t\tcapital = { set_variable = { name = x_c value = scope:x_me.var:x_a } }")})
        self.assertEqual([(f.line, f.variable) for f in r.flags], [(6, "var:x_a"), (7, "var:x_a")])


class CallTests(unittest.TestCase):
    def test_a_read_in_a_called_effect_flags_with_its_chain(self):
        r = _run({
            SGUIS: _sgui("\t\tset_variable = { name = x_a value = 2 }\n\t\tx_use = yes"),
            EFFECTS: "x_use = {\n\tadd_treasury = var:x_a\n}\n",
        })
        self.assertEqual(_flags(r), [(EFFECTS, 2, "var:x_a")])
        self.assertEqual(r.flags[0].chain, ["x_use"])
        self.assertIn("through `x_use`", describe(r.flags[0]))

    def test_one_flag_lists_every_root_that_reaches_it(self):
        r = _run({
            SGUIS: _sgui("\t\tx_both = yes", "a_sgui") + _sgui("\t\tx_both = yes", "b_sgui"),
            EFFECTS: "x_both = {\n\tset_variable = { name = x_a value = 2 }\n\tadd_treasury = var:x_a\n}\n",
        })
        self.assertEqual(len(r.flags), 1)
        self.assertEqual(r.flags[0].roots, ["scripted GUI `a_sgui`", "scripted GUI `b_sgui`"])

    def test_a_scripted_trigger_read_flags(self):
        r = _run({
            SGUIS: _sgui("\t\tset_variable = { name = x_a value = 2 }\n"
                         "\t\tif = { limit = { x_big = yes } add_treasury = 1 }"),
            TRIGGERS: "x_big = {\n\tvar:x_a > 1\n}\n",
        })
        self.assertEqual(_flags(r), [(TRIGGERS, 2, "var:x_a")])

    def test_a_script_value_read_is_reported_where_the_value_is_named(self):
        r = _run({
            SGUIS: _sgui("\t\tset_variable = { name = x_in value = 4 }\n"
                         "\t\tset_variable = { name = x_out value = x_root }"),
            VALUES: "x_root = {\n\tvalue = var:x_in\n\tmultiply = 0.5\n}\n",
        })
        self.assertEqual([(f.file, f.line, f.kind) for f in r.flags], [(SGUIS, 5, "value")])

    def test_a_value_named_as_the_variable_it_reads_ends(self):
        """The AI probe's wrappers (`te_aip_id` reads var:te_aip_id) recursed forever once a walked body called an
        effect that read one (2026-11-28, Task 11a's ledger hook)."""
        r = _run({
            SGUIS: _sgui("\t\tx_count = yes"),
            EFFECTS: "x_count = {\n\tif = {\n\t\tlimit = { x_id > 0 }\n\t\tchange_variable = { name = x_n add = 1 }\n"
                     "\t}\n}\n",
            VALUES: "x_id = { value = 0 if = { limit = { has_variable = x_id } value = var:x_id } }\n",
        })
        self.assertEqual(r.flags, [])

    def test_rebuild_level_as_a_switch_trigger_argument(self):
        """The 2026-10-12 case: gm_state_rededicate set gm_rebuild_level and
        passed it to the 200-case switch as SPEC_LEVEL; the button's tooltip
        logged once per case. The flag sits on the call that passes it."""
        r = _run({
            SGUIS: _sgui("\t\tscope:gm_state = { gm_state_choose_rededicate = yes }", "gm_rededicate_sgui"),
            EFFECTS: (
                "gm_state_choose_rededicate = {\n\tcustom_tooltip = gm_rededicate_tt\n"
                "\thidden_effect = { gm_state_rededicate = yes }\n}\n"
                "gm_state_rededicate = {\n"
                "\tset_variable = { name = gm_rebuild_cost value = gm_state_rededicate_cost }\n"
                "\tset_variable = { name = gm_rebuild_level value = { value = gm_state_primary_levels divide = 2 } }\n"
                "\towner = { add_treasury = { value = prev.var:gm_rebuild_cost multiply = -1 } }\n"
                "\tte_construction_market_build_specified_level = {\n"
                "\t\tSPEC_TYPE = building_grand_monument\n"
                "\t\tSPEC_LEVEL = var:gm_rebuild_level\n\t}\n"
                "\tremove_variable = gm_rebuild_level\n\tremove_variable = gm_rebuild_cost\n}\n"
                "te_construction_market_build_specified_level = {\n\tswitch = {\n\t\ttrigger = $SPEC_LEVEL$\n"
                "\t\t1 = { create_building = { building = $SPEC_TYPE$ level = 1 } }\n"
                "\t\t2 = { create_building = { building = $SPEC_TYPE$ level = 2 } }\n\t}\n}\n"
            ),
            # The AI's monthly pass rededicates too, and removes both: still flagged.
            **_pulse("gm_state_rededicate"),
        })
        self.assertEqual([(f.file, f.line, f.variable, f.kind, f.via_argument) for f in r.flags], [
            (EFFECTS, 8, "var:gm_rebuild_cost", "value", False),
            (EFFECTS, 11, "var:gm_rebuild_level", "switch trigger", True),
        ])
        self.assertEqual(r.flags[1].chain, ["gm_state_choose_rededicate", "gm_state_rededicate",
                                            "te_construction_market_build_specified_level"])

    def test_rebuild_level_behind_the_click_marker_is_clean(self):
        r = _run({
            SGUIS: _sgui("\t\tgm_state_rededicate = yes", "gm_rededicate_sgui"),
            EFFECTS: (
                "gm_state_rededicate = {\n\tset_variable = gm_rededicate_click\n\tif = {\n"
                "\t\tlimit = { has_variable = gm_rededicate_click }\n\t\tremove_variable = gm_rededicate_click\n"
                "\t\tset_variable = { name = gm_rebuild_level value = 2 }\n"
                "\t\tx_build = { LEVEL = var:gm_rebuild_level }\n\t}\n}\n"
                "x_build = {\n\tswitch = {\n\t\ttrigger = $LEVEL$\n\t\t1 = { add_treasury = 1 }\n\t}\n}\n"
            ),
        })
        self.assertEqual(r.flags, [])


class HelperWriteTests(unittest.TestCase):
    """#2394, built up one feature at a time: `te_pa_row_sync` wrote
    `te_pa_r_held_levels` through `te_pa_copy_from` (`$TO$` set in both
    branches of an if/else), under `var:te_pa_row ?= { }`, reached from a
    scripted GUI through several effects, and read it in a `limit`. Each shape
    flags; what cleared the real case was the last step, other code (the
    firm's own turn) keeping the name set."""

    READ = "\t\tif = { limit = { var:x_r > 0 } add_treasury = 1 }"
    # te_pa_copy_from's shape: the name from `$TO$`, set in both branches.
    COPY = ("x_copy = {\n\tif = {\n\t\tlimit = { scope:$FIRM$ = { has_variable = $FROM$ } }\n"
            "\t\tset_variable = { name = $TO$ value = scope:$FIRM$.var:$FROM$ }\n\t}\n"
            "\telse = {\n\t\tset_variable = { name = $TO$ value = 0 }\n\t}\n}\n")
    # te_pa_row_sync → te_pa_case_begin → te_pa_sa_suit, the read at line 14.
    SYNC = ("x_sync = {\n\tsave_scope_as = x_firm\n\tvar:x_row ?= {\n"
            "\t\tx_copy = { FIRM = x_firm FROM = x_f TO = x_r }\n"
            "\t\tif = { limit = { var:x_r > scope:x_firm.var:x_m } set_variable = { name = x_r value = 1 } }\n"
            "\t}\n}\n"
            "x_begin = {\n\tset_variable = x_case\n\tx_sync = yes\n}\n"
            "x_suit = {\n\tscope:x_act ?= { x_begin = yes }\n}\n")
    # te_pa_sa_suit_sgui's effect.
    SUIT = ("\t\tscope:x_row = { var:x_firm_of ?= { save_scope_as = x_act } }\n"
            "\t\tcustom_tooltip = {\n\t\t\ttext = x_tt\n\t\t\tx_suit = yes\n\t\t}")

    def test_1_a_direct_write_flags(self):
        r = _run({SGUIS: _sgui("\t\tset_variable = { name = x_r value = 1 }\n" + self.READ)})
        self.assertEqual(_flags(r), [(SGUIS, 5, "var:x_r")])

    def test_2_a_write_through_a_parameterised_helper_flags(self):
        r = _run({SGUIS: _sgui("\t\tx_set = { TO = x_r }\n" + self.READ),
                  EFFECTS: "x_set = {\n\tset_variable = { name = $TO$ value = 1 }\n}\n"})
        self.assertEqual(_flags(r), [(SGUIS, 5, "var:x_r")])
        self.assertEqual(r.flags[0].set_at, f"{EFFECTS}:2")

    def test_3_a_helper_that_writes_in_both_branches_flags(self):
        r = _run({SGUIS: _sgui("\t\tsave_scope_as = x_firm\n"
                               "\t\tx_copy = { FIRM = x_firm FROM = x_f TO = x_r }\n" + self.READ),
                  EFFECTS: self.COPY})
        self.assertEqual(_flags(r), [(SGUIS, 6, "var:x_r")])
        self.assertEqual(r.flags[0].set_at, f"{EFFECTS}:7")  # the else's write, the last merged

    def test_4_a_read_under_a_question_equals_var_scope_flags(self):
        r = _run({SGUIS: _sgui("\t\tsave_scope_as = x_firm\n\t\tvar:x_row ?= {\n"
                               "\t\t\tx_copy = { FIRM = x_firm FROM = x_f TO = x_r }\n"
                               "\t" + self.READ + "\n\t\t}"),
                  EFFECTS: self.COPY})
        self.assertEqual(_flags(r), [(SGUIS, 7, "var:x_r")])

    def test_5_the_chain_from_a_scripted_gui_through_three_effects_flags(self):
        r = _run({SGUIS: _sgui(self.SUIT), EFFECTS: self.COPY + self.SYNC})
        self.assertEqual(_flags(r), [(EFFECTS, 14, "var:x_r")])
        self.assertEqual(r.flags[0].chain, ["x_suit", "x_begin", "x_sync"])
        self.assertEqual(r.kept, [])  # only `--root` lists kept reads

    def test_6_a_turn_that_runs_the_same_sync_keeps_the_name(self):
        """The cause of #2394. The firm's turn runs the sync too and leaves
        the name set, so the walk is taken to find the turn's value: not a CI
        flag. It logged in play only because the save predated the name."""
        files = {SGUIS: _sgui(self.SUIT), EFFECTS: self.COPY + self.SYNC, **_pulse("x_sync")}
        self.assertEqual(_run(files).flags, [])
        r = _run(files, only_root="x_sgui")
        self.assertEqual((r.flags, [(f.file, f.line, f.variable) for f in r.kept]), ([], [(EFFECTS, 14, "var:x_r")]))
        self.assertEqual(r.kept[0].kept_by, f"{EFFECTS}:13")  # the helper's call in the sync
        self.assertEqual(r.failing, [])

    def test_the_guarded_form_is_clean_kept_or_not(self):
        sync = self.SYNC.replace("limit = { var:x_r >", "limit = { has_variable = x_r var:x_r >")
        for extra in ({}, _pulse("x_sync")):
            r = _run({SGUIS: _sgui(self.SUIT), EFFECTS: self.COPY + sync, **extra}, only_root="x_sgui")
            self.assertEqual((r.flags, r.kept), ([], []))

    def test_root_prints_the_kept_read_with_its_keeper(self):
        with tempfile.TemporaryDirectory() as mod:
            _tree(mod, {SGUIS: _sgui(self.SUIT), EFFECTS: self.COPY + self.SYNC, **_pulse("x_sync")})
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main(["--root", "x_sgui", "--strict"], mod_path=mod), 0)
            text = out.getvalue()
        self.assertIn("no flagged read in the walk of x_sgui", text)
        self.assertIn(f"{EFFECTS}:14 [kept by {EFFECTS}:13]", text)


class SiblingShapeTests(unittest.TestCase):
    """The inverse of #2394: other ways to write before a read, and other
    places a read hides. Each is flagged, or left alone for the reason given."""

    READ = HelperWriteTests.READ

    def test_a_change_variable_write_flags(self):
        r = _run({SGUIS: _sgui("\t\tchange_variable = { name = x_r add = 1 }\n" + self.READ)})
        self.assertEqual(_flags(r), [(SGUIS, 5, "var:x_r")])

    def test_a_write_in_a_while_flags(self):
        r = _run({SGUIS: _sgui("\t\twhile = { count = 3 set_variable = { name = x_r value = 1 } }\n" + self.READ)})
        self.assertEqual(_flags(r), [(SGUIS, 5, "var:x_r")])

    def test_a_write_in_one_random_list_branch_flags(self):
        r = _run({SGUIS: _sgui("\t\trandom_list = { 1 = { set_variable = { name = x_r value = 1 } } 1 = { } }\n"
                               + self.READ)})
        self.assertEqual(_flags(r), [(SGUIS, 5, "var:x_r")])

    def test_a_write_in_an_else_if_chain_flags(self):
        r = _run({SGUIS: _sgui("\t\tif = { limit = { is_at_war = yes } add_treasury = 1 }\n"
                               "\t\telse_if = { limit = { is_at_war = no } set_variable = { name = x_r value = 2 } }\n"
                               "\t\telse = { set_variable = { name = x_r value = 3 } }\n" + self.READ)})
        self.assertEqual(_flags(r), [(SGUIS, 7, "var:x_r")])

    def test_a_write_two_parameter_levels_down_flags(self):
        r = _run({SGUIS: _sgui("\t\tx_outer = { T = x_r }\n" + self.READ),
                  EFFECTS: "x_outer = {\n\tx_inner = { TO = $T$ }\n}\n"
                           "x_inner = {\n\tset_variable = { name = $TO$ value = 1 }\n}\n"})
        self.assertEqual(_flags(r), [(SGUIS, 5, "var:x_r")])

    def test_a_write_in_an_iterator_is_on_other_objects(self):
        """Deliberately not flagged: the states hold the name, the country
        reads its own."""
        r = _run({SGUIS: _sgui("\t\tevery_scope_state = { set_variable = { name = x_r value = 1 } }\n" + self.READ)})
        self.assertEqual(r.flags, [])

    def test_an_exists_guard_holds(self):
        """Deliberately not flagged: `exists = var:x` is read as a guard
        (whether it logs itself is unverified: the docstring's blind spots)."""
        r = _run({SGUIS: _sgui("\t\tset_variable = { name = x_r value = 1 }\n"
                               "\t\tif = { limit = { exists = var:x_r var:x_r > 0 } add_treasury = 1 }")})
        self.assertEqual(r.flags, [])

    def test_a_script_value_compared_in_a_limit_is_walked(self):
        """The walk tests the limit, so it evaluates the value on the left of
        the comparison; reported where the value is named."""
        r = _run({SGUIS: _sgui("\t\tset_variable = { name = x_r value = 1 }\n"
                               "\t\tif = { limit = { x_val > 0 } add_treasury = 1 }"),
                  VALUES: "x_val = {\n\tvalue = var:x_r\n}\n"})
        self.assertEqual([(f.file, f.line, f.variable, f.kind) for f in r.flags], [(SGUIS, 5, "var:x_r", "value")])

    def test_a_script_value_compared_in_a_scripted_trigger_is_walked(self):
        r = _run({SGUIS: _sgui("\t\tset_variable = { name = x_r value = 1 }\n"
                               "\t\tif = { limit = { x_tr = yes } add_treasury = 1 }"),
                  TRIGGERS: "x_tr = {\n\tx_val > 0\n}\n",
                  VALUES: "x_val = {\n\tvalue = var:x_r\n}\n"})
        self.assertEqual(_flags(r), [(TRIGGERS, 2, "var:x_r")])

    def test_a_random_list_weight_is_read_on_the_same_scope(self):
        """`modifier = { add = … }` is a branch's weight, not the `modifier`
        link (which yields a value): the walk prints each branch's chance."""
        r = _run({SGUIS: _sgui("\t\tset_variable = { name = x_r value = 1 }\n"
                               "\t\trandom_list = {\n\t\t\t1 = { modifier = { add = var:x_r } add_treasury = 1 }\n"
                               "\t\t\t1 = { }\n\t\t}")})
        self.assertEqual(_flags(r), [(SGUIS, 6, "var:x_r")])


class OtherCodeTests(unittest.TestCase):
    """`gm_com_drop`: the refresh wrote and removed it in one pass, which the
    pulse runs too, so the pulse never keeps it set; `gm_grandeur`: the
    refresh writes it and leaves it, so the walk finds it."""

    REFRESH = (
        "gm_country_refresh = {\n"
        "\tset_variable = { name = gm_com_drop value = gm_com_fit_grandeur }\n"
        "\tif = { limit = { var:gm_com_drop > 0 } add_treasury = 1 }\n"
        "\tremove_variable = gm_com_drop\n"
        "\tset_variable = { name = gm_grandeur value = 3 }\n"
        "\tif = { limit = { var:gm_grandeur > 0 } add_treasury = 1 }\n"
        "}\n"
    )

    def test_com_drop_where_it_was_behind_the_open_commission(self):
        """Where gm_com_drop really sat: gm_com_check_progress, inside
        `has_variable = gm_com_open`, a flag only an event option sets
        (gm_com_accept). Open, the walk goes in, and the drop logs."""
        r = _run({
            SGUIS: _sgui("\t\thidden_effect = { gm_country_refresh = yes }", "gm_policy_culture_sgui"),
            EFFECTS: (
                "gm_country_refresh = {\n\tgm_com_check_progress = yes\n}\n"
                "gm_com_check_progress = {\n\tif = {\n\t\tlimit = { has_variable = gm_com_open }\n"
                "\t\tset_variable = { name = gm_com_drop value = gm_com_fit_grandeur }\n"
                "\t\tif = { limit = { var:gm_com_drop > 0 } add_treasury = 1 }\n"
                "\t\tremove_variable = gm_com_drop\n\t}\n}\n"
                "gm_com_accept = {\n\tset_variable = gm_com_open\n}\n"
            ),
            EVENTS: ("monument_events.21 = {\n\ttype = country_event\n\toption = {\n"
                     "\t\tname = monument_events.21.a\n\t\tgm_com_accept = yes\n\t}\n}\n"),
            **_pulse("gm_country_refresh"),
        })
        self.assertEqual(_flags(r), [(EFFECTS, 8, "var:gm_com_drop")])
        self.assertEqual(r.flags[0].chain, ["gm_country_refresh", "gm_com_check_progress"])

    def test_com_drop_flags_and_grandeur_does_not(self):
        r = _run({
            SGUIS: _sgui("\t\thidden_effect = { gm_country_refresh = yes }", "gm_policy_culture_sgui"),
            EFFECTS: self.REFRESH,
            **_pulse("gm_country_refresh"),
        })
        self.assertEqual(_flags(r), [(EFFECTS, 3, "var:gm_com_drop")])

    def test_without_the_pulse_grandeur_is_this_buttons_alone(self):
        r = _run({SGUIS: _sgui("\t\tgm_country_refresh = yes"), EFFECTS: self.REFRESH})
        self.assertEqual(_flags(r), [(EFFECTS, 3, "var:gm_com_drop"), (EFFECTS, 6, "var:gm_grandeur")])

    def test_a_write_another_button_makes_keeps_nothing(self):
        r = _run({SGUIS: _sgui("\t\tset_variable = { name = x_a value = 1 }", "a_sgui")
                  + _sgui("\t\tset_variable = { name = x_a value = 2 }\n\t\tadd_treasury = var:x_a", "b_sgui")})
        self.assertEqual(_flags(r), [(SGUIS, 11, "var:x_a")])

    def test_an_event_immediate_keeps_a_name_for_its_options(self):
        r = _run({EVENTS: (
            "x.1 = {\n\ttype = country_event\n"
            "\timmediate = { set_variable = { name = x_roll value = 2 } }\n"
            "\toption = {\n\t\tname = x.1.a\n\t\tset_variable = { name = x_roll value = 3 }\n"
            "\t\tadd_treasury = var:x_roll\n\t}\n"
            "\tafter = { remove_variable = x_roll }\n}\n")})
        self.assertEqual(r.flags, [])

    def test_a_helper_write_resolved_at_a_pulse_caller_keeps_it(self):
        r = _run({
            SGUIS: _sgui("\t\tx_set = { VAR = x_a }\n\t\tadd_treasury = var:x_a"),
            EFFECTS: "x_set = {\n\tset_variable = { name = $VAR$ value = 1 }\n}\n"
                     "x_monthly = {\n\tx_set = { VAR = x_a }\n}\n",
            **_pulse("x_monthly"),
        })
        self.assertEqual(r.flags, [])


class CallerRemovesTests(unittest.TestCase):
    """te_pa_org_row_top_terms (2026-12-13): the effect sets two running
    maxima, calls te_pa_org_row_top_one once a term, and removes them. The
    callee writes the same names, and its write counted as keeping them set,
    so the read in the callee went unflagged and logged 5,766 lines from the
    organization page's buttons. A callee's write is a scratch write when
    every caller removes the name after its call."""

    TERMS = ("x_terms = {\n\tset_variable = { name = x_top value = 0 }\n"
             "\tx_one = { V = x_a }\n\tx_one = { V = x_b }\n\tremove_variable = x_top\n}\n"
             "x_one = {\n\tif = {\n\t\tlimit = { var:$V$ > var:x_top }\n"
             "\t\tset_variable = { name = x_top value = var:$V$ }\n\t}\n}\n")

    def test_a_callee_write_every_caller_removes_is_scratch(self):
        r = _run({SGUIS: _sgui("\t\tx_terms = yes"), EFFECTS: self.TERMS, **_pulse("x_terms")})
        self.assertEqual(_flags(r), [(EFFECTS, 9, "var:x_top")])
        self.assertEqual(r.flags[0].set_at, f"{EFFECTS}:2")

    def test_a_caller_that_leaves_it_set_keeps_it(self):
        keep = "x_keep = {\n\tx_one = { V = x_a }\n}\n"
        r = _run({SGUIS: _sgui("\t\tx_terms = yes"), EFFECTS: self.TERMS + keep,
                  ON_ACTIONS: "on_monthly_pulse_country = {\n\teffect = { x_terms = yes x_keep = yes }\n}\n"})
        self.assertEqual(r.flags, [])

    def test_the_guarded_form_is_clean(self):
        terms = self.TERMS.replace("\tx_one = { V = x_a }\n\tx_one = { V = x_b }\n",
                                   "\tif = {\n\t\tlimit = { has_variable = x_top }\n"
                                   "\t\tx_one = { V = x_a }\n\t\tx_one = { V = x_b }\n\t}\n")
        r = _run({SGUIS: _sgui("\t\tx_terms = yes"), EFFECTS: terms, **_pulse("x_terms")})
        self.assertEqual(r.flags, [])


class RootTests(unittest.TestCase):
    def test_an_option_is_a_root_and_its_trigger_is_not(self):
        r = _run({EVENTS: (
            "x.1 = {\n\ttype = country_event\n\toption = {\n\t\tname = x.1.a\n"
            "\t\tset_variable = { name = x_a value = 2 }\n"
            "\t\tai_chance = { base = 1 modifier = { add = var:x_a } }\n"
            "\t\tadd_treasury = var:x_a\n\t\tremove_variable = x_a\n\t}\n}\n")})
        self.assertEqual(_flags(r), [(EVENTS, 7, "var:x_a")])
        self.assertEqual(r.flags[0].roots, ["`x.1 option 1`"])

    def test_an_options_walk_goes_on_into_the_events_after(self):
        r = _run({EVENTS: (
            "x.1 = {\n\ttype = country_event\n\toption = {\n\t\tname = x.1.a\n"
            "\t\tset_variable = { name = x_a value = 2 }\n\t}\n"
            "\tafter = {\n\t\tadd_treasury = var:x_a\n\t\tremove_variable = x_a\n\t}\n}\n")})
        self.assertEqual(_flags(r), [(EVENTS, 8, "var:x_a")])

    def test_decisions_and_journal_buttons_are_roots(self):
        body = "\t\tset_variable = { name = x_a value = 2 }\n\t\tadd_treasury = var:x_a"
        r = _run({
            "common/decisions/x.txt": f"x_decision = {{\n\twhen_taken = {{\n{body}\n\t}}\n}}\n",
            "common/scripted_buttons/x.txt": f"x_button = {{\n\teffect = {{\n{body}\n\t}}\n}}\n",
        })
        self.assertEqual(sorted(f.roots[0] for f in r.flags), ["button `x_button`", "decision `x_decision`"])

    def test_an_events_immediate_is_not_a_root(self):
        r = _run({EVENTS: (
            "x.1 = {\n\ttype = country_event\n\timmediate = {\n"
            "\t\tset_variable = { name = x_a value = 2 }\n\t\tadd_treasury = var:x_a\n\t}\n}\n")})
        self.assertEqual(r.flags, [])

    def test_only_root_walks_one(self):
        files = {SGUIS: _sgui("\t\tset_variable = { name = x_a value = 2 }\n\t\tadd_treasury = var:x_a", "a_sgui")
                 + _sgui("\t\tadd_treasury = 1", "b_sgui")}
        self.assertEqual(_run(files, only_root="b_sgui").flags, [])
        self.assertEqual(len(_run(files, only_root="a_sgui").flags), 1)


class TagTests(unittest.TestCase):
    BODY = "\t\tset_variable = { name = x_a value = 2 }\n\t\tadd_treasury = var:x_a"

    def test_a_tag_on_the_read_line_suppresses(self):
        r = _run({SGUIS: _sgui(self.BODY + " " + TAG + "never shown")})
        self.assertEqual(len(r.flags), 1)
        self.assertEqual(r.flags[0].exemption["rationale"], "never shown")
        self.assertEqual(r.failing, [])
        self.assertIn("never shown", render_report(r))

    def test_a_tag_with_no_flag_is_stale(self):
        r = _run({SGUIS: _sgui("\t\tadd_treasury = 1 " + TAG + "old")})
        self.assertEqual([(t.file, t.line) for t in r.stale], [(SGUIS, 4)])
        self.assertEqual(len(r.failing), 1)
        self.assertIn("## Stale tags", render_report(r))

    def test_event_context_audit_leaves_our_tag_alone(self):
        import event_context_audit
        self.assertIn(CHECK, event_context_audit.FOREIGN_CHECKS)

    def test_another_checks_tag_is_not_ours(self):
        r = _run({SGUIS: _sgui(self.BODY + " # REVIEWED 2026-11-12 (variable_guard): x")})
        self.assertEqual((len(r.flags), len(r.failing), r.stale), (1, 1, []))


class CacheTests(unittest.TestCase):
    def test_a_second_run_reads_a_changed_file_again(self):
        with tempfile.TemporaryDirectory() as mod:
            _tree(mod, {SGUIS: _sgui("\t\tadd_treasury = 1")})
            self.assertEqual(audit(mod_path=mod).flags, [])
            path = os.path.join(mod, SGUIS)
            self.assertIn(path, tva._PARSE_CACHE)
            _tree(mod, {SGUIS: _sgui(TagTests.BODY)})
            st = os.stat(path)
            os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000_000))
            self.assertEqual(len(audit(mod_path=mod).flags), 1)


def _git(repo: str, *argv: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
         "-c", "init.defaultBranch=main", *argv],
        cwd=repo, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class NewKeptNameTests(unittest.TestCase):
    """`--base` (#2404): a name other code keeps set is left out of the audit,
    but a save from before the name has none until the keeper runs (#2394:
    `te_pa_r_held_levels`, 44 lines after loading). So a kept name the branch
    adds is flagged where a walked body writes and then reads it."""

    BUTTON = _sgui("\t\tx_sync = yes")
    SYNC = ("x_sync = {\n\tset_variable = { name = x_held value = 2 }\n"
            "\tif = { limit = { var:x_held > 0 } add_treasury = 1 }\n}\n")
    GUARDED = ("x_sync = {\n\tset_variable = { name = x_held value = 2 }\n"
               "\tif = { limit = { has_variable = x_held var:x_held > 0 } add_treasury = 1 }\n}\n")
    OLD = "x_sync = {\n\tadd_treasury = 1\n}\n"

    def run_new(self, base: dict[str, str], head: dict[str, str], delete=(), commit=False, ref="HEAD"):
        """`audit_new` on a repository whose base commit holds `base`, with
        `head` written over it (and `delete` removed): left in the working
        tree, or with `commit` committed on top (then compare with HEAD~1)."""
        with tempfile.TemporaryDirectory() as mod:
            _tree(mod, base)
            _git(mod, "init", "-q")
            _git(mod, "add", "-A")
            _git(mod, "commit", "-q", "-m", "base")
            _tree(mod, head)
            for rel in delete:
                os.remove(os.path.join(mod, rel))
            if commit:
                _git(mod, "add", "-A")
                _git(mod, "commit", "-q", "-m", "branch")
            return tva.audit_new(mod_path=mod, base=ref), audit(mod_path=mod)

    def test_a_new_kept_name_written_then_read_flags(self):
        base = {SGUIS: self.BUTTON, EFFECTS: self.OLD, **_pulse("x_sync")}
        new, plain = self.run_new(base, {EFFECTS: self.SYNC})
        self.assertEqual(plain.flags, [], "the pulse keeps x_held, so the audit leaves it out")
        self.assertEqual(new.new_names, ["var:x_held"])
        self.assertEqual(_flags(new), [(EFFECTS, 3, "var:x_held")])
        flag = new.flags[0]
        self.assertEqual((flag.kept_by, flag.set_at, flag.chain), (f"{EFFECTS}:2", f"{EFFECTS}:2", ["x_sync"]))
        self.assertTrue(new.failed)

    def test_a_committed_branch_is_compared_with_its_merge_base(self):
        base = {SGUIS: self.BUTTON, EFFECTS: self.OLD, **_pulse("x_sync")}
        new, _ = self.run_new(base, {EFFECTS: self.SYNC}, commit=True, ref="HEAD~1")
        self.assertEqual(_flags(new), [(EFFECTS, 3, "var:x_held")])

    def test_a_guard_or_a_null_safe_compare_clears_it(self):
        base = {SGUIS: self.BUTTON, EFFECTS: self.OLD, **_pulse("x_sync")}
        new, _ = self.run_new(base, {EFFECTS: self.GUARDED})
        self.assertEqual((new.new_names, new.flags), (["var:x_held"], []))
        new, _ = self.run_new(base, {EFFECTS: self.SYNC.replace("var:x_held > 0", "var:x_held ?= 2")})
        self.assertEqual(new.flags, [])

    def test_a_name_the_base_already_keeps_is_not_new(self):
        """A new read of an old kept name: every save has it by now."""
        old = "x_sync = {\n\tset_variable = { name = x_held value = 2 }\n}\n"
        new, _ = self.run_new({SGUIS: self.BUTTON, EFFECTS: old, **_pulse("x_sync")}, {EFFECTS: self.SYNC})
        self.assertEqual((new.new_names, new.flags), ([], []))

    def test_a_name_the_base_wrote_but_did_not_keep_is_new(self):
        """Only the button wrote it at the base (the audit's own flag there);
        the branch adds the pulse, which hides the read from the audit while
        no save has the name on a country whose button was never clicked."""
        base = {SGUIS: self.BUTTON, EFFECTS: self.SYNC}
        new, plain = self.run_new(base, _pulse("x_sync"))
        self.assertEqual(plain.flags, [])
        self.assertEqual(_flags(new), [(EFFECTS, 3, "var:x_held")])

    def test_a_keeper_that_only_moved_file_is_not_new(self):
        moved = "common/scripted_effects/y_effects.txt"
        old = self.SYNC
        new, _ = self.run_new({SGUIS: self.BUTTON, EFFECTS: old, **_pulse("x_sync")}, {moved: old},
                              delete=(EFFECTS,))
        self.assertEqual((new.new_names, new.flags), ([], []))

    def test_a_name_nothing_keeps_stays_the_audits_own_flag(self):
        new, plain = self.run_new({SGUIS: _sgui("\t\tadd_treasury = 1")}, {SGUIS: _sgui(TagTests.BODY)})
        self.assertEqual(len(plain.flags), 1)
        self.assertEqual((new.new_names, new.flags), ([], []))

    def test_no_script_change_checks_nothing(self):
        new, _ = self.run_new({SGUIS: self.BUTTON, EFFECTS: self.SYNC, **_pulse("x_sync")},
                              {"docs/notes.md": "x\n", "common/readme.md": "x\n"})
        self.assertEqual((new.new_names, new.flags, new.roots), ([], [], 0))
        self.assertRegex(new.base, r"^[0-9a-f]{40}$")
        self.assertIn("nothing to check", tva.render_new(new))

    def test_its_own_tag_suppresses_and_is_never_stale(self):
        base = {SGUIS: self.BUTTON, EFFECTS: self.OLD, **_pulse("x_sync")}
        tagged = self.SYNC.replace("add_treasury = 1 }\n",
                                   f"add_treasury = 1 }} # REVIEWED 2026-12-18 ({tva.NEW_CHECK}): shown after the sync\n")
        new, plain = self.run_new(base, {EFFECTS: tagged})
        self.assertEqual(new.flags[0].exemption["rationale"], "shown after the sync")
        self.assertFalse(new.failed)
        self.assertEqual((plain.flags, plain.stale), ([], []), "the audit does not read the other check's tag")
        # The audit's own tag does not suppress the new-name check.
        new, _ = self.run_new(base, {EFFECTS: self.SYNC.replace("add_treasury = 1 }\n",
                                                                "add_treasury = 1 } " + TAG + "x\n")})
        self.assertTrue(new.failed)

    def test_event_context_audit_leaves_the_tag_alone(self):
        import event_context_audit
        self.assertIn(tva.NEW_CHECK, event_context_audit.FOREIGN_CHECKS)

    def test_no_merge_base_is_an_error_not_a_pass(self):
        with tempfile.TemporaryDirectory() as mod:
            _tree(mod, {SGUIS: self.BUTTON})
            _git(mod, "init", "-q")
            _git(mod, "add", "-A")
            _git(mod, "commit", "-q", "-m", "base")
            with self.assertRaises(tva.NoBase):
                tva.audit_new(mod_path=mod, base="origin/none")
            with self.assertRaises(SystemExit) as caught:
                main(["--base", "origin/none", "--strict"], mod_path=mod)
            self.assertIn("no merge base", str(caught.exception))
            with self.assertRaises(SystemExit):
                main(["--base", "HEAD", "--root", "x_sgui"], mod_path=mod)

    def test_the_command_line_fails_strict_and_says_how_to_fix_it(self):
        with tempfile.TemporaryDirectory() as mod:
            _tree(mod, {SGUIS: self.BUTTON, EFFECTS: self.OLD, **_pulse("x_sync")})
            _git(mod, "init", "-q")
            _git(mod, "add", "-A")
            _git(mod, "commit", "-q", "-m", "base")
            _tree(mod, {EFFECTS: self.SYNC})
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main(["--base", "HEAD", "--strict"], mod_path=mod), 1)
                self.assertEqual(main(["--base", "HEAD"], mod_path=mod), 0)
            text = out.getvalue()
            self.assertIn(f"{EFFECTS}:3 [UNREVIEWED] [kept by {EFFECTS}:2] `var:x_held`", text)
            self.assertIn("has_variable", text)
            self.assertIn(f"({tva.NEW_CHECK})", text)

    def test_the_base_files_keep_the_walk_order_and_share_unchanged_paths(self):
        nested = "common/scripted_effects/sub/a_effects.txt"
        with tempfile.TemporaryDirectory() as mod, tempfile.TemporaryDirectory() as tmp:
            _tree(mod, {SGUIS: self.BUTTON, EFFECTS: self.OLD, nested: "a = { }\n", EVENTS: "\n"})
            _git(mod, "init", "-q")
            _git(mod, "add", "-A")
            _git(mod, "commit", "-q", "-m", "base")
            _tree(mod, {EFFECTS: self.SYNC, VALUES: "v = 1\n"})
            os.remove(os.path.join(mod, nested))
            _sha, files = tva.base_files(mod, "HEAD", tmp)
            now = list(tva._files(mod))
            self.assertEqual([rel for _p, rel in files], [EFFECTS, nested, SGUIS, EVENTS])
            self.assertEqual([rel for _p, rel in now], [VALUES, EFFECTS, SGUIS, EVENTS])
            paths = dict((rel, p) for p, rel in files)
            self.assertEqual(paths[SGUIS], os.path.join(mod, SGUIS))
            self.assertTrue(paths[EFFECTS].startswith(tmp) and paths[nested].startswith(tmp))
            with open(paths[EFFECTS], encoding="utf-8-sig") as fh:
                self.assertEqual(fh.read(), self.OLD)


class KeeperLookupTests(unittest.TestCase):
    """The lookups behind "removed later in the same body" answer as the
    plain scans they replaced (2026-12-18: those scans were two thirds of a
    run)."""

    def test_exclusive_branches_match_a_scan_of_every_group(self):
        effects = (
            "x_a = {\n"
            "\tif = {\n\t\tlimit = { always = yes }\n\t\tset_variable = x_m\n"
            "\t\tif = { limit = { always = yes } add_treasury = 1 }\n"
            "\t\telse = { remove_variable = x_m }\n\t}\n"
            "\telse_if = {\n\t\tlimit = { always = no }\n\t\tremove_variable = x_m\n\t}\n"
            "\telse = { remove_variable = x_m }\n"
            "\tremove_variable = x_m\n}\n")
        with tempfile.TemporaryDirectory() as mod:
            keepers = tva.Keepers(tva.Mod(_tree(mod, {EFFECTS: effects})))

        def scan(a: int, b: int) -> bool:
            for group in keepers._branches.get(EFFECTS, ()):
                ia = next((i for i, (lo, hi) in enumerate(group) if lo <= a <= hi), None)
                if ia is None:
                    continue
                ib = next((i for i, (lo, hi) in enumerate(group) if lo <= b <= hi), None)
                if ib is not None and ib != ia:
                    return True
            return False

        lines = range(1, effects.count("\n") + 2)
        self.assertTrue(any(scan(a, b) for a in lines for b in lines))
        for a in lines:
            for b in lines:
                self.assertEqual(keepers._exclusive(EFFECTS, a, b), scan(a, b), (a, b))

    def test_a_removal_through_a_later_call_still_counts(self):
        """x_stage writes x_tmp; the pulse's effect calls x_clear after it,
        which removes it: scratch, so the button's read flags."""
        r = _run({
            SGUIS: _sgui("\t\tx_turn = yes"),
            EFFECTS: ("x_turn = {\n\tset_variable = { name = x_tmp value = 1 }\n"
                      "\tadd_treasury = var:x_tmp\n\tx_clear = yes\n}\n"
                      "x_clear = {\n\tx_clear_inner = yes\n}\n"
                      "x_clear_inner = {\n\tremove_variable = x_tmp\n}\n"),
            **_pulse("x_turn"),
        })
        self.assertEqual(_flags(r), [(EFFECTS, 3, "var:x_tmp")])


class CommandLineTests(unittest.TestCase):
    def test_strict_exits_one_on_an_unreviewed_flag_and_root_lists_it(self):
        with tempfile.TemporaryDirectory() as mod:
            _tree(mod, {SGUIS: _sgui(TagTests.BODY)})
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main(["--strict"], mod_path=mod), 1)
                self.assertEqual(main([], mod_path=mod), 0)
                main(["--root", "x_sgui"], mod_path=mod)
            self.assertIn(f"{SGUIS}:5 [UNREVIEWED]", out.getvalue())


if __name__ == "__main__":
    unittest.main()
