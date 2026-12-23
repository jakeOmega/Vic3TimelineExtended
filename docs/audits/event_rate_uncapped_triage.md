# Event rate: triage of the mod's "uncapped" events (2026-12-18)

`scripts/analysis/event_rate_report.py --uncapped` listed 256 visible mod events that reach an always-on clock by a route with no written chance, and have no `cooldown`, no `fire_only_once` and no guard variable the tool recognized. Vanilla has 13. This is the reading of all 256 against the script that fires them: what really limits each, and which can repeat. It was read from script only; nothing was run in the game.

Since this triage the tool has learned the two bugs and the first idiom below, and the list stands at 208.

## Result

No event on the list can fire pulse after pulse without limit. Three repeat more than their text suggests and are worth a change. Seventeen were on the list through a fault in the tool.

| Category | Events | Meaning |
|---|---:|---|
| A | 158 | Held by a variable or flag the tool did not recognize |
| B | 48 | Fires once per real, rare occurrence that uses up its own cause (a mission completes, a vote closes) |
| C | 29 | Answers something the player or another country chose to do |
| D | 3 | Repeats: see below |
| E | 17 | Not a popup the player gets, or the tool read the route wrongly |
| Unresolved | 1 | `te_pa.480`, probably B: what clears `te_pa_pv_<id>_ask` was not found |

By system, largest first: the space colony events (40, all A: one flag per world), the UN (36: a docket of one item per three months worldwide, the rest follow-ups), the space race (30: latches, once-only flags, timed global variables), nuclear crisis (13: an episode of 52 weeks at most with a 24-month cooldown per pair), the warming thresholds (12: a permanent global flag each), the demographic waves (11: a 25-year hold each), resettlement (10: eight of them a 10% roll with a 540-day cooldown the tool mishandled), and the nuclear weapon, taboo and custody events (21: once per proliferating country, band crossings with a 10-year stamp, state flips).

The 26 private-actor events (`te_pa_*`, `te_pa_org`, `te_crim`) sit behind `te_private_actors_rule`, which is off by default: none fires in a default game.

## The three that repeat

Each firing site below was checked against the script on 2026-12-18. **All three were changed on 2026-12-23 (owner)**: 1 as suggested, a popup for a world first or a stake and a notification otherwise; 2 for players only, pressed once and again when the crisis turns Acute, since the event is where an AI target weighs conceding; 3 as suggested, one report a month summing the battles.

1. **`space_race_events.20`, a milestone achieved by another country.** `sr_notify_milestone_achievement` (`common/scripted_effects/space_race_effects.txt`) queues one popup, 14 days on, for every recognized country, each time any country completes any of the seven milestones, followers included. With 10 to 20 programmes that is 70 to 140 popups across the race, bunched when several powers reach a milestone close together. Suggested: keep the popup for the world first, and for a follower only where the receiver has a stake (a rival, a neighbor, the same power bloc, or its own programme at that milestone), with a notification for everyone else. Or fold the completions inside the 14-day window into one popup, since `sr_notify_achievers_<m>` already lists them.
2. **`nuclear_crisis.5`, pressure on the crisis target.** While a crisis is at stage 2 or above with talks closed, the target gets it every `nd_crisis_pressure_interval_weeks` (6) until the crisis ends, at 52 weeks at most (`common/scripted_effects/nuclear_crisis_effects.txt`). That is up to about eight in one crisis, on top of the deadline, the answers and the close. Suggested: widen the interval as the crisis ages (6, then 12, then 24 weeks), or one popup per stage and an alert after it. The crisis panel already shows the state.
3. **`space_race_events.101`, the space battle report.** The guard, `sr_battle_notice_pending`, lasts six days (`common/scripted_effects/sr_fleet_combat_effects.txt`), so a player whose fleets keep fighting can get about four a month. Only under Full Colonies, in a space war. Suggested: a 30-day guard with the one report summing the month's battles, as `sr_freed_count` already does for `.98`, or a popup for a war's first battle and notifications after.

