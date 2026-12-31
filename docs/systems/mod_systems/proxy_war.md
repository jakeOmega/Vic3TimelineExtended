# Proxy and Asymmetric Warfare

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

**The switch.** `te_proxy_war_on` (`common/scripted_triggers/te_proxy_war_triggers.txt`) turns the whole system on, and is
on since 2026-12-29 (owner), together with Rebellions' `te_reb_on`; the game rule
Rebellions and Proxy Warfare (`te_rebellions_rule`) turns both off. Loaded with it off, a save's pacts and records end at the
next monthly pulse. Design, with what two reviews changed:
`docs/superpowers/specs/2026-12-24-proxy-asymmetric-warfare-design.md`. Every number is a first proposal, in
`common/script_values/te_proxy_war_values.txt` and `te_resistance_values.txt`.

## Send Arms

**A country outside a war can arm a country in it** (2026-12-24): the pact `te_px_arms_action`
(`common/diplomatic_actions/te_proxy_war_actions.txt`), public, one-sided, 50 influence. The client gets
Foreign Arms (`te_px_foreign_arms_modifier`, +10% offense and defense times the root of the backers' weights summed, at most
two times) and a monthly payment. The enemy's relations with the backer fall each month. Either side can end it.
Where goods can reach the client, weapons worth up to the payment are shipped too, and the backer is paid what they sell for
([`lend_lease.md`](lend_lease.md)).

- **The client is asked** (owner, 2026-12-28: it ends up owing an obligation). The menu's action is `te_px_offer_action`,
  which needs approval and has no pact. Accepted, it makes the pact by script (`te_px_arm`). An approval pact would be forced
  for a year. An AI takes arms when the enemy's army is stronger, or from a friend, and not from a rival or a country it is
  on bad terms with (`accept_score`, `te_px_take_*`). A refusal keeps every AI from offering for a year (`te_px_declined`).
  In `te_px.1` both sides have asked for arms, so an AI side takes them; a player's side is asked by `te_px.6`.
- **The pact is the switch, the record is the state.** A pact holds no months and no enemy, so the backer carries
  `te_px_client`, `_enemy`, `_state`, `_months`, `_weight`, `_pay` (header of `te_proxy_war_effects.txt`). One client at a
  time, so the record is plain variables. Its enemy is the client's largest by GDP when the arms began, and the arms last
  as long as that war does, even if the client is still fighting someone else.
- **The backer's monthly pulse** (`te_px_month`) pays, refreshes the client's arms (`te_px_refresh_client`, the one refresh
  site) and, once the war is over, settles. The pact's own end (`te_px_pact_ended`) does the same earlier if the engine runs
  it. A record is cleared before its pact is removed, so nothing settles twice. A record without a pact, as a revolution's
  winner inherits, ends quietly.
- **Weight, not rank.** GDP over the enemy's, at most 4, no floor, halved where supplies can't reach
  (`te_px_supplies_reach`). `decol_iw_backer_weight` has a floor of 0.25 because only great powers use it. Here anyone can.
- **Who may** (`te_px_may_arm`; the checks carry a tooltip line for each condition, so the player sees which one fails, owner 2026-12-29): outside the war, no friend of any of the client's
  enemies, arming nobody else here, among rebels or by `decolonization_events.74`'s older route, and no pact broken in the last year
  (`te_px_barred`).
- **Wars of independence** (merged 2026-12-29, owner). `decolonization_events.74`'s "Send them arms" makes this pact
  (`.74.f_arm`); `.74.b`, its own arming, is the route while the switch is off. The rebels' backers' weights go into that
  war's own sum (`decol_iw_arms_weight_sum`), so they get no `te_px_foreign_arms_modifier`; `te_px_refresh_client` counts
  that sum and the Colonial Empire page's backers again. The enemy on record is the colonial power, whoever else fights. It
  gets `te_px.2`, and its hunt takes the same share of the rebels' arms. `te_px_colony` on the backer adds the chance that a
  free colony later turns on its patron (`decol_stake_may_turn`). A country that armed the rebellion before the colony
  declared is its patron (`te_px_rb_follow`, from `decol_iw_fight`), asked by `.74`, or by `te_px.1` where it isn't an
  anti-colonial great power, and those months count. The colonial power can't be armed by pact: its arms come from `.79`.
