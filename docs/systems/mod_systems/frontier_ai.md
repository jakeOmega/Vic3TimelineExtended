# The Frontier AI Race

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Purpose and the Switch

**What it is:** artificial intelligence as a risk, and the choice between racing for the most capable system and
keeping it under control. It fills the place the era 13 design reserved for superintelligence. Design, with the choices
made for the owner: [`2026-12-24-frontier-ai-risk-design.md`](../../superpowers/specs/2026-12-24-frontier-ai-risk-design.md).
The panel was seen in game on 2026-12-24; what a long game does with it was not: [the in-game checks](../../testing/frontier-ai-playtest.md).

**The switch.** `te_fai_on` (`common/scripted_triggers/te_fai_triggers.txt`) is `always = no`: off for the next release
(owner, 2026-12-25; it was on for a day from 2026-12-24). The journal entry, the monthly count and the laws' lines all read it. In a
save that had it on the entry ends and `te_fai_monthly` clears each country's variables; switched on again,
`te_entry_net` puts the entry back and every country starts from nothing. Its game rule, Frontier AI Race
(`te_frontier_ai_rule`), is commented out in `extra_game_rules.txt`. To switch the system on, uncomment the rule (run
`organize_loc.py`, which brings its texts back from `te_unused`), have `te_fai_on` read it against its disabled setting,
so that a game begun before the rule runs the system, and put `disable_evaluation` back on the entry.

**Files:** `te_fai_*` in `common/` (`scripted_triggers`, `script_values`, `scripted_effects`, `on_actions`,
`static_modifiers`, `scripted_buttons`, `scripted_progress_bars`, `customizable_localization`, `game_concepts`),
`common/journal_entries/je_frontier_ai.txt`, `events/te_fai_events.txt` and `test_te_fai.py`. Every variable is listed at the head of
`te_fai_effects.txt`.

## The Monthly Count

- **Who:** any country with AI Agents that isn't decentralized or a running revolution (`te_fai_runs`). Rebels are left
  out so that their fresh zeros don't beat the nation's figures if they win.
- **The world's figures** (`te_fai_world_update`, global pulse): the most Software Industry levels, the best capability,
  the best control, the best capability among major powers and greater, and the leader. Country pulses fall on different
  days, so a maximum raised inside them would never fall. The crisis's compute (`te_fai_w_spill`) takes a second pass, since
  it is measured against the finished Software Industry maximum.
- **Capability** (`te_fai_cap`) rises by 0.6 × compute × the posture's effort × the law × catch-up. The ceiling is 40
  until Artificial General Intelligence and 100 after.
- **Control** (`te_fai_ctl`) rises by the same with its own effort, law and catch-up, times 0.5 + capability ÷ 100. It
  stops at capability + 5. A ceiling only stops a rise; it never takes away what a country has.
- **Compute** is 0.3 + 0.7 × our Software Industry levels ÷ the most any country has.
- **Alarm** rises by (gap − 10) ÷ 10 a month and fades by 2, or 4 under Safety First and Pause.

The figures are in `te_fai_values.txt`. `test_te_fai.py` runs a Python twin of the count on them and holds the design's
order: Race reaches a usable system first, Balanced about a year later, Safety First last and with no gap.

## Postures and Pressures

Race, Balanced, Safety First and Pause are the entry's four buttons. A player changes posture at will. A computer
country's count picks one (`te_fai_ai_posture`), at most once a year except that a gap of 25 or an alarm of 50 sends it
to Safety First at once.

The entry declares every modifier but one as a scaling modifier, so nothing adds or removes them. Four are the race's own: Frontier Systems (at capability ÷ 100),
Falling Behind (from 10 to 50 points behind the best major or great power), Alarm over AI (at alarm ÷ 100) and AI
Research Paused. Falling Behind is the pressure to race, and alarm is the pressure to slow down.

## Incidents and Warnings

`te_fai_risk_month` runs the month's risks after the count. Events go to players only. A computer country takes its
answer in the same effect without one.

- **Incidents** (`te_fai_events.1` to `.4`, one drawn at even odds): gap × capability ÷ 1,000 percent a month from
  capability 20 and a gap of 10, half as much again under Open Weights. Study it (capability −6, control +2, two years of
  Release Halted, for a computer country too; a new one replaces the last), repair it (money, alarm +20) or say nothing (a 40% chance of `.5` within the year, alarm +30 or +45).
  No answer pays, so an incident is never worth having.
