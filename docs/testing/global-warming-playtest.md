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
| **No quick back and forth.** Pick three AI countries that adopted a policy after 50% activism; watch them ten years (the journal entry's policy rows, or the save), with the third line each year. | While the movement's activism and the country's will stay roughly steady, each keeps what it adopted. A repeal and a later re-adoption are expected where the movement itself changed: its activism climbed back as supporters radicalized, or it disbanded (below 1% support) and formed again. The review's model gives about 4 such pairs in 30 years; no hold stops them. Also expected, without a re-adoption: a policy the movement carried far from its threshold (the Carbon Tax, about 30 points short) lapsing a year or two after cheaper answers came into reach and calmed the movement, since the movement wouldn't press for it any more; and Renewable Investment repealed once the country defaults or its debt passes half the ceiling, where the movement alone held it. | A repeal within a year or two of the adoption while `pressure` and `without_one` stayed above 0: the hold isn't subtracted (`gw_ai_repeal_margin_*`). Adopt and repeal every year or two with a steady movement and will: report it with the country's lines. |
| **One lapse a year.** A country holding several of the seven whose will falls (laissez-faire enacted, industrialists into government), with the movement present. | One of the seven lapses, `lapsed_this_year=1` on the third line for a year, then the next if its margin still says so. With no movement they lapse together, as before. | Several gone the same month with a movement present: `gw_ai_movement_lapsed` is not set by the repeal button, or the hold doesn't read it. None gone for good: the lock doesn't expire (`gw_ai_repair_after_civil_war` removes it after a revolution; check a revolution's winner too). |

## Capture Standard (2026-12-17)

A hidden law group locks the capture methods (`te_capture_standard_laws.txt`, `docs/systems/mod_systems/global_warming.md` § Capture Standard). Nothing here has run in game yet.

| Check | Expect | If it fails |
|---|---|---|
| **Adopt Capture Standard I.** With Clean Energy Technologies, 0.5 °C, and a Steel Mill on No Carbon Capture, Adopt the tier I row, then wait a week. | Row I lit with its check; the mill's capture group on Partial Carbon Capture, and No Carbon Capture missing from its options. | The mill still on No Carbon Capture after a week: the engine doesn't move a building off a law-forbidden method. Check Managed Fossil Phaseout does (same mechanism); if neither does, switch held buildings with `activate_production_method` from the adopt effect. |
| **AI.** In a 2010s save, count AI countries holding any tier (Around the World row). | A handful, mostly large emitters and treaty members; small emitters hold out, and few reach Tier III. | None: `gw_ai_adopt_margin_capture_standard` never reaches 0; dump it with the debug console's will readout. |
| **Rule off.** Hold a tier, switch the Global Warming rule off, wait a month. | Every capture option is offered again. | `gw_refresh_capture_standard_effect` didn't run (global monthly pulse). |

## What counts as emissions (2026-12-29)

Raw materials count at the share that burns, and farms, leaks, cement, cars and peasants are new sources
(`docs/systems/mod_systems/global_warming.md`, "What counts, and how much"). Offline, `test_building_emissions.py` and
`test_household_emissions.py` hold the figures and the arithmetic. The one engine fact nobody has seen is how a state's
goods consumption reads in a script value.

### Self-checks

| Line | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN gw_cars_used counted=… consumed=… exports=…` | once a game, the first January in which a market that uses 200 cars exports a tenth as many or more (`gw_cars_used_selfcheck_effect`) | The cars counted for their fuel across the market's states sum to the market's consumption, within 15%. | `counted` about 0: `state_goods_consumption` can't be read as a value. `counted` short of `consumed` by about the exported share: a state's consumption leaves exports out. | About 0: `gw_state_cars_used` becomes the market's `market_goods_consumption` shared out by GDP, as `country_fine_art_production` does for imports. Short by the exports: drop the `multiply` in `gw_state_cars_used`. |
