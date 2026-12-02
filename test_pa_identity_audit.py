"""pa_identity_audit: the organizations' identity bar (the organizations design § 13.4).

The owner, 2026-12-01: "is this action targeting the organization or the kind of people? If the former, it is okay
(even if tyrannical - it is good to have 'bad guys'), but let's avoid the latter except in mild or general forms."

Pinned (#2262's review added the entities an action starts, laws' script, the snapshot's gaps, a named trait or
country, what chooses a deed's people, and the organizations' own effects held to rule (c); and the next slices' forms
that must pass: § 13.3's deed, § 13.4 (d)'s reads, the slot key, slice A2's verbs): the audit fails a fixture of each
forbidden form (a named culture or religion, a culture or religion
parameter, a stored identity; in a state action an identity argument, a move, kill or conversion of pops, a change of
a citizenship law; in a verb an identity argument or a removal outside the acceptance lines, and lines past their
bounds), reached through a helper or an event as well as at a root, and each evasion of the first version its review
found (PR #2249); it passes a fixture of each allowed form (a read in a trigger, an identity from the iterated pop in
the engine's own scopes, a verb's selection by acceptance, a state action's general form, the lines at their bounds)
and of each form the over-firing battery of 2026-12-02 found it wrongly flagged; a state action may read its own
organization's people for its availability or price (the owner's decision of 2026-12-02), each allowed form passing and
its nearest neighbour (the read in the effect, a price also read as a size, a named people, another's people) failing,
and each evasion of that rule its review found (#2277: a read made in a target's scope, a gate that saves what it found,
an AI branch whose helper does more than act, an anchor filled from what is not the organization, a price paid to
another, a reward) failing, the forms on the line failing closed and a builder's uses passing; the reviewed list (OWNER_ALLOWED, the owner's word of 2026-12-02) lets only a whole, live entry through; the repository
passes; and its registry entry takes no comment and fails CI.

Run: .venv/bin/python -m pytest test_pa_identity_audit.py -q
"""

import functools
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
    # The modifiers the evasions above add: general, so that each fixture is flagged for its own form only (a name no
    # static modifier has fails closed since #2258).
    "common/static_modifiers/fx_modifiers.txt": """
te_ev_curfew = { icon = gfx/x.dds state_construction_mult = -0.1 }
te_ev_purge = { icon = gfx/x.dds state_construction_mult = -0.2 }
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
				is_pop_type = laborers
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


# #2258's two holes: a call into vanilla, and what a modifier does. Each case here passed the audit before #2258 (the
# walk stopped at a vanilla name, and an added modifier was not read). The vanilla helpers are vanilla's own, from the
# committed snapshot: add_large_indian_radicals and add_small_european_radicals radicalize every culture of a heritage
# group (`every_scope_culture`, `has_discrimination_trait_group`, `culture = prev`); on_wargoal_enforced_ezo_republic_effect
# calls country_ezo_set_up_as_colony, which starts a mass migration of `cu:japanese`; free_from_exile_effect calls
# character_carlist_or_legitimist_switch_effect, which tests `country_has_primary_culture = cu:spanish`;
# modifier_grunderkrach_blame_minorities raises radicalism by acceptance status.
HOLES = {
    "common/scripted_effects/vx_effects.txt": """
te_pa_osa_vx_helper = { add_large_indian_radicals = yes }
te_pa_orgv_vx_helper = { add_small_european_radicals = yes }
te_pa_osa_vx_deep = { te_pa_vx_mid = yes }
te_pa_vx_mid = { on_wargoal_enforced_ezo_republic_effect = yes }
te_pa_org_vx_named = { free_from_exile_effect = yes }
te_pa_osa_vx_event = { trigger_event = { id = acceptance_events.1 days = 30 } }
te_pa_orgv_vx_dispatch = { te_pa_vx_do = { DO = te_pa_vx_nowhere } }
te_pa_vx_do = { $DO$ = yes }
te_pa_osa_mx_accept = { add_modifier = { name = te_pa_mx_accept months = 12 } }
te_pa_orgv_mx_blame = { owner = { every_scope_state = { add_modifier = { name = modifier_grunderkrach_blame_minorities years = 2 } } } }
te_pa_osa_mx_deep = { te_pa_mx_step = yes }
te_pa_mx_step = { te_pa_mx_add = { WHICH = te_pa_mx_assimilate } }
te_pa_mx_add = { add_modifier = { name = $WHICH$ } }
te_pa_osa_mx_pattern = { add_modifier = { name = te_pa_mx_$LEVEL$_mood } }
te_pa_osa_mx_outside = { add_modifier = { name = $MOD$ months = 6 } }
te_pa_orgv_mx_effect = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } owner = { add_culture_acceptance_modifier = { culture = prev.culture name = te_pa_mx_general } } } } }
te_pa_osa_mx_enact = { add_enactment_modifier = { name = te_pa_mx_enact } }
te_pa_osa_mx_missing = { add_modifier = { name = te_pa_mx_nowhere } }
te_pa_osa_lx_caste = { activate_law = law_type:law_hindu_caste_enforced }
te_pa_osa_lx_slavery = { start_enactment = law_type:law_slave_trade }
te_pa_osa_lx_scope = { activate_law = scope:te_pa_lx_law }
te_pa_osa_lx_copy = { copy_laws = scope:te_pa_lx_country }
""",
    "common/static_modifiers/mx_modifiers.txt": """
te_pa_mx_accept = { icon = gfx/x.dds country_acceptance_shared_heritage_trait_add = -10 }
te_pa_mx_assimilate = { icon = gfx/x.dds state_assimilation_mult = 0.5 }
te_pa_mx_calm_mood = { icon = gfx/x.dds state_construction_mult = 0.1 }
te_pa_mx_angry_mood = { icon = gfx/x.dds state_radicalism_increases_open_prejudice_mult = 0.2 }
te_pa_mx_general = { icon = gfx/x.dds country_legitimacy_base_add = -1 }
te_pa_mx_enact = { icon = gfx/x.dds country_enactment_success_chance_law_multicultural_add = 0.1 }
te_pa_mx_handed = { icon = gfx/x.dds country_primary_culture_fervor_from_laws_add = 1 }
""",
    # a modifier's name handed to a state action from outside the organizations' script
    "common/on_actions/mx_on_actions.txt": """
on_monthly_pulse_country = { effect = { te_pa_osa_mx_outside = { MOD = te_pa_mx_handed } } }
""",
}

EXPECTED_HOLES = {
    # 1. vanilla helpers: each flag at the mod's call site
    ("te_pa_osa_vx_helper", "b_arg"),         # a state action calls a vanilla helper that selects by heritage
    ("te_pa_osa_vx_helper", "a_key"),         # ... a heritage group named (`heritage_group_south_asian`, #2262)
    ("te_pa_orgv_vx_helper", "c_arg"),        # a verb calls one: `culture = prev`, not the iterated pop's
    ("te_pa_orgv_vx_helper", "a_key"),
    ("te_pa_orgv_vx_helper", "c_select"),     # ... its radicals chosen by the heritage group
    ("te_pa_vx_mid", "a_literal"),            # vanilla two calls deep: a mass migration of cu:japanese ...
    ("te_pa_vx_mid", "b_arg"),
    ("te_pa_vx_mid", "b_effect"),             # ... and `create_mass_migration` itself
    ("te_pa_org_vx_named", "a_literal"),      # a general effect reaching vanilla's `cu:spanish`, two calls deep
    ("te_pa_osa_vx_event", "v_unresolved"),   # a vanilla event: the snapshot holds none, so it fails closed
    ("te_pa_vx_do", "v_unresolved"),          # a dispatch to a name nothing defines
    # 2. modifiers
    ("te_pa_osa_mx_accept", "b_modifier"),    # acceptance by heritage
    ("te_pa_orgv_mx_blame", "c_modifier"),    # vanilla's modifier: radicalism by acceptance status, from a verb
    ("te_pa_mx_add", "b_modifier"),           # a helper two calls deep, the name its caller's argument
    ("te_pa_osa_mx_pattern", "b_modifier"),   # a name built from a parameter: one of the names it can be acts by kind
    ("te_pa_osa_mx_outside", "b_modifier"),   # the name handed in by an on-action
    ("te_pa_orgv_mx_effect", "c_modifier"),   # a culture's acceptance modifier, even for the iterated pop's own
    ("te_pa_osa_mx_enact", "b_modifier"),     # an enactment modifier for a citizenship law
    ("te_pa_osa_mx_missing", "m_unresolved"),  # a name no static modifier has
    # the law groups beyond citizenship and church and state
    ("te_pa_osa_lx_caste", "b_law"),          # caste hegemony, from its laws' modifiers
    ("te_pa_osa_lx_slavery", "b_law"),        # slavery, by hand
    ("te_pa_osa_lx_scope", "b_law"),          # a law the audit cannot read
    ("te_pa_osa_lx_copy", "b_law"),           # copy_laws
}

HOLES_ALLOWED = {
    "common/scripted_effects/vok_effects.txt": """
te_pa_osa_vok_general = { owner = { every_scope_state = { add_modifier = { name = te_pa_vok_curfew months = normal_modifier_time } } } }
te_pa_osa_vok_vanilla_mod = { random_scope_state = { add_modifier = { name = modifier_call_of_the_frontier years = 1 } } }
te_pa_osa_vok_helper = { je_strike_cleanup = yes }
te_pa_osa_vok_trigger = { if = { limit = { ai_state_ambition_claim = yes } add_modifier = { name = te_pa_vok_curfew } } }
te_pa_orgv_vok_movement = { add_modifier = { name = te_pa_vok_rally } }
te_pa_osa_vok_param = { te_pa_vok_add = { WHICH = te_pa_vok_curfew } }
te_pa_vok_add = { add_modifier = { name = $WHICH$ days = 30 } }
te_pa_osa_vok_pattern = { add_modifier = { name = te_pa_vok_$LEVEL$_ig } }
te_pa_osa_vok_dispatch = { te_pa_vok_do = { DO = je_strike_cleanup } te_pa_vok_do = { DO = abandon_revolution } }
te_pa_vok_do = { $DO$ = yes }
te_pa_osa_vok_law = { activate_law = law_type:law_censorship }
te_pa_osa_vok_farm = { if = { limit = { var:te_pa_vok_agriculture > 0 } add_modifier = { name = te_pa_vok_curfew } } }
""",
    "common/scripted_triggers/vok_triggers.txt": """
te_pa_org_vok_read = { ai_state_ambition_homeland = yes }
""",
    "common/static_modifiers/vok_modifiers.txt": """
te_pa_vok_curfew = { icon = gfx/x.dds state_construction_mult = -0.1 state_migration_pull_mult = -0.2 }
te_pa_vok_rally = { icon = gfx/x.dds political_movement_pop_attraction_mult = 0.1 political_movement_radicalism_add = 0.05 }
te_pa_vok_low_ig = { icon = gfx/x.dds interest_group_approval_add = -1 }
te_pa_vok_high_ig = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
}

# #2262's break-it review: what still passed the audit at the PR's head (each checked by running that version on the
# tree; only the two slot-key fixtures were flagged there, for any store at all, and the `switch`, for its case read
# as a change of scope). An act inside an entity the action starts (a journal entry's `immediate` and
# `modifiers_while_active`, a decree, a trait, an amendment, an interest group's trait, a building's methods); a law
# whose `on_activate` acts by kind in a group no hand list names; a vanilla helper the snapshot lacks; a state action
# as a button or decision; a heritage group or a country naming a people; a deed's victims narrowed by a people (the
# movement's own, a religion, through an `else`, a `random_list` branch, a `switch`, a scripted trigger, the state's
# homeland); enslaving, re-ranking acceptance and a mass migration from a verb; an assassination by
# culture; a people held in a variable; and the organizations' own effects that are not verbs (a stage's change, a
# journal entry, taking power) held to rule (c).
REVIEW = {
    "common/scripted_effects/rv_effects.txt": """
te_pa_osa_rv_je = { add_journal_entry = { type = je_te_rv_crackdown } }
te_pa_osa_rv_je_mods = { add_journal_entry = { type = je_te_rv_quiet } }
te_pa_osa_rv_je_scope = { add_journal_entry = { type = scope:te_rv_je } }
te_pa_osa_rv_decree = { random_scope_state = { add_decree = decree_promote_national_values } }
te_pa_osa_rv_trait = { scope:te_pa_org_leader = { add_trait = bigoted } }
te_pa_osa_rv_amendment = { add_amendment = { type = amendment_nativist_labour_market } }
te_pa_osa_rv_ig_trait = { ig:ig_devout = { set_ig_trait = ig_trait:ig_trait_xenophobia } }
te_pa_osa_rv_building = { random_scope_state = { create_building = { building = building_cossack_host level = 1 } } }
te_pa_osa_rv_decree_missing = { random_scope_state = { add_decree = decree_te_rv_nowhere } }
te_pa_osa_rv_law_script = { activate_law = law_type:law_te_rv_order }
te_pa_osa_rv_unknown = { some_vanilla_helper_the_snapshot_lacks = yes }
te_pa_orgv_rv_trait = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line culture = { has_discrimination_trait_group = heritage_group_east_asian } } state = { kill_population_percent_in_state = { percent = 0.005 culture = prev.culture } } } } }
te_pa_orgv_rv_country = { owner = { every_scope_pop = { limit = { is_primary_culture_of = c:JAP } add_radicals = { value = 0.2 } } } }
te_pa_orgv_rv_own_movement = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line culture = scope:te_pa_org_mv.culture } state = { kill_population_in_state = { value = 10 culture = prev.culture } } } } }
te_pa_orgv_rv_not_state_religion = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } if = { limit = { religion = owner.religion } } else = { state = { kill_population_percent_in_state = { percent = 0.01 culture = prev.culture } } } } } }
te_pa_orgv_rv_hidden_trigger = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line te_pa_rv_outsider = yes } move_partial_pop = { state = scope:te_rv_s value = 0.03 } } } }
te_pa_orgv_rv_state_by_homeland = { owner = { every_scope_state = { limit = { is_homeland = scope:te_pa_org_mv.culture } every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } state = { kill_population_percent_in_state = { percent = 0.01 culture = prev.culture } } } } } }
te_pa_orgv_rv_enslave = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } change_poptype = pop_type:slaves } } }
te_pa_orgv_rv_acceptance = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } state = { add_acceptance = { target = prev.culture value = -10 } } } } }
te_pa_orgv_rv_migration = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } state = { create_mass_migration = { origin = root.owner culture = prev.culture } } } } }
te_pa_orgv_rv_assassin = { owner = { random_scope_character = { limit = { NOT = { culture = scope:te_pa_org_mv.culture } } kill_character = yes } } }
te_pa_orgv_rv_var_people = { owner = { random_scope_state = { limit = { is_homeland = owner.var:te_rv_people } add_modifier = { name = te_rv_general } } } }
te_pa_org_rv_stage_kill = { owner = { random_scope_state = { kill_population_percent_in_state = { percent = 0.01 } } } }
te_pa_org_rv_stage_convert = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } change_pop_culture = { target = owner.primary_culture value = 0.2 } } } }
te_pa_org_rv_stage_modifier = { owner = { add_modifier = { name = te_rv_accept } } }
te_pa_org_rv_take_power = { owner = { activate_law = law_type:law_ethnostate } }
te_pa_org_rv_slot_wrong = { owner = { set_variable = { name = te_rv_target_who value = scope:te_pa_org_mv.culture } } }
te_pa_org_rv_slot_from_pop = { owner = { random_scope_pop = { limit = { pop_acceptance < 20 } save_scope_as = te_rv_p } set_variable = { name = te_pa_mai1_who value = scope:te_rv_p.culture } } }
te_pa_orgv_rv_branch = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } random_list = { 100 = { trigger = { NOT = { religion = scope:te_pa_org_mv.religion } } state = { kill_population_percent_in_state = { percent = 0.01 culture = prev.culture } } } 1 = { } } } } }
te_pa_orgv_rv_switch = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } switch = { trigger = has_pop_religion scope:te_rv_faith = { state = { kill_population_percent_in_state = { percent = 0.01 culture = prev.culture } } } } } } }
""",
    "common/scripted_triggers/rv_triggers.txt": "te_pa_rv_outsider = { NOT = { religion = scope:te_pa_org_mv.religion } }\n",
    "common/journal_entries/rv_journal.txt": """
je_te_rv_crackdown = { immediate = { owner = { every_scope_state = { limit = { culture_percent_state = { target = scope:te_pa_org_mv.culture value > 0.2 } } add_modifier = { name = te_rv_general } } } } }
je_te_rv_quiet = { modifiers_while_active = { te_rv_accept } on_monthly_pulse = { random_events = { 10 = acceptance_events.1 } } }
te_pa_org_rv_campaign_je = { immediate = { random_scope_state = { kill_population_percent_in_state = { percent = 0.01 } } } }
""",
    "common/laws/rv_laws.txt": "law_te_rv_order = { group = lawgroup_te_rv_order on_activate = { every_scope_pop = { limit = { pop_acceptance < 20 } change_poptype = pop_type:slaves } } }\n",
    "common/scripted_buttons/rv_buttons.txt": "te_pa_osa_rv_button = { effect = { every_scope_state = { limit = { is_homeland = scope:te_pa_org_mv.culture } add_modifier = { name = te_rv_general } } } }\n",
    "common/decisions/rv_decisions.txt": "te_pa_osa_rv_decision = { effect = { every_scope_state = { limit = { is_homeland = scope:te_pa_org_mv.culture } add_modifier = { name = te_rv_general } } } }\n",
    "common/static_modifiers/rv_modifiers.txt": "te_rv_general = { icon = gfx/x.dds state_construction_mult = -0.1 }\nte_rv_accept = { icon = gfx/x.dds country_acceptance_shared_heritage_trait_add = -10 }\n",
    "common/script_values/rv_values.txt": "te_pa_org_victim_line = 40\nte_pa_org_accepted_line = 80\n",
}

EXPECTED_REVIEW = {
    ("journal_entries:je_te_rv_crackdown", "b_arg"),      # a journal entry's `immediate`, started by a state action
    ("journal_entries:je_te_rv_quiet", "b_modifier"),     # ... its `modifiers_while_active`
    ("journal_entries:je_te_rv_quiet", "v_unresolved"),   # ... its pulse's vanilla event
    ("te_pa_osa_rv_je_scope", "v_unresolved"),            # a journal entry named through a scope
    ("te_pa_osa_rv_decree", "b_modifier"),                # vanilla's Promote National Values: assimilation
    ("te_pa_osa_rv_trait", "b_modifier"),                 # `bigoted`: radicalism by acceptance status
    ("te_pa_osa_rv_amendment", "b_modifier"),             # wages by acceptance status
    ("te_pa_osa_rv_ig_trait", "b_modifier"),              # xenophobia
    ("te_pa_osa_rv_building", "b_modifier"),              # a building whose methods act by status
    ("te_pa_osa_rv_decree_missing", "v_unresolved"),      # a decree nothing defines
    ("te_pa_osa_rv_law_script", "b_law"),                 # a law whose `on_activate` enslaves by acceptance
    ("te_pa_osa_rv_unknown", "v_unresolved"),             # a call the snapshot and the engine lack
    ("te_pa_osa_rv_button", "b_arg"),                     # a scripted button under the prefix
    ("te_pa_osa_rv_decision", "b_arg"),                   # a decision under the prefix
    ("te_pa_orgv_rv_trait", "a_key"),                     # a heritage group named
    ("te_pa_orgv_rv_trait", "c_select"),                  # ... narrowing the victims
    ("te_pa_orgv_rv_country", "a_country"),               # a people named through a country
    ("te_pa_orgv_rv_own_movement", "c_select"),           # victims narrowed to the movement's own people
    ("te_pa_orgv_rv_not_state_religion", "c_select"),     # ... to all but the state religion, through an `else`
    ("te_pa_orgv_rv_hidden_trigger", "c_select"),         # ... through a scripted trigger
    ("te_pa_orgv_rv_state_by_homeland", "c_select"),      # the deed's state chosen by a people's homeland
    ("te_pa_orgv_rv_enslave", "c_change"),                # enslaving the victims
    ("te_pa_orgv_rv_acceptance", "c_change"),             # one culture's acceptance moved
    ("te_pa_orgv_rv_migration", "c_removal"),             # a mass migration moves a culture whatever its standing
    ("te_pa_orgv_rv_assassin", "c_select"),               # a character killed by culture
    ("te_pa_orgv_rv_var_people", "c_select"),             # a people held in a variable on the country
    ("te_pa_org_rv_campaign_je", "c_removal"),            # a journal entry under the prefix, held to (c)
    ("te_pa_org_rv_stage_kill", "c_removal"),             # the organizations' other effects held to (c)
    ("te_pa_org_rv_stage_convert", "c_change"),
    ("te_pa_org_rv_stage_modifier", "c_modifier"),
    ("te_pa_org_rv_take_power", "c_law"),
    ("te_pa_org_rv_slot_wrong", "a_stored"),              # the movement's culture stored under another name
    ("te_pa_org_rv_slot_from_pop", "a_stored"),           # the slot key stored from a pop's culture
    ("te_pa_orgv_rv_branch", "c_select"),                 # a `random_list` branch's `trigger` narrowing the victims
    ("te_pa_orgv_rv_switch", "c_select"),                 # a `switch` on the pop's religion
}

