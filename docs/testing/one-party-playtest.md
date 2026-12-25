# One-Party Leadership: play-test

The leader's backing, rivals and plots in a Single-Party State (`docs/systems/mod_systems/one_party_leadership.md`). Ships off: set `te_ops_on` to `always = yes` in the test copy first. Nothing here has been seen in game.

An observed game of about ten years with several Single-Party States covers the self-checks: the elections come every four years. The 1946 start has such states from its first day.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … one_party_congress` | a week after the first election at which the game replaced a leader who had enough backing, and the party put them back | the leader rules again | `set_character_as_ruler` two days after a campaign doesn't last, or the leader died that week | put the leader back a day later, or make the strongest group's leader the party's candidate before the campaign ends |
| `TE_SELF_CHECK … one_party_takeover` | a week after the first rival took over | the rival rules | the switch of ruler doesn't last, or the rival died that week | seat the rival from a hidden event a day after the option |
| `TE_SELF_CHECK … te_ops_entry_return` | a month after the net gave a country the entry again | the entry runs | it doesn't open though it is due | none needed: the net tries again and then rests for a year |

No congress line after two elections means that the strongest group's leader was the ruler each time, which is common.

## Look for

- **One leader, not two.** After a plot succeeds, the old leader is gone and nobody else was seated for a day in between.
- **A death.** Kill a one-party ruler: The Empty Chair comes three days later, once, and names the ruler the game chose.
- **What the AI does.** After ten years, count the plots, purges and changes of leader in all Single-Party States. More than one fall in ten years for a typical country is too many; `te_ops_plot_below` is the dial.
- **An army rival's coup.** The base game's Coup! entry opens with its text filled in ("personal ambitions"), and no plot or purge of ours is offered until it ends. If the coup wins, the entry shows the new ruler with no bar above 45.
- **A civil war's winner.** Its entry stays open, a rebel winner holds none of `te_ops_awaiting`, `te_ops_quiet` and `coup_event_active` a day later, no bar is above 45, and the rival isn't somebody from the losing side.
- **The switch off again.** Load a save after setting `te_ops_on` back to `no`: a month later the entry is closed and no `te_ops_` modifier with a running cost is left.
