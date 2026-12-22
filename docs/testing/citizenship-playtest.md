# Citizenship laws: play-test list

What only the game can show about the mod's citizenship laws (`docs/systems/mod_systems/citizenship.md`). In-game checks don't gate a merge (CLAUDE.md, "In-game checks").

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … confessional_primary` | Once a game, 40 days after a country enacts Confessional Citizenship, if its capital holds a primary-culture pop of a faith other than the state religion; a pop whose figure either reading allows gives no line, and the next country tries | The law's 60 for a primary culture is honored | A primary culture stands at 100 whatever the law says, so faith divides only the foreigners | Take `country_acceptance_primary_culture_add` to 100 and say in the law's text and the player guide that natives keep their citizenship |

## Checks

1. **How many AI countries hold it.** In an AI-only run, count the countries on Confessional Citizenship at each save. The Devout strongly approve from 1836 and no technology gates it. If most Catholic, Orthodox or Muslim countries take it within a few decades, give it a technology or soften the Devout's stance to approve.
