# Event fire counter: the measured run and its in-game checks

`scripts/analysis/event_rate_report.py` estimates how many popups script allows and takes every game-state condition as true, so it cannot give the mod's real share of a player's popups. `scripts/analysis/event_fire_counter.py` measures it: a game run with its counter mod logs one line each time a visible event fires, vanilla's and the mod's alike, and `tabulate` turns the log into popups per country-year by side, period, namespace and country. The owner's target is a mod share of about half.

The counter mod is a development instrument. It is never shipped, never committed and never written into the deployed mod's folder. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"); the checks below are what the first measured run should confirm.

## What the instrument is

- A mod folder of its own, `te_event_counter`, beside the deployed mod in the game's `mod/` folder. It holds a copy of every vanilla and mod event file under the same relative path (463 files on 1.15.3 and the build of 2026-12-18), a `.metadata/metadata.json`, and a manifest. Loaded last in the playset, each copy replaces its original by path.
- Each visible event (3,508: 2,349 vanilla, 1,159 mod; the 290 hidden ones are left alone) gets one line at the start of its `immediate`: `debug_log = "TE_EFC side=m id=<id> tag=[THIS.GetCountry.GetTagName] date=[TimeKeeper.GetCurrentDate.GetString]"`. The 411 events with no `immediate` get one. A `state_event` or `building_event` logs from inside `owner = { }`. Nothing else in a file changes, line numbers included.
- It is separate from the deployed mod because `scripts/deploy.sh` rsyncs that folder with `--delete` and the deploy watcher runs while VS Code is open: copies written there would be wiped, and the mod's own files there would be overwritten by instrumented ones. A deploy does not touch a sibling folder.
- **The copies are a snapshot.** After any change to `events/` (a pull, a branch switch, a deploy of a new build), the counter mod still holds the old event files and the game runs those. Run `status` before a run, `instrument` again if it says `stale`, and `remove` when the run is done.

## A measured run

1. Deploy the build to measure as usual (`./scripts/deploy.sh --apply`) and check the dry run is then empty.
2. Write the counter mod. With paths configured (`paths.local.json`), the defaults are the installed game and `te_event_counter` beside the deployed mod:
   `.venv/bin/python scripts/analysis/event_fire_counter.py instrument`
   Otherwise give `--vanilla <the game's game/ folder> --out <the game's mod/ folder>/te_event_counter`. It prints the files and events instrumented. For a long played game, `--countries players` logs the human countries only.
3. In the launcher, add "TE event counter (dev instrument, never ship)" to the playset, **below Vic3TimelineExtended** (it must load last). Disable any Workshop copy of the mod.
4. Run the game one of two ways.
   - **Unattended, AI only (the QA harness).** Ask the owner for the run and its hours first (`game-qa` skill, "A dated fixture"): `python3 -m game_qa fixture --until 1936 --dry-run --playset current`, then the same with `--permission "<the owner's words>" --max-hours <H>` in place of `--dry-run`, in the background. `--playset current` is what loads the counter mod; the default `mod_only` leaves it out. The run copies the whole log as it goes: `<backup root>/runs/<id>/fixture_debug.log`.
   - **The owner's own game** (played, or left on observe). Start the copier first, then the game:
     `.venv/bin/python scripts/analysis/event_fire_counter.py follow --capture /mnt/d/vic3te-data/event_counter/run1.log`
     Leave it running until the game has closed, then stop it with Ctrl-C. `debug.log` keeps about 3 MB (six generations of 512 KB) and a long run logs far more, so without the copier most of the run is lost.
5. Tabulate the copy:
   `.venv/bin/python scripts/analysis/event_fire_counter.py tabulate <fixture_debug.log or the capture> --out /mnt/d/vic3te-data/event_counter/run1.md`
   `--periods 1836,1936,2036` sets the periods (default: 25 years from 1836), `--tags GBR,FRA,USA` picks the countries of the per-country table (default: the ten with the most fires), `--top N` the namespaces listed.
