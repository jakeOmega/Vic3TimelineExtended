"""Private Actors, the second pass's state card (plan docs/superpowers/plans/2026-11-28-private-actors-second-pass.md,
Task W3; spec docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.6, "The state card", and § 7
fact 4). The owner: "(Non-secret) holdings need to be viewable from the state view and its impacts need to be clearer."

What is pinned here:

- te_pa_cards_refresh (country scope) runs at the quarter and after the three clicks that change a card at once
  (Expel, Inquire, Break the Town), those behind a click-only marker; it clears the lines this country made or that
  stand in its states, then makes a line a holding: the works and the headquarters (one line where they are one
  state), the foundation, the company town (mild or harsh), the laboratory, the trading post, a foreign firm's
  concession in the host's state;
- no secret holding is a line: the refresh reads nothing a secret holding keeps (the cartel, the regulator, a secret
  strikebreaking's owed town), and a concession kept quietly names no firm and no home ("a foreign firm");
- every kind's two figures are its modifier's at its strength, from the same named values the modifiers and the chips'
  hovers use, never a literal;
- the headquarters is read once, with ?=, from te_pa_hq_state (te_pa_read_seat's, unset where a turn found none);
- a concession's line carries the Abroad row's fields, so the Abroad row's Inquire and Expel take it as their row;
- the GUI type te_state_pa_card: mounted once, after the tourism card; a datamodel of the state's te_pa_st_cards,
  hidden while it is empty or the rule is off; the company's icon or the home's flag; the arrow to the Private Actors
  window only for the player's own firm; the two buttons only on a foreign concession in the player's state; hovers
  that read the line; cells that sum to the card's 510 and fit their longest text;
- the teardown destroys every state's lines (test_rule_off_teardown.py's PrivateActorsTeardownTest pins its call);
- the self-check state_card_list and its play-test row.

Run: .venv/bin/python -m pytest test_private_actors_state_card.py -q
"""
import os
import re
import unittest

from gui_test_helpers import pa_gui
from test_banking_layout import _all_loc, _block_from, _read, _type_body

REPO = os.path.dirname(os.path.abspath(__file__))
CARD_FX = os.path.join(REPO, "common", "scripted_effects", "te_pa_card_effects.txt")
CARD_TR = os.path.join(REPO, "common", "scripted_triggers", "te_pa_card_triggers.txt")
CARD_SV = os.path.join(REPO, "common", "script_values", "te_pa_card_values.txt")
CORE_FX = os.path.join(REPO, "common", "scripted_effects", "te_pa_core_effects.txt")
ABROAD_FX = os.path.join(REPO, "common", "scripted_effects", "te_pa_abroad_effects.txt")
ABROAD_TR = os.path.join(REPO, "common", "scripted_triggers", "te_pa_abroad_triggers.txt")
PROTECT_FX = os.path.join(REPO, "common", "scripted_effects", "te_pa_protect_effects.txt")
PROTECT_TR = os.path.join(REPO, "common", "scripted_triggers", "te_pa_protect_triggers.txt")
WORKFORCE_FX = os.path.join(REPO, "common", "scripted_effects", "te_pa_workforce_effects.txt")
DEBUG_FX = os.path.join(REPO, "common", "scripted_effects", "te_pa_debug_effects.txt")
SGUIS = os.path.join(REPO, "common", "scripted_guis", "te_pa_sguis.txt")
CUSTOM_LOC = os.path.join(REPO, "common", "customizable_localization", "te_pa_custom_loc.txt")
STATE_GUI = os.path.join(REPO, "gui", "te_state_panel_widgets.gui")
STATES_PANEL = os.path.join(REPO, "gui", "states_panel.gui")
PLAYTEST = os.path.join(REPO, "docs", "testing", "private-actors-playtest.md")

# The kinds of a line (te_pa_k_kind), the plan's seven, the headquarters and an organization's local (holding requests
# step 5, te_pa_k_lc_mv).
KINDS = {1: "works", 2: "foundation", 3: "town_mild", 4: "town_harsh", 5: "lab", 6: "concession", 7: "post", 8: "hq",
         9: "local", 10: "rackets"}

# Each holding's figures: the named values its line's V1 and V2 come to, the multiplier the modifier is applied at and
# its unit yield (the generated values the modifiers are written from, and the chips' hovers read).
FIGURES = {
    "te_pa_k_found_v1": ("te_pa_st_found_mult_value", "te_pa_gen_found_education"),
    "te_pa_k_found_v2": ("te_pa_st_found_mult_value", "te_pa_gen_found_mortality"),
    "te_pa_k_town_sol": ("te_pa_st_town_mult_value", "te_pa_gen_town_sol"),
    "te_pa_k_town_migration": ("te_pa_st_town_mult_value", "te_pa_gen_town_migration"),
    "te_pa_k_town_tp": ("te_pa_st_town_mult_value", "te_pa_gen_town_throughput"),
    "te_pa_k_lab_research": ("te_pa_k_lab_str", "te_pa_gen_research_lab_extra"),
    "te_pa_k_cn_v1": ("te_pa_cn_mult_value", "te_pa_gen_concession_draw"),
    "te_pa_k_post_v1": ("te_pa_cn_post_mult", "te_pa_gen_post_colony_growth"),
    "te_pa_k_lift_v1": ("te_pa_st_lift_on", "te_pa_gen_relief_lift"),
    "te_pa_k_lc_v1": ("te_pa_k_lc_mult", "te_pa_gen_lc_radicals"),
    "te_pa_k_lc_v2": ("te_pa_k_lc_mult", "te_pa_gen_lc_support"),
}


def _no_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def _txt_block(text, name):
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert m, f"no {name}"
    return _block_from(text, m.end() - 1)


