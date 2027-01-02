# Plutonium Works

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

Owner, 2026-12-31. Every figure is a first proposal except the weekly cost, which the owner settled. Design: [the design document](https://claude.ai/artifact/JWN5DzM4HbpKmDYTDCdnd4). Not yet seen in game.

## The Rule

- **The first bomb** needs its design (100 progress, about 85 months at one funding step) and one warhead's plutonium. `nuclear_program_weekly_progress` builds it.
- **Every later warhead** needs only plutonium: `nd_pu_weekly` adds the week's output less the arsenal's upkeep to `nd_plutonium`, then builds at most one warhead.
- The unit is one first-generation warhead's plutonium. A warhead stands for a fixed amount of destruction, so its damage never changes, only what it takes (`nd_pu_warhead_cost`).
- Innovation goes to the first bomb and then to projects ([nuclear.md](nuclear.md), "Projects").

## The Works

`building_te_plutonium_works` (`07_zz_te_plutonium_works.txt`), government-owned, 2,000 construction, 1,000 staff a level, orderable from a third of the design (`nd_pu_may_build_works`). Three methods, 0.7, 1 and 1.4 a year a level (`state_te_plutonium_add`, script-only, workforce-scaled, summed over the states by `nd_pu_capacity`), at £10,000, £14,000 and £19,000 of goods a week at base prices.

- Aid, sabotage, inspections and raids move the output as they move the program: `country_nuclear_program_progress_mult`.
- An air raid can break one open as it can a Nuclear Plant (`te_aw_has_reactor`), and the air war's reactor shutdown stops it.
- `nd_pu_stopped`: a freeze, a disarmament, a dismantling, a civil war in which the arsenal was taken apart (`nd_cw_gave_up`, until it is over), or no program and no arsenal. A ceiling doesn't stop them, because the arsenal still needs its upkeep.

## The Store

Up to five warheads' worth, one before the first bomb (`nd_pu_store_cap`). Each warhead uses up 1% of its plutonium a year. When upkeep can't be met `nd_pu_short` counts it, and a whole warhead's worth costs a warhead (`type=warhead_decayed`).

`nd_pu_monthly` sets `nd_pu_run`, the share of full output wanted: enough to fill the store in a month plus upkeep. It puts `te_plutonium_works_idle` on the building at that share less 1, whose `_mult` lines cut the goods bought. Each method must keep all six goods lines: a `_mult` needs a line to work on.

## The Hydrogen Bomb

Focus 4, no technology, twice a normal project's work. `nd_hydrogen_fielded` (the year; 0 where unknown) cuts `nd_pu_warhead_cost` to 0.4 and doubles the ICBM project's rate. It is science, so disarmament doesn't take it away. Public, like a delivery leg (`nuclear_weapon_events.37`).

## The AI

- **Ordering** (`nd_pu_ai_monthly`): by script, not the queue, as its Air Bases are. A level takes 12 months, paid monthly from the treasury. One level for the first bomb, then enough to reach the wanted arsenal in five years, five at most, none past 1% of GDP a year after the first. An arms-control, UN or own ceiling caps the arsenal it orders for. It takes a better method only when the first makes less than it wants.
- **The arsenal it wants** (`nuclear_ai_desired_stockpile`): `nuclear_ai_peacetime_stockpile` (rank, innovation, war, a rival that seems bigger, × the taboo's factor; 25 at most), or `nuclear_ai_arms_race_wish` where that is more. The race (`nd_in_arms_race`: both armed great powers, the other our main rival) asks for 10% more than the rival's public estimate (`nuclear_ai_race_pressure`, P) and stops growing once `nd_pu_bill_share` passes 1% of GDP a year (owner, 2026-12-31). Past a line K (`nuclear_ai_race_line`, 250 × the taboo's factor) reluctance sets in (owner, 2027-01-01, in place of a cap of 300): the wish is K × (2 − K ÷ P), which is P at the line and never reaches 2K.

  | Taboo | Line | Two even rivals settle at | Rival 300 | Rival 400 | Rival 600 | Never above |
  |---|---|---|---|---|---|---|
  | 0 | 325 | 423 | 330 | 410 | 490 | 650 |
  | 40 | 250 | 326 | 311 | 358 | 406 | 500 |
  | 80 | 167 | 217 | 250 | 271 | 292 | 333 |

  Estimates are drawn yearly, 40% low to 50% high. Arsenals ratchet up on the high ones, toward 407 at a taboo of 40 over many decades, and can't pass it. In a race an AI trims only above twice its wish (`nd_taboo_ai_reduce_margin`), since at 1.5 times a low reading had it scrapping warheads about nine times a century (simulated).
- **Stopping.** It builds to that and no further (`nuclear_ai_stockpile_cap`), because warheads come by themselves while there is plutonium and the arsenal review takes apart what is past 1.5 times the wish (twice in a race), to no less than four fifths of the arsenal a review (`nd_taboo_ai_reduce_target_value`). At its limit, or a ceiling's, its Works keep one warhead's worth in store, not five (`nd_pu_store_wanted`). A cap of 0, as the 2026 start sets for countries without the bomb, means no program.
- **Funding** (`nuclear_ai_funding_wanted`): the first bomb's urgency, then 1 step for a project or 3 with a plausible attacker, 0 with none.

## Events Before the First Bomb

A setback (`nw_prolif_progress_setback`: a laboratory accident, civilian uses, other countries' sabotage and denunciations) takes its percent off the design and off one warhead's plutonium alike, and a gain (`nw_program_progress_gain`: the crash program) adds to both, plutonium only where a Works stands. A frozen or disarming program isn't offered the gains (`nuclear_program_may_advance`). Late in a program the plutonium is usually what is missing, so an event that moved only the design would change little. After the first bomb the store is left alone. The proliferation alert (`nuclear_weapon_events.18`) waits for 75% of the design and half the plutonium: at 75% of the design alone the bomb can be a year away.

## Saves and Starts

`nd_pu_migrate`, once a world: one level for every 15 warheads, at least one, a warhead's plutonium in store, and the hydrogen bomb for whoever fields ICBMs. Progress toward a next warhead turns into plutonium. A start that places its own sets `nd_pu_migrated` first: 1946 (three levels in the United States, the hydrogen bomb in focus at one step) and 2026 (one level for each of the nine).

## Where the Figures Come From

By the sums, not a game: from 1946 the Soviet Union's first bomb comes about July 1949 and Britain's July 1952; hydrogen bombs about July 1953 (United States), October 1954 and September 1957. Three American levels cost 0.11% of its GDP a year, one British 0.12%, in the 1946 start: the real programs' order of magnitude.

Open points:

- **Events move a first bomb by up to about a year either way.** The sums leave them out. In a 1946 game without the Works the Soviet bomb came in June 1950, not about September 1949: three program events (`nuclear_weapon_events.19`, `.20`, and probably other countries' answers to `.18`) took about 22 points of design, while Britain gained about 13 at once.
- **China doesn't grow in the 2026 start.** Its AI wants 11 to 17 warheads and has 21, while the real China adds about 0.7 a year at the mod's scale. That needs a general reason in `nuclear_ai_peacetime_stockpile`, such as catching up with a much larger rival.

Tests: `test_plutonium_works.py`. Self-check: `plutonium_output` ([nuclear-playtest.md](../../testing/nuclear-playtest.md)).
