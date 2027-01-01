# Strategic Air War (`je_te_air_war`)

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

A country forms air wings at its Air Bases out of aeroplanes, fuel, ammunition and people. They bomb an enemy's industry,
infrastructure or cities, or intercept its bombers. Aircraft in armies are close air support and take no part. Behind the
`te_air_war_rule` game rule, on by default (owner, 2026-12-29); every reader goes through `te_air_war_on`.
Redesigned 2026-12-28 with the owner, who commented on the design before it was built.

Files: `te_air_war_*` in `common/scripted_effects/` (its header lists every variable), `scripted_triggers/`,
`script_values/` (every number), `scripted_guis/` (the tab's controls), `static_modifiers/`, `on_actions/`;
`gui/journal_entry_widgets/te_air_war_widget.gui`;
`common/buildings/05_zz_te_air_base.txt` and its methods in `te_air_base_pms.txt`;
`common/journal_entries/je_te_air_war.txt`, `events/te_air_war_events.txt`. Every figure is a first proposal, tried only
in a small model of the raids. `test_air_war.py` runs that model on the script's constants and holds the figures typed in
the text to the script; `docs/testing/air-war-playtest.md` lists what only the game can show.

## The Month

`te_aw_month` (country pulse, so ROOT is the country) does everything for a country with an Air Base, or one an enemy's
bombers reach: it forms the wings (`te_aw_form_wings`), and at war finds the enemies in reach, lets the AI choose, flies
the raids (`te_aw_war_month`). Then wings change role, the bases are told what to buy, and a player's panel has its
figures and the next raid worked out (`te_aw_note_panel`).

`te_aw_state_month` (state pulse) repairs a damaged state, whoever owns it by then, and is the only site that adds the
three damage modifiers. A raid only writes the variables: `add_modifier` reads its multiplier from ROOT, which in a raid
is the attacker.

## Air Wings

One wing for each Air Base level, held as two country variables, `te_aw_b` (bombers) and `te_aw_i` (interceptors), in
parts of a wing. Every empty level forms its wing in three months, side by side. A base short of people or goods
(`te_aw_supply_share`, from the `workforce_scaled` `state_te_aw_base_add`) forms them more slowly, and wings past what the
bases supply waste away over two years. Closing a base or losing its state takes its wing. An occupied state's base still
counts: the planes are pulled back (owner). Bases have no size limit.

| Goods a week for each wing | Aeroplanes | Ammunition | Radios | Oil |
|---|---|---|---|---|
| Forming | 40 | 10 | 8 | 10 |
| Standing by | 10 | 2 | 2 | 4 |
| Raiding | 15 | 27 | 3 | 29 |

The figures are propeller aircraft's; later ones buy more, and electronic components too (§ What a Wing Costs). The methods list the standing figures, and `te_aw_refresh_bases` turns each good up or down with a `goods_input_*_mult`
modifier for the country's mix of wings (`te_aw_bill_*`).

A level employs 1,000: the 300 who fly (200 soldiers, 100 officers) and 700 ground crew, 600 machinists and 100
engineers, then 400 and 300 from jets and 200 and 500 from stealth aircraft.

A base hires a tenth of its jobs a week, so a new one is about 35% staffed after a month, 70% after two and full after three.
**The jobs are very attractive** (`building_job_attractiveness_mult = 5` on every crew, 2026-12-31): in an AI game of the 2026
start the American bases filled at that pace, but China's went from 50% on March 1 to 27% on May 1 and France's from 50% to
20%, with throughput at 100%, so no good was short: they lost their staff. Not yet seen in game.

**Crews** are one method for each step of `te_aw_tech_target`, listing the step's bonus (`state_te_aw_aircraft_add`, for show)
and its goods (§ What a Wing Costs). They are no choice (owner, 2026-12-29: a cheaper crew could be picked again
each month). Each is unlocked by itself alone, so the panel offers only the one in place, and `te_aw_set_crews` moves the
bases each month, up with a technology or down where a new owner lacks it.
 The oil method's emissions line counts the oil of standing by, not of raids.

**Fuel** is a second method group: Aviation Fuel, Hydrogen Fuel (Electric Vehicles), Microfusion Engines (Microfusion
Cells) and Antimatter Engines (Antimatter Production). The last two raise what a raid does to far states to 85% and 100%,
averaged over the bases. The AI keeps the cheapest.

## What a Wing Costs

A large air force was cheap beside a modest army (owner, 2026-12-30): an average battalion's goods rise about 70 times
over the technology tree, and a wing's only doubled. So each step's goods follow the army. Money a week at base
prices, oil and Specialized doctrine; the average battalion is half infantry, a quarter artillery and a quarter tanks, the
newest of each at that step:

| Aircraft | Average battalion | Battalion of army aircraft | Wing standing by | Wing raiding | A new wing, in all |
|---|---|---|---|---|---|
| Propeller | £450 | £7,400 | £2,020 | £5,150 | £103,000 |
| Jet | £1,260 | £13,800 | £5,060 | £9,710 | £261,000 |
| Supersonic | £3,900 | £13,800 | £9,060 | £15,710 | £469,000 |
| Stealth | £5,660 | £29,000 | £14,980 | £24,590 | £777,000 |
| Aerospace | £17,000 | £77,600 | £38,020 | £59,150 | £1,975,000 |
| Orbital | £33,000 | £137,600 | £67,940 | £104,030 | £3,531,000 |

A wing standing by is so worth two to five average battalions, and half a battalion of the army's own aircraft from
stealth on. Before, it was £1,060 to £2,340. A forming wing buys four times the kit of a standing one, a raiding
one half as much again. The figures come from `te_aw_wing_price`, `te_aw_raid_price` and `te_aw_cost_week`, which
`test_air_war.py` holds to this table.

The cost is split over three goods, as the army's own aircraft split theirs. All in aeroplanes, it would have emptied the
market: in the 2026 start, on paper, 131 wings would have asked for 11,900 aeroplanes a week of the 17,000 the world makes,
nearly all of which other buildings buy already. A wing standing by buys:

| Aircraft | Aeroplanes | Radios | Electronic components |
|---|---|---|---|
| Propeller | 10 | 2 | 0 |
| Jet | 14 | 20 | 12 |
| Supersonic | 18 | 44 | 30 |
| Stealth | 20 | 84 | 60 |
| Aerospace | 35 | 222 | 180 |
| Orbital | 50 | 400 | 346 |

## Effectiveness

`te_aw_effectiveness` is 1 + `country_te_aw_effectiveness_mult`, and every rule counts wings times it: at +100%, 10 wings
do as 20 and lose the same share. Anything can add to the modifier. Technology gives +50% (Jet Engine Technology), +75%
(Supersonic Aircraft), +150% (Stealth Technology), +250% (Space Militarization) or +400% (Orbital Weapon Platforms), each
replacing the last, climbing over two years (`te_aw_rearm`). A Satellite Network multiplies the total by up to 1.5 and cuts
`te_aw_stray` by up to 75% (`satellites.md`). Wings then buy more goods (`te_aw_kit`). Military
Bases get the technology bonus at the same pace.

## Doctrine and Roles

Missions (owner, 2026-12-29): `te_aw_share_1`, `_2` and `_3` are the percentages of the wings on Industry, Infrastructure and
Cities, moved in steps of 5, and the rest are Home Defense. A new country starts at 25, 10 and 0. The split stands in peace too,
so a war's raids start with its first month. (Infrastructure was Railways until 2026-12-30, and script still calls it `rail`.) Cities go back to 0 after each war, so they are ordered anew. A law that
forbids them turns their share over to Industry. `te_aw_set_split` sets all three at once, `te_aw_move_share` one.
A save from before missions keeps its one order with its whole share.

The three together (`te_aw_share_now`) are the wings that are to bomb. Wings move toward it by a twelfth
of them a month under Specialized (the default) and at once under Multirole, whose wings buy 40% more goods, 15% with
jets. New wings go to the role that is short. A change of doctrine keeps the slow pace for a year and costs 25% of
effectiveness, fading over it. A raid flies with the bombers there are, not with those ordered.

## Defense

0.8 for each interceptor wing, times effectiveness, and 0.4 for each Military Base level (at most 12), times the
technology bonus. A missile battery adds 0.4 more for each level of its base, directed energy 0.8, at most 24 over the country
(`state_te_aw_ground_add`, `te_aw_battery_points`), so what a country's ground defense is worth depends on its technology and
how many batteries it has (2026-12-31; before, 30 levels were the most that counted, and a start date had to weaken one
attacker by name). A battery also halves the damage cap of its own state. Then neighbors on its side add half their interceptors' points (`te_aw_allies`); all times 1.25 with Radar.

A country's wars are one air war: one entry, one pool of wings, one enemy bombed at a time (`te_aw_enemy`). All who
bomb a country in a month are one force against its defense, whichever war they come from (owner, 2026-12-29):
`te_aw_with` is the strength of the others, and it raises the share that gets through and lowers the losses. Each raider
costs the interceptors the part its own bombers make up. Dividing the wings among enemies was left out: it would weaken
each raid, and Auto's turns do better than an even split against any real defense.

**Spare wings** go on to a second enemy in the same month (owner, 2026-12-29). They are what a mission has left after its
three rounds (`te_aw_over_1` to `_3`), less the first raid's losses, and `te_aw_pick_second` sends them where they would
hurt most (`te_aw_second`), with Auto off too: a wing or more, and only where half would get through
(`te_aw_second_through_min`). They have helped the first raid get through. The second is a raid of their own strength, with
its own losses and helpers, but without the 2% they already paid. While it is worked out `te_aw_on_second` stands, and
`te_aw_sent_now` and `te_aw_sent_1` to `_3` count the spare wings alone, so both raids run the same script. It matters
where a force outgrows an enemy: 100 wings against a country of 60 million with 25 interceptor wings leave about 30 a month
with nothing to hit once it is worn down, and in the model a small second enemy then goes from untouched to about 95%.

A player's **Auto** (on by default; `te_aw_manual` when off) and every AI country aim each month at the enemy whom one
raid would hurt most with the present missions (`te_aw_pick_best`), and change only for one better by a quarter. Each mission's part of
the score is what it would destroy over what all the enemies in reach have of it, so factories, railways and people compare. Between
two like enemies Auto takes turns. Next Enemy
turns Auto off. Allies help only against a country they fight too
(`te_aw_mark_allies`).

## Reach

Range counts from Air Bases, not from any land our side holds (owner, 2026-12-28). `te_aw_mark_side` lists our side's states
with a base, "our side" being every co-belligerent, and `te_aw_mark_reach` writes `te_aw_rng` on each of an enemy's states:
1 in a base's strategic region, next to a base's state, or on the same Sea Node; 0.7 in the rest of a region reached so;
otherwise 0, 0.4 with Jet Engine Technology and 0.7 with Supersonic Aircraft, or more with the late fuels. With no base on
our side nothing is in reach, whatever the technology. A base in a state the enemy holds launches nothing
(`te_aw_can_launch`), though its wings still count. A state our side already occupies is out. An ally's
base counts only against enemies that ally fights: in separate wars `te_aw_mark_side_against` marks the side again for
each enemy. The map shows the whole side's range. This doesn't use the nuclear system's `nd_reach` lists, which exist only for armed countries.

One effect rates a state, `te_aw_rate_reach`, and the Map Room's Bomber Range (116) asks it for every state in the world, at
peace too, so the map and the raids can't disagree. The tab's header has a button for that map, and the entry paints
the same map while it is open (owner, 2026-12-29), with every bombed state striped pink and its damage on the hover. The map is
as old as the month.

## A Raid

The share that gets through is wings sent ÷ (wings sent + defense), with the wings of everyone who bombs the country. It is also the most damage a state can take, halved by
a Missile Defense System. All missions fly as one force: the share that gets through and the losses count every bomber, and
each mission has its part of them (`te_aw_sent_1` to `_3`). Each fills the best state first (GDP for industry, `te_aw_worth_2` for infrastructure: the state's own plus a tenth of the electricity it makes a week; people for
cities, each times its reach and what still stands), one wing for each million people and at least one, then go on to the
next. Wings left over go round again, three times at most. A full raid does 0.15 × the state's limit × reach × technology
(1, then 1.15, 1.3 and 1.6). Damage runs 0 to 1 for each of the three kinds and is repaired by 4% a month at war, 10% in
peace, so full raids take 8 months to the limit and a quiet month gives little back (owner, 2026-12-29). At full damage: manufacturing throughput −100%; infrastructure −80% (owner, 2026-12-29: many states have twice
what they use, which −40% never reached) and railway and power plant throughput −50%, with
its lines carrying 80% less to and from its power grid (2026-12-30, [`power_grids.md`](power_grids.md) § What brings the lines down);
standard of living −4 and tax collection −25%. Throughput bonuses add up, so a state whose factories have +100% keeps half
its output at −100%. The infrastructure cut is statewide, so highways and airports need no penalty of their own.

A raid on industry or infrastructure also does 30% of its damage to the city, down to 5% with Precision-Guided Munitions. A raid
on cities does 30% of its damage to industry. The damage done to a city kills up to 1.2% of a state's people at 1, halved
by the shelters of `te_aw.1`. The kill effect is only known to take a literal, so `te_aw_kill_people` takes the
largest of six steps there is room for and keeps the rest on the state (`te_aw_toll`) for the next raid (2026-12-30: precise
raids on industry each fell under the lowest step, so nobody died), and tells Demographics first (`te_demog_note_kills`).

Whatever lands on a city also devastates its state region: 30 points for a whole city's damage (`te_aw_devastate`), so
raids on cities leave 10 to 15% after a heavy year (80% through). Raids on industry and infrastructure add a point or two in
their first months, which the decay of 1.2 points a month then takes back. The base game's own rules do the rest:
infrastructure, throughput, construction, mortality and migration, war support, and the slow decay. The whole state region
is hit, with any part of it that another country owns.

## Reactors in Reach

2026-12-31, tie 12 of the ties between systems. Every figure is a first proposal.

- **Marking.** While an attacker lists its enemies, each enemy state with a Nuclear Plant or [Plutonium Works](plutonium_works.md) that it reaches at 0.5 or better (`te_aw_rx_reach`)
  gets `te_aw_rx` for 62 days (`te_aw_rx_mark`). A player is told once a war (`te_aw_reactors_reached_notice`).
- **The risk** (`te_aw_rx_risk`, at the end of each state's raid). 20% (`te_aw_rx_melt`) times the damage the raid did, so 3% to 5% for a full
  month on infrastructure, half that on industry or cities. The Ministry of Consumer Protection halves it at level 3 and
  quarters it at 5. It is rolled as 1 in 10 and then in tenths of a percent, since it can fall below 1%. A country has one meltdown at a time (`te_aw_has_meltdown`).
- **The meltdown** (`te_aw.6`). The options are the random accident's (`te_meltdown_effects.txt`), and the state gets
  `te_aw_meltdown_modifier`. The attacker gains 5 infamy and is told.
- **Shutting down.** The order (`te_aw_rx_shut`, a checkbox in the tab's Orders) stops every plant in a marked state with
  `te_aw_reactors_shut_modifier`, and a stopped plant can't melt down. The grid feels it at its next balancing. Nothing takes the modifier
  off: it runs out within two months, so the order can't be flipped around the day of a raid. The order outlasts the war, with or without an Air Base. The AI
  gives it while somebody bombs it.
- **The nuclear program.** Raids on industry slow it: `te_aw_slowed_program_modifier` is 50% × the share of manufacturing lost
  (`te_aw_program_loss`, This War's own measure), refreshed each month. `nuclear_program_display_aid_bonus` leaves it out of the foreign part.

## Losses

The attacker loses 2% of the wings sent a month plus 4% × defense ÷ wings sent, at most half. Interceptors lose half as
many as the bombers at even odds, times wings sent ÷ defense, at most 10% of them, shared with the allies who helped.

A lost wing kills the 300 who flew it (`te_aw_kill_crews`), shared among the states by base levels. The kill effects
choose by profession, never by workplace, so some of the dead come from barracks beside a base; a pop type of its own is
issue #3118. Ground crew survive. The dead count as war dead in the census.

## What a Year of Raids Does

From the model in `test_air_war.py`, with no effectiveness bonus and losses replaced. The first four rows and the last
have Radar; the first two and the last 10 Military Base levels.

| Sent | Kept home | Defender | Through | Manufacturing, country | Worst state | Wings lost |
|---|---|---|---|---|---|---|
| 20 | 20 | 60 million | 44% | −19% | −43% | 17 |
| 40 | 13 | 60 million | 69% | −56% | −66% | 18 |
| 20 | none, 10 Military Bases | 7.5 million | 80% | −77% | −77% | 7 |
| 20 | none, 30 Military Bases | 7.5 million | 57% | −55% | −55% | 12 |
| 20 | none, 30 Military Bases with batteries | 7.5 million | 40% | −19% | −19% | 19 |
| 40 | nothing | 60 million | 100% | −92% | −96% | 10 |
| 100 | nothing | 7.5 million | 100% | −96% | −96% | 24 |
| 1 | 100 | 60 million | 1% | 0% | −0.1% | 6 |

## Infamy and War Support

Raids on cities (and only those) add 0.39 infamy a month times the share of wings on that mission, under infamy's decay, and a
UN aggression record. Limited War, Humanitarian Regulations and War Crimes Forbidden each forbid them.

`te_aw_terror` is the city damage averaged over the bombed country's people. It counts in every war that one of the
bombers is in (`te_aw_raiders`). Its war support a beat is that times −3 at
first, fading to −1 over a year. It never helps the bombed country.

## The AI

Orders are chosen each month in `te_aw_ai_choose`, never by the buttons. Home Defense in default, with no wings, when under
20% would get through, or when a stronger enemy is bombing it. Cities only under Total War, and then only when it is
losing or bombed itself: half its bombers, with half on industry. Once the war is two years old, half on railways and half on
industry. Otherwise three quarters on industry and a quarter on railways. It sends all its wings when losing or
under Total War with nobody bombing it (2026-12-30: with raiders about, that left no interceptors at all), 35% when short of half a year's raids in gold, and 65% otherwise.

It wants a wing for every ten battalions in peace and every four at war with an enemy in reach of either side, out of
default and while they cost no more than a quarter of its military spending, or a third at war with an enemy in reach (`te_aw_may_build_base`). It also has to afford
each new one (`te_aw_ai_can_afford_base`): under a quarter of its credit used, upkeep of the levels waiting within a tenth
of its weekly surplus, and their building and first wings within thirteen weeks' surplus. At war with an enemy
in reach those are a half, three tenths and 39 weeks, or it pays from its reserves. The upkeep counts goods and
wages, of finished bases too. A country in
severe trouble (`te_aw_ai_is_broke`: in default, or three quarters of its credit used and still borrowing, with no enemy in
reach) closes a quarter of its levels after three months and every three months after, where they are worth least, and in
peace orders none for five years (`te_aw_ai_close_bases`, owner, 2026-12-29). The engine's builder
passes over most government buildings, so an AI country orders its bases itself, and `can_downsize` keeps the engine from
taking them down to save money unless it has two more than it wants (`te_aw_ai_may_shed_base`, 2026-12-30): one level every second month,
or one a month at war with an enemy in reach (`te_aw_ai_order_base`). The level stands at once and its construction, 400 points at
the market's price, comes out of the treasury (`te_aw_ai_level_build`, 2026-12-31), as garrisons do: in the government's queue half
the countries that ordered a base never got one. It puts them first in
states next to an enemy or across a sea from one, and in peace next to a rival (`te_aw_base_ai_value`), spread out and
where there are people to staff them (`te_aw_base_site_rank`). **Batteries.** At war with an enemy in reach, an AI country that knows Missile Defense Systems, with or without bombers of its own, puts them on its Military
Bases, and builds more bases, a level a month, which stands at once and is paid from the treasury like its Air Bases
(`te_aw_ai_order_batteries`, 2026-12-31): one for every eight battalions,
60 at most, where a level's upkeep of about £1,800 a week and its building fit the same shares of its surplus as an Air
Base's, or its reserves cover the building and a year. They go where the people are, spread out, and first to states already
hit. The methods stay on after the war.

In peace it goes back
to 35% bombers, split the same way, and takes Multirole once it has jets and can pay (`te_aw_ai_peace`).

## The Tab and the Entry

The whole page is a sixth tab of the Military panel, Air War (`te_aw_tab_body`, owner, 2026-12-29; mock-up
https://claude.ai/artifact/STZU8gmh6yfSMQpp7Qn256, after the first panel's, https://claude.ai/artifact/Vrdhd6cuyEGGTJbN7w8CgL).
It is there in peace too, on the strip with the rule on and greyed until the country takes part (`te_aw_stands`). The journal
entry runs only while the country is at war (`te_aw_war`), added at the month or the day after a war begins, and is a summary:
whom we bomb, the missions on one bar, who bombs us, civilians killed and wings lost, and a button to the tab. An entry
that ends with its war clears nothing (`te_aw_end` runs from it only when the rule goes off).

From the top: four figures (Air Wings, Effectiveness, Air Defense,
Supplied), Orders (the target, the missions, a table of 25 points either way, the doctrine), Next Raid (only while we bomb, mission by mission, six states each and three more of a second enemy, under its flag), Our Wings, Raids on Us, This War and Air Bases. A country with no base
sees its dead of the raids and how to get a first wing. The buttons and what they set are live. Whatever has to walk
states, such as the levels, the Military Bases or the enemy's defense, is stored at the month (`te_aw_p_*`), and the next
raid is worked out again after each new order by the hidden `te_aw.3`, and the day after a war begins or ends (`te_aw_war_news`,
`te_aw.4`), with the enemies in reach and the map; raids stay monthly. That forecast flies the raid's own rounds without
the damage and leaves its rows on the enemy's states in timed variables. Icons: `docs/systems/air_war_gui_icons.md`.

This War is a table of Ours and Theirs (owner, 2026-12-29): civilians and aircrew killed, wings lost, states damaged, and
the manufacturing throughput and infrastructure lost as a share of the country. Theirs counts what our own raids did, so the
wings are those our bombers and interceptors shot down and the damage is that of states our raids hit (`te_aw_k_*`), against
all the countries we bombed. Damage an ally did to the same state is in it. The shares are taken at the month
(`te_aw_note_panel`), and all of it ends with the war.

Where the build differs from the mock-ups: the map button is the round one in the header, as in every system's tab, an enemy's name brings its own flag, a bombed country's War Support has a line
of its own beside its dead, the Air Bases section shows in war too and starts closed, and there is no Build an Air Base
button, because nothing in the game's interface opens that list from a journal entry.

## Disarmament and Nuclear Strikes

A Demilitarized Zone and Forced Disarmament dismantle the bases in their states, and none can be built in a zone. A
tactical nuclear strike halves them. A state collapse leaves them, since its texts name what it removes.

## What Was Left Out

- Air Bases as a target, and wings formed from the Strategic Reserve's aeroplanes (both the owner's choice for now).
- Airmen as a pop type (#3118).
- Choosing single states as targets: the raids pick the best in reach.
- Bombing a country we are not at war with.
