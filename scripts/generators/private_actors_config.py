"""The hand-set inputs of the Private Actors sector generator: features, the law table and its numbers.

``gen_private_actors.py`` reads every company type's building types and production methods and writes each
firm's **sector** as generated script (docs/superpowers/specs/2026-11-28-actors-firms-design.md § 5.1; the
plan's Task 1). Everything the data can say is derived there. This file holds only what the data cannot:

* ``FEATURES``: the sector features the law table and the chains read (``te_pa_g_f_<feature>``, 0 or 1), each
  defined from building groups, building types, a production method marker, outputs or what a law names, with
  what the definition rests on.
* ``LAW_TABLE``: § 8.1's table as data. For each law of each covered group, the terms that make a firm's
  stance on it (−2 to +2, § 8.1 sums them over the sector), or no terms and the reason it has none. Every
  term's comment says what in the law (its modifiers, its ``on_activate``, the system that reads it) the sign
  rests on. These are first readings, checked against the laws' modifiers on 2026-11-28 (vanilla 1.15.2 and
  the mod as merged).
* ``TRADE_POLICIES``: every trade policy on the firm's protection axis, and which a firm may ask for (the owner,
  2026-11-29); the candidates join the law table's laws, numbered after them.
* The numbers: each becomes a named script value in ``common/script_values/te_pa_gen_values.txt``.
* ``TRAIT_TEMPERAMENT`` and ``IDEOLOGY_TEMPERAMENT`` (with their neutral lists): § 5.3's temperament, what each
  personality trait and character ideology an executive can hold says about the firm, on four axes.
* ``IG_BUSINESS`` and ``IDEOLOGY_BUSINESS``: Standing's political climate (second pass § 6.7, the owner's, 2026-11-29),
  which interest groups count as friendly to business and which as hostile, by type and by their leader's ideology.

``test_gen_private_actors.py`` holds the table to the laws: every law of a covered group has a row (terms or a
reason), so a law added later fails the test until it is signed here; and the temperament tables to the traits and
ideologies, the same way; and TRADE_POLICIES to the trade policies.
"""

from __future__ import annotations

from dataclasses import dataclass

# ---------------------------------------------------------------------------
# Numbers (each written as a named script value, te_pa_gen_<name>)
# ---------------------------------------------------------------------------

NUMBERS = {
    # The labor laws' bands (§ 8.1: "by how many people a level of their buildings employs"). A firm whose
    # base methods employ at least band_1 a level is weighed once, at least band_2 twice. Of the 326 types,
    # about 80% reach band 1 and 15% band 2 (2026-11-28): the generic types run vanilla's staffing, the
    # flavored ones average it with a small flagship building.
    "jobs_band_1": 3000,
    "jobs_band_2": 6000,
    # A firm with this Market Power or more (0 to 1, te_pa_v_power: Hold x Reach, second pass § 6.2; its share of
    # the sector until its first turn on that build) is "big" on the antitrust laws: § 6.1's threshold, where the
    # home state is told the firm could soon restrict the market (the threshold notice, te_pa_notices).
    "big_share": 0.4,
    # The laboratory strength at which a firm under Strict IP Protection may form a patent pool (§ 10.3).
    "patent_pool_lab": 80,
    # A technology the home country lacks counts this much more when some country in the world holds it
    # (§ 10.1: "counted half again"). A deliberate simplification: the spec counts it for each one held by a
    # rival firm's home country (§ 7.2), and by any country only when no firm has a rival; the gap always uses
    # that fallback, the world's held cache (private_actors.md § Technology), and leaves the rival read to
    # espionage (te_pa_rival_firm).
    "tech_held_bonus": 0.5,
    # The campaign spending at which a firm's stance on the Electoral Finance laws is full (te_pa_campaign_total,
    # pounds, written by Task 5). First guess, for Task 5 to set against what firms actually spend.
    "campaign_full": 50000,
    # The trust (Task 4, § 6.1 stage 4): a cartel at strength 100 cuts the throughput of each of its type's
    # building types in the country by this much (in proportion below that; the generated te_pa_cartel_<type>
    # modifiers carry it at full strength, applied with the strength over 100), and adds this much to Wealth
    # Concentration's economic laws term (§ 6.7: cartel rents feed it; country_wealth_concentration_economy_add,
    # the sum te_demog_wc_econ_term reads, which the antitrust laws already move by 5).
    "cartel_cut": 0.2,
    "cartel_wealth": 5,
    # The foundation (§ 5.5) at strength 100, in its state: education access and lower mortality (first
    # guesses: a decree that promotes schooling gives 0.25 to 0.3, a company's prosperity bonus 0.05).
    "found_education": 0.1,
    "found_mortality": 0.05,
    # Politics at home (Task 5a, § 8.3): patronage at its full total raises an interest group's political
    # strength this much (the generated te_pa_patronage_<group> modifiers carry it, applied with the total over
    # its full figure, at most 1: "capped at 20%").
    "patronage_cap": 0.2,
    # Technology (Task 7, § 10.2): a firm's research adds at most research_share of a technology's cost a year (its
    # era's cost, common/technology/eras/00_eras.txt), at strength 100 its laboratory makes it count
    # research_lab_extra more (double, in proportion below), and Creative Commons and Open-Source Innovation
    # research_open_ip_extra more (§ 10.3). add_technology_progress takes a literal, so the grant is a ladder of
    # literal rungs, each research_steps-th of the base grant: the firm's multipliers are rounded down to a rung,
    # never up past the cap (te_pa_rs_steps_value, te_pa_tech_values.txt).
    "research_share": 0.05,
    "research_lab_extra": 1,
    "research_open_ip_extra": 0.25,
    "research_steps": 8,
    # Espionage (§ 10.2): a theft adds steal_share of the technology's cost, half a year's research and a tenth of
    # what an established covert operation's monthly theft gives (covert_tech_theft_share, 5% at base).
    "steal_share": 0.025,
    # The laboratory at strength 100 (§ 10.2: "it knows how to run what it invented"): the throughput of each of
    # its type's building types in the home country, in proportion below (te_pa_lab_<type>, applied with its
    # strength over 100 times the Intellectual Property law's factor, § 10.3).
    "lab_throughput": 0.05,
    # The workforce (Task 6, § 9.3): a company town at strength 100, in its state. The mild kind softens the
    # radicals and loyalists a change in the standard of living makes (state_radicals_and_loyalists_from_sol_change_mult,
    # half Resource Transition's income support of -0.5) and pulls migrants (state_migration_pull_mult, a fifth of
    # the mod's largest migration pulls); the harsh kind raises the throughput of each of the firm's building types
    # in that state ("longer hours for the same pay"). The generated te_pa_town_mild_<type> and te_pa_town_harsh_<type>
    # carry them, applied from the state pulse with the strength over 100.
    "town_sol": 0.25,
    "town_migration": 0.1,
    "town_throughput": 0.1,
    # Automation Policy (§ 9.5): a firm that has held Labor Peace this many turns running (a turn a year) counts
    # double for Unrestricted Automation (CONDITIONS["labor_held"]; te_pa_labor_years, te_pa_workforce_effects.txt).
    "labor_held_years": 5,
    # Relief (Task 8, § 11.2): the lift at the seat while a relief line runs, the throughput of each of its type's
    # building types in that one state ("the works stay open and staffed"; te_pa_relief_lift_<type>, a state
    # modifier from the state pulse). The one piece of the relief line the owner has not ruled on (§ 18 open 2): set
    # it to 0 and the generator writes the family empty, or drop it in te_pa_relief_state_monthly.
    "relief_lift": 0.1,
    # Concessions abroad (Task 9, § 7.1; the second pass's § 6.5, "What the host gets", and its Concessions track's
    # C4): a concession at strength 100 under a legal basis draws investment to its state, the construction
    # efficiency of each building group its firm type works in raised by concession_draw there
    # (te_pa_concession_<type>, a state modifier from the state pulse; gen_private_actors.Plan.draw_groups), in
    # proportion below 100 and none without a basis. It no longer raises the throughput of buildings it does not own.
    # A first guess: +20% at full strength, the size of vanilla's unincorporated-state penalty to infrastructure and
    # extraction the other way (-20%), twice the mod's directed credit (+10% country-wide). At 0 the generator writes
    # the family with no lines and the card shows no figure (the concession_draw self-check's fallback). A trading
    # post on the frontier speeds a colony its home country grows in the same state region (te_pa_post_<type>,
    # state_colony_growth_speed_mult on that colony's state): a quarter faster, a first guess.
    "concession_draw": 0.2,
    "post_colony_growth": 0.25,
    # A concession's pull on the investment AI (second pass § 6.5, "What the host gets"; the owner, 2026-11-29:
    # "making the investment logic favor locations with concessions might make sense"): at strength 100 under a legal
    # basis, the ai_value of each firm building type in its state gains this much, for each building group its firm
    # type draws to (te_pa_pull_<group>, te_pa_cn_pull_full; gen_pa_concession_pull.py), in proportion below 100. A
    # first guess: two of the engine's base values (1000), between vanilla's +2500 for a building a five-year plan
    # wants and +4000 for a state's first power plant. At 0 every ai_value is written with no pull line and the state
    # writes nothing: the build to time the investment pass against.
    "concession_pull": 2000,
    # The campaign for a law (the third pass's laws track, docs/superpowers/specs/2026-11-30-pa-third-pass-laws-design.md
    # L1): the firms' money behind a political movement, or against it, moves its pull on pops in every state of the
    # country by at most these at its full total (te_pa_camp_mv_full_units): for it, at most +camp_mv_cap_for; against
    # it, at most -camp_mv_cap_against. One signed modifier a movement type (the generated te_pa_mvmoney_<movement>,
    # its value camp_mv_cap_for), applied with the signed total over its full figure: up to 1 for, and a total against
    # scaled by against / for, so down to -0.4 at these sizes (te_pa_mvm_quarter_one, te_pa_camp_mv_against_scale).
    # The owner, 2026-12-01: "I think the against direction should be fairly weak. The for direction can be
    # stronger.", and then "maybe we resize to +25%/-10% (i.e. just scale down the against, and less than now)?" So
    # the size for stays at the 0.25 both had until then (camp_mv_cap), and the size against is 0.10. Vanilla's own
    # pop-support modifiers run mostly +0.10 to +0.25 and -0.05 to -0.15.
    "camp_mv_cap_for": 0.25,
    "camp_mv_cap_against": 0.10,
}

