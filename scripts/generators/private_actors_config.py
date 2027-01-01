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
    # The trust (Task 4, § 6.1 stage 4). A cartel at strength 100 cuts the throughput of each of its type's building
    # types in the country by its country's company throughput bonus times the share of the sector's levels the
    # company owns, with no cap (the owner, 2026-12-02, on that rule: "I think this is good - it actually has a good
    # side effect in my view: the company buildings then net get a bonus and non-company buildings net get a loss,
    # which is an okay abstraction of monopoly power"), in proportion below 100 (te_pa_trust_values.txt). The
    # generated te_pa_cut_<building type> modifiers (#2288: one a building type, summed over the country's cartels)
    # carry cartel_cut_unit, a point of that type's throughput, applied at the cut in points. Its rents add cartel_wealth to Wealth Concentration's economic laws term at strength 100
    # (te_pa_cartel_rents_<type>; § 6.7: cartel rents feed it; country_wealth_concentration_economy_add, the sum
    # te_demog_wc_econ_term reads, which the antitrust laws already move by 5), times the cartel's ratio: the rents
    # follow the cut, its full cut over cartel_rents_ref (the cut every cartel took at strength 100 before pa7, which
    # earned the rents a ratio of 1 stands for), held to at most cartel_rents_ratio_max, the owner's figure of
    # 2026-12-02 ("I might push that 3x up to 5x - half the estimated dividends withheld"): a Funds rate at most five
    # times a firm's without a cartel, reached where it withholds 80% of its sector's output, and at most 20 Wealth
    # Concentration before the economic term's clamp of 15 (te_pa_cartel_rents_mult_value).
    "cartel_rents_ref": 0.2,
    "cartel_rents_ratio_max": 4,
    "cartel_cut_unit": 0.01,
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
    # research_lab_extra more (double, in proportion below), and Open-Source Innovation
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
    # Organizations' local branches (holding requests step 4, spec § 4.6; § 9 decision 14): a local at strength 100,
    # in its state, while its organization is Moderate or Militant. Its state's radicals from political movements
    # lower (state_radicals_from_political_movements_mult: grievances go to the local, not the street), and its
    # movement's support there higher (state_pop_support_<type>_mult: it organizes). The owner on the spec's +10%:
    # "maybe, or maybe double the movement strength bonus since it is local only"; the coordinator's decision on the
    # owner's behalf, 2026-12-04: support +20%, radicals -10%, each its own value, so the other form (+10%) is one
    # change here. The generated te_pa_local_<key> carries them, applied from the state pulse with the strength over 100.
    "lc_radicals": 0.1,
    "lc_support": 0.2,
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
    "movement_minority_rights",
    "movement_religious_majority",
    "movement_religious_minority",
)

# The movement types that host a movement actor (the chassis design § 7.1,
# docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md): a political movement of one of these types holds a
# Private Actors record of its own (S4's attach). movement_labor since the organizations' slice A2b (the owner,
# 2026-12-02: "Let's do it!"): a labor movement is represented by its Union in every country where it has formed; the
# types of ORG_VANGUARD_B1 since slice B1, ORG_VANGUARD_B2's since B2, ORG_NATIONAL_C's since C, ORG_REFORM_D's since D. The
# generated trigger te_pa_gen_ma_hosted reads it; while the debug switch te_pa_ma_debug_on (te_pa_ma_values.txt) is 1
# it takes every type the generator knows as well. Never a type of MA_NEVER_HOSTED (the state church's) or MA_HOST_WAITS
# (empty since slice B2), in play or in debug: the organizations design § 21.3 made MA_NEVER_HOSTED the
# hosting guard in place of the firms' movement-money list, MOVEMENT_MONEY_EXCLUDED. A type whose definition picks a
# culture or a religion for each movement (culture_selection_trigger, religion_selection_trigger: the generator's
# Plan.ma_keyed, read off the parsed types) can have more than one movement in a country, so it is hosted through the
# identity slots (slice C, § 14: ORG_SLOT_N a country, each holding the type and the movement's own culture or religion,
# the mirror keyed by slot), never by its type key. The generator refuses a type here that te_pa_gen_ma_type_do does
# not know.
# Slice B1 (the organizations design § 18 B): the Vanguard or paramilitary's sixteen types, its Vanguard, Paramilitary
# and Legitimist flavors. Slice B2 hosts the seventeenth, the cultural majority's Supremacist organization, with the
# attack on civilians it carries (§ 13.3, ORG_VANGUARD_B2).
ORG_VANGUARD_B1: tuple = (
    "movement_socialist", "movement_communist", "movement_anarchist", "movement_nihilist",
    "movement_fascist", "movement_anti_communist", "movement_reactionary", "movement_pro_slavery",
    "movement_royalist_absolutist", "movement_legitimist", "movement_orleanist", "movement_bonapartist",
    "movement_carlist", "movement_miguelist", "movement_tokugawa_loyalist", "movement_meiji_restorationist",
)
# Slice B2 (§ 7.3, § 13.3): the cultural majority's organization, a Paramilitary of the Supremacist flavor. One a country
# (its definition picks no culture for each movement), so hosted by type; it waited for the identity audit and for the
# attack on civilians, whose downsides are built with it.
ORG_VANGUARD_B2: tuple = ("movement_cultural_majority",)
# Slice C (the organizations design § 18 C): the National organization's eleven types (§ 7.3). Five pick a culture or a
# religion for each movement (Plan.ma_keyed less the state church's: the cultural and religious minorities, the slave
# revolts, the Hindu and Muslim nationalists), so a country can hold several, and they are hosted through the identity
# slots (§ 14, ORG_SLOT_N); the pan-national types and the Cossacks are one a country and keyed by type.
ORG_NATIONAL_C: tuple = (
    "movement_cultural_minority", "movement_slave_revolt", "movement_religious_minority",
    "movement_muslim_nationalist", "movement_hindu_nationalist",
    "movement_india_pan_national", "movement_german_national", "movement_italian_national",
    "movement_yugoslav_national", "movement_dominican_national", "movement_cossack",
)
# Slice D (the organizations design § 18 D): the Reform league's types (§ 7.3), the design's fifteen and the two the
# mod added after it, the Technocratic (2026-12-04) and the Corpocratic Movement (2026-12-24), which the default rule
# maps to the league. Each is one a country (none picks a
# culture or a religion for each movement), so each is hosted by its type key.
ORG_REFORM_D: tuple = (
    "movement_anti_slavery", "movement_royalist_constitutional", "movement_liberal", "movement_radical",
    "movement_positivist", "movement_utilitarian", "movement_land_reform", "movement_feminist",
    "movement_modernizer", "movement_corporatist", "movement_minority_rights", "movement_environmental",
    "movement_civil_rights", "movement_anti_war", "movement_transhumanist", "movement_technocratic",
    "movement_corpocratic",
)
# Slice E (the organizations design § 7.5, § 18 E): the pan-religious type the mod adds
# (common/political_movements/te_pan_religious_movement.txt), a National organization of the Faith flavor. It picks a
# religion for each movement (Plan.ma_keyed), so a country can hold one a faith, and it is hosted through the identity
# slots (§ 14, ORG_SLOT_N) beside slice C's.
ORG_FAITH_E: tuple = ("movement_pan_religious",)
MA_HOSTED: tuple = ("movement_labor", *ORG_VANGUARD_B1, *ORG_VANGUARD_B2, *ORG_NATIONAL_C, *ORG_REFORM_D,
                    *ORG_FAITH_E)
# Organizations' local branches (the holding requests' step 4 and 5, docs/superpowers/specs/2026-12-04-pa-holding-
# requests-design.md § 4.6; common/scripted_effects/te_pa_lc_effects.txt): the archetypes whose organizations hold
# locals, each keyed as its mirror is (the hosted type's key), and may be asked for one by Open a Local Here. The owner,
# 2026-12-04, on § 9 decision 13 ("as recommended seems fine"): the Union and the Reform league on request, the others
# by their own verbs only. Slice D builds the league and adds it here, so the generator writes its types' keys, state
# modifiers and requests, sixteen of its seventeen (LC_NO_LOCALS below; a local's modifier raises its own movement's
# attraction, a modifier type each type must have registered: slice D registers the environmental and technocratic
# types', which neither vanilla nor the mod had; test_pa_locals.py's StandInTest). The Vanguard, Paramilitary and National organizations' locals by
# their own verbs are later work, as are secret locals and the identity slots' keys.
LC_ARCHETYPES: tuple = ("union", "reform")
# The types of those archetypes that hold no locals all the same. The minority rights league: a local raises its own
# movement's attraction, and the minority rights movement's (`state_pop_support_movement_minority_rights_mult`, whose
# pops are the minorities by their standing) is a modifier type that acts by kind of people (pa_identity_audit.py,
# pinned in test_pa_identity_audit.py's KIND_TYPES). A state action that closes a local, or the rule's teardown, would
# remove it, which the identity bar's rule (b) forbids, and a verb that ends one, rule (c). Giving the league locals
# needs another modifier for them or the owner's ruling on that flag (the audit's OWNER_ALLOWED); later work.
LC_NO_LOCALS: tuple = ("movement_minority_rights",)
# Open a Local Here (§ 4.6, § 9 decision 13): the archetypes whose locals the government may ask for, priced in the
# organization's Favor (te_pa_lc_rq). The Union and the Reform league; the Vanguard, Paramilitary and National
# organizations open locals only by their own verb. A type gets the request only once its archetype holds locals at all
# (LC_ARCHETYPES). The state card's button is keyed by organization, not by archetype (the interface review's I; built
# 2026-12-11 after the owner found that a player could not choose which Reform league opened a local): archetype 4 covers about
# 16 movement types, so a country may have several Reform leagues, and the card draws a line for each movement actor's
# row whose organization the request keys (te_pa_lc_rq_sgui, scope:te_pa_row).
LC_REQUEST_ARCHETYPES: tuple = ("union", "reform")
# The identity slots a country holds (§ 14; the owner, 2026-12-01: "Good, as long as it is the 4 largest, I think this
# works"): the four largest movements of the slot types (those whose definition picks a culture or a religion for each
# movement) hold one each. A slot is the country's te_pa_mai<n>_type (the type's te_pa_gen_mv_n), te_pa_mai<n>_who (the
# movement's own culture or religion, stored from its own link) and te_pa_mai<n>_since (the month taken), with
# te_pa_mam_sup_i<n> its support at the quarter's last reading; the slot's mirror is keyed i<n>
# (te_pa_mam_<field>_i<n>), so the generated mirror's effects serve a slot as they serve a type (MV = i<n>). The record
# holds its slot as te_pa_org_slot (MA_DERIVED_FIELDS: found again from its own people at every attach). The quarter's
# ranking and its margins: te_pa_org_slot_effects.txt, te_pa_org_slot_values.txt.
ORG_SLOT_N: int = 4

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
    "out_points", "out_upkeep", "out_found", "out_camp", "out_tech", "out_labor", "out_abroad", "out_other", "out_works",
    "out_rival", "out_secret",
    "conn_in", "conn_out", "conn_spent", "conn_ev", "conn_secret", "stand_ev",
    "fv_earned", "fv_petition", "fv_spent", "fv_lost", "fv_fade",
)
# Organizations (A1a, the organizations design's § 6.2 and § 21.2): the record's lasting fields. The stage, the month it
# last changed and the readings running past a line (the hysteresis); the name's part and the armed wing's; the last
# harm done to it and its month; the holdings' strengths (§ 6.3); the month it was defeated in its movement's uprising
# and the year after in which a Ban costs no legitimacy (§ 9.2; A1b's Ban reads it); and whether it is in its
# movement's uprising (te_pa_org_cw: the design's § 6.2 classes it derived, but a record whose movement disbands during
# the war must come back to the war's end, the defeat at the first month's walk after its return or power through
# te_pa_org_took_power_mark, so it is mirrored).
ORG_RECORD_LASTING: tuple = (
    "te_pa_stage", "te_pa_stage_month", "te_pa_stage_up_n", "te_pa_stage_down_n",
    "te_pa_org_name", "te_pa_org_wing", "te_pa_org_outrage", "te_pa_org_outrage_month",
    "te_pa_org", "te_pa_cell", "te_pa_arm",
    "te_pa_org_defeat_month", "te_pa_org_free_ban_until", "te_pa_org_cw",
    # colonial step 3b: the rebels whose war of independence it joined (te_pa_ce_iw_month), kept as te_pa_org_cw is
    "te_pa_ce_iw_rebels",
)
# Read by A1a's militancy terms and ceilings, written by A1b's actions (§ 10.5): mirrored, and the stamps among them
# moved, from the slice that first reads them, so a wait holds across a disbanding and a rule-off (the ban's month,
# recognition's, an amnesty's pledge's end, a conviction's month, the fading part of repress, a lost case's immunity,
# and the months its secret network and armed wing were last exposed, known for three years: § 21.7).
ORG_RECORD_READ: tuple = (
    "te_pa_org_banned", "te_pa_org_recog", "te_pa_org_deal_until", "te_pa_org_convict_month",
    "te_pa_org_repress_pts", "te_pa_org_immune_until", "te_pa_org_cell_known", "te_pa_org_arm_known",
    # the month the army beat its movement's rebellion (te_pa_org_rebellion_lost, rebellions.md)
    "te_pa_org_rebel_month",
)
# The privileges spec (§ 4.3, § 16): an organization's own grants, each the month it began, mirrored so they survive a
# disbanding the record outlives and a civil war, and moved at the rule's return (MA_MONTH_STAMPS), with an AI
# government's ten years before it grants the organization anything again. Recognition and the ban are
# ORG_RECORD_READ's. The test holds every organization grant of PV_GRANTS to the mirror.
ORG_RECORD_PV: tuple = ("te_pa_pv_pat", "te_pa_pv_ovo", "te_pa_pv_media", "te_pa_pv_thr", "te_pa_pv_ai_again",
                        # the month each of its privileges last paid its Favor (te_pa_pv_grant_pay, issue #2455)
                        "te_pa_pv_pat_fv_month", "te_pa_pv_media_fv_month",
                        # the organization privileges of 2026-12-09, their Favor's months, and Public Funding's
                        # payments' month (te_pa_pv_fund_paid)
                        "te_pa_pv_excl", "te_pa_pv_fund", "te_pa_pv_dep", "te_pa_pv_adm", "te_pa_pv_rsv",
                        "te_pa_pv_excl_fv_month", "te_pa_pv_fund_fv_month", "te_pa_pv_dep_fv_month",
                        "te_pa_pv_adm_fv_month", "te_pa_pv_rsv_fv_month", "te_pa_pv_fund_paid",
                        # the organization liabilities of 2026-12-09
                        "te_pa_pv_pob", "te_pa_pv_asm", "te_pa_pv_frz", "te_pa_pv_inj", "te_pa_pv_neu")
# Its grants' flags, mirrored but no month (package 3): a negotiated Special Oversight (te_pa_pv_ovo_neg), one whose
# Favor ran out and waits on the government's answer (te_pa_pv_ovo_ask), and a covert one exposed (te_pa_pv_ovo_out);
# package 4's covert throttling exposed (te_pa_pv_thr_out).
ORG_RECORD_PV_FLAGS: tuple = ("te_pa_pv_ovo_neg", "te_pa_pv_ovo_ask", "te_pa_pv_ovo_out", "te_pa_pv_thr_out",
                              # the two-mode organization liabilities of 2026-12-09, as Special Oversight's
                              "te_pa_pv_inj_neg", "te_pa_pv_inj_ask", "te_pa_pv_neu_neg", "te_pa_pv_neu_ask")
# Organizations A1b (the organizations design § 10.2, § 10.3, § 10.5, § 21.2): the state's actions' and the requests'
# own marks on the record. Month stamps all but the free ban's flag: an inquiry's end, a case's end (§ 21.6: a month
# stamp, never a `days =` variable, which a movement keeps for ever), a Sweep's end, Hold Back's end, the last time
# Recognize and Lift the Ban paid Favor and the last offer of terms (the once-in-N rules), the government's last
# broken pledge to it, a Rally's end and the ban's backlash's end (§ 21.9: untimed modifiers on the movement, removed at
# the quarter when the stamp passes); and whether its ban came in the year after a defeated uprising, so it costs no
# legitimacy (§ 9.2); and, in saves from before #2717 only, whether an AI government's pairing with vanilla's
# suppression (§ 15 step 2, retired) suppressed its movement, so that te_pa_org_ai_unpair lets it go (te_pa_org_ai_supp). A movement that disbands drops its case and Sweep (§ 21.12:
# they close with no verdict, te_pa_org_suspend) and the pairing's mark (its suppression goes with it) before the
# mirror's last write; the rest wait with the record.
ORG_RECORD_STATE: tuple = (
    "te_pa_org_inquiry_until", "te_pa_org_case_end", "te_pa_org_sweep_until", "te_pa_org_hold_until",
    "te_pa_org_recog_fv_month", "te_pa_org_lift_fv_month", "te_pa_org_terms_month", "te_pa_org_broke_month",
    "te_pa_org_rally_until", "te_pa_org_backlash_until", "te_pa_org_ban_free", "te_pa_org_ai_supp",
)
# Read by A1b's country refresh (§ 21.19: Political Violence counts an organization that attacked in the last year, and
# Emergency Measures' case against a deed), written by slice B's verbs: mirrored and moved from the slice that first
# reads them, as ORG_RECORD_READ (the month of its last attack, and of its last deed against civilians).
ORG_RECORD_READ_B: tuple = ("te_pa_org_attack_month", "te_pa_org_deed_month")
# Organizations A2a (the organizations design § 10.3, § 11.1, § 21.8, § 21.15): the Union's turn's and the firms' hooks'
# marks on the record. Month stamps: hardship's easings after a firm's welfare or arbitration and while Keep the Peace
# runs, its strike's end, and the month it has been shut out of power since (the owner's addition of 2026-12-02: the
# lockout's size discount fades with the years; a stamp, so neither the months its record waited for its movement to
# re-form nor a rule-off count as years shut out); and (A2a's review) the month each kind of the firms' hooks last paid
# it Favor (arbitration, Break the Town, a labor case won, Keep the Peace: once in twelve months a kind) and the month
# its window of the violence's Grievance opened (bloodshed and Send Troops: at most three points in it). Not stamps: the
# state its strike is at, the points of that window taken, the rivals' pressure on its open body and its network with
# each one's author, knownness and year's tallies (te_pa_rv_set's, as on a firm), and its campaign money in all and in
# the open (te_pa_campaign_spend's, the firms' shared path).
ORG_RECORD_A2_STAMPS: tuple = (
    "te_pa_org_mild_until", "te_pa_org_peace_until", "te_pa_org_strike_until", "te_pa_org_shut_since",
    *(f"te_pa_org_{k}_fv_month" for k in ("arb", "break", "case", "peace")), "te_pa_org_vgr_month",
)
ORG_RECORD_A2: tuple = (
    *ORG_RECORD_A2_STAMPS, "te_pa_org_strike_at", "te_pa_org_vgr_pts",
    *(f"te_pa_rv_{h}{part}" for h in ("org", "cell") for part in ("", "_by", "_known")),
    *(f"te_pa_rv_{h}_{why}_{end}" for h in ("org", "cell") for why in ("in", "fade") for end in ("acc", "y")),
    "te_pa_campaign_total", "te_pa_campaign_open",
)
# Organizations A2b (the organizations design § 10.2, § 10.4, § 10.8, § 10.3's armed verbs): the petition's, the law
# pledge's, the talks' and the requests' marks on the record (te_pa_org_pt_effects.txt, te_pa_orgv_effects.txt). Month
# stamps: its own wait after a petition refused or stood aside, a pledge's deadline and the month the last was kept,
# the month of its answer to a counter while the talks await it, the last Call Off the Strike (once in twelve months)
# and its last attempt on a life (once in five years). Not stamps: the petition's ask and its law's number, the pledge's
# law's number, and the talks' round, asks, the counters' drops and their unpaid part. A suspend drops the petition's
# and the talks' (te_pa_org_pt_suspend) before the mirror's last write; the rest wait with the record, and a revolution
# that brings it to power drops the fallen government's pledge and wait (te_pa_org_took_power_mark).
ORG_RECORD_A2B_STAMPS: tuple = (
    "te_pa_org_pt_again", "te_pa_org_pl_until", "te_pa_org_pl_kept_month", "te_pa_org_talks_month",
    "te_pa_org_calloff_month", "te_pa_org_assn_month",
    # Back the Groups in Government's year (te_pa_ofv_gov)
    "te_pa_org_gov_month",
    # Not Now and No (the owner, 2026-12-17): how long its put-offs of recognition and of terms are remembered
    # (te_pa_nn_actor)
    "te_pa_putoff_until_org_recog", "te_pa_putoff_until_org_terms",
)
ORG_RECORD_A2B: tuple = (
    *ORG_RECORD_A2B_STAMPS, "te_pa_org_pt_ask", "te_pa_org_pt_law", "te_pa_org_pl_law",
    # Not Now and No: the put-offs' counts (te_pa_nn_actor)
    "te_pa_putoff_org_recog", "te_pa_putoff_org_terms",
    # the law pledge extended once by its journal entry (te_pa_pledge_je_effects.txt; its keeping pays half)
    "te_pa_org_pl_ext",
    # the law in force in the pledged law's group when the pledge was given, a law type (te_pa_gen_od_from)
    "te_pa_org_pl_from",
    "te_pa_org_talks_round", "te_pa_org_talks_a1", "te_pa_org_talks_a2", "te_pa_org_talks_a3",
    "te_pa_org_talks_d1", "te_pa_org_talks_d2", "te_pa_org_talks_pen",
    # its secret campaign money at risk, pounds (§ 21.7; te_pa_org_cm_secret_add, faded at its quarter), and the
    # government's mark on what it asked for and the law it was asked under (te_pa_fv_cm_mark, the firms' own: A2b's
    # review, the scandal at an exposure)
    "te_pa_org_cm_secret", "te_pa_fv_cm_asked", "te_pa_fv_cm_asked_law",
    # Stand Down's and Back This Law's marks: the law being enacted they were asked on (te_pa_fv_enacting_n's number)
    "te_pa_org_down_law", "te_pa_org_back_law",
)
# Organizations (B1, te_pa_orgv_b_effects.txt): its last March (once in three years, § 10.9), the end of Let It March's
# year (te_pa_org_march, untimed with its stamp), the end of the revulsion after it killed a head of state (two years,
# te_pa_org_revulsion) and the end of the year of public anger after an attempt on the head of state or the heir (§
# 10.10; kept past its end: a case opened in it reads it at its verdict). All four are month stamps.
ORG_RECORD_B1: tuple = (
    "te_pa_org_march_month", "te_pa_org_march_until", "te_pa_org_revulsion_until", "te_pa_org_anger_until",
)
# Organizations (slice C, te_pa_orgv_c_effects.txt): the National organization's last Disobedience (once in two years)
# and its Parallel Administration's end (two years), both month stamps (ORG_RECORD_C_STAMPS), and the state that
# administration stands in (a state reference: the quarter drops it once the state is gone or another's, and the
# Sweep and the rule's teardown end the administration there).
ORG_RECORD_C_STAMPS: tuple = ("te_pa_org_disobey_month", "te_pa_org_parallel_until")
ORG_RECORD_C: tuple = (*ORG_RECORD_C_STAMPS, "te_pa_org_parallel_at")
# The fields of ORG_RECORD_STATE that are not month stamps: the free ban's flag and the retired AI pairing's mark.
ORG_RECORD_STATE_FLAGS: tuple = ("te_pa_org_ban_free", "te_pa_org_ai_supp")
# Militancy's terms (§ 8.1), in the order the hover lists them: each a value te_pa_ml_<term>_value
# (common/script_values/te_pa_org_values.txt), written to the record as te_pa_ml_<term> at each quarter and copied to the
# row as te_pa_r_ml_<term>, so the hover adds up to te_pa_mil before its 0-100 clamp.
ORG_MIL_TERMS: tuple = (
    "base", "temper", "voice_ideo", "griev", "lockout", "activism", "loyalty", "friction", "enacting", "repress",
    "outrage", "hardship", "share", "demand", "recog", "burden", "grant", "deal", "favor", "defeat",
    "convict", "warming", "foreign",
)
# An organization's holdings' ceiling terms (the play-test notes' U3), in the order of their lists te_pa_ct_terms_<h>
# in common/scripted_effects/te_pa_strength_effects.txt § Ceiling terms: the strength step writes each on the record
# as te_pa_ct_<h>_<t>, and the row copies it as te_pa_r_ct_<h>_<t>. A term added there is added here
# (test_private_actors_ceiling_terms.py holds the two to each other).
ORG_CEILING_TERMS: dict = {
    "org": ("base", "posture", "protected", "assembly", "censorship", "outlawed", "assoc_free", "assoc_corp",
            "assoc_strike", "assoc_banned", "recog", "pv", "stage", "held", "rivals"),
    "cell": ("base", "posture", "mil", "police", "home", "pv", "stage", "held", "rivals"),
    "arm": ("base", "posture", "mil", "police", "pv", "stage", "held"),
}
# The Reform league's press (slice D): the firms' press holding and its ceiling's terms (te_pa_ct_terms_press), written
# on the organization by the same step as a firm's press takes.
ORG_PRESS_CEILING_TERMS: tuple = ("base", "posture", "protected", "assembly", "censorship", "stake", "pv", "held",
                                  "rivals")