- **Warnings:** `.6` when the gap reaches 30, `.7` at 45, each once until the gap has been under 25. `te_fai_warned`
  holds 1 or 2. `.7` also sets `te_fai_grace`, six months in which control can't be lost.
- **Loss of control** without an activation needs capability 70, a gap over 45, `te_fai_warned` at 2 and the grace
  over: (gap − 45) ÷ 30 percent a month. The status line quotes the chance, or the months of grace left.
- `random` may cut a fraction off a chance, so each roll is 10% outside and ten times the chance inside.
- `society_technology_events.26` (The Alignment Problem) also moves control or alarm in a country with a program.

## Superintelligence

At capability 100 `te_fai_events.10` asks a player whether to activate the system and for what. It can be put off and
opened again from the entry's button. The chance that it stays under control is 100 − 2.5 × (gap − 10), so it is certain
at a gap of 10. If it fails, control is lost.

`te_fai_use` keeps the purpose (1 Shared with the World, 2 A National Advantage, 3 Public Service) and control goes to
100, which ends every risk. Shared gives each other program 20 control and ten years of A Shared Superintelligence.
National Advantage costs 25 infamy and 30 relations with each great power, and holds Falling Behind at full for fifteen
years in major powers without a superintelligence, or until no living country keeps one that way. The first country gets twenty years of prestige. Timed effects are
kept as months left (`te_fai_tick`), because a revolution's winner inherits variables and no timed modifiers. So are the
waits (`te_fai_grace`, `te_fai_ai_wait`, `te_fai_help_asked`): whether a variable's own `days` still run out there is unread.

A computer country waits for certainty, and takes 70% only while nobody has activated and another stands ready. A rival in a
crisis isn't ready, though its capability still reads 100.

An event whose question is gone closes itself (`cancellation_trigger`): the activation once capability is under 100 or
the system is on, an incident or warning once there is a crisis or a superintelligence, a call for help once it ends.

## Loss of Control

`te_fai_spread` exists while a crisis runs. It starts at 30 + gap ÷ 2, at most 60, and changes each month by
2 + 3 × the automated share − control ÷ 50, less 2.5 (Contain Quietly), 3 (Call for Help) or 7 (Shut It Down). Capability
stops and all effort goes to control. The buttons and the status line show the projected change.

- **At 0** (`te_fai_contained`): capability is halved, control rises by up to 20 and a scar lasts five years.
- **At 100:** Machine Administration, until spread is 0 again. It is a state and never a game over: Shut It Down brings
  spread down from any height. The worst case ends within two years.
- **A computer country** shuts the system down from spread 40, or when a call for help wouldn't bring it down, and keeps
  it shut to the end.

## Between Countries

- **AI Safety Accord** (`te_fai_safety_accord`, `common/treaty_articles/127_ai_safety_accord.txt`): mutual, no modifier.
  `te_fai_accord_month` marks a country bound by any accord (`te_fai_accord`), and the count reads the mark: capability
  × 0.9, control × 1.25, the added part of the control catch-up doubled, alarm fading by 4. Several accords count as one,
  and one counts only while the partner is at least half as capable (`te_fai_accord_counts_for`; owner, 2027-01-01), so a
  leader gains nothing by signing with a country far behind, while that country still does.
  `te_fai_accord_months` is 6 while it holds and counts down after it, and closes Race (`te_fai_race_is_closed`). The
  article ends in war and with the switch. Its icon is borrowed.
- **A loss of control abroad** gives every other program up to 10 control and 20 alarm at once (`te_fai_events.30` tells a
  player). While a country's spread is 50 or more, `te_fai_w_spill` holds its compute, and A Crisis Abroad takes up to
  5% throughput from others by their own automated share, until their control is 60.
- **Help** (`te_fai_ask_for_help`): under Call for Help, countries with control 40 or more are asked once a year.
  A player answers `te_fai_events.31`, and a computer country helps from neutral relations up. Each helper (at most 6) takes 0.5 more off
  spread, and gains 3 control and 15 relations for a small sum.
- **Another country's superintelligence** is told by `te_fai_events.32`, to players still in the race, to every program
  when it is Shared, and to every great power when it is an Advantage, for the relations it costs them.
- **Industrial Espionage** (`te_fai_spy_month`): while an established operation is funded and its target is ahead of us,
  our distance from that target counts a second time in the capability catch-up. It never gives control.