# The campaign for a law (the third pass's laws track, L1): the movement types whose movement money is left out, for
# and against, though their pop-support modifier is registered. The owner's standing rule: no mechanic that targets a
# culture or a religion, so no firm's money moves a movement of a culture's or a religion's own (a minority's rights,
# a majority's supremacy). The page and the petition box still name such a movement where it opposes a law, and it
# still blocks a petition (te_pa_mv_backfires) and Labor Peace's law (te_pa_mv_lp_blocks).
MOVEMENT_MONEY_EXCLUDED = (
    "movement_cultural_majority",
    "movement_cultural_minority",
    "movement_religious_majority",
    "movement_religious_minority",
)

# The movement types that host a movement actor (the chassis design § 7.1,
# docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md): a political movement of one of these types holds a
# Private Actors record of its own (S4's attach). Empty until Organized Labor (S5) adds movement_labor. The generated
# trigger te_pa_gen_ma_hosted reads it; while the debug switch te_pa_ma_debug_on (te_pa_ma_values.txt) is 1 it takes
# every type the generator knows instead. Never a type of MOVEMENT_MONEY_EXCLUDED (the owner's standing rule: no
# mechanic that targets a culture or a religion), in play or in debug; test_gen_private_actors.py fails on one. Never a
# type whose definition picks a culture or a religion for each movement (culture_selection_trigger,
# religion_selection_trigger: movement_muslim_nationalist, movement_slave_revolt, and movement_hindu_nationalist with
# them for simplicity, the generator's Plan.ma_keyed, read off the parsed types), since a country can hold more than
# one movement of such a type and the mirror is keyed by type alone: such types need a key by culture or religion,
# which the organizations design (docs/superpowers/specs/2026-12-01-pa-organizations-design.md) will give. The
# generator refuses a type here that te_pa_gen_ma_type_do does not know.
MA_HOSTED: tuple = ()

# A movement actor's record outlasts its host (the chassis S4, design § 7.4). While the movement lives the record is on
# it; the country keeps a copy of its lasting state, the mirror, in country variables keyed by the type's key
# (te_pa_mam_<field without te_pa_>_<type key>, with te_pa_mam_month_<type key> the month it was written), written at
# the end of every sync of its row (te_pa_row_sync), so a movement gone (disbanded, or lost to an uprising's win) is
# given back whole when a movement of its type forms again (te_pa_ma_attach). The generator writes the mirror's
# effects from these lists (te_pa_gen_ma_mirror_write, _read, _clear, te_pa_gen_ma_cw_restore, te_pa_gen_ma_stamps_shift).
# test_pa_actor_reach.py fails on a record field a movement actor's path writes that is in none of the three lists, so
# a field the hosted types add (S5) is classed when it is added.
#
# The year's tallies (te_pa_tally_year's te_pa_<K>_acc, the year so far, and te_pa_<K>_y, the last turn-year), Favor's
# among them (te_pa_fv_tally_year).
MA_TALLIES: tuple = (
    "inc_ret", "inc_rent", "inc_conc", "inc_relief", "inc_other", "inc_trade", "inc_dues", "inc_conc_hid",
    "out_points", "out_upkeep", "out_found", "out_camp", "out_tech", "out_labor", "out_abroad", "out_other",
    "out_rival", "out_secret",
    "conn_in", "conn_out", "conn_spent", "conn_ev", "conn_secret", "stand_ev",
    "fv_earned", "fv_petition", "fv_spent", "fv_lost", "fv_fade",
)
# The lasting set: the record fields a turn or quarter does not derive afresh. An unset field is removed from the
# mirror, never copied, and a field the mirror lacks is removed from the record it restores, so the record comes back
# as it was.
MA_MIRROR_FIELDS: tuple = (
    # the marker, the record's kind and the turn's countdown; the month the record was made (never shifted)
    "te_pa_init", "te_pa_kind", "te_pa_turn_in", "te_pa_ma_born",
    # turns taken, its age in quarters
    "te_pa_turns", "te_pa_age_q",
    # the goal held, for its stickiness, and its reason (S5's goals, codes from 301)
    "te_pa_goal", "te_pa_reason", "te_pa_reason_val", "te_pa_reason_good", "te_pa_reason_law",
    # the three currencies, Grievance and the Restrained count, the posture and the player's hand on it, Favor
    "te_pa_funds", "te_pa_conn", "te_pa_stand", "te_pa_griev", "te_pa_restrained_q", "te_pa_posture",
    "te_pa_posture_hand", "te_pa_fv",
    *(f"te_pa_{k}_{end}" for k in MA_TALLIES for end in ("acc", "y")),
    # the holdings' strengths (none until S5)
    "te_pa_cartel", "te_pa_reg", "te_pa_press", "te_pa_found", "te_pa_town", "te_pa_lab",
    # the ma_mirror_round_trip self-check's marks (te_pa_ma_suspend): a stamp planted at the suspend, so the stamps'
    # shift is read in game before a module brings a real stamp; the record's Funds and turns as they were; and how
    # many of these fields it held
    "te_pa_ma_sc_month", "te_pa_ma_sc_funds", "te_pa_ma_sc_turns", "te_pa_ma_sc_n",
)
# The month stamps among the lasting set: each moves on by the months the record waited, at its attach (the months
# since the mirror was written) and at the rule's return (te_pa_off_gap, te_pa_resume's movement walk), so a wait or a
# deadline holds as if no time passed (the owner's rule for game rules: off pauses, on resumes). te_pa_ma_born is not
# one: it is never shifted. No shared module a movement actor reaches keeps a stamp on it yet; the round trip's own
# stamp is the one entry until S5 brings a module's.
MA_MONTH_STAMPS: tuple = ("te_pa_ma_sc_month",)
# The fields a turn, a quarter or a sync writes afresh before any reader needs them, so the mirror leaves them out:
# the turn's readings (§ 7.2), the row and its Funds bar, the quarter's own income and Standing's anchor in force, a
# spend's sum and whether it was made (te_pa_spend_funds leaves both for its caller, so neither is a temporary), and the
# strength module's stage, budgets and each holding's price and trend. A holding's ceiling, upkeep, state and starting
# strength (te_pa_<h>_ceil, _upk, _st, _q0) join when a movement actor holds one (S5): its path does not write them yet.
# The voice (te_pa_exec) and the last voice it had while it has none (te_pa_ma_exec_was, which line 344 compares a voice
# regained with) are here, not mirrored (the chassis S4's review): a character reference that waited in the mirror for
# years came back naming someone long dead, and the first turn compared the new voice with it. So te_pa_ma_attach drops
# both, a record new or restored has no voice and temperaments of 0 until its first turn, and the first voice it finds
# then writes no 344, as a new record's first voice does not.
MA_DERIVED_FIELDS: tuple = (
    "te_pa_cond", "te_pa_ma_sup_last", "te_pa_cycle", "te_pa_ma_ig", "te_pa_ig_gov", "te_pa_ig_marginal",
    "te_pa_exec", "te_pa_ma_exec_was",
    "te_pa_bold_t", "te_pa_force", "te_pa_patern", "te_pa_attach", "te_pa_seat", "te_pa_seat_fallback",
    "te_pa_funds_fill", "te_pa_row", "te_pa_stand_anchor_now", "te_pa_ret_q", "te_pa_spent", "te_pa_spend_amt",
    "te_pa_st_budget", "te_pa_st_conn_budget", "te_pa_st_bought_q", "te_pa_st_reserve", "te_pa_st_conn_reserve",
    "te_pa_st_s", "te_pa_st_ceil", "te_pa_st_amt", "te_pa_st_pay",
    *(f"te_pa_{h}_{part}" for h in ("cartel", "reg", "press", "found", "town", "lab") for part in ("price", "dy")),
)
# Temporaries the definition that writes one removes before it ends (test_pa_actor_reach.py checks the removal is
# in the same definition).
MA_STAGED_FIELDS: tuple = (
    "te_pa_conn_new", "te_pa_fv_new", "te_pa_inc_amt", "te_pa_st_q0",
)

# The concession's pull on vanilla's buildings (gen_pa_concession_pull.py): False writes its INJECT file with no
# INJECT in it, the fallback if the engine turns out to sum an INJECTed ai_value with vanilla's field rather than
# replace it (docs/testing/private-actors-playtest.md). The mod's own buildings keep their pull either way.
CONCESSION_PULL_VANILLA = True

