# War in the News: play-test

What only the game can show of `docs/systems/mod_systems/war_news.md`.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `war_news_foe` | once a game, the first month a country at war has an enemy with something held against it | `te_tv_foe_score` finds the worst enemy | `ordered_war_participant` adds nothing inside a script value, so nobody is excused | the month lists each war's worst enemy in a variable list, and the value adds the listed ones |

## Look for

- **The enemy's deeds excuse ours.** In a war where both sides raid cities, the line should be about a third of what a one-sided bomber pays. Neither shows alone.
- **AI countries.** Whether democracies that bomb cities stop once their war support is low, and whether any still wins.
