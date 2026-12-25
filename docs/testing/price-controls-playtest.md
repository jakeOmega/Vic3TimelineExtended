# Price Controls and Rationing: play-test

The system is `docs/systems/mod_systems/price_controls.md`. It is off (`te_prc_on`); a test build sets it to `always = yes`. Nothing here has been seen in a game.

## Look for

- **The AI lets go.** An observer game through a great war: read `te_prc_stage` for the great powers five years after the peace. All should be 0 or without the variable. One still at 1 or 2 means `te_prc_ai_choose` isn't stepping down.
- **Pent-up Prices move once a month.** On a country at Rationing, `te_prc_pent` should grow each month by (`te_prc_held` − `te_prc_out`) / 12. Twice that means `te_prc_month` runs more than once.
- **The Banking rule switched to Simplified, or a command economy enacted, with controls on.** Two months later no `te_prc_` modifier is left and the row is gone.
- **A rebel winner.** The country that had controls keeps its stage and Pent-up Prices, has one copy of the stage's modifier within a month, and can change the stage.
- **The switch off again.** Load a save with controls after setting `te_prc_on` back to `no`: a month later no `te_prc_` modifier is left.
