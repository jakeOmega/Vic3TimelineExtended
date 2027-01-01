# Seat of Government

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

A small building every country has in its capital, `building_te_seat_of_government`, that buys goods for the state. It exists so that a system's cost can be goods from the market instead of a share of GDP (owner, 2026-12-31). The buyers are Cultural Hegemony: its programmes cost fine art ([cultural_hegemony.md](cultural_hegemony.md), "What the programmes buy"), the nuclear deterrent, whose upkeep takes goods ([nuclear_crisis_design.md](../nuclear_crisis_design.md)), nuclear programs, the Satellite Network ([satellites.md](satellites.md)), Aerosol Injection ([global_warming.md](global_warming.md)), and hosting a world event ([cultural_hegemony.md](cultural_hegemony.md)).

## Where It Is

`te_seat_monthly` (every country but decentralized ones, monthly) places it in a capital that has none and removes any other the country holds, so a new country and a moved capital get theirs within a month. It isn't buildable, expandable or downsizeable. A state that changes hands loses it (`te_seat_on_state_owner_change`). It sits in `bg_public_infrastructure`: the government pays, no modifier in the game names that group's throughput, and a nuclear strike's razing spares it. It employs 100 people, so the smallest country can staff it.

## What It Buys

Its one method carries 1 unit of art, and `te_seat_refresh` puts `te_seat_art_purchase` (`goods_input_fine_art_mult`) on the building at the units wanted, divided by the building's throughput (`te_seat_throughput_factor`: a country-wide bonus would buy that much more), less 1, so −1 buys nothing. It runs monthly and from each programme button. Call it at most once in an effect: a second call can't see the first one's modifier. The purchase follows the building's staffing, and each purchase shows in the Budget Breakdown on the row of the system it serves ([budget_breakdown.md](../budget_breakdown.md), "Seat of Government").

The nuclear deterrent's steel, oil, explosives and electronic components work the same way, in sets: the method's four lines are one goods set (4, 5, 4 and 5 units), and `te_seat_nuclear_purchase` scales them together, in the exact amount `nd_upkeep_goods_sets` gives for the true arsenal. `te_seat_nuclear_refresh` runs from the monthly pulse alone, because the posture effects can run twice in a block. It keeps the order in `te_seat_nuclear_sets`; `te_seat_nuclear_sets_bought` is that order at the building's staffing, and its cost at `nd_upkeep_goods_price` comes off the money charged (`nd_upkeep_charged_weekly`). So a posture change, a half-staffed building or a missing one is paid in money until the purchase catches up, and nothing is paid twice. The deduction uses the market's price and the building pays its state's, so the two can differ a little.

A nuclear program's goods (`nuclear_program_goods_sets`, in sets of 4 steel, 5 engines, 5 tools and 10 electricity) go through `te_seat_program_refresh`, monthly. The steel shares the deterrent's line, so it has a modifier of its own, `te_seat_program_steel_purchase`, at the sets wanted with no 1 taken off: two purchases of one good add up on the one line, and the method's own unit comes off once.

Aerosol Injection's (`gw_aerosol_sets_wanted`, in sets of 8 sulfur, 8 oil, 1 aeroplane and 2 engines) go through `te_seat_haze_refresh`, monthly, the same way: the sulfur and aeroplanes have lines of their own, and the oil and engines share others' through `te_seat_haze_fuel_purchase`, whose factors (1.6 and 0.4) turn those 5-unit lines into the haze's 8 and 2.

A world event's host buys `ch_we_sets_now` (sets of 6 steel, 5 glass, 10 services and 1 fine art) through `te_seat_event_refresh`, split the same way: `te_seat_event_purchase` and, for the shared steel and art, `te_seat_event_art_purchase`.

An Antarctic station (`te_antarctic_station_sets`, [global_commons.md](global_commons.md)) and the bomb shelters of Civil Defense (`nd_taboo_shelter_sets`, 0.2 sets of 12 steel and 10 tools for every million people, beside the wardens' pay in money) use only lines others own, so `te_seat_civil_refresh` puts their two modifiers on while they are wanted and there is nothing to take off.

Launch Capacity for satellites and strikes on them (`te_seat_launch_units`, [satellites.md](satellites.md)) has a 1-unit line of its own and `te_seat_launch_purchase`, set in `te_seat_monthly`.

## Adding a Good

Give the method a 1-unit `goods_input_<good>_add`, register `goods_input_<good>_mult`, add a purchase modifier and a `te_seat_<good>_units` value, and extend `te_seat_refresh` and `te_seat_on_building_built`. A shortage doesn't lower what the building buys or pays: it only cuts output, and this one has none.

## Adding a Purchase

A new system that buys through the building, with goods it already has or a new one:

1. A `te_seat_<purpose>_purchase` modifier for its set, a value for the sets wanted, and a refresh effect called from `te_seat_monthly`, like the haze's.
2. In that effect, keep the order itself: `set_variable = { name = te_seat_buys_<purpose> value = <sets wanted> }`, removed when nothing is wanted.
3. One line in `SEAT_PURCHASES` (`scripts/generators/gen_budget_breakdown.py`): the purpose, the row, the words for the row's hover, that variable and the goods in a set. For a row of its own, also add the system to `SOURCES["expense"]`, which puts it under Program Costs. Then run the generator.
4. Its modifiers in `test_budget_breakdown.SeatOfGovernmentTest.MODIFIERS`, which fails until all three agree.

## What Others Can See

Anyone can probably open the building and read what it buys (not checked in game). The owner accepted that for the nuclear deterrent (2026-12-31): only a human who does the sums could count warheads by it, and the AI never reads the building. Ask before adding another cost that gives a secret away.

**Seen in game** 2026-12-31 (a 1946 start, read in October 1946): 103 buildings for 103 countries, Great Britain and Russia buying exactly their multiplier plus 1 (times Britain's 1% throughput, since divided out), everyone else nothing. The deterrent's goods were seen the same day in a second 1946 game: the United States bought 2.00 sets in July and 2.50 in October, unit for unit, and its August log line took the cost of 2.25 off the bill. The market was short of some of them: the building still buys and pays for all of it, since a shortage only cuts output. A nuclear program's goods were seen in the late start's 1946 game, played to February 1966 (its report, 2026-12-31): 16 steel, 20 engines, 20 tools and 40 electricity a step, times throughput, in France and West Germany in 1960, and none in Britain while its program was frozen. Dear electricity cost the Soviet program nothing and Britain's at most 6.2% in six funded months. In the same game the United States was short of the deterrent's goods in August 1950 (5.5 of 10.5 sets) and bought all 15 in 1965. Its icon is Government Administration's until it has its own.