- **Settlement** (`te_px_settle`): scale = months / 12. `decol_leave_arms_at` (the capital's state, or a standing part of its region,
  `te_px_region`, where the peace merged that state away) runs `decol_leave_arms_behind`, shared with `decolonization_events.24`,
  puts `decol_arms_leak_modifier` on the client's capital state and its neighbors and `decol_arms_leak` on their owners, which
  `te_crim` reads. A client still alive and not the enemy's subject: relations up to +40 (+15 with opposed politics), and an
  obligation from 6 months.

**Events** (`events/te_proxy_war_events.txt`). `te_px.10` (hidden, a month into a revolution or secession) asks each great
power with a stake `te_px.1`, Whose War Is It?: a rival or friend of the government, at most once a year (`te_px_asked`), or
a country that armed the rebels before the war (`te_px_patron`). Opposed politics alone is not a stake (2026-12-28): it asked
every great power about nearly every revolution. The action stays open to those. `te_px.2`, Foreign Arms, reaches the enemy a month after arms begin, at most
once a year: protest, demand they stop (`te_px.3` to the backer), or hunt the convoys (that client's arms count 60% for a
year, for a monthly cost). A refused demand gives the enemy +0.25 war support a beat for six months
(`zz_te_war_support_injections.txt`) and costs it prestige for a year.

**AI** (`te_px_ai_wants_to_arm`): at peace, solvent, a year's payment in reserve, hostile to an enemy of the client and at
least half that enemy's GDP, fewer than two backers there already, and the client isn't the stronger army by half.

## Arm the Rebels

**A country can arm a rebellion in another country** (2026-12-28): the pact `te_px_rebels_action`, hostile, public, 50
influence, ended only by the backer. It needs both switches (`te_px_rebels_on`: this one and `te_reb_on`), and a country arms
one side at a time, a client or rebels. The record is `te_px_rb_*` on the backer (header of the effects section).

- **What it does.** Each backer's weight is Send Arms' own, against the government's GDP. The rebellion's month
  (`te_reb_read_movement`) ends with `te_px_rb_read`, which adds 10 x the root of the weights summed (20 at most) to
  `te_reb_abroad`, and marks a backer next door as a camp. So the four answers, the forecast and the panel read it with
  no code of their own, and Guarded Villages stops half of it. They also slow a
  rebellion that is losing ground, by up to 1 a month (`te_reb_push`).