# A local's ceiling terms (te_pa_ct_terms_lc): the open body's ceiling before pressure, which a local shares (the same
# laws, 0 outside the open stages), and the rivals' pressure on that local alone.
LC_CEILING_TERMS: tuple = ("body", "rivals")
# The lasting set: the record fields a turn or quarter does not derive afresh. An unset field is removed from the
# mirror, never copied, and a field the mirror lacks is removed from the record it restores, so the record comes back
# as it was.
MA_MIRROR_FIELDS: tuple = (
    # the colonial hooks: its people's homeland takes in a colony, as its last turn found it (te_pa_orgv_c_colony_read)
    "te_pa_ce_col_people",
    # the marker, the record's kind and the turn's countdown; the month the record was made (never shifted)
    "te_pa_init", "te_pa_kind", "te_pa_turn_in", "te_pa_ma_born",
    # turns taken, its age in quarters
    "te_pa_turns", "te_pa_age_q",
    # the goal held, for its stickiness, and its reason (S5's goals, codes from 301)
    "te_pa_goal", "te_pa_reason", "te_pa_reason_val", "te_pa_reason_good", "te_pa_reason_law",
    # the three currencies, Grievance and the Restrained count, the posture and the player's hand on it, Favor
    "te_pa_funds", "te_pa_conn", "te_pa_stand", "te_pa_griev", "te_pa_restrained_q", "te_pa_posture",
    "te_pa_posture_hand", "te_pa_fv",
    # the month the government last earned or spent Favor with it, for the fade's grace (F3 of the 2026-12-07
    # play-test feedback; a month stamp, MA_MONTH_STAMPS)
    "te_pa_fv_touch",
    *(f"te_pa_{k}_{end}" for k in MA_TALLIES for end in ("acc", "y")),
    # the holdings' strengths (none until S5)
    "te_pa_cartel", "te_pa_reg", "te_pa_press", "te_pa_found", "te_pa_town", "te_pa_lab",
    # the ma_mirror_round_trip self-check's marks (te_pa_ma_suspend): a stamp planted at the suspend, so the stamps'
    # shift is read in game before a module brings a real stamp; the record's Funds and turns as they were; and how
    # many of these fields it held
    "te_pa_ma_sc_month", "te_pa_ma_sc_funds", "te_pa_ma_sc_turns", "te_pa_ma_sc_n",
    # organizations (A1a): ORG_RECORD_LASTING below, and the stamps A1a's terms read that A1b's actions write
    *ORG_RECORD_LASTING, *ORG_RECORD_READ,
    # the privileges spec: an organization's own grants, and their flags
    *ORG_RECORD_PV, *ORG_RECORD_PV_FLAGS,
    # organizations (A1b): the state's actions' and the requests' marks, and the two stamps of slice B's it reads
    *ORG_RECORD_STATE, *ORG_RECORD_READ_B,
    # organizations (A2a): the Union's turn's and the firms' hooks' marks
    *ORG_RECORD_A2,
    # organizations (A2b): the petition's, the pledge's, the talks' and the requests' marks
    *ORG_RECORD_A2B,
    # organizations (B1): the March's and the regicide's stamps
    *ORG_RECORD_B1,
    # organizations (slice C): the National organization's Disobedience's and Parallel Administration's
    *ORG_RECORD_C,
    # organizations (slice D): the month a Reform league's closed press may be seeded again (a month stamp)
    "te_pa_press_again",
    # the standing orders' exemption the government set on its page (playtest notes P6, the second step), so it waits
    # with a disbanded organization and passes to a revolution's winner
    "te_pa_ord_exempt",
    # foreign backing (private_actors.md § Foreign Backing): the month until which it counts as foreign-backed, ten
    # years from its backing's exposure (a month stamp)
    "te_pa_fb_marked",
    "te_pa_ob_barred",
)
# The month stamps among the lasting set: each moves on by the months the record waited, at its attach (the months
# since the mirror was written) and at the rule's return (te_pa_off_gap, te_pa_resume's movement walk), so a wait or a
# deadline holds as if no time passed (the owner's rule for game rules: off pauses, on resumes). te_pa_ma_born is not
# one: it is never shifted. No shared module a movement actor reaches keeps a stamp on it yet; the round trip's own
# stamp is the one entry until S5 brings a module's.
MA_MONTH_STAMPS: tuple = (
    "te_pa_ma_sc_month",
    # Favor's grace (F3 of the 2026-12-07 play-test feedback): the month Favor was last earned or spent
    "te_pa_fv_touch",
    # organizations (A1a): the stage's month (a stage is held a year before it falls), the defeat's and the year after
    # it; and the stamps A1a's terms and ceilings compare with the month that A1b's actions write (an amnesty's
    # pledge's end, a conviction's month, the months a network and a wing were exposed)
    # (test_private_actors_resume.py holds the list to names some te_pa_ file stamps).
    "te_pa_stage_month", "te_pa_org_defeat_month", "te_pa_org_free_ban_until",
    "te_pa_org_deal_until", "te_pa_org_convict_month", "te_pa_org_cell_known", "te_pa_org_arm_known",
    "te_pa_org_rebel_month",
    # organizations (A1b): the stamps its slice writes, the ban's, recognition's, a lost case's immunity and the last
    # harm's month (a broken pledge's outrage) among them, and every one of ORG_RECORD_STATE but its two flags
    "te_pa_org_banned", "te_pa_org_recog", "te_pa_org_immune_until", "te_pa_org_outrage_month",
    *(f for f in ORG_RECORD_STATE if f not in ORG_RECORD_STATE_FLAGS), *ORG_RECORD_READ_B,
    # organizations (A2a): hardship's easings, its strike's end, and the month it has been shut out since
    *ORG_RECORD_A2_STAMPS,
    # organizations (A2b): its petition's wait, a pledge's deadline and keeping, the talks' answer, Call Off the
    # Strike's and Assassinate's once-in-N
    *ORG_RECORD_A2B_STAMPS,
    # organizations (B1): the March's month and its year's end, the revulsion's end and the public anger's
    *ORG_RECORD_B1,
    # organizations (slice C): the last Disobedience's month and the Parallel Administration's end
    *ORG_RECORD_C_STAMPS,
    # organizations (slice D): its closed press's wait
    "te_pa_press_again",
    # the privileges spec: each of its grants' months, so tenure pauses while it waits
    *ORG_RECORD_PV,
    # foreign backing: the mark's end
    "te_pa_fb_marked",
    "te_pa_ob_barred",
)
# Phase 3's Criminal Network's privileges (step 4a; PV_GRANTS kind "crim"), in their order: Informal Truce, Protected
# Smuggling Corridor, Informant Network, Political Machine Deal, Tolerated Vice Districts, Leniency for Cooperation,
# Hired Muscle, Deniable Asset. Its ledger: 884 + i granted, 892 + i revoked, 900 + i exposed.
CRIM_PRIVILEGES: tuple = ("trc", "cor", "inf", "mch", "vic", "len", "mus", "dna")
# its liabilities (step 4b), imposed only: each its month, no Favor month
CRIM_LIABILITIES: tuple = ("stf", "afo", "wit", "mcr", "aml", "cus", "csp", "acc")
# The container host (Phase 1 of docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md;
# private_actors.md § The Container Host): the month stamps a container actor's type keeps of its own, beyond the shared
# modules' (MA_MONTH_STAMPS, which te_pa_ca_resume moves on a container actor too). The generated
# te_pa_gen_ca_stamps_shift moves them at the rule's return; a container actor waits for no host, so the resume is the
# one place they move. Every stamp of a container grant (PvGrant kind "ca") belongs here, as an organization's belong to
# MA_MONTH_STAMPS. Phase 2's and Phase 3's types add theirs. Phase 2's Regional Blocs (slice c2, te_rb_triggers.txt):
# a bloc's Non-Compliance, fiscal compact and last audit.
CA_MONTH_STAMPS: tuple = ("te_pa_rb_mr_m", "te_pa_rb_fc_m", "te_pa_rb_audit_m", "te_pa_rb_pvai_m",
                          # a bloc's grants (PV_GRANTS kind "bloc"): each its month and its Favor's month
                          *(f"te_pa_pv_{g}{s}" for g in ("fis", "blk", "rco", "veto", "lpc", "hrc", "sez", "min")
                            for s in ("", "_fv_month")),
                          # its liabilities (slice c3b; eight a side 2026-12-11), imposed only, so no mode and no Favor
                          # month
                          *(f"te_pa_pv_{g}" for g in ("icp", "rcl", "cgr", "rcv", "rap", "apg", "gfd", "ufm")),
                          # its last demand for a permanent fiscal settlement while Entitled (slice c3c)
                          "te_pa_rb_ent_m",
                          # Phase 3's Criminal Network (step 4a): its privileges, each its month and its Favor's month,
                          # and an AI government's last grant to it
                          *(f"te_pa_pv_{g}{s}" for g in CRIM_PRIVILEGES for s in ("", "_fv_month")),
                          "te_pa_crim_pvai_m",
                          # its liabilities' months (step 4b, imposed only)
                          *(f"te_pa_pv_{g}" for g in CRIM_LIABILITIES),
                          # its last demand for a permanent truce while Entitled (step 4c)
                          "te_pa_crim_ent_m")
# (its own waits from steps 3a and 3b, te_crim_*, are moved by te_crim_resume, which te_pa_ca_resume calls)
# The fields a turn, a quarter or a sync writes afresh before any reader needs them, so the mirror leaves them out:
# the turn's readings (§ 7.2), the row and its Funds bar, the quarter's own income and Standing's anchor in force, a
# spend's sum and whether it was made (te_pa_spend_funds leaves both for its caller, so neither is a temporary), and the
# strength module's stage, budgets and each holding's price and trend. A holding's ceiling, upkeep, state and starting
# strength (te_pa_<h>_ceil, _upk, _st, _q0) join when a movement actor holds one (S5): its path does not write them yet.
# The voice (te_pa_exec) is here, not mirrored (the chassis S4's review): a character reference that waited in the mirror
# for years came back naming someone long dead. So te_pa_ma_attach drops it, and a record new or restored has no voice
# and temperaments of 0 until its first turn. A new voice writes no ledger line (344 is kept reserved: the soak of
# 2026-12-02 found its lines crowding the firms' out of the ledger's 20), so no last voice is kept to compare with.
MA_DERIVED_FIELDS: tuple = (
    # the colonial hooks' side and share of the Colonial Empire's bar, written at every quarter (te_pa_ce_org_add)
    "te_pa_ce_term", "te_pa_ce_side",
    # the Year in Brief (te_pa_brief_effects.txt): an author's part of each kind this period, and the period it was
    # listed in; dropped and begun afresh at its first deed of each period (te_pa_brief_add), so nothing needs keeping
    "te_pa_br_seen", "te_pa_br_ord",
    *(f"te_pa_br_{k}_a" for k in ("attack", "kill", "fight", "tax", "strike", "boycott", "rob", "pol", "defy", "nuke", "un", "sanct", "plot", "fb")),
    "te_pa_cond", "te_pa_ma_sup_last", "te_pa_cycle", "te_pa_ma_ig", "te_pa_ig_gov", "te_pa_ig_marginal",
    "te_pa_exec",
    "te_pa_bold_t", "te_pa_force", "te_pa_patern", "te_pa_attach", "te_pa_seat", "te_pa_seat_fallback",
    "te_pa_funds_fill", "te_pa_row", "te_pa_stand_anchor_now", "te_pa_ret_q", "te_pa_spent", "te_pa_spend_amt",
    "te_pa_st_budget", "te_pa_st_conn_budget", "te_pa_st_bought_q", "te_pa_st_reserve", "te_pa_st_conn_reserve",
    "te_pa_st_s", "te_pa_st_ceil", "te_pa_st_amt", "te_pa_st_pay",
    *(f"te_pa_{h}_{part}" for h in ("cartel", "reg", "press", "found", "town", "lab") for part in ("price", "dy")),
    # organizations (A1a): militancy and each of its terms (te_pa_ml_<term>, ORG_MIL_TERMS), written at each quarter;
    # its holdings' ceiling, upkeep, state, price, starting strength and trend (the strength module's step and trend,
    # at each quarter)
    "te_pa_mil", *(f"te_pa_ml_{t}" for t in ORG_MIL_TERMS),
    # the movement link (2026-12-17): its mobilization's term and its drive's rung, placed afresh at each quarter
    # (te_pa_org_link_quarter; dropped at its suspend, so a re-formed movement reads its activism without them)
    "te_pa_org_mob_m", "te_pa_org_drive_m",
    *(f"te_pa_{h}_{part}" for h in ("org", "cell", "arm") for part in ("ceil", "upk", "st", "price", "q0", "dy")),
    # the play-test notes' U3: its holdings' ceiling terms, written with the ceiling by the strength step at each
    # quarter (ORG_CEILING_TERMS)
    *(f"te_pa_ct_{h}_{t}" for h, terms in ORG_CEILING_TERMS.items() for t in terms),
    # organizations (slice D): the Reform league's press, its ceiling, upkeep, state and starting strength (its price and
    # trend are above, with the firms' holdings'), and its ceiling's terms
    *(f"te_pa_press_{part}" for part in ("ceil", "upk", "st", "q0")),
    *(f"te_pa_ct_press_{t}" for t in ORG_PRESS_CEILING_TERMS),
    # organizations (A2a): its goals' pressure, weight, score and chance this turn (te_pa_score_one's, for its goals,
    # § 10.6; slice C's Autonomy among them), and a campaign's staging, the firms' shared spender's (its sum wanted, open and secret parts, paid, units
    # and momentum; and its open money since its last turn, dropped at each turn, Donation Limits' year)
    *(f"te_pa_{k}_o_{g}" for k in ("p", "w", "s", "n")
      for g in ("demand", "recog", "growth", "resist", "power", "share", "auton", "defend")),
    "te_pa_cm_want", "te_pa_cm_open", "te_pa_cm_hidden", "te_pa_cm_paid", "te_pa_cm_units", "te_pa_cm_mom",
    "te_pa_cm_open_year",
    # pa7: the spend's parts, which te_pa_cm_pick writes afresh for every spender (an organization's one part, share 1,
    # why 16) and its ledger line's second and third groups' numbers (te_pa_cm_line_n, 0 with none)
    "te_pa_cm_sh", "te_pa_cm_sh2", "te_pa_cm_sh3", "te_pa_cm_why", "te_pa_cm_why2", "te_pa_cm_why3", "te_pa_cm_nl",
    "te_pa_cm_n2", "te_pa_cm_n3",
    # organizations (A2b): its Demand's number in ORG_DEMAND_LAWS, written at each turn (te_pa_orgv_turn)
    "te_pa_org_demand",
    # organizations' locals (holding requests step 4, te_pa_lc_effects.txt): the loaded local's strength and the
    # strength module's figures and ceiling terms, written by the load and the step of each local in the quarter's
    # walk, saved onto its state and removed after each (te_pa_lc_unload); its count of locals, its cap and their
    # upkeep's sum, written at each quarter's walk, a local's end and the fall (te_pa_lc_count_of: the span, the page's
    # head and the reserve read them)
    "te_pa_lc", *(f"te_pa_lc_{part}" for part in ("ceil", "upk", "st", "price", "q0", "dy", "rv", "mult")),
    *(f"te_pa_ct_lc_{t}" for t in LC_CEILING_TERMS), "te_pa_lc_n", "te_pa_lc_open_n", "te_pa_lc_cap", "te_pa_lc_upk_sum",
    # and, written afresh at each of its verbs' picks and dropped at the pick's clear, the strength of its own local where
    # the verb lands (te_pa_lc_stage_at, te_pa_orgv_pick_clear); written by a strikebreaking hook's press on a local and
    # removed by the same hook (te_pa_lc_sb_press, te_pa_orgv_sb_hit): that a local took it, and the step left for the
    # open body (the review's L2)
    "te_pa_lc_at_str", "te_pa_lc_sb_done", "te_pa_lc_sb_rest",
    # organizations (C, § 14): its identity slot, 1 to ORG_SLOT_N, found from its own people at every attach
    # (te_pa_gen_ma_slot_find) and set by the quarter's ranking when it takes one (te_pa_org_slot_take); the mirror is
    # the slot's, so the field is never mirrored; and a movement's count of the quarter's readings that it beat a slot
    # by both margins (te_pa_org_slot_challenge), on a movement with no record, dropped at a reading it fails and when it
    # takes a slot
    "te_pa_org_slot", "te_pa_mv_slot_chal_n",
    # the privileges spec (package 4): the media pair's rung and Rally's, each written where its modifier is applied
    # (te_pa_pv_media_apply, te_pa_orgv_rally_apply) and dropped where it goes; a movement restored without the
    # modifier has it applied again at its quarter before anything reads the rung (the card; a save's reading by hand)
    "te_pa_pv_media_m", "te_pa_org_rally_m",
    # the movement page's Political Ties (the owner, 2026-12-08: "Movements should probably get a political ties and
    # patronage section to match firms"): what its open money gave each group (te_pa_pu_<group>, one an interest group
    # type, the firms' name; "*" classes every group's), added at each patronage spend and faded at the country's
    # quarter, and its last patronage spend's group, share and marks (te_pa_cmx_a, _sh_a, _why_a, written afresh at
    # each). Not mirrored: the tally fades on its country while a record waits, so te_pa_ma_suspend drops all four and
    # a re-formed organization starts with none (its patronage stays in its country's te_pa_pom_<group>)
    "te_pa_pu_ig_*", "te_pa_cmx_a", "te_pa_cmx_sh_a", "te_pa_cmx_why_a",
    # foreign backing (§ Foreign Backing): the backer, its multiplier and month, written each month by the operation
    # abroad (te_pa_fb_op_month), and the year's Funds and whether its government knows, kept while the backing is
    # current and dropped when it lapses (te_pa_fb_quarter); a re-formed organization starts unbacked, and the
    # operation names it again at its next month
    "te_pa_fb_by", "te_pa_fb_mult", "te_pa_fb_month", "te_pa_fb_year", "te_pa_fb_known",
    # PR 2: an Undermine a Foreign Organization operation's record, written and dropped the same way
    "te_pa_ub_by", "te_pa_ub_mult", "te_pa_ub_month", "te_pa_ub_year", "te_pa_ub_known",
    # PR 3: the cultural hegemon's open backing, read afresh at each quarter (te_pa_fb_quarter)
    "te_pa_ob_by", "te_pa_ob_year",
)
# Temporaries the definition that writes one removes before it ends (test_pa_actor_reach.py checks the removal is
# in the same definition).
MA_STAGED_FIELDS: tuple = (
    "te_pa_conn_new", "te_pa_fv_new", "te_pa_inc_amt", "te_pa_st_q0",
    # Favor's grace (F3 of the 2026-12-07 play-test feedback): the privileges' drift, which doesn't restart it (te_pa_fv_turn)
    "te_pa_fv_quiet",
    # organizations (A1a): the stage a change moves from and to, its reason and its ledger line's code, while
    # te_pa_org_stage_set runs
    "te_pa_org_from", "te_pa_org_to", "te_pa_org_why", "te_pa_org_verb",
    # organizations (A1b): a verdict's outcome while te_pa_osa_case_verdict runs, a Sweep's cut while te_pa_osa_cut runs,
    # and the firms' Standing step te_pa_stand_set's new value, which an acquittal's Standing reaches on a movement
    "te_pa_org_won", "te_pa_org_cut", "te_pa_stand_new",
    # and the click-only marker of a stage change or a Sweep's cut from a button (te_pa_osa_stage_click, te_pa_osa_sweep)
    "te_pa_osa_click",
    # organizations (A2a): a verb's step, a strike's points and multiplier while its verb runs, and the rivals' writer's
    # stage (te_pa_rv_set's old and new pressure), which a firm's strikebreaking reaches on the Union's holdings
    "te_pa_orgv_step", "te_pa_orgv_pts", "te_pa_orgv_mult", "te_pa_rv_old", "te_pa_rv_new",
    # pa7: a campaign spend's part while it is booked (te_pa_cm_pat_part, te_pa_cm_cmp_part, te_pa_pat_part_one,
    # te_pa_pom_add_one)
    "te_pa_cm_part", "te_pa_cm_part_mom", "te_pa_cm_part_paid", "te_pa_cm_part_units",
    # organizations (A2b): the shared requests' spends at the government's request (te_pa_ofv_back_spend, te_pa_ofv_gov):
    # the law at stake and its sign, where the money goes (the law's side or the government's), and their click-only
    # marker
    "te_pa_stake_law", "te_pa_stake_trade", "te_pa_stake_sign", "te_pa_cm_lawside", "te_pa_cm_gov", "te_pa_ofv_click",
    # and its secret part's reclassing in its Funds' tallies (te_pa_spend_reclass), now an organization's too (§ 21.7)
    "te_pa_reclass_amt",
    # organizations' locals (holding requests step 4): buying's N a local while te_pa_lc_buy's walk runs; a
    # strikebreaking's knownness while te_pa_lc_sb_press presses a local (the review's L2); the Ban's click-only marker
    # of the fall (te_pa_lc_fall_click, the review's F1)
    "te_pa_lc_buy_n", "te_pa_lc_sb_known", "te_pa_lc_click",
    # organizations (C): the challenger's own mark while the org_slots_largest self-check counts the other movements
    # that beat the slot (te_pa_org_selfcheck_slots_largest_arm)
    "te_pa_mv_slot_sc",
    # Public Funding (2026-12-09): the quarter's credit while te_pa_pv_fund_settle pays it
    "te_pa_pv_fund_credit",
)

# ---------------------------------------------------------------------------
# Organizations that represent movements (docs/superpowers/specs/2026-12-01-pa-organizations-design.md, slice A1a)
# ---------------------------------------------------------------------------
# A hosted movement of a type the organizations' logic runs for (ORG_BUILT) is represented by an organization: its
# movement actor's record, with an archetype, a militancy and a stage of four, and holdings (§ 6). The tables below are
# the design's § 7 and § 8 as data; the generator writes them as script (te_pa_gen_org_*), and test_gen_private_actors.py
# holds them to the movement types it knows (every type mapped, every exception with its reason, no type mapped by
# accident: § 18 A1's tests).

# The archetypes (§ 7.2) and their numbers in script (te_pa_gen_org_arch; 0 for a type with no organization).
ORG_ARCHETYPE_N = {"union": 1, "vanguard": 2, "national": 3, "reform": 4}
# The flavors of the Vanguard or paramilitary (§ 7.2) and their numbers in script (te_pa_gen_org_flavor; 0 for an
# archetype's unflavored kind). Slice E's pan-religious type adds the National organization's second flavor, "faith"
# (§ 7.5): its states are those where its faith is 10% (te_pa_orgv_c_has_tgt), and its Attack reaches a foreign
# concession in the state struck (te_pa_orgv_hit_state). The plain National organization stays flavor 0.
ORG_FLAVOR_N = {"vanguard": 1, "paramilitary": 2, "legitimist": 3, "faith": 4}


@dataclass(frozen=True)
class OrgFlavor:
    """A flavor's data columns (§ 7.2): the stage its cells open at (te_pa_gen_org_cell_from), the stage its armed wing
    opens at (te_pa_gen_org_arm_from), whether that wing marches in the open (not secret: te_pa_gen_org_arm_open), and
    whom it strikes beyond the state (slice B's verbs read it; recorded here for them)."""
    cell_from: int
    arm_from: int
    arm_open: bool
    strikes: str


# The archetypes with no flavor take ORG_FLAVOR_DEFAULT: cells from Underground, an armed wing from Armed, secret.
ORG_FLAVOR_DEFAULT = OrgFlavor(cell_from=3, arm_from=4, arm_open=False, strikes="the state")
ORG_FLAVOR = {
    "vanguard": OrgFlavor(cell_from=2, arm_from=4, arm_open=False, strikes="firms' holdings, infrastructure"),
    "paramilitary": OrgFlavor(cell_from=3, arm_from=2, arm_open=True,
                              strikes="the Union and the left's organizations, their leaders"),
    "legitimist": OrgFlavor(cell_from=3, arm_from=4, arm_open=False, strikes="the state's presence"),
    # the National organization's default columns; whom it strikes beyond the state, foreign firms' holdings in its
    # states, which are their concessions there (a firm's own works, seat and towns are in its own country's states)
    "faith": OrgFlavor(cell_from=3, arm_from=4, arm_open=False, strikes="the state's presence, foreign concessions"),
}

# The mapping's rule (§ 7.1), as data the generator reads. Step 4's ideology sets: the type's own ideology key
# (game/common/political_movements/*.txt), never its character ideologies (§ 7.1's last paragraph).
ORG_RULE_REVOLUTIONARY = ("ideology_socialist_movement", "ideology_communist_movement", "ideology_anarchist_movement",
                          "ideology_nihilist_movement")
ORG_RULE_RIGHT = ("ideology_fascist_movement", "ideology_anti_communist_movement", "ideology_reactionary_movement",
                  "ideology_pro_slavery_movement")
# Slice E (§ 7.5): a religious type whose ideology is a faith's cause across borders is the National organization's Faith
# flavor; every other religious type not of the state church is the plain National organization.
ORG_RULE_FAITH = ("ideology_pan_religious_movement",)

# Every movement type the generator knows, with its archetype and flavor (None for an archetype with none), or None for
# a type with no organization. test_gen_private_actors.py holds it to gen_private_actors.org_archetype_by_rule: a type
# whose mapping differs from the rule's must be in ORG_ARCHETYPE_EXCEPTIONS with its reason, and one there must differ.
ORG_ARCHETYPE: dict = {
    "movement_labor": ("union", None),
    # Vanguard or paramilitary, flavor Vanguard (left)
    "movement_socialist": ("vanguard", "vanguard"),
    "movement_communist": ("vanguard", "vanguard"),
    "movement_anarchist": ("vanguard", "vanguard"),
    "movement_nihilist": ("vanguard", "vanguard"),
    # flavor Paramilitary (right); the cultural majority's the Supremacist (§ 7.3, the owner's § 26 answer 3)
    "movement_fascist": ("vanguard", "paramilitary"),
    "movement_anti_communist": ("vanguard", "paramilitary"),
    "movement_reactionary": ("vanguard", "paramilitary"),
    "movement_pro_slavery": ("vanguard", "paramilitary"),
    "movement_cultural_majority": ("vanguard", "paramilitary"),
    # flavor Legitimist (dynastic: the exceptions below)
    "movement_royalist_absolutist": ("vanguard", "legitimist"),
    "movement_legitimist": ("vanguard", "legitimist"),
    "movement_orleanist": ("vanguard", "legitimist"),
    "movement_bonapartist": ("vanguard", "legitimist"),
    "movement_carlist": ("vanguard", "legitimist"),
    "movement_miguelist": ("vanguard", "legitimist"),
    "movement_tokugawa_loyalist": ("vanguard", "legitimist"),
    "movement_meiji_restorationist": ("vanguard", "legitimist"),
    # National organization
    "movement_cultural_minority": ("national", None),
    "movement_slave_revolt": ("national", None),
    "movement_religious_minority": ("national", None),
    "movement_muslim_nationalist": ("national", None),
    "movement_hindu_nationalist": ("national", None),
    "movement_india_pan_national": ("national", None),
    "movement_german_national": ("national", None),
    "movement_italian_national": ("national", None),
    "movement_yugoslav_national": ("national", None),
    "movement_dominican_national": ("national", None),
    "movement_cossack": ("national", None),
    # National organization, flavor Faith (slice E, § 7.5)
    "movement_pan_religious": ("national", "faith"),
    # Reform league
    "movement_anti_slavery": ("reform", None),
    "movement_royalist_constitutional": ("reform", None),
    "movement_liberal": ("reform", None),
    "movement_radical": ("reform", None),
    "movement_positivist": ("reform", None),
    "movement_utilitarian": ("reform", None),
    "movement_land_reform": ("reform", None),
    "movement_feminist": ("reform", None),
    "movement_modernizer": ("reform", None),
    "movement_corporatist": ("reform", None),
    "movement_minority_rights": ("reform", None),
    "movement_environmental": ("reform", None),
    "movement_civil_rights": ("reform", None),
    "movement_anti_war": ("reform", None),
    "movement_transhumanist": ("reform", None),
    # The Technocratic Movement (2026-12-04): the default rule's Reform league, at the positivists' base
    "movement_technocratic": ("reform", None),
    # The Corpocratic Movement (2026-12-24): the default rule's Reform league, at the positivists' base too
    "movement_corpocratic": ("reform", None),
    # none: the state church, whose body is the Devout interest group (§ 7.3)
    "movement_religious_majority": None,
}
_DYNASTIC = ("Each is a cause to restore a house or a form of rule, not a reform the law can grant in parts; its history "
             "runs from royalist circles to conspiracies to armed bands in the countryside (the Carlist wars, the "
             "Bonapartist plots, the shishi of the restoration). Its organization strikes the state, not civilians, and "
             "not firms (§ 7.3).")