def _calls(text, name):
    """The argument blocks of every call `name = { ... }` in text (its definition, at the line's start, is not one)."""
    out = []
    for m in re.finditer(rf"\b{re.escape(name)} = \{{", text):
        if m.start() == 0 or text[m.start() - 1] == "\n":
            continue
        out.append(_block_from(text, m.end() - 1))
    return out


def _args(call):
    return dict(re.findall(r"(\w+) = (\S+)", call[1:-1]))


def custom_options(name):
    """(trigger text, localization key) for each text of a customizable localization."""
    block = _txt_block(_read(CUSTOM_LOC), name)
    out = []
    for m in re.finditer(r"text = \{", block):
        inner = _block_from(block, m.end() - 1)
        trig = re.search(r"trigger = \{", inner)
        key = re.search(r"localization_key = (\w+)", inner).group(1)
        body = _block_from(inner, trig.end() - 1).strip()[1:-1] if trig else ""
        out.append((re.sub(r"\s+", " ", body).strip(), key))
    return out


class RefreshTest(unittest.TestCase):
    """When the lines are rebuilt, and what a rebuild clears first."""

    @classmethod
    def setUpClass(cls):
        cls.fx = _no_comments(_read(CARD_FX))

    def test_the_quarter_refreshes_the_cards(self):
        quarter = _txt_block(_no_comments(_read(CORE_FX)), "te_pa_quarter")
        self.assertIn("te_pa_cards_refresh = yes", quarter)

    def test_the_three_clicks_refresh_behind_a_marker(self):
        expel = _txt_block(_no_comments(_read(SGUIS)), "te_pa_ab_expel_sgui")
        inquire = _txt_block(_no_comments(_read(SGUIS)), "te_pa_ab_inquire_sgui")
        town = _txt_block(_no_comments(_read(SGUIS)), "te_pa_sa_break_town_sgui")
        for name, body in (("expel", expel), ("inquire", inquire), ("break_town", town)):
            with self.subTest(click=name):
                self.assertIn("te_pa_cards_refresh_click = yes", body)
                self.assertNotIn("te_pa_cards_refresh = yes", body)
        # The click-only marker (scripting_best_practices.md, "An Option's Tooltip Walks Its Effects"): set, then the
        # refresh only under its has_variable, which a tooltip's walk (it writes nothing) never passes.
        click = _txt_block(self.fx, "te_pa_cards_refresh_click")
        self.assertRegex(click, r"set_variable = te_pa_k_click\s*if = \{\s*limit = \{ has_variable = te_pa_k_click \}"
                                r"\s*remove_variable = te_pa_k_click\s")
        guarded = _block_from(click, click.index("if = {"))
        self.assertIn("te_pa_cards_refresh = yes", guarded)
        # an armed state_card_list is disarmed before the click remakes the lines (its month guard can't tell them
        # from the arm's), and the refresh arms it again
        self.assertLess(guarded.index("te_pa_debug_card_disarm = yes"), guarded.index("te_pa_cards_refresh = yes"))

    def test_a_refresh_clears_before_it_builds(self):
        refresh = _txt_block(self.fx, "te_pa_cards_refresh")
        clear = refresh.index("clear_variable_list = te_pa_lc_rows")
        for later in ("te_pa_k_firm_lines = yes", "te_pa_k_orphan_line = yes", "te_pa_k_post_line = yes",
                      "te_pa_k_cn_line = { N = 1 }", "te_pa_k_cn_line = { N = 2 }"):
            with self.subTest(step=later):
                self.assertLess(clear, refresh.index(later))
        # it clears the states it made the lines of, and any state of its own a former owner's refresh made
        clear_body = _txt_block(self.fx, "te_pa_cards_refresh")
        self.assertIn("variable = te_pa_card_states", clear_body)
        self.assertIn("var:te_pa_st_cards_by ?= scope:te_pa_k_c", clear_body)
        self.assertIn("owner ?= scope:te_pa_k_c", clear_body)
        self.assertIn("destroy_container = yes", clear_body)
        state_clear = _txt_block(self.fx, "te_pa_k_state_clear")
        self.assertIn("clear_variable_list = te_pa_st_cards", state_clear)
        self.assertIn("remove_list_global_variable = { name = te_pa_card_states target = this }", state_clear)

    def test_every_line_is_a_container_on_its_state(self):
        add = _txt_block(self.fx, "te_pa_k_add")
        self.assertIn("tags = { te_pa_card }", add)
        self.assertIn("parent = scope:te_pa_k_st", add)
        self.assertIn("add_to_variable_list = { name = te_pa_st_cards target = scope:te_pa_k_new }", add)
        self.assertIn("set_variable = { name = te_pa_st_cards_by value = scope:te_pa_k_c }", add)
        self.assertIn("add_to_global_variable_list = { name = te_pa_card_states target = this }", add)
        # a container's saved scope is unset in a tooltip's walk (scripting_best_practices.md, containers rule 6)
        self.assertIn("limit = { exists = scope:te_pa_k_new }", add)
        for field in ("te_pa_k_kind", "te_pa_k_str", "te_pa_k_v1", "te_pa_k_v2", "te_pa_k_trouble", "te_pa_k_cost",
                      "te_pa_k_head", "te_pa_k_firm", "te_pa_k_home"):
            with self.subTest(field=field):
                self.assertIn(f"name = {field} ", add)
        # every staged figure is dropped again
        for staged in sorted(set(re.findall(r"name = (te_pa_k_s_\w+)", add))):
            with self.subTest(staged=staged):
                self.assertIn(f"te_pa_drop = {{ VAR = {staged} }}", add)

    def test_every_call_passes_the_makers_arguments(self):
        calls = _calls(self.fx, "te_pa_k_add")
        self.assertGreaterEqual(len(calls), 8)
        for call in calls:
            with self.subTest(call=call):
                self.assertEqual(set(_args(call)), {"KIND", "STR", "V1", "V2", "TROUBLE", "HEAD"})


