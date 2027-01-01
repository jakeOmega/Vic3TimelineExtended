# Superpower Rivalry: play-test

Strain between the two strongest hostile bloc leaders, and Non-Alignment (`docs/systems/mod_systems/superpower_rivalry.md`). Ships off: set `te_spr_on` to `always = yes` in the test copy first. Seen once, in a 1946 start played to January 1956 (2026-12-25): the rivalry opened on May 1, 1947, between the United States and the Soviet Union, Strain ran from 53 to 98 in January 1951 and back to about 60, and 19 countries turned non-aligned, two of which gave it up. What that game changed: the prestige needed fell from 40% to 33%, and switching off now also ends the timed modifiers.

One observed game from 1836 past the first Multilateral Alliances, or the 1946 start for ten years, covers the log lines.

## Log lines

| Line in `debug.log` | When | Good | Bad | Fallback |
|---|---|---|---|---|
| `TE_SPR: a rivalry opens between … and …` | a hostile pair has stood for 12 months | two countries a player would name, once in a game or a few times | never by 1950, or a new pair every few years | lower or raise `te_spr_open_share`, or `te_spr_months_needed` |
| `TE_SPR: the rivalry ends after … months` | the pair no longer fits, or it is settled | after decades | after 12 to 24 months | raise `te_spr_months_needed` for the end alone |

## Look for

- **Strain.** The bar moves by a point a month to the figure on it, and the parts listed in the entry add up to that figure.
- **The first month.** The entry opens for both on the day of the first event, with the bar already at its figure.
- **A summit.** Propose one when the button's sum is 19 and when it is 20: refused, then accepted. The bar falls by 10 at once.
- **Détente.** At a Strain of 30 the entry says so, and The Brink of War names it as the reason when that superpower is our only opposed rival.
- **Neutrals.** How many countries are non-aligned ten years in (the design expects one in ten or so of those outside the blocs each year at a lower standing of 33), and what Weight they have.
- **Leaving.** Join a bloc as a non-aligned country: the stance ends at the next monthly pulse with its one price, and an event says so. Become a subject by force, or be made to join a bloc by a war goal: it ends without one.
- **Leverage.** Whether +50% resistance keeps a small neutral out of both blocs, or only slows them.
- **A revolution in one of the two.** The winner has the entry a month later and the other's entry names it.
- **Switching off.** Load the save with `te_spr_on` at `no`: after a month nobody has the entry or a modifier named `te_spr_…`.
