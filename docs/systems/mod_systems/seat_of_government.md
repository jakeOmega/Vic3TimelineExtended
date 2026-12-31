# Seat of Government

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

A small building every country has in its capital, `building_te_seat_of_government`, that buys goods for the state. It exists so that a system's cost can be goods from the market instead of a share of GDP (owner, 2026-12-31). The first buyer is Cultural Hegemony: its programmes cost fine art ([cultural_hegemony.md](cultural_hegemony.md), "What the programmes buy").

## Where It Is

`te_seat_monthly` (every country but decentralized ones, monthly) places it in a capital that has none and removes any other the country holds, so a new country and a moved capital get theirs within a month. It isn't buildable, expandable or downsizeable. A state that changes hands loses it (`te_seat_on_state_owner_change`). It sits in `bg_public_infrastructure`: the government pays, no modifier in the game touches that group's throughput, and a nuclear strike's razing spares it. It employs 100 people, so the smallest country can staff it.

## What It Buys

Its one method carries 1 unit of art, and `te_seat_refresh` puts `te_seat_art_purchase` (`goods_input_fine_art_mult`) on the building at the units wanted less 1, so −1 buys nothing. It runs monthly and from each programme button. Call it at most once in an effect: a second call can't see the first one's modifier. The purchase follows the building's staffing, and goods bought this way are in the budget's government goods, not in a Budget Breakdown row of their own.

## Adding a Good

Give the method a 1-unit `goods_input_<good>_add`, register `goods_input_<good>_mult`, add a purchase modifier and a `te_seat_<good>_units` value, and extend `te_seat_refresh` and `te_seat_on_building_built`. A shortage doesn't lower what the building buys or pays: it only cuts output, and this one has none.

## What Doesn't Belong Here

Anyone can probably open the building and read what it buys (not checked in game), so a cost that would give away a secret, such as the size of a nuclear arsenal, stays in money (`nuclear_deterrence_values.txt`, UPKEEP).

**Not seen in game yet** (`docs/testing/cultural-hegemony-playtest.md`). Its icon is Government Administration's until it has its own.