# Concessions abroad (Task 9, § 7.1): a good whose main maker by gen_private_actors.goods_producers' rule (most of a
# building's output value, then the earliest open) is not where a firm would look for it. Hardwood is a by-product of
# the logging camp, which makes most of it, and the whole of the late synthetics plant's.
INPUT_MAKER_OVERRIDES = {
    "hardwood": "building_logging_camp",
}

# ---------------------------------------------------------------------------
# Company types that are not firms
# ---------------------------------------------------------------------------

EXCLUDED_COMPANY_TYPES = {
    "company_gm_name_carrier": (
        "A placeholder the Grand Monument naming popup creates while the player types a name and removes after "
        "(common/scripted_guis/gm_sguis.txt); its one building type is a hidden anchor. Never a firm."
    ),
}

# ---------------------------------------------------------------------------
# Inputs the sector reading leaves out
# ---------------------------------------------------------------------------

# Besides local goods and goods the type itself makes (the generator's rule), these never count among a
# firm's two inputs.
INPUTS_LEFT_OUT = {
    "construction": (
        "The upkeep nearly every building pays through the mod's maintenance groups (pmg_maintenance*, hidden in "
        "the building panel; docs/systems/mod_systems/construction.md). It is no good a sector is about, and at "
        "1,000 a unit it would outrank a farm's or a port's real inputs."
    ),
}

# ---------------------------------------------------------------------------
# Sector features
# ---------------------------------------------------------------------------

# Building-group features look at a building type's group and every group above it, and leave out a company's
# flagship buildings (bg_company_buildings): that group sits under bg_private_infrastructure, so counting it
# would make nearly every flavored company an infrastructure firm. A flagship counts through its outputs and
# its company's other building types.
COMPANY_FLAGSHIP_GROUP = "bg_company_buildings"


@dataclass(frozen=True)
class Feature:
    why: str
    groups: tuple[str, ...] = ()          # a building type in one of these groups or below (flagships left out)
    buildings: tuple[str, ...] = ()       # one of these building types
    companies: tuple[str, ...] = ()       # one of these company types
    method_marker: str | None = None      # a building type with a production method carrying this modifier
    output_categories: tuple[str, ...] = ()  # main output of one of these goods categories, bought for a pop need
    law_removes: str | None = None        # a building type this law's on_activate removes (remove_building)
    law_subsidizes: str | None = None     # a building type this law makes require subsidies
    law_collectivizes: tuple[str, ...] = ()  # a building in a group these laws open to collectivization


FEATURES = {
    "fossil": Feature(
        why=(
            "The three building types the Resource Transition laws act on: their INJECTs in "
            "common/buildings/extra_buildings.txt gate construction on rt_fossil_construction_allowed_here, and "
            "Managed Fossil Phaseout's programmes retire them (docs/systems/mod_systems/global_warming.md). "
            "Company flagships that dig coal or pump oil are left out, as the laws leave them out."
        ),
        buildings=("building_coal_mine", "building_oil_rig", "building_power_plant"),
    ),
    "financial": Feature(
        why=(
            "No building type in vanilla or the mod is a bank, so a building rule finds no financial firm. These "
            "are the companies whose history is banking or investment: SoftBank's Vision Fund; the Yasuda, "
            "Mitsui, Sumitomo and Mitsubishi zaibatsu, each built round its bank; the Nederlandsche "
            "Handel-Maatschappij, later ABN AMRO; Jardine Matheson's banking and insurance."
        ),
        companies=(
            "company_softbank", "company_yasuda", "company_mitsui", "company_sumitomo", "company_mitsubishi",
            "company_nhm", "company_jardine_matheson",
        ),
    ),
    "automatable": Feature(
        why=(
            "A building type with a robotic or AI-managed method: the marker the Automation Policy laws act on "
            "(building_robotic_or_ai_managed_bool in a method's unscaled block; "
            "docs/systems/mod_systems/automation_policy.md)."
        ),
        method_marker="building_robotic_or_ai_managed_bool",
    ),
    "manufacturing": Feature(
        why="bg_manufacturing and below (light, heavy, military and high-tech industry, shipyards, construction).",
        groups=("bg_manufacturing",),
    ),
    "extraction": Feature(
        why="bg_extraction and below (mines, logging, rubber, whaling, fishing, oil): what Extraction Economy names.",
        groups=("bg_extraction",),
    ),
    "agriculture": Feature(
        why="bg_agriculture (farms, vineyards) and bg_ranching (ranches): the rural owners' sector Agrarianism favors.",
        groups=("bg_agriculture", "bg_ranching"),
    ),
    "plantation": Feature(
        why=(
            "bg_plantations, the group Industry Banned's and Extraction Economy's throughput lines name. The rubber "
            "plantation sits under bg_extraction in vanilla and counts as extraction."
        ),
        groups=("bg_plantations",),
    ),
    "infrastructure": Feature(
        why="bg_infrastructure and below (ports, railways, highways, airports, networks, trade centers, canals).",
        groups=("bg_infrastructure",),
    ),
    "power": Feature(
        why="bg_power and below (power plants, clean power): the utilities of § 6.2's Regulated Utilities row.",
        groups=("bg_power",),
    ),
    "consumer_good": Feature(
        why=(
            "The main output is a staple or luxury good some pop need lists (common/pop_needs/): sold to "
            "households. Industrial goods pops also buy (coal and oil for heating, glass) are left out."
        ),
        output_categories=("staple", "luxury"),
    ),
    "collectivizable": Feature(
        why=(
            "A building in a group Guild System, Factory Councils and Cooperative Ownership open to "
            "collectivization (building_group_<bg>_allowed_collectivization_add): manufacturing, extraction, "
            "power, private infrastructure and arts."
        ),
        law_collectivizes=("law_guild_system", "law_factory_councils", "law_cooperative_ownership"),
    ),
    "subsidized": Feature(
        why="A building type Interventionism makes require subsidies (country_building_<x>_require_subsidies_bool).",
        law_subsidizes="law_interventionism",
    ),
    "rm_industry_banned": Feature(
        why="A building type Industry Banned's on_activate removes from every state.",
        law_removes="law_industry_banned",
    ),
    "rm_extraction_economy": Feature(
        why="A building type Extraction Economy's on_activate removes from every state.",
        law_removes="law_extraction_economy",
    ),
}

# ---------------------------------------------------------------------------
# Conditions on the firm's own record (company scope), for terms that are not sector features
# ---------------------------------------------------------------------------

# Each reads a variable a later task writes (the plan's Storage table), guarded so it reads as false (or, for
# "small", as true) while the variable is unset. "big" and "small" read Market Power (second pass § 6.2), through
# its reader te_pa_v_power, which reads the share while the power is unset and 0 while both are, so "small" holds.
CONDITIONS = {
    "big": "te_pa_v_power >= te_pa_gen_big_share",
    "small": "te_pa_v_power < te_pa_gen_big_share",
    "utility": "OR = { var:te_pa_g_f_infrastructure ?= 1 var:te_pa_g_f_power ?= 1 }",
    "favored": "var:te_pa_posture ?= 1",
    "not_favored": "NOT = { var:te_pa_posture ?= 1 }",
    "lab": "has_variable = te_pa_lab var:te_pa_lab > 0",
    "patent_pool": "has_variable = te_pa_lab var:te_pa_lab >= te_pa_gen_patent_pool_lab",
    "behind_no_lab": (
        "has_variable = te_pa_g_tech_gap var:te_pa_g_tech_gap > 0 "
        "trigger_if = { limit = { has_variable = te_pa_lab } var:te_pa_lab <= 0 }"
    ),
    # Task 6 (§ 9.5): the automatable sector (the feature's flag, for a term that needs it beside a condition), and
    # Labor Peace held labor_held_years turns running (te_pa_labor_years, te_pa_workforce_effects.txt).
    "automatable_firm": "var:te_pa_g_f_automatable ?= 1",
    "labor_held": "has_variable = te_pa_labor_years var:te_pa_labor_years >= te_pa_gen_labor_held_years",
}

# ---------------------------------------------------------------------------
# The law table (§ 8.1)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Term:
    kind: str          # "feature", "all", "when", "labor", "campaign"
    weight: float      # signed; the stance is the sum, clamped to -2..+2
    arg: object = None  # the feature's name, or a tuple of CONDITIONS names (all must hold)


@dataclass(frozen=True)
class Row:
    terms: tuple[Term, ...]
    why: str           # what in the law the signs rest on, or why it has none


def feature(name: str, weight: float) -> Term:
    """weight for a firm whose sector has the feature."""
    return Term("feature", weight, name)


def every(weight: float) -> Term:
    """weight for every firm."""
    return Term("all", weight)


def when(conditions, weight: float) -> Term:
    """weight for a firm whose record meets every named condition."""
    return Term("when", weight, tuple([conditions] if isinstance(conditions, str) else conditions))


def labor(weight: float) -> Term:
    """weight x the firm's staffing band (0, 1 or 2; NUMBERS' jobs_band_1 and _2)."""
    return Term("labor", weight)


def campaign(weight: float) -> Term:
    """weight x the firm's campaign spending over NUMBERS' campaign_full, at most 1 (te_pa_campaign_total)."""
    return Term("campaign", weight)


