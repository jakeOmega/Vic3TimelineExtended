# An AI army within its means: play-test

An AI short of money at peace wants only the barracks it can equip, and an AI can't train types three eras out of date
(`docs/systems/mod_systems/ai.md`, "An AI Army Within Its Means").

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `ai_army_means` | once a game, for the first AI country with 10 barracks or more that was well over its means and has been short of money at peace for two years | it has closed what it can't pay for | the budget AI doesn't follow the lower wish | remove the surplus by script, as the Naval Administration trim does (`te_mil_naval_trim`) |

## Look for

- **Old types stay away in a 2026 game of several years**: without the gates, 70 countries held more than a tenth of their army in Irregular or Line Infantry by 2030. The 14 months played had none from the first day on.

The rest was seen on 2027-01-02: `docs/testing/probes/ai_army_means_2027_01_01/README.md`.