ORG_ARCHETYPE_EXCEPTIONS = {
    "movement_royalist_absolutist": _DYNASTIC,
    "movement_legitimist": _DYNASTIC,
    "movement_orleanist": _DYNASTIC,
    "movement_bonapartist": _DYNASTIC,
    "movement_carlist": _DYNASTIC,
    "movement_miguelist": _DYNASTIC,
    "movement_tokugawa_loyalist": _DYNASTIC,
    "movement_meiji_restorationist": _DYNASTIC,
    "movement_cossack": ("A host's autonomy and its estate's privileges, with a secession of its own in vanilla where no "
                         "primary culture is East Slavic or Cossack: a people's cause, so a National organization, one a "
                         "country (§ 7.3)."),
}
# Kept on the default rule on purpose (§ 7.3, "noted"): the test treats them as the rule's.
ORG_ARCHETYPE_NOTED = {
    "movement_royalist_constitutional": "A constitutional monarchy is a law, pursued as one: a Reform league.",
    "movement_corporatist": ("A corporate state is a constitutional program, and the paramilitary road is the fascist "
                             "type's: a Reform league."),
}

# The base militancy by type (§ 8.1, the owner's change of 2026-12-01: "perhaps different ideologies get a minor boost
# to militancy, so vanguardist or fascists are more likely to be militant, all else equal, versus socialists?"), within
# 10 points of the flavor's one figure before (ORG_BASE_WAS), each archetype's order the design's, held by a test. The
# pan-religious type of slice E takes 17, within 10 of the National organization's 15, which its Faith flavor shares.
ORG_BASE_WAS = {("union", None): 10, ("vanguard", "vanguard"): 30, ("vanguard", "paramilitary"): 25,
                ("vanguard", "legitimist"): 20, ("national", None): 15, ("national", "faith"): 15,
                ("reform", None): 5}
ORG_BASE = {
    "movement_labor": 10,
    "movement_nihilist": 34, "movement_anarchist": 32, "movement_communist": 30, "movement_socialist": 22,
    "movement_fascist": 30, "movement_cultural_majority": 27, "movement_pro_slavery": 25, "movement_reactionary": 20,
    "movement_anti_communist": 20,
    "movement_carlist": 25, "movement_meiji_restorationist": 23, "movement_tokugawa_loyalist": 23,
    "movement_miguelist": 22, "movement_bonapartist": 20, "movement_royalist_absolutist": 18,
    "movement_legitimist": 18, "movement_orleanist": 15,
    "movement_slave_revolt": 22, "movement_yugoslav_national": 17, "movement_cultural_minority": 15,
    "movement_dominican_national": 15, "movement_cossack": 15, "movement_hindu_nationalist": 15,
    "movement_muslim_nationalist": 15, "movement_italian_national": 14, "movement_india_pan_national": 12,
    "movement_german_national": 10, "movement_religious_minority": 10,
    "movement_pan_religious": 17,
    "movement_land_reform": 9, "movement_anti_slavery": 8, "movement_radical": 8, "movement_corporatist": 7,
    "movement_feminist": 6, "movement_modernizer": 5, "movement_minority_rights": 5, "movement_civil_rights": 5,
    "movement_environmental": 5, "movement_liberal": 4, "movement_royalist_constitutional": 3, "movement_positivist": 3,
    "movement_transhumanist": 3, "movement_utilitarian": 3, "movement_anti_war": 0,
    "movement_technocratic": 3, "movement_corpocratic": 3,
}

# The voice's ideology (§ 8.1, the owner's change): a small signed term of its own, the character ideology of the voice
# (game/common/ideologies/01_character_ideologies.txt and the mod's); every ideology not listed reads 0. A voice holds one
# ideology; the generated value tests the largest in size first, so one with two would read the larger.
ORG_VOICE_IDEOLOGY = {
    "ideology_vanguardist": 5, "ideology_anarchist": 5, "ideology_nihilist": 5, "ideology_fascist": 5,
    "ideology_communist_leader": 3, "ideology_ethno_nationalist": 3, "ideology_jingoist_leader": 3,
    "ideology_integralist": 3, "ideology_despotic_utopian": 3, "ideology_anti_colonialist_leader": 3,
    "ideology_authoritarian": 2, "ideology_slaver": 2, "ideology_shojoi": 2, "ideology_carlist": 2,
    "ideology_carlist_2": 2,
    "ideology_liberal_leader": -2, "ideology_market_liberal": -2, "ideology_utilitarian_leader": -2,
    "ideology_royalist": -2, "ideology_humanitarian_royalist": -2,
    "ideology_moderate": -3, "ideology_reformer": -3, "ideology_humanitarian": -3,
    "ideology_pacifist": -5,
}

# The lines by archetype and flavor (§ 8.3): militancy at which it reaches Militant, Underground and Armed.
ORG_LINES = {
    ("union", None): (30, 55, 80),
    ("vanguard", "vanguard"): (25, 45, 70),
    ("vanguard", "paramilitary"): (25, 50, 70),
    ("vanguard", "legitimist"): (30, 50, 75),
    ("national", None): (30, 55, 75),
    ("national", "faith"): (30, 55, 75),
    ("reform", None): (35, 60, 85),
}

# The types whose organization carries violence against civilians at Armed (§ 13.3; the owner's of 2026-12-01: the
# Paramilitary flavor's types whose program is a hierarchy of peoples). Slice B builds the verb; the column is here.
ORG_CIVILIAN_VIOLENCE = ("movement_fascist", "movement_pro_slavery", "movement_cultural_majority")
# The types whose organization may, rarely, strike the ruler or the heir (§ 10.10, the owner's of 2026-12-01: "I might
# include that but rarely, and suppressed strongly by police and intelligence laws"): the anarchists and nihilists, the
# Legitimist flavor, every National organization. Slices B and C build it; the column is here.
ORG_REGICIDE = (
    "movement_anarchist", "movement_nihilist",
    "movement_royalist_absolutist", "movement_legitimist", "movement_orleanist", "movement_bonapartist",
    "movement_carlist", "movement_miguelist", "movement_tokugawa_loyalist", "movement_meiji_restorationist",
    "movement_cultural_minority", "movement_slave_revolt", "movement_religious_minority",
    "movement_muslim_nationalist", "movement_hindu_nationalist", "movement_india_pan_national",
    "movement_german_national", "movement_italian_national", "movement_yugoslav_national",
    "movement_dominican_national", "movement_cossack",
    "movement_pan_religious",
)

# The types the organizations' logic runs for (§ 21.3: te_pa_gen_org_built), a slice at a time: A the Union; B the
# Vanguard or paramilitary's 17 (B1's sixteen, ORG_VANGUARD_B1; B2's the cultural majority's, ORG_VANGUARD_B2); C the National
# organization's 11 (ORG_NATIONAL_C); D the Reform league's 16 (ORG_REFORM_D); E the pan-religious type (ORG_FAITH_E,
# the National organization's Faith flavor). A type hosted
# outside it (under the debug switch every hostable type is hosted) is a bare movement actor: no militancy, stage,
# holding or name.
ORG_BUILT: tuple = ("movement_labor", *ORG_VANGUARD_B1, *ORG_VANGUARD_B2, *ORG_NATIONAL_C, *ORG_REFORM_D,
                   *ORG_FAITH_E)
# The hosting guard (§ 21.3), in place of the firms' movement-money list (MOVEMENT_MONEY_EXCLUDED, which stays the firms'
# list, so firms never fund the supremacist movement): a type never hosted, in play or in debug. The state church's
# movement has no organization (§ 7.3).
MA_NEVER_HOSTED: tuple = ("movement_religious_majority",)
# Types not hosted yet, each with the slice that hosts it (the type's key, the reason). Empty since slice B2, which hosts
# the cultural majority's organization, the identity bar's hardest case, once the identity audit had merged (§ 7.3). The
# types a country can hold more than one movement of (a culture or a religion picked for each: Plan.ma_keyed) are not
# hosted by type at all: since slice C they are hosted through the identity slots (§ 14, ORG_SLOT_N).
MA_HOST_WAITS: dict = {}


@dataclass(frozen=True)
class OrgNamePart:
    """A name's part (§ 12.3, § 21.13), one of an append-only list: its number is its place from 1 (te_pa_org_name,
    te_pa_org_wing hold it), so a reordered or remapped type renames nothing. ``template``: "adj" ([Adj] <part>),
    "adj_short" ([Adj] <short> <part>), "short" (<short> <part>) or "who" ([Who] <part>, slice C). ``wing``: an armed
    wing's part (te_pa_org_wing) rather than the organization's. ``from_year``, ``to_year``: the years it can be drawn
    in (0: no bound)."""
    text: str
    archetype: str
    flavor: str | None
    template: str
    wing: bool = False
    from_year: int = 0
    to_year: int = 0


# Append only (test_pa_org.MovementNumberTest holds the first 45 to their places): each movement type's number,
# te_pa_gen_mv_n, is its place here, from 1. A saved ledger line and the readings store a movement by that number, so
# a type added in the middle would rename every saved line of the types after it. The first 45 are the types on
# 2026-12-04 in key order, as numbered before this list. A type the data holds and this list does not is numbered
# after these, in key order (gen_private_actors.movement_order); add it at the end here to fix its number.
MOVEMENT_NUMBER_ORDER: tuple = (
    "movement_anarchist",  # 1
    "movement_anti_communist",  # 2
    "movement_anti_slavery",  # 3
    "movement_anti_war",  # 4
    "movement_bonapartist",  # 5
    "movement_carlist",  # 6
    "movement_civil_rights",  # 7
    "movement_communist",  # 8
    "movement_corporatist",  # 9
    "movement_cossack",  # 10
    "movement_cultural_majority",  # 11
    "movement_cultural_minority",  # 12
    "movement_dominican_national",  # 13
    "movement_environmental",  # 14
    "movement_fascist",  # 15
    "movement_feminist",  # 16
    "movement_german_national",  # 17
    "movement_hindu_nationalist",  # 18
    "movement_india_pan_national",  # 19
    "movement_italian_national",  # 20
    "movement_labor",  # 21
    "movement_land_reform",  # 22
    "movement_legitimist",  # 23
    "movement_liberal",  # 24
    "movement_meiji_restorationist",  # 25
    "movement_miguelist",  # 26
    "movement_minority_rights",  # 27
    "movement_modernizer",  # 28
    "movement_muslim_nationalist",  # 29
    "movement_nihilist",  # 30
    "movement_orleanist",  # 31
    "movement_positivist",  # 32
    "movement_pro_slavery",  # 33
    "movement_radical",  # 34
    "movement_reactionary",  # 35
    "movement_religious_majority",  # 36
    "movement_religious_minority",  # 37
    "movement_royalist_absolutist",  # 38
    "movement_royalist_constitutional",  # 39
    "movement_slave_revolt",  # 40
    "movement_socialist",  # 41
    "movement_tokugawa_loyalist",  # 42
    "movement_transhumanist",  # 43
    "movement_utilitarian",  # 44
    "movement_yugoslav_national",  # 45
    "movement_technocratic",  # 46, 2026-12-04
    "movement_pan_religious",  # 47, 2026-12-09 (slice E)
    "movement_corpocratic",  # 48, 2026-12-24
)


# Append only (a test holds the first entries' texts to their places). The parts that misread are left out (§ 12.3);
# the deny list (scripts/generators/data/org_name_denylist.txt) holds out real organizations' names, and a part that
# renders one is changed, never excluded for a country or a culture (§ 12.4).
ORG_NAME_PARTS: tuple = (
    # 1-8 the Union. Parts 1 and 4 were changed in place before any save stored a number (nothing is hosted on main):
    # the design's "Labor Federation" rendered "American Labor Federation", the American Federation of Labor's words
    # in another order, and its "Confederation of Labor", then A1a's "Labor Confederation", the Italian General
    # Confederation of Labour's less a word (the deny-list test reads words in any order since the review of #2249)
    OrgNamePart("Labor Assembly", "union", None, "adj"),
    OrgNamePart("Workers' Alliance", "union", None, "adj"),
    OrgNamePart("Trades Council", "union", None, "adj"),
    OrgNamePart("Trades Confederation", "union", None, "adj"),
    OrgNamePart("Union of Trades", "union", None, "adj"),
    OrgNamePart("Workers' Defense Corps", "union", None, "adj", wing=True),
    OrgNamePart("Workers' Guards", "union", None, "adj", wing=True, from_year=1900),
    OrgNamePart("Workers' Self-Defense", "union", None, "adj", wing=True),
    # 9-15 the Vanguard (slice B)
    OrgNamePart("League", "vanguard", "vanguard", "adj_short"),
    # the design's "Party" rendered "<Adj> Communist Party" and "<Adj> Socialist Party", real parties of many
    # countries (the deny-list test, slice B1): changed before any save stored the number
    OrgNamePart("Circle", "vanguard", "vanguard", "adj_short"),
    OrgNamePart("Revolutionary Committee", "vanguard", "vanguard", "adj"),
    OrgNamePart("Workers' Vanguard", "vanguard", "vanguard", "adj"),
    OrgNamePart("People's Brigades", "vanguard", "vanguard", "adj", wing=True),
    OrgNamePart("Fighting Detachments", "vanguard", "vanguard", "adj", wing=True),
    OrgNamePart("Combat Organization", "vanguard", "vanguard", "adj_short", wing=True),
    # 16-22 the Paramilitary (slice B)
    OrgNamePart("Patriotic League", "vanguard", "paramilitary", "adj"),
    OrgNamePart("Veterans' Association", "vanguard", "paramilitary", "adj"),
    # the design's "Defense League" rendered "Estonian <short> Defense League", the Estonian Defence League's words
    # and one more (slice B1)
    OrgNamePart("Defense Union", "vanguard", "paramilitary", "adj_short"),
    OrgNamePart("Order", "vanguard", "paramilitary", "adj_short"),
    OrgNamePart("Volunteer Corps", "vanguard", "paramilitary", "adj", wing=True),
    OrgNamePart("Volunteer Legions", "vanguard", "paramilitary", "adj", wing=True),
    OrgNamePart("Patriotic Militia", "vanguard", "paramilitary", "adj", wing=True),
    # 23-28 the Legitimist (slice B)
    OrgNamePart("Circles", "vanguard", "legitimist", "adj_short"),
    OrgNamePart("Committee", "vanguard", "legitimist", "adj_short"),
    OrgNamePart("Society", "vanguard", "legitimist", "adj_short"),
    OrgNamePart("League", "vanguard", "legitimist", "adj_short"),
    # the design's § 12.3 template for the flavor, [Adj] <short> <part> ("French Bonapartist Volunteers"): the
    # widgets put the country's adjective before every built part (org_check); changed from "short" in slice B1,
    # before any save stored the number
    # "Volunteers" rendered "Irish <short> Volunteers", the Irish Volunteers' words and one more (slice B1)
    OrgNamePart("Volunteer Bands", "vanguard", "legitimist", "adj_short", wing=True),
    OrgNamePart("Partisans", "vanguard", "legitimist", "adj_short", wing=True),
    # 29-36 the National organization (slice C). Parts 31 and 32 were changed in place in slice C, before any save
    # stored a number (no National type was hosted before): the design's "Association" rendered "German Association",
    # the German National Association less a word, and "Indian Association", a real body of 1876; its "Rights League"
    # rendered "Catholic Rights League", the Catholic League and a word (the deny-list test with every people's name).
    # Part 33, the design's "National Assembly", likewise: it rendered "French National Assembly" and "Hungarian
    # National Assembly", the names of real parliaments, which the deny list does not hold but a player would misread
    OrgNamePart("National Union", "national", None, "who"),
    OrgNamePart("People's Council", "national", None, "who"),
    OrgNamePart("Cultural Association", "national", None, "who"),
    OrgNamePart("Rights Committee", "national", None, "who"),
    OrgNamePart("Autonomy Congress", "national", None, "who", from_year=1900),
    OrgNamePart("Volunteer Army", "national", None, "who", wing=True, to_year=1900),
    OrgNamePart("Liberation Army", "national", None, "who", wing=True, from_year=1900),
    OrgNamePart("Freedom Fighters", "national", None, "who", wing=True, from_year=1945),
    # 37-41 the Reform league (slice D)
    OrgNamePart("League", "reform", None, "adj_short"),
    OrgNamePart("Society", "reform", None, "adj_short"),
    OrgNamePart("Association", "reform", None, "adj_short"),
    OrgNamePart("Union", "reform", None, "adj_short"),
    OrgNamePart("Defense Corps", "reform", None, "adj_short", wing=True),
    # 42-46 the National organization's Faith flavor (slice E, § 7.5): [Who] the faith. The design's "Unity League"
    # rendered "Catholic Unity League" and "Muslim Unity League", the Catholic League's and the Muslim League's words
    # and one more (the deny-list test with every religion's name): changed before any save stored a number
    OrgNamePart("Unity Congress", "national", "faith", "who"),
    OrgNamePart("Solidarity Union", "national", "faith", "who"),
    OrgNamePart("Assembly of the Faithful", "national", "faith", "who"),
    OrgNamePart("Volunteers", "national", "faith", "who", wing=True),
    OrgNamePart("Fighters", "national", "faith", "who", wing=True, from_year=1945),
)
# A movement type with no short name in vanilla (§ 21.13): the generator writes te_pa_org_short_<type> from its own key
# where vanilla has one ($movement_<type>_short$), and from these where it has none.
ORG_SHORT_NAMES = {"movement_carlist": "Carlist", "movement_miguelist": "Miguelist"}
# The National organization's [Who] (§ 12.2, § 21.10, slice C). A type whose definition picks a culture or a religion
# for each movement (Plan.ma_people) is named by its people: the culture's or the faith's name, copied from the
# movement's own link for the text alone (te_pa_r_who on its row, te_pa_l_who on a ledger line or on the country for a
# notice; pa_identity_audit's display copies). Every other National type is named by its cause, as are the types listed
# here though their movement has a faith: the Hindu nationalists, whose faith is always Hinduism, are named apart from
# a Hindu minority's organization (§ 21.10: "the Hindu nationalists' by $movement_hindu_nationalist_short$").
ORG_WHO_BY_NAME: tuple = ("movement_hindu_nationalist",)
# A cause's word for [Who]: the type's own short name ($movement_<type>_short$) unless it is listed here. Vanilla's
# short names for the pan-national types end in "National" ("German National"), which doubles with the National parts
# ("German National National Union") and lands on real organizations ("German National Association", "Indian National
# Liberation Army" one word from the Indian National Army: the deny-list test), so these name the cause by its people's
# adjective alone ("German People's Council"). The Cossacks and the Hindu nationalists keep vanilla's ("Cossack",
# "Hindu Nationalist").
ORG_WHO_NAMES = {"movement_india_pan_national": "Indian", "movement_german_national": "German",
                 "movement_italian_national": "Italian", "movement_yugoslav_national": "Yugoslav",
                 "movement_dominican_national": "Dominican"}

# Organizations A2b (§ 10.4, § 21.5): the laws an organization's Demand may name, its own list and not the firms'
# LAW_TABLE, so no firm gains a stance row on a law it does not care about. A Demand is its movement's most desired law
# (vanilla's most_desired_law) where that law is listed here, numbered from 1 in this order (te_pa_gen_od_law_n): the
# record keeps the number of a petition's law and of a pledge's (te_pa_org_pt_law, te_pa_org_pl_law), so the list is
# APPEND-ONLY (test_pa_org_pt.py holds it to the names a save may hold). Where a movement's most desired law is not
# listed, the Demand is the listed law of its cause its ideology rates highest (te_pa_gen_od_best, the follow-up of
# 2026-12-04); with none, its aim passes to the next verb. The Union's first five (slice A2b): every law its type's
# ideology approves or strongly approves in the four labor groups the firms' labor pick reads (LABOR_LAW_GROUPS; § 21.5:
# "the groups the Union's ideology ranks", the mod's ideology_labor_movement in common/ideologies/modified.txt). Every
# later one: a law some hosted type's movement ideology approves or strongly approves (the rule below). Which of them a
# type's Demand may name is its cause's (ORG_DEMAND_GROUPS, after LABOR_LAW_GROUPS: an organization petitions only for
# laws that bear on the people it speaks for), and on citizenship and minority rights its direction's
# (ORG_DEMAND_LADDERS).
#
# A Demand may name a law of ANY group, citizenship, church and state, minority rights and language policy included,
# in either direction. The owner, 2026-12-04, on the identity rule: "the rule I had ... was that you cannot
# deliberately target a specific ethnic or religious group - i.e. you cannot enact a 'expel the Jews' decision or
# destroy Mecca or the like. Having fascists unable to oppose minority protections is nonsensical at best and
# whitewashing at worst." A law is general: it names no people, so asking for one targets nobody. Which way an
# organization pushes is its movement's own ideology's (most_desired_law reads it), held to its type's direction on
# citizenship and minority rights (ORG_DEMAND_LADDERS): a cultural minority's pluralist ideology approves the
# citizenship law that would accept the movement's culture, and Indifference and Protection; the ethno-nationalist,
# fascist and reactionary ideologies approve Ethnostate and the harsher minority laws; the religious minority's
# strongly approves Devolved Administration and Primogeniture and approves Total Separation; the Carlist's and the
# Legitimist's approve State Religion. Slices B1 and C had left out every group the identity audit lists as acting by
# kind of people, reading the audit's bar on what a state action may DO as a bar on what an organization may ASK; the
# owner's note of 2026-12-04 reopened them, and test_pa_org_pt.py now holds the opposite rule (every law a hosted type
# wants in its cause's groups is listed). A law listed here that no type's cause now covers stays, unused: the list is
# append-only.
ORG_DEMAND_LAWS: tuple = (
    "law_worker_protections", "law_compulsory_primary_school", "law_right_to_associate", "law_factory_councils",
    "law_pro_labor_ministry_of_labor",
    # Slice B's (the Vanguard or paramilitary's sixteen hosted types, the cultural majority's waiting for slice B2): each
    # law its type's own movement ideology strongly approves, then each it approves, in ORG_ARCHETYPE's order, less the
    # laws already listed. (Slices B1 and C also left out the groups that act by kind of people; those laws are
    # appended at the end, by the owner's note of 2026-12-04.)
    "law_automation_dividend", "law_statutory_courts", "law_command_cooperative_economy",
    "law_publicly_funded_elections", "law_revolutionary_guard", "law_national_ai_licensing",
    "law_state_ai_monopoly", "law_international_ai_oversight", "law_open_weights", "law_robot_tax",
    "law_human_labor_quotas", "law_local_police", "law_elected_bureaucrats", "law_communal_administration",
    "law_regulated_utilities", "law_state_sponsored_family_planning", "law_donation_limits",
    "law_equal_inheritance", "law_state_universal_heir", "law_council_republic", "law_liquid_democracy",
    "law_universal_suffrage", "law_national_militia", "law_command_economy", "law_cooperative_ownership",
    "law_graduated_taxation", "law_executive_tribunals", "law_communal_child_rearing", "law_open_source_innovation",
    "law_algorithmic_jurisprudence", "law_no_ip_protection", "law_state_intellectual_property",
    "law_labour_suffrage", "law_rehabilitation_focused_criminal_justice", "law_direct_democracy", "law_anarchy",
    "law_protected_speech", "law_restorative_justice", "law_no_ministry_of_thought_control",
    "law_no_ministry_of_propaganda", "law_no_police", "law_right_of_assembly", "law_no_ministry_of_religion",
    "law_penal_labor_camps", "law_pro_natalist_subsidies", "law_population_control_measures",
    "law_state_controlled_internet", "law_directed_credit_development_banks", "law_ministry_of_propaganda",
    "law_corporate_state", "law_single_party_state", "law_mass_conscription", "law_militarized_police",
    "law_outlawed_dissent", "law_punishment_focused_criminal_justice", "law_dirigisme",
    "law_traditional_family_structure", "law_universal_banking_light_prudence", "law_state_owned_banking",
    "law_unregulated_donations", "law_social_monarchy", "law_autocracy", "law_professional_army",
    "law_dedicated_police", "law_oligarchy", "law_presidential_republic", "law_parliamentary_republic",
    "law_census_voting", "law_contracted_administration", "law_no_home_affairs", "law_interventionism",
    "law_anti_strike_laws", "law_ministry_of_intelligence_and_security", "law_migration_controls",
    "law_no_ministry_of_refugee_affairs", "law_pro_capital_ministry_of_labor", "law_ministry_of_culture",
    "law_unrestricted_extraction", "law_no_ministry_of_the_environment", "law_state_secrets", "law_monarchy",
    "law_theocracy", "law_closed_borders", "law_private_policing", "law_landed_voting",
    "law_hereditary_bureaucrats", "law_military_bureaucrats", "law_appointed_bureaucrats", "law_traditionalism",
    "law_primogeniture", "law_censorship", "law_guild_system", "law_laissez_faire", "law_free_trade",
    "law_partible", "law_wealth_voting", "law_combination_acts", "law_auxiliary_fleet", "law_professional_navy",
    "law_diplomatic_navy", "law_corporatized_unions", "law_agrarianism", "law_peasant_levies",
    "law_littoral_defense", "law_merchant_navy", "law_secret_police", "law_jeune_ecole", "law_isolationism",
    # Slice C's (the National organization's eleven types), by slice B's rule.
    "law_peasant_proprietorship", "law_collectivized_agriculture", "law_ministry_of_religion", "law_free_testation",
    "law_national_guard", "law_guaranteed_liberties", "law_public_schools",
    # The owner's note of 2026-12-04 (above): the laws slices B1 and C had left out, of the groups the identity audit
    # lists as acting by kind of people (citizenship, church and state, minority rights, language policy, slavery,
    # state power, bodily autonomy, genetic rights, caste hegemony, colonization, the Edo system) and of LGBTQ rights
    # and women's rights. Each is a law some hosted type other than the Union approves or strongly approves, by slice
    # B's rule, its type's ideology or a core ideology its definition sets (below).
    "law_state_led_language_reform", "law_civic_monolingualism", "law_multilingual_federalism",
    "law_ubiquitous_translation", "law_minority_rights_affirmative_action", "law_open_source_genetics",
    "law_state_eugenics_program", "law_minority_rights_protection", "law_state_atheism", "law_morphological_freedom",
    "law_clade_citizenship", "law_multicultural", "law_cultural_exclusion", "law_prescribed_form",
    "law_linguistic_purity", "law_unitary_state", "law_minority_rights_violent_hostility", "law_ethnostate",
    "law_minority_rights_ghettoization", "law_national_supremacy", "law_racial_segregation", "law_state_religion",
    "law_subjecthood", "law_minority_rights_discrimination", "law_active_persecution",
    "law_minority_rights_cultural_assimilation", "law_legal_limbo", "law_slave_trade", "law_debt_slavery",
    "law_legacy_slavery", "law_colonial_exploitation", "law_colonial_slavery", "law_strict_edo_system",
    "law_lax_edo_system", "law_minority_rights_indifference", "law_slavery_banned", "law_devolution",
    "law_hindu_caste_enforced", "law_feudal_contracts", "law_hindu_caste_codified", "law_total_separation",
    "law_no_womens_rights", "law_internal_colonization",
    # The core ideologies (2026-12-04): a type whose definition sets its movement's core ideology at creation
    # (set_core_ideology in its on_created: the cultural minority's four pluralist ideologies, one a citizenship law,
    # the socialist's state and revolutionary socialist, the fascist's integralist, the pro-slavery colonial, the
    # tsarist, the second Carlist and Miguelist) wants that ideology's laws, which slice B's rule, reading only the
    # type's `ideology`, had missed. These are the ones in groups the slices did not leave out.
    "law_post-scarcity", "law_old_age_pension", "law_proportional_taxation", "law_public_health_insurance",
    "law_regulatory_bodies", "law_universal_basic_income", "law_wage_subsidies", "law_ministry_of_refugee_affairs",
    # The review of 2026-12-04: Russia's Official Nationality, a variant of Subjecthood that takes its parent's stances
    # (common/laws/modified.txt: "Inherits ideological stances from parent"), so a movement that approves Subjecthood
    # may most desire it where it is open.
    "law_official_nationality",
    # Slice D's (the Reform league's sixteen types), by slice B's rule in ORG_REFORM_D's order, each type's strongly
    # approved laws before its approved ones, in its cause's groups (ORG_DEMAND_GROUPS), less the laws already listed.
    "law_constitutional_review", "law_central_bank_independence", "law_trust_busting",
    "law_prudential_narrow_banking", "law_commercialized_agriculture", "law_no_ministry_of_intelligence_and_security",
    "law_algorithmic_governance", "law_technocracy", "law_automated_bureaucracy", "law_ministry_of_science",
    "law_protected_class", "law_womens_suffrage", "law_women_in_the_workplace", "law_full_equality_and_protection",
    "law_licensed_modification", "law_comprehensive_rights", "law_national_bank", "law_per_capita_based_taxation",
    "law_ministry_of_the_environment", "law_managed_fossil_phaseout", "law_fossil_expansion_moratorium",
    "law_ban_on_genetic_modification", "law_judicial_supremacy", "law_limited_war",
    "law_ministry_of_international_aid", "law_humanitarian_regulations", "law_no_ministry_of_war",
    "law_no_colonial_affairs", "law_unrestricted_augmentation", "law_regulated_augmentation_market",
    "law_creative_commons", "law_corporate_genetic_licensing", "law_unrestricted_automation",
    # Slice E's (the pan-religious type), by slice B's rule, less the laws already listed.
    "law_religious_schools",
    # National Quotas (2026-12-22): the ethno-nationalist and reactionary movements strongly approve it.
    "law_national_quotas",
    # Compulsory Secondary Education (#629, 2026-12-22): the labor, utilitarian and modernizer movements do.
    "law_compulsory_secondary_education",
    # Sectoral Bargaining (2026-12-22, issue #632): the labor and state socialist movements strongly approve it.
    "law_sectoral_bargaining",
    # Confessional Citizenship (2026-12-22): the Carlist, Miguelist and integralist movements want it.
    "law_confessional_citizenship",
    # Service Citizenship (2026-12-22): the Cossack movement wants it.
    "law_service_citizenship",
    # The Corpocratic Movement's two (2026-12-24).
    "law_neocameralism", "law_proprietary_citizenship",
)

