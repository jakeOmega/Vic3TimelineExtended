# Price Controls and Rationing: play-test

The system is `docs/systems/mod_systems/price_controls.md`. It is off (`te_prc_on`); a test build sets it to `always = yes`. Two test games of the 1946 start ran it on December 25, 2026, with nobody at the screen.

## Seen so far

A is a staged game to April 1948, B an unstaged one to January 1956; both switched the system off near the end.

- **The AI starts controls and lets go.** In A, Siam and Spain, at war with Britain, brought them in within 11 days and lifted them after three months, the shortest a stage can last. The war was still on, but their inflation had fallen under 8% and 20%, the edges of the price bands that made controls worth their cost. In B a single country used them in ten years, a colony at war with Britain: stages 1, 2, 1 and 0 from May 1954 to February 1955, while its inflation went from 8.6 to over 15 and out of their reach.
- **Pent-up Prices** ran out 5 and 15 months after controls ended, from 0.8 and 2.0 points.
- **The switch off** ended every record, but Raids on Traders stayed on the colony three months later: nothing removed it. Since then, all that an event left ends with the controls (`te_prc_drop_event_modifiers`). Not seen again in a game.

## Look for

- **The AI lets go.** An observer game through a great war: read `te_prc_stage` for the great powers five years after the peace. All should be 0 or without the variable. One still at 1 or 2 means `te_prc_ai_choose` isn't stepping down.
- **Pent-up Prices move once a month.** On a country at Rationing, `te_prc_pent` should grow each month by (`te_prc_held` − `te_prc_out`) / 12. Twice that means `te_prc_month` runs more than once.
- **The Banking rule switched to Simplified, or a command economy enacted, with controls on.** Two months later no `te_prc_` modifier is left, those from events included, and the row is gone.
- **A rebel winner.** The country that had controls keeps its stage and Pent-up Prices, has one copy of the stage's modifier within a month, and can change the stage.
- **The switch off again.** Load a save with controls after setting `te_prc_on` back to `no`: a month later no `te_prc_` modifier is left.