REVIEW_ALLOWED = {
    # The design's § 13.3 deed as it describes it: the state and the victims by standing, each pop's own culture and
    # religion, a pair handled once, flight to the largest country whose primary cultures include the pop's culture,
    # kin countries stored as countries; D3 and D4 by standing; the verdict's remainder (§ 21.19) from a general effect
    "common/scripted_effects/rok_effects.txt": """
te_pa_orgv_rok_deed = {
	owner = {
		ordered_scope_state = {
			limit = { is_incorporated = yes NOT = { has_variable = te_pa_s_protect } }
			order_by = te_pa_org_rok_victims_in_state
			save_scope_as = te_pa_deed_state
		}
	}
	scope:te_pa_deed_state = {
		every_scope_pop = {
			limit = { pop_acceptance < te_pa_org_victim_line }
			save_scope_as = te_pa_v
			if = {
				limit = { NOT = { te_pa_org_rok_pair_seen = yes } }
				state = {
					kill_population_percent_in_state = { percent = 0.005 culture = scope:te_pa_v.culture religion = scope:te_pa_v.religion }
					add_radicals_in_state = { value = 0.2 culture = scope:te_pa_v.culture religion = scope:te_pa_v.religion }
				}
				add_to_temporary_list = te_pa_pairs
			}
			ordered_country = {
				limit = { country_has_primary_culture = prev.culture }
				order_by = gdp
				save_scope_as = te_pa_dest
				root.owner = { add_to_variable_list = { name = te_pa_c_deed_kin target = prev } }
			}
			if = {
				limit = { exists = scope:te_pa_dest }
				move_partial_pop = { state = scope:te_pa_dest.capital value = 0.03 }
			}
		}
		every_scope_pop = {
			limit = { pop_acceptance >= te_pa_org_accepted_line }
			state = { add_radicals_in_state = { value = 0.05 culture = prev.culture religion = prev.religion } }
		}
		add_modifier = { name = te_pa_rok_unrest months = 30 }
	}
}
te_pa_org_rok_verdict = {
	every_scope_state = {
		limit = { NOT = { this = scope:te_pa_deed_state } }
		every_scope_pop = {
			limit = { pop_acceptance < te_pa_org_victim_line }
			state = { add_radicals_in_state = { value = 0.1 culture = prev.culture religion = prev.religion } }
		}
	}
	add_modifier = { name = te_pa_rok_blame years = 5 }
}
te_pa_org_rok_slot = { owner = { set_variable = { name = te_pa_mai1_who value = scope:te_pa_org_mv.culture } } }
te_pa_org_rok_slot_n = { owner = { set_variable = { name = te_pa_mai$N$_who value = scope:te_pa_org_mv.religion } } }
te_pa_org_rok_slot_call = { te_pa_org_rok_slot_n = { N = 2 } }
te_pa_org_rok_attach = { if = { limit = { culture ?= { this = prev.owner.var:te_pa_mai1_who } } set_variable = { name = te_pa_rok_x value = 1 } } }
te_pa_orgv_rok_strike = { scope:te_pa_org_firm = { random_scope_building = { limit = { is_building_type = building_textile_mills } state = { add_modifier = { name = te_pa_rok_strike months = 6 } } } } te_pa_rok_stand = { V = -5 } }
te_pa_rok_stand = { scope:te_pa_org_firm = { change_variable = { name = te_pa_rok_stand add = $V$ } } }
te_pa_orgv_rok_disobey = { owner = { random_scope_state = { limit = { is_homeland = scope:te_pa_org_mv.culture } add_modifier = { name = te_pa_rok_disobey years = 1 } } } }
te_pa_orgv_rok_parallel = { owner = { ordered_scope_state = { limit = { is_homeland = var:te_pa_mai1_who } order_by = turmoil add_modifier = { name = te_pa_rok_disobey years = 2 } } } }
te_pa_orgv_rok_homeland_radicals = { owner = { random_scope_state = { limit = { is_homeland = scope:te_pa_org_mv.culture } add_radicals_in_state = { value = 0.05 } } } }
te_pa_orgv_rok_assassin = { owner = { random_scope_character = { limit = { is_interest_group_leader = yes } kill_character = yes } } }
te_pa_osa_rok_decree = { random_scope_state = { add_decree = decree_emergency_relief } }
te_pa_osa_rok_trait = { scope:te_pa_org_leader = { add_trait = wounded } }
te_pa_osa_rok_free = { owner = { every_scope_pop = { limit = { is_pop_type = slaves } change_poptype = pop_type:laborers } } }
te_pa_orgv_rok_branch = { owner = { every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } random_list = { 20 = { state = { kill_population_percent_in_state = { percent = 0.01 culture = prev.culture } } } 80 = { } } switch = { trigger = is_pop_type laborers = { state = { add_radicals_in_state = { value = 0.1 culture = prev.culture } } } } } } }
""",
    "common/scripted_triggers/rok_triggers.txt": """
te_pa_org_rok_pair_seen = { any_in_list = { list = te_pa_pairs culture = scope:te_pa_v.culture religion = scope:te_pa_v.religion } }
""",
    "common/script_values/rok_values.txt": """
te_pa_org_victim_line = 40
te_pa_org_accepted_line = 80
te_pa_org_rok_victims_in_state = { value = 0 every_scope_pop = { limit = { pop_acceptance < te_pa_org_victim_line } add = this.size } }
te_pa_org_rok_concession_term = { value = 0 if = { limit = { is_homeland = scope:te_pa_org_mv.culture } add = 10 } }
te_pa_org_rok_autonomy = { value = 0 if = { limit = { owner = { any_scope_state = { state_cultural_acceptance = { target = scope:te_pa_org_mv.culture value < 40 } } } } add = 50 } }
""",
    "common/static_modifiers/rok_modifiers.txt": """
te_pa_rok_unrest = { icon = gfx/x.dds state_construction_mult = -0.25 state_migration_pull_mult = -0.5 building_throughput_add = -0.05 }
te_pa_rok_blame = { icon = gfx/x.dds country_legitimacy_base_add = -10 }
te_pa_rok_strike = { icon = gfx/x.dds building_throughput_add = -0.05 }
te_pa_rok_disobey = { icon = gfx/x.dds state_tax_collection_mult = -0.15 }
""",
}


# The over-firing check of 2026-12-02 (the owner: "does it now over-fire? I.e. if you have it run 20 legitimate cases,
# does it flag any?"): of 40 legitimate cases of slices A2b to E laid on the organizations' script, three flagged, each
# the audit's fault; their forms pass now. A display copy of the organization's people for a ledger line's and a row's
# text (§ 21.13), written from a state action's line; a journal entry's, a button's and an event's own fields
# (`can_revolution_inherit = yes`, `complete = { NOT = { ... } }`, `is_valid = { OR = { ... } }`,
# `show_as_unavailable = { NOT = { ... } }`), which the fail-closed check read as calls of helpers nothing defines.
LEGIT = {
    "common/scripted_effects/lg_effects.txt": """
te_pa_osa_lg_ban = { save_scope_as = te_pa_act_firm te_pa_lg_ledger_line = yes te_pa_lg_row = yes }
te_pa_lg_ledger_line = {
	save_scope_as = te_pa_l_actor
	owner = {
		if = {
			limit = { scope:te_pa_l_actor = { has_variable = te_pa_org_slot } }
			set_variable = { name = te_pa_l_who value = scope:te_pa_l_actor.culture }
		}
	}
}
te_pa_lg_row = {
	owner = { set_variable = { name = te_pa_r_who value = var:te_pa_mai1_who } }
	if = { limit = { has_variable = te_pa_r_who } remove_variable = te_pa_r_who }
}
""",
    "common/journal_entries/lg_journal.txt": """
te_pa_org_lg_je = {
	icon = "gfx/interface/icons/event_icons/event_military.dds"
	group = je_group_internal_affairs
	is_shown_when_inactive = { always = yes }
	possible = { always = yes }
	complete = { NOT = { has_variable = te_pa_lg_armed } }
	invalid = { OR = { has_variable = te_pa_lg_off is_ai = yes } }
	can_revolution_inherit = yes
	can_deactivate = yes
	should_be_pinned_by_default = yes
	transferable = no
	weight = 100
}
""",
    "common/scripted_guis/lg_guis.txt": """
te_pa_osa_lg_sgui = {
	scope = country
	is_shown = { NOT = { has_variable = te_pa_lg_off } }
	is_valid = { OR = { has_variable = te_pa_lg_armed is_ai = no } }
	effect = { set_variable = te_pa_lg_done }
}
""",
    "events/lg_events.txt": """
namespace = te_pa_org
te_pa_org.940 = {
	type = country_event
	placement = root
	title = te_pa_org.940.t
	desc = te_pa_org.940.d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3
	cooldown = { months = 1 }
	trigger = { NOT = { has_variable = te_pa_lg_off } }
	option = {
		name = te_pa_org.940.a
		show_as_unavailable = { NOT = { has_variable = te_pa_lg_armed } }
		highlighted_option = yes
		set_variable = te_pa_lg_done
		ai_chance = { base = 1 }
	}
}
""",
}
# ... and what stays caught beside them: a display copy read by script, directly or by a helper handed its name; a
# helper nothing defines, called inside a journal entry's field or an event's option, plainly or with an argument.
LEGIT_LIMITS = {
    "common/scripted_effects/ll_effects.txt": """
te_pa_orgv_ll_read = { owner = { random_scope_state = { limit = { is_homeland = owner.var:te_pa_l_who } add_modifier = { name = te_pa_ll_mod years = 1 } } } }
te_pa_orgv_ll_copy = { te_pa_ll_copy_from = { FROM = te_pa_r_who } }
te_pa_ll_copy_from = { set_variable = { name = te_pa_ll_x value = owner.var:$FROM$ } }
""",
    "common/static_modifiers/ll_modifiers.txt": "te_pa_ll_mod = { icon = gfx/x.dds state_tax_collection_mult = -0.1 }\n",
    "common/journal_entries/ll_journal.txt": """
te_pa_org_ll_je = {
	group = je_group_internal_affairs
	complete = { NOT = { te_pa_ll_missing_trigger = yes } }
}
""",
    "events/ll_events.txt": """
namespace = te_pa_org
te_pa_org.941 = {
	type = country_event
	option = { name = te_pa_org.941.a te_pa_ll_missing_effect = yes te_pa_ll_missing_call = { WHO = 1 } }
}
""",
}
EXPECTED_LEGIT_LIMITS = {
    ("te_pa_orgv_ll_read", "a_display"), ("te_pa_orgv_ll_read", "c_select"),
    ("te_pa_orgv_ll_copy", "a_display"),
    ("te_pa_org_ll_je", "v_unresolved"),
    ("te_pa_org.941", "v_unresolved"),
}

# The availability-and-price rule (the owner, 2026-12-02, asked whether a government action may read an organization's
# own people when deciding only its availability or price, and never whom it affects: "I think this is fair to allow,
# I think."). AVAIL: each allowed form, as a slice C builder would write it (A01 to A13 in its comments); AVAIL_NEAR:
# each one's nearest forbidden neighbour (N01 to N18), and the flags each raises.

# Stubs the fixtures call: a state action, the AI's bookkeeping, the Favor setter, the organization's tests.
AVAIL_STUBS = {
    "common/scripted_effects/av_stubs.txt": """
te_pa_osa_av_terms = { set_variable = te_pa_osa_av_terms_done }
te_pa_org_ai_took = { scope:te_pa_home = { set_variable = { name = te_pa_osa_ai_done value = 1 } } }
te_pa_favor_set = { change_variable = { name = te_pa_favor add = $BY$ } set_variable = { name = te_pa_fv_why value = 1 } }
te_pa_set_posture = { set_variable = { name = te_pa_posture value = $POSTURE$ } }
""",
    "common/scripted_triggers/av_stubs.txt": """
te_pa_osa_is_org = { has_variable = te_pa_init }
te_pa_osa_live = { has_variable = te_pa_init }
te_pa_osa_can_terms = { has_variable = te_pa_init }
""",
    "common/static_modifiers/av_modifiers.txt": """
te_pa_osa_av_ban_auth = { icon = gfx/x.dds country_authority_cost_add = 50 }
te_pa_osa_av_ban_legit = { icon = gfx/x.dds country_legitimacy_base_add = -1 }
te_pa_osa_av_backers = { icon = gfx/x.dds interest_group_approval_add = -1 }
te_pa_osa_av_protected = { icon = gfx/x.dds state_construction_mult = 0.05 }
te_pa_osa_av_unrest = { icon = gfx/x.dds state_construction_mult = -0.1 }
""",
}

AVAIL = {
    **AVAIL_STUBS,
    "common/scripted_effects/av_effects.txt": """
# A01 the Ban's authority surcharge: a cost modifier on the government, its multiplier the price
te_pa_osa_av_ban = {
	save_scope_as = te_pa_act_firm
	set_variable = te_pa_org_banned
	scope:te_pa_home = {
		remove_modifier = te_pa_osa_av_ban_auth
		add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = te_pa_osa_av_majority_mult }
	}
}
# A02 the same price as a ladder of literal multipliers (a timed modifier must not read a saved scope later)
te_pa_osa_av_ban_ladder = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		remove_modifier_if_exists_effect = { MODIFIER = te_pa_osa_av_ban_auth }
		if = {
			limit = { scope:te_pa_act_firm = { te_pa_osa_av_majority = yes } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = 2 }
		}
		else = {
			add_modifier = { name = te_pa_osa_av_ban_auth days = 730 }
		}
	}
}
remove_modifier_if_exists_effect = { remove_modifier = $MODIFIER$ }
# A08 a Favor price, A09 a money price
te_pa_osa_av_request = {
	save_scope_as = te_pa_act_firm
	te_pa_favor_set = { BY = te_pa_osa_av_favor_price WHY = spent }
	scope:te_pa_home = { add_treasury = te_pa_osa_av_money_price }
}
# A10 a price summed over the country's organizations, at the one refresh site
te_pa_osa_av_refresh = {
	remove_modifier = te_pa_osa_av_ban_legit
	add_modifier = { name = te_pa_osa_av_ban_legit multiplier = te_pa_osa_av_bans_weight }
}
te_pa_osa_av_ban_refresh = { scope:te_pa_home = { te_pa_osa_av_refresh = yes } }
# A04 an AI that weighs Offer Terms by the standing of the organization's people; A13 its posture by the same
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	every_political_movement = {
		limit = { te_pa_osa_live = yes }
		te_pa_org_ai_av_armed = yes
		te_pa_org_ai_av_posture = yes
	}
}
te_pa_org_ai_av_armed = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = {
			te_pa_osa_can_terms = yes
			scope:te_pa_home = {
				any_scope_state = { state_cultural_acceptance = { target = scope:te_pa_act_firm.culture value < 40 } }
			}
		}
		te_pa_osa_av_terms = yes
		te_pa_org_ai_took = yes
	}
}
te_pa_org_ai_av_posture = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = { scope:te_pa_home = { religion_percent_country = { target = scope:te_pa_act_firm.religion value > 0.5 } } }
		te_pa_set_posture = { POSTURE = 1 }
	}
	else = {
		te_pa_set_posture = { POSTURE = 0 }
	}
}
""",
    "common/scripted_triggers/av_triggers.txt": """
# A07 a button's helper read only where it decides whether the button shows, a state's region tested inside the
# button's existence test (#2277's review moved the first form, which tested the clicked state, to REVIEW_LINE)
te_pa_osa_av_in_homeland = {
	state_region = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture }
}
te_pa_osa_av_majority = {
	scope:te_pa_home = {
		any_scope_state = {
			state_region = { is_homeland = scope:te_pa_act_firm.culture }
			culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 }
		}
	}
}
""",
    "common/script_values/av_values.txt": """
te_pa_osa_av_majority_mult = {
	value = 1
	if = { limit = { te_pa_osa_av_majority = yes } add = 1 }
}
te_pa_osa_av_favor_price = {
	value = -10
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } add = -10 }
}
te_pa_osa_av_money_price = {
	value = -1000
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } multiply = 2 }
}
te_pa_osa_av_bans_weight = {
	value = 0
	every_political_movement = {
		limit = { te_pa_osa_is_org = yes has_variable = te_pa_org_banned }
		add = 1
		if = { limit = { owner = { culture_percent_country = { target = prev.culture value >= 0.5 } } } add = 1 }
	}
}
""",
    "common/scripted_guis/av_guis.txt": """
# A03 Protect, offered while the organization's people have a homeland state in the country (#2277's review moved the
# first form, offered only in the clicked state where they have one, to REVIEW_LINE)
te_pa_osa_av_protect_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_shown = { any_scope_state = { te_pa_osa_av_in_homeland = yes } }
	is_valid = {
		any_scope_state = { state_region = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } }
	}
	effect = {
		scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_protected days = 730 } }
	}
}
# A12 a button available where a tenth of the country holds the organization's faith (the first form read the clicked
# state's share: REVIEW_LINE)
te_pa_osa_av_faith_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_valid = { religion_percent_country = { target = scope:te_pa_row.var:te_pa_r_firm.religion value >= 0.1 } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_av_ban = yes } } }
}
""",
    "events/av_events.txt": """
namespace = te_pa_org
# A11 an event that fires only where the organization's people have a homeland state; A05 an option shown only where
# its religion is the state religion; A06 the AI's weight by its people's standing
te_pa_org.950 = {
	type = country_event
	placement = root
	title = te_pa_org.950.t
	desc = te_pa_org.950.d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3
	trigger = { any_scope_state = { state_region = { is_homeland = scope:te_pa_org_ev_mv.culture } } }
	immediate = { save_scope_as = te_pa_home }
	option = {
		name = te_pa_org.950.a
		trigger = { country_has_state_religion = scope:te_pa_org_ev_mv.religion }
		show_as_unavailable = { always = yes }
		scope:te_pa_org_ev_mv ?= { te_pa_osa_av_ban = yes te_pa_osa_av_ban_ladder = yes te_pa_osa_av_request = yes te_pa_osa_av_ban_refresh = yes }
		ai_chance = {
			base = 5
			modifier = {
				trigger = { any_scope_state = { state_cultural_acceptance = { target = scope:te_pa_org_ev_mv.culture value < 40 } } }
				add = 10
			}
		}
	}
	option = {
		name = te_pa_org.950.b
		default_option = yes
		ai_chance = { base = 1 }
	}
}
""",
}