# The breadth ladders (the review of 2026-12-04): the citizenship and minority-rights laws from the narrowest to the
# broadest, a rung each progressiveness value, the laws' own order (vanilla's AI reads it to tell a broader citizenship
# law: `scope:law.type.progressiveness > active_law:lawgroup_citizenship.type.progressiveness`, common/laws/
# modified.txt). Subjecthood, Official Nationality, National Supremacy and the mod's Confessional and
# Proprietary Citizenship share a rung, and so do Racialized and Service Citizenship: none is broader than another.
# test_pa_org_pt.py holds every law of both groups to a rung and the rungs to the laws' progressiveness.
ORG_DEMAND_LADDERS: dict = {
    "lawgroup_citizenship": (
        ("law_ethnostate",),                                                          # -75
        ("law_national_supremacy", "law_subjecthood", "law_official_nationality",
         "law_confessional_citizenship", "law_proprietary_citizenship"),               # -25
        ("law_racial_segregation", "law_service_citizenship"),                        # 0
        ("law_cultural_exclusion",),                                                  # 25
        ("law_multicultural",),                                                       # 75
    ),
    "lawgroup_minority_rights": (
        ("law_minority_rights_violent_hostility",),                                   # 0
        ("law_minority_rights_ghettoization",),                                       # 5
        ("law_minority_rights_discrimination",),                                      # 20
        ("law_minority_rights_cultural_assimilation",),                               # 25
        ("law_minority_rights_indifference",),                                        # 30
        ("law_minority_rights_protection",),                                          # 45
        ("law_minority_rights_affirmative_action",),                                  # 60
    ),
}
# The breadth gate (the review of 2026-12-04): a Demand on a ladder law counts (it is written, sets the Demand's
# pressure and can be petitioned for) only where it moves the country the type's way. A minority's organization asks
# only for a law on a broader rung than the law in force: vanilla's pluralist ideologies approve the one citizenship law
# that would accept the movement's culture and rate every broader one only neutral, so in a country at Universal
# Citizenship a minority's movement most desired Racialized Citizenship. An organization whose program ranks peoples
# (ORG_CIVILIAN_VIOLENCE) asks only for a narrower one. Any other type follows its ideology's stances either way. A
# Demand gated out gives way to the law of its cause its ideology rates highest that turn (te_pa_gen_od_barred, then
# te_pa_gen_od_best, which on a ladder takes any law the type's way its ideology does not oppose: the follow-up of
# 2026-12-04). test_pa_org_pt.py derives
# each type's direction from its ideologies' stances and holds these two lists to it.
# Slice D: the minority-rights and civil-rights leagues widen too. Their ideologies (pluralist 3, multicultural) lean
# wider on both ladders, but the minority-rights league's approves Indifference as it approves Protection, so ungated it
# could ask a country at Protection to step back to Indifference.
ORG_DEMAND_WIDENS: tuple = ("movement_cultural_minority", "movement_religious_minority", "movement_minority_rights",
                            "movement_civil_rights")
ORG_DEMAND_NARROWS: tuple = ORG_CIVILIAN_VIOLENCE
# Slice D (the organizations design § 10.10's last paragraph, "The Civil Rights entry"): while a journal entry runs that
# settles some laws itself, through its buttons and outcomes, the organization of the type it speaks for leaves those
# laws out of its Demand: its movement's most desired law is dropped if it is one of them, te_pa_gen_od_best passes
# them over for the next of its cause, a Demand moved to a ladder's far end stays where it was (te_pa_orgv_turn, the
# generated te_pa_gen_od_entry_barred), and its Rally is closed, since the entry's own bar is that movement's pull
# already (te_pa_gen_od_entry_on). Type: (the entry, the laws it settles).
ORG_DEMAND_ENTRY_EXCLUDES: dict = {
    "movement_civil_rights": ("je_civil_rights", ("law_multicultural", "law_minority_rights_protection",
                                                  "law_minority_rights_affirmative_action")),
}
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

