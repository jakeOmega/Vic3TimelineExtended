# Custom religion play-test checklist

What only the game can show of a founding (`je_create_new_religion`; `docs/systems/journal_entry_systems.md`
§ "Create New Religion"). In-game checks don't gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test
list"). Set Custom Religion Allowed, play any country, and read `debug.log`.

## Self-checks

| Line | When | OK means | Fallback |
|---|---|---|---|
| `TE_SELF_CHECK … custom_religion_break` | Once a game, a week after the first break | The new faith is the state's, somebody converted, and a prophet, where the origin has one, leads the Devout | A prophet who doesn't lead: set the leader a day later, from a hidden event |

## By hand

| Check | Expect | If it fails |
|---|---|---|
| **Radicals of a forced break.** Prepare the break at 50 Readiness, and compare radicals by religion a week before and after. | Only pops of the old faith gain them, about 10% | `add_radicals` ignores its `religion`: loop over the states and pops instead |
| **The pace of conversion.** Note the following share, then again two years after the break. | About 11 points more of what was left at the base rate, beside the game's own conversion | Change the ladder in `te_cr_settle_month` |
| **Reconciliation.** Reconcile, then open the Devout. | Their old ideologies, traits and name | Record the missing ideology in `te_cr_record_devout` |
| **A revolution's winner.** Lose a revolution during the settlement. | The winner of the new faith keeps the entry on the same page; a winner of the old faith has no entry and none of its modifiers | `te_cr_refresh_standing` and the invalid outcome |