class SecrecyTest(unittest.TestCase):
    """§ 4.6: a secret holding shows nowhere under its firm's name, so none is a line."""

    @classmethod
    def setUpClass(cls):
        cls.fx = _no_comments(_read(CARD_FX))
        cls.sv = _no_comments(_read(CARD_SV))
        cls.tr = _no_comments(_read(CARD_TR))
        cls.loc = _all_loc()

    def test_the_card_lists_no_secret_holding(self):
        # The refresh reads nothing a secret holding keeps: the cartel and the regulator are the country's, on no state,
        # and a secret strikebreaking's harsh town is owed, not built (te_pa_sb_town_owed). A row's shown copies are the
        # tab's; the card reads the holdings on the states, which are never secret.
        script = self.fx + self.sv + self.tr
        # (but te_pa_r_lc_*, the locals' head fields the refresh writes on an organization's row as it lists the locals)
        for name in ("te_pa_cartel", "te_pa_reg", "te_pa_press", "te_pa_sb_", "te_pa_r_"):
            with self.subTest(read=name):
                self.assertNotRegex(script, rf"\b{name}(?:\b|_)" if not name.endswith("_")
                                    else rf"\b{name}(?!lc_)" if name == "te_pa_r_" else rf"\b{name}")
        # A concession kept quietly: no firm and no home on its line, as the host's Abroad row ("a foreign firm").
        line = _txt_block(self.fx, "te_pa_k_cn_line")
        quiet = re.search(r"limit = \{ NOT = \{ te_pa_cn_is_quiet = \{ N = \$N\$ \} \} \}", line)
        self.assertIsNotNone(quiet, line)
        guarded = _block_from(line, line.rindex("if = {", 0, quiet.start()))
        self.assertIn("save_scope_as = te_pa_k_line_firm", guarded)
        self.assertIn("save_scope_as = te_pa_k_line_home", guarded)
        before = line[:line.index(guarded)]
        self.assertIn("clear_saved_scope = te_pa_k_line_firm", before)
        self.assertIn("clear_saved_scope = te_pa_k_line_home", before)
        self.assertEqual(line.count("save_scope_as = te_pa_k_line_firm"), 1)
        self.assertEqual(line.count("save_scope_as = te_pa_k_line_home"), 1)
        # te_pa_k_firm and te_pa_k_home come from those scopes alone
        add = _txt_block(self.fx, "te_pa_k_add")
        self.assertIn("name = te_pa_k_firm value = scope:te_pa_k_line_firm", add)
        self.assertIn("name = te_pa_k_home value = scope:te_pa_k_line_home", add)

    def test_a_foreign_firm_kept_quietly_reads_as_one(self):
        opts = custom_options("te_pa_k_head")
        keys = [k for _, k in opts]
        self.assertIn("te_pa_k_head_quiet", keys)
        for key in ("te_pa_k_head_quiet", "te_pa_k_head_quiet_tt"):
            body = self.loc[key]
            for field in ("te_pa_k_firm", "te_pa_k_home", "te_pa_ab_firm", "te_pa_ab_home", "te_pa_ab_prot"):
                self.assertNotIn(field, body, key)
        # the line's own hover for a concession is the Abroad row's, which reads te_pa_ab_quiet
        self.assertIn(("var:te_pa_k_kind ?= 6", "te_pa_ab_row_tt"), custom_options("te_pa_k_line_hover"))
        self.assertIn("GetVariableValue('te_pa_ab_quiet')", self.loc["te_pa_ab_row_tt"])

    def test_the_gui_reads_no_row_field(self):
        card = _no_comments(_read(STATE_GUI))
        for name in ("te_state_pa_card", "te_state_pa_line"):
            with self.subTest(type=name):
                self.assertNotIn("te_pa_r_", _type_body(card, name))


