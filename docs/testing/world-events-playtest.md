# World Events and World Prize play-test checklist

What only the game can show of the World Prize and the World Events window (2026-12-22,
[`world_events.md`](../systems/mod_systems/world_events.md)). None of it gates a merge. Read `debug.log`, and search it
for `te_wp` and `te_we`.

## Self-checks

| Name | What it checks | If BROKEN |
|---|---|---|
| `te_wp_founder` | Five years after the founding, the founder still reads from the void and the company has an executive | The void drops them, or no successor took the post. The prize is already called after the company in that case. If the company has no executive, appoint the heir with `set_character_as_executive` a day later from a hidden event |

## To look at

1. AI countries lobby, refuse and win: `te_we_ours_won` of a few AIs, and a "Forbidden to accept" among the records
   after thirty years. Nothing shows the player when it never happens.
2. Luminaries switched off mid-game: within a month the card says so, the seat's prestige is gone and the records stay.
3. The country that holds the seat is annexed: the seat's prestige moves to the new owner.
4. A country or a winner in the records dies: the row falls back to "A country no more" or a profession, with no log
   error.