6. Read the report's **Health** line before its figures, and work through the checks below on the first run.
7. Take the instrument out: remove the counter mod from the playset in the launcher, then
   `.venv/bin/python scripts/analysis/event_fire_counter.py remove`

## Reading the report

- **Mod share** is mod fires over all fires. It needs no denominator and is the figure to hold against the target of about half.
- **Popups per country-year** counts a country-year only when the country logged at least one visible event that year, so small quiet countries make the all-country rate lean high. The per-country table divides by the period's years and is exact for a country that exists all through the period. A player's experience is closest to the great powers' rows.
- An AI country "gets" an event as a player does (the event fires and an option is picked), with two differences the count cannot see: an event whose trigger asks for a human player never fires in an AI-only run, and an event with `category = enactment` or `revolution` (358 of vanilla's, 151 of the mod's) is counted like any other.
- An AI-only run measures AI countries. A played game with `--countries players` measures the player, on one country and one game.

## In-game checks (first measured run)

None of these could be run when the tool was built (2026-12-18, no game). Each rests on an engine fact; the row says what shows it and what to do if it fails.

| Engine fact relied on | How the run shows it | If not |
|---|---|---|
| A mod loaded later replaces an event file of the same relative path, vanilla's and an earlier mod's alike (the QA overlay does this for `gui/console.gui`; `git_workflow.md` records it for a Workshop copy of the mod) | The report shows fires on both sides, and Health has no "No vanilla event fired" or "No mod event fired" line | One side missing: check the playset order first. If the order is right and vanilla's side is missing, the engine merges event files by id instead: write the copies with only the changed ids, or switch to an `INJECT` of the logging line (unverified) |
| Replacing every event file leaves the game the same: no new `error.log` lines against the run's `events/` files, and the checksum change does not matter for a single-player run | `python3 scripts/analysis/log_triage.py` after the run shows nothing new under `events/` | Compare with a run without the counter; an error names the file and line, which are the original's |
| `immediate` runs once per fire, for AI countries too, after the event's `trigger` has passed | A `fire_only_once` event (for example a formation event) appears once per country; no namespace's count is a multiple of what its on-action allows | Counts doubled or missing for AI: log from `option` blocks instead (needs a second mode in the script) |
| `[THIS.GetCountry.GetTagName]` and `[TimeKeeper.GetCurrentDate.GetString]` render in a `debug_log` run from an event's `immediate` in country scope (both print from country scope in the mod's self-checks) | Lines read `tag=GBR date=January 8, 1836`; Health reports no "failed to render" lines | Many `Data error in loc string` lines naming `TE_EFC`: `instrument --no-date` if only the date fails, `--plain` if the tag fails too. `--plain` logs the id only (a plain string always prints) and the report then gives totals and the share, with no periods and no countries |
| `owner = { }` from a state's or a building's event root reaches the country (8 vanilla and 5 mod visible state events; the mod's three building events are hidden) | State events carry a real tag: the manifest's source files say which ids are state events; look one up in the capture | Those 13 events lose their tag: they still count in the share |
| The game date prints in English month-name form or as `YYYY.M.D` | The report's "Dates seen" line spans the run | The tabulator takes the last four-digit number in the date; another language's date still gives the year. No year at all: the fires count as undated |
| Log volume is bearable: about 150 bytes a fire | The size of the capture, and the run's speed against a fixture run without the counter (`timing` in the fixture's reply) | Too slow or too large: `instrument --countries ranked` (major powers and up) or `players` |
| `fixture --playset current` loads a local mod from the owner's playset (the counter) after the deployed mod | The fixture's `fixture_debug.log` holds `TE_EFC` lines | Run the owner's own game with `follow` instead |

Record the first run's findings here, with the date, and move what is confirmed into `docs/guides/scripting_best_practices.md` § "Runtime Debugging with `debug_log`".