class KindsTest(unittest.TestCase):
    """Every kind has its line, its name, and its figures from the named values."""

    @classmethod
    def setUpClass(cls):
        cls.fx = _no_comments(_read(CARD_FX))
        cls.sv = _no_comments(_read(CARD_SV))
        cls.tr = _no_comments(_read(CARD_TR))
        cls.loc = _all_loc()

    def kinds_made(self):
        # each kind's first call: a firm's own lines (te_pa_k_firm_lines) before a foundation left without its firm
        made = {}
        for call in _calls(self.fx, "te_pa_k_add"):
            made.setdefault(int(_args(call)["KIND"]), _args(call))
        return made

    def test_every_kind_has_its_line_and_figures(self):
        made = self.kinds_made()
        self.assertEqual(set(made), set(KINDS))
        self.assertEqual((made[2]["V1"], made[2]["V2"]), ("te_pa_k_found_v1", "te_pa_k_found_v2"))
        self.assertEqual((made[3]["V1"], made[3]["V2"]), ("te_pa_k_town_sol", "te_pa_k_town_migration"))
        self.assertEqual((made[4]["V1"], made[4]["V2"]), ("te_pa_k_town_tp", "0"))
        self.assertEqual((made[5]["V1"], made[5]["V2"]), ("te_pa_k_lab_tp", "te_pa_k_lab_research"))
        self.assertEqual((made[6]["V1"], made[6]["V2"]), ("te_pa_k_cn_v1", "0"))
        self.assertEqual(made[6]["TROUBLE"], "te_pa_v_cn_w_trouble")
        self.assertEqual((made[7]["V1"], made[7]["V2"]), ("te_pa_k_post_v1", "0"))
        self.assertEqual((made[9]["STR"], made[9]["V1"], made[9]["V2"], made[9]["TROUBLE"]),
                         ("var:te_pa_st_lc_$MV$_str", "te_pa_k_lc_v1", "te_pa_k_lc_v2", "0"))
        # Criminal Networks step 2: a network's rackets, their figures on the line's own fields, not V1 and V2
        self.assertEqual((made[10]["STR"], made[10]["V1"], made[10]["V2"], made[10]["TROUBLE"]),
                         ("te_crim_st_rk_pts", "0", "0", "0"))
        for kind in (1, 8):
            self.assertEqual((made[kind]["STR"], made[kind]["V1"], made[kind]["V2"]), ("0", "te_pa_k_lift_v1", "0"))
        for kind in (2, 3, 4, 5, 7):
            self.assertEqual(made[kind]["TROUBLE"], "0", kind)
        # each figure is its modifier's multiplier times the unit the modifier is generated from
        for name, (mult, unit) in FIGURES.items():
            body = _txt_block(self.sv, name)
            with self.subTest(value=name):
                self.assertIn(mult, body)
                self.assertIn(unit, body)
                self.assertNotRegex(body, r"(?<![\w.])\d*\.\d+\b", "a literal figure")
        # the lab's edge is the one the firm's quarter writes for its country modifier (te_pa_lab_tp_value)
        self.assertIn("var:te_pa_lab_tp", _txt_block(self.sv, "te_pa_k_lab_tp"))
        # a figure that lowers something the player wants lower is written negative, as its modifier applies it
        for name in ("te_pa_k_found_v2", "te_pa_k_town_sol", "te_pa_k_lc_v1"):
            self.assertIn("multiply = -1", _txt_block(self.sv, name), name)
        # the concession's multiplier is its slot's, loaded for the line and unloaded after it
        line = _txt_block(self.fx, "te_pa_k_cn_line")
        self.assertLess(line.index("te_pa_cn_load = { N = $N$ }"), line.index("KIND = 6"))
        self.assertLess(line.index("KIND = 6"), line.index("te_pa_cn_unload = yes"))

    def test_each_kind_reads_the_holding_on_its_state(self):
        lines = _txt_block(self.fx, "te_pa_k_firm_lines")
        # step 3 of the holding requests: a line for each record, in its state (te_pa_k_<h>_line); a firm with no
        # record list yet draws its holdings from its own variables, through the same lines
        for h, test in (("found", "var:te_pa_st_found_str > 0"),
                        ("town", "var:te_pa_st_town_str > 0"),
                        ("lab", "te_pa_k_lab_str > 0")):
            with self.subTest(holding=h):
                self.assertIn(f"limit = {{ has_tag = te_pa_rec_{h} }}", lines)
                self.assertIn(f"var:te_pa_rec_state ?= {{ te_pa_k_{h}_line = yes }}", lines)
                self.assertIn(f"var:te_pa_{h}_state ?= {{ te_pa_k_{h}_line = yes }}", lines)
                body = _txt_block(self.fx, f"te_pa_k_{h}_line")
                self.assertIn("owner ?= scope:te_pa_k_c", body)
                self.assertIn(test, body)
        self.assertIn("var:te_pa_st_town_harsh ?= 1", _txt_block(self.fx, "te_pa_k_town_line"))
        self.assertIn("scope:te_pa_k_line_rec.var:te_pa_rec_s", _txt_block(self.sv, "te_pa_k_lab_str"))
        # the works are the seat unless it is the capital for want of a state with the firm's buildings
        self.assertIn("NOT = { var:te_pa_seat_fallback ?= 1 }", lines)
        # an orphaned foundation is one its firm stopped writing (§ 5.5: it outlasts its firm), not merely another's
        orphan = _txt_block(self.fx, "te_pa_cards_refresh")
        self.assertIn("te_pa_st_found_age > te_pa_found_stale_months", orphan)

    def test_the_headquarters_is_read_once_and_is_one_line_with_the_works(self):
        script = self.fx + self.sv + self.tr
        reads = re.findall(r"var:te_pa_hq_state\s*(\S+)", script)
        self.assertEqual(reads, ["?="])
        lines = _txt_block(self.fx, "te_pa_k_firm_lines")
        self.assertIn("var:te_pa_hq_state ?= { save_scope_as = te_pa_k_hq }", lines)
        self.assertLess(lines.index("KIND = 8"), lines.index("KIND = 1"))
        works = lines[lines.index("var:te_pa_seat ?= {"):lines.index("KIND = 1")]
        self.assertIn("NOT = { te_pa_k_is_hq = yes }", works)
        self.assertIn("this = scope:te_pa_k_hq", _txt_block(self.tr, "te_pa_k_is_hq"))
        self.assertLess(_txt_block(self.tr, "te_pa_k_is_hq").index("exists = scope:te_pa_k_hq"),
                        _txt_block(self.tr, "te_pa_k_is_hq").index("this = scope:te_pa_k_hq"))

    def test_a_firms_lines_in_a_state_stand_under_one_name(self):
        made = self.kinds_made()
        self.assertEqual({made[k]["HEAD"] for k in (1, 6, 8, 9)}, {"1"})
        # a trading post comes after every firm's lines, so it reads the state's list: its firm's name only once,
        # and never over another's lines
        self.assertEqual(made[7]["HEAD"], "te_pa_k_head_post")
        post = _txt_block(self.sv, "te_pa_k_head_post")
        self.assertIn("var:te_pa_k_firm ?= scope:te_pa_k_line_firm", post)
        self.assertIn("NOT = { var:te_pa_k_firm ?= scope:te_pa_k_line_firm }", post)
        self.assertEqual(made[2]["HEAD"], "te_pa_k_head_found")
        self.assertEqual(made[3]["HEAD"], made[4]["HEAD"])
        self.assertEqual(made[3]["HEAD"], "te_pa_k_head_town")
        self.assertEqual(made[5]["HEAD"], "te_pa_k_head_lab")
        self.assertIn("te_pa_k_firm_marked_here", _txt_block(self.sv, "te_pa_k_head_found"))
        town = _txt_block(self.sv, "te_pa_k_head_town")
        lab = _txt_block(self.sv, "te_pa_k_head_lab")
        for part in ("te_pa_k_firm_marked_here", "te_pa_k_firm_found_here"):
            self.assertIn(part, town)
            self.assertIn(part, lab)
        self.assertIn("te_pa_k_firm_town_here", lab)
        # in the order the heads assume: the works and headquarters, the foundation, the town, the laboratory (step 3:
        # each kind's records walked in that order, before the variables' fallback)
        lines = _txt_block(self.fx, "te_pa_k_firm_lines")
        order = [lines.index(f"KIND = {k}") for k in (8, 1)] + [
            lines.index(f"te_pa_k_{h}_line = yes") for h in ("found", "town", "lab")]
        self.assertEqual(order, sorted(order))
        fallback = lines[lines.index("else = {"):]
        order = [fallback.index(f"te_pa_k_{h}_line = yes") for h in ("found", "town", "lab")]
        self.assertEqual(order, sorted(order))
        for h, k in (("found", 2), ("town", 3), ("lab", 5)):
            self.assertIn(f"KIND = {k}", _txt_block(self.fx, f"te_pa_k_{h}_line"))

    def test_every_kind_has_its_name_and_hovers(self):
        for name in ("te_pa_k_head", "te_pa_k_head_hover", "te_pa_k_name", "te_pa_k_line_hover", "te_pa_k_v1_label",
                     "te_pa_k_v1_hover", "te_pa_k_v2_label", "te_pa_k_v2_hover"):
            with self.subTest(custom=name):
                opts = custom_options(name)
                for _, key in opts:
                    self.assertIn(key, self.loc, f"{name} -> {key}")
        named = {int(m) for t, _ in custom_options("te_pa_k_name") for m in re.findall(r"te_pa_k_kind \?= (\d+)", t)}
        self.assertEqual(named, {2, 3, 4, 5, 6, 7, 9, 10})
        v1 = {int(m) for t, _ in custom_options("te_pa_k_v1_label") for m in re.findall(r"te_pa_k_kind \?= (\d+)", t)}
        self.assertEqual(v1, set(KINDS))
        v2 = {int(m) for t, _ in custom_options("te_pa_k_v2_label") for m in re.findall(r"te_pa_k_kind \?= (\d+)", t)}
        self.assertEqual(v2, {2, 3, 5, 9})
        shows = _txt_block(self.sv, "te_pa_k_shows_v2")
        self.assertEqual({int(m) for m in re.findall(r"te_pa_k_kind \?= (\d)", shows)}, {2, 3, 5, 9})
        # the names are the tab's and the window's, spliced or reused, never retyped
        name_keys = {k for _, k in custom_options("te_pa_k_name")}
        self.assertLessEqual({"te_pa_holding_found", "te_pa_holding_town", "te_pa_town_harsh_name",
                              "te_pa_holding_lab", "te_pa_holding_concession", "te_pa_post_word"}, name_keys)