def trade(protection: int) -> Term:
    """The firm's protection stance (te_pa_trade_stance_value, -2 to 2), signed by the move to a trade policy at
    `protection` on TRADE_POLICIES' axis from the one in force: + toward more protection, - toward less, 0 for the
    policy in force itself."""
    return Term("trade", 1, protection)


def row(*terms: Term, why: str) -> Row:
    return Row(tuple(terms), why)


def none(why: str) -> Row:
    return Row((), why)


# Groups § 8.1 leaves out on purpose, with the reason; the test reads these so a covered group is never dropped
# by accident.
EXCLUDED_LAW_GROUPS = {
    "lawgroup_trade_policy": (
        "Read from the market (§ 8.1's first bullet): the policy in force and one being enacted closed to trade are "
        "Task 2's hand-written burden values; the policies a firm may ask for are TRADE_POLICIES' candidates, whose "
        "stance is the firm's protection stance signed by the move (the owner, 2026-11-29), numbered after the table."
    ),
}

# The labor laws (Task 6, § 9): the groups whose laws a firm seeking Labor Peace petitions for (§ 8.4: "Labor peace
# for a labor law"), te_pa_gen_labor_law_pick's. The same four te_pa_enacting_labor_law reads for its pressure.
LABOR_LAW_GROUPS = (
    "lawgroup_labor_rights",
    "lawgroup_childrens_rights",
    "lawgroup_labour_associations",
    "lawgroup_ministry_of_labor",
)

LAW_TABLE = {
    "lawgroup_economic_system": {
        "law_traditionalism": row(
            feature("manufacturing", -1),
            why=(
                "Investment pool efficiency -50% for capitalists, shopkeepers and four more classes, and +25% "
                "self-investment: the money that builds industry stays home. The modifiers hit every class's "
                "investment alike, a case for every firm at -1, left at the owner's reading (manufacturers)."
            ),
        ),
        "law_interventionism": row(
            feature("subsidized", 1),
            why=(
                "Airports and highways require subsidies (country_building_*_require_subsidies_bool), so their "
                "owners are carried by the state. Its other lines (charters, dividend reinvestment) touch no sector."
            ),
        ),
        "law_agrarianism": row(
            feature("manufacturing", -1), feature("agriculture", 1), feature("plantation", 1),
            why=(
                "Aristocrats', clergy's and farmers' investment pool efficiency +50%, capitalists' -25%: money "
                "moves from industry to the land."
            ),
        ),
        "law_industry_banned": row(
            feature("manufacturing", -1), feature("rm_industry_banned", -2),
            feature("agriculture", 1), feature("plantation", 1),
            why=(
                "on_activate removes chemical, synthetics, steel, power, motor, automotive, electrics and munitions "
                "plants from every state (-2 for a firm with one); agriculture and plantations throughput +10%."
            ),
        ),
        "law_extraction_economy": row(
            feature("manufacturing", -1), feature("rm_extraction_economy", -2),
            feature("extraction", 1), feature("agriculture", 1), feature("plantation", 1),
            why=(
                "on_activate removes the same industries as Industry Banned but power plants; extraction, "
                "agriculture and plantations throughput +10%. Its can_enact needs a subject (the open-law check "
                "mirrors it)."
            ),
        ),
        "law_laissez_faire": row(
            every(1),
            why=(
                "Capitalists' and shopkeepers' investment pool efficiency +25%, nationalization disabled, "
                "privatization forced. It also forbids monopolies (country_forbid_monopoly_bool), which the trust "
                "chain (Task 4) reads on its own."
            ),
        ),
        "law_cooperative_ownership": row(
            every(-2),
            why="Ends private ownership (owner, § 8.1): worker dividends +75%, every private group collectivizable.",
        ),
        "law_command_economy": row(
            every(-2),
            why="Ends private ownership (owner, § 8.1): seizes the investment pool and disables it.",
        ),
    },
    "lawgroup_labor_rights": {
        "law_no_workers_rights": row(
            labor(1),
            why="Wage pressure -0.002: the restrictive law, favoring firms by staffing.",
        ),
        "law_regulatory_bodies": row(
            labor(-0.5),
            why="Wage pressure +0.002 and the workplace safety institution: protective, half Worker Protections.",
        ),
        "law_worker_protections": row(
            labor(-1),
            why="Minimum wage +10% (institution), wage pressure +0.004: the most protective.",
        ),
    },
    "lawgroup_childrens_rights": {
        "law_child_labor_allowed": row(
            labor(1),
            why="Child labor participation +0.3 and dependents' wages +30%: more hands for the same pay.",
        ),
        "law_restricted_child_labor": none(
            "The middle law: child labor participation +0.1 still. Neither side of the protective line; a firm "
            "under it seeks Child Labor Allowed through the open-law reading instead."
        ),
        "law_compulsory_primary_school": row(
            labor(-0.5),
            why=(
                "No child labor participation at all (only schools' max investment +2): protective, but a smaller "
                "change to staffing than the wage laws."
            ),
        ),
    },
    "lawgroup_labour_associations": {
        "law_guild_system": row(
            labor(0.5), feature("collectivizable", -1),
            why=(
                "Strikebreaking legal and open (§ 9.2) and +25% self-investment, but manufacturing, extraction, "
                "power, private infrastructure and arts collectivizable at 0.25 and shopkeepers +25% power."
            ),
        ),
        "law_combination_acts": row(
            labor(1),
            why="Trade Unions -25% political strength, wage pressure -0.002: the most restrictive.",
        ),
        "law_anti_strike_laws": row(
            labor(0.5),
            why="Trade Unions -10% political strength, wage pressure -0.002: restrictive, milder.",
        ),
        "law_right_to_associate": row(
            labor(-0.5),
            why="Trade Unions +10% political strength, wage pressure +0.002: strikebreaking goes secret (§ 9.2).",
        ),
        "law_corporatized_unions": row(
            labor(-0.5),
            why=(
                "Wage pressure +0.004 and no strikebreaking: the state stands between firm and workers (§ 9.2). "
                "Radicals from falling SoL +15% cut both ways."
            ),
        ),
        "law_factory_councils": row(
            labor(-1), feature("collectivizable", -2),
            why=(
                "Trade Unions +25% political strength, wage pressure +0.005, and every private group collectivizable "
                "at 0.5. Its can_enact needs a revolutionary country (the open-law check mirrors it)."
            ),
        ),
    },
    "lawgroup_ministry_of_labor": {
        "law_no_ministry_of_labor": none("No institution: nothing in it touches a firm."),
        "law_pro_labor_ministry_of_labor": row(
            labor(-0.5),
            why="Worker dividends +1% and political strength from wealth -5% a level of the institution.",
        ),
        "law_pro_capital_ministry_of_labor": row(
            labor(0.5),
            why="Minimum wage -5% and labor participation up a level of the institution (§ 8.1: a Pro-Capital ministry).",
        ),
    },
    "lawgroup_antitrust": {
        "law_guilds_chartered_monopolies": row(
            when("big", 2), when("small", -1),
            why=(
                "A cartel legal and open, monopoly charters may be petitioned for (§ 6.2): the big firm's law. "
                "Company throughput -10% with no construction help, which the small firm pays for nothing."
            ),
        ),
        "law_freedom_of_contract": row(
            when("big", 2), when("small", 1),
            why=(
                "A cartel legal and open, growing 15 a year (§ 6.2); company construction efficiency +40% for every "
                "firm, against company throughput -10%."
            ),
        ),
        "law_trust_busting": row(
            when("big", -2), when("small", 1),
            why=(
                "Monopolies forbidden and a cartel illegal (§ 6.2); company throughput +10% and one more company "
                "slot, so the small firm gains while the big one is cut down."
            ),
        ),
        "law_regulated_utilities": row(
            when("big", -1), when(("big", "utility"), -1), when("small", 1),
            why=(
                "A cartel illegal in infrastructure and utilities and capped at 40 elsewhere (§ 6.2); company "
                "throughput +10%, government dividends +10%."
            ),
        ),
        "law_dirigisme": row(
            when(("big", "favored"), 2), when(("small", "favored"), 1),
            when(("big", "not_favored"), -2), when(("small", "not_favored"), -1),
            why=(
                "A cartel legal for a Favored firm only, others as under Antitrust Enforcement (§ 6.2); government "
                "dividends +10% taken from every company, export advantage +10%."
            ),
        ),
        "law_command_cooperative_economy": row(
            every(-2),
            why=(
                "No cartel and Dominance scores 0 (§ 6.2); company construction efficiency -40%; the step that "
                "unlocks Command Economy and Cooperative Ownership."
            ),
        ),
    },
    "lawgroup_resource_transition": {
        "law_unrestricted_extraction": none(
            "The default: it bans and retires nothing. § 8.1 gives the group no favors in this slice; a fossil "
            "firm under the other two seeks it through their burden (the law in force)."
        ),
        "law_fossil_expansion_moratorium": row(
            feature("fossil", -1),
            why="No new coal mines, oil rigs or power plants (rt_fossil_construction_allowed_here).",
        ),
        "law_managed_fossil_phaseout": row(
            feature("fossil", -2),
            why=(
                "The moratorium, and the retirement programmes remove whole buildings, smallest first. Its "
                "can_enact needs the environment ministry funded (the open-law check mirrors it)."
            ),
        ),
    },
    "lawgroup_automation_policy": {
        "law_unrestricted_automation": row(
            feature("automatable", 1), when(("automatable_firm", "labor_held"), 1),
            why=(
                "Every robotic or AI-managed method open and nothing taken from what it earns (§ 8.1). A firm that "
                "has held Labor Peace five years counts double (§ 9.5: machines don't strike)."
            ),
        ),
        "law_robot_tax": row(
            feature("automatable", -1),
            why="Tax collection +10% and capitalists' investment contribution -0.05, scaled by the automated share.",
        ),
        "law_human_labor_quotas": row(
            feature("automatable", -2),
            why="Withdraws the 44 marked methods (disallowing_laws): the automated firm loses its best methods.",
        ),
        "law_automation_dividend": row(
            feature("automatable", -1),
            why=(
                "Capitalists' investment contribution -0.10 at full automation (te_automation_dividend). § 8.1's "
                "first reading named only the tax and the quotas; the dividend takes twice the tax's share."
            ),
        ),
    },
    "lawgroup_intellectual_property": {
        "law_no_ip_protection": row(
            when("lab", -1), when("behind_no_lab", 1),
            why=(
                "Innovation +5%, economic covert defense -10: what a firm invents, its neighbors copy (§ 10.3). "
                "The firm with a laboratory loses its edge; the firm behind with none copies freely."
            ),
        ),
        "law_creative_commons": row(
            when("lab", -1), when("behind_no_lab", 1),
            why="Research counts a quarter more, no throughput edge (§ 10.3); art academies +10%.",
        ),
        "law_traditional_ip_protection": row(
            when("lab", 1),
            why="Innovation -10%, tech spread -10%, capitalists' investment contribution +5%: inventions are kept.",
        ),
        "law_strict_ip_protection": row(
            when("lab", 1), when("patent_pool", 1), when("behind_no_lab", -1),
            why=(
                "Tech spread -10%, economic covert defense +10, capitalists' contribution +10%; the throughput edge "
                "doubles and a laboratory at 80 may form a patent pool (§ 10.3). The firm behind with no "
                "laboratory is locked out."
            ),
        ),
        "law_open_source_innovation": row(
            when("lab", -1), when("behind_no_lab", 1),
            why="Innovation and tech spread +10%, worker dividends +5%: no throughput edge (§ 10.3).",
        ),
        "law_state_intellectual_property": row(
            every(-1), when("lab", -1),
            why=(
                "Capitalists' investment contribution -10% and Industrialists -5% political strength; a "
                "laboratory's research goes to the state's choice (§ 10.3)."
            ),
        ),
    },
    "lawgroup_financial_regulation": {
        "law_unregulated_banking": row(
            feature("financial", 2),
            why="Urban centers +25% throughput, banking crash chance +25%, no capital controls: the loosest.",
        ),
        "law_free_mutual_banking": row(
            feature("financial", 1),
            why="Urban centers +10%, farmers' investment contribution +5%: loose.",
        ),
        "law_universal_banking_light_prudence": row(
            feature("financial", 1),
            why="Urban centers +20%, random momentum +10%: loose.",
        ),
        "law_prudential_narrow_banking": row(
            feature("financial", -1),
            why="Capitalists' investment pool efficiency -10%, momentum -60%, crash chance -50%: strict.",
        ),
        "law_directed_credit_development_banks": row(
            feature("financial", -1),
            why="Credit directed to chosen sectors (country_directed_credit_sectors_add): banks lend where told.",
        ),
        "law_state_owned_banking": row(
            feature("financial", -2),
            why="Capitalists' investment contribution -10%, government dividends +10%: the state owns the banks.",
        ),
        "law_central_bank_independence": none(
            "Governs the central bank (inflation anchoring, credit standing), not the private banks' business: "
            "nothing in it reaches a firm's buildings or the investment pool."
        ),
    },
    "lawgroup_electoral_finance": {
        "law_no_campaign_finance_laws": none(
            "No elections to buy: it disallows every voting law, so campaign money has nothing to act on."
        ),
        "law_unregulated_donations": row(
            campaign(2),
            why="Capitalists +20 and aristocrats +10 voting power: money buys votes outright.",
        ),
        "law_donation_limits": row(
            campaign(-1),
            why="Political strength from wealth -10% and the classes' voting power evened out.",
        ),
        "law_publicly_funded_elections": row(
            campaign(-2),
            why="Political strength from wealth -25%: private campaign money counts for least.",
        ),
    },
}

