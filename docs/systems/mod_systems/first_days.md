# First Days of a Game

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

Most systems do their work in a monthly pulse. A country's falls on any day of its first month, and the world's on the
first of the second, so a system that only wrote its figures there opened blank or late. This is the one place that shows
them from the start, in every start: 1836, and the 1946 and 2026 companions, which need nothing of their own but a list
of monument owners (below).

Files: `common/on_actions/te_first_days_on_actions.txt`, `events/te_first_days_events.txt` (hidden),
`common/scripted_effects/te_first_days_effects.txt`, `test_first_days.py`;
`docs/testing/first-days-playtest.md` lists the self-checks.

## What Happens When

| Day | Who | What |
|---|---|---|
| 0 | Players | Private Actors' records for their firms; Strategic Air War's default orders and page, and its journal entry if at war; the journal maps' viewer |
| 2 | Every country | The airport and highway subsidies Interventionism and Command Economy force; judicial independence and its effects; a United Nations member's standing; the mark below comes off |
| 2 | The world | The nuclear taboo and the United Nations' figures, in a start that opens with either; the cultural census, if living standards read |
| 2 and 10 | The world | The pages of a United Nations that is already founded: its budget, the Development Fund's line and grants, the Food Reserve's grain, the headquarters and the permanent members' flags |
| 2 | Players | Day 0 again, and Cultural Hegemony's figures once the census exists |
| 10 | The world | The census, if it still waited; the luminaries of 1836, and everyone's place |
| 10 | Every country | What firms recorded before the first weekly budget are short of their starting Funds |
| 10 | Players | As on day 2, then their luminaries' bonuses and every market's trade partners |

The days are two and ten because figures settle at different times: the laws' modifier sums can read 0 on the first day,
living standards (`global_average_sol`) read 0 as a campaign opens, and the investment pool's income, which starting
Funds come from, waits for a weekly budget.

## Journal Entries That Open With the Game

The engine looks at journal entries after history and before `on_game_started_after_lobby`. One whose conditions come
true later opens up to two weeks in, so history has to say it first:

- **Grand Monuments**: the landmarks are placed after the lobby. History sets `gm_opens_with_monuments` on whoever will
  own one, or a trophy's origin or site; day 2 takes it off. `common/history/extra_history.txt` lists them for 1836 and
  `companions/late_start_1946/tools/build_culture.py` writes 1946's. A start with its own landmarks sets the same variable.
- **Nuclear Program**: a start after the first bomb sets `world_first_nuclear_weapon` in history, which opens the entry;
  the taboo itself is founded on day 2.
- **State Collapse**: living standards read far too low until the first wages are paid. `state_collapse_held`, set with `days`, keeps the
  entry from opening on that; the 2026 start sets it for 60 days.

## Adding a System

Show figures; don't run the month. A month's step (a clock, a raid, income, the United Nations' authority) would be taken
twice. Split the figures into an effect both call (`te_lum_country_figures`, `te_jud_seed`), or skip the step under a flag
(`ch_first_figures`, `un_first_figures`). Each call asks whether it is still wanted, because a country's own pulse can
come first.

## What Still Waits, on Purpose

Emissions, expected living standards, rebellions, the power grid's world step, the Strategic Reserve, Space Programs,
regional blocs, organized crime and the unions' records: each needs the census or a month of the economy, or measures a
change since last month.