class AbroadButtonsTest(unittest.TestCase):
    """A concession's line is the Abroad row's for Inquire and Expel: the same scripted GUIs, the line as their row."""

    def test_the_line_carries_every_row_field_the_buttons_read(self):
        triggers = _no_comments(_read(ABROAD_TR)) + _no_comments(_read(PROTECT_TR))
        fx = _no_comments(_read(ABROAD_FX)) + _no_comments(_read(PROTECT_FX)) + _no_comments(_read(SGUIS))
        read = set()
        for name, source in (("te_pa_ab_can_expel_row", triggers), ("te_pa_ab_row_stands", triggers),
                             ("te_pa_ab_slot_is_row", triggers), ("te_pa_ab_can_inquire_row", triggers),
                             ("te_pa_ab_expel_sgui", fx), ("te_pa_ab_inquire_sgui", fx)):
            read |= set(re.findall(r"var:(te_pa_ab_\w+)", _txt_block(source, name)))
        self.assertLessEqual({"te_pa_ab_state", "te_pa_ab_n", "te_pa_ab_home", "te_pa_ab_type", "te_pa_ab_inq"}, read)
        fill = _txt_block(_no_comments(_read(ABROAD_FX)), "te_pa_ab_row_fill")
        copy = _txt_block(_no_comments(_read(PROTECT_FX)), "te_pa_pr_row_copy")
        written = set(re.findall(r"name = (te_pa_ab_\w+)", fill + copy)) | set(re.findall(r"TO = (te_pa_ab_\w+)", fill))
        self.assertEqual(read - written, set())
        # the Abroad rows and the card's lines are filled by the one effect
        self.assertIn("te_pa_ab_row_fill = { N = $N$ }", _txt_block(_no_comments(_read(ABROAD_FX)),
                                                                   "te_pa_ab_row_make"))
        line = _txt_block(_no_comments(_read(CARD_FX)), "te_pa_k_cn_line")
        self.assertIn("save_scope_as = te_pa_ab_row_state", line)
        self.assertIn("scope:te_pa_k_new ?= { te_pa_ab_row_fill = { N = $N$ } }", line)

    def test_a_concession_listed_is_a_foreign_firms_in_the_hosts_state(self):
        line = _txt_block(_no_comments(_read(CARD_FX)), "te_pa_k_cn_line")
        self.assertIn("var:te_pa_c$N$_str > 0", line)
        self.assertIn("NOT = { var:te_pa_c$N$_home ?= scope:te_pa_k_c }", line)
        refresh = _txt_block(_no_comments(_read(CARD_FX)), "te_pa_cards_refresh")
        walk = refresh[refresh.index("variable = te_pa_concession_states"):]
        self.assertIn("owner ?= scope:te_pa_k_c", walk[:walk.index("te_pa_k_cn_line")])

    def test_the_buttons_are_the_abroad_rows_on_our_own_soil(self):
        line = _no_comments(_type_body(_read(STATE_GUI), "te_state_pa_line"))
        self.assertIn("te_pa_ab_inquire_button = {", line)
        self.assertIn("te_pa_ab_expel_button = {", line)
        at = line.index("te_pa_ab_inquire_button = {")
        holder = line[:at]
        holder = holder[holder.rindex("widget = {"):]
        self.assertIn("ObjectsEqual( State.GetOwner, GetPlayer.Self )", holder)
        self.assertIn("Not( GetMetaPlayer.IsObserver )", holder)
        self.assertIn("'(CFixedPoint)6'", holder)
        for button in ("te_pa_ab_inquire_button", "te_pa_ab_expel_button"):
            body = _type_body(pa_gui(), button)
            self.assertIn("AddScope( 'te_pa_ab_row', ScriptContainer.MakeScope )", body)


