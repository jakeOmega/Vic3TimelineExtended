"""Generate the Private Actors sectors: every company type's buildings, goods, staffing, technologies and law stances.

Every company is a firm (docs/superpowers/specs/2026-11-28-actors-firms-design.md § 5.1). Script can't read a
company's building types, goods or methods, and has no technology iterator and no link from a key to a law's
stance, so this writes what each firm type knows about itself, from the merged vanilla + mod data and the
hand-set table in ``private_actors_config.py`` (§ 8.1's law table, the sector features, the numbers):

* ``common/scripted_effects/te_pa_gen_effects.txt``
  - ``te_pa_gen_assess`` (company scope): one ``if``/``else_if`` chain on ``is_company_type``, a branch a type,
    writing the firm's sector readings into company variables ``te_pa_g_*`` (the list is in the file's
    preamble). Every reading is reset to 0 first, so a type with no branch reads as nothing known. Issue #2490: a
    type's goods are read by its main building type (``te_pa_main``, which the hand-written ``te_pa_read_main`` sets
    from ``te_pa_gen_main_pick``): a ladder over its candidates (``Sector.candidates``, the static one,
    ``Sector.main``, last), each with the good it makes and its two inputs (``Plan.mains``).
  - ``te_pa_gen_main_pick`` (company scope, issue #2490): the levels its headquarters owns of each candidate main
    type, the most of them and the levels of the one in force, for ``te_pa_read_main`` to decide from.
  - ``te_pa_gen_tech_cache`` (any scope): one ``any_country`` per technology in the union of the sectors' lists,
    setting ``te_pa_gen_tech_held_<index>`` (a global variable, 1) where some country holds it and removing it
    where none does. ``te_pa_gen_assess`` reads it for the technology gap; run it once a year.
  - ``te_pa_gen_law_pick`` (company scope): the stances on the covered laws in force, open and being enacted,
    with each one's index, into ``te_pa_g_law_*`` (for the reason line); the open law it names is the one whose side
    times its chance to advance scores most, a law at the floor left out (pa5, ``te_pa_gen_try_chance``), laws close
    in score drawn (pa5, each score times ``te_pa_law_pick_factor`` in the walk's comparisons).
  - ``te_pa_gen_law_selfcheck`` (country scope): the tally behind a self-check of the open-law reading.
  - ``te_pa_gen_seat_pick`` (company scope): the seat (§ 4.5), the incorporated home state with the most levels of
    its building types, saved as ``scope:te_pa_seat_pick``.
  - Market Power (second pass, docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md §§ 6.2, 6.4):
    ``te_pa_gen_hq_find`` (company scope): the firm's own headquarters, the building type the engine makes for its
    company type (``building_`` + the type key, ``building_company_kouppas``), saved as ``scope:te_pa_hq``: looked
    for in ``scope:te_pa_hq_seat`` (the state the last turn found it in, when the caller saves it) and then in
    every building of its home
    country; and ``te_pa_gen_world_prod_cache`` (no scope, once a year): the world's production of each good a
    sector's Reach reads (``Plan.reach_goods``), summed over every market into the global ``te_pa_wp_<good>``.
  - helpers ``te_pa_gen_clear_good``, ``te_pa_gen_read_good``, ``te_pa_gen_tech_check``,
    ``te_pa_gen_tech_cache_one``, ``te_pa_gen_law_pick_in_force``, ``_open``, ``_enacting``.
* ``common/scripted_triggers/te_pa_gen_triggers.txt``: ``te_pa_gen_is_<feature>`` (company scope, reads the
  flag ``te_pa_gen_assess`` wrote), ``te_pa_gen_excluded_type`` (a type that is not a firm) and
  ``te_pa_gen_law_open_<law>`` (country scope: the country could move to the law), and
  ``te_pa_gen_enacting_<lawgroup>`` (country scope: it is enacting a law of a covered group), and
  ``te_pa_gen_cn_drawless`` (the firm type the concession_draw self-check names has no draw group), and
  ``te_pa_gen_cn_type_drawless = { VAR }`` (any scope holding a firm type's number in ``VAR``: that type draws
  nothing; the Concessions track's C7, for the surfaces), and ``te_pa_gen_cn_site_has`` (state scope: the state
  still answers the firm's goal with its type's buildings, the search's test, for a kept pledge's opening).
* ``common/script_values/te_pa_gen_values.txt``: the config's numbers (``te_pa_gen_<name>``); each good's
  signed price reading (``te_pa_gen_price_<good>``, country scope, and ``te_pa_gen_firm_price_<good>``, company
  scope through its owner); the staffing band and campaign share; ``te_pa_gen_stance_<law>`` for every covered
  law; ``te_pa_gen_stance_enacting``, ``te_pa_gen_stance_in_force_worst`` and ``te_pa_gen_stance_best_available``;
  the executive's temperament (§ 5.3), ``te_pa_gen_temper_<axis>`` (company scope, -1 to 1, from the config's trait
  and ideology tables) and the self-check counts ``te_pa_gen_exec_traits_held`` and ``_ideologies_held``; and
  ``te_pa_gen_seat_levels_<company type>`` (state scope), the order the seat is picked by; and Market Power's
  readings (company scope): ``te_pa_gen_mkt_levels`` (its building types' levels in every country of its home
  market, read where no headquarters is found; with one, the effect ``te_pa_gen_hold_read`` reads its owned levels
  and its market's a building type at a time, P1 of the 2026-12-03 play-test notes), ``te_pa_gen_home_levels`` (in its home country alone: its cartel's share of the sector), and, by its main
  output, ``te_pa_gen_world_share``, ``te_pa_gen_export_adv``, ``te_pa_gen_imp_share`` and
  ``te_pa_gen_reach_local`` (1 for an output that cannot be traded, ``Plan.local_outputs``); and the concession's
  readings (state scope, the Concessions track's C2): ``te_pa_gen_cn_owned_levels`` (the levels the home's investors
  own of the firm type's plain building types in the state, the site's tier and privilege's multiple under a basis
  for real investment); and
  the draw's reads for its self-check (state scope, the Concessions track's C4): ``te_pa_gen_cn_draw_read`` (the
  state's construction efficiency of the type's first draw group, ``Plan.draw_groups``) and
  ``te_pa_gen_cn_draw_levels`` (the state's levels in that group).
* Standing's resting level (second pass § 6.7, the owner's four sources of 2026-11-29): the values
  ``te_pa_gen_seat_own_levels`` (its seat's levels of its building types) and ``te_pa_gen_out_price_now`` (its main
  output's price over base, the seat's own for a local good); the effect ``te_pa_gen_wage_walk`` (its seat's
  buildings of its types, each with its type's jobs a level, ``Plan.jobs``); and the interest-group triggers
  ``te_pa_gen_ig_business_friendly`` / ``_hostile`` (``IG_BUSINESS`` and ``IDEOLOGY_BUSINESS``).
* The law tooltip's firms (``gen_law_effects_gui.py``'s Private Actors firms block, for a law other than the one
  being enacted), each reading the hovered law as ``scope:te_pa_tip_law`` through one ladder on its type: the values
  ``te_pa_gen_tip_law_index`` (its number), ``te_pa_gen_tip_shown`` (country scope: one of the firms has a stance on
  it) and ``te_pa_gen_tip_n_for`` / ``_against`` (how many stand for and against it), and the effects
  ``te_pa_gen_tip_names_for`` / ``_against`` (a ``$LINE$`` line for each of the ``$MAX$`` with the most Market
  Power, walked only by ``ExecuteTooltip``: the law tooltip's ``LAW_TIP_NAMED`` names, the Enact button's leading
  firm).
* Favor (the third pass, ``render_favor``): ``te_pa_gen_fv_law_group`` (country scope, the law group's number of the
  law its ``te_pa_fv_law`` numbers), and for a firm's once-per-group span the effects ``te_pa_gen_fv_lg_stamp``,
  ``_clear`` and ``_shift`` and the trigger ``te_pa_gen_fv_lg_recent`` (each reading the staged ``te_pa_fv_g``);
  its three more routes (P2 of the 2026-12-03 play-test notes, ``render_favor_route_triggers``): the triggers
  ``te_pa_gen_fv_tech_held``, ``te_pa_gen_fv_mk_buys`` and ``te_pa_gen_fv_mk_good``, and the self-check's value
  ``te_pa_gen_fv_mk_goods_n`` (``render_favor_route_values``).
* Movement actors (the chassis design, docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md §§ 7.1, 7.2):
  the values ``te_pa_gen_ma_temper_<axis>`` (a political movement's scope, its voice saved as
  ``scope:te_pa_exec_now``: the firms' temperament tables read off the voice) and the trigger
  ``te_pa_gen_ma_hosted`` (a political movement's scope: its type hosts a movement actor, ``MA_HOSTED``, or any type
  but the cultural and religious ones and those a country can hold more than one of while the debug switch
  ``te_pa_ma_debug_on`` is 1), each at the end of its file.
* Rivals (pa5, ``render_rival_triggers``): the trigger ``te_pa_gen_rv_shares`` (company scope, the candidate, with
  ``scope:te_pa_firm`` the attacker: their types share a building type one of them works), through
  ``te_pa_gen_rv_works_<building>`` and ``te_pa_gen_rv_near_<building>`` (company scope: its type works it, or works
  it or may extend into it).
* ``common/customizable_localization/te_pa_gen_custom_loc.txt``: a good's or a law's name from its index, read
  from a script container (``NAME_LOCS``); and ``te_pa_cn_draw_groups`` (container scope, an Abroad row or a
  concession's state card line): the building groups a firm type's concession draws investment to, by the row's
  ``te_pa_ab_type``, one generated loc key a set of groups (``te_pa_cn_groups_<groups>``, the groups' own names
  spliced), the hand-written ``te_pa_cn_draw_groups_none`` for a type with none (the Concessions track's C7).
* The trust and the foundation (plan Task 4; spec §§ 5.5, 6.1): one modifier a firm type each, since a modifier
  names its holding's firm and carries the throughput lines of the firm's own building types.
  - ``common/static_modifiers/te_pa_gen_modifiers.txt``: ``te_pa_cartel_<type>`` ("<company> Cartel", every cartel:
    a cartel is always known, only the proof against it can be missing), which cuts every building type of the type
    by one point of throughput a unit (applied at the cut in points, sized by the company throughput bonus,
    te_pa_trust_values.txt), ``te_pa_cartel_rents_<type>`` ("<company> Cartel Rents", its Wealth Concentration, at
    the strength over 100), and ``te_pa_found_<type>`` (a state modifier, "<company> Foundation"), for every type
    with a sector.
  - ``common/modifier_type_definitions/te_pa_gen_modifier_types.txt``: ``building_<b>_throughput_add`` for each
    sector building that neither vanilla (``vanilla_parsed/common/modifier_types.json``) nor another of the mod's
    definition files registers (an unregistered one is dropped at load; ``modifier_field_audit``).
  - ``localization/english/te_pa_generated_l_english.yml``: the names of the three modifiers a type and of the
    registered types, filed through ``organize_loc`` (category PA_GENERATED: the modifiers by prefix, the types by
    the definition file) so that a run of ``organize_loc.py`` leaves it as it is.
  - effects ``te_pa_gen_cartel_apply`` / ``_remove`` (company scope), ``te_pa_gen_cartel_remove_all`` (country),
    ``te_pa_gen_found_apply`` / ``_remove_all`` (state, from the state pulse), ``te_pa_gen_found_pick`` and
    ``te_pa_gen_expand`` (company); the trigger ``te_pa_gen_can_expand``; the values ``te_pa_gen_cartel_tp_country``
    and ``_seat`` (the ``cartel_rents`` self-check's reads) and ``te_pa_gen_enacting_law_index``.
  - Task 4b: the effect ``te_pa_gen_charter_grant`` (a monopoly charter's ``add_company_monopoly`` on the building
    type it was granted on, ``te_pa_ch_bt``: the firm's main type then, issue #2490) and the trigger
    ``te_pa_gen_charter_held`` (the ``charter_monopoly`` self-check's read); ``te_pa_gen_charter_find`` sets
    ``te_pa_ch_bt`` for a charter granted before it was kept, from the monopoly it holds.
  - Issue #2202, a law that forbids monopolies (``private_actors_config.MONOPOLY_FORBIDDING``): the effect
    ``te_pa_gen_charter_remove`` (``remove_monopoly`` on the charter's building type, where the company holds it), the
    trigger ``te_pa_gen_forbids_monopoly``, the values ``te_pa_gen_forbidding_law_index`` and
    ``te_pa_gen_forbidding_law_set`` (country scope), and the country custom loc ``te_pa_gen_forbidding_law_name``.
* Technology (plan Task 7; spec § 10): ``add_technology_progress`` takes a literal amount, and script has no technology
  iterator and no link from a key to a technology, so every technology gets its rules here, on covert tech theft's
  pattern (``gen_covert_tech_theft.py``). Technologies are numbered by key from 1 over every researchable one
  (``Plan.research``; ``te_pa_gen_tech_held_<N>`` keeps Task 1's numbering of the sectors' union).
  - ``te_pa_gen_assess`` also notes, from the sector's technologies in era order, the first three the home country
    can research (``te_pa_g_tech_c1``-``_c3``) and the one it is researching when it is on the list
    (``te_pa_g_tech_cur``), and its main building type's number (``te_pa_g_main``, read at run time since issue
    #2490).
  - effects ``te_pa_gen_research_grant`` (company scope: ``te_pa_rs_tech`` to its era's ladder),
    ``te_pa_gen_research_era_<N>`` (the ladder: one literal rung for each step of ``te_pa_rs_steps``),
    ``te_pa_gen_steal_find`` (``te_pa_sp_cand`` to the hand-written ``te_pa_steal_find``) and
    ``te_pa_gen_steal_grant`` (``te_pa_sp_tech`` to its literal theft); the value ``te_pa_gen_research_now``
    (country scope: the number of the technology being researched, its prerequisites held).
  - the laboratory: ``te_pa_lab_<type>`` (country modifier, "<company> Laboratory", the type's building types'
    throughput at strength 100) and ``te_pa_gen_lab_apply`` / ``_remove`` (company) / ``_remove_all`` (country).
* Relief (plan Task 8; spec § 11.2): the relief line, one pair a firm type.
  - ``te_pa_relief_<type>`` (country modifier, "<company> Relief Line"): ``country_expenses_add = 1`` and its Budget
    breakdown mirror (``RELIEF_BUDGET_MIRROR``, Energy and Industry Programs; ``gen_budget_breakdown.py`` reads the
    names from this file), applied with the weekly cost as its multiplier; ``te_pa_gen_relief_apply`` / ``_remove``
    (company) / ``_remove_all`` (country).
  - ``te_pa_relief_lift_<type>`` (state modifier, "<company> Relief Works"): the type's building types'
    throughput at its seat by ``relief_lift``, from the state pulse; ``te_pa_gen_lift_apply`` / ``_remove_all``
    (state).

How the sector is read (the config says why for each hand-set part):

* A type's building types are its ``building_types`` (company_building types only; ``extension_building_types``
  are left out, as an extension needs an industry charter, one at a time, so it is not the firm's sector; only the
  rivals' competitor test reads them, ``Sector.extensions``).
* A building's **base methods** are, in each of its method groups, the method with ``is_default = yes`` or else
  the first (vanilla and the mod list the ungated method first; ``is_default`` marks the few exceptions).
* **Inputs**: amount x the good's base price, ``workforce_scaled`` and ``level_scaled`` inputs of the base
  methods, summed over the type's building types. The two largest are the firm's inputs, leaving out local
  goods (their price is per state, so a market reading means nothing) and goods the type itself makes.
* **Main output**: each building type's outputs as shares of that building's output value, summed over the
  building types, so the good most of its buildings make wins; raw value breaks a tie. A local main output is
  named but not read (``te_pa_g_out_local``).
* **Jobs**: the ``level_scaled`` employment of a level's base methods, averaged over the building types.
* **Technologies**: every technology that unlocks any method of any of its building types.

Run ``python3 scripts/generators/gen_private_actors.py [--dry-run | --check]``. No game install or running
server is needed. Full server reloads call ``regenerate`` (``server/post_load.py``, before ``organize_loc``).
Its outputs feed none of its inputs, so the live ModState is safe to read.
"""

from __future__ import annotations

import argparse
import dataclasses
import re
import zlib
import sys
import textwrap
from dataclasses import dataclass
from decimal import ROUND_FLOOR, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import private_actors_config as cfg  # noqa: E402

KINDS = (
    "Company Types", "Buildings", "PM Groups", "PMs", "Goods", "Technologies", "Laws", "Law Groups",
    "Building Groups", "Pop Needs", "Character Traits", "Ideologies", "Interest Groups", "Political Movements",
)
COVERED_GROUPS = tuple(cfg.LAW_TABLE)

EFFECTS_OUT = Path("common/scripted_effects/te_pa_gen_effects.txt")
TRIGGERS_OUT = Path("common/scripted_triggers/te_pa_gen_triggers.txt")
VALUES_OUT = Path("common/script_values/te_pa_gen_values.txt")
CUSTOM_LOC_OUT = Path("common/customizable_localization/te_pa_gen_custom_loc.txt")
STATIC_MODIFIERS_OUT = Path("common/static_modifiers/te_pa_gen_modifiers.txt")
MODIFIER_TYPES_OUT = Path("common/modifier_type_definitions/te_pa_gen_modifier_types.txt")
LOC_OUT = Path("localization/english/te_pa_generated_l_english.yml")
# The grant picker's tiles and popup sections (render_pv_picker_gui).
PICKER_GUI_OUT = Path("gui/te_pa_grants_generated.gui")
LOC_CATEGORY = "PA_GENERATED"
VANILLA_MODIFIER_TYPES = Path("vanilla_parsed/common/modifier_types.json")
MODIFIER_TYPES_DIR = Path("common/modifier_type_definitions")
# The trust's rents and the foundation's modifiers, a firm type each (organize_loc files their names by these
# prefixes), and the country variables that hold each rents modifier's multiplier.
CARTEL_RENTS_PREFIX = "te_pa_cartel_rents_"
FOUNDATION_PREFIX = "te_pa_found_"
# Politics at home (Task 5a): patronage, one country modifier an interest group type (organize_loc files their names
# by this prefix, which the type's own key, ig_<name>, completes).
PATRONAGE_PREFIX = "te_pa_patronage_"
PATRONAGE_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_coins_positive.dds"
# The campaign for a law (the third pass's laws track, L1): the firms' money behind or against a political movement, one
# signed country modifier a movement type whose pop-support modifier is registered (organize_loc files their names by
# this prefix, which the type's own key, movement_<name>, completes).
MOVEMENT_MONEY_PREFIX = "te_pa_mvmoney_"
MOVEMENT_SUPPORT = "state_pop_support_{}_mult"  # the type key, movement_<name>, completes it
MOVEMENT_MONEY_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_coins_positive.dds"
# Technology (Task 7): the laboratory, one country modifier a firm type (organize_loc files their names by this
# prefix, which the type's key, company_<name>, completes), and the country variable holding each one's multiplier.
LAB_PREFIX = "te_pa_lab_"
LAB_MULT_PREFIX = "te_pa_lm_"
LAB_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_lightbulb_positive.dds"
ERAS_FILE = Path("common/technology/eras/00_eras.txt")
CARTEL_MULT_PREFIX = "te_pa_cm_"
# The cartels' cut, one country modifier a building type a firm type lists (#2288: per building type, so two cartels
# on one type never cut more than one firm owning both shares would): te_pa_cut_<building type> carries a point of
# that type's throughput; the country variables te_pa_cs_<building type> (the quarter's sum of strength x levels the
# cartel firms own) and te_pa_cc_<building type> (the cut in points, its multiplier). organize_loc files the names by
# the prefix, which the type's key, building_<name>, completes.
CUT_PREFIX = "te_pa_cut_"
CUT_SUM_PREFIX = "te_pa_cs_"
CUT_PTS_PREFIX = "te_pa_cc_"
CUT_LAST_PREFIX = "te_pa_cl_"  # the sum the standing cut was made from, kept beside it for the QA read (te_pa_cl_<t>)
# The apply walks the types in buckets of CUT_BUCKET, in cut_types' order: a bucket's flag (te_pa_cb_<n>) is set by a
# firm that adds to one of its types and kept while one of them holds a cut, so a quarter tests the flags and walks only
# the buckets with a sum or a cut to drop.
CUT_BUCKET = 16
CUT_BUCKET_PREFIX = "te_pa_cb_"
# Hold by type, shared out (P1 of the 2026-12-03 play-test notes): a firm's count of a building type at its last turn,
# held to its market's levels of the type (a company variable, te_pa_hh_<building type>), and the sum of those counts
# over the country's firms (a country variable, te_pa_hs_<building type>), which the turn reads to share the market's
# levels of the type out among them (te_pa_hold_type, te_pa_core_effects.txt).
HOLD_HELD_PREFIX = "te_pa_hh_"
HOLD_SUM_PREFIX = "te_pa_hs_"
# Issue #2289, the cartel's share: the part of a firm's levels of a building type that is in its home country, as its
# last turn's walk read it (a company variable, te_pa_hf_<building type>: its country's investors' levels of the type
# at home over their levels anywhere, 0 to 1). te_pa_gen_held_levels and te_pa_gen_cut_add take the headquarters'
# worldwide asset count times it; unset (a firm before its first turn, or one whose country's investors read no levels
# of the type), the worldwide count, as before.
HOLD_HOME_PREFIX = "te_pa_hf_"
# Market Power by building type (the owner, 2026-12-19): a firm's Hold times Reach on one building type at its last
# turn, 0 to 1 (a company variable, te_pa_hp_<building type>), written by te_pa_type_power (te_pa_core_effects.txt) for
# each type it holds levels of in its market. Its Market Power is their average, each weighted by its levels there
# (te_pa_read_power), and the Markets panel shows each.
HOLD_POWER_PREFIX = "te_pa_hp_"
CARTEL_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_coins_negative.dds"
FOUNDATION_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_documents_positive.dds"
# The workforce (Task 6): the company town, two state modifiers a firm type, one a kind (organize_loc files their names
# by these prefixes, which the type's key, company_<name>, completes).
TOWN_MILD_PREFIX = "te_pa_town_mild_"
TOWN_HARSH_PREFIX = "te_pa_town_harsh_"
TOWN_MILD_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_flag_positive.dds"
TOWN_HARSH_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_gear_positive.dds"

# Relief (Task 8): the relief line's cost, one country modifier a firm type, and the country variable holding each
# one's multiplier (its weekly cost); the lift at the seat, one state modifier a firm type. organize_loc files their
# names by these prefixes, which the type's key, company_<name>, completes. The cost carries the Budget breakdown's
# mirror for Energy and Industry Programs (gen_budget_breakdown.source_type("expense", "energy_industry"), which
# test_private_actors_relief.py holds this to).
RELIEF_PREFIX = "te_pa_relief_"
RELIEF_LIFT_PREFIX = "te_pa_relief_lift_"
RELIEF_MULT_PREFIX = "te_pa_rm_"
RELIEF_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_coins_negative.dds"
RELIEF_LIFT_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_gear_positive.dds"
RELIEF_BUDGET_MIRROR = "country_te_budget_expense_energy_industry_add"
# Concessions abroad (Task 9): the concession in another country, one state modifier a firm type (since the second
# pass's Concessions track, C4, the draw of investment: the construction efficiency of the building groups its type works
# in, DRAW_TYPE, in that state), and the trading post on the frontier, one a firm type (a colony's growth in the same
# state region). organize_loc files their names by these prefixes, which the type's key, company_<name>, completes.
CONCESSION_PREFIX = "te_pa_concession_"
POST_PREFIX = "te_pa_post_"
CONCESSION_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_gear_positive.dds"
POST_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_flag_positive.dds"
# The state panel's modifier rows leave out the firms' state modifiers that the state card (te_state_pa_card) already
# lists: a family a holding, each one modifier a firm type, numbered as te_pa_g_type numbers the types. A row can't
# test 325 names a family each frame, so it compares the modifier's name with the one name its state's type variable
# picks: Localize(Concatenate('te_pa_mn_<family>_', <the type as text>)), where te_pa_mn_<family>_<N> is an alias of
# type N's modifier name (and _0, no type, a text no modifier carries). The type reaches the GUI through
# te_pa_gui_st_<slot>_t, the variable or 0. (family, its modifiers' prefix); then (slot, family, the state variable
# holding its type). test_hidden_state_modifiers.py holds both rows and the count to these tables.
STATE_CARD_FAMILIES = (
    ("found", FOUNDATION_PREFIX),
    ("town_mild", TOWN_MILD_PREFIX),
    ("town_harsh", TOWN_HARSH_PREFIX),
    ("cn", CONCESSION_PREFIX),
    ("post", POST_PREFIX),
    ("lift", RELIEF_LIFT_PREFIX),
)
STATE_CARD_SLOTS = (
    ("found", "found", "te_pa_st_found_type"),
    ("town_mild", "town_mild", "te_pa_st_town_type"),
    ("town_harsh", "town_harsh", "te_pa_st_town_type"),
    ("c1", "cn", "te_pa_c1_type"),
    ("c2", "cn", "te_pa_c2_type"),
    ("post", "post", "te_pa_st_post_type"),
    ("lift", "lift", "te_pa_st_lift_type"),
)
STATE_CARD_NAME_PREFIX = "te_pa_mn_"
STATE_CARD_COUNT = "te_pa_gen_st_card_mod_count"


def state_card_type_value(var: str) -> str:
    """The script value a state-card slot's type variable reaches the GUI through: te_pa_gui_st_<found|town|c1|...>_t."""
    return f"te_pa_gui_st_{var.removeprefix('te_pa_st_').removeprefix('te_pa_').removesuffix('_type')}_t"


# The draw's modifier type for a building group (Plan.draw_groups): vanilla generates one for each group that sets
# construction_efficiency_modifier = yes, the mod registers its own four (mod_entity_modifier_types.txt).
DRAW_TYPE = "building_group_{}_construction_efficiency_add"
# The draw's groups by name on the surfaces (the Concessions track's C7): the custom loc, and its generated keys' prefix
# (organize_loc's PA_GENERATED_PREFIXES files them; the fallback, te_pa_cn_draw_groups_none, is hand-written).
DRAW_GROUPS_CUSTOM = "te_pa_cn_draw_groups"
DRAW_GROUPS_PREFIX = "te_pa_cn_groups_"

HEADER = (
    "# AUTO-GENERATED by scripts/generators/gen_private_actors.py - do not edit manually.\n"
    "# Private Actors, the firms' sectors: docs/superpowers/specs/2026-11-28-actors-firms-design.md\n"
    "# (§ 5.1, § 8.1, § 10.1). Hand-set inputs: scripts/generators/private_actors_config.py.\n"
)

GOOD_SLOTS = ("in1", "in2", "out", "main")
GOOD_UNKNOWN_KEY = "te_pa_good_unknown"
LAW_UNKNOWN_KEY = "te_pa_law_unknown"
IG_UNKNOWN_KEY = "te_pa_ig_unknown"
TECH_UNKNOWN_KEY = "te_pa_tech_unknown"
BUILDING_UNKNOWN_KEY = "te_pa_building_unknown"
MOVEMENT_UNKNOWN_KEY = "te_pa_mv_unknown"
# A movement type whose own name reads script (as vanilla's royalists did, "[COUNTRY.GetCustom(...)] Movement", which no
# container or modifier tooltip can resolve) is named by a generated key of its own, its short name and "Movement"
# (movement_name_key; organize_loc files them by this prefix). None does while the mod's replace file makes the
# royalists' type names plain (vanilla_known_bugs.md, "Vanilla bugs the mod fixes"); this stays for a new one.
MOVEMENT_NAME_PREFIX = "te_pa_mvname_"
STANCE_MIN, STANCE_MAX = -2, 2

_INPUT_RE = re.compile(r"goods_input_(\w+)_add")
_OUTPUT_RE = re.compile(r"goods_output_(\w+)_add")
_EMPLOY_RE = re.compile(r"building_employment_\w+_add")
_SUBSIDY_RE = re.compile(r"country_building_(\w+)_require_subsidies_bool")
_COLLECTIVIZE_RE = re.compile(r"building_group_(\w+)_allowed_collectivization_add")


# ---------------------------------------------------------------------------
# Parsed-data helpers
# ---------------------------------------------------------------------------

def _unwrap(value):
    """Strip the parser's (operator, value) wrappers."""
    while isinstance(value, (tuple, list)) and len(value) == 2 and isinstance(value[0], str) \
            and value[0] in ("=", "?=", "<", ">", "<=", ">="):
        value = value[1]
    return value


def _names(value) -> list[str]:
    out: list[str] = []

    def walk(x):
        x = _unwrap(x)
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, (list, tuple)):
            for y in x:
                walk(y)

    walk(value)
    return out


def _number(value) -> float:
    value = _unwrap(value)
    if isinstance(value, (list, tuple)):
        return sum(_number(v) for v in value)
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _body(table: dict, key: str) -> dict:
    body = _unwrap(table.get(key))
    return body if isinstance(body, dict) else {}


def _keys_deep(value, key: str) -> list:
    """Every value of `key` anywhere inside a parsed block."""
    found: list = []

    def walk(x):
        x = _unwrap(x)
        if isinstance(x, dict):
            for k, v in x.items():
                if k == key:
                    found.extend(_names(v))
                walk(v)
        elif isinstance(x, (list, tuple)):
            for y in x:
                walk(y)

    walk(value)
    return found


def _has_key_deep(value, key: str) -> bool:
    value = _unwrap(value)
    if isinstance(value, dict):
        return any(k == key or _has_key_deep(v, key) for k, v in value.items())
    if isinstance(value, (list, tuple)):
        return any(_has_key_deep(v, key) for v in value)
    return False


_OPERATORS = ("=", "?=", "<", ">", "<=", ">=", "!=", "==")


def _is_entry(value) -> bool:
    """One parsed `operator value` pair (a key's single entry), not a list of a repeated key's entries."""
    return isinstance(value, (tuple, list)) and len(value) == 2 and isinstance(value[0], str) \
        and value[0] in _OPERATORS


def _script(block) -> str:
    """A parsed trigger block written back as one line of script: each key's entries in order, a repeated key's
    in the order the parse kept them (the parse groups a repeated key's entries at its first place, which a
    trigger's implicit AND does not mind). Raises on a shape it can't write."""
    block = _unwrap(block)
    if not isinstance(block, dict):
        raise ValueError(f"not a trigger block: {block!r}")
    parts = []
    for key, value in block.items():
        for op, item in ([value] if _is_entry(value) else list(value)):
            if not (isinstance(op, str) and op in _OPERATORS):
                raise ValueError(f"cannot write {key}: {value!r}")
            parts.append(f"{key} {op} {_script_item(item)}")
    return " ".join(parts)


def _script_item(item) -> str:
    if isinstance(item, dict):
        return "{ " + _script(item) + " }"
    if isinstance(item, (tuple, list)):
        return "{ " + " ".join(_script_item(x) for x in item) + " }"
    return str(item)


def _fmt(number: float) -> str:
    if float(number).is_integer():
        return str(int(number))
    return f"{number:.6f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------------------
# The data
# ---------------------------------------------------------------------------

def load_state(root: Path = ROOT):
    """The entity types the generator reads: vanilla from the committed snapshot, the mod's from disk."""
    from mod_state import VANILLA_COMMON_DIRS, ModState
    from vanilla_parsed import load

    snapshot = load(str(root / "vanilla_parsed"))
    state = ModState(
        {kind: "/nonexistent" for kind in KINDS},
        {kind: str(root / "common" / VANILLA_COMMON_DIRS[kind]) for kind in KINDS},
        vanilla_data=snapshot.data,
    )
    if state.parse_failures:
        raise ValueError(f"Cannot generate the Private Actors sectors from an incomplete parse: {state.parse_failures}")
    return state


@dataclass(frozen=True)
class Data:
    company_types: dict
    buildings: dict
    pm_groups: dict
    pms: dict
    goods: dict
    technologies: dict
    laws: dict
    building_groups: dict
    pop_needs: dict
    character_traits: dict = None
    ideologies: dict = None
    interest_groups: dict = None
    law_groups: dict = None
    political_movements: dict = None

    @classmethod
    def from_state(cls, mod_state) -> "Data":
        def get(kind):
            return mod_state.get_data(kind) or {}
        return cls(get("Company Types"), get("Buildings"), get("PM Groups"), get("PMs"), get("Goods"),
                   get("Technologies"), get("Laws"), get("Building Groups"), get("Pop Needs"),
                   get("Character Traits"), get("Ideologies"), get("Interest Groups"), get("Law Groups"),
                   get("Political Movements"))

    def personality_traits(self) -> list[str]:
        """Every trait of type personality, by key (§ 5.3 reads only these)."""
        return sorted(t for t in (self.character_traits or {})
                      if _unwrap(_body(self.character_traits, t).get("type")) == "personality")

    def character_ideologies(self) -> list[str]:
        """Every ideology a character can hold (character_ideology = yes), by key."""
        return sorted(i for i in (self.ideologies or {})
                      if _unwrap(_body(self.ideologies, i).get("character_ideology")) == "yes")

    def cost(self, good: str) -> float:
        return _number(_body(self.goods, good).get("cost"))

    def is_local(self, good: str) -> bool:
        return _unwrap(_body(self.goods, good).get("local")) == "yes"

    def category(self, good: str) -> str | None:
        return _unwrap(_body(self.goods, good).get("category"))

    def group_chain(self, building: str) -> list[str]:
        out: list[str] = []
        group = _unwrap(_body(self.buildings, building).get("building_group"))
        while isinstance(group, str) and group not in out:
            out.append(group)
            group = _unwrap(_body(self.building_groups, group).get("parent_group"))
        return out

    def is_flagship(self, building: str) -> bool:
        return cfg.COMPANY_FLAGSHIP_GROUP in self.group_chain(building)

    def method_groups(self, building: str) -> list[str]:
        return [g for g in _names(_body(self.buildings, building).get("production_method_groups")) if g in self.pm_groups]

    def methods(self, group: str) -> list[str]:
        return [p for p in _names(_body(self.pm_groups, group).get("production_methods")) if p in self.pms]

    def base_method(self, group: str) -> str | None:
        methods = self.methods(group)
        for pm in methods:
            if _unwrap(_body(self.pms, pm).get("is_default")) == "yes":
                return pm
        return methods[0] if methods else None

    def need_goods(self) -> set[str]:
        goods: set[str] = set()
        for name in self.pop_needs:
            for entry in _keys_deep(self.pop_needs[name], "goods"):
                goods.add(entry)
        return goods

    def law_group(self, law: str) -> str | None:
        return _unwrap(_body(self.laws, law).get("group"))

    def laws_of(self, group: str) -> list[str]:
        return [law for law in self.laws if self.law_group(law) == group]

    def law_modifier_keys(self, law: str) -> list[str]:
        body = _body(self.laws, law)
        keys: list[str] = []
        for block in ("modifier", "institution_modifier"):
            mods = _unwrap(body.get(block))
            if isinstance(mods, dict):
                keys += list(mods)
        return keys

    def law_techs(self, law: str) -> list[str]:
        return _names(_body(self.laws, law).get("unlocking_technologies"))

    def law_has_can_enact(self, law: str) -> bool:
        return "can_enact" in _body(self.laws, law)

    def group_gate(self, group: str):
        """The law group's change_allowed_trigger (parsed; None without one): while it is false no law of the
        group can be enacted, whatever the law's own can_enact says (vanilla's trade policy group: no change under
        forced_market_opening)."""
        gate = _body(self.law_groups or {}, group).get("change_allowed_trigger")
        return _unwrap(gate) if gate is not None else None


@dataclass(frozen=True)
class Building:
    inputs: dict      # good -> amount a level, base methods
    outputs: dict
    jobs: float
    techs: frozenset
    marked: frozenset  # method markers some method carries


def read_building(data: Data, name: str) -> Building:
    inputs: dict = {}
    outputs: dict = {}
    jobs = 0.0
    techs: set = set()
    marked: set = set()
    for group in data.method_groups(name):
        base = data.base_method(group)
        for pm in data.methods(group):
            body = _body(data.pms, pm)
            techs.update(_names(body.get("unlocking_technologies")))
            for feature in cfg.FEATURES.values():
                if feature.method_marker and _has_key_deep(body.get("building_modifiers"), feature.method_marker):
                    marked.add(feature.method_marker)
            if pm != base:
                continue
            mods = _unwrap(body.get("building_modifiers"))
            if not isinstance(mods, dict):
                continue
            for block in ("workforce_scaled", "level_scaled"):
                entries = _unwrap(mods.get(block))
                if not isinstance(entries, dict):
                    continue
                for key, value in entries.items():
                    if m := _INPUT_RE.fullmatch(key):
                        inputs[m.group(1)] = inputs.get(m.group(1), 0.0) + _number(value)
                    elif m := _OUTPUT_RE.fullmatch(key):
                        outputs[m.group(1)] = outputs.get(m.group(1), 0.0) + _number(value)
                    elif block == "level_scaled" and _EMPLOY_RE.fullmatch(key):
                        jobs += _number(value)
    return Building(inputs, outputs, jobs, frozenset(techs), frozenset(marked))


@dataclass(frozen=True)
class Sector:
    company: str
    buildings: tuple[str, ...]
    inputs: tuple[str, ...]      # up to two, largest first
    output: str | None
    output_local: bool
    jobs: int
    techs: tuple[str, ...]
    features: tuple[str, ...]    # the features that hold, in FEATURES order
    # Its building types in the order expansion tries them (te_pa_gen_expand): those that make the good most of all its
    # building types' output value is (flagships counted, ties to the most of it), the most of it a level first, then
    # the type's other buildings, flagships last. Issue #2490 left this order as it was: the owned-build verb (#2484's
    # follow-up) will order expansion by the levels the firm owns. Not its main type: that is Sector.main.
    expand: tuple[str, ...] = ()
    # Its building types that are not a company flagship (a flagship's name is the company's): the concession's
    # pull, the competitor test and Invest Here read these.
    plain: tuple[str, ...] = ()
    # Its extension_building_types that are not a flagship nor one of its own building types: the buildings an
    # industry charter could add to it. Not its sector (see the module's docstring); read only by the rivals'
    # competitor test (render_rival_triggers).
    extensions: tuple[str, ...] = ()
    # Issue #2490: the building types that may be its main type, in the static order: its plain types that make a good,
    # its static main type first, then the earliest to open (building_era), then by key. At its turn the firm's main
    # type is the one its headquarters owns the most levels of (ties to the earlier here), kept until another leads by
    # te_pa_main_margin; owning none, the first (te_pa_read_main).
    candidates: tuple[str, ...] = ()
    # Issue #2490: its static main building type (build_sectors' rule), which makes its static main output: the
    # fallback for a firm that owns none of its candidates, and the reading of a type by number (a self-check's)
    main: str | None = None


@dataclass(frozen=True)
class MainReading:
    """Issue #2490: what a building type gives a firm whose main type it is. Its good, the output its base methods make
    the most of by value a level (ties by key); how much of it a level; its two largest inputs by value, less local
    goods, goods it makes itself and INPUTS_LEFT_OUT (private_actors_config.MAIN_INPUT_OVERRIDES where its base
    method misleads); whether the good is local; and the era it opens in (building_era)."""
    good: str | None
    amount: float
    inputs: tuple[str, ...]
    local: bool
    era: int


def tech_era(data: Data, tech: str) -> int:
    era = _unwrap(_body(data.technologies, tech).get("era"))
    return int(era.removeprefix("era_")) if isinstance(era, str) and era.removeprefix("era_").isdigit() else 0


def building_era(data: Data, building: str) -> int:
    """The era a building type opens in: the latest era of its unlocking technologies, 0 with none. A project building
    (the Space Elevator) has none of its own: its construction site's."""
    techs = _names(_body(data.buildings, building).get("unlocking_technologies"))
    if not techs:
        techs = _names(_body(data.buildings, f"{building}_construction_site").get("unlocking_technologies"))
    return max((tech_era(data, t) for t in techs if t in data.technologies), default=0)


def main_reading(data: Data, building: str, read: Building) -> MainReading:
    values = {g: a * data.cost(g) for g, a in read.outputs.items() if g in data.goods and a > 0}
    good = min(values, key=lambda g: (-values[g], g)) if values else None
    input_value: dict = {}
    for g, amount in read.inputs.items():
        if g in data.goods and not data.is_local(g) and g not in read.outputs and g not in cfg.INPUTS_LEFT_OUT:
            input_value[g] = input_value.get(g, 0.0) + amount * data.cost(g)
    inputs = tuple(g for g, v in sorted(input_value.items(), key=lambda kv: (-kv[1], kv[0])) if v > 0)[:2]
    if building in cfg.MAIN_INPUT_OVERRIDES:
        inputs = tuple(cfg.MAIN_INPUT_OVERRIDES[building])
        missing = [g for g in inputs if g not in data.goods]
        if missing:
            raise ValueError(f"MAIN_INPUT_OVERRIDES[{building}] names no good: {missing}")
    return MainReading(good, read.outputs.get(good, 0.0) if good else 0.0, inputs,
                       bool(good and data.is_local(good)), building_era(data, building))


def law_sets(data: Data) -> dict:
    """What the law-derived features read: removed building types, subsidized ones, collectivizable groups."""
    removes = {f.law_removes: set(_keys_deep(_body(data.laws, f.law_removes).get("on_activate"), "remove_building"))
               for f in cfg.FEATURES.values() if f.law_removes}
    subsidizes = {}
    for f in cfg.FEATURES.values():
        if f.law_subsidizes:
            subsidizes[f.law_subsidizes] = {
                f"building_{m.group(1)}" for k in data.law_modifier_keys(f.law_subsidizes)
                if (m := _SUBSIDY_RE.fullmatch(k))
            }
    collectivizes = {}
    for f in cfg.FEATURES.values():
        for law in f.law_collectivizes:
            collectivizes[law] = {m.group(1) for k in data.law_modifier_keys(law) if (m := _COLLECTIVIZE_RE.fullmatch(k))}
    return {"removes": removes, "subsidizes": subsidizes, "collectivizes": collectivizes}


def _feature_holds(feature, data: Data, company: str, buildings: list[str], read: dict, output: str | None,
                   sets: dict, need_goods: set[str]) -> bool:
    if company in feature.companies:
        return True
    if feature.buildings and any(b in feature.buildings for b in buildings):
        return True
    plain = [b for b in buildings if not data.is_flagship(b)]
    if feature.groups and any(set(feature.groups) & set(data.group_chain(b)) for b in plain):
        return True
    if feature.method_marker and any(feature.method_marker in read[b].marked for b in buildings):
        return True
    if feature.output_categories and output and output in need_goods \
            and data.category(output) in feature.output_categories:
        return True
    if feature.law_removes and set(buildings) & sets["removes"][feature.law_removes]:
        return True
    if feature.law_subsidizes and set(buildings) & sets["subsidizes"][feature.law_subsidizes]:
        return True
    if feature.law_collectivizes:
        groups = set().union(*(sets["collectivizes"][law] for law in feature.law_collectivizes))
        if any(groups & set(data.group_chain(b)) for b in plain):
            return True
    return False


def type_top_good(data: Data, buildings: list[str], read: dict) -> str | None:
    """The good most of a type's building types' output value is, each type's share of its own output summed
    (flagships counted; ties to the most of it by value, then by key): the sector's output before issue #2490, which
    the expansion order (expansion_order) and the output-category features (_feature_holds) still read."""
    share: dict = {}
    raw: dict = {}
    for b in buildings:
        values = {g: a * data.cost(g) for g, a in read[b].outputs.items() if g in data.goods}
        total = sum(values.values())
        for good, value in values.items():
            if value > 0 and total > 0:
                share[good] = share.get(good, 0.0) + value / total
                raw[good] = raw.get(good, 0.0) + value
    return min(share, key=lambda g: (-round(share[g], 9), -raw[g], g)) if share else None


def expansion_order(data: Data, buildings: list[str], plain: list[str], read: dict) -> tuple[str, ...]:
    """Sector.expand: the order expansion tries a type's building types in (te_pa_gen_expand), as before issue #2490:
    the plain types that make its type_top_good, the most of it a level first; then its other plain types; flagships
    last."""
    top = type_top_good(data, buildings, read)
    makers = sorted((b for b in plain if top and read[b].outputs.get(top, 0) > 0), key=lambda b: -read[b].outputs[top])
    return tuple(makers + [b for b in plain if b not in makers] + [b for b in buildings if b not in plain])


def build_sectors(data: Data, mains: dict | None = None) -> list[Sector]:
    """Every company type's sector, by name; excluded types and types with no known building are left out. MAINS, a
    dict, is filled with each candidate's MainReading (Plan.mains).

    The static reading (issue #2490), the fallback for a firm that owns none of its candidates and the order that
    settles a tie: among the goods its candidates make most of, the one most of their output is, each building's share
    of its output value summed (a building that makes one good counts 1 for it); a tie to the good of the earliest
    building type to open (the era of its unlocking technologies), then the most of it by value, then by key. Its main
    type is the candidate whose good that is, the earliest to open, then the one making most of it a level. A company
    flagship is never a candidate. Its inputs are its main type's."""
    sets = law_sets(data)
    need_goods = data.need_goods()
    researchable = {t for t in data.technologies if _unwrap(_body(data.technologies, t).get("can_research")) != "no"}
    cache: dict[str, Building] = {}
    readings: dict[str, MainReading] = {}
    sectors = []
    for company in sorted(data.company_types):
        if company in cfg.EXCLUDED_COMPANY_TYPES:
            continue
        buildings = []
        for b in _names(_body(data.company_types, company).get("building_types")):
            if b.startswith("building_") and b in data.buildings and b not in buildings:
                buildings.append(b)
        if not buildings:
            continue
        for b in buildings:
            if b not in cache:
                cache[b] = read_building(data, b)
        read = {b: cache[b] for b in buildings}
        plain = [b for b in buildings if not data.is_flagship(b)]
        for b in plain:
            if b not in readings:
                readings[b] = main_reading(data, b, read[b])
        cands = [b for b in plain if readings[b].good]

        share: dict = {}
        raw: dict = {}
        for b in cands:
            values = {g: a * data.cost(g) for g, a in read[b].outputs.items() if g in data.goods and a > 0}
            total = sum(values.values())
            for good, value in values.items():
                if value > 0 and total > 0:
                    share[good] = share.get(good, 0.0) + value / total
                    raw[good] = raw.get(good, 0.0) + value
        tops = {readings[b].good for b in cands}
        opens = {g: min(readings[b].era for b in cands if readings[b].good == g) for g in tops}
        output = min(tops, key=lambda g: (-round(share[g], 9), opens[g], -raw[g], g)) if tops else None
        main = min((b for b in cands if readings[b].good == output),
                   key=lambda b: (readings[b].era, -readings[b].amount, b)) if output else None
        inputs = readings[main].inputs if main else ()

        jobs = round(sum(read[b].jobs for b in buildings) / len(buildings))
        techs = tuple(sorted({t for b in buildings for t in read[b].techs if t in researchable}))
        top = type_top_good(data, buildings, read)
        features = tuple(name for name, f in cfg.FEATURES.items()
                         if _feature_holds(f, data, company, buildings, read, top, sets, need_goods))
        expand = expansion_order(data, buildings, plain, read)
        if not main:
            main = plain[0] if plain else buildings[0]
        order = [main] + sorted((b for b in cands if b != main), key=lambda b: (readings[b].era, b)) \
            if main in cands else []
        extensions = []
        for b in _names(_body(data.company_types, company).get("extension_building_types")):
            if b.startswith("building_") and b in data.buildings and b not in buildings and b not in extensions \
                    and not data.is_flagship(b):
                extensions.append(b)
        sectors.append(Sector(company, tuple(buildings), inputs, output,
                              bool(output and data.is_local(output)), jobs, techs, features, expand, tuple(plain),
                              tuple(extensions), tuple(order), main))
    if mains is not None:
        mains.update(readings)
    return sectors


@dataclass(frozen=True)
class Law:
    key: str
    group: str
    index: int
    row: object  # cfg.Row
    techs: tuple[str, ...]
    can_enact: bool
    gate: str = ""  # its group's change_allowed_trigger written as script (_script), "" when the group has none


def law_catalog(data: Data) -> list[Law]:
    """The covered laws that exist, in the table's order, numbered from 1; then the trade policies a firm may ask
    for (cfg.TRADE_POLICIES' candidates, the owner's of 2026-11-29), numbered after them; then the groups added
    later (cfg.LAW_GROUPS_AFTER_TRADE: the Colonization group, 2026-12-11) and the laws added later to a group already
    numbered (cfg.LAWS_APPENDED), so no number a save holds moves. A candidate's one term is its protection stance signed by the move (cfg.trade)."""
    def gate(group):
        found = data.group_gate(group)
        return _script(found) if found is not None else ""

    laws = []

    def add(key, group, row):
        if key in data.laws:
            laws.append(Law(key, group, len(laws) + 1, row, tuple(data.law_techs(key)),
                            data.law_has_can_enact(key), gate(group)))

    def table(groups):
        for group in groups:
            for key, row in cfg.LAW_TABLE[group].items():
                if key not in cfg.LAWS_APPENDED:
                    add(key, group, row)

    table([g for g in cfg.LAW_TABLE if g not in cfg.LAW_GROUPS_AFTER_TRADE])
    for key, policy in cfg.TRADE_POLICIES.items():
        if policy.candidate and key in data.laws:
            row = cfg.row(cfg.trade(policy.protection), why=policy.why)
            laws.append(Law(key, cfg.TRADE_POLICY_GROUP, len(laws) + 1, row, tuple(data.law_techs(key)),
                            data.law_has_can_enact(key), gate(cfg.TRADE_POLICY_GROUP)))
    # groups added after the trade candidates were numbered (cfg.LAW_GROUPS_AFTER_TRADE), so no number moves
    table(cfg.LAW_GROUPS_AFTER_TRADE)
    for key in cfg.LAWS_APPENDED:
        add(key, *next((group, rows[key]) for group, rows in cfg.LAW_TABLE.items() if key in rows))
    return laws


@dataclass(frozen=True)
class Tech:
    """A researchable technology (Task 7): its key, era and number (by key from 1), and its prerequisites."""
    key: str
    era: int
    index: int
    prereqs: tuple[str, ...] = ()


def research_catalog(data: Data) -> tuple:
    """Every technology a country can research (``can_research = no`` left out), by key, numbered from 1; then the
    technologies added later (cfg.RESEARCH_APPENDED, in its order), numbered after them, so no number a save holds
    moves."""
    rows = []
    appended = [key for key in cfg.RESEARCH_APPENDED if key in data.technologies]
    for key in [*sorted(set(data.technologies) - set(appended)), *appended]:
        body = _body(data.technologies, key)
        if _unwrap(body.get("can_research")) == "no":
            continue
        era = int(str(_unwrap(body.get("era"))).removeprefix("era_"))
        rows.append((key, era, tuple(_names(body.get("unlocking_technologies")))))
    return tuple(Tech(key, era, n, prereqs) for n, (key, era, prereqs) in enumerate(rows, 1))


def read_era_costs(root: Path = ROOT) -> dict[int, int]:
    """Each era's technology cost (common/technology/eras/00_eras.txt), which the research and theft amounts are
    shares of."""
    from paradox_file_parser import ParadoxFileParser

    parser = ParadoxFileParser()
    parser.parse_file(str(root / ERAS_FILE), apply_directives=False)
    return {int(name.removeprefix("era_")): int(_number(_body(parser.data, name).get("technology_cost")))
            for name in parser.data}


@dataclass(frozen=True)
class Plan:
    sectors: list
    goods: list          # every good, by key; index = position + 1
    techs: list          # the union of the sectors' technologies, by key; index = position + 1
    laws: list
    traits: tuple = ()       # the personality traits that exist, by key
    ideologies: tuple = ()   # the character ideologies that exist, by key
    # The modifier types vanilla or another of the mod's definition files registers (registered_types)
    registered: frozenset = frozenset()
    # A loc key's English text, the mod's over vanilla's (entity_loc), for the generated names; None: unread
    loc: object = None
    # Every interest group type (vanilla's and the mod's), by key; index = position + 1 (Task 5a's patronage)
    igs: tuple = ()
    # Task 7: every researchable technology (Tech, by key from 1), each era's technology cost, and the sectors'
    # building types by key (index = position + 1: te_pa_g_main, a type's main building type's number)
    research: tuple = ()
    era_costs: dict = None
    buildings: tuple = ()
    # The goods no market sets a tariff on (tradeable = no: gold), by key (Task 5b's tariffs)
    untradeable: frozenset = frozenset()
    # Task 9: each good's main maker, the building type (not a flagship) whose base methods make the most of it a
    # level (good -> building), where a concession for Cheaper Inputs looks for its input
    producers: dict = None
    # The Concessions track's C4: each sector building's chain of building groups, its own first, then each parent
    # (Data.group_chain), which the draw of investment reads (draw_groups)
    chains: dict = None
    # Standing's wage term (the owner's, 2026-11-29): each sector building type's jobs a level, the level_scaled
    # employment of its base methods (Building.jobs, which Sector.jobs averages), rounded
    jobs: dict = None
    # The campaign for a law (the third pass's laws track): every political movement type (vanilla's and the mod's), in
    # private_actors_config.MOVEMENT_NUMBER_ORDER's order, then any type it lacks by key (movement_order); index =
    # position + 1 (te_pa_gen_mv_n, the movement NameLocs). Not in version(): a movement's number names only a ledger
    # line's movement and a reading refreshed at each turn and quarter, so a renumbering costs a ledger line its
    # movement's name and lapses nothing; the append-only order keeps a new type from renumbering the others.
    movements: tuple = ()
    # The movement types a country can hold more than one of at once (the chassis S4's review): those whose definition
    # picks a culture or a religion for each movement (culture_selection_trigger, religion_selection_trigger), so one
    # country may hold a Sunni and a Shiite movement_muslim_nationalist, or a slave revolt for each enslaved culture.
    # The movement actor's mirror is keyed by the type (te_pa_mam_<field>_<type key>), so such a type is never hosted
    # by its type key: since the organizations' slice C it is hosted through the identity slots (ma_slot_types,
    # te_pa_mam_<field>_i<n>).
    ma_keyed: frozenset = frozenset()
    # Organizations slice C (the organizations design § 14, § 21.10): of Plan.ma_keyed, the field each picks by,
    # "culture" (culture_selection_trigger) or "religion" (religion_selection_trigger), by key: a National
    # organization's people (te_pa_gen_org_people) and the link its identity slot's key is read from.
    ma_people: dict = None
    # Organizations (the organizations design § 7.1): each movement type's category, its own ideology, and whether its
    # religion_selection_trigger selects the state religion (is_state_religion at its top, not under a NOT), by key,
    # which the mapping's rule reads (org_archetype_by_rule)
    movement_rows: dict = None
    # The review of 2026-12-04: each law of ORG_DEMAND_LAWS and of ORG_DEMAND_LADDERS to its group, by key (the
    # Demand's bar by type, te_pa_gen_od_barred)
    od_groups: dict = None
    # The follow-up of 2026-12-04 (te_pa_gen_od_best): each hosted type's ideologies, the one its definition may set at
    # creation first and its own last (_od_type_ideologies); each of those ideologies' law stances, -2 to 2; every law
    # of each group a hosted type's cause names (ORG_DEMAND_GROUPS); and a variant law's parent, whose stances it takes
    od_ideologies: dict = None
    od_stances: dict = None
    od_group_laws: dict = None
    od_parents: dict = None
    # Issue #2490: each candidate main type's MainReading (build_sectors), by building key: the good a firm whose main
    # type it is makes, and the two inputs its Cheaper Inputs reads
    mains: dict = None
    # The colonial hooks (2026-12-11, the scoping doc's colonial point 5): the hosted types whose organization is the
    # imperial side, those whose own ideologies or whose leaders' (character_support_trigger) approve a colonial law
    # (CE_IMPERIAL_LAWS), read off the parsed ideologies (_ce_imperial_types)
    ce_imperial: tuple = ()

    def version(self) -> int:
        """te_pa_gen_version: a stable number for every list this file numbers (the company types, goods, sector and
        researchable technologies, laws, building types and interest groups), so a mod update that renumbers any of
        them changes it. Saves keep the numbers on states and firms; the hand-written checks compare against this
        (te_pa_gen_ver_check, te_pa_gen_ver_state) and re-derive or lapse what an old number names. Five digits, so
        it stays an exact integer in a script value; a collision is one in 90,000 per change."""
        lists = (
            [s.company for s in self.sectors], list(self.goods), list(self.techs),
            [t.key for t in self.research], [law.key for law in self.laws], list(self.buildings), list(self.igs),
        )
        text = "\n--\n".join("\n".join(items) for items in lists)
        return zlib.crc32(text.encode("utf-8")) % 90000 + 10000

    def compatible_versions(self) -> list[int]:
        """The earlier versions the present numbering strictly extends (cfg.COMPATIBLE_VERSIONS: each with the count
        of laws it numbered; cfg.COMPATIBLE_RESEARCH_APPENDED, cfg.COMPATIBLE_GOODS_APPENDED,
        cfg.COMPATIBLE_SECTOR_TECHS_APPENDED and cfg.COMPATIBLE_BUILDINGS_APPENDED: how many of each appended list it numbered, none when unlisted), each
        checked: the present lists with the laws and each appended list cut to those counts hash to it, so every other list is unchanged and laws and technologies were only appended to. An entry
        that is not is left out, so a save stamped with it is treated as any other old version (the safe side);
        test_gen_private_actors.py fails on such an entry in the mod's own tree, so it is dropped from the config too."""
        current = self.version()
        appended = sum(1 for t in self.research if t.key in cfg.RESEARCH_APPENDED)
        appended_goods = sum(1 for g in self.goods if g in cfg.GOODS_APPENDED)

        def research(version):
            later = appended - cfg.COMPATIBLE_RESEARCH_APPENDED.get(version, 0)
            return self.research[:len(self.research) - later] if later > 0 else self.research

        def goods(version):
            later = appended_goods - cfg.COMPATIBLE_GOODS_APPENDED.get(version, 0)
            return self.goods[:len(self.goods) - later] if later > 0 else self.goods

        appended_techs = sum(1 for t in self.techs if t in cfg.SECTOR_TECHS_APPENDED)

        def techs(version):
            later = appended_techs - cfg.COMPATIBLE_SECTOR_TECHS_APPENDED.get(version, 0)
            return self.techs[:len(self.techs) - later] if later > 0 else self.techs

        appended_buildings = sum(1 for b in self.buildings if b in cfg.BUILDINGS_APPENDED)

        def buildings(version):
            later = appended_buildings - cfg.COMPATIBLE_BUILDINGS_APPENDED.get(version, 0)
            return self.buildings[:len(self.buildings) - later] if later > 0 else self.buildings

        return sorted(version for version, count in cfg.COMPATIBLE_VERSIONS.items()
                      if 0 < count <= len(self.laws) and version != current
                      and dataclasses.replace(self, laws=self.laws[:count], research=research(version),
                                              goods=goods(version), techs=techs(version),
                                              buildings=buildings(version)).version()
                      == version)

    def input_maker(self, building: str) -> str:
        """The building type a Cheaper Inputs concession looks for (Task 9, § 7.1: "a state ... that makes its input
        good") for a firm whose inputs are those of the main type BUILDING (issue #2490): the main maker of its first
        input that has one, else of its second, else BUILDING itself."""
        for good in self.mains[building].inputs if building in (self.mains or {}) else ():
            maker = (self.producers or {}).get(good)
            if maker:
                return maker
        return building

    def main_goods(self) -> list[str]:
        """Every good some candidate main type makes (Plan.mains), by key: the goods a firm's main output may be."""
        return sorted({m.good for m in (self.mains or {}).values() if m.good})

    def ladder(self, sector) -> tuple[str, ...]:
        """The building types a reading by the firm's main type tells apart (issue #2490): its candidates, or its
        static main type alone where it has none (Sector.main). The first is the static one, the ladders' last branch
        (an else), so a firm whose main type is unread or unknown reads it."""
        return sector.candidates or (sector.main,)

    def good_index(self, good: str) -> int:
        return self.goods.index(good) + 1

    def type_good_index(self, building: str) -> int:
        """Market Power by building type (the owner, 2026-12-19): the number of the good BUILDING makes as a main
        type (Plan.mains), which the type's Hold and Reach are read on (te_pa_type_power); 0 for a type that is no
        candidate (a flagship, or one that makes no good), which reads the firm's main output instead."""
        reading = (self.mains or {}).get(building)
        return self.good_index(reading.good) if reading and reading.good else 0

    def research_tech(self, key: str) -> Tech:
        return next(t for t in self.research if t.key == key)

    def research_index(self, key: str) -> int:
        return self.research_tech(key).index

    def research_order(self, techs) -> list[str]:
        """A sector's technologies in the order its research weighs them: earliest era first, then by key."""
        return sorted(techs, key=lambda k: (self.research_tech(k).era, k))

    def building_index(self, building: str) -> int:
        return self.buildings.index(building) + 1

    def cut_types(self) -> list[str]:
        """Every building type some firm type lists (Sector.buildings, its flagship's too), sorted: one cut each."""
        return sorted({b for s in self.sectors for b in s.buildings})

    def research_base(self, era: int) -> Decimal:
        """The full research grant before the laboratory and the law: research_share of the era's cost."""
        return Decimal(self.era_costs[era]) * Decimal(str(cfg.NUMBERS["research_share"]))

    def research_max_steps(self) -> int:
        """The ladder's top rung: a full grant with the laboratory at 100 under an open Intellectual Property law."""
        steps = Decimal(cfg.NUMBERS["research_steps"])
        top = steps * (1 + Decimal(str(cfg.NUMBERS["research_lab_extra"]))) \
            * (1 + Decimal(str(cfg.NUMBERS["research_open_ip_extra"])))
        return int(top.to_integral_value(rounding=ROUND_FLOOR))

    def research_amount(self, era: int, steps: int) -> int:
        """The progress a rung gives: steps eighths (research_steps-ths) of the base grant, rounded down."""
        amount = self.research_base(era) * steps / Decimal(cfg.NUMBERS["research_steps"])
        return int(amount.to_integral_value(rounding=ROUND_FLOOR))

    def steal_amount(self, era: int) -> int:
        """The progress a theft gives: steal_share of the era's cost, rounded down."""
        amount = Decimal(self.era_costs[era]) * Decimal(str(cfg.NUMBERS["steal_share"]))
        return int(amount.to_integral_value(rounding=ROUND_FLOOR))

    def tech_index(self, tech: str) -> int:
        return self.techs.index(tech) + 1

    def type_index(self, company: str) -> int:
        """A firm type's number, its sector's place in the plan from 1 (te_pa_g_type, te_pa_st_found_type)."""
        return next(n for n, s in enumerate(self.sectors, 1) if s.company == company)

    def missing_throughput_types(self) -> list[str]:
        """``building_<b>_throughput_add`` for each sector building no other definition registers."""
        names = {f"{b}_throughput_add" for s in self.sectors for b in s.buildings}
        return sorted(names - self.registered)

    def ig_index(self, ig: str) -> int:
        return self.igs.index(ig) + 1

    def movement_index(self, movement: str) -> int:
        return self.movements.index(movement) + 1

    def fundable_movements(self) -> list[str]:
        """The movement types the firms' money can move (the third pass's laws track, L1): those whose pop-support
        modifier, ``state_pop_support_movement_<type>_mult``, a definition registers (vanilla registers it for 33 of
        its movements, the mod for more, movement_modifier_types.txt), less the cultural and religious
        movements (private_actors_config.MOVEMENT_MONEY_EXCLUDED, the owner's rule: no mechanic that targets a culture
        or a religion). Money for a movement of any other type goes to patronage, as a firm's money did before."""
        return [m for m in self.movements
                if MOVEMENT_SUPPORT.format(m) in self.registered and m not in cfg.MOVEMENT_MONEY_EXCLUDED]

    def draw_groups(self, sector) -> tuple[str, ...]:
        """The building groups a concession of the type draws investment to (second pass § 6.5, "What the host gets";
        the Concessions track's C4): for each of its building types that is not a company flagship (Sector.plain, plan
        P17: a flagship sits under bg_private_infrastructure and bg_infrastructure, so its group would speed every
        railway and port in the state), the nearest group in its chain whose construction efficiency type
        (DRAW_TYPE) a definition registers, each group once, in the buildings' order. A group with an ancestor already
        in the list goes: a building group's modifier reaches its child groups' buildings, so each building is covered
        once, by the broadest of the type's groups (Rosatom's nuclear plants, bg_clean_power under bg_power, through
        bg_power). The first is the one the concession_draw self-check reads (te_pa_gen_cn_draw_read)."""
        nearest: list[str] = []
        above: dict[str, set] = {}
        for building in sector.plain:
            chain = (self.chains or {}).get(building, ())
            for at, group in enumerate(chain):
                if DRAW_TYPE.format(group) in self.registered:
                    if group not in nearest:
                        nearest.append(group)
                        above[group] = set(chain[at + 1:])
                    break
        return tuple(g for g in nearest if not above[g] & set(nearest))

    def drawless_types(self) -> list[str]:
        """The firm types whose concession draws nothing: no building type of theirs but a flagship reaches a group
        with a construction efficiency type (today the arts firms, whose buildings sit under bg_urban_facilities)."""
        return [s.company for s in self.sectors if not self.draw_groups(s)]

    def missing_pol_str_types(self) -> list[str]:
        """``interest_group_<ig>_pol_str_mult`` for each interest group type no definition registers (vanilla
        registers its eight; one the mod adds would need it)."""
        return sorted({f"interest_group_{ig}_pol_str_mult" for ig in self.igs} - self.registered)

    def tariff_goods(self) -> list[str]:
        """The goods some sector reads whose import tariff a market can set (Task 5b): the read goods but the
        untradeable ones (gold), whose tariff reading is a flat 0."""
        return [g for g in self.read_goods() if g not in self.untradeable]

    def reach_goods(self) -> list[str]:
        """The goods Market Power's trade readings read (second pass § 6.2): the goods a firm's main output may be
        (main_goods, issue #2490) that are neither local (no world market) nor untradeable (gold), by key. A firm whose
        output is one of those reads an import share and a world share of 0 and an advantage of -1 (Review Focus 2),
        so its Reach is the tariff's."""
        return sorted({m.good for m in (self.mains or {}).values() if m.good and not m.local} - self.untradeable)

    def local_outputs(self) -> list[str]:
        """The main outputs that cannot be traded (second pass § 6.2): local (electricity, services, transportation)
        or untradeable (gold), the complement of ``reach_goods`` among main_goods. A firm that makes one has no world
        price to take, so its Reach is 1 (``te_pa_gen_reach_local``)."""
        return sorted(set(self.main_goods()) - set(self.reach_goods()))

    def read_goods(self) -> list[str]:
        """The goods a firm reads a price of: each candidate main type's inputs and its good when not local."""
        used = set()
        for m in (self.mains or {}).values():
            used.update(m.inputs)
            if m.good and not m.local:
                used.add(m.good)
        return sorted(used)


_TOP_LEVEL_RE = re.compile(r"^(?:[A-Z_]+:)?(\w+)\s*=\s*\{", re.MULTILINE)


def registered_types(root: Path = ROOT) -> frozenset:
    """The modifier types registered by vanilla (the committed snapshot) or by any of the mod's definition files
    but this generator's own, so a type another file takes over drops out of the generated file."""
    import json

    names = set(json.loads((root / VANILLA_MODIFIER_TYPES).read_text(encoding="utf-8")))
    folder = root / MODIFIER_TYPES_DIR
    if folder.is_dir():
        for path in sorted(folder.glob("*.txt")):
            if path.name == MODIFIER_TYPES_OUT.name:
                continue
            names.update(_TOP_LEVEL_RE.findall(path.read_text(encoding="utf-8-sig")))
    return frozenset(names)


_LOC_LINE_RE = re.compile(r'^\s*([\w.\-]+):\d*\s*"(.*)"')
VANILLA_LOC = Path("vanilla_parsed/localization_english.json")


def entity_loc(root: Path = ROOT):
    """A lookup of a key's English text, the mod's (``replace/`` last) over vanilla's snapshot, leaving out this
    generator's own loc file: the names the generated names splice in (a building's, a company's)."""
    import json

    vanilla = {}
    if (root / VANILLA_LOC).is_file():
        vanilla = json.loads((root / VANILLA_LOC).read_text(encoding="utf-8"))
    mod: dict[str, str] = {}
    loc_dir = root / "localization" / "english"
    if loc_dir.is_dir():
        files = sorted((p for p in loc_dir.rglob("*.yml") if p.name != LOC_OUT.name),
                       key=lambda p: (p.parent.name == "replace", p.name))
        for path in files:
            for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
                if m := _LOC_LINE_RE.match(line):
                    mod[m.group(1)] = m.group(2)

    def lookup(key: str):
        if key in mod:
            return mod[key]
        value = vanilla.get(key)
        return value if isinstance(value, str) else None

    return lookup


def movement_order(present) -> tuple:
    """The movement types the data holds, numbered (Plan.movements): those private_actors_config.MOVEMENT_NUMBER_ORDER
    lists, in its order, then any it does not, by key. A listed type the data lacks is skipped, which renumbers the
    types after it; test_pa_org.MovementNumberTest fails then, so the list is looked at."""
    known = [m for m in cfg.MOVEMENT_NUMBER_ORDER if m in present]
    return tuple(known + sorted(m for m in present if m not in cfg.MOVEMENT_NUMBER_ORDER))


def build_plan(mod_state, root: Path = ROOT) -> Plan:
    data = Data.from_state(mod_state)
    mains: dict = {}
    sectors = build_sectors(data, mains)
    for s in sectors:
        if not s.company.startswith("company_"):
            raise ValueError(f"{s.company}: organize_loc files the trust's modifier names by te_pa_*_company_")
    igs = tuple(sorted(set(data.interest_groups or {}) - set(cfg.IGS_LEFT_OUT)))
    for ig in igs:
        if not ig.startswith("ig_"):
            raise ValueError(f"{ig}: organize_loc files the patronage modifiers' names by {PATRONAGE_PREFIX}ig_")
    for movement in data.political_movements or {}:
        if not movement.startswith("movement_"):
            raise ValueError(f"{movement}: organize_loc files the movement money's names by "
                             f"{MOVEMENT_MONEY_PREFIX}movement_")
    techs = sorted({t for s in sectors for t in s.techs} - set(cfg.SECTOR_TECHS_APPENDED))
    techs += [t for t in cfg.SECTOR_TECHS_APPENDED if any(t in s.techs for s in sectors)]
    research = research_catalog(data)
    known = {t.key for t in research}
    for s in sectors:
        if set(s.techs) - known:
            raise ValueError(f"{s.company}: technologies outside the research catalog: {set(s.techs) - known}")
    era_costs = read_era_costs(root)
    missing = {t.era for t in research} - set(era_costs)
    if missing:
        raise ValueError(f"eras with no technology_cost in {ERAS_FILE}: {sorted(missing)}")
    listed = {b for s in sectors for b in s.buildings}
    buildings = tuple(sorted(listed - set(cfg.BUILDINGS_APPENDED))
                      + [b for b in cfg.BUILDINGS_APPENDED if b in listed])
    for ig in cfg.IG_BUSINESS:
        if ig not in igs:
            raise ValueError(f"IG_BUSINESS names {ig}, which is no interest group type")
    goods = sorted(g for g in data.goods if g not in cfg.GOODS_NOT_NUMBERED and g not in cfg.GOODS_APPENDED)
    goods += [g for g in cfg.GOODS_APPENDED if g in data.goods and g not in cfg.GOODS_NOT_NUMBERED]
    return Plan(sectors, goods, techs, law_catalog(data),
                tuple(data.personality_traits()), tuple(data.character_ideologies()), registered_types(root),
                entity_loc(root), igs, research, era_costs, buildings,
                untradeable=frozenset(g for g in data.goods if _unwrap(_body(data.goods, g).get("tradeable")) == "no"),
                producers=goods_producers(data), chains={b: tuple(data.group_chain(b)) for b in buildings},
                jobs={b: round(read_building(data, b).jobs) for b in buildings},
                movements=movement_order(data.political_movements or {}),
                ma_keyed=frozenset(m for m in data.political_movements or {}
                                   if MA_KEYED_FIELDS & set(_body(data.political_movements, m))),
                ma_people={m: ("culture" if "culture_selection_trigger" in _body(data.political_movements, m)
                               else "religion")
                           for m in data.political_movements or {}
                           if MA_KEYED_FIELDS & set(_body(data.political_movements, m))},
                movement_rows={m: movement_row(data.political_movements, m) for m in data.political_movements or {}},
                od_groups={key: _unwrap(_body(data.laws, key).get("group")) for key in _od_law_keys()
                           if key in data.laws},
                mains={b: mains[b] for s in sectors for b in s.candidates},
                ce_imperial=_ce_imperial_types(data),
                **_od_best_data(data))


def _od_type_ideologies(movements: dict, key: str) -> tuple:
    """A movement type's ideologies, the order the Demand's choice tests them in: each its definition may set at
    creation (set_core_ideology in its on_created: the cultural minority's four pluralist ideologies), then its own
    `ideology` (a movement with a core ideology set may hold its own too; the core one speaks for it)."""
    body = _body(movements, key)
    own = _unwrap(body.get("ideology"))
    cores: list = []
    for found in _keys_deep(body, "set_core_ideology"):
        cores += [name for name in _names(found) if name not in cores and name != own]
    return tuple(cores + ([own] if own else []))


def _od_best_data(data) -> dict:
    """Plan's od_ideologies, od_stances, od_group_laws and od_parents (te_pa_gen_od_best)."""
    movements = data.political_movements or {}
    kinds = {m: _od_type_ideologies(movements, m) for m in cfg.MA_HOSTED if m in movements}
    stances = {}
    for ideology in sorted({i for options in kinds.values() for i in options}):
        out = {}
        for key, body in _body(data.ideologies or {}, ideology).items():
            if key.startswith("lawgroup_") and isinstance(_unwrap(body), dict):
                out.update({law: _OD_STANCE[_unwrap(v)] for law, v in _unwrap(body).items()
                            if _unwrap(v) in _OD_STANCE})
        stances[ideology] = out
    wanted = {g for m in kinds for g in cfg.ORG_DEMAND_GROUPS.get(m, ((), ""))[0]}
    group_laws: dict = {g: [] for g in wanted}
    parents = {}
    for law in sorted(data.laws or {}):
        body = _body(data.laws, law)
        group = _unwrap(body.get("group"))
        if group in group_laws:
            group_laws[group].append(law)
            if _unwrap(body.get("parent")):
                parents[law] = _unwrap(body.get("parent"))
    return {"od_ideologies": kinds, "od_stances": stances,
            "od_group_laws": {g: tuple(laws) for g, laws in group_laws.items()}, "od_parents": parents}


def _ce_imperial_types(data) -> tuple:
    """The hosted types whose organization counts as the imperial side on the Colonial Empire's bar
    (te_pa_gen_org_imperial): one of its own ideologies (_od_type_ideologies) or of the ideologies its
    character_support_trigger names (the leaders it draws, as the jingoist leader for the reactionaries, the cultural
    majority, the Bonapartists, the Meiji Restorationists and the Cossacks) approves a law of CE_IMPERIAL_LAWS."""
    movements = data.political_movements or {}
    out = []
    for m in cfg.MA_HOSTED:
        if m not in movements:
            continue
        body = _body(movements, m)
        ideologies = list(_od_type_ideologies(movements, m))
        for found in _keys_deep(body.get("character_support_trigger"), "has_ideology"):
            ideologies += [n.removeprefix("ideology:") for n in _names(found)]
        for ideology in ideologies:
            stances = {}
            for key, group in _body(data.ideologies or {}, ideology).items():
                if key.startswith("lawgroup_") and isinstance(_unwrap(group), dict):
                    stances.update({law: _OD_STANCE.get(_unwrap(v), 0) for law, v in _unwrap(group).items()})
            if any(stances.get(law, 0) >= 1 for law in cfg.CE_IMPERIAL_LAWS):
                out.append(m)
                break
    return tuple(out)


def movement_row(movements: dict, key: str) -> tuple:
    """A movement type's (category, ideology, selects the state religion) for the organizations' rule."""
    body = _body(movements, key)
    selection = _unwrap(body.get("religion_selection_trigger"))
    state = isinstance(selection, dict) and "is_state_religion" in selection
    return _unwrap(body.get("category")), _unwrap(body.get("ideology")), state


def goods_producers(data: Data) -> dict:
    """Each good's main maker (Task 9): among the building types, not company flagships, whose base methods make it,
    the one it is most of the output value of (its own product, not a by-product: an iron mine's iron, not the seabed
    mine's), then the one open earliest (the oil rig's oil, not the synthetics plant's: the latest era of the building's
    unlocking technologies), then one named for it, then the most of it a level. A good no building makes has none."""
    best: dict = {}
    for b in sorted(data.buildings):
        if not b.startswith("building_") or data.is_flagship(b):
            continue
        outputs = {g: a for g, a in read_building(data, b).outputs.items() if a > 0 and g in data.goods}
        total = sum(a * data.cost(g) for g, a in outputs.items())
        opened = building_era(data, b) if outputs else 0
        for good, amount in outputs.items():
            share = amount * data.cost(good) / total if total > 0 else 0.0
            rank = (round(share, 6), -opened, good in b, amount)
            if good not in best or rank > best[good][0]:
                best[good] = (rank, b)
    out = {good: b for good, (_rank, b) in sorted(best.items())}
    out.update({g: b for g, b in cfg.INPUT_MAKER_OVERRIDES.items() if g in data.goods and b in data.buildings})
    return out


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def _block(lines: list[str]) -> str:
    return "\n".join(lines) + "\n"


def _comment(text: str) -> list[str]:
    """A prose comment, wrapped to the file's width."""
    return textwrap.wrap(" ".join(text.split()), width=110, initial_indent="# ", subsequent_indent="# ")


EFFECTS_PREAMBLE = """\
#
# te_pa_gen_assess (company scope) writes, on the company:
#   te_pa_g_known          1 when this file knows the type (0: excluded, or a type added after generation)
#   te_pa_g_type           the type's number in this file, from 1 (the order of the branches below; 0 unknown):
#                          a state holds it for its foundation's modifier (te_pa_st_found_type)
#   te_pa_g_sector_levels  the home country's levels of the type's building types
#   te_pa_g_jobs           staff a level of its buildings employs by the base methods
#   te_pa_g_main           its main building type's number (the sectors' building types by key, from 1; issue
#                          #2490): te_pa_main, the one its headquarters owns the most levels of (te_pa_read_main,
#                          at the top of its turn), where set and one of its type's candidates; else the type's
#                          static main type. Another country's firm that shares it is its rival (te_pa_rival_firm)
#   te_pa_g_in_main, te_pa_g_out_main  the main type whose inputs (in1, in2) and output (out) its goals read
#                          (te_pa_gen_main_slots): te_pa_g_main, or while Cheaper Inputs (inputs) or A Protected
#                          Market (output) is under way, the main type the goal was set with (te_pa_goal_main)
#   te_pa_g_<slot>_good    the good's index (goods by key, from 1; 0 none), slots in1, in2 (the two inputs of
#                          te_pa_g_in_main), out (the good te_pa_g_out_main makes) and main (the good te_pa_g_main
#                          makes: its main output now, which Reach, Standing and the rivals read).
#                          te_pa_row_reason_good and its kin name it
#   te_pa_g_<slot>_pricier the home market's price of it over base, less 1, signed (0.4 = 40% above base)
#   te_pa_g_<slot>_imported, _exported  1 while the home market imports (exports) any of it
#   te_pa_g_<slot>_tariff  its import tariff level in the home market, -3 (max subventions) to 3 (max tariffs),
#                          as set: whether the trade policy lets it collect is the hand-written readers' (Task 5b)
#   te_pa_g_out_local, te_pa_g_main_local  1 when that output is a local good, whose price and trade are not read
#   te_pa_g_f_<feature>    the sector features (private_actors_config.FEATURES), 0 or 1
#   te_pa_g_tech_count     how many technologies unlock a method of its building types
#   te_pa_g_tech_gap       how many of them the home country lacks and can research, each counted
#                          te_pa_gen_tech_held_bonus more while some country holds it (te_pa_gen_tech_cache)
#   te_pa_g_tech_c1, _c2, _c3  Task 7: the first three of them by era (then by key), by their number among every
#                          researchable technology (by key from 1; 0 none): its research and theft candidates
#   te_pa_g_tech_cur       Task 7: the technology the home country is researching, when it is one of them (0 not)
#   te_pa_g_ver            te_pa_gen_version when these were written: an older one means a mod update has
#                          renumbered the lists since (te_pa_gen_ver_firm assesses the firm again)
# A static fact is rewritten each call, so a config change never leaves one stale.
"""


def _main_ladder(plan: Plan, sector, var: str, body, indent: str) -> list[str]:
    """A ladder over the firm's main type (issue #2490): one branch for each building of Plan.ladder(sector) but the
    first, on var:VAR, and the first, the static main type, in the closing else, so a firm whose VAR is unset or names
    none of them reads the static one. body(building, indent) gives a branch's lines. One building: its lines bare.
    Branches that do nothing (a body of comments alone) at the chain's end are left out (empty_effect_audit's
    empty_block): their case falls through to nothing the same; one inside the chain stays, since it claims its case."""
    order = plan.ladder(sector)
    if len(order) == 1:
        return body(order[0], indent)
    branches = [(b, body(b, indent + "\t")) for b in (*order[1:], order[0])]
    while branches and all(line.lstrip().startswith("#") for line in branches[-1][1]):
        branches.pop()
    if not branches:
        return [f"{indent}# {', '.join(order)}: nothing read"]
    lines = []
    for n, (b, branch) in enumerate(branches):
        if b == order[0]:
            lines += [f"{indent}else = {{  # {b}", *branch, f"{indent}}}"]
        else:
            lines += [f"{indent}{'if' if n == 0 else 'else_if'} = {{",
                      f"{indent}\tlimit = {{ var:{var} ?= {plan.building_index(b)} }}  # {b}", *branch, f"{indent}}}"]
    return lines


def _read_inputs(plan: Plan, building: str, indent: str) -> list[str]:
    inputs = plan.mains[building].inputs if building in (plan.mains or {}) else ()
    lines = [f"{indent}te_pa_gen_read_good = {{ SLOT = {slot} GOOD = {good} IDX = {plan.good_index(good)} }}"
             for slot, good in zip(("in1", "in2"), inputs)]
    return lines or [f"{indent}# {building}: no inputs read"]


def _read_output(plan: Plan, building: str, slot: str, indent: str) -> list[str]:
    reading = (plan.mains or {}).get(building)
    if not reading or not reading.good:
        return [f"{indent}# {building}: no output"]
    n = plan.good_index(reading.good)
    if reading.local:
        return [f"{indent}set_variable = {{ name = te_pa_g_{slot}_good value = {n} }}",
                f"{indent}set_variable = {{ name = te_pa_g_{slot}_local value = 1 }}"]
    return [f"{indent}te_pa_gen_read_good = {{ SLOT = {slot} GOOD = {reading.good} IDX = {n} }}"]


def render_assess(plan: Plan) -> str:
    lines = ["te_pa_gen_assess = {"]
    lines += [
        "\tset_variable = { name = te_pa_g_known value = 0 }",
        "\tset_variable = { name = te_pa_g_type value = 0 }",
        "\tset_variable = { name = te_pa_g_sector_levels value = 0 }",
        "\tset_variable = { name = te_pa_g_jobs value = 0 }",
        "\tset_variable = { name = te_pa_g_out_local value = 0 }",
        "\tset_variable = { name = te_pa_g_main_local value = 0 }",
        "\tset_variable = { name = te_pa_g_tech_count value = 0 }",
        "\tset_variable = { name = te_pa_g_tech_gap value = 0 }",
        "\tset_variable = { name = te_pa_g_tech_c1 value = 0 }",
        "\tset_variable = { name = te_pa_g_tech_c2 value = 0 }",
        "\tset_variable = { name = te_pa_g_tech_c3 value = 0 }",
        "\tset_variable = { name = te_pa_g_tech_cur value = 0 }",
        "\tset_variable = { name = te_pa_g_main value = 0 }",
        "\tset_variable = { name = te_pa_g_in_main value = 0 }",
        "\tset_variable = { name = te_pa_g_out_main value = 0 }",
        "\tset_variable = { name = te_pa_g_ver value = te_pa_gen_version }",
    ]
    lines += [f"\tte_pa_gen_clear_good = {{ SLOT = {slot} }}" for slot in GOOD_SLOTS]
    lines += [f"\tset_variable = {{ name = te_pa_g_f_{name} value = 0 }}" for name in cfg.FEATURES]

    def main_body(b, indent):
        return [f"{indent}set_variable = {{ name = te_pa_g_main value = {plan.building_index(b)} }}",
                *_read_output(plan, b, "main", indent)]

    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        summary = ", ".join(b.removeprefix("building_") for b in s.buildings)
        lines += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
            f"\t\t# {summary} | in {', '.join(s.inputs) or '-'} | out {s.output or '-'}"
            f" | {', '.join(s.features) or 'no features'}",
            "\t\tset_variable = { name = te_pa_g_known value = 1 }",
            f"\t\tset_variable = {{ name = te_pa_g_type value = {position + 1} }}",
            "\t\tset_variable = {",
            "\t\t\tname = te_pa_g_sector_levels",
            "\t\t\tvalue = {",
            "\t\t\t\tvalue = 0",
            "\t\t\t\towner = {",
            *(f"\t\t\t\t\tadd = \"country_has_building_type_levels(bt:{b})\"" for b in s.buildings),
            "\t\t\t\t}",
            "\t\t\t}",
            "\t\t}",
            f"\t\tset_variable = {{ name = te_pa_g_jobs value = {s.jobs} }}",
            *_main_ladder(plan, s, "te_pa_main", main_body, "\t\t"),
            "\t\tte_pa_gen_main_slots = yes",
            *_main_ladder(plan, s, "te_pa_g_in_main", lambda b, i: _read_inputs(plan, b, i), "\t\t"),
            *_main_ladder(plan, s, "te_pa_g_out_main", lambda b, i: _read_output(plan, b, "out", i), "\t\t"),
        ]
        lines += [f"\t\tset_variable = {{ name = te_pa_g_f_{name} value = 1 }}" for name in s.features]
        if s.techs:
            lines.append(f"\t\tset_variable = {{ name = te_pa_g_tech_count value = {len(s.techs)} }}")
            lines += [f"\t\tte_pa_gen_tech_check = {{ TECH = {t} N = {plan.tech_index(t)} R = {plan.research_index(t)} }}"
                      for t in plan.research_order(s.techs)]
        lines.append("\t}")
    lines.append("}")
    return _block(lines)


GOOD_HELPERS = """\
# Scope: a company, inside te_pa_gen_assess's branch for its type, te_pa_g_main written (issue #2490). The main types
# whose goods its goals read: te_pa_g_in_main for its two inputs (slots in1, in2) and te_pa_g_out_main for its output
# (out). Each is its main type in force, but a goal under way keeps the main type it was set with (te_pa_goal_main,
# te_pa_choose_goal): Cheaper Inputs (1) its inputs, A Protected Market (2) its output, so a shift in its holdings never
# rewrites a goal already set. Its output now, which Reach, Standing and the rivals read, is slot main's.
te_pa_gen_main_slots = {
	set_variable = { name = te_pa_g_in_main value = var:te_pa_g_main }
	set_variable = { name = te_pa_g_out_main value = var:te_pa_g_main }
	if = {
		limit = {
			var:te_pa_goal ?= 1
			has_variable = te_pa_goal_main
			var:te_pa_goal_main > 0
		}
		set_variable = { name = te_pa_g_in_main value = var:te_pa_goal_main }
	}
	else_if = {
		limit = {
			var:te_pa_goal ?= 2
			has_variable = te_pa_goal_main
			var:te_pa_goal_main > 0
		}
		set_variable = { name = te_pa_g_out_main value = var:te_pa_goal_main }
	}
}

# Scope: a company. Resets one good slot of te_pa_gen_assess's readings.
te_pa_gen_clear_good = {
	set_variable = { name = te_pa_g_$SLOT$_good value = 0 }
	set_variable = { name = te_pa_g_$SLOT$_pricier value = 0 }
	set_variable = { name = te_pa_g_$SLOT$_imported value = 0 }
	set_variable = { name = te_pa_g_$SLOT$_exported value = 0 }
	set_variable = { name = te_pa_g_$SLOT$_tariff value = 0 }
}

# Scope: a company. Reads one good of its sector in its owner's market: the index, the signed price over
# base (te_pa_gen_firm_price_<good>), whether the market imports and exports it, and its import tariff level
# (te_pa_gen_firm_tariff_<good>, Task 5b: -3 max subventions to 3 max tariffs, as set, whatever the trade
# policy lets it collect). Every read of the market is null-safe (market ?=): a country that has lost every state
# while a war it is in runs on has none (docs/vanilla/vanilla_known_bugs.md), and reads 0 here.
te_pa_gen_read_good = {
	set_variable = { name = te_pa_g_$SLOT$_good value = $IDX$ }
	set_variable = { name = te_pa_g_$SLOT$_pricier value = te_pa_gen_firm_price_$GOOD$ }
	set_variable = { name = te_pa_g_$SLOT$_tariff value = te_pa_gen_firm_tariff_$GOOD$ }
	if = {
		limit = { owner = { market ?= { mg:$GOOD$ ?= { market_goods_imports > 0 } } } }
		set_variable = { name = te_pa_g_$SLOT$_imported value = 1 }
	}
	else = {
		set_variable = { name = te_pa_g_$SLOT$_imported value = 0 }
	}
	if = {
		limit = { owner = { market ?= { mg:$GOOD$ ?= { market_goods_exports > 0 } } } }
		set_variable = { name = te_pa_g_$SLOT$_exported value = 1 }
	}
	else = {
		set_variable = { name = te_pa_g_$SLOT$_exported value = 0 }
	}
}
"""

TECH_HELPERS = """\
# Scope: a company. One technology of its sector: counted in te_pa_g_tech_gap when the home country lacks it
# and can research it, te_pa_gen_tech_held_bonus more while te_pa_gen_tech_cache found some country holding it.
# Task 7: such a technology is also one of the first three candidates for its research and theft while a slot is
# free (the calls come earliest era first), and the candidate it is researching (R: its number among every
# researchable technology). All of it inside the gap's branch, so a firm with no gap pays nothing more (§ 13).
te_pa_gen_tech_check = {
	if = {
		limit = {
			owner = {
				NOT = { has_technology_researched = $TECH$ }
				can_research = $TECH$
			}
		}
		change_variable = { name = te_pa_g_tech_gap add = 1 }
		if = {
			limit = { has_global_variable = te_pa_gen_tech_held_$N$ }
			change_variable = { name = te_pa_g_tech_gap add = te_pa_gen_tech_held_bonus }
		}
		if = {
			limit = { var:te_pa_g_tech_c1 ?= 0 }
			set_variable = { name = te_pa_g_tech_c1 value = $R$ }
		}
		else_if = {
			limit = { var:te_pa_g_tech_c2 ?= 0 }
			set_variable = { name = te_pa_g_tech_c2 value = $R$ }
		}
		else_if = {
			limit = { var:te_pa_g_tech_c3 ?= 0 }
			set_variable = { name = te_pa_g_tech_c3 value = $R$ }
		}
		if = {
			limit = { owner = { is_researching_technology = $TECH$ } }
			set_variable = { name = te_pa_g_tech_cur value = $R$ }
		}
	}
}

# Any scope. Whether some country holds one technology, into the global te_pa_gen_tech_held_<N>.
te_pa_gen_tech_cache_one = {
	if = {
		limit = { any_country = { has_technology_researched = $TECH$ } }
		set_global_variable = { name = te_pa_gen_tech_held_$N$ value = 1 }
	}
	else_if = {
		limit = { has_global_variable = te_pa_gen_tech_held_$N$ }
		remove_global_variable = te_pa_gen_tech_held_$N$
	}
}
"""


def render_tech_cache(plan: Plan) -> str:
    lines = [
        "# Any scope; run once a year. For every technology on some sector's list, whether some country holds",
        "# it: te_pa_gen_tech_held_<index> (technologies by key, from 1), which te_pa_gen_assess reads.",
        "te_pa_gen_tech_cache = {",
        *(f"\tte_pa_gen_tech_cache_one = {{ TECH = {t} N = {plan.tech_index(t)} }}" for t in plan.techs),
        "}",
    ]
    return _block(lines)


LAW_PICK_PREAMBLE = """\
# Scope: a company. Its stances on the covered laws (te_pa_gen_stance_<law>), with the index of the law each
# comes from (the table's order, from 1; 0 none), for the reason line and te_pa_row_reason_law:
#   te_pa_g_law_worst, _worst_law        the law in force that burdens the sector most (stance <= 0)
#   te_pa_g_law_best, _best_law          the law it names: of the laws it could move to that favor it (its side > 0,
#                                        issue #2188: never one that would outlaw its cartel or take its charter;
#                                        te_pa_gen_law_open_<law>), the one whose side times its chance to advance if
#                                        enacted now scores most (pa5, the owner, 2026-12-01: "the firm should aim for
#                                        what is plausible"), a law read at or below te_pa_law_pick_floor left out;
#                                        te_pa_g_law_best its side (0 when none is named), which the goal's pressure
#                                        and the ask read; laws close in score drawn (pa5: each score times
#                                        te_pa_law_pick_factor, 1 plus a draw within te_pa_law_pick_spread, in the
#                                        walk's comparisons), and among laws tied after it, one drawn fairly
#                                        (te_pa_g_law_best_ties, the count, gone after the pick); the law a campaign,
#                                        a petition or a pledge of the firm already names (te_pa_law_keep_value) kept
#                                        while it is still a candidate, unless the highest score is
#                                        te_pa_law_pick_keep times its own or more (both without the factor)
#   te_pa_g_law_best_score, _best_chance the named law's score (its side times its chance, without the factor) and
#                                        its chance to advance (0 when none)
#   te_pa_g_law_cands, _floor_n          the laws that passed the tests before the chance (its side above 0, open,
#                                        allowed), and of them those read at the floor: the law_pick_chance
#                                        self-check's and the save scan's
#   te_pa_g_law_enacting, _enacting_law  the law the home country is enacting, when covered: its stance (a labor
#                                        law's pressure, te_pa_p_labor_law, where stance and side are one)
#   te_pa_g_law_side_enacting            its side on that law (issue #2188, te_pa_gen_side_<law>), what counts it for
#                                        or against, and the goal's pressure from it and its reason
# The stances read the firm's own record too (te_pa_share, te_pa_posture, te_pa_lab, te_pa_campaign_total),
# so run it after the turn has written those.
"""

LAW_HELPERS = """\
# Scope: a company. One covered law in force: kept when it burdens the sector more than the worst so far. L7: a law
# it may not campaign or petition for in its country (te_pa_camp_law_allowed, te_pa_g_law_try the law's number) is
# left out, as in the open pick, so once private ownership has ended neither the goal's pressure nor its stake rests
# on an economic system or labor law in force that it may do nothing about.
te_pa_gen_law_pick_in_force = {
	set_variable = { name = te_pa_g_law_try value = $N$ }
	if = {
		limit = {
			owner = { has_law = law_type:$LAW$ }
			te_pa_gen_stance_$LAW$ < var:te_pa_g_law_worst
			te_pa_camp_law_allowed = { VAR = te_pa_g_law_try }
		}
		set_variable = { name = te_pa_g_law_worst value = te_pa_gen_stance_$LAW$ }
		set_variable = { name = te_pa_g_law_worst_law value = $N$ }
	}
}

# Scope: a company. One covered law: a candidate when its side is above 0 (issue #2188: the firm's side on it, SIDE:
# its stance, or te_pa_gen_side_<law> where the law could outlaw a cartel or take a charter, so a firm never picks a
# law that would outlaw its own cartel or take its charter to campaign or petition for), the home country could move
# to it, and the firm may campaign or petition for it there (L7: te_pa_camp_law_allowed, te_pa_g_law_try the law's
# number, gone after the pick, so neither its goal's pressure nor its stake rests on a law it may not ask for). Only
# then is its chance read (pa5, the owner, 2026-12-01: "ideally, the firm should aim for what is plausible"): the
# chance that an enactment begun now would advance at a checkpoint (te_pa_gen_try_chance, the quoted call that stores
# the number, as the campaign reads it), at or below te_pa_law_pick_floor (0.05: a law nobody in government backs reads
# only the country's country_law_enactment_success_add, of which the mod's spare-authority bonus, legislative_efficiency,
# gives at most 0.05) leaving it out, so the firm names no law with no backing. A candidate's score is its side times
# that chance; the highest is kept, so a law at 2 with a 28% chance beats one at 1 with 30%, and one at 1 with 25%
# beats one at 2 at the floor. Laws close in score are drawn (pa5, the owner, 2026-12-01: "Sure, if it is relatively
# easy", on a draw among laws within about 10% of the best): the walk compares each score times te_pa_law_pick_factor
# (te_pa_g_law_try_drawn), 1 plus a draw within te_pa_law_pick_spread rolled afresh for each law, so two laws within
# about a tenth of each other can change places, the closer the more often, and laws further apart never do; the floor
# is read on the chance before it. One whose drawn score equals the best so far (te_pa_g_law_pick_drawn) takes the
# best's place with a chance of one in the count of such laws found (te_pa_gen_law_tie_chance), a reservoir draw, so
# each of the tied laws is named as often as another (the owner, 2026-11-29: the law goal "sufficiently dynamic", and
# "a bit of randomness ... enough to occasionally be the difference between close options"); with the spread at 0 that
# is the only draw, as in #2214's pick. The law named carries its own side, which the goal's pressure reads, and its
# own score without the factor (te_pa_g_law_best_score). The law a campaign, a petition or a pledge of the firm already
# names (te_pa_g_law_keep, from te_pa_law_keep_value) has its score kept apart (te_pa_g_law_kept_*), and
# te_pa_gen_law_pick names it after the walk unless the highest score without the factor (te_pa_g_law_pick_top) is
# te_pa_law_pick_keep times its own or more: kept among tied laws as before (the third pass's laws track), and against
# a law a little ahead too, so a campaign is not ended and begun again each year as the chances move, and the draw never
# decides whether it is kept. The counts te_pa_g_law_cands and _floor_n are the law_pick_chance self-check's.
te_pa_gen_law_pick_open = {
	set_variable = { name = te_pa_g_law_try value = $N$ }
	set_variable = { name = te_pa_g_law_try_side value = $SIDE$ }
	if = {
		limit = {
			var:te_pa_g_law_try_side > 0
			owner = { te_pa_gen_law_open_$LAW$ = yes }
			te_pa_camp_law_allowed = { VAR = te_pa_g_law_try }
		}
		change_variable = { name = te_pa_g_law_cands add = 1 }
		set_variable = { name = te_pa_g_law_try_chance value = te_pa_gen_try_chance }
		if = {
			limit = { var:te_pa_g_law_try_chance > te_pa_law_pick_floor }
			set_variable = { name = te_pa_g_law_try_score value = var:te_pa_g_law_try_side }
			change_variable = { name = te_pa_g_law_try_score multiply = var:te_pa_g_law_try_chance }
			set_variable = { name = te_pa_g_law_try_drawn value = var:te_pa_g_law_try_score }
			change_variable = { name = te_pa_g_law_try_drawn multiply = te_pa_law_pick_factor }
			if = {
				limit = { var:te_pa_g_law_try_score > var:te_pa_g_law_pick_top }
				set_variable = { name = te_pa_g_law_pick_top value = var:te_pa_g_law_try_score }
			}
			if = {
				limit = { var:te_pa_g_law_keep ?= $N$ }
				set_variable = { name = te_pa_g_law_kept_score value = var:te_pa_g_law_try_score }
				set_variable = { name = te_pa_g_law_kept_side value = var:te_pa_g_law_try_side }
				set_variable = { name = te_pa_g_law_kept_chance value = var:te_pa_g_law_try_chance }
			}
			if = {
				limit = { var:te_pa_g_law_try_drawn > var:te_pa_g_law_pick_drawn }
				set_variable = { name = te_pa_g_law_best value = var:te_pa_g_law_try_side }
				set_variable = { name = te_pa_g_law_best_law value = $N$ }
				set_variable = { name = te_pa_g_law_best_score value = var:te_pa_g_law_try_score }
				set_variable = { name = te_pa_g_law_best_chance value = var:te_pa_g_law_try_chance }
				set_variable = { name = te_pa_g_law_best_ties value = 1 }
				set_variable = { name = te_pa_g_law_pick_drawn value = var:te_pa_g_law_try_drawn }
			}
			else_if = {
				limit = { var:te_pa_g_law_try_drawn >= var:te_pa_g_law_pick_drawn }
				change_variable = { name = te_pa_g_law_best_ties add = 1 }
				random = {
					chance = te_pa_gen_law_tie_chance
					set_variable = { name = te_pa_g_law_best value = var:te_pa_g_law_try_side }
					set_variable = { name = te_pa_g_law_best_law value = $N$ }
					set_variable = { name = te_pa_g_law_best_score value = var:te_pa_g_law_try_score }
					set_variable = { name = te_pa_g_law_best_chance value = var:te_pa_g_law_try_chance }
				}
			}
		}
		else = {
			change_variable = { name = te_pa_g_law_floor_n add = 1 }
		}
	}
}

# Scope: a company. One covered law, when the home country is enacting it: its stance (a labor law's pressure) and its
# side (SIDE, issue #2188: what its row shows, te_pa_r_stance_enacting, and the goal's pressure from it).
te_pa_gen_law_pick_enacting = {
	if = {
		limit = { owner = { is_enacting_law = law_type:$LAW$ } }
		set_variable = { name = te_pa_g_law_enacting value = te_pa_gen_stance_$LAW$ }
		set_variable = { name = te_pa_g_law_enacting_law value = $N$ }
		set_variable = { name = te_pa_g_law_side_enacting value = $SIDE$ }
	}
}
"""


def _signed(law: Law) -> bool:
    return bool(law.row.terms)


def _side(law: Law) -> str:
    """The value a reader that counts a firm for or against the law reads (issue #2188): its side, where the law
    could outlaw a cartel or take a charter (cfg.cartel_threat_kinds), else its stance."""
    return f"te_pa_gen_side_{law.key}" if cfg.cartel_threat_kinds(law.key) else f"te_pa_gen_stance_{law.key}"


def _threat_tests(kinds: tuple) -> list:
    """The tests under te_pa_gen_outlaws_cartel_<law>, after the cartel held: one kind's own, or, for a law of two
    kinds, an OR of each kind's (an AND where a kind has more than one)."""
    if len(kinds) == 1:
        return [f"\t{test}" for test in cfg.CARTEL_OUTLAWING_TESTS[kinds[0]]]
    lines = ["\tOR = {"]
    for kind in kinds:
        tests = cfg.CARTEL_OUTLAWING_TESTS[kind]
        if len(tests) == 1:
            lines.append(f"\t\t{tests[0]}")
        else:
            lines += ["\t\tAND = {"] + [f"\t\t\t{test}" for test in tests] + ["\t\t}"]
    return lines + ["\t}"]


def render_cartel_outlaw_triggers(plan: Plan) -> str:
    """te_pa_gen_outlaws_cartel_<law> for each law cfg.cartel_threat_kinds names (CARTEL_OUTLAWING, MONOPOLY_FORBIDDING),
    and te_pa_gen_enacting_outlaws_cartel."""
    laws = [law for law in plan.laws if cfg.cartel_threat_kinds(law.key)]
    parts = ["# Issue #2188 (private_actors_config.CARTEL_OUTLAWING, MONOPOLY_FORBIDDING). Scope: a company. It holds a cartel\n"
             "# the law, enacted, would outlaw (one that bans every cartel, or, while an unchartered cartel is lawful, one under\n"
             "# which it would not be) or whose monopoly charter it would take (a law that forbids monopolies).\n"]
    for law in laws:
        kinds = cfg.cartel_threat_kinds(law.key)
        lines = _comment(f"{law.key}: {', '.join(kinds)}") + [f"te_pa_gen_outlaws_cartel_{law.key} = {{",
                                                              "\thas_variable = te_pa_cartel", "\tvar:te_pa_cartel > 0"]
        lines += _threat_tests(kinds)
        parts.append(_block(lines + ["}"]))
    enacting = ["# Scope: a company. The law its home country is enacting would outlaw the cartel it holds or take its charter",
                "# (te_pa_law_threatens_cartel's reading, te_pa_trust_triggers.txt).",
                "te_pa_gen_enacting_outlaws_cartel = {", "\towner = { enacting_any_law = yes }", "\tOR = {"]
    for law in laws:
        enacting += ["\t\tAND = {", f"\t\t\towner = {{ is_enacting_law = law_type:{law.key} }}",
                     f"\t\t\tte_pa_gen_outlaws_cartel_{law.key} = yes", "\t\t}"]
    parts.append(_block(enacting + ["\t}", "}"]))
    return "\n".join(parts)


def render_side_values(plan: Plan) -> str:
    """te_pa_gen_side_<law> for each law cfg.cartel_threat_kinds names, and te_pa_gen_side_enacting (issue #2188)."""
    signed = [law for law in plan.laws if _signed(law)]
    parts = ["# Issue #2188. Scope: a company. Its side on a law that could outlaw a cartel or take a charter: its stance, but\n"
             f"# at most {cfg.CARTEL_SIDE} where it holds a cartel the law would outlaw or a charter it would take\n"
             "# (te_pa_gen_outlaws_cartel_<law>), whatever the law table gives it: a cartel is always known (only the proof a\n"
             "# suit needs can be missing), so its side gives nothing away. The readers that count a firm for or against a law\n"
             "# read it (the generator's _side).\n"]
    for law in signed:
        if cfg.cartel_threat_kinds(law.key):
            parts.append(_block([
                f"te_pa_gen_side_{law.key} = {{", f"\tvalue = te_pa_gen_stance_{law.key}",
                "\tif = {", f"\t\tlimit = {{ te_pa_gen_outlaws_cartel_{law.key} = yes }}",
                f"\t\tmax = {cfg.CARTEL_SIDE}",
                "\t}", "}"]))
    enacting = ["# Scope: a company. Its side on the law the home country is enacting (te_pa_gen_stance_enacting, its side where",
                "# its cartel is at stake); 0 when none, or not covered.",
                "te_pa_gen_side_enacting = {", "\tvalue = 0", "\tif = {",
                "\t\tlimit = { owner = { enacting_any_law = yes } }"]
    for position, law in enumerate(signed):
        keyword = "if" if position == 0 else "else_if"
        enacting.append(f"\t\t{keyword} = {{ limit = {{ owner = {{ is_enacting_law = law_type:{law.key} }} }}"
                        f" value = {_side(law)} }}")
    enacting += ["\t}", "}"]
    parts.append(_block(enacting))
    return "\n".join(parts)


# The temporaries of the law picks' walks (te_pa_gen_law_pick_open, te_pa_gen_labor_pick_open), dropped after each pick.
# pa5's draw among close laws adds three: a law's score times te_pa_law_pick_factor (te_pa_g_law_try_drawn), the
# highest of those so far (te_pa_g_law_pick_drawn, which the walk compares against) and the highest score without the
# factor (te_pa_g_law_pick_top, which the keep rule reads).
_PICK_TEMPORARIES = ("te_pa_g_law_keep", "te_pa_g_law_kept_score", "te_pa_g_law_kept_side", "te_pa_g_law_kept_chance",
                     "te_pa_g_law_try", "te_pa_g_law_try_side", "te_pa_g_law_try_chance", "te_pa_g_law_try_score",
                     "te_pa_g_law_try_drawn", "te_pa_g_law_pick_drawn", "te_pa_g_law_pick_top")

# The two the walk compares against, started at 0 before each pick's walk (both picks share them).
_PICK_WALK_START = ["\tset_variable = { name = te_pa_g_law_pick_drawn value = 0 }",
                    "\tset_variable = { name = te_pa_g_law_pick_top value = 0 }"]


def _pick_keep_lines(prefix: str) -> list:
    """After a law pick's walk (pa5, rule 3): the law a campaign, a petition or a pledge already names
    (te_pa_g_law_keep, its score this turn te_pa_g_law_kept_score where it is still a candidate) stays the pick unless
    the highest score is te_pa_law_pick_keep times its own or more (te_pa_law_pick_keep_line). Both are scores without
    the draw's factor (te_pa_g_law_pick_top, the walk's highest), so the draw among close laws decides which of them is
    named and never whether the kept law stays. `prefix` the pick's variables: te_pa_g_law_best or te_pa_g_labor_best.
    Then the walk's temporaries go."""
    lines = ["\tif = {", "\t\tlimit = {", "\t\t\thas_variable = te_pa_g_law_kept_score",
             "\t\t\tvar:te_pa_g_law_pick_top < te_pa_law_pick_keep_line", "\t\t}",
             f"\t\tset_variable = {{ name = {prefix} value = var:te_pa_g_law_kept_side }}",
             f"\t\tset_variable = {{ name = {prefix}_law value = var:te_pa_g_law_keep }}",
             f"\t\tset_variable = {{ name = {prefix}_score value = var:te_pa_g_law_kept_score }}",
             f"\t\tset_variable = {{ name = {prefix}_chance value = var:te_pa_g_law_kept_chance }}", "\t}",
             f"\tremove_variable = {prefix}_ties"]
    return lines + [f"\tte_pa_drop = {{ VAR = {var} }}" for var in _PICK_TEMPORARIES]


def render_law_pick(plan: Plan) -> str:
    signed = [law for law in plan.laws if _signed(law)]
    lines = ["te_pa_gen_law_pick = {"]
    for name in ("worst", "worst_law", "best", "best_law", "best_ties", "best_score", "best_chance", "cands",
                 "floor_n", "enacting", "enacting_law", "side_enacting"):
        lines.append(f"\tset_variable = {{ name = te_pa_g_law_{name} value = 0 }}")
    lines.append("\tset_variable = { name = te_pa_g_law_keep value = te_pa_law_keep_value }")
    lines += _PICK_WALK_START
    # The trade policy in force is read by its burden (te_pa_trade_burden_value), and its own stance is 0 (no move),
    # so the in-force pick leaves the trade policies out.
    lines += [f"\tte_pa_gen_law_pick_in_force = {{ LAW = {law.key} N = {law.index} }}" for law in signed
              if law.group != cfg.TRADE_POLICY_GROUP]
    lines += [f"\tte_pa_gen_law_pick_open = {{ LAW = {law.key} N = {law.index} SIDE = {_side(law)} }}" for law in signed]
    lines += _pick_keep_lines("te_pa_g_law_best")
    lines += ["\tif = {", "\t\tlimit = { owner = { enacting_any_law = yes } }"]
    lines += [f"\t\tte_pa_gen_law_pick_enacting = {{ LAW = {law.key} N = {law.index} SIDE = {_side(law)} }}" for law in signed]
    lines += ["\t}", "}"]
    return _block(lines)


def render_law_selfcheck(plan: Plan) -> str:
    """The open-law reading's tally: of the covered laws not in force with one unlocking technology and no
    can_enact, how many read open by law_is_available alone, and how many of those lack the technology."""
    checked = [law for law in plan.laws if len(law.techs) == 1 and not law.can_enact]
    lines = [
        "# Scope: a country. The tally behind a self-check of the open-law reading (te_pa_gen_law_open_<law>):",
        "# te_pa_sc_law_open counts the covered laws not in force, with one unlocking technology and no",
        "# can_enact, that law_is_available reads as open; te_pa_sc_law_open_untech those of them whose",
        "# technology the country lacks. OK: open >= 1 and untech = 0 (law_is_available reads the law's",
        "# technology, so it reads the rest of its unlocking too). BROKEN: untech > 0, and the open-law reading",
        "# rests on the technology lines te_pa_gen_law_open_<law> adds beside it. Task 2 logs it once a game.",
        "te_pa_gen_law_selfcheck = {",
        "\tset_variable = { name = te_pa_sc_law_open value = 0 }",
        "\tset_variable = { name = te_pa_sc_law_open_untech value = 0 }",
    ]
    for law in checked:
        lines += [
            "\tif = {",
            "\t\tlimit = {",
            f"\t\t\tNOT = {{ has_law = law_type:{law.key} }}",
            f"\t\t\tany_law = {{ type = law_type:{law.key} law_is_available = yes }}",
            "\t\t}",
            "\t\tchange_variable = { name = te_pa_sc_law_open add = 1 }",
            "\t\tif = {",
            f"\t\t\tlimit = {{ NOT = {{ has_technology_researched = {law.techs[0]} }} }}",
            "\t\t\tchange_variable = { name = te_pa_sc_law_open_untech add = 1 }",
            "\t\t}",
            "\t}",
        ]
    lines.append("}")
    return _block(lines)


SEAT_PREAMBLE = """\
# Scope: a company, from the turn when the firm has no seat or its seat has left the country (te_pa_core_effects.txt).
# The seat (§ 4.5; second pass § 6.4: it stays where the firm's works are, the headquarters recorded beside it): the
# incorporated home state with the most levels of its type's building types, saved as scope:te_pa_seat_pick (unset
# when no incorporated home state holds one; the turn falls back on the capital). te_pa_gen_seat_levels_<type> is the
# order.
"""

HQ_PREAMBLE = """\
# Scope: a company, the turn (te_pa_read_power, te_pa_core_effects.txt; second pass §§ 6.2, 6.4). Its own
# headquarters, saved as scope:te_pa_hq: the engine makes a building type for each company type, building_ + the
# type's key (building_company_kouppas for company_kouppas, read in game on 1.15.2), whose building owns the
# company's levels (num_building_assets_of_type, te_pa_gen_hold_read). Looked for first in scope:te_pa_hq_seat, the
# state the last turn found it in while that state stays in the country (te_pa_hq_state, a few buildings), then in
# every building of its home country. Unset when none is found: a company before its building exists, a headquarters
# in a state that has left the country, or a type this file does not know; the turn then falls back on the levels
# ladder and records no headquarters' state. The seat is the levels pick either way (te_pa_gen_seat_pick).
"""

WORLD_PREAMBLE = """\
# No scope; once a year (te_pa_yearly_on_action) and at the first monthly pulse with the rule on (te_pa_monthly). The
# world's production of each good a sector's Market Power reads (second pass § 6.2's world share: the sectors' main
# outputs, neither local nor untradeable), market_goods_production summed over every market, into the global
# te_pa_wp_<good>, which te_pa_gen_world_share divides by.
"""


def render_hq_find(plan: Plan) -> str:
    lines = ["te_pa_gen_hq_find = {", "\tclear_saved_scope = te_pa_hq"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        hq = f"building_{s.company}"
        lines += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
            "\t\tscope:te_pa_hq_seat ?= {",
            f"\t\t\trandom_scope_building = {{ limit = {{ is_building_type = {hq} }} save_scope_as = te_pa_hq }}",
            "\t\t}",
            "\t\tif = {",
            "\t\t\tlimit = { NOT = { exists = scope:te_pa_hq } }",
            "\t\t\towner = {",
            f"\t\t\t\trandom_scope_building = {{ limit = {{ is_building_type = {hq} }} save_scope_as = te_pa_hq }}",
            "\t\t\t}",
            "\t\t}",
            "\t}",
        ]
    lines.append("}")
    return _block(lines)


MAIN_PICK_PREAMBLE = """\
# Issue #2490. Scope: a company at its turn, scope:te_pa_hq its headquarters saved (te_pa_hq_locate). For a type with
# more than one candidate main type (Sector.candidates: its building types, flagships aside, that make a good), the
# levels its headquarters owns of each, worldwide (num_building_assets_of_type, as Hold's te_pa_ho reads them):
# te_pa_mp_best the most, te_pa_mp_pick that type's number (the earlier in the static order on a tie) and te_pa_mp_cur
# the levels of its main type in force (te_pa_main; while unset, the static one, the first). All 0 for a type with one
# candidate or without a headquarters. The hand-written te_pa_read_main decides from them and drops them.
"""


def render_main_pick(plan: Plan) -> str:
    lines = ["te_pa_gen_main_pick = {",
             *(f"\tset_variable = {{ name = {v} value = 0 }}" for v in ("te_pa_mp_best", "te_pa_mp_pick", "te_pa_mp_cur")),
             "\tif = {", "\t\tlimit = { exists = scope:te_pa_hq }"]
    first = True
    for s in plan.sectors:
        if len(s.candidates) < 2:
            continue
        lines += [f"\t\t{'if' if first else 'else_if'} = {{",
                  f"\t\t\tlimit = {{ is_company_type = company_type:{s.company} }}"]
        first = False
        for n, b in enumerate(s.candidates):
            idx = plan.building_index(b)
            in_force = (f"OR = {{ var:te_pa_main ?= {idx} NOT = {{ has_variable = te_pa_main }} }}" if n == 0
                        else f"var:te_pa_main ?= {idx}")
            lines += [
                f"\t\t\tset_variable = {{ name = te_pa_mp_n value = {{ value = 0 scope:te_pa_hq = {{ add ="
                f" \"num_building_assets_of_type({b})\" }} }} }}",
                f"\t\t\tif = {{ limit = {{ var:te_pa_mp_n > var:te_pa_mp_best }} set_variable = {{ name = te_pa_mp_best"
                f" value = var:te_pa_mp_n }} set_variable = {{ name = te_pa_mp_pick value = {idx} }} }}",
                f"\t\t\tif = {{ limit = {{ {in_force} }} set_variable = {{ name = te_pa_mp_cur value = var:te_pa_mp_n }} }}",
            ]
        lines.append("\t\t}")
    lines += ["\t}", "\tte_pa_drop = { VAR = te_pa_mp_n }", "}"]
    return MAIN_PICK_PREAMBLE + _block(lines)


def render_world_prod_cache(plan: Plan) -> str:
    lines = ["te_pa_gen_world_prod_cache = {"]
    lines += [f"\tset_global_variable = {{ name = te_pa_wp_{g} value = {{ value = 0 every_market = {{ mg:{g} ?= "
              "{ add = market_goods_production } } } }" for g in plan.reach_goods()]
    lines.append("}")
    return _block(lines)


HOLD_PREAMBLE = """\
# Hold by type, shared out (P1 of the 2026-12-03 play-test notes; te_pa_read_power, te_pa_core_effects.txt, calls the
# first at the turn, te_pa_quarter the next two, te_pa_clear_firm and the turn without a headquarters the take).
#   te_pa_gen_hold_read   company scope, the turn, scope:te_pa_hq its headquarters and scope:te_pa_home its country
#                         saved: for each of its type's building types, the levels its headquarters owns
#                         (num_building_assets_of_type, worldwide: te_pa_ho), the levels of the type in every country of
#                         its home market (te_pa_hm), and, where it owns any, the levels of the type its country's
#                         investors own at home (te_pa_hc), in the market (te_pa_hi: those and the market's other
#                         countries') and anywhere (te_pa_hw: "levels_owned_by_country" in each state's building of
#                         the type, b:<type>, each state read once; issue #2289's in-market and home counts); then
#                         te_pa_hold_type, which takes its count in the market as its own levels times the investors'
#                         share in the market, holds it to the market's levels, puts it in the country's sum
#                         (te_pa_hs_<t>) in place of its last reading (te_pa_hh_<t>), shares the market's levels out
#                         where the sum passes them, and keeps the investors' share at home (te_pa_hf_<t>) for its
#                         cartel's share and cut (te_pa_gen_held_levels, te_pa_gen_cut_add), and reads the type's Market
#                         Power, Hold times Reach on the good the type makes (te_pa_type_power: GOOD its number, 0 for
#                         the firm's main output; te_pa_hp_<t>, the owner, 2026-12-19). Leaves the sums of its
#                         owned, in-market, held and market levels and its country's investors' levels in
#                         te_pa_hr_own, _in, _held, _mkt and _inv for the caller (the
#                         turn keeps them, the seed drops them), and how many of its types were held to the market
#                         (te_pa_hold_capped) or shared out (te_pa_hold_shared). Also the country's first pulse with Hold
#                         by type (te_pa_hold_seed), with scope:te_pa_hq found the same way.
#   te_pa_gen_hold_clear  country scope, the quarter: every building type's sum dropped, before the firms add theirs,
#                         so a type whose last firm has gone keeps no sum
#   te_pa_gen_hold_add    company scope, the quarter: its last turn's counts added to its owner's sums (each started at
#                         0 where unset)
#   te_pa_gen_hold_take   company scope: its last counts taken out of its owner's sums (at least 0), as it is cleared
#                         or found with no headquarters
#   te_pa_gen_hold_drop   company scope, after the take: its last counts and shares at home dropped, so the next
#                         quarter's sums leave it out
"""


def render_hold_effects(plan: Plan) -> str:
    read = ["te_pa_gen_hold_read = {", "\tsave_scope_as = te_pa_hold_firm",
            *(f"\tset_variable = {{ name = {v} value = 0 }}" for v in (
                "te_pa_hr_own", "te_pa_hr_in", "te_pa_hr_held", "te_pa_hr_mkt", "te_pa_hr_inv", "te_pa_hold_capped",
                "te_pa_hold_shared", "te_pa_hold_sum_low", "te_pa_hold_inv_short", "te_pa_hold_share_flat")),
            "\tte_pa_type_power_start = yes",
            "\tif = {", "\t\tlimit = { exists = scope:te_pa_home scope:te_pa_home = { exists = market } }"]
    add = ["te_pa_gen_hold_add = {", "\tsave_scope_as = te_pa_hold_firm"]
    take = ["te_pa_gen_hold_take = {", "\tsave_scope_as = te_pa_hold_firm"]
    drop = ["te_pa_gen_hold_drop = {"]
    in_market = "exists = market market = scope:te_pa_home.market"
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        limit = f"\t{keyword} = {{\n\t\tlimit = {{ is_company_type = company_type:{s.company} }}"
        read.append("\t" + limit.replace("\n", "\n\t"))
        for b in s.buildings:
            owned_by_home = f"every_scope_state = {{ b:{b} ?= {{ add = \"levels_owned_by_country(scope:te_pa_home)\" }} }}"
            read += [
                f"\t\t\tset_variable = {{ name = te_pa_hm value = {{ value = 0 every_country = {{ limit = {{ {in_market} }}"
                f" add = \"country_has_building_type_levels(bt:{b})\" }} }} }}",
                f"\t\t\tset_variable = {{ name = te_pa_ho value = {{ value = 0 scope:te_pa_hq = {{ add ="
                f" \"num_building_assets_of_type({b})\" }} }} }}",
                "\t\t\tset_variable = { name = te_pa_hc value = 0 }",
                "\t\t\tset_variable = { name = te_pa_hi value = 0 }",
                "\t\t\tset_variable = { name = te_pa_hw value = 0 }",
                "\t\t\tif = {",
                "\t\t\t\tlimit = { var:te_pa_ho > 0 }",
                f"\t\t\t\tset_variable = {{ name = te_pa_hc value = {{ value = 0 scope:te_pa_home = {{ {owned_by_home} }} }} }}",
                f"\t\t\t\tset_variable = {{ name = te_pa_hi value = {{ value = var:te_pa_hc every_country = {{ limit = {{"
                f" {in_market} NOT = {{ this = scope:te_pa_home }} }} {owned_by_home} }} }} }}",
                f"\t\t\t\tset_variable = {{ name = te_pa_hw value = {{ value = var:te_pa_hi every_country = {{ limit = {{"
                f" NOT = {{ AND = {{ {in_market} }} }} }} {owned_by_home} }} }} }}",
                "\t\t\t}",
                f"\t\t\tte_pa_hold_type = {{ HELD = {HOLD_HELD_PREFIX}{b} SUM = {HOLD_SUM_PREFIX}{b} HOME = {HOLD_HOME_PREFIX}{b}"
                f" GOOD = {plan.type_good_index(b)} POW = {HOLD_POWER_PREFIX}{b} }}",
            ]
        read.append("\t\t}")
        add.append(limit)
        take.append(limit)
        for b in s.buildings:
            held, total = f"{HOLD_HELD_PREFIX}{b}", f"{HOLD_SUM_PREFIX}{b}"
            add.append(f"\t\tif = {{ limit = {{ has_variable = {held} }} owner = {{ if = {{ limit = {{ NOT = {{ has_variable"
                       f" = {total} }} }} set_variable = {{ name = {total} value = 0 }} }} change_variable = {{ name = {total}"
                       f" add = scope:te_pa_hold_firm.var:{held} }} }} }}")
            take.append(f"\t\tif = {{ limit = {{ has_variable = {held} }} owner ?= {{ if = {{ limit = {{ has_variable = {total} }}"
                        f" change_variable = {{ name = {total} subtract = scope:te_pa_hold_firm.var:{held} }} if = {{ limit = {{"
                        f" var:{total} < 0 }} set_variable = {{ name = {total} value = 0 }} }} }} }} }}")
        add.append("\t}")
        take.append("\t}")
        drop += [limit, *(f"\t\tte_pa_drop = {{ VAR = {prefix}{b} }}" for b in s.buildings
                          for prefix in (HOLD_HELD_PREFIX, HOLD_HOME_PREFIX, HOLD_POWER_PREFIX)), "\t}"]
    read += ["\t}", "\tte_pa_type_power_end = yes", *(f"\tte_pa_drop = {{ VAR = {v} }}" for v in (
        "te_pa_ho", "te_pa_hm", "te_pa_hc", "te_pa_hi", "te_pa_hw", "te_pa_hh", "te_pa_hin", "te_pa_hsum")), "}"]
    types = sorted({b for s in plan.sectors for b in s.buildings})
    clear = ["te_pa_gen_hold_clear = {", *(f"\tte_pa_drop = {{ VAR = {HOLD_SUM_PREFIX}{b} }}" for b in types), "}"]
    return HOLD_PREAMBLE + "\n".join(_block(part) for part in (read, clear, add + ["}"], take + ["}"], drop + ["}"]))


POWER_VALUES_PREAMBLE = """\
# Market Power's readings (second pass §§ 6.2, 6.4; the hand-written te_pa_read_power, te_pa_core_effects.txt, writes
# them at the turn and te_pa_core_values.txt makes Hold and Reach of them). Company scope, at the turn: scope:te_pa_hq
# (te_pa_gen_hq_find) and scope:te_pa_home (its country) saved, te_pa_g_main_good (te_pa_gen_assess) current. The
# levels its headquarters owns are read a building type at a time, held to the market's and shared out among the
# country's firms (te_pa_gen_hold_read, an effect: P1 of the 2026-12-03 play-test notes).
#   te_pa_gen_mkt_levels   its type's building types' levels in every country of its home market (a customs union's
#                          members too): the turn's reading where no headquarters is found
#   te_pa_gen_home_levels  those types' levels in its home country alone (any scope:te_pa_hq; the pa7 follow-up: its
#                          cartel's share of the sector, read at the cartel's quarter, te_pa_cartel_quarter)
#   te_pa_gen_world_share  its market's production of its main output (te_pa_g_main_good: what its main type in force
#                          makes, issue #2490) over the world's (te_pa_wp_<good>), 0 to 1
#   te_pa_gen_export_adv   its main output's relative export advantage at its home country's capital, -1 with none
#   te_pa_gen_imp_share    its market's net imports of its main output (imports less exports, at least 0) over its
#                          consumption, 0 to 1: gross imports read 1 for a market that makes most of the good
#                          and also trades it both ways (issue #2740)
#   te_pa_gen_reach_local  1 when its main output cannot be traded (local or untradeable), else 0
# A main output that is local (no world market) or untradeable (gold) has no branch in the three before the last:
# 0, -1, 0; it has one in the last, and the turn gives its maker a Reach of 1 (te_pa_reach_value).
# A country that has lost every state while a war it is in runs on stays in the game with no market and no capital
# (docs/vanilla/vanilla_known_bugs.md): te_pa_gen_mkt_levels walks every country, so it asks each for a market
# before comparing it (the 2026-11-29 run: 190 error lines from 36 sectors' branches, every firm's turn while one
# such country was in the game), and every other read here is null-safe (?=). test_gen_private_actors.py's
# MarketGuardTest holds every generated read of a market or a capital to one of the two.
"""


def render_power_values(plan: Plan) -> str:
    mkt = ["te_pa_gen_mkt_levels = {", "\tvalue = 0", "\tif = {",
           "\t\tlimit = { exists = scope:te_pa_home scope:te_pa_home = { exists = market } }"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        limit = f"\t\t{keyword} = {{\n\t\t\tlimit = {{ is_company_type = company_type:{s.company} }}"
        mkt += [limit, "\t\t\tevery_country = {", "\t\t\t\tlimit = { exists = market market = scope:te_pa_home.market }",
                *(f"\t\t\t\tadd = \"country_has_building_type_levels(bt:{b})\"" for b in s.buildings),
                "\t\t\t}", "\t\t}"]
    mkt += ["\t}", "}"]
    # pa7 follow-up: the same types' levels in its home country alone, for its cartel's share of the sector
    home = ["te_pa_gen_home_levels = {", "\tvalue = 0"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        home += [f"\t{keyword} = {{", f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}", "\t\towner = {",
                 *(f"\t\t\tadd = \"country_has_building_type_levels(bt:{b})\"" for b in s.buildings), "\t\t}", "\t}"]
    home.append("}")

    world = ["te_pa_gen_world_share = {", "\tvalue = 0"]
    adv = ["te_pa_gen_export_adv = {", "\tvalue = -1"]
    imports = ["te_pa_gen_imp_share = {", "\tvalue = 0"]
    for position, g in enumerate(plan.reach_goods()):
        keyword = "if" if position == 0 else "else_if"
        n = plan.good_index(g)
        world += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ var:te_pa_g_main_good ?= {n} has_global_variable = te_pa_wp_{g} global_var:te_pa_wp_{g} > 0 }}",
            f"\t\towner = {{ market ?= {{ mg:{g} ?= {{ add = market_goods_production }} }} }}",
            f"\t\tdivide = {{ value = global_var:te_pa_wp_{g} min = 1 }}",
            "\t}",
        ]
        adv += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ var:te_pa_g_main_good ?= {n} }}",
            f"\t\towner = {{ capital ?= {{ sg:{g} ?= {{ value = relative_export_advantage }} }} }}",
            "\t}",
        ]
        imports += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ var:te_pa_g_main_good ?= {n} }}",
            "\t\towner = {",
            "\t\t\tmarket ?= {",
            f"\t\t\t\tmg:{g} ?= {{",
            "\t\t\t\t\tif = {",
            "\t\t\t\t\t\tlimit = { market_goods_consumption > 0 }",
            ("\t\t\t\t\t\tadd = { value = market_goods_imports subtract = market_goods_exports min = 0"
             " divide = { value = market_goods_consumption min = 1 } }"),
            "\t\t\t\t\t}",
            "\t\t\t\t}",
            "\t\t\t}",
            "\t\t}",
            "\t}",
        ]
    world += ["\tmin = 0", "\tmax = 1", "}"]
    adv += ["\tmin = -1", "\tmax = 1", "}"]
    imports += ["\tmin = 0", "\tmax = 1", "}"]
    local = ["te_pa_gen_reach_local = {", "\tvalue = 0"]
    for position, g in enumerate(plan.local_outputs()):
        keyword = "if" if position == 0 else "else_if"
        local.append(f"\t{keyword} = {{ limit = {{ var:te_pa_g_main_good ?= {plan.good_index(g)} }} value = 1 }}  # {g}")
    local.append("}")
    return POWER_VALUES_PREAMBLE + "\n".join(_block(part) for part in (mkt, home, world, adv, imports, local))


CONCESSION_VALUES_PREAMBLE = """\
# Concessions abroad (second pass § 6.5; the Concessions track's C2). State scope, scope:te_pa_cn_firm the firm and
# scope:te_pa_home its home saved: the search's candidate, or the concession's quarter with its slot loaded.
#   te_pa_gen_cn_owned_levels  the levels the home country's investors own of the firm type's building types that are
#                              not a flagship (Sector.plain) in the state ("levels_owned_by_country", in each
#                              building): te_pa_cn_site_tier's second tier, and privilege's multiple where a basis
#                              licenses real investment (te_pa_cn_priv_mult_value, the Concessions track's C3)
# 0 for a firm of a type with no sector.
"""


def render_concession_values(plan: Plan) -> str:
    owned = ["te_pa_gen_cn_owned_levels = {", "\tvalue = 0"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        if len(s.plain) == 1:
            which = [f"\t\t\tlimit = {{ is_building_type = {s.plain[0]} }}"]
        else:
            which = ["\t\t\tlimit = {", "\t\t\t\tOR = {", *(f"\t\t\t\t\tis_building_type = {b}" for b in s.plain),
                     "\t\t\t\t}", "\t\t\t}"]
        owned += [f"\t{keyword} = {{",
                  f"\t\tlimit = {{ scope:te_pa_cn_firm = {{ is_company_type = company_type:{s.company} }} }}",
                  "\t\tevery_scope_building = {", *which,
                  "\t\t\tadd = \"levels_owned_by_country(scope:te_pa_home)\"", "\t\t}", "\t}"]
    return CONCESSION_VALUES_PREAMBLE + _block(owned + ["}"]) + "\n" + render_draw_reads(plan)


DRAW_VALUES_PREAMBLE = """\
# The draw of investment (second pass § 6.5, "What the host gets"; the Concessions track's C4), for the concession_draw
# self-check (te_pa_cn_draw_debug_arm and _read, te_pa_abroad_effects.txt). State scope, the firm type numbered by the
# global te_pa_sc_cnd_type; 0 for a type with no draw group (Plan.drawless_types, te_pa_gen_cn_drawless):
#   te_pa_gen_cn_draw_read    the state's construction efficiency of the type's first draw group (Plan.draw_groups):
#                             modifier:building_group_<group>_construction_efficiency_add, every source's sum
#   te_pa_gen_cn_draw_levels  the state's levels of buildings in that group, whoever owns them
"""


def render_draw_reads(plan: Plan) -> str:
    read = ["te_pa_gen_cn_draw_read = {", "\tvalue = 0"]
    levels = ["te_pa_gen_cn_draw_levels = {", "\tvalue = 0"]
    first = True
    for position, s in enumerate(plan.sectors, 1):
        groups = plan.draw_groups(s)
        if not groups:
            continue
        keyword = "if" if first else "else_if"
        first = False
        limit = f"limit = {{ global_var:te_pa_sc_cnd_type ?= {position} }}"
        read.append(f"\t{keyword} = {{ {limit} value = modifier:{DRAW_TYPE.format(groups[0])} }}  # {s.company}")
        levels.append(f"\t{keyword} = {{ {limit} every_scope_building = {{ limit = {{ is_building_group = {groups[0]} }}"
                      f" add = level }} }}  # {s.company}")
    return DRAW_VALUES_PREAMBLE + _block(read + ["}"]) + "\n" + _block(levels + ["}"])


def render_drawless_trigger(plan: Plan) -> str:
    drawless = set(plan.drawless_types())
    numbers = [f"\t\tglobal_var:te_pa_sc_cnd_type ?= {n}  # {s.company}"
               for n, s in enumerate(plan.sectors, 1) if s.company in drawless]
    lines = ["# Any scope. The firm type numbered by the global te_pa_sc_cnd_type draws nothing (Plan.drawless_types: its",
             "# concession's modifier carries no construction efficiency line), so the concession_draw self-check passes it",
             "# by (the Concessions track's C4).",
             "te_pa_gen_cn_drawless = {"]
    lines += ["\tOR = {", *numbers, "\t}"] if numbers else ["\talways = no"]
    on_var = [f"\t\tvar:$VAR$ ?= {n}  # {s.company}" for n, s in enumerate(plan.sectors, 1) if s.company in drawless]
    lines += ["}", "",
              "# Any scope holding a firm type's number in the variable VAR (a slot's te_pa_c<N>_type, an Abroad row's",
              "# te_pa_ab_type): that type draws nothing, so the surfaces show no draw for it (the Concessions track's C7).",
              "te_pa_gen_cn_type_drawless = {"]
    lines += ["\tOR = {", *on_var, "\t}"] if on_var else ["\talways = no"]
    return _block(lines + ["}"])


def _cn_pick(plan: Plan, sector, b: str) -> str:
    """The firm (scope:te_pa_cn_firm's own scope) searches with building B as its main type (issue #2490): under
    Cheaper Inputs the main type its inputs are read from (te_pa_g_in_main), under any other goal its main type in
    force (te_pa_g_main), as te_pa_gen_cn_search picks; the static one (Plan.ladder's first) where neither names
    another of the type's."""
    order = plan.ladder(sector)
    if b != order[0]:
        i = plan.building_index(b)
        return (f"OR = {{ AND = {{ var:te_pa_goal ?= 1 var:te_pa_g_in_main ?= {i} }}"
                f" AND = {{ NOT = {{ var:te_pa_goal ?= 1 }} var:te_pa_g_main ?= {i} }} }}")
    others = [plan.building_index(o) for o in order[1:]]
    in_none = " ".join(f"NOT = {{ var:te_pa_g_in_main ?= {i} }}" for i in others)
    main_none = " ".join(f"NOT = {{ var:te_pa_g_main ?= {i} }}" for i in others)
    return (f"OR = {{ AND = {{ var:te_pa_goal ?= 1 {in_none} }}"
            f" AND = {{ NOT = {{ var:te_pa_goal ?= 1 }} {main_none} }} }}")


def render_site_has_trigger(plan: Plan) -> str:
    """te_pa_gen_cn_site_has: the search's te_pa_cn_site_has for the firm's own type, its MAIN and IN as
    te_pa_gen_cn_search passes them, so an opening outside the search (a kept pledge's, te_pa_rights_open) reads the
    site again with the firm's type's buildings: those of its main type (issue #2490)."""
    cases = []
    for n, s in enumerate(plan.sectors, 1):
        order = plan.ladder(s)
        for b in order:
            pick = f" {_cn_pick(plan, s, b)}" if len(order) > 1 else ""
            cases.append(f"\t\tAND = {{ scope:te_pa_cn_firm = {{ var:te_pa_g_type ?= {n}{pick} }} "
                         f"te_pa_cn_site_has = {{ MAIN = {b} IN = {plan.input_maker(b)} }} }}")
    lines = ["# State scope (scope:te_pa_cn_firm the firm, its type numbered te_pa_g_type, scope:te_pa_home its country). The",
             "# state still answers the firm's goal with its type's buildings, as the search reads it (te_pa_cn_site_has with",
             "# te_pa_gen_cn_search's MAIN and IN, by its main type: issue #2490): a kept pledge's opening reads it again",
             "# (te_pa_rights_open), since the ask it was given about may be years old. A frontier state passes whatever the",
             "# type, as in the search.",
             "te_pa_gen_cn_site_has = {"]
    lines += ["\tOR = {", *cases, "\t}"] if cases else ["\talways = no"]
    return _block(lines + ["}"])


STANDING_PREAMBLE = """\
# Standing's resting level (second pass § 6.7; the owner's four sources, 2026-11-29). The terms are hand-written
# (te_pa_sn_<term>_value, te_pa_core_values.txt); these are the readings only the data can write.
#   te_pa_gen_seat_own_levels  company scope: its seat's levels of its type's building types
#                              (te_pa_gen_seat_levels_<type>), the employment term's share over the seat's levels
#   te_pa_gen_town_own_levels  company scope: the same in the state of its company town (te_pa_town_state), the
#                              town's own employment term (te_pa_town_employ_value)
#   te_pa_gen_out_price_now    company scope: its main output's price over base, less 1, signed (0.4 = 40% above):
#                              the home market's (te_pa_gen_firm_price_<good>) for a good with a market price, the
#                              seat's own price (state goods, as the power grid reads Electricity) for a local one;
#                              0 with no output read (te_pa_g_main_good, the turn's te_pa_gen_assess: what its main
#                              type in force makes, issue #2490)
#   te_pa_gen_wage_walk        an effect, company scope (scope:te_pa_wg_firm saved, the turn): each building at its
#                              seat of its type's building types that employ anyone, with the type's jobs a level (the
#                              base methods' level_scaled employment, Plan.jobs) passed as JOBS to the hand-written
#                              te_pa_wage_building (building scope)
#   te_pa_gen_ig_business_friendly, _hostile  interest group scope (te_pa_gen_triggers.txt): the political climate's
#                              two sides, by type (private_actors_config.IG_BUSINESS) and else by the leader's
#                              ideology (IDEOLOGY_BUSINESS)
"""


def render_standing_values(plan: Plan) -> str:
    own = ["te_pa_gen_seat_own_levels = {", "\tvalue = 0"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        own.append(f"\t{keyword} = {{ limit = {{ is_company_type = company_type:{s.company} }}"
                   f" var:te_pa_seat ?= {{ add = te_pa_gen_seat_levels_{s.company} }} }}")
    own.append("}")
    # The holding requests (docs/superpowers/specs/2026-12-04-pa-holding-requests-design.md § 3.3): the same per-type
    # sums, read in the state a request names (scope:te_pa_fv_inv_st) in place of the seat.
    here = ["# Scope: a company, scope:te_pa_fv_inv_st the state a holding request names. Its levels of its type's",
            "# building types there (te_pa_gen_seat_levels_<type>), for the request's site term (te_pa_hreq_values.txt).",
            "te_pa_gen_hr_levels_here = {", "\tvalue = 0"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        here.append(f"\t{keyword} = {{ limit = {{ is_company_type = company_type:{s.company} }}"
                    f" scope:te_pa_fv_inv_st ?= {{ add = te_pa_gen_seat_levels_{s.company} }} }}")
    here.append("}")
    # The company town's employment term (te_pa_town_employ_value, te_pa_workforce_values.txt): the same per-type sums,
    # read in the state its town stands in (the seat's state for a town at its seat, so that town's term is the seat's).
    town = ["# Scope: a company. Its levels of its type's building types in the state of its company town",
            "# (te_pa_gen_seat_levels_<type>), for the town's employment term (te_pa_town_employ_value).",
            "te_pa_gen_town_own_levels = {", "\tvalue = 0"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        town.append(f"\t{keyword} = {{ limit = {{ is_company_type = company_type:{s.company} }}"
                    f" var:te_pa_town_state ?= {{ add = te_pa_gen_seat_levels_{s.company} }} }}")
    town.append("}")
    local = {m.good: m.local for m in (plan.mains or {}).values() if m.good}
    price = ["te_pa_gen_out_price_now = {", "\tvalue = 0"]
    for position, good in enumerate(sorted(local)):
        keyword = "if" if position == 0 else "else_if"
        n = plan.good_index(good)
        if local[good]:
            price += [
                f"\t{keyword} = {{",
                f"\t\tlimit = {{ var:te_pa_g_main_good ?= {n} }}",
                "\t\tvar:te_pa_seat ?= {",
                f"\t\t\tsg:{good} ?= {{",
                "\t\t\t\tadd = { value = state_goods_pricier min = 0 }",
                "\t\t\t\tsubtract = { value = state_goods_cheaper min = 0 }",
                "\t\t\t}",
                "\t\t}",
                "\t}",
            ]
        else:
            price.append(f"\t{keyword} = {{ limit = {{ var:te_pa_g_main_good ?= {n} }} add = te_pa_gen_firm_price_{good} }}")
    price.append("}")
    return STANDING_PREAMBLE + "\n".join(_block(part) for part in (own, here, town, price))


def render_wage_walk(plan: Plan) -> str:
    lines = ["# Scope: a company (scope:te_pa_wg_firm, the turn's te_pa_wage_read). Standing's wage term: see the values'",
             "# preamble (te_pa_gen_values.txt, Standing's resting level).",
             "te_pa_gen_wage_walk = {"]
    position = 0
    for s in plan.sectors:
        staffed = [b for b in s.buildings if (plan.jobs or {}).get(b, 0) > 0]
        if not staffed:
            continue
        keyword = "if" if position == 0 else "else_if"
        position += 1
        lines += [f"\t{keyword} = {{", f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
                  "\t\tvar:te_pa_seat ?= {"]
        lines += [f"\t\t\tif = {{ limit = {{ has_building = {b} }} b:{b} = {{ te_pa_wage_building = {{ JOBS = "
                  f"{plan.jobs[b]} }} }} }}" for b in staffed]
        lines += ["\t\t}", "\t}"]
    lines.append("}")
    return _block(lines)


def render_business_triggers(plan: Plan) -> str:
    def side(sign: int) -> list[str]:
        named = [ig for ig, (s, _why) in sorted(cfg.IG_BUSINESS.items()) if s == sign]
        others = [ig for ig, (s, _why) in sorted(cfg.IG_BUSINESS.items()) if s != sign]
        ideologies = [i for i in plan.ideologies if cfg.IDEOLOGY_BUSINESS.get(i, (0, ""))[0] == sign]
        name = "friendly" if sign > 0 else "hostile"
        lines = [f"te_pa_gen_ig_business_{name} = {{", "\tOR = {"]
        lines += [f"\t\tis_interest_group_type = {ig}" for ig in named]
        if ideologies:
            lines += ["\t\tAND = {"]
            lines += [f"\t\t\tNOT = {{ is_interest_group_type = {ig} }}" for ig in others]
            lines += ["\t\t\tleader ?= {", "\t\t\t\tOR = {"]
            lines += [f"\t\t\t\t\thas_ideology = ideology:{i}" for i in ideologies]
            lines += ["\t\t\t\t}", "\t\t\t}", "\t\t}"]
        lines += ["\t}", "}"]
        return lines

    head = _comment(
        "Scope: an interest group. Friendly to business, or hostile to it, for Standing's political climate (second "
        "pass § 6.7, the owner's, 2026-11-29; te_pa_sn_climate_value): a group private_actors_config.IG_BUSINESS "
        "names counts by its type whoever leads it; any other counts by its leader's ideology (IDEOLOGY_BUSINESS: "
        "+1 market-liberal, -1 socialist). The two never both hold. The caller leaves out a marginalized group.")
    return _block(head + side(1) + [""] + side(-1))


def render_seat_pick(plan: Plan, name: str = "te_pa_gen_seat_pick", save_as: str = "te_pa_seat_pick",
                     extra: tuple = ()) -> str:
    lines = [f"{name} = {{"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        lines += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
            "\t\towner = {",
            "\t\t\tordered_scope_state = {",
            "\t\t\t\tlimit = {",
            "\t\t\t\t\tis_incorporated = yes",
            *(f"\t\t\t\t\t{line}" for line in extra),
            "\t\t\t\t\tOR = {",
            *(f"\t\t\t\t\t\thas_building = {b}" for b in s.buildings),
            "\t\t\t\t\t}",
            "\t\t\t\t}",
            f"\t\t\t\torder_by = te_pa_gen_seat_levels_{s.company}",
            "\t\t\t\tposition = 0",
            "\t\t\t\tcheck_range_bounds = no",
            f"\t\t\t\tsave_scope_as = {save_as}",
            "\t\t\t}",
            "\t\t}",
            "\t}",
        ]
    lines.append("}")
    return _block(lines)


def render_seat_values(plan: Plan) -> str:
    parts = ["# Scope: a state. Its levels of a company type's building types: the order te_pa_gen_seat_pick picks "
             "a seat by.\n"]
    for s in plan.sectors:
        lines = [f"te_pa_gen_seat_levels_{s.company} = {{", "\tvalue = 0"]
        lines += [f"\tif = {{ limit = {{ has_building = {b} }} add = b:{b}.level }}" for b in s.buildings]
        lines.append("}")
        parts.append(_block(lines))
    return "\n".join(parts)


def temperament_weights(plan: Plan) -> dict[str, list[tuple[str, str, float]]]:
    """Each axis's (kind, key, weight) lines, for the traits and ideologies that exist, in key order."""
    out: dict[str, list[tuple[str, str, float]]] = {axis: [] for axis in cfg.TEMPERAMENT_AXES}
    for trait in plan.traits:
        for axis, weight in sorted(cfg.TRAIT_TEMPERAMENT.get(trait, {}).items()):
            out[axis].append(("trait", trait, weight))
    for ideology in plan.ideologies:
        for axis, weight in sorted(cfg.IDEOLOGY_TEMPERAMENT.get(ideology, {}).items()):
            out[axis].append(("ideology", ideology, weight))
    return out


def _temper_test(kind: str, key: str) -> str:
    return f"has_trait = {key}" if kind == "trait" else f"has_ideology = ideology:{key}"


def render_temperament(plan: Plan) -> str:
    parts = [
        "# Scope: a company. Its executive's temperament on each axis (§ 5.3; private_actors_config.TRAIT_TEMPERAMENT\n"
        "# and IDEOLOGY_TEMPERAMENT): the weights of the personality traits and the ideology it holds, summed and\n"
        "# clamped to -1..1; 0 with no executive (§ 16, probe 7's fallback).\n"
    ]
    for axis, lines_of in temperament_weights(plan).items():
        lines = _comment(f"{axis}: {cfg.TEMPERAMENT_AXES[axis]}")
        lines += [f"te_pa_gen_temper_{axis} = {{", "\tvalue = 0", "\texecutive ?= {"]
        lines += [f"\t\tif = {{ limit = {{ {_temper_test(kind, key)} }} add = {_fmt(weight)} }}"
                  for kind, key, weight in lines_of]
        lines += ["\t}", "\tmin = -1", "\tmax = 1", "}"]
        parts.append(_block(lines))
    parts.append(_block([
        "# Scope: a company. How many personality traits, and how many character ideologies, its executive holds,",
        "# for the firm_executive self-check (probe 7: are an executive's traits and ideology readable from the",
        "# company?). 0 with no executive.",
        "te_pa_gen_exec_traits_held = {",
        "\tvalue = 0",
        "\texecutive ?= {",
        *(f"\t\tif = {{ limit = {{ has_trait = {t} }} add = 1 }}" for t in plan.traits),
        "\t}",
        "}",
        "",
        "te_pa_gen_exec_ideologies_held = {",
        "\tvalue = 0",
        "\texecutive ?= {",
        *(f"\t\tif = {{ limit = {{ has_ideology = ideology:{i} }} add = 1 }}" for i in plan.ideologies),
        "\t}",
        "}",
    ]))
    return "\n".join(parts)


def render_enacting_groups(plan: Plan) -> str:
    parts = ["# Scope: a country. It is enacting a law of a covered group (any of the group's laws in the law table).\n"]
    for group in COVERED_GROUPS:
        members = [law for law in plan.laws if law.group == group]
        if not members:
            continue
        lines = [f"te_pa_gen_enacting_{group} = {{", "\tOR = {"]
        lines += [f"\t\tis_enacting_law = law_type:{law.key}" for law in members]
        lines += ["\t}", "}"]
        parts.append(_block(lines))
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# The trust and the foundation (plan Task 4; te_pa_trust_effects.txt is their caller)
# ---------------------------------------------------------------------------

TRUST_PREAMBLE = """\
# The trust and the foundation (spec §§ 5.5, 6.1; te_pa_trust_effects.txt calls these). A firm type's modifiers
# (te_pa_gen_modifiers.txt): te_pa_cartel_rents_<type>, its cartel's rents' Wealth Concentration ("<company> Cartel
# Rents": a cartel is always known, only the proof against it may be missing, so it always names its firm);
# te_pa_found_<type> is its foundation's, on a state. The cut is a building type's, not a firm's (#2288):
# te_pa_cut_<building type>, below.
#
# Scope: a company holding a cartel, from the quarter, with its owner as ROOT (an add_modifier's multiplier
# resolves against ROOT). Replaces the firm's rents modifier at te_pa_cartel_mult (strength over 100 times the
# cartel's ratio, pa7: the rents follow the cut), in a country variable a type holds (te_pa_cm_<type>), since a
# multiplier is read again after it is applied and two firms' cartels can't share one.
"""


def render_cartel_effects(plan: Plan) -> str:
    apply = ["te_pa_gen_cartel_apply = {", "\tsave_scope_as = te_pa_gen_cartel_firm"]
    remove = [
        "# Scope: a company. Takes its cartel's rents modifier off its owner (the cartel has ended, or the firm is",
        "# cleared). Its part of the cut goes at the country's next refresh (te_pa_cut_refresh, which the end marks).",
        "te_pa_gen_cartel_remove = {",
    ]
    remove_all = [
        "# Scope: a country. Takes every firm's cartel rents modifier off it: the teardown (the rule switched off), which",
        "# also reaches a modifier whose firm has gone. The cut's are te_pa_gen_cut_clear's.",
        "te_pa_gen_cartel_remove_all = {",
    ]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        rents, rents_var = f"{CARTEL_RENTS_PREFIX}{s.company}", f"{CARTEL_MULT_PREFIX}{s.company}"
        apply += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
            "\t\towner = {",
            f"\t\t\tremove_modifier = {rents}",
            f"\t\t\tset_variable = {{ name = {rents_var} value = scope:te_pa_gen_cartel_firm.var:te_pa_cartel_mult }}",
            f"\t\t\tadd_modifier = {{ name = {rents} multiplier = var:{rents_var} }}",
            "\t\t}",
            "\t}",
        ]
        remove += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
            f"\t\towner = {{ remove_modifier = {rents} }}",
            "\t}",
        ]
        remove_all.append(f"\tremove_modifier = {rents}")
    return "\n".join(_block(part + ["}"]) for part in (apply, remove, remove_all))


CUT_PREAMBLE = """\
# The cartels' cut, a building type (#2288; te_pa_trust_effects.txt's te_pa_cut_refresh calls these, its one refresh
# site, from the country's monthly pulse at the quarter and in a month a cartel ended, so ROOT is the country). For a
# building type t a firm type lists, the country's cut on t is
#   bonus x min(sum over its cartel firms of strength / 100 x min(the levels of t it owns at home, the
#   country's levels of t), the country's levels of t) / the country's levels of t
# (te_pa_trust_values.txt § The cut): never more than the bonus, and never more on t than one firm owning all those
# levels would cut at the highest of the strengths. The asset count is worldwide (#2289), so a firm's levels of t at
# home are its headquarters' count times the part of its country's investors' levels of t that is at home, as its last
# turn read it (te_pa_hf_<t>, te_pa_hold_type; the worldwide count until that turn), held to the country's levels of t.
#   te_pa_gen_cut_add    company scope, a cartel firm, scope:te_pa_hq its headquarters and scope:te_pa_cut_s its
#                        strength over 100 (0 while eased): adds its part to te_pa_cs_<t> on its owner for each of
#                        its types (the variable started at 0 where unset: change_variable makes none)
#                        and marks the buckets of its types (te_pa_cb_<n>) and te_pa_cut_sums
#   te_pa_gen_cut_apply  country scope: in each marked bucket (the mark taken off), each type with a sum or a cut:
#                        the old modifier off, the cut in points (te_pa_cc_<t>) written and the modifier added where it
#                        is above 0 (the bucket marked again, te_pa_cut_on set; the sum kept as te_pa_cl_<t> for the QA
#                        read), else both dropped; the sum dropped. One remove and one add a type a refresh, so no copy stacks
#   te_pa_gen_cut_clear  country scope: every type's modifier and variables off (the teardown)
"""


def render_cut_effects(plan: Plan) -> str:
    types = plan.cut_types()
    bucket = {b: (i // CUT_BUCKET) + 1 for i, b in enumerate(types)}
    add = ["te_pa_gen_cut_add = {", "\tsave_scope_as = te_pa_cut_firm"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        add += [f"\t{keyword} = {{", f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}", "\t\towner = {"]
        for b in s.buildings:
            var, home = f"{CUT_SUM_PREFIX}{b}", f"{HOLD_HOME_PREFIX}{b}"
            add += [
                f"\t\t\tif = {{ limit = {{ NOT = {{ has_variable = {var} }} }} set_variable = {{ name = {var} value = 0 }} }}",
                f"\t\t\tchange_variable = {{ name = {var} add = {{ value = 0 add = \"country_has_building_type_levels(bt:{b})\""
                f" max = {{ value = 0 scope:te_pa_hq = {{ add = \"num_building_assets_of_type({b})\" }}"
                f" if = {{ limit = {{ scope:te_pa_cut_firm = {{ has_variable = {home} }} }}"
                f" multiply = scope:te_pa_cut_firm.var:{home} }} }}"
                " multiply = scope:te_pa_cut_s } }",
            ]
        for k in sorted({bucket[b] for b in s.buildings}):
            add.append(f"\t\t\tset_variable = {{ name = {CUT_BUCKET_PREFIX}{k} value = 1 }}")
        add += ["\t\t\tset_variable = { name = te_pa_cut_sums value = 1 }", "\t\t}", "\t}"]
    add.append("}")
    apply = ["te_pa_gen_cut_apply = {"]
    clear = ["te_pa_gen_cut_clear = {"]
    for k in sorted(set(bucket.values())):
        flag = f"{CUT_BUCKET_PREFIX}{k}"
        apply += ["\tif = {", f"\t\tlimit = {{ has_variable = {flag} }}", f"\t\tremove_variable = {flag}"]
        for index, b in enumerate(types, start=1):
            if bucket[b] != k:
                continue
            mod, total, pts = f"{CUT_PREFIX}{b}", f"{CUT_SUM_PREFIX}{b}", f"{CUT_PTS_PREFIX}{b}"
            last = f"{CUT_LAST_PREFIX}{b}"
            apply += [
                "\t\tif = {",
                f"\t\t\tlimit = {{ OR = {{ has_variable = {total} has_variable = {pts} }} }}",
                f"\t\t\tremove_modifier = {mod}",
                f"\t\t\tset_variable = {{ name = te_pa_cut_lv value = {{ value = 0 add = \"country_has_building_type_levels(bt:{b})\" }} }}",
                "\t\t\tset_variable = { name = te_pa_cut_now value = 0 }",
                "\t\t\tif = {",
                f"\t\t\t\tlimit = {{ has_variable = {total} var:te_pa_cut_lv > 0 }}",
                f"\t\t\t\tset_variable = {{ name = te_pa_cut_now value = {{ value = var:{total} max = var:te_pa_cut_lv"
                " divide = var:te_pa_cut_lv multiply = scope:te_pa_cut_bonus divide = te_pa_gen_cartel_cut_unit } }",
                "\t\t\t}",
                "\t\t\tif = {",
                "\t\t\t\tlimit = { var:te_pa_cut_now > 0 }",
                f"\t\t\t\tif = {{ limit = {{ NOT = {{ has_variable = {pts} }} }} te_pa_debug_cut_arm = {{ T = {index} }} }}",
                f"\t\t\t\tset_variable = {{ name = {pts} value = var:te_pa_cut_now }}",
                f"\t\t\t\tset_variable = {{ name = {last} value = var:{total} }}",
                f"\t\t\t\tadd_modifier = {{ name = {mod} multiplier = var:{pts} }}",
                f"\t\t\t\tset_variable = {{ name = {flag} value = 1 }}",
                "\t\t\t\tset_variable = { name = te_pa_cut_on value = 1 }",
                "\t\t\t}",
                "\t\t\telse = {",
                f"\t\t\t\tte_pa_drop = {{ VAR = {pts} }}",
                f"\t\t\t\tte_pa_drop = {{ VAR = {last} }}",
                "\t\t\t}",
                f"\t\t\tte_pa_drop = {{ VAR = {total} }}",
                "\t\t}",
            ]
            clear += [f"\tremove_modifier = {mod}", f"\tte_pa_drop = {{ VAR = {pts} }}", f"\tte_pa_drop = {{ VAR = {last} }}",
                      f"\tte_pa_drop = {{ VAR = {total} }}"]
        apply.append("\t}")
        clear.append(f"\tte_pa_drop = {{ VAR = {flag} }}")
    apply += ["\tte_pa_drop = { VAR = te_pa_cut_now }", "\tte_pa_drop = { VAR = te_pa_cut_lv }", "}"]
    clear += ["\tte_pa_drop = { VAR = te_pa_cut_on }", "\tte_pa_drop = { VAR = te_pa_cut_sums }",
              "\tte_pa_drop = { VAR = te_pa_cut_dirty }", "}"]
    pick = ["# Country scope. The cartel_rents self-check: a state of the country holding a building of the type numbered",
            "# global_var:te_pa_sc_rents_t, kept in global_var:te_pa_sc_rents_seat (none where no state has one).",
            "te_pa_gen_cut_seat_pick = {"]
    for index, b in enumerate(types, start=1):
        keyword = "if" if index == 1 else "else_if"
        pick.append(f"\t{keyword} = {{ limit = {{ global_var:te_pa_sc_rents_t ?= {index} }} random_scope_state = {{"
                    f" limit = {{ has_building = {b} }} set_global_variable = {{ name = te_pa_sc_rents_seat value = this }} }} }}")
    pick.append("}")
    return "\n".join(_block(part) for part in (add, apply, clear, pick))


FOUND_PREAMBLE = """\
# Scope: a state, from the state pulse (te_pa_state_monthly: ROOT is the state, which an add_modifier's
# multiplier resolves against). Replaces the state's foundation modifier, the one of the type numbered
# te_pa_st_found_type (te_pa_g_type), at te_pa_st_found_mult, while te_pa_st_found_str is above 0; takes it off
# otherwise.
"""


def render_found_effects(plan: Plan) -> str:
    apply = ["te_pa_gen_found_apply = {"]
    remove_all = [
        "# Scope: a state. Takes every type's foundation modifier off it: the teardown, and a state whose foundation's",
        "# type number has changed (a sector added to this file renumbers the types after it).",
        "te_pa_gen_found_remove_all = {",
    ]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        name = f"{FOUNDATION_PREFIX}{s.company}"
        apply += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ var:te_pa_st_found_type ?= {position + 1} }}",
            f"\t\tremove_modifier = {name}",
            "\t\tif = {",
            "\t\t\tlimit = {",
            "\t\t\t\thas_variable = te_pa_st_found_str",
            "\t\t\t\tvar:te_pa_st_found_str > 0",
            "\t\t\t}",
            f"\t\t\tadd_modifier = {{ name = {name} multiplier = var:te_pa_st_found_mult }}",
            "\t\t}",
            "\t}",
        ]
        remove_all.append(f"\tremove_modifier = {name}")
    return _block(apply + ["}"]) + "\n" + _block(remove_all + ["}"])


EXPAND_PREAMBLE = """\
# Scope: a company (te_pa_do_expand, Dominance's verb below the cartel's share, § 6.1 stage 1: the firm builds in
# its sector). Queues one private level of its main building type at its seat, or of the next of its types the
# seat can take a level of (Sector.expand's order). start_privately_funded_building_construction takes a literal
# building and queues private construction for the state's owner, which its investment pool pays for as for the
# engine's own (scripting_best_practices.md), so it spends no funds (§ 4.3). te_pa_gen_can_expand says whether
# there is one.
"""


def render_expand(plan: Plan) -> str:
    lines = ["te_pa_gen_expand = {"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        lines += [f"\t{keyword} = {{", f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
                  "\t\tvar:te_pa_seat ?= {"]
        for n, b in enumerate(s.expand):
            inner = "if" if n == 0 else "else_if"
            lines += [
                f"\t\t\t{inner} = {{",
                f"\t\t\t\tlimit = {{ any_scope_building = {{ is_building_type = {b} can_queue_building_levels = 1 }} }}",
                f"\t\t\t\tstart_privately_funded_building_construction = {b}",
                "\t\t\t}",
            ]
        lines += ["\t\t}", "\t}"]
    lines.append("}")
    return _block(lines)


CHARTER_PREAMBLE = """\
# Scope: a company granted a monopoly charter (te_pa_charter_grant, § 6.5: on its petition, or unasked from the
# firm's detail). The engine's own monopoly on the building type its charter was granted on, through
# add_company_monopoly, whose target is a building type (bt:). Issue #2490: that type is kept (te_pa_ch_bt, its number:
# its main type when granted, te_pa_charter_grant), so a charter stays on the type it was granted on when the firm's
# main type moves; one unset reads the type's static main type (the ladders' else). te_pa_gen_charter_held reads it
# back for the charter_monopoly self-check (te_pa_debug_effects.txt). te_pa_gen_charter_find sets te_pa_ch_bt for a
# charter granted before it was kept (te_pa_ch_monthly): the first of the type's candidates it holds a monopoly on, else
# its main type in force.
"""


def _charter_ladder(plan: Plan, sector, body, indent: str) -> list[str]:
    return _main_ladder(plan, sector, "te_pa_ch_bt", body, indent)


def render_charter(plan: Plan) -> str:
    lines = ["te_pa_gen_charter_grant = {"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        lines += [f"\t{keyword} = {{", f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
                  *_charter_ladder(plan, s, lambda b, i: [f"{i}add_company_monopoly = bt:{b}"], "\t\t"), "\t}"]
    lines.append("}")
    find = ["te_pa_gen_charter_find = {", "\tset_variable = { name = te_pa_ch_bt value = 0 }",
            "\tif = { limit = { has_variable = te_pa_g_main } set_variable = { name = te_pa_ch_bt value = var:te_pa_g_main } }"]
    first = True
    for s in plan.sectors:
        if len(plan.ladder(s)) < 2:
            continue
        find += [f"\t{'if' if first else 'else_if'} = {{", f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}"]
        first = False
        for n, b in enumerate(plan.ladder(s)):
            find += [f"\t\t{'if' if n == 0 else 'else_if'} = {{ limit = {{ company_has_building_type_monopoly = bt:{b} }}"
                     f" set_variable = {{ name = te_pa_ch_bt value = {plan.building_index(b)} }} }}"]
        find.append("\t}")
    find.append("}")
    return _block(lines) + "\n" + _block(find)


def _charter_on(plan: Plan, sector, b: str) -> str:
    """The charter is on building B (te_pa_ch_bt names it; the static main type where it names no other)."""
    order = plan.ladder(sector)
    if len(order) == 1:
        return ""
    if b != order[0]:
        return f" var:te_pa_ch_bt ?= {plan.building_index(b)}"
    return "".join(f" NOT = {{ var:te_pa_ch_bt ?= {plan.building_index(o)} }}" for o in order[1:])


def render_charter_trigger(plan: Plan) -> str:
    lines = [
        "# Scope: a company. It holds the engine's monopoly on the building type its charter is on (te_pa_ch_bt,",
        "# te_pa_gen_charter_grant's).",
        "te_pa_gen_charter_held = {",
        "\tOR = {",
    ]
    for s in plan.sectors:
        for b in plan.ladder(s):
            lines += ["\t\tAND = {", f"\t\t\tis_company_type = company_type:{s.company}{_charter_on(plan, s, b)}",
                      f"\t\t\tcompany_has_building_type_monopoly = bt:{b}", "\t\t}"]
    lines += ["\t}", "}"]
    return _block(lines)


# Issue #2202: a law that forbids monopolies (private_actors_config.MONOPOLY_FORBIDDING) ends a monopoly charter, or
# grandfathers it for ten years (te_pa_ch_monthly and its kin, te_pa_trust_effects.txt). The laws are read from the
# table here, so a law added to it reaches the detection, the grant's refusal, the ledger line and the event's name.
CHARTER_REMOVE_PREAMBLE = """\
# Issue #2202. Scope: a company whose monopoly charter ends under a law that forbids monopolies (te_pa_charter_end):
# the engine's monopoly on the building type its charter is on (te_pa_ch_bt, issue #2490) goes (remove_monopoly,
# country scope, which takes the monopoly on a
# building type from whichever company holds it there). Only where the company holds it: the engine strips every
# monopoly once, within days of such a law coming into force (read in game, 2026-12-01), and nobody has read what a
# remove_monopoly does where none is held.
"""


def render_charter_remove(plan: Plan) -> str:
    lines = ["te_pa_gen_charter_remove = {"]

    def remove(b, indent):
        return [f"{indent}if = {{ limit = {{ company_has_building_type_monopoly = bt:{b} }} owner = {{ remove_monopoly"
                f" = bt:{b} }} }}"]

    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        lines += [f"\t{keyword} = {{", f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
                  *_charter_ladder(plan, s, remove, "\t\t"), "\t}"]
    lines.append("}")
    return _block(lines)


def monopoly_forbidding_laws(plan: Plan) -> list:
    """MONOPOLY_FORBIDDING's laws in the table's order, each as the plan numbers it (in the real data all are covered:
    test_pa_cartel_side; a synthetic plan may lack one)."""
    by_key = {law.key: law for law in plan.laws}
    return [by_key[key] for key in cfg.MONOPOLY_FORBIDDING if key in by_key]


def render_monopoly_law_trigger(plan: Plan) -> str:
    lines = ["# Issue #2202. Scope: a country. A law that forbids monopolies is in force",
             "# (private_actors_config.MONOPOLY_FORBIDDING: country_forbid_monopoly_bool). No new charter is granted",
             "# while one is (te_pa_charter_grantable), and its coming into force ends or grandfathers every charter",
             "# (te_pa_ch_monthly).",
             "te_pa_gen_forbids_monopoly = {", "\tOR = {"]
    lines += [f"\t\thas_law = law_type:{law.key}" for law in monopoly_forbidding_laws(plan)]
    return _block(lines + ["\t}", "}"])


def render_monopoly_law_index(plan: Plan) -> str:
    lines = ["# Issue #2202. Scope: a country. The law table's number of the first law in force that forbids monopolies",
             "# (MONOPOLY_FORBIDDING's order), 0 when none: a charter's lines name it (te_pa_l_law, te_pa_ledger_law).",
             "te_pa_gen_forbidding_law_index = {", "\tvalue = 0"]
    for position, law in enumerate(monopoly_forbidding_laws(plan)):
        keyword = "if" if position == 0 else "else_if"
        lines.append(f"\t{keyword} = {{ limit = {{ has_law = law_type:{law.key} }} value = {law.index} }}")
    return _block(lines + ["}"])


def render_monopoly_law_set(plan: Plan) -> str:
    lines = ["# Issue #2202. Scope: a country. Which laws that forbid monopolies are in force, a bit a law in",
             "# MONOPOLY_FORBIDDING's order (1, 2, 4, ...), 0 when none. te_pa_ch_keep_all stamps it on the country",
             "# (te_pa_ch_laws); the charter_grandfathered self-check reads no firm of a country where it has changed",
             "# since (a law joining or replacing the other strips the monopolies again: te_pa_ch_sc_clean).",
             "te_pa_gen_forbidding_law_set = {", "\tvalue = 0"]
    for position, law in enumerate(monopoly_forbidding_laws(plan)):
        lines.append(f"\tif = {{ limit = {{ has_law = law_type:{law.key} }} add = {2 ** position} }}")
    return _block(lines + ["}"])


def render_monopoly_law_name(plan: Plan) -> str:
    lines = ["# Issue #2202. The first law in force that forbids monopolies, by its own name (MONOPOLY_FORBIDDING's",
             "# order), read live from a country: [Country.GetCustom('te_pa_gen_forbidding_law_name')] (te_pa.5, the",
             "# greyed Grant a Charter and the charter's hover).",
             "te_pa_gen_forbidding_law_name = {", "\ttype = country", "\trandom_valid = no"]
    for law in monopoly_forbidding_laws(plan):
        lines += ["\ttext = {", f"\t\ttrigger = {{ has_law = law_type:{law.key} }}",
                  f"\t\tlocalization_key = {law.key}", "\t}"]
    lines += ["\ttext = {", f"\t\tlocalization_key = {LAW_UNKNOWN_KEY}", "\t}", "}"]
    return _block(lines)


def render_found_pick(plan: Plan) -> str:
    return (
        "# Scope: a company endowing a foundation (te_pa_do_endow, § 4.5): the incorporated home state with the most\n"
        "# levels of its building types that holds no other firm's foundation, as the seat is picked, saved as\n"
        "# scope:te_pa_found_pick (unset when there is none).\n"
        + render_seat_pick(plan, "te_pa_gen_found_pick", "te_pa_found_pick",
                           ("NOT = { has_variable = te_pa_st_found_str }",))
    )


def render_next_picks(plan: Plan) -> str:
    """Step 3 of the holding requests (several of a kind): where a firm's own verb founds its next town or laboratory."""
    return (
        "# Step 3 of the holding requests (several of a kind). Scope: a company founding a further company town away\n"
        "# from its seat or a further laboratory (te_pa_rec_pick_next): the incorporated home state with the most levels\n"
        "# of its building types that te_pa_rec_pick_ok allows (none of its own of the kind, and for a town no town at\n"
        "# all), as the seat is picked, saved as scope:te_pa_rec_pick (unset when there is none).\n"
        + render_seat_pick(plan, "te_pa_gen_next_pick", "te_pa_rec_pick", ("te_pa_rec_pick_ok = yes",))
    )


TOWN_PREAMBLE = """\
# The company town (Task 6, spec § 9.3; te_pa_workforce_effects.txt calls these). A firm type's two modifiers
# (te_pa_gen_modifiers.txt), one a kind: te_pa_town_mild_<type>, "<company> Company Town", fewer radicals and
# loyalists from a change in the standard of living and a migration pull; te_pa_town_harsh_<type>, "<company>
# Company Town (Harsh)", the throughput of each of its building types in the state.
#
# Scope: a state, from the state pulse (te_pa_wf_state_monthly: ROOT is the state, which an add_modifier's
# multiplier resolves against). Replaces the state's town modifier, the type numbered te_pa_st_town_type
# (te_pa_g_type) and the kind te_pa_st_town_harsh (1 harsh, 0 mild), at te_pa_st_town_mult, while
# te_pa_st_town_str is above 0; takes both kinds off otherwise.
"""


def render_town_effects(plan: Plan) -> str:
    apply = ["te_pa_gen_town_apply = {"]
    remove_all = [
        "# Scope: a state. Takes every type's town modifiers, both kinds, off it: the teardown, and a state whose town's",
        "# type number has changed (a sector added to this file renumbers the types after it).",
        "te_pa_gen_town_remove_all = {",
    ]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        mild, harsh = f"{TOWN_MILD_PREFIX}{s.company}", f"{TOWN_HARSH_PREFIX}{s.company}"
        apply += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ var:te_pa_st_town_type ?= {position + 1} }}",
            f"\t\tremove_modifier = {mild}",
            f"\t\tremove_modifier = {harsh}",
            "\t\tif = {",
            "\t\t\tlimit = {",
            "\t\t\t\thas_variable = te_pa_st_town_str",
            "\t\t\t\tvar:te_pa_st_town_str > 0",
            "\t\t\t}",
            "\t\t\tif = {",
            "\t\t\t\tlimit = { var:te_pa_st_town_harsh ?= 1 }",
            f"\t\t\t\tadd_modifier = {{ name = {harsh} multiplier = var:te_pa_st_town_mult }}",
            "\t\t\t}",
            "\t\t\telse = {",
            f"\t\t\t\tadd_modifier = {{ name = {mild} multiplier = var:te_pa_st_town_mult }}",
            "\t\t\t}",
            "\t\t}",
            "\t}",
        ]
        remove_all += [f"\tremove_modifier = {mild}", f"\tremove_modifier = {harsh}"]
    return _block(apply + ["}"]) + "\n" + _block(remove_all + ["}"])


def render_town_reads(plan: Plan) -> tuple[str, str]:
    """Probe 12's reads (the state_throughput_reach self-check, te_pa_debug_effects.txt), state scope, the firm type
    named by the global te_pa_sc_tr_type: whether the state holds a building of the type's main building type, and
    that building's throughput modifier there (0 with none)."""
    has = ["# Scope: a state. It holds a building of the main building type of the firm type numbered by the global",
           "# te_pa_sc_tr_type (the state_throughput_reach self-check, probe 12).",
           "te_pa_gen_town_main_has = {", "\tOR = {"]
    read = ["# Scope: a state. The throughput modifier its building of that type reads (0 with none): a harsh company",
            "# town's state against another of the country's states (the state_throughput_reach self-check, probe 12).",
            "te_pa_gen_town_tp_read = {", "\tvalue = 0"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        b = s.main
        has += ["\t\tAND = {", f"\t\t\tglobal_var:te_pa_sc_tr_type ?= {position + 1}", f"\t\t\thas_building = {b}",
                "\t\t}"]
        read += [
            f"\t{keyword} = {{",
            "\t\tlimit = {",
            f"\t\t\tglobal_var:te_pa_sc_tr_type ?= {position + 1}",
            f"\t\t\thas_building = {b}",
            "\t\t}",
            f"\t\tb:{b} = {{ add = modifier:{b}_throughput_add }}",
            "\t}",
        ]
    return _block(has + ["\t}", "}"]), _block(read + ["}"])


LABOR_PICK_PREAMBLE = """\
# Scope: a company (Task 6, spec §§ 8.4, 9.5). The labor law it could move to that favors it most
# (private_actors_config.LABOR_LAW_GROUPS; te_pa_gen_law_open_<law>): te_pa_g_labor_best, its stance (0 when
# none favors it), and te_pa_g_labor_best_law, its index in the law table (0 none). Labor Peace petitions for it
# (ask 5, te_pa_pt_ask_labor). Run after te_pa_gen_law_pick, which the stances' record readings share.
# The third pass's laws track (L3): a law some political movement stands against (law_enactment_stance below neutral,
# against the law in force) with support at or above te_pa_lp_mv_support is left out (te_pa_mv_lp_blocks): Labor
# Peace wants no law that would rouse a movement against it. pa5: as in the general pick, a candidate's chance to
# advance if enacted now is read only once the tests before it pass (te_pa_gen_try_chance), one at or below
# te_pa_law_pick_floor is left out, and the law named is the one whose stance times that chance scores most
# (te_pa_g_labor_best_score, _best_chance; te_pa_g_labor_best its stance, 0 when none is named). pa5: laws close in
# score are drawn as in the general pick (each score times te_pa_law_pick_factor in the walk's comparisons,
# te_pa_g_law_try_drawn against te_pa_g_law_pick_drawn; the stored scores are without it). Issue #2169: among laws tied
# after that one is drawn fairly (te_pa_g_labor_best_ties and te_pa_gen_labor_tie_chance, the general pick's reservoir
# draw); the law a campaign, a petition or a pledge already names (te_pa_g_law_keep) is kept unless the highest score
# is te_pa_law_pick_keep times its own or more (te_pa_gen_labor_law_pick, after the walk, te_pa_g_law_pick_top; both
# without the factor), so among tied laws as before; and the stance on the law being enacted is stored beside it
# (te_pa_g_labor_enacting, the general pick's te_pa_g_law_enacting), so the ask (te_pa_pt_ask_labor) names only a law
# it favors strictly more. L7: a law it may not campaign or petition for in its country (te_pa_camp_law_allowed,
# te_pa_g_law_try the law's number) is left out, as in the general pick.
te_pa_gen_labor_pick_open = {
\tset_variable = { name = te_pa_g_law_try value = $N$ }
\tset_variable = { name = te_pa_g_law_try_side value = te_pa_gen_stance_$LAW$ }
\tif = {
\t\tlimit = {
\t\t\tvar:te_pa_g_law_try_side > 0
\t\t\towner = { te_pa_gen_law_open_$LAW$ = yes }
\t\t\tte_pa_camp_law_allowed = { VAR = te_pa_g_law_try }
\t\t\tNOT = {
\t\t\t\towner = {
\t\t\t\t\tany_political_movement = {
\t\t\t\t\t\tlaw_enactment_stance = { law = law_type:$LAW$ value < neutral }
\t\t\t\t\t\tte_pa_mv_lp_blocks = yes
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t}
\t\tset_variable = { name = te_pa_g_law_try_chance value = te_pa_gen_try_chance }
\t\tif = {
\t\t\tlimit = { var:te_pa_g_law_try_chance > te_pa_law_pick_floor }
\t\t\tset_variable = { name = te_pa_g_law_try_score value = var:te_pa_g_law_try_side }
\t\t\tchange_variable = { name = te_pa_g_law_try_score multiply = var:te_pa_g_law_try_chance }
\t\t\tset_variable = { name = te_pa_g_law_try_drawn value = var:te_pa_g_law_try_score }
\t\t\tchange_variable = { name = te_pa_g_law_try_drawn multiply = te_pa_law_pick_factor }
\t\t\tif = {
\t\t\t\tlimit = { var:te_pa_g_law_try_score > var:te_pa_g_law_pick_top }
\t\t\t\tset_variable = { name = te_pa_g_law_pick_top value = var:te_pa_g_law_try_score }
\t\t\t}
\t\t\tif = {
\t\t\t\tlimit = { var:te_pa_g_law_keep ?= $N$ }
\t\t\t\tset_variable = { name = te_pa_g_law_kept_score value = var:te_pa_g_law_try_score }
\t\t\t\tset_variable = { name = te_pa_g_law_kept_side value = var:te_pa_g_law_try_side }
\t\t\t\tset_variable = { name = te_pa_g_law_kept_chance value = var:te_pa_g_law_try_chance }
\t\t\t}
\t\t\tif = {
\t\t\t\tlimit = { var:te_pa_g_law_try_drawn > var:te_pa_g_law_pick_drawn }
\t\t\t\tset_variable = { name = te_pa_g_labor_best value = var:te_pa_g_law_try_side }
\t\t\t\tset_variable = { name = te_pa_g_labor_best_law value = $N$ }
\t\t\t\tset_variable = { name = te_pa_g_labor_best_score value = var:te_pa_g_law_try_score }
\t\t\t\tset_variable = { name = te_pa_g_labor_best_chance value = var:te_pa_g_law_try_chance }
\t\t\t\tset_variable = { name = te_pa_g_labor_best_ties value = 1 }
\t\t\t\tset_variable = { name = te_pa_g_law_pick_drawn value = var:te_pa_g_law_try_drawn }
\t\t\t}
\t\t\telse_if = {
\t\t\t\tlimit = { var:te_pa_g_law_try_drawn >= var:te_pa_g_law_pick_drawn }
\t\t\t\tchange_variable = { name = te_pa_g_labor_best_ties add = 1 }
\t\t\t\trandom = {
\t\t\t\t\tchance = te_pa_gen_labor_tie_chance
\t\t\t\t\tset_variable = { name = te_pa_g_labor_best value = var:te_pa_g_law_try_side }
\t\t\t\t\tset_variable = { name = te_pa_g_labor_best_law value = $N$ }
\t\t\t\t\tset_variable = { name = te_pa_g_labor_best_score value = var:te_pa_g_law_try_score }
\t\t\t\t\tset_variable = { name = te_pa_g_labor_best_chance value = var:te_pa_g_law_try_chance }
\t\t\t\t}
\t\t\t}
\t\t}
\t}
}
"""


def render_labor_law_pick(plan: Plan) -> str:
    labor = [law for law in plan.laws if law.group in cfg.LABOR_LAW_GROUPS and _signed(law)]
    lines = ["te_pa_gen_labor_law_pick = {"]
    lines += [f"\tset_variable = {{ name = te_pa_g_labor_{name} value = 0 }}"
              for name in ("best", "best_law", "best_ties", "best_score", "best_chance")]
    lines += ["\tset_variable = { name = te_pa_g_labor_enacting value = te_pa_v_law_enacting }",
              "\tset_variable = { name = te_pa_g_law_keep value = te_pa_law_keep_value }"]
    lines += _PICK_WALK_START
    lines += [f"\tte_pa_gen_labor_pick_open = {{ LAW = {law.key} N = {law.index} }}" for law in labor]
    lines += _pick_keep_lines("te_pa_g_labor_best")
    return _block(lines + ["}"])


def render_pick_chance_values(plan: Plan) -> str:
    """The chances the law asks weigh (pa5; cfg.LAW_PICK_BY_CHANCE): te_pa_gen_try_chance (company scope, the law
    numbered by te_pa_g_law_try, one branch a law the table signs, the campaign's quoted call through its owner), read
    by both law picks for a law that passed their tests; te_pa_gen_antitrust_chance (country scope), ask 4's one law;
    and te_pa_gen_law_pick_by_chance, 1 while they read the chance, which the law_pick_chance self-check reads. With
    the switch off each reads 1: every law weighs the same and none is at the floor, the pick before pa5."""
    signed = [law for law in plan.laws if _signed(law)]
    on = cfg.LAW_PICK_BY_CHANCE
    head = ["# pa5 (the owner, 2026-12-01: \"the firm should aim for what is plausible\"; private_actors_config.",
            f"# LAW_PICK_BY_CHANCE, {on}). Scope: a company, inside te_pa_gen_law_pick_open and te_pa_gen_labor_pick_open,",
            "# a law that passed their tests. The chance that an enactment of the law numbered by te_pa_g_law_try, begun",
            "# now, would advance at a checkpoint, 0 to 1: the quoted call that stores the number, as the campaign reads",
            "# it (te_pa_gen_camp_chance). A law nobody in government backs, one in force or one that cannot be enacted",
            "# reads only the country's country_law_enactment_success_add: 0 to 0.05 from the mod's spare-authority bonus",
            "# (legislative_efficiency; 0.05 in 1836 Britain, read in game on 2026-11-30), more or less with another",
            "# source. 1 for every law with the switch off.",
            "te_pa_gen_try_chance = {"]
    if on:
        lines = head + ["\tvalue = 0"]
        for n, law in enumerate(signed):
            keyword = "if" if n == 0 else "else_if"
            lines.append(f"\t{keyword} = {{ limit = {{ var:te_pa_g_law_try ?= {law.index} }} owner = {{ add = "
                         f"\"enactment_chance_for_law(law_type:{law.key})\" }} }}")
    else:
        lines = head + ["\tvalue = 1"]
    parts = [_block(lines + ["}"])]
    anti = ["# Scope: a country. Ask 4's law, Antitrust Enforcement (te_pa_pt_ask_antitrust): its chance to advance if",
            "# enacted now, read as te_pa_gen_try_chance reads a law's. 1 with the switch off.",
            "te_pa_gen_antitrust_chance = {"]
    anti += (["\tvalue = 0", "\tadd = \"enactment_chance_for_law(law_type:law_trust_busting)\""] if on else ["\tvalue = 1"])
    parts.append(_block(anti + ["}"]))
    parts.append(_block(["# Any scope. 1 while the law asks weigh the chance (LAW_PICK_BY_CHANCE), 0 with the switch off: the",
                         "# law_pick_chance self-check stays unarmed then.",
                         f"te_pa_gen_law_pick_by_chance = {1 if on else 0}"]))
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# The campaign for a law (the third pass's laws track, docs/superpowers/specs/2026-11-30-pa-third-pass-laws-design.md;
# te_pa_campaign_effects.txt and its triggers and values are the callers)
# ---------------------------------------------------------------------------

CAMPAIGN_PREAMBLE = """\
# The campaign for a law (the third pass's laws track; te_pa_campaign_effects.txt, _triggers.txt and _values.txt call
# these). A firm that would petition for a law (asks 1, 4 and 5) campaigns for it while it is not ripe, and petitions
# once the law would probably pass and no strong, angry movement stands against it. Each reading takes one law by its
# number in the law table, from one of three places: a firm's te_pa_want_law (company scope, its home read through
# owner: the law it would petition for, written at its turn by te_pa_camp_turn: ripeness), its te_pa_camp_law (the
# same: its campaign's law, the readings for its page and its money, which an enactment can hold apart from the law it
# would petition for now) or its country's te_pa_pt_law (country scope: the petition under way, for the petition box
# and te_pa.4). A law the table signs for no firm has no branch.
#
# The chances (te_pa_gen_<want|pt>_chance, the chance an enactment advances at a checkpoint, and
# te_pa_gen_<want|pt>_stall, the chance it stalls; 0 to 1): the quoted call forms "enactment_chance_for_law(law_type:
# <law>)" and "stall_chance_for_law(law_type:<law>)" in country scope, which store the exact number (read in game on
# 2026-11-30, 1836 Britain: Free Trade 0.246 and 0.356, Census Voting 0.305 and 0.098; vanilla's own estimate of a
# law's chance, law_estimated_pass_chance in negotiation_values.txt, is the first less the second). The block form
# takes target = law_type:<law>; any other key is accepted silently and reads 0, so test_private_actors_campaign.py
# holds every read here to these two forms. A law in force or one that cannot be enacted read 0.05 to advance there:
# not an engine floor but the mod's spare-authority bonus (legislative_efficiency, country_law_enactment_success_add
# 0.05 in full at production twice usage), so such a law reads 0 to 0.05 by the country's spare authority.
# The movements (te_pa_gen_<want|pt>_against = { TEST }, te_pa_gen_<want|pt>_mv_<for|against> = { TEST SAVE }): a
# political movement of the country whose stance on the law, against the law in force in its group
# (law_enactment_stance), is below neutral (against) or above it (for), and which passes the movement trigger TEST.
"""


_CAMPAIGN_SOURCES = (
    # (name part, the variable holding the law's number, the scope's word, how a country trigger is read from it)
    ("want", "te_pa_want_law", "a company, its home read through owner", lambda t: f"owner = {{ {t} }}"),
    ("camp", "te_pa_camp_law", "a company, its home read through owner", lambda t: f"owner = {{ {t} }}"),
    ("pt", "te_pa_pt_law", "a country", lambda t: t),
)


# The movement picks generated (te_pa_gen_<part>_mv_<side>): te_pa_camp_mv_pick and te_pa_camp_read read the
# campaign's law, te_pa_pt_read the petition's; ripeness needs only the trigger (te_pa_gen_want_against).
_CAMPAIGN_MOVEMENT_PICKS = {("camp", "for"), ("camp", "against"), ("pt", "against")}


# A movement type's fields that pick a culture or a religion for each of its movements, so a country can hold more than
# one movement of the type (Plan.ma_keyed).
MA_KEYED_FIELDS = frozenset({"culture_selection_trigger", "religion_selection_trigger"})


def ma_debug_hosted(plan: Plan) -> list[str]:
    """The movement types the debug host takes (the chassis design § 7.1), and the only ones a movement actor can be
    hosted on (te_pa_gen_ma_type_do knows no other): every type the generator knows but those never hosted
    (private_actors_config.MA_NEVER_HOSTED, the state church's: the organizations design § 21.3, in place of the firms'
    movement-money list) and those not hosted yet (MA_HOST_WAITS: the cultural majority's, slice B's). The types a
    country can hold more than one movement of (Plan.ma_keyed: a culture or a religion picked for each) are among them
    since slice C, hosted through the identity slots (ma_slot_types), the rest by their type key (ma_type_keys)."""
    return [m for m in plan.movements if m not in cfg.MA_NEVER_HOSTED and m not in cfg.MA_HOST_WAITS]


def ma_type_keys(plan: Plan) -> list[str]:
    """The hostable types keyed by type (the chassis S4): a country holds one movement of each at most, so the type's
    key names its mirror (te_pa_mam_<field>_<type key>)."""
    return [m for m in ma_debug_hosted(plan) if m not in plan.ma_keyed]


def ma_slot_types(plan: Plan) -> list[str]:
    """The hostable types hosted through the identity slots (the organizations design § 14, slice C): those a country
    can hold more than one movement of (Plan.ma_keyed: the cultural and religious minorities, the slave revolts, the
    Hindu and Muslim nationalists), whose mirror is the slot's (te_pa_mam_<field>_i<n>). The Hindu nationalists' trigger
    names one religion, but S4 left every type with a selection trigger out of the type keys, so they rank with the
    rest (§ 14)."""
    return [m for m in ma_debug_hosted(plan) if m in plan.ma_keyed]


def ma_slot_keys() -> list[str]:
    """The identity slots' keys, i1 to private_actors_config.ORG_SLOT_N: the mirror's MV for a slot."""
    return [f"i{n}" for n in range(1, cfg.ORG_SLOT_N + 1)]


def ma_keys(plan: Plan) -> list[str]:
    """Every key a mirror is held under: each type keyed by type, then each slot (te_pa_gen_ma_each_type's order)."""
    return ma_type_keys(plan) + ma_slot_keys()


def ma_slot_people(plan: Plan, movement: str) -> str:
    """The link a slot type's movement is read by, "culture" or "religion" (Plan.ma_people), for its slot's key."""
    people = (plan.ma_people or {}).get(movement)
    if people not in ("culture", "religion"):
        raise ValueError(f"{movement} is a slot type with no culture or religion selection trigger read")
    return people


def render_ma_values(plan: Plan) -> str:
    """A movement actor's temperament (the chassis design § 7.2): its voice's, from the firms' tables."""
    parts = [
        "# Scope: a political movement, a movement actor, inside its turn (the chassis design § 7.2,\n"
        "# docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md), with its voice saved as scope:te_pa_exec_now:\n"
        "# its most popular supporting character, else the leader of the interest group it influences most. The voice's\n"
        "# temperament on each axis, from the tables te_pa_gen_temper_<axis> reads (private_actors_config.TRAIT_TEMPERAMENT\n"
        "# and IDEOLOGY_TEMPERAMENT), summed and clamped to -1..1; 0 with no voice, as a firm with no executive reads.\n"
    ]
    for axis, lines_of in temperament_weights(plan).items():
        lines = [f"te_pa_gen_ma_temper_{axis} = {{", "\tvalue = 0", "\tscope:te_pa_exec_now ?= {"]
        lines += [f"\t\tif = {{ limit = {{ {_temper_test(kind, key)} }} add = {_fmt(weight)} }}"
                  for kind, key, weight in lines_of]
        lines += ["\t}", "\tmin = -1", "\tmax = 1", "}"]
        parts.append(_block(lines))
    return "\n".join(parts)


def render_ma_triggers(plan: Plan) -> str:
    """Whether a movement's type hosts a movement actor (the chassis design § 7.1), and the keys its mirror is held
    under: a type's, or an identity slot's (the organizations design § 14)."""
    for m in cfg.MA_HOSTED:
        if m in cfg.MA_NEVER_HOSTED:
            raise ValueError(f"MA_HOSTED names {m}, a type never hosted (MA_NEVER_HOSTED)")
        if m in cfg.MA_HOST_WAITS:
            raise ValueError(f"MA_HOSTED names {m}, which is not hosted yet: {cfg.MA_HOST_WAITS[m]}")
        if m not in plan.movements:
            raise ValueError(f"MA_HOSTED names {m}, which is no movement type the generator knows")
        if m not in ma_debug_hosted(plan):
            raise ValueError(f"MA_HOSTED names {m}, which te_pa_gen_ma_type_do does not know")
    for m in ma_slot_types(plan):
        ma_slot_people(plan, m)
    debug = ["\t\tte_pa_ma_debug_on > 0", "\t\tOR = {",
             *(f"\t\t\tis_political_movement_type = {m}" for m in ma_debug_hosted(plan)), "\t\t}"]
    lines = [
        "# Scope: a political movement. Its type hosts a movement actor (the chassis design § 7.1,",
        "# docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md): one of private_actors_config.MA_HOSTED, or,",
        "# while the debug switch te_pa_ma_debug_on (te_pa_ma_values.txt) is 1, any type this generator knows. The",
        "# state church's type (MA_NEVER_HOSTED) is never hosted, in play or in debug, the cultural majority's not yet",
        "# (MA_HOST_WAITS: slice B). A type a country can hold more than one movement of (one whose definition picks a",
        "# culture or a religion for each) is hosted through an identity slot (the organizations design § 14): a movement",
        "# of it gets a record only while it holds one (te_pa_org_slot_ok, te_pa_org_slot_effects.txt).",
        "te_pa_gen_ma_hosted = {",
    ]
    if cfg.MA_HOSTED:
        lines += ["\tOR = {", *(f"\t\tis_political_movement_type = {m}" for m in cfg.MA_HOSTED),
                  "\t\tAND = {", *("\t" + line for line in debug), "\t\t}", "\t}"]
    else:
        lines += [line[1:] for line in debug]
    lines.append("}")
    lines += [
        "",
        "# Any scope. Whether the host can hold anything: the debug switch is on, or private_actors_config.MA_HOSTED names",
        "# a type. Free: a constant's compare, or always. te_pa_repair_after_civil_war reads it before ma_revolution's",
        "# BROKEN line for a loser that does not resolve, so a build that hosts nothing never writes the line.",
        "te_pa_gen_ma_any_hosted = {",
        "\talways = yes" if cfg.MA_HOSTED else "\tte_pa_ma_debug_on > 0",
        "}",
    ]
    slot_types = ma_slot_types(plan)
    listed_slots = [m for m in cfg.MA_HOSTED if m in slot_types]
    lines += [
        "",
        "# Any scope. Whether the host can hold a movement of a slot type (the organizations design § 14): the debug switch",
        "# is on, or private_actors_config.MA_HOSTED names one. Free, as te_pa_gen_ma_any_hosted: te_pa_quarter's ranking",
        "# of the identity slots runs only behind it (te_pa_org_slots_rank).",
        "te_pa_gen_ma_any_slot_hosted = {",
        "\talways = yes" if listed_slots else "\tte_pa_ma_debug_on > 0",
        "}",
        "",
        "# Scope: a political movement. Its type is one of the slot types (private_actors_config.ORG_SLOT_N slots a",
        "# country, § 14): a type whose definition picks a culture or a religion for each movement, hostable (in",
        "# MA_HOSTED or under the debug switch, te_pa_gen_ma_hosted says which), read off the parsed types.",
        "te_pa_gen_ma_slot_type = {",
    ]
    if slot_types:
        lines += ["\tOR = {", *(f"\t\tis_political_movement_type = {m}" for m in slot_types), "\t}"]
    else:
        lines.append("\talways = no")
    lines.append("}")
    listed = [
        "# Any scope for a type, country scope for a slot. Whether the key's type is one of private_actors_config.MA_HOSTED,",
        "# read where no movement of the type is at hand (te_pa_gen_ma_mirror_clear clears a mirror whose type is neither",
        "# listed nor taken by the debug switch): for an identity slot (i<n>), whether the type the slot holds",
        "# (te_pa_mai<n>_type, its te_pa_gen_mv_n) is listed.",
    ]
    for m in ma_type_keys(plan):
        listed += [f"te_pa_gen_ma_listed_{m} = {{", f"\talways = {'yes' if m in cfg.MA_HOSTED else 'no'}", "}"]
    for n, key in enumerate(ma_slot_keys(), 1):
        listed.append(f"te_pa_gen_ma_listed_{key} = {{")
        if listed_slots:
            listed += ["\tOR = {", *(f"\t\tvar:te_pa_mai{n}_type ?= {plan.movement_index(m)}" for m in listed_slots),
                       "\t}"]
        else:
            listed.append("\talways = no")
        listed.append("}")
    of = [
        "# Scope: a political movement. Whether its record's mirror is the key's: a type's own movements for a type's key;",
        "# for an identity slot (i<n>), the record that holds the slot (te_pa_org_slot). te_pa_gen_ma_cw_restore reads it",
        "# for the winner's movement whose war-time record gives way to the nation's.",
    ]
    for m in ma_type_keys(plan):
        of += [f"te_pa_gen_ma_of_{m} = {{", f"\tis_political_movement_type = {m}", "}"]
    for n, key in enumerate(ma_slot_keys(), 1):
        of += [f"te_pa_gen_ma_of_{key} = {{", f"\tvar:te_pa_org_slot ?= {n}", "}"]
    won = [
        "# Country scope, a revolution's winner (te_pa_org_took_power_mark, through te_pa_gen_ma_each_type). Whether the",
        "# type that won (var:te_cw_type, the civil-war layer's copy) is the key's: a type's own for a type's key; for an",
        "# identity slot (i<n>), the type the slot holds, where no other slot holds that type (two slots of the winning",
        "# type cannot be told apart without its people, so neither is marked: the organizations design § 14, slice C).",
    ]
    for m in ma_type_keys(plan):
        won += [f"te_pa_gen_ma_won_{m} = {{", f"\tvar:te_cw_type ?= movement_type:{m}", "}"]
    keys = ma_slot_keys()
    for n, key in enumerate(keys, 1):
        won.append(f"te_pa_gen_ma_won_{key} = {{")
        if slot_types:
            won.append("\tOR = {")
            for m in slot_types:
                num = plan.movement_index(m)
                others = [f"\t\t\tNOT = {{ var:te_pa_mai{k}_type ?= {num} }}" for k in range(1, len(keys) + 1)
                          if k != n]
                won += ["\t\tAND = {", f"\t\t\tvar:te_pa_mai{n}_type ?= {num}",
                        f"\t\t\tvar:te_cw_type ?= movement_type:{m}", *others, "\t\t}"]
            won.append("\t}")
        else:
            won.append("\talways = no")
        won.append("}")
    return _block(lines) + "\n" + _block(listed) + "\n" + _block(of) + "\n" + _block(won)


# ---------------------------------------------------------------------------
# The movement host's mirror (the chassis S4, design § 7.4)
# ---------------------------------------------------------------------------

MA_MIRROR_PREAMBLE = """
# ---------------------------------------------------------------------------
# The movement host's mirror (the chassis S4: docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md § 7.4;
# private_actors_config.MA_MIRROR_FIELDS, MA_MONTH_STAMPS). A movement actor's record is on the movement while it
# lives; its country keeps a copy of the lasting fields, the mirror, in country variables keyed by the type's key,
# te_pa_mam_<field without te_pa_>_<type key>, with te_pa_mam_month_<type key> the month it was written, so a movement
# gone (disbanded, or lost to an uprising's win) is given back whole when one of its type forms again. MV is the type's
# key. An unset field is removed from the mirror, never copied, so no read of an unset variable logs. Each effect is
# called only through te_pa_gen_ma_type_do (from a movement) or te_pa_gen_ma_each_type (from a country), over the same
# keys, so every name written is read and every name read is written. Since the organizations' slice C a key is a type's
# or an identity slot's (i1 to private_actors_config.ORG_SLOT_N, the organizations design § 14): a movement of a slot type
# (one whose definition picks a culture or a religion for each movement) is sent to the slot its record holds
# (te_pa_org_slot), the slot found from its own people at its attach (te_pa_gen_ma_slot_find).
# ---------------------------------------------------------------------------
"""


def ma_mirror_var(field: str, mv: str) -> str:
    """A record field's mirror variable on the country: te_pa_mam_<field without te_pa_>_<type key>."""
    return f"te_pa_mam_{field.removeprefix('te_pa_')}_{mv}"


def _ma_check_lists() -> None:
    lists = {"MA_MIRROR_FIELDS": cfg.MA_MIRROR_FIELDS, "MA_DERIVED_FIELDS": cfg.MA_DERIVED_FIELDS,
             "MA_STAGED_FIELDS": cfg.MA_STAGED_FIELDS}
    seen: dict[str, str] = {}
    for name, fields in lists.items():
        for f in fields:
            if not f.startswith("te_pa_"):
                raise ValueError(f"{name} names {f}, which is no record field (te_pa_*)")
            if f in seen:
                raise ValueError(f"{f} is in both {seen[f]} and {name}")
            seen[f] = name
    for f in cfg.MA_MONTH_STAMPS:
        if f not in cfg.MA_MIRROR_FIELDS:
            raise ValueError(f"MA_MONTH_STAMPS names {f}, which is not in MA_MIRROR_FIELDS")
    if "te_pa_ma_born" in cfg.MA_MONTH_STAMPS:
        raise ValueError("te_pa_ma_born is the month the record was made: mirrored, never shifted")
    # the container host: a container type's own stamps, moved by te_pa_ca_resume beside the shared ones
    for f in cfg.CA_MONTH_STAMPS:
        if not f.startswith("te_pa_"):
            raise ValueError(f"CA_MONTH_STAMPS names {f}, which is no record field (te_pa_*)")
        if f in cfg.MA_MONTH_STAMPS:
            raise ValueError(f"{f} is in MA_MONTH_STAMPS, which te_pa_ca_resume moves already: in CA_MONTH_STAMPS too "
                             "it would move twice")
    if len(set(cfg.CA_MONTH_STAMPS)) != len(cfg.CA_MONTH_STAMPS):
        raise ValueError("CA_MONTH_STAMPS names a stamp twice")
    for g in cfg.PV_GRANTS:
        if g.kind not in PV_KINDS:
            raise ValueError(f"grant {g.id}: kind {g.kind!r} is none of {PV_KINDS}")
        if g.kind in PV_CONTAINER_KINDS and g.var not in cfg.CA_MONTH_STAMPS:
            raise ValueError(f"grant {g.id}: a container grant's month ({g.var}) moves at the rule's return only "
                             "from CA_MONTH_STAMPS")


def _ma_copy(dst: str, src_scope: str, src: str, indent: str) -> list[str]:
    """Set dst (in the current scope) from src on src_scope, or remove dst while src_scope holds none."""
    return [f"{indent}if = {{ limit = {{ {src_scope} = {{ has_variable = {src} }} }} "
            f"set_variable = {{ name = {dst} value = {src_scope}.var:{src} }} }}",
            f"{indent}else_if = {{ limit = {{ has_variable = {dst} }} remove_variable = {dst} }}"]


def render_ma_host_effects(plan: Plan) -> str:
    """The mirror's effects (the chassis design § 7.4), by type and by identity slot (the organizations design § 14)."""
    _ma_check_lists()
    types = ma_type_keys(plan)
    slot_types = ma_slot_types(plan)
    keys = ma_keys(plan)
    out = [MA_MIRROR_PREAMBLE]
    month = "te_pa_mam_month_$MV$"

    lines = _comment(
        "Scope: a political movement, a movement actor (te_pa_row_sync's end, through te_pa_gen_ma_type_do; "
        "te_pa_ma_suspend's last write). Its lasting fields onto its country's mirror for its type, each field "
        "unset on the record removed from the mirror, and the month written.")
    lines += ["te_pa_gen_ma_mirror_write = {", "\tsave_scope_as = te_pa_mam_actor", "\towner = {"]
    for f in cfg.MA_MIRROR_FIELDS:
        lines += _ma_copy(ma_mirror_var(f, "$MV$"), "scope:te_pa_mam_actor", f, "\t\t")
    lines += [f"\t\tset_variable = {{ name = {month} value = te_history_month_index }}", "\t}", "}"]
    out.append(_block(lines))

    lines = _comment(
        "Scope: a political movement with no record (te_pa_ma_attach, through te_pa_gen_ma_type_do; scope:te_pa_home "
        "its country). Each lasting field from the country's mirror for its type, or removed where the mirror holds "
        "none, so with no mirror the movement keeps nothing of an old record and with one the record comes back as it "
        "was (te_pa_init among the fields: the attach reads it to tell a restore from a new record). Then, on the "
        "country, the months since the mirror was written (te_pa_ma_gap, never below 0, for the stamps' shift; the "
        "attach removes it), and the ma_revolution self-check's mark for the type, moved to te_pa_ma_rev_want for the "
        "attach to read.")
    lines += ["te_pa_gen_ma_mirror_read = {"]
    for f in cfg.MA_MIRROR_FIELDS:
        lines += _ma_copy(f, "scope:te_pa_home", ma_mirror_var(f, "$MV$"), "\t")
    lines += ["\tscope:te_pa_home = {",
              f"\t\tif = {{ limit = {{ has_variable = {month} }} set_variable = {{ name = te_pa_ma_gap value = "
              f"{{ value = te_history_month_index subtract = var:{month} min = 0 }} }} }}",
              "\t\tif = {", "\t\t\tlimit = { has_variable = te_pa_ma_rev_$MV$ }",
              "\t\t\tset_variable = { name = te_pa_ma_rev_want value = var:te_pa_ma_rev_$MV$ }",
              "\t\t\tremove_variable = te_pa_ma_rev_$MV$", "\t\t}", "\t}", "}"]
    out.append(_block(lines))

    lines = _comment(
        "Country scope, te_pa_monthly's step after its movement walk (through te_pa_gen_ma_each_type). A mirror whose "
        "type is not hosted (neither in private_actors_config.MA_HOSTED nor taken by the debug switch "
        "te_pa_ma_debug_on) is cleared (te_pa_gen_ma_mirror_drop), so switching the debug host off, or taking a type "
        "out of the list, leaves no mirror behind, even where no movement of the type is left to suspend. A slot's "
        "own keys go after it (te_pa_org_slots_month).")
    lines += ["te_pa_gen_ma_mirror_clear = {", "\tif = {", "\t\tlimit = {", f"\t\t\thas_variable = {month}",
              "\t\t\tte_pa_gen_ma_listed_$MV$ = no", "\t\t\tNOT = { te_pa_ma_debug_on > 0 }", "\t\t}",
              "\t\tte_pa_gen_ma_mirror_drop = { MV = $MV$ }", "\t}", "}"]
    out.append(_block(lines))

    lines = _comment(
        "Country scope. The mirror for the key removed whole, every field, the month and the ma_revolution "
        "self-check's mark for the key (te_pa_gen_ma_cw_restore's): te_pa_gen_ma_mirror_clear's, and the identity "
        "slot's when its record is closed or the slot let go (te_pa_org_slot_free, the organizations design § 14).")
    lines += ["te_pa_gen_ma_mirror_drop = {"]
    for f in cfg.MA_MIRROR_FIELDS:
        v = ma_mirror_var(f, "$MV$")
        lines.append(f"\tif = {{ limit = {{ has_variable = {v} }} remove_variable = {v} }}")
    lines.append("\tif = { limit = { has_variable = te_pa_ma_rev_$MV$ } remove_variable = te_pa_ma_rev_$MV$ }")
    lines += [f"\tif = {{ limit = {{ has_variable = {month} }} remove_variable = {month} }}", "}"]
    out.append(_block(lines))

    lines = _comment(
        "Country scope, a civil war's winner where the revolutionaries won (te_pa_repair_after_civil_war, through "
        "te_pa_gen_ma_each_type; scope:te_cw_loser the original, which still resolves, and scope:te_pa_home the "
        "winner). The winner continues the nation (owner, 2026-09-26), and where both sides held a variable the "
        "winner's own value is kept, so a mirror the uprising wrote during the war would beat the nation's: where the "
        "loser held a mirror for the type, it is copied over the winner's field by field, and the winner's movement "
        "of the type lets its own record go (te_pa_ma_suspend, no mirror write), so the next pulse's attach gives it "
        "the nation's. Where the loser held none, the winner's own record stands. The ma_revolution self-check's mark: "
        "the loser's te_pa_ma_born for the type, on the winner, read at the attach that restores the type. An identity "
        "slot's mirror is copied the same way (MV = i<n>); the slot's own keys (its type, its people and its month) "
        "reach the winner in the merge, since an uprising holds no slot while its war runs (te_pa_quarter's ranking "
        "skips it, as the host's walk does), and the record of the slot's people restores at the attach.")
    lines += ["te_pa_gen_ma_cw_restore = {", "\tif = {", f"\t\tlimit = {{ scope:te_cw_loser ?= {{ has_variable = {month} }} }}"]
    for f in cfg.MA_MIRROR_FIELDS:
        v = ma_mirror_var(f, "$MV$")
        lines += _ma_copy(v, "scope:te_cw_loser", v, "\t\t")
    born = ma_mirror_var("te_pa_ma_born", "$MV$")
    lines += [f"\t\tset_variable = {{ name = {month} value = scope:te_cw_loser.var:{month} }}",
              "\t\tif = {", "\t\t\tlimit = {", "\t\t\t\tNOT = { has_global_variable = te_pa_sc_ma_rev_done }",
              f"\t\t\t\tscope:te_cw_loser = {{ has_variable = {born} }}", "\t\t\t}",
              f"\t\t\tset_variable = {{ name = te_pa_ma_rev_$MV$ value = scope:te_cw_loser.var:{born} }}", "\t\t}",
              "\t\tevery_political_movement = {", "\t\t\tlimit = {", "\t\t\t\tte_pa_gen_ma_of_$MV$ = yes",
              "\t\t\t\thas_variable = te_pa_init", "\t\t\t\tte_pa_is_ma = yes", "\t\t\t}",
              "\t\t\tte_pa_ma_suspend = { MIRROR = no }", "\t\t}", "\t}", "}"]
    out.append(_block(lines))

    lines = _comment(
        "Scope: a political movement of a type a movement actor can be hosted on. Calls DO with MV its key: the one "
        "place a movement is taken to its key. A type keyed by type, its type's key; a slot type (te_pa_gen_ma_slot_type: "
        "one whose definition picks a culture or a religion for each movement), the identity slot its record holds "
        "(te_pa_org_slot, i<n>), nothing while it holds none. Nothing for any other type.")
    lines += ["te_pa_gen_ma_type_do = {"]
    for n, m in enumerate(types):
        keyword = "if" if n == 0 else "else_if"
        lines.append(f"\t{keyword} = {{ limit = {{ is_political_movement_type = {m} }} $DO$ = {{ MV = {m} }} }}")
    if slot_types:
        lines += [f"\t{'if' if not types else 'else_if'} = {{", "\t\tlimit = { te_pa_gen_ma_slot_type = yes }"]
        for n, key in enumerate(ma_slot_keys(), 1):
            keyword = "if" if n == 1 else "else_if"
            lines.append(f"\t\t{keyword} = {{ limit = {{ var:te_pa_org_slot ?= {n} }} $DO$ = {{ MV = {key} }} }}")
        lines.append("\t}")
    lines.append("}")
    out.append(_block(lines))

    lines = _comment(
        "Country scope. Calls DO with MV each key, for every type te_pa_gen_ma_type_do keys by type and then every "
        "identity slot (i1 to private_actors_config.ORG_SLOT_N), in the same order.")
    lines += ["te_pa_gen_ma_each_type = {", *(f"\t$DO$ = {{ MV = {k} }}" for k in keys), "}"]
    out.append(_block(lines))

    lines = _comment(
        "Any scope. Calls DO with N each identity slot's number, 1 to private_actors_config.ORG_SLOT_N (the "
        "organizations design § 14): the slots' ranking and its steps (te_pa_org_slot_effects.txt), so the count lives "
        "in the config alone.")
    lines += ["te_pa_gen_ma_each_slot = {", *(f"\t$DO$ = {{ N = {n} }}" for n in range(1, cfg.ORG_SLOT_N + 1)), "}"]
    out.append(_block(lines))

    lines = _comment(
        "Scope: a political movement of a slot type (te_pa_ma_attach; te_pa_org_slots_rank, for a movement with no "
        "record), its country its owner. The identity slot its own people hold (the organizations design § 14): the "
        "slot whose type (te_pa_mai<n>_type) is its type's te_pa_gen_mv_n and whose people (te_pa_mai<n>_who, stored "
        "from a movement's own link when the slot was taken) are its own culture or religion, compared through its own "
        "link and nothing else, set as te_pa_org_slot; with none, te_pa_org_slot removed.")
    lines += ["te_pa_gen_ma_slot_find = {",
              "\tif = { limit = { has_variable = te_pa_org_slot } remove_variable = te_pa_org_slot }"]
    for t, m in enumerate(slot_types):
        num = plan.movement_index(m)
        people = ma_slot_people(plan, m)
        lines += [f"\t{'if' if t == 0 else 'else_if'} = {{", f"\t\tlimit = {{ is_political_movement_type = {m} }}"]
        for n in range(1, cfg.ORG_SLOT_N + 1):
            lines += [f"\t\t{'if' if n == 1 else 'else_if'} = {{", "\t\t\tlimit = {",
                      f"\t\t\t\towner ?= {{ var:te_pa_mai{n}_type ?= {num} }}",
                      f"\t\t\t\t{people} ?= {{ this = prev.owner.var:te_pa_mai{n}_who }}", "\t\t\t}",
                      f"\t\t\tset_variable = {{ name = te_pa_org_slot value = {n} }}", "\t\t}"]
        lines.append("\t}")
    lines.append("}")
    out.append(_block(lines))

    lines = _comment(
        "Scope: a political movement, a movement actor (te_pa_ma_attach after a restore; te_pa_resume's movement walk), "
        "with scope:te_pa_home its country holding te_pa_ma_gap, the months the record waited. Each month stamp the "
        "record keeps (private_actors_config.MA_MONTH_STAMPS) moves on by them, so a wait or a deadline holds as if "
        "no time had passed; nothing while the record holds none, or the country no gap.")
    lines += ["te_pa_gen_ma_stamps_shift = {", *_stamps_shift_lines(cfg.MA_MONTH_STAMPS), "}"]
    out.append(_block(lines))

    lines = _comment(
        "Scope: a container actor (te_pa_ca_resume, after te_pa_gen_ma_stamps_shift), with scope:te_pa_home its "
        "country holding te_pa_ma_gap, the months the rule was off. Each month stamp a container actor's type keeps of "
        "its own (private_actors_config.CA_MONTH_STAMPS: its grants' and its own module's) moves on by them, as the "
        "shared ones do; nothing while the actor holds none, or the country no gap.")
    lines += ["te_pa_gen_ca_stamps_shift = {"]
    lines += _stamps_shift_lines(cfg.CA_MONTH_STAMPS) or ["\t# none yet: no container type keeps a stamp of its own"]
    lines.append("}")
    out.append(_block(lines))
    return "\n".join(out)


def _stamps_shift_lines(stamps) -> list:
    """Each stamp moved on by the country's te_pa_ma_gap, where the actor holds it and the country a gap."""
    lines = []
    for f in stamps:
        lines += ["\tif = {", "\t\tlimit = {", f"\t\t\thas_variable = {f}",
                  "\t\t\tscope:te_pa_home = { has_variable = te_pa_ma_gap }", "\t\t}",
                  f"\t\tchange_variable = {{ name = {f} add = scope:te_pa_home.var:te_pa_ma_gap }}", "\t}"]
    return lines


def render_ma_host_values(plan: Plan) -> str:
    """How many of the lasting fields a movement actor's record holds (the ma_mirror_round_trip self-check)."""
    lines = _comment(
        "Scope: a political movement. How many of the lasting fields (private_actors_config.MA_MIRROR_FIELDS) it holds: "
        "the ma_mirror_round_trip self-check counts them at the suspend it arms and again at the attach that restores "
        "the record (te_pa_ma_effects.txt).")
    lines += ["te_pa_gen_ma_fields_set = {", "\tvalue = 0",
              *(f"\tif = {{ limit = {{ has_variable = {f} }} add = 1 }}" for f in cfg.MA_MIRROR_FIELDS), "}"]
    return _block(lines)


# ---------------------------------------------------------------------------
# Organizations (docs/superpowers/specs/2026-12-01-pa-organizations-design.md, slice A1a)
# ---------------------------------------------------------------------------

ORG_TEMPLATES = ("adj", "adj_short", "short", "who")
# The organizations' generated names (te_pa_generated_l_english.yml; organize_loc files them by these prefixes): a name's
# part, one key a part (te_pa_oname_<n>, its number in private_actors_config.ORG_NAME_PARTS), and a type's short name
# for the templates that splice one (te_pa_oshort_<type>).
ORG_NAME_PREFIX = "te_pa_oname_"
ORG_SHORT_PREFIX = "te_pa_oshort_"
# Slice C: the archetype whose parts name its people or cause ([Who] <part>, the template "who") and take no country's
# adjective; the widgets that put the adjective before the other archetypes' names leave it out for the row's
# archetype number (te_pa_r_oarch) of this one (te_pa_org_page_name; test_pa_org_names.py).
ORG_NO_ADJ_ARCH = "national"
# The [Who] keys (all under ORG_NAME_PREFIX, so organize_loc files them with the parts): a cause's word by type
# (te_pa_oname_who_<type>); the people read off a row's or a ledger line's display copy, a culture's name or a
# faith's (te_pa_oname_who_<r|l><c|r>); a petition's organization named by its movement, whose people no route
# reaches (te_pa_oname_pt_who).
ORG_WHO_PREFIX = ORG_NAME_PREFIX + "who_"
ORG_WHO_READS = {("r", "culture"): "[ScriptContainer.MakeScope.Var('te_pa_r_who').GetCulture.GetNameNoFormatting]",
                 ("r", "religion"): "[ScriptContainer.MakeScope.Var('te_pa_r_who').GetReligion.GetNameNoFormatting]",
                 ("l", "culture"): "[ScriptContainer.MakeScope.Var('te_pa_l_who').GetCulture.GetNameNoFormatting]",
                 ("l", "religion"): "[ScriptContainer.MakeScope.Var('te_pa_l_who').GetReligion.GetNameNoFormatting]"}
# The same people staged on the country for a notice or an event (te_pa_org_ev_stage), read by te_pa_org_name_cn.
# Read as ROOT, the country the entry is called on: an event calls it as ROOT.GetCountry.GetCustom and a notice as
# GetPlayer.GetCustom, and text a custom loc picks reads a data context (Country.) only when the call is made directly
# on it, so Country. drew blank here; ROOT is vanilla's form in such text (coup_je_reason_text_1's ROOT.Var; #2393,
# GUI guide, "Text a Custom Localization Picks Reads a Data Context Only When Called Directly on It").
ORG_WHO_COUNTRY_READS = {"culture": "[ROOT.Var('te_pa_l_who').GetCulture.GetNameNoFormatting]",
                         "religion": "[ROOT.Var('te_pa_l_who').GetReligion.GetNameNoFormatting]"}


def org_who_kind(plan: Plan, movement: str) -> str:
    """How a National type's [Who] reads (§ 21.10): "culture" or "religion", its people's name, for a type whose
    definition picks one for each movement (Plan.ma_people), unless ORG_WHO_BY_NAME names it; "name" otherwise, its
    cause's word (org_who_text)."""
    if movement in cfg.ORG_WHO_BY_NAME:
        return "name"
    return (plan.ma_people or {}).get(movement, "name")


def org_who_text(plan: Plan, movement: str) -> str | None:
    """A cause's word for [Who]: ORG_WHO_NAMES's, else the type's own short name as a splice where vanilla or the mod
    has one with no script in it, else ORG_SHORT_NAMES's; None with none."""
    if movement in cfg.ORG_WHO_NAMES:
        return cfg.ORG_WHO_NAMES[movement]
    own = plan.loc(f"{movement}_short") if plan.loc else None
    if own and "[" not in own:
        return f"${movement}_short$"
    return cfg.ORG_SHORT_NAMES.get(movement)


def org_who_types(plan: Plan, kind: str) -> list:
    """The built National types whose [Who] reads as kind ("culture", "religion" or "name"), in ORG_BUILT's order."""
    return [m for m in cfg.ORG_BUILT
            if org_kind(m)[0] == ORG_NO_ADJ_ARCH and m in plan.movements and org_who_kind(plan, m) == kind]


def org_archetype_by_rule(plan: Plan, movement: str):
    """The mapping's rule (§ 7.1): (archetype, flavor) from the type's category and its own ideology, or None for the
    state church. A type the rule does not map as the design does is an exception (ORG_ARCHETYPE_EXCEPTIONS)."""
    category, ideology, state_religion = plan.movement_rows[movement]
    if category in ("movement_category_cultural", "movement_category_pan_national"):
        return ("national", None)
    if category == "movement_category_religious":
        if ideology in cfg.ORG_RULE_FAITH:
            return ("national", "faith")
        return None if state_religion else ("national", None)
    if category == "movement_category_cultural_majority":
        return ("vanguard", "paramilitary")
    if category == "movement_category_ideological":
        if ideology == "ideology_labor_movement":
            return ("union", None)
        if ideology in cfg.ORG_RULE_REVOLUTIONARY:
            return ("vanguard", "vanguard")
        if ideology in cfg.ORG_RULE_RIGHT:
            return ("vanguard", "paramilitary")
        return ("reform", None)
    raise ValueError(f"{movement}: the organizations' rule maps no category {category}")


def org_check(plan: Plan) -> None:
    """The organizations' tables against the movement types the generator knows (§ 18 A1's tests, enforced here too,
    so a mod update that adds a type stops the generator until the type is mapped)."""
    known, mapped = set(plan.movements), set(cfg.ORG_ARCHETYPE)
    if known - mapped:
        raise ValueError(f"ORG_ARCHETYPE maps no archetype for {sorted(known - mapped)} (§ 7.1: every type mapped)")
    # A type the table names that the tree lacks (a test's tree without the mod's own movement types) is left out of
    # what is written; test_pa_org.py holds the table to the real tree's types both ways.
    for m, row in cfg.ORG_ARCHETYPE.items():
        if m not in known:
            continue
        if row is not None and (row[0] not in cfg.ORG_ARCHETYPE_N or (row[1] is not None and row[1] not in cfg.ORG_FLAVOR_N)):
            raise ValueError(f"ORG_ARCHETYPE maps {m} to {row}, no archetype and flavor of § 7.2")
        by_rule = org_archetype_by_rule(plan, m)
        if (row != by_rule) != (m in cfg.ORG_ARCHETYPE_EXCEPTIONS):
            raise ValueError(f"{m}: ORG_ARCHETYPE {row}, the rule {by_rule}; an exception must differ from the rule and "
                             "carry its reason in ORG_ARCHETYPE_EXCEPTIONS, and only an exception may")
        if m in cfg.ORG_ARCHETYPE_NOTED and row != by_rule:
            raise ValueError(f"{m} is noted as kept on the rule, but ORG_ARCHETYPE maps it otherwise")
    with_org = {m for m, row in cfg.ORG_ARCHETYPE.items() if row is not None}
    if set(cfg.ORG_BASE) != with_org:
        raise ValueError(f"ORG_BASE and the mapped types differ: {sorted(set(cfg.ORG_BASE) ^ with_org)}")
    kinds = {row for row in cfg.ORG_ARCHETYPE.values() if row is not None}
    if kinds - set(cfg.ORG_LINES):
        raise ValueError(f"ORG_LINES has no lines for {sorted(kinds - set(cfg.ORG_LINES), key=str)}")
    for m in cfg.ORG_BUILT:
        if m not in with_org:
            raise ValueError(f"ORG_BUILT names {m}, which has no organization")
        if m not in ma_debug_hosted(plan):
            raise ValueError(f"ORG_BUILT names {m}, which the movement host cannot hold")
        # The widgets put the country's adjective before the part's key (te_pa_org_page_name):
        # custom loc cannot read it (org_part_text). They leave it out for the National organization alone, whose
        # parts name their people or cause instead ("who", slice C: the widgets test the row's archetype,
        # te_pa_r_oarch, against ORG_NO_ADJ_ARCH's number), so a built kind's parts all take the adjective, or all
        # are the National's "who"; a part of another template needs the widgets to choose first.
        templates = {p.template for _n, p in org_parts(org_kind(m), False) + org_parts(org_kind(m), True)}
        allowed = {"who"} if org_kind(m)[0] == ORG_NO_ADJ_ARCH else {"adj", "adj_short"}
        if templates - allowed:
            raise ValueError(f"ORG_BUILT names {m}, whose parts have the templates {sorted(templates)}: the widgets "
                             f"read {sorted(allowed)} for its archetype (the country's adjective before every part "
                             f"but the {ORG_NO_ADJ_ARCH} organization's)")
        if org_kind(m)[0] == ORG_NO_ADJ_ARCH and org_who_kind(plan, m) == "name" and not org_who_text(plan, m):
            raise ValueError(f"ORG_BUILT names {m}, a National type named by its cause, with no word for [Who]: "
                             "vanilla's short name, ORG_SHORT_NAMES or ORG_WHO_NAMES")
    for name in ("ORG_CIVILIAN_VIOLENCE", "ORG_REGICIDE"):
        if set(getattr(cfg, name)) - with_org:
            raise ValueError(f"{name} names {sorted(set(getattr(cfg, name)) - with_org)}, which have no organization")
    # ORG_VOICE_IDEOLOGY against the tree's ideologies: test_pa_org.py (a test's tree lacks the mod's own).
    for n, part in enumerate(cfg.ORG_NAME_PARTS, 1):
        if part.archetype not in cfg.ORG_ARCHETYPE_N or part.template not in ORG_TEMPLATES \
                or (part.flavor is not None and part.flavor not in cfg.ORG_FLAVOR_N):
            raise ValueError(f"ORG_NAME_PARTS {n} ({part.text}): no archetype, flavor or template the design has")
        if (part.template == "who") != (part.archetype == ORG_NO_ADJ_ARCH):
            raise ValueError(f"ORG_NAME_PARTS {n} ({part.text}): the template \"who\" is the {ORG_NO_ADJ_ARCH} "
                             "organization's, and its alone (§ 12.2)")
    for name in ("ORG_WHO_BY_NAME", "ORG_WHO_NAMES"):
        stray = {m for m in getattr(cfg, name) if (cfg.ORG_ARCHETYPE.get(m) or (None,))[0] != ORG_NO_ADJ_ARCH}
        if stray:
            raise ValueError(f"{name} names {sorted(stray)}, which have no National organization")


def org_kind(movement: str) -> tuple:
    """A mapped type's (archetype, flavor)."""
    return cfg.ORG_ARCHETYPE[movement]


def org_built_kinds() -> list:
    """The (archetype, flavor) of every built type, in a stable order: the kinds whose names the generator writes."""
    seen = []
    for m in cfg.ORG_BUILT:
        if org_kind(m) not in seen:
            seen.append(org_kind(m))
    return seen


def org_parts(kind: tuple, wing: bool) -> list:
    """(number, part) of the name parts that serve a kind, the organization's or its armed wing's."""
    return [(n, p) for n, p in enumerate(cfg.ORG_NAME_PARTS, 1)
            if (p.archetype, p.flavor) == kind and p.wing == wing]


def _org_types_test(types) -> str:
    types = sorted(types)
    if len(types) == 1:
        return f"is_political_movement_type = {types[0]}"
    return "OR = { " + " ".join(f"is_political_movement_type = {m}" for m in types) + " }"


def _org_kind_test(kind: tuple) -> str:
    """The trigger that singles out a kind's organizations. An archetype's unflavored kind beside a flavored one of the
    same archetype (the National organization beside its Faith flavor, slice E) tests flavor 0 too, so a chain that
    tests the unflavored kind first does not take the flavored kind's organizations."""
    arch, flavor = kind
    test = f"te_pa_gen_org_arch = {cfg.ORG_ARCHETYPE_N[arch]}"
    if flavor:
        return test + f" te_pa_gen_org_flavor = {cfg.ORG_FLAVOR_N[flavor]}"
    if any(row is not None and row[0] == arch and row[1] is not None for row in cfg.ORG_ARCHETYPE.values()):
        return test + " te_pa_gen_org_flavor = 0"
    return test


def render_org_values(plan: Plan) -> str:
    """The organizations' generated values (§ 7, § 8.1, § 8.3): archetype, flavor, base militancy, the lines, the
    flavors' holdings' stages, and the voice's ideology."""
    org_check(plan)
    mapped = {m: row for m, row in cfg.ORG_ARCHETYPE.items() if row is not None and m in plan.movements}
    out = []
    lines = _comment(
        "Scope: a political movement. Its organization's archetype (the organizations design § 7.2, "
        "private_actors_config.ORG_ARCHETYPE_N): 1 the Union, 2 the Vanguard or paramilitary, 3 the National "
        "organization, 4 the Reform league; 0 for a type with no organization (the state church's). Read live from "
        "the type, never stored (§ 6.2), so a mod update that remaps a type remaps its organization.")
    lines += ["te_pa_gen_org_arch = {", "\tvalue = 0"]
    for n, (arch, number) in enumerate(cfg.ORG_ARCHETYPE_N.items()):
        types = [m for m, row in mapped.items() if row[0] == arch]
        lines.append(f"\t{'if' if n == 0 else 'else_if'} = {{ limit = {{ {_org_types_test(types)} }} value = {number} }}")
    out.append(_block(lines + ["}"]))
    lines = _comment(
        "Scope: a political movement. Whom its organization speaks for (the organizations design § 21.10, slice C): 1 "
        "a people, its movement's own culture (a type whose definition picks a culture for each movement); 2 a faith, "
        "its movement's own religion (one that picks a religion); 0 a cause (every other type: the pan-national types, "
        "the Cossacks and every ideological type). A National organization's states and its name's [Who] follow it. "
        "Read off the parsed types (Plan.ma_people), never a hand list.")
    lines += ["te_pa_gen_org_people = {", "\tvalue = 0"]
    for n, (kind, number) in enumerate((("culture", 1), ("religion", 2))):
        types = sorted(m for m, k in (plan.ma_people or {}).items() if k == kind)
        if types:
            lines.append(f"\t{'if' if n == 0 else 'else_if'} = {{ limit = {{ {_org_types_test(types)} }} "
                         f"value = {number} }}")
    out.append(_block(lines + ["}"]))
    lines = _comment(
        "Scope: a political movement. 1 where its organization is the imperial side on the Colonial Empire's bar (the "
        "colonial hooks, te_pa_ce_effects.txt): its type's own ideologies or its leaders' approve a colonial law "
        "(private_actors_config.CE_IMPERIAL_LAWS; Plan.ce_imperial), else 0.")
    lines += ["te_pa_gen_org_imperial = {", "\tvalue = 0"]
    if plan.ce_imperial:
        lines.append(f"\tif = {{ limit = {{ {_org_types_test(list(plan.ce_imperial))} }} value = 1 }}")
    out.append(_block(lines + ["}"]))
    lines = _comment(
        "Scope: a political movement. The flavor of its organization (§ 7.2, § 7.5, ORG_FLAVOR_N): 1 the Vanguard, 2 "
        "the Paramilitary, 3 the Legitimist (the Vanguard or paramilitary's), 4 the Faith (the National "
        "organization's, slice E); 0 for an archetype's unflavored kind.")
    lines += ["te_pa_gen_org_flavor = {", "\tvalue = 0"]
    written = 0
    for flavor, number in cfg.ORG_FLAVOR_N.items():
        types = [m for m, row in mapped.items() if row[1] == flavor]
        if not types:
            continue
        lines.append(f"\t{'if' if written == 0 else 'else_if'} = {{ limit = {{ {_org_types_test(types)} }} "
                     f"value = {number} }}")
        written += 1
    out.append(_block(lines + ["}"]))
    lines = _comment(
        "Scope: a political movement. Militancy's base term by type (§ 8.1, ORG_BASE: the owner's change of "
        "2026-12-01, a lean by ideology within 10 points of its flavor's one figure); 0 for a type with no "
        "organization.")
    lines += ["te_pa_gen_org_base = {", "\tvalue = 0"]
    by_base: dict = {}
    for m in sorted(mapped):
        by_base.setdefault(cfg.ORG_BASE[m], []).append(m)
    for n, (base, types) in enumerate(sorted(by_base.items(), reverse=True)):
        lines.append(f"\t{'if' if n == 0 else 'else_if'} = {{ limit = {{ {_org_types_test(types)} }} value = {base} }}")
    out.append(_block(lines + ["}"]))
    for stage, name in ((2, "Militant"), (3, "Underground"), (4, "Armed")):
        lines = _comment(
            f"Scope: a political movement, an organization. The militancy at which it reaches {name} (§ 8.3, "
            "ORG_LINES by archetype and flavor); 0 for a type with no organization.")
        lines += [f"te_pa_gen_org_line_{stage} = {{", "\tvalue = 0"]
        for n, (kind, figures) in enumerate(cfg.ORG_LINES.items()):
            lines.append(f"\t{'if' if n == 0 else 'else_if'} = {{ limit = {{ {_org_kind_test(kind)} }} "
                         f"value = {figures[stage - 2]} }}")
        out.append(_block(lines + ["}"]))
    for field, what in (("cell_from", "its secret network (cell) opens"), ("arm_from", "its armed wing (arm) opens")):
        default = getattr(cfg.ORG_FLAVOR_DEFAULT, field)
        lines = _comment(
            f"Scope: a political movement, an organization. The stage from which {what} (§ 6.3, § 7.2: "
            f"private_actors_config.ORG_FLAVOR's columns; {default} for an archetype with no flavor).")
        lines += [f"te_pa_gen_org_{field} = {{", f"\tvalue = {default}"]
        for flavor, cols in cfg.ORG_FLAVOR.items():
            if getattr(cols, field) != default:
                lines.append(f"\tif = {{ limit = {{ te_pa_gen_org_flavor = {cfg.ORG_FLAVOR_N[flavor]} }} "
                             f"value = {getattr(cols, field)} }}")
        out.append(_block(lines + ["}"]))
    lines = _comment(
        "Scope: a political movement, an organization at its quarter, its voice in var:te_pa_exec (§ 8.1, the owner's "
        "change of 2026-12-01: \"perhaps different ideologies get a minor boost to militancy\"). Militancy's voice "
        "term: the voice's character ideology from ORG_VOICE_IDEOLOGY, +5 to -5, the largest in size tested first; 0 "
        "with no voice or one of no listed ideology.")
    lines += ["te_pa_gen_org_voice_ideo = {", "\tvalue = 0", "\tvar:te_pa_exec ?= {"]
    ranked = sorted(((i, p) for i, p in cfg.ORG_VOICE_IDEOLOGY.items() if not plan.ideologies or i in plan.ideologies),
                    key=lambda kv: (-abs(kv[1]), -kv[1], kv[0]))
    for n, (ideology, points) in enumerate(ranked):
        lines.append(f"\t\t{'if' if n == 0 else 'else_if'} = {{ limit = {{ has_ideology = ideology:{ideology} }} "
                     f"add = {points} }}")
    out.append(_block(lines + ["\t}", "}"]))
    return "\n".join(out)


def render_org_triggers(plan: Plan) -> str:
    """Which types run the organizations' logic (§ 21.3) and whose armed wing marches in the open (§ 7.2)."""
    org_check(plan)
    lines = _comment(
        "Scope: a political movement. Its type runs the organizations' logic (the organizations design § 21.3, "
        "private_actors_config.ORG_BUILT, which grows a slice at a time): a hosted movement of another type is a bare "
        "movement actor, with no militancy, stage, holding or name.")
    lines += ["te_pa_gen_org_built = {", f"\t{_org_types_test(cfg.ORG_BUILT)}", "}"]
    out = [_block(lines)]
    lines = _comment(
        "Scope: a country, a revolution's uprising. The movement type that rose (var:te_cw_type, the civil-war layer's "
        "te_civil_war_record_type) runs the organizations' logic (ORG_BUILT), so its win can make an organization take "
        "power: the org_took_power self-check is armed only for such a win.")
    tests = [f"var:te_cw_type ?= movement_type:{m}" for m in sorted(cfg.ORG_BUILT)]
    lines += ["te_pa_gen_org_built_cw_type = {",
              *([f"\t{tests[0]}"] if len(tests) == 1 else ["\tOR = {", *(f"\t\t{t}" for t in tests), "\t}"]), "}"]
    out.append(_block(lines))
    lines = _comment(
        "Scope: a political movement, an organization. Its armed wing marches in the open (§ 7.2, ORG_FLAVOR's "
        "arm_open: the Paramilitary's militia), so it is never a secret holding.")
    opened = [cfg.ORG_FLAVOR_N[f] for f, cols in cfg.ORG_FLAVOR.items() if cols.arm_open]
    lines += ["te_pa_gen_org_arm_open = {"]
    lines += ([f"\tte_pa_gen_org_flavor = {opened[0]}"] if len(opened) == 1
              else ["\tOR = {", *(f"\t\tte_pa_gen_org_flavor = {n}" for n in opened), "\t}"])
    out.append(_block(lines + ["}"]))
    lines = _comment(
        "Scope: a political movement, an organization. Its type may aim, rarely, at the head of state or the heir (the "
        "organizations design § 10.10, private_actors_config.ORG_REGICIDE): the anarchist and nihilist Vanguard "
        "flavor, every Legitimist, every National organization (slice C) and the pan-religious one (slice E).")
    present = [m for m in cfg.ORG_REGICIDE if m in plan.movements]
    lines += ["te_pa_gen_org_regicide = {", f"\t{_org_types_test(present)}", "}"]
    out.append(_block(lines))
    lines = _comment(
        "Scope: a political movement, an organization. Its type carries violence against civilians at Armed (the "
        "organizations design § 13.3, private_actors_config.ORG_CIVILIAN_VIOLENCE, slice B2): the Paramilitary "
        "flavor's types whose program is a hierarchy of peoples.")
    present = [m for m in cfg.ORG_CIVILIAN_VIOLENCE if m in plan.movements]
    lines += ["te_pa_gen_org_civilian = {", f"\t{_org_types_test(present)}", "}"]
    out.append(_block(lines))
    return "\n".join(out)


def _org_year_trigger(part) -> str:
    tests = []
    if part.from_year:
        tests.append(f"game_date >= {part.from_year}.1.1")
    if part.to_year:
        tests.append(f"game_date < {part.to_year}.1.1")
    return f"trigger = {{ {' '.join(tests)} }} " if tests else ""


def render_org_name_effects(plan: Plan) -> str:
    """The name's draws (§ 12.2, § 21.13): the part at founding and the armed wing's at first arms, each an index into
    ORG_NAME_PARTS, for the kinds of the built types."""
    org_check(plan)
    out = []
    for field, wing, what in (("te_pa_org_name", False, "at its founding (te_pa_org_found)"),
                              ("te_pa_org_wing", True, "the first time it reaches Armed (te_pa_org_stage_set)")):
        name = "te_pa_gen_org_wing_draw" if wing else "te_pa_gen_org_name_draw"
        lines = _comment(
            f"Scope: a political movement, an organization, {what}. Its {'armed wing' if wing else 'name'}'s part, "
            f"drawn once and kept ({field}: its number in private_actors_config.ORG_NAME_PARTS), among its kind's "
            "parts open in the year (each as likely as another). Written for the kinds of ORG_BUILT's types alone.")
        lines += [f"{name} = {{"]
        for n, kind in enumerate(org_built_kinds()):
            lines += [f"\t{'if' if n == 0 else 'else_if'} = {{", f"\t\tlimit = {{ {_org_kind_test(kind)} }}",
                      "\t\trandom_list = {"]
            for number, part in org_parts(kind, wing):
                lines.append(f"\t\t\t1 = {{ {_org_year_trigger(part)}set_variable = {{ name = {field} value = {number} }} }}"
                             f"  # {part.text}")
            lines += ["\t\t}", "\t}"]
        out.append(_block(lines + ["}"]))
    return "\n".join(out)


def org_part_text(plan: Plan, part) -> str:
    """A part's name as its key reads (§ 12.2): the part, after the type's short name through the container's custom
    loc (te_pa_org_short_c) where the template has one, or after its people or cause (te_pa_org_who_c) for the National
    organization's "who". Never the country's adjective: these keys are reached through custom loc (te_pa_org_name_c),
    whose text sees only the ScriptContainer it is called on, not the widget's Country (gui_modding_guide.md, "Text a
    Custom Localization Picks Reads a Data Context Only When Called Directly on It"). A widget that shows the whole name puts
    [Country.GetAdjectiveNoFormatting] before it in its own key (te_pa_org_page_name), but not for the National
    organization (ORG_NO_ADJ_ARCH); a ledger line names it with the article alone (te_pa_ma_ledger_row_org)."""
    short = "[ScriptContainer.GetCustom('te_pa_org_short_c')]"
    return {"adj": part.text, "adj_short": f"{short} {part.text}", "short": f"{short} {part.text}",
            "who": f"[ScriptContainer.GetCustom('te_pa_org_who_c')] {part.text}"}[part.template]


def org_needs_short() -> list:
    """The built types whose kind has a part that splices the type's short name."""
    return [m for m in cfg.ORG_BUILT
            if any(p.template in ("adj_short", "short") for _n, p in org_parts(org_kind(m), False) + org_parts(org_kind(m), True))]


def org_flat_key(n: int, plan: Plan, movement: str) -> str:
    """Slice B1: the key of part n's name with movement's short name already spliced (te_pa_oname_f_<n>_<type number>),
    for a custom loc whose text sees no script container: a country's (a notice's or an event's,
    te_pa_org_name_cn) or a ledger line's other organization (te_pa_org_tname_c, which reads other fields than the
    short name's te_pa_l_mvn). Slice C: a National part of a type named by its cause, its word spliced the same way."""
    return f"{ORG_NAME_PREFIX}f_{n}_{plan.movement_index(movement)}"


@dataclass(frozen=True)
class OrgFlatPart:
    """One name of a part for a custom loc that reaches no script container (org_flat_parts). ``types``: the (type,
    number) pairs it names, None for a part every type of its kind shares ("adj"); ``text``: the key's text where this
    module writes it here (None: the part's own key, te_pa_oname_<n>); ``staged``: it reads the people a notice staged
    on the country (te_pa_l_who, te_pa_org_ev_stage), so only te_pa_org_name_cn, which reads the staged name, uses it."""
    n: int
    part: object
    key: str
    types: tuple | None
    text: str | None = None
    staged: bool = False


def org_flat_parts(plan: Plan, wing: bool = False) -> list:
    """Every built kind's part as a custom loc with no script container names it: an "adj" part's own key, for any
    type; an "adj_short" part once a built type of its kind, its short name spliced (org_flat_key); a National ("who")
    part once a type named by its cause, its word spliced, and once for the culture types and once for the religion
    types, reading the people staged on the country (staged)."""
    out = []
    for kind in org_built_kinds():
        typed = [(m, plan.movement_index(m)) for m in cfg.ORG_BUILT if org_kind(m) == kind and m in plan.movements]
        for n, part in org_parts(kind, wing):
            if part.template == "adj_short":
                for m, i in typed:
                    out.append(OrgFlatPart(n, part, org_flat_key(n, plan, m), ((m, i),),
                                           f"${ORG_SHORT_PREFIX}{m}$ {part.text}"))
            elif part.template == "who":
                for m, i in typed:
                    if org_who_kind(plan, m) == "name":
                        out.append(OrgFlatPart(n, part, org_flat_key(n, plan, m), ((m, i),),
                                               f"${ORG_WHO_PREFIX}{m}$ {part.text}"))
                for people, letter in (("culture", "c"), ("religion", "r")):
                    pairs = tuple((m, i) for m, i in typed if org_who_kind(plan, m) == people)
                    if pairs:
                        out.append(OrgFlatPart(n, part, f"{ORG_NAME_PREFIX}f{letter}_{n}", pairs,
                                               f"{ORG_WHO_COUNTRY_READS[people]} {part.text}", staged=True))
            else:
                out.append(OrgFlatPart(n, part, f"{ORG_NAME_PREFIX}{n}", None))
    return out


def _org_or(tests: list) -> str:
    return tests[0] if len(tests) == 1 else "OR = { " + " ".join(tests) + " }"


def org_loc_entries(plan: Plan) -> dict:
    """The organizations' generated loc: each built kind's parts, the built types' short names where a part splices
    one (§ 21.13: $movement_<type>_short$ where vanilla has one, ORG_SHORT_NAMES where it has none), and the National
    organization's [Who] (§ 12.2, § 21.10): a cause's word by type, the people read off a row's or a ledger line's
    display copy, and a petition's organization named by its movement."""
    entries = {}
    for kind in org_built_kinds():
        for wing in (False, True):
            for n, part in org_parts(kind, wing):
                entries[f"{ORG_NAME_PREFIX}{n}"] = f'0 "{org_part_text(plan, part)}"'
    for m in org_needs_short():
        own = plan.loc(f"{m}_short") if plan.loc else None
        entries[f"{ORG_SHORT_PREFIX}{m}"] = (f'0 "${m}_short$"' if own and "[" not in own
                                             else f'0 "{cfg.ORG_SHORT_NAMES[m]}"')
    for m in org_who_types(plan, "name"):
        entries[f"{ORG_WHO_PREFIX}{m}"] = f'0 "{org_who_text(plan, m)}"'
    for (holder, people), read in ORG_WHO_READS.items():
        if org_who_types(plan, people):
            entries[f"{ORG_WHO_PREFIX}{holder}{people[0]}"] = f'0 "{read}"'
    if org_who_types(plan, "culture") or org_who_types(plan, "religion"):
        # a petition's alerts read the country's petition (te_pa_move_org), whose movement's people no route reaches:
        # the country's one staged copy (te_pa_l_who) is a notice's, which a later notice writes over while the alert
        # lasts, and a movement read out of a variable gives its name and nothing further (gui_modding_guide.md, "A
        # Movement Read Out of a Variable Is Const"); read as ROOT, the country the alerts call the entry on
        # (GetPlayer.GetCustom), as ORG_WHO_COUNTRY_READS
        entries[f"{ORG_WHO_PREFIX}pt"] = \
            "0 \"[ROOT.Var('te_pa_move_org').GetPoliticalMovement.GetNameNoFormatting]'s organization\""
        # the law pledges' journal entries, read as ROOT too (the entry's country): the organization a slot tracks
        for n in range(1, cfg.PLEDGE_JE_SLOTS + 1):
            entries[f"{ORG_WHO_PREFIX}pje{n}"] = \
                f"0 \"[ROOT.Var('te_pa_pje_{n}').GetPoliticalMovement.GetNameNoFormatting]'s organization\""
    for flat in org_flat_parts(plan):
        if flat.text is not None:
            entries[flat.key] = f'0 "{flat.text}"'
    return entries


def render_org_custom_loc(plan: Plan) -> str:
    """The containers' custom loc that picks a name's part (te_pa_org_name_c, te_pa_org_wing_c) by the number a row
    (te_pa_r_oname, te_pa_r_owing) or a ledger entry (te_pa_l_oname, te_pa_l_owing) carries, a type's short name
    (te_pa_org_short_c) by its movement number (te_pa_r_mvn, te_pa_l_mvn), and slice C's [Who] (te_pa_org_who_c)."""
    org_check(plan)
    out = []
    for name, wing, row, entry in (("te_pa_org_name_c", False, "te_pa_r_oname", "te_pa_l_oname"),
                                   ("te_pa_org_wing_c", True, "te_pa_r_owing", "te_pa_l_owing")):
        lines = [f"# An organization's {'armed wing' if wing else 'name'} from its part's number on a row (var:{row}) or a "
                 f"ledger entry (var:{entry}): one key a part of the built kinds (gen_private_actors.org_loc_entries).",
                 f"{name} = {{", "\ttype = container", "\trandom_valid = no"]
        for kind in org_built_kinds():
            for n, _part in org_parts(kind, wing):
                lines += ["\ttext = {", f"\t\ttrigger = {{ OR = {{ var:{row} ?= {n} var:{entry} ?= {n} }} }}",
                          f"\t\tlocalization_key = {ORG_NAME_PREFIX}{n}", "\t}"]
        lines += ["\ttext = {", "\t\tlocalization_key = te_pa_org_name_none", "\t}", "}"]
        out.append(_block(lines))
    # Organizations A2b (the owner, 2026-12-02: the notices name the organization by its own name): the name's part on
    # the country, for a notice's or an event's text, which reads it with the article and no adjective ("the Union of
    # Trades"): staged from the organization (te_pa_org_name_stage, te_pa_org_ev_stage), or read through the country's
    # petition (var:te_pa_move_org, the petition's alerts, which show at any time).
    # Slice B1: a part that splices its type's short name ("adj_short") is named by its flat key, its short name spliced
    # (org_flat_parts), since a country's custom loc reaches no script container's te_pa_org_short_c; the type comes
    # from the staged number (te_pa_org_mvn_stage) or the petition's movement.
    # Slice C: a National part by its flat key too: a cause's word spliced, or its people's name read off the country's
    # staged copy (te_pa_l_who, staged with the name), which only the notice's entry reads; the petition's names a
    # culture's or a faith's organization by its movement (te_pa_oname_who_pt).
    # The law pledges' journal entries (te_pa_pledge_je_effects.txt) name the organization a slot tracks the way the
    # petition's alerts do, through the variable that holds it (te_pa_pje_<N>), one key a slot.
    def _held(var: str):
        return (f"var:{var} ?= {{{{ var:te_pa_org_name ?= {{n}} }}}}",
                lambda n, pairs: f"var:{var} ?= {{ var:te_pa_org_name ?= {n} "
                                 + _org_or([f"is_political_movement_type = {m}" for m, _i in pairs]) + " }")
    held = [("te_pa_org_pt_name_cn", "te_pa_move_org", "pt",
             "the organization whose petition the country holds (te_pa_move_org)")]
    held += [(f"te_pa_pje_oname_{n}", f"te_pa_pje_{n}", f"pje{n}",
              f"the organization the law pledge's journal entry in slot {n} tracks (te_pa_pje_{n})")
             for n in range(1, cfg.PLEDGE_JE_SLOTS + 1)]
    for name, cond, typed, what, staged, var, who in (
            ("te_pa_org_name_cn", "var:te_pa_org_name_stage ?= {n}",
             lambda n, pairs: f"var:te_pa_org_name_stage ?= {n} "
                              + _org_or([f"var:te_pa_org_mvn_stage ?= {i}" for _m, i in pairs]),
             "staged on the country for a notice or an event (te_pa_org_name_stage)", True, None, None),
            *((key, *_held(var), what, False, var, who) for key, var, who, what in held)):
        lines = [f"# An organization's name, {what}.", f"{name} = {{", "\ttype = country", "\trandom_valid = no"]
        if not staged:
            people = org_who_types(plan, "culture") + org_who_types(plan, "religion")
            if people:
                lines += ["\ttext = {",
                          f"\t\ttrigger = {{ var:{var} ?= {{ "
                          f"{_org_or([f'is_political_movement_type = {m}' for m in sorted(people)])} }} }}",
                          f"\t\tlocalization_key = {ORG_WHO_PREFIX}{who}", "\t}"]
        for flat in org_flat_parts(plan):
            if flat.staged and not staged:
                continue
            test = cond.format(n=flat.n) if flat.types is None else typed(flat.n, flat.types)
            lines += ["\ttext = {", f"\t\ttrigger = {{ {test} }}", f"\t\tlocalization_key = {flat.key}", "\t}"]
        lines += ["\ttext = {", "\t\tlocalization_key = te_pa_org_name_none", "\t}", "}"]
        out.append(_block(lines))
    # Slice B1: the other organization a ledger line names (a Street Fight's target, an Assassinate's victim's
    # organization): its part's number and its type's number on the entry (te_pa_l_toname, te_pa_l_tmvn), each part by
    # its flat key, since te_pa_org_short_c reads the actor's te_pa_l_mvn. Slice C: no line copies the other
    # organization's people, so a National organization of a people is named only where its cause names it (no verb
    # aims at a National organization: te_pa_orgv_tgt_foe, te_pa_orgv_tgt_voice).
    lines = ["# The other organization a ledger line names, from its part's number (var:te_pa_l_toname) and its type's",
             "# number (var:te_pa_l_tmvn) on the entry (slice B1).",
             "te_pa_org_tname_c = {", "\ttype = container", "\trandom_valid = no"]
    for flat in org_flat_parts(plan):
        if flat.staged:
            continue
        test = f"var:te_pa_l_toname ?= {flat.n}" + ("" if flat.types is None else " " + _org_or(
            [f"var:te_pa_l_tmvn ?= {i}" for _m, i in flat.types]))
        lines += ["\ttext = {", f"\t\ttrigger = {{ {test} }}", f"\t\tlocalization_key = {flat.key}", "\t}"]
    lines += ["\ttext = {", "\t\tlocalization_key = te_pa_org_name_none", "\t}", "}"]
    out.append(_block(lines))
    lines = ["# A type's short name for the names that splice one, by the movement's number on a row (var:te_pa_r_mvn) or",
             "# a ledger entry (var:te_pa_l_mvn), for the built types whose parts splice it (org_needs_short).",
             "te_pa_org_short_c = {", "\ttype = container", "\trandom_valid = no"]
    for m in org_needs_short():
        n = plan.movement_index(m)
        lines += ["\ttext = {", f"\t\ttrigger = {{ OR = {{ var:te_pa_r_mvn ?= {n} var:te_pa_l_mvn ?= {n} }} }}",
                  f"\t\tlocalization_key = {ORG_SHORT_PREFIX}{m}", "\t}"]
    lines += ["\ttext = {", "\t\tlocalization_key = te_pa_empty", "\t}", "}"]
    out.append(_block(lines))
    # F7.2 of the Byzantium play-test feedback (2026-12-07): a militancy term's name (te_pa_org_ml_name_<term>) from its
    # place in ORG_MIL_TERMS, from 1, on a row: the two terms that raise it most (te_pa_r_ml_top1, te_pa_r_ml_top2,
    # written by te_pa_org_row_top_terms, which leaves its kind out), for the page's sentence (te_pa_org_page_why).
    for slot, which in ((1, "largest"), (2, "second largest")):
        lines = [f"# The {which} term raising an organization's militancy, from its place in ORG_MIL_TERMS on a row",
                 f"# (var:te_pa_r_ml_top{slot}, te_pa_org_row_top_terms), for te_pa_org_page_why.",
                 f"te_pa_org_ml_top{slot}_c = {{", "\ttype = container", "\trandom_valid = no"]
        for n, term in enumerate(cfg.ORG_MIL_TERMS, 1):
            if term == "base":
                continue
            lines += ["\ttext = {", f"\t\ttrigger = {{ var:te_pa_r_ml_top{slot} ?= {n} }}",
                      f"\t\tlocalization_key = te_pa_org_ml_name_{term}", "\t}"]
        lines += ["\ttext = {", "\t\tlocalization_key = te_pa_empty", "\t}", "}"]
        out.append(_block(lines))
    if any(org_who_types(plan, kind) for kind in ("culture", "religion", "name")):
        out.append(render_org_who_custom_loc(plan))
    return "\n".join(out)


def render_org_who_custom_loc(plan: Plan) -> str:
    """Slice C (§ 12.2, § 21.10, § 21.13): the National organization's [Who] on a row or a ledger entry, by the type's
    number there (te_pa_r_mvn, te_pa_l_mvn): a cause's word (te_pa_oname_who_<type>), or its people's name read off the
    display copy the row or the entry holds (te_pa_r_who, te_pa_l_who: the movement's own culture or religion, stored
    for the text alone; te_pa_org_row_copy, te_pa_org_ledger_fields), a culture's or a faith's by the type. Nothing
    where the copy is missing, so the part reads alone."""
    lines = ["# The National organization's [Who] (the organizations design § 12.2, § 21.10): a cause's word by the type's",
             "# number on a row (var:te_pa_r_mvn) or a ledger entry (var:te_pa_l_mvn), or its people's name off the copy",
             "# the row or the entry holds (var:te_pa_r_who, var:te_pa_l_who), a culture's or a faith's by the type.",
             "te_pa_org_who_c = {", "\ttype = container", "\trandom_valid = no"]
    for m in org_who_types(plan, "name"):
        i = plan.movement_index(m)
        lines += ["\ttext = {", f"\t\ttrigger = {{ OR = {{ var:te_pa_r_mvn ?= {i} var:te_pa_l_mvn ?= {i} }} }}",
                  f"\t\tlocalization_key = {ORG_WHO_PREFIX}{m}", "\t}"]
    for (holder, people) in ORG_WHO_READS:
        types = org_who_types(plan, people)
        if types:
            numbers = _org_or([f"var:te_pa_{holder}_mvn ?= {plan.movement_index(m)}" for m in types])
            lines += ["\ttext = {", f"\t\ttrigger = {{ has_variable = te_pa_{holder}_who {numbers} }}",
                      f"\t\tlocalization_key = {ORG_WHO_PREFIX}{holder}{people[0]}", "\t}"]
    lines += ["\ttext = {", "\t\tlocalization_key = te_pa_empty", "\t}", "}"]
    return _block(lines)


def org_demand_laws(plan: Plan) -> list:
    """(number, law key, the firms' law table entry or None) of ORG_DEMAND_LAWS, numbered from 1 (§ 21.5). The
    test that every listed law exists is test_pa_org_pt.py's."""
    table = {law.key: law for law in plan.laws}
    return [(n, key, table.get(key)) for n, key in enumerate(cfg.ORG_DEMAND_LAWS, 1)]


def _od_law_keys() -> list:
    """The laws whose group the Demand's bar reads: ORG_DEMAND_LAWS' and the breadth ladders' (a ladder's law may be in
    force without being listed)."""
    keys = list(cfg.ORG_DEMAND_LAWS)
    for rungs in cfg.ORG_DEMAND_LADDERS.values():
        keys += [key for rung in rungs for key in rung if key not in keys]
    return keys


def _od_entry_check() -> None:
    """ORG_DEMAND_ENTRY_EXCLUDES names hosted types, journal entries and Demand laws (slice D)."""
    for movement, (entry, keys) in cfg.ORG_DEMAND_ENTRY_EXCLUDES.items():
        if movement not in cfg.MA_HOSTED:
            raise ValueError(f"ORG_DEMAND_ENTRY_EXCLUDES names {movement}, which is not hosted (MA_HOSTED)")
        if not entry.startswith("je_"):
            raise ValueError(f"ORG_DEMAND_ENTRY_EXCLUDES' entry for {movement}, {entry}, is no journal entry key")
        missing = [k for k in keys if k not in cfg.ORG_DEMAND_LAWS]
        if missing:
            raise ValueError(f"ORG_DEMAND_ENTRY_EXCLUDES' laws for {movement} are not in ORG_DEMAND_LAWS: {missing}")


def _od_entry_test(movement: str, entry: str) -> str:
    return f"is_political_movement_type = {movement} owner = {{ has_journal_entry = {entry} }}"


def _od_entry_bar(key: str) -> str:
    """The limit's terms that leave law KEY out of te_pa_gen_od_best's choice while an entry that settles it runs for a
    type it speaks for (ORG_DEMAND_ENTRY_EXCLUDES); empty for a law no entry settles."""
    return "".join(f" NOT = {{ AND = {{ {_od_entry_test(m, entry)} }} }}"
                   for m, (entry, keys) in sorted(cfg.ORG_DEMAND_ENTRY_EXCLUDES.items()) if key in keys)


def _od_entry_blocks(laws: list) -> list:
    """te_pa_gen_od_entry_on and te_pa_gen_od_entry_barred (slice D, ORG_DEMAND_ENTRY_EXCLUDES)."""
    _od_entry_check()
    number = {key: n for n, key, _law in laws}
    items = sorted(cfg.ORG_DEMAND_ENTRY_EXCLUDES.items())
    on = [f"\t\tAND = {{ {_od_entry_test(m, entry)} }}" for m, (entry, _keys) in items]
    lines = _comment(
        "Scope: a political movement, an organization. A journal entry runs in its country that settles laws of its "
        "type's cause itself (private_actors_config.ORG_DEMAND_ENTRY_EXCLUDES: the Civil Rights entry for the "
        "civil-rights league): its Rally is closed while it runs (te_pa_orgv_can_rally), the entry's bar being that "
        "movement's pull already.")
    lines += ["te_pa_gen_od_entry_on = {", "\tOR = {", *on, "\t}", "}"] if on else \
        ["te_pa_gen_od_entry_on = {", "\talways = no", "}"]
    out = [_block(lines)]
    barred = [f"\t\tAND = {{ {_od_entry_test(m, entry)} OR = {{ "
              + " ".join(f"var:$VAR$ ?= {number[k]}" for k in keys) + " } }"
              for m, (entry, keys) in items]
    lines = _comment(
        "Scope: a political movement, an organization; VAR names a record field holding a Demand's number "
        "(ORG_DEMAND_LAWS). The law is one a journal entry running in its country settles for its type "
        "(ORG_DEMAND_ENTRY_EXCLUDES), so it is not its Demand while the entry runs (te_pa_orgv_turn).")
    lines += ["te_pa_gen_od_entry_barred = {", "\tOR = {", *barred, "\t}", "}"] if barred else \
        ["te_pa_gen_od_entry_barred = {", "\talways = no", "}"]
    out.append(_block(lines))
    return out


def _od_barred_lines(laws: list, groups: dict) -> list:
    """te_pa_gen_od_barred's cases (the review of 2026-12-04, the owner's ruling of that day): a type outside the
    causes table (failing closed), each type's Demand outside its cause's groups (ORG_DEMAND_GROUPS), then each ladder
    law that would not move the country the type's way (ORG_DEMAND_LADDERS)."""
    def numbers(keys) -> str:
        return " ".join(f"var:$VAR$ ?= {n}" for n, key, _law in laws if key in keys)

    def types(movements) -> str:
        tests = " ".join(f"is_political_movement_type = {m}" for m in movements)
        return f"OR = {{ {tests} }}" if len(movements) > 1 else tests

    out = [f"\t\tNOT = {{ {types(sorted(cfg.ORG_DEMAND_GROUPS))} }}"]
    for movement, (allowed, _why) in sorted(cfg.ORG_DEMAND_GROUPS.items()):
        keys = {key for _n, key, _law in laws if groups.get(key) in allowed}
        if not keys:
            # no listed law in its groups: every Demand of the type is barred (never an empty OR)
            out.append(f"\t\tis_political_movement_type = {movement}")
            continue
        out.append(f"\t\tAND = {{ is_political_movement_type = {movement} NOT = {{ OR = {{ {numbers(keys)} }} }} }}")
    listed = {key: n for n, key, _law in laws}
    for movements, way in ((cfg.ORG_DEMAND_WIDENS, "below"), (cfg.ORG_DEMAND_NARROWS, "above")):
        cases = []
        for rungs in cfg.ORG_DEMAND_LADDERS.values():
            for r, rung in enumerate(rungs):
                # the laws in force that leave room the type's way: a narrower rung for a widening type, a broader one
                # for a narrowing type
                room = [key for rung2 in (rungs[:r] if way == "below" else rungs[r + 1:]) for key in rung2]
                for key in rung:
                    if key not in listed:
                        continue
                    if not room:
                        cases.append(f"\t\t\t\tvar:$VAR$ ?= {listed[key]}")
                    else:
                        has = " ".join(f"has_law = law_type:{k}" for k in room)
                        cases.append(f"\t\t\t\tAND = {{ var:$VAR$ ?= {listed[key]} owner = {{ NOT = {{ OR = {{ {has} }} }} }} }}")
        if cases:
            out += ["\t\tAND = {", f"\t\t\t{types(movements)}", "\t\t\tOR = {", *cases, "\t\t\t}", "\t\t}"]
    return out


def _od_open_test(key: str, law) -> str:
    """Country scope: it could move to the law (the firms' te_pa_gen_law_open_<law> where the law is theirs too)."""
    if law is not None:
        return f"te_pa_gen_law_open_{key} = yes"
    return (f"NOT = {{ has_law = law_type:{key} }} "
            f"any_law = {{ type = law_type:{key} law_is_available = yes }}")


# te_pa_gen_od_gov_stance's bands, a governing group's part of the sum: (its law_stance tests, all of which hold; what
# it adds). Exclusive, as the if chain they replace (#2298): above approve +2, above neutral up to approve +1, below
# disapprove -2, below neutral down to disapprove -1, neutral nothing.
_OD_GOV_BANDS = (
    (("> approve",), 2),
    (("> neutral", "<= approve"), 1),
    (("< disapprove",), -2),
    (("< neutral", ">= disapprove"), -1),
)


def _od_keeps_test(key: str, law) -> str:
    """Country scope: a governing interest group stands above neutral on the law and none below it."""
    return (f"any_interest_group = {{ is_in_government = yes law_stance = {{ law = law_type:{key} value > neutral }} }} "
            f"NOT = {{ any_interest_group = {{ is_in_government = yes "
            f"law_stance = {{ law = law_type:{key} value < neutral }} }} }}")


def render_org_demand(plan: Plan) -> tuple[str, str, str]:
    """Organizations A2b (§ 10.4, § 21.5): an organization's Demand by its number in ORG_DEMAND_LAWS. Returns the values
    (its movement's Demand's number; the governing groups' stance on a numbered law), the triggers (a numbered law in
    force, being enacted, open) and the custom loc (a numbered law's name on a ledger entry, a row or the country)."""
    laws = org_demand_laws(plan)
    values = _comment(
        "Scope: a political movement, an organization. Its Demand's number in ORG_DEMAND_LAWS (the organizations "
        "design § 21.5): its movement's most desired law (vanilla's most_desired_law, a law type) where that law is "
        "listed; 0 where it has none or the law is not listed (te_pa_orgv_turn then reads te_pa_gen_od_best).")
    values += ["te_pa_gen_od_law_n = {", "\tvalue = 0", "\tmost_desired_law ?= {"]
    for i, (n, key, _law) in enumerate(laws):
        values.append(f"\t\t{'if' if i == 0 else 'else_if'} = {{ limit = {{ this = law_type:{key} }} add = {n} }}")
    values += ["\t}", "}"]
    stance = _comment(
        "Scope: a political movement, an organization with a petition's law (te_pa_org_pt_law, its Demand's number). "
        "The governing groups' stance on that law, summed: each group in government +2 strongly approve to -2 strongly "
        "disapprove (law_stance, as kind 3's AI answer reads a petition's law, te_pa_gen_ig_petition_stance); 0 with "
        "no number. Each band is an iterator of its own with its test in the iterator's limit (#2298): the load-time "
        "check types an if inside a script value's every_* against the scope outside the iterator (the country here), "
        "so law_stance there logged an Inconsistent trigger scopes line a band at every launch, though the game read "
        "it in the group.")
    stance += ["te_pa_gen_od_gov_stance = {", "\tvalue = 0"]
    for n, key, _law in laws:
        stance += ["\tif = {", f"\t\tlimit = {{ var:te_pa_org_pt_law ?= {n} }}", "\t\towner = {"]
        for tests, add in _OD_GOV_BANDS:
            stance += ["\t\t\tevery_interest_group = {", "\t\t\t\tlimit = {", "\t\t\t\t\tis_in_government = yes"]
            stance += [f"\t\t\t\t\tlaw_stance = {{ law = law_type:{key} value {test} }}" for test in tests]
            stance += ["\t\t\t\t}", f"\t\t\t\tadd = {add}", "\t\t\t}"]
        stance += ["\t\t}", "\t}"]
    stance += ["}"]
    triggers = []
    for name, what, test in (
        ("te_pa_gen_od_in_force", "is in force in its country", lambda key, law: f"has_law = law_type:{key}"),
        ("te_pa_gen_od_enacting", "is being enacted in its country", lambda key, law: f"is_enacting_law = law_type:{key}"),
        ("te_pa_gen_od_open", "is one its country could move to (the firms' test where the law is theirs too)",
         _od_open_test),
        # A2b's review (the coordinator's decision, 2026-12-02): the one test an AI government makes before it pledges
        # the law, a Demand's petition, a Terms petition's and the talks' alike: the governing groups' summed stance
        # above 0 with none opposed, which is some governing group above neutral and none below it.
        ("te_pa_gen_od_gov_keeps", "has a governing interest group above neutral on it and none below (an AI "
         "government's test before it pledges the law)", _od_keeps_test),
    ):
        lines = _comment(
            f"Scope: a political movement, an organization; VAR names a record field holding a Demand's number "
            f"(ORG_DEMAND_LAWS). That law {what}; false with no number.")
        lines += [f"{name} = {{", "\tOR = {"]
        for n, key, law in laws:
            lines.append(f"\t\tAND = {{ var:$VAR$ ?= {n} owner = {{ {test(key, law)} }} }}")
        lines += ["\t}", "}"]
        triggers.append(_block(lines))
    lines = _comment(
        "Scope: a political movement, an organization; VAR names a record field holding a Demand's number "
        "(ORG_DEMAND_LAWS). True where the law is outside its type's cause (private_actors_config.ORG_DEMAND_GROUPS: "
        "an organization petitions only for laws that bear on the people it speaks for; a type missing there has no "
        "Demand at all), or the law is on a breadth ladder (ORG_DEMAND_LADDERS, narrowest first) and would not move its country the "
        "type's way: a minority's organization (ORG_DEMAND_WIDENS) asks only for a law on a broader rung than the "
        "law in force, an organization whose program ranks peoples (ORG_DEMAND_NARROWS) only for one on a narrower "
        "rung (the review of 2026-12-04). False with no number. te_pa_orgv_turn drops a Demand that is barred.")
    lines += ["te_pa_gen_od_barred = {", "\thas_variable = $VAR$", "\tOR = {",
              *_od_barred_lines(laws, plan.od_groups or {}), "\t}", "}"]
    triggers.append(_block(lines))
    triggers += _od_entry_blocks(laws)
    # Slice B1 (§ 21.18): an interest group's stance on the acting organization's Demand (scope:te_pa_orgv_mv's
    # te_pa_org_demand) below STANCE (neutral or disapprove), read in the group: an Assassinate's "most hostile
    # governing group", tested in an iterator's limit (#2298: never an if inside a value's every_*).
    lines = _comment(
        "Scope: an interest group; scope:te_pa_orgv_mv an organization at its turn. The group's stance on that "
        "organization's Demand (its te_pa_org_demand, a number in ORG_DEMAND_LAWS) is below STANCE (neutral or "
        "disapprove); false with no Demand.")
    lines += ["te_pa_gen_od_ig_below = {", "\tOR = {"]
    for n, key, _law in laws:
        lines.append(f"\t\tAND = {{ scope:te_pa_orgv_mv = {{ var:te_pa_org_demand ?= {n} }} "
                     f"law_stance = {{ law = law_type:{key} value < $STANCE$ }} }}")
    lines += ["\t}", "}"]
    triggers.append(_block(lines))
    custom = []
    for name, kind, tests, what in (
        ("te_pa_od_law_c", "container", ("var:te_pa_l_olaw",), "a ledger entry's (te_pa_l_olaw)"),
        ("te_pa_od_law_rpt", "container", ("var:te_pa_r_opt_law",), "an organization's row, its petition's (te_pa_r_opt_law)"),
        ("te_pa_od_law_rpl", "container", ("var:te_pa_r_opl_law",),
         "an organization's row, the government's pledge's (te_pa_r_opl_law)"),
        # U2 of the play-test notes of 2026-12-03: the page's aim line names the Demand's law, "Its Demand (Universal
        # Suffrage)" (te_pa_org_goal_link_demand_law, chosen while te_pa_r_odemand is above 0).
        ("te_pa_od_law_rdm", "container", ("var:te_pa_r_odemand",),
         "an organization's row, its Demand's at its last turn (te_pa_r_odemand)"),
        ("te_pa_od_law_cn", "country", ("var:te_pa_od_stage",),
         "the country's, staged for an event's or a notice's text (te_pa_od_stage)"),
        # the law pledges' journal entries: an organization's pledged Demand, copied onto the country for its slot
        *((f"te_pa_pje_olaw_{n}", "country", (f"var:te_pa_pje_olaw_{n}",),
           f"the country's, for the law pledge's journal entry in slot {n} (te_pa_pje_olaw_{n})")
          for n in range(1, cfg.PLEDGE_JE_SLOTS + 1)),
    ):
        lines = [f"# A Demand's law by its number in ORG_DEMAND_LAWS on {what} (the organizations design § 21.5).",
                 f"{name} = {{", f"\ttype = {kind}", "\trandom_valid = no"]
        for n, key, _law in laws:
            cond = " ".join(f"{t} ?= {n}" for t in tests)
            cond = f"OR = {{ {cond} }}" if len(tests) > 1 else cond
            lines += ["\ttext = {", f"\t\ttrigger = {{ {cond} }}", f"\t\tlocalization_key = {key}", "\t}"]
        lines += ["\ttext = {", "\t\tlocalization_key = te_pa_od_law_none", "\t}", "}"]
        custom.append(_block(lines))
    return ("\n".join([_block(values), _block(stance)]), "\n".join(triggers), "\n".join(custom))


def render_say_no(plan: Plan) -> tuple[str, str]:
    """Not Now and No (the owner, 2026-12-17): the dispatches by number to the hand-written pieces in
    te_pa_moves_effects.txt and te_pa_moves_triggers.txt, which take a law key. Two numberings reach them: the firms'
    law table (Law.index, a firm's petition's te_pa_pt_law) and ORG_DEMAND_LAWS (an organization's Demand). The firms'
    pieces (te_pa_no_firms, te_pa_nn_firms) read te_pa_gen_stance_<law>, which only the firms' table has, so a Demand's
    law outside it reaches the organizations alone. Returns the effects and the triggers."""
    firm_keys = {law.key for law in plan.laws}
    firm = [(law.index, law.key, True) for law in plan.laws]
    org = [(n, key, key in firm_keys) for n, key, _law in org_demand_laws(plan)]
    effects = []
    for prefix, rows, what in (("te_pa_gen_law_n", firm, "the law table's number (a firm's petition, te_pa_pt_law)"),
                               ("te_pa_gen_od", org, "a Demand's number in ORG_DEMAND_LAWS (staged as te_pa_no_od)")):
        for name, pieces, doc in (
            ("no", ("te_pa_no_law", "te_pa_no_firms", "te_pa_no_orgs"),
             "No to the law: barred for every actor, the put-offs forgotten, the petitioner's extra Grievance, each "
             "other backer's Grievance and each opponent's Favor"),
            ("not_now", ("te_pa_nn_law_asker", "te_pa_nn_firms", "te_pa_nn_orgs", "te_pa_nn_law_step"),
             "Not Now to the law: the petitioner's cost after the first put-off, the backers' after the second, "
             "then the count"),
        ):
            lines = _comment(
                f"Scope: a country (scope:te_pa_home; the petitioner marked, te_pa_no_mark_asker). Its variable VAR "
                f"holds {what}. {doc} (te_pa_moves_effects.txt).")
            lines.append(f"{prefix}_{name} = {{")
            for i, (n, key, has_firms) in enumerate(rows):
                calls = " ".join(f"{piece} = {{ LAW = {key} }}" for piece in pieces
                                 if has_firms or "firms" not in piece)
                lines.append(f"\t{'if' if i == 0 else 'else_if'} = {{ limit = {{ var:$VAR$ ?= {n} }} {calls} }}")
            lines.append("}")
            effects.append(_block(lines))
    triggers = []
    for prefix, rows, scope, what in (
        ("te_pa_gen_law_n", firm, "a company", "the law table's number"),
        ("te_pa_gen_od", org, "a political movement, an organization", "a Demand's number in ORG_DEMAND_LAWS"),
    ):
        lines = _comment(
            f"Scope: {scope}. Its variable VAR holds {what}, a law its country said No to less than twenty years ago "
            f"and not in force (te_pa_said_no): no petition or campaign for it.")
        lines += [f"{prefix}_said_no = {{", "\tOR = {"]
        lines += [f"\t\tAND = {{ var:$VAR$ ?= {n} owner = {{ te_pa_said_no = {{ LAW = {key} }} }} }}"
                  for n, key, _f in rows]
        lines += ["\t}", "}"]
        triggers.append(_block(lines))
    for prefix, rows, scope, what, reach in (
        ("te_pa_gen_law_n", firm, "a country", "the law table's number", ""),
        ("te_pa_gen_od", org, "a political movement, an organization", "a Demand's number in ORG_DEMAND_LAWS", "owner = "),
    ):
        lines = _comment(
            f"Scope: {scope}. Its variable VAR holds {what}, a law put off at least N times, the last less than "
            f"twenty years ago (te_pa_nn_at_least): an AI government says No rather than put it off again.")
        lines += [f"{prefix}_nn_at_least = {{", "\tOR = {"]
        lines += [f"\t\tAND = {{ var:$VAR$ ?= {n} {reach}{{ te_pa_nn_at_least = {{ LAW = {key} N = $N$ }} }} }}"
                  if reach else
                  f"\t\tAND = {{ var:$VAR$ ?= {n} te_pa_nn_at_least = {{ LAW = {key} N = $N$ }} }}"
                  for n, key, _f in rows]
        lines += ["\t}", "}"]
        triggers.append(_block(lines))
    keys = list(dict.fromkeys([key for _n, key, _f in firm] + [key for _n, key, _f in org]))
    lines = _comment(
        "Scope: a country, te_pa_actions_resume (the rule on again; scope:te_pa_home saved, te_pa_off_gap the months it "
        "was off). Each law's No bar (te_pa_lawbar_<law>) and the month its put-offs are forgotten (te_pa_putoff_until_<law>) "
        "move on by the gap, so a bar pauses while the rule is off (issue #2168).")
    lines.append("te_pa_gen_no_resume = {")
    for key in keys:
        lines.append(f"\tte_pa_month_shift = {{ VAR = te_pa_lawbar_{key} }}")
        lines.append(f"\tte_pa_month_shift = {{ VAR = te_pa_putoff_until_{key} }}")
    lines.append("}")
    effects.append(_block(lines))
    return "\n".join(effects), "\n".join(triggers)


# The follow-up of 2026-12-04: a stance's rank (an ideology's law stance, -2 to 2), and the level a candidate's number
# carries in te_pa_gen_odb_* (its rank + 3: 3 neutral, 4 approve, 5 strongly approve), a thousand a level, so the
# number in ORG_DEMAND_LAWS (below 1,000) is the remainder.
_OD_STANCE = {"strongly_approve": 2, "approve": 1, "neutral": 0, "disapprove": -1, "strongly_disapprove": -2}
_OD_LEVEL_STEP = 1000


def _od_stance(plan: Plan, ideology: str, law: str) -> int:
    """An ideology's stance on a law, a variant's being its parent's where the variant has none of its own (vanilla:
    a variant "inherits ideological stances from parent"); an unrated law is neutral (0)."""
    stances = plan.od_stances.get(ideology, {})
    if law in stances:
        return stances[law]
    return stances.get((plan.od_parents or {}).get(law), 0)


def od_way(movement: str, group: str):
    """'widen', 'narrow' or None: the breadth gate's way for a hosted type on a group (ORG_DEMAND_WIDENS,
    ORG_DEMAND_NARROWS), None off the ladders (ORG_DEMAND_LADDERS)."""
    if group not in cfg.ORG_DEMAND_LADDERS:
        return None
    return "widen" if movement in cfg.ORG_DEMAND_WIDENS else "narrow" if movement in cfg.ORG_DEMAND_NARROWS else None


def od_best_candidates(plan: Plan, ideology: str, group: str, way=None) -> list:
    """te_pa_gen_odb_<ideology>_<group>[_<way>]'s candidates in the order it tries them: (level, number, law, the laws
    whose being in force rules it out). A candidate is a law of ORG_DEMAND_LAWS in the group that the ideology rates
    neutral or better, above the group's lowest. It counts where its country could move to it (te_pa_gen_od_open's
    test) and no law the ideology rates as high or higher is in force. On a ladder (ORG_DEMAND_LADDERS), for a type
    with a way, a law of the ladder the ideology rates neutral or better counts instead where it is broader than the law
    in force for a widening type, narrower for a narrowing one. The order: the higher stance first; then, on a ladder
    with a way, the rung nearest the law in force (the next broader or narrower rung); then the number."""
    listed = {key: n for n, key, _law in org_demand_laws(plan)}
    laws = plan.od_group_laws.get(group, ())
    if not laws:
        return []
    floor = min(_od_stance(plan, ideology, law) for law in laws)
    rung = {law: r for r, keys in enumerate(cfg.ORG_DEMAND_LADDERS.get(group, ())) for law in keys} if way else {}
    out = []
    for law in laws:
        stance = _od_stance(plan, ideology, law)
        if law not in listed or stance < 0:
            continue
        if law in rung:
            # on its way up or down a ladder, the type asks for any broader (narrower) law its ideology does not
            # oppose: vanilla's pluralist ideologies rate every law broader than the one that accepts their culture
            # only neutral (ORG_DEMAND_WIDENS' note), and the owner's minority "should want ... wider citizenship"
            rules_out = {other for other in rung if (rung[other] >= rung[law] if way == "widen"
                                                     else rung[other] <= rung[law])}
            near = rung[law] if way == "widen" else -rung[law]
        elif stance > floor:
            rules_out = {other for other in laws if _od_stance(plan, ideology, other) >= stance}
            near = 0
        else:
            continue
        out.append((-stance, near, listed[law], stance + 3, law, tuple(sorted(rules_out))))
    return [(level, n, law, rules_out) for _s, _near, n, level, law, rules_out in sorted(out)]


def od_far_candidates(plan: Plan, ideology: str, group: str, way: str) -> list:
    """te_pa_gen_odf_<ideology>_<group>_<way>'s candidates, the privileges spec § 8.2's overmighty organization: the laws
    of a breadth ladder (ORG_DEMAND_LADDERS) its ideology does not oppose, farthest in its type's way first, then by
    number, each (number, law, the laws whose being in force rules it out: any rung as far or farther its way)."""
    listed = {key: n for n, key, _law in org_demand_laws(plan)}
    rung = {law: r for r, keys in enumerate(cfg.ORG_DEMAND_LADDERS.get(group, ())) for law in keys}
    out = []
    for law in plan.od_group_laws.get(group, ()):
        if law not in rung or law not in listed or _od_stance(plan, ideology, law) < 0:
            continue
        rules_out = {other for other in rung if (rung[other] >= rung[law] if way == "widen"
                                                 else rung[other] <= rung[law])}
        far = -rung[law] if way == "widen" else rung[law]
        out.append((far, listed[law], law, tuple(sorted(rules_out))))
    return [(n, law, rules_out) for _far, n, law, rules_out in sorted(out)]


# The two passes of te_pa_gen_od_best (the coordinator's ruling of 2026-12-04: the cause's order is its priority).
# Pass A takes, in the type's group order, the first group with a law the ideology approves or better (level 4) above
# the law in force, or, on a ladder the type has a way on, any law the ladder lets it ask for (level 3 and up); pass B,
# only where pass A finds none, a law it rates neutral (level 3) off those ladders, in the same order.
_OD_PASS_A_LEVEL = 4
_OD_PASS_B_LEVEL = 3


def _od_passes(movement: str, groups, candidates: dict) -> list:
    """te_pa_gen_od_best's reading order for a type and one of its ideologies: (group, the lowest level its value may
    return to win there), pass A then pass B; a group with no candidate at that level is left out."""
    out = []
    for g in groups:
        floor = _OD_PASS_B_LEVEL if od_way(movement, g) else _OD_PASS_A_LEVEL
        if any(level >= floor for level, *_rest in candidates[g]):
            out.append((g, floor))
    for g in groups:
        if not od_way(movement, g) and any(level == _OD_PASS_B_LEVEL for level, *_rest in candidates[g]):
            out.append((g, _OD_PASS_B_LEVEL))
    return out


def _od_value_name(ideology: str, group: str, way=None) -> str:
    return (f"te_pa_gen_odb_{ideology.removeprefix('ideology_')}_{group.removeprefix('lawgroup_')}"
            + (f"_{way}" if way else ""))


def render_org_demand_best(plan: Plan) -> tuple[str, str]:
    """The follow-up of 2026-12-04 (the owner: a cause's organization asks "for something for their constituents"):
    where its movement's most desired law does not count (outside its cause, closed, or against its type's way on a
    ladder), an organization's Demand is a law of its cause, read in its cause's order (_od_passes).
    Returns the values (one per ideology and group that has a candidate, te_pa_gen_odb_*; the choice,
    te_pa_gen_od_best; the governing groups against the Demand, counted) and the triggers (the self-check's reading of
    a movement's ideology; a group against the Demand, for Recognize's and Terms' cost)."""
    laws = {key: law for _n, key, law in org_demand_laws(plan)}
    values = []
    pairs: dict = {}
    wanted = sorted({(i, g, od_way(m, g)) for m, options in (plan.od_ideologies or {}).items() for i in options
                     for g in cfg.ORG_DEMAND_GROUPS.get(m, ((), ""))[0]}, key=lambda t: (t[0], t[1], t[2] or ""))
    for ideology, group, way in wanted:
        candidates = od_best_candidates(plan, ideology, group, way)
        if not candidates:
            continue
        pairs[(ideology, group, way)] = candidates
        name = _od_value_name(ideology, group, way)
        moves = {"widen": " (a widening type's: any broader law it does not oppose)",
                 "narrow": " (a narrowing type's: any narrower law it does not oppose)"}.get(way, "")
        lines = _comment(
            f"Scope: a political movement, an organization. The law of {group} that {ideology} rates highest above "
            f"the law in force{moves}, one its country could move to, as its level x {_OD_LEVEL_STEP} + its number "
            f"in ORG_DEMAND_LAWS (level 3 neutral, 4 approve, 5 strongly approve); 0 with none "
            f"(od_best_candidates).")
        lines += [f"{name} = {{", "\tvalue = 0"]
        for i, (level, n, key, rules_out) in enumerate(candidates):
            has = " ".join(f"has_law = law_type:{k}" for k in rules_out)
            lines.append(f"\t{'if' if i == 0 else 'else_if'} = {{ limit = {{ owner = {{ "
                         f"{_od_open_test(key, laws[key])} NOT = {{ OR = {{ {has} }} }} "
                         f"NOT = {{ te_pa_said_no = {{ LAW = {key} }} }} }}{_od_entry_bar(key)} }} "
                         f"value = {level * _OD_LEVEL_STEP + n} }}")
        lines.append("}")
        values.append(_block(lines))
    lines = _comment(
        "Scope: a political movement, an organization. A law of its cause (ORG_DEMAND_GROUPS), by its number in "
        "ORG_DEMAND_LAWS; 0 with none, which is an organization content with every law that bears on its people. The "
        "ideology is the first of its type's (each it may be set at creation, then its own) the movement holds, the "
        "last where it holds none of the others. The type's group order is its cause's priority: pass A, the first "
        "group with a law the ideology approves or better above the law in force, or on a ladder the type has a way "
        "on any law the ladder lets it ask for; pass B, a neutral law off those ladders, in the same order (each "
        "group's best, te_pa_gen_odb_*; _od_passes). te_pa_orgv_turn writes it where the movement's most desired law "
        "does not count (the follow-up of 2026-12-04).")
    lines += ["te_pa_gen_od_best = {", "\tvalue = 0"]
    first_type = True
    for movement in cfg.MA_HOSTED:
        options = (plan.od_ideologies or {}).get(movement, ())
        groups = cfg.ORG_DEMAND_GROUPS.get(movement, ((), ""))[0]
        branches = []
        for ideology in options:
            mine = {g: pairs.get((ideology, g, od_way(movement, g)), ()) for g in groups}
            cascade = []
            for g, floor in _od_passes(movement, groups, mine):
                name = _od_value_name(ideology, g, od_way(movement, g))
                cascade.append(f"{'if' if not cascade else 'else_if'} = {{ limit = {{ {name} >= "
                               f"{floor * _OD_LEVEL_STEP} }} value = {name} }}")
            branches.append((ideology, cascade))
        if not any(cascade for _i, cascade in branches):
            continue
        lines += ["\t" + ("if" if first_type else "else_if") + " = {",
                  f"\t\tlimit = {{ is_political_movement_type = {movement} }}"]
        first_type = False
        if len(branches) == 1:
            lines += [f"\t\t{line}" for line in branches[0][1]]
        else:
            for i, (ideology, cascade) in enumerate(branches):
                last = i == len(branches) - 1
                head = "else" if last else ("if" if i == 0 else "else_if")
                lines.append(f"\t\t{head} = {{")
                if not last:
                    lines.append(f"\t\t\tlimit = {{ has_core_ideology = ideology:{ideology} }}")
                lines += [f"\t\t\t{line}" for line in cascade]
                lines.append("\t\t}")
        lines.append("\t}")
    lines += [f"\tmodulo = {_OD_LEVEL_STEP}", "}"]
    values.append(_block(lines))
    values += _od_far_blocks(plan, laws)
    lines = _comment(
        "Scope: a political movement, an organization. The governing groups whose stance on its Demand (te_pa_org_demand, "
        "a number in ORG_DEMAND_LAWS) is below neutral, counted live; 0 with no Demand. te_pa_org_pt_demand_hostile_n "
        "reads it: the count of the groups te_pa_osa_hostile_govt charges, for Recognition's AI lean.")
    lines += ["te_pa_gen_od_hostile_n = {", "\tvalue = 0"]
    for i, (n, key, _law) in enumerate(org_demand_laws(plan)):
        lines.append(f"\t{'if' if i == 0 else 'else_if'} = {{ limit = {{ var:te_pa_org_demand ?= {n} }} owner = {{ "
                     f"every_interest_group = {{ limit = {{ is_in_government = yes law_stance = {{ "
                     f"law = law_type:{key} value < neutral }} }} add = 1 }} }} }}")
    lines.append("}")
    values.append(_block(lines))
    several = [m for m in cfg.MA_HOSTED if len((plan.od_ideologies or {}).get(m, ())) > 1]
    trig = _comment(
        "Scope: a political movement, an organization of a hosted type with more than one ideology it may hold. It "
        "holds one of them as its core ideology (has_core_ideology), the od_movement_ideology self-check's reading: where none "
        "reads true, te_pa_gen_od_best reads the type's own ideology.")
    trig += ["te_pa_gen_od_ideology_read = {", "\tOR = {"]
    for movement in several:
        tests = " ".join(f"has_core_ideology = ideology:{i}" for i in plan.od_ideologies[movement])
        trig.append(f"\t\tAND = {{ is_political_movement_type = {movement} OR = {{ {tests} }} }}")
    trig += ["\t}", "}"]
    trig_several = _comment(
        "Scope: a political movement. Its type is a hosted one with more than one ideology it may hold (the "
        "od_movement_ideology self-check's population).")
    trig_several += ["te_pa_gen_od_ideology_several = {", "\tOR = {",
                     *(f"\t\tis_political_movement_type = {m}" for m in several), "\t}", "}"]
    hostile = _comment(
        "Scope: an interest group; scope:$MV$ an organization. The group's stance on that organization's Demand "
        "(te_pa_org_demand, a number in ORG_DEMAND_LAWS) is below neutral; false with no Demand. Recognize's and Terms' "
        "cost read the Demand this way (te_pa_osa_hostile_govt), the law the organization petitions for.")
    hostile += ["te_pa_gen_od_ig_hostile = {", "\tOR = {"]
    hostile += [f"\t\tAND = {{ scope:$MV$ = {{ var:te_pa_org_demand ?= {n} }} law_stance = {{ law = law_type:{key} "
                f"value < neutral }} }}" for n, key, _law in org_demand_laws(plan)]
    hostile += ["\t}", "}"]
    hostile += [""] + _comment(
        "Scope: a political movement; scope:$MV$ an organization. The movement stands against that organization's "
        "Demand (te_pa_org_demand, a number in ORG_DEMAND_LAWS): its stance on enacting the law is below neutral; false "
        "with no Demand. Counter-polarization reads it (the privileges spec § 8.2, te_pa_pv_counter_quarter).")
    hostile += ["te_pa_gen_od_mv_against = {", "\tOR = {"]
    hostile += [f"\t\tAND = {{ scope:$MV$ = {{ var:te_pa_org_demand ?= {n} }} law_enactment_stance = {{ "
                f"law = law_type:{key} value < neutral }} }}" for n, key, _law in org_demand_laws(plan)]
    hostile += ["\t}", "}"]
    labor = [n for n, key, _law in org_demand_laws(plan) if plan.od_groups.get(key) in cfg.LABOR_LAW_GROUPS]
    hostile += [""] + _comment(
        "Scope: a political movement, an organization; VAR names a record field holding a Demand's number "
        "(ORG_DEMAND_LAWS). That law is a labor law, of one of the four groups the firms' labor pick reads "
        "(LABOR_LAW_GROUPS): Labor's Share pressure reads it (te_pa_p_o_share_value; the follow-up of 2026-12-04, "
        "where it read the movement's raw most desired law). False with no number.")
    hostile += ["te_pa_gen_od_labor = {", "\tOR = {", *(f"\t\tvar:$VAR$ ?= {n}" for n in labor), "\t}", "}"]
    return "\n".join(values), "\n".join([_block(trig), _block(trig_several), _block(hostile)])


def _od_far_blocks(plan: Plan, laws: dict) -> list:
    """The privileges spec § 8.2: from te_pa_pv_line of Entitlement an organization's Demand on a breadth ladder its type has a
    way on is the ladder's far end, not the next rung (od_far_candidates). Each (ideology, group, way)'s value, and
    te_pa_gen_od_far, which reads the one for the group its Demand is in."""
    blocks = []
    made = set()
    by_group = {}
    for n, key, _law in org_demand_laws(plan):
        by_group.setdefault((plan.od_groups or {}).get(key), []).append(n)
    lines = _comment(
        "Scope: a political movement, an organization. The privileges spec § 8.2: from te_pa_pv_line of Entitlement, where its "
        "Demand (te_pa_org_demand) is a law of a breadth ladder its type has a way on (ORG_DEMAND_LADDERS), the "
        "ladder's farthest law its way that its ideology does not oppose and its country could move to, by number in "
        "ORG_DEMAND_LAWS; 0 otherwise (te_pa_orgv_turn keeps its Demand then). The ideology is read as "
        "te_pa_gen_od_best reads it.")
    lines += ["te_pa_gen_od_far = {", "\tvalue = 0"]
    first_type = True
    for movement in cfg.MA_HOSTED:
        options = (plan.od_ideologies or {}).get(movement, ())
        ladders = [g for g in cfg.ORG_DEMAND_GROUPS.get(movement, ((), ""))[0] if od_way(movement, g)]
        if not options or not ladders:
            continue
        branches = []
        for ideology in options:
            cascade = []
            for g in ladders:
                way = od_way(movement, g)
                cands = od_far_candidates(plan, ideology, g, way)
                if not cands or not by_group.get(g):
                    continue
                name = _od_value_name(ideology, g, way).replace("te_pa_gen_odb_", "te_pa_gen_odf_", 1)
                if name not in made:
                    made.add(name)
                    vl = _comment(
                        f"Scope: a political movement, an organization. The farthest law {way == 'widen' and 'up' or 'down'} "
                        f"the {g} ladder that {ideology} does not oppose, one its country could move to and with no law "
                        f"as far or farther in force, by its number in ORG_DEMAND_LAWS; 0 with none (od_far_candidates).")
                    vl += [f"{name} = {{", "\tvalue = 0"]
                    for i, (n, key, rules_out) in enumerate(cands):
                        has = " ".join(f"has_law = law_type:{k}" for k in rules_out)
                        vl.append(f"\t{'if' if i == 0 else 'else_if'} = {{ limit = {{ owner = {{ "
                                  f"{_od_open_test(key, laws[key])} NOT = {{ OR = {{ {has} }} }} "
                                  f"NOT = {{ te_pa_said_no = {{ LAW = {key} }} }} }} }} value = {n} }}")
                    vl.append("}")
                    blocks.append(_block(vl))
                tests = " ".join(f"var:te_pa_org_demand ?= {n}" for n in by_group[g])
                cascade.append(f"{'if' if not cascade else 'else_if'} = {{ limit = {{ OR = {{ {tests} }} }} "
                               f"value = {name} }}")
            branches.append((ideology, cascade))
        if not any(c for _i, c in branches):
            continue
        lines += ["\t" + ("if" if first_type else "else_if") + " = {",
                  f"\t\tlimit = {{ is_political_movement_type = {movement} }}"]
        first_type = False
        if len(branches) == 1:
            lines += [f"\t\t{line}" for line in branches[0][1]]
        else:
            for i, (ideology, cascade) in enumerate(branches):
                last = i == len(branches) - 1
                head = "else" if last else ("if" if i == 0 else "else_if")
                lines.append(f"\t\t{head} = {{")
                if not last:
                    lines.append(f"\t\t\tlimit = {{ has_core_ideology = ideology:{ideology} }}")
                lines += [f"\t\t\t{line}" for line in cascade]
                lines.append("\t\t}")
        lines.append("\t}")
    lines.append("}")
    blocks.append(_block(lines))
    return blocks


def render_campaign_values(plan: Plan) -> str:
    signed = [law for law in plan.laws if _signed(law)]
    parts = []
    for part, var, scope, read in _CAMPAIGN_SOURCES:
        for name, trigger, what in (("chance", "enactment_chance_for_law", "advances (its enactment chance)"),
                                    ("stall", "stall_chance_for_law", "stalls (its stall chance)")):
            lines = [f"# Scope: {scope}. The chance that an enactment of the law numbered by {var} {what}",
                     "# at a checkpoint now, 0 to 1; 0 with no law or one the table signs for no firm.",
                     f"te_pa_gen_{part}_{name} = {{", "\tvalue = 0"]
            for n, law in enumerate(signed):
                keyword = "if" if n == 0 else "else_if"
                add = read(f'add = "{trigger}(law_type:{law.key})"')
                lines.append(f"\t{keyword} = {{ limit = {{ var:{var} ?= {law.index} }} {add} }}")
            parts.append(_block(lines + ["}"]))
    index = ["# Scope: a political movement. Its type's number (the types by key, from 1: the movement NameLocs), 0 for",
             "# none listed.", "te_pa_gen_mv_n = {", "\tvalue = 0"]
    for n, movement in enumerate(plan.movements, 1):
        keyword = "if" if n == 1 else "else_if"
        index.append(f"\t{keyword} = {{ limit = {{ is_political_movement_type = {movement} }} value = {n} }}")
    parts.append(_block(index + ["}"]))
    support = ["# Scope: a state. The pop-support modifier (modifier:state_pop_support_<type>_mult) of the movement type",
               "# numbered by global_var:te_pa_sc_cmm_n, one the firms' money can move: the law_camp_mv_modifier",
               "# self-check's reading (te_pa_debug_effects.txt). 0 with none.",
               "te_pa_gen_mv_state_support = {", "\tvalue = 0"]
    for n, movement in enumerate(plan.fundable_movements()):
        keyword = "if" if n == 0 else "else_if"
        support.append(f"\t{keyword} = {{ limit = {{ global_var:te_pa_sc_cmm_n ?= {plan.movement_index(movement)} }}"
                       f" value = modifier:{MOVEMENT_SUPPORT.format(movement)} }}")
    parts.append(_block(support + ["}"]))
    return "\n".join(parts)


def render_campaign_triggers(plan: Plan) -> str:
    signed = [law for law in plan.laws if _signed(law)]
    parts = []
    for part, var, scope, read in _CAMPAIGN_SOURCES:
        lines = [f"# Scope: {scope}. Some political movement stands against the law numbered by {var}",
                 "# (law_enactment_stance below neutral) and passes the movement trigger TEST.",
                 f"te_pa_gen_{part}_against = {{", "\tOR = {"]
        for law in signed:
            test = ("any_political_movement = { law_enactment_stance = { law = law_type:"
                    f"{law.key} value < neutral }} $TEST$ = yes }}")
            lines.append(f"\t\tAND = {{ var:{var} ?= {law.index} {read(test)} }}")
        parts.append(_block(lines + ["\t}", "}"]))
    # L7 (te_pa_camp_law_allowed): the law families a firm may not campaign or petition for once private ownership
    # has ended in its country (the owner's rule of 2026-11-30, for now), each a trigger of its own.
    for family, laws, what in (
            ("econ_system", [law for law in plan.laws if law.group == cfg.ECONOMIC_SYSTEM_GROUP],
             f"the economic system group ({cfg.ECONOMIC_SYSTEM_GROUP})"),
            ("labor", [law for law in plan.laws if law.group in cfg.LABOR_LAW_GROUPS],
             "the labor groups (private_actors_config.LABOR_LAW_GROUPS)")):
        lines = ["# Scope: a company. The law numbered by its variable VAR (the law table's number) is one of",
                 f"# {what}.", f"te_pa_gen_law_n_{family} = {{", "\tOR = {"]
        lines += [f"\t\tvar:$VAR$ ?= {law.index}" for law in laws]
        parts.append(_block(lines + ["\t}", "}"]))
    covered = ["# Scope: a political movement. Its type's pull on pops has a modifier the firms' money can move",
               f"# ({MOVEMENT_SUPPORT.format('<type>')}, registered: Plan.fundable_movements), so money for or",
               "# against it is movement money; for any other type it goes to patronage.",
               "te_pa_gen_mv_fundable = {"]
    fundable = plan.fundable_movements()
    if fundable:
        covered.append("\tOR = {")
        covered += [f"\t\tis_political_movement_type = {m}" for m in fundable]
        covered.append("\t}")
    else:
        covered.append("\talways = no")
    parts.append(_block(covered + ["}"]))
    return "\n".join(parts)


def render_campaign_effects(plan: Plan) -> str:
    signed = [law for law in plan.laws if _signed(law)]
    parts = []
    for part, var, scope, read in _CAMPAIGN_SOURCES:
        for side, cmp in (("for", ">"), ("against", "<")):
            # only the pairs a caller reads: a campaign's money and page (camp), the petition box (pt, against)
            if (part, side) not in _CAMPAIGN_MOVEMENT_PICKS:
                continue
            lines = [f"# Scope: {scope}. The movement with the most support that stands {side} the law numbered by",
                     f"# {var} (law_enactment_stance {cmp} neutral) and passes the movement trigger TEST, saved as",
                     "# scope:SAVE (cleared first, so none leaves it unset).",
                     f"te_pa_gen_{part}_mv_{side} = {{", "\tclear_saved_scope = $SAVE$"]
            for n, law in enumerate(signed):
                keyword = "if" if n == 0 else "else_if"
                pick = ("ordered_political_movement = { limit = { law_enactment_stance = { law = law_type:"
                        f"{law.key} value {cmp} neutral }} $TEST$ = yes }} order_by = political_movement_support"
                        " position = 0 check_range_bounds = no save_scope_as = $SAVE$ }")
                # ordered_political_movement is a country's: a company's pick goes through its owner (the source's own
                # reading, `read`). The campaign's picks ran in company scope until 2026-12-01 and found no movement,
                # with a "Wrong scope for effect: company, expected country" line each time (609 in an evening's play).
                where = read(pick)
                lines.append(f"\t{keyword} = {{ limit = {{ var:{var} ?= {law.index} }} {where} }}")
            parts.append(_block(lines + ["}"]))
    return "\n".join(parts)


def render_trust_triggers(plan: Plan) -> str:
    lines = [
        "# Scope: a company. Its seat can take a private level of one of its building types (te_pa_gen_expand's).",
        "te_pa_gen_can_expand = {",
        "\tOR = {",
    ]
    for s in plan.sectors:
        lines += [
            "\t\tAND = {",
            f"\t\t\tis_company_type = company_type:{s.company}",
            "\t\t\tvar:te_pa_seat ?= {",
            "\t\t\t\tany_scope_building = {",
            "\t\t\t\t\tOR = {",
            *(f"\t\t\t\t\t\tis_building_type = {b}" for b in s.expand),
            "\t\t\t\t\t}",
            "\t\t\t\t\tcan_queue_building_levels = 1",
            "\t\t\t\t}",
            "\t\t\t}",
            "\t\t}",
        ]
    lines += ["\t}", "}"]
    return _block(lines)


def render_trust_values(plan: Plan) -> str:
    country = [
        "# Scope: a company. The favor_cartel_eased self-check's read (te_pa_favor_effects.txt): its owner's sum of its",
        "# main building type's throughput modifier (te_pa_g_main, its main type in force: issue #2490).",
        "te_pa_gen_cartel_tp_country = {",
        "\tvalue = 0",
    ]
    main_pts = ["# Scope: a company. The cut in points on its main building type in its country (te_pa_cc_<type>), 0 with",
                "# none: the favor_cartel_eased self-check's want.",
                "te_pa_gen_cut_main_pts = {", "\tvalue = 0"]
    held = ["# Scope: a company, scope:te_pa_hq its headquarters (te_pa_hq_locate). The levels of its type's building types",
            "# it owns at home, each type's held to the country's levels of it: its cartel's share of the sector is this",
            "# over te_pa_gen_home_levels, a share held type by type, so one type's levels never fill another (#2288).",
            "# The asset count is worldwide (#2289), so a type's levels at home are the count times the part of its",
            "# country's investors' levels of the type that is at home, as its last turn read it (te_pa_hf_<type>,",
            "# te_pa_hold_type); the worldwide count until that turn. 0 without a headquarters.",
            "te_pa_gen_held_levels = {", "\tvalue = 0", "\tif = {", "\t\tlimit = { exists = scope:te_pa_hq }"]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        country += [f"\t{keyword} = {{", f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
                    *_main_ladder(plan, s, "te_pa_g_main",
                                  lambda b, i: [f"{i}owner = {{ add = modifier:{b}_throughput_add }}"], "\t\t"), "\t}"]
        main_pts += [f"\t{keyword} = {{", f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
                     *_main_ladder(plan, s, "te_pa_g_main",
                                   lambda b, i: [f"{i}owner = {{ if = {{ limit = {{ has_variable = {CUT_PTS_PREFIX}{b} }}"
                                                 f" add = var:{CUT_PTS_PREFIX}{b} }} }}"], "\t\t"), "\t}"]
        held += [f"\t\t{keyword} = {{", f"\t\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
                 *(f"\t\t\tadd = {{ value = 0 owner = {{ add = \"country_has_building_type_levels(bt:{b2})\" }}"
                   f" max = {{ value = 0 scope:te_pa_hq = {{ add = \"num_building_assets_of_type({b2})\" }}"
                   f" if = {{ limit = {{ has_variable = {HOLD_HOME_PREFIX}{b2} }} multiply = var:{HOLD_HOME_PREFIX}{b2} }} }} }}"
                   for b2 in s.buildings),
                 "\t\t}"]
    held += ["\t}", "}"]
    tp = ["# Country scope. The cartel_rents self-check's read (te_pa_debug_effects.txt): the country's sum of the",
          "# throughput modifier of the building type numbered global_var:te_pa_sc_rents_t (te_pa_gen_cut_apply's order).",
          "te_pa_gen_cut_tp = {", "\tvalue = 0"]
    pts = ["# Country scope. That type's cut in points (te_pa_cc_<type>), 0 with none.", "te_pa_gen_cut_tp_pts = {",
           "\tvalue = 0"]
    seat = ["# Any scope. That type's throughput modifier at a building of it in global_var:te_pa_sc_rents_seat (0 with none).",
            "te_pa_gen_cut_seat_tp = {", "\tvalue = 0"]
    seat_has = ["# Any scope. 1 while global_var:te_pa_sc_rents_seat holds a building of that type.",
                "te_pa_gen_cut_seat_has = {", "\tvalue = 0"]
    for index, b in enumerate(plan.cut_types(), start=1):
        keyword = "if" if index == 1 else "else_if"
        has = f"global_var:te_pa_sc_rents_t ?= {index} global_var:te_pa_sc_rents_seat ?= {{ has_building = {b} }}"
        seat.append(f"\t{keyword} = {{ limit = {{ {has} }} global_var:te_pa_sc_rents_seat = {{ b:{b} = {{"
                    f" add = modifier:{b}_throughput_add }} }} }}")
        seat_has.append(f"\t{keyword} = {{ limit = {{ {has} }} value = 1 }}")
        tp.append(f"\t{keyword} = {{ limit = {{ global_var:te_pa_sc_rents_t ?= {index} }} add = modifier:{b}_throughput_add }}")
        pts.append(f"\t{keyword} = {{ limit = {{ global_var:te_pa_sc_rents_t ?= {index} has_variable = {CUT_PTS_PREFIX}{b} }}"
                   f" add = var:{CUT_PTS_PREFIX}{b} }}")
    index = [
        "# Scope: a country. The law table's number of the covered law it is enacting (te_pa_g_law_*_law's numbering,",
        "# signed or not), 0 when none: the stall's ledger line names it (te_pa_l_law, te_pa_ledger_law).",
        "te_pa_gen_enacting_law_index = {",
        "\tvalue = 0",
        "\tif = {",
        "\t\tlimit = { enacting_any_law = yes }",
    ]
    for position, law in enumerate(plan.laws):
        keyword = "if" if position == 0 else "else_if"
        index.append(f"\t\t{keyword} = {{ limit = {{ is_enacting_law = law_type:{law.key} }} value = {law.index} }}")
    index += ["\t}", "}"]
    return "\n".join(_block(part) for part in (country + ["}"], main_pts + ["}"], held, tp + ["}"], pts + ["}"],
                                                seat + ["}"], seat_has + ["}"],
                                                index))


STATIC_MODIFIERS_PREAMBLE = """\
# The trust's and the foundation's modifiers (spec §§ 5.5, 6.1, 4.6). The cartels' cut, one a building type a firm
# type lists (#2288): te_pa_cut_<building type> carries one point of that type's throughput, applied by the country
# at the cut in points (te_pa_cc_<building type>: the company throughput bonus times the share of the type's levels
# in the country its cartel firms own, each at its cartel's strength; the owner, 2026-12-02: "the company buildings
# then net get a bonus and non-company buildings net get a loss, which is an okay abstraction of monopoly power"),
# so the market price rises from the supply it takes away (§ 6.7). A firm type's: its cartel's rents add to Wealth
# Concentration's economic laws term (te_pa_cartel_rents_<type>, at the strength over 100 times its ratio), and its
# foundation gives its state education access and lower mortality, with the census's cause tag beside its mortality
# line at its value (infection and hunger: demographics_params.DEATH_CAUSE_TAG_FAMILIES). A cartel is always known
# and always named, its rents under its company's name. The numbers: private_actors_config.NUMBERS.
"""

# The Demographics census's tag for a foundation's mortality line (demographics_params.DEATH_CAUSE_TYPES["inf"]): its
# deaths count under infection and hunger, as medicine and nursing do (test_demographics_cause_tags.py).
FOUNDATION_DEATH_TAG = "state_death_cause_inf_mult"


LAB_MODIFIERS_PREAMBLE = """\
# Technology (Task 7, spec § 10.2): the laboratory, one country modifier a firm type, at strength 100: the throughput
# of each of its building types in the home country (it knows how to run what it invented). Applied with its strength
# over 100 times the Intellectual Property law's factor (none under Minimal IP Protection and Open-Source
# Innovation, double under Strict IP Protection, § 10.3), from the quarter only (te_pa_gen_lab_apply).
"""


TOWN_MODIFIERS_PREAMBLE = """\
# The workforce (Task 6, spec § 9.3): the company town, two state modifiers a firm type, one a kind, at strength 100.
# The mild kind softens the radicals and loyalists a change in the standard of living makes and pulls migrants; the
# harsh kind raises the throughput of each of the firm's building types in its state (probe 12: whether a state's
# throughput line reaches only that state's buildings, the state_throughput_reach self-check). Applied with the
# strength over 100 from the state pulse only (te_pa_gen_town_apply).
"""


RELIEF_MODIFIERS_PREAMBLE = """\
# Relief (Task 8, spec § 11.2), a pair a firm type. te_pa_relief_<type> is a relief line's cost: a weekly expense,
# applied from the quarter only (te_pa_gen_relief_apply) at the line's weekly cost as its multiplier (a fifth of the
# firm's share of the country's building levels as a share of GDP a year, at most 0.5%: te_pa_rl_weekly_value), with
# the Budget breakdown's mirror for Energy and Industry Programs. te_pa_relief_lift_<type> is the lift at the firm's
# seat while the line runs: the throughput of each of its building types in that state, from the state pulse only
# (te_pa_gen_lift_apply). The lift is the one piece the owner has not ruled on (§ 18 open 2): relief_lift at 0 leaves
# the family empty.
"""


CONCESSION_MODIFIERS_PREAMBLE = """\
# Concessions abroad (Task 9, spec § 7.1), a pair a firm type, state modifiers at strength 100 from the state pulse
# only. te_pa_concession_<type> sits in the state of another country the concession is in, while it stands under a
# legal basis: the draw of investment (second pass § 6.5, "What the host gets"; its Concessions track's C4), the
# construction efficiency of each building group the firm type works in (Plan.draw_groups) raised there, so that
# state is a better place to build them (te_pa_gen_cn_apply). A type with no such group carries no line
# (Plan.drawless_types). te_pa_post_<type> sits on the home country's colony state in the state region of a trading
# post on the frontier: its colony grows faster (te_pa_gen_post_apply).
"""


PATRONAGE_MODIFIERS_PREAMBLE = """\
# Politics at home (Task 5a, spec § 8.3): patronage, one country modifier an interest group type, vanilla's and the
# mod's. The firms' money for a group raises its political strength, at most patronage_cap; applied with the
# country's patronage total for the group over its full figure, at most 1 (te_pa_gen_patronage_quarter, from the
# quarter only). A total decays once the money stops (te_pa_politics_effects.txt).
"""


MOVEMENT_MONEY_MODIFIERS_PREAMBLE = """\
# The campaign for a law (the third pass's laws track, L1): the firms' money behind a political movement or against it,
# one country modifier a movement type whose pop-support modifier is registered (Plan.fundable_movements). It moves
# the movement's pull on pops in every state of the country by at most camp_mv_cap_for for it and camp_mv_cap_against
# against it: its value is the first, applied with the country's signed total for the movement over its full figure,
# up to 1 for it and, scaled by against / for, down to -0.4 at these sizes against it (te_pa_gen_mvm_quarter, from
# the quarter only): money for it and money against it cancel. A total decays once the money stops
# (te_pa_campaign_effects.txt).
"""


def _modifier_value(number: float) -> str:
    return _fmt(number)


def render_static_modifiers(plan: Plan) -> str:
    cut = _modifier_value(-cfg.NUMBERS["cartel_cut_unit"])
    parts = [HEADER, STATIC_MODIFIERS_PREAMBLE]
    wealth = f"\tcountry_wealth_concentration_economy_add = {_modifier_value(cfg.NUMBERS['cartel_wealth'])}"
    # The cut, a building type (#2288): every type a firm type lists, its flagship's too.
    for b in plan.cut_types():
        parts.append(_block([f"{CUT_PREFIX}{b} = {{", f"\ticon = {CARTEL_ICON}", f"\t{b}_throughput_add = {cut}", "}"]))
    for s in plan.sectors:
        parts.append(_block([f"{CARTEL_RENTS_PREFIX}{s.company} = {{", f"\ticon = {CARTEL_ICON}", wealth, "}"]))
        parts.append(_block([
            f"{FOUNDATION_PREFIX}{s.company} = {{",
            f"\ticon = {FOUNDATION_ICON}",
            f"\tstate_education_access_add = {_modifier_value(cfg.NUMBERS['found_education'])}",
            f"\tstate_mortality_mult = {_modifier_value(-cfg.NUMBERS['found_mortality'])}",
            f"\t{FOUNDATION_DEATH_TAG} = {_modifier_value(-cfg.NUMBERS['found_mortality'])}",
            "}",
        ]))
    parts.append(LAB_MODIFIERS_PREAMBLE)
    for s in plan.sectors:
        tp = _modifier_value(cfg.NUMBERS["lab_throughput"])
        parts.append(_block([f"{LAB_PREFIX}{s.company} = {{", f"\ticon = {LAB_ICON}",
                             *(f"\t{b}_throughput_add = {tp}" for b in s.buildings), "}"]))
    parts.append(TOWN_MODIFIERS_PREAMBLE)
    for s in plan.sectors:
        parts.append(_block([
            f"{TOWN_MILD_PREFIX}{s.company} = {{",
            f"\ticon = {TOWN_MILD_ICON}",
            f"\tstate_radicals_and_loyalists_from_sol_change_mult = {_modifier_value(-cfg.NUMBERS['town_sol'])}",
            f"\tstate_migration_pull_mult = {_modifier_value(cfg.NUMBERS['town_migration'])}",
            "}",
        ]))
        tp = _modifier_value(cfg.NUMBERS["town_throughput"])
        parts.append(_block([f"{TOWN_HARSH_PREFIX}{s.company} = {{", f"\ticon = {TOWN_HARSH_ICON}",
                             *(f"\t{b}_throughput_add = {tp}" for b in s.buildings), "}"]))
    parts.append(RELIEF_MODIFIERS_PREAMBLE)
    for s in plan.sectors:
        parts.append(_block([f"{RELIEF_PREFIX}{s.company} = {{", f"\ticon = {RELIEF_ICON}",
                             "\tcountry_expenses_add = 1", f"\t{RELIEF_BUDGET_MIRROR} = 1", "}"]))
        lift = _modifier_value(cfg.NUMBERS["relief_lift"])
        parts.append(_block([f"{RELIEF_LIFT_PREFIX}{s.company} = {{", f"\ticon = {RELIEF_LIFT_ICON}",
                             *(f"\t{b}_throughput_add = {lift}" for b in s.buildings if cfg.NUMBERS["relief_lift"]),
                             "}"]))
    parts.append(CONCESSION_MODIFIERS_PREAMBLE)
    for s in plan.sectors:
        draw = _modifier_value(cfg.NUMBERS["concession_draw"])
        parts.append(_block([f"{CONCESSION_PREFIX}{s.company} = {{", f"\ticon = {CONCESSION_ICON}",
                             *(f"\t{DRAW_TYPE.format(g)} = {draw}" for g in plan.draw_groups(s)
                               if cfg.NUMBERS["concession_draw"]),
                             "}"]))
        parts.append(_block([f"{POST_PREFIX}{s.company} = {{", f"\ticon = {POST_ICON}",
                             f"\tstate_colony_growth_speed_mult = {_modifier_value(cfg.NUMBERS['post_colony_growth'])}",
                             "}"]))
    parts.append(PATRONAGE_MODIFIERS_PREAMBLE)
    for ig in plan.igs:
        parts.append(_block([
            f"{PATRONAGE_PREFIX}{ig} = {{",
            f"\ticon = {PATRONAGE_ICON}",
            f"\tinterest_group_{ig}_pol_str_mult = {_modifier_value(cfg.NUMBERS['patronage_cap'])}",
            "}",
        ]))
    parts.append(MOVEMENT_MONEY_MODIFIERS_PREAMBLE)
    for m in plan.fundable_movements():
        parts.append(_block([
            f"{MOVEMENT_MONEY_PREFIX}{m} = {{",
            f"\ticon = {MOVEMENT_MONEY_ICON}",
            f"\t{MOVEMENT_SUPPORT.format(m)} = {_modifier_value(cfg.NUMBERS['camp_mv_cap_for'])}",
            "}",
        ]))
    parts.append(render_lc_modifiers(plan))
    return "\n".join(parts)


MODIFIER_TYPES_PREAMBLE = """\
# The throughput type of each sector building that no other definition registers (vanilla registers it for under
# half of its own buildings; an unregistered name is dropped at load, modifier_field_audit), so that a firm's
# cartel modifier (te_pa_gen_modifiers.txt) reaches every building type of its sector. A type another file
# registers drops out of this one at the next run.
"""


def render_modifier_types(plan: Plan) -> str:
    parts = [HEADER, MODIFIER_TYPES_PREAMBLE]
    for name in plan.missing_throughput_types():
        parts.append(_block([f"{name} = {{", "\tcolor = good", "\tpercent = yes", "\tdecimals = 1", "}"]))
    for name in plan.missing_pol_str_types():
        parts.append(_block([f"{name} = {{", "\tcolor = neutral", "\tpercent = yes", "\tdecimals = 0", "}"]))
    return "\n".join(parts)


# The date the generated names' review tags carry (modifier_name_audit's suppression, below).
REVIEW_DATE = "2026-11-28"


def _splice(plan: Plan, key: str) -> str:
    """``$key$``, or the key's own text with a straight apostrophe turned typographic where it has one: the engine
    pastes a modifier's name into a quoted tooltip argument, which a straight one breaks (loc_render_audit)."""
    text = plan.loc(key) if plan.loc else None
    if text and "'" in text:
        return text.replace("'", "\u2019")
    return f"${key}$"


def _named_elsewhere(plan: Plan, key: str) -> bool:
    """Whether vanilla's loc or another of the mod's files already names this modifier. A modifier type the generator
    has to register can still have a name: vanilla's loc names ``building_banana_plantation_throughput_add`` though
    no vanilla definition registers the type, and a second definition of the key logged "Duplicate localization key"
    at every launch (2026-11-29)."""
    return bool(plan.loc) and plan.loc(key) is not None


def _name(plan: Plan, text: str, figures: bool) -> str:
    """A generated modifier name's loc value. A firm's or a building's own name can read to modifier_name_audit as a
    sentence (an abbreviation, "Ltd.", before the word that follows) or run long; such a line carries the audit's
    review tag, from the audit's own test, so a name that stops reading so drops it at the next run."""
    tag = ""
    if plan.loc:
        import long_tooltip_audit
        import modifier_name_audit

        checks = modifier_name_audit.name_checks(long_tooltip_audit.rendered_text(text, plan.loc), figures=figures)
        if checks:
            why = {"sentence": "an abbreviation in the entity's own name reads as a sentence break",
                   "long": "the entity's own name is long", "figure": "a figure in the entity's own name"}
            tag = (f" # REVIEWED {REVIEW_DATE} (modifier_name): generated from the company's or building's name; "
                   + ", ".join(why[c] for c in checks))
    return f'0 "{text}"{tag}'


def loc_entries(plan: Plan) -> dict[str, str]:
    """Loc key -> value (with its version digit), for the trust's modifiers and the registered types."""
    entries: dict[str, str] = {}
    for s in plan.sectors:
        firm = _splice(plan, s.company)
        entries[f"{CARTEL_RENTS_PREFIX}{s.company}"] = _name(plan, f"{firm} $te_pa_holding_cartel_rents$", False)
        entries[f"{CARTEL_RENTS_PREFIX}{s.company}_desc"] = '0 "$te_pa_cartel_rents_desc$"'
        entries[f"{FOUNDATION_PREFIX}{s.company}"] = _name(plan, f"{firm} $te_pa_holding_found$", False)
        entries[f"{FOUNDATION_PREFIX}{s.company}_desc"] = '0 "$te_pa_found_desc$"'
    for b in plan.cut_types():
        assert b.startswith("building_"), b  # organize_loc files the names by te_pa_cut_building_
        entries[f"{CUT_PREFIX}{b}"] = _name(plan, f"$te_pa_cut_word$ {_splice(plan, b)}", False)
        entries[f"{CUT_PREFIX}{b}_desc"] = '0 "$te_pa_cut_desc$"'
    for s in plan.sectors:
        entries[f"{LAB_PREFIX}{s.company}"] = _name(plan, f"{_splice(plan, s.company)} $te_pa_holding_lab$", False)
        entries[f"{LAB_PREFIX}{s.company}_desc"] = '0 "$te_pa_lab_desc$"'
    for s in plan.sectors:
        firm = _splice(plan, s.company)
        entries[f"{TOWN_MILD_PREFIX}{s.company}"] = _name(plan, f"{firm} $te_pa_holding_town$", False)
        entries[f"{TOWN_MILD_PREFIX}{s.company}_desc"] = '0 "$te_pa_town_mild_desc$"'
        entries[f"{TOWN_HARSH_PREFIX}{s.company}"] = _name(plan, f"{firm} $te_pa_town_harsh_name$", False)
        entries[f"{TOWN_HARSH_PREFIX}{s.company}_desc"] = '0 "$te_pa_town_harsh_desc$"'
        entries[f"{RELIEF_PREFIX}{s.company}"] = _name(plan, f"{firm} $te_pa_relief_word$", False)
        entries[f"{RELIEF_PREFIX}{s.company}_desc"] = '0 "$te_pa_relief_desc$"'
        entries[f"{RELIEF_LIFT_PREFIX}{s.company}"] = _name(plan, f"{firm} $te_pa_relief_lift_word$", False)
        entries[f"{RELIEF_LIFT_PREFIX}{s.company}_desc"] = '0 "$te_pa_relief_lift_desc$"'
    for s in plan.sectors:
        firm = _splice(plan, s.company)
        entries[f"{CONCESSION_PREFIX}{s.company}"] = _name(plan, f"{firm} $te_pa_holding_concession$", False)
        entries[f"{CONCESSION_PREFIX}{s.company}_desc"] = '0 "$te_pa_concession_desc$"'
        entries[f"{POST_PREFIX}{s.company}"] = _name(plan, f"{firm} $te_pa_post_word$", False)
        entries[f"{POST_PREFIX}{s.company}_desc"] = '0 "$te_pa_post_desc$"'
    for name in plan.missing_throughput_types():
        if _named_elsewhere(plan, name):
            continue
        building = _splice(plan, name.removesuffix("_throughput_add"))
        entries[name] = _name(plan, f"{building} [concept_throughput]", True)
        entries[f"{name}_desc"] = f'0 "A bonus or penalty to both input and output of {building} buildings"'
    for ig in plan.igs:
        entries[f"{PATRONAGE_PREFIX}{ig}"] = _name(plan, f"$te_pa_patronage_word$: {_splice(plan, ig)}", False)
        entries[f"{PATRONAGE_PREFIX}{ig}_desc"] = '0 "$te_pa_patronage_desc$"'
    for m in plan.fundable_movements():
        entries[f"{MOVEMENT_MONEY_PREFIX}{m}"] = _name(
            plan, f"$te_pa_mvmoney_word$: {_splice(plan, movement_name_key(plan, m))}", False)
        entries[f"{MOVEMENT_MONEY_PREFIX}{m}_desc"] = '0 "$te_pa_mvmoney_desc$"'
    for name in plan.missing_pol_str_types():
        if _named_elsewhere(plan, name):
            continue
        group = _splice(plan, name.removeprefix("interest_group_").removesuffix("_pol_str_mult"))
        entries[name] = _name(plan, f"{group} [concept_political_strength]", True)
        entries[f"{name}_desc"] = f'0 "The political strength of the {group}"'
    entries.update(movement_name_entries(plan))
    # The grant picker's per-grant figure strings (PV_PICKER).
    entries.update(pv_picker_loc_entries())
    # Organizations (A1a): the built kinds' name parts and the short names they splice.
    entries.update(org_loc_entries(plan))
    # The Concessions track's C7: the draw's groups by name (te_pa_cn_draw_groups).
    for key, names in draw_groups_names(plan).items():
        entries[key] = f'0 "{names}"'
    # The state panel's rows: an alias of each type's state-card modifier name, by family and type number
    # (STATE_CARD_FAMILIES), and a no-type text no modifier carries.
    entries[f"{STATE_CARD_NAME_PREFIX}none"] = '0 "(No Holding)"'
    for family, prefix in STATE_CARD_FAMILIES:
        entries[f"{STATE_CARD_NAME_PREFIX}{family}_0"] = '0 "$te_pa_mn_none$"'
        for number, s in enumerate(plan.sectors, 1):
            entries[f"{STATE_CARD_NAME_PREFIX}{family}_{number}"] = f'0 "${prefix}{s.company}$"'
    # Holding requests step 4: each local's state modifier, named by its movement (te_pa_local_<key>).
    for m in lc_keys(plan):
        entries[f"{LC_PREFIX}{m}"] = _name(plan, f"$te_pa_lc_word$: {_splice(plan, movement_name_key(plan, m))}", False)
        entries[f"{LC_PREFIX}{m}_desc"] = '0 "$te_pa_lc_desc$"'
    # The policy-stance table (POLICY_STANCES): the page hover's lines and the system side's line.
    entries.update(ps_loc_entries(plan))
    return entries


def render_loc(plan: Plan) -> str:
    from organize_loc import _render_loc_file, section_label

    return _render_loc_file([(section_label(LOC_CATEGORY), loc_entries(plan))]).decode("utf-8-sig")

POLITICS_PREAMBLE = """\
# Politics at home (Task 5a, spec §§ 8.2, 8.3; te_pa_politics_effects.txt calls these). One branch or line an
# interest group type (vanilla's and the mod's, numbered by key from 1): the country's patronage total for each
# (te_pa_pat_<group>, pounds as the money counts), its modifier's multiplier (te_pa_pm_<group>), the campaign
# money this election to the party a group leads (te_pa_cmp_<group>) and the momentum it bought (te_pa_cmm_<group>);
# on a firm, the patronage its secret money bought each group (te_pa_cms_<group>), taken back on exposure, and (pa7)
# what its open money gave each group (te_pa_pu_<group>), the Politics section's who and why.
# The per-group work is the hand-written helpers' (te_pa_<x>_one = { IG N }); these only name every group.
"""


def render_politics_effects(plan: Plan) -> str:
    def args(ig: str, n: int, with_n: bool) -> str:
        return f"IG = {ig} N = {n}" if with_n else f"IG = {ig}"

    def per_group(name: str, helper: str, comment: list[str], with_n: bool = False) -> str:
        lines = comment + [f"{name} = {{"]
        lines += [f"\t{helper} = {{ {args(ig, n, with_n)} }}" for n, ig in enumerate(plan.igs, 1)]
        return _block(lines + ["}"])

    def by_type(name: str, scope: str, helper: str, comment: list[str]) -> str:
        lines = comment + [f"{name} = {{"]
        for n, ig in enumerate(plan.igs, 1):
            keyword = "if" if n == 1 else "else_if"
            lines += [
                f"\t{keyword} = {{",
                f"\t\tlimit = {{ scope:{scope} ?= {{ is_interest_group_type = {ig} }} }}",
                f"\t\t{helper} = {{ {args(ig, n, False)} }}",
                "\t}",
            ]
        return _block(lines + ["}"])

    quarter = [
        "# Scope: a country, its quarter (te_pa_politics_quarter, the patronage modifiers' one refresh site, with the",
        "# country as ROOT, which a multiplier resolves against). Each group's total decays and its multiplier is",
        "# written (te_pa_pat_quarter_one), then its modifier is replaced, at that multiplier while it is above 0.",
        "te_pa_gen_patronage_quarter = {",
    ]
    remove_all = [
        "# Scope: a country. Every group's patronage modifier off: the teardown (the rule switched off).",
        "te_pa_gen_patronage_remove_all = {",
    ]
    for n, ig in enumerate(plan.igs, 1):
        name, mult = f"{PATRONAGE_PREFIX}{ig}", f"te_pa_pm_{ig}"
        quarter += [
            f"\tte_pa_pat_quarter_one = {{ IG = {ig} }}",
            f"\tremove_modifier = {name}",
            "\tif = {",
            f"\t\tlimit = {{ has_variable = {mult} var:{mult} > 0 }}",
            f"\t\tadd_modifier = {{ name = {name} multiplier = var:{mult} }}",
            "\t}",
        ]
        remove_all.append(f"\tremove_modifier = {name}")
    parts = [
        _block(quarter + ["}"]),
        _block(remove_all + ["}"]),
        by_type("te_pa_gen_pat_add", "te_pa_cm_ig", "te_pa_pat_add_one", [
            "# Scope: a country, scope:te_pa_cm_ig the interest group a firm's patronage goes to: the money (staged",
            "# te_pa_cm_stage) onto its total (campaign money abroad's, te_pa_do_cm_abroad)."]),
        by_type("te_pa_gen_pat_part", "te_pa_cm_part_ig", "te_pa_pat_part_one", [
            "# Scope: a company, the spender, scope:te_pa_cm_part_ig the interest group one part of its patronage goes",
            "# to (pa7, the split; te_pa_cm_pat_part): the part onto the group's total, its secret part onto the firm's",
            "# record for the group (te_pa_cms_<group>), so an exposure takes it back from the group it was given to,",
            "# and its open part onto the other record (te_pa_pu_<group>; an organization's onto its country's",
            "# te_pa_pom_<group> and its own te_pa_pu_<group>)."]),
        per_group("te_pa_gen_cms_take", "te_pa_cms_take_one", [
            "# Scope: a company whose secret campaign money was exposed (scope:te_pa_home its country): what it bought",
            "# each group off that group's patronage total."]),
        per_group("te_pa_gen_cms_quarter", "te_pa_cms_quarter_one", [
            "# Scope: a company, the quarter: what its secret money bought each group fades with the patronage."]),
        per_group("te_pa_gen_cms_clear", "te_pa_cms_clear_one", [
            "# Scope: a company: its records of secret patronage go (the money faded below the floor, the clear)."]),
        by_type("te_pa_gen_cmp_add", "te_pa_cm_part_ig", "te_pa_cmp_add_one", [
            "# Scope: a country, scope:te_pa_cm_part_ig the largest member of a party one part of a firm's campaign",
            "# money backs (te_pa_cm_cmp_part; te_pa_cm_pick): the money and the momentum that part bought onto the",
            "# party's record for this election."]),
        per_group("te_pa_gen_pu_quarter", "te_pa_pu_quarter_one", [
            "# Scope: a company or an organization (a movement actor), the quarter: what its open money gave each group",
            "# fades with the group's total (pa7; an organization's for its page's Political Ties)."]),
        per_group("te_pa_gen_pu_clear", "te_pa_pu_clear_one", [
            "# Scope: a company or an organization: its records of what its open money gave each group go (a firm's",
            "# clear; an organization's suspend, te_pa_ma_suspend)."]),
        per_group("te_pa_gen_campaign_clear", "te_pa_cmp_clear_one", [
            "# Scope: a country, an election settled (te_pa_election_settle): every party's record of campaign money."]),
        per_group("te_pa_gen_pol_view_rebuild", "te_pa_pol_view_one", [
            "# Scope: a country (scope:te_pa_pv_home): the Politics section's rows, one a group with money on it."],
            with_n=True),
    ]
    return "\n".join(parts)


MOVEMENT_MONEY_PREAMBLE = """\
# The campaign for a law's movement money (the third pass's laws track, L1; te_pa_campaign_effects.txt calls these).
# One line or branch a movement type the money can move (Plan.fundable_movements; numbered as every movement is, by
# key from 1, te_pa_gen_mv_n): the country's signed total for each (te_pa_mvt_<type>, units: money for it above 0,
# against it below), its modifier's multiplier (te_pa_mvx_<type>, -against/for to 1); on a firm, the signed units its
# secret money bought each (te_pa_cmv_<type>), taken back on exposure. The per-type work is the hand-written helpers'
# (te_pa_<x>_one = { MV N }); these only name every type.
"""


def render_movement_money_effects(plan: Plan) -> str:
    fundable = plan.fundable_movements()

    def per_type(name: str, helper: str, comment: list[str], with_n: bool = False) -> str:
        lines = comment + [f"{name} = {{"]
        lines += [f"\t{helper} = {{ MV = {m}" + (f" N = {plan.movement_index(m)}" if with_n else "") + " }"
                  for m in fundable]
        return _block(lines + ["}"])

    def by_type(name: str, helper: str, comment: list[str]) -> str:
        lines = comment + [f"{name} = {{"]
        for n, m in enumerate(fundable):
            keyword = "if" if n == 0 else "else_if"
            lines += [f"\t{keyword} = {{", f"\t\tlimit = {{ scope:te_pa_cm_mv ?= {{ is_political_movement_type = {m} }} }}",
                      f"\t\t{helper} = {{ MV = {m} }}", "\t}"]
        return _block(lines + ["}"])

    quarter = [
        "# Scope: a country, its quarter (te_pa_politics_quarter, the movement money's one refresh site, with the country",
        "# as ROOT, which a multiplier resolves against). Each type's total decays and its multiplier is written",
        "# (te_pa_mvm_quarter_one), then its modifier is replaced, at that multiplier while the total holds (the",
        "# law_camp_mv_modifier self-check armed between the two, te_pa_debug_effects.txt).",
        "te_pa_gen_mvm_quarter = {",
    ]
    remove_all = ["# Scope: a country. Every type's movement money modifier off: the teardown (the rule switched off).",
                  "te_pa_gen_mvm_remove_all = {"]
    for m in fundable:
        name, mult = f"{MOVEMENT_MONEY_PREFIX}{m}", f"te_pa_mvx_{m}"
        quarter += [
            f"\tte_pa_mvm_quarter_one = {{ MV = {m} }}",
            f"\tremove_modifier = {name}",
            f"\tte_pa_debug_camp_mv_arm = {{ MV = {m} N = {plan.movement_index(m)} }}",
            "\tif = {",
            f"\t\tlimit = {{ has_variable = {mult} }}",
            f"\t\tadd_modifier = {{ name = {name} multiplier = var:{mult} }}",
            "\t}",
        ]
        remove_all.append(f"\tremove_modifier = {name}")
    return "\n".join([
        _block(quarter + ["}"]),
        _block(remove_all + ["}"]),
        by_type("te_pa_gen_mvm_add", "te_pa_mvm_add_one", [
            "# Scope: a country, scope:te_pa_cm_mv the movement a firm's campaign money went to or against: the money",
            "# (staged te_pa_cm_stage, units, signed) onto its total."]),
        by_type("te_pa_gen_cmv_add", "te_pa_cmv_add_one", [
            "# Scope: a company, scope:te_pa_cm_mv the movement its secret money went to or against: what the spend's",
            "# secret part bought, signed, onto the firm's record for that type (te_pa_cmv_<type>), so an exposure takes",
            "# it back."]),
        per_type("te_pa_gen_cmv_take", "te_pa_cmv_take_one", [
            "# Scope: a company whose secret campaign money was exposed (scope:te_pa_home its country): what it bought",
            "# for or against each movement off that movement's total."]),
        per_type("te_pa_gen_cmv_quarter", "te_pa_cmv_quarter_one", [
            "# Scope: a company, the quarter: what its secret money bought each movement fades with the total."]),
        per_type("te_pa_gen_cmv_clear", "te_pa_cmv_clear_one", [
            "# Scope: a company: its records of secret movement money go (the money faded below the floor, the clear)."]),
        per_type("te_pa_gen_mv_view_rebuild", "te_pa_mv_view_one", [
            "# Scope: a country (scope:te_pa_pv_home): the Politics section's movement rows, one a type with money on it."],
            with_n=True),
    ])


def render_politics_values(plan: Plan) -> str:
    stance = [
        "# Scope: an interest group, with scope:te_pa_stake_firm a firm: the group's stance on the firm's law at",
        "# stake (te_pa_stake_law, the law table's number), +2 strongly approves to -2 strongly disapproves",
        "# (law_stance, which reads its ideologies and ignores the law in force); 0 with no stake.",
        "te_pa_gen_ig_stake_stance = {",
        "\tvalue = 0",
    ]
    for law in plan.laws:
        stance += [
            "\tif = {",
            f"\t\tlimit = {{ scope:te_pa_stake_firm ?= {{ var:te_pa_stake_law ?= {law.index} }} }}",
            f"\t\tif = {{ limit = {{ law_stance = {{ law = law_type:{law.key} value > approve }} }} value = 2 }}",
            f"\t\telse_if = {{ limit = {{ law_stance = {{ law = law_type:{law.key} value > neutral }} }} value = 1 }}",
            f"\t\telse_if = {{ limit = {{ law_stance = {{ law = law_type:{law.key} value < disapprove }} }} value = -2 }}",
            f"\t\telse_if = {{ limit = {{ law_stance = {{ law = law_type:{law.key} value < neutral }} }} value = -1 }}",
            "\t}",
        ]
    index = ["# Scope: an interest group. Its type's number (the groups by key, from 1), 0 for none listed.",
             "te_pa_gen_ig_n = {", "\tvalue = 0"]
    for n, ig in enumerate(plan.igs, 1):
        keyword = "if" if n == 1 else "else_if"
        index.append(f"\t{keyword} = {{ limit = {{ is_interest_group_type = {ig} }} value = {n} }}")
    return (_block(stance + ["}"]) + "\n" + _block(index + ["}"]) + "\n"
            + "\n".join(_tie_value(plan, *spec) for spec in TIE_VALUES))


# Playtest notes U1 (2026-12-03): a firm's page's Political Ties (te_pa_ties_row; an organization's since 2026-12-09,
# te_pa_ties_rank) ranks the groups by what the actor's open money gave each, and reads each group's patronage figures. Each is an interest group's value read from a record
# kept per group: (its name, the record's holder, the record's name before the group's key, its comment).
TIE_VALUES = (
    ("te_pa_gen_tie_pu", "scope:te_pa_tie_firm", "te_pa_pu_",
     ["# Scope: an interest group, with scope:te_pa_tie_firm a firm or an organization: the patronage its open money",
      "# gave the group (te_pa_pu_<group>, units, fading as the group's total does), 0 with none."]),
    ("te_pa_gen_tie_pat", "owner", "te_pa_pat_",
     ["# Scope: an interest group: its patronage on its country (te_pa_pat_<group>, units, from every firm and",
      "# organization, open and secret), 0 with none."]),
    ("te_pa_gen_tie_pm", "owner", "te_pa_pm_",
     ["# Scope: an interest group: its patronage modifier's multiplier (te_pa_pm_<group>, 0 to 1), 0 with none."]),
)


def _tie_value(plan: Plan, name: str, holder: str, prefix: str, comment: list[str]) -> str:
    lines = comment + [f"{name} = {{", "\tvalue = 0"]
    for n, ig in enumerate(plan.igs, 1):
        keyword = "if" if n == 1 else "else_if"
        lines += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ is_interest_group_type = {ig} {holder} ?= {{ has_variable = {prefix}{ig} }} }}",
            f"\t\tvalue = {holder}.var:{prefix}{ig}",
            "\t}",
        ]
    return _block(lines + ["}"])


# ---------------------------------------------------------------------------
# The law tooltip's firms (gen_law_effects_gui.py's Private Actors firms block; private_actors.md § Politics at
# Home, "The law tooltip")
# ---------------------------------------------------------------------------

TIP_SCOPE = "te_pa_tip_law"

TIP_PREAMBLE = """\
# The law tooltip's firms (gui/00_te_law_effects.gui's Private Actors firms block, gen_law_effects_gui.py; its
# second level, a law other than the one being enacted). The hovered law arrives as scope:te_pa_tip_law, a law of
# the player's country (the tooltip's AddScope( 'te_pa_tip_law', Law.MakeScope ), unverified in game: play-test
# item 273; the law_tooltip self-check saves currently_enacting_law the same way), matched to the law table by its
# type (scope:te_pa_tip_law.type = law_type:<law>, vanilla's form for a saved law). Each reader is one ladder on the
# type, at most one comparison a law, then at most one pass over the country's companies; nothing walks another
# country. A law with no terms has no branch, so it reads 0 and the block stays hidden. Each reader's outer limit
# also asks for the scope's type (exists = scope:te_pa_tip_law.type, the link every rung reads, vanilla's
# exists-on-a-link form): a scope that arrives as something other than a law stops there, at most one error.log line
# an evaluation (play-test item 273) where each rung would log one.
"""

TIP_GUARD = f"limit = {{ exists = scope:{TIP_SCOPE} exists = scope:{TIP_SCOPE}.type }}"


def _tip_ladder(laws, branch, indent="\t\t") -> list[str]:
    """One `if`/`else_if` a law on scope:te_pa_tip_law's type, each holding branch(law)'s lines."""
    lines = []
    for position, law in enumerate(laws):
        keyword = "if" if position == 0 else "else_if"
        lines += [f"{indent}{keyword} = {{", f"{indent}\tlimit = {{ scope:{TIP_SCOPE}.type = law_type:{law.key} }}"]
        lines += [f"{indent}\t{line}" for line in branch(law)]
        lines.append(f"{indent}}}")
    return lines


def render_tip_values(plan: Plan) -> str:
    signed = [law for law in plan.laws if _signed(law)]
    index = ["# Scope: any, with scope:te_pa_tip_law a law: the law table's number of its type (te_pa_gen_enacting_law_index's",
             "# numbering, signed or not), 0 while unset or not covered: the law_tooltip self-check's read.",
             "te_pa_gen_tip_law_index = {", "\tvalue = 0", "\tif = {", f"\t\t{TIP_GUARD}"]
    for position, law in enumerate(plan.laws):
        keyword = "if" if position == 0 else "else_if"
        index.append(f"\t\t{keyword} = {{ limit = {{ scope:{TIP_SCOPE}.type = law_type:{law.key} }} value = {law.index} }}")
    index += ["\t}", "}"]
    shown = ["# Scope: a country, with scope:te_pa_tip_law a law of it: 1 while one of its firms has a stance on it (above or",
             "# below 0, read now), the block's gate; any_company stops at the first.",
             "te_pa_gen_tip_shown = {", "\tvalue = 0", "\tif = {", f"\t\t{TIP_GUARD}"]
    shown += _tip_ladder(signed, lambda law: [
        f"if = {{ limit = {{ any_company = {{ has_variable = te_pa_init {_side(law)} != 0 }} }} value = 1 }}"])
    shown += ["\t}", "}"]
    parts = [TIP_PREAMBLE + _block(index), _block(shown)]
    for side, test in (("for", "> 0"), ("against", "< 0")):
        count = [f"# Scope: a country, with scope:te_pa_tip_law a law of it: how many of its firms stand {side} it (a stance",
                 f"# {test}, read now), one pass over its companies.",
                 f"te_pa_gen_tip_n_{side} = {{", "\tvalue = 0", "\tif = {", f"\t\t{TIP_GUARD}"]
        count += _tip_ladder(signed, lambda law, test=test: [
            f"every_company = {{ limit = {{ has_variable = te_pa_init {_side(law)} {test} }} add = 1 }}"])
        count += ["\t}", "}"]
        parts.append(_block(count))
    return "\n".join(parts)


def render_tip_effects(plan: Plan) -> str:
    signed = [law for law in plan.laws if _signed(law)]
    parts = [TIP_PREAMBLE]
    for side, test in (("for", "> 0"), ("against", "< 0")):
        lines = [f"# Scope: a country, with scope:te_pa_tip_law a law of it (te_pa_lawtip_{side}_sgui and",
                 f"# te_pa_lawtip_lead_{side}_sgui, read only through ExecuteTooltip, so it changes nothing): a $LINE$ line",
                 f"# for each of the $MAX$ of its firms with the most Market Power that stand {side} it, the most first (the",
                 f"# law tooltip's {cfg.LAW_TIP_NAMED} te_pa_lawtip_name lines; the Enact button's one te_pa_lawtip_lead).",
                 f"te_pa_gen_tip_names_{side} = {{", "\tif = {", f"\t\t{TIP_GUARD}"]
        lines += _tip_ladder(signed, lambda law, test=test: [
            "ordered_company = {",
            f"\tlimit = {{ has_variable = te_pa_init {_side(law)} {test} }}",
            "\torder_by = te_pa_v_power",
            "\tmax = $MAX$",
            "\tcheck_range_bounds = no",
            "\tcustom_tooltip_no_bullet = $LINE$",
            "}",
        ])
        lines += ["\t}", "}"]
        parts.append(_block(lines))
    return "\n".join(parts)


def render_politics_triggers(plan: Plan) -> str:
    lines = [
        "# Scope: a country. The law numbered by its variable VAR (the law table's number) is in force: the enactment",
        "# its firms' sides were on passed (te_pa_sides_settle, VAR = te_pa_side_law), or the one the law_progress",
        "# self-check watched did.",
        "te_pa_gen_law_n_in_force = {",
        "\tOR = {",
    ]
    for law in plan.laws:
        lines.append(f"\t\tAND = {{ var:$VAR$ ?= {law.index} has_law = law_type:{law.key} }}")
    return _block(lines + ["\t}", "}"]) + "\n" + render_pledge_as_good_firm(plan)


# The law pledges' other way to be kept (Jake, 2026-12-30: pledged Census Suffrage to the Liberal Union, was moved to
# Universal Suffrage by an event, and faced a broken pledge: "it would make sense to succeed or at least dismiss without
# failure a pledge if the current law is at least as good as the promised law"). The holder's own stance judges, never an
# order of the laws. te_pa_politics_triggers.txt's rule (te_pa_law_pledge_kept, te_pa_law_pledge_moot) reads these.
def render_pledge_as_good_firm(plan: Plan) -> str:
    by_group: dict[str, list] = {}
    for law in plan.laws:
        by_group.setdefault(law.group, []).append(law)
    out = []
    for name, liked, what in (
        ("te_pa_gen_law_n_as_good", False, "at least as high as on the numbered one"),
        ("te_pa_gen_law_n_as_good_liked", True, "at least as high as on the numbered one, and above 0"),
    ):
        lines = _comment(
            f"Scope: a company; VAR names its variable holding a law's number (the law table's), a law its government "
            f"pledged. Another law of the group is in force and the firm's stance on it is {what}. A trade policy's "
            f"stance is the firm's on moving to it from the policy in force, so there the numbered policy's own says it: "
            f"{'below 0' if liked else 'not above 0'}. A law in force outside the table, on which a firm has no stance, "
            f"never counts.")
        lines += [f"{name} = {{", "\tOR = {"]
        for group, laws in by_group.items():
            for law in laws:
                if group == "lawgroup_trade_policy":
                    lines.append(f"\t\tAND = {{ var:$VAR$ ?= {law.index} owner = {{ NOT = {{ has_law = law_type:{law.key} }} }} "
                                 f"{_side(law)} {'<' if liked else '<='} 0 }}")
                    continue
                cases = [f"AND = {{ owner = {{ has_law = law_type:{other.key} }} {_side(other)} >= {_side(law)}"
                         f"{f' {_side(other)} > 0' if liked else ''} }}" for other in laws if other is not law]
                if cases:
                    lines += [f"\t\tAND = {{ var:$VAR$ ?= {law.index} OR = {{", *(f"\t\t\t\t{c}" for c in cases), "\t\t\t} }"]
        out.append(_block(lines + ["\t}", "}"]))
    return "\n".join(out)


def _numbers_by_group(rows) -> dict:
    out: dict[str, list[int]] = {}
    for n, group in rows:
        out.setdefault(group, []).append(n)
    return out


def _od_grouped(plan: Plan) -> list:
    """(number, law key, its law group) of ORG_DEMAND_LAWS, those the data defines."""
    groups = plan.od_groups or {}
    return [(n, key, groups[key]) for n, key, _law in org_demand_laws(plan) if groups.get(key)]


def render_pledge_from_effects(plan: Plan) -> str:
    """The law in force when a pledge was given, as a law type, so that only a law brought in since can keep it."""
    out = []
    for name, rows, scope, what in (
        ("te_pa_gen_law_n_from", [(law.index, law.group) for law in plan.laws], "a company", "the law table's"),
        ("te_pa_gen_od_from", [(n, group) for n, _key, group in _od_grouped(plan)],
         "a political movement, an organization", "ORG_DEMAND_LAWS'"),
    ):
        lines = _comment(f"Scope: {scope}. Its variable TO takes the law in force in the "
                         f"group of the law numbered by its variable VAR ({what} number), as a law type.")
        lines.append(f"{name} = {{")
        for i, (group, numbers) in enumerate(_numbers_by_group(rows).items()):
            tests = " ".join(f"var:$VAR$ ?= {n}" for n in numbers)
            tests = f"OR = {{ {tests} }}" if len(numbers) > 1 else tests
            law = f"owner.active_law:{group}"
            lines += [f"\t{'else_if' if i else 'if'} = {{", f"\t\tlimit = {{ {tests} exists = {law} }}",
                      f"\t\tset_variable = {{ name = $TO$ value = {law}.type }}", "\t}"]
        lines.append("}")
        out.append(_block(lines))
    return "\n".join(out)


def render_pledge_as_good_org(plan: Plan) -> str:
    laws = _od_grouped(plan)
    listed = {key: n for n, key, _group in laws}

    def types(movements) -> str:
        return "OR = { " + " ".join(f"is_political_movement_type = {m}" for m in movements) + " }"

    ladder = []
    for movements, widens in ((cfg.ORG_DEMAND_WIDENS, True), (cfg.ORG_DEMAND_NARROWS, False)):
        cases = []
        for rungs in cfg.ORG_DEMAND_LADDERS.values():
            for r, rung in enumerate(rungs):
                far = [key for rung2 in (rungs[r:] if widens else rungs[:r + 1]) for key in rung2]
                for key in rung:
                    others = [k for k in far if k != key]
                    if key in listed and others:
                        has = " ".join(f"has_law = law_type:{k}" for k in others)
                        cases.append(f"\t\t\t\tAND = {{ var:$VAR$ ?= {listed[key]} owner = {{ OR = {{ {has} }} }} }}")
        ladder += ["\t\tAND = {", f"\t\t\t{types(movements)}", "\t\t\tOR = {", *cases, "\t\t\t}", "\t\t}"]
    rungs_n = " ".join(f"var:$VAR$ ?= {listed[key]}" for rungs in cfg.ORG_DEMAND_LADDERS.values() for rung in rungs
                       for key in rung if key in listed)
    way = types((*cfg.ORG_DEMAND_WIDENS, *cfg.ORG_DEMAND_NARROWS))
    out = []
    for name, liked in (("te_pa_gen_od_as_good", False), ("te_pa_gen_od_as_good_liked", True)):
        lines = _comment(
            f"Scope: a political movement, an organization; VAR names a record field holding a law's number "
            f"(ORG_DEMAND_LAWS), a law its government pledged. Another law of the group is in force, and its movement "
            f"does not stand for moving from it to the numbered one: it likes the law in force as well or better"
            f"{', and approves of it (above neutral)' if liked else ''}. On a breadth ladder (ORG_DEMAND_LADDERS) a type "
            f"with a way of its own is judged by the rung instead, as its Demand is: any law on the numbered law's rung "
            f"or farther its way.")
        lines += [f"{name} = {{", "\tOR = {", *ladder, "\t\tAND = {",
                  f"\t\t\tNOT = {{ AND = {{ {way} OR = {{ {rungs_n} }} }} }}", "\t\t\tOR = {"]
        for n, key, group in laws:
            like = (f" law_stance = {{ law = owner.active_law:{group}.type value > neutral }}" if liked else "")
            lines.append(f"\t\t\t\tAND = {{ var:$VAR$ ?= {n} owner = {{ NOT = {{ has_law = law_type:{key} }} }} NOT = {{ "
                         f"law_enactment_stance = {{ law = law_type:{key} value > neutral }} }}{like} }}")
        lines += ["\t\t\t}", "\t\t}", "\t}", "}"]
        out.append(_block(lines))
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Tariffs and the petition for a law or a tariff (Task 5b, spec §§ 8.1, 8.4)
# ---------------------------------------------------------------------------

# An import tariff level by its signed number (vanilla's keys; the Tax Code's CUSTOMS_LEVELS order).
TARIFF_LEVELS = {3: "max_tariffs", 2: "high_tariffs", 1: "low_tariffs", 0: "no_tariffs_or_subventions",
                 -1: "low_subventions", -2: "high_subventions", -3: "max_subventions"}

PETITION_PREAMBLE = """\
# The petition for a law or a tariff (Task 5b; te_pa_politics_effects.txt calls these). A tariff is one good's
# import level in the market, read through the capital's state goods as the Tax Code's customs reads it, and set
# as its customs sync sets one (set_import_tariff_level, in the hand-written te_pa_tariff_set_good, behind
# te_pa_tariffs_settable, which defers to the Tax Code's customs option). Goods are numbered by key from 1 (the
# index te_pa_g_<slot>_good carries), laws in the law table's order from 1.
"""


def render_tariff_values(plan: Plan) -> str:
    parts = [
        "# Each good a sector reads (Task 5b): its import tariff level in a country's market, -3 (max subventions) to",
        "# 3 (max tariffs), read through the capital's state goods, null-safe (sg:<good> ?=), as the Tax Code's",
        "# customs reads it; 0 when no level can be read (no capital, or no state goods for the good there). Whether",
        "# the trade policy lets the level collect is the hand-written readers' (te_pa_tariffs_bite).",
        "# te_pa_gen_tariff_<good> is country scope, te_pa_gen_firm_tariff_<good> the same from a company. A good no",
        "# market sets a tariff on (tradeable = no) reads 0.",
    ]
    out = [_block(parts)]
    for good in plan.read_goods():
        if good in plan.untradeable:
            lines = [f"te_pa_gen_tariff_{good} = {{ value = 0 }}"]
        else:
            lines = [f"te_pa_gen_tariff_{good} = {{", "\tvalue = 0"]
            for n, (level, key) in enumerate((lv, k) for lv, k in TARIFF_LEVELS.items() if lv != 0):
                keyword = "if" if n == 0 else "else_if"
                lines.append(f"\t{keyword} = {{ limit = {{ capital ?= {{ sg:{good} ?= {{ import_tariff_level = {key} }} }} }}"
                             f" value = {level} }}")
            lines.append("}")
        lines.append(f"te_pa_gen_firm_tariff_{good} = {{ value = 0 owner = {{ add = te_pa_gen_tariff_{good} }} }}")
        out.append(_block(lines))
    by_index = ["# Scope: a country. The import tariff level of the good numbered by its te_pa_tf_good (staged by the",
                "# caller), 0 for none or a good no sector reads.",
                "te_pa_gen_tariff_n = {", "\tvalue = 0"]
    for n, good in enumerate(plan.tariff_goods()):
        keyword = "if" if n == 0 else "else_if"
        by_index.append(f"\t{keyword} = {{ limit = {{ var:te_pa_tf_good ?= {plan.good_index(good)} }}"
                        f" value = te_pa_gen_tariff_{good} }}")
    out.append(_block(by_index + ["}"]))
    petition = ["# Scope: a country. The import tariff level of the good its petition's record names (te_pa_pt_good,",
                "# Task 5b), read at the answer without staging (te_pa_pt_tariff_met: an ask already met sets nothing);",
                "# 0 for none.",
                "te_pa_gen_tariff_pt = {", "\tvalue = 0"]
    for n, good in enumerate(plan.tariff_goods()):
        keyword = "if" if n == 0 else "else_if"
        petition.append(f"\t{keyword} = {{ limit = {{ var:te_pa_pt_good ?= {plan.good_index(good)} }}"
                        f" value = te_pa_gen_tariff_{good} }}")
    out.append(_block(petition + ["}"]))
    return "\n".join(out)


def render_petition_values(plan: Plan) -> str:
    index = ["# Each covered law's number in the law table (te_pa_stake_law, te_pa_pt_law and their kin), for the",
             "# hand-written script that names one law (the buyers' petition for Antitrust Enforcement)."]
    index += [f"te_pa_gen_law_index_{law.key} = {law.index}" for law in plan.laws]
    stance = ["# Scope: a company. Its side (-2 to 2) on the law its country's petition is about (the owner's",
              "# te_pa_pt_law, the law table's number): who stands for and against a petition for a law; 0 with none.",
              "# Its stance, or its side where the law could outlaw a cartel or take a charter (te_pa_gen_side_<law>, #2188).",
              "te_pa_gen_stance_petition = {", "\tvalue = 0"]
    for n, law in enumerate(plan.laws):
        keyword = "if" if n == 0 else "else_if"
        stance.append(f"\t{keyword} = {{ limit = {{ owner = {{ var:te_pa_pt_law ?= {law.index} }} }}"
                      f" value = {_side(law) if _signed(law) else f'te_pa_gen_stance_{law.key}'} }}")
    ig = ["# Scope: an interest group. Its stance on the law its country's petition is about (the owner's te_pa_pt_law),",
          "# +2 strongly approves to -2 strongly disapproves (law_stance), for an AI government's answer; 0 with none.",
          "te_pa_gen_ig_petition_stance = {", "\tvalue = 0"]
    for law in plan.laws:
        ig += [
            "\tif = {",
            f"\t\tlimit = {{ owner ?= {{ var:te_pa_pt_law ?= {law.index} }} }}",
            f"\t\tif = {{ limit = {{ law_stance = {{ law = law_type:{law.key} value > approve }} }} value = 2 }}",
            f"\t\telse_if = {{ limit = {{ law_stance = {{ law = law_type:{law.key} value > neutral }} }} value = 1 }}",
            f"\t\telse_if = {{ limit = {{ law_stance = {{ law = law_type:{law.key} value < disapprove }} }} value = -2 }}",
            f"\t\telse_if = {{ limit = {{ law_stance = {{ law = law_type:{law.key} value < neutral }} }} value = -1 }}",
            "\t}",
        ]
    return "\n".join([_block(index), _block(stance + ["}"]), _block(ig + ["}"])])


def render_petition_effects(plan: Plan) -> str:
    tariff = ["# Scope: a country (its market's owner, te_pa_tariffs_settable checked by the caller). The good numbered by",
              "# its variable VAR gets the import tariff level its variable LEVEL holds (0 to 3), through the",
              "# hand-written te_pa_tariff_set_good, which names the level and checks a treaty's ban.",
              "te_pa_gen_tariff_set = {"]
    for n, good in enumerate(plan.tariff_goods()):
        keyword = "if" if n == 0 else "else_if"
        tariff.append(f"\t{keyword} = {{ limit = {{ var:$VAR$ ?= {plan.good_index(good)} }}"
                      f" te_pa_tariff_set_good = {{ GOOD = {good} LEVEL = $LEVEL$ }} }}")
    # No law is started from script (2026-11-29: an AI government cancelled the enactment script started for a pledge,
    # the ai_keeps_enactment self-check's BROKEN line), so te_pa_gen_law_start is gone.
    return _block(tariff + ["}"])


def render_petition_triggers(plan: Plan) -> str:
    barred = ["# Scope: a country. A treaty in force bars it from a tariff on the good numbered by its variable VAR",
              "# (vanilla's no_tariffs article: te_bulk_tariff_barred, the All Goods rows' test).",
              "te_pa_gen_tariff_barred_n = {", "\tOR = {"]
    for good in plan.tariff_goods():
        barred.append(f"\t\tAND = {{ var:$VAR$ ?= {plan.good_index(good)}"
                      f" te_bulk_tariff_barred = {{ GOOD = {good} ARTICLE = no_tariffs }} }}")
    opened = ["# Scope: a country. It could move to the law numbered by its variable VAR (te_pa_gen_law_open_<law>): a",
              "# petition's law is still one it can take up.",
              "te_pa_gen_law_n_open = {", "\tOR = {"]
    for law in plan.laws:
        opened.append(f"\t\tAND = {{ var:$VAR$ ?= {law.index} te_pa_gen_law_open_{law.key} = yes }}")
    return "\n".join([_block(barred + ["\t}", "}"]), _block(opened + ["\t}", "}"]), render_ai_will_do(plan)])


def render_ai_will_do(plan: Plan) -> str:
    """Each catalog law's ai_will_do (private_actors_config.AI_WILL_DO_MIRROR) as a country trigger, and the dispatch
    by number an AI government's answer reads (te_pa_ai_withhold_law)."""
    mirrored = [law for law in plan.laws if law.key in cfg.AI_WILL_DO_MIRROR]
    out = [
        "# Scope: a country. The law's own rule for when an AI country enacts it (its ai_will_do, mirrored as written",
        "# in private_actors_config.AI_WILL_DO_MIRROR; vanilla's AI enacts no law whose ai_will_do is false). One for",
        "# each law of the catalog that has one.",
    ]
    for law in mirrored:
        out += ["", f"# {law.index}. {law.key}", f"te_pa_gen_law_ai_will_{law.key} = {{",
                f"\t{cfg.AI_WILL_DO_MIRROR[law.key]}", "}"]
    rules_out = [
        "# Scope: a country. The law numbered by its variable VAR is one its ai_will_do rules out now",
        "# (te_pa_gen_law_ai_will_<law> false): an AI government stands aside from a petition for it",
        "# (te_pa_ai_withhold_law, reason 17). A law with no ai_will_do is never ruled out here.",
        "te_pa_gen_law_n_ai_rules_out = {",
    ]
    if mirrored:
        rules_out.append("\tOR = {")
        rules_out += [f"\t\tAND = {{ var:$VAR$ ?= {law.index} te_pa_gen_law_ai_will_{law.key} = no }}"
                      for law in mirrored]
        rules_out.append("\t}")
    else:
        rules_out.append("\tvar:$VAR$ ?= 0  # no law of the catalog has an ai_will_do: no number is 0")
    return _block(out) + "\n" + _block(rules_out + ["}"])
# Technology (plan Task 7; te_pa_tech_effects.txt is their caller)
# ---------------------------------------------------------------------------

TECH_PREAMBLE = """\
# Technology (Task 7, spec §§ 10.1-10.3; te_pa_tech_effects.txt calls these). add_technology_progress takes a literal
# amount and script has no technology iterator, so each technology has its line here, by its number among every
# researchable technology (by key from 1; te_pa_ledger_tech names it), on covert tech theft's pattern
# (covert_tech_grant_era_<N>, gen_covert_tech_theft.py). Each is reached only from a firm whose goal is A Technical
# Lead and for which it is worth scoring (te_pa_tech_worth: a laboratory, or a gap), so no other firm pays for them.
#
# Scope: a company, its turn (te_pa_do_research), with te_pa_rs_tech the technology and te_pa_rs_steps the grant in
# research_steps-ths of its base (te_pa_rs_steps_value). Each era's ladder gives the rung's literal progress to the
# home country, never more than research_share of the era's cost times the laboratory's and the open laws' most
# (private_actors_config.NUMBERS), and records it in te_pa_rs_amt; te_pa_debug_research_arm, _low, _hit and _read are the
# firm_research self-check's (te_pa_debug_effects.txt), which read has_technology_progress at a quarter and three
# quarters of the rung.
"""


def render_research(plan: Plan) -> str:
    grant = ["te_pa_gen_research_grant = {"]
    for position, tech in enumerate(plan.research):
        keyword = "if" if position == 0 else "else_if"
        grant += [f"\t{keyword} = {{", f"\t\tlimit = {{ var:te_pa_rs_tech ?= {tech.index} }}",
                  f"\t\tte_pa_gen_research_era_{tech.era} = {{ TECH = {tech.key} }}", "\t}"]
    parts = [_block(grant + ["}"])]
    top = plan.research_max_steps()
    for era in sorted({tech.era for tech in plan.research}):
        lines = [f"# Era {era}: research_share of {plan.era_costs[era]} is {_fmt(float(plan.research_base(era)))} "
                 f"at {cfg.NUMBERS['research_steps']} steps.",
                 f"te_pa_gen_research_era_{era} = {{"]
        rungs = [(steps, plan.research_amount(era, steps)) for steps in range(top, 0, -1)]
        rungs = [(steps, amount) for steps, amount in rungs if amount > 0]
        # The self-check's ladders and verdict go once around the rungs: inside them, each technology's copy of this
        # effect carried them once a rung.
        lines += ["\tif = {", f"\t\tlimit = {{ var:te_pa_rs_steps >= {rungs[-1][0]} }}",
                  "\t\tte_pa_debug_research_arm = { TECH = $TECH$ }"]
        for position, (steps, amount) in enumerate(rungs):
            keyword = "if" if position == 0 else "else_if"
            lines += [
                f"\t\t{keyword} = {{",
                f"\t\t\tlimit = {{ var:te_pa_rs_steps >= {steps} }}",
                f"\t\t\tte_pa_debug_research_low = {{ TECH = $TECH$ LOW = {amount // 4} }}",
                f"\t\t\towner = {{ add_technology_progress = {{ technology = $TECH$ progress = {amount} }} }}",
                f"\t\t\tset_variable = {{ name = te_pa_rs_amt value = {amount} }}",
                f"\t\t\tte_pa_debug_research_hit = {{ TECH = $TECH$ AMT = {amount} HIT = {amount * 3 // 4} }}",
                "\t\t}",
            ]
        lines += ["\t\tte_pa_debug_research_read = { TECH = $TECH$ }", "\t}"]
        parts.append(_block(lines + ["}"]))
    sector_techs = [plan.research_tech(key) for key in plan.techs]
    find = [
        "# Scope: a company, its turn (te_pa_tech_pick), with te_pa_sp_cand one of its theft candidates: the technology's",
        "# key to te_pa_steal_find, which looks for a rival's country holding it (only the sectors' technologies are",
        "# candidates).",
        "te_pa_gen_steal_find = {",
    ]
    steal = [
        "# Scope: a company, its turn (te_pa_do_steal), with te_pa_sp_tech the technology found: the theft's literal",
        "# progress (steal_share of the era's cost) to the home country, recorded in te_pa_sp_amt.",
        "te_pa_gen_steal_grant = {",
    ]
    for position, tech in enumerate(sector_techs):
        keyword = "if" if position == 0 else "else_if"
        amount = plan.steal_amount(tech.era)
        find += [f"\t{keyword} = {{", f"\t\tlimit = {{ var:te_pa_sp_cand ?= {tech.index} }}",
                 f"\t\tte_pa_steal_find = {{ TECH = {tech.key} }}", "\t}"]
        steal += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ var:te_pa_sp_tech ?= {tech.index} }}",
            f"\t\towner = {{ add_technology_progress = {{ technology = {tech.key} progress = {amount} }} }}",
            f"\t\tset_variable = {{ name = te_pa_sp_amt value = {amount} }}",
            "\t}",
        ]
    parts.append(_block(find + ["}"]))
    parts.append(_block(steal + ["}"]))
    return "\n".join(parts)


LAB_PREAMBLE = """\
# The laboratory (Task 7, spec § 10.2). A firm type's modifier (te_pa_gen_modifiers.txt): te_pa_lab_<type>, "<company>
# Laboratory", the throughput of each of its building types in the home country at strength 100.
#
# Scope: a company holding a laboratory, from the quarter (te_pa_lab_quarter), with its owner as ROOT (an
# add_modifier's multiplier resolves against ROOT). Replaces the firm's laboratory modifier at te_pa_lab_mult (its
# strength over 100 times the Intellectual Property law's factor, te_pa_lab_mult_value), which a country variable a
# type holds (te_pa_lm_<type>), as the cartel's does; at 0 (a law that gives no edge) it only comes off.
"""


def render_lab_effects(plan: Plan) -> str:
    apply = ["te_pa_gen_lab_apply = {", "\tsave_scope_as = te_pa_gen_lab_firm"]
    remove = [
        "# Scope: a company. Takes its laboratory modifier off its owner (the laboratory has ended, or the firm is cleared).",
        "te_pa_gen_lab_remove = {",
    ]
    remove_all = [
        "# Scope: a country. Takes every firm type's laboratory modifier off it: the teardown (the rule switched off),",
        "# which also reaches a modifier whose firm has gone.",
        "te_pa_gen_lab_remove_all = {",
    ]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        name, var = f"{LAB_PREFIX}{s.company}", f"{LAB_MULT_PREFIX}{s.company}"
        apply += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
            "\t\towner = {",
            f"\t\t\tremove_modifier = {name}",
            f"\t\t\tset_variable = {{ name = {var} value = scope:te_pa_gen_lab_firm.var:te_pa_lab_mult }}",
            "\t\t\tif = {",
            f"\t\t\t\tlimit = {{ var:{var} > 0 }}",
            f"\t\t\t\tadd_modifier = {{ name = {name} multiplier = var:{var} }}",
            "\t\t\t}",
            "\t\t}",
            "\t}",
        ]
        remove += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
            f"\t\towner = {{ remove_modifier = {name} }}",
            "\t}",
        ]
        remove_all.append(f"\tremove_modifier = {name}")
    return "\n".join(_block(part + ["}"]) for part in (apply, remove, remove_all))


RELIEF_PREAMBLE = """\
# Relief (Task 8, spec § 11.2). A firm type's relief line (te_pa_gen_modifiers.txt): te_pa_relief_<type>, "<company>
# Relief Line", country_expenses_add = 1 with the Budget breakdown's mirror.
#
# Scope: a company whose relief line is paid weekly, from the quarter (te_pa_relief_firm_quarter), with its owner as
# ROOT (an add_modifier's multiplier resolves against ROOT). Replaces the firm's relief modifier at te_pa_rl_weekly
# (the line's weekly cost, pounds), which a country variable a type holds (te_pa_rm_<type>), as the cartel's does.
"""


def render_relief_effects(plan: Plan) -> str:
    apply = ["te_pa_gen_relief_apply = {", "\tsave_scope_as = te_pa_gen_relief_firm"]
    remove = [
        "# Scope: a company. Takes its relief line's modifier off its owner (the line has ended, is prepaid, or the firm",
        "# is cleared).",
        "te_pa_gen_relief_remove = {",
    ]
    remove_all = [
        "# Scope: a country. Takes every firm type's relief line modifier off it: the teardown (the rule switched off),",
        "# which also reaches a modifier whose firm has gone.",
        "te_pa_gen_relief_remove_all = {",
    ]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        name, var = f"{RELIEF_PREFIX}{s.company}", f"{RELIEF_MULT_PREFIX}{s.company}"
        apply += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
            "\t\towner = {",
            f"\t\t\tremove_modifier = {name}",
            f"\t\t\tset_variable = {{ name = {var} value = scope:te_pa_gen_relief_firm.var:te_pa_rl_weekly }}",
            "\t\t\tif = {",
            f"\t\t\t\tlimit = {{ var:{var} > 0 }}",
            f"\t\t\t\tadd_modifier = {{ name = {name} multiplier = var:{var} }}",
            "\t\t\t}",
            "\t\t}",
            "\t}",
        ]
        remove += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}",
            "\t\towner = {",
            f"\t\t\tremove_modifier = {name}",
            f"\t\t\tset_variable = {{ name = {var} value = 0 }}",
            "\t\t}",
            "\t}",
        ]
        remove_all.append(f"\tremove_modifier = {name}")
    return "\n".join(_block(part + ["}"]) for part in (apply, remove, remove_all))


LIFT_PREAMBLE = """\
# Scope: a state, from the state pulse (te_pa_relief_state_monthly: ROOT is the state). Replaces the state's relief
# lift (te_pa_relief_lift_<type>, "<company> Relief Works"), the one of the type numbered te_pa_st_lift_type
# (te_pa_g_type), while te_pa_st_lift_on is 1; takes it off otherwise.
"""


def render_lift_effects(plan: Plan) -> str:
    apply = ["te_pa_gen_lift_apply = {"]
    remove_all = [
        "# Scope: a state. Takes every type's relief lift off it: the teardown, a lift that has ended, and a state whose",
        "# lift's type number has changed (a sector added to this file renumbers the types after it).",
        "te_pa_gen_lift_remove_all = {",
    ]
    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        name = f"{RELIEF_LIFT_PREFIX}{s.company}"
        apply += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ var:te_pa_st_lift_type ?= {position + 1} }}",
            f"\t\tremove_modifier = {name}",
            "\t\tif = {",
            "\t\t\tlimit = { var:te_pa_st_lift_on ?= 1 }",
            f"\t\t\tadd_modifier = {{ name = {name} }}",
            "\t\t}",
            "\t}",
        ]
        remove_all.append(f"\tremove_modifier = {name}")
    return _block(apply + ["}"]) + "\n" + _block(remove_all + ["}"])


CONCESSION_PREFIX_DOC = """\
# Concessions abroad (Task 9, spec § 7.1; te_pa_abroad_effects.txt calls these). A state holds at most two concessions,
# slots 1 and 2, each with its firm type's number (te_pa_c<N>_type, te_pa_g_type). Scope: a state, from the state pulse
# (te_pa_cn_state_monthly: ROOT is the state, which an add_modifier's multiplier resolves against). te_pa_gen_cn_apply
# replaces slot N's concession modifier (te_pa_concession_<type>, "<company> Concession": the construction efficiency
# of its type's building groups in the state, the draw of investment) at te_pa_st_cn_mult<N>, while that is above 0
# (a slot under a legal basis and not kept quietly, te_pa_cn_mult_write); takes it off otherwise. The pulse runs
# slot 2 before slot 1 and folds slot 2's multiplier into slot 1's when the two are one type, so a same-named add
# never stacks. te_pa_gen_post_apply does the same for a trading post's colony growth on the home country's colony
# state in the region (te_pa_post_<type>, "<company> Trading Post", te_pa_st_post_type at te_pa_st_post_mult).
#
# Scope: a company (te_pa_do_open_concession, its turn). te_pa_gen_cn_search passes its main building type and the main
# maker of that type's first input (Plan.input_maker) to te_pa_cn_search_sites, which looks for the state to open in.
# Issue #2490: under Cheaper Inputs the type is the one its inputs are read from (te_pa_g_in_main: the main type the goal
# was set with), under any other goal its main type in force (te_pa_g_main), each a ladder over its candidates.
"""


def render_concession_effects(plan: Plan) -> str:
    apply = ["te_pa_gen_cn_apply = {"]
    remove_all = [
        "# Scope: a state. Takes every type's concession modifier off it: the teardown, a slot whose type number has",
        "# changed (a sector added to this file renumbers the types after it).",
        "te_pa_gen_cn_remove_all = {",
    ]
    post = ["te_pa_gen_post_apply = {"]
    post_remove = [
        "# Scope: a state. Takes every type's trading post off it: the teardown, a type number changed.",
        "te_pa_gen_post_remove_all = {",
    ]
    search = ["te_pa_gen_cn_search = {"]

    def call(b, indent):
        return [f"{indent}te_pa_cn_search_sites = {{ MAIN = {b} IN = {plan.input_maker(b)} }}"]

    for position, s in enumerate(plan.sectors):
        keyword = "if" if position == 0 else "else_if"
        name, post_name = f"{CONCESSION_PREFIX}{s.company}", f"{POST_PREFIX}{s.company}"
        apply += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ var:te_pa_c$N$_type ?= {position + 1} }}",
            f"\t\tremove_modifier = {name}",
            "\t\tif = {",
            "\t\t\tlimit = {",
            "\t\t\t\thas_variable = te_pa_st_cn_mult$N$",
            "\t\t\t\tvar:te_pa_st_cn_mult$N$ > 0",
            "\t\t\t}",
            f"\t\t\tadd_modifier = {{ name = {name} multiplier = var:te_pa_st_cn_mult$N$ }}",
            "\t\t}",
            "\t}",
        ]
        remove_all.append(f"\tremove_modifier = {name}")
        post += [
            f"\t{keyword} = {{",
            f"\t\tlimit = {{ var:te_pa_st_post_type ?= {position + 1} }}",
            f"\t\tremove_modifier = {post_name}",
            "\t\tif = {",
            "\t\t\tlimit = {",
            "\t\t\t\thas_variable = te_pa_st_post_mult",
            "\t\t\t\tvar:te_pa_st_post_mult > 0",
            "\t\t\t}",
            f"\t\t\tadd_modifier = {{ name = {post_name} multiplier = var:te_pa_st_post_mult }}",
            "\t\t}",
            "\t}",
        ]
        post_remove.append(f"\tremove_modifier = {post_name}")
        search += [f"\t{keyword} = {{", f"\t\tlimit = {{ is_company_type = company_type:{s.company} }}"]
        if len(plan.ladder(s)) == 1:
            b = plan.ladder(s)[0]
            search.append(f"\t\tte_pa_cn_search_sites = {{ MAIN = {b} IN = {plan.input_maker(b)} }}")
        else:
            search += ["\t\tif = {", "\t\t\tlimit = { var:te_pa_goal ?= 1 }",
                       *_main_ladder(plan, s, "te_pa_g_in_main", call, "\t\t\t"), "\t\t}", "\t\telse = {",
                       *_main_ladder(plan, s, "te_pa_g_main", call, "\t\t\t"), "\t\t}"]
        search.append("\t}")
    return "\n".join([
        _block(apply + ["}"]), _block(remove_all + ["}"]), _block(post + ["}"]), _block(post_remove + ["}"]),
        _block(search + ["}"]),
    ])


def render_research_values(plan: Plan) -> str:
    lines = [
        "# Scope: a country. The number of the technology it is researching (every researchable technology by key, from 1),",
        "# while it lacks it and holds its prerequisites, named rather than read through can_research, as covert tech",
        "# theft's current-research branch is (a save can research a technology whose prerequisite came later, #1244); 0",
        "# when none. A Favored firm's research goes there first, and every firm's under State Intellectual Property",
        "# (Task 7, §§ 4.7, 10.3).",
        "te_pa_gen_research_now = {",
        "\tvalue = 0",
    ]
    for position, tech in enumerate(plan.research):
        keyword = "if" if position == 0 else "else_if"
        held = "".join(f" has_technology_researched = {p}" for p in tech.prereqs)
        lines.append(f"\t{keyword} = {{ limit = {{ is_researching_technology = {tech.key}"
                     f" NOT = {{ has_technology_researched = {tech.key} }}{held} }} value = {tech.index} }}")
    return _block(lines + ["}"])


# ---------------------------------------------------------------------------
# Favor (the third pass's Favor track; te_pa_favor_effects.txt calls these)
# ---------------------------------------------------------------------------

FAVOR_PREAMBLE = """\
# Favor (the third pass; docs/systems/mod_systems/private_actors.md § Favor; te_pa_favor_effects.txt calls these). A
# law pays a firm Favor once per law group in te_pa_favor_again_years: the groups are numbered from 1 in the law
# table's order (the trade policies' group among them), and a firm keeps the month it last earned for each group
# (te_pa_fv_lg_<n>). The caller stages the group's number on the firm as te_pa_fv_g.
"""


def favor_groups(plan: Plan) -> list[str]:
    """The covered law groups, in the order their first law appears in the law table, numbered from 1."""
    groups: list[str] = []
    for law in plan.laws:
        if law.group not in groups:
            groups.append(law.group)
    return groups


def render_favor(plan: Plan) -> tuple[str, str, str]:
    """Favor's generated readers: (values, effects, triggers)."""
    groups = favor_groups(plan)
    value = ["# Scope: a country. The number of the law group of the law its te_pa_fv_law numbers (the law table's",
             "# number, staged by the caller); 0 for none.",
             "te_pa_gen_fv_law_group = {", "\tvalue = 0"]
    for n, group in enumerate(groups, start=1):
        keyword = "if" if n == 1 else "else_if"
        tests = " ".join(f"var:te_pa_fv_law ?= {law.index}" for law in plan.laws if law.group == group)
        value.append(f"\t{keyword} = {{ limit = {{ OR = {{ {tests} }} }} value = {n} }}  # {group}")
    value.append("}")
    stamp = ["# Scope: a company, its te_pa_fv_g staged. The month it earned Favor for a law of that group.",
             "te_pa_gen_fv_lg_stamp = {"]
    for n in range(1, len(groups) + 1):
        keyword = "if" if n == 1 else "else_if"
        stamp.append(f"\t{keyword} = {{ limit = {{ var:te_pa_fv_g ?= {n} }}"
                     f" set_variable = {{ name = te_pa_fv_lg_{n} value = te_history_month_index }} }}")
    stamp.append("}")
    clear = ["# Scope: a company. Every group's month goes (the firm's clear).", "te_pa_gen_fv_lg_clear = {"]
    clear += [f"\tte_pa_drop = {{ VAR = te_pa_fv_lg_{n} }}" for n in range(1, len(groups) + 1)]
    clear.append("}")
    shift = ["# Scope: a company (scope:te_pa_home holding te_pa_off_gap). Every group's month moves on by the months",
             "# the rule was off (te_pa_favor_resume).", "te_pa_gen_fv_lg_shift = {"]
    shift += [f"\tte_pa_month_shift = {{ VAR = te_pa_fv_lg_{n} }}" for n in range(1, len(groups) + 1)]
    shift.append("}")
    recent = ["# Scope: a company, its te_pa_fv_g staged. It earned Favor for a law of that group within",
              "# te_pa_favor_again_years (te_pa_fv_again_cut, the month that span began).",
              "te_pa_gen_fv_lg_recent = {", "\tOR = {"]
    recent += [f"\t\tAND = {{ var:te_pa_fv_g ?= {n} has_variable = te_pa_fv_lg_{n} var:te_pa_fv_lg_{n} > te_pa_fv_again_cut }}"
               for n in range(1, len(groups) + 1)]
    recent += ["\t}", "}"]
    return (FAVOR_PREAMBLE + _block(value),
            FAVOR_PREAMBLE + "\n".join([_block(stamp), _block(clear), _block(shift)]),
            FAVOR_PREAMBLE + _block(recent))


FAVOR_INVEST_PREAMBLE = """\
# Favor's Invest Here (docs/superpowers/specs/2026-11-30-pa-favor-requests-design.md § 1; private_actors.md § Favor).
# State scope, the firm saved as scope:te_pa_fv_inv_firm (its type numbered te_pa_g_type), one branch a firm type, over
# its building types that are not a flagship (Sector.plain: the buildings its concession's pull reaches):
#   te_pa_gen_fv_inv_could  one level of one of them can be built here now (can_construct_building): the state card
#                           lists the firm, and the request is open
#   te_pa_gen_fv_inv_holds  the state has one of them already, or the resource one of them stands on
#                           (has_potential_resource, for a building under private_actors_config.RESOURCE_GROUPS); with
#                           neither, the price's +0.5 (te_pa_fv_inv_against)
"""


def favor_invest_resource(plan: Plan, building: str) -> bool:
    """Invest Here: the building stands on a resource of the state (a group of cfg.RESOURCE_GROUPS in its chain)."""
    return bool(set((plan.chains or {}).get(building, ())) & set(cfg.RESOURCE_GROUPS))


def render_favor_invest_triggers(plan: Plan) -> str:
    """Invest Here's two state readings by the firm's type (FAVOR_INVEST_PREAMBLE)."""
    could, holds = [], []
    for s in plan.sectors:
        if not s.plain:
            continue
        head = f"\t\tAND = {{ scope:te_pa_fv_inv_firm = {{ var:te_pa_g_type ?= {plan.type_index(s.company)} }} OR = {{"
        could.append(head + "".join(f" can_construct_building = {b}" for b in s.plain) + f" }} }}  # {s.company}")
        tests = [f" has_building = {b}" for b in s.plain]
        tests += [f" has_potential_resource = {b}" for b in s.plain if favor_invest_resource(plan, b)]
        holds.append(head + "".join(tests) + f" }} }}  # {s.company}")
    out = []
    for name, cases in (("te_pa_gen_fv_inv_could", could), ("te_pa_gen_fv_inv_holds", holds)):
        lines = [f"{name} = {{"]
        lines += ["\tOR = {", *cases, "\t}"] if cases else ["\talways = no"]
        out.append(_block(lines + ["}"]))
    return FAVOR_INVEST_PREAMBLE + "\n".join(out)


FAVOR_ROUTES_PREAMBLE = """\
# Favor's three more routes (P2 of the 2026-12-03 play-test notes; te_pa_favor_effects.txt § P2, private_actors.md
# § Favor). Each reads what the firm wants by the number its readings carry:
#   te_pa_gen_fv_tech_held     company scope: the technology it named (te_pa_fv_tw, a research index: one of its
#                              type's technologies, Sector.techs) is researched by its country
#   te_pa_gen_fv_mk_buys       company scope, scope:te_pa_fv_mk_p a country: that country's market imports its main
#                              output (te_pa_g_out_good: a traded output, Plan.reach_goods)
#   te_pa_gen_fv_mk_good       treaty article scope, scope:te_pa_fv_mk_firm a firm: the article's good is its main
#                              output (no tariffs; input_goods = g:<good>, as te_bulk_tariff_barred reads it)
# The self-check favor_market_goods counts the goods an article reads as its own (te_pa_gen_values.txt):
#   te_pa_gen_fv_mk_goods_n    treaty article scope: how many of the goods input_goods reads true for (1 for a
#                              promise of no tariffs if the read works; 0 or more than 1 if it does not)
"""


def render_favor_route_triggers(plan: Plan) -> str:
    """Favor's three more routes' generated readers (FAVOR_ROUTES_PREAMBLE)."""
    techs = sorted({t for s in plan.sectors for t in s.techs}, key=plan.research_index)
    held = ["te_pa_gen_fv_tech_held = {", "\tOR = {"]
    held += [f"\t\tAND = {{ var:te_pa_fv_tw ?= {plan.research_index(t)} owner = {{ has_technology_researched = {t} }} }}"
             for t in techs]
    held += ["\t\talways = no", "\t}", "}"]
    goods = plan.reach_goods()
    buys = ["te_pa_gen_fv_mk_buys = {", "\tOR = {"]
    buys += [f"\t\tAND = {{ var:te_pa_g_out_good ?= {plan.good_index(g)}"
             f" scope:te_pa_fv_mk_p = {{ market ?= {{ mg:{g} ?= {{ market_goods_imports > 0 }} }} }} }}" for g in goods]
    buys += ["\t\talways = no", "\t}", "}"]
    good = ["te_pa_gen_fv_mk_good = {", "\tOR = {"]
    good += [f"\t\tAND = {{ scope:te_pa_fv_mk_firm = {{ var:te_pa_g_out_good ?= {plan.good_index(g)} }}"
             f" input_goods = g:{g} }}" for g in goods]
    good += ["\t\talways = no", "\t}", "}"]
    return FAVOR_ROUTES_PREAMBLE + "\n".join(_block(b) for b in (held, buys, good))


def render_favor_route_values(plan: Plan) -> str:
    """The self-check favor_market_goods' count (FAVOR_ROUTES_PREAMBLE): an article's goods, every good tried."""
    count = ["# Favor's export market (P2 of the 2026-12-03 play-test notes): how many goods a treaty article reads as its",
             "# own (input_goods), for the self-check favor_market_goods (te_pa_fv_mk_selfcheck).",
             "te_pa_gen_fv_mk_goods_n = {", "\tvalue = 0"]
    count += [f"\tif = {{ limit = {{ input_goods = g:{g} }} add = 1 }}" for g in plan.goods]
    count += ["}"]
    return _block(count)


RIVAL_PREAMBLE = """\
# Rivals (private_actors.md § Rivals; pa5-rivals): who is a competitor (te_pa_rv_competitor). Company scope, THIS the
# candidate and scope:te_pa_firm the attacker at its turn, each read by its type's number (te_pa_g_type, which its turn
# writes: a firm not yet read has none and competes with no one). Two firms of a country compete where one works a
# building type (its building_types, a flagship aside: Sector.plain) that the other works or may extend into (its
# extension_building_types, Sector.extensions: an industry charter adds one, and no trigger reads a charter). An
# extension both may take and neither works makes no rivals.
#   te_pa_gen_rv_works_<building>  its type works the building
#   te_pa_gen_rv_near_<building>   its type works it or may extend into it
#   te_pa_gen_rv_shares            THIS and scope:te_pa_firm compete: one branch a type, over the buildings it works
#                                  (the attacker works or may extend into one) and those it may extend into (the
#                                  attacker works one)
"""


def rival_buildings(plan: Plan) -> tuple[dict, dict]:
    """The competitor test's two readings by building type: the firm types that work it (Sector.plain), and those
    that work it or may extend into it (Sector.extensions too), each a sorted list of type numbers."""
    works: dict[str, set] = {}
    near: dict[str, set] = {}
    for s in plan.sectors:
        n = plan.type_index(s.company)
        for b in s.plain:
            works.setdefault(b, set()).add(n)
            near.setdefault(b, set()).add(n)
        for b in s.extensions:
            near.setdefault(b, set()).add(n)
    return ({b: sorted(v) for b, v in works.items()}, {b: sorted(v) for b, v in near.items()})


def rival_terms(plan: Plan) -> dict[str, list[tuple[str, str]]]:
    """Each firm type's tests of the attacker, ("near" or "works", building): each building it works that another
    type works or may extend into, and each it may extend into that another type works."""
    works, near = rival_buildings(plan)
    out = {}
    for s in plan.sectors:
        n = plan.type_index(s.company)
        terms = [("near", b) for b in s.plain if set(near.get(b, ())) - {n}]
        terms += [("works", b) for b in s.extensions if set(works.get(b, ())) - {n}]
        out[s.company] = terms
    return out


def rival_partners(plan: Plan) -> dict[str, set[str]]:
    """The firm types each competes with, as te_pa_gen_rv_shares reads them (for the tests and the counts)."""
    works, near = rival_buildings(plan)
    by_index = {plan.type_index(s.company): s.company for s in plan.sectors}
    out = {}
    for company, terms in rival_terms(plan).items():
        found = set()
        for kind, b in terms:
            found |= set((near if kind == "near" else works)[b])
        out[company] = {by_index[m] for m in found} - {company}
    return out


def render_rival_triggers(plan: Plan) -> str:
    """The competitor test (RIVAL_PREAMBLE)."""
    works, near = rival_buildings(plan)
    table = rival_terms(plan)
    used: set[tuple[str, str]] = set()
    cases = []
    for s in plan.sectors:
        terms = table[s.company]
        if not terms:
            continue
        used |= set(terms)
        tests = "".join(f" te_pa_gen_rv_{kind}_{b.removeprefix('building_')} = yes" for kind, b in terms)
        cases.append(f"\t\tAND = {{ var:te_pa_g_type ?= {plan.type_index(s.company)} scope:te_pa_firm = {{ OR = {{"
                     f"{tests} }} }} }}  # {s.company}")
    out = []
    for kind, b in sorted(used, key=lambda t: (t[1], t[0])):
        numbers = (near if kind == "near" else works)[b]
        out.append(_block([f"te_pa_gen_rv_{kind}_{b.removeprefix('building_')} = {{",
                           "\tOR = {" + "".join(f" var:te_pa_g_type ?= {m}" for m in numbers) + " }", "}"]))
    lines = ["te_pa_gen_rv_shares = {"]
    lines += ["\tOR = {", *cases, "\t}"] if cases else ["\talways = no"]
    out.append(_block(lines + ["}"]))
    return RIVAL_PREAMBLE + "\n".join(out)


def render_effects(plan: Plan) -> str:
    return "\n".join([
        HEADER + EFFECTS_PREAMBLE,
        render_assess(plan),
        GOOD_HELPERS,
        TECH_HELPERS,
        render_tech_cache(plan),
        LAW_PICK_PREAMBLE + render_law_pick(plan),
        LAW_HELPERS,
        render_law_selfcheck(plan),
        SEAT_PREAMBLE + render_seat_pick(plan),
        HQ_PREAMBLE + render_hq_find(plan),
        render_main_pick(plan),
        render_hold_effects(plan),
        WORLD_PREAMBLE + render_world_prod_cache(plan),
        TRUST_PREAMBLE + render_cartel_effects(plan),
        CUT_PREAMBLE + render_cut_effects(plan),
        FOUND_PREAMBLE + render_found_effects(plan),
        render_found_pick(plan),
        render_next_picks(plan),
        TOWN_PREAMBLE + render_town_effects(plan),
        LABOR_PICK_PREAMBLE + render_labor_law_pick(plan),
        CAMPAIGN_PREAMBLE + render_campaign_effects(plan),
        MOVEMENT_MONEY_PREAMBLE + render_movement_money_effects(plan),
        EXPAND_PREAMBLE + render_expand(plan),
        CHARTER_PREAMBLE + render_charter(plan),
        CHARTER_REMOVE_PREAMBLE + render_charter_remove(plan),
        POLITICS_PREAMBLE + render_politics_effects(plan),
        render_tip_effects(plan),
        PETITION_PREAMBLE + render_petition_effects(plan),
        render_say_no(plan)[0],
        render_pledge_from_effects(plan),
        TECH_PREAMBLE + render_research(plan),
        LAB_PREAMBLE + render_lab_effects(plan),
        RELIEF_PREAMBLE + render_relief_effects(plan),
        LIFT_PREAMBLE + render_lift_effects(plan),
        CONCESSION_PREFIX_DOC + render_concession_effects(plan),
        render_wage_walk(plan),
        render_favor(plan)[1],
        render_ma_host_effects(plan),
        render_org_name_effects(plan),
        render_lc_effects(plan),
        render_pv_effects(plan),
        render_ps_row_copy(),
        render_ps_ai(),
        render_un_vote_tt(),
    ])


def render_version_trigger(plan: Plan) -> str:
    """te_pa_gen_ver_compatible: a mark holds a version the present one strictly extends."""
    lines = [
        "# Any scope. The variable VAR holds an earlier version the present numbering strictly extends",
        "# (private_actors_config.COMPATIBLE_VERSIONS, each checked by the generator: the present lists with the laws",
        "# cut to the count it numbered hash to it), so every number written under it names the same thing now: the",
        "# mark is re-stamped and its firms assessed afresh, with nothing lapsed (te_pa_gen_ver_check,",
        "# te_pa_gen_ver_state, te_pa_gen_ver_old). False when VAR is unset or holds any other version.",
        "te_pa_gen_ver_compatible = {",
    ]
    versions = plan.compatible_versions()
    if versions:
        lines.append("\tOR = {")
        lines += [f"\t\tvar:$VAR$ ?= {version}  # {cfg.COMPATIBLE_VERSIONS[version]} laws numbered" for version in versions]
        lines.append("\t}")
    else:
        lines.append("\tvar:$VAR$ ?= 0  # none listed: a version is five digits, so 0 never matches")
    return _block(lines + ["}"])


def render_triggers(plan: Plan) -> str:
    parts = [HEADER]
    parts.append(render_version_trigger(plan))
    parts.append("# Scope: a company. Its sector has the feature (the flag te_pa_gen_assess wrote).\n")
    for name, feature in cfg.FEATURES.items():
        parts.append(_block(_comment(f"{name}: {feature.why}") + [f"te_pa_gen_is_{name} = {{ var:te_pa_g_f_{name} ?= 1 }}"]))
    parts.append("# Scope: a company. A type that is not a firm (private_actors_config.EXCLUDED_COMPANY_TYPES).\n"
                 "te_pa_gen_excluded_type = {\n\tOR = {\n"
                 + "".join(f"\t\tis_company_type = company_type:{c}\n" for c in sorted(cfg.EXCLUDED_COMPANY_TYPES))
                 + "\t}\n}\n")
    parts.append(
        "# Scope: a country. It could move to the law: not in force, available on the country's law object\n"
        "# (law_is_available), its one unlocking technology held where it has one, and its can_enact met where it\n"
        "# has one (private_actors_config.CAN_ENACT_MIRROR). te_pa_gen_law_selfcheck checks the first reading. Its\n"
        "# group's change_allowed_trigger where the group has one, read from the merged data (the trade policies':\n"
        "# no change under forced_market_opening, a lost Open Market war's five years). A trade policy open only\n"
        "# from a closed one (TRADE_POLICIES' only_from_closed: Mercantilism) also needs a closed policy in force.\n"
    )
    closed_policies = [key for key, policy in cfg.TRADE_POLICIES.items() if not policy.candidate]
    for law in plan.laws:
        lines = [
            f"te_pa_gen_law_open_{law.key} = {{",
            f"\tNOT = {{ has_law = law_type:{law.key} }}",
            f"\tany_law = {{ type = law_type:{law.key} law_is_available = yes }}",
        ]
        if len(law.techs) == 1:
            lines.append(f"\thas_technology_researched = {law.techs[0]}")
        if law.key in cfg.CAN_ENACT_MIRROR:
            lines.append(f"\t{cfg.CAN_ENACT_MIRROR[law.key]}")
        if law.gate:
            lines.append(f"\t{law.gate}")
        if law.group == cfg.TRADE_POLICY_GROUP and cfg.TRADE_POLICIES[law.key].only_from_closed:
            lines.append("\tOR = {" + "".join(f" has_law = law_type:{key}" for key in closed_policies) + " }")
        lines.append("}")
        parts.append(_block(lines))
    parts.append(render_enacting_groups(plan))
    closed = ["# Scope: a country. It is enacting a trade policy no firm asks for, one closed to trade",
              "# (private_actors_config.TRADE_POLICIES): te_pa_trade_enacting_burden_value's case. The policies a firm",
              "# may ask for are in the law pick, so their enactment is read there, once.",
              "te_pa_gen_trade_enacting_closed = {", "\tOR = {"]
    closed += [f"\t\tis_enacting_law = law_type:{key}" for key, policy in cfg.TRADE_POLICIES.items()
               if not policy.candidate]
    parts.append(_block(closed + ["\t}", "}"]))
    parts.append(render_trust_triggers(plan))
    parts.append(render_cartel_outlaw_triggers(plan))
    parts.append(render_charter_trigger(plan))
    parts.append(render_monopoly_law_trigger(plan))
    parts.append(render_town_reads(plan)[0])
    parts.append(render_drawless_trigger(plan))
    parts.append(render_site_has_trigger(plan))
    parts.append(render_politics_triggers(plan))
    parts.append(PETITION_PREAMBLE + render_petition_triggers(plan))
    parts.append(render_say_no(plan)[1])
    parts.append(render_business_triggers(plan))
    parts.append(render_favor(plan)[2])
    parts.append(CAMPAIGN_PREAMBLE + render_campaign_triggers(plan))
    parts.append(render_favor_invest_triggers(plan))
    parts.append(render_favor_route_triggers(plan))
    parts.append(render_rival_triggers(plan))
    parts.append(render_ma_triggers(plan))
    parts.append(render_org_triggers(plan))
    parts.append(render_org_demand(plan)[1])
    parts.append(render_pledge_as_good_org(plan))
    parts.append(render_org_demand_best(plan)[1])
    parts.append(render_lc_triggers(plan))
    parts.append(render_pv_triggers(plan))
    parts.append(render_ps_triggers())
    return "\n".join(parts)


def render_term(term) -> list[str]:
    weight = _fmt(term.weight)
    if term.kind == "feature":
        return [f"\tif = {{ limit = {{ var:te_pa_g_f_{term.arg} ?= 1 }} add = {weight} }}"]
    if term.kind == "all":
        return [f"\tadd = {weight}"]
    if term.kind == "when":
        conditions = " ".join(cfg.CONDITIONS[c] for c in term.arg)
        return [f"\tif = {{ limit = {{ {conditions} }} add = {weight} }}"]
    if term.kind == "labor":
        return [f"\tadd = {{ value = te_pa_gen_labor_band multiply = {weight} }}"]
    if term.kind == "campaign":
        return [f"\tadd = {{ value = te_pa_gen_campaign_share multiply = {weight} }}"]
    if term.kind == "trade":
        # + from a freer place, - from a more shielding one; a branch no place in TRADE_POLICIES can take is left out
        places = {policy.protection for policy in cfg.TRADE_POLICIES.values()}
        lines = []
        if min(places) < term.arg:
            lines.append(f"\tif = {{ limit = {{ owner = {{ te_pa_gen_trade_pos < {term.arg} }} }} add = te_pa_trade_stance_value }}")
        if max(places) > term.arg:
            keyword = "else_if" if lines else "if"
            lines.append(f"\t{keyword} = {{ limit = {{ owner = {{ te_pa_gen_trade_pos > {term.arg} }} }}"
                         f" subtract = te_pa_trade_stance_value }}")
        return lines
    raise ValueError(f"unknown term kind {term.kind!r}")


def render_stance(law: Law) -> str:
    lines = _comment(f"{law.index}. {law.key} ({law.group}): {law.row.why}")
    lines += [f"te_pa_gen_stance_{law.key} = {{", "\tvalue = 0"]
    for term in law.row.terms:
        lines += render_term(term)
    if law.row.terms:
        lines += [f"\tmin = {STANCE_MIN}", f"\tmax = {STANCE_MAX}"]
    lines.append("}")
    return _block(lines)


VALUES_PREAMBLE = """\
# The numbers (private_actors_config.NUMBERS).
"""


def render_values(plan: Plan) -> str:
    parts = [HEADER, VALUES_PREAMBLE]
    parts.append("".join(f"te_pa_gen_{name} = {_fmt(value)}\n" for name, value in cfg.NUMBERS.items()))
    parts.append(
        "\n# The lists' version (Plan.version): a stable number for the company types, goods, technologies, laws,\n"
        "# building types and interest groups this file numbers. A mod update that renumbers any of them changes it;\n"
        "# the firms, the countries and the states keep the one their numbers were written under (te_pa_g_ver,\n"
        "# te_pa_gen_ver, te_pa_st_gen_ver), and a stale one is re-derived or lapses (te_pa_gen_ver_check,\n"
        "# te_pa_gen_ver_state, te_pa_core_effects.txt), but for one the present numbering strictly extends\n"
        "# (te_pa_gen_ver_compatible: private_actors_config.COMPATIBLE_VERSIONS), which is only re-stamped.\n"
        f"te_pa_gen_version = {plan.version()}\n"
    )
    parts.append(
        "# Each good a sector reads: the home market's price over base, less 1, signed, built from both clamped\n"
        "# halves (scripting_best_practices.md § \"Is it signed below base price?\"). te_pa_gen_price_<good> is\n"
        "# country scope; te_pa_gen_firm_price_<good> the same from a company, through its owner. 0 for a country\n"
        "# with no market (one that has lost every state while a war it is in runs on): market ?=.\n"
    )
    for good in plan.read_goods():
        parts.append(_block([
            f"te_pa_gen_price_up_{good} = {{ value = 0 market ?= {{ mg:{good} ?= {{ add = market_goods_pricier }} }} min = 0 }}",
            f"te_pa_gen_price_down_{good} = {{ value = 0 market ?= {{ mg:{good} ?= {{ add = market_goods_cheaper }} }} min = 0 }}",
            f"te_pa_gen_price_{good} = {{ value = te_pa_gen_price_up_{good} subtract = te_pa_gen_price_down_{good} }}",
            f"te_pa_gen_firm_price_{good} = {{ value = 0 owner = {{ add = te_pa_gen_price_{good} }} }}",
        ]))
    parts.append(_block([
        "# Scope: a company. Its staffing band for the labor laws: 2 at te_pa_gen_jobs_band_2 a level or more,",
        "# 1 at te_pa_gen_jobs_band_1 or more, else 0 (te_pa_g_jobs, te_pa_gen_assess).",
        "te_pa_gen_labor_band = {",
        "\tvalue = 0",
        "\tif = { limit = { has_variable = te_pa_g_jobs var:te_pa_g_jobs >= te_pa_gen_jobs_band_2 } value = 2 }",
        "\telse_if = { limit = { has_variable = te_pa_g_jobs var:te_pa_g_jobs >= te_pa_gen_jobs_band_1 } value = 1 }",
        "}",
        "",
        "# Scope: a company. Its campaign spending (te_pa_campaign_total, Task 5) over te_pa_gen_campaign_full,",
        "# 0 to 1, for the Electoral Finance laws; 0 while nothing is recorded.",
        "te_pa_gen_campaign_share = {",
        "\tvalue = 0",
        "\tif = { limit = { has_variable = te_pa_campaign_total } add = var:te_pa_campaign_total }",
        "\tdivide = te_pa_gen_campaign_full",
        "\tmin = 0",
        "\tmax = 1",
        "}",
    ]))
    trade_pos = [
        "# Scope: a country. Its trade policy's place on the firm's protection axis (private_actors_config.",
        "# TRADE_POLICIES, the owner's of 2026-11-29): 0 the freest, 3 a policy closed to trade; 0 with none listed.",
        "# A trade policy's stance for a firm is its protection stance signed by the move from this place.",
        "te_pa_gen_trade_pos = {",
        "\tvalue = 0",
    ]
    for position, (key, policy) in enumerate(cfg.TRADE_POLICIES.items()):
        keyword = "if" if position == 0 else "else_if"
        trade_pos.append(f"\t{keyword} = {{ limit = {{ has_law = law_type:{key} }} value = {policy.protection} }}")
    parts.append(_block(trade_pos + ["}"]))
    parts.append(
        "# Scope: a company. Its stance on each covered law, -2 (burdens it) to +2 (favors it): § 8.1's table\n"
        "# (private_actors_config.LAW_TABLE), summed over its sector and clamped, then the trade policies a firm may\n"
        "# ask for (TRADE_POLICIES), its protection stance signed by the move. A law with no terms reads 0.\n"
    )
    parts += [render_stance(law) for law in plan.laws]

    signed = [law for law in plan.laws if _signed(law)]
    enacting = ["# Scope: a company. Its stance on the law the home country is enacting; 0 when none, or not covered.",
                "te_pa_gen_stance_enacting = {", "\tvalue = 0", "\tif = {",
                "\t\tlimit = { owner = { enacting_any_law = yes } }"]
    for position, law in enumerate(signed):
        keyword = "if" if position == 0 else "else_if"
        enacting.append(f"\t\t{keyword} = {{ limit = {{ owner = {{ is_enacting_law = law_type:{law.key} }} }}"
                        f" value = te_pa_gen_stance_{law.key} }}")
    enacting += ["\t}", "}"]
    parts.append(_block(enacting))
    parts.append(render_side_values(plan))

    worst = ["# Scope: a company. The most negative of its stances on the covered laws in force; 0 when none burdens it.",
             "te_pa_gen_stance_in_force_worst = {", "\tvalue = 0"]
    for group in COVERED_GROUPS:
        members = [law for law in signed if law.group == group]
        for position, law in enumerate(members):
            keyword = "if" if position == 0 else "else_if"
            worst.append(f"\t{keyword} = {{ limit = {{ owner = {{ has_law = law_type:{law.key} }} }}"
                         f" max = te_pa_gen_stance_{law.key} }}")
    worst.append("}")
    parts.append(_block(worst))

    parts.append(render_pick_chance_values(plan))
    parts.append(_block([
        "# Scope: a company, inside te_pa_gen_law_pick. The chance, in percent, that the law just found tied at the best",
        "# score takes the best's place: one in the count of tied laws found so far (te_pa_g_law_best_ties, this one",
        "# counted), so the n-th replaces the pick 1 time in n and every tied law ends up named as often (a reservoir",
        "# draw). A named script value is the proven form for random's chance (covert_op_roll_chance).",
        "te_pa_gen_law_tie_chance = {",
        "\tvalue = 100",
        "\tif = {",
        "\t\tlimit = { has_variable = te_pa_g_law_best_ties var:te_pa_g_law_best_ties > 1 }",
        "\t\tdivide = var:te_pa_g_law_best_ties",
        "\t}",
        "}",
    ]))
    parts.append(_block([
        "# Scope: a company, inside te_pa_gen_labor_law_pick: the same draw among the labor laws tied at Labor Peace's",
        "# best score (te_pa_g_labor_best_ties; issue #2169).",
        "te_pa_gen_labor_tie_chance = {",
        "\tvalue = 100",
        "\tif = {",
        "\t\tlimit = { has_variable = te_pa_g_labor_best_ties var:te_pa_g_labor_best_ties > 1 }",
        "\t\tdivide = var:te_pa_g_labor_best_ties",
        "\t}",
        "}",
    ]))
    best = ["# Scope: a company. The most positive of its stances on the covered laws the home country could move to",
            "# (te_pa_gen_law_open_<law>); 0 when none favors it.",
            "te_pa_gen_stance_best_available = {", "\tvalue = 0"]
    for law in signed:
        best.append(f"\tif = {{ limit = {{ te_pa_gen_stance_{law.key} > 0 owner = {{ te_pa_gen_law_open_{law.key} = yes }} }}"
                    f" min = te_pa_gen_stance_{law.key} }}")
    best.append("}")
    parts.append(_block(best))
    parts.append(render_temperament(plan))
    parts.append(render_seat_values(plan))
    parts.append(render_power_values(plan))
    parts.append(render_concession_values(plan))
    parts.append(render_trust_values(plan))
    parts.append(render_town_reads(plan)[1])
    parts.append(render_politics_values(plan))
    parts.append(render_tip_values(plan))
    parts.append(PETITION_PREAMBLE + render_tariff_values(plan))
    parts.append(render_petition_values(plan))
    parts.append(render_monopoly_law_index(plan))
    parts.append(render_monopoly_law_set(plan))
    parts.append(render_research_values(plan))
    parts.append(render_standing_values(plan))
    parts.append(render_favor(plan)[0])
    parts.append(render_favor_route_values(plan))
    parts.append(CAMPAIGN_PREAMBLE + render_campaign_values(plan))
    parts.append(render_ma_values(plan))
    parts.append(render_ma_host_values(plan))
    parts.append(render_org_values(plan))
    parts.append(render_org_demand(plan)[0])
    parts.append(render_org_demand_best(plan)[0])
    parts.append(render_pv_values(plan))
    parts.append(render_pv_picker_values())
    parts.append(render_state_card_values(plan))
    parts.append(render_ps_values())
    return "\n".join(parts)


def movement_name_key(plan: Plan, movement: str) -> str:
    """The loc key that names a movement type: its own, or MOVEMENT_NAME_PREFIX's where its own reads script."""
    text = plan.loc(movement) if plan.loc else None
    return f"{MOVEMENT_NAME_PREFIX}{movement}" if text and "[" in text else movement


def movement_name_entries(plan: Plan) -> dict[str, str]:
    """The generated names of the movement types whose own name reads script: the short name and "Movement"."""
    out = {}
    for m in plan.movements:
        key = movement_name_key(plan, m)
        if key != m:
            short = plan.loc(f"{m}_short") if plan.loc else None
            out[key] = (f'0 "${m}_short$ $te_pa_mv_word$"' if short and "[" not in short
                        else f'0 "${MOVEMENT_UNKNOWN_KEY}$"')
    return out


def render_state_card_values(plan: Plan) -> str:
    """The state panel's reads of the firms' state-card modifiers (STATE_CARD_SLOTS): each slot's type, or 0, for the
    rows' name test, and how many of them the state carries, for the condensed view's fade (gui_state_hidden_modifier_count
    adds it). A slot's modifier counts only while it is the one its type variable names, as the rows hide only that one."""
    lines = _comment(
        "Scope: a state. The type number of each firm holding the state card lists (te_pa_gen_effects.txt's applies "
        "read the same variables), 0 with none: the state panel's modifier rows compare a modifier's name with "
        "te_pa_mn_<family>_<type> (STATE_CARD_SLOTS, gen_private_actors.py; test_hidden_state_modifiers.py).")
    seen = set()
    for slot, _, var in STATE_CARD_SLOTS:
        name = state_card_type_value(var)
        if name in seen:
            continue
        seen.add(name)
        lines.append(f"{name} = {{ value = 0 if = {{ limit = {{ has_variable = {var} }} value = var:{var} }} }}")
    lines += [""]
    lines += _comment(
        "Scope: a state. How many of the state card's firm modifiers the state carries, each the one its slot's type "
        "names: the condensed modifier box's count of hidden modifiers adds it (gui_state_hidden_modifier_count).")
    lines += [f"{STATE_CARD_COUNT} = {{", "\tvalue = 0"]
    prefixes = dict(STATE_CARD_FAMILIES)
    for slot, family, var in STATE_CARD_SLOTS:
        lines += [f"\t# {slot}: {prefixes[family]}<type>, by {var}", "\tif = {",
                  f"\t\tlimit = {{ has_variable = {var} }}"]
        for number, s in enumerate(plan.sectors, 1):
            keyword = "if" if number == 1 else "else_if"
            lines.append(f"\t\t{keyword} = {{ limit = {{ var:{var} = {number} has_modifier = {prefixes[family]}{s.company} }} "
                         f"add = 1 }}")
        lines.append("\t}")
    lines.append("}")
    return _block(lines)


def render_custom_loc(plan: Plan) -> str:
    # Issue #2490: a building type by its number among the sectors' (Plan.buildings), named for those a firm's main type
    # may be (Plan.ladder's), the rest left to the fallback; a building type's name key is its own key
    mains = {b for s in plan.sectors for b in plan.ladder(s)}
    names = {"good": plan.goods, "law": [law.key for law in plan.laws], "ig": list(plan.igs),
             "tech": [tech.key for tech in plan.research],
             "movement": [movement_name_key(plan, m) for m in plan.movements],
             "building": [b if b in mains else None for b in plan.buildings]}
    unknown = {"good": GOOD_UNKNOWN_KEY, "law": LAW_UNKNOWN_KEY, "ig": IG_UNKNOWN_KEY, "tech": TECH_UNKNOWN_KEY,
               "movement": MOVEMENT_UNKNOWN_KEY, "building": BUILDING_UNKNOWN_KEY}
    parts = [
        HEADER,
        "# A good's, a law's, an interest group's, a technology's, a political movement's or a building type's name from\n"
        "# the index a firm's readings carry, read from a script container that holds a copy, or from a country\n"
        "# (private_actors_config.NAME_LOCS): [ScriptContainer.GetCustom('<key>')], [Country.GetCustom('<key>')]. Goods,\n"
        "# interest groups, technologies (every researchable one), movement types and the sectors' building types are\n"
        "# numbered by key from 1, laws in the law table's order from 1; a name key is the good's, law's, group's,\n"
        "# technology's, movement's or building type's own (a building type only where it may be a firm's main type).\n",
    ]
    for entry in cfg.NAME_LOCS:
        lines = [f"# {entry.kind} from var:{entry.variable}", f"{entry.key} = {{", f"\ttype = {entry.scope}",
                 "\trandom_valid = no"]
        for index, key in enumerate(names[entry.kind], start=1):
            if key is None:
                continue
            lines += [
                "\ttext = {",
                f"\t\ttrigger = {{ var:{entry.variable} ?= {index} }}",
                f"\t\tlocalization_key = {key}",
                "\t}",
            ]
        lines += ["\ttext = {", f"\t\tlocalization_key = {unknown[entry.kind]}", "\t}", "}"]
        parts.append(_block(lines))
    parts.append(render_draw_groups_custom(plan))
    parts.append(render_monopoly_law_name(plan))
    parts.append(render_org_custom_loc(plan))
    parts.append(render_org_demand(plan)[2])
    parts.append(render_pv_custom_loc(plan))
    parts.append(render_pje_custom_loc())
    parts.append(render_pje_due_custom_loc())
    return "\n".join(parts)


# The pledges' journal entries (te_pa_pledge_je_effects.txt; the 2026-12-13 pledges design § 9): a slot's kind names its
# entry's title and gives its reason (te_pa_pje_kind_<N>: 1 and 2 a law, 3 investment rights, 4 a protected
# concession), and a protection pledge's avenge clock says what started it (te_pa_pje_cause_<N>, the pledge's
# te_pa_gp_cause), one container a slot, read as ROOT.GetCountry (the entry's country), as the entries' status lines
# read the law's name. The keys they name are shared (te_journal_entries_l_english.yml).
PJE_KIND_KEYS = ((1, "law"), (2, "law"), (3, "rights"), (4, "protect"))
PJE_CAUSES = ((1, "expelled"), (2, "driven"), (3, "nationalized"), (4, "deadline"))
PJE_TABLES = (("te_pa_pje_kind_name_", "te_pa_pje_kind_", PJE_KIND_KEYS, "the kind of pledge, for the title"),
              ("te_pa_pje_reason_", "te_pa_pje_kind_", PJE_KIND_KEYS, "the kind of pledge, for the reason"),
              ("te_pa_pje_cause_", "te_pa_pje_cause_", PJE_CAUSES, "what started a protection pledge's avenge clock"))


def render_pje_custom_loc() -> str:
    out = []
    for n in range(1, cfg.PLEDGE_JE_SLOTS + 1):
        for prefix, var_prefix, rows, what in PJE_TABLES:
            var = f"{var_prefix}{n}"
            lines = [f"# The pledge journal entry in slot {n}: {what} (var:{var}).", f"{prefix}{n} = {{",
                     "\ttype = country", "\trandom_valid = no"]
            for value, key in rows:
                lines += ["\ttext = {", f"\t\ttrigger = {{ var:{var} ?= {value} }}",
                          f"\t\tlocalization_key = {prefix}{key}", "\t}"]
            lines += ["\ttext = {", "\t\tlocalization_key = te_pa_empty", "\t}", "}"]
            out.append(_block(lines))
    return "\n".join(out)


# When a pledge falls due, as a month and a year (te_pa_pledge_due_values.txt). The month is a container each for a slot's
# journal entry and for the three pledge lines of the pages; the entry's whole line is one more a slot, empty with no
# deadline to show (a pledge waiting on a war, or one whose end is marked). Vanilla's month names, but for May: a country
# tag's name (Maya) has taken the key MAY.
MONTH_KEYS = ("JANUARY", "FEBRUARY", "MARCH", "APRIL", "te_month_may", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER",
              "NOVEMBER", "DECEMBER")
PLEDGE_DUE_ROWS = (("te_pa_r_pl_due", "its firm's pledge of a law or a tariff"),
                   ("te_pa_r_rp_due", "its firm's pledge of investment rights"),
                   ("te_pa_r_opl_due", "its organization's pledge"))


def render_pje_due_custom_loc() -> str:
    def month(value: str, scope: str, what: str) -> str:
        lines = [f"# The month {what} falls due ({value}_m, January 0).", f"{value}_month = {{", f"\ttype = {scope}",
                 "\trandom_valid = no"]
        for i, key in enumerate(MONTH_KEYS):
            lines += ["\ttext = {", f"\t\ttrigger = {{ {value}_m = {i} }}", f"\t\tlocalization_key = {key}", "\t}"]
        return _block(lines + ["\ttext = {", "\t\tlocalization_key = te_pa_empty", "\t}", "}"])

    out = [month(value, "container", f"a row: {what}") for value, what in PLEDGE_DUE_ROWS]
    for n in range(1, cfg.PLEDGE_JE_SLOTS + 1):
        out.append(month(f"te_pa_pje_due_{n}", "country", f"the pledge of the journal entry in slot {n}"))
        out.append(_block([f"# The pledge journal entry in slot {n}: its deadline's line, empty while no clock runs.",
                           f"te_pa_pje_due_line_{n} = {{", "\ttype = country", "\trandom_valid = no", "\ttext = {",
                           "\t\ttrigger = {", f"\t\t\tte_pa_pje_due_{n} >= 1",
                           f"\t\t\tNOT = {{ var:te_pa_pje_phase_{n} ?= 3 }}", "\t\t}",
                           f"\t\tlocalization_key = te_pa_pje_due_line_{n}", "\t}",
                           "\ttext = {", "\t\tlocalization_key = te_pa_empty", "\t}", "}"]))
    return "\n".join(out)


def draw_groups_key(groups) -> str:
    """The generated loc key naming a set of draw groups (sorted by key, so a set is one key in any order)."""
    return DRAW_GROUPS_PREFIX + "_".join(g.removeprefix("bg_") for g in sorted(groups))


def draw_groups_names(plan: Plan) -> dict[str, str]:
    """Each set of draw groups some firm type has: its key, and the groups' own names spliced, "A, B and C"."""
    out = {}
    for s in plan.sectors:
        groups = sorted(plan.draw_groups(s))
        if groups:
            names = [f"${g}$" for g in groups]
            out[draw_groups_key(groups)] = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    return out


def render_draw_groups_custom(plan: Plan) -> str:
    by_key: dict[str, list[int]] = {}
    for n, s in enumerate(plan.sectors, 1):
        if plan.draw_groups(s):
            by_key.setdefault(draw_groups_key(plan.draw_groups(s)), []).append(n)
    lines = ["# The building groups a firm type's concession draws investment to (Plan.draw_groups), by an Abroad row's",
             "# or a concession line's te_pa_ab_type (the type's number): one key a set of groups.",
             f"{DRAW_GROUPS_CUSTOM} = {{", "\ttype = container", "\trandom_valid = no"]
    for key, numbers in sorted(by_key.items()):
        lines += ["\ttext = {", "\t\ttrigger = {", "\t\t\tOR = {", *(f"\t\t\t\tvar:te_pa_ab_type ?= {n}" for n in numbers),
                  "\t\t\t}", "\t\t}", f"\t\tlocalization_key = {key}", "\t}"]
    lines += ["\ttext = {", "\t\tlocalization_key = te_pa_cn_draw_groups_none", "\t}", "}"]
    return _block(lines)


def lc_keys(plan: Plan) -> list[str]:
    """Organizations' locals (the holding requests' step 4, te_pa_lc_effects.txt): the hosted types keyed by type
    whose archetype holds locals (private_actors_config.LC_ARCHETYPES), each a local's key (te_pa_st_lc_<key>_*), in
    MA_HOSTED's order, less private_actors_config.LC_NO_LOCALS. The identity slots' keys are later work."""
    for arch in cfg.LC_ARCHETYPES:
        if arch not in cfg.ORG_ARCHETYPE_N:
            raise ValueError(f"LC_ARCHETYPES names {arch}, which is no archetype (ORG_ARCHETYPE_N)")
    for m in cfg.LC_NO_LOCALS:
        if m not in cfg.MA_HOSTED or org_kind(m)[0] not in cfg.LC_ARCHETYPES:
            raise ValueError(f"LC_NO_LOCALS names {m}, which no archetype of LC_ARCHETYPES hosts (remove it)")
    type_keys = set(ma_type_keys(plan))
    return [m for m in cfg.MA_HOSTED if m in type_keys and m in cfg.ORG_ARCHETYPE
            and org_kind(m)[0] in cfg.LC_ARCHETYPES and m not in cfg.LC_NO_LOCALS]


def lc_request_keys(plan: Plan) -> list[str]:
    """The keys whose organization the government may ask for a local (Open a Local Here): lc_keys whose archetype is
    in private_actors_config.LC_REQUEST_ARCHETYPES."""
    for arch in cfg.LC_REQUEST_ARCHETYPES:
        if arch not in cfg.ORG_ARCHETYPE_N:
            raise ValueError(f"LC_REQUEST_ARCHETYPES names {arch}, which is no archetype (ORG_ARCHETYPE_N)")
    return [m for m in lc_keys(plan) if org_kind(m)[0] in cfg.LC_REQUEST_ARCHETYPES]


LC_PREAMBLE = """\
# ---------------------------------------------------------------------------
# Organizations' local branches (holding requests step 4; private_actors_config.LC_ARCHETYPES, lc_keys): the keys a
# local is held under, one a hosted type keyed by type whose archetype holds locals. te_pa_lc_effects.txt calls these.
# ---------------------------------------------------------------------------
"""


def render_lc_effects(plan: Plan) -> str:
    """te_pa_gen_lc_do (a movement to its local's key) and te_pa_gen_lc_each (every key), for te_pa_lc_effects.txt."""
    keys = lc_keys(plan)
    lines = _comment(
        "Scope: a political movement, an organization (te_pa_lc_effects.txt). DO = { MV = <its key> } where its type "
        "holds locals; nothing for any other type.")
    lines.append("te_pa_gen_lc_do = {")
    for n, m in enumerate(keys):
        lines.append(f"\t{'if' if n == 0 else 'else_if'} = {{ limit = {{ is_political_movement_type = {m} }} "
                     f"$DO$ = {{ MV = {m} }} }}")
    lines.append("}")
    lines += [""] + _comment(
        "Any scope (the state pulse, the teardown, a revolution's winner). DO = { MV = <key> } for every key a local is "
        "held under.")
    lines.append("te_pa_gen_lc_each = {")
    lines += [f"\t$DO$ = {{ MV = {m} }}" for m in keys]
    lines.append("}")
    lines += [""] + _comment(
        "State scope, the state pulse (te_pa_lc_state_monthly): the one refresh site of each key's local modifier, "
        "removed and re-added at its local's multiplier while te_pa_lc_on holds (the local stands in its holder's "
        "state, its organization open).")
    lines.append("te_pa_gen_lc_refresh = {")
    for m in keys:
        lines += [f"\tremove_modifier = {LC_PREFIX}{m}",
                  "\tif = {",
                  f"\t\tlimit = {{ te_pa_lc_on = {{ MV = {m} }} }}",
                  f"\t\tadd_modifier = {{ name = {LC_PREFIX}{m} multiplier = var:te_pa_st_lc_{m}_mult }}",
                  "\t}"]
    if not keys:
        lines.append("\t# no key holds locals")
    lines.append("}")
    lines += [""] + _comment(
        "State scope (te_pa_lc_teardown, the rule off): every key's local modifier off; the locals stay.")
    lines.append("te_pa_gen_lc_remove_all = {")
    lines += [f"\tremove_modifier = {LC_PREFIX}{m}" for m in keys]
    lines.append("}")
    return LC_PREAMBLE + _block(lines)


# (not te_pa_lc_: a name the reach model splices, te_pa_lc_$MV$, would match every te_pa_lc_ definition)
LC_PREFIX = "te_pa_local_"
LC_ICON = "gfx/interface/icons/timed_modifier_icons/modifier_flag_positive.dds"
LC_MODIFIERS_PREAMBLE = """\
# Organizations' local branches (holding requests step 4, te_pa_lc_effects.txt): one state modifier a key,
# te_pa_local_<key> (gen_private_actors.lc_keys), at strength 100 while its organization is Moderate or Militant: its
# state's radicals from political movements lower and its movement's support there higher (private_actors_config.NUMBERS
# lc_radicals, lc_support; § 9 decision 14). Applied from the state pulse with the local's strength over 100
# (te_pa_gen_lc_refresh).
"""


def render_lc_modifiers(plan: Plan) -> str:
    """te_pa_local_<key>: a local's state modifier, its movement's own support modifier checked registered."""
    parts = [LC_MODIFIERS_PREAMBLE]
    for m in lc_keys(plan):
        support = MOVEMENT_SUPPORT.format(m)
        if plan.registered and support not in plan.registered:
            raise ValueError(f"{support} is not a registered modifier type: a local of {m} would support nothing")
        parts.append(_block([
            f"{LC_PREFIX}{m} = {{",
            f"\ticon = {LC_ICON}",
            f"\tstate_radicals_from_political_movements_mult = {_modifier_value(-cfg.NUMBERS['lc_radicals'])}",
            f"\t{support} = {_modifier_value(cfg.NUMBERS['lc_support'])}",
            "}",
        ]))
    return "\n".join(parts)


def render_lc_triggers(plan: Plan) -> str:
    """te_pa_gen_lc_keyed: a movement whose type holds locals."""
    keys = lc_keys(plan)
    lines = _comment(
        "Scope: a political movement. Its type holds locals (private_actors_config.LC_ARCHETYPES, keyed by type).")
    lines.append("te_pa_gen_lc_keyed = {")
    if keys:
        lines += ["\tOR = {", *(f"\t\tis_political_movement_type = {m}" for m in keys), "\t}"]
    else:
        lines.append("\talways = no")
    lines.append("}")
    lines += [""] + _comment(
        "Scope: a state. A local of any key here is held by scope:te_pa_lc_by's organization (te_pa_lc_end: the state "
        "leaves that country's index te_pa_lc_states only when none is).")
    lines.append("te_pa_gen_lc_held_by = {")
    if keys:
        lines += ["\tOR = {", *(f"\t\tvar:te_pa_st_lc_{m}_by ?= scope:te_pa_lc_by" for m in keys), "\t}"]
    else:
        lines.append("\talways = no")
    lines.append("}")
    rq = lc_request_keys(plan)
    lines += [""] + _comment(
        "Scope: a political movement. The government may ask its organization for a local (Open a Local Here; "
        "private_actors_config.LC_REQUEST_ARCHETYPES).")
    lines.append("te_pa_gen_lc_rq_keyed = {")
    if rq:
        lines += ["\tOR = {", *(f"\t\tis_political_movement_type = {m}" for m in rq), "\t}"]
    else:
        lines.append("\talways = no")
    lines.append("}")
    lines += [""] + _comment(
        "Scope: a political movement whose organization the government may ask (te_pa_gen_lc_rq_keyed). No local of its "
        "own type stands in scope:te_pa_lc_rq_st, the state asked for (one local an organization a state; another "
        "organization's local there does not bar it).")
    lines.append("te_pa_gen_lc_rq_free = {")
    if rq:
        lines.append("\tOR = {")
        for m in rq:
            lines += ["\t\tAND = {", f"\t\t\tis_political_movement_type = {m}",
                      f"\t\t\tscope:te_pa_lc_rq_st = {{ NOT = {{ has_variable = te_pa_st_lc_{m}_str }} }}", "\t\t}"]
        lines.append("\t}")
    else:
        lines.append("\talways = no")
    lines.append("}")
    lines += [""] + _comment(
        "Scope: a state. It holds a local of any key (the state pulse's test before its walk of the keys).")
    lines.append("te_pa_gen_lc_any_here = {")
    if keys:
        lines += ["\tOR = {", *(f"\t\thas_variable = te_pa_st_lc_{m}_str" for m in keys), "\t}"]
    else:
        lines.append("\talways = no")
    lines.append("}")
    return LC_PREAMBLE + _block(lines)


# ---------------------------------------------------------------------------
# Privileges and Liabilities (private_actors_config.PV_GRANTS; docs/superpowers/specs/2026-12-07-pa-privileges-design.md)
# ---------------------------------------------------------------------------

PV_PREAMBLE = """\
# Privileges and Liabilities (private_actors_config.PV_GRANTS; the privileges spec, docs/superpowers/specs/
# 2026-12-07-pa-privileges-design.md; private_actors.md § Privileges and Liabilities). One grant a row: a privilege or
# a liability, held as a variable on the actor whose value is the month it began. Per grant: its age in months
# (te_pa_gen_pv_age_<id>, 0 while not held), its tenure factor for Entrenchment (te_pa_gen_pv_tf_<id>, 1 to
# 1 + te_pa_pv_tf_entr_rise at te_pa_pv_tenure_months) and for revocation (te_pa_gen_pv_tfr_<id>, 1 to
# 1 + te_pa_pv_tf_revoke_rise), a privilege's part of Entrenchment (te_pa_gen_pv_part_<id>) and its revocation multiple
# (te_pa_gen_pv_rv_mult_<id>: the revocation tenure factor times 1 + the actor's other Entrenchment over
# te_pa_pv_fallout_div, so a lone fresh grant costs its base, § 5.5). Per actor, dispatched by kind (te_pa_is_ma):
# Entrenchment, Burden, the privileges held and the upkeep on each axis; a container actor (te_pa_is_ca, the
# container host) takes neither branch and reads 0, holding no grant. The figures the table holds are here as
# constants (te_pa_gen_pv_<id>_<what>); the curves are te_pa_pv_values.txt's.
"""


# The grants' kinds (PvGrant.kind), in the order their branches are written: a firm's, an organization's (on its
# movement actor) and a container actor's (the container host, Phase 2's and 3's types).
PV_KINDS = ("firm", "org", "bloc", "crim", "ca")
# The kinds held on a container actor (its country its parent, walked from the country's list te_pa_cas): a Regional
# Bloc's ("bloc", Phase 2) and any type's ("ca"), each with its own grid and popup. A bloc's branch comes first, since a
# bloc is a container actor too and the dispatch takes the first branch whose gate holds. A Criminal Network's ("crim",
# Phase 3) comes before the any-type branch for the same reason.
PV_CONTAINER_KINDS = ("ca", "bloc", "crim")


def _pv_kind_test(kind: str) -> str:
    """A branch's kind gate: a firm's names the container actor too (te_pa_is_ca = no), which would otherwise take
    it as a firm (the reach analysis's container side, test_pa_actor_reach.py)."""
    return {"firm": "te_pa_is_ma = no te_pa_is_ca = no", "org": "te_pa_is_ma = yes", "ca": "te_pa_is_ca = yes",
            "bloc": "te_rb_is_bloc = yes", "crim": "te_crim_is_net = yes"}[kind]


def _pv_home(g) -> str:
    """The link from a grant's actor to its country: a container actor has no owner, only its parent (the container
    host), so a container grant's values read parent where a firm's and an organization's read owner."""
    return "parent" if g.kind in PV_CONTAINER_KINDS else "owner"


def _pv_kinds_held() -> list:
    """The kinds PV_GRANTS holds a grant of, in PV_KINDS' order: the picker's grids and popups are written for these."""
    return [kind for kind in PV_KINDS if any(g.kind == kind for g in cfg.PV_GRANTS)]


def _pv_walk(kind: str) -> tuple:
    """A country's walk over its actors of one kind, and what its limit starts with: a container actor's is the
    country's list te_pa_cas, every walk of which filters by the tag (the container host)."""
    if kind in PV_CONTAINER_KINDS:
        return ["\tevery_in_list = {", "\t\tvariable = te_pa_cas"], "has_tag = te_pa_ca "
    return [f"\t{'every_company' if kind == 'firm' else 'every_political_movement'} = {{"], ""


def _pv_by_kind(lines_for) -> list:
    """An actor-scope body dispatched once by kind: lines_for(kind) gives each branch's lines."""
    out = ["\tvalue = 0"]
    word = "if"
    for kind in PV_KINDS:
        body = lines_for(kind)
        if body:
            out += [f"\t{word} = {{", f"\t\tlimit = {{ {_pv_kind_test(kind)} }}", *(f"\t\t{b}" for b in body), "\t}"]
            word = "else_if"
    return out


def _pv_axes(g) -> list:
    """The upkeep axes a grant charges on: its upkeep's, and legitimacy where a law charges it (law_legit)."""
    axes = [axis for axis, _ in g.upkeep]
    if g.law_legit and "legit" not in axes:
        axes.append("legit")
    return axes


def _pv_upk(g, axis) -> str:
    """A grant's upkeep on one axis now, actor scope: its base by its laws' factor where the law prices that axis, and
    the legitimacy a law charges (country_pv_<id>_legit_add)."""
    parts = []
    if axis in dict(g.upkeep):
        priced = g.law_priced and (not g.law_axes or axis in g.law_axes)
        base = f"te_pa_gen_pv_{g.id}_up_{axis}" + (f" multiply = te_pa_gen_pv_law_{g.id}" if priced else "")
        if axis in g.coerced_axes:
            # charged only while coerced (§ 5.6): a negotiated one costs Favor instead
            parts.append(f"value = 0 if = {{ limit = {{ NOT = {{ has_variable = te_pa_pv_{g.id}_neg }} }} "
                         f"add = {{ value = {base} }} }}")
        else:
            parts.append(f"value = {base}")
    else:
        parts.append("value = 0")
    if axis == "legit" and g.law_legit:
        parts.append(f"{_pv_home(g)} ?= {{ add = modifier:country_pv_{g.id}_legit_add }}")
    # a give-back (_pv_refund: Regulatory Self-Governance's bureaucracy) is held at or below 0, every other at or above
    return " ".join(parts) + (" max = 0" if _pv_refund(g, axis) else " min = 0")


def _pv_refund(g, axis) -> bool:
    """An upkeep the grant gives back rather than charges: a negative base (Regulatory Self-Governance's bureaucracy,
    the owner, 2026-12-08). The country's sum nets it against the other grants' (te_pa_pv_refresh_now)."""
    base = dict(g.upkeep).get(axis)
    return isinstance(base, (int, float)) and base < 0


def _pv_coerced_test(g) -> str:
    test = f"has_variable = {g.var}"
    if "negotiated" in g.modes:
        test += f" NOT = {{ has_variable = te_pa_pv_{g.id}_neg }}"
    return test


def render_pv_values(plan: Plan) -> str:
    lines = [PV_PREAMBLE]
    for g in cfg.PV_GRANTS:
        lines += _comment(f"{g.id}: {g.why}.")
        lines.append(f"te_pa_gen_pv_{g.id}_weight = {g.weight}")
        griev, favor, appr = g.revoke
        if g.side == "privilege":
            lines += [f"te_pa_gen_pv_{g.id}_rv_griev = {griev}", f"te_pa_gen_pv_{g.id}_rv_favor = {favor}",
                      f"te_pa_gen_pv_{g.id}_rv_appr = {appr}"]
            if g.pays_favor:
                # the Favor its grant pays (te_pa_pv_grant_pay): the weight x te_pa_pv_grant_favor
                lines.append(f"te_pa_gen_pv_gfv_{g.id} = {{ value = te_pa_gen_pv_{g.id}_weight "
                             "multiply = te_pa_pv_grant_favor }")
        for axis, base in g.upkeep:
            if axis == "bur":
                # a share of one institution level in its country, times the actor's size (te_pa_pv_bur_scale_value)
                assert not isinstance(base, str), f"{g.id}: a bureaucracy base is a share of a level, a number"
                lines += [f"te_pa_gen_pv_{g.id}_bur_share = {base}",
                          f"te_pa_gen_pv_{g.id}_up_bur = {{ value = te_pa_gen_pv_{g.id}_bur_share "
                          "multiply = te_pa_pv_bur_scale_value }"]
                continue
            lines.append(f"te_pa_gen_pv_{g.id}_up_{axis} = " + (f"{{ value = {base} }}" if isinstance(base, str) else str(base)))
        lines += [
            f"te_pa_gen_pv_age_{g.id} = {{",
            "\tvalue = 0",
            f"\tif = {{ limit = {{ has_variable = {g.var} }} value = te_history_month_index subtract = var:{g.var} min = 0 }}",
            "}",
            f"te_pa_gen_pv_tf_{g.id} = {{",
            f"\tvalue = te_pa_gen_pv_age_{g.id}",
            "\tdivide = te_pa_pv_tenure_months",
            "\tmax = 1",
            "\tmultiply = te_pa_pv_tf_entr_rise",
            "\tadd = 1",
            "}",
            f"te_pa_gen_pv_tfr_{g.id} = {{",
            f"\tvalue = te_pa_gen_pv_age_{g.id}",
            "\tdivide = te_pa_pv_tenure_months",
            "\tmax = 1",
            "\tmultiply = te_pa_pv_tf_revoke_rise",
            "\tadd = 1",
            "}",
            f"te_pa_gen_pv_law_{g.id} = {{",
            "\tvalue = 1",
        ]
        if g.law_priced:
            lines.append(f"\t{_pv_home(g)} ?= {{ add = modifier:country_pv_{g.id}_cost_mult }}")
        lines += ["\tmin = te_pa_pv_law_floor", "}"]
        # The card's figures (§ 11): held (1 or 0), its whole years, and each axis' upkeep now.
        lines += [
            f"te_pa_gen_pv_has_{g.id} = {{ value = 0 if = {{ limit = {{ has_variable = {g.var} }} value = 1 }} }}",
            f"te_pa_gen_pv_years_{g.id} = {{ value = te_pa_gen_pv_age_{g.id} divide = 12 floor = yes }}",
        ]
        for axis in _pv_axes(g):
            lines.append(f"te_pa_gen_pv_upk_{g.id}_{axis} = {{ {_pv_upk(g, axis)} }}")
        if "negotiated" in g.modes:
            # negotiated (1) or coerced (0), and the Favor a negotiated one costs a year (§ 5.6)
            lines += [f"te_pa_gen_pv_{g.id}_neg_favor = {g.neg_favor}",
                      f"te_pa_gen_pv_neg_{g.id} = {{ value = 0 if = {{ limit = {{ has_variable = {g.var} "
                      f"has_variable = te_pa_pv_{g.id}_neg }} value = 1 }} }}"]
        if g.covert_law:
            # covert (1): held under a law that makes it secret, and not yet exposed (§ 6.2)
            lines.append(f"te_pa_gen_pv_cov_{g.id} = {{ value = 0 if = {{ limit = {{ has_variable = {g.var} "
                         f"NOT = {{ has_variable = te_pa_pv_{g.id}_out }} {_pv_home(g)} ?= {{ {g.covert_law} = yes }} }} value = 1 }} }}")
        if g.side == "privilege":
            lines += [
                f"te_pa_gen_pv_part_{g.id} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_variable = {g.var} }} value = te_pa_gen_pv_tf_{g.id} multiply = {g.weight} }}",
                "}",
                f"te_pa_gen_pv_rv_mult_{g.id} = {{",
                "\tvalue = te_pa_gen_pv_entr_value",
                f"\tsubtract = te_pa_gen_pv_part_{g.id}",
                "\tmin = 0",
                "\tdivide = te_pa_pv_fallout_div",
                "\tadd = 1",
                f"\tmultiply = te_pa_gen_pv_tfr_{g.id}",
                "}",
                # Its revocation now (§ 5.5): the row's base x the factor. The approval is whole points, a ladder of
                # literals in the effect (te_pa_pv_appr_apply), so the figure is rounded and held as the ladder is.
                # Grievance adds the Favor shortfall (the owner, 2026-12-17): each point of the Favor cost the actor
                # can't pay, Favor stopping at 0, is te_pa_pv_rv_short_griev more (rvs).
                f"te_pa_gen_pv_rvf_{g.id} = {{ value = te_pa_gen_pv_{g.id}_rv_favor multiply = te_pa_gen_pv_rv_mult_{g.id} }}",
                f"te_pa_gen_pv_rvs_{g.id} = {{ value = te_pa_gen_pv_rvf_{g.id} multiply = -1 subtract = te_pa_v_fv "
                "min = 0 multiply = te_pa_pv_rv_short_griev }",
                f"te_pa_gen_pv_rvg_{g.id} = {{ value = te_pa_gen_pv_{g.id}_rv_griev multiply = te_pa_gen_pv_rv_mult_{g.id} "
                f"add = te_pa_gen_pv_rvs_{g.id} }}",
                f"te_pa_gen_pv_rva_{g.id} = {{ value = te_pa_gen_pv_{g.id}_rv_appr multiply = te_pa_gen_pv_rv_mult_{g.id} "
                "round = yes min = te_pa_pv_appr_most_neg }",
            ]
        lines.append("")
    priv = lambda kind: [g for g in cfg.PV_GRANTS if g.kind == kind and g.side == "privilege"]  # noqa: E731
    liab = lambda kind: [g for g in cfg.PV_GRANTS if g.kind == kind and g.side == "liability"]  # noqa: E731
    lines += _comment("Actor scope. Entrenchment (§ 5.2): the sum over its privileges of weight x tenure factor.")
    lines += ["te_pa_gen_pv_entr_value = {", *_pv_by_kind(lambda k: [f"add = te_pa_gen_pv_part_{g.id}" for g in priv(k)]),
              "}"]
    lines += _comment("Actor scope. Burden (§ 5.3): the sum of the weights of its coerced liabilities (a negotiated one, "
                      "te_pa_pv_<id>_neg, adds nothing).")
    lines += ["te_pa_gen_pv_burden_value = {",
              *_pv_by_kind(lambda k: [f"if = {{ limit = {{ {_pv_coerced_test(g)} }} add = {g.weight} }}" for g in liab(k)]),
              "}"]
    lines += _comment("Actor scope. The privileges it holds (Favor's drift and the row read it), and the grants of "
                      "either side.")
    lines += ["te_pa_gen_pv_priv_n = {",
              *_pv_by_kind(lambda k: [f"if = {{ limit = {{ has_variable = {g.var} }} add = 1 }}" for g in priv(k)]),
              "}"]
    lines += _comment("Actor scope. Its privileges' weights, without tenure: an AI government grants one only while "
                      "this, with the new one's weight, stays at or under te_pa_pv_ai_most_w (te_pa_pv_ai_room; the "
                      "owner, 2026-12-08).")
    lines += ["te_pa_gen_pv_priv_w = {",
              *_pv_by_kind(lambda k: [f"if = {{ limit = {{ has_variable = {g.var} }} add = {g.weight} }}"
                                      for g in priv(k)]),
              "}"]
    lines += _comment("Actor scope. Its liabilities' weights, imposed or agreed: each takes off part of its Entitlement "
                      "(te_pa_pv_entitle_value; the owner, 2026-12-27).")
    lines += ["te_pa_gen_pv_liab_w = {",
              *_pv_by_kind(lambda k: [f"if = {{ limit = {{ has_variable = {g.var} }} add = {g.weight} }}"
                                      for g in liab(k)]),
              "}"]
    lines += ["te_pa_gen_pv_held_n = {",
              *_pv_by_kind(lambda k: [f"if = {{ limit = {{ has_variable = {g.var} }} add = 1 }}"
                                      for g in cfg.PV_GRANTS if g.kind == k]),
              "}"]
    for axis in cfg.PV_AXES:
        lines += _comment(f"Actor scope. Its grants' upkeep on the {axis} axis (§ 5.1), each by its laws' factor.")
        lines += [f"te_pa_gen_pv_up_{axis}_value = {{",
                  *_pv_by_kind(lambda k, axis=axis: [
                      f"if = {{ limit = {{ has_variable = {g.var} }} add = te_pa_gen_pv_upk_{g.id}_{axis} }}"
                      for g in cfg.PV_GRANTS if g.kind == k and axis in _pv_axes(g)]),
                  "}"]
    return _block(lines)



# ---------------------------------------------------------------------------
# The grant picker (private_actors_config.PV_PICKER; docs/superpowers/specs/2026-12-08-pa-grant-picker-design.md)
# ---------------------------------------------------------------------------

# The curves the popup reads "with it" (§ 6): (the copy's stem, the hand file, its value, its input, the shifted
# input's stem). A new privilege's tenure factor is 1, so Entrenchment with it is E plus its weight (1 or 2); a coerced
# liability adds its weight to Burden. Each copy is its source's body with the input renamed, read from the hand file
# when the generator runs, so a retuned curve regenerates its copies (test_pa_privileges.py's CurveCopyTest).
PV_PICKER_CURVES = (
    ("bd_entr", "common/script_values/te_pa_pv_values.txt", "te_pa_bd_entr_value", "te_pa_gen_pv_entr_value",
     "te_pa_gen_pvp_e"),
    ("rest", "common/script_values/te_pa_pv_values.txt", "te_pa_fv_rest_value", "te_pa_gen_pv_entr_value",
     "te_pa_gen_pvp_e"),
    ("bgriev", "common/script_values/te_pa_pv_values.txt", "te_pa_pv_burden_griev_value", "te_pa_gen_pv_burden_value",
     "te_pa_gen_pvp_b"),
    ("bmil", "common/script_values/te_pa_org_values.txt", "te_pa_ml_burden_value", "te_pa_gen_pv_burden_value",
     "te_pa_gen_pvp_b"),
    # Entitlement with one more privilege (ent), and with one more liability, imposed or agreed (entl)
    ("ent", "common/script_values/te_pa_pv_values.txt", "te_pa_pv_entitle_value", "te_pa_gen_pv_entr_value",
     "te_pa_gen_pvp_e"),
    ("entl", "common/script_values/te_pa_pv_values.txt", "te_pa_pv_entitle_value", "te_pa_gen_pv_liab_w",
     "te_pa_gen_pvp_lw"),
)
PV_PICKER_PREAMBLE = """\
# The grant picker (private_actors_config.PV_PICKER; docs/superpowers/specs/2026-12-08-pa-grant-picker-design.md § 6):
# what the popup on a grant reads. Actor scope, te_pa_gen_pvp_*: Entrenchment and Burden with one or two more
# (te_pa_gen_pvp_e_p<n>, te_pa_gen_pvp_b_p<n>) and the curves at them, copied from their hand-written sources; per
# grant, the Favor its making pays now (0 within its ten years), its part of Entrenchment at fifteen years and what
# revoking it will cost then. Container scope, a row (te_pa_rows, te_pa_ma_rows), te_pa_gen_pvr_*: each of those, and
# each grant's upkeep under the laws, law price and revocation cost now, read live on the row's actor, as the page
# reads a figure the player acts on (gui_style_guide.md rule 5).
"""


def _source_block(root: Path, rel: str, name: str) -> list:
    """The body lines of a top-level `name = { ... }` in a hand-written file, as written (tabs kept, comments
    dropped)."""
    lines = (root / rel).read_text(encoding="utf-8-sig").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(f"{name} = {{"))
    body, depth = [], 0
    for line in lines[start:]:
        code = line.split("#", 1)[0]
        depth += code.count("{") - code.count("}")
        body.append(code.rstrip())
        if depth == 0:
            break
    return [b for b in body[1:-1] if b.strip()]


def _pvr(name: str, actor_value: str) -> str:
    return f"te_pa_gen_pvr_{name} = {{ value = 0 var:te_pa_r_firm ?= {{ add = {actor_value} }} }}"


def render_pv_picker_values(root: Path = ROOT) -> str:
    lines = [PV_PICKER_PREAMBLE]
    for n in (1, 2):
        lines += [f"te_pa_gen_pvp_e_p{n} = {{ value = te_pa_gen_pv_entr_value add = {n} }}",
                  f"te_pa_gen_pvp_b_p{n} = {{ value = te_pa_gen_pv_burden_value add = {n} }}",
                  f"te_pa_gen_pvp_lw_p{n} = {{ value = te_pa_gen_pv_liab_w add = {n} }}"]
    for stem, rel, value, given, shifted in PV_PICKER_CURVES:
        body = _source_block(root, rel, value)
        for n in (1, 2):
            lines += _comment(f"{value} ({rel}) at {shifted}_p{n}.")
            lines += [f"te_pa_gen_pvp_{stem}_p{n} = {{", *(b.replace(given, f"{shifted}_p{n}") for b in body), "}"]
    picks = {p.id: p for p in cfg.PV_PICKER}
    for g in cfg.PV_GRANTS:
        if g.side != "privilege":
            continue
        p = picks[g.id]
        if g.pays_favor:
            lines.append(f"te_pa_gen_pvp_gfv_{g.id} = {{ value = 0 if = {{ limit = {{ trigger_if = {{ limit = {{ "
                         f"has_variable = {g.var}_fv_month }} var:{g.var}_fv_month <= te_pa_fv_again_cut }} }} "
                         f"value = te_pa_gen_pv_gfv_{g.id} }} }}")
        elif p.favor:
            amount, test = p.favor
            lines.append(f"te_pa_gen_pvp_gfv_{g.id} = {{ value = 0 if = {{ limit = {{ {test} }} value = {amount} }} }}")
        lines.append(f"te_pa_gen_pvp_part15_{g.id} = {{ value = te_pa_gen_pv_{g.id}_weight "
                     "multiply = { value = 1 add = te_pa_pv_tf_entr_rise } }")
        # its revocation at fifteen years: the base x the revocation factor's top x the others' fallout
        lines.append(f"te_pa_gen_pvp_rv15_mult_{g.id} = {{ value = te_pa_gen_pv_entr_value "
                     f"subtract = te_pa_gen_pv_part_{g.id} min = 0 divide = te_pa_pv_fallout_div add = 1 "
                     "multiply = { value = 1 add = te_pa_pv_tf_revoke_rise } }")
        lines.append(f"te_pa_gen_pvp_rvg15_{g.id} = {{ value = te_pa_gen_pv_{g.id}_rv_griev "
                     f"multiply = te_pa_gen_pvp_rv15_mult_{g.id} }}")
        lines.append(f"te_pa_gen_pvp_rvf15_{g.id} = {{ value = te_pa_gen_pv_{g.id}_rv_favor "
                     f"multiply = te_pa_gen_pvp_rv15_mult_{g.id} }}")
        lines.append(f"te_pa_gen_pvp_rva15_{g.id} = {{ value = te_pa_gen_pv_{g.id}_rv_appr "
                     f"multiply = te_pa_gen_pvp_rv15_mult_{g.id} round = yes min = te_pa_pv_appr_most_neg }}")
    lines += _comment("Container scope, a row: the same, read on the row's actor (te_pa_r_firm: a company, or an "
                      "organization's movement).")
    lines += [_pvr("bur_unit", "te_pa_pv_bur_unit_value"), _pvr("bur_size", "te_pa_pv_size_factor_value"),
              _pvr("imp_appr", "te_pa_sa_backers_pts"),
              _pvr("e", "te_pa_gen_pv_entr_value"), _pvr("b", "te_pa_gen_pv_burden_value"),
              _pvr("bd_entr", "te_pa_bd_entr_value"), _pvr("rest", "te_pa_fv_rest_value"),
              _pvr("bgriev", "te_pa_pv_burden_griev_value"), _pvr("bmil", "te_pa_ml_burden_value"),
              _pvr("ent", "te_pa_pv_entitle_value")]
    for stem in ("e", "b", "ent", "entl", "bd_entr", "rest", "bgriev", "bmil"):
        lines += [_pvr(f"{stem}_p{n}", f"te_pa_gen_pvp_{stem}_p{n}") for n in (1, 2)]
    for g in cfg.PV_GRANTS:
        lines += [_pvr(f"upk_{g.id}_{axis}", f"te_pa_gen_pv_upk_{g.id}_{axis}") for axis in _pv_axes(g)]
        lines += [_pvr(f"base_{g.id}_{axis}", f"te_pa_gen_pv_{g.id}_up_{axis}") for axis, _ in g.upkeep]
        if g.law_priced:
            lines.append(_pvr(f"law_{g.id}", f"te_pa_gen_pv_law_{g.id}"))
        if g.side == "privilege":
            lines += [_pvr(f"{k}_{g.id}", f"te_pa_gen_pv_{k}_{g.id}") for k in ("rvg", "rvf", "rva", "part")]
            lines += [_pvr(f"{k}15_{g.id}", f"te_pa_gen_pvp_{k}15_{g.id}") for k in ("rvg", "rvf", "rva", "part")]
            if g.pays_favor or picks[g.id].favor:
                lines.append(_pvr(f"gfv_{g.id}", f"te_pa_gen_pvp_gfv_{g.id}"))
    return _block(lines)

# The grant picker's GUI and figure strings (PV_PICKER; the picker spec §§ 4, 5). The shapes are hand-written types,
# te_pa_grants.gui's (te_pa_pv_tile, te_pa_pv_head, te_pa_pv_part_head, te_pa_pv_row, te_pa_pv_mrow, te_pa_pv_column)
# and te_pa_widgets.gui's te_pa_action_button; this writes an instance a grant: its tile in its kind's grid and its
# section of the popup.
PV_CONCEPT = {"ovs": "oversight", "ovo": "oversight"}
PV_AXIS_WORD = {"auth": "authority", "bur": "bureaucracy", "exp": "treasury", "legit": "legit"}


def _gt0(expr: str) -> str:
    return f"GreaterThan_CFixedPoint( {expr}, '(CFixedPoint)0' )"


def _rv(name: str) -> str:
    """A row's copy of its actor (te_pa_r_*), read on the row."""
    return f"ScriptContainer.GetVariableValue('{name}')"


def _sv(name: str) -> str:
    """A value read live on the row (te_pa_gen_pvr_*, or a constant)."""
    return f"ScriptContainer.MakeScope.ScriptValue('{name}')"


def _pv_held(g) -> str:
    return _gt0(_rv(f"te_pa_r_pv_{g.id}"))


def _pv_root() -> str:
    return "GuiScope.SetRoot( GetPlayer.MakeScope ).AddScope( 'te_pa_row', ScriptContainer.MakeScope ).End"


def _pv_offers(g) -> list:
    """The roles a grant's tile is "Available" by: its grant, or either of a liability's modes."""
    return ["grant"] if g.side == "privilege" else ["neg", "imp"]


def _pv_axes_charged(g, mode: str) -> list:
    """The upkeep axes a mode pays: every axis, less those charged only while coerced (§ 5.6) when negotiated."""
    return [a for a in _pv_axes(g) if mode != "neg" or a not in g.coerced_axes]


def _pv_row(label: str, value: str, tip: str | None = None, visible: str | None = None, kind: str = "te_pa_pv_row",
            indent: str = "\t\t\t") -> list:
    out = [f"{indent}{kind} = {{"]
    if visible:
        out.append(f'{indent}\tvisible = "[{visible}]"')
    if tip:
        out.append(f'{indent}\tblockoverride "row_tip" {{ tooltip = "{tip}" }}')
    out += [f'{indent}\tblockoverride "row_label" {{ text = "{label}" }}',
            f'{indent}\tblockoverride "row_value" {{ text = "{value}" }}', f"{indent}}}"]
    return out


# Resenters found live rather than named by type (PvGrant.resented_by): the popup lists the player's groups each
# would charge now, through te_pa_resent_<tag>_ig_sgui / _any_sgui (te_pa_sguis.txt). An organization's Demand's
# opponents are read in government alone, as te_pa_gen_pv_resent_refresh charges them.
_PV_RESENT_LIVE = {
    "demand_hostile": ("dem", "AccessPlayer.AccessInterestGroupsInGovernment", True),
    "te_pa_gen_ig_business_hostile": ("biz", "AccessPlayer.AccessAllInterestGroups", False),
}


def _pv_resent_row(g, indent: str) -> list:
    """The Resented by row naming the groups, for a grant whose resenters are found live (_PV_RESENT_LIVE)."""
    tag, groups, row = _PV_RESENT_LIVE[g.resented_by]
    scope = "GuiScope.SetRoot( GetPlayer.MakeScope )" + (".AddScope( 'te_pa_row', ScriptContainer.MakeScope )" if row else "")
    any_ = f"GetScriptedGui('te_pa_resent_{tag}_any_sgui').IsShown( {scope}.End )"
    one = f"GetScriptedGui('te_pa_resent_{tag}_ig_sgui').IsShown( {scope}.AddScope( 'te_pa_ig', InterestGroup.MakeScope ).End )"
    i = indent
    return [f"{i}te_pa_pv_resent_row = {{",
            f'{i}\tblockoverride "row_tip" {{ tooltip = "te_pa_pvgen_{g.id}_resent_tt" }}',
            f'{i}\tblockoverride "row_label" {{ text = "te_pa_pvg_l_resent" }}',
            f'{i}\tblockoverride "resent_none" {{ visible = "[Not( {any_} )]" }}',
            f'{i}\tblockoverride "resent_igs" {{ datamodel = "[{groups}]" }}',
            f'{i}\tblockoverride "resent_ig" {{ visible = "[{one}]" }}',
            f"{i}}}"]


# Rows of one kind stand under one label, named once on the first of a run (the owner, 2026-12-17: "ceilings once on
# the left and each kind of ceiling on its own row"): a hand row whose name starts with a key here ("ceil",
# "ceil_cells") takes that key's label, the rest of a run none. Each such row's figure names what it is.
PV_ROW_GROUPS = {"ceil": "te_pa_pvg_l_ceil", "rceil": "te_pa_pvg_l_rceil", "oceil": "te_pa_pvg_l_oceil",
                 "goal": "te_pa_pvg_l_goal"}


def _pv_row_group(row: str) -> str | None:
    head = row.split("_")[0]
    return head if head in PV_ROW_GROUPS else None


def _pv_hand_rows(g, rows, indent: str, kind: str = "te_pa_pv_row") -> list:
    out = []
    prev = None
    for row, has_tip in rows:
        key = f"te_pa_pvg_{g.id}_{row}"
        group = _pv_row_group(row)
        label = key if group is None else ("te_pa_empty" if group == prev else PV_ROW_GROUPS[group])
        prev = group
        out += _pv_row(label, f"{key}_v", f"{key}_tt" if has_tip else None, kind=kind, indent=indent)
    return out


def _pv_part(key: str, indent: str) -> list:
    return [f"{indent}te_pa_pv_part_head = {{", f'{indent}\tblockoverride "part_text" {{ text = "{key}" }}',
            f"{indent}}}"]


def _pv_button(pick, role: str, indent: str) -> list:
    _, sgui, label, tip = next(a for a in pick.actions if a[0] == role)
    return [
        f"{indent}te_pa_pv_button = {{",
        f"{indent}\tdatacontext = \"[GetScriptedGui('{sgui}')]\"",
        f'{indent}\tenabled = "[ScriptedGui.IsValid( {_pv_root()} )]"',
        f'{indent}\tonclick = "[ScriptedGui.Execute( {_pv_root()} )]"',
        f"{indent}\tonclick = \"[GetVariableSystem.Clear('te_pa_pv_pick')]\"",
        f'{indent}\ttooltip = "{tip}"',
        f'{indent}\tblockoverride "action_text" {{ text = "{label}" }}',
        f"{indent}}}",
    ]


def _pv_upkeep_rows(g, axes, live: bool, indent: str, kind: str = "te_pa_pv_row") -> list:
    """An upkeep row an axis. Held, a row shows only while the row's held figure is above 0: an axis charged only
    while a liability is imposed reads 0 under an agreement ("Upkeep 0 authority" beside the bureaucracy, seen in
    game 2026-12-08). The held figures have min = 0, so 0 is "not charged"."""
    out = []
    shown_before = []  # the upkeep rows above this one, held: the label goes on the first of them that shows
    for axis in axes:
        key = f"te_pa_pvgen_{g.id}_upk_{axis}"
        held = _rv(f"te_pa_r_pv_{g.id}_up_{axis}")
        # a give-back's held figure is at or below 0, so it shows while below
        shown = f"LessThan_CFixedPoint( {held}, '(CFixedPoint)0' )" if _pv_refund(g, axis) else _gt0(held)
        # a give-back is labeled for what it does ("Gives 12 bureaucracy"), not as a negative upkeep (the owner,
        # 2026-12-09: "phrase it as giving bureaucracy rather than negative maintenance")
        if _pv_refund(g, axis):
            label = f"te_pa_pvg_l_gives_{axis}"
        elif not shown_before:
            label = "te_pa_pvg_l_upk"
        elif live:
            label = "te_pa_empty"  # Upkeep is named once, on the first row (the owner, 2026-12-17)
        else:
            label = f"te_pa_pvgen_{g.id}_upk_{axis}_lbl"
        if not _pv_refund(g, axis):
            shown_before.append(shown)
        out += _pv_row(label, f"{key}_{'v' if live else 'held_v'}", f"{key}_tt", kind=kind,
                       visible=None if live else shown, indent=indent)
    return out


def _pv_any(terms: list) -> str:
    """Or over the GUI terms, nested two at a time."""
    out = terms[0]
    for term in terms[1:]:
        out = f"Or( {out}, {term} )"
    return out


# The hover on a grant's Entitlement row, by kind: what it is and what it does.
PV_OVER_TT = {"firm": "te_pa_pv_card_om_tt", "org": "te_pa_pv_card_om_org_tt", "ca": "te_pa_pv_card_om_org_tt",
              "bloc": "te_rb_pv_card_om_tt", "crim": "te_crim_pv_card_om_tt"}


def _pv_section(g, pick) -> list:
    i3 = "\t\t\t"
    held = _pv_held(g)
    firm = g.kind == "firm"
    lines = [
        "\t\tflowcontainer = {",
        f"\t\t\tvisible = \"[GetVariableSystem.HasValue( 'te_pa_pv_pick', '{g.id}' )]\"",
        "\t\t\tdirection = vertical",
        "\t\t\tignoreinvisible = yes",
        "\t\t\tspacing = 4",
        "",
        "\t\t\tte_pa_pv_head = {",
        f'\t\t\t\tblockoverride "head_icon" {{ texture = "{pick.icon}" }}',
        f'\t\t\t\tblockoverride "head_name" {{ text = "te_pa_pvgen_{g.id}_name" }}',
        f'\t\t\t\tblockoverride "head_name_tip" {{ tooltip = "concept_te_pa_pv_{PV_CONCEPT.get(g.id, g.id)}_desc" }}',
        f'\t\t\t\tblockoverride "head_side" {{ text = "te_pa_pvgen_{g.id}_side" }}',
        f'\t\t\t\tblockoverride "head_status" {{ text = "te_pa_pvgen_{g.id}_status" }}',
        "\t\t\t}",
    ]
    # --- not held ---
    off = [f"{i3}flowcontainer = {{", f'{i3}\tvisible = "[Not( {held} )]"', f"{i3}\tdirection = vertical",
           f"{i3}\tignoreinvisible = yes", f"{i3}\tspacing = 4", ""]
    j = i3 + "\t"
    if g.side == "privilege":
        off += _pv_part("te_pa_pvg_h_grant", j)
        if g.pays_favor or pick.favor:
            off += _pv_row("te_pa_pvg_l_favor", f"te_pa_pvgen_{g.id}_favor_v", f"te_pa_pvgen_{g.id}_favor_tt", indent=j)
        off += _pv_hand_rows(g, pick.now_rows, j)
        if g.resented_by in _PV_RESENT_LIVE:
            off += _pv_resent_row(g, j)
        elif g.resented_by:
            off += _pv_row("te_pa_pvg_l_resent", f"te_pa_pvgen_{g.id}_resent_v", f"te_pa_pvgen_{g.id}_resent_tt", indent=j)
        off += _pv_part("te_pa_pvg_h_year", j)
        off += _pv_upkeep_rows(g, _pv_axes(g), True, j)
        off += _pv_hand_rows(g, pick.year_rows, j)
        # only while the grant would move it: "44 → 44" (a level already at its cap) is a row with nothing to say
        off += _pv_row("te_pa_pvg_l_rest", f"te_pa_pvgen_w{g.weight}_rest_v", "te_pa_pvg_rest_tt",
                       visible=(f"NotEqualTo_CFixedPoint( {_sv('te_pa_gen_pvr_rest')}, "
                                f"{_sv(f'te_pa_gen_pvr_rest_p{g.weight}')} )"), indent=j)
        off += _pv_part("te_pa_pvg_h_age", j)
        off += _pv_row("te_pa_pvg_l_entr", f"te_pa_pvgen_w{g.weight}_entr_v", f"te_pa_pvgen_{g.id}_entr_tt", indent=j)
        if firm:
            off += _pv_row("te_pa_pvg_l_bold", f"te_pa_pvgen_w{g.weight}_bold_v", "te_pa_pvg_bold_tt", indent=j)
        off += _pv_row("te_pa_pvg_l_over", f"te_pa_pvgen_w{g.weight}_ent_v", PV_OVER_TT[g.kind], indent=j)
        off += _pv_row("te_pa_pvg_l_rv_later", f"te_pa_pvgen_{g.id}_rv_v", f"te_pa_pvgen_{g.id}_rv_tt", indent=j)
        off += _pv_hand_rows(g, pick.age_rows, j)
        off += [f"{j}te_pa_pv_buttons = {{", f'{j}\tblockoverride "buttons" {{']
        off += _pv_button(pick, "grant", j + "\t\t")
        off += [f"{j}\t}}", f"{j}}}"]
    else:
        modes = ["neg", "imp"] if "negotiated" in g.modes else ["imp"]
        shared_axes = [a for a in _pv_axes(g) if a not in g.coerced_axes] if len(modes) == 2 else []
        # what the modes share, in a box as wide as the two columns (the owner, 2026-12-08)
        b = j + "\t\t"
        off += [f"{j}te_pa_pv_box = {{", f'{j}\tblockoverride "box_head" {{ text = "te_pa_pvg_h_shared" }}',
                f'{j}\tblockoverride "box_rows" {{']
        off += _pv_upkeep_rows(g, shared_axes, True, b, kind="te_pa_pv_brow")
        off += _pv_hand_rows(g, pick.year_rows, b, kind="te_pa_pv_brow")
        # a bloc's hover is its own: the frame's links the firms' concepts of Entrenchment and Burden (TextTest)
        off += _pv_row("te_pa_pvg_l_ages", "te_pa_pvg_liab_ages_v",
                       {"bloc": "te_rb_pvg_liab_ages_tt", "crim": "te_crim_pvg_liab_ages_tt"}.get(
                           g.kind, "te_pa_pvg_liab_ages_tt"), kind="te_pa_pv_brow",
                       indent=b)
        # what it takes off the actor's Entitlement in either mode, while there is any to take
        off += _pv_row("te_pa_pvg_l_over", f"te_pa_pvgen_w{g.weight}_entl_v", PV_OVER_TT[g.kind],
                       visible=_gt0(_sv("te_pa_gen_pvr_ent")), kind="te_pa_pv_brow", indent=b)
        off += _pv_hand_rows(g, pick.age_rows, b, kind="te_pa_pv_brow")
        off += [f"{j}\t}}", f"{j}}}"]
        off += [f"{j}te_pa_pv_columns = {{", f'{j}\tblockoverride "columns" {{']
        k = j + "\t\t"
        for mode in modes:
            m = k + "\t\t"
            off += [f"{k}te_pa_pv_column = {{",
                    f'{k}\tblockoverride "column_head" {{ text = "te_pa_pvg_mode_{mode}" }}',
                    f'{k}\tblockoverride "column_rows" {{']
            if mode == "neg":
                off += _pv_row("te_pa_pvg_l_once", "te_pa_pvg_nothing_v", "te_pa_pvg_neg_once_tt", kind="te_pa_pv_mrow",
                               indent=m)
                off += _pv_row("te_pa_pvg_l_negfv", f"te_pa_pvgen_{g.id}_negfv_v", "te_pa_pvg_negfv_tt",
                               kind="te_pa_pv_mrow", indent=m)
                off += _pv_upkeep_rows(g, [a for a in _pv_axes_charged(g, "neg") if a not in shared_axes], True, m,
                                       kind="te_pa_pv_mrow")
                off += _pv_row("te_pa_pvg_l_burden", "te_pa_pvg_burden_none_v", "te_pa_pvg_neg_burden_tt",
                               kind="te_pa_pv_mrow", indent=m)
            else:
                if pick.now_rows:
                    off += _pv_hand_rows(g, pick.now_rows, m, kind="te_pa_pv_mrow")
                else:
                    off += _pv_row("te_pa_pvg_l_once", f"te_pa_pvg_imp_once_{g.kind}_v", f"te_pa_pvg_imp_once_{g.kind}_tt",
                                   kind="te_pa_pv_mrow", indent=m)
                if pick.imp_appr:
                    # the approval its group withdraws, named, in whole points (te_pa_sa_backers_pts)
                    off += _pv_row("te_pa_pvg_l_appr", f"te_pa_pvg_imp_appr_{g.kind}_v", f"te_pa_pvg_imp_appr_{g.kind}_tt",
                                   kind="te_pa_pv_mrow", indent=m)
                if g.resented_by:
                    # te_pa_gen_pv_resent_refresh charges it only while imposed (resent_coerced: IP Licensing)
                    off += _pv_row("te_pa_pvg_l_resent", f"te_pa_pvgen_{g.id}_resent_v", f"te_pa_pvgen_{g.id}_resent_tt",
                                   kind="te_pa_pv_mrow", indent=m)
                off += _pv_upkeep_rows(g, [a for a in _pv_axes(g) if a not in shared_axes], True, m,
                                       kind="te_pa_pv_mrow")
                off += _pv_row("te_pa_pvg_l_burden", f"te_pa_pvgen_w{g.weight}_burden_v", "te_pa_pvg_burden_tt",
                               kind="te_pa_pv_mrow", indent=m)
                if firm or g.kind in ("bloc", "crim"):
                    # Burden's Grievance: a firm's at its turn (te_pa_pv_turn), a bloc's and a network's at their own
                    # (te_rb_turn, te_crim_turn)
                    off += _pv_row("te_pa_pvg_l_bgriev", f"te_pa_pvgen_w{g.weight}_bgriev_v",
                                   {"bloc": "te_rb_pvg_bgriev_tt", "crim": "te_crim_pvg_bgriev_tt"}.get(
                                       g.kind, "te_pa_pvg_bgriev_tt"),
                                   kind="te_pa_pv_mrow", indent=m)
                else:
                    off += _pv_row("te_pa_pvg_l_bmil", f"te_pa_pvgen_w{g.weight}_bmil_v", "te_pa_pvg_bmil_tt",
                                   kind="te_pa_pv_mrow", indent=m)
            off += [f"{k}\t}}", f"{k}}}"]
        off += [f"{j}\t}}", f"{j}}}"]
        # the modes' buttons on one line under the columns, a 320 slot each
        off += [f"{j}te_pa_pv_slots = {{", f'{j}\tblockoverride "slots" {{']
        for mode in modes:
            off += [f"{k}te_pa_pv_slot = {{", f'{k}\tblockoverride "slot_button" {{']
            off += _pv_button(pick, mode, k + "\t\t")
            off += [f"{k}\t}}", f"{k}}}"]
        off += [f"{j}\t}}", f"{j}}}"]
    off.append(f"{i3}}}")
    # --- held ---
    on = [f"{i3}flowcontainer = {{", f'{i3}\tvisible = "[{held}]"', f"{i3}\tdirection = vertical",
          f"{i3}\tignoreinvisible = yes", f"{i3}\tspacing = 4", ""]
    if g.side == "privilege":
        on += _pv_part("te_pa_pvg_h_revoke", j)
        on += _pv_row("te_pa_pvg_l_rv_now", f"te_pa_pvgen_{g.id}_rv_held_v", "te_pa_pvg_rv_held_tt", indent=j)
        on += _pv_part("te_pa_pvg_h_year", j)
        on += _pv_upkeep_rows(g, _pv_axes(g), False, j)
        on += _pv_hand_rows(g, pick.year_rows, j)
        on += _pv_part("te_pa_pvg_h_age", j)
        on += _pv_row("te_pa_pvg_l_held", f"te_pa_pvgen_{g.id}_years_v", None, indent=j)
        on += _pv_row("te_pa_pvg_l_part", f"te_pa_pvgen_{g.id}_part_v", f"te_pa_pvgen_{g.id}_entr_tt", indent=j)
        on += _pv_row("te_pa_pvg_l_rv_15", f"te_pa_pvgen_{g.id}_rv15_v", f"te_pa_pvgen_{g.id}_rv_tt", indent=j)
        on += [f"{j}te_pa_pv_buttons = {{", f'{j}\tblockoverride "buttons" {{']
        on += _pv_button(pick, "revoke", j + "\t\t")
        on += [f"{j}\t}}", f"{j}}}"]
    else:
        neg = _gt0(_rv(f"te_pa_r_pv_{g.id}_neg")) if "negotiated" in g.modes else None
        on += _pv_part("te_pa_pvg_h_lift", j)
        on += _pv_row("te_pa_pvg_l_lift", f"te_pa_pvgen_{g.id}_lift_v", None, indent=j)
        on += _pv_part("te_pa_pvg_h_year", j)
        if neg:
            on += _pv_row("te_pa_pvg_l_negfv", f"te_pa_pvgen_{g.id}_negfv_v", "te_pa_pvg_negfv_tt", visible=neg, indent=j)
        on += _pv_upkeep_rows(g, _pv_axes(g), False, j)
        on += _pv_hand_rows(g, pick.year_rows, j)
        on += _pv_part("te_pa_pvg_h_age", j)
        on += _pv_row("te_pa_pvg_l_held", f"te_pa_pvgen_{g.id}_years_v", None, indent=j)
        on += _pv_row("te_pa_pvg_l_burden", f"te_pa_pvgen_{g.id}_burden_held_v", "te_pa_pvg_burden_tt", indent=j)
        if g.resented_by:
            # while it stands imposed (an agreement draws no resentment: te_pa_gen_pv_resent_refresh)
            on += _pv_row("te_pa_pvg_l_resent", f"te_pa_pvgen_{g.id}_resent_v", f"te_pa_pvgen_{g.id}_resent_tt",
                          visible=f"Not( {_gt0(_rv(f'te_pa_r_pv_{g.id}_neg'))} )" if "negotiated" in g.modes else None,
                          indent=j)
        on += [f"{j}te_pa_pv_buttons = {{", f'{j}\tblockoverride "buttons" {{']
        on += _pv_button(pick, "lift", j + "\t\t")
        on += [f"{j}\t}}", f"{j}}}"]
    on.append(f"{i3}}}")
    return lines + off + on + ["\t\t}"]


_PV_MINE = "And( Country.IsLocalPlayer, Not( GetMetaPlayer.IsObserver ) )"
# "Our own page" in text: a tooltip on a datamodel item's widget sees ScriptContainer and the globals, never Country
# (GUI guide gotcha #24; the tiles' hovers failed every frame on Country.IsLocalPlayer in game, 2026-12-08). The
# foreign view (te_pa_actor_foreign) is the one page of another country's actor, and every other opener clears it.
_PV_OURS_LOC = "Not( GetVariableSystem.Exists('te_pa_actor_foreign') )"
_PV_MINE_LOC = f"And( {_PV_OURS_LOC}, Not( GetMetaPlayer.IsObserver ) )"


def _pv_tile_held(g, loc: bool = False) -> str:
    """The tile's "held": a covert grant shows as held on its own government's page only (§ 6.2), as its line did.
    The tile's hover chooses the held line by this same test (loc: read without Country)."""
    held = _pv_held(g)
    if g.covert_law:
        ours = _PV_OURS_LOC if loc else "Country.IsLocalPlayer"
        held = f"And( {held}, Or( Not( {_gt0(_rv(f'te_pa_r_pv_{g.id}_cov'))} ), {ours} ) )"
    return held


def _pv_tile_offers(g, pick) -> list:
    """The actions a tile is "Available" by, as (role, scripted GUI)."""
    return [(role, sgui) for role, sgui, _, _ in pick.actions if role in _pv_offers(g)]


def _pv_tile_valid(g, pick) -> str:
    valid = [f"GetScriptedGui('{sgui}').IsValid( {_pv_root()} )" for _, sgui in _pv_tile_offers(g, pick)]
    return valid[0] if len(valid) == 1 else f"Or( {valid[0]}, {valid[1]} )"


def _pv_tile(g, pick) -> list:
    held = _pv_tile_held(g)
    valid_any = _pv_tile_valid(g, pick)
    mine = _PV_MINE
    return [
        "\t\t\tte_pa_pv_tile = {",
        f"\t\t\t\tonclick = \"[GetVariableSystem.Set( 'te_pa_pv_pick', '{g.id}' )]\"",
        f'\t\t\t\tenabled = "[{mine}]"',
        f'\t\t\t\ttooltip = "te_pa_pvgen_{g.id}_tile_tt"',
        f'\t\t\t\tblockoverride "tile_icon" {{ texture = "{pick.icon}" }}',
        # full brightness while held or while we may make it now; dimmed only where it is out of reach (the GUI pass
        # of 2026-12-18: a dim tile read as disabled, and most of the grid is on offer)
        f'\t\t\t\tblockoverride "tile_alpha" {{ alpha = "[Select_float( Or( {held}, And( {mine}, {valid_any} ) ), \'(float)1\', \'(float)0.45\' )]" }}',
        f'\t\t\t\tblockoverride "tile_held" {{ visible = "[{held}]" }}',
        # the grant's name in our era, as its popup's buttons give it (the owner, 2026-12-09: "Standing Procurement"
        # on the tile, not the concept's "Procurement Contract")
        f'\t\t\t\tblockoverride "tile_name" {{ text = "te_pa_pvgen_{g.id}_name" }}',
        f'\t\t\t\tblockoverride "tile_word_held" {{ visible = "[{held}]" text = "te_pa_pvgen_{g.id}_word" }}',
        f'\t\t\t\tblockoverride "tile_word_open" {{ visible = "[And( Not( {held} ), And( {mine}, {valid_any} ) )]" }}',
        f'\t\t\t\tblockoverride "tile_word_shut" {{ visible = "[And( Not( {held} ), And( {mine}, Not( {valid_any} ) ) )]" }}',
        f'\t\t\t\tblockoverride "tile_word_other" {{ visible = "[And( Not( {held} ), Not( {mine} ) )]" }}',
        "\t\t\t}",
    ]


# Tiles a row of the grant picker: the card is 480 wide, four tiles of 114 with 8 between (te_pa_pv_tile). Eight
# privileges a side (the owner, 2026-12-08) take two rows.
PV_TILES_A_ROW = 4


def render_pv_picker_gui() -> str:
    out = [HEADER.replace("# ", "### ", 1).replace("\n# ", "\n### "),
           "### The grant picker (private_actors_config.PV_PICKER; docs/superpowers/specs/2026-12-08-pa-grant-picker-design.md):",
           "### each kind's grid of tiles, for its card (te_pa_page_grants, te_pa_ma_page_grants), and each kind's sections",
           "### of the popup (te_pa_pv_popup), one a grant, shown on the client-side key te_pa_pv_pick. The shapes are",
           "### te_pa_grants.gui's. Every figure reads the row: its copy of the actor, or a value read live on it",
           "### (te_pa_gen_pvr_*).", "", "types te_pa_grants_generated", "{"]
    picks = {p.id: p for p in cfg.PV_PICKER}
    for kind in _pv_kinds_held():
        grants = [g for g in cfg.PV_GRANTS if g.kind == kind]
        out += [f"\t### The {kind}'s grid: its privileges, then its liabilities, each under its label in rows of "
                f"{PV_TILES_A_ROW}.",
                f"\ttype te_pa_pv_grid_{kind} = flowcontainer {{", "\t\tdirection = vertical", "\t\tignoreinvisible = yes",
                "\t\tspacing = 4", ""]
        for side, word in (("privilege", "priv"), ("liability", "liab")):
            mine = [g for g in grants if g.side == side]
            if not mine:
                # a kind with grants of one side only (a bloc's before slice c3b) draws no empty label
                continue
            # a bloc's label is its own (te_rb_pvg_row_*): the frame's links the firms' concept of a privilege, which a
            # container actor's page may not reach (test_pa_actor_reach.py, TextTest)
            label = {"bloc": f"te_rb_pvg_row_{word}", "crim": f"te_crim_pvg_row_{word}"}.get(kind, f"te_pa_pvg_row_{word}")
            out.append(f'\t\tte_pa_pv_grid_label = {{ blockoverride "label_text" {{ text = "{label}" }} }}')
            for at in range(0, len(mine), PV_TILES_A_ROW):
                out += ["\t\tflowcontainer = {", "\t\t\tdirection = horizontal", "\t\t\tspacing = 8", ""]
                for g in mine[at:at + PV_TILES_A_ROW]:
                    out += _pv_tile(g, picks[g.id])
                out.append("\t\t}")
        out += ["\t}", ""]
        out += [f"\t### The popup's sections for a {kind}'s grants: the one the key names shows.",
                f"\ttype te_pa_pv_popup_{kind} = flowcontainer {{", "\t\tdirection = vertical", "\t\tignoreinvisible = yes",
                ""]
        for g in grants:
            out += _pv_section(g, picks[g.id])
        out += ["\t}", ""]
    out.append("}")
    return _block(out)


def _pv_money_fig_loc(put, key: str, expr: str) -> str:
    """A pounds figure in K/M form: ``key`` picks ``key_n`` (whole, under 1,000, either sign) or ``key_k`` (|K) and is
    spliced where the figure goes as ``$key$``. Returns that splice."""
    put(key, f"[SelectLocalization( LessThan_CFixedPoint( Abs_CFixedPoint( {expr} ), '(CFixedPoint)1000' ), "
             f"'{key}_n', '{key}_k' )]")
    put(f"{key}_n", f"[{expr}|0]")
    put(f"{key}_k", f"[{expr}|K]")
    return f"${key}$"


def pv_picker_loc_entries() -> dict:
    """The picker's per-grant figure strings (te_pa_pvg_<id>_*): what each row reads, from the table. The labels and
    the prose are hand-written (te_miscellaneous_l_english.yml)."""
    e = {}
    picks = {p.id: p for p in cfg.PV_PICKER}

    def put(key, text):
        e[key] = f'0 "{text}"'

    for g in cfg.PV_GRANTS:
        p, i = picks[g.id], g.id
        name = f"[GetPlayer.GetCustom('te_pa_gen_pv_name_{i}')]"
        put(f"te_pa_pvgen_{i}_name", name)
        put(f"te_pa_pvgen_{i}_side", f"$te_pa_pvg_side_{'priv' if g.side == 'privilege' else 'liab'}_{g.kind}$ "
                                   f"$te_pa_pvg_weight$ #v {g.weight}#!.")
        held = _pv_held(g)
        years = f"#v [{_rv(f'te_pa_r_pv_{i}_y')}|0]#!"
        if "negotiated" in g.modes:
            neg = _gt0(_rv(f"te_pa_r_pv_{i}_neg"))
            put(f"te_pa_pvgen_{i}_word", f"[SelectLocalization( {neg}, 'te_pa_pvg_word_neg', 'te_pa_pvg_word_imp' )]")
            put(f"te_pa_pvgen_{i}_status", f"[SelectLocalization( {held}, SelectLocalization( {neg}, "
                                         f"'te_pa_pvgen_{i}_status_neg', 'te_pa_pvgen_{i}_status_imp' ), 'te_pa_pvg_status_off' )]")
            put(f"te_pa_pvgen_{i}_status_neg", f"$te_pa_pvg_status_held$ {years}. $te_pa_pvg_status_neg$")
            put(f"te_pa_pvgen_{i}_status_imp", f"$te_pa_pvg_status_held$ {years}. $te_pa_pvg_status_imp$")
        elif g.covert_law:
            cov = _gt0(_rv(f"te_pa_r_pv_{i}_cov"))
            # A privilege out in the open (a criminal network's, exposed) is one we gave, not one imposed: its years.
            shown = "te_pa_pvg_word_imp"
            if g.side == "privilege":
                shown = f"te_pa_pvgen_{i}_word_on"
                put(shown, f"$te_pa_pvg_word_held$ {years}")
            put(f"te_pa_pvgen_{i}_word", f"[SelectLocalization( {cov}, 'te_pa_pvg_word_cov', '{shown}' )]")
            put(f"te_pa_pvgen_{i}_status", f"[SelectLocalization( {held}, SelectLocalization( {cov}, "
                                         f"'te_pa_pvgen_{i}_status_cov', 'te_pa_pvgen_{i}_status_on' ), 'te_pa_pvg_status_off' )]")
            put(f"te_pa_pvgen_{i}_status_cov", f"$te_pa_pvg_status_held$ {years}. $te_pa_pvg_status_cov$")
            put(f"te_pa_pvgen_{i}_status_on", f"$te_pa_pvg_status_held$ {years}.")
        else:
            put(f"te_pa_pvgen_{i}_word", f"$te_pa_pvg_word_held$ {years}")
            put(f"te_pa_pvgen_{i}_status", f"[SelectLocalization( {held}, 'te_pa_pvgen_{i}_status_on', 'te_pa_pvg_status_off' )]")
            put(f"te_pa_pvgen_{i}_status_on", f"$te_pa_pvg_status_held$ {years}.")
        put(f"te_pa_pvgen_{i}_years_v", years)
        put(f"te_pa_pvgen_{i}_tile_tt",
            f"[SelectLocalization( {_pv_tile_held(g, loc=True)}, 'te_pa_pv_line_{i}_tt', 'te_pa_pvgen_{i}_tile_off_tt' )]")
        # not held: the grant's text, then on our own page the click and, while no offer is valid, its reasons
        # (§ 4: "why it is unavailable where it is")
        put(f"te_pa_pvgen_{i}_tile_off_tt", f"#b {name}#!\\n$concept_te_pa_pv_{PV_CONCEPT.get(i, i)}_desc$"
                                           f"[SelectLocalization( {_PV_MINE_LOC}, 'te_pa_pvgen_{i}_tile_mine_tt', 'te_pa_empty' )]")
        put(f"te_pa_pvgen_{i}_tile_mine_tt", f"\\n\\n$te_pa_pvg_tile_click$"
                                            f"[SelectLocalization( {_pv_tile_valid(g, p)}, 'te_pa_empty', 'te_pa_pvgen_{i}_tile_why' )]")
        offers = _pv_tile_offers(g, p)
        if len(offers) == 1:
            why = f"[GetScriptedGui('{offers[0][1]}').IsValidTooltip( {_pv_root()} )]"
        else:
            why = "\\n".join(f"$te_pa_pvg_mode_{role}$\\n[GetScriptedGui('{sgui}').IsValidTooltip( {_pv_root()} )]"
                              for role, sgui in offers)
        put(f"te_pa_pvgen_{i}_tile_why", f"\\n\\n$te_pa_pvg_tile_why$\\n{why}")
        # upkeep, live and as the row holds it. Pounds read K/M (42M, not 42000000), through a switch that prints a
        # figure under 1,000 whole, since |K prints a small one as 0.00K (scripting_best_practices.md, "`|K`
        # Abbreviates Every Figure, Zero Included"); the three figures take a key each (_pv_money_fig_loc), spliced as $key$.
        # held, an upkeep row after the first is labeled Upkeep only while no row above it shows (_pv_upkeep_rows)
        upk_shown = []
        for axis in _pv_axes(g):
            if _pv_refund(g, axis):
                continue
            if upk_shown:
                put(f"te_pa_pvgen_{i}_upk_{axis}_lbl",
                    f"[SelectLocalization( {_pv_any(upk_shown)}, 'te_pa_empty', 'te_pa_pvg_l_upk' )]")
            upk_shown.append(_gt0(_rv(f"te_pa_r_pv_{i}_up_{axis}")))
        for axis in _pv_axes(g):
            if axis == "exp":
                live = _pv_money_fig_loc(put, f"te_pa_pvgen_{i}_upk_exp_live_fig", _sv(f"te_pa_gen_pvr_upk_{i}_exp"))
                held_fig = _pv_money_fig_loc(put, f"te_pa_pvgen_{i}_upk_exp_held_fig", _rv(f"te_pa_r_pv_{i}_up_exp"))
            else:
                live = f"[{_sv(f'te_pa_gen_pvr_upk_{i}_{axis}')}|0]"
                held_fig = f"[{_rv(f'te_pa_r_pv_{i}_up_{axis}')}|0]"
            word = f"$te_pa_pvg_axis_{axis}$"
            refund = _pv_refund(g, axis)
            if refund:
                # held at or below 0: shown as what it gives, a positive figure
                live = f"[Abs_CFixedPoint( {_sv(f'te_pa_gen_pvr_upk_{i}_{axis}')} )|0]"
                held_fig = f"[Abs_CFixedPoint( {_rv(f'te_pa_r_pv_{i}_up_{axis}')} )|0]"
            icon = "@money!" if axis == "exp" else ""  # the pound sign before the sum, as vanilla's costs
            put(f"te_pa_pvgen_{i}_upk_{axis}_v", f"{icon}#v {live}#! {word}")
            put(f"te_pa_pvgen_{i}_upk_{axis}_held_v", f"{icon}#v {held_fig}#! {word}")
            tip = [f"#b $te_pa_pvg_l_{'gives' if refund else 'upk'}_{axis}$#!"]
            if axis == "legit":
                tip.append(f"$te_pa_pvg_legit_tt$ [GetPlayer.GetModifier.GetValueWithBreakdownFor('country_pv_{i}_legit_add')]")
            else:
                if axis == "exp":
                    base = "#v " + _pv_money_fig_loc(put, f"te_pa_pvgen_{i}_upk_exp_base_fig",
                                                     _sv(f"te_pa_gen_pvr_base_{i}_exp")) + "#!"
                elif refund:
                    base = f"#v [Abs_CFixedPoint( {_sv(f'te_pa_gen_pvr_base_{i}_{axis}')} )|0]#!"
                else:
                    base = f"#v [{_sv(f'te_pa_gen_pvr_base_{i}_{axis}')}|0]#!"
                priced = g.law_priced and (not g.law_axes or axis in g.law_axes)
                if priced:
                    tip.append(f"$te_pa_pvg_upk_base$ {base}, $te_pa_pvg_upk_times$ #v [{_sv(f'te_pa_gen_pvr_law_{i}')}|2]#!"
                               f"$te_pa_pvg_upk_laws$")
                    tip.append(f"$te_pa_pvg_upk_breakdown$ [GetPlayer.GetModifier.GetValueWithBreakdownFor('country_pv_{i}_cost_mult')]")
                else:
                    tip.append(f"$te_pa_pvg_upk_base$ {base}. $te_pa_pvg_upk_no_law$")
                if axis == "bur":
                    # the base's working: a share of one institution level here, times the actor's size; a
                    # give-back says so, and its figures read as what it gives (positive)
                    share = dict(g.upkeep)["bur"]
                    if share < 0:
                        tip.append("$te_pa_pvg_upk_back$")
                    tip.append(f"$te_pa_pvg_upk_bur_a$ #v {abs(share) * 100:g}%#! $te_pa_pvg_upk_bur_b$ "
                               f"#v [{_sv('te_pa_gen_pvr_bur_unit')}|0]#! $te_pa_pvg_upk_bur_c$ "
                               f"#v [{_sv('te_pa_gen_pvr_bur_size')}|2]#! $te_pa_pvg_upk_bur_d_{g.kind}$")
                if axis in g.coerced_axes:
                    tip.append("$te_pa_pvg_upk_coerced$")
            put(f"te_pa_pvgen_{i}_upk_{axis}_tt", "\\n".join(tip))
        if g.resented_by:
            # resenters found live are listed by the row itself (_pv_resent_row); their hover says which rule
            if g.resented_by.startswith("ig_"):
                put(f"te_pa_pvgen_{i}_resent_v", f"${g.resented_by}$")
            rule = ("" if g.resented_by.startswith("ig_") else
                    "$te_pa_pvg_resent_demand$\\n" if g.resented_by == "demand_hostile" else "$te_pa_pvg_resent_business$\\n")
            put(f"te_pa_pvgen_{i}_resent_tt", f"{rule}$te_pa_pvg_resent_tt_a$ #v {g.weight}#! $te_pa_pvg_resent_tt_b$")
        if g.side == "privilege":
            if g.pays_favor or p.favor:
                gfv = f"[{_sv(f'te_pa_gen_pvr_gfv_{i}')}|0]"
                put(f"te_pa_pvgen_{i}_favor_v", f"[SelectLocalization( {_gt0(_sv(f'te_pa_gen_pvr_gfv_{i}'))}, "
                                              f"'te_pa_pvgen_{i}_favor_pay', 'te_pa_pvg_favor_none' )]")
                put(f"te_pa_pvgen_{i}_favor_pay", f"#P +{gfv}#!")
                put(f"te_pa_pvgen_{i}_favor_tt", "$te_pa_pvg_favor_tt$")
            w = g.weight
            put(f"te_pa_pvgen_{i}_entr_tt", f"$te_pa_pvg_entr_tt_a$ #v {w}#! $te_pa_pvg_entr_tt_b$ "
                                          f"#v [{_sv(f'te_pa_gen_pvr_part15_{i}')}|2]#! $te_pa_pvg_entr_tt_c$")
            # a container actor has no interest group of its own, so its revocation names no approval (a bloc's)
            no_ig = g.kind in PV_CONTAINER_KINDS
            # each figure colored by its own sign, not painted red: a zero (no approval lost) draws plain, where a
            # fixed #R drew a red "0 approval". Grievance is a cost upward (|=-), Favor and approval downward (|+).
            rv = lambda s: (f"[{_sv(f'te_pa_gen_pvr_rvg{s}_{i}')}|=-1] $te_pa_pvg_w_griev$"  # noqa: E731
                            + (" $te_pa_pvg_w_and$ " if no_ig else ", ")
                            + f"[{_sv(f'te_pa_gen_pvr_rvf{s}_{i}')}|+0] $te_pa_pvg_w_favor$"
                            + ("" if no_ig else f", [{_sv(f'te_pa_gen_pvr_rva{s}_{i}')}|+0] $te_pa_pvg_w_appr$"))
            put(f"te_pa_pvgen_{i}_rv_v", rv(""))
            put(f"te_pa_pvgen_{i}_rv15_v", rv("15"))
            put(f"te_pa_pvgen_{i}_rv_tt", f"$te_pa_pvg_rv_tt$\\n$te_pa_pvg_rv_15_label$ {rv('15')}")
            put(f"te_pa_pvgen_{i}_rv_held_v", f"[{_rv(f'te_pa_r_pv_{i}_rg')}|=-1] $te_pa_pvg_w_griev$"
                                            + (" $te_pa_pvg_w_and$ " if no_ig else ", ")
                                            + f"[{_rv(f'te_pa_r_pv_{i}_rf')}|+0] $te_pa_pvg_w_favor$"
                                            + ("" if no_ig else f", [{_rv(f'te_pa_r_pv_{i}_ra')}|+0] $te_pa_pvg_w_appr$"))
            put(f"te_pa_pvgen_{i}_part_v", f"#v [{_sv(f'te_pa_gen_pvr_part_{i}')}|2]#! → #v [{_sv(f'te_pa_gen_pvr_part15_{i}')}|2]#! "
                                         "$te_pa_pvg_at_15$")
        else:
            if "negotiated" in g.modes:
                put(f"te_pa_pvgen_{i}_negfv_v", f"#R -[{_sv(f'te_pa_gen_pv_{i}_neg_favor')}|0]#!")
            put(f"te_pa_pvgen_{i}_lift_v", "$te_pa_pvg_nothing_v$" if i != "ban" else "$te_pa_pvg_ban_lift_v$")
            if "negotiated" in g.modes:
                put(f"te_pa_pvgen_{i}_burden_held_v", f"[SelectLocalization( {_gt0(_rv(f'te_pa_r_pv_{i}_neg'))}, "
                                                    f"'te_pa_pvg_burden_none_v', 'te_pa_pvgen_{i}_burden_w' )]")
                put(f"te_pa_pvgen_{i}_burden_w", f"#v {g.weight}#!")
            else:
                put(f"te_pa_pvgen_{i}_burden_held_v", f"#v {g.weight}#!")
    # the figures shared by weight: Entrenchment, Boldness, the resting level and Burden's, now and with it
    priv = {g.weight for g in cfg.PV_GRANTS if g.side == "privilege"}
    firm_priv = {g.weight for g in cfg.PV_GRANTS if g.side == "privilege" and g.kind == "firm"}
    liab = {g.weight for g in cfg.PV_GRANTS if g.side == "liability"}
    firm_liab = {g.weight for g in cfg.PV_GRANTS if g.side == "liability" and g.kind in ("firm", "bloc", "crim")}
    org_liab = {g.weight for g in cfg.PV_GRANTS if g.side == "liability" and g.kind == "org"}
    for w in (1, 2):
        if w in priv:
            put(f"te_pa_pvgen_w{w}_entr_v", f"#v [{_sv('te_pa_gen_pvr_e')}|1]#! → #v [{_sv(f'te_pa_gen_pvr_e_p{w}')}|1]#!")
            put(f"te_pa_pvgen_w{w}_ent_v",
                f"#v [{_sv('te_pa_gen_pvr_ent')}|%0]#! → #v [{_sv(f'te_pa_gen_pvr_ent_p{w}')}|%0]#!")
        if w in firm_priv:
            put(f"te_pa_pvgen_w{w}_bold_v", f"[{_sv('te_pa_gen_pvr_bd_entr')}|=-0] → [{_sv(f'te_pa_gen_pvr_bd_entr_p{w}')}|=-0]")
        if w in priv:
            put(f"te_pa_pvgen_w{w}_rest_v", f"#v [{_sv('te_pa_gen_pvr_rest')}|0]#! → #v [{_sv(f'te_pa_gen_pvr_rest_p{w}')}|0]#!")
        if w in liab:
            put(f"te_pa_pvgen_w{w}_burden_v", f"#v [{_sv('te_pa_gen_pvr_b')}|0]#! → #v [{_sv(f'te_pa_gen_pvr_b_p{w}')}|0]#!")
            put(f"te_pa_pvgen_w{w}_entl_v",
                f"#v [{_sv('te_pa_gen_pvr_ent')}|%0]#! → #v [{_sv(f'te_pa_gen_pvr_entl_p{w}')}|%0]#!")
        if w in firm_liab:
            put(f"te_pa_pvgen_w{w}_bgriev_v", f"[{_sv('te_pa_gen_pvr_bgriev')}|=-1] → [{_sv(f'te_pa_gen_pvr_bgriev_p{w}')}|=-1]")
        if w in org_liab:
            put(f"te_pa_pvgen_w{w}_bmil_v", f"[{_sv('te_pa_gen_pvr_bmil')}|=-0] → [{_sv(f'te_pa_gen_pvr_bmil_p{w}')}|=-0]")
    return e

def render_pv_triggers(plan: Plan) -> str:
    lines = _comment("Privileges and Liabilities (private_actors_config.PV_GRANTS). Actor scope: it holds any grant.")
    lines += ["te_pa_gen_pv_holds_any = {", "\tOR = {", *(f"\t\thas_variable = {g.var}" for g in cfg.PV_GRANTS),
              "\t}", "}"]
    return _block(lines)


def _pv_resent_test(g) -> str:
    """The interest group scope's test for a group that resents grant g (PvGrant.resented_by)."""
    if g.resented_by.startswith("ig_"):
        return f"is_interest_group_type = {g.resented_by}"
    if g.resented_by == "demand_hostile":
        return "is_in_government = yes te_pa_gen_od_ig_hostile = { MV = te_pa_osa_dmv }"
    return f"{g.resented_by} = yes"


def render_pv_effects(plan: Plan) -> str:
    lines = _comment(
        "Privileges and Liabilities (private_actors_config.PV_GRANTS). Country scope, ROOT this country "
        "(te_pa_pv_refresh): each interest group's te_pa_pv_resented, removed and added again at the summed weight of "
        "the grants it resents (te_pa_pv_res_ig, staged on the group: each holder of a resented grant adds its weight "
        "to every group that resents it), a literal from a ladder of whole points (te_pa_pv_resent_ladder) held to "
        "te_pa_pv_resent_max, while the rule is on. An organization's grant that its Demand's opponents resent saves the "
        "organization as te_pa_osa_dmv for te_pa_gen_od_ig_hostile, Recognize's rule.")
    lines += ["te_pa_gen_pv_resent_refresh = {",
              "\tevery_interest_group = { set_variable = { name = te_pa_pv_res_ig value = 0 } }"]
    for g in cfg.PV_GRANTS:
        if not g.resented_by:
            continue
        if g.kind in PV_CONTAINER_KINDS and g.resented_by == "demand_hostile":
            raise ValueError(f"{g.id}: demand_hostile reads an organization's Demand, which a container actor has none of")
        walk, tag = _pv_walk(g.kind)
        # a two-mode liability resented only while coerced (resent_coerced): not while it holds by agreement
        neg = f" NOT = {{ has_variable = te_pa_pv_{g.id}_neg }}" if g.resent_coerced else ""
        one = [*walk, f"\t\tlimit = {{ {tag}has_variable = te_pa_init has_variable = {g.var}{neg} }}"]
        if g.resented_by == "demand_hostile":
            one.append("\t\tsave_scope_as = te_pa_osa_dmv")
        one += ["\t\troot = {", "\t\t\tevery_interest_group = {", f"\t\t\t\tlimit = {{ {_pv_resent_test(g)} }}",
                f"\t\t\t\tchange_variable = {{ name = te_pa_pv_res_ig add = {g.weight} }}", "\t\t\t}", "\t\t}", "\t}"]
        if g.kind in PV_CONTAINER_KINDS:
            # the country's list of its container actors, walked only where it holds one
            one = ["\tif = {", "\t\tlimit = { has_variable_list = te_pa_cas }", *("\t" + x for x in one), "\t}"]
        lines += one
    lines += ["\tevery_interest_group = {", "\t\tte_pa_pv_resent_ladder = yes", "\t\tremove_variable = te_pa_pv_res_ig",
              "\t}", "}"]
    lines += render_pv_row_copy()
    return _block(lines)


def _pv_row_fields(g) -> list:
    """The row's fields for one grant (§ 11): (the row variable's suffix, the actor's value)."""
    out = [("", f"te_pa_gen_pv_has_{g.id}"), ("_y", f"te_pa_gen_pv_years_{g.id}")]
    out += [(f"_up_{axis}", f"te_pa_gen_pv_upk_{g.id}_{axis}") for axis in _pv_axes(g)]
    if "negotiated" in g.modes:
        out.append(("_neg", f"te_pa_gen_pv_neg_{g.id}"))
    if g.covert_law:
        out.append(("_cov", f"te_pa_gen_pv_cov_{g.id}"))
    if g.side == "privilege":
        out += [("_rg", f"te_pa_gen_pv_rvg_{g.id}"), ("_rf", f"te_pa_gen_pv_rvf_{g.id}"),
                ("_ra", f"te_pa_gen_pv_rva_{g.id}")]
    return out


def render_pv_row_copy() -> list:
    """The grants card's row fields, copied from the actor (scope:te_pa_sync_firm) at each sync: Entrenchment, Burden,
    the grants held, Favor's resting level, and for each grant whether it is held, its years, its upkeep and its
    revocation cost now. Every grant of every kind is set on the row, but a grant's values are read only on an actor of
    its kind (_pv_kind_test), and a grant of the other kind is set to 0 unread (#2499): Public Funding's upkeep reads a
    political movement's support and is_being_suppressed, which a firm's sync evaluated on the company."""
    fields = [("te_pa_r_pv_e", "te_pa_gen_pv_entr_value"), ("te_pa_r_pv_b", "te_pa_gen_pv_burden_value"),
              # Entitlement (0 to 1), which the card's line shows, and the size it multiplies by
              ("te_pa_r_pv_ent", "te_pa_pv_entitle_value"), ("te_pa_r_pv_sz", "te_pa_pv_size_factor_value"),
              ("te_pa_r_pv_n", "te_pa_gen_pv_held_n"), ("te_pa_r_pv_priv_n", "te_pa_gen_pv_priv_n"),
              # Favor's resting level (§ 5.4), which its row's Favor hover names
              ("te_pa_r_fv_rest", "te_pa_fv_rest_value")]
    by_kind = {}
    for g in cfg.PV_GRANTS:
        by_kind.setdefault(g.kind, []).extend((f"te_pa_r_pv_{g.id}{suffix}", value) for suffix, value in _pv_row_fields(g))
    lines = _comment(
        "Privileges and Liabilities (private_actors_config.PV_GRANTS). A row's scope (scope:te_pa_sync_firm its actor, "
        "te_pa_row_sync and te_pa_org_row_copy): the grants card's fields (§ 11), each read on the actor as a saved "
        "value and set on the row. A grant's values are read only on an actor of its kind; the other kind's grants "
        "read 0 (#2499).")
    lines += ["te_pa_gen_pv_row_copy = {", "\tscope:te_pa_sync_firm = {"]
    lines += [f"\t\tsave_scope_value_as = {{ name = {var}_now value = {value} }}" for var, value in fields]
    for kind, kind_fields in by_kind.items():
        lines += ["\t\tif = {", f"\t\t\tlimit = {{ {_pv_kind_test(kind)} }}"]
        lines += [f"\t\t\tsave_scope_value_as = {{ name = {var}_now value = {value} }}" for var, value in kind_fields]
        lines += ["\t\t}", "\t\telse = {"]
        lines += [f"\t\t\tsave_scope_value_as = {{ name = {var}_now value = 0 }}" for var, _ in kind_fields]
        lines += ["\t\t}"]
    lines += ["\t}"]
    fields += [field for kind_fields in by_kind.values() for field in kind_fields]
    lines += [f"\tset_variable = {{ name = {var} value = scope:{var}_now }}" for var, _ in fields]
    lines += ["}"]
    return lines


def render_pv_custom_loc(plan: Plan) -> str:
    parts = []
    for g in cfg.PV_GRANTS:
        lines = _comment(f"Country scope. The {g.id} grant's name in the country's era (§ 6.3: the second name from "
                         f"{cfg.PV_ERA_TECHS[0]}, the third from {cfg.PV_ERA_TECHS[1]}).")
        lines += [f"te_pa_gen_pv_name_{g.id} = {{", "\ttype = country", "\trandom_valid = no"]
        if len(set(g.names)) > 1:
            for tech, key in ((cfg.PV_ERA_TECHS[1], g.names[2]), (cfg.PV_ERA_TECHS[0], g.names[1])):
                lines += ["\ttext = {", f"\t\ttrigger = {{ has_technology_researched = {tech} }}",
                          f"\t\tlocalization_key = {key}", "\t}"]
        lines += ["\ttext = {", f"\t\tlocalization_key = {g.names[0]}", "\t}", "}"]
        parts.append(_block(lines))
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# The policy-stance table (private_actors_config.POLICY_STANCES)
# ---------------------------------------------------------------------------

# The kinds a stance branches on, in dispatch order; a term's kind maps to one (an archetype is an organization's).
PS_KINDS = ("firm", "org", "ca")
PS_TERM_KIND = {"firm": "firm", "org": "org", "archetype": "org", "ca": "ca"}


def _ps_term_actor(term) -> str:
    """The actor kind a term's test runs in: a flag's own (cfg.PS_FLAGS), else its kind's."""
    kind, key = term[0], term[1]
    if kind == "flag":
        return cfg.PS_FLAGS[key][0]
    return PS_TERM_KIND[kind]


def _ps_term_test(kind: str, key) -> str:
    """The actor-scope test a term names, inside its kind's branch."""
    if kind == "firm":
        if key not in cfg.FEATURES:
            raise ValueError(f"policy stance: {key!r} is no FEATURES key")
        return f"var:te_pa_g_f_{key} ?= 1"
    if kind == "org":
        if not cfg.ORG_ARCHETYPE.get(key):
            raise ValueError(f"policy stance: {key!r} is no hosted organization's movement type (ORG_ARCHETYPE)")
        return f"is_political_movement_type = {key}"
    if kind == "archetype":
        types = sorted(m for m, a in cfg.ORG_ARCHETYPE.items() if a and a[0] == key)
        if not types:
            raise ValueError(f"policy stance: {key!r} is no archetype")
        return "OR = { " + " ".join(f"is_political_movement_type = {m}" for m in types) + " }"
    if kind == "ca":
        if key not in cfg.PS_CA_LABELS:
            raise ValueError(f"policy stance: container type {key!r} has no PS_CA_LABELS entry")
        return f"var:te_pa_ca_type ?= {int(key)}"
    if kind == "flag":
        if key not in cfg.PS_FLAGS:
            raise ValueError(f"policy stance: flag {key!r} has no PS_FLAGS entry")
        actor, test, _label = cfg.PS_FLAGS[key]
        if actor not in PS_KINDS:
            raise ValueError(f"policy stance: flag {key!r} names no actor kind of {PS_KINDS}")
        return test
    raise ValueError(f"policy stance: unknown term kind {kind!r}")


def ps_rows() -> tuple:
    """POLICY_STANCES, checked: unique ids, known terms, weights -2..2 and not 0."""
    seen = set()
    for row in cfg.POLICY_STANCES:
        if row.id in seen:
            raise ValueError(f"policy stance {row.id}: listed twice")
        seen.add(row.id)
        if not row.terms:
            raise ValueError(f"policy stance {row.id}: no terms")
        if bool(row.active) == bool(row.topic):
            raise ValueError(f"policy stance {row.id}: a row is a policy in force (active) or a UN vote (topic)")
        if row.topic and (row.splices or row.scale):
            raise ValueError(f"policy stance {row.id}: a UN vote's row has no splices and no scale")
        for kind, key, weight in row.terms:
            _ps_term_test(kind, key)
            if not weight or abs(weight) > 2:
                raise ValueError(f"policy stance {row.id}: weight {weight} outside -2..2 or 0")
    return cfg.POLICY_STANCES


def ps_standing() -> tuple:
    """The rows of policies in force (the yearly step, the row's fields, the page's lines)."""
    return tuple(r for r in ps_rows() if r.active)


def ps_votes() -> tuple:
    """The UN votes' rows (topic): a stance and the AI's sum, read once at a vote and by the member's lean."""
    return tuple(r for r in ps_rows() if r.topic)


def render_ps_triggers() -> str:
    lines = _comment(
        "The policy-stance table (private_actors_config.POLICY_STANCES). An actor's scope: the policy is in force in "
        "its home country, a container actor's parent and a firm's or an organization's owner (a container has no "
        "owner link).")
    for row in ps_standing():
        lines += [f"te_pa_gen_ps_on_{row.id} = {{",
                  f"\ttrigger_if = {{ limit = {{ te_pa_is_ca = yes }} parent ?= {{ {row.active} }} }}",
                  f"\ttrigger_else = {{ owner ?= {{ {row.active} }} }}", "}"]
    return _block(lines)


def render_ps_values() -> str:
    cap = cfg.NUMBERS["ps_points_cap"]
    lines = _comment(
        "The policy-stance table (private_actors_config.POLICY_STANCES). An actor's scope. te_pa_gen_ps_s_<id>: its "
        "stance on the policy, -2 to +2, whether or not the policy is in force (the AI and later readers); "
        "te_pa_gen_ps_<id>: the same while the policy is in force at home, else 0. The totals: the points for "
        f"(te_pa_gen_ps_for) and against (te_pa_gen_ps_against), each at most {cap}, how many policies in force it "
        "takes a side on (te_pa_gen_ps_n), and what they make a year (te_pa_gen_ps_fv_value Favor, read by "
        "te_pa_fv_turn while Favor is under its resting level; te_pa_gen_ps_griev_value Grievance).")
    rows = ps_rows()
    for row in rows:
        lines += [""] + _comment(f"{row.id} ({row.system}): {row.why}")
        lines += [f"te_pa_gen_ps_s_{row.id} = {{", "\tvalue = 0"]
        word = "if"
        for kind in PS_KINDS:
            terms = [term for term in row.terms if _ps_term_actor(term) == kind]
            if not terms:
                continue
            lines += [f"\t{word} = {{", f"\t\tlimit = {{ {_pv_kind_test(kind)} }}"]
            lines += [f"\t\tif = {{ limit = {{ {_ps_term_test(k, key)} }} add = {_fmt(w)} }}" for k, key, w in terms]
            lines += ["\t}"]
            word = "else_if"
        lines += ["\tmin = -2", "\tmax = 2", "}"]
        if row.topic:
            continue
        lines += [f"te_pa_gen_ps_{row.id} = {{", "\tvalue = 0"]
        if row.scale:
            # a policy run at a level: the stance x its home country's scale (0 to 1) while in force
            lines += ["\tif = {", f"\t\tlimit = {{ te_pa_gen_ps_on_{row.id} = yes }}",
                      f"\t\tadd = te_pa_gen_ps_s_{row.id}",
                      f"\t\tif = {{ limit = {{ te_pa_is_ca = yes }} parent ?= {{ multiply = {row.scale} }} }}",
                      f"\t\telse = {{ owner ?= {{ multiply = {row.scale} }} }}", "\t}", "}"]
        else:
            lines += [f"\tif = {{ limit = {{ te_pa_gen_ps_on_{row.id} = yes }} add = te_pa_gen_ps_s_{row.id} }}", "}"]
    rows = ps_standing()
    lines += [""]
    lines += ["te_pa_gen_ps_for = {", "\tvalue = 0"]
    lines += [f"\tif = {{ limit = {{ te_pa_gen_ps_{r.id} > 0 }} add = te_pa_gen_ps_{r.id} }}" for r in rows]
    lines += [f"\tmax = {cap}", "}"]
    lines += ["te_pa_gen_ps_against = {", "\tvalue = 0"]
    lines += [f"\tif = {{ limit = {{ te_pa_gen_ps_{r.id} < 0 }} subtract = te_pa_gen_ps_{r.id} }}" for r in rows]
    lines += [f"\tmax = {cap}", "}"]
    lines += ["te_pa_gen_ps_n = {", "\tvalue = 0"]
    lines += [f"\tif = {{ limit = {{ OR = {{ te_pa_gen_ps_{r.id} > 0 te_pa_gen_ps_{r.id} < 0 }} }} add = 1 }}"
              for r in rows]
    lines += ["}"]
    lines += ["te_pa_gen_ps_fv_value = {", "\tvalue = te_pa_gen_ps_for", "\tmultiply = te_pa_gen_ps_fv_per_point", "}"]
    lines += ["te_pa_gen_ps_griev_value = {", "\tvalue = te_pa_gen_ps_against",
              "\tmultiply = te_pa_gen_ps_griev_per_point", "}"]
    votes = ps_votes()
    lines += [""] + _comment(
        "The UN votes' rows (topic). An actor's scope, scope:un_resolution the resolution: te_pa_gen_un_stance, its "
        "stance on the resolution's topic (0 for a topic no row names). A member's scope: te_pa_gen_un_lean, its "
        "actors' weighted sum on the topic (te_pa_ps_ai_<id>, written at its quarter, -1..1) x te_pa_gen_un_lean_scale, "
        "its lean's domestic pressure (un_lean_domestic).")
    lines += ["te_pa_gen_un_stance = {", "\tvalue = 0"]
    word = "if"
    for r in votes:
        lines += [f"\t{word} = {{ limit = {{ scope:un_resolution ?= {{ has_tag = {r.topic} }} }} "
                  f"add = te_pa_gen_ps_s_{r.id} }}"]
        word = "else_if"
    lines += ["}", "te_pa_gen_un_lean = {", "\tvalue = 0"]
    word = "if"
    for r in votes:
        lines += [f"\t{word} = {{", f"\t\tlimit = {{ scope:un_resolution ?= {{ has_tag = {r.topic} }} "
                  f"has_variable = te_pa_ps_ai_{r.id} }}",
                  f"\t\tadd = {{ value = var:te_pa_ps_ai_{r.id} multiply = te_pa_gen_un_lean_scale }}", "\t}"]
        word = "else_if"
    lines += ["}"]
    return _block(lines)


PS_ROW_TOTALS = (("te_pa_r_ps_n", "te_pa_gen_ps_n"), ("te_pa_r_ps_for", "te_pa_gen_ps_for"),
                 ("te_pa_r_ps_against", "te_pa_gen_ps_against"), ("te_pa_r_ps_fv", "te_pa_gen_ps_fv_value"),
                 ("te_pa_r_ps_griev", "te_pa_gen_ps_griev_value"))


def render_ps_row_copy() -> str:
    """The row's fields (te_pa_row_sync, te_pa_org_row_copy, te_pa_ca_row_copy, beside te_pa_gen_pv_row_copy): each
    policy's stance while in force, and the totals the page's Policies line and its hover read."""
    fields = [*PS_ROW_TOTALS, *((f"te_pa_r_ps_{r.id}", f"te_pa_gen_ps_{r.id}") for r in ps_standing())]
    lines = _comment(
        "The policy-stance table (POLICY_STANCES). A row's scope, scope:te_pa_sync_firm its actor: the Policies "
        "line's fields, read on the actor as saved values and set on the row.")
    lines += ["te_pa_gen_ps_row_copy = {", "\tscope:te_pa_sync_firm = {"]
    lines += [f"\t\tsave_scope_value_as = {{ name = {var}_now value = {value} }}" for var, value in fields]
    lines += ["\t}"]
    lines += [f"\tset_variable = {{ name = {var} value = scope:{var}_now }}" for var, _ in fields]
    lines += ["}"]
    return _block(lines)


def render_ps_ai() -> str:
    """The country's sum of its actors' stances, for its AI (the climate will's actors signal, gw_ai_sig_actors_<p> in
    global_warming_ai_values.txt): each actor adds its stance / 2 x its weight (te_pa_ps_weight: a firm's Market Power,
    an organization's open body / 100, a container actor's Standing / 100), whether or not the policy is in force, at
    the country's quarter (te_pa_quarter: start before the walks, add in each, end after), held to -1..1."""
    rows = ps_rows()
    lines = _comment(
        "The policy-stance table (POLICY_STANCES), for the AI. Country scope: te_pa_gen_ps_ai_start zeroes the "
        "quarter's sums; te_pa_gen_ps_ai_add (an actor's scope, scope:te_pa_home its country) adds its stance / 2 x "
        "its weight to each; te_pa_gen_ps_ai_end holds each to -1..1 as te_pa_ps_ai_<id>, which the policy's AI "
        "reads; te_pa_gen_ps_ai_clear drops them (the rule's teardown).")
    lines += ["te_pa_gen_ps_ai_start = {"]
    lines += [f"	set_variable = {{ name = te_pa_ps_ai_acc_{r.id} value = 0 }}" for r in rows]
    lines += ["}", "te_pa_gen_ps_ai_add = {", "	save_scope_value_as = { name = te_pa_ps_w value = te_pa_ps_weight }"]
    for r in rows:
        lines += ["	if = {", f"		limit = {{ OR = {{ te_pa_gen_ps_s_{r.id} > 0 te_pa_gen_ps_s_{r.id} < 0 }} }}",
                  f"		save_scope_value_as = {{ name = te_pa_ps_ai_v value = {{ value = te_pa_gen_ps_s_{r.id} "
                  "multiply = scope:te_pa_ps_w divide = 2 } }",
                  f"		scope:te_pa_home = {{ change_variable = {{ name = te_pa_ps_ai_acc_{r.id} add = scope:te_pa_ps_ai_v }} }}",
                  "	}"]
    lines += ["}", "te_pa_gen_ps_ai_end = {"]
    for r in rows:
        lines += [f"	set_variable = {{ name = te_pa_ps_ai_{r.id} value = {{ value = var:te_pa_ps_ai_acc_{r.id} "
                  "min = -1 max = 1 } }", f"	remove_variable = te_pa_ps_ai_acc_{r.id}"]
    lines += ["}", "te_pa_gen_ps_ai_clear = {"]
    lines += [f"	remove_variable = te_pa_ps_ai_{r.id}" for r in rows]
    lines += ["}"]
    return _block(lines)


def render_un_vote_tt() -> str:
    """The ballot's hover (te_pa_un_vote_tt, in un_vote_cast_yes and _no): the actors for and against the topic in
    session, from the row's te_pa_gen_ps_un_tt_<id>."""
    lines = _comment(
        "The UN votes' rows (POLICY_STANCES with a topic). Country scope, scope:un_resolution the resolution: the "
        "line naming who is for and against its topic (te_pa_gen_ps_un_tt_<id>), for the ballot's hover.")
    lines += ["te_pa_gen_un_vote_tt = {"]
    word = "if"
    for r in ps_votes():
        lines += [f"\t{word} = {{ limit = {{ scope:un_resolution ?= {{ has_tag = {r.topic} }} }} "
                  f"custom_tooltip = te_pa_gen_ps_un_tt_{r.id} }}"]
        word = "else_if"
    lines += ["}"]
    return _block(lines)


def _ps_who(plan: Plan, kind: str, key) -> str:
    if kind == "firm":
        return cfg.PS_FIRM_LABELS[key]
    if kind == "org":
        return f"{_splice(plan, movement_name_key(plan, key))} organizations"
    if kind == "archetype":
        return cfg.PS_ARCHETYPE_LABELS[key]
    if kind == "flag":
        return cfg.PS_FLAGS[key][2]
    return cfg.PS_CA_LABELS[key]


def ps_loc_entries(plan: Plan) -> dict[str, str]:
    """The page hover's lines (te_pa_gen_ps_lines: one line a policy, shown where the row's stance is not 0) and the
    system side's line for each policy (te_pa_gen_ps_sys_<id>, spliced into the policy's own hovers)."""
    entries = {}
    adds = []
    for row in ps_votes():
        sides = []
        for sign, word in ((1, "te_pa_ps_sys_for"), (-1, "te_pa_ps_sys_against")):
            who = [f"{_ps_who(plan, k, key)} (#v {'+' if w > 0 else '-'}{_fmt(abs(w))}#!)"
                   for k, key, w in row.terms if (w > 0) == (sign > 0)]
            if who:
                sides.append(f"${word}$ " + ", ".join(who))
        entries[f"te_pa_gen_ps_un_tt_{row.id}"] = f'0 "$te_pa_ps_sys_head$ ${row.name}$, {"; ".join(sides)}. $te_pa_un_sys_tail$"'
    for row in ps_standing():
        var = f"te_pa_r_ps_{row.id}"
        shown = "+2" if row.scale else "+0"
        entries[f"te_pa_gen_ps_line_{row.id}"] = (
            f'0 "\\n• ${row.name}$: #v [ScriptContainer.GetVariableValue(\'{var}\')|{shown}]#!"')
        adds.append(f"[AddLocalizationIf( Not( EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('{var}'), "
                    f"'(CFixedPoint)0' ) ), 'te_pa_gen_ps_line_{row.id}' )]")
        sides = []
        for sign, word in ((1, "te_pa_ps_sys_for"), (-1, "te_pa_ps_sys_against")):
            who = [f"{_ps_who(plan, k, key)} (#v {'+' if w > 0 else '-'}{_fmt(abs(w))}#!)"
                   for k, key, w in row.terms if (w > 0) == (sign > 0)]
            if who:
                sides.append(f"${word}$ " + ", ".join(who))
        tail = "te_pa_ps_sys_tail_level" if row.scale else "te_pa_ps_sys_tail"
        entries[f"te_pa_gen_ps_sys_{row.id}"] = f'0 "\\n\\n$te_pa_ps_sys_head$ {"; ".join(sides)}. ${tail}$"'
    entries["te_pa_gen_ps_lines"] = '0 "' + "".join(adds) + '"'
    return entries


def plan_outputs(mod_state, root: Path = ROOT) -> dict[Path, str]:
    plan = build_plan(mod_state, root)
    return {
        EFFECTS_OUT: render_effects(plan),
        TRIGGERS_OUT: render_triggers(plan),
        VALUES_OUT: render_values(plan),
        CUSTOM_LOC_OUT: render_custom_loc(plan),
        STATIC_MODIFIERS_OUT: render_static_modifiers(plan),
        MODIFIER_TYPES_OUT: render_modifier_types(plan),
        LOC_OUT: render_loc(plan),
        PICKER_GUI_OUT: render_pv_picker_gui(),
    }


def regenerate(mod_state=None, *, root: Path = ROOT, dry_run: bool = False) -> dict:
    """Post-load entry point (server/post_load.py's POST_LOAD_REGENERATORS) and CLI body.

    Writes a file only when its content changed, with one UTF-8 BOM.
    """
    if mod_state is None:
        mod_state = load_state(root)
    changed = []
    for relative, text in plan_outputs(mod_state, root).items():
        target = root / relative
        expected = text.encode("utf-8-sig")
        if not target.exists() or target.read_bytes() != expected:
            changed.append(str(relative))
            if not dry_run:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(expected)
    return {"changed": bool(changed), "changed_files": changed}


def main_report(plan: Plan) -> str:
    """The static reading by firm type (issue #2490's measure): its main output and main type, then each of its
    candidates in the static order with its good, its era and the two inputs Cheaper Inputs reads under it (marked
    where private_actors_config.MAIN_INPUT_OVERRIDES names them)."""
    out = []
    for s in plan.sectors:
        out.append(f"{s.company}: out={s.output} main={s.main} in={','.join(s.inputs) or '-'}")
        for b in s.candidates:
            m = plan.mains[b]
            mark = " (override)" if b in cfg.MAIN_INPUT_OVERRIDES else ""
            out.append(f"    {b}: {m.good} era {m.era} in {','.join(m.inputs) or '-'}{mark}")
    multi = sum(1 for s in plan.sectors if len(s.candidates) > 1)
    out.append(f"{len(plan.sectors)} firm types, {multi} with more than one candidate main type")
    return "\n".join(out)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="report what would change; write nothing")
    mode.add_argument("--check", action="store_true", help="exit 1 if any output is stale")
    mode.add_argument("--report", action="store_true",
                      help="print each firm type's static main output and main type, and each candidate main type's "
                           "good, era and two inputs (issue #2490); write nothing")
    args = parser.parse_args(argv)
    if args.report:
        print(main_report(build_plan(load_state())))
        return 0
    result = regenerate(dry_run=args.dry_run or args.check)
    verb = "stale" if args.check else "would write" if args.dry_run else "wrote"
    for path in result["changed_files"]:
        print(f"{verb}: {path}")
    if not result["changed"]:
        print("private actors sectors: current")
    return int(args.check and result["changed"])


if __name__ == "__main__":
    raise SystemExit(main())
