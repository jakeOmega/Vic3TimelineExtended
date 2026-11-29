# Private Actors Second Pass: Rules and Window Implementation Plan

> **For agentic workers:** each task below goes to one Opus subagent on the branch named under **Where**. Read the
> spec sections a task names before writing anything. This plan fixes names, storage, the seam between the two
> tracks and the tests that prove each task; it does not repeat the spec's reasons. Steps use checkbox (`- [ ]`)
> syntax for tracking.

**Goal:** A firm's power, money and holdings follow conditions a player can read (Market Power, Funds as its own
money, strength bought under a ceiling), and a window per firm, a petition box and a state card show them.

**Spec:** `docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md`. Section numbers below (§ N)
are that document's. The system as built: `docs/systems/mod_systems/private_actors.md`.

**Architecture:** Two tracks, two pull requests. **Rules** changes what a firm's turn and quarter compute (script
and the generator) and copies every new figure onto the firm's row container. **Window** is GUI, loc, concepts
and scripted GUIs that read those row fields. The seam between them is the table under Global Constraints, fixed
here before either track writes code. The spec's tracks 3 (Concessions) and 4 (Icons) get plans of their own once
Rules has merged.

**Tech stack:** Paradox script (Victoria 3 1.15.2), the Python generator `scripts/generators/gen_private_actors.py`
with its config, pytest tests over the parsed script, `organize_loc.py`, `scripts/preflight.py`, and for the
window `python3 -m game_qa gui-show` on a copy of the owner's save.

**Who does what** (the owner, 2026-11-28): the coordinating session wrote this plan, dispatches each task to an
Opus subagent, reads each task's diff, and alone launches the game. A subagent commits by path, pushes after its
first piece stands, and ends with a report (what it built, deviations and why, self-checks added, what it could
not verify) as its final message.

**Where:**

| Track | Worktree | Branch | Base |
|---|---|---|---|
| Rules | `/home/jakef/src/vic3te-pa-rules` | `pa-rules` | `origin/main` at `7fe8c21a6` plus this plan and the spec |
| Window | `/home/jakef/src/vic3te-pa-window` | `pa-window` | the same |

Both are sparse worktrees (`docs/guides/git_workflow.md`, "Parallel checkouts"), made by the coordinator. Each
track's tasks run one after another in its worktree; the two tracks run side by side.

## Global Constraints

- **Everything stays behind `te_pa_on`.** No `has_game_rule` for the rule anywhere else.
- **Secrecy against the state** (first spec § 4.6) holds on every new surface: a secret holding's strength,
  ceiling, price and upkeep are copied to the row only as the state knows them (0 while secret), as
  `te_pa_cartel_shown_value` does today. A tooltip inside a row or a page reads the row or page's own datacontext.
- **Never hand-edit a generated file** (`te_pa_gen_*`, `te_pa_generated_l_english.yml`): change
  `gen_private_actors.py` or `private_actors_config.py` and run
  `.venv/bin/python scripts/generators/gen_private_actors.py`.
- **Every new number is a named value** in the area's `te_pa_<area>_values.txt`, with a comment saying it is a
  first guess. No literal in an effect.
- **A scripted effect or trigger call passes exactly the `$X$` names its callee uses.** A changed signature means
  every caller changes in the same commit.
- **The dynamic-modifier pattern** for any modifier with a multiplier: removed, then added, from one refresh site.
- **Engine facts nobody has verified** ship with a once-a-game `TE_SELF_CHECK OK|BROKEN <name>` line and a row in
  `docs/testing/private-actors-playtest.md` naming the fallback (spec § 7).
- **A save from the first version** must run without a script error: a reader of a new variable treats unset as
  its fallback (the `te_pa_v_<name>` pattern in `te_pa_core_values.txt`).
- **Loc** is American English; after adding keys run `python3 organize_loc.py` and commit everything it changes.
  Every `.txt`, `.gui` and `.yml` starts with exactly one UTF-8 BOM. Tabs in brace files.
