# Satellites

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

A Satellite Network for each country with a Space Program, its own or its space agency's (`te_sat_has_program`; owner, 2027-01-01), and the campaign that destroys one. Built 2026-12-31 from the
owner's comments on the design of the same day (https://claude.ai/artifact/2ms6Y1htvtTPJQrpGZWjGe): the one-click strike it
replaces was underwhelming, technology made no difference to it, and it cost every target the same. **Not yet seen in game;
every figure is a first proposal.**

**Files:** `te_satellite_values.txt` (every figure; its header lists the variables), `te_satellite_effects.txt`,
`te_satellite_messages.txt`; the action `te_asat_strike_action.txt`; the event `te_orbital_debris.2`; the orders
`te_sat_order_sgui` and the debris list `te_sat_debris_sgui` in `te_orbital_debris_sguis.txt`; `te_sat_network` in
`te_orbital_debris_modifiers.txt`; the rows in `te_sr_sec_orbit` (`space_race_widget.gui`). Tests: `test_satellites.py`,
`test_orbital_debris.py`. The debris itself is `space_race.md`, *Orbital debris*.

## The Satellite Network

- **Strength.** `te_sat_net`, 0 to a ceiling: `country_te_satellite_ceiling_add`, which nine technologies carry (100 in all by
  era 13), less 0.5% a point of the debris index. A program's first month starts full; after that it regains 5% of the ceiling
  a month plus the launches ordered. With no Space Program, or the space race rule off, the variables, the lists and the
  modifier go.
- **Through an agency.** `te_io_sa_shares` walks the country's seats (`te_io_in`) and saves each organization as `te_io_o`, which the
  check of the host reads. It didn't until January 1, 2027, so no member but the host had a network, and `error.log` said
  "Undefined event target 'te_io_o'" once a month for each of them.
- **What our forces use.** `te_sat_use`: our own network, or half the best among the countries beside us in a war, if that is
  more. `te_sat_refresh` works it out and is the one site of the modifier `te_sat_network` (armies +0.2% a point, electronics
  industries' throughput +0.2%). It runs monthly, and on the target when a campaign opens.
- **What reads it directly.** `te_aw_effectiveness` is multiplied by `te_sat_air_factor`: added to a +400% technology bonus,
  25% would be worth only 5%. `te_aw_stray` is multiplied by `te_sat_city_factor`. The two satellite terms of nuclear command
  (reliability +5, redundancy +2) and the event weight for a false warning (four steps, since an `ai_chance` factor takes only a number) follow `te_sat_share_up`, the part of its
  technology's ceiling that is up; it is 1 with the space race off. A nuclear power that has Satellite Communications but no
  Space Program and no ally with one therefore gets none of the three.

## The Campaign

- **Opening.** `te_asat_strike_effect` destroys attack / (attack + defense) of the network (`te_sat_share`), books the case,
  the relations, the records and the UN hook, and puts the target on two lists of the striker: `te_sat_struck` (once a war)
  and `te_sat_campaigns`. The callers show the infamy as a visible effect and save `scope:te_asat_striker` and
  `scope:te_asat_target` first.
- **Each month** (`te_sat_campaign_month`): 0.3 of that share of what is left, times the part of our Launch Capacity that
  arrives, and 0.3 infamy. A peace takes one country a month off the lists. Lists don't pass to a revolution's winner, so its
  campaigns end.
- **Debris.** 0.6 a point destroyed, half with Directed Energy Weapons, a quarter with Orbital Weapon Platforms, split evenly
  between the pools (`te_sat_hit`). Each striker's tally of this year and last is in the debris row's hover.
- **The answer.** `te_orbital_debris.2` gives the target Keep It Full, a campaign of its own at half the infamy, or 15 more
  case strength for the striker. The answer sends a notification, not the event: two events that fire each other are a cycle.

## Launches

An order is points a month: what the network needs (`te_sat_need`, which expects last month's losses again), up to the limit
the player set (`te_sat_limit`; 1000 is Keep It Full). The AI's limit is 5% of its fixed income at the market's price. The
Seat of Government buys the Launch Capacity, 100 a week for each point, and 10 a week for each point of the ceiling of each
network we strike (`te_seat_launch_units`; the Space Program can't, because its missions already scale that good on it).

`te_sat_monthly` runs just before `te_seat_monthly` in the same on_action: it raises what the last order bought, then places
the next. A button only changes the limit, so nothing goes up unpaid. Scarcity is read from the price: all of an order arrives
up to 50% above the base price, none at twice (`te_sat_supply`).

## Notices

`te_debris_tell_climb` (global, monthly) tells players who use orbit when strikes have added 10 points since the last notice
and when the index reaches a new tier; `te_sat_campaign_notice` goes out when a campaign begins between two others. One
Popups row, `debris`, switches both off. It has no popup choice.

## The AI

`te_asat_ai_would_strike`: at war, solvent, a quarter or more destroyed at once, and the monthly bill within 5% of its fixed
income. The action's `evaluation_chance` is 3 times as high when losing, a tenth against a nuclear power, and almost nothing at
Hazardous debris unless losing. It halts at Hazardous debris unless it is losing, and in default. Script can't see an
offensive coming, so the design's "just before an offensive" is not built.
