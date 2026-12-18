# Global Warming panel play-test checklist

What the next play-test should look at in the Global Warming journal entry's panel and the Market panel's Climate
tab. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands
on the offline gate and adds what only the game can show here. Each PR adds its own section, newest last, and a fixed
item is struck through with the commit that fixed it. The Renewable Investment policy's cost and building group have
their own list, `renewable-investment-playtest.md`.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The journal entry (needs Pollution Control and the entry running), and the Market panel's
  Climate tab on your own market and on another. The console's `event te_debug_gw.1` sets warming and adopts
  policies.
- **Benches.** A market leader and a member of another country's market; a game past its first January, so the
  yearly figures exist.
- **Logs.** Read `debug.log`, not `error.log`. Search it for `TE_SELF_CHECK`.

## The GUI audit wave (2026-10-27)

The audit's findings GW-3 to GW-16 (`docs/audits/gui_audit/climate_reserve_market.md`). Offline,
`test_global_warming_layout.py`, `test_gw_top_emitters.py`, `test_country_climate_policies.py` and
`test_gw_policy_tech_gates.py` hold the layout, the list, the widths and the loc.

### Self-checks

| Line | Where | OK means | If BROKEN |
|---|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN gw_top_emitters_list rows=… expected=… rises=…` | `gw_top_emitters_selfcheck`, once a game, the first time a player's Top Emitters list is built with an emitter in the world (`global_warming_effects.txt`) | The list holds min(5, emitters) capitals, and no country's emissions rise down the list. | `rows` short: an emitter without a capital, or `ordered_country`'s `max` not counting from the top. `rises` above 0: the list does not keep the order it was built in. Fallback: the slot rows from before GW-11 (five `gw_emitter_<n>` variables and a row each, `gw_top_emitter_slot`), from the git history of `global_warming_widget.gui` and `global_warming_effects.txt`. |

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **Top Emitters rows.** Open Top Emitters after the first January. | Five rows, largest first, each with the country's name, flag and figures; a row for your country reads "Our country". | No rows: the datamodel over `GetList('gw_te_top')` drew nothing; check the self-check line, then the variable list in a plain-text save. Rows with no name or zeros: `Scope.GetState` as the item's datacontext failed; the fallback is the slot rows (above). "Our country" missing: `State.GetCountry.IsLocalPlayer`. |
| **Top Emitters hovers.** Hover a row, a heading, and "+N more countries". | The row's figures, cut and market; the heading's note; the next 25 emitters below the five, with a line naming how many are left past them. | A row hover that names the wrong country: the tooltip sees the item's datacontext (gotcha #24). A "+N more" list that starts with the five: `gw_emitters_fifth_emis` not stored. |
| **Top Emitters: Show More (2026-12-04).** Open Top Emitters after the first January in a world of more than five emitters, a month after loading this build. Click Show More, then Show Less. | Show More appears under the five rows. Clicked, it draws rows six to 25 in the same cells, largest first, continuing the five's order, and reads Show Less; "+N more countries" then counts only those past 25 (or is gone with 25 or fewer). Show Less brings back the five and "+N more countries" with its hover. The button text fits. The setting holds when the panel is reopened, and in the Market panel's Climate tab. | No button: `gw_te_more` is empty; the monthly refresh hasn't run since loading, or the `var:gw_emitters_total > 5` gate failed. Rows out of order or the five repeated: the place count in `gw_top_emitters_refresh` started from 1 rather than counting the top five; check `gw_te_place`. Fewer than 20 rows with more than 25 emitters: an emitter without a capital (the self-check's cause) or `max` counting fewer than `gw_te_list_rows`; raise `max` by one. |
| **Overview cells.** Read the first two rows of the overview, then on another market's Climate tab. | Warming (tier icon, word, next threshold), Warming Penalty (drought and heatwave impact at today's scale), Market (Leader or Member), and Treaty while one binds you. Text at 16, nothing elided. On another market the Market and Treaty cells are its leader's. | A cell's text cut short: widen it or shorten the key. Wrong figures in the penalty cell: compare with the hover's modifier lines × the multiplier (`gw_disp_penalty_drought_pct`, `_heatwave_pct`). |
| **Penalty hover.** Hover Warming Penalty. | The multiplier in force, then every line of the Climate Warming modifier at its 1 °C value; the cell's two figures are those lines times the multiplier. | A cell figure that is not line × multiplier: `gw_disp_penalty_drought_pct` / `_heatwave_pct` have drifted from the modifier (`PenaltyCellTest` should have caught it). |
| **Repeal hovers.** Hover Repeal on Carbon Tax and on Renewable Investment. | "Ends:" and the policy's modifier lines (in their adopt colors); Renewable Investment also names its running cost. | Raw `[GetStaticModifier…]` text: the key is wrong. |
| **Adopt hover's cost.** Hover Adopt on Renewable Investment. | The running cost's modifier line under the policy's description. | No line: the cost is applied where the tooltip doesn't show it (`gw_effect_renewable_investment`). |
| **Radicalism line.** With Carbon Tax in force and the Environmental Movement present, hover the policy row's name, then the movement's radicalism. | The policy's modifier list includes Environmental Movement Radicalism −10%; the movement shows one "Climate policies in force" line equal to the sum of the policies in force. | No line in the movement: `modifier:country_environmental_movement_radicalism_add` reads 0 there (a `script_only` country modifier not visible in the movement's scope); fall back to the eight `has_modifier` branches from before GW-3 (git history of `new_ideological_movements.txt`). |
| **Hidden in-force condition.** Hover Adopt and Repeal on any policy. | The first line is a real condition, not "The policy is (not) already in force". | The `hidden_trigger` did not hide it. |
| **Type sizes.** Read the policy rows, the emissions table and Top Emitters at 1080p. | Rows and values at 17, subheadings at 20; nothing ends in "...". | Note the cell and its text; the width tests' budget is wrong for that face. |
| **GW-12's icons (icon batch 7).** Look at the Fossil-Fuel Tariffs and Carbon Removal Support rows. | Fossil-Fuel Tariffs shows a striped barrier gate over a coal wagon, Carbon Removal Support a pale intake tower with a blue hose coiled into a mound of earth, each dimmed while out of force and unlike its neighbors. | A magenta square: the texture path is wrong or the DDS is missing (`docs/systems/global_warming_gui_icons.md`). |

## The AI answers the Environmental Movement (2026-11-15)

The movement's activism now pulls an AI country toward the climate policies its "could adopt" lines count: from 50%
activism (protesting) to 75% (militant), up to 30 points on the one policy the country can carry now and is nearest
to adopting anyway, at most one answer a year (`gw_ai_movement_pressure` in `global_warming_ai_values.txt`). Each of
the seven is held against repeal while the movement would press for it again without it, and while a movement exists
at most one of the seven lapses a year. Offline, `test_gw_ai_movement_pressure.py` pins the script and runs a weekly
model of activism and the buttons. No self-check: the engine facts it rests on are already used elsewhere (a
movement's activism read as a value, `min =` over named script values, a timed variable).

**Bench.** An AI-observer run to about 2017, from `main` before this change (the R2 run of 2026-11-07,
`/mnt/d/vic3te-data/demog-runaway-sign5-2026-11-07/saves/`) and after it. `event te_debug_gw.1` option **l** writes
three `GW_AI_WILL` lines a country to `debug.log`; the third is the movement's, and a fourth names the policy its
points go to.

| Check | Expect | If it fails |
|---|---|---|
| **Holders in 2017.** Count the AI countries holding each of the seven in a 2017 save. | Before (R2, 2017.1.1, 205 AI countries with the entry): Climate Adaptation 23, Reforestation 31, Public Transit 3, Carbon Tax 1, the rest 0. After: more Climate Adaptation, Reforestation and Renewable Investment. A five-year model of the R2 save puts the movement's share at about 22 more countries if every authority and technology gate is open (25 adopt, against 3 on their own will alone), and 9 if only the Carbon Tax is in reach. | None more: read the third line for pressing movements. `pressure` 0 at 50% activism or more: the movement's activism is not read in country scope. `nearest_margin` -1000: no policy passes `gw_ai_can_answer_*` (authority, technology). |
| **Activism falls.** The median activism of AI countries' Environmental Movements, 2017 save. | Before: 0.52, with 27 of 52 movements at 50% or more and 9 at 75% or more. After: lower, and few left at 75%. | Activism unchanged with more holders: the policies' -10% radicalism lines are not reaching the movement (the Radicalism line check above). Then a policy's swing is 0.1, not 0.2: set `gw_ai_movement_policy_swing` to 0.1, or the hold reads the movement as pressing harder without a policy than it would. |
| **No quick back and forth.** Pick three AI countries that adopted a policy after 50% activism; watch them ten years (the journal entry's policy rows, or the save), with the third line each year. | While the movement's activism and the country's will stay roughly steady, each keeps what it adopted. A repeal and a later re-adoption are expected where the movement itself changed: its activism climbed back as supporters radicalized, or it disbanded (below 1% support) and formed again. The review's model gives about 4 such pairs in 30 years; no hold stops them. Also expected, without a re-adoption: a policy the movement carried far from its threshold (the Carbon Tax, about 30 points short) lapsing a year or two after cheaper answers came into reach and calmed the movement, since the movement wouldn't press for it any more; and Renewable Investment repealed once the country defaults or its debt passes half the ceiling, where the movement alone held it. | A repeal within a year or two of the adoption while `pressure` and `without_one` stayed above 0: the hold isn't subtracted (`gw_ai_repeal_margin_*`). Adopt and repeal every year or two with a steady movement and will: report it with the country's lines. |
| **One lapse a year.** A country holding several of the seven whose will falls (laissez-faire enacted, industrialists into government), with the movement present. | One of the seven lapses, `lapsed_this_year=1` on the third line for a year, then the next if its margin still says so. With no movement they lapse together, as before. | Several gone the same month with a movement present: `gw_ai_movement_lapsed` is not set by the repeal button, or the hold doesn't read it. None gone for good: the lock doesn't expire (`gw_ai_repair_after_civil_war` removes it after a revolution; check a revolution's winner too). |
| **Once a year.** The third line for a country with a pressing movement, the month after an adoption. | `answered_this_year=1` for 365 days, and no second adoption from the movement in that time. | Two adoptions inside a year: `gw_ai_movement_answered` is not set by the button's effect, or a timed variable doesn't expire as written. |

## Capture Standard (2026-12-17)

A hidden law group locks the capture methods (`te_capture_standard_laws.txt`, `docs/systems/mod_systems/global_warming.md` § Capture Standard). Nothing here has run in game yet.

| Check | Expect | If it fails |
|---|---|---|
| **Laws panel.** Open the Laws panel's Economy column, with No Capture Standard and again after adopting a tier. | No Capture Standard row either time, no gap where it was, and the other rows as before (2026-12-18: the row showed until `gui/00_te_laws_list.gui` filtered it out of vanilla's `laws_list`). | The row still shows: the redefinition lost (read `gui.log` for `Type 'laws_list' already registered`), or `Law.GetGroup.GetKey` doesn't compare. A gap or a broken column: move the `visible` to the two children (`active_law`, `enacting_law`). |
| **Adopt Capture Standard I.** With Clean Energy Technologies, 0.5 °C, and a Steel Mill on No Carbon Capture, Adopt the tier I row, then wait a week. | Row I lit with its check; the mill's capture group on Partial Carbon Capture, and No Carbon Capture missing from its options. | The mill still on No Carbon Capture after a week: the engine doesn't move a building off a law-forbidden method. Check Managed Fossil Phaseout does (same mechanism); if neither does, switch held buildings with `activate_production_method` from the adopt effect. |
| **Raise to III, then Repeal.** Adopt tier III (Modern Material Science), then Repeal. | III replaces I (row I dims); only Advanced Carbon Capture is offered; after Repeal every tier and No Carbon Capture are offered again, and buildings stay where they are until changed. | Two rows lit: `activate_law` left the old law (impossible in one group); check `has_law` in `gw_policy_capture_standard_<n>_active`. |
| **AI.** In a 2010s save, count AI countries holding any tier (Around the World row). | A handful, mostly large emitters and treaty members; small emitters hold out, and few reach Tier III. | None: `gw_ai_adopt_margin_capture_standard` never reaches 0; dump it with the debug console's will readout. |
| **Rule off.** Hold a tier, switch the Global Warming rule off, wait a month. | Every capture option is offered again. | `gw_refresh_capture_standard_effect` didn't run (global monthly pulse). |
