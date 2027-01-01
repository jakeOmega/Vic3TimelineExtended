# Berlin Conference: play-test

The draft of the conference, written to the log only (`docs/systems/mod_systems/congresses.md`). Ships off: set `te_bc_on` to `always = yes` in the test copy first. Not yet seen in game. One observed game from 1836 to about 1890 covers it, or any save and `effect te_bc_draft = yes` in the console.

## Self-checks

| Line in `debug.log` | Good | Bad | Fallback |
|---|---|---|---|
| `TE_SELF_CHECK … berlin_draft` | OK, with regions=68 or close, links over 20 and a navy above 0 | BROKEN, or links=0: the script can't list a region's neighbors | give each region its neighbors by hand |

## Read in the `TE_BC` lines

- **The year.** The draft begins between 1870 and 1890. Never by 1900, or before 1860, means `te_bc_ripe` is off.
- **Split regions.** About 8 states move and 2 regions are disputed. A kingdom's or a settler republic's land never shows as moving.
- **Stakes.** No power takes more than about 7, and a weak navy doesn't win a region next to a strong one's colony.
- **The neutral.** A name a player would believe, and one that isn't always the same country.
