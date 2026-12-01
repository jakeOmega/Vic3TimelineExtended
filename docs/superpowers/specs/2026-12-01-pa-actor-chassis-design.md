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
| Loc: `SCOPE.sPoliticalMovement('<name>').GetName` | vanilla files (`content_2_l_english.yml`, `laws_police.3.d`) | |
| A movement has no state link, no executive, no money pool and no sector: its links are `civil_war`, `culture`, `ig`, `most_desired_law`, `owner`, `religion`, `secession_tag` and `type`; `capital` takes a country, `executive` a company, and `investment_pool` is a country's | engine docs (`docs/engine/event_targets_summary.txt`, `triggers_summary.txt`) | |
| A revolution's winner inherits the loser's country variables; whether the loser's or the winner's own same-named variables survive where both exist | the first: the mod's standing rule (`CLAUDE.md`, "the winner continues the nation"); the second: **unread** | The S4 self-check `ma_revolution` and its fallback (§ 7.4) |

## 7. The design

### 7.1 The actor and its kind (coordinator, decision 1)

### 7.2 Per-kind hooks (coordinator, decision 2)

### 7.3 The walks (coordinator, decision 3)

### 7.4 The record outlasts its host (coordinator, decision 4)

### 7.5 Modules: shared or the firm's own (coordinator, decision 5)

### 7.6 Identity and text (coordinator, decision 6)

### 7.7 Firms do not change, and a silent zero does not pass (coordinator, decision 7)

## 8. The slices (coordinator, decision 8)

## 9. The effect budget (coordinator, decision 9)

## 10. Organized Labor: what the chassis leaves room for

## 11. Risks and how each is caught

## 12. Where the brief's decisions didn't hold

## 13. Left to the builders

## 14. Calls made by the designer

## 15. Questions for the owner