- **What it costs.** Send Arms' payment, at most 1% of the GDP of the people in the rebel states, and relations each month.
- **The government** gets `te_px.4`, Crates in the Hills, a month in and at most once a year, counting `te_px.2` (`te_px_heard`).
  It can protest, demand (`te_px.5` to the backer; a refusal lowers the movement's activism by 4%, because the rebels look
  foreign), or close the roads (`te_px_rb_watch`: 60% arrives for a year, for the hunt's monthly cost).
- **How it ends.** Rebellion over: the leftover arms stay where it began. Civil war: `te_px_rb_follow` keeps the backer as a
  patron for 90 days, `te_px.1` asks it about the uprising, and its months count toward the obligation there.
- **AI** (`te_px_ai_wants_rebels`): at peace, solvent, hostile to the government, at least half its GDP, fewer than two
  backers there.

## Resistance

**A number on each occupied state, 0 to 100** (by state since 2026-12-29; owner's design of 2026-12-28). An enemy occupies a state once
its owner has lost half its provinces; the occupier is the enemy who controls most of them (`te_ins_find_occupier`). The occupied country's
monthly pulse (`te_ins_month`) walks its states, moves each toward its target by at most 6 up or 3 down, and averages them. The record
begins with any occupied land, or with Arm Guerrillas in a war, and ends with the war. A state's variables run out after 95 days unless its month renews them, so a state that
changes hands forgets. A state taken back fades by 3 a month and counts for nothing meanwhile.

| Term (`te_ins_st_*`, `te_resistance_values.txt`) | Points |
|---|---|
| `land`, it is occupied | 25 |
| `people`, the occupied nation's primary cultures | up to 20 by share |
| `kin`, the occupier's | down to -40 by share |
| `culture`, the occupier's (Cultural Hegemony) | down to -15, and with `kin` to -40 |
| `ground`, Rebellions' cover | 0, 5, 10 or 15 |
| `army`, the occupier's larger army | 0 at equal armies, 20 at four to one |
| `arms`, foreign arms that have reached it | 0 to 30 |
| `standing`, the occupied government | -10 at legitimacy 0, +10 at 100 |
| `militia`, National Militia | 10 |
| `decree`, Arm Guerrillas | 15 |
| `near`, reprisals in a neighbor of the same country | 5 |
| `police`, the occupier's military police | 0 to -30 |
| `posture` | Pacification -25, and up to -15 more by the share of people under 60 acceptance; Reprisals -35 |

- **The country's number** (`te_ins_level`) is its occupied states' average by people. `te_ins_held` is the share of its people under
  occupation. What the country as a whole feels is x Resistance / 100 x min(1, 2 x that share) (`te_ins_weight`): full once half its people
  are held, with no line to cross.
- **What it does for the occupied country, by itself:** provinces lost -40%, defense on its own land +20%, and "Fighting on", 1 x Resistance
  / 100 x the share held, war support a week. Full occupation costs 5, so conquest stays possible. Each state's own number sets its tax
  (-10%) and turmoil effects (+20%).
- **A colony's rebels** (`decol_iw_metropole`) have Resistance too, since 2026-12-29 (owner). It costs the empire everything below and leaves
  its marks for the peace, but gives the rebels nothing of the line above (`te_ins_own_weight`, `te_ins_fighting_on`): their fighters' package
  and "Fighting for independence" are more than that already, and both together would pass -100% provinces lost. A territory won back is quiet
  for ten years (`decol_declared`), so a bitter one doesn't rise.
- **What it costs the occupier** (`te_ins_refresh_occupier`): -0.5 war support a week x the weight of the country that costs it most in that
  war, flat, so a small country can tire a large one; supply use +25% and morale recovery -15% x its burden, each country's Resistance x
  its people over the occupier's (0.25 to 1) x how much of it is held, summed to at most 1.
- **The occupier's culture** (2026-12-30): its share of the world's culture in percent (`ch_total`) x its reach into the occupied country
  (`ch_reach_from_src`), 15 at most. War closes a Cultural Institute, so its owner's month lists the hosts it has gone to war with
  (`ch_institute_war_hosts`); one kept until the war still adds its 0.4 reach, and 5 points of its own. City damage in the state uses it up
  (none left at half) and so do reprisals (none left once they have raised the lowest level by 15, in 18 months). Nothing with Cultural Hegemony off.
- **Foreign arms spread inland** (`te_ins_spread_arms`): 20 x Send Arms' multiplier, 30 at most, at once on a coast and in a state beside a
  sender (the capital, for a country with neither), then up to 3 points a month into every other state until it has what its best supplied
  neighbor had last month. The occupier's own people's share comes off both the pace and the most a state can hold. They fall 3 a month
  everywhere when the senders stop.
- **Arm Guerrillas** (`decree_te_arm_guerrillas`, 100 authority), on a state of one's own in a war or with one coming.
  Its figure is the script-only `state_te_resistance_add`. The engine ends it once the war is over (`state_trigger`). The AI uses it at the front
  when 5% of the country is lost.
- **The entries show it and hold the buttons.** `je_te_resistance` (occupied) and `je_te_occupation` (occupier) open at an average of 20 with
  1% of the people held. No activation triggers: the occupied country's pulse adds both, and their one invalid outcome reads the variables, the war
  and the switch. The engine looks at that every four days, so a peace also calls `te_ins_peace` a day later (`te_px.11`).
  `te_resistance_widget.gui` lists the states, twelve at most: Resistance, where it is heading and what the posture does there; the hover gives
  every term and what a peace would hand on.
- **Each bar's hover is its breakdown** (owner, 2026-12-28): the terms' averages (`te_ins_a_*`), what past reprisals hold it up by, minus the
  present level, and what the monthly limit takes off. The occupier's reads its costliest country (`te_ins_w_*`). The engine moves
  the bar by them as well, so each entry's weekly pulse sets it back.

### Postures

One for the country, kept from war to war (`te_ins_posture`). Until it chooses, its rules of war decide: Total War takes reprisals, Humanitarian
Regulations pacify, any other law is Front First. A change waits six months for the next. Each state's month works out what the posture does
there (`te_ins_s_act`), so nothing needs pressing again.

| Posture | What it does by state | Price |
|---|---|---|
| Front First | nothing | none |
| Pacification | -25 to -40 everywhere | a year's relief is 5% of the GDP of the states under it; up to 100 authority |
| Reprisals | -35 everywhere, +5 next door; the lowest level the state can fall to rises by 5 every six months, to 50, until the war ends | up to 1 infamy a month in all, 2 under Humanitarian Regulations or Limited War |
| Harsh When Provoked | Reprisals from 60 until under 40 | as Reprisals, for the states under them |
| Win Over the Neglected | Pacification where half the people are under 60 acceptance in their own country | as Pacification, for those states |

Authority and infamy are in full once half the people of the countries it occupies live under that treatment (`te_ins_reach_*`), and in proportion
below. **Relief is a transfer** (owner): the occupier's treasury pays the occupied government's each month (`te_ins_pay_relief`), and
`te_ins_relief_modifier` has that government pay welfare in those states. Script can't read what a state's welfare costs, so its 0.3 was an estimate:
in the test game of 2026-12-29 the Netherlands' weekly costs rose by at least what Prussia sent, so it stands. Nothing is sent in default. The buttons compare each posture with the one in force; a press counts
afresh through `te_px.12`, so that a tooltip doesn't walk the count, and the new posture works in every state that day.
**The occupier's own month** (`te_ins_occupier_month`: the bill, infamy, military police) runs from the first state it holds, started by
`te_ins_start_occupiers`; both pages open once 1% of a country's people are held, whatever the Resistance.
(In the first test game both waited for a Resistance of 20, a posture worked unpaid until then, and a pacified country never saw its page.) The occupier's refresh
recounts the occupied countries' averages (`te_ins_recount`), so that its page and buttons follow its posture and police at once.

**AI**, over its law's default: Reprisals under Total War, or under an authoritarian government that is losing (`te_ins_ai_cruel`); Harsh When Provoked
for one that isn't; otherwise Pacification if it can pay, Win Over the Neglected if it can only pay for that, else Front First.

### Military Police

Soldiers from [garrisons](garrisons.md) at home, beside any posture; needs Rebellions on (`te_gar_on`). Levels a state of ours doesn't need serve abroad: one soldier
for every 100 people under occupation is full strength (more where their country's weapons are better than ours, fewer where they are worse, `te_gar_arms`), -30 in every state we hold, and less in proportion. A state that needs its garrison keeps
it. They die at 6% a year x the Resistance left where they serve, in hundreds, in the states that sent them (`te_ins_mp_casualties`). **Raise Military
Police** (off until pressed; the AI presses it at a burden of 0.3) builds more in the largest quiet states, three levels a month each and one for every
50,000 people at most. After the war they stand in for the garrisons that taken states still lack (`te_gar_lent`), and are taken down when none is missing.

### What a Peace Leaves

- **How it was taken** (`te_ins_taken`). While a war between nations lasts each state carries its Resistance and its owner's name for 95 days (`te_ins_mark`,
  `te_ins_mark_of`), and the enemies look for them on their own land (`te_ins_watch`). A civil war marks nothing. A taken piece that merges into a state
  the winner already had loses the mark with it.
- **The garrison** a taken state needs is half today's at Resistance 0, all of it at 100, and up to a quarter more for its rifles (`te_ins_st_hold_mult`), times how its old owner's weapons compare with ours ([`garrisons.md`](garrisons.md)).
- **Bitter Peace** from 40: five years fading, x Resistance / 100, and up to half as much again for its rifles.
- **A rising** from 60, for a year (`te_ins_rise`): a rebellion there is twice as likely and starts with up to 25 more Ground Held. It still needs a movement.
- **Rifles** (`te_ins_rifles`, 0 to 1, ten years): Resistance / 100 a month, and one more under Arm Guerrillas, 24 to fill a state. They stay in the
  state whoever has it, and a rebellion there starts with up to 15 more ground. For a country that keeps the land they also raise crime (`decol_arms_leak`) and the armed
  wing, or the secret network, of organizations with people there (`te_pa_org_guerrilla_rifles`); without Private Actors, tax and turmoil instead.
- **Occupation** (`te_occ_on`) starts from the country's average.

**The map** is the Map Room's 115, Resistance ([`journal_map_modes.md`](journal_map_modes.md) § The Systems' Maps): occupied states by their own number, states that
foreign arms have reached striped. Both entries' pages draw it too.

**What only the game shows:** `docs/testing/proxy-war-playtest.md`.
