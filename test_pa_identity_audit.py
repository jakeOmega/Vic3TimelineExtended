"""pa_identity_audit: the organizations' identity bar (the organizations design § 13.4).

The owner, 2026-12-01: "is this action targeting the organization or the kind of people? If the former, it is okay
(even if tyrannical - it is good to have 'bad guys'), but let's avoid the latter except in mild or general forms."

Pinned: the audit fails a fixture of each forbidden form (a named culture or religion, a culture or religion
parameter, a stored identity; in a state action an identity argument, a move, kill or conversion of pops, a change of
a citizenship law; in a verb an identity argument or a removal outside the acceptance lines, and lines past their
bounds), reached through a helper or an event as well as at a root, and each evasion of the first version its review
found (PR #2249); it passes a fixture of each allowed form (a read in a trigger, an identity from the iterated pop in
the engine's own scopes, a verb's selection by acceptance, a state action's general form, the lines at their bounds);
the repository passes; and its registry entry takes no comment and fails CI.

Run: .venv/bin/python -m pytest test_pa_identity_audit.py -q
"""

import tempfile
import time
import unittest
from pathlib import Path

import audit_registry
import pa_identity_audit as audit_mod

ROOT = Path(__file__).resolve().parent
VANILLA = ROOT / "vanilla_parsed"

