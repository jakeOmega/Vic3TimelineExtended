# Rebellions play-test checklist

`docs/systems/mod_systems/rebellions.md`. On since 2026-12-29 (`te_reb_on`). In-game checks do not gate a merge.

`grep TE_REB debug.log` lists every start and end with the state, the country and the date, why each ended and at what Ground Held (`TE_REB why=`, just before the end), and every five years a census: organizations that are Armed, movements that could rise at that moment, how many of those have no state to rise in, and rebellions going. Its second line, `census_stopped`, says what stops the Armed ones: their kind, an armed wing under 5 (10 until the second game below), activism under 50%, or the rest after an earlier rebellion. Each has two figures: how many it stops, and how many it alone stops.

## Self-checks

| Self-check | When it logs | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `reb_civil_war_handover` | a movement with a rebellion starts its civil war | the start's hook matched the movement and gave the uprising its fighters | the war began and the seat still held its record: the hook read the movement before the engine linked it to the war. Before 2026-12-31 it also logged for a revolution at full progress with no uprising (Moluccas, false) | call `te_reb_on_uprising` a day later, from a hidden event |
| `gar_order_builds` | the month after the order first added soldiers | the garrison has the levels asked for | it has none, or another number | `create_building` with `level =` on a state with none, and one level a month |
| `gar_order_cuts` | the month after the order's first cut | the garrison has the levels asked for | it kept its levels or is gone | never cut; leave spare levels to the player |
| `gar_arms_hold` | the month after the first garrison took up new weapons | it still runs the method script gave it | the engine moved it back | leave the methods ungated by themselves (drop `unlocking_production_methods`) and let the month set them again |
| `gar_ai_keeps` | once a game, after 200 state-months of AI garrisons | at most 4 of them ended with fewer levels than the order left | more: the AI still takes them down (`TE_GAR lost` lines name them) | `can_downsize = { always = no }` for the AI, or `downsizeable = no` |

**Garrisons** ([doc](../systems/mod_systems/garrisons.md)), once each: take land in a war and see that it asks for a garrison within a month (`grep TE_GAR debug.log`), that a bought or released state doesn't, and that the need goes when the land does. In an unattended run, look at what garrisons cost the AI after a large conquest.

## Played so far

