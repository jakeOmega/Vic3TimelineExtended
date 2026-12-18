# Told of what was done to us: in-game checks

**Added 2026-11-10** with the fixes for #1554 to #1559. Each of these effects used to land on a
country with no event open and no tooltip to read. A large one now sends an event whose single
option lists what was done, under `show_as_tooltip`, and changes nothing; a small one posts a feed
notice. The offline gate (`test_told_of_foreign_effects.py`, the audits) holds the wiring. What only
the game shows is below. These checks don't gate a merge (CLAUDE.md § "In-game checks"); the
play-test before a release works through them. The anti-satellite strike's check is in
`global-commons-playtest.md` (§ 6, item 6).

Console: `event <id>` opens an event on our country, but most of these read a saved scope or a
variable their sender sets, so reach them through the real action where the table says so.

## What to look at in every one

- The option's tooltip lists the modifier with the same figures and time left as the modifier list
  shows on the country, and **taking the option changes nothing**: no second copy of a modifier, no
  second payment. A second copy means an effect escaped `show_as_tooltip`.

## Events

| Check | How to reach it | Expected | If not |
|---|---|---|---|
| **An Answer on Reparations** (`nuclear_weapon_events.33`, popup) | Be struck by a launch the striker says was unordered, hold back our answer and demand reparations; have the striker pay, then in another game refuse. | The event with the sum paid (matching what our treasury gained) or the refusal, and relations +20 or −30. | Sum 0: `nd_claim_paid` was read before it was set. |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

The State Collapses: taking the option adds no Failed State (read before and after). The window, picture and names were not looked at.
