# Legislature

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Legislature (`te_leg_on`)

An elected chamber whose seats are counted after an election and stand until the next, and which leans for or against each bill. Design and the calls left to the owner: `docs/superpowers/specs/2026-12-24-legislature-design.md`. Not yet run in game: `docs/testing/legislature-playtest.md`.

- **The switch.** `te_leg_on` (`common/scripted_triggers/te_legislature_triggers.txt`) is `always = no`. Off, nothing is counted or shown; a chamber a session with it on left behind is cleared by the next monthly pulse, its timed modifiers included. There is no game rule.
- **Seats** sit on interest groups (`te_leg_seats`), and a party's are its members' sum. The chamber's size is the cube root of the population, 40 to 750, found in ten Newton steps because script has no root. A group's weight is its clout, halved outside any party, and up a quarter in the largest party under First Past the Post. The count comes ten days after a campaign ends (`te_legislature_events.1`) or, where no chamber sits, at the next monthly pulse.
- **First Past the Post** is read through `te_fptp_in_force`, and the largest party is ranked at the count. `te_fptp_major_member` is set every month with or without the amendment, so it can't be used.
- **The division.** Each group's lean, −100 to 100, is its stance, its side of the house, its approval and a pull toward its party, plus what the government did. The effect is 0.4 points of success chance for each point the chamber's mean lean (by seats) stands above the country's (by clout, before any whip or deal), within 15 either way. Vanilla's own chance already counts clout and stance, so only the difference pays.
- **One writer.** `te_leg_refresh` alone applies `te_leg_division`, and each entry point (the pulse, a bill's start, a button) calls it once: a second removal in one effect can't see the first copy, and the two would stack. The move effects therefore don't refresh; their caller does. ROOT must be the country, since a multiplier is read there.
- **The moves:** `te_leg_whip_the_vote`, `te_leg_strike_deal` (the bench in `scope:te_leg_ig`), `te_leg_stake_confidence`, `te_leg_dissolve`. The gains a button quotes (`te_leg_*_gain`) apply the same clamps as the division, so a move that changes nothing reads 0.
- **Early elections** go only through `te_leg_call_election`. `call_election` sets the next election's date, so calling it during a campaign would push the vote back; the guard also needs some franchise, as vanilla's own calls do.
- **The card** (`te_np_card_legislature`, `gui/te_legislature.gui`; National Politics tab, above Judiciary) draws only where `te_leg_ui_state` is above 0. Another country's shows the totals and its bill; the benches and buttons are the player's own (`te_own_country_only`). Each button (`te_legislature_sguis.txt`) makes one move and refreshes once. A bench's hover gives the terms of its lean as stored at the last refresh (`te_leg_sd` and `te_leg_ap` are kept for it), so they add up to the votes shown.
- **When it is switched on:** add a box to the tab's overview and a topic to its Help page. Both are left out now because neither could be hidden with the switch off.
- **The end of a bill.** The pass hook runs just before the end hook. The first pays a staked confidence and removes the stake; the second treats a stake still standing as lost. A bill that another law made unavailable costs nothing. The four places that call `cancel_enactment` in script count as a withdrawal.
- **The AI** uses the same effects: monthly on a bill whose chance is 10% to 50%, yearly for a dissolution.
- **Adding a tool:** mark it with a variable, add its lean to `te_leg_worked`, clear the mark in `te_leg_clear_marks`, and let the caller refresh. `test_legislature.py` checks the marks and the single writer.
