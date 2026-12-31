# Modern wars: play-test

The shrinking draft, General Mobilization, drones on the defense, home soil and collapse in war support, and missile batteries against
bombers (`docs/systems/mod_systems/war.md`, "Modern Wars"). The pull request stays a draft until an even and a lopsided war have
been played: [the setups for one short game](probes/modern_wars_2026_12_31/README.md).

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `mw_home_soil` | once a game, the first month a country with only incorporated states is attacked for one of them | the war support line for home soil reaches it | `is_target_of_wargoal` or the play's initiator doesn't answer in a war | give the line to the target of the diplomatic play alone |
| `mob_amendment` | once a game, a month after an AI country called a General Mobilization | the amendment is on its army law | `add_amendment` didn't attach it | a timed modifier with the amendment's three lines, renewed each month |

## Look for

- **Won battles take more ground with guided weapons.** The battle's victory breakdown should list `unit_occupation_mult`. The base game's
  `unit_provinces_captured_mult` isn't in that list since 1.15.
- **AI countries in a long war.** How many call a General Mobilization, and whether any ends one and is overrun.