Considered and left out: `monument_events.21` (an opportunity at each real moment such as a new ruler or a war's end, one open at a time, but frequent for a republic at war), `nuclear_weapon_events.9` (every country gets a popup for each new nuclear power, with no filter), and `te_mandate.1` and `te_peg.3` (they would ask again every 120 days, but every option resolves the condition).

## What the triage says about cadence

- **The burst risk is in broadcasts**, which the tool counts as one event: `every_country = { trigger_event }` reaches every player from another country's doing. Besides `space_race_events.20` and `nuclear_weapon_events.9`, that is the nuclear delivery events (`.35`, `.36`), the taboo band events, the warming thresholds and `decolonization_events.74` / `.79`. The pattern used elsewhere in the mod keeps volume down: a popup for those with a stake, `post_notification` for the rest.
- **The UN favors the human.** A docket item goes to a human delegation first whenever one qualifies (`un_docket_offer_topic_next`). A player who is a qualifying member can get close to the system's whole supply: up to four docket popups a year, a ballot and a result per resolution, and follow-ups, a steady five to seven a year from one system in the late game.
- **A nuclear crisis is the densest episode**: ultimatum, pressure every six weeks, deadline, answers, guarantor events and the close can reach a dozen in a year for the target.
- **The space colony systems are the best guarded**: every notice has a latch or a once-only flag, and several already fold repeats into one popup. They are the model for the three changes above.
- **Not on the list but always on**: the warming flavor pool (`environmentalism_events.5` to `.16`) rolls about 10% a month per country, roughly 1.2 a year, with no cooldown between picks. The decolonization pool is built the same way.

## Guard idioms, and what the tool reads

| Idiom | Events | Tool |
|---|---:|---|
| A flag nothing removes: the roll sits behind `NOT = { has_variable / has_global_variable = V }` (an `if` limit or a `random_list` entry's `trigger`) and sets V with no duration | about 75 | Read since this triage: once a game |
| A counter or lock in a global variable, counted down in a sibling effect (the UN docket and vote) | about 28 | Partly: global variables and counters counted down anywhere are read; an equality test on a counter is not |
| The guard inside a scripted trigger and the hold inside a scripted effect (`te_demog_wave_free` / `te_demog_wave_hold`) | 22 | Not read: scripted triggers in a limit are not expanded with their arguments |
| A stamp set from `year` or `te_history_month_index` and compared with the clock | about 20 | Not read |
| A counter guarded by `var:X = 0` and set from a named script value | 4 | Not read |
| A latch the event itself clears (one open at a time: a lock, not a rate) | about 12 | Seen as a latch, so not a cap |
| An edge latch, set in the body and removed in the sibling `else` | 4 | Not read |
| List membership (`is_target_in_variable_list`, then `add_to_variable_list`) | 2 | Not read |
| The guard in the on-action's own `trigger` | 1 | Not read |
| A roll stored in a variable and tested later | 1 | Not read |

## Tool faults found

Fixed: a `random_list` that only chooses between outcomes dropped the chance of the `random` around it (`resettlement.1` to `.8`), and an event whose every no-chance route carries a guard variable was still listed as uncapped.

Open:
- Game rule defaults are not read, so events behind a rule that is off by default count as live.
- The receiver is not modeled: `decolonization_events.22` and `minor_events_timelineextended.3` fire on a country created in the same effect, never the player.
- Fan-out counts once: an `every_country` broadcast is one event, and "the player is one of N" is not modeled, which under-counts broadcasts and over-counts targeted events.

## Per-event classification

- `space_race_colony_events.1`–`.40`: A.
- `space_race_events`: `.6` A; `.20` D; `.77` A; `.91` E; `.92` B; `.94` A; `.98` A; `.99` A; `.100` C; `.101` D; `.102` A; `.103` B; `.104` B; `.105`–`.108` A; `.111` A; `.114` A; `.150`–`.158` A; `.160`, `.161` A.
- `un_events`: `.1` B; `.2`, `.3`, `.4`, `.6`, `.7`, `.9`, `.12`, `.14`–`.19`, `.21`–`.23`, `.35`, `.37`–`.42` A; `.5`, `.8`, `.11`, `.20`, `.101`–`.103` C; `.10` A; `.30` B; `.33`, `.34` E; `.36` B.
- `un_vote.1`–`.3`, `.8`: A. `un_ceasefire.1`, `.2`: C; `.3`–`.5`: B. `un_referendum.1`–`.4`: B. `un_court.2`, `.3`: B. `un_mandate.1`, `.2`: B.
- `nuclear_crisis`: `.1` C; `.2`, `.3`, `.8` B; `.4` A; `.5` D; `.6`, `.7` B; `.20`, `.21`, `.24` C; `.23` B; `.100` A.
- `nuclear_weapon_events`: `.9` B; `.10`, `.18`, `.23` A; `.24` B; `.25`, `.26` C; `.35`, `.36` B.
- `nuclear_taboo.1`–`.8`: A; `.20`: B. `nuclear_custody.3`, `.4`: B; `.5`: A. `nuclear_incident.70`: A.
- `environmentalism_events.1`–`.4`, `.17`–`.24`: A.
- `te_demog_wave.1`–`.11`: A.
- `resettlement.1`–`.8`: E; `.9`: B; `.20`: A.
- `monument_events`: `.2` E; `.11` C; `.16` A; `.17` C; `.21` B; `.24`, `.25` C; `.28` B. `monument_trophy_events.1`: A.
- `te_pa`: `.1`, `.2`, `.4`, `.5`, `.6`, `.100`, `.140`, `.160` A; `.3`, `.120`, `.142`, `.143` B; `.101`, `.141` C; `.480` unresolved.
- `te_pa_org`: `.1`, `.2`, `.4` B; `.5`, `.10`, `.11`, `.20` A. `te_crim.1`–`.4`: A.
- `decolonization_events`: `.22` E; `.72`, `.73`, `.76` B; `.74`, `.79` C; `.75` E.
- `te_inflation.1`: A. `te_mandate.1`: E. `te_peg.1`, `.2`: A; `.3`: E. `te_union.1`: A; `.2`: B.
- `te_judiciary_events.3`–`.5`: C. `covert_warfare.1`: A; `.2`, `.3`: C. `banking_debt_events.3`, `.4`: B.
- `minor_events_timelineextended.3`: E; `.6`: A. `arch_events.1`: A; `.2`: B. `te_culture_merge.1`, `.3`: B. `te_seabed.3`: A. `te_single_party_state.1`: A.