- **Commits**: stage by path, never `-a`; one theme a commit; signed
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` by a subagent. Push after the first piece stands.
- **Python** in a worktree is the main checkout's: `PY=/home/jakef/src/Vic3TimelineExtended/.venv/bin/python`
  wherever a command below says `.venv/bin/python`. The coordinator copies `paths.local.json` in.
- **Tests**: `timeout 300 .venv/bin/python -m pytest test_<name>.py -q` for a file;
  `timeout 600 .venv/bin/python scripts/preflight.py --changed --jobs 8` before handing back. **Run no test,
  audit or preflight while the coordinator has said a game is running**; write code and wait for the word.
- **The player guide** (`docs/player_guide/03-economy.md`, § Private actors) is updated at its present depth by
  the task that changes what it says, and the PDF rebuilt (`timeout 300 .venv/bin/python
  scripts/build_player_guide.py`) and committed with it.
- **Scratch and large files** go under `/mnt/d/vic3te-data/pa-second-pass/<task>/`, never `/tmp`.

### The seam: what Rules writes and Window reads

A firm's own variables, written at its turn or quarter, each copied to its row by `te_pa_row_sync` under the row
name beside it. Window reads only the row names. Holdings `<h>`: `cartel`, `reg`, `press`, `found`, `town`, `lab`.

| Firm variable | Row copy | Meaning |
|---|---|---|
| `te_pa_power` | `te_pa_r_power` | Market Power, 0–1 (§ 6.2) |
| `te_pa_hold`, `te_pa_reach` | `te_pa_r_hold`, `te_pa_r_reach` | its two factors, 0–1 |
| `te_pa_reach_tariff`, `te_pa_reach_world`, `te_pa_reach_adv` | `te_pa_r_reach_tariff`, `_world`, `_adv` | Reach's three parts, 0–1; Reach is the largest |
| `te_pa_world_share`, `te_pa_export_adv` | `te_pa_r_world_share`, `te_pa_r_export_adv` | the raw readings behind two of Reach's parts (added 2026-11-29): its market's share of the world's production of its main output, 0–1 (the part is its square root), and its home's relative export advantage in it, par 0 (unset where the generator read none); unset on the row until the firm's first turn on this build, so the hovers say "not read yet" |
| `te_pa_own_levels`, `te_pa_mkt_levels`, `te_pa_imp_share` | `te_pa_r_own_levels`, `_mkt_levels`, `_imp_share` | owned levels of its types, the market's levels of them, imports over consumption of its good |
| `te_pa_<h>_ceil` | `te_pa_r_<h>_ceil` | the holding's ceiling, 0–100 (§ 6.3) |
| `te_pa_<h>_price` | `te_pa_r_<h>_price` | the next point's price (pounds; Connections for `reg`) |
| `te_pa_<h>_upk` | `te_pa_r_<h>_upk` | its upkeep a quarter (the same units) |
| `te_pa_<h>_st` | `te_pa_r_<h>_st` | 0 sound, 1 unpaid last quarter, 2 above its ceiling |
| `te_pa_inc_<src>_y` | `te_pa_r_inc_<src>` | Funds income over the firm's last turn-year, by source `ret` (retained earnings), `rent` (the cartel's part of them), `conc` (concessions' privilege, paid by their hosts), `relief`, `other`, `trade` (a trading post's frontier trade, new money: the Concessions track's C3) |
| `te_pa_out_<use>_y` | `te_pa_r_out_<use>` | Funds spent over that year, by use `points`, `upkeep`, `found` (foundings), `camp` (campaigns and patronage), `tech` (research and theft), `labor` (welfare and strikebreaking), `abroad` (bribes, hired men, opening a concession), `other` |
| `te_pa_conn_in_y`, `te_pa_conn_out_y`, `te_pa_conn_spent_y`, `te_pa_conn_ev_y` | `te_pa_r_conn_in`, `_conn_out`, `_conn_spent`, `_conn_ev` | Connections over that year: inflow, fading, spent on verbs, won or lost by events (wagers, answers) |
| `te_pa_stand_anchor_now`, `te_pa_stand_ev_y` | `te_pa_r_stand_anchor`, `te_pa_r_stand_ev` | where Standing is drifting to, and what events moved it that year |
| `te_pa_sn_cartel`, `te_pa_sn_town`, `te_pa_sn_climate`, `te_pa_sn_employ`, `te_pa_sn_wage`, `te_pa_sn_price` | `te_pa_r_sn_cartel`, `te_pa_r_sn_town`, `te_pa_r_sn_climate`, `te_pa_r_sn_employ`, `te_pa_r_sn_wage`, `te_pa_r_sn_price` | Standing's neutral value term by term, in points, signed, as the state knows it, written each quarter (added 2026-11-29, the owner's four sources beside the cartel's and the town's): the cartel −0.2 × its known strength, the town −10 harsh or +5 mild, the political climate ±10, employment 0 to +10, wages ±5, the price of its good −10 to +5. 50 plus the six, held to 0–100, is the neutral value |
| `te_pa_sn_found`, `te_pa_wage_share` | `te_pa_r_sn_found`, `te_pa_r_wage_share` | the foundation's floor (the Standing it holds the firm up to, its strength; 0 with none), and the wage share at its works, 0–1, measured at its turn (0 with no reading, when the wage term is 0 too) |
| `te_pa_bd_<term>` | `te_pa_r_bd_<term>` | each Boldness term in points, signed: `base`, `temper`, `swing`, `griev`, `power`, `funds`, `attach`, `cn`, `reach` (they sum to `te_pa_r_ladder_bold` before its clamp) |
| `te_pa_n_<g>` | `te_pa_r_n_<g>` | each goal's chance this turn, −5 to +5, already in its score (added 2026-11-29, the owner's randomness): goals `inputs`, `market`, `abroad`, `law`, `dominance`, `labor`, `tech`, `survival`; 0 for a goal with no pressure |
| `te_pa_hq_state` | `te_pa_r_hq_state` | the real headquarters' state (a state scope), unset when none was found |
| `te_pa_seat_hq` | `te_pa_r_seat_hq` | 1 when the seat (the works' state, the first version's pick) is also the headquarters' state |
| `te_pa_reach_local` | `te_pa_r_reach_local` | 1 when its main output cannot be traded: Reach is 1 and its three parts are not read |

A concession's four figures live on its state slot (`te_pa_c<N>_ceil`, `_price`, `_upk`, `_st`) and are copied to
its Abroad row as `te_pa_ab_ceil`, `te_pa_ab_price`, `te_pa_ab_upk`, `te_pa_ab_st`.

Existing row fields stay as they are. `te_pa_r_share` stays written (it is Hold's ownership ratio, owned over
market levels) until the Window track removes its last reader.

Global, written by the system's yearly pulse beside `te_pa_gen_tech_cache`: `te_pa_world_factor` (how many times
richer the world is than in 1836) and `te_pa_wp_<good key>` (the world's production of a good).

## Review Focus

1. **A firm whose headquarters cannot be found** (a new company before its building exists, a headquarters in a
   state that left the country, a company type the generator does not know): Market Power must fall back to
   today's ladder estimate and never divide by zero. Pinned in Task R1.
2. **A good nobody consumes, trades or makes** (gold, a service, a new good early on): import share 0, world
   share 0, no division by zero, Reach from the tariff alone. Pinned in Task R1.
3. **A save from the first version**: a holding above its new ceiling wears down at 5 a year and is never zeroed;
   a firm before its first turn on the new build keeps its cartel until Market Power has been read once. Pinned in
   Task R2.
4. **An empty or disabled investment pool** (a country under Command Economy, a pool at zero): retained earnings
   are what the pool gave, never below zero, and nothing is debited at the cap. Pinned in Task R3.
5. **A petition answered from its box on the day its event would fire, or twice**: one answer only, the move
   cleared before the answer's effects, no event afterwards. Pinned in Task W1.

---

# Track 1: Rules

Order matters for the overnight run: R1 and R2 carry the balance, so they come first.

### Task R1: The headquarters, owned levels and Market Power

**Spec:** §§ 6.2, 6.4, 7.

**Files:**
- Modify: `scripts/generators/gen_private_actors.py`, `scripts/generators/private_actors_config.py`
- Modify: `common/script_values/te_pa_core_values.txt`, `te_pa_goals_values.txt`, `te_pa_trust_values.txt`,
  `te_pa_protect_values.txt`; `common/scripted_triggers/te_pa_trust_triggers.txt`,
  `te_pa_actions_triggers.txt`; `common/scripted_effects/te_pa_core_effects.txt`, `te_pa_goals_effects.txt`,
  `te_pa_trust_effects.txt`, `te_pa_debug_effects.txt`; `common/on_actions/te_pa_on_actions.txt`
- Modify (minimal, so the tab does not lie before Window lands): the loc of reason 51, the detail's "Sector
  Share" line and the threshold notice, to say Market Power
- Regenerate: the `te_pa_gen_*` files
- Test: `test_private_actors_power.py` (new), `test_gen_private_actors.py`

**Interfaces:**
- Produces (generated, company scope unless said): `te_pa_gen_hq_find` (effect: saves `scope:te_pa_hq` when the
  owner holds a building of the type's own headquarters type, `building_` + the company type key);
  `te_pa_gen_own_levels` (value: the sum of `num_building_assets_of_type` over the type's building types, in
  `scope:te_pa_hq`); `te_pa_gen_mkt_levels` (value: those types' levels over every country of the home market);
  `te_pa_gen_world_prod_cache` (effect, no scope: writes global `te_pa_wp_<good>` for every good a sector makes,
  from `market_goods_production` over `every_market`); `te_pa_gen_world_share` (value: the home market's
  production of the type's main output over its `te_pa_wp_`, 0 with none); `te_pa_gen_export_adv` (value: the
  main output's `relative_export_advantage` at the home market capital's state goods, −1 with none);
  `te_pa_gen_imp_share` (value: `market_goods_imports` over `market_goods_consumption` of the main output, 0 with
  no consumption).
- Produces (hand-written): `te_pa_read_power` (effect, the turn, after `te_pa_gen_assess`: writes every Market
  Power variable of the seam); `te_pa_v_power` (value: `te_pa_power`, or `te_pa_share` while unset);
  `te_pa_read_seat` now prefers `scope:te_pa_hq`'s state and writes `te_pa_seat_hq`.
- Named values (first guesses, `te_pa_core_values.txt`): `te_pa_reach_world_full = 0.25`,
  `te_pa_reach_adv_lo = -0.3`, `te_pa_reach_adv_hi = 0`, `te_pa_reach_tariff_step = 0.3334` (a level),
  `te_pa_reach_closed = 1` (Isolationism, the Canton System, Sakoku).

- [ ] **Step 1: Write the failing tests** in `test_private_actors_power.py`:
  - `test_every_known_type_has_its_headquarters_lookup`: for each company type the generator covers, the
    generated `te_pa_gen_hq_find` holds a branch testing `is_building_type = building_<type key>`.
  - `test_own_levels_sum_the_types_building_types`: for three named types (`company_kouppas`,
    `company_basic_fabrics`, `company_hbc`), `te_pa_gen_own_levels`' branch names exactly the type's building
    types from the merged company type.
  - `test_power_is_hold_times_reach`: `te_pa_read_power` writes `te_pa_power` as `te_pa_hold` × `te_pa_reach`,
    `te_pa_reach` as the largest of the three parts, and `te_pa_hold` as own over market levels (max 1) times
    one minus the import share, each clamped to 0–1.
  - `test_no_headquarters_falls_back` (Review Focus 1): with no `scope:te_pa_hq`, `te_pa_own_levels` is
    `te_pa_levels` (the ladder) and `te_pa_seat_hq` is 0; every divide in the power values has a `min` floor on
    its divisor.
  - `test_untraded_good_reads_zero_not_error` (Review Focus 2): the import-share, world-share and advantage
    values each guard their read (`?=` on the market goods or state goods, a floor on the divisor).
  - `test_share_no_longer_decides_power`: none of `te_pa_p_dominance_value`, `te_pa_cartel_threshold` tests in
    `te_pa_trust_triggers.txt`, the cartel's end test, the cartel's cap, the 40% notice, `te_pa_sa_ai_target`
    and `te_pa_ld_strength_value` reads `te_pa_v_share`; each reads `te_pa_v_power`.
  - `test_the_yearly_pulse_writes_the_world_caches`: `on_yearly_pulse`'s effect calls
    `te_pa_gen_world_prod_cache` and sets `te_pa_world_factor`, and the first monthly pulse with the rule on
    fills both once, as it does the technology cache.
- [ ] **Step 2: Run them; expect each to fail** on a missing name.
- [ ] **Step 3: Generator.** Add the six generated pieces above to `gen_private_actors.py`, each a function of
  the `Plan`'s sectors beside `te_pa_gen_seat_pick`; the version CRC takes no new list.
- [ ] **Step 4: Script.** `te_pa_read_power`, the seat's preference, the world caches in the yearly pulse, and
  the swap of every power reader in the list of `test_share_no_longer_decides_power`. Reason 51's value becomes
  `te_pa_v_power`. Self-check `firm_hq` reports which path found the seat; a new self-check `power_parts` logs,
  for the first firm with a headquarters, own levels, market levels, the three Reach parts and the raw advantage.
- [ ] **Step 5: Regenerate, run the new file and `test_gen_private_actors.py`, `test_private_actors.py`,
  `test_private_actors_trust.py`; fix what the swap broke in their pins** (a pin on share × 125 becomes one on
  power × 125).
- [ ] **Step 6: Commit and push.**

### Task R2: Strength is bought, kept and capped

**Spec:** § 6.3.

**Files:**
- Create: `common/scripted_effects/te_pa_strength_effects.txt`, `common/script_values/te_pa_strength_values.txt`
- Modify: the six holdings' quarter effects (`te_pa_cartel_quarter`, `te_pa_reg_quarter`, `te_pa_found_quarter`
  in `te_pa_trust_effects.txt`; `te_pa_press_quarter` in `te_pa_politics_effects.txt`; `te_pa_lab_quarter` in
  `te_pa_tech_effects.txt`; `te_pa_town_quarter` in `te_pa_workforce_effects.txt`), `te_pa_cn_slot_quarter` in
  `te_pa_abroad_effects.txt`, their values files, `te_pa_quarter` and `te_pa_turn` in `te_pa_core_effects.txt`,
  `te_pa_row_sync`, the Abroad row's copy; `te_pa_spend_funds` and its 22 callers in seven files (the new `USE`)
- Test: `test_private_actors_strength.py` (new)

**Interfaces:**
- Consumes: `te_pa_v_power`, global `te_pa_world_factor` (R1).
- Produces: `te_pa_spend_funds = { AMOUNT = <value> USE = <use> }` (today's effect with a second argument: it
  also adds the sum to `te_pa_out_<use>_acc`; `<use>` from the seam's list; every caller passes it);
  `te_pa_strength_step = { H = <holding> }` (effect, company scope: writes `te_pa_<h>_ceil`,
  `_price`, `_upk`; pays upkeep or marks unpaid and takes the unpaid loss; wears a holding above its ceiling down
  by `te_pa_over_ceiling_year / 4`; then buys points); `te_pa_strength_rollover` (effect, the turn, after
  `te_pa_act`: buys past the half-income limit when `te_pa_short_of_funds` is unset);
  `te_pa_<h>_ceiling_value`, `te_pa_<h>_base_price`, `te_pa_<h>_base_upkeep` (named values a holding, in the
  holding's own values file); `te_pa_point_factor` and `te_pa_upkeep_factor` (values of a strength held in
  `te_pa_st_s`); `te_pa_world_factor_value` (the global, 1 while unset).
- Named values (`te_pa_strength_values.txt`): `te_pa_point_curve_div = 25` (price factor 1 + (s/25)²),
  `te_pa_upkeep_curve_div = 25` (upkeep factor 1 + s/25), `te_pa_buy_income_share = 0.5`,
  `te_pa_buy_reserve_years = 1`, `te_pa_buy_points_quarter = 3`, `te_pa_over_ceiling_year = 5`,
  `te_pa_cartel_unpaid_year = 5`, `te_pa_reg_base_price = 1` (Connections), `te_pa_ceiling_base = 40`,
  `te_pa_ceiling_posture = 20`, `te_pa_ceiling_rivals = 0` (the slot of issue #2160).
- The ceilings' terms are § 6.3's table, one named value a term. The concession's legal-basis term is 0 here
  (the Concessions track sets it).
- Base prices and upkeeps: derive them from
  `/mnt/d/vic3te-data/pa-balance-2026-11-28/data/world_firms.csv` to § 6.3's target (the snapshot's median
  income holds two holdings near 30, the upper quartile's two near 50, 100 needs the top twentieth), in 1836
  pounds; put the working in the values file's header comment.

- [ ] **Step 1: Write the failing tests** in `test_private_actors_strength.py`:
  - `test_point_price_table`: evaluating the price factor's arithmetic at 0, 25, 50, 75, 100 gives 1, 2, 5, 10,
    17; the upkeep factor gives 1, 2, 3, 4, 5 (the test reads the two values' structure and computes them).
  - `test_every_holding_has_its_three_values_and_takes_the_step`: for each of the six, the ceiling, base price
    and base upkeep values exist and its quarter effect calls `te_pa_strength_step` with its token; the old
    `te_pa_<h>_growth_year` values and `_after_growth` values are gone and nothing reads them.
  - `test_buying_is_bounded`: the buying loop is a fixed `while = { count = te_pa_buy_points_quarter }` or as
    many literal steps; it spends through `te_pa_spend_funds` with `USE = points`; it stops at the ceiling, at
    the half-income limit and at the reserve.
  - `test_every_spend_names_its_use`: every call of `te_pa_spend_funds` in `common/` passes `AMOUNT` and a
    `USE` from the seam's list.
  - `test_regulator_is_paid_in_connections`: `H = reg` changes `te_pa_conn` and never `te_pa_funds`.
  - `test_above_ceiling_wears_down_never_zeroes` (Review Focus 3): the over-ceiling branch subtracts
    `te_pa_over_ceiling_year / 4`, floors at the ceiling, and no branch sets a strength to 0 because of a
    ceiling.
  - `test_cartel_waits_for_the_first_power_read` (Review Focus 3): the cartel's end test and its ceiling read
    `te_pa_v_power`, whose fallback is `te_pa_share`.
  - `test_rollover_waits_on_the_shortage_mark`: every `te_pa_can_<verb>` trigger that tests Funds has a twin
    path that sets `te_pa_short_of_funds` when the verb was open in all but money, the turn clears the mark
    before `te_pa_act`, and `te_pa_strength_rollover` buys only while it is unset.
  - `test_secret_holdings_copy_nothing`: the row's `_ceil`, `_price`, `_upk`, `_st` for the cartel and the
    regulator go through the shown-value pattern.
- [ ] **Step 2: Run them; expect each to fail.**
- [ ] **Step 3: Implement** `te_pa_strength_effects.txt` and `te_pa_strength_values.txt`, then convert each
  holding's quarter effect to the step, keeping every side effect it has today (the cartel's ledger marks at 50,
  80 and 100, its modifier refresh, a town's kind, a laboratory's modifier, the concession's rival and Trouble).
  Order in `te_pa_quarter`'s walk: income (`te_pa_accrue`) moves before the holdings' steps.
- [ ] **Step 4: Run the new file and every `test_private_actors_*.py`; fix the pins the conversion broke.**
- [ ] **Step 5: Commit and push.**

### Task R3: Funds are the firm's own money

**Spec:** § 6.1.

**Files:**
- Modify: `te_pa_core_values.txt` and `te_pa_core_effects.txt` (accrual), `te_pa_trust_effects.txt`
  (`te_pa_spend_funds`, the levy), `te_pa_relief_effects.txt` and `te_pa_relief_values.txt` (the relief line's
  credit), `te_pa_protect_effects.txt` (compensation), the loc that calls Funds a claim (`te_pa_how_currencies` and the currency tooltips), the Help page
- Test: `test_private_actors_funds.py` (new); `test_private_actors_trust.py` (its pin on who writes
  `te_pa_funds`)

**Interfaces:**
- Consumes: `te_pa_spend_funds = { AMOUNT USE }` (R2), which here loses its debit of the investment pool.
- Produces: `te_pa_income = { AMOUNT = <value>
  SRC = <src> }` (the one place Funds rise: adds to `te_pa_funds` and `te_pa_inc_<src>_acc`);
  `te_pa_retain_quarter` (effect, in `te_pa_accrue`: the quarter's retained earnings, taken from the owner's
  investment pool, capped at what it holds and at the room under `te_pa_funds_cap`, credited through
  `te_pa_income` as `ret`, with the cartel's part as `rent`); `te_pa_tally_year` (effect, the turn: copies each
  `_acc` to its `_y` and zeroes it).

- [ ] **Step 1: Write the failing tests** in `test_private_actors_funds.py`:
  - `test_spending_never_touches_the_pool`: `te_pa_spend_funds` holds no `add_investment_pool`.
  - `test_funds_rise_only_through_income`: outside `te_pa_income`, `te_pa_spend_funds`, the record's start and
    the cap's clamp, nothing writes `te_pa_funds`.
  - `test_retained_earnings_come_out_of_the_pool` (Review Focus 4): `te_pa_retain_quarter` debits the owner's
    pool by the sum it credits, the sum is floored at 0 and capped at the pool's holding and at the cap's room,
    and it is 0 under `te_pa_private_ownership_ended`.
  - `test_relief_and_compensation_skip_the_pool`: neither path calls `add_investment_pool`.
  - `test_the_levy_goes_to_the_treasury`: the levy takes from the firm through `te_pa_spend_funds` with
    `USE = other` and adds the same sum to the treasury.
  - `test_no_text_calls_funds_a_claim`: no `te_pa_` loc value contains "claim on".
- [ ] **Step 2: Run them; expect each to fail.**
- [ ] **Step 3: Implement.** Self-check `funds_retained`: at the first retained quarter of £1 or more, the
  pool's holding before and after, OK when it fell by the sum (fallback, spec § 7 fact 6: the debit at the
  firm's turn).
- [ ] **Step 4: Run the new file and every `test_private_actors_*.py`.**
- [ ] **Step 5: Commit and push.**

### Task R4: Scales, the ledger and the remaining row fields

**Spec:** § 6.7, and the seam's Connections, Standing and Boldness rows.

**Files:**
- Modify: `te_pa_protect_values.txt` and `te_pa_relief_values.txt` (Boldness), `te_pa_core_values.txt`
  (Standing's anchor), `te_pa_ledger_effects.txt`, `te_pa_politics_effects.txt` (the callers of verbs 43 and
  44), `te_pa_core_effects.txt` (`te_pa_row_sync`), `scripts/generators/gen_ai_probe.py` only if a ledger code
  changes (none should)
- Test: `test_private_actors_scales.py` (new)

**Interfaces:**
- Produces: the nine `te_pa_bd_<term>` values and variables, summing to the unclamped ladder Boldness;
  `te_pa_ledger_add_replacing = { VERB = <code> KNOWN = <0|1> }` (as `te_pa_ledger_add`, but it rewrites the
  firm's newest entry of that verb and known flag, adding the size, where one exists);
  the Connections and Standing tallies of the seam.
- Values (§ 6.7): Boldness base 40, temperament ± 25, Grievance 8, Market Power 20, Funds against the treasury
  up to 10, Attachment 15; Standing's anchor less a fifth of the cartel's strength as the state knows it, less
  10 for a harsh town, plus 5 for a mild one.

- [ ] **Step 1: Write the failing tests**: `test_boldness_terms_sum_to_the_total`,
  `test_boldness_reads_power_not_share`, `test_standing_anchor_reads_the_cartel_as_known` (a secret cartel
  moves nothing a player could trace), `test_patronage_and_campaign_lines_replace`,
  `test_every_seam_field_is_written_by_row_sync` (each row name in this plan's seam table is set in
  `te_pa_row_sync` or the Abroad copy).
- [ ] **Step 2: Run them; expect each to fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run the new file, `test_private_actors.py`, `test_ai_probe.py`.**
- [ ] **Step 5: Commit and push.**

### Task R5: The scanner, the docs and the guide

**Spec:** §§ 8, 9; issue #2159.

**Files:**
- Create: `scripts/analysis/pa_save_scan.py`, `test_pa_save_scan.py`
- Modify: `docs/systems/mod_systems/private_actors.md` (Currencies, Goals, The Trust and each holding's
  paragraph, a "Later work" list naming #2160), `docs/systems/mod_systems.md` if a `##` is added,
  `docs/testing/private-actors-playtest.md`, `docs/guides/scripting_best_practices.md` (the headquarters and
  asset-count facts of spec § 7, correcting "Nor does any link lead from a company to its own headquarters'
  state"), `docs/guides/python_tools.md` (the scanner), `docs/player_guide/03-economy.md` and the PDF

**Interfaces:**
- Produces: `pa_save_scan.py <save.v3> [--tag TAG] [--csv OUT]`: prints § 9's readings (firms, by goal, each
  holding's holders and how many at 100, Boldness at 100, Standing at exactly 50, Market Power's quartiles,
  concessions and their Trouble) from a binary save. It is the scratch scanner
  `/mnt/d/vic3te-data/pa-balance-2026-11-28/scripts/extract.py` with `common.py` and `indices.py` brought into
  the repo's style, reading the generated index tables of the checkout it runs in.