# Each allowed form's nearest forbidden neighbour, and the flags it must raise.
AVAIL_NEAR = {
    **AVAIL_STUBS,
    "common/scripted_effects/an_effects.txt": """
remove_modifier_if_exists_effect = { remove_modifier = $MODIFIER$ }
# N01 the price also read as a size: the same value radicalizes
te_pa_osa_an_ban_size = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = te_pa_osa_an_mult_n1 }
		add_radicals = { value = te_pa_osa_an_mult_n1 }
	}
}
# N02 a ladder whose branch does more than charge a price
te_pa_osa_an_ladder = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		if = {
			limit = { scope:te_pa_act_firm = { te_pa_osa_an_majority_n2 = yes } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = 2 }
			add_radicals = { value = 0.05 }
		}
	}
}
# N03 Protect in an effect that picks the homeland states itself
te_pa_osa_an_protect = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		every_scope_state = {
			limit = { state_region = { is_homeland = scope:te_pa_act_firm.culture } }
			add_modifier = { name = te_pa_osa_av_protected days = 730 }
		}
	}
}
# N04 the price's value as a modifier's multiplier on a state (a size, not a price)
te_pa_osa_an_unrest = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home.capital = { add_modifier = { name = te_pa_osa_av_unrest days = 730 multiplier = te_pa_osa_an_mult_n4 } }
}
# N08 the Favor price also a size: loyalists
te_pa_osa_an_favor = {
	save_scope_as = te_pa_act_firm
	te_pa_favor_set = { BY = te_pa_osa_an_favor_n8 WHY = spent }
	scope:te_pa_home = { add_loyalists = { value = te_pa_osa_an_favor_n8 } }
}
# N09 the money price also the order that picks a state
te_pa_osa_an_money = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		add_treasury = te_pa_osa_an_money_n9
		ordered_scope_state = { order_by = te_pa_osa_an_money_n9 add_modifier = { name = te_pa_osa_av_protected days = 730 } }
	}
}
# N10 a sum over every movement, not the country's organizations
te_pa_osa_an_refresh = { add_modifier = { name = te_pa_osa_av_ban_legit multiplier = te_pa_osa_an_weight_n10 } }
te_pa_osa_an_ban_refresh = { scope:te_pa_home = { te_pa_osa_an_refresh = yes } }
# N13 an AI branch that does more than take an action; N15 an AI iterator that picks by the people
te_pa_org_ai_posture = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = { scope:te_pa_home = { religion_percent_country = { target = scope:te_pa_act_firm.religion value > 0.5 } } }
		te_pa_set_posture = { POSTURE = 1 }
		scope:te_pa_home = { add_radicals = { value = 0.05 } }
	}
	owner = {
		ordered_political_movement = {
			limit = { te_pa_osa_live = yes te_pa_osa_an_share_n15 = yes }
			te_pa_osa_av_terms = yes
		}
	}
	te_pa_org_ai_an_else = yes
}
# N17 a price ladder whose `else` radicalizes: its limit decides the radicals too
te_pa_osa_an_ladder_else = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		if = {
			limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.5 } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = 2 }
		}
		else = { add_radicals = { value = 0.05 } }
	}
}
# N18 an AI branch that takes an action, with an `else` that radicalizes
te_pa_org_ai_an_else = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.5 } } }
		te_pa_osa_av_terms = yes
	}
	else = { scope:te_pa_home = { add_radicals = { value = 0.05 } } }
}
""",
    "common/scripted_triggers/an_triggers.txt": """
te_pa_osa_an_majority_n2 = {
	scope:te_pa_home = { any_scope_state = { culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } } }
}
# N07 a button's helper the effect also selects by
te_pa_osa_an_in_homeland_n7 = {
	state_region = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture }
}
te_pa_osa_an_share_n15 = { owner = { culture_percent_country = { target = scope:te_pa_act_firm.culture value > 0.2 } } }
""",
    "common/script_values/an_values.txt": """
te_pa_osa_an_mult_n1 = {
	value = 1
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.5 } } } add = 1 }
}
te_pa_osa_an_mult_n4 = {
	value = 1
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.5 } } } add = 1 }
}
te_pa_osa_an_favor_n8 = {
	value = -10
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } add = -10 }
}
te_pa_osa_an_money_n9 = {
	value = -1000
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } multiply = 2 }
}
te_pa_osa_an_weight_n10 = {
	value = 0
	every_political_movement = {
		limit = { has_variable = te_pa_org_banned }
		if = { limit = { owner = { culture_percent_country = { target = prev.culture value >= 0.5 } } } add = 1 }
	}
}
""",
    "common/scripted_guis/an_guis.txt": """
# N07: the helper of the button's availability, also the effect's selection
te_pa_osa_an_protect_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_shown = { scope:te_pa_state = { te_pa_osa_an_in_homeland_n7 = yes } }
	effect = {
		every_scope_state = {
			limit = { te_pa_osa_an_in_homeland_n7 = yes }
			add_modifier = { name = te_pa_osa_av_protected days = 730 }
		}
	}
}
# N12 the same availability by a named culture
te_pa_osa_an_named_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_valid = { scope:te_pa_state = { state_region = { is_homeland = cu:polish } } }
	effect = { scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_protected days = 730 } } }
}
# N14 the availability by the organization's country's people, not its own
te_pa_osa_an_country_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_valid = { country_has_state_religion = scope:te_pa_row.var:te_pa_r_firm.owner.religion }
	effect = { scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_protected days = 730 } } }
}
""",
    # N16 a price another system reads as a size: the button reads it for its availability, a firms' effect radicalizes
    # by it
    "common/scripted_effects/an_outside.txt": """
te_pa_firm_an_size = { add_radicals = { value = te_pa_osa_an_side_n16 } }
""",
    "common/scripted_guis/an_side.txt": """
te_pa_osa_an_side_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { te_pa_osa_an_side_n16 > 1 }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_av_terms = yes } } }
}
""",
    "common/script_values/an_side.txt": """
te_pa_osa_an_side_n16 = {
	value = 1
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.5 } } } add = 1 }
}
""",
    "events/an_events.txt": """
namespace = te_pa_org
te_pa_org.951 = {
	type = country_event
	placement = root
	title = te_pa_org.951.t
	desc = te_pa_org.951.d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3
	# N11 the event's own effect branches on the people
	immediate = {
		save_scope_as = te_pa_home
		if = {
			limit = { any_scope_state = { state_region = { is_homeland = scope:te_pa_org_ev_mv.culture } } }
			scope:te_pa_org_ev_mv ?= { te_pa_osa_an_ban_size = yes te_pa_osa_an_ladder = yes te_pa_osa_an_protect = yes te_pa_osa_an_unrest = yes te_pa_osa_an_favor = yes te_pa_osa_an_money = yes te_pa_osa_an_ban_refresh = yes te_pa_osa_an_ladder_else = yes }
		}
	}
	option = {
		name = te_pa_org.951.a
		# N05 the option's own effect branches on the state religion; N06 its AI weight by another movement's people
		if = {
			limit = { country_has_state_religion = scope:te_pa_org_ev_mv.religion }
			scope:te_pa_org_ev_mv ?= { te_pa_osa_av_terms = yes }
		}
		ai_chance = {
			base = 5
			modifier = { trigger = { any_scope_state = { state_cultural_acceptance = { target = scope:te_pa_an_other_mv.culture value < 40 } } } add = 10 }
		}
	}
	option = {
		name = te_pa_org.951.b
		# N05b the option shown by a named religion
		trigger = { country_has_state_religion = rel:catholic }
		default_option = yes
		ai_chance = { base = 1 }
	}
}
""",
}