class CardGuiTest(unittest.TestCase):
    """te_state_pa_card: where it stands, what it lists, and who sees what."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _no_comments(_read(STATE_GUI))
        cls.card = _type_body(cls.gui, "te_state_pa_card")
        cls.line = _type_body(cls.gui, "te_state_pa_line")
        cls.loc = _all_loc()

    def test_the_card_is_mounted_once_in_the_state_panel(self):
        # The first section of the Local Affairs tab (owner's brief, 2026-12-13), not the Overview.
        panel = re.sub(r"\s+", " ", _no_comments(_read(STATES_PANEL)))
        self.assertNotIn("te_state_pa_card = {}", panel)
        affairs = re.sub(r"\s+", " ", _type_body(self.gui, "te_state_local_affairs_content"))
        self.assertEqual(affairs.count("te_state_pa_card = {}"), 1)
        self.assertLess(affairs.index("te_state_pa_card = {}"), affairs.index("te_state_gm_card = {}"))

    def test_it_lists_the_states_lines_and_hides_while_there_are_none(self):
        self.assertIn("datamodel = \"[State.MakeScope.GetList('te_pa_st_cards')]\"", self.card)
        visible = re.search(r'visible = "([^"]+)"', self.card).group(1)
        self.assertIn("Not( IsDataModelEmpty( State.MakeScope.GetList('te_pa_st_cards') ) )", visible)
        self.assertIn("GetScriptedGui('te_window_private_actors_tab_sgui').IsShown", visible)
        self.assertIn('te_state_pa_line = { datacontext = "[Scope.GetScriptContainer]" }',
                      re.sub(r"\s+", " ", self.card))

    def test_the_firm_shows_as_its_company_or_its_flag(self):
        self.assertIn("texture = \"[Company.GetCompanyType.GetIcon]\"", self.line)
        self.assertIn("FancyTooltip_Company = {}", self.line)
        self.assertIn("datacontext = \"[ScriptContainer.MakeScope.Var('te_pa_k_firm').GetCompany]\"", self.line)
        self.assertIn("tiny_flag = {", self.line)
        self.assertIn("datacontext = \"[ScriptContainer.MakeScope.Var('te_pa_k_home').GetCountry]\"", self.line)
        # a company gone since the refresh draws no icon of it
        self.assertIn("ScriptContainer.MakeScope.Var('te_pa_k_firm').GetCompany.IsValid", self.line)

    def test_the_arrow_opens_the_window_on_the_players_own_firm(self):
        at = self.line.index("te_pa_firm_open_button = {")
        button = _block_from(self.line, at)
        self.assertIn("datacontext = \"[ScriptContainer.MakeScope.Var('te_pa_k_firm').GetCompany]\"", button)
        holder = self.line[:at]
        self.assertIn("ScriptContainer.HasVariable('te_pa_k_firm')", holder[holder.rindex("size = { 24 28 }"):])
        self.assertIn("ScriptContainer.MakeScope.Var('te_pa_k_home').GetCountry.IsLocalPlayer",
                      holder[holder.rindex("size = { 24 28 }"):])
        self.assertIn("Not( GetMetaPlayer.IsObserver )", holder[holder.rindex("size = { 24 28 }"):])
        # the button is W2's: it sets the window's keys
        opener = _type_body(pa_gui(), "te_pa_firm_open_button")
        self.assertIn("'te_pa_actor_focus', Company.GetNameNoFormatting", opener)
        self.assertIn("'te_popup', 'pa_actor'", opener)

    def test_tooltips_inside_the_card_read_the_line_only(self):
        keys = set(re.findall(r'tooltip = "(\w+)"', self.line))
        self.assertGreater(len(keys), 6)
        seen = set()

        def expand(key, depth=0):
            if key in seen or depth > 6:
                return ""
            seen.add(key)
            text = self.loc.get(key, "")
            for inner in re.findall(r"\$(\w+)\$", text):
                text += expand(inner, depth + 1)
            for custom in re.findall(r"GetCustom\('(\w+)'\)", text):
                for _, k in custom_options(custom) if custom.startswith("te_pa_k_") else []:
                    text += expand(k, depth + 1)
            return text

        for key in sorted(keys):
            with self.subTest(key=key):
                self.assertIn(key, self.loc)
                body = expand(key)
                self.assertNotRegex(body, r"\[(?:State|Country)\.", f"{key} reads past its line")

    def test_the_figures_read_the_line(self):
        for field in ("te_pa_k_v1", "te_pa_k_v2", "te_pa_k_str", "te_pa_k_trouble", "te_pa_k_cost"):
            with self.subTest(field=field):
                self.assertTrue(field in self.line or any(field in self.loc.get(k, "")
                                                          for k in re.findall(r'"(\w+)"', self.line)), field)
        self.assertIn("ScriptContainer.MakeScope.ScriptValue('te_pa_k_shows_line')", self.line)
        self.assertIn("ScriptContainer.MakeScope.ScriptValue('te_pa_k_shows_v1')", self.line)
        self.assertIn("ScriptContainer.MakeScope.ScriptValue('te_pa_k_shows_v2')", self.line)
        # the lab's edge is the whole country's, and its figures' hover says so, not a line under every lab
        # (owner's brief, 2026-12-13)
        self.assertNotIn("te_pa_k_lab_note\"", self.line)
        for key in ("te_pa_k_v1_lab_tt", "te_pa_k_v2_lab_tt"):
            self.assertIn(f"'{key}'", self.line)
            self.assertIn("$te_pa_k_lab_note_tt$", self.loc[key])
        self.assertIn("in every state", self.loc["te_pa_k_lab_note_tt"])


class CardWidthTest(unittest.TestCase):
    """530 outside and 510 inside, as the state view's other full-width cards (the Grand Monument's, the trophies',
    the tourism card's), and every fixed cell fits its longest text (style guide rule 3)."""

    @classmethod
    def setUpClass(cls):
        from test_private_actors_tab import UNITS, _Budget
        cls.budget = type("B", (_Budget, unittest.TestCase), {"runTest": lambda self: None})()
        cls.budget.setUpClass()
        cls.units = UNITS
        cls.gui = _no_comments(_read(STATE_GUI))
        cls.card = _type_body(cls.gui, "te_state_pa_card")
        cls.line = _type_body(cls.gui, "te_state_pa_line")

    def fits(self, key, width, font="row", number="99"):
        with self.subTest(key=key, width=width):
            self.budget.fits(key, width, font, number)

    def test_the_card_is_as_wide_as_its_neighbours(self):
        self.assertIn("minimumsize = { 530 -1 }", self.card)
        self.assertIn("margin = { 10 8 }", self.card)
        self.assertIn("minimumsize = { 510 -1 }", self.card)
        tourism = _type_body(self.gui, "te_state_gm_card")
        self.assertIn("minimumsize = { 530 -1 }", tourism)

    def test_the_header(self):
        self.assertIn("size = { 28 28 }", self.line)
        self.assertIn("minimumsize = { 424 28 }", self.line)
        self.assertIn("maximumsize = { 424 -1 }", self.line)
        self.assertIn("size = { 20 28 }", self.line)
        self.assertIn("size = { 24 28 }", self.line)
        self.assertEqual(28 + 6 + 424 + 4 + 20 + 4 + 24, 510)
        # the longest firm name the header shows, with its mark, wraps rather than eliding: two lines
        for key in ("te_pa_k_head_hq", "te_pa_k_head_works", "te_pa_k_head_quiet", "te_pa_k_head_gone",
                    "te_pa_k_head_local"):
            self.fits(key, 424, number="East Roman Plantations")

    def test_the_holding_line(self):
        self.assertIn("size = { 34 22 }", self.line)
        self.assertIn("maximumsize = { 190 22 }", self.line)
        self.assertIn("maximumsize = { 126 22 }", self.line)
        self.assertIn("size = { 148 22 }", self.line)
        self.assertEqual(34 + 190 + 6 + 126 + 6 + 148, 510)
        for key in ("te_pa_holding_found", "te_pa_holding_town", "te_pa_town_harsh_name", "te_pa_holding_lab",
                    "te_pa_holding_concession", "te_pa_post_word", "te_pa_lc_word"):
            self.fits(key, 190)
        self.fits("te_pa_k_str", 126, number="100")

    def test_the_figures(self):
        # two of the window's te_pa_page_kv cells (label 136, figure 100) after the indent
        self.assertEqual(34 + 236 + 4 + 236, 510)
        self.assertGreaterEqual(self.line.count("te_pa_page_kv = {"), 4)
        for name in ("te_pa_k_v1_label", "te_pa_k_v2_label"):
            for _, key in custom_options(name):
                self.fits(key, 136)
        for key in ("te_pa_link_trouble", "te_pa_k_l_cost"):
            self.fits(key, 136)
        self.assertLessEqual(len("+100.0%") * self.units["row"] * 1.1, 100)

    def test_the_buttons(self):
        self.assertIn("size = { 510 26 }", self.line)
        self.assertIn("position = { 182 0 }", self.line)
        self.assertEqual(182 + 160 + 8 + 160, 510)


