# Private Actors: one chassis for firms and movement actors

**Status:** design, 2026-12-01. Nothing is built. The owner chose the approach on 2026-12-01 (§ 2); the coordinator's nine decisions are written up in § 7 and tested against the code there, and § 12 lists where the code said otherwise.
**Builds on:** `docs/systems/mod_systems/private_actors.md` (the system as built, cited "§ <Name>"), the second pass's design `docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md` (cited "second pass § N"; its § 6.1 wrote Funds "for later actors") and the first spec's § 15, "The host is abstract" (`docs/superpowers/specs/2026-11-28-actors-firms-design.md`).
**Evidence:** a measured inventory of every Private Actors definition by what ties it to a company (§ 4), the scope probe run in game on 2026-12-01 (§ 5), and the movement probes of the same day (§ 6). The inventory's scripts live outside the repository (the wave's scratch folder); S1 commits its classifier as a test (§ 7.7), and every figure quoted here was re-run on `main` at `f752426f7`.
**Marks:** **owner** = the owner said it or approved it in so many words; **coordinator** = a decision of the coordinator's brief; **mine** = the designer's call, listed in § 14.

## 1. Why

The second pass and the third left the firms' chassis stable: a record on each company, a yearly turn, three currencies, Favor, holdings bought under a ceiling, declared moves, the state's actions, a ledger, a tab and a window. The next actor is Organized Labor, hosted on a vanilla political movement. The owner, 2026-12-01, on why:

> I think I mostly want them as a counterweight to firms and as an example of the political movement actor type, which we can extend later (the militancy ladder is important to do eventually).

On how many:

> I think this is probably good anyway. Much more so than with firms, labor has some degree of solidarity, and more actors for the sake of it just increases compute cost and headache for the player. I think a single labor actor is fine, probably.

So this document is not about labor. It makes the chassis serve a second kind of actor, a **movement actor**, whose record lives on a political movement, so that Organized Labor (S5, its own design) and later movement types and the militancy ladder are content on one chassis rather than a second one.

## 2. Approaches considered

- **A. Labor as pressure, with no actor.** A labor-pressure number per state or country that feeds the firms' Labor Peace and the Workforce chain, moved by vanilla's movement and the Trade Unions. Cheapest (a few values, no turns, no record), but it is not a counterweight that acts, and it is no example of the movement actor type: the militancy ladder would start from nothing.
- **B. A thin second chassis.** A separate movement module with its own turn, currencies, ledger and rows, copying the parts of the firms' chassis labor needs. Labor sooner. But the modules a movement would use hold 412 scripted effects (§ 4), against 577 left under the load ceiling, so a copy must be thin; it would then lack what the firms' second and third passes built (Funds as own money, strength under a ceiling, Favor, the petition box, the window) and drift from their balance work, and every later fix would be made twice.
- **C. Generalize the chassis** (this design). Slower to labor, since the chassis is reworked first, slice by slice, with firms held unchanged.

The owner, 2026-12-01:

> I actually lean towards C - I think the stabilization isn't wasted, as we can build temporary probes to confirm the old and new triggers, effects, etc. are the same, and all the balance and feature work is still useful. I am not that interested in labor in-and-of itself. I'd rather get to a state with labor and other political actors implemented in a good, fleshed out way sooner, even if it delays labor by itself.

And, on going ahead: "your plan for C makes sense to me - can you run it through Opus subagents, assuming the inventory by the current agent doesn't turn up any major surprise? If it does, we can discuss first." Nothing in § 12 changes the approach; each item there refines how a decision is carried out.

## 3. Goals, non-goals, anti-goals

**Goals.**

1. One chassis: a shared definition runs with either kind of actor as THIS, and reaches the actor's country through `owner`.
2. A movement actor's record lives on its movement while the movement lives, and outlasts it: kept on the country, given back when a movement of the type forms again, carried to a civil war's winner.
3. Firms do not change, and each slice proves it (§ 7.7).
4. A silent zero cannot pass: a committed test fails when a movement actor's path reaches anything bound to a company, and in-game self-checks read a movement actor's income, health and temperament as non-zero (§ 7.7).
5. Room for Organized Labor (S5) and for later movement types and the militancy ladder without another change to the chassis (§ 10).
6. Few scripted effects: through S4, at most 20 (§ 9).

**Non-goals.** No militancy. No movement type hosted for play beyond what S5 brings (S4 hosts types only in a debug build). No rebalance of firms, and no new firm feature. No labor content: goals, holdings, verbs and numbers are S5's design. Nothing a player sees changes through S4.

**Anti-goals.**

- A second copy of a firm's module for movements.
- A change in what a firm does, in any slice.
- A mechanic that targets a culture or a religion. The owner, 2026-12-01: general tools are fine "as long as the mechanics are general and there aren't any actions that are too extreme"; no mechanic picks a culture or a religion as its target. The hosted types leave out the cultural and religious movements, as the firms' movement money already does (`private_actors_config.MOVEMENT_MONEY_EXCLUDED`), and a test holds the list to it (§ 7.4).

## 4. What is true today (check each against the files)