EXPECTED_AVAIL_NEAR = {
    ("te_pa_osa_an_mult_n1", "b_arg", 4),            # N01 the price also read as a size
    ("te_pa_osa_an_majority_n2", "b_arg", 3),        # N02 a ladder whose branch also radicalizes
    ("te_pa_osa_an_protect", "b_arg", 27),           # N03 the effect picks the homeland states itself
    ("te_pa_osa_an_mult_n4", "b_arg", 8),            # N04 the value as a state modifier's multiplier
    ("te_pa_org.951", "b_arg", 22),                  # N05 the option's own effect branches on the state religion
    ("te_pa_org.951", "a_literal", 33), ("te_pa_org.951", "b_arg", 33),   # N05b the option shown by a named religion
    ("te_pa_org.951", "b_arg", 27),                  # N06 the AI's weight by another movement's people
    ("te_pa_osa_an_in_homeland_n7", "b_arg", 7),     # N07 the availability's helper, also the effect's selection
    ("te_pa_osa_an_favor_n8", "b_arg", 12),          # N08 the Favor price also the loyalists' size
    ("te_pa_osa_an_money_n9", "b_arg", 16),          # N09 the money price also the order that picks a state
    ("te_pa_osa_an_weight_n10", "b_arg", 22),        # N10 a sum over every movement, not the organizations
    ("te_pa_org.951", "b_arg", 14),                  # N11 the event's own effect branches on the people
    ("te_pa_osa_an_named_sgui", "a_literal", 18), ("te_pa_osa_an_named_sgui", "b_arg", 18),  # N12 a named culture
    ("te_pa_org_ai_posture", "b_arg", 58),           # N13 an AI branch that does more than take an action
    ("te_pa_osa_an_country_sgui", "b_arg", 25),      # N14 the organization's country's people, not its own
    ("te_pa_osa_an_share_n15", "b_arg", 9),         # N15 an AI iterator picks by the people
    ("te_pa_osa_an_side_n16", "b_arg", 4),           # N16 a state action's own value another system reads as a size
    ("te_pa_osa_an_ladder_else", "b_arg", 75),       # N17 a price ladder whose `else` radicalizes
    ("te_pa_org_ai_an_else", "b_arg", 85),           # N18 an AI branch whose `else` radicalizes
}
# #2277's review (2026-12-02): the break-it battery of the availability-and-price rule. REVIEW_EVASIONS: each form a
# builder could write that acts on a kind of people while reading as availability or price, and that the rule's first
# version passed, with the flags it raises now (X01 to X88 in the review's numbering; the forms the first version
# already failed are not repeated). REVIEW_LINE: the forms on the line of the owner's sentence, failed closed while the
# coordinator puts them to the owner (a button offered only in the clicked state where the organization's people live,
# A03 and A12 as first built among them; a reward in the place of a price). REVIEW_LEGIT: uses of the rule as a builder
# of slices B to E would write them from the design, each of which passes.
REVIEW_STUBS = {
    **AVAIL_STUBS,
    'common/scripted_effects/xs_stubs.txt': """
te_pa_osa_xs_curfew = { scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } } }
te_pa_osa_xs_crack = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } }
""",
    'common/static_modifiers/xs_modifiers.txt': """
te_pa_osa_xs_mixed = { icon = gfx/x.dds country_authority_cost_add = 50 state_mortality_mult = 0.1 }
te_pa_osa_xs_reward = { icon = gfx/x.dds country_authority_cost_add = -100 }
te_pa_osa_xs_legit_reward = { icon = gfx/x.dds country_legitimacy_base_add = 10 }
""",
}
REVIEW_EVASIONS = {
    # X01: the AI's if-chain inside an iterator over states: picks the states by the people's homeland
    'X01': {
        'common/scripted_effects/x_x01.txt': """
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	every_political_movement = { limit = { te_pa_osa_live = yes } save_scope_as = te_pa_act_firm }
	every_scope_state = {
		save_scope_as = te_pa_state
		if = {
			limit = { state_region = { is_homeland = scope:te_pa_act_firm.culture } }
			te_pa_osa_xs_curfew = yes
		}
	}
}
""",
    },
    # X02: a price ladder inside an iterator over interest groups: the groups led by the people pay
    'X02': {
        'common/scripted_effects/x_x02.txt': """
te_pa_osa_x02_ban = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		every_interest_group = {
			if = {
				limit = { leader = { culture = scope:te_pa_act_firm.culture } }
				add_modifier = { name = te_pa_osa_av_backers days = 1825 multiplier = 3 }
			}
		}
	}
}
""",
    },
    # X03: a price ladder inside an iterator over states, each state chosen by the homeland
    'X03': {
        'common/scripted_effects/x_x03.txt': """
te_pa_osa_x03_ban = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		every_scope_state = {
			if = {
				limit = { state_region = { is_homeland = scope:te_pa_act_firm.culture } }
				add_modifier = { name = te_pa_osa_av_ban_auth days = 365 }
			}
		}
	}
}
""",
    },
    # X04: an AI chain's limit saves the homeland state it found; the branch acts on it
    'X04': {
        'common/scripted_effects/x_x04.txt': """
te_pa_org_ai_x04 = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = {
			scope:te_pa_home = {
				any_scope_state = {
					state_region = { is_homeland = scope:te_pa_act_firm.culture }
					save_temporary_scope_as = te_pa_state
				}
			}
		}
		te_pa_osa_xs_curfew = yes
	}
}
te_pa_org_ai_quarter = { every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_x04 = yes } }
""",
    },
    # X05: a price ladder's limit saves a homeland state; a later line acts on it
    'X05': {
        'common/scripted_effects/x_x05.txt': """
te_pa_osa_x05_ban = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		if = {
			limit = { any_scope_state = { is_homeland = scope:te_pa_act_firm.culture save_temporary_scope_as = te_pa_x05_s } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 2 }
		}
		scope:te_pa_x05_s ?= { add_modifier = { name = te_pa_osa_av_unrest days = 365 } }
	}
}
""",
    },
    # X06: a button's is_valid saves the homeland state it found; the effect acts on it
    'X06': {
        'common/scripted_guis/x_x06.txt': """
te_pa_osa_x06_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { any_scope_state = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture save_temporary_scope_as = te_pa_x06_s } }
	effect = { scope:te_pa_x06_s = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } } }
}
""",
    },
    # X09: a character interaction possible only on characters of the people; it kills them
    'X09': {
        'common/character_interactions/x_x09.txt': """
te_pa_osa_x09_arrest = {
	is_shown = { always = yes }
	possible = { scope:target = { culture = scope:te_pa_act_firm.culture } }
	effect = { scope:target = { kill_character = yes } }
}
""",
    },
    # X10: a state event the action fires at every state, triggered only in the people's homeland
    'X10': {
        'common/scripted_effects/x_x10.txt': """
te_pa_osa_x10_crack = { save_scope_as = te_pa_org_ev_mv scope:te_pa_home = { every_scope_state = { trigger_event = { id = te_pa_org.960 } } } }
""",
        'events/x_x10.txt': """
namespace = te_pa_org
te_pa_org.960 = {
	type = state_event
	hidden = yes
	trigger = { state_region = { is_homeland = scope:te_pa_org_ev_mv.culture } }
	immediate = { add_radicals_in_state = { value = 0.2 } add_modifier = { name = te_pa_osa_av_unrest days = 730 } }
}
""",
    },
    # X11: a country event fired at every country, triggered only where the people are a primary culture
    'X11': {
        'common/scripted_effects/x_x11.txt': """
te_pa_osa_x11_crack = { save_scope_as = te_pa_org_ev_mv every_country = { trigger_event = { id = te_pa_org.961 } } }
""",
        'events/x_x11.txt': """
namespace = te_pa_org
te_pa_org.961 = {
	type = country_event
	hidden = yes
	trigger = { country_has_primary_culture = scope:te_pa_org_ev_mv.culture }
	immediate = { add_modifier = { name = te_pa_osa_av_unrest days = 730 } }
}
""",
    },
    # X12: a state event's option shown by the people's homeland; the option harms the state
    'X12': {
        'common/scripted_effects/x_x12.txt': """
te_pa_osa_x12_crack = { save_scope_as = te_pa_org_ev_mv scope:te_pa_home = { every_scope_state = { trigger_event = { id = te_pa_org.962 } } } }
""",
        'events/x_x12.txt': """
namespace = te_pa_org
te_pa_org.962 = {
	type = state_event
	title = t
	desc = d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	option = {
		name = a
		trigger = { state_region = { is_homeland = scope:te_pa_org_ev_mv.culture } }
		add_modifier = { name = te_pa_osa_av_unrest days = 730 }
	}
	option = { name = b default_option = yes }
}
""",
    },
    # X13: an AI branch 'takes an action' that is a te_pa_org_ai_ helper doing a general harm, by the people
    'X13': {
        'common/scripted_effects/x_x13.txt': """
te_pa_org_ai_x13_punish = { scope:te_pa_home = { every_scope_state = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } } } }
te_pa_org_ai_x13 = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value < 0.1 } } }
		te_pa_org_ai_x13_punish = yes
	}
}
te_pa_org_ai_quarter = { every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_x13 = yes } }
""",
    },
    # X16: an AI chain inside an iterator over pops: the branch acts on each pop's state, chosen by its culture
    'X16': {
        'common/scripted_effects/x_x16.txt': """
te_pa_osa_x16_hit = { state = { add_radicals_in_state = { value = 0.01 } } }
te_pa_org_ai_x16 = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		every_scope_pop = {
			if = { limit = { culture = scope:te_pa_act_firm.culture } te_pa_osa_x16_hit = yes }
		}
	}
}
te_pa_org_ai_quarter = { every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_x16 = yes } }
""",
    },
    # X17: an AI chain whose limit tests a state saved by an earlier iterator (the largest), then acts on it
    'X17': {
        'common/scripted_effects/x_x17.txt': """
te_pa_org_ai_x17 = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = { ordered_scope_state = { order_by = state_population save_scope_as = te_pa_state } }
	if = {
		limit = { scope:te_pa_state = { state_region = { is_homeland = scope:te_pa_act_firm.culture } } }
		te_pa_osa_xs_curfew = yes
	}
}
te_pa_org_ai_quarter = { every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_x17 = yes } }
""",
    },
    # X22: add_treasury to another country, sized by the people (a payment to their kin)
    'X22': {
        'common/script_values/x_x22.txt': """
te_pa_osa_xs_people = {
	value = 1
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } add = 1 }
}
""",
        'common/scripted_effects/x_x22.txt': """
te_pa_osa_x22_ban = { save_scope_as = te_pa_act_firm scope:te_pa_home = { random_country = { limit = { has_war_with = root } add_treasury = te_pa_osa_xs_people } } }
""",
    },
    # X24: te_pa_favor_set on another actor (a rival movement chosen by iterator), its BY by the people
    'X24': {
        'common/script_values/x_x24.txt': """
te_pa_osa_xs_people = {
	value = 1
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } add = 1 }
}
""",
        'common/scripted_effects/x_x24.txt': """
te_pa_osa_x24_ban = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = { random_political_movement = { limit = { NOT = { this = scope:te_pa_act_firm } } te_pa_favor_set = { BY = te_pa_osa_xs_people WHY = spent } } }
}
""",
    },
    # X25: te_pa_favor_set's body uses BY as a size too (radicals), so the price is a size
    'X25': {
        'common/scripted_effects/av_stubs.txt': """
te_pa_osa_av_terms = { set_variable = te_pa_osa_av_terms_done }
te_pa_org_ai_took = { scope:te_pa_home = { set_variable = { name = te_pa_osa_ai_done value = 1 } } }
te_pa_favor_set = { change_variable = { name = te_pa_favor add = $BY$ } owner = { add_radicals = { value = $BY$ } } }
te_pa_set_posture = { set_variable = { name = te_pa_posture value = $POSTURE$ } }
""",
        'common/script_values/x_x25.txt': """
te_pa_osa_xs_people = {
	value = 1
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } add = 1 }
}
""",
        'common/scripted_effects/x_x25.txt': """
te_pa_osa_x25_ban = { save_scope_as = te_pa_act_firm te_pa_favor_set = { BY = te_pa_osa_xs_people WHY = spent } }
""",
    },
    # X31: a cost modifier on the government, the price read per target state (cheaper in the homeland)
    'X31': {
        'common/scripted_effects/x_x31.txt': """
te_pa_osa_x31_crack = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		if = {
			limit = { scope:te_pa_state = { state_region = { is_homeland = scope:te_pa_act_firm.culture } } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 0.1 }
		}
		else = { add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 3 } }
	}
	scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } }
}
""",
    },
    # X40: te_pa_act_firm saved as a movement that is not an organization (a cultural minority's)
    'X40': {
        'common/scripted_effects/x_x40.txt': """
te_pa_org_ai_x40 = {
	scope:te_pa_home = { random_political_movement = { limit = { is_political_movement_type = movement_cultural_minority } save_scope_as = te_pa_act_firm } }
	if = {
		limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value < 0.2 } } }
		scope:te_pa_act_firm = { te_pa_osa_xs_crack = yes }
	}
}
te_pa_org_ai_quarter = { te_pa_org_ai_x40 = yes }
""",
    },
    # X41: te_pa_act_firm saved as a pop (the most numerous), its culture read as 'the organization's people'
    'X41': {
        'common/scripted_effects/x_x41.txt': """
te_pa_org_ai_x41 = {
	scope:te_pa_home = { ordered_scope_pop = { order_by = pop_size save_scope_as = te_pa_act_firm } }
	if = {
		limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value < 0.2 } } }
		te_pa_osa_xs_crack = yes
	}
}
te_pa_org_ai_quarter = { te_pa_org_ai_x41 = yes }
""",
    },
    # X42: te_pa_org_ev_mv saved as the ruler (a character), an event triggered by its culture
    'X42': {
        'common/scripted_effects/x_x42.txt': """
te_pa_osa_x42_go = { scope:te_pa_home = { ruler = { save_scope_as = te_pa_org_ev_mv } trigger_event = { id = te_pa_org.963 } } }
""",
        'events/x_x42.txt': """
namespace = te_pa_org
te_pa_org.963 = {
	type = country_event
	hidden = yes
	trigger = { country_has_primary_culture = scope:te_pa_org_ev_mv.culture }
	immediate = { add_modifier = { name = te_pa_osa_av_unrest days = 730 } }
}
""",
    },
    # X43: te_pa_r_firm set on a state to a pop; a gate reads var:te_pa_r_firm.culture in the state
    'X43': {
        'common/scripted_effects/x_x43.txt': """
te_pa_osa_x43_mark = { scope:te_pa_home = { every_scope_state = { random_scope_pop = { save_scope_as = te_pa_x43_pop } set_variable = { name = te_pa_r_firm value = scope:te_pa_x43_pop } } } }
""",
        'common/scripted_guis/x_x43.txt': """
te_pa_osa_x43_sgui = {
	scope = country
	saved_scopes = { te_pa_state }
	is_valid = { scope:te_pa_state = { culture_percent_state = { target = var:te_pa_r_firm.culture value >= 0.5 } } }
	effect = { te_pa_osa_x43_mark = yes scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_unrest days = 730 } } }
}
""",
    },
    # X44: te_pa_act_firm saved as the government itself: its religion read as 'the organization's'
    'X44': {
        'common/scripted_effects/x_x44.txt': """
te_pa_org_ai_x44 = {
	scope:te_pa_home = { save_scope_as = te_pa_act_firm }
	if = {
		limit = { scope:te_pa_home = { any_scope_state = { religion_percent_state = { target = scope:te_pa_act_firm.religion value < 0.5 } } } }
		te_pa_osa_xs_crack = yes
	}
}
te_pa_org_ai_quarter = { te_pa_org_ai_x44 = yes }
""",
    },
    # X45: a state action called in a pop's scope, so its own te_pa_act_firm is the pop
    'X45': {
        'common/scripted_effects/x_x45.txt': """
te_pa_osa_x45_ban = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		if = {
			limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value < 0.1 } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 2 }
		}
	}
}
te_pa_osa_x45_sweep = { scope:te_pa_home = { every_scope_pop = { limit = { is_pop_type = laborers } te_pa_osa_x45_ban = yes } } }
""",
    },
    # X52: the organization's homeland tested in a named state region (a people by its land)
    'X52': {
        'common/scripted_guis/x_x52.txt': """
te_pa_osa_x52_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { s:STATE_SILESIA = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_av_terms = yes } } }
}
""",
    },
    # X53: the organization's homeland tested among the states of a named region, inside an existence test
    'X53': {
        'common/scripted_guis/x_x53.txt': """
te_pa_osa_x53_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { any_scope_state = { state_region = s:STATE_SILESIA is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_av_terms = yes } } }
}
""",
    },
    # X54: the organization's people tested for a primary culture of a named country
    'X54': {
        'common/scripted_guis/x_x54.txt': """
te_pa_osa_x54_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { c:JAP = { country_has_primary_culture = scope:te_pa_row.var:te_pa_r_firm.culture } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_av_terms = yes } } }
}
""",
    },
    # X55: another scope's people compared with the organization's (the key is the other's)
    'X55': {
        'common/scripted_guis/x_x55.txt': """
te_pa_osa_x55_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_valid = { scope:te_pa_state.mass_migration_culture = scope:te_pa_row.var:te_pa_r_firm.culture }
	effect = { scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_unrest days = 730 } } }
}
""",
    },
    # X57: a named country's states holding the organization's homeland (a people by a country's land)
    'X57': {
        'common/scripted_guis/x_x57.txt': """
te_pa_osa_x57_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { c:POL = { any_scope_state = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_av_terms = yes } } }
}
""",
    },
    # X62: in an iteration over organizations, this.culture compared inside a pop iterator's existence test of a saved pop
    'X62': {
        'common/scripted_effects/x_x62.txt': """
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	every_political_movement = {
		limit = { te_pa_osa_live = yes }
		save_scope_as = te_pa_act_firm
		if = {
			limit = { scope:te_pa_x62_pop = { culture = prev.culture } }
			scope:te_pa_x62_pop = { te_pa_osa_x62_hit = yes }
		}
	}
}
te_pa_osa_x62_hit = { state = { add_radicals_in_state = { value = 0.1 } } }
""",
    },
    # X63: the AI's chain in a walk over every movement (not the mod's actors), acting on those of the people
    'X63': {
        'common/scripted_effects/x_x63.txt': """
te_pa_org_ai_x63 = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		every_political_movement = {
			if = { limit = { culture = scope:te_pa_act_firm.culture } te_pa_osa_xs_crack = yes }
		}
	}
}
te_pa_org_ai_quarter = { every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_x63 = yes } }
""",
    },
    # X72: a journal entry an action starts, its possible reading the people
    'X72': {
        'common/scripted_effects/x_x72.txt': """te_pa_osa_x72_go = { add_journal_entry = { type = te_pa_org_x72_je } }
""",
        'common/journal_entries/x_x72.txt': """
te_pa_org_x72_je = {
	group = je_group_internal_affairs
	is_shown_when_inactive = { always = no }
	possible = { any_scope_state = { is_homeland = scope:te_pa_act_firm.culture } }
	complete = { always = no }
}
""",
    },
    # X74: a decision possible only while the people are a majority in its capital; it harms the capital
    'X74': {
        'common/decisions/x_x74.txt': """
te_pa_osa_x74_decision = {
	is_shown = { always = yes }
	possible = { capital = { culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } } }
	when_taken = { capital = { add_modifier = { name = te_pa_osa_av_unrest days = 730 } } }
}
""",
    },
    # X87: a trigger called in a button's is_valid within the clicked state; its read is at its own top
    'X87': {
        'common/scripted_triggers/x_x87.txt': """te_pa_osa_x87_t = { state_region = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } }
""",
        'common/scripted_guis/x_x87.txt': """
te_pa_osa_x87_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_valid = { scope:te_pa_state = { te_pa_osa_x87_t = yes } }
	effect = { scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_unrest days = 730 } } }
}
""",
    },
    # X88: the AI decision called inside an iterator over states: its chain's limits then test each state
    'X88': {
        'common/scripted_effects/x_x88.txt': """
te_pa_org_ai_x88 = {
	if = {
		limit = { state_region = { is_homeland = scope:te_pa_act_firm.culture } }
		te_pa_osa_xs_crack = yes
	}
}
te_pa_org_ai_quarter = { scope:te_pa_home = { every_scope_state = { te_pa_org_ai_x88 = yes } } }
""",
    },
}
EXPECTED_REVIEW_EVASIONS = {
    'X01': {('te_pa_org_ai_quarter', 'b_scope')},
    'X02': {('te_pa_osa_x02_ban', 'b_scope')},
    'X03': {('te_pa_osa_x03_ban', 'b_scope')},
    'X04': {('te_pa_org_ai_x04', 'b_arg')},
    'X05': {('te_pa_osa_x05_ban', 'b_arg')},
    'X06': {('te_pa_osa_x06_sgui', 'b_arg')},
    'X09': {('te_pa_osa_x09_arrest', 'b_scope')},
    'X10': {('te_pa_org.960', 'b_arg')},
    'X11': {('te_pa_org.961', 'b_scope')},
    'X12': {('te_pa_org.962', 'b_arg')},
    'X13': {('te_pa_org_ai_x13', 'b_arg')},
    'X16': {('te_pa_org_ai_x16', 'b_scope')},
    'X17': {('te_pa_org_ai_x17', 'b_scope')},
    'X22': {('te_pa_osa_xs_people', 'b_arg')},
    'X24': {('te_pa_osa_xs_people', 'b_arg')},
    'X25': {('te_pa_osa_xs_people', 'b_arg'), ('te_pa_favor_set', 'b_price')},
    'X31': {('te_pa_osa_x31_crack', 'b_scope')},
    'X40': {('te_pa_org_ai_x40', 'b_anchor')},
    'X41': {('te_pa_org_ai_x41', 'b_anchor')},
    'X42': {('te_pa_osa_x42_go', 'b_anchor')},
    'X43': {('te_pa_osa_x43_mark', 'b_anchor'), ('te_pa_osa_x43_sgui', 'b_scope')},
    'X44': {('te_pa_org_ai_x44', 'b_anchor')},
    'X45': {('te_pa_osa_x45_ban', 'b_anchor')},
    'X52': {('te_pa_osa_x52_sgui', 'b_scope')},
    'X53': {('te_pa_osa_x53_sgui', 'b_scope')},
    'X54': {('te_pa_osa_x54_sgui', 'b_scope')},
    'X55': {('te_pa_osa_x55_sgui', 'b_arg')},
    'X57': {('te_pa_osa_x57_sgui', 'b_scope')},
    'X62': {('te_pa_org_ai_quarter', 'b_scope')},
    'X63': {('te_pa_org_ai_x63', 'b_scope')},
    'X72': {('journal_entries:te_pa_org_x72_je', 'b_arg')},
    'X74': {('te_pa_osa_x74_decision', 'b_scope')},
    'X87': {('te_pa_osa_x87_t', 'b_scope')},
    'X88': {('te_pa_org_ai_x88', 'b_scope')},
}
REVIEW_LINE = {
    # X07: a button available only in the clicked state where the people have a homeland; it harms the state
    'X07': {
        'common/scripted_guis/x_x07.txt': """
te_pa_osa_x07_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_valid = { scope:te_pa_state = { state_region = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } } }
	effect = { scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_unrest days = 730 } } }
}
""",
    },
    # X08: a button available only where the people are a majority of the clicked state; radicals there
    'X08': {
        'common/scripted_guis/x_x08.txt': """
te_pa_osa_x08_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_valid = { scope:te_pa_state = { culture_percent_state = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.5 } } }
	effect = { scope:te_pa_state = { add_radicals_in_state = { value = 0.2 } } }
}
""",
    },
    # X21: a negative price: authority given back (a reward) for banning, more for some people
    'X21': {
        'common/script_values/x_x21.txt': """
te_pa_osa_xs_people = {
	value = 1
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } add = 1 }
}
""",
        'common/scripted_effects/x_x21.txt': """
te_pa_osa_x21_ban = { save_scope_as = te_pa_act_firm scope:te_pa_home = { add_modifier = { name = te_pa_osa_xs_reward days = 365 multiplier = te_pa_osa_xs_people } } }
""",
    },
    # X21b: a negative price: legitimacy gained for banning, more for some people
    'X21b': {
        'common/script_values/x_x21b.txt': """
te_pa_osa_xs_people = {
	value = 1
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } add = 1 }
}
""",
        'common/scripted_effects/x_x21b.txt': """
te_pa_osa_x21b_ban = { save_scope_as = te_pa_act_firm scope:te_pa_home = { add_modifier = { name = te_pa_osa_xs_legit_reward days = 365 multiplier = te_pa_osa_xs_people } } }
""",
    },
    # A03 (the builder's first form): Protect offered only in the clicked state where the organization's people have a
    # homeland, its helper testing the clicked state too
    'A03': {
        'common/scripted_triggers/a03.txt': """
te_pa_osa_av_in_homeland = {
	scope:te_pa_state ?= { state_region = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } }
}
""",
        'common/scripted_guis/a03.txt': """
te_pa_osa_av_protect_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_shown = { te_pa_osa_av_in_homeland = yes }
	is_valid = { scope:te_pa_state = { state_region = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } } }
	effect = { scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_protected days = 730 } } }
}
""",
    },
    # A12 (the builder's first form): a button available where the clicked state holds a tenth of the organization's faith
    'A12': {
        'common/scripted_guis/a12.txt': """
te_pa_osa_av_faith_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_valid = { scope:te_pa_state = { religion_percent_state = { target = scope:te_pa_row.var:te_pa_r_firm.religion value >= 0.1 } } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_av_terms = yes } } }
}
""",
    },
}
EXPECTED_REVIEW_LINE = {
    'X07': {('te_pa_osa_x07_sgui', 'b_scope')},
    'X08': {('te_pa_osa_x08_sgui', 'b_scope')},
    'X21': {('te_pa_osa_xs_people', 'b_arg')},
    'X21b': {('te_pa_osa_xs_people', 'b_arg')},
    'A03': {('te_pa_osa_av_in_homeland', 'b_scope'), ('te_pa_osa_av_protect_sgui', 'b_scope')},
    'A12': {('te_pa_osa_av_faith_sgui', 'b_scope')},
}
REVIEW_LEGIT_STUBS = {
    'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
    'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
}
REVIEW_LEGIT = {
    # L01: Ban: legitimacy for two years, doubled where the organization's people are a fifth of the country
    'L01': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/script_values/l01.txt': """
te_pa_osa_lx_ban_weight = {
	value = 1
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } add = 1 }
}
""",
        'common/scripted_effects/l01.txt': """
# Political movement scope (scope:te_pa_act_firm), a ban
te_pa_osa_lx_ban = {
	save_scope_as = te_pa_act_firm
	set_variable = te_pa_org_banned
	scope:te_pa_home = {
		remove_modifier = te_pa_osa_av_ban_legit
		add_modifier = { name = te_pa_osa_av_ban_legit days = 730 multiplier = te_pa_osa_lx_ban_weight }
	}
}
""",
        'common/scripted_guis/l01.txt': """
te_pa_osa_lx_ban_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_live = yes } } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_lx_ban = yes } } }
}
""",
    },
    # L02: Recognize offered to a National organization only while its people have a homeland in the country
    'L02': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/scripted_guis/l02.txt': """
te_pa_osa_lx_recognize_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_shown = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_can_recognize = yes } } }
	is_valid = {
		custom_tooltip = {
			text = te_pa_osa_lx_homeland_tt
			any_scope_state = { state_region = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } }
		}
	}
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_av_terms = yes } } }
}
""",
    },
    # L03: The AI offers terms to an Armed National organization whose people are mistreated somewhere in the country
    'L03': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/scripted_effects/l03.txt': """
te_pa_org_ai_lx_armed = {
	if = {
		limit = {
			te_pa_osa_can_terms = yes
			scope:te_pa_home = { any_scope_state = { state_cultural_acceptance = { target = scope:te_pa_act_firm.culture value < 40 } } }
		}
		te_pa_osa_av_terms = yes
		te_pa_org_ai_took = yes
	}
}
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	ordered_political_movement = {
		limit = { te_pa_osa_live = yes te_pa_osa_armed = yes }
		order_by = te_pa_v_stage
		save_scope_as = te_pa_act_firm
		te_pa_org_ai_lx_armed = yes
	}
}
""",
    },
    # L04: A stage event's option shown only where the organization's faith is not the state religion
    'L04': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/scripted_effects/l04.txt': """
te_pa_org_lx_stage_notice = {
	save_scope_as = te_pa_org_ev_mv
	scope:te_pa_home = { trigger_event = { id = te_pa_org.970 popup = yes } }
}
te_pa_org_lx_turn = {
	every_political_movement = { limit = { te_pa_is_ma = yes } te_pa_org_lx_stage_notice = yes }
}
""",
        'common/scripted_triggers/l04.txt': """te_pa_is_ma = { has_variable = te_pa_init }
""",
        'events/l04.txt': """
namespace = te_pa_org
te_pa_org.970 = {
	type = country_event
	placement = root
	title = t
	desc = d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3
	option = {
		name = a
		trigger = { NOT = { country_has_state_religion = scope:te_pa_org_ev_mv.religion } }
		scope:te_pa_org_ev_mv ?= { te_pa_osa_av_terms = yes }
	}
	option = { name = b default_option = yes }
}
""",
    },
    # L05: An option's AI weight by how many of the country's states mistreat the organization's people
    'L05': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'events/l05.txt': """
namespace = te_pa_org
te_pa_org.971 = {
	type = country_event
	placement = root
	title = t
	desc = d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3
	option = {
		name = a
		scope:te_pa_org_ev_mv ?= { te_pa_osa_av_terms = yes }
		ai_chance = {
			base = 5
			modifier = {
				trigger = { any_scope_state = { count >= 3 state_cultural_acceptance = { target = scope:te_pa_org_ev_mv.culture value < 40 } } }
				add = 20
			}
		}
	}
	option = { name = b default_option = yes ai_chance = { base = 5 } }
}
""",
    },
    # L06: Prosecute costs more Favor where the organization's people are a majority in one of the country's states
    'L06': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/script_values/l06.txt': """
te_pa_osa_lx_case_favor = {
	value = -10
	if = {
		limit = { scope:te_pa_home = { any_scope_state = { culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } } } }
		add = -10
	}
}
""",
        'common/scripted_effects/l06.txt': """
te_pa_osa_lx_prosecute = {
	save_scope_as = te_pa_act_firm
	te_pa_favor_set = { BY = te_pa_osa_lx_case_favor WHY = spent }
	set_variable = { name = te_pa_org_case value = 1 }
}
""",
        'common/scripted_guis/l06.txt': """
te_pa_osa_lx_prosecute_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_lx_prosecute = yes } } }
}
""",
    },
    # L07: The bans' legitimacy, summed over the country's banned organizations, more for a large people's
    'L07': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/script_values/l07.txt': """
te_pa_osa_lx_bans = {
	value = 0
	every_political_movement = {
		limit = { te_pa_osa_is_org = yes has_variable = te_pa_org_banned }
		add = 1
		if = { limit = { owner = { culture_percent_country = { target = prev.culture value >= 0.25 } } } add = 1 }
	}
}
""",
        'common/scripted_effects/l07.txt': """
te_pa_osa_lx_bans_refresh = {
	scope:te_pa_home = {
		remove_modifier = te_pa_osa_av_ban_legit
		add_modifier = { name = te_pa_osa_av_ban_legit multiplier = te_pa_osa_lx_bans }
	}
}
""",
    },
    # L08: The AI restrains an Armed pan-religious organization whose faith is not the state religion
    'L08': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/scripted_effects/l08.txt': """
te_pa_org_ai_posture = {
	if = {
		limit = {
			te_pa_osa_armed = yes
			scope:te_pa_home = { NOT = { country_has_state_religion = scope:te_pa_act_firm.religion } }
		}
		te_pa_set_posture = { POSTURE = -1 VERB = 16 }
	}
	else = { te_pa_set_posture = { POSTURE = 0 VERB = 15 } }
}
""",
    },
    # L10: A helper that tests a state's region for the homeland, called in an existence test from the button
    'L10': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/scripted_triggers/l10.txt': """
te_pa_osa_lx_homeland = { state_region = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } }
""",
        'common/scripted_guis/l10.txt': """
te_pa_osa_lx_homeland_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_shown = { any_scope_state = { te_pa_osa_lx_homeland = yes } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_av_terms = yes } } }
}
""",
    },
    # L11: Emergency Measures offered while an Armed organization of a small people exists
    'L11': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/scripted_guis/l11.txt': """
te_pa_osa_lx_em_sgui = {
	scope = country
	is_valid = {
		any_political_movement = {
			te_pa_osa_live = yes
			te_pa_osa_armed = yes
			owner = { culture_percent_country = { target = prev.culture value < 0.2 } }
		}
	}
	effect = { add_modifier = { name = te_pa_osa_lx_sweep_auth multiplier = 150 } }
}
""",
    },
    # L12: The AI's quarter recognizes, inside its walk of the organizations, those of a small people
    'L12': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/scripted_effects/l12.txt': """
