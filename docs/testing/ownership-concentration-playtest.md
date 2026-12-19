# Ownership concentration: play-test

Financial Districts and company headquarters hire their owners as a fixed partnership plus a
smaller part a level, so a larger district or company has fewer owners a level and each one holds
more. Dynastic Wealth reads it through a new target term, Scale of Fortunes. Scope and the owner's
calls: `docs/superpowers/specs/2026-11-28-ownership-concentration-scope.md`. How it is built:
`docs/systems/mod_systems/production_methods.md` § Ownership buildings and
`docs/systems/mod_systems/demographics.md` § Dynastic Wealth per state.

The sizes are provisional (owner, 2026-11-28: "ok" to settling them on saves). Each owner line T a
level became 6T in `unscaled` and 0.4T a level: a building breaks even with the old staff at level
10 and keeps 40% of it a level beyond. Item 5 below is the measurement that sets them.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … ownership_partners` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z: a Privately Owned Financial District hires a partnership: capitalists=420 at level=6, expected 420) | once a game: the first yearly country pulse of a country with a Privately Owned Financial District of level 5 or more | its capitalist positions read 300 + 20 a level, within 5% (`capitalists` against `expected`): the partnership is hired once a building, as `ai_managed_flat_staff` read for production buildings | about 320 a level: `unscaled` employment is read per level on an ownership building, and the district hires 16 times its old owners a level. About 20 a level: the partnership isn't summed there. Confirm in the building panel before taking the fallback | in `extra_pms.txt`, put each partnership back on its per-level line (the owners' old figure, 2.5 times the per-level part) and drop the `unscaled` owner lines; `test_ownership_partnership.py`'s `PARTNERS` to 0 and `PER_LEVEL` to 1 |
| `TE_SELF_CHECK … ownership_assets` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z: a parent group counts its children's levels: bg_manufacturing=3 bg_light_industry=3; the building owns 6 levels at level=6) | once a game: the first yearly country pulse of a country with a district or private headquarters that owns Light Industry levels | of that building, `num_building_assets_of_group(bg_manufacturing)` is at least the `bg_light_industry` count (`bg_manufacturing` ≥ `bg_light_industry`): a parent group's count includes its children's, so `te_demog_building_owned_levels`, which sums the nine top-level groups, reads every level the building owns | `bg_manufacturing` under `bg_light_industry`: a count is of the group's own buildings only, so Scale of Fortunes reads too little property, mostly 0 | sum every group that is some building's own `building_group` instead of the nine top-level ones (`te_demog_values.txt`; the test's group check moves with it) |

A third line, `TE_INFO demog_fortunes_centre`, logs the world's figure once a game (`levels`, `owners`, `per_1000`), at the game's start or, in a save from before the change, at the first state's yearly pulse. It changes no number. With no line in a new game's first month, the first day's buildings read no owners or no property, and the term waits for the next try 30 days on.

## In the game

5. **The sizes (M1 and M3 of the scope).** On an 1890, a 1950 and a 2050 save, read the distribution of district and headquarters levels (median and the top tenth), and the capitalists a country employs against the same save before the change. If most districts sit below level 10, the partnership puts more owners into small buildings than before and the break-even should come down. Watch the Industrialists' clout: fewer, richer capitalists could weaken it, the reverse of what concentration should do.
