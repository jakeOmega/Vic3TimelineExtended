# Hired Carriers: play-test

The Trade Center method that needs no Merchant Marine, and the AI's yearly move onto and off it (`docs/systems/mod_systems/transport_goods.md`, "Hired Carriers"). Nothing here was run in game before merging.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … hired_carriers` | once a game, when 20 AI Trade Centers moved onto Hired Carriers have each been read at their country's next yearly pass | three quarters or more are still on it. `staffed=` counts those at least half staffed; all were under a quarter when moved | under half are: the switch doesn't take, or the AI undoes it | run the move monthly |

No line means fewer than 20 centers were moved and read. An 1836 game should pass 20 in its fourth year: in 1838 the median Trade Center in a market without a port was 8% staffed, and there were 94.

## Look for

- **`staffed=` near 0 with `kept=` high.** The method holds but the centers still empty: the quantity is too low to pay a level's wages. Raise it from a quarter toward a third. At half it would beat Regular Trading in markets with ports.
- **AI markets with a port on Hired Carriers.** In a save ten years in, count them: there should be almost none, since the engine scores the larger methods higher.