- [ ] **Step 1: Write `test_pa_save_scan.py`**: the table printer on a small hand-built record set gives the
  counts by goal and by holding; the company and container record readers parse a fixture cut from the 1882
  save's first two company records (kept under 50 KB in `test_data/`).
- [ ] **Step 2: Run it; expect failure. Implement. Run it; expect a pass**, then run the tool on
  `/mnt/d/vic3te-data/pa-balance-2026-11-28/data/rome1882.gamestate.bin`'s save and check its figures against
  spec § 2's table.
- [ ] **Step 3: The docs and the guide**, then `timeout 1500 .venv/bin/python scripts/preflight.py`.
- [ ] **Step 4: Commit and push. Write the pull request body** to
  `/mnt/d/vic3te-data/pa-second-pass/rules_pr_body.md`: what changed, the "Player guide" line, an "Intended
  balance" section with spec § 9's table (the after column left for the run), the self-checks added.

---

# Track 2: Window

Window is built against the seam. Before Rules merges, a row field that does not exist yet reads 0 in the GUI, so
every page must draw sensibly at 0. The coordinator shows each task's types in game.

### Task W1: Keywords, the petition box and its answers, the compact roster

**Spec:** § 6.6 (reasons, the petition, the tab).

**Files:**
- Modify: `gui/te_pa_widgets.gui`, `common/scripted_guis/te_pa_sguis.txt`,
  `common/scripted_effects/te_pa_moves_effects.txt`, `common/scripted_triggers/te_pa_moves_triggers.txt`,
  `common/game_concepts/extra_concepts.txt`, `common/customizable_localization/te_pa_custom_loc.txt`,
  `localization/english/` (through `organize_loc.py`)
