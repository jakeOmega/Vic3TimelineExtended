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

None. The one unverified engine fact, a variable read (`owner.var:`) inside `pop_weight`, shows directly in the
attraction tooltip (check 1), and script can't read a pop's attraction result to test it any other way.

## Checks

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 1 | The bust line | A middle-strata pop (a shopkeeper) in a country with a falling SoL (shift above 0, gap below 0): the Petty Bourgeoisie's breakdown shows "Falling Behind Expectations" at 10 × the smaller of −gap, the shift and 15. A lower-strata worker shows the same line in the Trade Unions' breakdown. A country at the default floor (shift 0) shows neither. A country released this month shows no line and `error.log` has no `Failed to fetch variable` for either variable. | No line where one is due: the `owner.var:` read doesn't work in `pop_weight`. Carry the two figures as script-only country modifiers re-applied each month beside the gap (`multiplier = var:sol_expectations_gap_cached`) and read them as `owner.modifier:<name>`, the way vanilla's own `pop_weight` reads `scope:interest_group.modifier:`. A line at the default floor: the limit's `var:sol_expectations_shift > 0` didn't hold the bust off. |
| 2 | The cap | A clerk at SoL 30: the Petty Bourgeoisie's Clerks line reads 85, its Non-Agricultural Employment line 20 and its Base Attraction 20 (vanilla: 105, 60 and 60). The Trade Unions' lines are vanilla's. A shopkeeper at SoL 37: Base Attraction 60, Non-Agricultural Employment 40. | Vanilla's figures: the INJECT didn't replace the field; check `zz_te_ig_attraction.txt` loads (`error.log`) and regenerate with `scripts/generators/gen_ig_attraction.py`. Only the mod's lines: the INJECT dropped vanilla's; check `restate`. |
| 3 | The 1836 start | Petty Bourgeoisie, Rural Folk and Trade Unions clout in the first year, against a start with vanilla's formulas (an earlier build, or the generated file removed). | If any moves by more than about 2 points, raise the design's § 10 Q1 (the floor correction) again with the figures. |
| 4 | A late save | The Petty Bourgeoisie in rich AI countries mostly inside 10–25% of clout. No other interest group takes the Petty Bourgeoisie's old place at 40% in country after country. | The Petty Bourgeoisie still above 25% in most: lower `te_ig_attraction_ref_middle` or the boom weight. The Trade Unions or another group taking over: the design's § 8 variant table has the levers. |
| 5 | A Banking panic | Over the following year the Petty Bourgeoisie and the Trade Unions both gain, and both fade as expectations catch up (a 10-year half-life). | Neither moves: the gap didn't go negative (the shift was at its floor), or check 1 failed. |
| 6 | The laws | The Pro-Labor Ministry of Labor's tooltip lists Petty Bourgeoisie attraction −15% and Trade Unions +15%; the Pro-Capital one Petty Bourgeoisie and Industrialists +10% each; Antitrust Enforcement Petty Bourgeoisie +15%. | A missing line: the modifier didn't load; `error.log` for `extra_laws.txt`. |
| 7 | The per-pop lines | A middle-strata pop with radicals shows "Radicalized Middle Class" (×1.25 at most) in the Petty Bourgeoisie's breakdown; a lower-strata pop with radicals "Radicalized Workers" in the Trade Unions'; a lower-strata pop with loyalists "Content Workers" in the Petty Bourgeoisie's. | No line: `pop_radical_fraction > 0` in a `pop_weight` limit didn't read; drop the comparison from the limit (the line then shows ×1 for pops with none). |
