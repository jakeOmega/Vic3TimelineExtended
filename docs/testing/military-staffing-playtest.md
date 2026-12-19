# Military staffing: play-test

Staff-saving methods for the Army Logistics Center and the Naval Administration, and the AI's trim of surplus Naval Administrations (#2745; `docs/systems/mod_systems/ai.md` § AI Military Staffing). Nothing here was run in game before merging. Each engine fact the build rests on has a self-check below, read from `debug.log`.

## How to run

An AI-only observer run past era 9 (Network-Centric Warfare), or a late save such as the owner's Roman game of 2062 on the owner's machine, played on for three years. The baseline is Britain in `politeia of the romans_2062_02_27.v3`: 19,107 Army Logistics Center levels employing 1.57M (22.8% of its workforce) and 560 Naval Administration levels employing 532K, for crews of 23.1K.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … military_staff_methods` | once a game, at the first global monthly pulse with 10 AI countries holding Network-Centric Warfare (era 9) and an Army Logistics Center: two eras after the first staff-saving method | 70% or more of those countries run no Army Logistics Center on vanilla's `pm_basic_army_logistics_center`: the AI moves to a cheaper method that makes nothing. | under 30% do: `most_productive` doesn't move the AI to a method with fewer staff and the same output (none) | switch the AI's buildings by script: a yearly pass that runs `te_activate_production_method` for the best unlocked method, as the electrification pass does for street lighting |
| `TE_SELF_CHECK … naval_crew_read` | once a game, the first AI country at a monthly pulse with 10 ships that carry crews | `total_crew_needed` reads above 0. `need=` against `sailors=` shows the surplus the trim works on | it reads 0: the trim skips every country whose ships have crews (its own guard), so it never runs | sum the crews of the country's ships (`every_scope_ship`, by `is_ship_type` and the type's `ship_crew_max_add`) into `te_mil_crew_needed` |
| `TE_SELF_CHECK … naval_sailors_from_modifier` | once a game, after 5 AI countries at peace were each read once, at a monthly pulse where their Naval Administrations' staff (`te_mil_naval_staff`) were under 90% of their ships' crews while their sailors were over 120% of them. Only Autonomous Ship Crews makes that case | none of the 5 lacked sailors (`has_sufficient_sailors`): crews come from `country_sailors_max_add`, so a level with 300 staff crews as many ships as one with 1,000 | 3 or more lacked them: crews follow the staff's head count, and Autonomous Ship Crews cuts crews with the staff | give `pm_autonomous_ship_crews` vanilla's staff and a cut to the crews ships need (`ship_crew_max_mult`) instead, and keep the trim |
| `TE_SELF_CHECK … naval_trim_regrowth` | once a game, three years after the first trim, once 200 levels have been trimmed | the AI rebuilt under 25% of the levels the trim removed (`regrown=` against `removed=`). Levels a country gains by conquest count as regrown, so the bar errs toward BROKEN | 50% or more: the AI builds back what the trim takes, so the trim spends the AI's construction for nothing | a larger keep (`te_mil_sailors_keep`, now half again the crews and 10,000) or a slower trim (`te_mil_naval_trim_cap`, now 15%), the owner's call |

No `military_staff_methods` line means no game has reached era 9 with 10 AI countries holding Army Logistics Centers. No `naval_sailors_from_modifier` line means fewer than 5 AI countries run Autonomous Ship Crews with crews of 5,000 or more.