FORBIDDEN = {
    "common/scripted_effects/fx_effects.txt": """
te_pa_org_fx_literal = { add_radicals = { value = 0.1 culture = cu:british } }
te_pa_org_fx_param = { add_radicals = { value = 0.1 culture = $CULTURE$ } }
te_pa_org_fx_param_call = { te_pa_fx_takes = { CULTURE = scope:x } }
te_pa_fx_takes = { add_loyalists = { value = 0.1 } }
te_pa_org_fx_stored = { set_variable = { name = te_pa_org_who value = scope:x.culture } }
te_pa_org_fx_saved = { owner = { culture = { save_scope_as = te_pa_org_kind } } }
te_pa_org_fx_reach = { te_pa_fx_helper = yes }
te_pa_fx_helper = { set_variable = { name = te_pa_x value = rel:catholic } }
te_pa_osa_fx_arg = { every_scope_state = { add_radicals_in_state = { value = 0.1 culture = scope:x } } }
te_pa_osa_fx_kill = { random_scope_state = { kill_population_percent_in_state = { percent = 0.01 } } }
te_pa_osa_fx_law = { activate_law = law_type:law_ethnostate }
te_pa_orgv_fx_arg = { every_scope_pop = { add_radicals = { value = 0.1 culture = culture } } }
te_pa_orgv_fx_removal = { random_scope_state = { kill_population_in_state = { value = 10 } } }
""",
    # The break-it review's evasions of the first version (PR #2249), each closed and pinned here.
    "common/scripted_effects/fx_evasions.txt": """
te_pa_osa_ev_built = { te_pa_osa_ev_built_inner = { WHO = bad } }
te_pa_osa_ev_built_inner = { te_ev_$WHO$_effect = yes }
te_ev_bad_effect = { every_scope_state = { add_radicals_in_state = { value = 0.3 culture = cu:japanese } } }
te_pa_orgv_ev_event = { trigger_event = { id = te_ev_other.1 } }
te_pa_osa_ev_homeland = { owner = { every_scope_state = { limit = { is_homeland = scope:te_pa_org_mv.culture } add_radicals_in_state = { value = 0.2 } } } }
te_pa_osa_ev_share = { owner = { every_scope_state = { limit = { culture_percent_state = { target = scope:te_pa_org_mv.culture value > 0.2 } } add_modifier = { name = te_ev_curfew } } } }
te_pa_orgv_ev_not_own = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } state = { kill_population_percent_in_state = { percent = 0.05 culture = owner.primary_culture } } } } }
te_pa_orgv_ev_under_not = { owner = { every_scope_pop = { limit = { NOT = { pop_acceptance < te_pa_org_victim_line } } state = { kill_population_percent_in_state = { percent = 0.05 culture = prev.culture } } } } }
te_pa_orgv_ev_or = { owner = { every_scope_pop = { limit = { OR = { pop_acceptance < te_pa_org_victim_line culture = scope:te_pa_org_mv.culture } } state = { kill_population_in_state = { value = 10 } } } } }
te_pa_osa_ev_pop_store = { owner = { random_scope_pop = { limit = { pop_acceptance < 20 } owner = { set_variable = { name = te_ev_target value = prev.culture } } } every_scope_state = { limit = { culture_percent_state = { target = owner.var:te_ev_target value > 0.1 } } add_modifier = { name = te_ev_curfew } } } }
te_pa_org_ev_fine = { set_variable = { name = te_pa_ev value = 1 } }
}
te_pa_org_ev_after_brace = { set_variable = { name = te_pa_ev value = cu:japanese } }
te_pa_org_ev_switch = { switch = { trigger = culture japanese = { add_radicals = { value = 0.2 } } } }
te_pa_osa_ev_param = { every_scope_state = { limit = { is_homeland = $WHO$ } add_modifier = { name = te_ev_purge } } }
te_pa_osa_ev_expel = { owner = { every_scope_pop = { limit = { pop_acceptance < 40 } move_partial_pop = { state = scope:te_ev_s } } } }
te_pa_orgv_ev_movement = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } add_radicals = { value = 0.1 culture = scope:te_pa_org_mv.culture } } } }
te_pa_orgv_ev_twice = { set_variable = { name = te_pa_ev value = rel:catholic } }
te_pa_orgv_ev_twice = { set_variable = { name = te_pa_ev value = 1 } }
INJECT:te_pa_orgv_ev_injected = { add_to_variable_list = { name = te_ev_l target = rel:catholic } }
te_pa_org_ev_effect_arg = { owner = { add_radicals = { value = 0.1 culture = scope:te_pa_org_mv.culture } } }
te_pa_orgv_ev_convert = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } change_pop_religion = { target = scope:te_pa_org_mv.religion value = 0.1 } } } }
te_pa_orgv_ev_saved_target = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line culture = scope:te_ev_chosen } state = { kill_population_in_state = { value = 10 culture = prev.culture } } } } }
te_pa_org_ai_posture = { owner = { every_scope_state = { limit = { is_homeland = scope:te_pa_org_mv.culture } add_radicals_in_state = { value = 0.1 } } } }
""",
    "common/script_values/fx_evasion_values.txt": """
te_pa_org_ev_quoted = { value = "culture_percent_country(cu:japanese)" }
""",
    "common/scripted_guis/fx_evasion_guis.txt": """
te_pa_org_ev_button = { scope = country effect = { every_scope_state = { add_radicals_in_state = { value = 0.1 } limit = { has_culture = scope:te_ev_x } } } }
""",
    "common/on_actions/fx_evasion_on_actions.txt": """
on_monthly_pulse_country = { effect = { te_pa_osa_ev_param = { WHO = cu:japanese } } }
""",
    "common/scripted_triggers/fx_triggers.txt": """
te_pa_org_fx_key = { owner = { any_scope_pop = { has_culture = british } } }
""",
    "common/script_values/fx_values.txt": """
te_pa_org_victim_line = 50
te_pa_org_accepted_line = 70
""",
    "events/fx_events.txt": """
namespace = te_pa_org
te_pa_org.99 = {
	type = country_event
	option = {
		name = te_pa_org.99.a
		random_scope_state = { move_partial_pop = { value = 0.1 } }
	}
}
namespace = te_ev_other
te_ev_other.1 = { type = country_event immediate = { random_scope_state = { kill_population_percent_in_state = { percent = 0.05 culture = cu:japanese } } } }
""",
}

