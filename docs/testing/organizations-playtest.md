# International Organizations play-test checklist

What only the game can show of international organizations (2026-12-25,
[`organizations.md`](../systems/mod_systems/organizations.md)). None of it gates a merge: the game rule is off by default.
Switch **International Organizations** on in the game rules first. Search `debug.log` for `te_io`.

## Self-checks

| Name | What it checks | If BROKEN |
|---|---|---|
| `te_io_backers` | A day after a member answered a call, it stands on the target's side of the play | `add_target_backers` refuses it: have `te_io_answer` wait and use `join_war` when the war starts |

## To look at

1. An observer game from 1836 to about 1950: how many organizations there are each decade, of which purposes, and that no
   country sits in more than about four. None before Pan-Nationalism.
2. The window: the list, a page's rows and the founding page draw with no line in `error.log`, and a press redraws them.
   A container as the item of a player's list is proven elsewhere; an organization's own lists of countries are not.
3. The rule switched off mid-game: within a month the window is empty and no country holds a `te_io_mod_*` modifier.
4. A revolution wins in a member: the new government keeps the seat, once, with its modifiers.