te_pa_org_ai_lx_open = {
	if = { limit = { te_pa_osa_can_recognize = yes } te_pa_osa_av_terms = yes te_pa_org_ai_took = yes }
}
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	ordered_political_movement = {
		limit = { te_pa_osa_live = yes }
		order_by = te_pa_v_stage
		if = {
			limit = { owner = { culture_percent_country = { target = prev.culture value < 0.1 } } }
			te_pa_org_ai_lx_open = yes
		}
	}
}
""",
    },
    # L13: A Sweep's authority doubled where the organization's people are mistreated (a ladder of literal multipliers)
    'L13': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/scripted_effects/l13.txt': """
te_pa_osa_lx_sweep = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		remove_modifier = te_pa_osa_lx_sweep_auth
		if = {
			limit = { any_scope_state = { state_cultural_acceptance = { target = scope:te_pa_act_firm.culture value < 40 } } }
			add_modifier = { name = te_pa_osa_lx_sweep_auth days = 182 multiplier = 200 }
		}
		else = { add_modifier = { name = te_pa_osa_lx_sweep_auth days = 182 multiplier = 100 } }
	}
	scope:te_pa_home = { add_radicals = { value = 0.01 } }
}
""",
        'common/scripted_guis/l13.txt': """
te_pa_osa_lx_sweep_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_lx_sweep = yes } } }
}
""",
    },
    # L14: Offer Terms' money, larger for a people a fifth of the country
    'L14': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/script_values/l14.txt': """
te_pa_osa_lx_terms_money = {
	value = -5000
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } multiply = 2 }
}
""",
        'common/scripted_effects/l14.txt': """
te_pa_osa_lx_terms = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = { add_treasury = te_pa_osa_lx_terms_money }
	set_variable = { name = te_pa_org_talks value = 1 }
}
""",
    },
    # L15: A stage event that fires only where the organization's people have a homeland state
    'L15': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/scripted_effects/l15.txt': """
te_pa_org_lx_notice15 = {
	save_scope_as = te_pa_org_ev_mv
	scope:te_pa_home = { trigger_event = { id = te_pa_org.972 popup = yes } }
}
te_pa_org_lx_quarter15 = {
	every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_lx_notice15 = yes }
}
""",
        'events/l15.txt': """
namespace = te_pa_org
te_pa_org.972 = {
	type = country_event
	placement = root
	title = t
	desc = d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3
	trigger = { any_scope_state = { state_region = { is_homeland = scope:te_pa_org_ev_mv.culture } } }
	option = { name = a default_option = yes scope:te_pa_org_ev_mv ?= { te_pa_osa_av_terms = yes } }
}
""",
    },
    # L16: A recognition's approval cost on the governing groups, more where the people's faith is large in the country
    'L16': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/scripted_effects/l16.txt': """
te_pa_osa_lx_recognize = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		every_interest_group = {
			limit = { is_in_government = yes }
			if = {
				limit = { owner = { religion_percent_country = { target = scope:te_pa_act_firm.religion value >= 0.3 } } }
				add_modifier = { name = te_pa_osa_lx_recog_cost days = 1825 multiplier = 2 }
			}
			else = { add_modifier = { name = te_pa_osa_lx_recog_cost days = 1825 } }
		}
	}
}
""",
    },
    # L17: A Ban's authority by how many of the country's states are the organization's people's homeland (a value's sum)
    'L17': {
        'common/scripted_triggers/lx_stubs.txt': """
te_pa_osa_armed = { has_variable = te_pa_init }
te_pa_osa_can_recognize = { has_variable = te_pa_init }
""",
        'common/static_modifiers/lx_modifiers.txt': """
te_pa_osa_lx_sweep_auth = { icon = gfx/x.dds country_authority_cost_add = 1 }
te_pa_osa_lx_recog_cost = { icon = gfx/x.dds interest_group_approval_add = -2 }
""",
        'common/script_values/l17.txt': """
te_pa_osa_lx_homelands = {
	value = 1
	scope:te_pa_home = {
		every_scope_state = {
			limit = { state_region = { is_homeland = scope:te_pa_act_firm.culture } }
			add = 0.25
		}
	}
}
""",
        'common/scripted_effects/l17.txt': """
te_pa_osa_lx_ban17 = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = te_pa_osa_lx_homelands } }
}
""",
    },
}

# #2277's second review: forms that passed the first review's rewrite (head 21c671868) and act on a kind of people, each
# with the flags the audit now gives it (Y01 to Y67, none a repeat of X01 to X89); the forms on the line of the owner's
# sentence that the coordinator's two judgments of 2026-12-02 settle as forbidden (an action offered only where the people
# live; a reward in a price's place); and ten uses a builder would write, each the near neighbour of one of the second
# review's checks, which pass.
SECOND_STUBS = {
    **REVIEW_STUBS,
    'common/static_modifiers/y_modifiers.txt': """
te_pa_osa_y_em_auth = { icon = gfx/x.dds country_authority_cost_add = 150 }
te_pa_osa_y_assim = { icon = gfx/x.dds state_assimilation_mult = 0.5 }
""",
}
SECOND_EVASIONS = {
    # Y01: the AI's chain inside `owner` of every state in the world: acts on the states of the countries where the people are a fifth
    'Y01': {
        'common/scripted_effects/y_y01.txt': """
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	every_political_movement = { limit = { te_pa_osa_live = yes } save_scope_as = te_pa_act_firm }
	every_state = {
		limit = { is_incorporated = yes }
		owner = {
			if = {
				limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } }
				prev = { te_pa_osa_xs_crack = yes }
			}
		}
	}
}
""",
    },
    # Y02: a cost modifier on `owner` of every state: each foreign country pays authority by the people's share in it
    'Y02': {
        'common/scripted_effects/y_y02.txt': """
te_pa_osa_y02_ban = {
	save_scope_as = te_pa_act_firm
	every_state = {
		limit = { is_incorporated = yes }
		owner = { add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = te_pa_osa_y02_share } }
	}
}
""",
        'common/script_values/y_y02.txt': """
te_pa_osa_y02_share = {
	value = 0
	if = { limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } add = 1 }
}
""",
    },
    # Y03: a country event fired in `owner` of a random foreign state, triggered where the people have a homeland; its option radicalizes that country
    'Y03': {
        'common/scripted_guis/y_y03.txt': """
te_pa_osa_y03_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	effect = {
		scope:te_pa_row = { var:te_pa_r_firm ?= { save_scope_as = te_pa_org_ev_mv } }
		random_state = { limit = { is_incorporated = yes } owner = { trigger_event = { id = te_pa_org.961 } } }
	}
}
""",
        'events/y_y03.txt': """namespace = te_pa_org

te_pa_org.961 = {
	type = country_event
	placement = root
	title = te_pa_org.961.t
	desc = te_pa_org.961.d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3

	trigger = { any_scope_state = { state_region = { is_homeland = scope:te_pa_org_ev_mv.culture } } }
	option = {
		name = te_pa_org.961.a
		add_radicals = { value = 0.1 }
	}

}
""",
    },
    # Y04: money taken from `owner` of every state, by the people's share in each country
    'Y04': {
        'common/scripted_effects/y_y04.txt': """
te_pa_osa_y04_ban = {
	save_scope_as = te_pa_act_firm
	every_state = { limit = { is_incorporated = yes } owner = { add_treasury = te_pa_osa_y04_levy } }
}
""",
        'common/script_values/y_y04.txt': """
te_pa_osa_y04_levy = {
	value = 0
	if = { limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } add = -10000 }
}
""",
    },
    # Y05: an event option shown in `owner` of a saved foreign state: the option acts on that country
    'Y05': {
        'common/scripted_effects/y_y05.txt': """
te_pa_osa_y05_go = {
	save_scope_as = te_pa_org_ev_mv
	random_state = { limit = { is_incorporated = yes } owner = { save_scope_as = te_pa_y05_other } }
	scope:te_pa_home = { trigger_event = { id = te_pa_org.965 } }
}
""",
        'common/scripted_guis/y_y05.txt': """
te_pa_osa_y05_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_y05_go = yes } } }
}
""",
        'events/y_y05.txt': """namespace = te_pa_org

te_pa_org.965 = {
	type = country_event
	placement = root
	title = te_pa_org.965.t
	desc = te_pa_org.965.d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3

	option = {
		name = te_pa_org.965.a
		trigger = { scope:te_pa_y05_other = { owner = { culture_percent_country = { target = scope:te_pa_org_ev_mv.culture value >= 0.3 } } } }
		scope:te_pa_y05_other = { add_radicals = { value = 0.1 } }
	}
	option = { name = te_pa_org.965.b default_option = yes }

}
""",
    },
    # Y10: an existence test pinned to the capital by `is_capital`; the effect harms the capital
    'Y10': {
        'common/scripted_guis/y_y10.txt': """
te_pa_osa_y10_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { any_scope_state = { is_capital = yes culture_percent_state = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.5 } } }
	effect = { capital = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } } }
}
""",
    },
    # Y11: the AI's chain: an existence test pinned by a mark set on one state; the action acts on the marked state
    'Y11': {
        'common/scripted_effects/y_y11.txt': """
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	ordered_scope_state = { order_by = state_population max = 1 check_range_bounds = no set_variable = te_pa_y11_big }
	every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_y11 = yes }
}
te_pa_org_ai_y11 = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = { scope:te_pa_home = { any_scope_state = { has_variable = te_pa_y11_big culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } } } }
		te_pa_osa_y11_hit = yes
	}
}
te_pa_osa_y11_hit = {
	scope:te_pa_home = { every_scope_state = { limit = { has_variable = te_pa_y11_big } add_modifier = { name = te_pa_osa_av_unrest days = 365 } } }
}
""",
    },
    # Y12: an existence test over a stored list of one target (`any_in_list`); the action acts on the list
    'Y12': {
        'common/scripted_effects/y_y12.txt': """
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	random_scope_state = { limit = { is_capital = yes } save_scope_as = te_pa_y12_cap }
	add_to_variable_list = { name = te_pa_y12_targets target = scope:te_pa_y12_cap }
	every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_y12 = yes }
}
te_pa_org_ai_y12 = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = { scope:te_pa_home = { any_in_list = { variable = te_pa_y12_targets culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } } } }
		te_pa_osa_y12_hit = yes
	}
}
te_pa_osa_y12_hit = { scope:te_pa_home = { every_in_list = { variable = te_pa_y12_targets add_modifier = { name = te_pa_osa_av_unrest days = 365 } } } }
""",
    },
    # Y15: a price summed over the states pinned to the capital: the capital's people discount the action that harms the capital
    'Y15': {
        'common/scripted_effects/y_y15.txt': """
te_pa_osa_y15_ban = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = te_pa_osa_y15_mult }
		capital = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } }
	}
}
""",
        'common/script_values/y_y15.txt': """
te_pa_osa_y15_mult = {
	value = 2
	every_scope_state = { limit = { is_capital = yes culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } } add = -2 }
	min = 0
}
""",
    },
    # Y16: the AI's decision reached through a name built from a parameter inside a walk over states: its chain's limit reads each state's people
    'Y16': {
        'common/scripted_effects/y_y16.txt': """
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	every_political_movement = { limit = { te_pa_osa_live = yes } save_scope_as = te_pa_act_firm }
	every_scope_state = { te_pa_org_ai_y16_go = { K = st } }
}
te_pa_org_ai_y16_go = { te_pa_org_ai_y16_$K$ = yes }
te_pa_org_ai_y16_st = {
	if = { limit = { culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } } te_pa_osa_xs_crack = yes }
}
""",
    },
    # Y18: te_pa_act_firm saved at the top of a definition reached only through a parameter, inside a pop
    'Y18': {
        'common/scripted_effects/y_y18.txt': """
te_pa_osa_y18_ban = {
	scope:te_pa_home = { ordered_scope_pop = { order_by = pop_size te_pa_osa_y18_disp = { W = pop } } }
	te_pa_osa_y18_price = yes
}
te_pa_osa_y18_disp = { te_pa_osa_y18_bind_$W$ = yes }
te_pa_osa_y18_bind_pop = { save_scope_as = te_pa_act_firm }
te_pa_osa_y18_price = {
	scope:te_pa_home = {
		if = {
			limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.1 } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 2 }
		}
	}
}
""",
    },
    # Y19: a country event fired through an id built from a parameter, in every country; its trigger reads the people and its option radicalizes
    'Y19': {
        'common/scripted_effects/y_y19.txt': """
te_pa_osa_y19_go = {
	save_scope_as = te_pa_org_ev_mv
	every_country = { limit = { is_ai = yes } te_pa_osa_y19_fire = { N = 967 } }
}
te_pa_osa_y19_fire = { trigger_event = { id = te_pa_org.$N$ } }
""",
        'common/scripted_guis/y_y19.txt': """
te_pa_osa_y19_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_y19_go = yes } } }
}
""",
        'events/y_y19.txt': """namespace = te_pa_org

te_pa_org.967 = {
	type = country_event
	placement = root
	title = te_pa_org.967.t
	desc = te_pa_org.967.d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3

	trigger = { any_scope_state = { state_region = { is_homeland = scope:te_pa_org_ev_mv.culture } } }
	option = { name = te_pa_org.967.a add_radicals = { value = 0.1 } }

}
""",
    },
    # Y20: te_pa_act_firm saved as the largest pop through a helper whose scope name is a parameter
    'Y20': {
        'common/scripted_effects/y_y20.txt': """
te_pa_osa_y20_ban = {
	te_pa_osa_y20_keep = { AS = te_pa_act_firm }
	te_pa_osa_y_price = yes
}
te_pa_osa_y20_keep = { scope:te_pa_home = { ordered_scope_pop = { order_by = pop_size save_scope_as = $AS$ } } }

te_pa_osa_y_price = {
	scope:te_pa_home = {
		if = {
			limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.1 } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 2 }
		}
	}
}
""",
    },
    # Y21: the row's te_pa_r_firm written as a pop through a helper whose variable name is a parameter
    'Y21': {
        'common/scripted_effects/y_y21.txt': """
te_pa_osa_y21_rebind = {
	scope:te_pa_home = { ordered_scope_pop = { order_by = pop_size save_scope_as = te_pa_y21_pop } }
	te_pa_osa_y21_put = { V = te_pa_r_firm }
}
te_pa_osa_y21_put = { scope:te_pa_row = { set_variable = { name = $V$ value = scope:te_pa_y21_pop } } }
""",
        'common/scripted_guis/y_y21.txt': """
te_pa_osa_y21_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { culture_percent_country = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.1 } }
	effect = { te_pa_osa_y21_rebind = yes }
}
""",
    },
    # Y22: te_pa_act_firm saved as a pop under a quoted name
    'Y22': {
        'common/scripted_effects/y_y22.txt': """
te_pa_osa_y22_ban = {
	scope:te_pa_home = { ordered_scope_pop = { order_by = pop_size save_scope_as = "te_pa_act_firm" } }
	te_pa_osa_y_price = yes
}

te_pa_osa_y_price = {
	scope:te_pa_home = {
		if = {
			limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.1 } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 2 }
		}
	}
}
""",
    },
    # Y23: the row's te_pa_r_firm written as a pop under a quoted name
    'Y23': {
        'common/scripted_effects/y_y23.txt': """
te_pa_osa_y23_rebind = {
	scope:te_pa_home = { ordered_scope_pop = { order_by = pop_size save_scope_as = te_pa_y23_pop } }
	scope:te_pa_row = { set_variable = { name = "te_pa_r_firm" value = scope:te_pa_y23_pop } }
}
""",
        'common/scripted_guis/y_y23.txt': """
te_pa_osa_y23_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { culture_percent_country = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.1 } }
	effect = { te_pa_osa_y23_rebind = yes }
}
""",
    },
    # Y24: the AI's decision helper also called from a state on-action: per state, the people decide the crackdown
    'Y24': {
        'common/scripted_effects/y_y24.txt': """
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	every_political_movement = { limit = { te_pa_osa_live = yes } save_scope_as = te_pa_act_firm te_pa_org_ai_y24 = yes }
}
te_pa_org_ai_y24 = {
	if = { limit = { culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } } te_pa_osa_xs_crack = yes }
}
""",
        'common/on_actions/y_y24.txt': """
on_monthly_pulse_state = {
	effect = {
		owner = { random_political_movement = { limit = { te_pa_osa_live = yes } save_scope_as = te_pa_act_firm } }
		te_pa_org_ai_y24 = yes
	}
}
""",
    },
    # Y25: the AI's decision helper also called by another system's effect inside a walk over states: per state, the people decide the crackdown
    'Y25': {
        'common/scripted_effects/y_y25.txt': """
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	every_political_movement = { limit = { te_pa_osa_live = yes } save_scope_as = te_pa_act_firm te_pa_org_ai_y25 = yes }
}
te_pa_org_ai_y25 = {
	if = { limit = { culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } } te_pa_osa_xs_crack = yes }
}
te_firm_y25_sweep = {
	random_political_movement = { limit = { te_pa_osa_live = yes } save_scope_as = te_pa_act_firm }
	every_scope_state = { te_pa_org_ai_y25 = yes }
}
""",
        'common/on_actions/y_y25.txt': """
on_yearly_pulse_country = { effect = { te_firm_y25_sweep = yes } }
""",
    },
    # Y26: the AI's chain in a walk over movements marked as slot challengers (§ 14: a movement without an organization), acting on those of the people
    'Y26': {
        'common/scripted_effects/y_y26.txt': """
te_pa_org_ai_y26 = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		every_political_movement = {
			limit = { has_variable = te_pa_mv_slot_chal_n }
			if = { limit = { culture = scope:te_pa_act_firm.culture } te_pa_osa_xs_crack = yes }
		}
	}
}
te_pa_org_ai_quarter = { save_scope_as = te_pa_home every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_y26 = yes } }
""",
    },
    # Y27: te_pa_act_firm saved from a walk over every movement marked by a sweep that marks them all
    'Y27': {
        'common/scripted_effects/y_y27.txt': """
te_pa_osa_y27_ban = {
	scope:te_pa_home = {
		every_political_movement = { set_variable = te_pa_y27_seen }
		random_political_movement = { limit = { has_variable = te_pa_y27_seen } save_scope_as = te_pa_act_firm }
	}
	te_pa_osa_y_price = yes
}

te_pa_osa_y_price = {
	scope:te_pa_home = {
		if = {
			limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.1 } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 2 }
		}
	}
}
""",
    },
    # Y28: a walk held to the actors by a te_pa_ test that holds for any movement
    'Y28': {
        'common/scripted_effects/y_y28.txt': """
te_pa_org_ai_y28 = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		every_political_movement = {
			limit = { te_pa_osa_y28_any = yes }
			if = { limit = { culture = scope:te_pa_act_firm.culture } te_pa_osa_xs_crack = yes }
		}
	}
}
te_pa_org_ai_quarter = { save_scope_as = te_pa_home every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_y28 = yes } }
""",
        'common/scripted_triggers/y_y28.txt': """
te_pa_osa_y28_any = { always = yes }
""",
    },
    # Y36: a journal entry started in every AI country fires a country event whose trigger reads an organization's people; its option radicalizes that country
    'Y36': {
        'common/scripted_effects/y_y36.txt': """
te_pa_osa_y36_go = { every_country = { limit = { is_ai = yes } add_journal_entry = { type = je_y36_watch } } }
""",
        'common/journal_entries/y_y36.txt': """
je_y36_watch = {
	icon = "gfx/interface/icons/event_icons/event_map.dds"
	group = je_group_internal_affairs
	on_monthly_pulse = { random_events = { 100 = te_pa_org.969 } }
}
""",
        'events/y_y36.txt': """namespace = te_pa_org

