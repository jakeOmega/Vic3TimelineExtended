# International Organizations play-test checklist

What only the game can show of international organizations (2026-12-25,
[`organizations.md`](../systems/mod_systems/organizations.md)). None of it gates a merge: the game rule is off by default.
Switch **International Organizations** on in the game rules first. Search `debug.log` for `te_io`.

## Played so far

Two games of the six new systems from the 1946 start, 2026-12-25: a staged one to April 1948 and an AI one to January 1956.

- **Works:** America founded a trade organization in August 1946 with 21 members. It went on after America left in
  December 1949. The staged defense pact let Bolivia in. No `te_io` error, and nothing left after the switch-off.
- **A call was sent and refused:** Argentina attacked Paraguay in March 1947, and Brazil, Uruguay and Chile stayed out. So
  `te_io_backers` has no verdict yet.
- **To watch:** no AI founded another in ten years, and no charter went past its first level. Each founding that comes to
  nothing now writes `TE_ORGANIZATIONS not_founded country= purpose= basis= willing= influence= price=`: read whether the
  willing (two are needed) or the influence was wanting before changing `te_io_found_chance`, `te_io_price` or
  `te_io_join_at`.

## Self-checks

| Name | What it checks | If BROKEN |
|---|---|---|
| `te_io_backers` | A day after a member answered a call, it stands on the target's side of the play. Once a game for one with no part in the play (`undecided=0`), once for a neighbor that was still undecided in it (`undecided=1`) | `add_target_backers` refuses it: have `te_io_answer` wait and use `join_war` when the war starts |

## To look at

1. An observer game from 1836 to about 1950: how many organizations there are each decade, of which purposes, and that no
   country sits in more than about four. None before Multilateral Alliances. No two rivals in one defense.
2. Influence: a member's breakdown shows Seats in Organizations at the sum of its seats' prices, not at 1. The multiplier
   is read in a hidden event for this reason, and a wrong one logs nothing.
3. The window: the list, a page's rows and the founding page draw with no line in `error.log`, and a press redraws them.
   A container as the item of a player's list is proven elsewhere; an organization's own lists of countries are not.
4. The rule switched off mid-game: within a month the window is empty and no country holds a `te_io_mod_*` modifier.
5. A revolution wins in a member: the new government keeps the seat, once, with its modifiers.
6. An AI attacks a member of a common defense: whether it backs down once the others have joined, and how often a play
   ends with most of a continent on one side.
