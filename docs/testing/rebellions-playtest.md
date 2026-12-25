# Rebellions play-test checklist

`docs/systems/mod_systems/rebellions.md`. Off (`te_reb_on = { always = no }`): a test game sets it to `yes` in its own copy. In-game checks do not gate a merge.

`grep TE_REB debug.log` lists every start and end, with the state, the country and the date.

## Self-checks

Each logs once a game to `debug.log`.

| Self-check | When it logs | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `reb_war_starts` | the first month a country is at war with rebels it chose to fight, or three months after with no war | the rebels' play became a war | the engine refused the play, or a side backed down with no goal enforced | declare it from our side at escalation 100, the first build's shape in `te_colonial_war_play.txt` |
| `reb_joined` | the day after rebels for land or power win | the country they made is annexed | `annex` did nothing | hand its states over one by one with `set_state_owner` |

## To look at

1. **How many.** In an unattended run of fifty years, count the starts by country and decade. One or two going at a time in the whole world in a calm decade is the aim. Dozens, or none, means `te_reb_start_from` or the two-year lull needs tuning.
2. **How they end.** Count the four ends. All dying out means Strength is too easy to hold down. All reaching 80 means the AI's answers are too weak.
3. **A rebel victory for land or power.** The player keeps the same country, the old parties are out, and the rebels' country is gone within a few days.
4. **The seat changes hands** in an ordinary war: within half a year the new owner has the rebellion, and the old one no longer does.
5. **Turned off mid-rebellion**: the entry, the state modifiers and the pacts are gone within a month.