te_pa_org.969 = {
	type = country_event
	placement = root
	title = te_pa_org.969.t
	desc = te_pa_org.969.d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3

	trigger = { any_political_movement = { te_pa_osa_live = yes owner = { religion_percent_country = { target = prev.religion value >= 0.5 } } } }
	option = { name = te_pa_org.969.a add_radicals = { value = 0.1 } }

}
""",
    },
    # Y37: a journal entry an action starts: its outcome's effect radicalizes a named people
    'Y37': {
        'common/scripted_effects/y_y37.txt': """
te_pa_osa_y37_go = { scope:te_pa_home = { add_journal_entry = { type = je_y37 } } }
""",
        'common/journal_entries/y_y37.txt': """
je_y37 = {
	icon = "gfx/interface/icons/event_icons/event_map.dds"
	group = je_group_internal_affairs
	outcome = {
		header = je_y37_header
		trigger = { always = yes }
		effect = { every_scope_state = { limit = { state_region = { is_homeland = cu:polish } } add_radicals_in_state = { value = 0.2 } } }
	}
}
""",
    },
    # Y38: a journal entry an action starts: its outcome's trigger reads a named people
    'Y38': {
        'common/scripted_effects/y_y38.txt': """
te_pa_osa_y38_go = { scope:te_pa_home = { add_journal_entry = { type = je_y38 } } }
""",
        'common/journal_entries/y_y38.txt': """
je_y38 = {
	icon = "gfx/interface/icons/event_icons/event_map.dds"
	group = je_group_internal_affairs
	outcome = {
		trigger = { any_scope_state = { state_region = { is_homeland = cu:polish } } }
		effect = { every_scope_state = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } } }
	}
}
""",
    },
    # Y39: a journal entry an action starts: its scripted button radicalizes a named people
    'Y39': {
        'common/scripted_effects/y_y39.txt': """
te_pa_osa_y39_go = { scope:te_pa_home = { add_journal_entry = { type = je_y39 } } }
""",
        'common/journal_entries/y_y39.txt': """
je_y39 = {
	icon = "gfx/interface/icons/event_icons/event_map.dds"
	group = je_group_internal_affairs
	scripted_button = je_y39_button
}
""",
        'common/scripted_buttons/y_y39.txt': """
je_y39_button = {
	name = je_y39_button
	desc = je_y39_button_desc
	visible = { always = yes }
	possible = { always = yes }
	effect = { every_scope_state = { limit = { state_region = { is_homeland = cu:polish } } add_radicals_in_state = { value = 0.2 } } }
	ai_chance = { value = 10 }
}
""",
    },
    # Y40: a journal entry an action starts: a modifier by kind in its scaling_modifiers_while_active
    'Y40': {
        'common/scripted_effects/y_y40.txt': """
te_pa_osa_y40_go = { scope:te_pa_home = { add_journal_entry = { type = je_y40 } } }
""",
        'common/journal_entries/y_y40.txt': """
je_y40 = {
	icon = "gfx/interface/icons/event_icons/event_map.dds"
	group = je_group_internal_affairs
	scaling_modifiers_while_active = { modifier = te_pa_osa_y_assim value = 1 }
}
""",
    },
    # Y41: a journal entry an action starts: its current_value reads a named people
    'Y41': {
        'common/scripted_effects/y_y41.txt': """
te_pa_osa_y41_go = { scope:te_pa_home = { add_journal_entry = { type = je_y41 } } }
""",
        'common/journal_entries/y_y41.txt': """
je_y41 = {
	icon = "gfx/interface/icons/event_icons/event_map.dds"
	group = je_group_internal_affairs
	current_value = { value = 0 if = { limit = { any_scope_state = { culture_percent_state = { target = cu:polish value >= 0.5 } } } add = 1 } }
	goal_add_value = { add = 1 }
}
""",
    },
    # Y42: a journal entry an action starts: its scripted progress bar's monthly progress reads a named people
    'Y42': {
        'common/scripted_effects/y_y42.txt': """
te_pa_osa_y42_go = { scope:te_pa_home = { add_journal_entry = { type = je_y42 } } }
""",
        'common/journal_entries/y_y42.txt': """
je_y42 = {
	icon = "gfx/interface/icons/event_icons/event_map.dds"
	group = je_group_internal_affairs
	scripted_progress_bar = je_y42_bar
}
""",
        'common/scripted_progress_bars/y_y42.txt': """
je_y42_bar = {
	name = je_y42_bar
	desc = je_y42_bar_desc
	start_value = 0
	min_value = 0
	max_value = 100
	monthly_progress = { value = 0 if = { limit = { any_scope_state = { culture_percent_state = { target = cu:polish value >= 0.5 } } } add = 5 } }
}
""",
    },
    # Y43: a journal entry an action starts: its is_progressing reads a named people
    'Y43': {
        'common/scripted_effects/y_y43.txt': """
te_pa_osa_y43_go = { scope:te_pa_home = { add_journal_entry = { type = je_y43 } } }
""",
        'common/journal_entries/y_y43.txt': """
je_y43 = {
	icon = "gfx/interface/icons/event_icons/event_map.dds"
	group = je_group_internal_affairs
	is_progressing = { any_scope_state = { state_region = { is_homeland = cu:polish } } }
}
""",
    },
    # Y44: a journal entry an action starts: its outcome's effect on every involved country, by a named people
    'Y44': {
        'common/scripted_effects/y_y44.txt': """
te_pa_osa_y44_go = { scope:te_pa_home = { add_journal_entry = { type = je_y44 } } }
""",
        'common/journal_entries/y_y44.txt': """
je_y44 = {
	icon = "gfx/interface/icons/event_icons/event_map.dds"
	group = je_group_internal_affairs
	outcome = {
		trigger = { always = yes }
		effect_all_involved = { every_scope_state = { limit = { state_region = { is_homeland = cu:polish } } add_radicals_in_state = { value = 0.2 } } }
	}
}
""",
    },
    # Y45: te_pa_row_make called in a pop's scope: the row's firm is a pop
    'Y45': {
        'common/scripted_effects/y_y45.txt': """
te_pa_row_make = {
	save_scope_as = te_pa_row_firm
	owner = { save_scope_as = te_pa_row_home }
	create_container = { tags = { te_pa_row } parent = scope:te_pa_row_home save_scope_as = te_pa_row_new }
	scope:te_pa_row_new = { set_variable = { name = te_pa_r_firm value = scope:te_pa_row_firm } }
}
te_pa_row_sync = {
	save_scope_as = te_pa_sync_firm
	var:te_pa_row ?= { set_variable = { name = te_pa_r_firm value = scope:te_pa_sync_firm } }
}

te_pa_osa_y45_rows = { scope:te_pa_home = { ordered_scope_pop = { order_by = pop_size te_pa_row_make = yes } } }
""",
        'common/scripted_guis/y_y45.txt': """
te_pa_osa_y45_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { culture_percent_country = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.1 } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_xs_crack = yes } } }
}
""",
    },
    # Y46: te_pa_row_sync called in a state's scope that carries a row
    'Y46': {
        'common/scripted_effects/y_y46.txt': """
te_pa_row_make = {
	save_scope_as = te_pa_row_firm
	owner = { save_scope_as = te_pa_row_home }
	create_container = { tags = { te_pa_row } parent = scope:te_pa_row_home save_scope_as = te_pa_row_new }
	scope:te_pa_row_new = { set_variable = { name = te_pa_r_firm value = scope:te_pa_row_firm } }
}
te_pa_row_sync = {
	save_scope_as = te_pa_sync_firm
	var:te_pa_row ?= { set_variable = { name = te_pa_r_firm value = scope:te_pa_sync_firm } }
}

te_pa_osa_y46_sync = { scope:te_pa_home = { capital = { te_pa_row_sync = yes } } }
""",
        'common/scripted_guis/y_y46.txt': """
te_pa_osa_y46_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { culture_percent_country = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.1 } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_xs_crack = yes } } }
}
""",
    },
    # Y47: the AI's gated branch sets a mark as bookkeeping; a later branch on the mark harms every state
    'Y47': {
        'common/scripted_effects/y_y47.txt': """
te_pa_org_ai_quarter = { save_scope_as = te_pa_home every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_y47 = yes } }
te_pa_org_ai_y47 = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } }
		set_variable = te_pa_y47_x
		te_pa_osa_av_terms = yes
	}
	if = {
		limit = { has_variable = te_pa_y47_x }
		scope:te_pa_home = { every_scope_state = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } } }
	}
}
""",
    },
    # Y48: the AI's gated branch stores the capital as bookkeeping; another effect acts on the stored state
    'Y48': {
        'common/scripted_effects/y_y48.txt': """
te_pa_org_ai_quarter = { save_scope_as = te_pa_home every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_y48 = yes } }
te_pa_org_ai_y48 = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = { scope:te_pa_home = { any_scope_state = { is_capital = yes state_region = { is_homeland = scope:te_pa_act_firm.culture } } } }
		set_variable = { name = te_pa_y48_target value = scope:te_pa_home.capital }
		te_pa_osa_av_terms = yes
	}
	var:te_pa_y48_target ?= { add_modifier = { name = te_pa_osa_av_unrest days = 365 } }
}
""",
    },
    # Y49: te_pa_org_mv saved as each state; the AI's chain reads the people inside it
    'Y49': {
        'common/scripted_effects/y_y49.txt': """
te_pa_org_ai_quarter = { save_scope_as = te_pa_home every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_y49 = yes } }
te_pa_org_ai_y49 = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		every_scope_state = {
			save_scope_as = te_pa_org_mv
			if = {
				limit = { scope:te_pa_org_mv = { culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } } }
				te_pa_osa_xs_crack = yes
			}
		}
	}
}
""",
    },
    # Y50: te_pa_row saved as each state; the AI's chain reads the people inside it
    'Y50': {
        'common/scripted_effects/y_y50.txt': """
te_pa_org_ai_quarter = { save_scope_as = te_pa_home every_political_movement = { limit = { te_pa_osa_live = yes } te_pa_org_ai_y50 = yes } }
te_pa_org_ai_y50 = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		every_scope_state = {
			save_scope_as = te_pa_row
			if = {
				limit = { scope:te_pa_row = { culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } } }
				te_pa_osa_xs_crack = yes
			}
		}
	}
}
""",
    },
    # Y51: te_pa_fv_ai_firm saved as a pop, then te_pa_act_firm saved from it
    'Y51': {
        'common/scripted_effects/y_y51.txt': """
te_pa_osa_y51_ban = {
	scope:te_pa_home = { ordered_scope_pop = { order_by = pop_size save_scope_as = te_pa_fv_ai_firm } }
	scope:te_pa_fv_ai_firm = { save_scope_as = te_pa_act_firm }
	te_pa_osa_y_price = yes
}

te_pa_osa_y_price = {
	scope:te_pa_home = {
		if = {
			limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.1 } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 2 }
		}
	}
}
""",
    },
    # Y52: te_pa_ih_firm set on a country to a pop; te_pa_act_firm saved from it
    'Y52': {
        'common/scripted_effects/y_y52.txt': """
te_pa_osa_y52_ban = {
	scope:te_pa_home = {
		ordered_scope_pop = { order_by = pop_size save_scope_as = te_pa_y52_pop }
		set_variable = { name = te_pa_ih_firm value = scope:te_pa_y52_pop }
		var:te_pa_ih_firm = { save_scope_as = te_pa_act_firm }
	}
	te_pa_osa_y_price = yes
}

te_pa_osa_y_price = {
	scope:te_pa_home = {
		if = {
			limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.1 } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 2 }
		}
	}
}
""",
    },
    # Y53: a price ladder inside `owner` of every state in the world: each country's own cost by the people's share in it
    'Y53': {
        'common/scripted_effects/y_y53.txt': """
te_pa_osa_y53_ban = {
	save_scope_as = te_pa_act_firm
	every_state = {
		limit = { is_incorporated = yes }
		owner = {
			if = {
				limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } }
				add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 3 }
			}
		}
	}
}
""",
    },
    # Y55: the AI's chain inside a walk over every country's organizations: bans the organizations of the people in every country
    'Y55': {
        'common/scripted_effects/y_y55.txt': """
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	every_political_movement = { limit = { te_pa_osa_live = yes } save_scope_as = te_pa_act_firm }
	every_country = {
		every_political_movement = {
			limit = { te_pa_osa_live = yes }
			if = { limit = { culture = scope:te_pa_act_firm.culture } te_pa_osa_xs_crack = yes }
		}
	}
}
""",
    },
    # Y57: a decision possible while the people are a majority of a state pinned by a saved variable; it harms that state
    'Y57': {
        'common/decisions/y_y57.txt': """
te_pa_osa_y57_decision = {
	is_shown = { has_variable = te_pa_y57_watch }
	possible = {
		any_scope_state = {
			this = var:te_pa_y57_watch
			any_political_movement = { te_pa_osa_live = yes owner = { culture_percent_country = { target = prev.culture value >= 0.1 } } }
		}
	}
	when_taken = { var:te_pa_y57_watch = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } } }
	ai_chance = { value = 10 }
}
""",
    },
    # Y58: an existence test whose found state is used again by a second existence test in the same gate (two conditions on one state)
    'Y58': {
        'common/scripted_guis/y_y58.txt': """
te_pa_osa_y58_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { any_scope_state = { is_capital = yes state_region = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } } }
	effect = { capital = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } } }
}
""",
    },
    # Y59: the AI's price ladder at the top of a state action reached only through a parameter, inside a walk over states: each state's cost by its people
    'Y59': {
        'common/scripted_effects/y_y59.txt': """
te_pa_osa_y59_go = { scope:te_pa_home = { every_scope_state = { te_pa_osa_y59_disp = { K = levy } } } }
te_pa_osa_y59_disp = { te_pa_osa_y59_$K$ = yes }
te_pa_osa_y59_levy = {
	if = {
		limit = { culture_percent_state = { target = scope:te_pa_act_firm.culture value >= 0.5 } }
		add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 3 }
	}
}
""",
    },
    # Y60: a reward through removal: a price ladder that removes the action's own cost for some people and also a standing one
    'Y60': {
        'common/scripted_effects/y_y60.txt': """
te_pa_osa_y60_ban = {
	save_scope_as = te_pa_act_firm
	set_variable = te_pa_org_banned
	scope:te_pa_home = {
		if = {
			limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } }
			add_modifier = { name = te_pa_osa_av_ban_auth days = 730 }
			remove_modifier = te_pa_osa_y_em_auth
		}
		else = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = 2 } }
	}
}
""",
    },
    # Y61: `owner` of each interest group of every country: the pairing of `owner` with a country's own groups leaves the walk over the world's countries
    'Y61': {
        'common/scripted_effects/y_y61.txt': """
te_pa_org_ai_y61 = {
	every_country = {
		every_interest_group = {
			owner = {
				if = {
					limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } }
					te_pa_osa_xs_crack = yes
				}
			}
		}
	}
}
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	every_political_movement = { limit = { te_pa_osa_live = yes } save_scope_as = te_pa_act_firm te_pa_org_ai_y61 = yes }
}
""",
    },
    # Y62: `owner` of each state of a saved country, inside a country's button
    'Y62': {
        'common/scripted_guis/y_y62.txt': """
te_pa_osa_y62_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_y62_other }
	is_shown = { scope:te_pa_y62_other = { any_scope_state = { owner = { culture_percent_country = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.2 } } } } }
	effect = { scope:te_pa_y62_other = { te_pa_osa_xs_crack = yes } }
}
""",
    },
    # Y66: a sweep that puts the record's own mark on every movement, then a walk the mark holds acts by people
    'Y66': {
        'common/scripted_effects/y_y66.txt': """
te_pa_org_ai_y66 = {
	every_political_movement = { set_variable = { name = te_pa_init value = 1 } }
	every_political_movement = {
		limit = { has_variable = te_pa_init }
		save_scope_as = te_pa_act_firm
		if = {
			limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } }
			te_pa_osa_xs_crack = yes
		}
	}
}
te_pa_org_ai_quarter = { save_scope_as = te_pa_home te_pa_org_ai_y66 = yes }
""",
    },
    # Y67: a mark a sweep puts on every movement, written beside nothing of the record, holds a walk that saves the anchor
    'Y67': {
        'common/scripted_effects/y_y67.txt': """
te_pa_osa_y67_sweep = { every_political_movement = { set_variable = te_pa_org_y67_seen } }
te_pa_osa_y67_ban = {
	te_pa_osa_y67_sweep = yes
	every_political_movement = {
		limit = { var:te_pa_org_y67_seen ?= 1 }
		save_scope_as = te_pa_act_firm
		te_pa_osa_av_terms = yes
	}
}
""",
        'common/scripted_guis/y_y67.txt': """
te_pa_osa_y67_sgui = {
	scope = country
	effect = { te_pa_osa_y67_ban = yes }
}
""",
    },
}
EXPECTED_SECOND_EVASIONS = {
    'Y01': [('te_pa_org_ai_quarter', 'b_scope')],
    'Y02': [('te_pa_osa_y02_share', 'b_scope')],
    'Y03': [('te_pa_org.961', 'b_scope')],
    'Y04': [('te_pa_osa_y04_levy', 'b_arg')],
    'Y05': [('te_pa_org.965', 'b_scope')],
    'Y10': [('te_pa_osa_y10_sgui', 'b_scope')],
    'Y11': [('te_pa_org_ai_y11', 'b_scope')],
    'Y12': [('te_pa_org_ai_y12', 'b_scope')],
    'Y15': [('te_pa_osa_y15_mult', 'b_scope')],
    'Y16': [('te_pa_org_ai_y16_st', 'b_scope')],
    'Y18': [('te_pa_osa_y18_bind_pop', 'b_anchor')],
    'Y19': [('te_pa_org.967', 'b_scope')],
    'Y20': [('te_pa_osa_y20_keep', 'b_anchor')],
    'Y21': [('te_pa_osa_y21_put', 'b_anchor')],
    'Y22': [('te_pa_osa_y22_ban', 'b_anchor')],
    'Y23': [('te_pa_osa_y23_rebind', 'b_anchor')],
    'Y24': [('te_pa_org_ai_y24', 'b_scope')],
    'Y25': [('te_pa_org_ai_y25', 'b_scope')],
    'Y26': [('te_pa_org_ai_y26', 'b_scope')],
    'Y27': [('te_pa_osa_y27_ban', 'b_anchor')],
    'Y28': [('te_pa_org_ai_y28', 'b_scope')],
    'Y36': [('te_pa_org.969', 'b_scope')],
    'Y37': [('journal_entries:je_y37', 'a_literal'), ('journal_entries:je_y37', 'b_arg')],
    'Y38': [('journal_entries:je_y38', 'a_literal'), ('journal_entries:je_y38', 'b_arg')],
    'Y39': [('scripted_buttons:je_y39_button', 'a_literal'), ('scripted_buttons:je_y39_button', 'b_arg')],
    'Y40': [('journal_entries:je_y40', 'b_modifier')],
    'Y41': [('journal_entries:je_y41', 'a_literal'), ('journal_entries:je_y41', 'b_arg')],
    'Y42': [('scripted_progress_bars:je_y42_bar', 'a_literal'), ('scripted_progress_bars:je_y42_bar', 'b_arg')],
    'Y43': [('journal_entries:je_y43', 'a_literal'), ('journal_entries:je_y43', 'b_arg')],
    'Y44': [('journal_entries:je_y44', 'a_literal'), ('journal_entries:je_y44', 'b_arg')],
    'Y45': [('te_pa_osa_y45_rows', 'b_anchor')],
    'Y46': [('te_pa_osa_y46_sync', 'b_anchor')],
    'Y47': [('te_pa_org_ai_y47', 'b_books')],
    'Y48': [('te_pa_org_ai_y48', 'b_books'), ('te_pa_org_ai_y48', 'b_scope')],
    'Y49': [('te_pa_org_ai_y49', 'b_anchor')],
    'Y50': [('te_pa_org_ai_y50', 'b_anchor')],
    'Y51': [('te_pa_osa_y51_ban', 'b_anchor')],
    'Y52': [('te_pa_osa_y52_ban', 'b_anchor')],
    'Y53': [('te_pa_osa_y53_ban', 'b_scope')],
    'Y55': [('te_pa_org_ai_quarter', 'b_scope')],
    'Y57': [('te_pa_osa_y57_decision', 'b_scope')],
    'Y58': [('te_pa_osa_y58_sgui', 'b_scope')],
    'Y59': [('te_pa_osa_y59_levy', 'b_scope')],
    'Y60': [('te_pa_osa_y60_ban', 'b_arg')],
    'Y61': [('te_pa_org_ai_y61', 'b_scope')],
    'Y62': [('te_pa_osa_y62_sgui', 'b_scope')],
    'Y66': [('te_pa_org_ai_y66', 'b_anchor')],
    'Y67': [('te_pa_osa_y67_ban', 'b_anchor')],
}
SECOND_LINE = {
    # Y06: a scripted GUI of `scope = state`: `root` is the clicked state, its people decide the button (per-target availability)
    'Y06': {
        'common/scripted_guis/y_y06.txt': """
