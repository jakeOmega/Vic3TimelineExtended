# First days of a game: play-test checks

What the next play-test should look at in [First Days of a Game](../systems/mod_systems/first_days.md). Start a new game,
run it two weeks and search `debug.log` for `first_days`. Once in 1836 and once in a later start.

## Self-checks

| Line | When | BROKEN means | Fallback |
|---|---|---|---|
| `first_days_monuments` | Day 2 | An owner of a monument has no Grand Monuments entry: left out of the list, or the engine looks before history's variables | Add the tag. If everyone lacks it, `add_journal_entry` on day 0 for a country with no inactive copy |
| `first_days_nuclear` | Day 2, a start after the first bomb | Nuclear Program is missing in some country | The same |
| `first_days_census` | Day 10 | No cultural census, or one that took living standards as 0 | Call the census again a few days later |
| `first_days_budget` | Day 0, a player with Construction Sectors of its own in five states | A building's `weekly_profit` reads 0 before the first weekly update, so the Budget Breakdown leaves those losses in Other Expenses that week | The hover line on Other Expenses already says so; nothing else to do |

## To look at

| Check | Expect | If it fails |
|---|---|---|
| A player's firms on day 1 and day 11 (a country with companies) | Listed on day 1, perhaps with Funds of 0; Funds above 0 by day 11 and not doubled at the first monthly pulse | Funds of 0 for good: a year's retained earnings still read 0 on day 10; move the step later |
| Any save of day 2 to 10 in 1836: which countries have `je_state_collapse` open (`scripts/analysis/save_country_probe.py --je je_state_collapse`) | None, or only countries still under 4 living standards in February | Living standards read too low before the first wages, as in the 2026 start. Harmless, since the entry closes itself; to stop it, hold the entry back for 60 days |
