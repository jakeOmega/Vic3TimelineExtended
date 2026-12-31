# Interest group attraction against expectations: play-test list

The Petty Bourgeoisie's and the Trade Unions' attraction (`pop_weight`) is restated from vanilla with the mod's terms
(2026-11-28): the Petty Bourgeoisie's four standard-of-living terms capped at the SoL vanilla was tuned for, boom and
bust from the SoL Expectations gap, and a small per-pop term from radicals and loyalists. Three laws carry attraction
modifiers. It passed the offline gate (`test_ig_attraction.py`, whose evaluator holds the design's figures, and the CI
audits); what the engine does with it only the game shows. In-game checks don't gate a merge (CLAUDE.md, "In-game
checks"). Design: `docs/superpowers/specs/2026-11-28-ig-attraction-expectations-design.md`; system notes:
`docs/systems/mod_systems/sol_expectations.md` § Interest group attraction.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main` once merged).
- **Attraction breakdown**: Politics panel, or a pop's Politics tab → hover an interest group's attraction for its
  lines.
- **The gap and the shift**: the country's `sol_expectations_gap_cached` and `sol_expectations_shift` variables
  (console `variables`, or the expectations shift modifiers on the country). A negative gap with a shift above 0 is a
  bust; a positive gap is a boom.
- **Coefficients**: `common/script_values/te_ig_attraction_values.txt`. Tuning them needs no regeneration.

## Self-checks

None. The first unverified engine fact, a variable read (`owner.var:`) inside `pop_weight`, shows directly in the
attraction tooltip (check 1), and script can't read a pop's attraction result to test it any other way.

## Checks

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 1 | The bust line | A middle-strata pop (a shopkeeper) in a country with a falling SoL (shift above 0, gap below 0): the Petty Bourgeoisie's breakdown shows "Falling Behind Expectations" at 10 × the smaller of −gap, the shift and 15. A lower-strata worker shows the same line in the Trade Unions' breakdown. A country at the default floor (shift 0) shows neither. A country released this month shows no line and `error.log` has no `Failed to fetch variable` for either variable. | No line where one is due: the `owner.var:` read doesn't work in `pop_weight`. Carry the two figures as script-only country modifiers re-applied each month beside the gap (`multiplier = var:sol_expectations_gap_cached`) and read them as `owner.modifier:<name>`, the way vanilla's own `pop_weight` reads `scope:interest_group.modifier:`. A line at the default floor: the limit's `var:sol_expectations_shift > 0` didn't hold the bust off. |
| 4 | A late save | The Petty Bourgeoisie in rich AI countries mostly inside 10–25% of clout. No other interest group takes the Petty Bourgeoisie's old place at 40% in country after country. | The Petty Bourgeoisie still above 25% in most: lower `te_ig_attraction_ref_middle` or the boom weight. The Trade Unions or another group taking over: the design's § 8 variant table has the levers. |
| 5 | Education and equal rights (2026-12-31) | In a rich country after 1900 with skills above 1: a clerk's Intelligentsia breakdown shows "Educated State", a laborer's Petite Bourgeoisie breakdown "Left Behind by Schooling". With Human Rights known, a pop short of full acceptance shows "Seeks Equal Rights" under the Trade Unions or the Intelligentsia, as a factor between 1 and 4. | No "Educated State" where Letters and Science pass 1: `state.var:` doesn't read in `pop_weight`; carry the figure as a state modifier. No "Seeks Equal Rights": `law_stance` doesn't resolve on `scope:interest_group` there; list the stance's ideologies with `has_ideology` instead. |
| 6 | The Devout's own file (2026-12-31) | In a country with Total Separation (Texas in 1836), a Catholic pop backs the Devout. The Devout exist everywhere with their usual names, traits and leaders, and `debug.log` has no duplicate or failed-injection line for `ig_devout`. | The Devout missing, or `INJECT:ig_devout` refused: drop `00_devout.txt` and the branch, and keep the rest. |