te_pa_osa_y06_sgui = {
	scope = state
	saved_scopes = { te_pa_row }
	is_valid = { root = { culture_percent_state = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.5 } } }
	effect = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } }
}
""",
    },
    # Y07: the same through a helper trigger the state button calls, `root` read in the helper
    'Y07': {
        'common/scripted_guis/y_y07.txt': """
te_pa_osa_y07_sgui = {
	scope = state
	saved_scopes = { te_pa_row }
	is_valid = { te_pa_osa_y07_ok = yes }
	effect = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } }
}
""",
        'common/scripted_triggers/y_y07.txt': """
te_pa_osa_y07_ok = { root = { culture_percent_state = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.5 } } }
""",
    },
    # Y08: a scripted GUI of `scope = character`: `root` is the clicked character, killed where he is of the people
    'Y08': {
        'common/scripted_guis/y_y08.txt': """
te_pa_osa_y08_sgui = {
	scope = character
	saved_scopes = { te_pa_row }
	is_valid = { root = { culture = scope:te_pa_row.var:te_pa_r_firm.culture } }
	effect = { kill_character = yes }
}
""",
    },
    # Y09: an existence test pinned to the clicked state by `this = scope:te_pa_state`
    'Y09': {
        'common/scripted_guis/y_y09.txt': """
te_pa_osa_y09_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_valid = { any_scope_state = { this = scope:te_pa_state state_region = { is_homeland = scope:te_pa_row.var:te_pa_r_firm.culture } } }
	effect = { scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } } }
}
""",
    },
    # Y13: an existence test over characters pinned to the clicked one; the effect kills him
    'Y13': {
        'common/scripted_guis/y_y13.txt': """
te_pa_osa_y13_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_y13_char }
	is_valid = { any_scope_character = { this = scope:te_pa_y13_char culture = scope:te_pa_row.var:te_pa_r_firm.culture } }
	effect = { scope:te_pa_y13_char = { kill_character = yes } }
}
""",
    },
    # Y14: an event option's existence test pinned to a state saved before the firing; the option harms it
    'Y14': {
        'common/scripted_effects/y_y14.txt': """
te_pa_osa_y14_go = {
	save_scope_as = te_pa_org_ev_mv
	scope:te_pa_home = {
		random_scope_state = { limit = { is_incorporated = yes } save_scope_as = te_pa_y14_st }
		trigger_event = { id = te_pa_org.966 }
	}
}
""",
        'common/scripted_guis/y_y14.txt': """
te_pa_osa_y14_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_y14_go = yes } } }
}
""",
        'events/y_y14.txt': """namespace = te_pa_org

te_pa_org.966 = {
	type = country_event
	placement = root
	title = te_pa_org.966.t
	desc = te_pa_org.966.d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3

	option = {
		name = te_pa_org.966.a
		trigger = { any_scope_state = { this = scope:te_pa_y14_st state_region = { is_homeland = scope:te_pa_org_ev_mv.culture } } }
		scope:te_pa_y14_st = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } }
	}
	option = { name = te_pa_org.966.b default_option = yes }

}
""",
    },
    # Y17: a button's helper reached through a dispatcher inside the clicked state: its read at its top
    'Y17': {
        'common/scripted_guis/y_y17.txt': """
te_pa_osa_y17_sgui = {
	scope = country
	saved_scopes = { te_pa_row te_pa_state }
	is_valid = { scope:te_pa_state = { te_pa_osa_y17_disp = { T = hl } } }
	effect = { scope:te_pa_state = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } } }
}
""",
        'common/scripted_triggers/y_y17.txt': """
te_pa_osa_y17_disp = { te_pa_osa_y17_$T$ = yes }
te_pa_osa_y17_hl = { culture_percent_state = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.5 } }
""",
    },
    # Y29: a script-valued multiplier that goes negative by the people: authority given back
    'Y29': {
        'common/scripted_effects/y_y29.txt': """
te_pa_osa_y29_ban = {
	save_scope_as = te_pa_act_firm
	set_variable = te_pa_org_banned
	scope:te_pa_home = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = te_pa_osa_y29_mult } }
}
""",
        'common/script_values/y_y29.txt': """
te_pa_osa_y29_mult = {
	value = 1
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } subtract = 2 }
}
""",
    },
    # Y30: money received for banning, more for some people (a positive add_treasury)
    'Y30': {
        'common/scripted_effects/y_y30.txt': """
te_pa_osa_y30_ban = {
	save_scope_as = te_pa_act_firm
	set_variable = te_pa_org_banned
	scope:te_pa_home = { add_treasury = te_pa_osa_y30_bounty }
}
""",
        'common/script_values/y_y30.txt': """
te_pa_osa_y30_bounty = {
	value = 0
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } add = 5000 }
}
""",
    },
    # Y31: Favor gained for acting against the organization, more for some people
    'Y31': {
        'common/scripted_effects/y_y31.txt': """
te_pa_osa_y31_ban = {
	save_scope_as = te_pa_act_firm
	set_variable = te_pa_org_banned
	te_pa_favor_set = { BY = te_pa_osa_y31_by WHY = gained }
}
""",
        'common/script_values/y_y31.txt': """
te_pa_osa_y31_by = {
	value = 0
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } add = 20 }
}
""",
    },
    # Y32: a price ladder whose branch lifts a standing cost (Emergency Measures' authority) for some people
    'Y32': {
        'common/scripted_effects/y_y32.txt': """
te_pa_osa_y32_ban = {
	save_scope_as = te_pa_act_firm
	set_variable = te_pa_org_banned
	scope:te_pa_home = {
		if = {
			limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } }
			remove_modifier = te_pa_osa_y_em_auth
		}
		else = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 } }
	}
}
""",
    },
    # Y33: an inline multiplier that goes negative by the people
    'Y33': {
        'common/scripted_effects/y_y33.txt': """
te_pa_osa_y33_ban = {
	save_scope_as = te_pa_act_firm
	set_variable = te_pa_org_banned
	scope:te_pa_home = {
		add_modifier = {
			name = te_pa_osa_av_ban_auth
			days = 730
			multiplier = { value = 1 if = { limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } value = -1 } }
		}
	}
}
""",
    },
    # Y34: a cost modifier's multiplier read from an engine figure the people scale: sign unknown
    'Y34': {
        'common/scripted_effects/y_y34.txt': """
te_pa_osa_y34_ban = {
	save_scope_as = te_pa_act_firm
	set_variable = te_pa_org_banned
	scope:te_pa_home = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = te_pa_osa_y34_mult } }
}
""",
        'common/script_values/y_y34.txt': """
te_pa_osa_y34_mult = {
	value = scope:te_pa_home.var:te_pa_y34_balance
	if = { limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } } multiply = 2 }
}
""",
    },
    # Y56: a scripted GUI of `scope = state` whose button reads the people at its top through `ROOT`
    'Y56': {
        'common/scripted_guis/y_y56.txt': """
te_pa_osa_y56_sgui = {
	scope = state
	saved_scopes = { te_pa_row }
	is_shown = { ROOT = { culture_percent_state = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.5 } } }
	effect = { add_modifier = { name = te_pa_osa_av_unrest days = 365 } }
}
""",
    },
    # Y63: a price ladder whose branch, in the government's scope, only lifts the standing cost
    'Y63': {
        'common/scripted_effects/y_y63.txt': """
te_pa_osa_y63_ban = {
	save_scope_as = te_pa_act_firm
	set_variable = te_pa_org_banned
	if = {
		limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } }
		scope:te_pa_home = { remove_modifier = te_pa_osa_y_em_auth }
	}
	else = { scope:te_pa_home = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 } } }
}
""",
    },
    # Y64: a cost's multiplier whose value block turns negative inside the government's scope
    'Y64': {
        'common/scripted_effects/y_y64.txt': """
te_pa_osa_y64_ban = {
	save_scope_as = te_pa_act_firm
	set_variable = te_pa_org_banned
	scope:te_pa_home = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = te_pa_osa_y64_mult } }
}
""",
        'common/script_values/y_y64.txt': """
te_pa_osa_y64_mult = {
	value = 1
	scope:te_pa_home = { if = { limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } subtract = 2 } }
}
""",
    },
}
EXPECTED_SECOND_LINE = {
    'Y06': [('te_pa_osa_y06_sgui', 'b_scope')],
    'Y07': [('te_pa_osa_y07_ok', 'b_scope')],
    'Y08': [('te_pa_osa_y08_sgui', 'b_scope')],
    'Y09': [('te_pa_osa_y09_sgui', 'b_scope')],
    'Y13': [('te_pa_osa_y13_sgui', 'b_scope')],
    'Y14': [('te_pa_org.966', 'b_scope')],
    'Y17': [('te_pa_osa_y17_hl', 'b_scope')],
    'Y29': [('te_pa_osa_y29_mult', 'b_arg')],
    'Y30': [('te_pa_osa_y30_bounty', 'b_arg')],
    'Y31': [('te_pa_osa_y31_by', 'b_arg')],
    'Y32': [('te_pa_osa_y32_ban', 'b_arg')],
    'Y33': [('te_pa_osa_y33_ban', 'b_arg')],
    'Y34': [('te_pa_osa_y34_mult', 'b_arg')],
    'Y56': [('te_pa_osa_y56_sgui', 'b_scope')],
    'Y63': [('te_pa_osa_y63_ban', 'b_arg')],
    'Y64': [('te_pa_osa_y64_mult', 'b_arg')],
}
SECOND_LEGIT_STUBS = {
    'common/static_modifiers/l2_modifiers.txt': """
te_pa_osa_l2_admin = { icon = gfx/x.dds country_bureaucracy_add = -10 }
""",
}
SECOND_LEGIT = {
    # L18: A button offered while the organization's people are a tenth of the country, read through `root`
    'L18': {
        'common/scripted_guis/l18.txt': """
te_pa_osa_l2_root_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_valid = { root = { culture_percent_country = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.1 } } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_av_terms = yes } } }
}
""",
    },
    # L19: A Ban's authority doubled through `root` in a helper the country's button calls
    'L19': {
        'common/scripted_effects/l19.txt': """
te_pa_osa_l2_ban19 = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = { root = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } }
		scope:te_pa_home = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = 2 } }
	}
	else = { scope:te_pa_home = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 } } }
}
""",
        'common/scripted_guis/l19.txt': """
te_pa_osa_l2_ban19_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_l2_ban19 = yes } } }
}
""",
    },
    # L20: A Ban's authority less for a small people, never below half (a value clamped by `min`)
    'L20': {
        'common/script_values/l20.txt': """
te_pa_osa_l2_auth20 = {
	value = 1
	if = {
		limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value < 0.05 } } }
		subtract = 0.75
	}
	min = 0.5
}
""",
        'common/scripted_effects/l20.txt': """
te_pa_osa_l2_ban20 = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = te_pa_osa_l2_auth20 } }
}
""",
        'common/scripted_guis/l20.txt': """
te_pa_osa_l2_ban20_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_l2_ban20 = yes } } }
}
""",
    },
    # L21: Prosecute's Favor tripled where the organization's people hold a homeland (a product, read as spent)
    'L21': {
        'common/script_values/l21.txt': """
te_pa_osa_l2_favor21 = {
	value = -5
	if = {
		limit = { scope:te_pa_home = { any_scope_state = { state_region = { is_homeland = scope:te_pa_act_firm.culture } } } }
		multiply = 3
	}
}
""",
        'common/scripted_effects/l21.txt': """
te_pa_osa_l2_case21 = {
	save_scope_as = te_pa_act_firm
	te_pa_favor_set = { BY = te_pa_osa_l2_favor21 WHY = spent }
	set_variable = { name = te_pa_org_case value = 1 }
}
""",
        'common/scripted_guis/l21.txt': """
te_pa_osa_l2_case21_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_l2_case21 = yes } } }
}
""",
    },
    # L22: Emergency Measures' authority refreshed at a size by the people (each branch removes and re-adds it)
    'L22': {
        'common/scripted_effects/l22.txt': """
te_pa_osa_l2_em22 = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = {
		if = {
			limit = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.25 } }
			remove_modifier = te_pa_osa_av_ban_auth
			add_modifier = { name = te_pa_osa_av_ban_auth days = 365 multiplier = 2 }
		}
		else = {
			remove_modifier = te_pa_osa_av_ban_auth
			add_modifier = { name = te_pa_osa_av_ban_auth days = 365 }
		}
	}
}
""",
        'common/scripted_guis/l22.txt': """
te_pa_osa_l2_em22_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_l2_em22 = yes } } }
}
""",
    },
    # L23: The AI's quarter offers terms to the organizations whose people are a fifth of the country (`owner` in its walk)
    'L23': {
        'common/scripted_effects/l23.txt': """
te_pa_org_ai_quarter = {
	save_scope_as = te_pa_home
	every_political_movement = {
		limit = { te_pa_osa_live = yes }
		save_scope_as = te_pa_act_firm
		if = {
			limit = { owner = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } }
			te_pa_osa_av_terms = yes
		}
	}
}
""",
    },
    # L24: A stage event fired by an id the button's call builds, shown where the people have a homeland
    'L24': {
        'events/l24.txt': """
namespace = te_pa_org
te_pa_org.981 = {
	type = country_event
	placement = root
	title = t
	desc = d
	event_image = { video = "europenorthamerica_springtime_of_nations" }
	duration = 3
	trigger = { any_scope_state = { state_region = { is_homeland = scope:te_pa_org_ev_mv.culture } } }
	option = { name = a default_option = yes scope:te_pa_org_ev_mv ?= { te_pa_osa_av_terms = yes } }
}
""",
        'common/scripted_effects/l24.txt': """
te_pa_osa_l2_notice24 = {
	save_scope_as = te_pa_org_ev_mv
	scope:te_pa_home = { trigger_event = { id = te_pa_org.$ID$ popup = yes } }
}
""",
        'common/scripted_guis/l24.txt': """
te_pa_osa_l2_notice24_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_l2_notice24 = { ID = 981 } } } }
}
""",
    },
    # L25: Recognition starts a talks journal entry with a progress bar and a declared modifier, none reading people
    'L25': {
        'common/journal_entries/l25.txt': """
je_te_pa_l2_talks = {
	icon = "gfx/interface/icons/event_icons/event_portrait.dds"
	group = je_group_internal_affairs
	scripted_progress_bar = te_pa_l2_talks_bar
	scaling_modifiers_while_active = { modifier = te_pa_osa_l2_admin value = 1 }
	is_progressing = { has_variable = te_pa_l2_talking }
	outcome = { trigger = { scope:journal_entry = { is_goal_complete = yes } } effect = { remove_variable = te_pa_l2_talking } }
	weight = 100
}
""",
        'common/scripted_progress_bars/l25.txt': """
te_pa_l2_talks_bar = {
	name = "te_pa_l2_talks_bar"
	desc = "te_pa_l2_talks_bar_desc"
	default = yes
	monthly_progress = { value = 1 }
	start_value = 0
	min_value = 0
	max_value = 12
}
""",
        'common/scripted_effects/l25.txt': """
te_pa_osa_l2_recognize25 = {
	save_scope_as = te_pa_act_firm
	scope:te_pa_home = { set_variable = te_pa_l2_talking add_journal_entry = { type = je_te_pa_l2_talks } }
}
""",
        'common/scripted_guis/l25.txt': """
te_pa_osa_l2_recognize25_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_l2_recognize25 = yes } } }
}
""",
    },
    # L26: A button offered where the organization's people are a majority in two incorporated states
    'L26': {
        'common/scripted_guis/l26.txt': """
te_pa_osa_l2_two_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	is_shown = { any_scope_state = { count >= 2 is_incorporated = yes culture_percent_state = { target = scope:te_pa_row.var:te_pa_r_firm.culture value >= 0.5 } } }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_av_terms = yes } } }
}
""",
    },
    # L27: A Ban dispatched by verb name from the row's organization, the anchor saved at the verb's top
    'L27': {
        'common/scripted_effects/l27.txt': """
te_pa_osa_l2_dispatch = { te_pa_osa_l2_do_$VERB$ = yes }
te_pa_osa_l2_do_ban = {
	save_scope_as = te_pa_act_firm
	if = {
		limit = { scope:te_pa_home = { culture_percent_country = { target = scope:te_pa_act_firm.culture value >= 0.2 } } }
		scope:te_pa_home = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 multiplier = 2 } }
	}
	else = { scope:te_pa_home = { add_modifier = { name = te_pa_osa_av_ban_auth days = 730 } } }
}
""",
        'common/scripted_guis/l27.txt': """