The inventory classified all 4,480 Private Actors definitions (869 scripted effects, 695 triggers, 2,766 values, 87 custom loc entries, 40 scripted GUIs, 13 events, 10 on-action entries) by the first of: **direct** (uses in the company's own scope an engine token the docs support for a company and not for a political movement, or names a company type, a building type or a per-type generated name, or reads the company-type index), **walker** (walks or picks among companies), **transitive** (calls something bound), **loc/GUI** (neutral in script, but its text or a GUI read of it names a firm), **neutral**. Re-run at `f752426f7`, the figures are those of `394f46380`:

| | neutral | loc/GUI | transitive | walker | direct |
|---|---:|---:|---:|---:|---:|
| all 4,480 definitions | 3,221 | 84 | 479 | 116 | 580 |
| the 869 scripted effects | 416 | 45 | 282 | 73 | 53 |
| hand-written effects, triggers and values (3,082) | 2,447 | 54 | 430 | 110 | 41 |

What the design rests on:

- **The modules a movement actor would plausibly use** (record and turn, goals, currencies, strength, the ledger, tab and window, declared moves, the state's actions, politics, Favor, the rule) hold 412 scripted effects: 212 neutral, 109 transitive, 49 walkers, 29 loc/GUI, 13 direct. The firm's own (market power, the trust, technology, the workforce, relief, abroad and protection and rights, rivals) hold 382.
- **Engine tokens that bind to a company are few**: `prosperity`, `weekly_prosperity_change`, `executive`, `company_is_prosperous`, `company_prosperity`, `company_owned_levels`, `company_has_monopoly`, and in generated code `company_has_building_type_monopoly`, `add_company_monopoly`, `is_company_type`. The 41 hand-written direct definitions read them or the company-type index (`te_pa_g_type` and its six copies on states), and 539 generated definitions are keyed on company or building type.
- **Transitive binding has one main hub**: the Funds rate, `te_pa_funds_year` → `te_pa_funds_prosperity_factor` → `te_pa_prosperity` (`value = prosperity`, `te_pa_core_values.txt`), reached by 295 transitive definitions. Among the shared modules' transitive definitions it is reached through the row's Funds bar (`te_pa_row_sync` → `te_pa_funds_fill_value` → `te_pa_funds_cap`), the room under the cap, campaign money's price (`te_pa_cm_cost_full_value`), welfare's price and Favor's prices. The other roots the shared modules hang on are the executive's reads in `te_pa_sa_cost` and `te_pa_cm_pick`, and walkers (`te_pa_press_total_value`, `te_pa_pt_count_against`, `te_pa_pt_close`, `te_pa_rv_clear` through `te_pa_strength_drop` → `te_pa_rv_drop`).
- **Iteration**: 402 sites in 119 definitions (`every_company` 189, `ordered_company` 117, `any_company` 80, `random_company` 7, nine walks of the lists `te_pa_cartels` and `te_pa_presses`), 255 of them in the two generated law-tooltip effects. In the shared modules: 99 sites in 74 definitions (§ 7.3).
- **Stored references**: 41 variables, 4 lists and 106 saved scopes hold a company; none is typed in script, so each can hold a movement. The type is assumed only where the GUI and loc read a company's things.
- **The GUI reads the company for identity only**: `GetCompany` 50 times in `gui/te_pa_widgets.gui`, 10 in `gui/te_state_panel_widgets.gui`, once in `gui/00_te_alert_clicks.gui`, through 24 variables (`te_pa_r_firm` 20 times). Every other figure comes from the row container's own variables. Loc reads a company in 101 keys (`sCompany('te_pa_mv_firm')` 45 times, `sCompany('te_pa_note_firm')` 30) and says "firm" or "company" in 576.
- **Data binding**: 24 company-scope variables are written only by bound definitions (the assessment's `te_pa_g_*`, `te_pa_exec`), and 58 neutral definitions read them, 22 of them politics' law-stance values and 21 the turn's sector triggers. From a movement they read unset, so 0.
- **Timed variables**: four `set_variable … days =` in the system. One sits on an actor: `te_pa_case_press_fresh` (one day, `te_pa_case_begin`, the firm sued). `te_pa_press_base` (one day) sits on the country; `te_pa_st_seat` and `te_pa_st_lab` (`te_pa_cn_mark_days`) on states.
- **The movement type already has numbers and money**: the generated `te_pa_gen_mv_n` numbers every movement type by key from 1 (labor is 21) and is not part of `te_pa_gen_version` (the generator's comment: a renumbering "costs a ledger line its movement's name and lapses nothing"). The firms' campaign money for and against a movement is a signed country modifier per type (`te_pa_mvmoney_<type>`, through `te_pa_gen_mvm_*` and `te_pa_gen_cmv_*`, the country variables `te_pa_mvt_<type key>`), and 8 hand-written definitions already run in a movement's scope (`te_pa_mv_mood_value`, `te_pa_mv_backfires` and their kin in `te_pa_campaign_*`).
- **Names already taken**: `te_pa_mv_` is the firms' movement money and the declared move's saved scopes (`scope:te_pa_mv_firm`, `te_pa_mv_target`, `te_pa_mv_case_*`). This design uses `te_pa_ma_` for the movement actor ("movement actor"), `te_pa_kind` for the record's kind and `te_pa_mam_` for the mirror (§ 7.4); none is in use.
- **The budget**: `scripts/analysis/scripted_effect_budget.py` at `f752426f7`: 5,729 scripted effects of a budget of 6,306, 577 to spare (vanilla 1.15.3 has 1,383, the QA harness 32 and a setup each, and 450 are left for a player's other mods).

## 5. Scope probe results (2026-12-01)

Run in game on 2026-12-01 (session `20261201T195908Z`: Britain on a fresh 1836 fixture, vanilla 1.15.3, the mod at `f752426f7`, the Private Actors rule at its default, off). A setup stamped the country's best-supported movement that is not insurrectionary, wrote a minimal record on it by hand (`te_pa_init`, Funds 1,000, Connections 50, Standing 50, posture 0, a press of 40, Grievance 0.5, goal 4 scoring 30), and ran with the movement as THIS and the country as `scope:te_pa_home`:

- eleven effects the inventory classes neutral: `te_pa_conn_set`, `te_pa_stand_set`, `te_pa_favor_set`, `te_pa_spend_funds`, `te_pa_strength_step = { H = press }`, `te_pa_goal_chance_roll`, `te_pa_griev_fade_year`, `te_pa_set_posture` (a ledger line whose actor is the movement), `te_pa_row_make` (a row whose `te_pa_r_firm` is the movement), `te_pa_move_nominate` (the country's candidate is the movement), `te_pa_tally_year`;
- five triggers: `te_pa_move_open` (through `owner`), `te_pa_fv_affords`, `te_pa_press_allowed`, `te_pa_cm_allowed`, `te_pa_gen_ver_stale`.

**Result 1: the shared effects run, write and read correctly from a movement.** Every figure was the expected one (Connections 60 with 10 tallied as events, Standing 55, Favor 10, Funds 847.8 after a spend of 100 and the press's upkeep of 52.16, the press's ceiling 50 and price 285.6, the chance 3.0, Grievance 0.475, posture 1, one ledger line, one row, the candidate a movement of kind 3, every trigger true), and **neither `error.log` nor `debug.log` gained a line**.

**Result 2: the firm-only hub fails silently from a movement.** Read in the movement's scope, `te_pa_funds_year` was 0.00, `te_pa_prosperity` 0.00, `te_pa_funds_prosperity_factor` 0.500 (its floor, prosperity having read 0) and `te_pa_v_bold` 0.00, and the engine logged no scope error for `prosperity` in a political movement's scope. So a movement actor run through an unconverted hub gets a Funds rate of 0 and a temperament of 0 quietly, and **the error log cannot find an unconverted read**: the reach test and the in-game checks of § 7.7 are what find it.

**A side finding that shapes every in-game check here**: adding a setup to the running game (`add-setup`) froze its window for about five and a half minutes while it reloaded every scripted effect, against the 70 to 90 seconds the `game-qa` skill gives. Every check below gives all its setups at `start`.

Not probed: persistence (the mirror and re-attaching), the GUI's identity reads of a movement's row and ledger line, and a movement actor taking a real turn. S2, S3 and S4 probe each (§ 8).

## 6. What a movement has and lacks

Each fact is marked **read in game** (with the run), **engine docs** (1.15.3's dump, or the committed `docs/engine/*_summary.txt`), **vanilla files** (`~/src/vic3`, 1.15.3) or **unread**, with what settles an unread one. Movement probes: run `20261201T100601Z` (Britain, 1836) and the AI-only run `20261201T102948Z` to 1900 with its save reloaded (`docs/testing/movements-probe.md`, § Results).

| Fact | Source | Settles it |
|---|---|---|
| `owner` takes a political movement | engine docs; read in game (the scope probe's `te_pa_move_open`) | |
| A movement holds variables (numbers, flags, scope references, lists); a country variable or a global list can hold a movement | read in game (`var_on_movement`, `movement_in_country_var` OK) | |
| Its variables survive a save and reload and decades, and are readable while it disbands (`on_political_movement_disbanded`, the type's `on_disbanded`; `owner` still exists there) | read in game (the 1900 save; all 1,097 disbandings carried their stamp, the oldest 764 months old) | |
| `days =` does **not** expire a variable on a movement | read in game (`timed_var_expires BROKEN`) | |
| One movement of a type per country | read in game (`create_duplicate_allowed BROKEN`, labor too) | |
| A movement's life: median 89 months, a quarter under 13, a quarter over 296; 126 of 1,097 ended inside a year; about 35 formed and 17 disbanded a year in the world | read in game (1836–1900) | |
| A civil war won by the government keeps 465 of 478 of its movements with their variables; one won by the uprising keeps **none** of the original's (0 of 196) | read in game (1836–1900) | |
| When the uprising wins, most of the original's movements leave **without** `on_political_movement_disbanded`: of the 110 in revolutions the uprising won, 77 logged no disbanded line, 32 disbanded before the win and 1 in its month; of the 86 in secessions it won, 49 logged none | read in game: the same run's `TE_MV_LONG` lines, counted on 2026-12-01 for this design | |
| Labor (`movement_labor`) existed in 1 country in 1836 and 48 in 1900; it forms only with the Labor Movement technology, with the Trade Unions not marginal and not under Traditionalism, Industry Banned or Extraction Economy; vanilla gives it no `disband_trigger` | read in game (counts); vanilla files (`00_ideological_movements.txt`) | |
| Script can create a movement of any type whatever its creation trigger; `on_political_movement_formed` fires inside the create; a created movement with no supporters lasts | read in game (`create_*`, `created_survives` OK) | |
| Script can end one through its type's `disband_trigger` on a variable, and the mod can `INJECT` one into vanilla's labor | read in game (`disband_by_*`, `inject_movement_type` OK) | |
| `add_modifier` and `has_modifier` take a political movement (not a company); radicalism and attraction modifiers move activism and support at a monthly pace | engine docs; read in game (`modifier_attaches`, `modifier_moves_*` OK at a month) | |
| The type's own script reads the movement's variables (`additional_radicalism_factors`, `pop_support_weight`) | read in game (`type_*_from_var` OK) | |
| Identity: type (two ways), culture, religion, core ideology, `law_stance`, most desired and top preferred law, influenced interest groups, agitators | read in game (`identity_*` OK) | |
| Support and activism read as values (`this.political_movement_support`, `this.political_movement_radicalism`) | read in game (the long-run probe's `sup` and `act`); vanilla files (`00_victoria_progress_bars.txt`) | |
| Bolster and suppress from script, set and read | read in game (`bolster_from_script` OK) | |
| `ordered_supporting_character` and `ordered_influenced_interest_group` exist | engine docs | Their use as the movement's voice: the S4 self-check `ma_hooks_read` (§ 8) |
| `modifier:<type>` on a movement reads totals | unread (R13 read 0 with the modifier not yet applied) | Not needed by the chassis; S5 if it reads one |
| `any_scope_pop` inside a movement iterates its supporters | unread (R7 read True; what it iterates is unknown) | Not needed by the chassis; S5's seat by support, if it wants one |
| A state-level lever: `state_pop_support_movement_<type>_mult` reads on a state | read in game (R12, the capital) | |
| `on_political_movement_supported_law_cancelled` fires for a script `cancel_enactment` | read in game: **did not** (`law_cancelled_hook BROKEN`) | Not used |
| GUI: `Var('x').GetPoliticalMovement.GetNameNoFormatting` | read in game (the movement probe) | |
| GUI: `PoliticalMovement.GetName`, `GetNameNoFormatting`, `GetTexture`, `FancyTooltip_PoliticalMovement`, `InformationPanelBar.OpenPoliticalMovementPanel` | vanilla files (`gui/interest_group_panel.gui`, `cooltip.gui`, `character_panel.gui` and others) | S3's in-game check, from our widgets |
| GUI: what `GetCompany` and `GetCompany.IsValid` do on a variable that holds a movement (a data error in `gui.log`, or a quiet invalid) | unread | S3's in-game check (§ 8); until then every read is gated by kind |
| Loc: `SCOPE.sPoliticalMovement('<name>').GetName` | vanilla files (`content_2_l_english.yml`, `laws_police.3.d`) | |
| A movement has no state link, no executive, no money pool and no sector: its links are `civil_war`, `culture`, `ig`, `most_desired_law`, `owner`, `religion`, `secession_tag` and `type`; `capital` takes a country, `executive` a company, and `investment_pool` is a country's | engine docs (`docs/engine/event_targets_summary.txt`, `triggers_summary.txt`) | |
| A revolution's winner inherits the loser's country variables, no lists and no modifiers; where both held a variable the **winner's own value is kept**; the rebel starts with no mod variables but what the mod's start hooks give it; at `on_civil_war_won` the dead loser still resolves through `scope:te_cw_loser` and script reads its variables | read from saves and in game, 2026-09-25 and 26 (`docs/guides/scripting_best_practices.md` § "What a Civil War's Winner Inherits") | That the copy from the loser restores the nation's actor: the S4 self-check `ma_revolution` (§ 7.4) |

## 7. The design

### 7.1 The actor and its kind (coordinator, decision 1)

**An actor is any scope that holds a Private Actors record** (`te_pa_init`). A firm is a company with one, as today. A **movement actor** is a political movement with one. Shared definitions run with the actor as THIS and reach its country through `owner`, which a political movement supports (engine docs; the scope probe's `te_pa_move_open` read it in game). The firms' saved scope names stay as they are when they hold a movement actor (`scope:te_pa_firm`, `scope:te_pa_act_firm`, `scope:te_pa_l_actor` and the rest): they are internal names, the probe showed each holds a movement, and renaming them would touch every firm path for nothing (mine).

**The kind** is a record field, `te_pa_kind`: **2** on a movement actor, **unset on a firm**. A firm's record never gets it, so no firm's text, save or turn changes, and a save's firms need no migration (mine). One trigger reads it, `te_pa_is_ma` (`var:te_pa_kind ?= 2`, `te_pa_core_triggers.txt`); nothing else reads the field. A later kind takes 3.

**The type.** A movement actor's type is its movement's type, read live where it is needed (`te_pa_gen_mv_n`, the generated number, labor 21; `is_political_movement_type` for a branch). It is **never stored in `te_pa_g_type`**, and no stored record field holds its number: § 12, item 1, gives why (the company-type index is compared by number in 1,466 generated branches, and the movement numbering is outside `te_pa_gen_version`). Where a movement actor must be named on another object that cannot hold a scope (a state, as a concession slot does today, `te_pa_cn_slot_of`), it is named by its type's key and its country, since a country holds one movement of a type (§ 6); S5 brings the first such case (§ 10).

**The hosted types.** A generated trigger, `te_pa_gen_ma_hosted` (movement scope), says whether a movement's type hosts an actor: the types in `private_actors_config.MA_HOSTED` (empty until S5 adds `movement_labor`), or, while the debug switch `te_pa_ma_debug_on` (a script value, 0 on `main`, the switch pattern of `te_mv_probe_on`) is 1, every type the generator knows. `MOVEMENT_MONEY_EXCLUDED`'s cultural and religious types are never hosted, in play or in debug, and `test_gen_private_actors.py` fails on a hosted type among them (the anti-goal, § 3).

### 7.2 Per-kind hooks (coordinator, decision 2)

The inventory's largest finding is that 295 definitions are bound only through the Funds rate's read of prosperity, and more through the executive and the firm's size. Tested against the code, the hubs split in two, and that sets what a hook is:

- **Hubs read inside the firm's own turn and quarter** need no dispatcher. `te_pa_prosperity`, `te_pa_prosperity_change`, `te_pa_cond_value` and `te_pa_is_failing` (health), `te_pa_owned_levels_ladder`, `te_pa_share_value` and `te_pa_funds_level_share` (size), `te_pa_read_temperament`'s `executive ?=` (temperament and the executive's group), `te_pa_read_seat`, `te_pa_read_power` and the generated assessment are called from `te_pa_turn`, `te_pa_make_record` and the firms' relief, Market Power and survival code. A movement actor never runs those: its walk calls its own turn and quarter (§ 7.3, § 7.5), which write **the same record fields** (`te_pa_cond`, `te_pa_bold_t`, `te_pa_force`, `te_pa_patern`, `te_pa_attach`, `te_pa_exec`, `te_pa_ig_gov`, `te_pa_ig_marginal`, `te_pa_seat`, `te_pa_seat_fallback`, `te_pa_cycle`) from its own readings. Every shared reader reads those fields, so it needs nothing.
- **Hubs a shared definition reads live** need a dispatcher: a value or trigger that branches on `te_pa_is_ma`, whose firm branch is today's text unchanged, moved under a new name, and whose movement branch is defined below. Values and triggers are not counted by the load ceiling.

| Hub | Read live by (shared) | Firm branch | Movement branch | Slice |
|---|---|---|---|---|
| `te_pa_funds_year` (a year's own income at today's rate) | `te_pa_funds_quarter`, `te_pa_funds_cap` (so `te_pa_funds_room`, `te_pa_funds_fill_value` and `te_pa_row_sync`), `te_pa_funds_starting`, and every price sized as "a year's accrual" (campaign money `te_pa_cm_cost_full_value`, Favor's prices, the press, rivals, welfare) | `te_pa_funds_year_firm`, today's body verbatim | `te_pa_ma_dues_year`: dues, below | S1 |
| the executive's group, in `te_pa_sa_cost` (the backers who pay for a state's action) and `te_pa_cm_pick` (the party campaign money goes to) | the state's actions and campaign money | today's `executive ?= { … }` lines, under `te_pa_is_ma = no` | the movement's backing group, `te_pa_ma_ig`, below | the slice that first brings a movement actor to either (S5); the reach test (§ 7.7) fails until it is converted |

**The movement's readings** (S1 defines them as values and generated values; S2's turn writes them to the record). Every number is a first guess (mine), named in a new `te_pa_ma_values.txt`, and S5 sizes labor's:

- **Income (dues).** `te_pa_ma_dues_year` = the movement's support (`this.political_movement_support`, 0 to 1) × its country's GDP (`owner = { add = gdp }`, as relief's cap reads it) × `te_pa_ma_dues_share` (0.0025, so a movement with a tenth of the country's support takes a four-thousandth of GDP a year), × `te_pa_ma_dues_suppressed` (0.5) while the state suppresses it (`is_being_suppressed`). The size aims at a movement of a tenth's support taking about what the country's largest firm keeps back; the S4 soak prints both, and S5 sets labor's. Dues are the actor's own money and **never touch the investment pool** (second pass § 6.1: "A union's or a church's Funds never touch the investment pool"): they are debited from no one (mine; § 15, question 4).
- **Health (condition).** `te_pa_ma_cond_value`: 1 (growing) when support has risen by `te_pa_ma_grow_share` (a fifth) or more since its last turn (`te_pa_ma_sup_last`); −1 (weakening) when it is below `te_pa_ma_weak_support` (0.03) and falling; 0 otherwise. It is written to `te_pa_cond`, so the shared readers of the condition (the Funds rate's firm branch excepted) read a movement's as they read a firm's.
- **Size.** Its support, `te_pa_ma_support`, written at each turn and quarter. No shared definition reads a firm's size live once the Funds rate is per-kind (its readers are the Funds rate's firm branch, Market Power and relief, all the firm's own), so size needs no dispatcher; it is the movement's own input to dues and to S5's goals.
- **Temperament (the voice).** A firm's temperament is its executive's. A movement's is its **voice**: its most popular supporting character (`ordered_supporting_character`, `order_by = popularity`), or with none the leader of the interest group it influences most (`ordered_influenced_interest_group` by clout), or with neither none, read as 0, as a firm with no executive reads (probe 7's fallback). The generator writes `te_pa_gen_ma_temper_<axis>` (bold, force, patern, attach) from the same `TRAIT_TEMPERAMENT` and `IDEOLOGY_TEMPERAMENT` tables as `te_pa_gen_temper_<axis>`, reading `scope:te_pa_exec_now` where the firm's read `executive ?=`, so the firm's generated text does not change. Attachment's culture term is the firm's (the voice's culture a primary culture of the country). The voice is kept as `te_pa_exec`; a new voice is a ledger line, as a new executive is (verb 9's movement wording, S3).
- **Its group.** `te_pa_ma_ig`: the interest group it influences most (by clout). `te_pa_ig_gov` is 1 while that group is in government, `te_pa_ig_marginal` 1 while it is marginalized, so Connections' inflow, an AI government's posture (`te_pa_ai_posture`) and the weights read a movement as they read a firm.
- **The seat.** The capital, with `te_pa_seat_fallback` 1, as a firm with no works is seated. The chassis needs no other; S5 may seat labor where a state's support for it is highest (§ 6: `any_scope_pop` with a support test is unread).

### 7.3 The walks (coordinator, decision 3)

**The seam: the company walk stays as it is, and where a movement actor must be walked too, a sibling walk follows it in the same block**:

```
every_company = { limit = { has_variable = te_pa_turn_in } … te_pa_turn = yes … }
every_political_movement = { limit = { has_variable = te_pa_turn_in } … te_pa_ma_turn = yes … }
```

The sibling calls the movement actor's own effect where the firm's walk calls a firm path (the turn, the quarter), and the same shared effect where the body is shared (the rows' rebuild, the teardown's flags). The dispatch by kind happens at the walk, so the firm's turn and quarter are untouched. In a value or a trigger the sibling is an `every_political_movement` or `any_political_movement` beside the company iterator (an `OR` for a trigger). § 12, item 2, gives why this, and not a list of actors or a parameterized walker effect: the firms' walk order must not change, values and triggers cannot call an effect, and the movement's body is rarely the firm's.

Every company iterator in the system is classed in a table the reach test holds (§ 7.7): a site not in the table fails the test, so a builder who adds a walk classes it. The 99 sites in the shared modules (in 74 definitions; the earlier agent's walk table, re-run):

| Class | Sites | Definitions | Which |
|---|---:|---:|---|
| **S2: the chassis walks a movement actor too** | 6 | 4 | `te_pa_monthly` (the turn's countdown; its record walk is S4's attach, below), `te_pa_quarter`, `te_pa_rows_check`, `te_pa_teardown` |
| **S4: the host's own walks** | | | `te_pa_monthly`'s attach walk beside its record walk; `te_pa_resume`'s movement walk (the stamps, § 7.4) |
| **S5 or later, when a movement actor joins the module** | 41 | 27 | the sides of a law and of a petition (`te_pa_side_count_for`/`_against`, `te_pa_side_top_one`, `te_pa_sides_settle`, `te_pa_pt_count_against`, `_live`, `te_pa_pt_top_one`, `te_pa_pt_close`, `te_pa_answer_law_refuse`), the presses and the Politics section (`te_pa_presses_rebuild`, `te_pa_pol_refresh`, `te_pa_politics_monthly`, `te_pa_pt_monthly`, `te_pa_election_settle`, `te_pa_politics_ai_quarter`, `te_pa_politics_teardown`), Favor's sides and settlement (`te_pa_fv_sides_open`, `te_pa_fv_law_settled`, `te_pa_fv_ai_quarter`), the state card (`te_pa_cards_refresh`), the generated numbers (`te_pa_gen_ver_check`, once a movement actor holds a law's number), and the resumes of shared modules (`te_pa_actions_resume`, `te_pa_politics_resume`, `te_pa_politics_waits_resume`, `te_pa_camp_resume`, `te_pa_favor_resume`, `te_pa_rv_resume`) |
| **Firm only** | 37 | 28 | picks among firms and the firm's own content: the cartel suits' pressure and an AI government's actions (`te_pa_press_month`, `te_pa_press_total_value`, `te_pa_sa_ai_quarter`, `te_pa_orders_month`), Favored's sector rival (`te_pa_favored_rival_quarter`), the state holdings by firm type (`te_pa_gen_ver_state`, `te_pa_k_post_line`, `te_pa_k_found_claimed`), Favor's requests (`te_pa_fv_sued`, `te_pa_fv_ai_inv`, `te_pa_fv_ai_peace`, `te_pa_fv_inv_*`, `te_pa_fv_rd_*`, `te_pa_fv_req2_resume`), the movement money's quarter (`te_pa_mvm_quarter_one`), the firm-only modules' resumes and teardowns, and the firms' self-checks |
| **AI probe: counterparts, not siblings** | 15 | 15 | `te_aip_pa_*` count firms by goal and condition; S4 adds `te_aip_pa_ma_*` values for movement actors (§ 8) |

The 303 sites outside the shared modules (the trust, technology, the workforce, relief, abroad, rivals, the generated law tooltip's 255) stay company walks.

### 7.4 The record outlasts its host (coordinator, decision 4)

**While the movement lives the record is on it**, so the movement type's own script can read it (`additional_radicalism_factors` and `pop_support_weight` read a movement's variables, § 6), and a movement can carry modifiers of its own, which a company cannot. Its row and its ledger lines are on the country, as a firm's.

**The mirror.** A country keeps a copy of each movement actor's lasting state, in country variables keyed by the type's key, as the firms' movement money keys `te_pa_mvt_<type key>` (`te_pa_campaign_effects.txt`): `te_pa_mam_<field>_<type key>` (`te_pa_mam_funds_movement_labor`), with `te_pa_mam_month_<type key>`, the month it was written. Which fields: the **lasting set**, `private_actors_config.MA_MIRROR_FIELDS`, the record fields a turn or quarter does not re-derive: the marker and the turn's countdown, the turns and age, the goal held (for its stickiness), the three currencies, Grievance and the Restrained count, the posture and its hand mark, Favor and its tallies, the year's tallies, the voice, the holdings' strengths, and every month stamp a shared module keeps on the actor (`MA_MONTH_STAMPS`, a subset). The generator writes three parameterized effects from the list, `te_pa_gen_ma_mirror_write`, `_read` and `_clear` (`MV` the type's key; an unset field is removed from the mirror, never copied, so no read of an unset variable logs), and one dispatch from a movement to its key, `te_pa_gen_ma_type_do = { DO }` (a branch a hosted type, as `te_pa_gen_mvm_quarter` dispatches by type). A test fails on a record field written by a definition reachable from a movement actor's roots that is in neither `MA_MIRROR_FIELDS` nor `MA_DERIVED_FIELDS` (the fields a turn or quarter writes afresh), so a field S5 adds is classed when it is added.

**When it is written: at every sync, not only at disbanding.** The end of `te_pa_row_sync`, for a movement actor (a kind branch), writes the mirror, so it is current after every turn, quarter and click. Disbanding alone would not do: when an uprising wins, most of the original's movements leave without `on_political_movement_disbanded` (§ 6: 77 of the 110 in revolutions the uprising won), and the winner inherits the country's variables, not its movements. At most a quarter's change is lost to such an end (mine).

**Attach** (S4, `te_pa_ma_attach`). `te_pa_monthly`, after its record walk for the firms, walks the country's movements: a hosted one with no record is given its country's mirror for its type where one is held (restored, with every stamp in `MA_MONTH_STAMPS` moved on by the months since the mirror was written: the record waited, as the rule's off-and-on pauses, the owner's rule for game rules; a ledger line, "re-forms") or a new record (`te_pa_kind` 2, the month it was made as `te_pa_ma_born`, the shared starting fields as `te_pa_make_record` writes them, its starting Funds a year's dues, a ledger line, "is organized"). Then its row. The monthly pulse is the one place: it catches a movement formed naturally, created by script, present at a game's start or when the rule comes on, and one inherited by a civil war's winner. `on_political_movement_formed` is not needed (mine). A movement with a record whose type is no longer hosted (the debug switch off, a type taken out of `MA_HOSTED`) has its record and its mirror cleared at the same walk, so a switch leaves nothing behind.

**Suspend** (S4, `te_pa_ma_suspend`, from a new entry on `on_political_movement_disbanded`, ROOT the movement; its variables and its owner are readable there, § 6). With the rule on: the mirror written a last time, its petition lapsed through the moves' one clear path (`te_pa_actions_clear`, which lapses a move it declared or stands as candidate for), its row destroyed, any view of it dropped (`te_pa_view_drop_firm`), a ledger line ("disbands; its organization waits"), and `te_pa_init` removed, so the object never carries a stale record. With the rule off it does the same without the mirror write and the line: nothing has moved since the last sync, and the mirror's month must stay the month the record last ran. Each module S5 brings says what its suspend does (a holding on a state: kept as it stands, or let decay as a foundation no firm keeps up does today, `te_pa_k_orphan_line`).

**While its host is gone the record waits.** No turn, no quarter, no income, no fade; the stamps move on at attach. There is no expiry (mine; § 15, question 1).

**A civil war's winner** (S4, inline in `te_pa_repair_after_civil_war`, which runs inside `te_civil_war_on_won` with ROOT the winner, `var:te_cw_rebels_won` and `scope:te_cw_loser` set by the shared layer, `te_civil_war_effects.txt`). The rule is the standing one: "the winner continues the nation" (owner ruling, 2026-09-26, `docs/audits/civil_war_inheritance_audit.md`), so the nation's movement actor continues on the winner.

- **The government wins**: it keeps its movements and their records (465 of 478, § 6). Nothing to do.
- **A secession**: `te_cw_rebels_won` is 0 for any secession outcome; the original keeps its own movements, and a seceded country's movement actors start afresh at its first pulse. Nothing to do.
- **The revolutionaries win**: the winner keeps none of the original's movements (0 of 110, § 6) but inherits its country variables, and **where both sides held a variable, the winner's own value is kept and the loser's discarded** (read from saves, 2026-09-25: `docs/guides/scripting_best_practices.md` § "What a Civil War's Winner Inherits"). The rebel country is a country like any other while the war runs, so its own movements become movement actors at its pulses and it writes a mirror of its own for their types; merged, that war-time mirror would beat the nation's. So the repair does not trust the merge: for each hosted type where the loser held a mirror, it copies the loser's mirror over the winner's (the loser still resolves at this hook and script reads its variables, the same section; a generated `te_pa_gen_ma_mirror_copy = { MV }`, reading `scope:te_cw_loser`), and the winner's movement of that type, if it holds a record, drops it without writing a mirror, so the next pulse's attach restores the nation's record onto it. `te_pa_rows_sweep` then removes the dropped record's row. Where the loser held no mirror for a type, or does not resolve, the winner's own record stands (mine).
- **Self-check `ma_revolution`**: armed at a revolutionaries' win where the loser held a mirror, read at the winner's next pulse: OK when the record attached for that type was made before the war began (its `te_pa_ma_born`, mirrored as `te_pa_mam_ma_born_<type key>`, against the rebel's start month, which `te_civil_war_record_start` can stamp beside `te_cw_origin`); BROKEN when it was made during the war. Fallback, if BROKEN: at `on_revolution_start`, copy the original's mirror onto the uprising under a second prefix, read only at its win.

The firms' own repair is unchanged: their records are company variables, which go with the companies (probe 8, `firm_revolution`).

**The rule off and on.** Off: `te_pa_teardown` destroys the movement actors' rows with the firms' (both lists, § 7.6) and their notice flags; records and mirrors stay. On: `te_pa_resume` gains a movement walk that moves each attached actor's `MA_MONTH_STAMPS` by the months off (`te_pa_gen_ma_stamps_shift`, the generated form of `te_pa_month_shift` for the listed fields); a mirror whose host was gone through the rule-off is moved at its attach (from its month, which predates the teardown), so no stamp moves twice.

**Timed marks.** A variable set with `days =` does not expire on a movement (§ 6), so on a movement actor every timed mark must be a month stamp. Today one timed variable sits on an actor: `te_pa_case_press_fresh` (one day, `te_pa_case_begin`, on the firm sued), in the state's actions' case, which no movement actor reaches in the chassis. The others are not on an actor (`te_pa_press_base` on the country, `te_pa_st_seat` and `te_pa_st_lab` on states, where they expire). Every other wait in the shared modules is already a month stamp (issue #2168). The reach test fails on a `set_variable` with `days`, `months` or `years` on THIS in any definition reachable from a movement actor's roots, so S5 cannot add one unseen.

### 7.5 Modules: shared or the firm's own (coordinator, decision 5)

The inventory's per-module judgments hold against the code. A movement actor has its own goal list and holdings; **the turn dispatches by kind at the walk**: the firm's walk calls `te_pa_turn` and `te_pa_quarter`'s firm steps, unchanged; the movement's calls `te_pa_ma_turn` and `te_pa_ma_quarter_one` (S2), which call only shared definitions and the movement's own. Within the goals' machinery the parameterized steps are shared (`te_pa_score_one = { G CODE }`, `te_pa_goal_chance_roll = { G }`, `te_pa_choose_held`, `te_pa_choose_one`, `te_pa_reason_write`'s frame); the eight-goal lists in `te_pa_score_goals`, `te_pa_choose_goal`, `te_pa_goal_score_value`'s ladder, `te_pa_act` and `te_pa_ov_goal_try` are the firm's. A movement's goals take codes from **301** (`te_pa_goal`), so no firm reader's test of 1 to 8 matches one, and a goal change's ledger line is its code, as the firms' 1 to 8 are (§ 7.6).

| Module (inventory's judgment) | The S4 debug actor | The first labor slice (S5) | Later | Never |
|---|---|---|---|---|
| Record and turn (shared after named changes) | its own turn and quarter (S2), record, attach, suspend, mirror (S4) | labor's goal and verb dispatch in `te_pa_ma_turn` | each type's | the firm's assessment, seat, Market Power, executive |
| Goals (machinery shared, goals the firm's own) | none: an empty list, no goal | labor's list, codes from 301 | each type's list | the eight firm goals |
| Currencies (shared after income) | dues, Connections, Standing at its base (no terms) | labor's Standing terms (the climate term turned round, for one) | | the firm's retained earnings and the pool's debit |
| Market Power (the firm's own) | | | | yes |
| Strength (shared as it stands) | no holding | labor's holdings, each `H` key with its `te_pa_<h>_*` values | | |
| The ledger (shared after identity and verbs) | its chassis lines (S3, S4) | labor's verb block | | |
| Tab and window (shared after named changes) | its row on its own list (S2, S3) | labor's page sections | | the firm's page sections |
| The trust (the firm's own) | | | | the cartel, the regulator, the foundation, charters; the verb dispatch's shape and `te_pa_spend_funds` are shared |
| Declared moves (frame shared) | | labor's demands as kinds of the frame | | |
| The state's actions (frame shared, actions the firm's own) | | the state's actions on labor (and how vanilla's bolster and suppress meet them) | | the cartel suits, the levy, the audit, charters |
| Politics and the campaign (shared after named changes) | | sides on labor laws, campaign money, a press, the petition for a law | | tariffs |
| Technology, relief, abroad, protection, rights (the firm's own) | | | | yes |
| The workforce (the firm's own as verbs) | | read: its state marks (`te_pa_town_state`, strikebreaking's `te_pa_st_sb_until`), the Strike entry's tie | | welfare, strikebreaking, the company town as a movement's verbs |
| Favor (core shared, requests the firm's own) | the number and its fade | what the government can ask of labor, and what earns labor's Favor | | the firm's requests |
| Rivals (the firm's own) | | labor's local pressing a firm's holding through `te_pa_rv_set` (§ 10) | | firm-against-firm rivalry |
| The rule (shared after one change) | teardown (S2), resume and the host's pause (S4) | each module's resume | | |
| Debug and self-checks | its own (S4) | labor's | | the firms' |
| AI probe hooks | counterparts (S4) | labor's lines' tiers | | |

### 7.6 Identity and text (coordinator, decision 6)

**Rows** keep their containers: a movement actor's row is a `te_pa_row` container like a firm's, made by the same `te_pa_row_make` and filled by the same `te_pa_row_sync`, with `te_pa_r_firm` holding the movement. It sits on **its own country list, `te_pa_ma_rows`** (mine; S2 does the script side): the Firms roster, the overview's counts and its common goal (`te_pa_ov_count_*`, `te_pa_ov_goal_try`) read `te_pa_rows` and so stay firms, unchanged. `te_pa_row_make` chooses the list by kind; `te_pa_rows_check` rebuilds both; `te_pa_rows_sweep`, which already tests `var:te_pa_r_firm ?= { has_variable = te_pa_init }` and so works for a movement, sweeps both; the teardown destroys both. **The list a row sits on is its kind**, so no firm row carries a new field: the movement actors' rows are drawn by their own row and page types (S3), made of the shared section types where a section applies (the currencies, the goals, the holdings, Recent) and none of the firm's (Market Power, Boldness's firm terms, Property, which reads `Company.GetBuilding`, the firm's holding cards), and the firm's types are untouched. The parts of `te_pa_row_sync` that copy only a firm's figures (Market Power and its parts, the secret holdings' figures, the concessions, the firm holdings' trend) go under `te_pa_is_ma = no` in S3, so a movement's row carries only what it has; the firm's path is the old text.

**Ledger lines** keep their container and the one list `te_pa_ledger`: the ledger is the country's record of what its actors did. A movement actor's entry carries `te_pa_l_akind` 2 beside `te_pa_l_actor` (`te_pa_l_kind` is taken: the move's kind), written by `te_pa_ledger_add` under a kind gate, so a firm's entry is as today; the GUI reads it through a guarded value on the entry (`te_pa_l_is_ma_value`, 0 where unset), as the roster reads values on a row (mine). Movement actors' own lines take a new block, **340 to 359** for the chassis (organized, re-forms, disbands and waits, weakening, a new voice where verb 9's wording will not do), with goal changes at their goal codes from 301 and S5's lines from 360 (mine).

**Where the GUI or loc reads the company**, a movement variant sits beside it, gated on the kind:

| What | A firm, today | A movement actor |
|---|---|---|
| name | `Var('…').GetCompany.GetNameNoFormatting` | `Var('…').GetPoliticalMovement.GetNameNoFormatting` (read in game) |
| icon | `GetCompany.GetCompanyType`'s icon | `GetPoliticalMovement.GetTexture` (vanilla GUI) |
| tooltip | `FancyTooltip_Company` | `FancyTooltip_PoliticalMovement` (vanilla GUI) |
| a click | `InformationPanelBar.OpenCompanyPanel` | `InformationPanelBar.OpenPoliticalMovementPanel` (vanilla GUI) |
| the window's focus key `te_pa_actor_focus` | the company's `GetNameNoFormatting` | the movement's (a country's movements' names are distinct by type) |
| loc, a saved scope | `SCOPE.sCompany('…')` | `SCOPE.sPoliticalMovement('…')` (vanilla loc) |
| loc, a variable | `Var('…').GetCompany` | `Var('…').GetPoliticalMovement` |

Where a reference sits in a list of its own kind (a row), the widget knows the kind; where one place can hold either (a ledger entry's actor, and those S5 opens to a movement actor: `te_pa_move_firm` and the petition box, the sides' and the petition's top three, the rivals' `_by` authors), the gate reads a kind written beside the reference for a movement actor only, through a guarded value. Whether `GetCompany.IsValid` on a variable that holds a movement logs a data error is unread; S3's in-game check reads it, and if it logs nothing a gate may test validity instead (mine).

**Text.** Only the text a movement actor can actually reach is reworded or switched by kind, slice by slice. **How the set is computed**: from the reach analysis of § 7.7, run from the movement roots of the slices merged so far: (1) every loc key named in a `custom_tooltip`, `text`, `desc`, `localization_key` or ledger-verb argument of a reachable definition, and the custom loc entries they name and the keys those name; (2) the ledger lines of every verb a reachable call passes as a literal `VERB`; (3) the GUI types that draw a movement actor's row, page or ledger line (the roster's and the window's row types, the page's header and sections, the ledger line). A key in the set whose English says "firm" or "company", or reads a company (`sCompany`, `GetCompany`), is switched by kind or reworded, or listed in the test's reviewed table with its reason ("says 'it' only"). S3 does the set of S1 and S2's roots (the turn, quarter, posture, rows, the chassis's ledger lines); S4 its own (attach, suspend); S5 labor's. Every reworded line goes through the `event-text` skill.

### 7.7 Firms do not change, and a silent zero does not pass (coordinator, decision 7)

Each chassis slice is behavior-preserving for firms and is proved so three ways, and a movement actor's correctness rests on machine checks and self-checks, never on a clean log.

**1. Text equivalence**, where a change is pure parameterization or a branch added beside today's text (the effect-cut wave's method, `/home/jakef/src/.vic3te-wave/HOW_TO_WORK_2026-11-30-fx.md`, outside the repository). A one-off script in the builder's scratch folder takes, for every definition the slice touches, its **firm path** (the body with each `te_pa_is_ma = yes` branch removed and each `te_pa_is_ma = no` or `else` branch inlined; a body moved to a new name, such as `te_pa_funds_year_firm`, compared under the old name) and compares it, whitespace-normalized, with `git show origin/main:<file>`. Equal for every definition, or the slice is not ready. What the slice adds (a new definition, a sibling movement walk after a company walk) is listed, and the reach analysis run from the firm roots (`te_pa_monthly`, the on-actions, the scripted GUIs, the events) must not enter a `te_pa_ma_` definition except through a kind gate. The PR gives what the script printed.

**2. The existing tests**: the system's test files (`test_private_actors*.py`, `test_gen_private_actors.py`, `test_pa_*.py`, `test_rule_off_teardown.py`, `test_scripted_effect_budget.py`), then `scripts/preflight.py --quick`; CI runs the rest.

**3. The in-game equivalence probe**, in the owner's sense ("we can build temporary probes to confirm the old and new triggers, effects, etc. are the same"), for every value or trigger whose firm path moved: the old definition kept under a temporary name beside the new one (`te_pa_funds_year_old`, today's text; values and triggers are free), and a **harness setup** (not a mod effect: setups are the harness's, given at `start`, § 5) that, on the 1900 save of the 64-year AI-only run (`te_qa_fixture_4c788705a12e_d19000101`, the rule on, about 131 firms) after one monthly pulse, evaluates both in every firm and logs `TE_EQ <name> firms=N diff=D max=M`; accepted at `diff=0`. The slice's last commit removes the `_old` definitions once the owner accepts the reading.

**What this cannot prove, and how it is checked instead.** An effect's writes: a setup cannot run an effect twice without the second run seeing the first's writes, so an effect rests on text equivalence and the tests. Anything random (`random_list`, a chance): text equivalence, and for the whole chassis the S4 soak's AI probe figures for firms (goals by kind, ledger lines by tier, conditions) against the earlier 64-year run's, within a run's noise (single runs differ by chance, so the test is "no shift past the spread of two runs", not equality).

**The reach test** (S1 commits it; `scripts/analysis/pa_actor_reach.py` and `test_pa_actor_reach.py`). The inventory's classifier, rewritten on the repository's own tools (`paradox_file_parser.py`) and reading the committed engine summaries (`docs/engine/triggers_summary.txt`, `effects_summary.txt`, `event_targets_summary.txt`) rather than a dump, so it runs in CI with no game. From the **movement roots** (a table in the test that each slice extends: S1 the dispatchers' movement branches and the movement's reading values; S2 `te_pa_ma_turn`, `te_pa_ma_quarter_one` and the sibling walks' bodies; S4 attach, suspend and the mirror; S5 labor's), following calls through arguments and `$X$`-built names as the inventory resolved them, entering only the movement side of a kind gate, it fails on:

- a **direct** definition reached (an engine token the summaries support for a company and not for a political movement, a company or building type, a per-type generated name, the company-type index);
- a **data-bound read**: a variable read in the reach that only company-bound definitions write (`te_pa_g_*`, `te_pa_exec` from an executive, and the rest of the inventory's 24), unless the movement path writes it too;
- a **walker** reached that is not in the allowlist with its reason (the rivals' clear walks the country's firms to unname an author; the cartel suits' refresh walks them to price the pressure: harmless to a movement, listed);
- a **timed mark** on THIS (§ 7.4);
- a **record field** written in the reach and in neither `MA_MIRROR_FIELDS` nor `MA_DERIVED_FIELDS` (from S4);
- a **company iterator** anywhere in the system not in the walk table (§ 7.3);
- from S3, a **text** key in the reachable set (§ 7.6) that names a firm and is neither switched nor reviewed.

It must name, for each failure, the chain from the root, as the inventory's `via` column does. The inventory's whole run took about 30 seconds; the test should cache its parse and aim under 20.

**The in-game checks that a movement actor's readings are not zero.** S1, on the same 1900 save, a harness setup arms a movement by hand (`te_pa_init`, `te_pa_kind` 2: the scope probe's `pa6_arm`, extended) and reads in its scope `te_pa_funds_year`, `te_pa_ma_cond_value`, `te_pa_ma_support` and the four `te_pa_gen_ma_temper_<axis>` with the voice saved: dues above 0 where support is above 0; a voice found and at least one axis non-zero where the movement has a supporting character with a trait in the tables. From S4, **self-check `ma_hooks_read`**, once a game: at the first movement actor's turn whose support is above 0.01 and which has a voice, OK when its dues a year, its support and at least one temperament axis read above 0, BROKEN otherwise, with the figures; a movement with no support or no voice is skipped, so OK cannot be a false pass. Fallback: a voice from the influenced group's leader alone, or the movement's core ideology through a new table.

## 8. The slices (coordinator, decision 8)

Each slice is its own pull request against `main`, mergeable alone, with nothing a player sees through S4 (no movement type is hosted outside the debug switch until S5). Each PR states the scripted-effect count before and after (`scripts/analysis/scripted_effect_budget.py`), what the equivalence script printed, and the reach test's roots it adds; its body's "Player guide" line reads "no player-facing change" through S4. In-game checks follow the standing rule: they do not gate a merge (`CLAUDE.md`, "In-game checks"); each slice adds its rows to the Private Actors play-test list (`docs/testing/private-actors-playtest.md`) and its self-checks to the list's table, and every in-game check gives all its setups at `start` (§ 5).

### S1. The kind and the hooks

- **Builds**: `te_pa_is_ma` (`te_pa_core_triggers.txt`); `te_pa_funds_year` as a dispatcher, today's body moved verbatim to `te_pa_funds_year_firm`; a new `te_pa_ma_values.txt` with the movement's readings (§ 7.2: `te_pa_ma_dues_year`, the quarter's dues held to the room under the cap, `te_pa_ma_cond_value` and their named sizes); in the generator, `te_pa_gen_ma_temper_<axis>` and `te_pa_gen_ma_hosted`, with `MA_HOSTED` (empty), `te_pa_ma_debug_on` (0) and the test that no hosted type is cultural or religious; the reach test, `scripts/analysis/pa_actor_reach.py` and `test_pa_actor_reach.py`, its roots the movement branches and readings, its walk table (§ 7.3) filled.
- **Firms**: text equivalence (the firm path of `te_pa_funds_year` against today's); `test_private_actors_funds.py`, `_scales.py`, `test_gen_private_actors.py` and the rest of the system's tests; the in-game equivalence probe for `te_pa_funds_year` (and, read in the same setup though their text is unchanged, `te_pa_funds_cap`, `te_pa_funds_fill_value`, `te_pa_retain_value`, `te_pa_cm_cost_full_value`, `te_pa_welfare_cost_value`).
- **Movement, in game**: the same session, the hand-armed read of § 7.7 (dues above 0 where support is; a voice and an axis).
- **Effects**: 0. **Depends on**: nothing.

### S2. The actor walk, and the movement actor's turn and quarter

- **Builds**: the six sibling walks of § 7.3's S2 row; `te_pa_ma_turn` (§ 7.5: Grievance's fade, its readings written to the record, `te_pa_ai_posture`, Favor's turn, no goal and no verb yet, the roll-over, the turn's count, `te_pa_tally_year`, `te_pa_row_sync`) and `te_pa_ma_quarter_one` (dues as income, `te_pa_income = { SRC = dues }`, staged in `te_pa_ret_q` as the quarter's own income so the strength module's half-income budget reads it; Connections' quarter; Standing drifting to its base; the age and a Restrained actor's Grievance; the strength steps; the row); the tally `inc_dues`, moved in `te_pa_tally_year` under a kind gate so no firm gains a variable; the rows' script side (`te_pa_ma_rows`, § 7.6). The roots grow by both effects and the walks' bodies. Nothing makes a movement record yet, so on `main` the sibling walks find none.
- **Firms**: text equivalence (every company walk unchanged; the additions listed; `te_pa_row_make`'s firm branch the old text); the tests (`test_private_actors.py`'s `RowsTest` and the teardown test among them).
- **Movement, in game**: a fresh 1836 fixture with the rule on; a setup arms a record by hand on a movement (§ 7.7's arm, with `te_pa_turn_in` 1); four months on, read: one turn and at least one quarter taken, Funds up by about a quarter's dues, the condition, the voice and the temperament fields written, its row on `te_pa_ma_rows` and none on `te_pa_rows`. The tab is not opened (its identity is S3's). A clean log is reported but proves nothing.
- **Effects**: 3 at most (`te_pa_ma_turn`, `te_pa_ma_quarter_one`, one spare). **Depends on**: S1.

### S3. Identity, rows and the reachable text

- **Builds**: the movement actors' section on the tab (its own heading, shown only while `te_pa_ma_rows` holds a row, so `main` shows nothing new; placed after Standing Orders and before Firms, mine) and in the window's list (above the firms, under its own heading), their row and page types (§ 7.6), the ledger line's and Recent's movement variants, `te_pa_l_akind` and its guarded value, the gating of `te_pa_row_sync`'s firm-only parts, the chassis's ledger lines 340 to 359 and every reachable key of § 7.6's set reworded or switched (through the `event-text` skill); the reach test's text check on.
- **Firms**: text equivalence for the sync's gates and for every firm widget touched (none should be: the movement's types are new); `test_private_actors_tab.py`, `test_private_actors_window.py` (`WindowWidthTest`, `RowTest`, `KeywordTest`), `test_te_system_tab_bodies.py` (`GuardTest`, `BindingTest`) and the rest; screenshots of the Firms roster and a firm's page on the same save before and after, for the owner to look at by hand.
- **Movement, in game**: S2's setup, then the tab and the window opened: the movement actor's row, page and ledger line show its name, icon and tooltip, and a click opens its panel; `gui.log` and `error.log` hold no data error; one read of `Var(…).GetCompany.IsValid` on the movement's reference, for § 7.6's open question.
- **Effects**: 2 at most (likely none). **Depends on**: S2.

### S4. The movement host

- **Builds**: `te_pa_ma_attach` and `te_pa_ma_suspend` (with its entry on `on_political_movement_disbanded`), the generated mirror (`te_pa_gen_ma_mirror_write`, `_read`, `_clear`, `_copy`, `te_pa_gen_ma_type_do`, `te_pa_gen_ma_stamps_shift`) and the config lists with their test; the mirror's write at the end of `te_pa_row_sync` for a movement actor; `te_pa_resume`'s movement walk; the civil war's rule in `te_pa_repair_after_civil_war`; the debug host (`te_pa_ma_debug_on`); the self-checks `ma_hooks_read`, `ma_mirror_round_trip` (armed at the first suspend whose type re-forms: every listed field read back equal at the attach, the stamps moved by exactly the months away) and `ma_revolution` (§ 7.4); the AI probe's counterparts (`te_aip_pa_ma_*`: movement actors by condition, attached, suspended and re-formed in the year, actors that took no turn) and `gen_ai_probe.py`'s tiers for lines 340 to 359; `scripts/analysis/pa_save_scan.py` reading movement actors (the movement database's key, its type field and its reference kind, read off the soak's save); a section of `private_actors.md` and its row in `docs/systems/mod_systems.md` (`test_mod_systems_index.py` fails on a `##` section the index leaves out).
- **Firms**: text equivalence (the firm paths gain only additions: the attach walk after the record walk, the resume's walk, the repair's branch, the sync's gated mirror write); the tests; the soak's firm figures against the earlier 64-year run (§ 7.7).
- **Movement, in game: the soak.** An unattended AI-only run, `python3 -m game_qa fixture --until 1900`, on a build with `te_pa_ma_debug_on` 1 and the rule on, so every movement of every hosted type in the world is an actor (about 1,090 in 1836 and 1,329 in 1900, less the cultural and religious ones), forming and disbanding at the world's pace (about 35 and 17 a year) and passing through civil wars (160 begun and 102 won by 1900 in the last run). Read: the self-checks; the probe's movement-actor counts; the run's speed against the last run's (its game timer: 0.62 s a game day over 1838 to 1900); the 1900 save reloaded (records and mirrors read back, the save scan); and the owner looks at the tab and a movement actor's page on that save. A short session on another save switches the rule off for a year and on again (the stamps moved by twelve). A launch needs the owner's go-ahead (the standing rule).
- **Effects**: 10 at most. **Depends on**: S3 (a soak with movement rows and no identity would draw a company's widgets over a movement).

### S5. Organized Labor

Its own design document, and the owner's approval of its gameplay, before it is built (coordinator). What the chassis leaves it is § 10. Its effects are what § 9 leaves after the reserve.

### Later

Other movement types (each its hosted entry, its goals and holdings, its readings where the chassis's do not fit), and the militancy ladder (the owner: "the militancy ladder is important to do eventually").

**The order checked against the dependencies.** S1 needs nothing and every later slice needs its dispatcher, its readings and the reach test. S2 moves two things forward from where the brief had them: the movement actor's turn and quarter (the sibling walks must call something, and § 7.6's text set is computed from them as roots, so S3 cannot know its text without them), and the rows' script side (S2's in-game check makes a movement row, which must not land on the Firms list). S3 before S4 holds: S4's soak draws movement rows, which need their identity first. Nothing in S4 is needed earlier: until a record is made, the walks, the turn and the rows find nothing.

## 9. The effect budget (coordinator, decision 9)

At `f752426f7` the mod holds 5,729 scripted effects of a budget of 6,306 (577 to spare; § 4). The seams cost almost no effects: of the 99 walk sites in the shared modules, the six the chassis needs are siblings written inline; the hubs are values and triggers; the executive's two reads are branches inside existing effects; the text is loc, custom loc and GUI. What costs effects is the movement actor's own entry points and the host's lifecycle.

| | Scripted effects (at most) | What |
|---|---:|---|
| S1 | 0 | values, triggers, generated values and a test; the equivalence probe is a harness setup |
| S2 | 3 | `te_pa_ma_turn`, `te_pa_ma_quarter_one`, one spare |
| S3 | 2 | likely none: loc, custom loc and GUI |
| S4 | 10 | attach, suspend, the six generated mirror effects (write, read, clear, copy, the type dispatch, the stamps' shift), the self-checks' effect, one spare |
| **chassis, S1 to S4** | **15**, asked **20** | five held against what the builders find |
| reserve | 400 | 300 for the rest of the mod (other systems' work, and the Private Actors follow-ups that already wait on the ceiling), 100 for the next movement types and the militancy ladder's first slice |
| **S5, Organized Labor** | **157** | what is left; its design should aim at about 100 (the firms' Workforce is 35 effects and Politics 133, and labor needs goals, two or three holdings, a few verbs and petitions, and the state's actions on it) |

The figures move as other branches merge. Each slice's PR states its count before and after and passes preflight's `effect-count`; S5's design restates the room at the time it is written. The reserve's size is the owner's to set (§ 15, question 3).

## 10. Organized Labor: what the chassis leaves room for

Only what the chassis must anticipate; S5's design decides the rest, from the owner's words in § 1 and the ideas list another session wrote (a union local, a strike fund, a labor press, a mutual-aid hall; goals such as recognition, wages and protections, solidarity, defending jobs; a collective bargaining petition and a general strike that feeds vanilla's Strike entry rather than doubling it), which are ideas, not requirements.

- **One actor a country, hosted on vanilla's labor movement** (`movement_labor`, added to `MA_HOSTED`; the owner, § 1). It is rare early: one country had a labor movement in 1836 and 48 in 1900, since it forms only with the Labor Movement technology and the Trade Unions not marginal (§ 6). Whether the actor waits for the movement or the system creates it by script (possible whatever the creation trigger, § 6) is S5's.
- **A counterweight to the firms' Workforce chain**: welfare, strikebreaking, the company town (mild and harsh), the labor case and its Ministry of Labor term, and Favor's Keep the Peace (§ The Workforce, § Favor). Labor reads what that chain leaves on states (`te_pa_town_state`, strikebreaking's `te_pa_st_sb_until`, the wage pressure) and the Strike entry's tie; the firms' verbs stay the firms'.
- **Its holdings sit on states** (a local at a firm's seat): the company town's state pattern (state variables, the state pulse's one refresh site `te_pa_state_monthly`, the state card's lines), the holder named by its type's key and its country where a state variable will not hold the movement (the concession slot's precedent, `te_pa_cn_slot_of`). The state card's walk (`te_pa_cards_refresh`) gains its movement walk then (§ 7.3).
- **It presses a firm's holding through the rivals' pressure mechanism**: `te_pa_rv_set = { H TO WHY }` lowers that holding's ceiling and nothing else (§ Rivals), the company town's among the four. The author reference (`te_pa_rv_<h>_by`, the row's `te_pa_r_rv_<h>_by`) may then hold a movement actor and gains a kind beside it (§ 7.6); the rivals' candidate test (`te_pa_rv_candidate`: another firm of the attacker's country) gains labor as a kind of rival.
- **The firms' money already reaches movements**: campaign money for or against a movement is a signed country modifier on its pull (`te_pa_mvmoney_<type>` on `state_pop_support_<type>_mult`, through `te_pa_gen_mvm_*` and `te_pa_gen_cmv_*`). Since dues read support (§ 7.2), firms' money against labor already lowers labor's income; S5 decides whether labor's own money answers it.
- **What the chassis hands S5**: goal codes from 301 and their dispatch in `te_pa_ma_turn`; ledger lines from 360; the movement section on the tab and the window; the kind beside every reference S5 opens to a movement actor; the mirror's field lists, which S5's fields join; the reach test's roots, which S5's effects join; and the two executive dispatchers (`te_pa_sa_cost`'s backers, `te_pa_cm_pick`'s party), converted when labor first reaches them, with the movement's backing group `te_pa_ma_ig`.
- **The posture** (Favored, Tolerated, Restrained) is shared and works on a movement actor as it stands (the scope probe set one). How it meets vanilla's bolster and suppress, which cost authority, is S5's.
- **The militancy ladder** (later) has the engine's own rungs on a movement (the triggers `is_revolutionary`, `is_insurrectionary` and `is_secessionist`, and the links `civil_war` and `secession_tag`, engine docs), and the type's script can read the record (`additional_radicalism_factors` reading Grievance, for one).

## 11. Risks and how each is caught

| Risk | How it is caught |
|---|---|
| A firm's behavior changes unseen | Text equivalence of every touched firm path; the system's tests; the in-game equivalence probe for every moved value or trigger; the soak's firm figures against the last 64-year run (§ 7.7) |
| A movement actor reads 0 where a firm reads a figure, and nothing logs it (§ 5, result 2) | The reach test (direct and data-bound reads) from S1; the hand-armed reads in S1 and S2; `ma_hooks_read` from S4. No slice's acceptance rests on a clean log |
| The game hangs on load past about 8,190 scripted effects, and logs nothing; CI cannot see a hang | The caps of § 9; each PR's count; preflight's `effect-count` (`scripted_effect_budget.py --check`) |
| Adding a setup to a running game froze it for five and a half minutes | Every in-game check gives all its setups at `start` (§ 5) |
| The firms' walk order changes (who draws from a short investment pool first in `te_pa_quarter`'s retained earnings, who wins a tie for the month's petition, which firm gets which random draw) | The company walks stay as they are; movement walks come after them (§ 7.3, § 12 item 2) |
| A movement's number read as a company type's (labor is 21; 1,466 generated branches test `te_pa_g_type ?= N`) | The movement type is never stored in `te_pa_g_type` or any record field (§ 7.1); the reach test's direct class includes the type index |
| The GUI reads a company off a reference that holds a movement | Movement rows on their own list with their own types (§ 7.6); S3 before S4; S2's check does not open the tab |
| A civil war's winner loses the nation's movement actor (the winner's own war-time mirror beats the inherited one in the merge) | The repair copies the loser's mirror over the winner's (§ 7.4); `ma_revolution`, with its fallback |
| A field added to a movement actor's record is not mirrored | The `MA_MIRROR_FIELDS` / `MA_DERIVED_FIELDS` test (§ 7.4) |
| A month stamp moved twice, or not at all (the rule off while a host is gone) | The attach-and-resume rule (§ 7.4); `ma_mirror_round_trip` reads the shift |
| A timed variable never expires on a movement | None reachable today; the reach test fails on one (§ 7.4) |
| A mod update renumbers the movement types | The mirror is keyed by the type's key; no record holds the number (§ 7.1) |
| Movement actors cost time (about 1,300 movements in 1900) | Labor alone is at most one a country; the soak hosts nearly every type and its speed is read against the last run; if it is slow, the debug host takes fewer types and S5 knows the cost of each |
| Text names a firm where a movement actor appears | The reach test's text check from S3 (§ 7.6) |
| A mechanic targets a culture or a religion | `MA_HOSTED` and the debug host leave out the cultural and religious types; a test holds the list (§ 7.1) |
| A movement disbands with a petition under way | Its suspend lapses the move through `te_pa_actions_clear`, the moves' one clear path (§ 7.4) |
| A line the mod injects into a vanilla law misses the law's variants, which only the full suite checks (`test_law_variant_parity.py`) | No slice through S4 touches a law; any slice that does (S5 likely) runs that test file by name before it pushes, since the quick preflight leaves the suite out |
| A test run beside a game in play | Builders check `/home/jakef/src/.vic3te-wave/GAME_RUNNING` before any test or preflight |

## 12. Where the brief's decisions didn't hold

None of these changes approach C; each refines how a decision is carried out.

1. **Decision 1, "the type index gains a second space".** Storing a movement's type number in the company-type index would collide: 1,466 generated trigger branches and 40 hand-written lines in 14 files compare `te_pa_g_type` by number, and labor's movement number (21) is also a company type's. An offset range would avoid the collision but leave firm-only readers that test the index for "a type is known" open to a movement. And the movement numbering (`te_pa_gen_mv_n`) is outside `te_pa_gen_version`, so a stored number would go stale after a mod update that adds a movement type ahead of labor without any version check catching it; adding it to the version would lapse every firm's petition on the first load. So the type is read live and never stored, and the mirror is keyed by the type's key (§ 7.1, § 7.4).
2. **Decision 3, "a list on the country, or a pair of walks behind one parameterized effect".** Neither fits what the code allows. A list changes the firms' walk order, which is behavior: `te_pa_quarter` draws each firm's retained earnings from the investment pool in walk order, capped by what the pool holds, a month's petition goes to the first of equal scores, and a walk's random draws follow it; a list must also be rebuilt for a civil war's winner and carries dead entries. A walker effect (`te_pa_each_actor = { DO }`) cannot serve the values and triggers that walk (the side counts, the triggers among the 80 `any_company` sites, the ordered picks), and the movement's body is rarely the firm's (at the quarter it runs about half the firm's steps). So the seam is a sibling `every_political_movement` after the company walk, held by the reach test's walk table. And "every place a shared module walks" is fewer than it sounds: of the 99 sites, 6 (in 4 definitions) need a movement walk for the chassis, 41 when labor joins their module, and 37 are the firm's own (§ 7.3).
3. **Decision 2, "per-kind hooks replace the hubs".** Most hubs need no dispatcher: because the movement actor has its own turn and quarter, prosperity, the executive's temperament, owned levels and the condition are read only inside the firm's own turn and quarter, and the movement's turn writes the same record fields from its own readings (§ 7.2). One hub is read live by shared code and gets a dispatcher in S1: the Funds rate, `te_pa_funds_year`. The executive's two live reads (`te_pa_sa_cost`, `te_pa_cm_pick`) get theirs when a movement actor first reaches them (S5), which the reach test enforces. Size has no shared live reader.
4. **Decision 4, the mirror and the civil war.** Mirroring at disbanding would not be enough: when an uprising wins, 77 of the original's 110 movements (in revolutions) left with no `on_political_movement_disbanded` in the 64-year run, so the mirror is written at every sync (§ 7.4). And "rebuilt for a civil war's winner as the firms' is": the firms' records are not rebuilt (they are company variables that go with the companies; only the rows list is rebuilt). And the inherited mirror cannot simply be trusted: the rebel country hosts movement actors of its own during the war, and in the merge the winner's own variables beat the loser's (read from saves, 2026-09-25), so the repair copies the loser's mirror over the winner's from `scope:te_cw_loser` and drops the war-time records; `ma_revolution` checks it (§ 7.4).
5. **Decision 4, "list the timed marks that are not month stamps".** There is one on an actor (`te_pa_case_press_fresh`, a firm sued), and no movement actor reaches it; the other three timed variables are on the country or on states. The list is short, and the reach test keeps it so (§ 7.4).
6. **Decision 5, "the turn dispatches goals and verbs by kind".** Done at the walk, not inside `te_pa_turn`: the firm's turn keeps its text whole and the movement's turn is its own effect (§ 7.5).
7. **Decision 7, "a debug effect that evaluates both for every firm".** A harness setup does it instead: a mod effect would take an effect slot and must be added and removed in the mod, and the setup is the harness's own (§ 7.7). The reach test lands in S1, not S4, so it holds every slice.
8. **Decision 8, the order.** The movement actor's turn and quarter, and the rows' script side, move from S4 into S2 (§ 8, "The order checked"). S3 before S4 holds.
9. **Decision 6, "rows keep their containers".** Kept, with one addition: a movement actor's row sits on its own list (`te_pa_ma_rows`), so the list is the row's kind and no firm row gains a field (§ 7.6).

## 13. Left to the builders

- Every name this document does not fix, and the first-guess sizes in `te_pa_ma_values.txt` (§ 7.2), to be read against the soak and set for labor by S5.
- The reach test's implementation (§ 7.7): how it parses, caches and resolves `$X$`-built names, the allowlist's wording, keeping it fast enough for the suite. The inventory's classifier, its scripts and its twenty definitions checked by hand (its report's § "Twenty definitions checked by hand") are the starting point; the coordinator can hand them over.
- Each slice's equivalence script and its harness setups (the scope probe's `pa6_arm`, `pa6_read` and `pa6_hub` are the pattern).
- The GUI of the movement section and the movement actor's page, to `docs/guides/gui_style_guide.md`, and its tests' counterparts (`WindowWidthTest` and the binding and guard tests for the new types).
- The wording of every movement line and reworded key, through the `event-text` skill.
- The save scan's keys for the movement database (read off the soak's save).
- The play-test list's rows and self-check rows, and the system doc's section (S4) with its index row.

## 14. Calls made by the designer

Each is marked **mine** where it is made; the owner may overturn any.

1. A firm's record carries no kind (unset is a firm); a movement actor's is 2 (§ 7.1).
2. The firms' saved scope names are kept for a movement actor (`scope:te_pa_firm` and the rest) (§ 7.1).
3. The prefixes `te_pa_ma_` (movement actor), `te_pa_mam_` (its mirror) and the field `te_pa_kind`; `te_pa_mv_` was taken (§ 4).
4. The movement type is read live, never stored; another object names a movement actor by its type's key and country (§ 7.1).
5. The debug host takes every type but the cultural and religious ones, which are never hosted (§ 7.1).
6. Dues: support × GDP × 0.0025, halved while suppressed, new money that touches no pool (§ 7.2).
7. Health: growing at a fifth's rise in support since the last turn, weakening below 3% support and falling (§ 7.2).
8. The voice: the most popular supporting character, else the leader of the group it influences most (§ 7.2).
9. Its group: the influenced group with the most clout (§ 7.2).
10. The seat: the capital (§ 7.2).
11. The walk seam: sibling walks after the company walk, not a list and not a walker effect (§ 7.3).
12. The mirror: the lasting fields only, keyed by the type's key, written at every sync, so at most a quarter is lost to an uprising's win (§ 7.4).
13. Attach at the monthly pulse only, not on `on_political_movement_formed` (§ 7.4).
14. While its host is gone the record waits, with no expiry, and its stamps move on at attach (§ 7.4; § 15, question 1).
15. On a revolutionaries' win, the loser's mirror is copied over the winner's and the winner's war-time records of those types are dropped; where the loser held none for a type, or does not resolve, the winner's own record stands (§ 7.4), from the standing rule that the winner continues the nation.
16. Movement actors' rows on their own list, drawn by their own types; the tab's movement section after Standing Orders, the window's above the firms (§ 7.6, § 8 S3; § 15, question 2).
17. Ledger codes: movement goals from 301, the chassis's movement lines 340 to 359, labor's from 360; the actor's kind on a ledger entry only for a movement actor (§ 7.5, § 7.6).
18. The reach test in S1; the movement's turn, quarter and rows' script side in S2 (§ 8).
19. The equivalence probe as a harness setup on the 64-year run's 1900 save (§ 7.7).
20. The effect caps and the reserve (§ 9; § 15, question 3).

## 15. Questions for the owner

Only the owner can answer these. Each has a working answer the builders can use until the owner says otherwise, so none blocks S1 to S4.

1. **While its host movement is gone, should a movement actor's record wait for ever, or fade?** Working answer: it waits, whole, with no expiry, and comes back as it was when a movement of its type forms again (§ 7.4; the game-rule precedent, where switching off pauses and switching on resumes). The alternative is a decay of Funds and Connections over the years away, or an expiry after N years, after which a re-formed movement starts afresh. Labor's own movement can disband for decades (a quarter of movements live over 296 months; a quarter under 13).
2. **Where do movement actors show?** Working answer: a section of their own on the Private Actors tab, after Standing Orders and before Firms, shown only while one exists, and their own heading above the firms in the window's list (§ 8, S3). The alternative is mixing them into the Firms roster, which the design avoids because the roster's counts and common goal are about firms.
3. **Is the reserve the right size?** Working answer: of the 577 scripted effects left under the load ceiling, 20 for the chassis, 300 kept for the rest of the mod, 100 for the next movement types and the militancy ladder's first slice, which leaves Organized Labor about 157, its design aiming at about 100 (§ 9).
4. **Should dues be new money?** Working answer: yes. A movement actor's income is its support × the country's GDP × a small share, taken from no one (the second pass's § 6.1 says a union's Funds never touch the investment pool) (§ 7.2). The alternative is to debit it from something: the country's budget, or the pops who support the movement (a cost to their wealth, which would make it a mechanic on pops).
5. **What is a movement actor called on screen?** Working answer: its movement's own name as vanilla gives it (for labor, the name vanilla shows for the country's labor movement), with the movement's icon and tooltip (§ 7.6). The alternative is a name of its own (a union congress, a federation of labor), generated or chosen per country, which S5 would have to supply.