**A 1946 game to January 1956, December 25, 2026** (the review's fixes in).

- **Two rebellions in ten years, against an aim of a handful at a time.** Urmia in Iran (July 1948, its movement was gone after six months) and Potosí in Bolivia (June 1953, beaten in twelve).
- The census of January 1951: 25 organizations Armed, one movement ready. At the half-yearly counts one to five countries had one ready. So the chance is not what holds them back, and raising `te_reb_start_chance` alone would not bring a handful. Which condition does was not logged; `census_stopped` now does. Loosen the gate whose second figure is largest (`te_reb_gate_wing`, `te_reb_gate_anger`), then look at the chance.
- The AI answered both in the third month with Columns, as meant for a weak rebellion that the army can reach (fighters 7.5). Guarded Villages and Relief were never called for, so they are untested.
- Both began at 25 and never passed 28, so the spread at 40 is untested too. The Long Campaign and the bill faded within a year of the end, and nothing was left after the switch-off.
- The window, opened on that game's save of April 1954 (Bolivia): it works, and all four answers read well. Fixed since and not seen again: the movement's icon stood there twice, the tooltip of the answer in force lacked its bullet point, a rise in activism was green, and the entry's text was cut after two lines in the journal list.

**The same start again, December 25, 2026**, with `census_stopped` in.

- **Four rebellions in ten years**: Bukovina (July 1949), Natal (December 1952), Eastern Cape (June 1953), Polish Brandenburg (November 1953). At most three at a time.
- The census of January 1951: 16 Armed, one ready. The armed wing stopped 11 of them, five by itself; activism ten, four by itself; the kind one. So the wing now needs 5 instead of 10. Look at `census_stopped` again before touching activism or the chance.
- The AI met three with Columns, and each was beaten in 15 or 16 months, about as fast as one can be. It held the towns in the Eastern Cape, which was still going after 26 months. If Columns end nearly every one that fast in the next game too, `te_reb_off_columns` is too strong.
- Three months after the switch-off a pardon's and an escort's modifier were left, timed for a year by events. They now go with the switch.

**The same start, December 25, 2026**, with an armed wing of 5 enough, and all eleven new systems on.

- **Three rebellions**: Spanish Morocco (July 1948), Darfur (June 1951), Polish Brandenburg (December 1951), one or two at a time.
- The census of January 1951: 19 Armed, seven ready, against one before. The wing stopped nine (four alone), activism nine (four alone).
- **Ready is no longer the brake.** The half-yearly counts gave 83 lines of ready movements for three rebellions, and most named countries with one state: Panama, El Salvador, Guatemala, the Dominican Republic, Costa Rica, Iceland, Trieste. That state is the capital, where none could start. It can now, in a country with no other. The census says how many ready movements still have no state (`ready_without_a_state`).
- Darfur was held with Hold the Towns and its people went home after 32 months, the first end of that kind. Columns ended the other two in 12 and 15 months.

In all three games:

- `reb_civil_war_handover` never logged: no movement went to war.

## To look at

0. **The forecast** (2026-12-28), once: a word under each of the four answers, none cut off, and its tooltip's two figures.
1. **How many** (the chance was doubled on 2026-12-28). From the census in an unattended run of fifty years: a handful going at a time in the whole world is the aim. In the 1946 game 25 were Armed in 1951, and none in the first days of 1946.
2. **How they end.** Count the ends by kind. All beaten within two years means force is too strong. Most turning into civil wars means `te_reb_act_goal` is too high.
3. **Activism moves.** With Relief on a movement that has an organization, its activism falls over two years. If it stays level, Mobilization still fills the gap.
4. **A seat lost in an ordinary war**: the old owner's record moves to another of its states or closes within a month, and the new owner has none.
5. **A revolution's winner** that had a rebellion: the entry is there or gone, never an empty panel.
6. **Turned off mid-rebellion**: the entry, the state modifiers and the movement's modifiers are gone within two months.

## Games

- **2026-12-28, Britain, March to September 1836** (the plan and its result: `probes/rebellions_proxy_2026_12_28/README.md`). The panel, its four forecasts and Arm the Rebels from the Interactions list work, with no error line of ours. No garrison was built in 34 states, and Kiev with British arms lost ground as fast as Normandy without. Both are changed since and unseen. The Popups window and the Resistance entry were not reached.
- **2026-12-28, Britain, January to November 1836, on the desktop** (`c09d4bd3f`). Garrisons are built, filled and charged as the panel says (the USA: five levels, £631K; `gar_order_builds` OK). Arms gave Kiev a push of 0.77 and it lost 1.5 ground in two months while Normandy and Ulster lost more; it still ended on June 27, two days before Ulster. The Popups window works. No error line of ours. Once the AI ran Britain, its seven Irish levels went twice in two months and were bought again: `can_downsize` stops that since, unseen. Not seen: a rebellion that becomes a civil war, whether Notification replaces a popup, `gar_order_cuts`.
- **2026-12-30, the Soviet Union against Turkey, January to 17 July 1946, on the laptop** (`4a5dac743`, the 1946 start). No fault found. Garrisons stood on the newest method their owner knew, and Turkey's moved from squad to mechanized infantry within 35 days (`gar_order_builds` and `gar_arms_hold` OK). Arm the Rebels took from the menu: Haiti's rebellion was heading for 35 Ground Held instead of 15 the next month. It ended by June at about 36, and the log didn't say why, so it does now. Turkey held a corner of Tiflis at Resistance 12, moving toward 39, and the page read cleanly. Not seen: a peace (the game froze when a setup was added to it while running), the 1946 start's own insurgencies beside Rebellions, rebellions that start by themselves.