- Test: `test_private_actors_window.py` (new), `test_private_actors_tab.py`, `test_private_actors_moves.py`

**Interfaces:**
- Produces: concepts `concept_te_pa_reason_<key>` for the sixteen keywords of § 6.6, and
  `te_pa_reason_keyword` (custom loc on the row: the concept link for its reason code); `te_pa_petition_box`
  (GUI type, datacontext a Country: shown while `te_pa_move_firm` is set; who asks, for what, months left, what
  the posture's default will be, three buttons); scripted GUIs `te_pa_move_grant_sgui`,
  `te_pa_move_stand_sgui`, `te_pa_move_refuse_sgui` (root the player's country; `is_valid` a move under way that
  is its own firm's; effect `te_pa_move_answer_now = { SHAPE = grant|stand|refuse }`);
  `te_pa_move_answer_now` (effect, country scope: saves the firm and target, **clears the move first**, then
  runs the kind's branch exactly as its end event's option does, opening the kind's second event where the
  option does); `te_pa_firm_row` reduced to one line with `te_pa_firm_open_button` (sets the client-side keys
  `te_pa_actor_focus` to the firm's name and `te_popup` or the window's own key, Task W2).
- The box, its buttons and the roster's petition mark read the country's move variables live, never the row.

- [ ] **Step 1: Write the failing tests**:
  - `test_every_reason_code_has_a_keyword_concept` (each code in `te_pa_goals_effects.txt`'s header maps to a
    concept that has a name and a `_desc`).
  - `test_answer_now_clears_before_it_answers` (Review Focus 5): in `te_pa_move_answer_now` the call of
    `te_pa_move_clear` precedes every answer effect, and each kind's branch calls the same
    `te_pa_answer_<kind>_<shape>` its end event's option calls.
  - `test_a_cleared_move_cannot_be_answered_again`: each scripted GUI's `is_valid` needs `te_pa_move_firm` set,
    and `te_pa_move_monthly` fires no end event once the move is cleared.
  - `test_the_petition_box_reads_live`: no binding in `te_pa_petition_box` reads a `te_pa_r_` field.
  - `test_the_roster_row_has_no_detail`: `te_pa_firm_detail` is not mounted under a row.
- [ ] **Step 2: Run them; expect each to fail.**
- [ ] **Step 3: Implement.** Self-check `petition_answered_early`: at the first early answer, OK when a month
  later no end event has fired and the gap has started (spec § 7 fact 5).
- [ ] **Step 4: `python3 scripts/analysis/check_gui_lint.py`, `python3 gui_reference_audit.py --strict`, the
  three test files.**
- [ ] **Step 5: Commit and push; report the GUI types to show.**

### Task W2: The window

**Spec:** § 6.6 (the window), `docs/guides/gui_style_guide.md`, `gui_modding_guide.md` ("A window that opens
pickers", gotchas #22, #24, #29, #54).

**Files:**
- Modify: `gui/te_pa_widgets.gui`, `gui/te_popups.gui`, `common/scripted_guis/te_pa_sguis.txt`, loc
- Test: `test_private_actors_window.py`

**Interfaces:**
- Consumes: every row name of the seam; `te_pa_petition_box`; the existing `te_pa_goals_table`,
  `te_pa_actions`, the posture scripted GUIs.
- Produces: `te_pa_actor_popup` (a `te_ui_popup`, 1300 × 860, shown while `te_popup` is `pa_actor`; the shown
  firm is the client-side key `te_pa_actor_focus`); `te_pa_actor_switch_row` (a firm on a button at the left,
  with a petition mark); `te_pa_actor_page` (the page of one row container) made of `te_pa_page_header`,
  `te_pa_page_currencies`, `te_pa_page_power`, `te_pa_page_boldness`, `te_pa_page_goals`,
  `te_pa_page_holdings` (cards ordered by § 6.6's rule through a row value `te_pa_row_holding_rank_<h>`, three
  shown, the rest under the client-side flag `te_pa_holdings_all_open`), `te_pa_holding_card` (strength bar with
  the ceiling as a line, effect in figures, next point's price, upkeep, the state actions that act on it),
  `te_pa_page_property` (GUI alone: `Company.GetBuilding` and `Company.GetRegionalHQs` with
  `Building.GetBuildingAssets`, on vanilla's `company_hq_assets_item` pattern), `te_pa_page_recent` (the
  ledger view's lines whose actor is this firm).
- Another country's firm (National Info) opens the same page; every button sits under `te_own_country_only`.

- [ ] **Step 1: Write the failing tests**: `test_the_window_is_instanced_in_te_popups`,
  `test_every_seam_field_the_page_reads_exists_in_this_plan` (each `te_pa_r_` name read in the page's types is
  an existing row field or in the seam table, read from this plan file),
  `test_tooltips_inside_the_page_read_the_row_only`, `test_page_buttons_are_own_country_only`,
  `test_holdings_show_three_then_all`, and the width budget of each fixed cell as `test_private_actors_tab.py`
  does it.
- [ ] **Step 2: Run them; expect each to fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: GUI lint, reference audit, the test files.**
- [ ] **Step 5: Commit and push; report the types to show and the `--var` each needs.**

### Task W3: The state card

**Spec:** § 6.6 (the state card), § 7 fact 4.

**Files:**
- Create: `common/scripted_effects/te_pa_card_effects.txt`
- Modify: `gui/te_state_panel_widgets.gui`, `gui/states_panel.gui` (one mount beside `te_state_tourism_card`),
  `common/scripted_effects/te_pa_core_effects.txt` (one call in `te_pa_quarter` and one in the teardown), loc
- Test: `test_private_actors_state_card.py` (new)

**Interfaces:**
- Produces: `te_pa_cards_refresh` (effect, country scope, the quarter: for each of the country's states that
  holds a seat, a foundation, a company town, a laboratory or a concession slot, rebuilds the state's list
  `te_pa_st_cards` of script containers, one a holding the state knows of, with `te_pa_k_firm` (the company, or
  unset for a foreign firm kept quietly), `te_pa_k_home`, `te_pa_k_kind` (1 seat, 2 foundation, 3 town mild,
  4 town harsh, 5 laboratory, 6 concession, 7 trading post), `te_pa_k_str`, `te_pa_k_v1`, `te_pa_k_v2` (the
  holding's two effect figures as the state modifier applies them), `te_pa_k_trouble`, `te_pa_k_cost`);
  `te_state_pa_card` (GUI type, datacontext a State: a datamodel of that list; hidden while it is empty).
- A secret holding is never listed. The Inquire and Expel buttons reuse the Abroad row's scripted GUIs with the
  card's container as their row scope.

- [ ] **Step 1: Write the failing tests**: `test_the_card_lists_no_secret_holding` (the refresh reads the
  shown values), `test_every_kind_has_its_line_and_figures`, `test_the_card_is_mounted_once_in_the_state_panel`,
  `test_teardown_destroys_the_cards`.
- [ ] **Step 2: Run them; expect each to fail.**
- [ ] **Step 3: Implement.** Self-check `state_card_list`: the first state with a card logs whether the list
  reads back with its count (fact 4's fallback: the card filters the owner's firm rows by state).
- [ ] **Step 4: GUI lint, reference audit, the test file, `test_rule_off_teardown.py`.**
- [ ] **Step 5: Commit and push; report the types to show.**

### Task W4: The icon list, the Help page, the docs and the guide

**Files:**
- Create: `docs/systems/private_actors_gui_icons.md` (every placeholder texture the tab, the window and the
  card use: where it is set, what the final art should show as an icon-pipeline subject, its proposed path
  under `gfx/interface/icons/private_actors_icons/`)
- Modify: `scripts/image_pipeline/icon_prompts.py` (category `pa`: the subjects, unpainted),
  `te_private_actors_help_body`, `docs/systems/mod_systems/private_actors.md` § The Tab, the play-test list,
  `docs/player_guide/03-economy.md` and the PDF, `docs/guides/gui_modding_guide.md` if a top-level GUI file
  was added

- [ ] **Step 1:** `curl localhost:8950/gui/placeholder-textures?unlisted_only=true` is the coordinator's to
  run; without a server, list the textures by grep over the three GUI files.
- [ ] **Step 2: Write the docs; `timeout 1500 .venv/bin/python scripts/preflight.py`.**
- [ ] **Step 3: Commit and push. Write the pull request body** to
  `/mnt/d/vic3te-data/pa-second-pass/window_pr_body.md`, with the "Player guide" line and which figures read
  live and which from the row.

---

## The overnight run (the coordinator's)

The owner granted an AI-only run to September 1882 of up to five hours on the unmerged rules branch, and
launches from their bedtime to about 10:00. It starts once R1 and R2 are pushed and their tests pass, and no
later than 04:30, so that five hours end before 10:00. R3 and R4 join it if they are in by then.

1. Tell every running subagent to stop running tests and wait.
2. `git merge-base --is-ancestor origin/main origin/pa-rules`, merging `origin/main` in if not.
3. In the full checkout `/home/jakef/src/Vic3TimelineExtended`: `git checkout --detach origin/pa-rules`, check
   the commit, `./scripts/deploy.sh` alone and read it (a `deleting` line outside this branch's files stops it),
   then `./scripts/deploy.sh --apply`.
4. `python3 -m game_qa fixture --until 1882.9.16 --permission "<the owner's words>" --max-hours 5`, in the
   background. Read the first autosave's rules for `te_private_actors_enabled`.
5. When it answers: copy the fixture save to `/mnt/d/vic3te-data/pa-second-pass/run1/`, scan it with the
   scanner (the scratch one if R5 has not landed) from the rules worktree, and fill § 9's table.
6. Put `main` back in the full checkout and deploy it, dry run first, so the owner's morning game runs `main`.
7. Tell the subagents tests may run again.