class SelfCheckTest(unittest.TestCase):
    """§ 7 fact 4: whether the state view lists a state's own list of script containers is unread. The check reads
    the script half a month on; the play-test row names the fallback."""

    def test_the_self_check_and_its_row(self):
        fx = _no_comments(_read(DEBUG_FX))
        arm = _txt_block(_no_comments(_read(CARD_FX)), "te_pa_cards_refresh")
        read = _txt_block(fx, "te_pa_debug_card_read")
        self.assertIn("te_pa_sc_card_done", arm)
        self.assertIn("variable = te_pa_st_cards", arm)
        self.assertIn("variable = te_pa_st_cards", read)
        self.assertIn("TE_SELF_CHECK OK state_card_list", read)
        self.assertIn("TE_SELF_CHECK BROKEN state_card_list", read)
        # a list rebuilt since the arm (a click, the quarter) is a degenerate input: disarmed, armed again later
        self.assertIn("var:te_pa_st_cards_q", read)
        self.assertIn("te_pa_debug_card_read = yes", _txt_block(fx, "te_pa_debug_monthly"))
        self.assertIn("NOT = { has_global_variable = te_pa_sc_card_done }", _txt_block(_no_comments(_read(CARD_FX)), "te_pa_cards_refresh"))
        doc = _read(PLAYTEST)
        row = next((line for line in doc.splitlines() if line.startswith("| `state_card_list`")), None)
        self.assertIsNotNone(row, "no play-test row for state_card_list")
        self.assertIn("te_pa_rows", row)  # the fallback: the card filters the owner's firm rows by state


