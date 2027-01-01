# One-Party Leadership: play-test

The leader's backing, rivals and plots in a Single-Party State (`docs/systems/mod_systems/one_party_leadership.md`). Ships off: set `te_ops_on` to `always = yes` in the test copy first. Two test games of the 1946 start ran it on December 25, 2026, with nobody at the screen.

An observed game of about ten years with several Single-Party States covers the self-checks: the elections come every four years. The 1946 start has such states from its first day.

## Seen so far

A is a staged game to April 1948, B an unstaged one to January 1956; both switched the system off near the end. Neither had the fixes of #3112 or #3127.

- **Self-checks.** `one_party_congress` said OK in both games, and `one_party_takeover` in A, for China. Until #3112 both could say OK when the change had failed, but in A the log names the rival, Fu Zuoyi, as the new leader, so that one holds.
- **The staged pieces of A** ran: a rival's strike, a purge, a plot that won, and a leader's death.
- **B was quiet.** In about 100 years of Single-Party States, 16 rivals appeared, one was removed and two were placated, with no plot, strike, purge or coup. Hold on Power was under 45, where plots then began, in 17 of 306 readings, and several of those had no rival. Half the readings with a rival outside Turkey lay between 50 and 66. All of them together give about 0.5 plots in the whole game, so none was the likely result. #3127 raises the line to 50 (`te_ops_plot_below`), which gives about 1.8.
- **Leaders changed about 13 times by other roads** (elections, deaths, civil wars). Turkey's İnönü and Mongolia's Choibalsan went within six months of the 1946 start. They do so with the system off too, through ordinary election campaigns.
- **Elections.** In April 1946 the party put Mao back, and Kurdistan's accepted the vote against Qazi Muhammad.
- **Stalin** gave way to Khrushchev in April 1953, by the 1946 start's own script.
- **The switch off** closed every entry within a week but left six kinds of timed modifier behind. #3112 removes them with the entry. Not seen again in a game.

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
- **Only the system changes the leader.** In game C elections turned out Khrushchev (1954) and two leaders of China, with a Hold on Power of 44 to 61, and Choibalsan (1947) went without a vote. Now a leader with 40 or more rules again two days after a campaign ends, and any living leader does two days after the game seats somebody else outside an election. In game D it worked at nine congresses, but some leaders still went. Choibalsan in January 1947 and Turkey's in April 1951 fell to a coup that won, which may do that. İnönü lost the election of May 1950 because the fix stood aside for a coup that was only open, and Marshan couldn't come back in July 1955 because the game had removed them: a ruler without the politician role is gone once another is seated (both read from the saves). Both are changed since, and that hasn't been seen in a game. `TE_OPS leader_gone` and `leader_not_back` in `debug.log` name the ones that still go.
- **A script that seats a ruler** in a party-state, such as a companion's, isn't undone two days later.
- **What the AI does.** After ten years, count the plots, purges and changes of leader in all Single-Party States. More than one fall in ten years for a typical country is too many; `te_ops_plot_below` is the dial. About two plots in 100 state-years are expected; still none in twice that would be too few.
- **An army rival's coup.** The base game's Coup! entry opens with its text filled in ("personal ambitions"), and no plot or purge of ours is offered until it ends. If the coup wins, the entry shows the new ruler with no bar above 45.
- **A reform of the government while an event waits.** With The Leader Falls open, reform so that the rival's group leads: the event stays, and answering it leaves the rival in office a week later. With The Party Chooses Another open, reform so that a third one rules: accepting seats the one the party chose, and the pillars move again the month after.
- **A civil war's winner.** Its entry stays open, a rebel winner holds none of `te_ops_awaiting`, `te_ops_mourning`, `te_ops_quiet` and `coup_event_active` a day later, no bar is above 45, and the rival isn't somebody from the losing side.
- **The switch off again.** Load a save after setting `te_ops_on` back to `no`: a month later the entry is closed and no `te_ops_` modifier is left.