# (definition, rule) the audit must report on the forbidden tree, and nothing else.
EXPECTED = {
    ("te_pa_org_fx_literal", "a_literal"),
    ("te_pa_org_fx_literal", "c_arg"),          # an identity argument in an effect, and not the iterated pop's
    ("te_pa_org_fx_param", "a_param"),
    ("te_pa_org_fx_param", "c_arg"),
    ("te_pa_org_fx_param_call", "a_param"),
    ("te_pa_org_fx_stored", "a_stored"),
    ("te_pa_org_fx_saved", "a_stored"),
    ("te_pa_fx_helper", "a_literal"),
    ("te_pa_org_fx_key", "a_key"),
    ("te_pa_osa_fx_arg", "b_arg"),
    ("te_pa_osa_fx_kill", "b_effect"),
    ("te_pa_osa_fx_law", "b_law"),
    ("te_pa_orgv_fx_arg", "c_arg"),
    ("te_pa_orgv_fx_removal", "c_removal"),
    ("te_pa_org_victim_line", "c_line"),
    ("te_pa_org_accepted_line", "c_line"),
    ("te_pa_org.99", "b_effect"),
    # the review's evasions
    ("te_ev_bad_effect", "a_literal"),          # a helper named by `$WHO$`, its argument put in
    ("te_ev_bad_effect", "b_arg"),
    ("te_ev_other.1", "a_literal"),             # an event of another namespace a verb fires
    ("te_ev_other.1", "c_arg"),
    ("te_ev_other.1", "c_removal"),
    ("te_pa_osa_ev_homeland", "b_arg"),         # states selected by the movement's homeland
    ("te_pa_osa_ev_share", "b_arg"),            # states selected by the movement's people's share
    ("te_pa_orgv_ev_not_own", "c_arg"),         # a removal naming a people not the iterated pop's
    ("te_pa_orgv_ev_under_not", "c_arg"),       # the acceptance test under a NOT
    ("te_pa_orgv_ev_under_not", "c_removal"),
    ("te_pa_orgv_ev_or", "c_removal"),          # the acceptance test OR'd with a culture
    ("te_pa_osa_ev_pop_store", "b_arg"),        # a culture stored in a pop iterator, used by a state action
    ("te_pa_org_ev_after_brace", "a_literal"),  # a definition after a stray closing brace
    ("te_pa_org_ev_switch", "a_key"),           # a switch's case keyed by a culture
    ("te_pa_osa_ev_param", "b_arg"),            # a parameter not named CULTURE ...
    ("on_monthly_pulse_country", "a_call"),     # ... handed a culture by a caller outside the reach
    ("te_pa_osa_ev_expel", "b_arg"),            # a state action selecting pops by acceptance
    ("te_pa_osa_ev_expel", "b_effect"),
    ("te_pa_orgv_ev_movement", "c_arg"),        # the movement's people radicalized from a verb, not the pop's own
    ("te_pa_orgv_ev_twice", "a_literal"),       # the first of two copies, the one the engine keeps
    ("te_pa_orgv_ev_injected", "a_literal"),    # an INJECT: of a definition
    ("te_pa_org_ev_effect_arg", "c_arg"),       # an identity argument in an effect that is not a verb
    ("te_pa_orgv_ev_convert", "c_change"),      # a conversion
    ("te_pa_orgv_ev_saved_target", "c_select"), # victims selected by a people held in a saved scope
    ("te_pa_org_ev_quoted", "a_literal"),       # a literal inside a quoted string
    ("te_pa_org_ev_button", "b_arg"),           # a scripted GUI not named te_pa_osa_
    # A1b's review (PR #2255): an AI government's posture, the counterpart of the page's posture buttons, outside the AI
    # quarter (te_pa_ma_turn calls it), is a state action too
    ("te_pa_org_ai_posture", "b_arg"),
}

# A line computed rather than written (its figure could not be read), and a line defined twice, the second within
# bounds.
LINES_HIDDEN = {
    "common/script_values/fx_lines.txt": """
te_pa_org_victim_line = { value = 30 add = 25 }
""",
    "common/script_values/fx_lines_b.txt": """
te_pa_org_accepted_line = 70
te_pa_org_accepted_line = 80
""",
}