# ---------------------------------------------------------------------------
# Issue #2188: the laws that, enacted, would outlaw a cartel a firm holds or take its monopoly charter (§ 6.4's stall),
# and for which firm. Where one holds, the firm's side on that law is against it (CARTEL_SIDE), whatever LAW_TABLE
# gives it: a small firm reads +1 on Antitrust Enforcement, but one holding a monopoly charter (its cartel never ended
# by its Market Power, so the firm can be small) would lose the charter to it. Its side (the generated
# te_pa_gen_side_<law>) is what every reader that counts it for or against a law reads: the sides on the law being
# enacted, a stall and a speed, the goal's pressure from the law being enacted and its reason, the petition's sides,
# the law tooltip's Firms block, the law it would campaign or petition for. The kinds
# (te_pa_gen_outlaws_cartel_<law>, company scope, a cartel held: te_pa_cartel above 0):
#   any        it bans every cartel (te_pa_cartel_banned), chartered or not;
#   lawful     it ends an unchartered cartel the law in force allows (te_pa_cartel_lawful). A charter keeps a cartel
#              lawful under every law but the bans (te_pa_cartel_lawful's charter clause; te_pa_cartel_quarter never
#              ends a chartered cartel), so a chartered cartel is never this kind's: its threat is the charter's own,
#              the monopoly kind below;
#   utility    the same, only in infrastructure and utilities (te_pa_cartel_utility);
#   unfavored  the same, only for a firm not Favored (te_pa_posture 1);
#   monopoly   a law that forbids monopolies (country_forbid_monopoly_bool, MONOPOLY_FORBIDDING) takes a chartered
#              firm's charter, which is the engine's own monopoly on its building type (add_company_monopoly,
#              te_pa_gen_charter_grant). A law can be of two kinds (Antitrust Enforcement: lawful and monopoly).
# te_pa_law_threatens_cartel (te_pa_trust_triggers.txt), the law being enacted, reads the same tables through
# te_pa_gen_enacting_outlaws_cartel.
# ---------------------------------------------------------------------------

CARTEL_OUTLAWING = {
    "law_command_cooperative_economy": "any",
    "law_command_economy": "any",
    "law_cooperative_ownership": "any",
    "law_trust_busting": "lawful",
    "law_regulated_utilities": "utility",
    "law_dirigisme": "unfavored",
}
# The laws whose modifier carries country_forbid_monopoly_bool: the mod's Antitrust Enforcement (common/laws/
# extra_laws.txt) and vanilla's Laissez-Faire. test_pa_cartel_side.py holds this to the laws that carry it, read from
# the mod's laws and vanilla_parsed/common/laws.json, so a new one cannot be missed.
MONOPOLY_FORBIDDING = ("law_trust_busting", "law_laissez_faire")
CARTEL_OUTLAWING_TESTS = {
    "any": (),
    "lawful": ("te_pa_cartel_lawful = yes", "NOT = { has_variable = te_pa_charter }"),
    "utility": ("te_pa_cartel_lawful = yes", "NOT = { has_variable = te_pa_charter }", "te_pa_cartel_utility = yes"),
    "unfavored": ("te_pa_cartel_lawful = yes", "NOT = { has_variable = te_pa_charter }",
                  "NOT = { var:te_pa_posture ?= 1 }"),
    "monopoly": ("has_variable = te_pa_charter",),
}


def cartel_threat_kinds(law: str) -> tuple:
    """The kinds under which the law, enacted, would outlaw a firm's cartel or take its charter: CARTEL_OUTLAWING's,
    then the monopoly kind for a law of MONOPOLY_FORBIDDING; empty for any other law."""
    kinds = (CARTEL_OUTLAWING[law],) if law in CARTEL_OUTLAWING else ()
    return kinds + (("monopoly",) if law in MONOPOLY_FORBIDDING else ())
# A firm's side on a law that would outlaw its cartel or take its charter: the most against, where the state knows of
# the cartel (a chartered one always is). With a cartel the state does not know of, the firm stays out of it (at most
# neutral): the side shows on the law's tooltip and in the firm's row, and against would give the cartel away.
CARTEL_SIDE = -2
CARTEL_SIDE_SECRET = 0

# ---------------------------------------------------------------------------
# The trade policies a firm may ask for (the owner, 2026-11-29, on A Friendly Law becoming the most common goal: "I
# think this is fine as long as the law can be sufficiently dynamic - labor laws sometimes, but also economic laws
# (e.g. interventionism -> laisse faire), anti-monopoly laws, trade laws (free trade for exporters, protectionism for
# industry serving domestic markets), etc.")
# ---------------------------------------------------------------------------

TRADE_POLICY_GROUP = "lawgroup_trade_policy"
# The economic system's group: L7 of the third pass's laws track (te_pa_camp_law_allowed) reads its laws as a family
# (te_pa_gen_law_n_econ_system) beside the labor groups' (te_pa_gen_law_n_labor).
ECONOMIC_SYSTEM_GROUP = "lawgroup_economic_system"


