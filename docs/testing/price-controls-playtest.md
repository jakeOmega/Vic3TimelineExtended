# Price Controls and Rationing: play-test

The system is `docs/systems/mod_systems/price_controls.md`. It is off (`te_prc_on`); a test build sets it to `always = yes`. Nothing here has been seen in a game.

## Look for

- **The AI lets go.** An observer game through a world war: read `te_prc_stage` for the great powers five years after the peace. All should be 0, or 1 with inflation over 6%. A country stuck at 2 or 3 means `te_prc_ai_choose` isn't stepping down.
- **Controls move inflation once a month.** On a country at Rationing, `te_inflation` should be `te_prc_underlying` less `te_prc_held` plus `te_prc_out` right after the pulse. A gap that grows each month means the step runs more than once.
- **The Banking rule switched to Simplified, or a planned economy enacted, with controls on.** A month later the entry is gone and no `te_prc_` modifier is left. The World War entry offers Impose Rationing again in a world war under the simplified rule.
- **A rebel winner.** The country that had controls keeps its stage, Pent-up Prices and Black Market, with the entry back within a month.
- **The switch off again.** Load a save with controls after setting `te_prc_on` back to `no`: a month later no `te_prc_` modifier and no entry is left.