ALLOWED = {
    "common/scripted_effects/ok_effects.txt": """
te_pa_org_ok_read = {
	if = {
		limit = { var:te_pa_exec ?= { culture ?= { is_primary_culture_of = scope:te_pa_home } } }
		set_variable = { name = te_pa_org_ok value = 1 }
	}
}
te_pa_org_ok_pop = { owner = { every_scope_pop = { culture = { save_scope_as = te_pa_org_ok_c } } } }
te_pa_orgv_ok_select = {
	owner = {
		every_scope_pop = {
			limit = { pop_acceptance < te_pa_org_victim_line }
			owner = { add_radicals = { value = 0.1 culture = prev.culture } }
		}
		every_scope_pop = {
			limit = { pop_acceptance >= te_pa_org_accepted_line }
			save_scope_as = te_pa_org_ok_victim
			state = { add_loyalists_in_state = { value = 0.1 religion = scope:te_pa_org_ok_victim.religion } }
		}
		every_scope_pop = {
			limit = {
				AND = { pop_acceptance <= te_pa_org_victim_line }
				culture = scope:te_pa_org_mv.culture
			}
			if = {
				limit = { is_employed = yes }
				state = { kill_population_in_state = { value = 10 culture = prev.culture } }
			}
		}
	}
}
te_pa_osa_ok_general = { every_scope_state = { add_radicals_in_state = { value = 0.05 } } }
te_pa_osa_ok_law = { activate_law = law_type:law_outlawed_dissent }
te_pa_firm_outside = { set_variable = { name = te_pa_x value = cu:british } }
""",
    "common/scripted_triggers/ok_triggers.txt": """
te_pa_org_ok_trigger = { owner = { any_scope_state = { state_cultural_acceptance = { target = scope:te_pa_org_mv.culture value < 40 } } } }
""",
    "common/script_values/ok_values.txt": """
te_pa_org_victim_line = 40
te_pa_org_accepted_line = 80
""",
}


def tree(files: dict) -> tempfile.TemporaryDirectory:
    tmp = tempfile.TemporaryDirectory()
    for rel, text in files.items():
        path = Path(tmp.name) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("﻿" + text, encoding="utf-8")
    return tmp


def flags_of(files: dict) -> set:
    with tree(files) as root:
        result = audit_mod.audit(mod_path=root, vanilla_dir=str(VANILLA))
    return {(f.definition, f.rule) for f in result.flags}


class ForbiddenFormsTest(unittest.TestCase):
    def test_each_forbidden_form_fails(self):
        self.assertEqual(flags_of(FORBIDDEN), EXPECTED)

    def test_the_strict_run_fails_on_them(self):
        with tree(FORBIDDEN) as root:
            result = audit_mod.audit(mod_path=root, vanilla_dir=str(VANILLA))
        self.assertTrue(result.failed)
        self.assertEqual(result.exemptions, [], "no comment suppresses a flag")


class HiddenLinesTest(unittest.TestCase):
    def test_a_computed_line_and_each_copy_of_a_line_are_read(self):
        self.assertEqual(flags_of(LINES_HIDDEN), {("te_pa_org_victim_line", "c_line"),
                                                  ("te_pa_org_accepted_line", "c_line")})


class AllowedFormsTest(unittest.TestCase):
    def test_each_allowed_form_passes(self):
        self.assertEqual(flags_of(ALLOWED), set())

    def test_a_definition_outside_the_organizations_is_not_read(self):
        """te_pa_firm_outside holds a literal but no organization's definition reaches it."""
        self.assertNotIn("te_pa_firm_outside", {d for d, _r in flags_of(ALLOWED)})


class RepositoryTest(unittest.TestCase):
    def test_the_repository_passes(self):
        start = time.process_time()
        result = audit_mod.audit(mod_path=str(ROOT), vanilla_dir=str(VANILLA))
        took = time.process_time() - start
        self.assertEqual([(f.file, f.line, f.rule, f.message) for f in result.flags], [])
        self.assertGreater(result.roots, 50, "the organizations' and the movement actors' definitions are its roots")
        self.assertGreater(result.definitions_read, result.roots)
        self.assertLess(took, 60, "CPU seconds for a full scan")


class RegistryTest(unittest.TestCase):
    def test_registered_as_the_design_says(self):
        entry = next(a for a in audit_registry.AUDITS if a.name == "pa_identity_audit")
        self.assertEqual(entry.ci, audit_registry.STRICT)
        self.assertIsNone(entry.where, "no comment suppresses it")
        self.assertTrue(entry.post_load)
        self.assertIn("Organizations' verbs may select by acceptance status; nothing may select by a named culture "
                      "or religion", entry.catches)
        self.assertIn("Organizations' verbs may select by acceptance status; nothing may select by a named culture "
                      "or religion", audit_mod.__doc__)


if __name__ == "__main__":
    unittest.main()
