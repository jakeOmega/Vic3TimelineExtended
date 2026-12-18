# Local Climate play-test checklist

What the next play-test should look at in Local Climate (`docs/systems/mod_systems/local_climate.md`; spec
`docs/superpowers/specs/2026-11-01-local-climate-design.md`). In-game checks do not gate a merge (CLAUDE.md, "In-game
checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here.
Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The state panel's status grid: the Local Climate tile sits after Migration Crowding (or where
  Migration Crowding would be) on every state.
- **Logs.** Read `debug.log`, not `error.log`. Search it for `te_state_climate`, `local_climate` and `TE_CLIMATE_`.

## Heat v2 (2026-11-01)

Heat from each region's hottest days, a steepening curve, and the cost in percent (spec § 11). It supersedes phase 2's
figures above: Georgia's Comfort is now about −28%, not −14.6 points.

| Check | Expect | If it fails |
|---|---|---|
| Internal migration in a hot, poor market | India's or Brazil's internal migration to about 1880, against a run with comfort off: migrants still move from the poorer states to the richer, at a volume near the comfort-off run's. The percentage cut keeps the gaps in proportion, so this should now pass where phase 2's points could stall it | A share every state pays still pinning poor states at 0: lower the heat curve or the cap |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

"The modifier's size": the amenity side OK (Madeira's pull is exactly its bonus × 0.01, so the multiplier is read from the state); the discomfort side not shown, since a state's total pull mixes every source and only the breakdown separates them. "First application" OK for the USA's states. The breakdown and the tile's rows were not looked at.

## Unified Local Climate: the climate traits trimmed (2026-12-09)

Plan `docs/superpowers/plans/2026-12-09-unified-local-climate.md` D7. Local Climate now carries the climate that
vanilla's nine climate traits counted (Northern Canadian and Siberian Terrain, seven deserts), and an `INJECT` in
`common/state_traits/te_climate_trait_injections.txt` trims each trait to a landform residue. That an `INJECT`'s
`modifier` block sums with vanilla's on a **state trait** hasn't been read; these two tooltips read it. No
`TE_SELF_CHECK` stands in: every field the traits touch has other carriers in the same state (laws, buildings, Local
Climate itself), so no figure isolates a trait's line.

| Check | Expect | If it fails |
|---|---|---|
| **Nunavut's trait tooltip** (Northern Canadian Terrain, the state panel's traits) | −10% construction, −10% infrastructure and −5% farms. **No** migration-pull line and no "0%" line | "+0%" migration pull, or vanilla's −20%/−50% lines beside the injected ones: state traits don't sum. REPLACE the nine traits, restating vanilla's block with the residue (the brief's fallback), and record the read in `scripting_best_practices.md` § "CONFIRMED: an `INJECT:` block sums" |

## Unified Local Climate: Harshness and Climate Dislocation (2026-12-09)

Plan `docs/superpowers/plans/2026-12-09-unified-local-climate.md`. Harshness is three state modifiers beside Comfort (`docs/systems/mod_systems/local_climate.md` § Harshness, § Extreme Heat). Climate Dislocation is a country modifier on the Global Warming entry (`global_warming.md` § Climate Dislocation). The figures are the calibration's, for a country holding every carrier up to the era, so a real 1836 country can read a little higher.

| Check | Expect | If it fails |
|---|---|---|
| **The rule off, then on**, mid-game at 1 °C or more | Off: within days Climate Dislocation leaves every breakdown, and within a month the Extreme heat rows go and Farming falls back to its cold and dry part. Back on, a month or two later: no breakdown lists Climate Dislocation, and option o's `GW_DISLOCATION` line reads adapted=0.00 (the entry itself reopens only at 0.1 °C) | Dislocation listed after switching back on, or adapted above 0: the snap in `global_warming_events_on_action`'s rule-off branch |