@dataclass(frozen=True)
class TradePolicy:
    protection: int    # its place on the firm's protection axis: 0 the freest; higher shields home industry more
    candidate: bool    # a firm may ask for it (a closed policy, which would end the firm's own trade, never)
    why: str           # what in the law's effects and loc the place rests on
    # A candidate a firm may ask for only while a closed policy (candidate False) is in force: the open-law trigger
    # (te_pa_gen_law_open_<law>) reads one of them in force, for every country
    only_from_closed: bool = False


# Every law of lawgroup_trade_policy in the merged data (vanilla's six; the mod adds or renames none), placed on one
# axis, how far the policy shields the home market's industry from the world, read from its modifiers (1.15.2) and
# its description. A candidate's stance for a firm is the firm's protection stance (+1 an output the market imports,
# -1 an output it exports, -0.5 an input it imports, -2 to 2), signed by the move from the policy in force: + toward
# a higher place, - toward a lower one. The candidates are numbered after the law table, in this order (54, 55, 56
# when the table holds 53 laws). Mercantilism is open only from a closed policy (only_from_closed), so an exporter
# under Protectionism or Mercantilism asks for Free Trade, a firm whose output the market imports under Free Trade or
# Mercantilism for Protectionism, and an exporter under Isolationism or a variant draws among all three. Among equal
# stances the law pick draws (te_pa_gen_law_pick_open), so a policy is named as often as a law of the table tied with it.
# test_gen_private_actors.py holds this to the data, as it holds the law table.
TRADE_POLICIES = {
    "law_free_trade": TradePolicy(0, True, (
        "No import or export tariff, trade advantage +25%; its description: \"the free exchange of goods must not be "
        "impeded\". The freest: an exporter's, or a firm that imports its inputs."
    )),
    "law_protectionism": TradePolicy(2, True, (
        "Import and export tariffs +50%; its description: \"our industries must be protected from the depredations of "
        "foreign market actors\". The most shielding of the open policies: a firm whose output the market imports."
    )),
    "law_mercantilism": TradePolicy(1, True, (
        "Import tariff +50% and import advantage -25%, but export tariff only +20% and export advantage +25%; its "
        "description: \"an export-focused economy\". It shields the home market as much as Protectionism and "
        "favors its exporters, so it sits between Free Trade and Protectionism. A candidate only from a closed "
        "policy (a reviewer's finding and the coordinator's call, 2026-11-29): vanilla's AI enacts it from neither "
        "open policy (its ai_will_do: NOR Protectionism, Free Trade), so an AI government that took up a petition for "
        "it there broke the pledge every time; and from an open policy it tied with the other open one at every move, "
        "so the draw made a firm's ask a coin toss between two different policies."
    ), only_from_closed=True),
    "law_isolationism": TradePolicy(3, False, (
        "Disallows trade (country_disallow_trade_bool): a firm never asks for a policy that would end its own trade. "
        "In force or being enacted it is read as a protective burden (te_pa_trade_burden_value, "
        "te_pa_trade_enacting_burden_value), and from it every open policy is a freer move."
    )),
    "law_canton_system": TradePolicy(3, False, (
        "Isolationism's variant (its description), trade only through one coastal state "
        "(country_disallow_trade_outside_canton_bool, trade capacity -25%): never asked for, read as Isolationism."
    )),
    "law_sakoku": TradePolicy(3, False, (
        "Isolationism's variant (its description), trade only through a few ports "
        "(country_disallow_trade_outside_kyushu_bool, trade capacity -75%): never asked for, read as Isolationism."
    )),
}

# The open-law reading (could the country move to this law?) is `law_is_available` on the country's law
# object. Whether that reads a law's can_enact is unverified, so a covered law with a can_enact block gets its
# trigger mirrored here, read beside it. test_gen_private_actors.py fails on a covered law with a can_enact and
# no line, so a new gate can't be missed.
CAN_ENACT_MIRROR = {
    "law_extraction_economy": "is_subject = yes",
    "law_command_economy": "te_cred_leads_consortium = no",
    "law_factory_councils": "is_revolutionary = yes",
    "law_managed_fossil_phaseout": "rt_ministry_funded_for_phaseout = yes",
}

# An AI country enacts a law only while the law's ai_will_do holds (vanilla's common/laws/readme.md: the AI may not
# enact a law if "ai_will_do evaluates to false"), and script starts no enactment for a pledge, so an AI government
# that takes up a petition for a law its ai_will_do rules out breaks the pledge every time (a reviewer's finding
# for Mercantilism, the coordinator's call for every law, 2026-11-29). Each law of the catalog (the law table's and the trade candidates) with an ai_will_do has it mirrored
# here as written in the merged data, country scope, as the generated te_pa_gen_law_ai_will_<law>; an AI government
# stands aside from a petition for one whose mirror is false (te_pa_gen_law_n_ai_rules_out, te_pa_ai_withhold_law,
# reason 17). test_gen_private_actors.py parses each line and compares it with the law's ai_will_do in the merged data,
# so a vanilla patch that changes one, adds one or drops one fails until this is brought level. Every ai_will_do of
# the catalog is a plain trigger (none is a weight; the weights are each law's ai_enact_weight_modifier, left alone).
# Laws whose stance is never above 0 (Traditionalism, Command Economy, Restricted Child Labor, Corporatized Unions,
# Factory Councils) are never asked for today; their lines cost nothing and keep the rule whole if a term changes.
AI_WILL_DO_MIRROR = {
    "law_traditionalism": "always = no",
    "law_agrarianism": "OR = { has_law_or_variant = law_type:law_traditionalism literacy_rate < 0.4 }",
    "law_industry_banned": "OR = { has_law_or_variant = law_type:law_traditionalism literacy_rate < 0.4 }",
    "law_extraction_economy": "always = no",
    "law_command_economy": (
        "calc_true_if = { amount >= 2 has_law_or_variant = law_type:law_technocracy "
        "has_law_or_variant = law_type:law_council_republic has_law_or_variant = law_type:law_corporate_state "
        "ruler = { law_stance = { law = law_type:law_command_economy value >= approve } } }"
    ),
    "law_child_labor_allowed": "exists = ruler ruler = { has_ideology = ideology:ideology_market_liberal }",
    "law_restricted_child_labor": (
        "OR = { has_law_or_variant = law_type:law_child_labor_allowed "
        "AND = { exists = ruler ruler = { has_ideology = ideology:ideology_market_liberal } } }"
    ),
    "law_guild_system": (
        "NOT = { has_technology_researched = corporatism } any_interest_group = { is_in_government = yes "
        "leader ?= { OR = { has_ideology = ideology:ideology_traditionalist "
        "has_ideology = ideology:ideology_traditionalist_minoritarian has_ideology = ideology:ideology_legitimist } } }"
    ),
    "law_corporatized_unions": (
        "any_interest_group = { is_in_government = yes "
        "law_enactment_stance = { law = law_type:law_corporatized_unions value > neutral } }"
    ),
    "law_factory_councils": "always = no",
    "law_mercantilism": (
        "NOR = { has_law_or_variant = law_type:law_protectionism has_law_or_variant = law_type:law_free_trade }"
    ),
}

# ---------------------------------------------------------------------------
# The generator's earlier versions the present numbering strictly extends
# ---------------------------------------------------------------------------

# te_pa_gen_version (Plan.version) is a CRC of every list the generator numbers: the company types, the goods, the
# sectors' technologies, the researchable technologies, the laws, the building types and the interest groups. A
# firm, a country and a state keep the version their numbers were written under, and a stale one lapses what an old
# number names (te_pa_gen_ver_check, te_pa_gen_ver_state). A version listed here, with the count of laws it numbered,
# is one the present numbering strictly extends: every other list unchanged and laws only appended after that count,
# so every number written under it names the same thing now. A mark holding one is re-stamped and its firms assessed
# afresh, with nothing lapsed (the generated te_pa_gen_ver_compatible). The generator checks each entry (the present
# lists, the laws cut to the count, must hash to it) and writes none that is not, so a save stamped with it gets the
# full treatment; test_gen_private_actors.py fails on such an entry, so it is dropped here the moment anything is
# renumbered. A reviewer found the lapse on 2026-11-29; the owner decided on 2026-11-29 that a pledge is kept even while the game rule is off;
# losing every pledge to an update that renumbers nothing would go against that.
COMPATIBLE_VERSIONS = {
    77877: 53,  # laws 54 to 56 (Free Trade, Protectionism, Mercantilism) appended on 2026-11-29; 1 to 53 unchanged
}

# ---------------------------------------------------------------------------
# Temperament (§ 5.3): what the executive's personality traits and ideology say about the firm
# ---------------------------------------------------------------------------

# Four axes, each -1 to +1 and 0 with no executive; the generator writes te_pa_gen_temper_<axis> (company scope,
# read through `executive ?=`), and Task 2's turn stores them as te_pa_bold_t, te_pa_force, te_pa_patern and
# te_pa_attach. Attachment's other half, the executive's culture (a primary culture of the home country or
# not), is read by the turn, which knows the home country. First readings (2026-11-28) of the traits' and
# ideologies' names and descriptions, owner § 5.3's words where it gives them.
TEMPERAMENT_AXES = {
    "bold": "Boldness (§ 7.5): raised by ambitious and reckless traits, lowered by cautious ones.",
    "force": "Taste for force: a jingoist petitions for armed protection; a pacifist or humanitarian bribes or leaves.",
    "patern": (
        "Paternalism: a reforming, humanitarian or religious executive answers labor trouble with welfare; a "
        "market-liberal or authoritarian one breaks strikes (§ 9.2)."
    ),
    "attach": "Attachment to home, the ideology's part: lowered by a cosmopolitan or radical ideology.",
}