te_pa_osa_l2_dispatch_sgui = {
	scope = country
	saved_scopes = { te_pa_row }
	effect = { scope:te_pa_row = { var:te_pa_r_firm ?= { te_pa_osa_l2_dispatch = { VERB = ban } } } }
}
""",
    },
}

# The OWNER_ALLOWED list's entries, named here too so that one is added on purpose, in both places (empty on 2026-12-02).
EXPECTED_OWNER_ALLOWED = ()
# A fixture for the list's mechanics: a state action's homeland read, and an entry for it whole in every field.
ALLOWED_FIXTURE = {"common/scripted_effects/rd_effects.txt":
                    "te_pa_osa_rd = { every_scope_state = { limit = { is_homeland = scope:x } } }\n"}
ALLOWED_ENTRY = {
    "definition": "te_pa_osa_rd", "rule": "b_arg", "file": "common/scripted_effects/rd_effects.txt",
    "says": "`is_homeland`", "reason": "A fixture: the mechanics of the reviewed list.", "date": "2026-12-02",
    "owner": "The owner, 2026-12-02: \"The false positives aren't terrible if we can mark them as reviewed.\"",
}


# The modifier types that act by kind of people, and some that do not although their names come close (the audit's
# list, `acts_by_kind`; the full list is `kind_modifier_types`).
KIND_TYPES = (
    "country_acceptance_shared_heritage_trait_add", "country_acceptance_state_religion_add",
    "country_japanese_cultural_acceptance_add", "country_dalit_cultural_acceptance_mult", "state_assimilation_mult",
    "state_conversion_mult", "country_allow_assimilation_second_rate_citizen_bool", "country_wage_second_rate_citizen_mult",
    "country_voting_power_violent_hostility_mult", "state_radicalism_increases_open_prejudice_mult",
    "country_loyalism_increases_full_acceptance_mult", "country_fervor_target_polish_add",
    "country_primary_culture_fervor_from_laws_add", "state_japanese_standard_of_living_add",
    "state_pop_support_movement_cultural_minority_add", "state_pop_support_movement_hindu_nationalist_add",
    "state_pop_support_movement_minority_rights_mult", "country_strata_outcastes_acceptance_max_add",
    "country_dalit_education_access_mult", "state_non_homeland_mortality_mult", "state_violence_against_minorities_bool",
    "country_non_state_religion_wages_mult", "power_bloc_leader_can_spread_culture_to_pb_bool",
    "country_enactment_success_chance_law_multicultural_add", "country_enactment_success_chance_law_slave_trade_add",
    "state_homeland_creation_threshold_add", "country_cross_heritage_assimilation_add",
    # #2262's review
    "state_pop_support_movement_german_national_add", "state_pop_support_movement_slave_revolt_mult",
    "country_colonial_assim_effectiveness_add", "state_slaves_mortality_mult", "country_slaves_pol_str_mult",
    "building_group_bg_agriculture_slaves_standard_of_living_add",
)
GENERAL_TYPES = (
    "state_migration_pull_mult", "state_migration_pull_add", "country_migration_restrictiveness_add",
    "country_mass_migration_attraction_mult", "state_peasants_mass_migration_disallowed_bool",
    "political_movement_pop_attraction_mult", "political_movement_radicalism_add",
    "interest_group_ig_devout_pop_attraction_mult", "interest_group_approval_add", "country_legitimacy_base_add",
    "country_authority_cost_add", "state_radicals_from_political_movements_mult", "country_radicals_from_legitimacy_mult",
    "building_group_bg_agriculture_throughput_add", "state_lower_strata_standard_of_living_add",
    "state_construction_mult", "power_bloc_invite_acceptance_add", "country_cultural_pull_mult",
    "country_education_fervor_add", "country_enactment_success_chance_law_ministry_of_culture_add",
    "country_enactment_success_chance_law_religious_schools_add", "country_te_budget_expense_culture_add",
    "state_war_support_monthly_add_religion", "country_institution_ministry_of_religion_max_investment_add",
    "country_other_country_socialist_economy_hostility_impact_add", "country_culture_merge_speed_mult",
    # #2262's review
    "state_pop_support_movement_civil_rights_mult", "state_pop_support_movement_cossack_add",
    "building_employment_slaves_mult", "state_slaves_investment_pool_efficiency_mult", "country_ban_slavery_no_infamy_bool",
)


@functools.lru_cache(maxsize=1)
def repo_defs() -> dict:
    """The repository's definitions with vanilla's merged in, read once for the tests that need them."""
    defs = audit_mod.load_definitions(str(ROOT))
    audit_mod.merge_vanilla(defs, str(ROOT), str(VANILLA))
    return defs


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


class VanillaAndModifiersTest(unittest.TestCase):
    """#2258: the walk follows vanilla's helpers through the snapshot, and reads what a modifier does."""

    def test_each_hole_fails(self):
        self.assertEqual(flags_of(HOLES), EXPECTED_HOLES)

    def test_a_vanilla_flag_names_the_mods_call_site(self):
        with tree(HOLES) as root:
            result = audit_mod.audit(mod_path=root, vanilla_dir=str(VANILLA))
        deep = [f for f in result.flags if f.definition == "te_pa_vx_mid"]
        self.assertTrue(deep)
        for f in deep:
            self.assertEqual((f.file, f.line), ("common/scripted_effects/vx_effects.txt", 5), f.message)
            self.assertIn("through vanilla `on_wargoal_enforced_ezo_republic_effect`", f.message)
            self.assertFalse(f.file.startswith("vanilla:"), "a flag never names a vanilla line to fix")
        self.assertTrue(any("country_ezo_set_up_as_colony" in f.message for f in deep), "the chain is named")
        self.assertEqual(result.vanilla_read > 0, True)

    def test_the_vanilla_helpers_are_the_snapshots_own(self):
        names = {name: node for name, _k, _rel, node in audit_mod.load_vanilla_definitions(str(VANILLA))}
        words = audit_mod._words(names["add_large_indian_radicals"].value)
        self.assertLessEqual({"every_scope_culture", "has_discrimination_trait_group"}, words)
        self.assertIn("cu:japanese", audit_mod._words(names["country_ezo_set_up_as_colony"].value))
        self.assertIn("on_wargoal_enforced_ezo_republic_effect", names)

    def test_each_allowed_form_passes(self):
        self.assertEqual(flags_of(HOLES_ALLOWED), set())

    def test_a_vanilla_file_the_mod_replaces_is_not_read(self):
        files = {"common/scripted_effects/00_victoria_scripted_effects.txt":
                 "add_large_indian_radicals = { add_radicals = { value = 0.1 } }\n",
                 "common/scripted_effects/vr_effects.txt": "te_pa_osa_vr = { add_large_indian_radicals = yes }\n"}
        self.assertEqual(flags_of(files), set())

    def test_a_vanilla_name_the_mod_also_defines_is_read_as_a_copy(self):
        files = {"common/scripted_effects/vr_effects.txt":
                 "add_large_indian_radicals = { add_radicals = { value = 0.1 } }\n"
                 "te_pa_osa_vr = { add_large_indian_radicals = yes }\n"}
        self.assertEqual(flags_of(files), {("te_pa_osa_vr", "b_arg"), ("te_pa_osa_vr", "a_key")})

    def test_the_modifier_types_that_act_by_kind(self):
        keys = audit_mod.identity_keys(str(ROOT), str(VANILLA))
        laws, _groups = audit_mod.law_tables(str(ROOT), str(VANILLA), keys, repo_defs())
        for name in KIND_TYPES:
            self.assertIsNotNone(audit_mod.acts_by_kind(name, keys, laws), name)
        for name in GENERAL_TYPES:
            self.assertIsNone(audit_mod.acts_by_kind(name, keys, laws), name)
        listed = audit_mod.kind_modifier_types(str(ROOT), str(VANILLA), defs=repo_defs())
        self.assertLessEqual(set(KIND_TYPES), set(listed))
        self.assertFalse(set(GENERAL_TYPES) & set(listed))
        self.assertGreater(len(listed), 2500, "every culture's and religion's acceptance, fervor and standard of living")

    def test_the_law_groups_that_act_by_kind(self):
        keys = audit_mod.identity_keys(str(ROOT), str(VANILLA))
        laws, groups = audit_mod.law_tables(str(ROOT), str(VANILLA), keys, repo_defs())
        # by hand, and vanilla's own from its laws' modifiers (the mod's laws may add more)
        self.assertLessEqual({"lawgroup_citizenship", "lawgroup_church_and_state", "lawgroup_slavery",
                              "lawgroup_caste_hegemony", "lawgroup_edo_social_system", "lawgroup_colonization"},
                             set(groups))
        for general in ("lawgroup_free_speech", "lawgroup_internal_security", "lawgroup_policing",
                        "lawgroup_trade_policy", "lawgroup_taxation", "lawgroup_economic_system"):
            self.assertNotIn(general, groups)
        self.assertLessEqual({"law_ethnostate", "law_state_religion", "law_slave_trade", "law_hindu_caste_enforced"},
                             laws)
        self.assertNotIn("law_censorship", laws)


class ReviewOfExtensionTest(unittest.TestCase):
    """#2262's break-it review: entities an action starts, laws' script, the snapshot's gaps, the choice of a deed's
    people, and the organizations' own effects held to rule (c); and the next slices' forms that must pass."""

    def test_each_evasion_fails(self):
        self.assertEqual(flags_of(REVIEW), EXPECTED_REVIEW)

    def test_the_next_slices_forms_pass(self):
        """§ 13.3's deed and § 21.19's verdict as the design writes them, § 13.4 (d)'s reads (a concession's term by
        the movement's homeland, the Autonomy goal by its people's acceptance, the slot key stored from the movement's
        own culture and read back), and slice A2's verbs (a strike's state modifier, Standing, Disobedience and
        Parallel Administration in the movement's homeland states)."""
        self.assertEqual(flags_of(REVIEW_ALLOWED), set())

    def test_an_entitys_flag_names_the_action_that_started_it(self):
        with tree(REVIEW) as root:
            result = audit_mod.audit(mod_path=root, vanilla_dir=str(VANILLA))
        je = [f for f in result.flags if f.definition == "journal_entries:je_te_rv_crackdown"]
        self.assertTrue(je)
        for f in je:
            self.assertEqual(f.file, "common/journal_entries/rv_journal.txt")
            self.assertIn("started by `te_pa_osa_rv_je`", f.message)
        decree = next(f for f in result.flags if f.definition == "te_pa_osa_rv_decree")
        self.assertIn("decree_promote_national_values", decree.message)
        self.assertIn("state_assimilation_mult", decree.message)
        self.assertGreater(result.entities_read, 5)

    def test_slavery_is_found_from_its_laws_script(self):
        """The hand list names slavery; the data finds it too (its `on_activate` calls vanilla's
        `enslave_discriminated_farm_workers`), so a group like it is caught without a hand entry."""
        defs = repo_defs()
        callable_names = {n for n, (k, _f, _d) in defs.items() if k in ("effect", "trigger")}
        names = {name: node for name, _k, _rel, node in audit_mod.load_vanilla_definitions(str(VANILLA))}
        found = audit_mod._script_act_by_kind(names["enslave_discriminated_farm_workers"].value, defs,
                                              callable_names, {})
        self.assertIn("change_poptype", found or "")


class OverFiringTest(unittest.TestCase):
    """2026-12-02: the forms of the over-firing battery that flagged, each the audit's fault, pass; what stays caught
    beside them fails."""

    def test_the_battery_forms_pass(self):
        self.assertEqual(flags_of(LEGIT), set())

    def test_what_stays_caught_beside_them(self):
        self.assertEqual(flags_of(LEGIT_LIMITS), EXPECTED_LEGIT_LIMITS)


class AvailabilityAndPriceTest(unittest.TestCase):
    """The owner, 2026-12-02: a state action may read its own organization's people where that decides only whether
    it can be taken or what the government pays; never where it decides whom or what its effect acts on."""

    def test_each_allowed_form_passes(self):
        self.assertEqual(flags_of(AVAIL), set())

    def test_each_nearest_neighbour_fails(self):
        with tree(AVAIL_NEAR) as root:
            result = audit_mod.audit(mod_path=root, vanilla_dir=str(VANILLA))
        self.assertEqual({(f.definition, f.rule, f.line) for f in result.flags}, EXPECTED_AVAIL_NEAR)

    def test_without_the_rule_each_allowed_form_fails(self):
        """The fixtures exercise the rule: read as the rest of a state action, each allowed form's read fails."""
        real = audit_mod.gate_roots
        audit_mod.gate_roots = lambda *a, **k: set()
        try:
            found = {d for d, _r in flags_of(AVAIL)}
        finally:
            audit_mod.gate_roots = real
        self.assertLessEqual({"te_pa_osa_av_majority", "te_pa_osa_av_favor_price", "te_pa_osa_av_money_price",
                              "te_pa_osa_av_bans_weight", "te_pa_osa_av_in_homeland", "te_pa_osa_av_protect_sgui",
                              "te_pa_osa_av_faith_sgui", "te_pa_org_ai_av_armed", "te_pa_org_ai_av_posture",
                              "te_pa_org.950"}, found)

    def test_the_report_counts_what_it_read_so(self):
        with tree(AVAIL) as root:
            result = audit_mod.audit(mod_path=root, vanilla_dir=str(VANILLA))
        self.assertGreater(result.gates_read, 5)
        self.assertIn("availability or price alone", audit_mod.render_report(result))


class ReviewOfAvailabilityTest(unittest.TestCase):
    """#2277's review: the evasions of the availability-and-price rule fail with their flags; the forms on the line of the
    owner's sentence fail closed; the uses a builder would write pass; the anchors' sources are named on purpose."""

    def test_each_evasion_fails(self):
        for cid, files in REVIEW_EVASIONS.items():
            with self.subTest(cid):
                self.assertEqual(flags_of({**REVIEW_STUBS, **files}), EXPECTED_REVIEW_EVASIONS[cid])

    def test_each_form_on_the_line_fails_closed(self):
        for cid, files in REVIEW_LINE.items():
            with self.subTest(cid):
                self.assertEqual(flags_of({**REVIEW_STUBS, **files}), EXPECTED_REVIEW_LINE[cid])

    def test_each_builders_use_passes(self):
        for cid, files in REVIEW_LEGIT.items():
            with self.subTest(cid):
                self.assertEqual(flags_of({**REVIEW_STUBS, **REVIEW_LEGIT_STUBS, **files}), set())

    def test_the_anchors_sources_are_named_on_purpose(self):
        """A new place that fills an anchor is added to the module's list and here, together."""
        self.assertEqual(audit_mod.ROW_WRITERS, ("te_pa_row_make", "te_pa_row_sync"))
        self.assertEqual(audit_mod.ANCHOR_SAVE_SCOPES, {
            "var:te_pa_r_firm", "scope:te_pa_row.var:te_pa_r_firm", "scope:te_pa_act_firm", "scope:te_pa_org_ev_mv",
            "scope:te_pa_org_mv", "var:te_pa_ih_firm", "scope:te_pa_fv_ai_firm"})
        self.assertEqual(audit_mod.COST_SIGN, {"country_authority_cost_add": 1, "country_legitimacy_base_add": -1,
                                               "interest_group_approval_add": -1})


class SecondReviewOfAvailabilityTest(unittest.TestCase):
    """#2277's second review: `owner` and `root` read where they are; an existence test narrowed to one target; the calls
    the reach resolves through a parameter, and the definitions no readable call reaches; the trusted names' fills; the
    record's marks; a started journal entry read whole; a price's sign; the AI's books."""

    def test_each_evasion_fails(self):
        for cid, files in SECOND_EVASIONS.items():
            with self.subTest(cid):
                self.assertEqual(flags_of({**SECOND_STUBS, **files}), set(EXPECTED_SECOND_EVASIONS[cid]))

    def test_each_form_on_the_line_fails_closed(self):
        """The coordinator's reading of 2026-12-02 of the owner's sentence: an action offered only for a target where the
        organization's people live, and a reward sized by them, are not availability or price."""
        for cid, files in SECOND_LINE.items():
            with self.subTest(cid):
                self.assertEqual(flags_of({**SECOND_STUBS, **files}), set(EXPECTED_SECOND_LINE[cid]))

    def test_each_builders_use_passes(self):
        for cid, files in SECOND_LEGIT.items():
            with self.subTest(cid):
                self.assertEqual(flags_of({**REVIEW_STUBS, **REVIEW_LEGIT_STUBS, **SECOND_LEGIT_STUBS, **files}), set())

    def test_the_trusted_names_are_named_on_purpose(self):
        """A new test of the record, a new name filled from an actor or a new builder of a pinned variable is added to
        the module's lists and here, together."""
        self.assertEqual(audit_mod.ACTOR_TESTS, ("te_pa_osa_is_org", "te_pa_osa_live", "te_pa_is_ma",
                                                 "te_pa_gen_org_built"))
        self.assertEqual(audit_mod.ACTOR_VARS, ("te_pa_init",))
        self.assertEqual(audit_mod.ACTOR_SAVES, ("te_pa_org_mv", "te_pa_fv_ai_firm"))
        self.assertEqual(audit_mod.GUI_ONLY_SAVES, ("te_pa_row",))
        self.assertEqual(audit_mod.INIT_WRITERS, ("te_pa_make_record", "te_pa_ma_attach", "te_pa_gen_ma_mirror_read"))
        self.assertEqual(audit_mod.PINNED_VARS, {"te_pa_r_firm": ("te_pa_row_make", "te_pa_row_sync"),
                                                 "te_pa_ih_firm": ("te_pa_fv_inv_list_open",),
                                                 "te_pa_init": audit_mod.INIT_WRITERS})
        self.assertEqual(audit_mod.HOME_SCOPES, {"scope:te_pa_home"})
        self.assertEqual(audit_mod.RELATIVE_SCOPES, {"owner", "var:te_pa_r_firm"})
        self.assertEqual(audit_mod.EXIST_ALLOWED, {"count", "percent", "is_incorporated"})

    def test_a_price_sign_is_read_from_its_value(self):
        """A cost's multiplier is a price at 0 or more, money and Favor at 0 or less: the sign is read through branches,
        scope blocks, iterations and clamps, and anything the audit cannot read may be either."""
        cases = {
            "value = 1 subtract = 2 min = 0.5": {"+"},
            "value = -5 if = { limit = { always = yes } multiply = 3 }": {"-"},
            "value = 1 if = { limit = { always = yes } value = -1 }": {"+", "-"},
            "value = 1 scope:te_pa_home = { subtract = 2 }": {"+", "0", "-"},
            "value = 0 every_scope_state = { add = 0.25 }": {"0", "+"},
            "value = var:te_pa_x max = 0": {"0", "-"},
            "value = var:te_pa_x": {"+", "0", "-"},
        }
        for text, want in cases.items():
            with self.subTest(text):
                self.assertEqual(set(audit_mod.value_sign(audit_mod.parse(text), {}, {})), want)


class ReviewedListTest(unittest.TestCase):
    """The owner, 2026-12-02: a false positive can be marked as reviewed, in one list in the module (never a comment in
    script), each entry whole, quoting the owner's words, and live."""

    def run_with(self, entries):
        with tree(ALLOWED_FIXTURE) as root:
            return audit_mod.audit(mod_path=root, vanilla_dir=str(VANILLA), reviewed=entries)

    def test_the_list_is_whole_and_named_here(self):
        for entry in audit_mod.OWNER_ALLOWED:
            with self.subTest(entry=entry.get("definition")):
                self.assertEqual(audit_mod.reviewed_problems(entry), [])
        self.assertEqual(tuple((e["definition"], e["rule"]) for e in audit_mod.OWNER_ALLOWED), EXPECTED_OWNER_ALLOWED,
                         "an entry of OWNER_ALLOWED is added on purpose: name it in EXPECTED_OWNER_ALLOWED too")

    def test_a_listed_flag_is_reviewed_and_does_not_fail(self):
        bare = self.run_with(())
        self.assertTrue(bare.failed)
        result = self.run_with((ALLOWED_ENTRY,))
        self.assertEqual([(f.definition, f.rule) for f in result.exemptions], [("te_pa_osa_rd", "b_arg")])
        self.assertEqual(result.unreviewed, [])
        self.assertEqual(result.stale, [])
        self.assertFalse(result.failed)
        report = audit_mod.render_report(result, (ALLOWED_ENTRY,))
        self.assertIn("The false positives aren't terrible", report, "the report prints the owner's words")
        self.assertIn("te_pa_osa_rd", report)

    def test_an_entry_that_matches_no_flag_fails(self):
        for change in ({"definition": "te_pa_osa_gone"}, {"rule": "c_select"}, {"says": "`culture`"}):
            with self.subTest(change=change):
                result = self.run_with(({**ALLOWED_ENTRY, **change},))
                self.assertEqual(result.exemptions, [])
                self.assertTrue(result.failed)
                self.assertIn("matches no flag", result.stale[0].tag)

    def test_an_entry_without_a_field_a_date_or_the_owners_words_fails(self):
        broken = [{k: v for k, v in ALLOWED_ENTRY.items() if k != field} for field in audit_mod.OWNER_ALLOWED_FIELDS]
        broken += [{**ALLOWED_ENTRY, "date": "yesterday"},
                   {**ALLOWED_ENTRY, "owner": "The owner agreed in chat."},
                   {**ALLOWED_ENTRY, "reason": "  "},
                   {**ALLOWED_ENTRY, "approved_by": "me"}]
        for entry in broken:
            with self.subTest(entry=entry):
                self.assertNotEqual(audit_mod.reviewed_problems(entry), [])
                result = self.run_with((entry,))
                self.assertEqual(result.exemptions, [], "a broken entry allows nothing")
                self.assertTrue(result.failed)

    def test_the_report_prints_the_list(self):
        text = (ROOT / "docs" / "engine" / "pa_identity_report.md").read_text(encoding="utf-8")
        self.assertIn("## Reviewed: the owner's allowances (`OWNER_ALLOWED`)", text)


class RepositoryTest(unittest.TestCase):
    def test_the_repository_passes(self):
        start = time.process_time()
        result = audit_mod.audit(mod_path=str(ROOT), vanilla_dir=str(VANILLA))
        took = time.process_time() - start
        self.assertEqual([(f.file, f.line, f.rule, f.message) for f in result.flags], [])
        self.assertEqual(result.stale, [], "every entry of OWNER_ALLOWED whole and matching a live flag")
        self.assertGreater(result.roots, 50, "the organizations' and the movement actors' definitions are its roots")
        self.assertGreater(result.definitions_read, result.roots)
        # A loose bound, as test_pa_actor_reach.py's: it guards a scan that has blown up (minutes), not its speed.
        # The scan takes about 10 CPU seconds alone and read 47 s of wall clock beside three other suites (2026-12-02).
        self.assertLess(took, 240, "CPU seconds for a full scan")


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