class ConcessionLineTest(unittest.TestCase):
    """The Concessions track's C7: a foreign firm's concession on its host's state card. Its figure is the draw of
    investment (C4), under a label and hover of its own; a firm type that draws for no building group, and a slot
    that does not draw, show none. Its Trouble and its cost a week (the slot's privilege, C3) stand on a row of their
    own, so a second figure could sit beside the draw; an unpaid concession and one with no legal basis say so in a
    word where the cost would be 0."""

    @classmethod
    def setUpClass(cls):
        cls.fx = _no_comments(_read(CARD_FX))
        cls.sv = _no_comments(_read(CARD_SV))
        cls.gui = _no_comments(_read(STATE_GUI))
        cls.line = _type_body(cls.gui, "te_state_pa_line")
        cls.loc = _all_loc()

    def test_the_draw_has_its_own_label_and_hover(self):
        labels = custom_options("te_pa_k_v1_label")
        self.assertIn(("var:te_pa_k_kind ?= 6", "te_pa_aw_l_draw"), labels)
        throughput = [t for t, k in labels if k == "te_pa_aw_l_throughput"]
        self.assertEqual(len(throughput), 1)
        self.assertNotIn("te_pa_k_kind ?= 6", throughput[0])
        self.assertIn(("var:te_pa_k_kind ?= 6", "te_pa_cn_draw_tt"), custom_options("te_pa_k_v1_hover"))
        self.assertNotIn("te_pa_k_cn_tp_tt", self.loc)
        self.assertEqual(self.loc["te_pa_aw_l_draw"], "Construction")

    def test_no_draw_figure_for_a_slot_that_draws_nothing(self):
        line = _txt_block(self.fx, "te_pa_k_cn_line")
        staged = _block_from(line, line.rindex("if = {", 0, line.index("name = te_pa_cn_w_draws value = 1")))
        self.assertIn("te_pa_cn_draws = { N = $N$ }", staged)
        self.assertIn("NOT = { te_pa_gen_cn_type_drawless = { VAR = te_pa_c$N$_type } }", staged)
        shows = _txt_block(self.sv, "te_pa_k_shows_v1")
        self.assertIn("var:te_pa_k_kind ?= 6", shows)
        # a concession shows its figure only above 0; the other kinds as before
        self.assertLess(shows.index("var:te_pa_k_kind ?= 6"), shows.index("var:te_pa_k_v1 > 0"))

    def test_the_cost_is_the_slots_privilege(self):
        line = _txt_block(self.fx, "te_pa_k_cn_line")
        fill = line.index("scope:te_pa_k_new ?= { te_pa_ab_row_fill = { N = $N$ } }")
        cost = line.index("scope:te_pa_k_new ?= { set_variable = { name = te_pa_k_cost value = var:te_pa_ab_pw } }")
        self.assertLess(fill, cost)
        self.assertNotIn("te_pa_k_cost", _txt_block(self.fx, "te_pa_k_add").replace(
            "set_variable = { name = te_pa_k_cost value = 0 }", ""))

    def test_trouble_and_cost_stand_on_their_own_row(self):
        figures = _block_from(self.line, self.line.rindex("flowcontainer = {", 0, self.line.index("te_pa_k_shows_v1")))
        # Trouble's label prints its concept's link (te_pa_link_trouble, the Standing branch's TermLinkTest)
        self.assertNotIn("te_pa_link_trouble", figures)
        self.assertNotIn("te_pa_k_l_cost", figures)
        at = self.line.index('text = "te_pa_link_trouble"')
        row = _block_from(self.line, self.line.rindex("flowcontainer = {", 0, at))
        self.assertIn("EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_k_kind'), '(CFixedPoint)6' )", row)
        self.assertIn('text = "te_pa_k_l_cost"', row)
        self.assertEqual(row.count("te_pa_page_kv = {"), 2)
        # the cost cell says Unpaid or No Basis where the cost is 0 for that reason, and None otherwise at 0
        for key in ("'te_pa_k_cost_unpaid'", "'te_pa_k_cost_no_basis'", "'te_pa_k_cost_value'", "'te_pa_aw_cn_pay_none'"):
            self.assertIn(key, row)
        # K/M through the small-figure switch, whose small branch keeps the one decimal (test_pa_money_figures.py)
        self.assertIn("$te_pa_fig_k_cost$", self.loc["te_pa_k_cost_value"])
        self.assertIn("ScriptContainer.GetVariableValue('te_pa_k_cost')|1", self.loc["te_pa_fig_k_cost_n"])
        self.assertIn("ScriptContainer.GetVariableValue('te_pa_k_cost')|K", self.loc["te_pa_fig_k_cost_k"])
        self.assertIn('tooltip = "te_pa_k_cost_tt"', row)
        self.assertIn("GetCustom('te_pa_cn_pay_hover')", self.loc["te_pa_k_cost_tt"])

    def test_the_new_cells_fit(self):
        from test_private_actors_tab import _Budget
        budget = type("B", (_Budget, unittest.TestCase), {"runTest": lambda self: None})()
        budget.setUpClass()
        for key in ("te_pa_k_cost_unpaid", "te_pa_k_cost_no_basis", "te_pa_aw_cn_pay_none"):
            budget.fits(key, 100, "row")
        budget.fits("te_pa_k_cost_value", 100, "row", "9,999.9")
        budget.fits("te_pa_aw_l_draw", 136, "row")


if __name__ == "__main__":
    unittest.main()