# Personality traits (vanilla's `type = personality`; the mod adds none, and INJECTs only reckless and cautious
# for the banking cycle). Skill and condition traits say what a character can do or suffers, not how it runs a
# firm, and are not read. test_gen_private_actors.py fails on a personality trait in neither table.
TRAIT_TEMPERAMENT = {
    "ambitious": {"bold": 1},
    "reckless": {"bold": 1},
    "brave": {"bold": 0.5},
    "arrogant": {"bold": 0.5},
    "imperious": {"bold": 0.5, "force": 0.5},
    "innovative": {"bold": 0.5},
    "cautious": {"bold": -1},
    "reserved": {"bold": -0.5},
    "meticulous": {"bold": -0.5},
    "compliant": {"bold": -0.5, "force": -0.5},
    "wrathful": {"force": 0.5},
    "cruel": {"force": 0.5, "patern": -0.5},
    "ruthless": {"force": 0.5, "patern": -0.5},
    "tactful": {"force": -0.5},
    "honorable": {"patern": 0.5},
    "pious": {"patern": 0.5},
    "bigoted": {"attach": 0.5},
}

NEUTRAL_TRAITS = {
    "aesthete": "Taste in art: nothing about risk, force, workers or home.",
    "charismatic": "Charm wins people over; it says nothing about which way.",
    "direct": "Plain speaking, not a taste for force.",
    "hedonist": "Pleasure-seeking: neither bold nor careful in business.",
    "imposing": "Presence, not policy.",
    "persistent": "Holds a course; which course is the rest of the temperament's.",
    "romantic": "Sentiment, with no lean toward risk or force.",
    "scandalous": "A reputation, read by nothing here.",
    "tolerant": "Tolerance of others is not care for one's workers, and not a cosmopolitan creed.",
    "trait_child": "A child holds no executive post.",
}

# Personality traits named for one historical character: a story, not a temperament.
NEUTRAL_TRAIT_PREFIXES = ("special_character_",)

# Character ideologies (`character_ideology = yes`, vanilla's and the mod's). test_gen_private_actors.py fails on
# one in neither table.
IDEOLOGY_TEMPERAMENT = {
    "ideology_jingoist_leader": {"force": 1, "attach": 0.5},
    "ideology_pacifist": {"force": -1},
    "ideology_humanitarian": {"force": -0.5, "patern": 1},
    "ideology_humanitarian_royalist": {"force": -0.5, "patern": 1},
    "ideology_reformer": {"patern": 1},
    "ideology_theocrat": {"patern": 1},
    "ideology_integralist": {"patern": 0.5, "attach": 0.5},
    "ideology_feminist": {"patern": 0.5},
    "ideology_abolitionist": {"patern": 0.5},
    "ideology_land_reformer": {"patern": 0.5},
    "ideology_state_socialist": {"patern": 0.5},
    "ideology_corporatist_leader": {"patern": 0.5},
    "ideology_environmentalists": {"patern": 0.5},
    "ideology_market_liberal": {"patern": -1},
    "ideology_authoritarian": {"patern": -1, "force": 0.5},
    "ideology_slaver": {"patern": -1, "force": 0.5},
    "ideology_corporate": {"patern": -0.5, "bold": 0.5},
    "ideology_fascist": {"force": 1, "attach": 1, "patern": -0.5},
    "ideology_ethno_nationalist": {"attach": 1, "force": 0.5},
    "ideology_shojoi": {"attach": 1, "force": 0.5},
    "ideology_bonapartist": {"force": 0.5, "attach": 0.5},
    "ideology_vanguardist": {"force": 0.5, "attach": -0.5},
    "ideology_protectionist": {"attach": 0.5},
    "ideology_sovereignist_leader": {"attach": 0.5},
    "ideology_anti_colonialist_leader": {"attach": 0.5},
    "ideology_mitogaku": {"attach": 0.5},
    "ideology_radical": {"attach": -1},
    "ideology_multicultural": {"attach": -1},
    "ideology_multicultural_inclusive": {"attach": -1},
    "ideology_communist_leader": {"attach": -0.5},
    "ideology_anarchist": {"attach": -0.5},
    "ideology_modernizer_leader": {"bold": 0.5},
    "ideology_optimist_transhumanist": {"bold": 0.5},
}

NEUTRAL_IDEOLOGIES = {
    "ideology_royalist": "Loyalty to a crown: a view of the state, not of the firm's risks, workers or home.",
    "ideology_legitimist": "A dynastic claim, as the royalist's.",
    "ideology_orleanist": "A dynastic claim, as the royalist's.",
    "ideology_carlist": "A dynastic claim, as the royalist's.",
    "ideology_carlist_2": "A dynastic claim, as the royalist's.",
    "ideology_miguelist": "A dynastic claim, as the royalist's.",
    "ideology_miguelist_2": "A dynastic claim, as the royalist's.",
    "ideology_traditionalist": "Custom in law and religion; no lean the four axes read.",
    "ideology_traditionalist_minoritarian": "As the traditionalist, for a minority's ways.",
    "ideology_republican_leader": "A form of government, not a way of running a business.",
    "ideology_jacksonian_democrat": "A form of government and its patronage, read by Task 5's politics, not here.",
    "ideology_liberal_leader": "Constitutional liberalism: a view of the state, not of the workforce.",
    "ideology_moderate": "The middle of the road on every axis.",
    "ideology_positivist": "Order and progress through science: neither bold nor careful in itself.",
    "ideology_utilitarian_leader": "The greatest good: no fixed lean on these axes.",
    "ideology_ilustrado_leader": "An educated reformist elite's nationalism, without a lean these axes read.",
    "ideology_despotic_utopian": "A dream of a perfect order, not a business temperament.",
    "ideology_utopian": "A dream of a perfect order, not a business temperament.",
    "ideology_nihilist": "Rejects every creed, so it gives none of these leans.",
    "ideology_luddite": "Against machines; the law table's automation terms carry that, not temperament.",
    "ideology_child": "A child holds no executive post.",
}

# ---------------------------------------------------------------------------
# Standing's political climate (second pass § 6.7; the owner's, 2026-11-29)
# ---------------------------------------------------------------------------

# A firm's resting Standing gains the home country's political climate: the clout of the interest groups friendly to
# business less the clout of those hostile to it (te_pa_sn_climate_value). A group named here counts by its type,
# whoever leads it: +1 friendly, -1 hostile, with the reason. Every other group counts by its leader's ideology
# (IDEOLOGY_BUSINESS). The generator writes the two interest-group triggers from both tables
# (te_pa_gen_ig_business_friendly, te_pa_gen_ig_business_hostile).
IG_BUSINESS = {
    "ig_industrialists": (1, "The owners of industry: what helps a firm's public name helps them."),
    "ig_petty_bourgeoisie": (1, "Shopkeepers and small proprietors: property and enterprise are their creed."),
    "ig_trade_unions": (-1, "Organized labor: the firm's workers' case against it, whoever leads them."),
}