# Issue #2490: a firm's two inputs, those Cheaper Inputs reads, are its main building type's (the base methods' two
# largest by value: gen_private_actors.main_reading). Where a type's base method is the 1836 one and nobody runs it
# past the first decades, its inputs mislead for most of a game, so the type's two are named here: the inputs of the
# methods most of its levels run (the wood of the first tooling workshops, the hardwood of muskets and of the first
# aeroplanes). Each good must be one the type's methods take; test_gen_private_actors.py holds them to it.
MAIN_INPUT_OVERRIDES = {
    "building_tooling_workshop": ("steel", "rubber"),
    "building_shipyard": ("steel", "engines"),
    "building_construction_sector": ("steel", "glass"),
    "building_arms_industry": ("steel", "tools"),
    "building_artillery_foundry": ("steel", "tools"),
    "building_aerospace_industry": ("engines", "tech_metals"),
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
    "military": Feature(
        why="bg_military_industry and bg_ship_construction and below (arms, munitions, ordnance, shipyards): the war "
            "industry an AI government gives Guaranteed Procurement at war or under a Ministry of War (the privileges "
            "spec § 10).",
        groups=("bg_military_industry", "bg_ship_construction"),
    ),
    "high_tech": Feature(
        why="bg_high_tech and below (aerospace, electronic components, software, robotics, advanced materials) and the "
            "electrical industries: the firms that may found a Launch Provider (the late-era holdings design, "
            "te_pa_late_triggers.txt), beside the arms makers.",
        groups=("bg_high_tech",),
        buildings=("building_electrics_industry", "building_electrics_industry_appliances",
                   "building_electrics_industry_radio"),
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
    "creative": Feature(
        why=(
            "Art academies and media headquarters: the studios, publishers and broadcasters whose income is a "
            "catalogue of copyrighted works (Disney, Universal, Netflix, Ricordi and every other company "
            "that lists either). The Intellectual Property laws set their throughput (the owner, "
            "2026-12-16: creative firms lobbied for stricter copyright, as Disney did)."
        ),
        buildings=("building_art_academy", "building_generic_media_hq"),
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
    # the Dirigiste stance row: a firm tied to the state by a privilege (a National Champion, a procurement contract
    # or a council seat) backs the law that favors such firms, whatever its posture (the owner, 2026-12-19: posture
    # stays one-dimensional, so it no longer moves a firm's stance)
    "state_tied": "OR = { has_variable = te_pa_pv_champ has_variable = te_pa_pv_proc has_variable = te_pa_pv_seat }",
    "not_state_tied": (
        "NOT = { has_variable = te_pa_pv_champ } NOT = { has_variable = te_pa_pv_proc } "
        "NOT = { has_variable = te_pa_pv_seat }"
    ),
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
    # colonial step 2b: based in a colony, as its last quarter read (te_pa_ce_firm_add)
    "colonial_firm": "var:te_pa_ce_side ?= 3",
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
# The causes (the owner, 2026-12-04, on a religious minority asking for Legal Guardianship, which its ideology approves:
# "Hmm, maybe we should exclude it - not because that demand is something we shouldn't allow, but because it is
# orthogonal to the reason for the organization. It'd feel odd for them to demand that instead of something for their
# constituents?"). An organization petitions only for laws that bear on the people it speaks for: each hosted type's
# Demand counts only in the law groups listed here, with the reason. A law outside them is still its movement's to want
# (most_desired_law reads the whole ideology), but the organization does not ask for it (te_pa_gen_od_barred;
# te_pa_orgv_turn drops it). Its Demand that turn is instead a law of these groups (te_pa_gen_od_best, the follow-up of
# 2026-12-04), and with none it pursues another aim. THE ORDER OF EACH TYPE'S GROUPS IS ITS CAUSE'S PRIORITY (the
# coordinator's ruling of 2026-12-04 on the owner's note that a cause's issues "should be the primary aim of some
# groups"): the first group, in this order, with a law the ideology approves or strongly approves above the law in
# force, or, for a type with a way on a breadth ladder (ORG_DEMAND_WIDENS, ORG_DEMAND_NARROWS), any law the ladder lets
# it ask for, gives the Demand; only where no group has one does a law it rates neutral count, in the same order. The
# `# order:` line above each entry gives the reason for its order. A hosted type missing here has no Demand at all (the generated bar
# fails closed), and test_pa_org_pt.py holds every hosted type to an entry. The Union's were slice A2b's four labor
# groups; slice B1 appended suffrage, tax and AI laws for the Vanguard's types to the one shared list, which let the
# Union ask for them too (the review of 2026-12-04), so its entry names its groups.
# A union's own cause first, the right to organize; then its members' conditions, the ministry that enforces them and
# children's work (LABOR_LAW_GROUPS, the firms' labor pick, in that order of priority); then welfare, health and jobs
# against the machine.
_OD_WORK = ("lawgroup_labour_associations", "lawgroup_labor_rights", "lawgroup_ministry_of_labor",
            "lawgroup_childrens_rights", "lawgroup_welfare", "lawgroup_health_system", "lawgroup_automation_policy")
_OD_OWNERSHIP = ("lawgroup_economic_system", "lawgroup_antitrust", "lawgroup_taxation", "lawgroup_land_reform")
_OD_RULE = ("lawgroup_distribution_of_power", "lawgroup_governance_principles")
_OD_THRONE = ("lawgroup_governance_principles", "lawgroup_distribution_of_power")
# A minority's: how the state treats the people already in it first (minority rights, the everyday harm or protection
# its organization meets), then whether it accepts them at all (citizenship). A supremacist's the other way: who belongs
# first, then the minorities' place.
_OD_BELONGING_MINORITY = ("lawgroup_minority_rights", "lawgroup_citizenship")
_OD_BELONGING = ("lawgroup_citizenship", "lawgroup_minority_rights")
_OD_FAITH = ("lawgroup_church_and_state", "lawgroup_ministry_of_religion")
_OD_NATION = ("lawgroup_citizenship", "lawgroup_language_policy", "lawgroup_education_system",
              "lawgroup_distribution_of_power", "lawgroup_free_speech", "lawgroup_internal_security",
              "lawgroup_state_power")
ORG_DEMAND_GROUPS: dict = {
    # order: its members' work first (_OD_WORK's order), then their welfare
    "movement_labor": (_OD_WORK, "the Union bargains for its members: their work, pay and conditions, their welfare "
                                 "and their jobs against the machine"),
    # order: the workers' conditions first, then who owns and who is taxed, then their share of rule
    "movement_socialist": ((*_OD_WORK, *_OD_OWNERSHIP, *_OD_RULE), "the working class: its work and welfare, who "
                                                                  "owns and who is taxed, and its share of rule"),
    # order: common ownership is its program, then the workers' conditions, the rest of ownership, then council rule
    "movement_communist": (("lawgroup_economic_system", *_OD_WORK, "lawgroup_antitrust", "lawgroup_taxation",
                            "lawgroup_land_reform", *_OD_RULE),
                           "the working class: its work and welfare, common ownership, and rule by the councils"),
    # order: no masters first (anarchy and self-rule), then common ownership and the workers' own councils, then the
    # censor and the police
    "movement_anarchist": ((*_OD_RULE, "lawgroup_economic_system", *_OD_WORK, "lawgroup_antitrust",
                            "lawgroup_free_speech", "lawgroup_policing"),
                           "free workers without masters: their work, common ownership, self-rule, and freedom from "
                           "the censor and the police"),
    # order: against the state's authority first, then the church's
    "movement_nihilist": ((*_OD_RULE, *_OD_FAITH), "against every authority over the people: the crown, the church and "
                                                   "who rules"),
    # order: its ranking of peoples first (who belongs, then the minorities' and migrants' place, the national tongue),
    # then one rule, the corporate unions, the faith and a unitary state
    "movement_fascist": ((*_OD_BELONGING, "lawgroup_migration", "lawgroup_language_policy", *_OD_RULE,
                          "lawgroup_labour_associations", "lawgroup_church_and_state", "lawgroup_state_power"),
                         "the nation as it ranks it, under one rule: who belongs, the minorities' and migrants' place, "
                         "the national tongue and faith, the corporate unions and a unitary state"),
    # order: property first, then the unions it fights, the rest of ownership, then order
    "movement_anti_communist": (("lawgroup_economic_system", "lawgroup_labour_associations", "lawgroup_antitrust",
                                 "lawgroup_taxation", "lawgroup_land_reform", *_OD_RULE),
                                "property and order against the left: who owns, the unions and who rules"),
    # order: the old ranks of who belongs and who may come first, which its ideology rates highest (Cultural
    # Citizenship, Ghettoization, Discrimination and migration controls strongly approved), then the throne and altar
    "movement_reactionary": ((*_OD_BELONGING, "lawgroup_migration", *_OD_THRONE, "lawgroup_church_and_state"),
                             "the old order: the throne, the altar and the old ranks of who belongs and who may come"),
    # order: slavery is the cause, the colonies it works second
    "movement_pro_slavery": (("lawgroup_slavery", "lawgroup_colonization"),
                             "the slaveholders: their property in people and the colonies it works"),
    # order: the crown first, then its unchecked power, its officials, its church and its subjects
    "movement_royalist_absolutist": ((*_OD_THRONE, "lawgroup_bureaucracy", "lawgroup_church_and_state",
                                      "lawgroup_citizenship"),
                                     "the crown's unchecked rule: the form of government, who votes, the throne's "
                                     "church, the officials who serve it and who are its subjects"),
    # order: the throne first, then the king's power, then the altar
    "movement_legitimist": ((*_OD_THRONE, "lawgroup_church_and_state"), "the senior line's throne and the altar beside "
                                                                        "it"),
    # order: the king first, then the franchise that seats him
    "movement_orleanist": (_OD_THRONE, "a citizen king under a charter, and the propertied franchise that seats him"),
    # order: the emperor first, then the plebiscite, then the army
    "movement_bonapartist": ((*_OD_THRONE, "lawgroup_army_model"), "an emperor by plebiscite, and the army that "
                                                                   "made him"),
    # order: the pretender's throne and power first, then the Church, the fueros and the crown's subjects
    "movement_carlist": ((*_OD_THRONE, "lawgroup_church_and_state", "lawgroup_state_power", "lawgroup_citizenship"),
                         "the pretender's throne, the Church, the old local charters (the fueros) and who are the "
                         "crown's subjects"),
    # order: the pretender's throne and power first, then the Church, then the crown's subjects
    "movement_miguelist": ((*_OD_THRONE, "lawgroup_church_and_state", "lawgroup_citizenship"),
                           "the pretender's throne, the Church beside it and who are the crown's subjects"),
    # order: the shogun's rule first, then the social order it kept
    "movement_tokugawa_loyalist": ((*_OD_RULE, "lawgroup_edo_social_system"), "the shogunate and the social order it "
                                                                             "kept"),
    # order: the emperor's restoration first, then the end of the shogun's order
    "movement_meiji_restorationist": ((*_OD_THRONE, "lawgroup_edo_social_system"), "the emperor's restoration and the "
                                                                                  "end of the shogun's order"),
    # order: who belongs first, then the minorities' place, who may come and the national tongue
    "movement_cultural_majority": ((*_OD_BELONGING, "lawgroup_migration", "lawgroup_language_policy"),
                                   "the majority above the country's other peoples: who belongs, the minorities' "
                                   "place, who may come and the national tongue"),
    # order: its people's treatment and acceptance first (_OD_BELONGING_MINORITY), then their language, schools and
    # self-rule
    "movement_cultural_minority": ((*_OD_BELONGING_MINORITY, "lawgroup_language_policy", "lawgroup_education_system",
                                    "lawgroup_state_power"),
                                   "its people: their citizenship and rights, their language and schools, and "
                                   "self-rule in their homeland"),
    # order: freedom first, then citizenship and rights once freed, then land to live on
    "movement_slave_revolt": (("lawgroup_slavery", *_OD_BELONGING, "lawgroup_land_reform"),
                              "the enslaved: their freedom, citizenship and rights once freed, and land to live on"),
    # order: the faith's place in the state first, then its people's treatment and acceptance, then schools and
    # self-rule
    "movement_religious_minority": ((*_OD_FAITH, *_OD_BELONGING_MINORITY, "lawgroup_education_system",
                                     "lawgroup_state_power"),
                                    "its faithful: the state's hand in religion, their standing and schools, and "
                                    "self-rule where they live"),
    # order: as the religious minority's: the faith first, then the community's standing, schools and self-rule
    "movement_muslim_nationalist": ((*_OD_FAITH, *_OD_BELONGING_MINORITY, "lawgroup_education_system",
                                     "lawgroup_state_power"),
                                    "Muslims as a community: the state's hand in religion, their standing and schools, "
                                    "and self-rule where they live"),
    # order: the faith's place first, then its caste law, then who belongs, its schools and self-rule
    "movement_hindu_nationalist": ((*_OD_FAITH, "lawgroup_caste_hegemony", "lawgroup_citizenship",
                                    "lawgroup_education_system", "lawgroup_state_power"),
                                   "a Hindu order: the faith's place in the state, its caste law, who belongs, its "
                                   "schools and self-rule"),
    # order (slice E): the faith's place in the law first (its ideology's State Religion, and against Total Separation and
    # State Atheism), then its schools, then government by the faith
    "movement_pan_religious": (("lawgroup_church_and_state", "lawgroup_education_system",
                                "lawgroup_governance_principles"),
                               "a faith across borders: its place in the law, its schools and, at its furthest, "
                               "government by the faith"),
    # order: one India of all its peoples first (who belongs and the minorities' rights), then its tongues and
    # schools, the vote, voice and liberties, and how its provinces are joined
    "movement_india_pan_national": (("lawgroup_citizenship", "lawgroup_minority_rights", *_OD_NATION[1:]),
                                    "one India: who belongs, its tongues and schools, the people's vote, voice and "
                                    "liberties, and how its provinces are joined"),
    # order (the four national movements): the nation's people first (who belongs, its tongue, its schools), then the
    # 1848 liberties, then how the states are joined
    "movement_german_national": (_OD_NATION, "one nation in one state (the 1848 program): who belongs, its tongue and "
                                             "schools, the people's vote, voice, liberties and guard, and how the "
                                             "states are joined"),
    "movement_italian_national": (_OD_NATION, "Italy's unification, on the German national movement's program"),
    "movement_yugoslav_national": (_OD_NATION, "the South Slavs' union, on the German national movement's program"),
    "movement_dominican_national": (_OD_NATION, "a Dominican state, on the German national movement's program"),
    # order: the host's self-rule first, then its faith, the frontier it settles, its land and its service
    "movement_cossack": (("lawgroup_state_power", "lawgroup_church_and_state", "lawgroup_colonization",
                          "lawgroup_land_reform", "lawgroup_army_model"),
                         "a host's self-rule, land and service: its autonomy, the Orthodox faith, the frontier it "
                         "settles and the army it rides for"),
    # Slice D, the Reform leagues (§ 7.3): each a society for a law, so each asks for the laws of its own cause.
    # order: abolition is the whole cause
    "movement_anti_slavery": (("lawgroup_slavery",), "the abolition of slavery, the one law the society exists to win"),
    # order: the crown under a charter first, then the franchise that checks it
    "movement_royalist_constitutional": (_OD_THRONE, "a monarchy under a constitution: the form of government and the "
                                                     "franchise beside the throne"),
    # order: the vote and representative government first, then the liberties and the courts that guard them, then
    # officials, free markets and free property
    "movement_liberal": (("lawgroup_distribution_of_power", "lawgroup_governance_principles", "lawgroup_free_speech",
                          "lawgroup_internal_security", "lawgroup_judiciary", "lawgroup_criminal_justice",
                          "lawgroup_bureaucracy", "lawgroup_antitrust", "lawgroup_financial_regulation",
                          "lawgroup_land_reform", "lawgroup_inheritance"),
                         "constitutional government: the vote, representation, civil liberties and the courts, and "
                         "free markets and property"),
    # order: the vote and the republic first, then the liberties, then elected officials, public schools, equal rights
    # and the end of privilege
    "movement_radical": (("lawgroup_distribution_of_power", "lawgroup_governance_principles", "lawgroup_free_speech",
                          "lawgroup_internal_security", "lawgroup_criminal_justice",
                          "lawgroup_ministry_of_thought_control", "lawgroup_ministry_of_propaganda",
                          "lawgroup_ministry_of_intelligence_and_security", "lawgroup_bureaucracy",
                          "lawgroup_education_system", "lawgroup_minority_rights", "lawgroup_inheritance",
                          "lawgroup_antitrust"),
                         "democracy without privilege: the vote, the republic, the liberties against the censor and "
                         "the police, elected officials, public schools and equal rights"),
    # order: rule by expertise first, then a state free of the church, then science
    "movement_positivist": (("lawgroup_distribution_of_power", "lawgroup_bureaucracy", "lawgroup_governance_principles",
                             "lawgroup_church_and_state", "lawgroup_ministry_of_religion",
                             "lawgroup_ministry_of_science"),
                            "order and progress: rule by expertise, a trained civil service, a secular state and "
                            "science"),
    # order: the schools first, then fair taxes, then women's and minorities' equal standing
    "movement_utilitarian": (("lawgroup_childrens_rights", "lawgroup_education_system", "lawgroup_taxation",
                              "lawgroup_rights_of_women", "lawgroup_minority_rights"),
                             "the greatest good of the greatest number: schooling, fair taxes and equal standing for "
                             "women and minorities"),
    # order: the land to those who work it first, then how it passes to their heirs
    "movement_land_reform": (("lawgroup_land_reform", "lawgroup_inheritance"),
                             "land to those who work it, and its passing to all their heirs"),
    # order: women's rights first, then their say over family and body, then equality for all
    "movement_feminist": (("lawgroup_rights_of_women", "lawgroup_family_reproductive_policy", "lawgroup_LGBTQ_rights",
                           "lawgroup_bodily_autonomy"),
                          "women's rights: the vote, the workplace and the law's protection, their say over family "
                          "and body, and equality for all"),
    # order: an army on the modern model first, then schools and science, then the bank and the taxes that pay for it
    "movement_modernizer": (("lawgroup_army_model", "lawgroup_education_system", "lawgroup_childrens_rights",
                             "lawgroup_ministry_of_science", "lawgroup_national_bank", "lawgroup_taxation",
                             "lawgroup_economic_system", "lawgroup_land_reform"),
                            "a state on the modern model: its army, schools and science, a national bank and the taxes "
                            "and economy that pay for them"),
    # order: the unions joined to the state first, then the corporate constitution, then the standards and support of
    # the corporations
    "movement_corporatist": (("lawgroup_labour_associations", "lawgroup_governance_principles", "lawgroup_labor_rights",
                              "lawgroup_welfare"),
                             "the corporate state: employers and workers bound together in state corporations, with "
                             "their standards and support"),
    # order: as the cultural minority's, the minorities' treatment first, then their acceptance, then the refugees'
    "movement_minority_rights": ((*_OD_BELONGING_MINORITY, "lawgroup_ministry_of_refugee_affairs"),
                                 "the minorities' rights: their protection and acceptance, and a home for refugees"),
    # order: the ministry that guards the environment first, then the end of fossil fuels, then limits on genetics
    "movement_environmental": (("lawgroup_ministry_of_the_environment", "lawgroup_resource_transition",
                                "lawgroup_genetic_rights"),
                               "the environment: a ministry to guard it, the end of fossil fuels, and limits on "
                               "tampering with life"),
    # order: equal treatment first, then equal citizenship, then the courts that enforce them
    "movement_civil_rights": (("lawgroup_minority_rights", "lawgroup_citizenship", "lawgroup_judiciary"),
                              "civil rights: equal treatment, equal citizenship and the courts that enforce them"),
    # order: the limits on war first, then a defensive army and navy, then the end of the war ministry and the
    # colonies, then aid abroad
    "movement_anti_war": (("lawgroup_rules_of_war", "lawgroup_army_model", "lawgroup_navy_model",
                           "lawgroup_ministry_of_war", "lawgroup_colonization", "lawgroup_ministry_of_international_aid"),
                          "peace: limits on war, a force for defense alone, no war ministry and no colonies, and aid "
                          "in their place"),
    # order: freedom to improve the body first, then the genome, then the machines and the plenty they bring
    "movement_transhumanist": (("lawgroup_human_augmentation", "lawgroup_bodily_autonomy", "lawgroup_genetic_rights",
                                "lawgroup_automation_policy", "lawgroup_intellectual_property", "lawgroup_welfare"),
                               "freedom to remake the body and mind: augmentation, gene work, open knowledge, and the "
                               "machines' plenty shared"),
    # order: rule by experts is the whole cause
    "movement_technocratic": (("lawgroup_distribution_of_power",), "rule by experts and by the systems they design"),
    # order: the state as a company first, then its citizens as shareholders
    "movement_corpocratic": (("lawgroup_governance_principles", "lawgroup_citizenship"),
                             "a state owned by its shareholders and run for them"),
}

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
        "law_compulsory_secondary_education": row(
            labor(-1),
            why="Two years of everyone's work goes to school (#629): twice Compulsory Primary School's pull on staffing.",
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
        "law_sectoral_bargaining": row(
            labor(-0.5),
            why=(
                "Trade Unions +15% political strength, wage pressure +0.004 and a higher minimum wage, but one rate for "
                "every rival and Labor Peace at three quarters: no worse for a firm than Right to Associate (§ 9.2)."
            ),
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
                "firm, and no company throughput cost since the pa7 follow-up (the cartel stands for it)."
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
            when("big", -2), when("small", 1),
            why=(
                "A cartel illegal in every sector (the owner, 2026-12-16; until then legal outside infrastructure "
                "and power, capped at 40); company throughput +10%, government dividends +10%."
            ),
        ),
        "law_dirigisme": row(
            when(("big", "state_tied"), 2), when(("small", "state_tied"), 1),
            when(("big", "not_state_tied"), -2), when(("small", "not_state_tied"), -1),
            why=(
                "A cartel legal for a National Champion only, others as under Antitrust Enforcement (§ 6.2; the "
                "privileges spec § 4.5); a firm the state already ties to itself (National Champion, procurement "
                "contract, council seat) backs it. Government dividends +10% taken "
                "from every company, export advantage +10%."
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
            when("lab", -1), when("behind_no_lab", 1), feature("creative", -2),
            why=(
                "Innovation +5%, economic covert defense -10: what a firm invents, its neighbors copy (§ 10.3). "
                "The firm with a laboratory loses its edge; the firm behind with none copies freely. Art academies "
                "and media headquarters -10% throughput: a creative firm's catalogue is pirated."
            ),
        ),
        "law_creative_commons": row(
            feature("creative", -1),
            why=(
                "Open copyright, patents as usual (the owner, 2026-12-16): a laboratory keeps its edge and its "
                "research counts as under Traditional IP Protection, so no laboratory term. Art academies and "
                "media headquarters -5% throughput: works reach the public domain sooner."
            ),
        ),
        "law_traditional_ip_protection": row(
            when("lab", 1), feature("creative", 1),
            why=(
                "Innovation -10%, tech spread -10%, capitalists' investment contribution +5%: inventions are kept. "
                "Art academies and media headquarters +5% throughput: copyright pays a creative firm."
            ),
        ),
        "law_strict_ip_protection": row(
            when("lab", 1), when("patent_pool", 1), when("behind_no_lab", -1), feature("creative", 2),
            why=(
                "Tech spread -10%, economic covert defense +10, capitalists' contribution +10%; the throughput edge "
                "doubles and a laboratory at 80 may form a patent pool (§ 10.3). The firm behind with no "
                "laboratory is locked out. Art academies and media headquarters +10% throughput: long copyright "
                "terms are a creative firm's licensing rents."
            ),
        ),
        "law_open_source_innovation": row(
            when("lab", -1), when("behind_no_lab", 1),
            why=(
                "Open patents, copyright as usual (the owner, 2026-12-16). Innovation and tech spread +10%, worker "
                "dividends +5%: research counts a quarter more and no throughput edge (§ 10.3). A creative firm's "
                "copyright is untouched, so no creative term."
            ),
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
    # Colonial step 2b (the scoping doc's colonial point 2, the owner's go-ahead 2026-12-11): only a colonial firm (one
    # based in a colony, te_pa_ce_side 3, the "colonial_firm" condition) takes a side, for the laws that keep the
    # colonies worked for the metropole and its firms. Numbered after the trade policies (LAW_GROUPS_AFTER_TRADE).
    "lawgroup_colonization": {
        "law_no_colonial_affairs": row(
            when("colonial_firm", -1),
            why=(
                "No colonial institution: the state stops running the colonies the firm works in. Opposed, not hard: "
                "what it defends is its property, not the flag."
            ),
        ),
        "law_internal_colonization": none(
            "Settling the country's own unincorporated land: nothing for a firm based overseas."
        ),
        "law_frontier_colonization": none(
            "Pushing into neighboring decentralized land: nothing for a firm based overseas."
        ),
        "law_colonial_resettlement": row(
            when("colonial_firm", 1),
            why="Settlers and colonial institutions: a larger, steadier market where the firm is based.",
        ),
        "law_colonial_exploitation": row(
            when("colonial_firm", 2),
            why="The colonies run for extraction: cheap land, labor and concessions for the firms based there.",
        ),
        "law_neocolonialism": row(
            when("colonial_firm", 1),
            why=(
                "Independence on terms that keep foreign property (Investment effectiveness +0.25, the releases' "
                "neocolonial terms): the owner's reading, a colonial firm accepts an exit that keeps its holdings."
            ),
        ),
    },
}

# The law groups numbered after the trade policies, in LAW_TABLE's order, so a group added after the trade candidates
# were numbered moves no number a save holds (each one needs a COMPATIBLE_VERSIONS entry for the numbering before it).
LAW_GROUPS_AFTER_TRADE: tuple = ("lawgroup_colonization",)

# The laws added to a group already numbered, numbered after every other in this order, for the same reason. A new one
# goes at the end, and the version before it gets a COMPATIBLE_VERSIONS entry.
LAWS_APPENDED: tuple = (
    "law_compulsory_secondary_education",  # 2026-12-22 (#629)
    "law_sectoral_bargaining",  # 2026-12-22, the mod's one law in the Labor Associations group (#632)
)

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
#   unchampioned  the same, only for a firm that is not a National Champion (te_pa_pv_champ: the privileges spec
#              § 4.5, which moved the lawful cartel under Dirigiste Policy from the Favored posture to the grant);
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
    "law_regulated_utilities": "lawful",
    "law_dirigisme": "unchampioned",
}
# The laws whose modifier carries country_forbid_monopoly_bool: the mod's Antitrust Enforcement (common/laws/
# extra_laws.txt) and vanilla's Laissez-Faire. test_pa_cartel_side.py holds this to the laws that carry it, read from
# the mod's laws and vanilla_parsed/common/laws.json, so a new one cannot be missed.
MONOPOLY_FORBIDDING = ("law_trust_busting", "law_laissez_faire")
CARTEL_OUTLAWING_TESTS = {
    "any": (),
    "lawful": ("te_pa_cartel_lawful = yes", "NOT = { has_variable = te_pa_charter }"),
    "unchampioned": ("te_pa_cartel_lawful = yes", "NOT = { has_variable = te_pa_charter }",
                     "NOT = { has_variable = te_pa_pv_champ }"),
    "monopoly": ("has_variable = te_pa_charter",),
}


def cartel_threat_kinds(law: str) -> tuple:
    """The kinds under which the law, enacted, would outlaw a firm's cartel or take its charter: CARTEL_OUTLAWING's,
    then the monopoly kind for a law of MONOPOLY_FORBIDDING; empty for any other law."""
    kinds = (CARTEL_OUTLAWING[law],) if law in CARTEL_OUTLAWING else ()
    return kinds + (("monopoly",) if law in MONOPOLY_FORBIDDING else ())
# A firm's side on a law that would outlaw its cartel or take its charter: the most against. A cartel is always known
# (only the proof a suit needs can be missing, 2026-12-02), so its side gives nothing away.
CARTEL_SIDE = -2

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
    # colonial step 2b: the Colonization group's three gated laws, as vanilla writes them, but for the scope ROOT names
    # there (the country enacting): in a scripted trigger ROOT is the caller's, so the country is reached as prev (the
    # decentralized country's) and owner (the state's)
    "law_no_colonial_affairs": "modifier:country_disallow_law_no_colonial_affairs_bool = no",
    "law_internal_colonization": "OR = { is_country_type = colonial any_scope_state = { is_incorporated = no } }",
    "law_frontier_colonization": (
        "OR = { AND = { country_is_colonial_or_company = yes any_decentralized_country = { is_adjacent_to_country = "
        "prev } } any_scope_state = { is_homeland_of_country_cultures = owner any_neighbouring_state = { owner = { "
        "is_country_type = decentralized } } } }"
    ),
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
# Laws whose stance is never above 0 (Traditionalism, Command Economy, Restricted Child Labor, State-Controlled Unions,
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
    # colonial step 2b: the Colonization group
    "law_no_colonial_affairs": (
        "has_law_or_variant = law_type:law_council_republic trigger_if = { limit = { c:RUS ?= this "
        "has_law_or_variant = law_type:law_internal_colonization } has_journal_entry = je_social_revolution }"
    ),
    "law_internal_colonization": (
        "OR = { has_law_or_variant = law_type:law_colonial_exploitation navy_size >= 50 "
        "has_journal_entry = je_tp_pool_develop_frontier }"
    ),
    "law_frontier_colonization": (
        "NOR = { has_law_or_variant = law_type:law_colonial_exploitation has_law_or_variant = "
        "law_type:law_colonial_resettlement } trigger_if = { limit = { c:RUS ?= this has_law_or_variant = "
        "law_type:law_internal_colonization } has_journal_entry = je_social_revolution }"
    ),
    "law_colonial_resettlement": (
        "OR = { has_law_or_variant = law_type:law_colonial_exploitation navy_size >= 50 has_journal_entry = "
        "je_taming_the_north } trigger_if = { limit = { c:RUS ?= this has_law_or_variant = "
        "law_type:law_internal_colonization } has_journal_entry = je_social_revolution }"
    ),
    "law_colonial_exploitation": (
        "OR = { has_law_or_variant = law_type:law_colonial_resettlement navy_size >= 50 has_journal_entry = "
        "je_taming_the_north } trigger_if = { limit = { c:RUS ?= this has_law_or_variant = "
        "law_type:law_internal_colonization } has_journal_entry = je_social_revolution }"
    ),
    "law_neocolonialism": "has_ruling_interest_group = ig_industrialists",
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
    44548: 56,  # laws 57 to 62 (the Colonization group, LAW_GROUPS_AFTER_TRADE) appended on 2026-12-11; 1 to 56 unchanged
    74687: 62,  # Universal Translation appended to the researchable technologies on 2026-12-14 (RESEARCH_APPENDED)
    90111: 62,  # Antimatter appended to the goods on 2026-12-16 (GOODS_APPENDED)
    35226: 62,  # the Antimatter Containment Facility appended to the building types on 2026-12-17 (BUILDINGS_APPENDED)
    39595: 62,  # law 63 (Compulsory Secondary Education) appended on 2026-12-22 (LAWS_APPENDED); 1 to 62 unchanged
    15311: 63,  # law 64 (Sectoral Bargaining) appended on 2026-12-22 (LAWS_APPENDED); 1 to 63 unchanged
}

# Goods left out of the numbered goods list, so adding them renumbers nothing a save holds (the generator's version
# hashes the list): a good no firm makes, buys or is sized by.
GOODS_NOT_NUMBERED = frozenset({
    # Build Works' fixed-price good, made only by a headquarters while its firm's works run (te_pa_wk_effects.txt)
    "works_investment",
})

# The goods added after the alphabetical numbering was first saved, numbered after every other in this order, so a
# new good moves no number a save holds (as RESEARCH_APPENDED for technologies). A new one goes at the end, and the
# version before it gets a COMPATIBLE_VERSIONS entry.
GOODS_APPENDED = (
    "antimatter",  # 2026-12-16, the antimatter good (era 13); firms' Fusion Plants and Aerospace Industries buy it
)

# How many of GOODS_APPENDED a COMPATIBLE_VERSIONS entry numbered, where any: an unlisted version numbered none.
COMPATIBLE_GOODS_APPENDED: dict[int, int] = {35226: 1, 39595: 1, 15311: 1}

# The sector technologies (the technologies that unlock a sector's buildings' methods) added after the alphabetical
# numbering was first saved, numbered after every other in this order, as GOODS_APPENDED.
SECTOR_TECHS_APPENDED = (
    "antimatter_production",  # 2026-12-16: Antimatter-Catalyzed Fusion and Antimatter Upper Stages need it
)

# How many of SECTOR_TECHS_APPENDED a COMPATIBLE_VERSIONS entry numbered, where any: an unlisted version numbered none.
COMPATIBLE_SECTOR_TECHS_APPENDED: dict[int, int] = {35226: 1, 39595: 1, 15311: 1}

# The building types added to a sector after the alphabetical numbering was first saved, numbered after every other
# in this order, as GOODS_APPENDED (gen_pa_privatize numbers its building types the same way, so a works under way
# keeps its building).
BUILDINGS_APPENDED = (
    "building_antimatter_facility",  # 2026-12-17, Yoyodyne Propulsion's roster: Containment-Grade Antimatter
)

# How many of BUILDINGS_APPENDED a COMPATIBLE_VERSIONS entry numbered, where any: an unlisted version numbered none.
COMPATIBLE_BUILDINGS_APPENDED: dict[int, int] = {39595: 1, 15311: 1}

# The researchable technologies added after the alphabetical numbering was first saved, numbered after every other
# in this order (research_catalog), so a new technology moves no number a save holds. A new one goes at the end, and
# the version before it gets a COMPATIBLE_VERSIONS entry.
RESEARCH_APPENDED = (
    "universal_translation",  # 2026-12-14, culture merges across language families
)

# How many of RESEARCH_APPENDED a COMPATIBLE_VERSIONS entry numbered, where any: an unlisted version numbered none.
COMPATIBLE_RESEARCH_APPENDED: dict[int, int] = {90111: 1, 35226: 1, 39595: 1, 15311: 1}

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

# Interest groups the firms don't deal with. Service Workers is a trial, off by default (docs/systems/mod_systems/
# service_workers.md). A save holds a group's number, its place in the sorted list, so if firms are ever to know this one
# it has to be numbered after the other eight, not sorted in before the Trade Unions.
IGS_LEFT_OUT: tuple = ("ig_te_service_workers",)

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
    "ideology_corporatist_leader": (0, "Strongly approves State-Controlled Unions: owners and workers bound together "
                                       "under the state, neither side's."),
    "ideology_despotic_utopian": (0, "A dream of a perfect order, with no stance on the economic system."),
    "ideology_environmentalists": (0, "Disapproves Laissez-Faire and strongly disapproves the Extraction Economy: "
                                      "against some industries, not a socialist creed."),
    "ideology_ethno_nationalist": (0, "A creed of the nation, with no stance on the economic system."),
    "ideology_fascist": (0, "Strongly approves State-Controlled Unions and directed credit: the state over both sides."),
    "ideology_feminist": (0, "Women's rights, with no stance on the economic system."),
    "ideology_humanitarian": (0, "Care for the suffering, with no stance on the economic system."),
    "ideology_humanitarian_royalist": (0, "As the humanitarian's, under a crown."),
    "ideology_ilustrado_leader": (0, "An educated reformist elite's nationalism, with no stance on the economic system."),
    "ideology_integralist": (0, "Strongly approves State-Controlled Unions: a Catholic corporatism, neither side's."),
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
                    # researchable technology, numbered by key from 1: Plan.research), "movement" (a political
                    # movement type, numbered by key from 1: Plan.movements) or "building" (a sector building type,
                    # numbered by key from 1: Plan.buildings, te_pa_g_main's numbering)
    variable: str   # the variable holding the index
    scope: str = "container"  # the custom loc's type: a script container's variable, or a country's


# The pledges' journal entries (the owner, 2026-12-11: "tracking for the pledges via the same mechanism as vanilla
# law enactment promises (a journal entry)"; 2026-12-13, every pledge: a law, investment rights, a protected
# concession). Vanilla gives each promise an entry of its own and keeps two types of it so two can run at once
# (je_government_petition_negotiation_version and _b); a country holds one entry of a type at a time, so the mod keeps
# this many, je_te_pa_pledge_<N>, each tracking one pledge (a firm's or an organization's law, a firm's investment
# rights or protection). A pledge past the last slot waits for one to free; the firm's or the organization's page shows
# it meanwhile. A government answers at most one petition a year, so six covers what can run (the 2026-12-13 pledges
# design § 9). test_private_actors_pledge_je.py holds the entries, the buttons and the generated keys to this figure.
PLEDGE_JE_SLOTS = 6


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
    # pa7, the split of a firm's money in three (the side its law asks for, its owners' group, its executive's own): a
    # ledger line's second and third groups (43, 44), and the law at stake of each of a Politics row's three largest
    # patrons (its hover)
    NameLoc("te_pa_ledger_ig2", "ig", "te_pa_l_ig2"),
    NameLoc("te_pa_ledger_ig3", "ig", "te_pa_l_ig3"),
    NameLoc("te_pa_pv_law_1", "law", "te_pa_pv_s1"),
    NameLoc("te_pa_pv_law_2", "law", "te_pa_pv_s2"),
    NameLoc("te_pa_pv_law_3", "law", "te_pa_pv_s3"),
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
    # organizations, slice B1: the interest group whose leader an organization's attempt aimed at, staged on the
    # country for its notice (te_pa_orgv_b_notice)
    NameLoc("te_pa_org_note_ig_name", "ig", "te_pa_org_note_ig", "country"),
    # P2 of the 2026-12-03 play-test notes, What Our Firms Want (te_pa_fw_row_sync): the law, the technology and the
    # good a firm's want names, from its row
    NameLoc("te_pa_fw_law_name", "law", "te_pa_r_fw_law"),
    NameLoc("te_pa_fw_tech_name", "tech", "te_pa_r_fw_tech"),
    NameLoc("te_pa_fw_good_name", "good", "te_pa_r_fw_good"),
    # F6 of the 2026-12-07 play-test feedback: the technology a firm's last research grant went to, from its row (its
    # laboratory's card, its page's research hover)
    NameLoc("te_pa_rs_last_tech_name", "tech", "te_pa_r_rs_last_tech"),
    # Issue #2490: the firm's main building type and the good it makes, from its row (its page's Market Power section)
    NameLoc("te_pa_row_main_name", "building", "te_pa_r_main"),
    NameLoc("te_pa_row_main_good", "good", "te_pa_r_main_good"),
    # The law pledges' journal entries (the owner, 2026-12-11; te_pa_pledge_je_effects.txt): the law a firm's pledge
    # names, copied onto the country for the entry's slot (te_pa_pje_flaw_<N>), one key a slot
    *(NameLoc(f"te_pa_pje_law_{n}", "law", f"te_pa_pje_flaw_{n}", "country") for n in range(1, PLEDGE_JE_SLOTS + 1)),
)

# The law tooltip's firms (gen_law_effects_gui.py's Private Actors firms block; private_actors.md § Politics at
# Home, "The law tooltip"): for a law other than the one being enacted, each side names this many of the player's
# firms, those with the most Market Power, and counts the rest. Three, as the Politics section names a side's three
# largest for the law being enacted. The generated walk (te_pa_gen_tip_names_<side>) takes its max as $MAX$ (GW's
# emitter list is the mod's precedent for max in a tooltip walk): te_pa_lawtip_<side>_sgui passes this figure, and
# the tooltip's "and N more" line (gen_law_effects_gui.py) subtracts it; test_private_actors_politics.py holds both
# to it. The Enact button's summary passes 1 (te_pa_lawtip_lead_<side>_sgui).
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


# ---------------------------------------------------------------------------
# Privileges and Liabilities (docs/superpowers/specs/2026-12-07-pa-privileges-design.md; private_actors.md
# § Privileges and Liabilities): one row a grant, from which gen_private_actors.py writes the grants' dispatch
# (te_pa_gen_pv_*: tenure, Entrenchment, Burden, upkeep, the revocation multiple, the era names). A grant held is a
# variable on the actor whose value is the month it began (§ 4.3). A folded grant keeps its own variable, and the frame
# keeps no second record of it (§ 4.4). test_pa_privileges.py holds the table to the script.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PvGrant:
    id: str             # the short token: te_pa_pv_<id> for a new grant's variable, its loc and its values
    kind: str           # "firm" (a company's variable), "org" (an organization's, on its movement), "ca" (a
    #                     container actor's of any type, on its script container) or "bloc" (a Regional Bloc's, a
    #                     container actor of type 2: Phase 2)
    side: str           # "privilege" or "liability"
    var: str            # the variable that holds it, the month it began
    weight: int         # its size, read by Entrenchment (a privilege) or Burden (a coerced liability): 1 or 2
    # (axis, base) pairs: auth, bur (bureaucracy), exp (pounds a week), legit; summed by country. A base is a number, or
    # the name of a script value in the actor's scope (a sum that follows the actor, as Guaranteed Procurement's). A
    # bureaucracy base is a share of one institution level in the actor's country, which the generator multiplies by
    # te_pa_pv_bur_scale_value: the level there (1 a 100,000 incorporated people, at least 10) times the actor's size,
    # 0.5 to 2 (the owner, 2026-12-08: bureaucracy "is a capacity that scales with population")
    upkeep: tuple = ()
    modes: tuple = ()   # a liability's: ("coerced",), ("negotiated", "coerced"); a privilege's is ()
    revoke: tuple = (0, 0, 0)  # (Grievance, Favor, approval) at tenure 0: a privilege's revocation cost (§ 5.5)
    # Who resents it (te_pa_pv_resented): an interest group type (ig_*), an interest group trigger's name (true for
    # each group that resents it), or "demand_hostile" (the governing groups whose stance on the organization's Demand
    # is below neutral, Recognize's rule: te_pa_gen_od_ig_hostile); "" for none
    resented_by: str = ""
    # A two-mode liability whose resentment comes only while it is coerced (te_pa_pv_<id>_neg absent): Compulsory IP
    # Licensing's Industrialists, who resent an order but not a firm's own agreement
    resent_coerced: bool = False
    # A privilege that pays its government Favor when it is made (te_pa_pv_grant_pay, te_pa_gen_pv_gfv_<id>: its weight x
    # te_pa_pv_grant_favor, once in ten years a grant an actor, issue #2455). The charter and Recognize pay by rules of
    # their own (te_pa_favor_charter, te_pa_osa_recog_fv) and leave it False.
    pays_favor: bool = False
    law_priced: bool = False   # a script-only type country_pv_<id>_cost_mult moves its upkeep (§ 6.1)
    law_axes: tuple = ()       # the upkeep axes that law price moves; () every axis
    law_legit: bool = False    # a script-only type country_pv_<id>_legit_add charges legitimacy under some laws (§ 6.1)
    # A liability with both modes (§ 5.6): the upkeep axes charged only while it is coerced (te_pa_pv_<id>_neg absent),
    # and the Favor a negotiated one costs the government each year at the actor's turn
    coerced_axes: tuple = ()
    neg_favor: int = 0
    # A country-scope trigger under which the grant is covert (§ 6.2): it rolls for exposure each year and hides from
    # other countries' pages; "" for none
    covert_law: str = ""
    names: tuple = ()   # three loc keys, by era (PV_ERA_TECHS): te_pa_gen_pv_name_<id> picks one; a key repeats
    # where a name serves more than one era (most grants have one name, a few two: the owner, 2026-12-17)
    why: str = ""


# The technologies that move a grant's name to its next era (§ 6.3, E7: the engine has no era trigger): the second
# name from the first, the third from the second.
PV_ERA_TECHS: tuple = ("corporate_management", "computer_networks")
PV_GRANTS: tuple = (
    PvGrant("charter", "firm", "privilege", "te_pa_charter", 2, revoke=(3, -30, -3),
            names=("te_pa_pv_name_charter",) * 3,
            why="Grant a Charter (§ 4.4): its grandfathering and the Petty Bourgeoisie's resentment stay its own"),
    PvGrant("champ", "firm", "privilege", "te_pa_pv_champ", 2, upkeep=(("auth", 75),), revoke=(3, -30, -3), pays_favor=True,
            resented_by="ig_petty_bourgeoisie", law_priced=True,
            names=("te_pa_pv_name_champ",) * 3,
            why="National Champion (§ 7.2, grant 7): the lawful cartel under Dirigiste Policy and the immunity under "
                "National Champion Exemption, which the Favored posture gave until the spec"),
    PvGrant("seat", "firm", "privilege", "te_pa_pv_seat", 1, upkeep=(("auth", 75),), revoke=(2, -20, -2), pays_favor=True,
            resented_by="te_pa_gen_ig_business_hostile", law_priced=True,
            names=("te_pa_pv_name_seat",) * 3,
            why="Council Seat (§ 7.2, grant 1): a voice where laws are made. A Friendly Law's pressure x0.75, the press's "
                "and the foundation's ceilings higher, Connections faster; the groups hostile to business resent it"),
    PvGrant("proc", "firm", "privilege", "te_pa_pv_proc", 1,
            upkeep=(("exp", "te_pa_pv_proc_week_value"), ("auth", 25)), revoke=(2, -20, -2), pays_favor=True,
            law_priced=True, law_axes=("auth",),
            names=("te_pa_pv_name_proc",) * 3,
            why="Guaranteed State Procurement (§ 7.2, grant 3): the state an assured buyer. Its weekly sum follows the "
                "firm's share of the country's building levels and is paid into its Funds; a law prices its authority, "
                "not the contract. Weight 1 (the owner, 2026-12-08), 2 until then; its revocation a weight-1 grant's since"),
    # The firm privileges of 2026-12-08 (PR 2 of the owner's eight-a-side plan): the owner's choices of that day.
    PvGrant("rsg", "firm", "privilege", "te_pa_pv_rsg", 1, upkeep=(("bur", -0.5),), revoke=(2, -20, -2),
            pays_favor=True, resented_by="te_pa_gen_ig_business_hostile",
            names=("te_pa_pv_name_rsg",) * 3,
            why="Regulatory Self-Governance: the industry writes and polices its own rules. Its captured regulator's "
                "ceiling +20 and no audit of it; it gives the state's bureaucracy back, half an institution level "
                "for a firm of middling size (a tenth until the owner's 5x of every grant's bureaucracy, 2026-12-09), a "
                "negative upkeep; never beside Special Oversight; "
                "the groups hostile to business resent it"),
    PvGrant("ext", "firm", "privilege", "te_pa_pv_ext", 2, upkeep=(("auth", 75),), revoke=(3, -30, -3),
            pays_favor=True,
            names=("te_pa_pv_name_ext",) * 3,
            why="Extraterritorial Administrative Charter: the firm governs where it trades. Its concessions' ceilings "
                "+20, their Trouble halved, one concession more than its size allows, Boldness +10; only for a firm "
                "with a concession abroad or a country of its own, which holds it from the start (the East India "
                "Company, the Hudson's Bay Company: the owner, 2026-12-08)"),
    PvGrant("tax", "firm", "privilege", "te_pa_pv_tax", 1, upkeep=(("exp", "te_pa_pv_tax_week_value"),),
            revoke=(2, -20, -2), pays_favor=True, resented_by="ig_petty_bourgeoisie",
            names=("te_pa_pv_name_tax",) * 3,
            why="Tax Exemption: its Funds grow half again as fast, the treasury paying the extra each week, and Cheaper "
                "Inputs ignores the import tariffs on its inputs (the owner: \"money is the central motivator of "
                "firms\"); not under Command Economy or Cooperative Ownership; the Petty Bourgeoisie resent it"),
    PvGrant("llc", "firm", "privilege", "te_pa_pv_llc", 1, upkeep=(("auth", 25),), revoke=(2, -20, -2),
            pays_favor=True,
            names=("te_pa_pv_name_llc_1", "te_pa_pv_name_llc_2", "te_pa_pv_name_llc_2"),
            why="Limited Liability Charter: its owners risk only what they put in. Boldness +20, half the wait between "
                "its looks for a new concession, half as fast a retreat when it fails (the owner asked for more "
                "Boldness or shorter waits in place of a shield from the courts); not under Command Economy or "
                "Cooperative Ownership"),
    PvGrant("ovs", "firm", "liability", "te_pa_pv_ovs", 1, upkeep=(("bur", 1.0), ("auth", 50)),
            modes=("negotiated", "coerced"), law_priced=True, law_axes=("bur",), coerced_axes=("auth",), neg_favor=8,
            names=("te_pa_pv_name_ovs",) * 3,
            why="Special Oversight (§ 7.2, grant 2), a firm's: its secrets' exposure +20 at full, ramped over a year (the "
                "larger of it and an inquiry's), its captured regulator's ceiling -15, its open campaign money's cap "
                "halved"),
    PvGrant("gold", "firm", "liability", "te_pa_pv_gold", 1, upkeep=(("bur", 0.5),), modes=("negotiated", "coerced"),
            law_priced=True, neg_favor=8,
            names=("te_pa_pv_name_gold",) * 3,
            why="Golden Share (§ 7.2, grant 5): a fifth of a quarter's earnings outside its cartel's rents to the "
                "treasury each quarter, by the Levy's route; Boldness -5"),
    PvGrant("ip", "firm", "liability", "te_pa_pv_ip", 1, upkeep=(("auth", "te_pa_pv_ip_auth_value"),),
            modes=("negotiated", "coerced"), law_priced=True, coerced_axes=("auth",), neg_favor=8,
            resented_by="ig_industrialists", resent_coerced=True,
            names=("te_pa_pv_name_ip",) * 3,
            why="Compulsory IP Licensing (§ 7.2, grant 4): its laboratory works where the state researches, its research "
                "x1.25, its laboratory's edge halved, its laboratory's and cartel's ceilings -10, A Technical Lead "
                "x0.75; the Industrialists resent it imposed"),
    PvGrant("levy", "firm", "liability", "te_pa_levy", 1, modes=("coerced",),
            names=("te_pa_pv_name_levy",) * 3,
            why="Levy on Rents (§ 4.4): lifting it costs nothing; its base is the firm's rate (call 28)"),
    # The firm liabilities of 2026-12-08 (PR 3 of the owner's eight-a-side plan): what nothing else restrains, the
    # firm's reach abroad, its pricing as a utility, its workforce and its politics.
    PvGrant("scr", "firm", "liability", "te_pa_pv_scr", 1, upkeep=(("bur", 0.5), ("auth", 50)),
            modes=("negotiated", "coerced"), coerced_axes=("auth",), neg_favor=8,
            names=("te_pa_pv_name_scr",) * 3,
            why="Investment Screening: the state vets what the firm takes abroad. No new concession, its concessions' "
                "ceilings -15, Security Abroad's pressure halved, no petition for protection abroad; never beside an "
                "Extraterritorial Charter (the owner: \"Investment Screening for this last one\")"),
    PvGrant("util", "firm", "liability", "te_pa_pv_util", 1, upkeep=(("bur", 0.5), ("auth", 50)),
            modes=("negotiated", "coerced"), law_priced=True, coerced_axes=("auth",), neg_favor=8,
            names=("te_pa_pv_name_util",) * 3,
            why="Public Utility Designation: a utility's prices are set for it. Only a firm of the infrastructure or "
                "power sectors, not under Laissez-Faire; its cartel's ceiling held to 20, Dominance's pressure "
                "halved, and by agreement a regulated return, Survival's pressure halved; cheaper under Regulated "
                "Utilities and Interventionism"),
    PvGrant("lcd", "firm", "liability", "te_pa_pv_lcd", 1, upkeep=(("bur", 0.5), ("auth", 50)),
            modes=("negotiated", "coerced"), coerced_axes=("auth",), neg_favor=8,
            resented_by="ig_industrialists", resent_coerced=True,
            names=("te_pa_pv_name_lcd",) * 3,
            why="Labor Consent Decree: the firm answers to inspectors for how it treats its workers. Its company "
                "towns can't be harsh (a harsh one turns mild at its quarter) and it can't break strikes; not under "
                "Command Economy or Cooperative Ownership; the Industrialists resent it imposed (the owner: \"Great "
                "ideas!\", the workforce being what no other grant restrained)"),
    PvGrant("pol", "firm", "liability", "te_pa_pv_pol", 1, upkeep=(("auth", 50),), modes=("coerced",),
            names=("te_pa_pv_name_pol",) * 3,
            why="Political Activity Bar: the firm keeps out of politics. No campaign money, no petition and no "
                "campaign for a law, A Friendly Law's pressure halved; never beside a Council Seat; imposed only"),
    PvGrant("recog", "org", "privilege", "te_pa_org_recog", 1, revoke=(2, -30, 0),
            names=("te_pa_pv_name_recog",) * 3,
            why="Recognize (§ 4.4): Revoke's cost today is the base"),
    PvGrant("pat", "org", "privilege", "te_pa_pv_pat", 1, upkeep=(("bur", 1.0), ("auth", 50)), revoke=(2, -20, -2),
            pays_favor=True,
            resented_by="demand_hostile", law_priced=True, law_legit=True,
            names=("te_pa_pv_name_pat",) * 3,
            why="Patronage Appointments (§ 7.2, grant 1, the organizations' Council Seat: call 6): its people in office. "
                "Militancy -15, Connections faster, the open body's ceiling higher and the cells' and wing's lower, its "
                "movement calmer and its group pleased; legitimacy under the laws of a merit bureaucracy"),
    PvGrant("media", "org", "privilege", "te_pa_pv_media", 1, upkeep=(("auth", 50),), revoke=(2, -20, -2),
            pays_favor=True,
            law_priced=True, law_legit=True,
            names=("te_pa_pv_name_media_1", "te_pa_pv_name_media_2", "te_pa_pv_name_media_2"),
            why="State Media Access (§ 7.2, grant 6): its movement's attraction +0.10, more with Mass Media and Social "
                "Media, Standing's anchor +10; dearer, and legitimacy, under the laws that protect speech"),
    # The organization privileges of 2026-12-09 (PR 4 of the owner's eight-a-side plan): a monopoly of
    # representation, money, a policing role, a share of administration and a guaranteed voice. The owner's answers:
    # Deputization's cuts fall on every other organization, Exclusive Representation's rivals are the organizations
    # backing the same group, Delegated Administration gives bureaucracy and Guaranteed Representation counts as in
    # government.
    PvGrant("excl", "org", "privilege", "te_pa_pv_excl", 2, upkeep=(("auth", 75),), revoke=(3, -30, -3),
            pays_favor=True, resented_by="demand_hostile", law_priced=True,
            names=("te_pa_pv_name_excl",) * 3,
            why="Exclusive Representation: the one body the state deals with for its group. Its open body's ceiling "
                "+20, its dues x1.5, militancy -5; every other organization backing its group has its open body's "
                "ceiling -15 and can't be recognized. Only for a recognized organization whose group no other "
                "recognized organization backs; cheaper under State-Controlled Unions"),
    PvGrant("fund", "org", "privilege", "te_pa_pv_fund", 1, upkeep=(("exp", "te_pa_pv_fund_week_value"),),
            revoke=(2, -20, -2), pays_favor=True, resented_by="demand_hostile",
            names=("te_pa_pv_name_fund",) * 3,
            why="Public Funding: the treasury pays it half its dues again each year, credited at its quarter, and "
                "militancy -5; only at Moderate or Militant"),
    PvGrant("dep", "org", "privilege", "te_pa_pv_dep", 2, upkeep=(("auth", 75),), revoke=(3, -30, -3),
            pays_favor=True, resented_by="demand_hostile",
            names=("te_pa_pv_name_dep",) * 3,
            why="Auxiliary Deputization: its armed wing a lawful auxiliary. The wing is open at any stage and never "
                "secret, its ceiling +20, and its leaders can't be prosecuted; every other organization's cells and "
                "armed wing have their ceilings -10. Only at Moderate or Militant, not under Anarchy"),
    PvGrant("adm", "org", "privilege", "te_pa_pv_adm", 2, upkeep=(("bur", -0.75),), revoke=(3, -30, -3),
            pays_favor=True, resented_by="demand_hostile",
            names=("te_pa_pv_name_adm",) * 3,
            why="Delegated Administration: it runs services for its members. It gives bureaucracy back, its open "
                "body's ceiling +15, Connections faster, Standing +10, militancy -10; only for a recognized "
                "organization"),
    PvGrant("rsv", "org", "privilege", "te_pa_pv_rsv", 2, upkeep=(("auth", 75),), revoke=(3, -30, -3),
            pays_favor=True, resented_by="demand_hostile",
            names=("te_pa_pv_name_rsv",) * 3,
            why="Guaranteed Representation: seats of its own. It counts as in government for its militancy and its "
                "Standing, its group's clout +10%, and half the wait after a refused Demand; not under Anarchy"),
    PvGrant("ovo", "org", "liability", "te_pa_pv_ovo", 1, upkeep=(("bur", 1.0), ("auth", 50)),
            modes=("negotiated", "coerced"), law_priced=True, law_axes=("bur",), coerced_axes=("auth",), neg_favor=8,
            covert_law="te_pa_pv_ovo_covert_law",
            names=("te_pa_pv_name_ovo",) * 3,
            why="Special Oversight (§ 7.2, grant 2), an organization's: its exposure +20 at full, ramped over a year (the "
                "larger of it and an inquiry's), its cells' ceiling -10; covert under Guaranteed Liberties or Strong "
                "Privacy Rights"),
    PvGrant("thr", "org", "liability", "te_pa_pv_thr", 1, upkeep=(("auth", 50),), modes=("coerced",),
            law_priced=True, covert_law="te_pa_pv_thr_covert_law",
            names=("te_pa_pv_name_thr_1", "te_pa_pv_name_thr_2", "te_pa_pv_name_thr_2"),
            why="Targeted Throttling (§ 7.2, grant 6): its movement's attraction -0.10, more with Mass Media and Social "
                "Media, its open body's ceiling -10; covert under Protected Speech, Right of Assembly, Open Government "
                "or Net Neutrality"),
    # The organization liabilities of 2026-12-09 (PR 5 of the owner's eight-a-side plan): what nothing else restrains,
    # its people's office, the street, its money, direct action and its politics. Names: the owner's set B for the
    # street ("let's do this"); a Public-Office Ban cuts Connections hard (the owner: "much lower, not just a little").
    PvGrant("pob", "org", "liability", "te_pa_pv_pob", 1, upkeep=(("auth", 50),), modes=("coerced",),
            names=("te_pa_pv_name_pob",) * 3,
            why="Public-Office Ban: its people may hold no office. It counts as shut out of government even while its "
                "group governs, and its Connections grow a quarter as fast; never beside Patronage Appointments or "
                "Guaranteed Representation"),
    PvGrant("asm", "org", "liability", "te_pa_pv_asm", 1, upkeep=(("auth", 50),), modes=("coerced",),
            law_priced=True,
            names=("te_pa_pv_name_asm",) * 3,
            why="Assembly and Uniform Restrictions: no Rally, March or Street Fight, a paramilitary's armed wing hidden "
                "until it is Armed, its open body's ceiling -10; never beside Auxiliary Deputization; dearer under "
                "Right of Assembly"),
    PvGrant("frz", "org", "liability", "te_pa_pv_frz", 1, upkeep=(("bur", 0.5),), modes=("coerced",),
            names=("te_pa_pv_name_frz",) * 3,
            why="Asset Freeze: half its dues are withheld, and its holdings cost 50% more to build; never beside "
                "Public Funding. A ban leaves it in force"),
    PvGrant("inj", "org", "liability", "te_pa_pv_inj", 1, upkeep=(("bur", 0.5), ("auth", 50)),
            modes=("negotiated", "coerced"), coerced_axes=("auth",), neg_favor=8,
            names=("te_pa_pv_name_inj",) * 3,
            why="Direct-Action Injunction: no Strike, Boycott, Disobedience or Parallel Administration; by agreement, "
                "a no-strike pledge"),
    PvGrant("neu", "org", "liability", "te_pa_pv_neu", 1, upkeep=(("bur", 0.5), ("auth", 50)),
            modes=("negotiated", "coerced"), coerced_axes=("auth",), neg_favor=8,
            names=("te_pa_pv_name_neu",) * 3,
            why="Political Neutrality Covenant: no petition for its Demand or recognition, no campaign money; imposed, "
                "its Standing rests 10 lower, which an agreement spares it; never beside Guaranteed Representation"),
    PvGrant("ban", "org", "liability", "te_pa_org_banned", 2, modes=("coerced",),
            names=("te_pa_pv_name_ban",) * 3,
            why="Ban It (§ 4.4): Lift the Ban keeps its Favor once in ten years"),
    # Phase 2's Regional Blocs (plan docs/superpowers/plans/2026-12-10-pa-regional-blocs.md, slice c3a): a bloc's
    # privileges, on its script container (te_rb_effects.txt § Grants). Each answers one of its aims (te_rb_aim 1-4), so
    # while it holds that aim adds no Leverage, and raises a holding's ceiling. A bloc has no interest group of its own,
    # so revoking one costs no approval. A unitary country's provincial lobby may hold only the Regional Veto (the
    # Caucus's grant: the owner, 2026-12-10).
    PvGrant("fis", "bloc", "privilege", "te_pa_pv_fis", 2, upkeep=(("auth", 50),), revoke=(3, -30, 0), pays_favor=True,
            names=("te_pa_pv_name_fis",) * 3,
            why="Fiscal Autonomy: its states keep more of what they raise. Their tax capacity -10%, its Fiscal Share aim "
                "met, its Regional Administration's ceiling +15"),
    PvGrant("blk", "bloc", "privilege", "te_pa_pv_blk", 1, upkeep=(("exp", "te_pa_pv_blk_week_value"),),
            revoke=(2, -20, 0), pays_favor=True,
            names=("te_pa_pv_name_blk",) * 3,
            why="Block Grants: the treasury pays the region a share of its own output each year (a hundredth of its "
                "states' GDP), its Regional Development aim met, its Development Board's ceiling +20"),
    PvGrant("rco", "bloc", "privilege", "te_pa_pv_rco", 1, upkeep=(("auth", 25),), revoke=(2, -20, 0), pays_favor=True,
            names=("te_pa_pv_name_rco",) * 3,
            why="Regulatory Carve-Out: the region opts out of the national law it most dislikes. Its Policy Alignment "
                "aim met, its Regional Administration's ceiling +10"),
    PvGrant("veto", "bloc", "privilege", "te_pa_pv_veto", 2, upkeep=(("auth", 75),), revoke=(3, -30, 0),
            pays_favor=True,
            names=("te_pa_pv_name_veto",) * 3,
            why="Upper-House / Regional Veto: the region's seats can stop a national law. Its Jurisdictional Autonomy "
                "aim met, its Regional Caucus's ceiling +20, Leverage +10; the one grant a unitary country's lobby "
                "may hold"),
    PvGrant("lpc", "bloc", "privilege", "te_pa_pv_lpc", 1, upkeep=(("auth", 25),), revoke=(2, -20, 0), pays_favor=True,
            names=("te_pa_pv_name_lpc",) * 3,
            why="Local Police Control: the region's own police keep order in its states. Its State Guard's ceiling "
                "+20 and its calm half again as strong; Phase 3's criminal networks read it"),
    # A bloc's liabilities (slice c3b): each imposed on it (no agreement: a bloc has no board to sign one), Grievance +1
    # and Favor's hostile action when imposed, its weight on Burden, whose Grievance comes at its turn. A unitary
    # country's lobby may bear any of them (the owner, 2026-12-10: "the Caucus-related grant and liabilities").
    PvGrant("icp", "bloc", "liability", "te_pa_pv_icp", 1, upkeep=(("bur", 0.5),), modes=("coerced",),
            names=("te_pa_pv_name_icp",) * 3,
            why="Interstate Commerce Preemption: national rules for trade across the region's borders. Its Development "
                "Board's ceiling -15; never beside a Regulatory Carve-Out"),
    PvGrant("rcl", "bloc", "liability", "te_pa_pv_rcl", 1, upkeep=(("auth", 50),), modes=("coerced",),
            names=("te_pa_pv_name_rcl",) * 3,
            why="Revenue Clawback: the capital takes back revenue the region raised. Its states' tax capacity +5%, its "
                "Regional Administration's ceiling -15; never beside Fiscal Autonomy"),
    PvGrant("cgr", "bloc", "liability", "te_pa_pv_cgr", 1, upkeep=(("auth", 25),), modes=("coerced",),
            names=("te_pa_pv_name_cgr",) * 3,
            why="Conditional Grants: the region's funds hang on its compliance with national law. No Non-Compliance "
                "may begin, Leverage -10"),
    PvGrant("rcv", "bloc", "liability", "te_pa_pv_rcv", 2, upkeep=(("bur", 1.0), ("auth", 75)), modes=("coerced",),
            names=("te_pa_pv_name_rcv",) * 3,
            why="Federal Receivership / Direct Rule: the capital runs the region. Every holding's ceiling is 0 and the "
                "Board and Guard act on no state, a Non-Compliance ends and none may begin"),
    # The bloc's privileges of 2026-12-11 (eight a side, docs/superpowers/specs/2026-12-11-rb-grants-eight-design.md):
    # a way in for a unitary country's lobby, the region's economy and its place in government.
    PvGrant("hrc", "bloc", "privilege", "te_pa_pv_hrc", 2, upkeep=(("auth", 50),), revoke=(3, -30, 0), pays_favor=True,
            names=("te_pa_pv_name_hrc",) * 3,
            why="Home Rule Charter: an elected assembly of the region's own. A unitary country's lobby may hold it, and "
                "with it its Regional Administration (at the unitary third) and a share of the drag's relief, as a "
                "federal bloc's; elsewhere its Regional Administration's ceiling +10. Its Jurisdictional Autonomy aim "
                "met; never beside Appointed Governors"),
    PvGrant("sez", "bloc", "privilege", "te_pa_pv_sez", 1, upkeep=(("auth", 25), ("bur", 0.5)), revoke=(2, -20, 0),
            pays_favor=True,
            names=("te_pa_pv_name_sez_1", "te_pa_pv_name_sez_1", "te_pa_pv_name_sez_2"),
            why="Special Economic Zone: investment on easier terms. Construction +10% in its states, its Development "
                "Board's ceiling +10, its Regional Development aim met"),
    PvGrant("min", "bloc", "privilege", "te_pa_pv_min", 1, upkeep=(("auth", 50),), revoke=(2, -20, 0), pays_favor=True,
            names=("te_pa_pv_name_min",) * 3,
            why="Regional Affairs Ministry: a cabinet seat for the region. Its cooperation +0.15, its Standing rests 10 "
                "higher, its Regional Caucus's ceiling +5; a unitary country's lobby may hold it"),
    # The bloc's liabilities of 2026-12-11 (eight a side): the Caucus, the Administration, the Guard and the cost of
    # national programs, each the counter of a privilege.
    PvGrant("rap", "bloc", "liability", "te_pa_pv_rap", 1, upkeep=(("auth", 50),), modes=("coerced",),
            names=("te_pa_pv_name_rap",) * 3,
            why="Reapportionment: the region's seats are redrawn. Its Regional Caucus's ceiling -20, Regional Leverage "
                "-5; never beside the Regional Veto"),
    PvGrant("apg", "bloc", "liability", "te_pa_pv_apg", 1, upkeep=(("auth", 50),), modes=("coerced",),
            names=("te_pa_pv_name_apg",) * 3,
            why="Appointed Governors: the capital names the region's governors. Its Regional Administration's ceiling "
                "-15 and no part of its cooperation, Regional Leverage -10; never beside a Home Rule Charter"),
    PvGrant("gfd", "bloc", "liability", "te_pa_pv_gfd", 1, upkeep=(("auth", 25),), modes=("coerced",),
            names=("te_pa_pv_name_gfd_1", "te_pa_pv_name_gfd_2", "te_pa_pv_name_gfd_2"),
            why="Guard Federalization: the State Guard answers to the capital. Its ceiling -20, and Federal "
                "Enforcement costs no more for it; never beside Local Police Control"),
    PvGrant("ufm", "bloc", "liability", "te_pa_pv_ufm", 1, upkeep=(("auth", 25), ("bur", -0.5)), modes=("coerced",),
            names=("te_pa_pv_name_ufm",) * 3,
            why="Unfunded Mandates: national programs the region must pay for. Its income halved, and the country "
                "gets half an institution level's bureaucracy back"),
    # Phase 3's Criminal Network (plan docs/superpowers/plans/2026-12-11-pa-criminal-networks.md step 4a; the agreed
    # design, spec Appendix B item 6): its privileges, informal toleration on its script container (te_crim_effects.txt
    # § Step 4a). Each is covert for as long as it holds (te_crim_pv_covert_law): a roll at its turn, at a chance the
    # Right to Information law sets, exposes it as a scandal (an Informant Network's lighter). A network has no interest
    # group of its own, so revoking one costs no approval.
    PvGrant("trc", "crim", "privilege", "te_pa_pv_trc", 2, upkeep=(("auth", 50),), revoke=(3, -30, 0), pays_favor=True,
            covert_law="te_crim_pv_covert_law",
            names=("te_pa_pv_name_trc",) * 3,
            why="Informal Truce: the police look the other way. Heat's target -20 and the turf war in its states halved, "
                "its Rackets' ceiling +10, so more tax lost"),
    PvGrant("cor", "crim", "privilege", "te_pa_pv_cor", 1, upkeep=(("auth", 25),), revoke=(2, -20, 0), pays_favor=True,
            covert_law="te_crim_pv_covert_law",
            names=("te_pa_pv_name_cor",) * 3,
            why="Protected Smuggling Corridor: goods through embargoes and wars. Its Pipeline's ceiling +20"),
    PvGrant("inf", "crim", "privilege", "te_pa_pv_inf", 1, upkeep=(("auth", 25),), revoke=(2, -20, 0), pays_favor=True,
            covert_law="te_crim_pv_covert_law",
            names=("te_pa_pv_name_inf",) * 3,
            why="Informant Network: its people inform on armed organizations, for leniency. Every organization's chance "
                "of exposure +10, +20 with a Ministry of Intelligence; the network's Exposure -10; each organization "
                "with an armed wing or a network Grievance +1 when made; its scandal half as long"),
    PvGrant("mch", "crim", "privilege", "te_pa_pv_mch", 2, upkeep=(("auth", 25),), revoke=(3, -30, 0), pays_favor=True,
            covert_law="te_crim_pv_covert_law",
            names=("te_pa_pv_name_mch",) * 3,
            why="Political Machine Deal: its fixers bring out the vote for the government. Legitimacy up to +10 by its "
                "Connections, its Bought Officials' ceiling +15"),
    PvGrant("vic", "crim", "privilege", "te_pa_pv_vic", 1, upkeep=(("auth", 25),), revoke=(2, -20, 0), pays_favor=True,
            covert_law="te_crim_pv_covert_law",
            names=("te_pa_pv_name_vic",) * 3,
            why="Tolerated Vice Districts: rackets taxed as semi-legal trade. Heat's target -10, the Rackets' tax loss "
                "in its states halved, its income -20%"),
    PvGrant("len", "crim", "privilege", "te_pa_pv_len", 1, upkeep=(("auth", "te_pa_pv_len_auth_value"),),
            revoke=(2, -20, 0), pays_favor=True, covert_law="te_crim_pv_covert_law",
            names=("te_pa_pv_name_len",) * 3,
            why="Leniency for Cooperation: plea deals. Heat's target -10, its Exposure +15, its Standing -3 a year; "
                "half the upkeep under Rehabilitation or Restorative Justice"),
    PvGrant("mus", "crim", "privilege", "te_pa_pv_mus", 1, upkeep=(("auth", 25),), revoke=(2, -20, 0), pays_favor=True,
            covert_law="te_crim_pv_covert_law",
            names=("te_pa_pv_name_mus",) * 3,
            why="Hired Muscle: the state hires its toughs to break strikes. The Trade Unions' clout -10%, Heat's "
                "target +10, its income +10%; only from the Organized stage"),
    PvGrant("dna", "crim", "privilege", "te_pa_pv_dna", 1, upkeep=(("auth", 25),), revoke=(2, -20, 0), pays_favor=True,
            covert_law="te_crim_pv_covert_law",
            names=("te_pa_pv_name_dna",) * 3,
            why="Deniable Asset: its smugglers run errands abroad for the intelligence service. Connections +3 a year, "
                "its Exposure -5; only under the Ministry of Intelligence, and it lapses when the Ministry goes"),
    # its liabilities (step 4b): enforcement regimes, imposed only, as a bloc's (a network has no board to sign
    # anything); what each does is read where it acts (te_crim_pv_values.txt)
    PvGrant("stf", "crim", "liability", "te_pa_pv_stf", 1, upkeep=(("auth", "te_pa_pv_stf_auth_value"),),
            modes=("coerced",),
            names=("te_pa_pv_name_stf",) * 3,
            why="Special Task Force: a standing unit with wiretaps on the network. Its Exposure +15; upkeep 50 "
                "authority, 25 under Intrusive Surveillance and 75 under Strong Privacy Rights"),
    PvGrant("afo", "crim", "liability", "te_pa_pv_afo", 1, upkeep=(("auth", 25),), modes=("coerced",),
            names=("te_pa_pv_name_afo",) * 3,
            why="Asset Forfeiture: the state seizes what crime buys. Its income x0.75, and Money Laundering earns half "
                "the Connections"),
    PvGrant("wit", "crim", "liability", "te_pa_pv_wit", 1, upkeep=(("auth", 25),), modes=("coerced",),
            names=("te_pa_pv_name_wit",) * 3,
            why="Witness Protection: the state hides those who testify. No Intimidate, and Prosecute takes x1.25"),
    PvGrant("mcr", "crim", "liability", "te_pa_pv_mcr", 2, upkeep=(("auth", 100),), modes=("coerced",),
            names=("te_pa_pv_name_mcr",) * 3,
            why="Militarized Crackdown: troops on the streets. Its Enforcers' ceiling -25, its Heat's target +10, "
                "turmoil hits its states 10% harder; never beside an Informal Truce"),
    PvGrant("aml", "crim", "liability", "te_pa_pv_aml", 1, upkeep=(("bur", 0.5),), modes=("coerced",),
            names=("te_pa_pv_name_aml_1", "te_pa_pv_name_aml_1", "te_pa_pv_name_aml_2"),
            why="Anti-Money-Laundering Mandate: banks must report where money comes from. Its Pipeline's ceiling -10, "
                "its income x0.85, and Money Laundering earns no Connections"),
    PvGrant("cus", "crim", "liability", "te_pa_pv_cus", 1, upkeep=(("auth", 25),), modes=("coerced",),
            names=("te_pa_pv_name_cus",) * 3,
            why="Customs Inspection Regime: every cargo searched. Its Pipeline's ceiling -25, and the ports in its "
                "coastal states work 10% slower; never beside a Protected Smuggling Corridor"),
    PvGrant("csp", "crim", "liability", "te_pa_pv_csp", 2, upkeep=(("auth", 50),), modes=("coerced",),
            names=("te_pa_pv_name_csp",) * 3,
            why="Conspiracy Statute: membership itself is a crime. Prosecute also takes its known Bought Officials, "
                "and its Bought Officials and Connections shield it half as much"),
    PvGrant("acc", "crim", "liability", "te_pa_pv_acc", 1, upkeep=(("bur", 1.0),), modes=("coerced",),
            names=("te_pa_pv_name_acc",) * 3,
            why="Anti-Corruption Commission: a standing Purge. Its Bought Officials' ceiling -20 and its Exposure +5"),
)
# The grant picker (docs/superpowers/specs/2026-12-08-pa-grant-picker-design.md): how each grant shows on the actor's
# page, one row a grant in PV_GRANTS' order (test_pa_privileges.py's PickerTableTest). gen_private_actors.py writes from
# both tables the tiles and the popup's sections (gui/te_pa_grants_generated.gui), their figure strings and the "with
# it" values. A row of the popup is a loc key te_pa_pvg_<id>_<row> (its label), <key>_v (its figure) and, where the
# row's flag is True, <key>_tt (its hover), hand-written in te_miscellaneous_l_english.yml.


@dataclass(frozen=True)
class PvPick:
    id: str             # the grant's id in PV_GRANTS
    icon: str           # the tile's and the popup's texture, pv_<id> of the icon pipeline's pa category (private_actors_gui_icons.md)
    # The buttons, in order: (role, scripted GUI, button text key, button hover key). A privilege's roles are grant and
    # revoke; a two-mode liability's neg, imp and lift; a one-mode liability's imp and lift. Each is the scripted GUI the
    # card's button was, with its hover.
    actions: tuple
    now_rows: tuple = ()    # (row, has hover): the grant's own rows under On Granting (On Imposing)
    year_rows: tuple = ()   # under While in Force, after the upkeep
    age_rows: tuple = ()    # under Over Time
    # The Favor a grant pays when made, where it pays by a rule of its own (the charter's and Recognize's, PvGrant's
    # pays_favor False): (its amount, the actor-scope trigger under which it pays now). None: none, or the frame's.
    favor: tuple = None
    # A liability's Imposed column names the group whose approval imposing it costs, and the points (te_pa_sa_cost's
    # full size: te_pa_sa_backers_pts). False where imposing it costs approval by a rule of its own (the ban's).
    imp_appr: bool = True


_ICONS = "gfx/interface/icons/"
PV_PICKER: tuple = (
    PvPick("charter", _ICONS + "private_actors_icons/pv_charter.dds",
           (("grant", "te_pa_sa_charter_sgui", "te_pa_sa_charter_btn", "te_pa_sa_charter_btn_tt"),
            ("revoke", "te_pa_pv_charter_revoke_sgui", "te_pa_pv_charter_revoke_btn", "te_pa_pv_charter_revoke_btn_tt")),
           now_rows=(("conn", False), ("resent", True)), year_rows=(("mono", True), ("cartel", True)),
           favor=("te_pa_favor_charter", "OR = { NOT = { has_variable = te_pa_fv_charter_month } "
                                         "var:te_pa_fv_charter_month <= te_pa_fv_again_cut }")),
    PvPick("champ", _ICONS + "private_actors_icons/pv_champ.dds",
           (("grant", "te_pa_pv_champ_grant_sgui", "te_pa_pv_champ_grant_btn", "te_pa_pv_champ_grant_btn_tt"),
            ("revoke", "te_pa_pv_champ_revoke_sgui", "te_pa_pv_champ_revoke_btn", "te_pa_pv_champ_revoke_btn_tt")),
           year_rows=(("lawful", True), ("immune", True))),
    PvPick("seat", _ICONS + "private_actors_icons/pv_seat.dds",
           (("grant", "te_pa_pv_seat_grant_sgui", "te_pa_pv_seat_grant_btn", "te_pa_pv_seat_grant_btn_tt"),
            ("revoke", "te_pa_pv_seat_revoke_sgui", "te_pa_pv_seat_revoke_btn", "te_pa_pv_seat_revoke_btn_tt")),
           year_rows=(("goal_law", True), ("ceil_press", True), ("ceil_found", False), ("conn", False))),
    PvPick("proc", _ICONS + "private_actors_icons/pv_proc.dds",
           (("grant", "te_pa_pv_proc_grant_sgui", "te_pa_pv_proc_grant_btn", "te_pa_pv_proc_grant_btn_tt"),
            ("revoke", "te_pa_pv_proc_revoke_sgui", "te_pa_pv_proc_revoke_btn", "te_pa_pv_proc_revoke_btn_tt")),
           year_rows=(("goal_surv", True), ("goal_market", False))),
    PvPick("rsg", _ICONS + "private_actors_icons/pv_rsg.dds",
           (("grant", "te_pa_pv_rsg_grant_sgui", "te_pa_pv_rsg_grant_btn", "te_pa_pv_rsg_grant_btn_tt"),
            ("revoke", "te_pa_pv_rsg_revoke_sgui", "te_pa_pv_rsg_revoke_btn", "te_pa_pv_rsg_revoke_btn_tt")),
           year_rows=(("ceil", True), ("audit", False))),
    PvPick("ext", _ICONS + "private_actors_icons/pv_ext.dds",
           (("grant", "te_pa_pv_ext_grant_sgui", "te_pa_pv_ext_grant_btn", "te_pa_pv_ext_grant_btn_tt"),
            ("revoke", "te_pa_pv_ext_revoke_sgui", "te_pa_pv_ext_revoke_btn", "te_pa_pv_ext_revoke_btn_tt")),
           year_rows=(("ceil", True), ("trouble", False), ("cap", False), ("bold", False))),
    PvPick("tax", _ICONS + "private_actors_icons/pv_tax.dds",
           (("grant", "te_pa_pv_tax_grant_sgui", "te_pa_pv_tax_grant_btn", "te_pa_pv_tax_grant_btn_tt"),
            ("revoke", "te_pa_pv_tax_revoke_sgui", "te_pa_pv_tax_revoke_btn", "te_pa_pv_tax_revoke_btn_tt")),
           year_rows=(("funds", True), ("inputs", True))),
    PvPick("llc", _ICONS + "private_actors_icons/pv_llc.dds",
           (("grant", "te_pa_pv_llc_grant_sgui", "te_pa_pv_llc_grant_btn", "te_pa_pv_llc_grant_btn_tt"),
            ("revoke", "te_pa_pv_llc_revoke_sgui", "te_pa_pv_llc_revoke_btn", "te_pa_pv_llc_revoke_btn_tt")),
           year_rows=(("bold", False), ("again", True), ("retrench", True))),
    PvPick("ovs", _ICONS + "private_actors_icons/pv_ovs.dds",
           (("neg", "te_pa_pv_ovs_neg_sgui", "te_pa_pv_ovs_neg_btn", "te_pa_pv_ovs_neg_btn_tt"),
            ("imp", "te_pa_pv_ovs_imp_sgui", "te_pa_pv_ovs_imp_btn", "te_pa_pv_ovs_imp_btn_tt"),
            ("lift", "te_pa_pv_ovs_lift_sgui", "te_pa_pv_ovs_lift_btn", "te_pa_pv_ovs_lift_btn_tt")),
           year_rows=(("expose", True), ("ceil", False), ("money", False)), age_rows=(("ramp", False),)),
    PvPick("gold", _ICONS + "private_actors_icons/pv_gold.dds",
           (("neg", "te_pa_pv_gold_neg_sgui", "te_pa_pv_gold_neg_btn", "te_pa_pv_gold_neg_btn_tt"),
            ("imp", "te_pa_pv_gold_imp_sgui", "te_pa_pv_gold_imp_btn", "te_pa_pv_gold_imp_btn_tt"),
            ("lift", "te_pa_pv_gold_lift_sgui", "te_pa_pv_gold_lift_btn", "te_pa_pv_gold_lift_btn_tt")),
           year_rows=(("take", True), ("bold", False))),
    PvPick("ip", _ICONS + "private_actors_icons/pv_ip.dds",
           (("neg", "te_pa_pv_ip_neg_sgui", "te_pa_pv_ip_neg_btn", "te_pa_pv_ip_neg_btn_tt"),
            ("imp", "te_pa_pv_ip_imp_sgui", "te_pa_pv_ip_imp_btn", "te_pa_pv_ip_imp_btn_tt"),
            ("lift", "te_pa_pv_ip_lift_sgui", "te_pa_pv_ip_lift_btn", "te_pa_pv_ip_lift_btn_tt")),
           year_rows=(("lab", True), ("research", False), ("ceil_lab", False), ("ceil_cartel", False))),
    PvPick("levy", _ICONS + "private_actors_icons/pv_levy.dds",
           (("imp", "te_pa_sa_levy_sgui", "te_pa_sa_levy_btn", "te_pa_sa_levy_btn_tt"),
            ("lift", "te_pa_sa_lift_sgui", "te_pa_sa_lift_btn", "te_pa_sa_lift_btn_tt")),
           now_rows=(("now", True),), year_rows=(("take", True),)),
    PvPick("scr", _ICONS + "private_actors_icons/pv_scr.dds",
           (("neg", "te_pa_pv_scr_neg_sgui", "te_pa_pv_scr_neg_btn", "te_pa_pv_scr_neg_btn_tt"),
            ("imp", "te_pa_pv_scr_imp_sgui", "te_pa_pv_scr_imp_btn", "te_pa_pv_scr_imp_btn_tt"),
            ("lift", "te_pa_pv_scr_lift_sgui", "te_pa_pv_scr_lift_btn", "te_pa_pv_scr_lift_btn_tt")),
           year_rows=(("look", True), ("ceil", False), ("goal_abroad", False))),
    PvPick("util", _ICONS + "private_actors_icons/pv_util.dds",
           (("neg", "te_pa_pv_util_neg_sgui", "te_pa_pv_util_neg_btn", "te_pa_pv_util_neg_btn_tt"),
            ("imp", "te_pa_pv_util_imp_sgui", "te_pa_pv_util_imp_btn", "te_pa_pv_util_imp_btn_tt"),
            ("lift", "te_pa_pv_util_lift_sgui", "te_pa_pv_util_lift_btn", "te_pa_pv_util_lift_btn_tt")),
           year_rows=(("ceil", True), ("goal_dom", False), ("goal_surv", True))),
    PvPick("lcd", _ICONS + "private_actors_icons/pv_lcd.dds",
           (("neg", "te_pa_pv_lcd_neg_sgui", "te_pa_pv_lcd_neg_btn", "te_pa_pv_lcd_neg_btn_tt"),
            ("imp", "te_pa_pv_lcd_imp_sgui", "te_pa_pv_lcd_imp_btn", "te_pa_pv_lcd_imp_btn_tt"),
            ("lift", "te_pa_pv_lcd_lift_sgui", "te_pa_pv_lcd_lift_btn", "te_pa_pv_lcd_lift_btn_tt")),
           year_rows=(("town", True), ("strike", False))),
    PvPick("pol", _ICONS + "private_actors_icons/pv_pol.dds",
           (("imp", "te_pa_pv_pol_imp_sgui", "te_pa_pv_pol_imp_btn", "te_pa_pv_pol_imp_btn_tt"),
            ("lift", "te_pa_pv_pol_lift_sgui", "te_pa_pv_pol_lift_btn", "te_pa_pv_pol_lift_btn_tt")),
           year_rows=(("money", False), ("petition", True), ("goal_law", False))),
    PvPick("recog", _ICONS + "private_actors_icons/pv_recog.dds",
           (("grant", "te_pa_osa_recognize_sgui", "te_pa_osa_recognize_btn", "te_pa_osa_recognize_btn_tt"),
            ("revoke", "te_pa_osa_revoke_sgui", "te_pa_osa_revoke_btn", "te_pa_osa_revoke_btn_tt")),
           now_rows=(("conn", False),), year_rows=(("mil", False), ("ceil", False), ("stand", False)),
           favor=("te_pa_osa_recog_fv", "te_pa_osa_v_recog_fv <= te_pa_osa_since_120")),
    PvPick("pat", _ICONS + "private_actors_icons/pv_pat.dds",
           (("grant", "te_pa_pv_pat_grant_sgui", "te_pa_pv_pat_grant_btn", "te_pa_pv_pat_grant_btn_tt"),
            ("revoke", "te_pa_pv_pat_revoke_sgui", "te_pa_pv_pat_revoke_btn", "te_pa_pv_pat_revoke_btn_tt")),
           year_rows=(("mil", True), ("ceil_open", True), ("ceil_cells", False), ("ceil_arm", False), ("conn", False))),
    PvPick("media", _ICONS + "private_actors_icons/pv_media.dds",
           (("grant", "te_pa_pv_media_grant_sgui", "te_pa_pv_media_grant_btn", "te_pa_pv_media_grant_btn_tt"),
            ("revoke", "te_pa_pv_media_revoke_sgui", "te_pa_pv_media_revoke_btn", "te_pa_pv_media_revoke_btn_tt")),
           year_rows=(("attract", True), ("stand", False))),
    PvPick("excl", _ICONS + "private_actors_icons/pv_excl.dds",
           (("grant", "te_pa_pv_excl_grant_sgui", "te_pa_pv_excl_grant_btn", "te_pa_pv_excl_grant_btn_tt"),
            ("revoke", "te_pa_pv_excl_revoke_sgui", "te_pa_pv_excl_revoke_btn", "te_pa_pv_excl_revoke_btn_tt")),
           year_rows=(("ceil", True), ("dues", False), ("mil", False), ("rceil", True), ("rrecog", False))),
    PvPick("fund", _ICONS + "private_actors_icons/pv_fund.dds",
           (("grant", "te_pa_pv_fund_grant_sgui", "te_pa_pv_fund_grant_btn", "te_pa_pv_fund_grant_btn_tt"),
            ("revoke", "te_pa_pv_fund_revoke_sgui", "te_pa_pv_fund_revoke_btn", "te_pa_pv_fund_revoke_btn_tt")),
           year_rows=(("pay", True), ("mil", False))),
    PvPick("dep", _ICONS + "private_actors_icons/pv_dep.dds",
           (("grant", "te_pa_pv_dep_grant_sgui", "te_pa_pv_dep_grant_btn", "te_pa_pv_dep_grant_btn_tt"),
            ("revoke", "te_pa_pv_dep_revoke_sgui", "te_pa_pv_dep_revoke_btn", "te_pa_pv_dep_revoke_btn_tt")),
           year_rows=(("arm", True), ("ceil", False), ("immune", False), ("oceil_cells", True), ("oceil_arm", False))),
    PvPick("adm", _ICONS + "private_actors_icons/pv_adm.dds",
           (("grant", "te_pa_pv_adm_grant_sgui", "te_pa_pv_adm_grant_btn", "te_pa_pv_adm_grant_btn_tt"),
            ("revoke", "te_pa_pv_adm_revoke_sgui", "te_pa_pv_adm_revoke_btn", "te_pa_pv_adm_revoke_btn_tt")),
           year_rows=(("ceil", False), ("conn", False), ("stand", False), ("mil", False))),
    PvPick("rsv", _ICONS + "private_actors_icons/pv_rsv.dds",
           (("grant", "te_pa_pv_rsv_grant_sgui", "te_pa_pv_rsv_grant_btn", "te_pa_pv_rsv_grant_btn_tt"),
            ("revoke", "te_pa_pv_rsv_revoke_sgui", "te_pa_pv_rsv_revoke_btn", "te_pa_pv_rsv_revoke_btn_tt")),
           year_rows=(("gov", True), ("clout", False), ("wait", False))),
    PvPick("ovo", _ICONS + "private_actors_icons/pv_ovo.dds",
           (("neg", "te_pa_pv_ovo_neg_sgui", "te_pa_pv_ovo_neg_btn", "te_pa_pv_ovo_neg_btn_tt"),
            ("imp", "te_pa_pv_ovo_imp_sgui", "te_pa_pv_ovo_imp_btn", "te_pa_pv_ovo_imp_btn_tt"),
            ("lift", "te_pa_pv_ovo_lift_sgui", "te_pa_pv_ovo_lift_btn", "te_pa_pv_ovo_lift_btn_tt")),
           year_rows=(("expose", True), ("ceil", False), ("covert", True)), age_rows=(("ramp", False),)),
    PvPick("thr", _ICONS + "private_actors_icons/pv_thr.dds",
           (("imp", "te_pa_pv_thr_imp_sgui", "te_pa_pv_thr_imp_btn", "te_pa_pv_thr_imp_btn_tt"),
            ("lift", "te_pa_pv_thr_lift_sgui", "te_pa_pv_thr_lift_btn", "te_pa_pv_thr_lift_btn_tt")),
           year_rows=(("attract", True), ("ceil", False), ("covert", True))),
    PvPick("pob", _ICONS + "private_actors_icons/pv_pob.dds",
           (("imp", "te_pa_pv_pob_imp_sgui", "te_pa_pv_pob_imp_btn", "te_pa_pv_pob_imp_btn_tt"),
            ("lift", "te_pa_pv_pob_lift_sgui", "te_pa_pv_pob_lift_btn", "te_pa_pv_pob_lift_btn_tt")),
           year_rows=(("gov", True), ("conn", False))),
    PvPick("asm", _ICONS + "private_actors_icons/pv_asm.dds",
           (("imp", "te_pa_pv_asm_imp_sgui", "te_pa_pv_asm_imp_btn", "te_pa_pv_asm_imp_btn_tt"),
            ("lift", "te_pa_pv_asm_lift_sgui", "te_pa_pv_asm_lift_btn", "te_pa_pv_asm_lift_btn_tt")),
           year_rows=(("street", True), ("arm", True), ("ceil", False))),
    PvPick("frz", _ICONS + "private_actors_icons/pv_frz.dds",
           (("imp", "te_pa_pv_frz_imp_sgui", "te_pa_pv_frz_imp_btn", "te_pa_pv_frz_imp_btn_tt"),
            ("lift", "te_pa_pv_frz_lift_sgui", "te_pa_pv_frz_lift_btn", "te_pa_pv_frz_lift_btn_tt")),
           year_rows=(("dues", False), ("price", True))),
    PvPick("inj", _ICONS + "private_actors_icons/pv_inj.dds",
           (("neg", "te_pa_pv_inj_neg_sgui", "te_pa_pv_inj_neg_btn", "te_pa_pv_inj_neg_btn_tt"),
            ("imp", "te_pa_pv_inj_imp_sgui", "te_pa_pv_inj_imp_btn", "te_pa_pv_inj_imp_btn_tt"),
            ("lift", "te_pa_pv_inj_lift_sgui", "te_pa_pv_inj_lift_btn", "te_pa_pv_inj_lift_btn_tt")),
           year_rows=(("action", True),)),
    PvPick("neu", _ICONS + "private_actors_icons/pv_neu.dds",
           (("neg", "te_pa_pv_neu_neg_sgui", "te_pa_pv_neu_neg_btn", "te_pa_pv_neu_neg_btn_tt"),
            ("imp", "te_pa_pv_neu_imp_sgui", "te_pa_pv_neu_imp_btn", "te_pa_pv_neu_imp_btn_tt"),
            ("lift", "te_pa_pv_neu_lift_sgui", "te_pa_pv_neu_lift_btn", "te_pa_pv_neu_lift_btn_tt")),
           year_rows=(("petition", True), ("money", False), ("stand", True))),
    PvPick("ban", _ICONS + "private_actors_icons/pv_ban.dds",
           (("imp", "te_pa_osa_ban_sgui", "te_pa_osa_ban_btn", "te_pa_osa_ban_btn_tt"),
            ("lift", "te_pa_osa_lift_sgui", "te_pa_osa_lift_btn", "te_pa_osa_lift_btn_tt")),
           now_rows=(("now", True),), year_rows=(("under", True), ("mil", False), ("dues", False)), imp_appr=False),
    # a bloc's (slice c3a)
    PvPick("fis", _ICONS + "private_actors_icons/pv_fis.dds",
           (("grant", "te_rb_pv_fis_grant_sgui", "te_rb_pv_fis_grant_btn", "te_rb_pv_fis_grant_btn_tt"),
            ("revoke", "te_rb_pv_fis_revoke_sgui", "te_rb_pv_fis_revoke_btn", "te_rb_pv_fis_revoke_btn_tt")),
           year_rows=(("tax", True), ("aim", False), ("ceil", False))),
    PvPick("blk", _ICONS + "private_actors_icons/pv_blk.dds",
           (("grant", "te_rb_pv_blk_grant_sgui", "te_rb_pv_blk_grant_btn", "te_rb_pv_blk_grant_btn_tt"),
            ("revoke", "te_rb_pv_blk_revoke_sgui", "te_rb_pv_blk_revoke_btn", "te_rb_pv_blk_revoke_btn_tt")),
           year_rows=(("aim", False), ("ceil", False))),
    PvPick("rco", _ICONS + "private_actors_icons/pv_rco.dds",
           (("grant", "te_rb_pv_rco_grant_sgui", "te_rb_pv_rco_grant_btn", "te_rb_pv_rco_grant_btn_tt"),
            ("revoke", "te_rb_pv_rco_revoke_sgui", "te_rb_pv_rco_revoke_btn", "te_rb_pv_rco_revoke_btn_tt")),
           year_rows=(("aim", False), ("ceil", False))),
    PvPick("veto", _ICONS + "private_actors_icons/pv_veto.dds",
           (("grant", "te_rb_pv_veto_grant_sgui", "te_rb_pv_veto_grant_btn", "te_rb_pv_veto_grant_btn_tt"),
            ("revoke", "te_rb_pv_veto_revoke_sgui", "te_rb_pv_veto_revoke_btn", "te_rb_pv_veto_revoke_btn_tt")),
           year_rows=(("aim", False), ("ceil", False), ("lev", True))),
    PvPick("lpc", _ICONS + "private_actors_icons/pv_lpc.dds",
           (("grant", "te_rb_pv_lpc_grant_sgui", "te_rb_pv_lpc_grant_btn", "te_rb_pv_lpc_grant_btn_tt"),
            ("revoke", "te_rb_pv_lpc_revoke_sgui", "te_rb_pv_lpc_revoke_btn", "te_rb_pv_lpc_revoke_btn_tt")),
           year_rows=(("ceil", False), ("calm", True))),
    # a bloc's liabilities (slice c3b): imposed only; the imposing costs no group's approval (a bloc has none)
    PvPick("icp", _ICONS + "private_actors_icons/pv_icp.dds",
           (("imp", "te_rb_lb_icp_imp_sgui", "te_rb_lb_icp_imp_btn", "te_rb_lb_icp_imp_btn_tt"),
            ("lift", "te_rb_lb_icp_lift_sgui", "te_rb_lb_icp_lift_btn", "te_rb_lb_icp_lift_btn_tt")),
           year_rows=(("ceil", False),), imp_appr=False),
    PvPick("rcl", _ICONS + "private_actors_icons/pv_rcl.dds",
           (("imp", "te_rb_lb_rcl_imp_sgui", "te_rb_lb_rcl_imp_btn", "te_rb_lb_rcl_imp_btn_tt"),
            ("lift", "te_rb_lb_rcl_lift_sgui", "te_rb_lb_rcl_lift_btn", "te_rb_lb_rcl_lift_btn_tt")),
           year_rows=(("tax", True), ("ceil", False)), imp_appr=False),
    PvPick("cgr", _ICONS + "private_actors_icons/pv_cgr.dds",
           (("imp", "te_rb_lb_cgr_imp_sgui", "te_rb_lb_cgr_imp_btn", "te_rb_lb_cgr_imp_btn_tt"),
            ("lift", "te_rb_lb_cgr_lift_sgui", "te_rb_lb_cgr_lift_btn", "te_rb_lb_cgr_lift_btn_tt")),
           year_rows=(("mr", True), ("lev", True)), imp_appr=False),
    PvPick("rcv", _ICONS + "private_actors_icons/pv_rcv.dds",
           (("imp", "te_rb_lb_rcv_imp_sgui", "te_rb_lb_rcv_imp_btn", "te_rb_lb_rcv_imp_btn_tt"),
            ("lift", "te_rb_lb_rcv_lift_sgui", "te_rb_lb_rcv_lift_btn", "te_rb_lb_rcv_lift_btn_tt")),
           year_rows=(("hold", True), ("mr", True)), imp_appr=False),
    # the eight-a-side grants of 2026-12-11
    PvPick("hrc", _ICONS + "private_actors_icons/pv_hrc.dds",
           (("grant", "te_rb_pv_hrc_grant_sgui", "te_rb_pv_hrc_grant_btn", "te_rb_pv_hrc_grant_btn_tt"),
            ("revoke", "te_rb_pv_hrc_revoke_sgui", "te_rb_pv_hrc_revoke_btn", "te_rb_pv_hrc_revoke_btn_tt")),
           year_rows=(("lobby", True), ("aim", False), ("ceil", False))),
    PvPick("sez", _ICONS + "private_actors_icons/pv_sez.dds",
           (("grant", "te_rb_pv_sez_grant_sgui", "te_rb_pv_sez_grant_btn", "te_rb_pv_sez_grant_btn_tt"),
            ("revoke", "te_rb_pv_sez_revoke_sgui", "te_rb_pv_sez_revoke_btn", "te_rb_pv_sez_revoke_btn_tt")),
           year_rows=(("build", True), ("aim", False), ("ceil", False))),
    PvPick("min", _ICONS + "private_actors_icons/pv_min.dds",
           (("grant", "te_rb_pv_min_grant_sgui", "te_rb_pv_min_grant_btn", "te_rb_pv_min_grant_btn_tt"),
            ("revoke", "te_rb_pv_min_revoke_sgui", "te_rb_pv_min_revoke_btn", "te_rb_pv_min_revoke_btn_tt")),
           year_rows=(("coop", True), ("stand", False), ("ceil", False))),
    PvPick("rap", _ICONS + "private_actors_icons/pv_rap.dds",
           (("imp", "te_rb_lb_rap_imp_sgui", "te_rb_lb_rap_imp_btn", "te_rb_lb_rap_imp_btn_tt"),
            ("lift", "te_rb_lb_rap_lift_sgui", "te_rb_lb_rap_lift_btn", "te_rb_lb_rap_lift_btn_tt")),
           year_rows=(("ceil", False), ("lev", True)), imp_appr=False),
    PvPick("apg", _ICONS + "private_actors_icons/pv_apg.dds",
           (("imp", "te_rb_lb_apg_imp_sgui", "te_rb_lb_apg_imp_btn", "te_rb_lb_apg_imp_btn_tt"),
            ("lift", "te_rb_lb_apg_lift_sgui", "te_rb_lb_apg_lift_btn", "te_rb_lb_apg_lift_btn_tt")),
           year_rows=(("ceil", False), ("coop", True), ("lev", True)), imp_appr=False),
    PvPick("gfd", _ICONS + "private_actors_icons/pv_gfd.dds",
           (("imp", "te_rb_lb_gfd_imp_sgui", "te_rb_lb_gfd_imp_btn", "te_rb_lb_gfd_imp_btn_tt"),
            ("lift", "te_rb_lb_gfd_lift_sgui", "te_rb_lb_gfd_lift_btn", "te_rb_lb_gfd_lift_btn_tt")),
           year_rows=(("ceil", False), ("enf", True)), imp_appr=False),
    PvPick("ufm", _ICONS + "private_actors_icons/pv_ufm.dds",
           (("imp", "te_rb_lb_ufm_imp_sgui", "te_rb_lb_ufm_imp_btn", "te_rb_lb_ufm_imp_btn_tt"),
            ("lift", "te_rb_lb_ufm_lift_sgui", "te_rb_lb_ufm_lift_btn", "te_rb_lb_ufm_lift_btn_tt")),
           year_rows=(("income", True),), imp_appr=False),
    # a Criminal Network's privileges (Phase 3, step 4a)
    PvPick("trc", _ICONS + "private_actors_icons/pv_trc.dds",
           (("grant", "te_crim_pv_trc_grant_sgui", "te_crim_pv_trc_grant_btn", "te_crim_pv_trc_grant_btn_tt"),
            ("revoke", "te_crim_pv_trc_revoke_sgui", "te_crim_pv_trc_revoke_btn", "te_crim_pv_trc_revoke_btn_tt")),
           year_rows=(("heat", True), ("turf", True), ("ceil", False))),
    PvPick("cor", _ICONS + "private_actors_icons/pv_cor.dds",
           (("grant", "te_crim_pv_cor_grant_sgui", "te_crim_pv_cor_grant_btn", "te_crim_pv_cor_grant_btn_tt"),
            ("revoke", "te_crim_pv_cor_revoke_sgui", "te_crim_pv_cor_revoke_btn", "te_crim_pv_cor_revoke_btn_tt")),
           year_rows=(("ceil", False),)),
    PvPick("inf", _ICONS + "private_actors_icons/pv_inf.dds",
           (("grant", "te_crim_pv_inf_grant_sgui", "te_crim_pv_inf_grant_btn", "te_crim_pv_inf_grant_btn_tt"),
            ("revoke", "te_crim_pv_inf_revoke_sgui", "te_crim_pv_inf_revoke_btn", "te_crim_pv_inf_revoke_btn_tt")),
           now_rows=(("griev", True),), year_rows=(("orgs", True), ("ex", False))),
    PvPick("mch", _ICONS + "private_actors_icons/pv_mch.dds",
           (("grant", "te_crim_pv_mch_grant_sgui", "te_crim_pv_mch_grant_btn", "te_crim_pv_mch_grant_btn_tt"),
            ("revoke", "te_crim_pv_mch_revoke_sgui", "te_crim_pv_mch_revoke_btn", "te_crim_pv_mch_revoke_btn_tt")),
           year_rows=(("legit", True), ("ceil", False))),
    PvPick("vic", _ICONS + "private_actors_icons/pv_vic.dds",
           (("grant", "te_crim_pv_vic_grant_sgui", "te_crim_pv_vic_grant_btn", "te_crim_pv_vic_grant_btn_tt"),
            ("revoke", "te_crim_pv_vic_revoke_sgui", "te_crim_pv_vic_revoke_btn", "te_crim_pv_vic_revoke_btn_tt")),
           year_rows=(("heat", False), ("tax", True), ("income", False))),
    PvPick("len", _ICONS + "private_actors_icons/pv_len.dds",
           (("grant", "te_crim_pv_len_grant_sgui", "te_crim_pv_len_grant_btn", "te_crim_pv_len_grant_btn_tt"),
            ("revoke", "te_crim_pv_len_revoke_sgui", "te_crim_pv_len_revoke_btn", "te_crim_pv_len_revoke_btn_tt")),
           year_rows=(("heat", False), ("ex", False), ("stand", False))),
    PvPick("mus", _ICONS + "private_actors_icons/pv_mus.dds",
           (("grant", "te_crim_pv_mus_grant_sgui", "te_crim_pv_mus_grant_btn", "te_crim_pv_mus_grant_btn_tt"),
            ("revoke", "te_crim_pv_mus_revoke_sgui", "te_crim_pv_mus_revoke_btn", "te_crim_pv_mus_revoke_btn_tt")),
           year_rows=(("unions", True), ("heat", False), ("income", False))),
    PvPick("dna", _ICONS + "private_actors_icons/pv_dna.dds",
           (("grant", "te_crim_pv_dna_grant_sgui", "te_crim_pv_dna_grant_btn", "te_crim_pv_dna_grant_btn_tt"),
            ("revoke", "te_crim_pv_dna_revoke_sgui", "te_crim_pv_dna_revoke_btn", "te_crim_pv_dna_revoke_btn_tt")),
           year_rows=(("conn", False), ("ex", False))),
    # a Criminal Network's liabilities (Phase 3, step 4b)
    PvPick("stf", _ICONS + "private_actors_icons/pv_stf.dds",
           (("imp", "te_crim_lb_stf_imp_sgui", "te_crim_lb_stf_imp_btn", "te_crim_lb_stf_imp_btn_tt"),
            ("lift", "te_crim_lb_stf_lift_sgui", "te_crim_lb_stf_lift_btn", "te_crim_lb_stf_lift_btn_tt")),
           year_rows=(("ex", False),), imp_appr=False),
    PvPick("afo", _ICONS + "private_actors_icons/pv_afo.dds",
           (("imp", "te_crim_lb_afo_imp_sgui", "te_crim_lb_afo_imp_btn", "te_crim_lb_afo_imp_btn_tt"),
            ("lift", "te_crim_lb_afo_lift_sgui", "te_crim_lb_afo_lift_btn", "te_crim_lb_afo_lift_btn_tt")),
           year_rows=(("income", True), ("launder", True)), imp_appr=False),
    PvPick("wit", _ICONS + "private_actors_icons/pv_wit.dds",
           (("imp", "te_crim_lb_wit_imp_sgui", "te_crim_lb_wit_imp_btn", "te_crim_lb_wit_imp_btn_tt"),
            ("lift", "te_crim_lb_wit_lift_sgui", "te_crim_lb_wit_lift_btn", "te_crim_lb_wit_lift_btn_tt")),
           year_rows=(("intim", True), ("pros", True)), imp_appr=False),
    PvPick("mcr", _ICONS + "private_actors_icons/pv_mcr.dds",
           (("imp", "te_crim_lb_mcr_imp_sgui", "te_crim_lb_mcr_imp_btn", "te_crim_lb_mcr_imp_btn_tt"),
            ("lift", "te_crim_lb_mcr_lift_sgui", "te_crim_lb_mcr_lift_btn", "te_crim_lb_mcr_lift_btn_tt")),
           year_rows=(("ceil", False), ("heat", True), ("turmoil", True)), imp_appr=False),
    PvPick("aml", _ICONS + "private_actors_icons/pv_aml.dds",
           (("imp", "te_crim_lb_aml_imp_sgui", "te_crim_lb_aml_imp_btn", "te_crim_lb_aml_imp_btn_tt"),
            ("lift", "te_crim_lb_aml_lift_sgui", "te_crim_lb_aml_lift_btn", "te_crim_lb_aml_lift_btn_tt")),
           year_rows=(("ceil", False), ("income", True), ("launder", True)), imp_appr=False),
    PvPick("cus", _ICONS + "private_actors_icons/pv_cus.dds",
           (("imp", "te_crim_lb_cus_imp_sgui", "te_crim_lb_cus_imp_btn", "te_crim_lb_cus_imp_btn_tt"),
            ("lift", "te_crim_lb_cus_lift_sgui", "te_crim_lb_cus_lift_btn", "te_crim_lb_cus_lift_btn_tt")),
           year_rows=(("ceil", False), ("ports", True)), imp_appr=False),
    PvPick("csp", _ICONS + "private_actors_icons/pv_csp.dds",
           (("imp", "te_crim_lb_csp_imp_sgui", "te_crim_lb_csp_imp_btn", "te_crim_lb_csp_imp_btn_tt"),
            ("lift", "te_crim_lb_csp_lift_sgui", "te_crim_lb_csp_lift_btn", "te_crim_lb_csp_lift_btn_tt")),
           year_rows=(("pros", True), ("shield", True)), imp_appr=False),
    PvPick("acc", _ICONS + "private_actors_icons/pv_acc.dds",
           (("imp", "te_crim_lb_acc_imp_sgui", "te_crim_lb_acc_imp_btn", "te_crim_lb_acc_imp_btn_tt"),
            ("lift", "te_crim_lb_acc_lift_sgui", "te_crim_lb_acc_lift_btn", "te_crim_lb_acc_lift_btn_tt")),
           year_rows=(("ceil", False), ("ex", False)), imp_appr=False),
)

# The upkeep axes and their country modifiers (§ 5.1): one untimed modifier each, its multiplier the country's sum.
PV_AXES: tuple = ("auth", "bur", "exp", "legit")

# ---------------------------------------------------------------------------
# The policy-stance table (the systems integration's shared piece 1, 2026-12-11)
# ---------------------------------------------------------------------------
# Firms take sides on laws through LAW_TABLE, and organizations Demand laws; many of the government's choices in other
# systems are not laws (the climate policies, and later nuclear posture, the colonial programmes, banking tools, UN
# standing votes). Each row here is one such policy: the country-scope trigger that says it is in force, the loc key
# naming it, and a stance of -2 to +2 for each kind of actor it touches. The stance is summed from the row's terms and
# clamped, as the law table's is. While the policy is in force in an actor's home country, its stance feeds the
# actor's standing currencies once a year (te_pa_fv_turn, every kind alike): each point for it earns Favor while Favor
# is under its resting level, quietly, like the Favored posture's point; each point against it adds Grievance. The
# points counted are capped (NUMBERS ps_points_cap below), so a country's whole policy suite weighs no more than one
# standing posture. No events: a reaction is standing policy, not a pulse (the owner's rule).
#
# A term picks actors by kind:
#   ("firm", <FEATURES key>, w)         a firm whose sector has the feature
#   ("org", <movement type>, w)         an organization of that political movement type
#   ("archetype", <ORG_ARCHETYPE_N key>, w)  every organization of that archetype
#   ("ca", <te_pa_ca_type number>, w)   a container actor of that type (2: a regional bloc)
#   ("flag", <PS_FLAGS key>, w)         an actor a standing reading marks (PS_FLAGS: its kind, its test, its label),
#                                       for a side that is not a fixed kind (the colonial hooks: a firm based in a
#                                       colony, an independence organization, both read off te_pa_ce_side)
# A new system adds rows, not code: gen_private_actors writes the stance values, the yearly totals, the row's fields,
# the page's hover lines and the system-side tooltip line (te_pa_gen_ps_sys_<id>, which the policy's own tooltip
# splices in as $te_pa_gen_ps_sys_<id>$; test_pa_policy_stances.py checks each row has its splice).

NUMBERS.update({
    # Favor a stance point for a policy in force earns a year, while Favor is under its resting level (the Favored
    # posture's point is 1, so four points of support weigh as much as Favored).
    "ps_fv_per_point": 0.25,
    # Grievance a stance point against a policy in force adds a year (Restrained's is 0.2, one every five years, so
    # four points of opposition weigh as much as Restrained).
    "ps_griev_per_point": 0.05,
    # The points of support, and separately of opposition, counted at most.
    "ps_points_cap": 4,
    # A UN vote's row (topic): the Favor a point of stance earns when the government votes the actor's way, and the
    # Grievance a point adds when it votes against it (once, at the vote; a veto counts as against); and the lean the
    # member's quarterly sum (-1..1) is worth (un_lean_domestic, beside un_lean_interests' 15 to 50 a reason).
    "un_fv_per_point": 3,
    "un_griev_per_point": 0.25,
    "un_lean_scale": 20,
})


@dataclass(frozen=True)
class PolicyStance:
    id: str          # short id: te_pa_gen_ps_<id>, te_pa_r_ps_<id>
    system: str      # the system the policy belongs to (docs, tests)
    active: str      # country-scope trigger: the policy in force
    name: str        # loc key naming the policy (the system's own row label)
    terms: tuple     # (kind, key, weight) as above
    why: str         # what the signs rest on
    # loc keys that splice in $te_pa_gen_ps_sys_<id>$, the system side's line (the policy's adopt and repeal hovers)
    splices: tuple
    # A policy that runs at a level, not on or off: a script value of the country, 0 to 1, that the stance is
    # multiplied by while in force (the colonial programmes: their level / 3). Empty: the whole stance.
    scale: str = ""
    # A UN vote's row (the UN step): the resolution's topic tag. Such a row has no `active` and no `splices`: it is
    # never in force, so it adds nothing to the yearly step; its stance moves the actors once, when their country
    # votes (te_pa_un_vote), feeds the member's lean (un_lean_domestic, from the quarter's AI sum) and is named on
    # the ballot's hover (te_pa_gen_un_tt_<id>).
    topic: str = ""


# The colonial hooks (the scoping doc's colonial points 1, 2 and 5; the owner's go-ahead, 2026-12-11): an organization
# whose type's ideologies or leaders approve one of these laws is the imperial side (te_pa_gen_org_imperial)
CE_IMPERIAL_LAWS: tuple = ("law_colonial_exploitation", "law_colonial_resettlement")

_ENV = "movement_environmental"
_AW = "movement_anti_war"
# Who a term names, in the system side's line (te_pa_gen_ps_sys_<id>): a firm feature's and an archetype's and a
# container type's plural; an organization's reads its movement's name.
PS_FIRM_LABELS = {"fossil": "fossil-fuel firms", "military": "arms firms"}
PS_ARCHETYPE_LABELS = {"union": "unions", "vanguard": "vanguards", "national": "national organizations",
                       "reform": "reform leagues"}
PS_CA_LABELS = {2: "regional blocs", 3: "criminal networks"}
# The "flag" terms: (the actor kind the test runs in, the actor-scope test, the plural the system side's line names).
# Each reads a field the actor's quarter writes, so the stance holds wherever it is read (the turn, the row's sync, the
# AI's sum) without a saved scope. The colonial hooks' (the scoping doc's colonial points 2 and 3, step 2): the side
# te_pa_ce_firm_add / te_pa_ce_org_add wrote (1 an independence organization, 3 a colonial firm), and for the
# Garrison's mixed stance whether an Underground or Armed independence organization stands in the firm's country
# (te_pa_ce_ind_hid_n, the country's count at its last quarter).
_CE_THREAT = "owner ?= { has_variable = te_pa_ce_ind_hid_n var:te_pa_ce_ind_hid_n > 0 }"
PS_FLAGS = {
    "independence": ("org", "var:te_pa_ce_side ?= 1", "independence organizations"),
    "colonial_firm": ("firm", "var:te_pa_ce_side ?= 3", "colonial firms"),
    "colonial_firm_threatened": ("firm", f"var:te_pa_ce_side ?= 3 {_CE_THREAT}",
                                 "colonial firms while an independence organization is Underground or Armed"),
    "colonial_firm_safe": ("firm", f"var:te_pa_ce_side ?= 3 NOT = {{ {_CE_THREAT} }}",
                           "colonial firms while no independence organization is Underground or Armed"),
}
POLICY_STANCES: tuple = (
    PolicyStance("carbon_tax", "global_warming", "gw_policy_carbon_tax_active = yes", "GW_CARBON_TAX_ROW",
                 (("org", _ENV, 2), ("firm", "fossil", -2)),
                 "A levy on coal and oil: the movement's first ask, and a direct cost to fossil firms' output.",
                 splices=("GW_CARBON_TAX_DESC", "GW_REMOVE_CARBON_TAX_DESC")),
    PolicyStance("renewable_investment", "global_warming", "gw_policy_renewable_investment_active = yes",
                 "GW_RENEWABLE_INVESTMENT_ROW", (("org", _ENV, 1),),
                 "Public money for clean power: welcome, but it taxes no polluter.",
                 splices=("GW_RENEWABLE_INVESTMENT_DESC", "GW_REMOVE_RENEWABLE_INVESTMENT_DESC")),
    PolicyStance("emission_standards", "global_warming", "gw_policy_emission_standards_active = yes",
                 "GW_EMISSION_STANDARDS_ROW", (("org", _ENV, 2), ("firm", "fossil", -1)),
                 "Binding limits on industry: what the movement campaigns for; a compliance cost to fossil firms.",
                 splices=("GW_EMISSION_STANDARDS_DESC", "GW_REMOVE_EMISSION_STANDARDS_DESC")),
    PolicyStance("climate_adaptation", "global_warming", "gw_policy_climate_adaptation_active = yes",
                 "GW_CLIMATE_ADAPTATION_ROW", (("org", _ENV, 1),),
                 "Resilience spending: sensible, but it treats the symptom.",
                 splices=("GW_CLIMATE_ADAPTATION_DESC", "GW_REMOVE_CLIMATE_ADAPTATION_DESC")),
    PolicyStance("reforestation", "global_warming", "gw_policy_reforestation_active = yes",
                 "GW_REFORESTATION_ROW", (("org", _ENV, 2),),
                 "Replanting forests: a conservation cause as old as the movement.",
                 splices=("GW_REFORESTATION_DESC", "GW_REMOVE_REFORESTATION_DESC")),
    PolicyStance("public_transit", "global_warming", "gw_policy_public_transit_active = yes",
                 "GW_PUBLIC_TRANSIT_ROW", (("org", _ENV, 1),),
                 "Fewer cars, cleaner cities: welcome, a modest step.",
                 splices=("GW_PUBLIC_TRANSIT_DESC", "GW_REMOVE_PUBLIC_TRANSIT_DESC")),
    PolicyStance("fossil_fuel_divestment", "global_warming", "gw_policy_fossil_fuel_divestment_active = yes",
                 "GW_FOSSIL_FUEL_DIVESTMENT_ROW", (("org", _ENV, 2), ("firm", "fossil", -2)),
                 "Capital forced out of coal and oil: the movement's campaign, and fossil firms' financing cut.",
                 splices=("GW_FOSSIL_FUEL_DIVESTMENT_DESC", "GW_REMOVE_FOSSIL_FUEL_DIVESTMENT_DESC")),
    PolicyStance("green_building_codes", "global_warming", "gw_policy_green_building_codes_active = yes",
                 "GW_GREEN_BUILDING_CODES_ROW", (("org", _ENV, 1),),
                 "Efficient new buildings: welcome, a modest step.",
                 splices=("GW_GREEN_BUILDING_CODES_DESC", "GW_REMOVE_GREEN_BUILDING_CODES_DESC")),
    PolicyStance("carbon_removal", "global_warming", "gw_policy_carbon_removal_active = yes",
                 "GW_CARBON_REMOVAL_ROW", (("org", _ENV, 1),),
                 "Pulling carbon from the air: welcome, though no substitute for cutting it.",
                 splices=("GW_CARBON_REMOVAL_DESC", "GW_REMOVE_CARBON_REMOVAL_DESC")),
    PolicyStance("capture_standard", "global_warming", "gw_policy_capture_standard_active = yes",
                 "GW_CAPTURE_STANDARD_ROW", (("org", _ENV, 1), ("firm", "fossil", -1)),
                 "Mandatory capture on every furnace and boiler: a real cut, but it keeps the fuel burning; a "
                 "running cost on the firms that burn it.",
                 splices=("GW_CAPTURE_STANDARD_1_DESC", "GW_CAPTURE_STANDARD_2_DESC", "GW_CAPTURE_STANDARD_3_DESC",
                          "GW_REMOVE_CAPTURE_STANDARD_DESC")),
    # The tariff is the market leader's to set (gw_runs_fossil_fuel_tariffs), so its stance reads the country's own
    # choice, not a leader's tariff it is subject to.
    PolicyStance("fossil_fuel_tariffs", "global_warming", "gw_runs_fossil_fuel_tariffs = yes",
                 "GW_FOSSIL_FUEL_TARIFFS_ROW", (("org", _ENV, 1), ("firm", "fossil", -1)),
                 "Dearer coal and oil across the market: the movement approves; fossil firms lose trade.",
                 splices=("GW_FOSSIL_FUEL_TARIFFS_DESC", "GW_REMOVE_FOSSIL_FUEL_TARIFFS_DESC")),
    PolicyStance("aerosol_injection", "global_warming", "gw_policy_aerosol_injection_active = yes",
                 "GW_AEROSOL_INJECTION_ROW", (("org", _ENV, -2),),
                 "Geoengineering that masks warming while emissions go on: the movement calls it a license to pollute.",
                 splices=("GW_AEROSOL_INJECTION_DESC", "GW_REMOVE_AEROSOL_INJECTION_DESC")),
    # The colonial programmes (the scoping doc's colonial points 2 and 3, the owner's go-ahead 2026-12-11), each at
    # its level / 3 (colonial_<p>_strength): standing policy toward the actors with a stake in the colonies. The
    # programmes' other two hooks are not stances: the Garrison's Exposure (te_pa_osa_expose_garrison_term) and the
    # Investment's faster Grievance fade (te_pa_ce_turn), both on independence organizations.
    PolicyStance("colonial_investment", "colonial_empire", "te_pa_ce_invest_on = yes", "je_colonial_empire_row_invest",
                 (("flag", "colonial_firm", 2),),
                 "Public money for roads, ports and offices in the colonies: contracts and a richer market for the "
                 "firms based there.",
                 splices=("je_colonial_empire_tt_invest",), scale="colonial_invest_strength"),
    PolicyStance("colonial_assimilation", "colonial_empire", "te_pa_ce_assim_on = yes",
                 "je_colonial_empire_row_assimilation", (("flag", "independence", -2),),
                 "Schools, language and offices made the metropole's: an attack on the people an independence "
                 "organization speaks for. The firms are neutral.",
                 splices=("je_colonial_empire_tt_assimilation",), scale="colonial_assim_strength"),
    PolicyStance("colonial_garrison", "colonial_empire", "te_pa_ce_garrison_on = yes", "je_colonial_empire_row_garrison",
                 (("flag", "colonial_firm_threatened", 1), ("flag", "colonial_firm_safe", -1),
                  ("flag", "independence", -1)),
                 "Troops in the colonies: protection the colonial firms want while an independence organization has "
                 "gone underground or armed, and martial law, levies and infamy they would rather do without when "
                 "none has. An independence organization resents the occupation (the owner, 2026-12-11), beside the "
                 "Exposure it adds.",
                 splices=("je_colonial_empire_tt_garrison",), scale="colonial_garrison_strength"),
    # Nuclear weapons (the scoping doc's nukes point 1; the owner, 2026-12-11: arms firms as a funding interest are a
    # nice-to-have, here as one term since the military feature already names them). The Anti-War Movement's
    # organization is the restraint side: against a funded programme, against holding warheads at all, most of all
    # against High Alert; for No First Use, a frozen or capped programme, disarmament and the UN's ban. Each test is a
    # te_pa_nk_* trigger (te_pa_nk_triggers.txt), all off with the nuclear rule. The ban is the UN resolution that
    # bears most directly on an actor, so it alone keeps a standing term (the owner, 2026-12-11: a vote otherwise moves
    # actors once, at the vote).
    PolicyStance("nuclear_programme", "nuclear", "te_pa_nk_programme_on = yes", "nuclear_weapon_program_funding",
                 (("org", _AW, -1), ("firm", "military", 1)),
                 "Money for warheads: the movement's oldest target, and procurement for the arms makers.",
                 splices=("INCREASE_NUCLEAR_WEAPON_PROGRAM_FUNDING_DESC",
                          "DECREASE_NUCLEAR_WEAPON_PROGRAM_FUNDING_DESC")),
    PolicyStance("nuclear_arsenal", "nuclear", "nd_is_armed = yes", "te_pa_nk_row_arsenal", (("org", _AW, -1),),
                 "Holding the bomb at all: the movement asks for none.",
                 splices=("nd_home_row_possession_tt",)),
    PolicyStance("nuclear_high_alert", "nuclear", "te_pa_nk_alert_on = yes", "nd_readiness_mod_3",
                 (("org", _AW, -2),),
                 "Forces ready to fire within minutes: the danger of an accident the movement campaigns against.",
                 splices=("nd_tt_readiness_target_3",)),
    PolicyStance("nuclear_no_first_use", "nuclear", "te_pa_nk_nfu_on = yes", "te_pa_nk_row_nfu", (("org", _AW, 1),),
                 "A pledge never to strike first: welcome, though the warheads stay.",
                 splices=("nd_tt_doctrine_adopted_1",)),
    PolicyStance("nuclear_freeze", "nuclear", "te_pa_nk_freeze_on = yes", "country_nuclear_program_pause_bool",
                 (("org", _AW, 2),),
                 "A programme frozen by treaty or held at a ceiling: what the movement asks of every government.",
                 splices=("nuclear_program_pause_effects_desc",)),
    PolicyStance("nuclear_disarmament", "nuclear", "te_pa_nk_disarm_on = yes", "te_pa_nk_row_disarm",
                 (("org", _AW, 2),),
                 "Warheads taken apart, or given up for good: the movement's goal reached.",
                 splices=("nd_taboo_tt_dismantle_start",)),
    PolicyStance("nuclear_ban", "nuclear", "nd_taboo_is_ban_party = yes", "je_un_conv_name_nuclear_ban",
                 (("org", _AW, 2),),
                 "A party to the UN's Treaty on the Prohibition of Nuclear Weapons: the movement's cause made law.",
                 splices=("je_un_terms_nuclear_ban",)),
    # The UN votes (the scoping doc's UN points 1 and 2; the owner, 2026-12-11: a vote moves actors once, at the vote).
    # Each resolution topic an actor kind cares about: how its government votes earns Favor from those for it and
    # Grievance from those against, and the actors' weighted stance pushes the member's lean (domestic pressure).
    # Sanctions are firm by firm (their concessions in the target), not a stance, and come with their own hook.
    *(PolicyStance(f"un_{t}", "un", "", f"te_pa_un_name_{t}", terms, why, splices=(), topic=f"un_topic_{t}")
      for t, terms, why in (
          ("ceasefire", (("org", _AW, 2),), "A ceasefire: what the movement asks of every war."),
          ("arms_embargo", (("org", _AW, 2), ("firm", "military", -1)),
           "An arms embargo: fewer guns in a war, and lost orders for the arms makers."),
          ("military_mandate", (("org", _AW, -2), ("firm", "military", 1)),
           "Authorizing a war: the movement's opposite, and orders for the arms makers."),
          ("npt", (("org", _AW, 2),), "The Non-Proliferation Treaty: fewer bombs in the world."),
          ("nuclear_ban", (("org", _AW, 2),), "The ban on nuclear weapons: the movement's cause."),
          ("physical_protection", (("org", _AW, 1),), "Securing nuclear material: welcome, a modest step."),
          ("human_rights", (("org", "movement_civil_rights", 2), ("org", "movement_minority_rights", 1)),
           "A declaration of rights: the civil-rights cause, and protection for minorities."),
          ("credentials", (("org", "movement_civil_rights", 1),),
           "Refusing a regime's credentials: a stand for legitimate government."),
          ("cultural_diversity", (("org", "movement_minority_rights", 2), ("archetype", "national", 1)),
           "Protecting cultures from a hegemon's pull: the minorities' and the peoples' cause."),
          ("refugee", (("org", "movement_minority_rights", 1),), "Shelter for refugees: welcome to the rights leagues."),
          ("referendum", (("archetype", "national", 2),), "A vote on self-determination: what a people's cause asks."),
          ("decolonization", (("flag", "independence", 2), ("flag", "colonial_firm", -2)),
           "Ending empire: the independence organizations' cause, and a threat to the colonial firms."),
          ("climate", (("org", _ENV, 2), ("firm", "fossil", -2)),
           "A climate accord: the movement's cause, and a cost to coal and oil."),
      )),
)
