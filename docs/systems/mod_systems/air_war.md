# Strategic Air War (`je_te_air_war`)

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

A country at war sends its aircraft against an enemy's industry, railways or cities, or keeps them at home. Behind the
`te_air_war_rule` game rule, off by default until it has been played; every reader goes through `te_air_war_on`.

Files: `te_air_war_*` in `common/scripted_effects/` (its header lists every variable), `scripted_triggers/`,
`script_values/` (every number), `scripted_buttons/`, `static_modifiers/`, `on_actions/`, `scripted_progress_bars/`;
`common/journal_entries/je_te_air_war.txt`, `events/te_air_war_events.txt`. Every figure is a first proposal.
`test_air_war.py` holds the figures typed in the text to the script; `docs/testing/air-war-playtest.md` lists what only
the game can show.

## The Month

`te_aw_month` (country pulse) does everything for a country at war that has bombers, or that an enemy's can reach: it
finds the enemies in reach, counts the damage to its own cities, lets the AI choose, flies the raids and refreshes the
attacker's modifiers. The entry only shows this and holds the orders. An order counts from the next raids, and the home
defense reads the effort *last flown* (`te_aw_flown`), so switching back and forth gains nothing and no lock is needed.

`te_aw_state_month` (state pulse) repairs a damaged state, whoever owns it by then. `te_aw_refresh_state` is the only site
that adds the three damage modifiers.

## Air Strength and Defense

`te_aw_force_now`: aircraft battalions, each type weighted by its offense over the first bomber's. Defense
(`te_aw_defense_now`) is that force times its home share (1.25 with everything at home, then 0.78, 0.56 and 0.34 at
effort 1 to 3), plus 0.2 for each Military Base level (at most 8) times the best aircraft the country knows
(`te_aw_grade`), all times 1.25 with Radar. A Missile Defense System halves a hit in its own state.

## Reach

`te_aw_mark_reach` writes `te_aw_rng` on each of an enemy's states: 1 when the state is next to land our side holds,
within our strategic adjacency across a sea, or in a strategic region where our side holds land; 0.7 in the rest of a
region it reaches so; otherwise 0, 0.4 with Jet Engine Technology and 0.7 with Supersonic Aircraft. "Our side" is every
co-belligerent. A state our side already occupies is out. This doesn't use the nuclear system's `nd_reach` lists, which
exist only for armed countries.

## A Raid

A month's raids hit as many states as the effort, best first: GDP for industry, infrastructure for railways, people for
cities, each times its reach and what still stands. Each hit is 0.3 × the share that gets through (force sent over force
sent plus 0.8 × defense) × mass (the force sent at one state against 1 for each 200,000 people) × reach × technology
(1, then 1.15, 1.3 and 1.6). Damage runs 0 to 1 for each of the three kinds and is repaired by 10% a month at war, 20%
in peace. At full damage: manufacturing throughput −50%; infrastructure −60%; standard of living −4 and tax collection
−25%.

A raid on industry or railways also does 30% of its damage to the city, down to 5% with Precision-Guided Munitions. A
raid on cities does 30% of its damage to industry. City damage kills up to 0.6% of a state's people at a hit of 1,
halved by the shelters of `te_aw.1`. The kill effect is only known to take a literal, so `te_aw_kill_people` takes the
nearest of five steps, and tells Demographics first (`te_demog_note_kills`).

## Air Bases

`building_air_base` (Bombing Aircraft; hidden while the rule is off) employs 800 soldiers and 200 officers a level and
grants `state_te_aw_base_add`, five battalions of aircraft served a staffed level. `te_aw_base_mult` runs from 0.5 with
none served to 1 with all, and multiplies the force sent, its cost and its losses. A base has no part in the home
defense. The AI builds levels for all its aircraft at war and half of them in peace, never more
(`te_aw_may_build_base`).

`te_aw_kill_crews` kills 100 people a month for each battalion times the loss rate, four soldiers to one officer, shared
among the states by what their bases serve, or by barracks levels in a country with no staffed base, at most half a base
in a month. The kill effects choose by profession, never by workplace, so some of the dead come from barracks beside a
base; a pop type of its own is issue #3118. The dead count as war dead in the census. Its icon is the Military Base's for
now.

A Demilitarized Zone and Forced Disarmament dismantle the bases in their states, and none can be built in a zone. A
tactical nuclear strike halves them. A state collapse leaves them, since its texts name what it removes.

## What It Costs

£7,800 a month for each point of strength sent; more aeroplanes bought by the barracks for losses, which grow with the
defense met (`te_aw_losses_modifier`); and 20% of the aircraft's offense and defense in battle for each step of effort.
No effect takes men from a battalion, so people die through the bases (above). Raids on cities (and only those) add 0.13 infamy a month for each
step of effort and a UN aggression record. Limited War, Humanitarian Regulations and War Crimes Forbidden each forbid
them.

## Cities and War Support

`te_aw_terror` is the city damage averaged over the bombed country's people. Its war support a beat is that times
(−2 + 0.25 for each month of it), at most +1: the raids wear a country down for eight months and harden it after.

## The AI

Chosen each month in `te_aw_ai_choose`, never by the buttons. Home Defense in default, with under 3 strength, when under
20% would get through, or when a stronger enemy is bombing it. Cities only under Total War, and then only when it is
losing or bombed itself. Railways once the war is two years old. Otherwise industry. Effort 3 when losing or under Total
War, 1 when short of six months' cost in gold.

## What Was Left Out

- Men lost from battalions (no effect does it), and Airmen as a pop type (#3118).
- Air Bases as a target.
- Choosing single states as targets: the raids pick the best in reach.
- Bombing a country we are not at war with.
