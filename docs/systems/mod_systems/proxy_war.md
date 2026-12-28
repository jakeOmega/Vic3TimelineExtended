# Proxy and Asymmetric Warfare

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

**The switch.** `te_proxy_war_on` (`common/scripted_triggers/te_proxy_war_triggers.txt`) turns the whole system on, and is
`always = no`: off for the next release (owner, 2026-12-25; it was on for a day from 2026-12-24). There is no game rule. Loaded with it off, a save's pacts and records end at the
next monthly pulse. Design, with what two reviews changed:
`docs/superpowers/specs/2026-12-24-proxy-asymmetric-warfare-design.md`. Every number is a first proposal, in
`common/script_values/te_proxy_war_values.txt` and `te_resistance_values.txt`.

## Send Arms

**A country outside a war can arm a country in it** (2026-12-24): the pact `te_px_arms_action`
(`common/diplomatic_actions/te_proxy_war_actions.txt`), public, one-sided, 50 influence. The client gets
Foreign Arms (`te_px_foreign_arms_modifier`, +10% offense and defense times the root of the backers' weights summed, at most
two times) and a monthly payment. The enemy's relations with the backer fall each month. Either side can end it.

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
- **Who may** (`te_px_may_arm`, and the action's four `possible` lines): outside the war, no friend of any of the client's
  enemies, arming nobody else here, among rebels or through `decolonization_events.74`, and no pact broken in the last year
  (`te_px_barred`).
- **Wars of independence.** Rebels holding `decol_iw_metropole` can be armed by pact, and their backers' weights go into
  that system's own sum (`decol_iw_arms_weight_sum`), so they get no `te_px_foreign_arms_modifier`. The colonial power can't
  be armed by pact: its arms come from `decolonization_events.79`.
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

**One number on an occupied country, 0 to 100** (2026-12-24): `te_ins_level`, stepped by its monthly pulse (`te_ins_month`,
`te_resistance_effects.txt`) toward `te_ins_target`, at most 6 up or 3 down. It begins with a tenth of the country held by
enemies and ends with the war, or once the land is clear and it has fallen to nothing. Closed to a colony's rebels
(`decol_iw_metropole`), who have their own package.

| Term (`te_resistance_values.txt`) | Points |
|---|---|
| `te_ins_t_occupation` | 80 x `enemy_occupation`, at most 40 |
| `te_ins_t_outmatched` | 0 at equal armies, 20 at four to one |
| `te_ins_t_arms` | 20 x Send Arms' multiplier, at most 30 |
| `te_ins_t_standing` | -10 at legitimacy 0, +10 at 100 |
| `te_ins_t_militia` | 10 under National Militia |
| `te_ins_t_posture` | Garrison 0, Pacification -25, Reprisals -35 |

- **The pulses do everything; the entries show it and hold the buttons.** `je_te_resistance` (occupied) and
  `je_te_occupation` (occupier), both from Resistance 20, have no activation triggers: the occupied country's pulse adds both, and
  their one invalid outcome reads the variables, the war and the switch. The engine looks at that every four days, so a
  peace also calls `te_ins_peace` a day later (`te_px.11`): the costs stop, and states taken turn bitter, without waiting
  for the month. The page says the war is over until it closes (owner, 2026-12-28).
- **Each bar's hover is its breakdown** (owner, 2026-12-28): the bars' `monthly_progress` lines are the terms above, what past
  reprisals hold it up by, minus the present level, and what the monthly limit takes off. They add up to `te_ins_step`. The
  occupier's read the country whose Resistance is highest (`te_ins_w_*`). The arms line names the three largest
  senders (`te_px_from_1` to `_3`, written by `te_px_name_senders`). The engine moves the bar by them as well, so each
  entry's weekly pulse sets it back to the level.
- **The occupier is the enemy with the largest army**, recounted monthly. Script can't cheaply read who holds which province,
  so only that enemy's posture counts and only it pays.
- **What it costs the occupier** (`te_ins_refresh_occupier`): -0.5 war support a beat x the highest Resistance it faces in
  that war, flat; supply use +25% and morale recovery -15% x each Resistance x that country's people over its own (0.25 to
  1), summed to at most 1.
- **What it does for the occupied country, by itself** (2026-12-28; it was a button, People's War, that nobody had a reason
  not to press). x Resistance / 100: provinces lost -40%, defense on its own land +20%, tax collection -10%, turmoil effects
  +20%, and "Fighting on", 1 x `enemy_occupation` war support a beat. Full occupation costs 5, so conquest stays possible.
  Each month adds Resistance / 100 to `te_ins_arms`, and the end leaves arms behind through `decol_leave_arms_behind`, a full
  stake at 24.
- **Postures.** The occupier's choice stands in every later war (`te_ins_posture` is never cleared). Until it chooses, its
  rules of war decide: Total War takes reprisals, Humanitarian Regulations pacify unless it is in default, any other law
  garrisons. A posture counts only while the entry is open, so it is always paid for. All three buttons
  show, each with the level it would take Resistance to, and the one in force is pressed. The others' tooltips compare
  them with the one in force, whichever that is (owner, 2026-12-28; `te_ins_posture_tooltip`): Resistance, war support,
  supplies, morale, money, authority, infamy. The burden each would lead to is kept in `te_ins_go_*`; choosing the one the law already
  sets keeps it for later wars and starts no wait. A change waits six months for the next. Pacification costs
  0.05% of GDP a month and 100 authority. Reprisals cost 1 infamy a month (2 under Humanitarian Regulations or Limited War)
  and raise the floor Resistance can't fall under by 5 every six months, to at most 50.
- **Bitter Peace** (`te_ins_bitter_peace_modifier`, a state's, five years fading, x Resistance / 100). At 40 or more the
  occupied country marks its states each month (`te_ins_mark`, `te_ins_mark_of`, 90 days) and its enemies get `te_ins_watch`
  (120 days). A watcher's pulse puts it on marked states that are now its own. A civil war marks nothing
  (`te_ins_foreign_war`), or the winner would embitter its own country.
- **AI**, over its law's default: reprisals under Total War, or under an authoritarian
  government that is losing (`te_ins_ai_cruel`); otherwise Pacification if it can pay; otherwise Garrison.

**The map** (2026-12-25) is the Map Room's 115, Resistance ([`journal_map_modes.md`](journal_map_modes.md) § The Systems'
Maps): occupied countries by Resistance, countries being sent arms striped. Both entries' pages draw it too.

**What only the game shows:** `docs/testing/proxy-war-playtest.md`.