# Every character ideology (vanilla's and the mod's), as a leader of some other group: +1 market-liberal (the group
# is friendly to business), -1 socialist (hostile), 0 neither, with the reason, read from the ideology's stances on
# the economic system, labor rights and antitrust laws (the merged data, 2026-11-29). test_gen_private_actors.py
# fails on a character ideology missing here, and on a key that is no character ideology.
IDEOLOGY_BUSINESS = {
    "ideology_market_liberal": (1, "Strongly approves Laissez-Faire and Freedom of Contract, strongly disapproves "
                                   "Worker Protections: the market-liberal creed itself."),
    "ideology_corporate": (1, "Strongly approves Laissez-Faire and Unregulated Banking: the corporation's own creed."),
    "ideology_orleanist": (1, "Strongly approves Laissez-Faire and Free Trade: the bourgeois monarchy's program."),
    "ideology_communist_leader": (-1, "Strongly approves the Command and Cooperative Economy and a pro-labor "
                                      "Ministry of Labor, strongly disapproves Freedom of Contract."),
    "ideology_vanguardist": (-1, "Strongly approves the Command Economy and the Command and Cooperative Economy."),
    "ideology_anarchist": (-1, "Strongly approves Cooperative Ownership, strongly disapproves Laissez-Faire."),
    "ideology_state_socialist": (-1, "Strongly approves the Command Economy and Worker Protections, strongly "
                                     "disapproves Laissez-Faire."),
    "ideology_utopian": (-1, "Strongly approves Cooperative Ownership and Worker Protections, strongly disapproves "
                             "Laissez-Faire: the utopian socialists."),
    "ideology_abolitionist": (0, "Against slavery and serfdom, not against owners of industry."),
    "ideology_anti_colonialist_leader": (0, "Against empire abroad; no stance on the economic system."),
    "ideology_authoritarian": (0, "A view of the state's power, with no stance on the economic system."),
    "ideology_bonapartist": (0, "Strongly approves Interventionism: the state steers business, it doesn't oppose it."),
    "ideology_carlist": (0, "Strongly approves Traditionalism: for the old order, not for or against industry's owners."),
    "ideology_carlist_2": (0, "Strongly approves Agrarianism: for the land, not for or against industry's owners."),
    "ideology_child": (0, "A child leads no interest group."),
    "ideology_corporatist_leader": (0, "Strongly approves Corporatized Unions: owners and workers bound together "
                                       "under the state, neither side's."),
    "ideology_despotic_utopian": (0, "A dream of a perfect order, with no stance on the economic system."),
    "ideology_environmentalists": (0, "Disapproves Laissez-Faire and strongly disapproves the Extraction Economy: "
                                      "against some industries, not a socialist creed."),
    "ideology_ethno_nationalist": (0, "A creed of the nation, with no stance on the economic system."),
    "ideology_fascist": (0, "Strongly approves Corporatized Unions and directed credit: the state over both sides."),
    "ideology_feminist": (0, "Women's rights, with no stance on the economic system."),
    "ideology_humanitarian": (0, "Care for the suffering, with no stance on the economic system."),
    "ideology_humanitarian_royalist": (0, "As the humanitarian's, under a crown."),
    "ideology_ilustrado_leader": (0, "An educated reformist elite's nationalism, with no stance on the economic system."),
    "ideology_integralist": (0, "Strongly approves Corporatized Unions: a Catholic corporatism, neither side's."),
    "ideology_jacksonian_democrat": (0, "A creed of the common man's vote and patronage, with no stance on the "
                                        "economic system."),
    "ideology_jingoist_leader": (0, "A creed of war and glory, with no stance on the economic system."),
    "ideology_land_reformer": (0, "Strongly approves Peasant Proprietorship: against the landlords, not industry's "
                                  "owners."),
    "ideology_legitimist": (0, "A dynastic claim, with no stance on the economic system."),
    "ideology_liberal_leader": (0, "Constitutional liberalism: its stances are on rights and votes, not the economic "
                                   "system."),
    "ideology_luddite": (0, "Strongly approves Industry Banned: against machines, not for the workers' ownership; "
                            "the owner's climate counts socialist leaders only."),
    "ideology_miguelist": (0, "Strongly approves Traditionalism: for the old order, as the Carlist's."),
    "ideology_miguelist_2": (0, "Strongly approves Agrarianism: for the land, as the second Carlist's."),
    "ideology_mitogaku": (0, "Approves Interventionism: a state that builds the nation's industry."),
    "ideology_moderate": (0, "The middle of the road."),
    "ideology_modernizer_leader": (0, "Approves Interventionism: a state that builds the nation's industry."),
    "ideology_multicultural": (0, "A creed of citizenship, with no stance on the economic system."),
    "ideology_multicultural_inclusive": (0, "As the multiculturalist's."),
    "ideology_nihilist": (0, "Rejects every creed, this one too."),
    "ideology_optimist_transhumanist": (0, "A creed of human change, with no stance on the economic system."),
    "ideology_pacifist": (0, "A creed of peace, with no stance on the economic system."),
    "ideology_positivist": (0, "Order and progress through science, with no stance on the economic system."),
    "ideology_protectionist": (0, "Strongly approves Protectionism and approves Interventionism: it shelters "
                                  "business, it doesn't oppose it."),
    "ideology_radical": (0, "Approves Trust Busting and strongly disapproves the Command and Cooperative Economy: "
                            "against monopoly, not against owners."),
    "ideology_reformer": (0, "Approves Trust Busting and strongly disapproves the Command and Cooperative Economy, "
                             "as the radical's."),
    "ideology_republican_leader": (0, "A form of government, with no stance on the economic system."),
    "ideology_royalist": (0, "Loyalty to a crown, with no stance on the economic system."),
    "ideology_shojoi": (0, "Against the foreigner and free trade, not against business at home."),
    "ideology_slaver": (0, "For slavery: no stance on the economic system the climate reads."),
    "ideology_sovereignist_leader": (0, "A creed of the nation's independence, with no stance on the economic system."),
    "ideology_theocrat": (0, "A creed of the church in the state, with no stance on the economic system."),
    "ideology_traditionalist": (0, "Approves Guilds and Chartered Monopolies: the old trades, not against owners."),
    "ideology_traditionalist_minoritarian": (0, "As the traditionalist's, for a minority's ways."),
    "ideology_utilitarian_leader": (0, "The greatest good, with no fixed stance on the economic system."),
}

# ---------------------------------------------------------------------------
# Names in text
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class NameLoc:
    key: str        # the customizable localization's key
    kind: str       # "good", "law", "ig" (an interest group type, numbered by key from 1), "tech" (a
                    # researchable technology, numbered by key from 1: Plan.research) or "movement" (a political
                    # movement type, numbered by key from 1: Plan.movements)
    variable: str   # the variable holding the index
    scope: str = "container"  # the custom loc's type: a script container's variable, or a country's


# A good's or a law's name from the index a firm's readings carry (te_pa_g_*_good, te_pa_g_law_*_law), read
# from a script container that holds a copy of it (the firm's row, plan § Rows). One entry a variable: a task
# that copies another index to a container (a ledger line, the firm's detail) adds its line here and reruns
# the generator.
NAME_LOCS = (
    NameLoc("te_pa_row_reason_good", "good", "te_pa_r_reason_good"),
    NameLoc("te_pa_row_reason_law", "law", "te_pa_r_reason_law"),
    # the firm detail's law being enacted (Task 3's tab)
    NameLoc("te_pa_row_enacting_law", "law", "te_pa_r_enacting_law"),
    # the trust's ledger lines (Task 4): the good a cartel restricts, the law a firm stalls
    NameLoc("te_pa_ledger_good", "good", "te_pa_l_good"),
    NameLoc("te_pa_ledger_law", "law", "te_pa_l_law"),
    # politics at home (Task 5a): the interest group a ledger line's money backed, the Politics section's rows
    # (one an interest group) and the law the country's sides are on (a country variable)
    NameLoc("te_pa_ledger_ig", "ig", "te_pa_l_ig"),
    NameLoc("te_pa_pv_ig_name", "ig", "te_pa_pv_ig"),
    NameLoc("te_pa_pol_side_law", "law", "te_pa_side_law", "country"),
    # the petition for a law or a tariff (Task 5b): the law or the good a declared move asks for, on the firm's
    # row and on the country (the Politics section), and a pledge the government made it (the firm's detail)
    NameLoc("te_pa_row_move_law", "law", "te_pa_r_move_law"),
    NameLoc("te_pa_row_move_good", "good", "te_pa_r_move_good"),
    NameLoc("te_pa_pt_law_name", "law", "te_pa_pt_law", "country"),
    NameLoc("te_pa_pt_good_name", "good", "te_pa_pt_good", "country"),
    NameLoc("te_pa_row_pl_law", "law", "te_pa_r_pl_law"),
    NameLoc("te_pa_row_pl_good", "good", "te_pa_r_pl_good"),
    # technology (Task 7): the technology a ledger line's research or theft went to
    NameLoc("te_pa_ledger_tech", "tech", "te_pa_l_tech"),
    # the campaign for a law (the third pass's laws track): the law a firm campaigns for and the movement that stands
    # most against it, on its row (the page's line); the movement a ledger line's money went to or against; the
    # movement against a petition's law (the petition box, te_pa.4); the Politics section's movement rows
    NameLoc("te_pa_row_camp_law", "law", "te_pa_r_camp_law"),
    NameLoc("te_pa_row_camp_mv", "movement", "te_pa_r_camp_opp_mv"),
    NameLoc("te_pa_ledger_mv", "movement", "te_pa_l_mv"),
    NameLoc("te_pa_pt_mv_name", "movement", "te_pa_pt_opp_mv", "country"),
    NameLoc("te_pa_pv_mv_name", "movement", "te_pa_pv_mv"),
)

# The law tooltip's firms (gen_law_effects_gui.py's Private Actors firms block; private_actors.md § Politics at
# Home, "The law tooltip"): for a law other than the one being enacted, each side names this many of the player's
# firms, those with the most Market Power, and counts the rest. Three, as the Politics section names a side's three
# largest for the law being enacted. A literal in the generated ordered_company's max (GW's emitter list is the
# mod's precedent for max in a tooltip walk).
LAW_TIP_NAMED = 3

# pa5 (the owner, 2026-12-01, on firms campaigning for Combination Acts where no group in government backed it: "I
# think so - ideally, the firm should aim for what is plausible. I'd expect they would typically aim for the closest
# law in the direction they want"): the law picks weigh each law a firm favors by its chance to advance if enacted now
# (te_pa_gen_try_chance, the quoted enactment_chance_for_law), skip one at or below te_pa_law_pick_floor, and ask 4
# reads the same floor (te_pa_gen_antitrust_chance). False is the law_pick_chance self-check's fallback: every chance
# reads 1, so every law weighs the same and none is at the floor (the pick by side alone, as before pa5); rerun the
# generator.
LAW_PICK_BY_CHANCE = True

# Favor's Invest Here (docs/superpowers/specs/2026-11-30-pa-favor-requests-design.md § 1; te_pa_gen_fv_inv_holds): the
# building groups whose buildings stand on a resource of the state, so that "the state has its building types'
# resources" reads the resource there (has_potential_resource) for a building type under one of these, and its
# buildings alone for any other. Vanilla's building groups that declare capped_by_resources = yes (extraction: mines,
# logging, rubber, whaling, fishing, oil) or land_usage = rural (agriculture, ranching, plantations: arable land);
# test_private_actors_favor_requests.py holds the list to vanilla's building groups.
RESOURCE_GROUPS = ("bg_agriculture", "bg_extraction", "bg_plantations", "bg_ranching")
