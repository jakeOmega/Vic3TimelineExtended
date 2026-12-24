# Arable land in shared state regions: play-test

Since 2026-12-25 a state region several countries hold gets arable land from their technology too (`docs/systems/mod_systems/pops_and_migration.md` § Arable Land). Nothing here has been seen in game.

| Self-check | When | OK | BROKEN: the fallback |
|---|---|---|---|
| `arable_shared_region` | Once a game, a week after the first shared region gains 20 land or more | The region's land without the additions reads the same as before, so the parts gained what `add_arable_land` gave the region | The parts didn't gain it, or not all: a shared region would be given land every year. In `minor_events_timelineextended.1`, put back the condition that every state of the region has the event's owner |

| Check | Expect | If it fails |
|---|---|---|
| A save from before the change, a year on | A region one country held whole before keeps its land; its Arable Land tile reads the same base as before | The land rose again by the multiplier: the states' older notes (`arable_land_added`) were not summed into the region's |
