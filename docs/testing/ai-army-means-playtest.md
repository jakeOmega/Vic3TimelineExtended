# An AI army within its means: play-test

An AI short of money at peace wants only the barracks it can equip, and an AI can't train types three eras out of date
(`docs/systems/mod_systems/ai.md`, "An AI Army Within Its Means").

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `ai_army_means` | once a game, for the first AI country with 10 barracks or more that was well over its means and has been short of money at peace for two years | it has closed what it can't pay for | the budget AI doesn't follow the lower wish | remove the surplus by script, as the Naval Administration trim does (`te_mil_naval_trim`) |

## Look for

- **`ai_conscript_refresh` should now read OK in a 2026 game.** It read NO_VERDICT `stale` three times and then BROKEN's road there, because rebuilt conscripts came back as Irregular Infantry.
- **A start's AI armies written with old types** (the 1946 start's Irregular and Line Infantry): still there on the first day.
