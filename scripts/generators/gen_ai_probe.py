"""Generate the AI telemetry probe: what every AI country has, does and decides, logged to debug.log.

TEMPORARY (2026-11-15). The probe exists to show where the game's AI falls short in this mod, in the owner's order
of importance: economic growth, technological advancement, legal modernization, military modernization, expansion.
It is inert in a played game. It arms itself in a game with no human player (an observer or unattended run), or
from the console with `event te_debug_ai_probe.1` (`.2` disarms). Remove the four generated files, this generator,
`scripts/analysis/ai_probe_report.py`, `ai_probe_compare.py`, `ai_probe_key.json`, `test_ai_probe.py` and
`test_ai_probe_compare.py` once the AI work it serves is done.

    python3 scripts/generators/gen_ai_probe.py            write the files (only those whose content changed)
    python3 scripts/generators/gen_ai_probe.py --check    exit 1 if a file on disk differs from the generator's

It is a one-shot generator, not a post-load regenerator: a law, technology or building group added later does not
break anything, it only goes unread until the next run of this script, so run it before a probe run.

WHAT IT WRITES
  common/script_values/te_ai_probe_values.txt      one read-wrapper per logged field (`te_aip_<key>`)
  common/scripted_effects/te_ai_probe_effects.txt  arming, the per-country tick, the snapshot's lines, the counters
  common/on_actions/te_ai_probe_on_actions.txt     the monthly pulses and the decision hooks
  events/te_debug_ai_probe_events.txt              the two hidden console events
  scripts/analysis/ai_probe_key.json               how to decode the indexed fields (laws, strategies, techs)

WHAT THE LOG HOLDS (every line starts `TE_AIP `; `scripts/analysis/ai_probe_report.py` reads them)
  ARM v=<version>              once, when the probe arms; a `CANARY` line per data function follows (below)
  K <k> y=<year> ...           each month: the tick `k` (months since arming) against the game date
  S <group> <TAG> <id> <k> key=value ...
                               the yearly snapshot of one country, a line per field group. A country's snapshot
                               month is its id modulo 12, so a twelfth of the world reports each month and no tick
                               writes more than the log's rotation can hold. `id` is a serial the probe gives each
                               country object (two objects can share a tag in a civil war). From version 3 the
                               month is a calendar month (0 = January): a country reports at its first monthly
                               pulse in that month or after it, once each calendar year (te_aip_country_tick).
                               Versions 1 and 2 counted twelve of the country's pulses, which are 30 days apart,
                               so a report drifted five days earlier a year and every six years or so fell twice
                               in one calendar year (January and December). Version 2 adds O2
                               (manufacturing staffing without the Construction Sector, then the sector itself:
                               staffing, subsidies, methods, the construction good's price and orders, and the
                               Construction Sites' staffing), J1 (each institution's
                               maximum investment), R1 (the army by unit type) and H1 (specific technologies), and
                               the construction purchase's remaining terms to C2 and `n_law_set` to N2.
  X <n> <TAG> <id> <k> ...     with each snapshot: figures only the interface's data functions give (the
                               budget's lines, construction used and unused, innovation against its cap, the
                               technology being researched and the law being enacted by name). Each is also
                               printed alone at arming (`CANARY <name> v=...`): a data function the engine does
                               not have drops its whole line, and the canary shows which. All 21 printed in the
                               first run (2026-11-15).
  E <event> <TAG> <id> <k> ... a decision as it happens: a law enactment started, passed, failed or ended, a
                               default and its end, a diplomatic play. From version 2 a law's end says how it ended
                               (`how`: ai_probe_key.json, law_end_how) and a play gives its type and both sides'
                               ranks. From version 7, with Private Actors' rule on: a firm's declared move
                               (pa_declare: its kind and the firm's goal), its answer (pa_answer: verb 31 granted,
                               32 stood aside, 33 refused; its kind; why, 1 for the posture's default) and the state's
                               action against a firm (pa_state: its ledger code).
  W <k> y=<year> ...           from version 2, once a year (the month the probe armed in, and every twelfth after):
                               the world outside the AI countries, which no snapshot covers (decentralized nations
                               and the states they hold). Version 2 counted them with `every_country`, which does
                               not reach a decentralized nation, so its `dn` and `dn_states` read 0 in every line;
                               version 3 counts them with `every_decentralized_country` and adds two independent
                               reads of the same land: every state in the world, and the states of every country
                               `every_country` reaches (WORLD_FIELDS).
Version 3 also adds the banking cycle to C2 (its phase, `finance_cycle_value`, its momentum, a crash in the last
365 days; BANK_PHASES) and the months in a panic or downturn to the counters (`n_bank_down`).
Version 4 (2026-11-16) adds what the analysis of the first late-game run (1925 to 1948) could not see (#1877): H2,
the technologies that gate electricity and radios (TECH_FLAGS_4); P1 and P2 (version_4_fields): electrification
(states with a power plant, power levels queued, Electricity made, bought and its price, urban centres by street
lighting, the radios market), the construction queue by kind, the construction cost scaling, what the bureaucracy's
modifiers add and multiply, the workforce's slack, and a census of the army's battalions (te_aip_unit_census: new
since the last report, of another type than at the last report; retired in version 6); X7 and X8, the institutions' bureaucracy cost and
the strata's standard of living (DATA_FUNCTIONS); and the W line's three game rules (RULES), so a log says which
setting its fields ran under. `bt_company_headquarter` reads the headquarters' group from version 4 (BUILDING_TYPE_READS).
Version 5 (#1877) adds to C2 the interest rate the construction purchase reads (`rate`, the rate paid, and
`rate_base`, the world reference rate it is read against), what the rate asks of the purchase (`cm_reserve`, the
reserve it asks the country to keep, and `cm_credit`, the debt it allows, each a share of its limit), `cm_pass`,
the levels the AI construction pass has queued for the country since the game began (te_ai_build_pass_effects.txt),
and what its railway entry reads: `inf_short_states`, the states whose infrastructure is short of its usage, and
`inf_short`, their shortfall in all, which count unincorporated states and any shortfall; and, at the end of B2,
`rail_sites`, the states the entry would act on (te_ai_build_pass_railway_site: incorporated, short by more than
its margin). C2 is full, and a line of its own would take a snapshot past the five lines version 4 allowed it (the
log rotates every 512 KB), so it joins the line with room nearest in kind: the country's buildings by type.
Version 6 (#2090) takes out the army census: a combat unit holds no variables (its canary, `TE_AIP CANARY unit_vars`,
read v=0 in the first game it ran in, 2026-11-26: "This scope doesn't support variables"), so the battalions could not
be marked and every u_* field read 0. Its six fields leave the end of P2 (RETIRED_TAIL), with the canary, the
battalion's type index and the marks; the net change in irregulars (report table 4b) still reads from the R line.
Version 7 (2026-11-28, Private Actors' phase 7: spec § 17) counts the firms' goals and moves. With
te_private_actors_rule on, each report adds Z1 (the country's firms by goal, by condition, those awaiting their first
turn, and those whose Survival pressure passes 80) and Z2 (the Private Actors ledger's lines since the last report,
by tier: routine, opportunistic, threshold, declared, answer, the state's actions, outcomes, goal changes, postures
and the record's own; the lines of a code the table lacks; the secret ones). Both are keyed lines under `pa_lines`
in the key, not `lines`, since a game with the rule off never prints them. Each declared move, its answer and each
of the state's actions also log an E line as they happen (pa_declare, pa_answer, pa_state). The counts come from
the ledger's one writer, te_pa_ledger_add (te_pa_ledger_effects.txt, hand-written), which calls te_aip_pa_ledger
behind the probe's latch: that one call is the probe's only line in Private Actors' files, and goes with the probe.
PA_LEDGER maps every ledger code to its tier; the W line gains the rule's setting (`r_pa`).
The actor chassis S4 (2026-12-01) adds Z3, the movement host: the country's movement actors (political movements
holding a Private Actors record), those awaiting their first turn, by condition (growing, steady, weakening), their
dues a year, and the host's own lines since the last report by code (attached 340, re-formed 341, suspended 342), so a
soak with the debug host on reads how many records were made, waited and came back. A game with no movement actor
prints zeros there; the line is keyed under `pa_lines`, so an older log simply has none.
The organizations' slice A1a (2026-12-01) adds Z4: the country's organizations by stage, by archetype, by militancy's
band (0-24, 25-49, 50-74, 75-100) and those in their movement's uprising, keyed under `pa_lines` as Z3 is. Slice A1b
(2026-12-02) adds Z5: the state's actions against its organizations, the requests it granted, the verdicts and the
answers to terms since the last report, by ledger code (`n_org_<name>`), keyed the same way; slice A2a (2026-12-02)
adds the Union's verbs to it (Drive, Strike and Boycott, open and secret: `n_org_drive`, `_drive_s`, `_strike`,
`_strike_s`, `_boycott`). Slice A2b (2026-12-02) adds Z6: an organization's petitions (`n_org_petition`) and those
granted (`_pt_granted`), the talks opened (`_talks`), Call Off the Strike (`_calloff`), Sabotage and Assassinate
(`_sabotage`, `_assn`, and with the author unknown `_sabotage_s`, `_assn_s`; a failed attempt `_assn_failed`), keyed
the same way. Slice B1 (2026-12-03) adds Z7: the Vanguard or paramilitary's verbs and the Union's Street Fight
(`n_org_fight`, `_expropriate`, `_attack`, `_infra`, `_lead`, `_voice`, each open or with the author unknown `_s`, and
the failed attempts `_lead_failed`, `_voice_failed`), the attempts on the head of state and the heir (`_regicide`,
`_heir`, `_regicide_failed`, `_heir_failed`) and the March's answers (`_march_let`, `_march_policed`,
`_march_forbidden`), keyed the same way. Slice C (2026-12-03) adds Z8: the National organization's Disobedience and
Parallel Administration (`n_org_disobey`, `_parallel`, each with the author unknown `_s`), its Boycott and Sabotage of
a concession (`_cn_boycott`, `_cn_sabotage`, `_cn_sabotage_s`) and a Sweep's end of a Parallel Administration
(`_parallel_swept`), keyed the same way; its Attack, Sabotage of infrastructure and Assassinate count in Z7's. Slice
B2 (2026-12-03) adds Z9: the attack on civilians (`n_org_deed`), Protect (`_protect`) and the six-month window's
verdict, let be or answered (`_deed_let`, `_deed_answered`), keyed the same way.
Every figure in an S line comes through a script value (`[THIS.ScriptValue('x')|n]`), the one accessor form the
mod has always seen print (docs/guides/scripting_best_practices.md, `debug_log` Loc-String Templating Limitations).

Counters (`n_*` in the N group) are flows since the country's last snapshot: buildings built and expanded by
class, production-method changes, technologies acquired, laws started, plays started, companies founded.

OLD LOGS. A version-1 log (the first long run, 2026-11-16) must go on parsing with this version's key, so a new
field or line is only ever added: no line is renamed or renumbered, a field joins the end of its group, and a
positional line (`POSITIONAL`) never takes another field, since its lines are read by position. New positional
fields go on a line of their own: a group of their own, or a later part of the group that starts a new line
(version 4's H2, `field_groups` giving H twice). A field is retired only from the end of a positional line, and the
key names it (`retired_tail`, from RETIRED_TAIL), so an older log's longer line still reads: the parser drops that
many values from its end (version 6's army census).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

VERSION = 7
PREFIX = "te_aip_"
FIELDS_PER_LINE = 15
POSITIONAL_PER_LINE = 22
# Groups whose lines carry bare values, semicolon-separated, in the order ai_probe_key.json gives (`lines`): the bulk
# of a snapshot, at a third of the bytes of key=value. J, R and H are version 2's, P version 4's.
POSITIONAL = ("L", "T", "I", "G", "J", "R", "H", "P")
# Version 2's positional groups each fit one line (test_ai_probe.py holds every line under 1,500 characters);
# version 1's keep POSITIONAL_PER_LINE, so their lines read as they did. P's fields have long names, so 18 a line.
LINE_SIZE = {"J": 30, "R": 30, "H": 30, "P": 18}
# The snapshot lines each version added, so that `check` expects of a log only the lines its version printed.
# A line a later version adds goes under that version (test_ai_probe.py fails on a line under none).
LINES_ADDED = {
    1: ["A1", "A2", "F1", "F2", "F3", "U1", "U2", "C1", "C2", "O1", "M1", "Y1", "L1", "L2", "L3", "T1", "T2",
        "I1", "I2", "G1", "G2", "G3", "B1", "B2", "N1", "N2"],
    2: ["O2", "J1", "R1", "H1"],
    3: [],          # version 3 added fields to C2 and N2, the W line's fields, and the calendar schedule
    4: ["H2", "P1", "P2"],
    5: [],          # version 5 added fields to C2 (the rate the purchase reads, and the AI construction pass) and B2
    6: [],          # version 6 took the army census's six fields off the end of P2 (RETIRED_TAIL)
    7: [],          # version 7's Private Actors lines are printed only with that rule on: PA_LINES, not `lines`
}

VALUES_FILE = "common/script_values/te_ai_probe_values.txt"
EFFECTS_FILE = "common/scripted_effects/te_ai_probe_effects.txt"
ON_ACTIONS_FILE = "common/on_actions/te_ai_probe_on_actions.txt"
EVENTS_FILE = "events/te_debug_ai_probe_events.txt"
KEY_FILE = "scripts/analysis/ai_probe_key.json"

HEADER = (
    "# AUTO-GENERATED by scripts/generators/gen_ai_probe.py. Do not edit manually.\n"
    "# TEMPORARY (2026-11-15): the AI telemetry probe. Inert in a played game; it arms itself in a game with no\n"
    "# human player, or from the console with `event te_debug_ai_probe.1` (`.2` disarms). What it logs and why:\n"
    "# the generator's docstring and docs/testing/ai-probe-runbook.md. Remove with the generator.\n"
)

# AI strategies are not in vanilla_parsed, so their names are listed here (vanilla 1.15.1's
# common/ai_strategies/01_admin, 02_diplomatic, 02_subject_diplomatic and 03_political files, plus the mod's two).
# `test_ai_probe.py` holds the list to the game's files where a game is installed.
STRATEGIES = {
    "admin": [
        "ai_strategy_agricultural_expansion", "ai_strategy_resource_expansion", "ai_strategy_industrial_expansion",
        "ai_strategy_plantation_economy", "ai_strategy_placate_population", "ai_strategy_colonial_extraction",
        "ai_strategy_montenegro_admin",
    ],
    "political": [
        "ai_strategy_conservative_agenda", "ai_strategy_reactionary_agenda", "ai_strategy_progressive_agenda",
        "ai_strategy_egalitarian_agenda", "ai_strategy_nationalist_agenda", "ai_strategy_consolidation_agenda",
        "ai_strategy_confrontation_agenda", "ai_strategy_maintain_mandate_of_heaven", "ai_strategy_meiji_restoration",
        "ai_strategy_tanzimat_reforms", "ai_strategy_great_reforms",
    ],
    "diplomatic": [
        "ai_strategy_maintain_power_balance", "ai_strategy_territorial_expansion", "ai_strategy_colonial_expansion",
        "ai_strategy_economic_imperialism", "ai_strategy_armed_isolationism", "ai_strategy_anti_imperialism",
        "ai_strategy_restore_natural_borders", "ai_strategy_prussia_of_the_balkans",
        "ai_strategy_socialism_in_one_country", "ai_strategy_world_revolution", "ai_strategy_unify_china",
        "ai_strategy_unify_ethiopia", "ai_strategy_unify_germany", "ai_strategy_unify_italy",
        "ai_strategy_subject_maintain_autonomy", "ai_strategy_subject_overlord_compliance",
        "ai_strategy_subject_strengthen_self", "ai_strategy_subject_break_free", "ai_strategy_irredentist",
        "ai_strategy_un_mandate",
    ],
}

COUNTRY_TYPES = ["recognized", "unrecognized", "colonial", "decentralized", "company"]
RANKS = ["great_power", "major_power", "minor_power", "insignificant_power", "unrecognized_major_power",
         "unrecognized_regional_power", "unrecognized_power", "decentralized_power"]

# Building types logged by level beside the groups, where one type is the thing to watch.
BUILDING_TYPES = [
    "building_construction_sector", "building_government_administration", "building_university",
    "building_barrack", "building_conscription_center", "building_military_base", "building_shipyard",
    "building_naval_administration", "building_naval_logistics_center", "building_port", "building_railway",
    "building_highway", "building_airport", "building_network_infrastructure", "building_power_plant",
    "building_hydro_plant", "building_nuclear_plant", "building_renewable_energy_plant", "building_fusion_plant",
    "building_urban_center", "building_trade_center", "building_art_academy", "building_financial_district",
    "building_manor_house", "building_company_headquarter", "building_public_housing", "building_software_industry",
    "building_electronic_components_and_semiconductor_industry",
]
# A building type logged by its group's levels instead. The engine makes a building type of its own for each company
# type (building_company_basic_fabrics, ...) from vanilla's headquarters template, so the template type is no
# headquarters in a game: `bt_company_headquarter` read 0 in every snapshot of versions 1 to 3 while
# `bg_company_headquarter` (G2) read in every snapshot with a company (scripting_best_practices.md, A Company's
# Headquarters Is a Building Type of Its Own). From version 4 the field reads the group, the same figure as G2's, so
# that the B line keeps its fields and old logs read as they did.
BUILDING_TYPE_READS = {"building_company_headquarter": "bg_company_headquarter"}

# The mod's budget mirrors: each system's script-charged expense or income, as the Budget panel itemizes it. The
# 2026-11-15 save study found script expenses at 2.5% of AI GDP and could name a third of them.
BUDGET_EXPENSES = ["banking", "climate", "colonial", "covert", "culture", "drugs", "energy_industry", "family",
                   "nuclear", "nuclear_taboo", "pensions", "space", "un"]
BUDGET_INCOMES = ["pension_reform", "reserve", "tax_code", "un", "war_tax"]

# Building classes whose staffing and retooling are summed (levels in buildings under half staffed, levels
# carrying the retooling modifier). The same study read AI manufacturing at 48% staffed and 46% retooling in 1958.
STAFFING_CLASSES = [("mfg", "bg_manufacturing"), ("infra", "bg_infrastructure"), ("power", "bg_power"),
                    ("mine", "bg_mining")]
# The rt_* fields (levels carrying te_pm_retooling, the retooling script puts on a building) read 0 by design under
# four of free_market_construction_rule's five settings: no_retooling, no_maintenance and disabled charge no
# building, and no_ai_retooling no AI-owned one (te_building_retooling_waived, read by the production-method hook), so
# a yearly snapshot finds none. Until 2026-12-08 the engine's own pm_retooling was the cost and script took it
# off again a day later; runs before that read it. Every run before version 4 was made
# under no_retooling (the owner's last lobby rules, 2026-11-16), which is why rt_* read 0 in all of them; the save
# study's 36-52% retooling was of a game under `enabled`. Version 4 logs the setting on the W line (RULES).
RETOOLING_WAIVED = ["free_market_construction_no_ai_retooling", "free_market_construction_no_retooling",
                    "free_market_construction_no_maintenance", "free_market_construction_disabled"]

# Production methods a modern economy should have left: (key, building type, method).
STALE_METHODS = [
    ("uc_no_light", "building_urban_center", "pm_no_street_lighting"),
    ("uc_no_transit", "building_urban_center", "pm_no_public_transport"),
    ("uc_stalls", "building_urban_center", "pm_market_stalls"),
    ("ga_simple", "building_government_administration", "pm_simple_organization"),
    ("uni_scholastic", "building_university", "pm_scholastic_education"),
]

# The classes a finished building is counted under (the first group that matches).
BUILT_CLASSES = [
    ("gov", ["bg_government"]),
    ("mil", ["bg_military"]),
    ("infra", ["bg_infrastructure", "bg_private_infrastructure"]),
    ("power", ["bg_power"]),
    ("ind", ["bg_manufacturing"]),
    ("res", ["bg_mining", "bg_logging", "bg_fishing", "bg_whaling", "bg_oil_extraction", "bg_rubber"]),
    ("agri", ["bg_agriculture", "bg_plantations", "bg_ranching"]),
]

# Event counters kept on the country between two of its snapshots. `law_set` (version 2) counts a law activated
# other than by a passed enactment: by script (the mod's law-consistency sweep, an event), a revolution, or a new
# country's setup. `bank_down` (version 3) counts the country's monthly pulses with its banking cycle in a panic or
# a downturn (banking_cycle_is_recession), so that a crash between two snapshots shows.
COUNTERS = (
    ["built", "expanded"] + [f"built_{name}" for name, _ in BUILT_CLASSES]
    + ["pm", "tech", "law_start", "law_pass", "law_fail", "law_end", "default", "play", "war", "reform", "company",
       "colony", "inst_up", "inst_down", "law_set", "bank_down"]
)

# The banking cycle's phases (the C2 line's `bank_phase`, 1-based; 0 is no cycle running): the bands of
# finance_cycle_value that common/scripted_triggers/market_triggers.txt's banking_cycle_is_* triggers test (under
# 10, 25, 40, 60, 75, 88, then frenzy), which the journal entry's phase modifiers follow in every economy type.
# A cycle runs only once te_banking_cycle_running holds (the rule on, the entry held, the cycle started: a stock
# exchange and an Urban Center of level 5), so early in a game most countries read 0.
BANK_PHASES = ["panic", "downturn", "stagnation", "stable", "expansion", "boom", "frenzy"]

# How an enactment ended, the `how` of a law_end line (1-based). The engine has no hook for a cancellation, so
# the end hook reads what the pass and fail hooks marked just before it, and failing both, whether the law is still
# available. on_law_enactment_fail fires only when an enactment "fails by accumulating too many setbacks" (vanilla's
# 00_code_on_actions.txt), and in the first long run none of the 2,938 enactments that ended had more than 2 of the
# 3 setbacks a country may suffer (00_code_static_modifiers.txt: country_law_enactment_max_setbacks_add = 3): the
# 534 that ended unpassed were all stopped before a third, which is why the fail hook never fired.
LAW_END_HOW = [
    "passed",       # on_law_enactment_pass fired for it
    "failed",       # on_law_enactment_fail fired for it: the setbacks reached the country's maximum
    "cancelled",    # stopped with the law still available: by the AI, or by script
    "replaced",     # stopped with the law no longer available: a law set by script or a revolution barred it
                    # (vanilla's own on_law_activated hook cancels such an enactment)
]

# The tax and wage levels the F group's `tax_level`, `gov_wage` and `mil_wage` print, 0-based (the first long run
# printed 0 to 4 for tax and the military wage, medium the commonest).
LEVEL_NAMES = ["very_low", "low", "medium", "high", "very_high"]
LEVEL_FIELDS = ["tax_level", "gov_wage", "mil_wage"]

# Technologies logged one by one (the H line), for the gates the first run's analysis could only infer:
# Religious, Private and Public Schools; the era-3 society technologies vanilla's AI weights for Per-Capita
# taxation and Interventionism wait for; the era-2 alternative proposed for them and the Per-Capita unlock; the
# colonial laws, malaria and severe malaria; Professional Army. The unlocking technology of every unit type the R
# line names follows them (`unit_techs`). The generator stops on a key no file defines.
TECH_FLAGS = [
    "rationalism", "academia", "empiricism",
    "civilizing_mission", "human_rights", "pan-nationalism",
    "nationalism", "currency_standards",
    "colonization", "quinine", "malaria_prevention",
    "military_drill",
]

# The army by unit type (the R line): each type of these groups up to this tier (the era of its unlocking
# technology) by its share of the army, then sums for what is past it, so the shares add up to the whole army.
UNIT_LINE_GROUPS = ["combat_unit_group_infantry", "combat_unit_group_artillery", "combat_unit_group_cavalry"]
UNIT_LINE_MAX_TIER = 6
UNIT_SUM_GROUPS = [("u_tanks", "combat_unit_group_tanks"), ("u_marines", "combat_unit_group_marines"),
                   ("u_air", "combat_unit_group_aircraft")]

# The Construction Sector itself (version 2, the end of the O group). The first long run's analysis found that in
# the 20 largest economies the manufacturing levels under half staffed were almost exactly the Construction
# Sector's levels (Great Britain 1836: 80 against 82), while the construction good sold at 1.3 to 1.5 times its
# base price; vanilla's AI expands no building under PRODUCTION_BUILDING_LOW_EMPLOYMENT_THRESHOLD (00_ai.txt: 0.8,
# "unless those buildings hired last week"). These fields measure the sector where that was an inference: its
# staffing against both thresholds, its staffed levels (level times occupancy, so the report divides by its levels
# for the mean), its subsidies, its levels by construction method, and the construction good in the country's
# market. The market-placed Construction Sites are a building of their own (te_construction_market_site, group
# te_construction_market_bg), so their staffing is logged apart: a site short of workers is not a sector short of
# them.
CONSTRUCTION_SECTOR = "building_construction_sector"
CONSTRUCTION_SITE = "te_construction_market_site"
CONSTRUCTION_GOOD = "construction"
AI_EXPANSION_STAFFING = 0.8
# The sector's methods named one by one (vanilla's four: wooden, iron frame, steel frame, arc-welded); the mod's
# later ones are summed (cs_pm_later), so the line keeps its length as methods are added.
CONSTRUCTION_METHODS_NAMED = 4

# --- Version 4: what the first late-game run's analysis could not see (#1877) ---------------------------------------
# The technologies behind electricity and radios (the H2 line): Electrical Generation unlocks the power plant and
# electric street lights (vanilla pm_electric_streetlights, which requires Electricity), Steam Turbine the power
# plant's coal-fired method, Radio the
# mod's radio factory (building_electrics_industry_radio) and Telephone vanilla's electrics industry, which also
# carries the radios group. The units the analysis found blocked (squad infantry, mechanized infantry, siege
# artillery, light tanks) are unlocked by nco_training, mobile_armor and defense_in_depth, already on H1 (unit_techs);
# what blocks them is their upkeep of radios, whose market P2 reads. The generator stops on a key no file defines.
TECH_FLAGS_4 = ["electrical_generation", "steam_turbine", "radio", "telephone"]
# The urban centre's street lighting (P1): the gas method, and the electric ones, which are every method after it in
# the group (vanilla's electric street lights and the mod's three later ones). With pm_no_street_lighting (O1's
# uc_no_light) the three add up to the urban centres' levels.
STREET_LIGHTING_GROUP = "pmg_street_lighting"
STREET_LIGHTING_NONE = "pm_no_street_lighting"
STREET_LIGHTING_GAS = "pm_gas_streetlights"
# The construction queue by kind (P1, P2): queued levels of each kind's buildings, counted in either queue (a
# building's levels once its queued constructions finish, less its levels: te_construction_market_building_queued_levels).
# Universities, administrations and military buildings are government buildings; infrastructure and power plants can
# be queued by either queue, so the report sets the first three against queue_gov and the last two against the whole
# queue.
QUEUE_KINDS = [
    ("q_power", "is_building_group = bg_power"),
    ("q_uni", "is_building_type = building_university"),
    ("q_admin", "is_building_type = building_government_administration"),
    ("q_mil", "OR = { is_building_group = bg_military is_building_type = building_military_base }"),
    ("q_infra", "is_building_group = bg_infrastructure"),
]
QUEUED_LEVELS = "te_construction_market_building_queued_levels"
# Electricity is a local good (vanilla goods: local = yes), priced in each state, so it is read through the states,
# with the power grid's own state values (common/script_values/power_grid_values.txt, which its self-checks read).
ELECTRICITY_VALUES = {"made": "te_grid_electricity_production", "used": "te_grid_electricity_consumption",
                      "price": "te_grid_chk_price_now_value"}
# Game rules the probe's fields depend on (the W line, from version 4): each a 1-based index into its settings, 0
# for none. has_game_rule on a setting no file defines is TRUE (scripting_best_practices.md), so the generator stops
# on a setting it does not find in common/game_rules/. A setting's test is the system's own trigger where it has one
# (the small-economy and banking rules are read only through theirs: test_construction_cost_scaling.py holds the
# first to it). free_market_construction_rule's triggers tell only market from direct and waived retooling from not,
# so the probe, alone, reads its five settings by name.
RULES = [
    ("r_fmc", "free_market_construction_rule", [
        "free_market_construction_enabled", "free_market_construction_no_ai_retooling",
        "free_market_construction_no_retooling", "free_market_construction_no_maintenance",
        "free_market_construction_disabled"]),
    ("r_small", "te_small_economy_construction_rule", [
        "te_small_economy_construction_disabled", "te_small_economy_construction_mild",
        "te_small_economy_construction_standard", "te_small_economy_construction_enabled"]),
    ("r_bank", "banking_system_rule", ["banking_system_enabled", "banking_system_simplified",
                                       "banking_system_disabled"]),
    # Version 7: Private Actors, whose lines (PA_LINES) print only with its rule on.
    ("r_pa", "te_private_actors_rule", ["te_private_actors_disabled", "te_private_actors_enabled"]),
]
# The tests of the settings read through a system's triggers, in RULES's order (common/scripted_triggers/
# te_construction_cost_triggers.txt, banking_policy_triggers.txt, te_monetary_triggers.txt). The others are
# `has_game_rule = <setting>`.
RULE_TESTS = {
    "r_small": ["te_small_economy_construction_on = no", "te_small_economy_construction_mild_on = yes",
                "te_small_economy_construction_standard_on = yes", "te_small_economy_construction_strong_on = yes"],
    "r_bank": ["te_mon_full_system = yes", "te_banking_system_on = yes", "te_banking_system_on = no"],
    # The rule's one reader (te_pa_rule_triggers.txt): test_private_actors.py fails on a has_game_rule for it anywhere
    # else.
    "r_pa": ["te_pa_on = no", "te_pa_on = yes"],
}


def rule_tests(name: str, settings: list[str]) -> list[str]:
    return RULE_TESTS.get(name) or [f"has_game_rule = {setting}" for setting in settings]


# --- Version 7: Private Actors (docs/systems/mod_systems/private_actors.md; spec § 17 phase 7) ----------------------
# With te_private_actors_rule on, each AI country's report adds two lines (PA_LINES): its firms by goal and by
# condition (Z1), and what they did since its last report, by tier (Z2). A declared move, its answer and each of the
# state's actions also log an E line as they happen (pa_declare, pa_answer, pa_state). The counts come from the
# ledger: every line a firm's action writes passes through its one writer, te_pa_ledger_add
# (te_pa_ledger_effects.txt), which calls te_aip_pa_ledger behind the probe's latch, so a played game pays one
# global-variable test a line.
#
# The goal codes of the firm record (te_pa_goal; plan § Storage), 1-based; 0 is no goal yet.
PA_GOALS = ["inputs", "market", "abroad", "law", "dominance", "labor", "tech", "survival"]
# The condition (te_pa_cond): 1 prospering, 0 steady, -1 failing (§ 5.4).
PA_CONDITIONS = [("prospering", 1), ("steady", 0), ("failing", -1)]
# Survival's pressure passes this only when prosperity is low and falling (§ 5.2a): it interrupts, and does not linger.
PA_SURVIVAL_LINE = 80
# The declared moves' kinds (te_pa_move_code_<token>, te_pa_moves_values.txt), 1-based. Protection is Task 10's;
# rights (investment rights abroad) the second pass's Concessions track's C5.
PA_KINDS = ["charter", "suit", "law", "relief", "protection", "rights"]
# The tiers a ledger line is counted under (§ 4.6's three, split as the report reads them), 1-based in the order the
# report prints them: a firm's routine verb (on its turn, from its goal's list, or the Survival chain's retrenchment);
# an opportunistic one, a holding founded when it can whatever its goal (a foundation endowed, a press or a laboratory
# founded); a threshold crossed (§ 4.6's middle tier); a declared move, its answer (Grant, Stand aside, Refuse; the
# frame's lines 31-33); the state's own action against a firm (the tab's State Actions, the AI's, and a charter
# granted unasked); an outcome (an exposure, a verdict, a holding lost, a pledge kept or broken: what followed a move);
# a change of goal; a posture set; the record's own events (an executive, a firm founded or dissolved).
PA_TIERS = ["routine", "opportunistic", "threshold", "declared", "answer", "state", "outcome", "goal", "posture",
            "chassis"]
# Every ledger code, its tier and what its line says (te_pa_ledger_line, te_pa_custom_loc.txt). One table for the
# script (te_aip_pa_tier_of, a chain of its ranges) and the reader (ai_probe_key.json, pa_ledger). A code it lacks
# is counted as `unknown` (and `check` names it): add Tasks 9 and 10's (120-159) here when they land, and rerun the
# generator. test_ai_probe.py holds the table to the ledger's custom loc, code by code.
PA_LEDGER = {
    # Task 2, the chassis (te_pa_ledger_effects.txt)
    1: ("goal", "now seeks Cheaper Inputs"), 2: ("goal", "now seeks A Protected Market"),
    3: ("goal", "now seeks Security Abroad"), 4: ("goal", "now seeks A Friendly Law"),
    5: ("goal", "now seeks Dominance"), 6: ("goal", "now seeks Labor Peace"),
    7: ("goal", "now seeks A Technical Lead"), 8: ("goal", "now seeks Survival"),
    9: ("chassis", "has a new executive"),
    10: ("threshold", "is failing"),
    11: ("threshold", "controls 40% of its sector"),
    12: ("chassis", "is established"),
    13: ("chassis", "is dissolved"),
    14: ("posture", "is Favored"), 15: ("posture", "is Tolerated"), 16: ("posture", "is Restrained"),
    17: ("goal", "no longer presses for anything"),
    18: ("outcome", "its petition lapses: the firm it named is dissolved"),
    19: ("outcome", "its petition lapses after a mod update"),
    # Task 4a, the trust and the foundation (te_pa_trust_effects.txt)
    20: ("routine", "forms a cartel"),
    21: ("threshold", "builds its cartel to a strength mark"),
    22: ("outcome", "no longer holds a cartel"),
    23: ("outcome", "is caught: proof found of its cartel"),
    24: ("outcome", "is exposed as having captured the regulator"),
    25: ("routine", "captures the regulator"),
    26: ("routine", "stalls a law"),
    27: ("opportunistic", "endows a foundation"),
    28: ("outcome", "no longer keeps a foundation"),
    29: ("routine", "pays to find proof against a cartel"),
    # Task 4b, declared moves (te_pa_moves_effects.txt) and the state's actions (te_pa_actions_effects.txt)
    30: ("declared", "declares a petition"),
    31: ("answer", "the state grants it"),
    32: ("answer", "the state stands aside"),
    33: ("answer", "the state refuses it"),
    34: ("state", "is placed under inquiry"),
    35: ("state", "is taken to court over its cartel"),
    36: ("outcome", "loses its case over its cartel"),
    37: ("outcome", "wins its case over its cartel"),
    38: ("state", "is audited over the regulator"),
    39: ("state", "has its cartel's rents levied"),
    # Task 5, politics at home (te_pa_politics_effects.txt). 43 and 44 are both the goal's campaign verb and its money
    # on its side of the law being enacted (te_pa_do_back_side, which te_pa_act runs after the goal's verb): one code
    # for both, so the probe counts them routine.
    40: ("routine", "speeds a law"),
    41: ("outcome", "led the winning side on a law"),
    42: ("outcome", "led the losing side on a law"),
    43: ("routine", "gives campaign money to a party"),
    44: ("routine", "gives patronage to an interest group"),
    45: ("outcome", "is exposed as the author of secret campaign money"),
    46: ("opportunistic", "founds a press"),
    47: ("outcome", "sees its press discredited"),
    48: ("outcome", "no longer keeps a press"),
    49: ("state", "has its press closed by the government"),
    50: ("routine", "spends Connections against a petition"),
    51: ("routine", "spends Connections for a petition"),
    52: ("outcome", "the government keeps its pledge on a law"),
    53: ("outcome", "the government keeps its pledge on a tariff"),
    54: ("outcome", "the government breaks its pledge on a law"),
    55: ("outcome", "the government breaks its pledge on a tariff"),
    56: ("outcome", "speeds a law at no cost, on the government's pledge"),
    57: ("outcome", "the pledge on a tariff lapses"),
    # The third pass's laws track, the campaign for a law (te_pa_campaign_effects.txt; 180-199): its start and end are the
    # goal's routine (the turn decides them), the law in force an outcome.
    180: ("routine", "begins to campaign for a law"),
    181: ("routine", "ends its campaign for a law"),
    182: ("outcome", "sees the law it campaigned for in force"),
    183: ("routine", "gives campaign money to a movement"),
    184: ("routine", "spends campaign money against a movement"),
    # Task 6, the workforce (te_pa_workforce_effects.txt)
    60: ("routine", "pays for its workers' welfare"),
    61: ("routine", "hires men to break a strike"),
    62: ("outcome", "breaks a strike with bloodshed"),
    63: ("outcome", "is exposed as having hired strikebreakers"),
    64: ("routine", "builds a company town"),
    65: ("routine", "builds a harsh company town"),
    66: ("outcome", "its company town turns harsh"),
    67: ("outcome", "its company town turns mild"),
    68: ("outcome", "no longer keeps a company town"),
    69: ("state", "has troops sent against its strikers"),
    70: ("state", "is put to arbitration"),
    71: ("state", "has its company town broken up"),
    72: ("state", "is taken to court over the men it hired"),
    73: ("outcome", "loses its case over the men it hired"),
    74: ("outcome", "wins its case over the men it hired"),
    # Task 7, technology (te_pa_tech_effects.txt). 86 to 88 are written in the target country's ledger.
    80: ("routine", "funds research"),
    81: ("opportunistic", "founds a laboratory"),
    82: ("threshold", "builds its laboratory to full strength"),
    83: ("outcome", "no longer keeps a laboratory"),
    84: ("routine", "steals research"),
    85: ("outcome", "is exposed stealing research"),
    86: ("outcome", "a foreign firm steals research from it"),
    87: ("outcome", "a foreign firm is exposed stealing research from it"),
    88: ("outcome", "has its laboratory robbed"),
    # Task 8, relief (te_pa_relief_effects.txt): 100-103 are Survival's retrenchment, a routine verb
    100: ("routine", "stops paying for its press"),
    101: ("routine", "stops paying for its foundation"),
    102: ("routine", "stops paying for its laboratory"),
    103: ("routine", "stops paying for its weakest concession"),
    104: ("outcome", "pays for its holdings again"),
    105: ("outcome", "its relief line ends"),
    106: ("state", "has its relief line ended early by the government"),
    107: ("outcome", "dissolves its cartel, the term of its rescue"),
    108: ("outcome", "releases the regulator, the term of its rescue"),
    109: ("outcome", "is paid two years of its relief line at once, in a panic"),
    # Task 9, concessions abroad (te_pa_abroad_effects.txt). A line written to both ledgers counts in each.
    120: ("opportunistic", "opens a concession"),
    121: ("outcome", "no longer keeps a concession"),
    # colonial step 3a (te_pa_ce_effects.txt): a holding kept as a concession at a colony's peaceful release
    122: ("outcome", "keeps its property in a freed colony as a concession"),
    123: ("outcome", "contests a state with a firm of another country"),
    124: ("outcome", "is driven out of a concession by a rival"),
    125: ("outcome", "drives a rival out of a concession"),
    126: ("routine", "bribes officials at a concession"),
    127: ("outcome", "is exposed bribing officials"),
    128: ("routine", "hires armed men at a concession"),
    129: ("outcome", "its armed men cause an incident"),
    130: ("state", "faces expulsion by the host"),
    131: ("state", "is expelled by the host"),
    132: ("outcome", "is no longer to be expelled"),
    133: ("state", "loses a concession to nationalization"),
    134: ("state", "has a concession troubled by nationalization"),
    # the protection pledge (the 2026-12-13 pledges design, te_pa_protect_effects.txt): its endings
    135: ("outcome", "has its government win it a Corporate Concessions treaty, as pledged"),
    136: ("outcome", "has its government move against the country that took its concession, without a treaty"),
    137: ("state", "loses its government's pledge of protection: the state changed hands"),
    # Task 10, pulled abroad (te_pa_protect_effects.txt). The petition itself is the frame's 30-33 (kind 5). The
    # ladder's open defiance and a turn to a protector are § 4.6's major tier, but they follow a Forbid rather than
    # being declared on the frame, so they count as outcomes: only 30 is a declaration (the reader matches pa_declare).
    140: ("outcome", "has its concession guaranteed by its government"),
    141: ("outcome", "has its government claim the land and take colonization rights behind its trading post"),
    142: ("outcome", "gives up its concession as its government ordered"),
    143: ("routine", "keeps its concession open against orders, in secret"),
    144: ("outcome", "is exposed keeping its concession open against orders"),
    145: ("outcome", "defies its government over its concession"),
    146: ("outcome", "asks another power to take its concession under its flag"),
    147: ("outcome", "is turned down by the power it asked"),
    148: ("outcome", "has its concession pass under another power's flag"),
    149: ("state", "is paid by its government to give up its concession"),
    150: ("state", "is backed by its government after all, against a protector"),
    151: ("state", "has its government move against the host over a lost concession"),
    152: ("outcome", "is left unprotected: a pledge broken"),
    153: ("routine", "gives secret campaign money in the host"),
    154: ("outcome", "is exposed giving campaign money in the host"),
    155: ("state", "is taken to court for its defiance"),
    156: ("outcome", "loses its case: its defiant concession closes"),
    157: ("outcome", "wins its case: its defiance stands"),
    158: ("routine", "is matched by a foreign government's election interference (the host's line)"),
    159: ("state", "is the subject of the host's inquiry into foreign money"),
    # The second pass's Concessions track (te_pa_abroad_effects.txt; 160-179). A line written to both ledgers counts in
    # each.
    160: ("outcome", "loses the legal basis for its concession"),
    161: ("outcome", "regains a legal basis for its concession"),
    # C5, the petition for investment rights (te_pa_rights_effects.txt): its pledge's endings and the treaty an AI
    # government signs for it, in the home's ledger only.
    162: ("outcome", "has its government obtain the rights it asked for"),
    163: ("outcome", "is let down: its government did not obtain the rights it pledged"),
    164: ("state", "loses its pledge of rights: the state changed hands"),
    165: ("outcome", "has its government sign an investment treaty for it"),
    # The third pass's Favor (te_pa_favor_effects.txt; 200-229): Favor earned by its cause and a petition met (the
    # outcomes), a favor called in and a request's end (the state of the relation), and secret money asked for exposed.
    200: ("outcome", "counts a law now in force in its government's favor"),
    201: ("outcome", "counts a tariff moved its way in its government's favor"),
    202: ("outcome", "counts a legal basis for its concession in its government's favor"),
    203: ("outcome", "counts the charter it was granted in its government's favor"),
    204: ("outcome", "counts a suit against its input's cartel in its government's favor"),
    205: ("outcome", "counts its petition, met, in its government's favor"),
    210: ("state", "eases its cartel at its government's request"),
    211: ("state", "stands down on a law at its government's request"),
    212: ("state", "backs a law at its government's request"),
    213: ("state", "gives patronage to a group in government at its government's request"),
    214: ("state", "gives to the governing party's campaign at its government's request"),
    215: ("state", "restricts supply again: its eased cartel's term is out"),
    216: ("state", "no longer eases its cartel: the cartel is gone"),
    217: ("outcome", "is exposed giving secret money at its government's request"),
    218: ("state", "no longer eases its cartel: its firms keep no money of their own"),
    # Pressure on a rival's holding (issue #2160, te_pa_rivals_effects.txt; 230-244): the four attacks (a firm's own
    # verbs, by its goal), a secret stirring exposed and a holding free of pressure (outcomes). 240-241, Leave Them Be
    # and its end, retired on 2026-12-20 (Favor's Mend Fences, 223, took its place), stay below.
    230: ("routine", "undercuts a rival's cartel"),
    232: ("routine", "wages a press war on a rival's paper"),
    233: ("routine", "hires away a rival's researchers"),
    234: ("routine", "stirs up a rival's company town in secret"),
    235: ("outcome", "is exposed stirring up a rival's company town"),
    236: ("outcome", "is free of its rivals' pressure on its cartel"),
    237: ("outcome", "is free of its rivals' pressure on its press"),
    238: ("outcome", "is free of its rivals' pressure on its company town"),
    239: ("outcome", "is free of its rivals' pressure on its laboratory"),
    # The proposals' PA 7 (te_pa_favor_effects.txt): Drop the Petition, Share Your Research asked and ended.
    219: ("state", "withdraws its petition at its government's request"),
    220: ("state", "shares its research at its government's request"),
    221: ("state", "keeps its research to its own list again: its five years are out"),
    222: ("state", "withdraws from a concession at its government's request"),
    223: ("state", "eases its Grievance at its government's request"),
    # Leave Them Be and its end, retired 2026-12-20 (nothing writes them now); kept so the log's fields keep their order.
    240: ("state", "leaves its rivals be at its government's request"),
    241: ("state", "may press its rivals again: its five years are out"),
    # pa4's Favor requests (te_pa_favor_effects.txt; 245-254): Invest Here and Keep the Peace, asked and ended.
    245: ("state", "leans its investment to a state at its government's request"),
    246: ("state", "no longer leans its investment to a state: the term is out"),
    247: ("state", "no longer leans its investment to a state: the state left its country"),
    248: ("state", "no longer leans its investment to a state: its firms keep no money of their own"),
    249: ("state", "keeps the peace at its works at its government's request"),
    250: ("state", "may break strikes again: its term of keeping the peace is out"),
    251: ("state", "no longer keeps the peace: its firms keep no money of their own"),
    # Issue #2202, a law that forbids monopolies (te_pa_trust_effects.txt; 255-257): the government's choice for its
    # chartered firms (the state's), and a grandfathered charter's years out (an outcome).
    255: ("state", "loses its monopoly charter: a law forbids monopolies"),
    256: ("state", "keeps its monopoly charter ten more years under a law that forbids monopolies"),
    257: ("outcome", "loses its monopoly charter: its ten years under a law that forbids monopolies are out"),
    # Directed Privatization (te_pa_pz_effects.txt; 260-262): the government sells, discounts or grants a firm its levels.
    260: ("state", "buys government levels at the market rate"),
    261: ("state", "buys government levels at a discount"),
    262: ("state", "is granted government levels"),
    # Build Works (te_pa_wk_effects.txt; 263-265): a firm's own works begin, stand, or stop.
    263: ("routine", "begins works on a level it will own"),
    264: ("outcome", "completes a level it owns"),
    265: ("outcome", "stops its works, the unspent money refunded"),
    # The actor chassis S3, a movement actor's own lines (te_pa_ma_effects.txt; 340-359 the chassis's): its record
    # attached, re-formed and suspended (S4's), and a new voice, the record's own events; its condition weakening, a
    # threshold crossed. Its goals' (301-339, S5) are added when they land; the organizations' (360 and up) below.
    340: ("chassis", "is organized, and collects dues from its supporters"),
    341: ("chassis", "re-forms, and takes up its organization where it left it"),
    342: ("chassis", "disbands, and its organization waits for it to re-form"),
    343: ("threshold", "is weakening"),
    344: ("chassis", "has a new voice"),
    # Organizations A1a (the organizations design § 21.20; te_pa_org_effects.txt): a stage crossed, up or down, a
    # threshold; the uprising's join, defeat and rise to power, outcomes.
    360: ("threshold", "grows militant"),
    361: ("threshold", "goes underground"),
    362: ("threshold", "takes up arms"),
    363: ("threshold", "lays down its arms but stays underground"),
    364: ("threshold", "comes out of hiding"),
    365: ("threshold", "returns to lawful politics"),
    366: ("outcome", "joins its movement's uprising"),
    367: ("outcome", "is defeated with its movement's uprising"),
    368: ("outcome", "comes to power with its movement's uprising"),
    # Organizations C (the organizations design § 14; te_pa_org_slot_effects.txt): a live organization of a cultural
    # or religious kind displaced from its identity slot by a larger movement, its record closed.
    369: ("outcome", "disbands, displaced by a larger minority or faith movement"),
    # Organizations A1b (the organizations design § 10.2, § 10.5, § 21.20; te_pa_osa_effects.txt): the state's actions
    # and the requests it grants (the state's), a verdict, an answer to terms and a broken pledge (outcomes), an
    # exposure and recognition lapsing (thresholds), and the organization's own Rally (routine).
    370: ("state", "is put under inquiry by the government"),
    371: ("state", "is recognized by the government"),
    372: ("state", "has its recognition revoked by the government"),
    373: ("state", "is banned by the government"),
    374: ("state", "has its ban lifted by the government"),
    375: ("state", "has its leaders prosecuted"),
    376: ("outcome", "has its leaders convicted"),
    377: ("outcome", "has its leaders acquitted"),
    378: ("state", "is swept by the state"),
    379: ("threshold", "has its network exposed"),
    380: ("threshold", "has its armed wing exposed"),
    381: ("state", "is answered with Emergency Measures by the government"),
    382: ("state", "sees the government lift its Emergency Measures"),
    383: ("outcome", "accepts the government's terms"),
    384: ("outcome", "refuses the government's terms"),
    385: ("state", "agrees to hold back for three years"),
    387: ("state", "lays down its arms at the government's request"),
    388: ("outcome", "has the amnesty's pledge broken by the government"),
    389: ("threshold", "loses its recognition"),
    # Organizations A2a (the organizations design § 10.3, § 21.20; te_pa_orgv_effects.txt): the Union's verbs, routine
    # as the firms' presses on a rival are (230 to 234).
    400: ("routine", "organizes the workers at a firm's company town"),
    401: ("routine", "organizes the workers at a firm's company town in secret"),
    402: ("routine", "calls a strike at a firm's works"),
    403: ("routine", "calls a strike at a firm's works through a secret strike committee"),
    404: ("routine", "calls a boycott of a firm"),
    # Organizations A2b (§ 10.2, § 10.4, § 10.8, § 10.3's armed verbs; te_pa_org_pt_effects.txt, te_pa_orgv_effects.txt):
    # Call Off the Strike (a request granted, the state's), the law pledge kept or broken and the talks' ends
    # (outcomes), the talks' rounds (the state's, its own answers outcomes), the petition declared and answered (as the
    # firms' declared moves and answers, 30 to 33), and the Union's armed verbs (routine, as its other verbs).
    386: ("state", "calls off its strike at the government's request"),
    390: ("outcome", "sees the government keep its pledge"),
    391: ("outcome", "has the government's pledge broken"),
    392: ("state", "opens talks with the government over its terms"),
    393: ("state", "is offered terms without one of its asks"),
    394: ("outcome", "rejects the government's counteroffer"),
    395: ("outcome", "walks away from the talks"),
    396: ("state", "has the talks broken off by the government"),
    397: ("answer", "has its petition granted by the government"),
    398: ("answer", "sees the government stand aside on its petition"),
    399: ("answer", "has its petition refused by the government"),
    405: ("declared", "petitions the government"),
    406: ("outcome", "sees its petition lapse unanswered"),
    407: ("routine", "sabotages a firm's works"),
    408: ("routine", "sabotages a firm's works through an armed cell"),
    409: ("routine", "kills the head of a firm"),
    410: ("routine", "kills the head of a firm through an armed cell"),
    411: ("routine", "fails in an attempt to kill the head of a firm"),
    # the shared requests granted (§ 10.2; a player's alone, § 15), the state's as Call Off's
    412: ("state", "stands down on a law at the government's request"),
    413: ("state", "backs a law at the government's request"),
    414: ("state", "gives patronage at the government's request"),
    415: ("state", "gives to a campaign at the government's request"),
    # Organizations B1 (§ 10.3, § 10.9, § 10.10; te_pa_orgv_b_effects.txt): the Vanguard or paramilitary's verbs and the
    # Union's Street Fight, routine as the Union's other verbs; the March's three answers, the state's
    416: ("routine", "fights a rival organization in the streets"),
    417: ("routine", "fights a rival organization in the streets through its network"),
    418: ("routine", "robs the treasury"),
    419: ("routine", "attacks the police and the tax offices in a state"),
    420: ("routine", "attacks the police and the tax offices in a state through an armed cell"),
    421: ("routine", "sabotages a state's railways and power lines"),
    422: ("routine", "sabotages a state's railways and power lines through an armed cell"),
    423: ("routine", "kills the leader of an interest group"),
    424: ("routine", "kills the leader of an interest group through an armed cell"),
    425: ("routine", "kills the leader of a rival organization"),
    426: ("routine", "kills the leader of a rival organization through an armed cell"),
    427: ("routine", "fails in an attempt to kill the leader of an interest group"),
    428: ("routine", "fails in an attempt to kill the leader of a rival organization"),
    429: ("routine", "kills the head of state"),
    430: ("routine", "kills the heir"),
    431: ("routine", "fails in an attempt to kill the head of state"),
    432: ("routine", "fails in an attempt to kill the heir"),
    433: ("state", "marches its militia through the capital, let pass"),
    434: ("state", "marches its militia through the capital, the route policed"),
    435: ("state", "is forbidden to march its militia through the capital"),
    # Organizations C (§ 10.3; te_pa_orgv_c_effects.txt): the National organization's verbs, routine as the others'
    # verbs; a Sweep's breaking up of its Parallel Administration, the state's
    436: ("routine", "leads a refusal of taxes in a state"),
    437: ("routine", "leads a refusal of taxes in a state through its secret network"),
    438: ("routine", "sets up its own courts and tax collectors in a state"),
    439: ("routine", "sets up its own courts and tax collectors in a state through its secret network"),
    440: ("routine", "calls a boycott of a foreign concession"),
    441: ("routine", "sabotages a foreign concession"),
    442: ("routine", "sabotages a foreign concession through an armed cell"),
    443: ("state", "has its parallel administration broken up by a Sweep"),
    # Organizations D (§ 10.3; te_pa_orgv_effects.txt, te_pa_orgv_c_effects.txt): the Reform league's Boycott of a firm
    # spending against its Demand and its tax strike in the capital, routine as the others' verbs
    444: ("routine", "calls a boycott of a firm spending against the law it demands"),
    445: ("routine", "leads a tax strike in the capital"),
    # colonial step 3b (te_pa_ce_effects.txt): an Armed independence organization and its people's war of independence
    446: ("outcome", "joins its people's war of independence"),
    447: ("outcome", "is defeated with its people's war of independence"),
    448: ("outcome", "stands down: its people have won their independence"),
    # Organizations B2 (§ 13.3, § 10.5; te_pa_orgv_b2_effects.txt): the attack on civilians, routine as the others'
    # verbs; Protect, the state's; the window's verdict, an outcome
    450: ("routine", "attacks civilians in a state"),
    451: ("state", "has the state it attacked protected by the government"),
    452: ("outcome", "is let be: its attack on civilians goes unanswered"),
    453: ("outcome", "is answered for its attack on civilians"),
    # The nuclear hooks (te_pa_nk_effects.txt): an Anti-War organization's reaction to its government's nuclear act,
    # an outcome as a war of independence's lines are
    454: ("outcome", "is outraged by its government's nuclear strike"),
    455: ("outcome", "condemns its government's nuclear answer to a strike"),
    456: ("outcome", "protests its government's nuclear ultimatum"),
    # the UN votes (te_pa_un_effects.txt): a firm's or an organization's reaction to its government's vote
    457: ("outcome", "welcomes its government's vote at the United Nations"),
    458: ("outcome", "resents its government's vote at the United Nations"),
    # UN sanctions on a host (te_pa_un_sanction_hit): a concession in the sanctioned country troubled, as 134 is
    459: ("state", "has a concession troubled by UN sanctions"),
    # loose-warhead plots (te_pa_nk_plot_log): the carrier's device detonated or seized
    475: ("outcome", "sets off a stolen nuclear device"),
    476: ("outcome", "has its stolen nuclear device seized"),
    # foreign backing (te_pa_fb_effects.txt): a covert backer's money found out, burned or watched
    477: ("outcome", "is exposed as funded from abroad"),
    478: ("outcome", "is found to be funded from abroad"),
    479: ("outcome", "catches a foreign government working against it"),
    449: ("outcome", "finds a foreign government working against it"),
    494: ("state", "is barred from foreign funding"),
    # P2 of the 2026-12-03 play-test notes (te_pa_favor_effects.txt § P2): Favor's three more routes, outcomes as the
    # Favor track's earns (200-205) are
    460: ("outcome", "counts a market opened to its output in its government's favor"),
    461: ("outcome", "counts a technology it wanted, now researched, in its government's favor"),
    462: ("outcome", "counts investment rights for its concession in its government's favor"),
    # P3 (te_pa_hreq_effects.txt): holdings on request, the state's as Keep the Peace (249) is
    463: ("state", "founds a company town at its government's request"),
    464: ("state", "endows a foundation at its government's request"),
    465: ("state", "founds a laboratory at its government's request"),
    466: ("state", "agrees to open a concession at its government's request"),
    467: ("state", "moves its company town at its government's request"),
    468: ("state", "moves its foundation at its government's request"),
    469: ("state", "moves its laboratory at its government's request"),
    # Holding requests step 4 (te_pa_lc_effects.txt): an organization's locals, its own (routine, as its verbs are)
    470: ("routine", "opens a local in a state"),
    471: ("routine", "closes a local worn down to nothing"),
    # step 5: Open a Local Here, the state's as the holdings on request (463-466) are
    472: ("state", "opens a local at its government's request"),
    # the owner's note of 2026-12-05 (te_pa_lc_fall_one): a local closed at its organization's fall, routine as 471 is
    473: ("routine", "closes a local as it goes underground"),
    474: ("routine", "folds a local into its secret cells as it goes underground"),
    # The privileges spec (te_pa_pv_effects.txt, 480-489): National Champion and the charter's revocation
    480: ("state", "is named a National Champion by its government"),
    481: ("state", "is no longer a National Champion: its government revoked the grant"),
    482: ("state", "has its monopoly charter revoked by its government"),
    483: ("outcome", "is no longer a National Champion: no law in force names champions"),
    484: ("outcome", "is named a National Champion under the old rules (a save's migration)"),
    # The privileges spec's package 2 (te_pa_pv_effects.txt, 485-493): Council Seat, Guaranteed Procurement, Patronage
    485: ("state", "is given a council seat by its government"),
    486: ("state", "loses its council seat: its government revoked it"),
    487: ("state", "is given a guaranteed procurement contract by its government"),
    488: ("state", "loses its procurement contract: its government revoked it"),
    489: ("outcome", "loses its council seat: no law in force allows one"),
    490: ("outcome", "loses its procurement contract: no law in force allows one"),
    491: ("state", "is given patronage appointments by its government"),
    492: ("state", "loses its patronage appointments: its government revoked them"),
    493: ("outcome", "loses its patronage appointments: the law no longer allows them, or it was banned"),
    # The privileges spec's package 3 (te_pa_pv_effects.txt, 500-517): Special Oversight (a firm's 500-504, an
    # organization's 510-514), Golden Share (505-509), a covert oversight exposed, the law and the ban's ends
    500: ("state", "accepts special oversight by agreement with its government"),
    501: ("state", "is put under special oversight by its government against its will"),
    502: ("state", "is released from special oversight by its government"),
    503: ("state", "stays under special oversight, now enforced against its will"),
    504: ("state", "is released from special oversight: its government let the agreement lapse"),
    505: ("state", "accepts a golden share for the state by agreement with its government"),
    506: ("state", "has a golden share imposed by its government against its will"),
    507: ("state", "is freed of the state's golden share by its government"),
    508: ("state", "keeps the state's golden share, now enforced against its will"),
    509: ("state", "is freed of the state's golden share: its government let the agreement lapse"),
    510: ("state", "accepts special oversight by agreement with its government"),
    511: ("state", "is put under special oversight by its government against its will"),
    512: ("state", "is released from special oversight by its government"),
    513: ("state", "stays under special oversight, now enforced against its will"),
    514: ("state", "is released from special oversight: its government let the agreement lapse"),
    515: ("outcome", "learns of the state's covert oversight of it, and the scandal breaks"),
    516: ("outcome", "is freed of the state's golden share: no law in force allows one"),
    517: ("outcome", "is released from special oversight as it is banned"),
    # The privileges spec's package 4 (te_pa_pv_effects.txt, 520-532): Compulsory IP Licensing (520-525), State Media
    # Access (526-528) and Throttling (529-532), a covert throttling exposed (531)
    520: ("state", "agrees to license its patents to all comers, by agreement with its government"),
    521: ("state", "has its patents licensed to all comers by its government against its will"),
    522: ("state", "is freed of compulsory licensing by its government"),
    523: ("state", "stays under compulsory licensing, now enforced against its will"),
    524: ("state", "is freed of compulsory licensing: its government let the agreement lapse"),
    525: ("outcome", "is freed of compulsory licensing: it holds no laboratory, or the law in force protects no patents"),
    526: ("state", "is given access to the state's media by its government"),
    527: ("state", "loses its access to the state's media: its government revoked it"),
    528: ("outcome", "loses its access to the state's media as it is banned"),
    529: ("state", "has its outlets throttled by its government"),
    530: ("state", "is freed of its government's throttling"),
    531: ("outcome", "learns of the state's covert throttling of it, and the scandal breaks"),
    532: ("outcome", "is freed of throttling as it is banned"),
    # The privileges spec's package 5 (te_pa_pv_effects.txt, 540-541): counter-polarization against an overmighty
    # organization, on the rival organization's line (540) or the overmighty one's (541)
    540: ("state", "turns toward revolt against the privileges its government gives a rival organization"),
    541: ("state", "is so privileged by its government that a rival movement turns toward revolt against it"),
    # The firm privileges of 2026-12-08 (te_pa_pv_effects.txt, 550-562): Regulatory Self-Governance, the
    # Extraterritorial Charter, Tax Exemption, Limited Liability
    550: ("state", "is given regulatory self-governance by its government"),
    551: ("state", "loses its self-governance: its government revoked it"),
    552: ("outcome", "loses its self-governance: the antitrust law in force has no regulator"),
    553: ("state", "is given an extraterritorial charter by its government"),
    554: ("state", "loses its charter abroad: its government revoked it"),
    555: ("outcome", "loses its charter abroad: it holds no concession and no country"),
    556: ("outcome", "governs abroad by its old charter (a firm that owns a country)"),
    557: ("state", "is given a tax exemption by its government"),
    558: ("state", "loses its tax exemption: its government revoked it"),
    559: ("outcome", "loses its tax exemption: no law in force allows one"),
    560: ("state", "is given a limited liability charter by its government"),
    561: ("state", "loses its limited liability: its government revoked it"),
    562: ("outcome", "loses its limited liability: no law in force allows one"),
    # The firm liabilities of 2026-12-08 (te_pa_pv_effects.txt, 563-582): Investment Screening, Public Utility
    # Designation, the Labor Consent Decree, the Political Activity Bar
    563: ("state", "accepts investment screening by agreement with its government"),
    564: ("state", "is put under investment screening by its government against its will"),
    565: ("state", "is freed of investment screening by its government"),
    566: ("state", "stays under investment screening, now enforced against its will"),
    567: ("state", "is freed of investment screening: its government let the agreement lapse"),
    568: ("state", "accepts designation as a public utility by agreement with its government"),
    569: ("state", "is designated a public utility by its government against its will"),
    570: ("state", "is released from its utility designation by its government"),
    571: ("state", "stays designated a public utility, now enforced against its will"),
    572: ("state", "is released from its utility designation: its government let the agreement lapse"),
    573: ("outcome", "is released from its utility designation: no longer a utility, or under Laissez-Faire"),
    574: ("state", "accepts a labor consent decree by agreement with its government"),
    575: ("state", "is put under a labor consent decree by its government against its will"),
    576: ("state", "is released from its labor consent decree by its government"),
    577: ("state", "stays under its labor consent decree, now enforced against its will"),
    578: ("state", "is released from its labor consent decree: its government let the agreement lapse"),
    579: ("outcome", "is released from its labor consent decree: private ownership has ended"),
    580: ("state", "is barred from political activity by its government"),
    581: ("state", "is freed of the bar on its political activity by its government"),
    582: ("outcome", "makes its company town mild, as its labor consent decree requires"),
    # The organization privileges of 2026-12-09 (te_pa_pv_effects.txt, 583-597): Exclusive Representation, Public
    # Funding, Auxiliary Deputization, Delegated Administration, Guaranteed Representation
    583: ("state", "is made its group's one representative by its government"),
    584: ("state", "loses its exclusive representation: its government revoked it"),
    585: ("outcome", "loses its exclusive representation: it is no longer recognized"),
    586: ("state", "is given public funding by its government"),
    587: ("state", "loses its public funding: its government revoked it"),
    588: ("outcome", "loses its public funding: it is banned or has gone underground"),
    589: ("state", "is deputized as an auxiliary by its government"),
    590: ("state", "is stood down as an auxiliary: its government revoked its deputization"),
    591: ("outcome", "is stood down as an auxiliary: it is banned, underground, or under anarchy"),
    592: ("state", "is given a share of administration by its government"),
    593: ("state", "loses its share of administration: its government revoked it"),
    594: ("outcome", "loses its share of administration: it is no longer recognized"),
    595: ("state", "is guaranteed representation by its government"),
    596: ("state", "loses its guaranteed representation: its government revoked it"),
    597: ("outcome", "loses its guaranteed representation: it is banned, or under anarchy"),
    # The organization liabilities of 2026-12-09 (te_pa_pv_effects.txt, 598-617): the Public-Office Ban, Assembly and
    # Uniform Restrictions, the Asset Freeze, the Direct-Action Injunction, the Political Neutrality Covenant
    598: ("state", "is barred from public office by its government"),
    599: ("state", "is freed of the bar on public office by its government"),
    600: ("outcome", "is freed of the bar on public office: it is banned"),
    601: ("state", "has its assembly and uniforms restricted by its government"),
    602: ("state", "is freed of the restrictions on its assembly by its government"),
    603: ("outcome", "is freed of the restrictions on its assembly: it is banned"),
    604: ("state", "has its assets frozen by its government"),
    605: ("state", "has its assets unfrozen by its government"),
    606: ("state", "accepts an injunction against direct action by agreement with its government"),
    607: ("state", "is enjoined from direct action by its government against its will"),
    608: ("state", "is freed of its injunction by its government"),
    609: ("state", "stays enjoined from direct action, now enforced against its will"),
    610: ("state", "is freed of its injunction: its government let the agreement lapse"),
    611: ("outcome", "is freed of its injunction: it is banned"),
    612: ("state", "accepts a covenant of political neutrality by agreement with its government"),
    613: ("state", "is bound to political neutrality by its government against its will"),
    614: ("state", "is freed of its neutrality covenant by its government"),
    615: ("state", "stays bound to political neutrality, now enforced against its will"),
    616: ("state", "is freed of its neutrality covenant: its government let the agreement lapse"),
    617: ("outcome", "is freed of its neutrality covenant: it is banned"),
    # Phase 1's container host (te_pa_ca_effects.txt): a container actor established and dissolved
    700: ("chassis", "is established"), 701: ("chassis", "is dissolved"),
    # Phase 2's Regional Blocs (te_rb_effects.txt): a bloc forms, gains or loses states, moves its seat, ends
    720: ("chassis", "forms"), 721: ("routine", "gains member states"), 722: ("routine", "loses member states"),
    723: ("threshold", "moves its seat"), 724: ("chassis", "dissolves, and its states join their neighbors"),
    725: ("chassis", "is displaced by a larger region"),
    # public money (te_rb_pm_react): the year's public building pleases or sours a bloc
    726: ("routine", "welcomes new public building in its states"), 727: ("routine", "resents cuts to public building"),
    728: ("threshold", "feels passed over by national building"),
    729: ("routine", "is placed under Federal Patronage"), 730: ("routine", "is given Development Priority"),
    731: ("routine", "receives a Regional Commissioner"), 732: ("threshold", "has a Federal Garrison posted to its seat"),
    733: ("routine", "sees the capital's directive withdrawn"), 734: ("routine", "sees the capital's directive lapse"),
    741: ("posture", "starts giving bureaucracy back"),
    760: ("goal", "now presses for a larger fiscal share"),
    761: ("goal", "now presses for regional development"),
    762: ("goal", "now presses for jurisdictional autonomy"),
    763: ("goal", "now presses for a national law its region wants"),
    # a bloc's later grants (2026-12-11): privileges granted (764-766), revoked (767-769), the Special Economic
    # Zone lapsed under a unitary state (770); liabilities imposed (773-776) and lifted (777-780)
    764: ("state", "is granted a Home Rule Charter by its government"), 767: ("state", "loses its Home Rule Charter: its government revoked it"),
    765: ("state", "is granted a Special Economic Zone by its government"), 768: ("state", "loses its Special Economic Zone: its government revoked it"),
    766: ("state", "is granted a Regional Affairs Ministry by its government"), 769: ("state", "loses its Regional Affairs Ministry: its government revoked it"),
    770: ("outcome", "loses its Special Economic Zone under a unitary state"),
    773: ("state", "is put under Reapportionment by its government"),
    774: ("state", "is put under Appointed Governors by its government"),
    775: ("state", "is put under Guard Federalization by its government"),
    776: ("state", "is put under Unfunded Mandates by its government"),
    777: ("state", "has its Reapportionment lifted"),
    778: ("state", "has its Appointed Governors lifted"),
    779: ("state", "has its Guard Federalization lifted"),
    780: ("state", "has its Unfunded Mandates lifted"),
    800: ("declared", "begins Non-Compliance"), 801: ("outcome", "its Non-Compliance runs out"),
    802: ("opportunistic", "joins an Interstate Compact"), 803: ("answer", "accepts a fiscal compact"),
    804: ("state", "Federal Enforcement ends its Non-Compliance"), 805: ("state", "audited"),
    806: ("outcome", "its fiscal compact lapses"),
    # slice c3a: a bloc's privileges granted (830-834), revoked (835-839), lapsed under a unitary state (840-844)
    830: ("state", "is granted Fiscal Autonomy by its government"), 835: ("state", "loses Fiscal Autonomy: its government revoked it"),
    831: ("state", "is granted Block Grants by its government"), 836: ("state", "loses Block Grants: its government revoked it"),
    832: ("state", "is granted a Regulatory Carve-Out by its government"), 837: ("state", "loses a Regulatory Carve-Out: its government revoked it"),
    833: ("state", "is granted the Regional Veto by its government"), 838: ("state", "loses the Regional Veto: its government revoked it"),
    834: ("state", "is granted Local Police Control by its government"), 839: ("state", "loses Local Police Control: its government revoked it"),
    840: ("outcome", "loses Fiscal Autonomy under a unitary state"),
    841: ("outcome", "loses Block Grants under a unitary state"),
    842: ("outcome", "loses a Regulatory Carve-Out under a unitary state"),
    844: ("outcome", "loses Local Police Control under a unitary state"),
    # slice c3b: a bloc's liabilities imposed (845-848) and lifted (850-853)
    845: ("state", "is put under Interstate Commerce Preemption by its government"),
    846: ("state", "is put under a Revenue Clawback by its government"),
    847: ("state", "is put under Conditional Grants by its government"),
    848: ("state", "is put under Federal Receivership by its government"),
    850: ("state", "has its Interstate Commerce Preemption lifted"),
    851: ("state", "has its Revenue Clawback lifted"),
    852: ("state", "has its Conditional Grants lifted"),
    853: ("state", "comes out of Federal Receivership"),
    # slice c3c: an Entitled bloc's demand for a permanent fiscal settlement (855), conceded (856) or refused (857)
    855: ("state", "demands a permanent fiscal settlement"),
    856: ("outcome", "wins a permanent fiscal settlement"),
    857: ("outcome", "is refused a permanent fiscal settlement"),
    # Phase 3's Criminal Network, step 1 (te_crim_effects.txt): a network forms, dissolves, changes flavor, moves its seat
    860: ("chassis", "forms"),
    861: ("chassis", "dissolves"),
    862: ("threshold", "changes what it lives off"),
    863: ("threshold", "moves its seat"),
    864: ("threshold", "grows organized"),
    865: ("threshold", "arms itself"),
    866: ("threshold", "falls back to a loose ring"),
    867: ("threshold", "lays down its guns"),
    868: ("goal", "turns to expanding its market"),
    869: ("goal", "turns to buying officials"),
    870: ("goal", "turns to extortion"),
    871: ("goal", "lies low"),
    # step 3a: the state's actions against it (te_crim_sa_*), its Task Force closing, its Bought Officials found
    872: ("state", "has a task force opened against it"),
    873: ("state", "is no longer under a task force"),
    874: ("state", "is prosecuted"),
    875: ("state", "is raided"),
    876: ("state", "loses officials to a purge"),
    877: ("state", "is found to have bought officials"),
    # step 3b: the network's own verbs (878 to 881; 879 and 881 secret) and declared moves (882, 883)
    878: ("routine", "smuggles in a surge of contraband"),
    879: ("routine", "buys more officials"),
    880: ("routine", "skims money from firms in its states"),
    881: ("routine", "launders its takings"),
    882: ("declared", "intimidates the task force's investigators"),
    883: ("declared", "murders a judge"),
    # step 4a: its privileges granted (884-891), revoked (892-899), exposed (900-907); a Deniable Asset and Hired Muscle
    # lapsing (908, 909)
    884: ("state", "is granted an Informal Truce by its government"),
    885: ("state", "is granted a Protected Smuggling Corridor by its government"),
    886: ("state", "is granted an Informant Network by its government"),
    887: ("state", "is granted a Political Machine Deal by its government"),
    888: ("state", "is granted Tolerated Vice Districts by its government"),
    889: ("state", "is granted Leniency for Cooperation by its government"),
    890: ("state", "is granted Hired Muscle by its government"),
    891: ("state", "is granted a Deniable Asset deal by its government"),
    892: ("state", "loses an Informal Truce: its government revoked it"),
    893: ("state", "loses a Protected Smuggling Corridor: its government revoked it"),
    894: ("state", "loses an Informant Network: its government revoked it"),
    895: ("state", "loses a Political Machine Deal: its government revoked it"),
    896: ("state", "loses Tolerated Vice Districts: its government revoked it"),
    897: ("state", "loses Leniency for Cooperation: its government revoked it"),
    898: ("state", "loses Hired Muscle: its government revoked it"),
    899: ("state", "loses a Deniable Asset deal: its government revoked it"),
    900: ("outcome", "is exposed in a scandal over an Informal Truce"),
    901: ("outcome", "is exposed in a scandal over a Protected Smuggling Corridor"),
    902: ("outcome", "is exposed in a scandal over an Informant Network"),
    903: ("outcome", "is exposed in a scandal over a Political Machine Deal"),
    904: ("outcome", "is exposed in a scandal over Tolerated Vice Districts"),
    905: ("outcome", "is exposed in a scandal over Leniency for Cooperation"),
    906: ("outcome", "is exposed in a scandal over Hired Muscle"),
    907: ("outcome", "is exposed in a scandal over a Deniable Asset deal"),
    908: ("outcome", "loses its Deniable Asset deal with the Ministry of Intelligence"),
    909: ("outcome", "loses its Hired Muscle contract below the Organized stage"),
    # step 4b: its liabilities imposed (910-917) and lifted (918-925)
    910: ("state", "is put under a Special Task Force by its government"),
    911: ("state", "is put under Asset Forfeiture by its government"),
    912: ("state", "is put under Witness Protection by its government"),
    913: ("state", "is put under a Militarized Crackdown by its government"),
    914: ("state", "is put under an Anti-Money-Laundering Mandate by its government"),
    915: ("state", "is put under a Customs Inspection Regime by its government"),
    916: ("state", "is put under a Conspiracy Statute by its government"),
    917: ("state", "is put under an Anti-Corruption Commission by its government"),
    918: ("state", "has a Special Task Force lifted by its government"),
    919: ("state", "has Asset Forfeiture lifted by its government"),
    920: ("state", "has Witness Protection lifted by its government"),
    921: ("state", "has a Militarized Crackdown lifted by its government"),
    922: ("state", "has an Anti-Money-Laundering Mandate lifted by its government"),
    923: ("state", "has a Customs Inspection Regime lifted by its government"),
    924: ("state", "has a Conspiracy Statute lifted by its government"),
    925: ("state", "has an Anti-Corruption Commission lifted by its government"),
    # step 4c: the stall and Entitled's demand
    926: ("routine", "stalls a reform through its Bought Officials"),
    927: ("state", "demands its Informal Truce be made permanent"),
    928: ("outcome", "wins a permanent truce"),
    929: ("outcome", "is refused a permanent truce"),
    930: ("state", "has its permanent truce broken by a raid"),
    # The late-era holdings (te_pa_late_effects.txt), three a kind: founded, ended, cut by retrenchment
    280: ("opportunistic", "founds a launch provider"),
    281: ("outcome", "no longer keeps a launch provider"),
    282: ("routine", "stops paying for its launch provider"),
    283: ("opportunistic", "founds a security contractor"),
    284: ("outcome", "no longer keeps a security contractor"),
    285: ("routine", "stops paying for its security contractor"),
    286: ("opportunistic", "founds a lobbying office"),
    287: ("outcome", "no longer keeps a lobbying office"),
    288: ("routine", "stops paying for its lobbying office"),
    289: ("opportunistic", "founds a data platform"),
    290: ("outcome", "no longer keeps a data platform"),
    291: ("routine", "stops paying for its data platform"),
    292: ("opportunistic", "founds an offshore subsidiary"),
    293: ("outcome", "no longer keeps an offshore subsidiary"),
    294: ("routine", "stops paying for its offshore subsidiary"),
    295: ("outcome", "is exposed as sheltering money in an offshore subsidiary"),
    296: ("state", "has its offshore subsidiary closed by the government"),
}
# The counters Z2 prints (te_aip_n_pa_<name>), flows since the country's last report: one a tier, the lines of a code
# PA_LEDGER lacks, and the secret lines (KNOWN 0) among all of them.
PA_COUNTERS = PA_TIERS + ["unknown", "secret"]
# The actor chassis S4 (docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md § 7.4): the movement host's own
# lines, counted by code beside their tier's count and printed in Z3 (te_aip_n_pa_ma_<name>, as n_ma_<name>, so the
# report's sum of Z2's n_pa_ fields counts each line once): a record attached anew, re-formed from the mirror, and its
# movement disbanded (the record waiting). Their lines are written only once the system has run a quarter in the
# country (te_pa_ma_attach's guard), so a game's first movements are in Z3's actors and not in attached.
PA_MA_COUNTERS = {"attached": 340, "reformed": 341, "suspended": 342}
# Organizations A1a and A1b (the organizations design § 21.21; the soak of 2026-12-02 could not count them): an
# organization's lines, counted by code beside their tier's count (te_aip_n_pa_org_<name>, as n_org_<name>). Its stage
# lines and its uprising's (360 to 368) print in Z4, so a soak reads the ladder's traffic by year; the state's actions
# against it, its requests granted, a verdict and an answer to terms (370 and up, slice A1b) print in Z5, a line of their
# own (Z4 with them ran past the probe's 1,500 characters), so a soak reads what an AI government did with its
# organizations (the AI quarter, § 15).
PA_ORG_COUNTERS = {
    "militant": 360, "underground": 361, "armed": 362, "disarmed": 363, "surfaced": 364, "lawful": 365,
    "uprising": 366, "defeated": 367, "power": 368,
    # C: an organization displaced from its identity slot (§ 14), in Z4 with the uprising's lines
    "slot_lost": 369,
    "inquiry": 370, "recognize": 371, "revoke": 372, "ban": 373, "lift": 374, "prosecute": 375, "convicted": 376,
    "acquitted": 377, "sweep": 378, "emergency": 381, "terms_yes": 383, "terms_no": 384, "hold": 385, "arms": 387,
    "breach": 388,
    # A2a: the Union's verbs (te_pa_orgv_effects.txt), in Z5 beside the state's answers (Z5 runs to about 1,330
    # characters with them, under the probe's 1,500)
    "drive": 400, "drive_s": 401, "strike": 402, "strike_s": 403, "boycott": 404,
    # A2b: its petitions and the talks, Call Off the Strike, and the Union's armed verbs (§ 21.21: "talks and their
    # outcomes, armed attacks"), in Z6, a line of their own (Z5 with them ran past the probe's 1,500 characters)
    "petition": 405, "pt_granted": 397, "talks": 392, "calloff": 386, "sabotage": 407, "assn": 409,
    # A2b's review: and their lines with the author unknown (an armed wing is secret until exposed, so these are the
    # common ones), and a failed attempt on a life
    "sabotage_s": 408, "assn_s": 410, "assn_failed": 411,
    # B1: the Vanguard or paramilitary's verbs, the Union's Street Fight, the head of state's or heir's attempts and the
    # March's answers (§ 10.3, § 10.9, § 10.10; § 21.21's "armed attacks"), in Z7, a line of their own
    "fight": 416, "fight_s": 417, "expropriate": 418, "attack": 419, "attack_s": 420, "infra": 421, "infra_s": 422,
    "lead": 423, "lead_s": 424, "voice": 425, "voice_s": 426, "lead_failed": 427, "voice_failed": 428,
    "regicide": 429, "heir": 430, "regicide_failed": 431, "heir_failed": 432,
    "march_let": 433, "march_policed": 434, "march_forbidden": 435,
    # C: the National organization's verbs and a Sweep's end of its Parallel Administration (§ 10.3), in Z8, a line of
    # their own (its Attack, Sabotage of infrastructure and Assassinate count in Z7's, B1's lines)
    "disobey": 436, "disobey_s": 437, "parallel": 438, "parallel_s": 439, "cn_boycott": 440, "cn_sabotage": 441,
    "cn_sabotage_s": 442, "parallel_swept": 443,
    # D: the Reform league's two verbs of its own (§ 10.3), in Z8 with the National organization's (its Attack and
    # Sabotage count in Z6's and Z7's lines)
    "rl_boycott": 444, "rl_disobey": 445,
    # B2: the attack on civilians, Protect and the window's verdict (§ 13.3, § 21.19), in Z9, a line of their own
    "deed": 450, "protect": 451, "deed_let": 452, "deed_answered": 453,
}
PA_ORG_A2B_COUNTERS = ["petition", "pt_granted", "talks", "calloff", "sabotage", "assn", "sabotage_s", "assn_s",
                       "assn_failed"]
PA_ORG_B1_COUNTERS = [name for name, code in PA_ORG_COUNTERS.items() if 416 <= code <= 435]
PA_ORG_C_COUNTERS = [name for name, code in PA_ORG_COUNTERS.items() if 436 <= code <= 449]
# B2's block is 450 to 459 (454 to 459 free for the deed); 460 to 469 are Favor's (P2's 460-462, P3's 463-469).
PA_ORG_B2_COUNTERS = [name for name, code in PA_ORG_COUNTERS.items() if 450 <= code <= 459]
# Z4 prints the stage and uprising lines, Z5 the state's answers and (A2a) the Union's verbs, Z6 (A2b) the petitions,
# the talks, Call Off the Strike and the armed verbs, Z7 (B1) the Vanguard or paramilitary's verbs and the March, Z8 (C)
# the National organization's verbs, Z9 (B2) the attack on civilians and its answers (the split above).
PA_ORG_STAGE_COUNTERS = [name for name, code in PA_ORG_COUNTERS.items() if code < 370]
PA_ORG_ANSWER_COUNTERS = [name for name, code in PA_ORG_COUNTERS.items()
                          if code >= 370 and name not in PA_ORG_A2B_COUNTERS and name not in PA_ORG_B1_COUNTERS
                          and name not in PA_ORG_C_COUNTERS and name not in PA_ORG_B2_COUNTERS]
# Z3's movement actors by condition (te_pa_cond): 1 growing, 0 steady, -1 weakening (te_pa_ma_cond_value).
PA_MA_CONDITIONS = [("growing", 1), ("steady", 0), ("weakening", -1)]
# Z4's organizations by militancy's band (te_pa_mil, 0 to 100): its spread, so a soak reads whether the ladder's lines
# sit where the organizations are (the organizations design § 21.21).
PA_ORG_MIL_BANDS = [(0, 25), (25, 50), (50, 75), (75, 101)]
# How the E line of an answer ends (its verb less 30); an answer whose firm's te_pa_move_why is 1 was the posture's
# default (te_pa_moves_values.txt's reason codes: the player let the event go, or an AI answered as its posture has it).
PA_ENDS = ["granted", "stood aside", "refused"]
PA_DEFAULT_WHY = 1


def pa_tier_ranges() -> list[tuple[int, int, int]]:
    """PA_LEDGER as runs of consecutive codes with one tier: (first, last, the tier's 1-based index)."""
    runs: list[list[int]] = []
    for code in sorted(PA_LEDGER):
        tier = PA_TIERS.index(PA_LEDGER[code][0]) + 1
        if runs and runs[-1][1] == code - 1 and runs[-1][2] == tier:
            runs[-1][1] = code
        else:
            runs.append([code, code, tier])
    return [tuple(run) for run in runs]


# Fields a version took off the end of a positional line: {line: [field, ...]}, in the order older logs print them.
# The parser drops that many values from the end of an older log's line, so a version 4 or 5 log still reads with
# this key. Version 6 (#2090): the army census of versions 4 and 5 marked each battalion with its type in a variable
# on the combat unit, to count recruits and upgrades between reports, but a combat unit holds no variables (the
# census's canary read v=0 in the first game it ran in, 2026-11-26; scripting_best_practices.md, "Combat Units Have
# No Variables"), so every one of these fields read 0.
RETIRED_TAIL = {"P2": ["u_all", "u_new", "u_changed", "u_irr_new", "u_from_irr", "u_flows"]}

# The interface's data functions, printed with each snapshot (and once each at arming, alone).
DATA_FUNCTIONS = [
    # (line, key, accessor after `THIS.GetCountry.`, or an expression with `{c}` for the country)
    (1, "subsidies", "GetSubsidiesExpenses|0"),
    (1, "gov_wages", "GetGovernmentWagesExpenses|0"),
    (1, "mil_wages", "GetMilitaryWagesExpenses|0"),
    (1, "gov_goods", "GetGovernmentGoodsExpenses|0"),
    (1, "mil_goods", "GetMilitaryGoodsExpenses|0"),
    (2, "con_goods", "GetConstructionGoodsExpenses|0"),
    (2, "con_goods_gov", "GetGovernmentConstructionGoodsExpenses|0"),
    (2, "con_goods_priv", "GetPrivateConstructionGoodsExpenses|0"),
    (2, "welfare", "GetWelfarePaymentsExpenses|0"),
    (2, "week_income", "GetWeeklyIncome|0"),
    (2, "week_expenses", "GetWeeklyExpenses|0"),
    (3, "con_used", "CalcUsedConstruction|1"),
    (3, "con_unused", "CalcUnusedConstruction|1"),
    (3, "con_used_gov", "CalcUsedGovernmentConstruction|1"),
    (3, "con_used_priv", "CalcUsedPrivateConstruction|1"),
    (3, "con_base", "CalcBaseConstructionSpeed|1"),
    (4, "innovation", "GetWeeklyInnovation|1"),
    (4, "innovation_max", "GetWeeklyMaxInnovation|1"),
    (4, "research_speed", "GetWeeklyResearchSpeed|2"),
    (5, "researching", "GetCurrentlyResearchedTechnology.GetNameNoFormatting"),
    (6, "enacting", "GetLawBeingEnacted.GetNameNoFormatting"),
    # Version 4. The institutions' bureaucracy cost and the panel's factor beside it (vanilla's
    # politics_panel_institutions.gui), so that the rest of bureaucracy_usage (incorporated states and their people,
    # modifiers' flat costs) can be told from the institutions. Script has no read of either.
    (7, "bur_inst", "GetInstitutionInvestmentBureaucracyCost|0"),
    (7, "bur_inst_factor", "GetInstitutionInvestmentBureaucracyFactor|2"),
    # The average standard of living of each stratum: the latest value of the Politics panel's trend lines (vanilla's
    # politics_panel_types.gui reads them through GetTrendValue). Script has no read of either; no data function
    # gives an average wage.
    (8, "sol_lower", "GetTrendValue({c}.GetAverageSoLLowerTrend)|1"),
    (8, "sol_middle", "GetTrendValue({c}.GetAverageSoLMiddleTrend)|1"),
    (8, "sol_upper", "GetTrendValue({c}.GetAverageSoLUpperTrend)|1"),
]
# The version each data function was added in (older ones from version 1), so that `check` asks a log only for the
# canaries its version printed.
DATA_FUNCTIONS_ADDED = {4: ["bur_inst", "bur_inst_factor", "sol_lower", "sol_middle", "sol_upper"]}


def data_function_text(accessor: str) -> str:
    """A DATA_FUNCTIONS accessor as the loc string prints it: after the country, or an expression around it."""
    return accessor.format(c="THIS.GetCountry") if "{c}" in accessor else f"THIS.GetCountry.{accessor}"


def unwrap(value):
    """Strip the parser's ('=', value) wrappers."""
    while isinstance(value, (tuple, list)) and len(value) == 2 and value[0] == "=":
        value = value[1]
    return value


def load_state(root: Path = ROOT):
    """Laws, technologies, groups and units: vanilla from the committed snapshot, the mod from disk."""
    from mod_state import VANILLA_COMMON_DIRS, ModState
    from vanilla_parsed import load

    kinds = ("Laws", "Law Groups", "Technologies", "Combat Unit Types", "Building Groups", "Buildings",
             "Institutions", "Diplomatic Plays", "PM Groups")
    snapshot = load(str(root / "vanilla_parsed"))
    state = ModState(
        {kind: "/nonexistent" for kind in kinds},
        {kind: str(root / "common" / VANILLA_COMMON_DIRS[kind]) for kind in kinds},
        vanilla_data=snapshot.data,
    )
    if state.parse_failures:
        raise ValueError(f"Cannot generate the AI probe from an incomplete parse: {state.parse_failures}")
    return state


def bare(key: str) -> str:
    """An entity key without its directive (`INJECT:law_x` -> `law_x`)."""
    return key.split(":", 1)[1] if ":" in key else key


def catalog(mod_state) -> dict:
    """The lists the indexed fields are built from, in a stable order."""
    laws = mod_state.get_data("Laws")
    by_group: dict[str, list[str]] = {}
    for key in laws:
        body = unwrap(laws[key])
        group = unwrap(body.get("group")) if isinstance(body, dict) else None
        if not isinstance(group, str):
            continue
        name = bare(key)
        if name not in by_group.setdefault(group, []):
            by_group[group].append(name)
    law_groups = [bare(group) for group in mod_state.get_data("Law Groups")]
    for group in by_group:
        if group not in law_groups:
            law_groups.append(group)
    law_groups = [group for group in dict.fromkeys(law_groups) if by_group.get(group)]

    techs = mod_state.get_data("Technologies")
    tech_cells: dict[tuple[str, int], list[str]] = {}
    all_techs: list[str] = []
    for key in techs:
        body = unwrap(techs[key])
        if not isinstance(body, dict):
            continue
        era, category = unwrap(body.get("era")), unwrap(body.get("category"))
        if not isinstance(era, str) or not era.startswith("era_") or category not in ("production", "military",
                                                                                      "society"):
            continue
        name = bare(key)
        if name in all_techs:
            continue
        all_techs.append(name)
        if unwrap(body.get("can_research")) == "no":
            continue
        tech_cells.setdefault((category, int(era[4:])), []).append(name)

    # A land unit type's tier is the era of the technology that unlocks it (1 with none): a measure of how modern
    # a type is that compares across infantry, artillery and cavalry. Upgrade chains do not give one: cavalry
    # types upgrade into each other in a circle.
    tech_era = {}
    for key in techs:
        body = unwrap(techs[key])
        era = unwrap(body.get("era")) if isinstance(body, dict) else None
        if isinstance(era, str) and era.startswith("era_"):
            tech_era[bare(key)] = int(era[4:])
    units = mod_state.get_data("Combat Unit Types")
    land_groups = {"combat_unit_group_infantry", "combat_unit_group_artillery", "combat_unit_group_cavalry"}
    tier: dict[str, int] = {}
    unit_types: dict[str, dict] = {}         # every unit type: its group, tier and unlocking technologies
    for key in units:
        body = unwrap(units[key])
        if not isinstance(body, dict):
            continue
        unlocks = unwrap(body.get("unlocking_technologies"))
        unlocks = [t for t in unlocks if isinstance(t, str)] if isinstance(unlocks, list) else []
        eras = [tech_era[t] for t in unlocks if t in tech_era]
        group = unwrap(body.get("group"))
        if bare(key) not in unit_types:
            unit_types[bare(key)] = {"group": group, "tier": max(eras, default=1), "techs": unlocks}
        if group not in land_groups:
            continue
        tier[bare(key)] = max(eras, default=1)

    # The R line: the named types in group order, then by tier; the sums after them.
    named = sorted((name for name, info in unit_types.items()
                    if info["group"] in UNIT_LINE_GROUPS and info["tier"] <= UNIT_LINE_MAX_TIER),
                   key=lambda name: (UNIT_LINE_GROUPS.index(unit_types[name]["group"]), unit_types[name]["tier"]))
    later = [name for name, info in unit_types.items()
             if info["group"] in UNIT_LINE_GROUPS and info["tier"] > UNIT_LINE_MAX_TIER]
    unit_line = [("u_" + short(name, "combat_unit_type_"), [name]) for name in named]
    unit_line += [(field, [name for name, info in unit_types.items() if info["group"] == group])
                  for field, group in UNIT_SUM_GROUPS]
    unit_line.append(("u_later", later))
    unit_techs = list(dict.fromkeys(t for name in named for t in unit_types[name]["techs"]))
    tech_flags = list(dict.fromkeys(TECH_FLAGS + unit_techs))
    tech_flags_4 = [t for t in dict.fromkeys(TECH_FLAGS_4) if t not in tech_flags]
    missing = [t for t in tech_flags + tech_flags_4 if t not in all_techs]
    if missing:
        raise ValueError(f"TECH_FLAGS names technologies no file defines: {missing}")

    # A group counts when a building belongs to it or to a group under it. Vanilla keeps 21 legacy groups
    # (bg_coal_mining, bg_wheat_farms, ...) that no building belongs to; test_no_dead_building_groups.py bars them.
    group_data = mod_state.get_data("Building Groups")
    parent = {}
    for key in group_data:
        body = unwrap(group_data[key])
        up = unwrap(body.get("parent_group")) if isinstance(body, dict) else None
        if isinstance(up, str):
            parent[bare(key)] = up
    building_data = mod_state.get_data("Buildings")
    live: set[str] = set()
    for key in building_data:
        body = unwrap(building_data[key])
        group = unwrap(body.get("building_group")) if isinstance(body, dict) else None
        while isinstance(group, str) and group not in live:
            live.add(group)
            group = parent.get(group)
    groups = [bare(key) for key in group_data if bare(key) in live]
    buildings = {bare(key) for key in building_data}
    institutions = [bare(key) for key in mod_state.get_data("Institutions")]
    play_types = list(dict.fromkeys(bare(key) for key in mod_state.get_data("Diplomatic Plays")))
    construction_methods = sector_methods(mod_state, building_data)
    for needed in (CONSTRUCTION_SECTOR, CONSTRUCTION_SITE):
        if needed not in buildings:
            raise ValueError(f"The probe's Construction Sector fields name a building no file defines: {needed}")
    for name, read_group in BUILDING_TYPE_READS.items():
        if read_group not in groups:
            raise ValueError(f"BUILDING_TYPE_READS reads {name} through {read_group}, which no building belongs to")
    return {
        # Version 4.
        "tech_flags_4": tech_flags_4,
        "street_lights": street_lighting_methods(mod_state),
        "law_groups": law_groups,
        "laws": {group: by_group[group] for group in law_groups},
        "all_laws": [law for group in law_groups for law in by_group[group]],
        "tech_cells": {f"{category}_{era}": names for (category, era), names in sorted(tech_cells.items())},
        "all_techs": all_techs,
        "unit_tier": tier,
        "building_groups": list(dict.fromkeys(groups)),
        "building_types": [b for b in BUILDING_TYPES if b in buildings],
        "institutions": list(dict.fromkeys(institutions)),
        "unit_line": unit_line,
        "unit_types": unit_types,
        "unit_techs": unit_techs,
        "tech_flags": tech_flags,
        "play_types": play_types,
        "construction_methods": construction_methods,
    }


def sector_methods(mod_state, building_data) -> list[tuple[str, list[str]]]:
    """The Construction Sector's construction methods (its first method group's), as (field, methods): the first
    CONSTRUCTION_METHODS_NAMED one by one, then the rest as cs_pm_later."""
    body = next((unwrap(building_data[key]) for key in building_data if bare(key) == CONSTRUCTION_SECTOR), None)
    groups = unwrap(body.get("production_method_groups")) if isinstance(body, dict) else None
    if not isinstance(groups, list) or not groups:
        raise ValueError(f"{CONSTRUCTION_SECTOR} has no production method groups")
    pm_groups = mod_state.get_data("PM Groups")
    group = next((unwrap(pm_groups[key]) for key in pm_groups if bare(key) == groups[0]), None)
    methods = unwrap(group.get("production_methods")) if isinstance(group, dict) else None
    methods = [m for m in methods if isinstance(m, str)] if isinstance(methods, list) else []
    if len(methods) <= CONSTRUCTION_METHODS_NAMED:
        raise ValueError(f"{groups[0]} lists {len(methods)} methods; the probe names {CONSTRUCTION_METHODS_NAMED}")
    named = [("cs_pm_" + short(m, "pm_").removesuffix("_buildings"), [m]) for m in methods[:CONSTRUCTION_METHODS_NAMED]]
    return named + [("cs_pm_later", methods[CONSTRUCTION_METHODS_NAMED:])]


def street_lighting_methods(mod_state) -> list[tuple[str, list[str]]]:
    """The urban centre's street lighting as (field, methods): gas, then every method after it (the electric ones)."""
    pm_groups = mod_state.get_data("PM Groups")
    group = next((unwrap(pm_groups[key]) for key in pm_groups if bare(key) == STREET_LIGHTING_GROUP), None)
    methods = unwrap(group.get("production_methods")) if isinstance(group, dict) else None
    methods = [m for m in methods if isinstance(m, str)] if isinstance(methods, list) else []
    if methods[:2] != [STREET_LIGHTING_NONE, STREET_LIGHTING_GAS] or len(methods) < 3:
        raise ValueError(f"{STREET_LIGHTING_GROUP} lists {methods}: the probe expects none, gas, then electric ones")
    return [("uc_gas_light", [STREET_LIGHTING_GAS]), ("uc_elec_light", methods[2:])]


def check_rules(root: Path = ROOT) -> None:
    """Stop on a RULES setting no file in common/game_rules/ defines inside its rule's block: has_game_rule on an
    undefined setting is true, so its index would read 1 in every game."""
    text = "\n".join(path.read_text(encoding="utf-8-sig") for path in sorted((root / "common/game_rules").glob("*.txt")))
    for _, rule, settings in RULES:
        found = re.search(rf"(?ms)^{re.escape(rule)} = \{{\n(.*?)^\}}", text)
        if not found:
            raise ValueError(f"RULES names a game rule no file defines: {rule}")
        defined = set(re.findall(r"(?m)^\t([a-z_]+) = \{", found.group(1)))
        missing = [s for s in settings if s not in defined]
        if missing:
            raise ValueError(f"RULES names settings {rule} does not define: {missing}")


class Field:
    """One logged figure: its key in the log, the body of its script value, and the decimals it prints with."""

    def __init__(self, key: str, body: str, decimals: int = 0):
        self.key, self.body, self.decimals = key, body, decimals

    @property
    def value_name(self) -> str:
        return PREFIX + self.key

    def script_value(self) -> str:
        if "\n" in self.body:
            return f"{self.value_name} = {{\n{self.body}\n}}\n"
        return f"{self.value_name} = {{ {self.body} }}\n"

    def accessor(self, keyed: bool = True) -> str:
        text = f"[THIS.ScriptValue('{self.value_name}')|{self.decimals}]"
        return f"{self.key}={text}" if keyed else text


def read(key: str, source: str, decimals: int = 0) -> Field:
    """A plain read of a value link or a numeric trigger."""
    return Field(key, f"value = {source}", decimals)


def flag(key: str, trigger: str) -> Field:
    """1 when the trigger holds."""
    return Field(key, f"value = 0 if = {{ limit = {{ {trigger} }} value = 1 }}")


def index(key: str, tests: list[str]) -> Field:
    """The 1-based position of the first test that holds, 0 when none does."""
    lines = ["\tvalue = 0"]
    for i, test in enumerate(tests, 1):
        word = "if" if i == 1 else "else_if"
        lines.append(f"\t{word} = {{ limit = {{ {test} }} value = {i} }}")
    return Field(key, "\n".join(lines))


def count(key: str, tests: list[str]) -> Field:
    """How many of the tests hold."""
    lines = ["\tvalue = 0"]
    lines += [f"\tif = {{ limit = {{ {test} }} add = 1 }}" for test in tests]
    return Field(key, "\n".join(lines))


def variable(key: str, name: str, decimals: int = 0) -> Field:
    """A country variable, 0 when unset."""
    return Field(key, f"value = 0 if = {{ limit = {{ has_variable = {name} }} value = var:{name} }}", decimals)


def levels(key: str, limit: str) -> Field:
    """The levels of the country's buildings that pass the limit (one pass over its buildings)."""
    return Field(key, f"\tvalue = 0\n\tevery_scope_building = {{\n\t\tlimit = {{ {limit} }}\n\t\tadd = level\n\t}}")


def short(name: str, prefix: str) -> str:
    """A field's key from an entity's name: the prefix off, lower case (`lawgroup_LGBTQ_rights` -> `lgbtq_rights`)."""
    return (name[len(prefix):] if name.startswith(prefix) else name).lower()


def field_groups(cat: dict) -> list[tuple[str, list[Field]]]:
    """Every snapshot line: (group letter, fields)."""
    economy = [
        read("y", "year"),
        flag("ai", "is_ai = yes"),
        index("rank", [f"country_rank = rank_value:{rank}" for rank in RANKS]),
        index("type", [f"is_country_type = {kind}" for kind in COUNTRY_TYPES]),
        flag("subject", "is_subject = yes"),
        read("gdp", "gdp"),
        read("pop", "total_population"),
        read("sol", "average_sol", 2),
        read("sol_exp", "average_expected_sol", 2),
        read("lit", "literacy_rate", 3),
        read("peasants", '"pop_type_percent_country(pop_type:peasants)"', 3),
        read("radicals", "radical_fraction", 3),
        read("loyalists", "loyalist_fraction", 3),
        read("legitimacy", "legitimacy"),
        read("infamy", "infamy", 1),
        read("states", "num_states"),
        read("states_inc", "num_incorporated_states"),
        read("colonies", "num_colony_projects"),
        read("subjects", "num_subjects"),
        flag("war", "is_at_war = yes"),
        read("plays", "num_active_plays"),
        read("levels", "building_levels"),
        read("techs", "techs_researched"),
        read("innovation", "country_innovation", 1),
        flag("enacting", "enacting_any_law = yes"),
        flag("researching", "is_researching_technology = any"),
        flag("revolution", "has_revolution = yes"),
        flag("insurrection", "has_insurrectionary_interest_groups = yes"),
        flag("election", "in_election_campaign = yes"),
    ]
    finance = [
        read("income", "income"),
        read("expenses", "total_expenses"),
        read("fixed_income", "fixed_income"),
        read("fixed_expenses", "fixed_expenses"),
        read("net_fixed", "net_fixed_income"),
        read("tax_income", "tax_income"),
        read("tax_level", "tax_level_value"),
        read("gold", "gold_reserves"),
        read("gold_limit", "gold_reserves_limit"),
        read("gold_scaled", "scaled_gold_reserves", 3),
        read("debt_scaled", "scaled_debt", 3),
        read("principal", "principal"),
        read("credit", "credit"),
        flag("default", "in_default = yes"),
        flag("bankrupt", "has_modifier = declared_bankruptcy"),
        flag("loans", "taking_loans = yes"),
        read("pool", "investment_pool"),
        read("pool_income", "investment_pool_gross_income"),
        read("mil_expenses", "military_expenses"),
        read("mil_share", "military_expenses_share", 3),
        read("gov_wage", "government_wage_level_value"),
        read("mil_wage", "military_wage_level_value"),
        read("bur", "bureaucracy"),
        read("bur_made", "produced_bureaucracy"),
        read("bur_used", "bureaucracy_usage"),
        read("auth", "authority"),
        read("auth_used", "authority_usage"),
        read("infl", "influence"),
        read("infl_used", "influence_usage"),
        read("exports", "total_export_value"),
        read("imports", "total_import_value"),
        read("pact_share", "diplomatic_pact_expense_ratio", 3),
        read("gdp_rank", "gdp_ranking"),
    ]
    construction = [
        read("queue_levels", "construction_queue_num_queued_levels"),
        read("queue_gov", "construction_queue_num_queued_government_levels"),
        read("queue_priv", "construction_queue_num_queued_private_levels"),
        read("queue_n", "num_queued_constructions"),
        read("queue_n_gov", "num_queued_government_constructions"),
        read("queue_n_priv", "num_queued_private_constructions"),
        read("queue_days", "construction_queue_duration"),
        read("queue_days_gov", "construction_queue_government_duration"),
        flag("paused", "is_construction_paused = yes"),
        # NOT a measure of construction points bought and not used, and silent while a country is paused: in run 2
        # (2026-11-16) has_wasted_construction held on 11,750 of 16,119 unpaused snapshots while the X line's
        # con_unused was above 0 on only 108, and on none of the 1,056 paused ones (35 of which had unused points).
        # Read con_unused for unused points (ai_probe_report.py does).
        flag("wasted", "has_wasted_construction = yes"),
        flag("healthy", "has_healthy_economy = yes"),
        # The construction market's AI purchase reads the price variable unguarded, so it is read only where set.
        Field("cm_target", "value = 0 if = { limit = { has_variable = te_construction_market_price_stabilizer } "
              "value = te_construction_market_ai_purchase_target }", 3),
        variable("cm_price", "te_construction_market_price_stabilizer"),
        # Three decimals: a small government's purchase is a fraction of a point (0.08 would print as 0).
        variable("cm_public", "te_construction_market_public_target", 3),
        read("companies", "num_companies"),
        read("companies_max", "max_num_companies"),
        # Version 2: what te_construction_market_ai_purchase_target reads that the fields above lack, so the
        # purchase can be recomputed from a snapshot (ai_probe_report.py purchase_target): the banking brake's
        # bubble pressure and the weekly maximum a queued level takes. cm_admin, a country short of bureaucracy
        # with a Government Administration queued, was a term too until the purchase through the engine's pause
        # was removed (2026-11-16); it stays as a field of its own.
        variable("bubble", "bubble_pressure", 1),
        read("cm_level_max", "modifier:country_max_weekly_construction_progress_add", 2),
        flag("cm_admin", "te_construction_market_ai_building_administration = yes"),
        # Version 3: the banking cycle (BANK_PHASES), which confounded the first comparison of two runs: a crash
        # in one run's 1890s and not the other's. The phase guards its reads with te_banking_cycle_running, as
        # the journal entry's phase modifiers guard theirs with has_variable; the value and momentum are the
        # cycle's own variables (absent before the cycle starts and after the rule is switched off); `bank_crashed`
        # is the 365-day mark every crash sets, origin and contagion (banking_mark_crashed_last_year).
        bank_phase_field(),
        variable("bank_cycle", "finance_cycle_value", 1),
        variable("bank_momentum", "finance_cycle_momentum", 2),
        flag("bank_crashed", "has_variable = banking_crashed_last_year"),
        # Version 5 (#1877): the rate the purchase reads, what it asks of the purchase, and the AI construction pass
        # (te_construction_market_ai_values.txt, THE RATE and THE PASS), so purchase_target can be recomputed with the
        # rate's terms and the pass's levels counted.
        variable("rate", "te_rate_paid_pts", 2),
        variable("rate_base", "te_mon_era_base_now", 1),
        Field("cm_reserve", "value = te_construction_market_ai_required_reserves", 3),
        Field("cm_credit", "value = te_construction_market_ai_credit_allowance", 3),
        variable("cm_pass", "te_ai_build_pass_count"),
        # The pass's railway entry reads each state's infrastructure against its usage
        # (te_ai_build_pass_infrastructure_shortfall): the states short of it, and by how much in all.
        Field("inf_short_states", "\tvalue = 0\n\tevery_scope_state = {\n"
                                  "\t\tlimit = { te_ai_build_pass_infrastructure_shortfall > 0 }\n\t\tadd = 1\n\t}"),
        Field("inf_short", "\tvalue = 0\n\tevery_scope_state = {\n"
                           "\t\tlimit = { te_ai_build_pass_infrastructure_shortfall > 0 }\n"
                           "\t\tadd = te_ai_build_pass_infrastructure_shortfall\n\t}"),
    ]
    military = [
        read("army", "army_size"),
        read("army_conscripts", "army_size_including_conscripts"),
        read("navy", "navy_size"),
        read("army_power", "army_power_projection"),
        read("navy_power", "naval_power_projection"),
        Field("army_tier", "\n".join(
            ["\tvalue = 0"] + [
                f'\tadd = {{ value = "country_army_unit_type_fraction(unit_type:{unit})" multiply = {tier} }}'
                for unit, tier in cat["unit_tier"].items()
            ]), 2),
        read("irregular", '"country_army_unit_type_fraction(unit_type:combat_unit_type_irregular_infantry)"', 3),
        read("line", '"country_army_unit_type_fraction(unit_type:combat_unit_type_line_infantry)"', 3),
        read("alliances", "num_alliances"),
        read("defensive_pacts", "num_defensive_pacts"),
        read("rivals", "num_rivals"),
        read("interests", "num_active_interests"),
        # Four decimals: a colony grows by a few thousandths a day (0.0075 a day, the floor, shared by five
        # colonies is 0.0015), which one decimal printed as 0.0 (2026-12-01).
        read("colony_growth", "colonial_growth_per_colony", 4),
    ]
    strategy = [
        index(f"strat_{kind}", [f"has_strategy = {name}" for name in names]) for kind, names in STRATEGIES.items()
    ] + [
        index("law_enacting", [f"is_enacting_law = law_type:{law}" for law in cat["all_laws"]]),
        index("tech_researching", [f"is_researching_technology = {tech}" for tech in cat["all_techs"]]),
    ]
    laws = [
        index("lw_" + short(group, "lawgroup_"), [f"has_law = law_type:{law}" for law in cat["laws"][group]])
        for group in cat["law_groups"]
    ]
    techs = [
        count("tc_" + cell, [f"has_technology_researched = {tech}" for tech in names])
        for cell, names in cat["tech_cells"].items()
    ]
    institutions = [
        read("in_" + short(name, "institution_"), f'"institution_investment_level({name})"')
        for name in cat["institutions"]
    ]
    groups = [
        read("bg_" + short(name, "bg_"), f'"country_has_building_group_levels({name})"')
        for name in cat["building_groups"]
    ]
    types = [
        read("bt_" + short(name, "building_"), f'"country_has_building_group_levels({BUILDING_TYPE_READS[name]})"'
             if name in BUILDING_TYPE_READS else f'"country_has_building_type_levels(bt:{name})"')
        for name in cat["building_types"]
    ] + [
        # Version 5 (#1877): the states the AI construction pass's railway entry would act on, its own site test
        # (incorporated, short of infrastructure by more than the margin; the 2026-11-17 review). C2 is full.
        Field("rail_sites", "\tvalue = 0\n\tevery_scope_state = {\n"
                            "\t\tlimit = { te_ai_build_pass_railway_site = yes }\n\t\tadd = 1\n\t}"),
    ]
    budget = (
        [read("ux_all", "modifier:country_expenses_add")]
        + [read("ux_" + name, f"modifier:country_te_budget_expense_{name}_add") for name in BUDGET_EXPENSES]
        + [read("ui_" + name, f"modifier:country_te_budget_income_{name}_add") for name in BUDGET_INCOMES]
    )
    staffing = (
        [levels("low_" + name, f"is_building_group = {group} occupancy < 0.5") for name, group in STAFFING_CLASSES]
        + [levels("rt_" + name, f"is_building_group = {group} has_modifier = te_pm_retooling")
           for name, group in STAFFING_CLASSES]
        + [levels("rt_all", "has_modifier = te_pm_retooling"), levels("sub_all", "is_subsidized = yes")]
        + [levels(key, f"is_building_type = {building} has_active_production_method = {method}")
           for key, building, method in STALE_METHODS if building in cat["building_types"]]
        # Version 2: manufacturing without the Construction Sector, which the mod puts under bg_heavy_industry
        # (extra_building_groups.txt), so that low_mfg's idle sectors in a small country do not read as idle
        # factories. Its denominator is bg_manufacturing less bg_construction, both in the G line.
        + [levels("low_mfg_nc", "is_building_group = bg_manufacturing NOT = { is_building_group = bg_construction } "
                  "occupancy < 0.5")]
        + construction_sector_fields(cat)
    )
    counters = [variable("n_" + name, PREFIX + "n_" + name) for name in COUNTERS]
    # Version 2's positional groups.
    institution_max = [
        Field("im_" + short(name, "institution_"),
              f"value = 0 if = {{ limit = {{ has_institution = {name} }} institution:{name} = {{ add = investment_max }} }}")
        for name in cat["institutions"]
    ]
    units = [
        Field(field, "\n".join(
            ["\tvalue = 0"]
            + [f'\tadd = "country_army_unit_type_fraction(unit_type:{unit})"' for unit in members]), 3)
        for field, members in cat["unit_line"]
    ]
    tech_flags = [flag("h_" + tech.replace("-", "_"), f"has_technology_researched = {tech}")
                  for tech in cat["tech_flags"]]
    # Version 4: H's second line (a positional line never takes another field) and the P group.
    tech_flags_4 = [flag("h_" + tech.replace("-", "_"), f"has_technology_researched = {tech}")
                    for tech in cat.get("tech_flags_4", [])]
    groups_ = [("A", economy), ("F", finance), ("U", budget), ("C", construction), ("O", staffing), ("M", military),
               ("Y", strategy), ("L", laws), ("T", techs), ("I", institutions), ("G", groups), ("B", types),
               ("N", counters), ("J", institution_max), ("R", units), ("H", tech_flags)]
    if tech_flags_4:
        groups_.append(("H", tech_flags_4))
    if cat.get("street_lights"):
        groups_.append(("P", version_4_fields(cat)))
    return groups_


def queued(key: str, limit: str) -> Field:
    """The levels of the country's buildings that pass the limit still in a construction queue."""
    return Field(key, f"\tvalue = 0\n\tevery_scope_building = {{\n\t\tlimit = {{ {limit} }}\n"
                      f"\t\tadd = {QUEUED_LEVELS}\n\t}}")


def market_good(key: str, good: str) -> list[Field]:
    """A traded good in the country's market (a shared market's, for a country in one): its price over base, as
    cs_price reads the construction good's, and its buy and sell orders."""
    market = f"this.market.mg:{good}"
    return [
        Field(f"{key}_price", f"\tvalue = 1\n\tadd = {{ value = {market}.market_goods_pricier min = 0 }}\n"
                              f"\tsubtract = {{ value = {market}.market_goods_cheaper min = 0 }}", 3),
        read(f"{key}_buy", f"{market}.market_goods_buy_orders", 1),
        read(f"{key}_sell", f"{market}.market_goods_sell_orders", 1),
    ]


def version_4_fields(cat: dict) -> list[Field]:
    """The P group (version 4): electrification, the construction queue by kind, the construction cost scaling, the
    bureaucracy's modifiers and the workforce's slack, in that order (versions 4 and 5 ended it with the army census:
    RETIRED_TAIL)."""
    kinds = dict(QUEUE_KINDS)
    lights = [levels(name, "is_building_type = building_urban_center " + (
        f"has_active_production_method = {methods[0]}" if len(methods) == 1 else
        "OR = { " + " ".join(f"has_active_production_method = {m}" for m in methods) + " }"))
        for name, methods in cat["street_lights"]]
    electricity = [
        # The states with a building that makes Electricity, built or under construction (te_ai_coverage_triggers.txt).
        Field("pp_states", "\tvalue = 0\n\tevery_scope_state = {\n\t\tlimit = { te_state_has_a_power_plant = yes }\n"
                           "\t\tadd = 1\n\t}"),
        queued("q_power", kinds["q_power"]),
        # A week's Electricity made and bought, summed over the country's states, and the price over base where it
        # is bought, weighted by what each state buys (0 where none is bought).
        Field("elec_made", f"\tvalue = 0\n\tevery_scope_state = {{ add = {ELECTRICITY_VALUES['made']} }}", 0),
        Field("elec_used", f"\tvalue = 0\n\tevery_scope_state = {{ add = {ELECTRICITY_VALUES['used']} }}", 0),
        Field("elec_price", "\tvalue = 0\n\tif = {\n\t\tlimit = { te_aip_elec_used > 0 }\n"
                            "\t\tevery_scope_state = {\n"
                            f"\t\t\tadd = {{ value = {ELECTRICITY_VALUES['used']} multiply = {ELECTRICITY_VALUES['price']} }}\n"
                            "\t\t}\n\t\tdivide = te_aip_elec_used\n\t}", 3),
    ] + lights + market_good("radio", "radios")
    queue = [queued(name, kinds[name]) for name, _ in QUEUE_KINDS if name != "q_power"]
    cost = [
        # A construction point's cost over its base (docs/systems/mod_systems/construction.md, Construction Cost
        # Scaling): the scaling's own factor in force (te_cc_scaling_factor, S x d) and every construction-cost
        # modifier with it (te_cc_total_factor, the Nation tab's total).
        read("cc_scale", "te_cc_scaling_factor", 3),
        read("cc_total", "te_cc_total_factor", 3),
    ]
    bureaucracy = [
        # Production's flat additions and multiplier; use's flat additions, and the multipliers of the institutions'
        # cost (37 of the mod's laws move it) and of the states' cost per head (14 of them).
        read("bur_add", "modifier:country_bureaucracy_add"),
        read("bur_mult", "modifier:country_bureaucracy_mult", 2),
        read("bur_cost_add", "modifier:country_bureaucracy_cost_add"),
        read("bur_inst_mult", "modifier:country_bureaucracy_investment_cost_factor_mult", 2),
        read("bur_pop_mult", "modifier:state_bureaucracy_population_base_cost_factor_mult", 2),
    ]
    labour = [
        # The workforce with no market workplace (peasants and the unemployed), and the peasants, over the
        # workforce of the states walked, as the cost scaling's yearly pulse stores them (te_cc_yearly_update).
        variable("slack", "te_cc_slack", 3),
        variable("slack_peasants", "te_cc_peasants", 3),
    ]
    return electricity + queue + cost + bureaucracy + labour


def bank_phase_field() -> Field:
    """The banking cycle's phase (BANK_PHASES, 1-based), 0 with no cycle running. The phase triggers read
    finance_cycle_value unguarded, so they are tested only inside te_banking_cycle_running."""
    tests = "\n".join(f"\t\t{'if' if i == 1 else 'else_if'} = {{ limit = {{ banking_cycle_is_{phase} = yes }} value = {i} }}"
                      for i, phase in enumerate(BANK_PHASES, 1))
    return Field("bank_phase", f"\tvalue = 0\n\tif = {{\n\t\tlimit = {{ te_banking_cycle_running = yes }}\n{tests}\n\t}}")


def construction_sector_fields(cat: dict) -> list[Field]:
    """Version 2's Construction Sector fields (CONSTRUCTION_SECTOR's comment): fourteen, which fill the O2 line."""
    sector = f"is_building_type = {CONSTRUCTION_SECTOR}"
    market = f"this.market.mg:{CONSTRUCTION_GOOD}"
    return [
        levels("cs_low", f"{sector} occupancy < 0.5"),
        levels("cs_low80", f"{sector} occupancy < {AI_EXPANSION_STAFFING}"),
        # Level times occupancy: the bare value read power_grid_values.txt's te_grid_mix_staffed_output_value makes
        # (its self-check read a staffed share, grid_mix_staffing OK on 2026-11-13).
        Field("cs_staffed", f"\tvalue = 0\n\tevery_scope_building = {{\n\t\tlimit = {{ {sector} }}\n"
                            "\t\tadd = { value = level multiply = occupancy }\n\t}", 1),
        levels("cs_sub", f"{sector} is_subsidized = yes"),
    ] + [
        levels(name, f"{sector} " + (f"has_active_production_method = {methods[0]}" if len(methods) == 1 else
                                     "OR = { " + " ".join(f"has_active_production_method = {m}" for m in methods)
                                     + " }"))
        for name, methods in cat["construction_methods"]
    ] + [
        # The good's price over its base price in the country's market (a shared market's, for a country in one):
        # the dot chain te_construction_market_price reads, whose price moved in the first long run; the cheaper
        # side the Strategic Reserve's way (st_res_<good>_price_rel), since no engine doc says whether either term
        # is signed.
        Field("cs_price", f"\tvalue = 1\n\tadd = {{ value = {market}.market_goods_pricier min = 0 }}\n"
                          f"\tsubtract = {{ value = {market}.market_goods_cheaper min = 0 }}", 3),
        read("cs_buy", f"{market}.market_goods_buy_orders", 1),
        read("cs_sell", f"{market}.market_goods_sell_orders", 1),
        levels("site_low", f"is_building_type = {CONSTRUCTION_SITE} occupancy < 0.5"),
        levels("site_low80", f"is_building_type = {CONSTRUCTION_SITE} occupancy < {AI_EXPANSION_STAFFING}"),
    ]


def all_fields(cat: dict) -> list[Field]:
    return [field for _, fields in field_groups(cat) for field in fields]


# The script values the lines' own prefixes use, beside the fields.
BASE_VALUES = (
    "te_aip_id = { value = 0 if = { limit = { has_variable = te_aip_id } value = var:te_aip_id } }\n"
    "te_aip_k = { value = 0 if = { limit = { has_global_variable = te_aip_k } value = global_var:te_aip_k } }\n"
    "te_aip_year = { value = year }\n"
    "# The calendar month a country reports in each year (0 = January): its serial modulo 12, so the world's\n"
    "# snapshots spread over the year.\n"
    "te_aip_id_phase = {\n"
    "\tvalue = 0\n"
    "\tif = { limit = { has_variable = te_aip_id } value = var:te_aip_id }\n"
    "\tmodulo = 12\n"
    "}\n"
    "# Version 3's schedule (te_aip_country_tick). The calendar month as a running count, year * 12 + month\n"
    "# (0 = January), the form te_history_month_index reads.\n"
    "te_aip_month_index = {\n"
    "\tvalue = year\n"
    "\tmultiply = 12\n"
    + "".join(f"\tif = {{ limit = {{ month = {m} }} add = {m} }}\n" for m in range(1, 12))
    + "}\n"
    "# The month a country first reports in: its month this year (te_aip_country_tick moves it a year on if it\n"
    "# has passed), then the same month of each next year.\n"
    "te_aip_first_due = {\n"
    "\tvalue = year\n"
    "\tmultiply = 12\n"
    "\tadd = te_aip_id_phase\n"
    "}\n"
    "te_aip_next_due = {\n"
    "\tvalue = year\n"
    "\tadd = 1\n"
    "\tmultiply = 12\n"
    "\tadd = te_aip_id_phase\n"
    "}\n"
    "# Months until the country's next report: 0 or less is due.\n"
    "te_aip_due_in = {\n"
    "\tvalue = 0\n"
    "\tif = {\n"
    "\t\tlimit = { has_variable = te_aip_due }\n"
    "\t\tvalue = var:te_aip_due\n"
    "\t\tsubtract = te_aip_month_index\n"
    "\t}\n"
    "}\n"
    "# The global month's place in the probe's year: the W line prints at 1, the month the probe armed in and\n"
    "# every twelfth after.\n"
    "te_aip_k_phase = {\n"
    "\tvalue = 0\n"
    "\tif = { limit = { has_global_variable = te_aip_k } value = global_var:te_aip_k }\n"
    "\tmodulo = 12\n"
    "}\n"
)


def render_values(cat: dict) -> str:
    parts = [HEADER, "\n", BASE_VALUES, "\n"]
    for group, fields in field_groups(cat):
        parts.append(f"# --- {group} ---\n")
        parts.extend(field.script_value() for field in fields)
        parts.append("\n")
    parts.append("# --- version 2: a diplomatic play's type (ai_probe_key.json, play_types), read in the play's scope ---\n")
    parts.append(index("play_type_index", [f"is_diplomatic_play_type = {play}" for play in cat["play_types"]])
                 .script_value())
    parts.append("\n")
    return "".join(parts)


def chunks(items: list, size: int) -> list[list]:
    return [items[i:i + size] for i in range(0, len(items), size)]


def snapshot_lines(cat: dict) -> list[tuple[str, list[Field]]]:
    """Every line of a snapshot: (its name, `G2`, and the fields it carries, in order)."""
    lines, numbered = [], {}
    for group, fields in field_groups(cat):
        size = LINE_SIZE.get(group, POSITIONAL_PER_LINE if group in POSITIONAL else FIELDS_PER_LINE)
        for part in chunks(fields, size):
            # A group given twice (H from version 4) numbers its second part's lines on from the first's.
            numbered[group] = numbered.get(group, 0) + 1
            lines.append((f"{group}{numbered[group]}", part))
    return lines


LINE_HEAD = "[THIS.GetCountry.GetTagName] [THIS.ScriptValue('te_aip_id')|0] [THIS.ScriptValue('te_aip_k')|0]"
# The W line's fields (te_aip_w_<name>), in the order it prints them: countries that are not decentralized
# nations, decentralized nations, and the states they hold, which is the land left to colonize; from version 3,
# every state in the world and the states of the countries that are not decentralized nations, so that
# `states - c_states` reads the same land a second way (EVENT_VALUES); from version 4, the setting of each of the
# game rules the probe's fields depend on (RULES), the first W line being the arming month's.
WORLD_FIELDS = ["countries", "dn", "dn_states", "states", "c_states"] + [name for name, _, _ in RULES]
LAW_FIELDS = ("law=[THIS.ScriptValue('te_aip_law_enacting')|0] chance=[THIS.ScriptValue('te_aip_ev_enact_chance')|2] "
              "stall=[THIS.ScriptValue('te_aip_ev_stall_chance')|2] setbacks=[THIS.ScriptValue('te_aip_ev_setbacks')|0]")
WORLD_LINE = ("TE_AIP W [THIS.ScriptValue('te_aip_k')|0] y=[THIS.ScriptValue('te_aip_year')|0] "
              + " ".join(f"{name}=[THIS.ScriptValue('te_aip_w_{name}')|0]" for name in WORLD_FIELDS))


def render_effects(cat: dict) -> str:
    out = [HEADER, "\n"]
    out.append(
        "# One more of a counter the country keeps between two snapshots. The set comes first: change_variable on a\n"
        "# variable nobody set fails with an error and counts nothing (#1818).\n"
        "te_aip_count = {\n"
        "\tif = {\n"
        "\t\tlimit = { NOT = { has_variable = te_aip_n_$N$ } }\n"
        "\t\tset_variable = { name = te_aip_n_$N$ value = 0 }\n"
        "\t}\n"
        "\tchange_variable = { name = te_aip_n_$N$ add = 1 }\n"
        "}\n\n"
    )
    out.append(
        "# Arms the probe: the latch, the month count, the canaries. Called from the global monthly pulse in a game\n"
        "# with no human player, and from `event te_debug_ai_probe.1`.\n"
        "te_aip_arm = {\n"
        "\tset_global_variable = te_aip_on\n"
        "\tif = {\n"
        "\t\tlimit = { has_global_variable = te_aip_off }\n"
        "\t\tremove_global_variable = te_aip_off\n"
        "\t}\n"
        "\tif = {\n"
        "\t\tlimit = { NOT = { has_global_variable = te_aip_k } }\n"
        "\t\tset_global_variable = { name = te_aip_k value = 0 }\n"
        "\t\tset_global_variable = { name = te_aip_next_id value = 0 }\n"
        "\t}\n"
        f'\tdebug_log = "TE_AIP ARM v={VERSION}"\n'
        "\tordered_country = {\n"
        "\t\tlimit = { NOT = { is_country_type = decentralized } }\n"
        "\t\torder_by = gdp\n"
        "\t\tposition = 0\n"                  # the first only: with no position the walk takes every country
        "\t\tte_aip_canary = yes\n"
        "\t}\n"
        "}\n\n"
        "te_aip_disarm = {\n"
        "\tremove_global_variable = te_aip_on\n"
        "\tset_global_variable = te_aip_off\n"
        '\tdebug_log = "TE_AIP DISARM"\n'
        "}\n\n"
    )
    out.append(
        "# Each data function alone, once, for the largest economy: a line that never appears names a function the\n"
        "# engine does not have (or a form debug_log cannot print), and the X line carrying it is lost with it.\n"
        "te_aip_canary = {\n"
        '\tdebug_log = "TE_AIP CANARY start t=[THIS.GetCountry.GetTagName] y=[THIS.ScriptValue(\'te_aip_year\')|0]"\n'
        '\tdebug_log = "TE_AIP CANARY date v=[TimeKeeper.GetCurrentDate.GetString]"\n'
    )
    for _, key, accessor in DATA_FUNCTIONS:
        out.append(f'\tdebug_log = "TE_AIP CANARY {key} v=[{data_function_text(accessor)}]"\n')
    out.append('\tdebug_log = "TE_AIP CANARY end"\n}\n\n')

    out.append(
        "# The global month: arm in a game nobody plays, then count the month and stamp it with the date.\n"
        "te_aip_global_tick = {\n"
        "\tif = {\n"
        "\t\tlimit = {\n"
        "\t\t\tNOT = { has_global_variable = te_aip_on }\n"
        "\t\t\tNOT = { has_global_variable = te_aip_off }\n"
        "\t\t\tNOT = { any_country = { is_player = yes } }\n"
        "\t\t}\n"
        "\t\tte_aip_arm = yes\n"
        "\t}\n"
        "\tif = {\n"
        "\t\tlimit = { has_global_variable = te_aip_on }\n"
        "\t\tchange_global_variable = { name = te_aip_k add = 1 }\n"
        "\t\trandom_country = {\n"
        "\t\t\tdebug_log = \"TE_AIP K [THIS.ScriptValue('te_aip_k')|0] y=[THIS.ScriptValue('te_aip_year')|0]\"\n"
        "\t\t\tdebug_log = \"TE_AIP KDATE [THIS.ScriptValue('te_aip_k')|0] [TimeKeeper.GetCurrentDate.GetString]\"\n"
        "\t\t\tif = {\n"
        "\t\t\t\tlimit = { te_aip_k_phase = 1 }\n"
        f"\t\t\t\tdebug_log = \"{WORLD_LINE}\"\n"
        "\t\t\t}\n"
        "\t\t}\n"
        "\t}\n"
        "}\n\n"
        "# A serial for the country in scope, the first time the probe sees it: at its first monthly pulse, or at an\n"
        "# event before that (version 1 logged such events, and every play, with id 0).\n"
        "te_aip_ensure_id = {\n"
        "\tif = {\n"
        "\t\tlimit = { NOT = { has_variable = te_aip_id } }\n"
        "\t\tchange_global_variable = { name = te_aip_next_id add = 1 }\n"
        "\t\tset_variable = { name = te_aip_id value = global_var:te_aip_next_id }\n"
        "\t}\n"
        "}\n\n"
        "# A country's pulse (every 30 days, not each calendar month: scripting_best_practices.md,\n"
        "# `on_monthly_pulse_country` Is a 30-Day Timer): a serial on first sight, the month it is first due (this\n"
        "# year's reporting month, or next year's once that has passed), then a snapshot at the first pulse in the due\n"
        "# month or after it, which sets the next due month a calendar year on. So a country reports once in each\n"
        "# calendar year, in its month (a February one in March when its pulse misses February). A second pulse in a\n"
        "# 31-day month finds the next report a year off. Versions 1 and 2 counted twelve pulses instead (te_aip_m,\n"
        "# now unused), 360 days, so a report drifted five days earlier a year.\n"
        "te_aip_country_tick = {\n"
        "\tte_aip_ensure_id = yes\n"
        "\tif = {\n"
        "\t\tlimit = { NOT = { has_variable = te_aip_due } }\n"
        "\t\tset_variable = { name = te_aip_due value = te_aip_first_due }\n"
        "\t\tif = {\n"
        "\t\t\tlimit = { te_aip_due_in < 0 }\n"
        "\t\t\tchange_variable = { name = te_aip_due add = 12 }\n"
        "\t\t}\n"
        "\t}\n"
        "\t# The cycle's phase triggers read finance_cycle_value unguarded, so they run only once the cycle runs.\n"
        "\tif = {\n"
        "\t\tlimit = { te_banking_cycle_running = yes }\n"
        "\t\tif = {\n"
        "\t\t\tlimit = { banking_cycle_is_recession = yes }\n"
        "\t\t\tte_aip_count = { N = bank_down }\n"
        "\t\t}\n"
        "\t}\n"
        "\tif = {\n"
        "\t\tlimit = { te_aip_due_in <= 0 }\n"
        "\t\tset_variable = { name = te_aip_due value = te_aip_next_due }\n"
        "\t\tte_aip_snapshot = yes\n"
        "\t}\n"
        "}\n\n"
    )

    out.append("# The yearly snapshot of the country in scope, then its counters start again.\nte_aip_snapshot = {\n")
    for name, part in snapshot_lines(cat):
        if name[0] in POSITIONAL:
            body = ";".join(field.accessor(keyed=False) for field in part)
        else:
            body = " ".join(field.accessor() for field in part)
        out.append(f'\tdebug_log = "TE_AIP S {name} {LINE_HEAD} {body}"\n')
    out.append("\tte_aip_snapshot_data_functions = yes\n")
    out.append("\t# Version 7: Private Actors' lines, only with its rule on (te_pa_on, the rule's one reader).\n"
               "\tif = {\n\t\tlimit = { te_pa_on = yes }\n\t\tte_aip_pa_snapshot = yes\n\t}\n")
    for name in COUNTERS:
        out.append(f"\tset_variable = {{ name = te_aip_n_{name} value = 0 }}\n")
    out.append("}\n\n")

    out.append("# The interface's figures (see te_aip_canary).\n"
               "te_aip_snapshot_data_functions = {\n")
    for line in sorted({line for line, _, _ in DATA_FUNCTIONS}):
        body = " ".join(f"{key}=[{data_function_text(accessor)}]" for n, key, accessor in DATA_FUNCTIONS if n == line)
        out.append(f'\tdebug_log = "TE_AIP X {line} {LINE_HEAD} {body}"\n')
    out.append("}\n\n")

    out.append(
        "# A law's enactment as it starts, passes or fails: the law by its index (ai_probe_key.json, all_laws).\n"
        "te_aip_law_event = {\n"
        "\tte_aip_ensure_id = yes\n"
        "\tte_aip_count = { N = law_$WHAT$ }\n"
        f"\tdebug_log = \"TE_AIP E law_$WHAT$ {LINE_HEAD} {LAW_FIELDS}\"\n"
        "}\n\n"
        "# An enactment's end, with how it ended (ai_probe_key.json, law_end_how) and the setbacks it could take. The\n"
        "# pass and fail hooks mark it just before (te_aip_law_how); the pass's mark stays for on_law_activated, which\n"
        "# follows the end (vanilla's 00_code_on_actions.txt), so that activation is not counted as a law set by\n"
        "# script (te_aip_law_activated). Any other mark is spent here.\n"
        "te_aip_law_end_event = {\n"
        "\tte_aip_ensure_id = yes\n"
        "\tte_aip_count = { N = law_end }\n"
        f"\tdebug_log = \"TE_AIP E law_end {LINE_HEAD} {LAW_FIELDS} "
        "how=[THIS.ScriptValue('te_aip_ev_law_how')|0] max=[THIS.ScriptValue('te_aip_ev_max_setbacks')|0]\"\n"
        "\tif = {\n"
        "\t\tlimit = {\n"
        "\t\t\thas_variable = te_aip_law_how\n"
        "\t\t\tNOT = { var:te_aip_law_how = 1 }\n"
        "\t\t}\n"
        "\t\tremove_variable = te_aip_law_how\n"
        "\t}\n"
        "}\n\n"
        "te_aip_default_event = {\n"
        "\tte_aip_ensure_id = yes\n"
        f"\tdebug_log = \"TE_AIP E $WHAT$ {LINE_HEAD} debt=[THIS.ScriptValue('te_aip_debt_scaled')|3] "
        "gold=[THIS.ScriptValue('te_aip_gold')|0] net_fixed=[THIS.ScriptValue('te_aip_net_fixed')|0]\"\n"
        "}\n\n"
        "# A finished building, counted for its owner under the first class its group falls in.\n"
        "te_aip_built_event = {\n"
        "\tsave_scope_as = te_aip_building\n"
        "\towner ?= {\n"
        "\t\tte_aip_count = { N = $WHAT$ }\n"
    )
    for i, (name, groups) in enumerate(BUILT_CLASSES):
        known = [g for g in groups if g in cat["building_groups"]]
        if not known:
            continue
        test = " ".join(f"is_building_group = {g}" for g in known)
        if len(known) > 1:
            test = f"OR = {{ {test} }}"
        word = "if" if i == 0 else "else_if"
        out.append(f"\t\t{word} = {{\n\t\t\tlimit = {{ scope:te_aip_building = {{ {test} }} }}\n"
                   f"\t\t\tte_aip_count = {{ N = built_{name} }}\n\t\t}}\n")
    out.append("\t}\n}\n")
    out.append(pa_effects())
    return "".join(out)


EVENT_VALUES = (
    "# --- read at a law event ---\n"
    "te_aip_ev_enact_chance = { value = enactment_chance }\n"
    "te_aip_ev_stall_chance = { value = stall_chance }\n"
    "te_aip_ev_setbacks = { value = enactment_setback_count }\n"
    "# Version 2, at a law's end: how it ended (ai_probe_key.json, law_end_how), and the setbacks it could take.\n"
    "te_aip_ev_law_how = {\n"
    "\tvalue = 3\n"
    "\tif = { limit = { has_variable = te_aip_law_how } value = var:te_aip_law_how }\n"
    "\telse_if = { limit = { currently_enacting_law ?= { law_is_available = no } } value = 4 }\n"
    "}\n"
    "te_aip_ev_max_setbacks = { value = max_law_enactment_setbacks }\n"
    "\n"
    "# --- version 2, read at a diplomatic play: the globals te_aip_play_started sets ---\n"
    + "".join(
        f"te_aip_ev_play_{name} = {{ value = 0 if = {{ limit = {{ has_global_variable = te_aip_play_{name} }} "
        f"value = global_var:te_aip_play_{name} }} }}\n"
        for name in ("type", "a_id", "a_rank", "b_id", "b_rank"))
    + "\n"
    "# --- version 2, the W line: the world outside the AI countries ---\n"
    "# every_country does not reach a decentralized nation (scripting_best_practices.md, Country Type Mechanics):\n"
    "# version 2 counted them with it and read 0 in every line of its first run, while the same game's\n"
    "# decentralized_law_baseline self-check, which tests any_decentralized_country, printed OK. Version 3 uses the\n"
    "# dedicated iterator, and two reads that do not depend on it: every state in the world (every_state from a\n"
    "# country scope is global), and the states of the countries every_country reaches, whose difference is the\n"
    "# land the decentralized nations hold.\n"
    "te_aip_w_countries = {\n"
    "\tvalue = 0\n"
    "\tevery_country = { limit = { NOT = { is_country_type = decentralized } } add = 1 }\n"
    "}\n"
    "te_aip_w_dn = {\n"
    "\tvalue = 0\n"
    "\tevery_decentralized_country = { add = 1 }\n"
    "}\n"
    "te_aip_w_dn_states = {\n"
    "\tvalue = 0\n"
    "\tevery_decentralized_country = { add = num_states }\n"
    "}\n"
    "te_aip_w_states = {\n"
    "\tvalue = 0\n"
    "\tevery_state = { add = 1 }\n"
    "}\n"
    "te_aip_w_c_states = {\n"
    "\tvalue = 0\n"
    "\tevery_country = { limit = { NOT = { is_country_type = decentralized } } add = num_states }\n"
    "}\n"
    "# --- version 4, the W line: the game rules the probe's fields depend on (RULES), each a 1-based index into its\n"
    "# settings (ai_probe_key.json, rules). The W line prints in the month the probe arms and once a year after,\n"
    "# so a log says which setting each year ran under (a rule can be changed in a running game).\n"
    + "".join(index("w_" + name, rule_tests(name, settings)).script_value() for name, _, settings in RULES)
)


ON_ACTIONS = HEADER + """
# Every hook is behind the latch te_aip_on, so a played game pays one global-variable test a hook and nothing else.
on_monthly_pulse = {
	on_actions = { te_aip_global_monthly }
}
te_aip_global_monthly = {
	effect = { te_aip_global_tick = yes }
}

on_monthly_pulse_country = {
	on_actions = { te_aip_country_monthly }
}
te_aip_country_monthly = {
	trigger = {
		has_global_variable = te_aip_on
		NOT = { is_country_type = decentralized }
	}
	effect = { te_aip_country_tick = yes }
}

# Root = the law's country; currently_enacting_law still holds in all four (vanilla's 00_code_on_actions.txt).
# The pass and fail hooks run just before the end hook (the first run's log: each law_pass line is followed by its
# law_end), so each marks how the enactment ended for the end hook to log (te_aip_law_end_event). A mark left from
# an earlier enactment is cleared when the next one starts.
on_law_enactment_started = {
	on_actions = { te_aip_law_started }
}
te_aip_law_started = {
	trigger = { has_global_variable = te_aip_on }
	effect = {
		if = {
			limit = { has_variable = te_aip_law_how }
			remove_variable = te_aip_law_how
		}
		te_aip_law_event = { WHAT = start }
	}
}
on_law_enactment_pass = {
	on_actions = { te_aip_law_passed }
}
te_aip_law_passed = {
	trigger = { has_global_variable = te_aip_on }
	effect = {
		set_variable = { name = te_aip_law_how value = 1 }
		te_aip_law_event = { WHAT = pass }
	}
}
# Fires only when the setbacks reach the country's maximum (vanilla's comment on the hook); none did in the first
# long run (gen_ai_probe.py, LAW_END_HOW).
on_law_enactment_fail = {
	on_actions = { te_aip_law_failed }
}
te_aip_law_failed = {
	trigger = { has_global_variable = te_aip_on }
	effect = {
		set_variable = { name = te_aip_law_how value = 2 }
		te_aip_law_event = { WHAT = fail }
	}
}
on_law_enactment_ended = {
	on_actions = { te_aip_law_ended }
}
te_aip_law_ended = {
	trigger = { has_global_variable = te_aip_on }
	effect = { te_aip_law_end_event = yes }
}

# Root = the law; owner = its country. Every activation: a passed enactment's (its end hook left the pass mark,
# taken here), or a law set any other way, counted as law_set: by script (the mod's law-consistency sweep, an
# event), a revolution, or a new country's setup. A sweep's nested activation runs this again and counts too.
on_law_activated = {
	on_actions = { te_aip_law_activated }
}
te_aip_law_activated = {
	trigger = { has_global_variable = te_aip_on }
	effect = {
		owner ?= {
			if = {
				limit = { has_variable = te_aip_law_how }
				remove_variable = te_aip_law_how
			}
			else = {
				te_aip_count = { N = law_set }
			}
		}
	}
}

# Root = the country.
on_acquired_technology = {
	on_actions = { te_aip_tech_acquired }
}
te_aip_tech_acquired = {
	trigger = { has_global_variable = te_aip_on }
	effect = { te_aip_count = { N = tech } }
}
on_country_default = {
	on_actions = { te_aip_defaulted }
}
te_aip_defaulted = {
	trigger = { has_global_variable = te_aip_on }
	effect = {
		te_aip_count = { N = default }
		te_aip_default_event = { WHAT = default }
	}
}
on_country_no_longer_default = {
	on_actions = { te_aip_default_over }
}
te_aip_default_over = {
	trigger = { has_global_variable = te_aip_on }
	effect = { te_aip_default_event = { WHAT = default_end } }
}
on_government_reformed = {
	on_actions = { te_aip_government_reformed }
}
te_aip_government_reformed = {
	trigger = { has_global_variable = te_aip_on }
	effect = { te_aip_count = { N = reform } }
}
on_company_established = {
	on_actions = { te_aip_company_established }
}
te_aip_company_established = {
	trigger = { has_global_variable = te_aip_on }
	effect = { te_aip_count = { N = company } }
}

# Root = the play; scope:initiator and scope:target are the hook's own (vanilla's comment on the on-action). A
# script value read in a debug_log line cannot see a scope (scripting_best_practices.md, `debug_log` Loc-String
# Templating Limitations), so the play's type and each side's serial and rank go through global variables set
# here, where the scopes are visible. Version 1 printed 0 for the initiator's serial.
on_diplomatic_play_started = {
	on_actions = { te_aip_play_started }
}
te_aip_play_started = {
	trigger = { has_global_variable = te_aip_on }
	effect = {
		set_global_variable = { name = te_aip_play_type value = te_aip_play_type_index }
		set_global_variable = { name = te_aip_play_a_id value = 0 }
		set_global_variable = { name = te_aip_play_a_rank value = 0 }
		set_global_variable = { name = te_aip_play_b_id value = 0 }
		set_global_variable = { name = te_aip_play_b_rank value = 0 }
		scope:initiator ?= {
			te_aip_ensure_id = yes
			te_aip_count = { N = play }
			set_global_variable = { name = te_aip_play_a_id value = var:te_aip_id }
			set_global_variable = { name = te_aip_play_a_rank value = te_aip_rank }
		}
		scope:target ?= {
			te_aip_ensure_id = yes
			set_global_variable = { name = te_aip_play_b_id value = var:te_aip_id }
			set_global_variable = { name = te_aip_play_b_rank value = te_aip_rank }
		}
		debug_log = "TE_AIP E play [SCOPE.sCountry('initiator').GetTagName] [SCOPE.ScriptValue('te_aip_ev_play_a_id')|0] [SCOPE.ScriptValue('te_aip_k')|0] target=[SCOPE.sCountry('target').GetTagName] type=[SCOPE.ScriptValue('te_aip_ev_play_type')|0] rank=[SCOPE.ScriptValue('te_aip_ev_play_a_rank')|0] target_rank=[SCOPE.ScriptValue('te_aip_ev_play_b_rank')|0] target_id=[SCOPE.ScriptValue('te_aip_ev_play_b_id')|0]"
	}
}
on_diplo_play_war_start = {
	on_actions = { te_aip_war_started }
}
te_aip_war_started = {
	trigger = { has_global_variable = te_aip_on }
	effect = {
		initiator ?= { te_aip_count = { N = war } }
	}
}

# Root = the building.
on_building_built = {
	on_actions = { te_aip_building_built }
}
te_aip_building_built = {
	trigger = { has_global_variable = te_aip_on }
	effect = { te_aip_built_event = { WHAT = built } }
}
on_building_expanded = {
	on_actions = { te_aip_building_expanded }
}
te_aip_building_expanded = {
	trigger = { has_global_variable = te_aip_on }
	effect = { te_aip_built_event = { WHAT = expanded } }
}
on_production_method_changed = {
	on_actions = { te_aip_method_changed }
}
te_aip_method_changed = {
	trigger = { has_global_variable = te_aip_on }
	effect = {
		owner ?= { te_aip_count = { N = pm } }
	}
}

# Root = the institution.
on_investment_increased = {
	on_actions = { te_aip_investment_increased }
}
te_aip_investment_increased = {
	trigger = { has_global_variable = te_aip_on }
	effect = {
		owner ?= { te_aip_count = { N = inst_up } }
	}
}
on_investment_decreased = {
	on_actions = { te_aip_investment_decreased }
}
te_aip_investment_decreased = {
	trigger = { has_global_variable = te_aip_on }
	effect = {
		owner ?= { te_aip_count = { N = inst_down } }
	}
}

# Root = the colony's state.
on_colony_created = {
	on_actions = { te_aip_colony_created }
}
te_aip_colony_created = {
	trigger = { has_global_variable = te_aip_on }
	effect = {
		owner ?= { te_aip_count = { N = colony } }
	}
}
"""

def pa_lines() -> list[tuple[str, list[Field]]]:
    """Version 7's two Private Actors lines (keyed): Z1, the country's firms by goal and condition, read at the
    report; Z2, the ledger's lines since the last report, by tier (te_aip_pa_ledger's counters)."""
    def firms(key: str, test: str = "") -> Field:
        limit = "has_variable = te_pa_init" + (f" {test}" if test else "")
        return Field(key, f"\tvalue = 0\n\tevery_company = {{\n\t\tlimit = {{ {limit} }}\n\t\tadd = 1\n\t}}")

    goals = (
        [firms("pa_firms"), firms("pa_unturned", "var:te_pa_turns ?= 0")]
        + [firms(f"pa_g_{goal}", f"var:te_pa_goal ?= {code}") for code, goal in enumerate(PA_GOALS, 1)]
        + [firms("pa_g_none", "var:te_pa_goal ?= 0")]
        + [firms(f"pa_c_{name}", f"var:te_pa_cond ?= {value}") for name, value in PA_CONDITIONS]
        + [firms("pa_surv80", f"has_variable = te_pa_p_survival var:te_pa_p_survival > {PA_SURVIVAL_LINE}")]
    )
    moves = [variable(f"n_pa_{name}", f"te_aip_n_pa_{name}") for name in PA_COUNTERS]

    def actors(key: str, test: str = "") -> Field:
        limit = "has_variable = te_pa_init te_pa_is_ma = yes" + (f" {test}" if test else "")
        return Field(key, f"\tvalue = 0\n\tevery_political_movement = {{\n\t\tlimit = {{ {limit} }}\n\t\tadd = 1\n\t}}")

    # Z3, the movement host (the actor chassis S4): the country's movement actors, those awaiting their first turn, by
    # condition, their dues a year at today's rate, and the host's lines since the last report.
    hosted = (
        [actors("pa_ma_actors"), actors("pa_ma_unturned", "var:te_pa_turns ?= 0")]
        + [actors(f"pa_ma_c_{name}", f"var:te_pa_cond ?= {value}") for name, value in PA_MA_CONDITIONS]
        + [Field("pa_ma_dues", "\tvalue = 0\n\tevery_political_movement = {\n\t\tlimit = { has_variable = te_pa_init "
                 "te_pa_is_ma = yes }\n\t\tadd = te_pa_ma_dues_year\n\t}")]
        + [variable(f"n_ma_{name}", f"te_aip_n_pa_ma_{name}") for name in PA_MA_COUNTERS]
    )
    # Z4, the organizations (the organizations design § 21.21, slice A1a): the country's organizations (movement actors
    # of a built type with a stage), by stage, by archetype, by militancy's band, and those in their movement's uprising.
    def orgs(key: str, test: str = "") -> Field:
        limit = "has_variable = te_pa_init te_pa_is_ma = yes has_variable = te_pa_stage" + (f" {test}" if test else "")
        return Field(key, f"\tvalue = 0\n\tevery_political_movement = {{\n\t\tlimit = {{ {limit} }}\n\t\tadd = 1\n\t}}")

    organized = (
        [orgs("pa_org_n")]
        + [orgs(f"pa_org_s{n}", f"var:te_pa_stage ?= {n}") for n in range(1, 5)]
        + [orgs(f"pa_org_a{n}", f"te_pa_gen_org_arch = {n}") for n in range(1, 5)]
        + [orgs(f"pa_org_m{lo}", f"te_pa_v_mil >= {lo} te_pa_v_mil < {hi}") for lo, hi in PA_ORG_MIL_BANDS]
        + [orgs("pa_org_cw", "var:te_pa_org_cw ?= 1")]
        + [variable(f"n_org_{name}", f"te_aip_n_pa_org_{name}") for name in PA_ORG_STAGE_COUNTERS]
    )
    # Z5, the state's answers (slice A1b): its actions against its organizations, their requests granted, a verdict and
    # an answer to terms, since the last report (a line of its own: Z4 with them ran past the probe's 1,500 characters).
    answered = [variable(f"n_org_{name}", f"te_aip_n_pa_org_{name}") for name in PA_ORG_ANSWER_COUNTERS]
    # Z6 (slice A2b): an organization's petitions and those granted, the talks opened, Call Off the Strike, Sabotage and
    # Assassinate, since the last report.
    petitioned = [variable(f"n_org_{name}", f"te_aip_n_pa_org_{name}") for name in PA_ORG_A2B_COUNTERS]
    # Z7 (slice B1): the Vanguard or paramilitary's verbs, the Union's Street Fight, the attempts on the head of state
    # or the heir, and the March's answers, since the last report.
    marched = [variable(f"n_org_{name}", f"te_aip_n_pa_org_{name}") for name in PA_ORG_B1_COUNTERS]
    # Z8 (slice C): the National organization's Disobedience, Parallel Administration and the Boycott and Sabotage of a
    # concession, and a Sweep's end of a Parallel Administration, since the last report.
    national = [variable(f"n_org_{name}", f"te_aip_n_pa_org_{name}") for name in PA_ORG_C_COUNTERS]
    # Z9 (slice B2): the attack on civilians, Protect, and the window's verdict (let be or answered), since the last
    # report.
    civilian = [variable(f"n_org_{name}", f"te_aip_n_pa_org_{name}") for name in PA_ORG_B2_COUNTERS]
    return [("Z1", goals), ("Z2", moves), ("Z3", hosted), ("Z4", organized), ("Z5", answered), ("Z6", petitioned),
            ("Z7", marched), ("Z8", national), ("Z9", civilian)]


def pa_values() -> str:
    """Version 7's script values: the two lines' fields, the ledger's table and what the E lines print."""
    parts = ["\n# --- version 7: Private Actors (PA_LINES), the country's firms and what they did, by tier ---\n"]
    for _, fields in pa_lines():
        parts.extend(field.script_value() for field in fields)
    parts.append("# The ledger line being counted (te_aip_pa_ledger), and its tier (PA_TIERS, 1-based; 0 for a code PA_LEDGER\n"
                 "# lacks). The chain is PA_LEDGER's runs of codes with one tier.\n")
    parts.append(variable("pa_verb_now", "te_aip_pa_verb").script_value())
    parts.append(variable("pa_tier_now", "te_aip_pa_tier").script_value())
    chain = ["\tvalue = 0"]
    for i, (first, last, tier) in enumerate(pa_tier_ranges()):
        word = "if" if i == 0 else "else_if"
        test = (f"te_aip_pa_verb_now = {first}" if first == last
                else f"te_aip_pa_verb_now >= {first} te_aip_pa_verb_now <= {last}")
        chain.append(f"\t{word} = {{ limit = {{ {test} }} value = {tier} }}")
    parts.append(Field("pa_tier_of", "\n".join(chain)).script_value())
    parts.append("# What an E line prints, from the country variables te_aip_pa_ledger sets (a script value in a debug_log line\n"
                 "# can't see a saved scope).\n")
    parts.append(variable("pa_ev_kind", "te_aip_pa_kind").script_value())
    parts.append(variable("pa_ev_why", "te_aip_pa_why").script_value())
    parts.append(variable("pa_ev_goal", "te_aip_pa_goal").script_value())
    return "".join(parts)


def pa_effects() -> str:
    """Version 7's effects: the counter, the report's lines and the ledger's hook (te_aip_pa_ledger)."""
    answer, state, declared = (PA_TIERS.index(name) + 1 for name in ("answer", "state", "declared"))
    out = [
        "\n# --- version 7: Private Actors (gen_ai_probe.py, PA_LEDGER) ---\n\n"
        "# One more of a Private Actors counter (te_aip_count's pattern, under names of their own, so the N lines keep\n"
        "# theirs).\n"
        "te_aip_pa_count = {\n"
        "\tif = {\n"
        "\t\tlimit = { NOT = { has_variable = te_aip_n_pa_$N$ } }\n"
        "\t\tset_variable = { name = te_aip_n_pa_$N$ value = 0 }\n"
        "\t}\n"
        "\tchange_variable = { name = te_aip_n_pa_$N$ add = 1 }\n"
        "}\n\n"
        "# The country's Private Actors lines, at its report with the rule on (te_aip_snapshot); then their counters\n"
        "# start again.\n"
        "te_aip_pa_snapshot = {\n"
    ]
    for name, fields in pa_lines():
        out.append(f'\tdebug_log = "TE_AIP S {name} {LINE_HEAD} ' + " ".join(f.accessor() for f in fields) + '"\n')
    for name in PA_COUNTERS + [f"ma_{name}" for name in PA_MA_COUNTERS] + [f"org_{name}" for name in PA_ORG_COUNTERS]:
        out.append(f"\tset_variable = {{ name = te_aip_n_pa_{name} value = 0 }}\n")
    out.append("}\n\n")
    count = []
    for i, name in enumerate(PA_TIERS, 1):
        word = "if" if i == 1 else "else_if"
        count.append(f"\t{word} = {{ limit = {{ te_aip_pa_tier_now = {i} }} te_aip_pa_count = {{ N = {name} }} }}\n")
    count.append("\telse = { te_aip_pa_count = { N = unknown } }\n")
    by_code = [("ma", name, code) for name, code in PA_MA_COUNTERS.items()]
    by_code += [("org", name, code) for name, code in PA_ORG_COUNTERS.items()]
    for i, (prefix, name, code) in enumerate(by_code):
        word = "if" if i == 0 else "else_if"
        count.append(f"\t{word} = {{ limit = {{ te_aip_pa_verb_now = {code} }} te_aip_pa_count = {{ N = {prefix}_{name} }} }}\n")
    out.append(
        "# A Private Actors ledger line, counted for the country whose ledger it goes in (country scope; scope:te_pa_l_actor\n"
        "# the firm). Called from the ledger's one writer, te_pa_ledger_add (te_pa_ledger_effects.txt), behind the probe's\n"
        "# latch. VERB the line's code (PA_LEDGER gives its tier), KNOWN 0 for a secret line.\n"
        "# A declaration (30) logs a pa_declare line with the move's kind (te_pa_move_kind, set just before) and the firm's\n"
        "# goal, and keeps the kind and the firm, because its answer's line (31-33) comes after the frame has cleared the\n"
        "# move (te_pa_move_close). So an answer for that firm with no move under way answers it (a pa_answer line: the\n"
        "# end, the kind, the firm's te_pa_move_why, 1 for the posture's default), and any other answer is the state's own\n"
        "# act (a charter granted unasked, te_pa_sa_charter), counted with the state's actions (a pa_state line, as each\n"
        "# of those logs). Only a firm's line is held or compared as a move's (the actor chassis S4: a movement actor\n"
        "# declares no move until S5, and comparing a movement with a company logs a script error; nor a container\n"
        "# actor's, Private Actors Phase 1), so each test of the line's author reads its kind first.\n"
        "te_aip_pa_ledger = {\n"
        "\tte_aip_ensure_id = yes\n"
        "\tset_variable = { name = te_aip_pa_verb value = $VERB$ }\n"
        "\tset_variable = { name = te_aip_pa_known value = $KNOWN$ }\n"
        "\tte_aip_pa_ledger_count = yes\n"
        "}\n\n"
        "# te_aip_pa_ledger's count, by te_aip_pa_verb and te_aip_pa_known. It takes no parameter, so the engine reads it\n"
        "# once at load rather than once a call of the ledger's.\n"
        "te_aip_pa_ledger_count = {\n"
        "\tset_variable = { name = te_aip_pa_tier value = te_aip_pa_tier_of }\n"
        "\tif = {\n"
        f"\t\tlimit = {{ te_aip_pa_tier_now = {answer} }}\n"
        "\t\tif = {\n"
        "\t\t\tlimit = {\n"
        "\t\t\t\thas_variable = te_aip_pa_kind\n"
        "\t\t\t\thas_variable = te_aip_pa_mv_firm\n"
        "\t\t\t\tNOT = { has_variable = te_pa_move_firm }\n"
        "\t\t\t\texists = scope:te_pa_l_actor\n"
        "\t\t\t\tscope:te_pa_l_actor = { te_pa_is_ma = no te_pa_is_ca = no }\n"
        "\t\t\t\tscope:te_pa_l_actor = var:te_aip_pa_mv_firm\n"
        "\t\t\t}\n"
        "\t\t\tset_variable = { name = te_aip_pa_why value = 0 }\n"
        "\t\t\tif = {\n"
        "\t\t\t\tlimit = { scope:te_pa_l_actor = { has_variable = te_pa_move_why } }\n"
        "\t\t\t\tset_variable = { name = te_aip_pa_why value = scope:te_pa_l_actor.var:te_pa_move_why }\n"
        "\t\t\t}\n"
        f"\t\t\tdebug_log = \"TE_AIP E pa_answer {LINE_HEAD} verb=[THIS.ScriptValue('te_aip_pa_verb_now')|0] "
        "kind=[THIS.ScriptValue('te_aip_pa_ev_kind')|0] why=[THIS.ScriptValue('te_aip_pa_ev_why')|0]\"\n"
        "\t\t\tremove_variable = te_aip_pa_kind\n"
        "\t\t\tremove_variable = te_aip_pa_mv_firm\n"
        "\t\t\tremove_variable = te_aip_pa_why\n"
        "\t\t}\n"
        "\t\telse = {\n"
        f"\t\t\tset_variable = {{ name = te_aip_pa_tier value = {state} }}\n"
        "\t\t}\n"
        "\t}\n"
        "\tif = {\n"
        f"\t\tlimit = {{ te_aip_pa_tier_now = {declared} }}\n"
        "\t\tset_variable = { name = te_aip_pa_kind value = 0 }\n"
        "\t\tif = {\n"
        "\t\t\tlimit = { has_variable = te_pa_move_kind }\n"
        "\t\t\tset_variable = { name = te_aip_pa_kind value = var:te_pa_move_kind }\n"
        "\t\t}\n"
        "\t\tif = {\n"
        "\t\t\tlimit = { has_variable = te_aip_pa_mv_firm }\n"
        "\t\t\tremove_variable = te_aip_pa_mv_firm\n"
        "\t\t}\n"
        "\t\tset_variable = { name = te_aip_pa_goal value = 0 }\n"
        "\t\tif = {\n"
        "\t\t\tlimit = {\n"
        "\t\t\t\texists = scope:te_pa_l_actor\n"
        "\t\t\t\tscope:te_pa_l_actor = { te_pa_is_ma = no te_pa_is_ca = no }\n"
        "\t\t\t}\n"
        "\t\t\tset_variable = { name = te_aip_pa_mv_firm value = scope:te_pa_l_actor }\n"
        "\t\t\tif = {\n"
        "\t\t\t\tlimit = { scope:te_pa_l_actor = { has_variable = te_pa_goal } }\n"
        "\t\t\t\tset_variable = { name = te_aip_pa_goal value = scope:te_pa_l_actor.var:te_pa_goal }\n"
        "\t\t\t}\n"
        "\t\t}\n"
        f"\t\tdebug_log = \"TE_AIP E pa_declare {LINE_HEAD} kind=[THIS.ScriptValue('te_aip_pa_ev_kind')|0] "
        "goal=[THIS.ScriptValue('te_aip_pa_ev_goal')|0]\"\n"
        "\t\tremove_variable = te_aip_pa_goal\n"
        "\t}\n"
        "\telse_if = {\n"
        f"\t\tlimit = {{ te_aip_pa_tier_now = {state} }}\n"
        f"\t\tdebug_log = \"TE_AIP E pa_state {LINE_HEAD} verb=[THIS.ScriptValue('te_aip_pa_verb_now')|0]\"\n"
        "\t}\n"
    )
    out.extend(count)
    out.append(
        "\tif = {\n"
        "\t\tlimit = { var:te_aip_pa_known ?= 0 }\n"
        "\t\tte_aip_pa_count = { N = secret }\n"
        "\t}\n"
        "\tremove_variable = te_aip_pa_known\n"
        "\tremove_variable = te_aip_pa_verb\n"
        "\tremove_variable = te_aip_pa_tier\n"
        "}\n"
    )
    return "".join(out)


EVENTS = HEADER + """#
#   event te_debug_ai_probe.1    arm the probe in a game someone is playing (a save loaded with `observe` after it)
#   event te_debug_ai_probe.2    disarm it, and keep it from arming itself again in this game
#
# Hidden and console-only: nothing in the mod fires these.
namespace = te_debug_ai_probe

te_debug_ai_probe.1 = { # REVIEWED 2026-11-15: console-only (`event te_debug_ai_probe.1`); never fired by script on purpose
	type = country_event
	hidden = yes
	immediate = {
		te_aip_arm = yes
	}
}

te_debug_ai_probe.2 = { # REVIEWED 2026-11-15: console-only (`event te_debug_ai_probe.2`); never fired by script on purpose
	type = country_event
	hidden = yes
	immediate = {
		te_aip_disarm = yes
	}
}
"""


def render_key(cat: dict) -> str:
    key = {
        "version": VERSION,
        "note": "Generated by scripts/generators/gen_ai_probe.py. An indexed field is 1-based into its list; 0 is none.",
        "ranks": RANKS,
        "country_types": COUNTRY_TYPES,
        "strategies": STRATEGIES,
        "law_groups": cat["law_groups"],
        "laws": cat["laws"],
        "all_laws": cat["all_laws"],
        "all_techs": cat["all_techs"],
        "tech_cells": {cell: len(names) for cell, names in cat["tech_cells"].items()},
        "unit_tier": cat["unit_tier"],
        "institutions": cat["institutions"],
        "building_groups": cat["building_groups"],
        "building_types": cat["building_types"],
        "counters": COUNTERS,
        "positional_groups": list(POSITIONAL),
        "lines": {name: [field.key for field in part] for name, part in snapshot_lines(cat)},
        "data_functions": [key for _, key, _ in DATA_FUNCTIONS],
        # Version 2.
        "lines_added": LINES_ADDED,
        "level_names": LEVEL_NAMES,
        "level_fields": LEVEL_FIELDS,
        "law_end_how": LAW_END_HOW,
        "play_types": cat["play_types"],
        "tech_flags": {"h_" + tech.replace("-", "_"): tech for tech in cat["tech_flags"] + cat.get("tech_flags_4", [])},
        # Each R field's unit types; for a field of one type, its group, tier and unlocking technologies.
        "unit_line": {field: members for field, members in cat["unit_line"]},
        "unit_info": {field: cat["unit_types"][members[0]] for field, members in cat["unit_line"]
                      if len(members) == 1},
        "world_fields": WORLD_FIELDS,
        # Version 3: the C2 line's bank_phase names (1-based), and how a log's snapshots are spaced: version 3
        # reports each country once a calendar year, versions 1 and 2 every twelve of its 30-day pulses.
        "bank_phases": BANK_PHASES,
        "calendar_schedule_from": 3,
        # Each T field's technologies, so that the files can be rebuilt from the key alone (catalog_from_key).
        "tech_cell_names": cat["tech_cells"],
        # The O2 line's Construction Sector fields: each cs_pm_* field's methods, and the staffing the *80 fields
        # test below (vanilla's PRODUCTION_BUILDING_LOW_EMPLOYMENT_THRESHOLD).
        "construction_methods": {name: methods for name, methods in cat["construction_methods"]},
        "ai_expansion_staffing": AI_EXPANSION_STAFFING,
        # Version 4: the technologies of the H2 line (tech_flags names them all, H1's and H2's); the street
        # lighting methods each P1 field counts; the W line's game rules, each field's settings (1-based); the
        # version each data function was added in; the construction queue's kinds; the settings under which rt_*
        # reads 0 by design.
        "tech_flags_4": cat.get("tech_flags_4", []),
        "street_lights": {name: methods for name, methods in cat.get("street_lights", [])},
        "rules": {name: {"rule": rule, "settings": settings} for name, rule, settings in RULES},
        "data_functions_added": DATA_FUNCTIONS_ADDED,
        "queue_kinds": {name: limit for name, limit in QUEUE_KINDS},
        "retooling_waived": RETOOLING_WAIVED,
        # Version 6: the fields a version took off the end of a positional line, which an older log still prints.
        "retired_tail": RETIRED_TAIL,
        # Version 7: Private Actors' lines (keyed, printed only with its rule on, so not under `lines`), the codes
        # their fields count, and every ledger code's tier and what its line says.
        "pa_from": 7,
        "pa_lines": {name: [field.key for field in fields] for name, fields in pa_lines()},
        "pa_goals": PA_GOALS,
        "pa_conditions": dict(PA_CONDITIONS),
        "pa_ma_conditions": dict(PA_MA_CONDITIONS),
        "pa_ma_counters": PA_MA_COUNTERS,
        "pa_org_counters": PA_ORG_COUNTERS,
        "pa_survival_line": PA_SURVIVAL_LINE,
        "pa_kinds": PA_KINDS,
        "pa_tiers": PA_TIERS,
        "pa_counters": PA_COUNTERS,
        "pa_ends": PA_ENDS,
        "pa_default_why": PA_DEFAULT_WHY,
        "pa_ledger": {str(code): list(entry) for code, entry in sorted(PA_LEDGER.items())},
    }
    return json.dumps(key, indent=1) + "\n"


def plan_outputs(mod_state) -> dict[str, tuple[str, bool]]:
    """{relative path: (text, with BOM)}."""
    return render_outputs(catalog(mod_state))


def catalog_from_key(key: dict) -> dict:
    """The catalog a key was written from: what render_outputs needs, so a test can hold the committed files to
    this generator without holding them to the mod's laws and technologies of the day (the probe's catalog is
    frozen at its last run, and a law added since only goes unread)."""
    return {
        "law_groups": key["law_groups"],
        "laws": key["laws"],
        "all_laws": key["all_laws"],
        "tech_cells": key["tech_cell_names"],
        "all_techs": key["all_techs"],
        "unit_tier": key["unit_tier"],
        "building_groups": key["building_groups"],
        "building_types": key["building_types"],
        "institutions": key["institutions"],
        "unit_line": [(name, members) for name, members in key["unit_line"].items()],
        "unit_types": {key["unit_line"][name][0]: info for name, info in key["unit_info"].items()},
        "tech_flags": [t for t in key["tech_flags"].values() if t not in key.get("tech_flags_4", [])],
        "play_types": key["play_types"],
        "construction_methods": [(name, methods) for name, methods in key["construction_methods"].items()],
        "tech_flags_4": key.get("tech_flags_4", []),
        "street_lights": [(name, methods) for name, methods in key.get("street_lights", {}).items()],
    }


def render_outputs(cat: dict) -> dict[str, tuple[str, bool]]:
    return {
        VALUES_FILE: (render_values(cat) + EVENT_VALUES + pa_values(), True),
        EFFECTS_FILE: (render_effects(cat), True),
        ON_ACTIONS_FILE: (ON_ACTIONS, True),
        EVENTS_FILE: (EVENTS, True),
        KEY_FILE: (render_key(cat), False),
    }


def regenerate(mod_state=None, *, root: Path = ROOT, dry_run: bool = False) -> dict:
    """Write each file whose content changed; a script file gets exactly one UTF-8 BOM."""
    if mod_state is None:
        mod_state = load_state(root)
    check_rules(root)
    changed = []
    for relative, (text, bom) in plan_outputs(mod_state).items():
        target = root / relative
        expected = text.encode("utf-8-sig" if bom else "utf-8")
        if not target.exists() or target.read_bytes() != expected:
            changed.append(relative)
            if not dry_run:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(expected)
    return {"changed": bool(changed), "changed_files": changed}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 if a file would change")
    args = parser.parse_args()
    result = regenerate(dry_run=args.check)
    for name in result["changed_files"]:
        print(("stale: " if args.check else "wrote: ") + name)
    if not result["changed_files"]:
        print("up to date")
    return 1 if args.check and result["changed"] else 0


if __name__ == "__main__":
    sys.exit(main())
