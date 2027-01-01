# Modern wars: play-test

The shrinking draft, General Mobilization, drones on the defense, home soil and collapse in war support, and missile batteries against
bombers (`docs/systems/mod_systems/war.md`, "Modern Wars"). An even and a lopsided war were played three
times on 2026-12-31: [the setups and what they showed](probes/modern_wars_2026_12_31/README.md).

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `mw_home_soil` | once a game, the first month a country with only incorporated states is attacked for one of them | the war support line for home soil reaches it | `is_target_of_wargoal` or the play's initiator doesn't answer in a war | give the line to the target of the diplomatic play alone |
| `mob_amendment` | once a game, a month after an AI country called a General Mobilization | the amendment is on its army law | `add_amendment` didn't attach it | a timed modifier with the amendment's three lines, renewed each month |
| `ai_army_hold` | once a country (one that wouldn't have cut reads OK too, as the RSF would), when an AI country has fought on its own soil for six months in debt and short of money, with 10 barracks or more to keep | it has nine-tenths of the barracks it went to war with or more | the AI cut them anyway; `wish=` should be twice `held=` | if `wish=` is right, the cut isn't by the wish: put the barracks back from script each month, as the site guard does (`te_direct_construction_keep_ai_sites`). If it isn't, `net_fixed_income` doesn't read there: double it always. **Read OK** for Ukraine (`held=180 barracks=180 wish=360`) and the RSF in a 2026 game, 2027-01-01 |

## Look for

- **Won battles take more ground with guided weapons.** The battle's victory breakdown should list `unit_occupation_mult`. The base game's
  `unit_provinces_captured_mult` isn't in that list since 1.15.
- **An invaded AI that keeps its army** (`TE_INFO ai_army_hold`). Whether it goes bankrupt and collapses sooner than it gained by it, and
  whether one with money to spare builds past the barracks it held.
- **AI countries in a long war.** How many call a General Mobilization, and whether any ends one and is overrun.
