# Event fire counter: the measured run and its in-game checks

`scripts/analysis/event_rate_report.py` estimates how many popups script allows and takes every game-state condition as true, so it cannot give the mod's real share of a player's popups. `scripts/analysis/event_fire_counter.py` measures it: a game run with its counter mod logs one line each time a visible event fires, vanilla's and the mod's alike, and `tabulate` turns the log into popups per country-year by side, period, namespace and country. The owner's target is a mod share of about half.

The same mod answers a second question: **what would a player meet that doesn't belong in this start date?** See "Reading a start's first year" below.

The counter mod is a development instrument. It is never shipped, never committed and never written into the deployed mod's folder. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"); the checks below are what the first measured run should confirm.

## What the instrument is

- A mod folder of its own, `te_event_counter`, beside the deployed mod in the game's `mod/` folder. It holds a copy of every vanilla and mod event file under the same relative path (463 files on 1.15.3 and the build of 2026-12-18), a `.metadata/metadata.json`, and a manifest. Loaded last in the playset, each copy replaces its original by path.
- Each visible event (3,508: 2,349 vanilla, 1,159 mod; the 290 hidden ones are left alone) gets one line at the start of its `immediate`: `debug_log = "TE_EFC side=m id=<id> tag=[THIS.GetCountry.GetTagName] date=[TimeKeeper.GetCurrentDate.GetString]"`. The 411 events with no `immediate` get one. A `state_event` or `building_event` logs from inside `owner = { }`. Nothing else in a file changes, line numbers included.
- **It copies the deployed mod, not the repo.** The deploy step writes about 1,100 scripted effects into their callers (`scripts/flatten_scripted_effects.py`), so an event file copied from the repo calls effects the game doesn't have. `--mod` defaults to the deployed folder, and the repo is refused. (Until 2026-12-30 it copied the repo; no game was run with it.)
- It is separate from the deployed mod because `scripts/deploy.sh` rsyncs that folder with `--delete` and the deploy watcher runs while VS Code is open: copies written there would be wiped, and the mod's own files there would be overwritten by instrumented ones. A deploy does not touch a sibling folder.
- **The copies are a snapshot.** After any change to `events/` (a pull, a branch switch, a deploy of a new build), the counter mod still holds the old event files and the game runs those. Run `status` before a run, `instrument` again if it says `stale`, and `remove` when the run is done.

## A measured run

1. Deploy the build to measure as usual (`./scripts/deploy.sh --apply`) and check the dry run is then empty.
2. Write the counter mod. With paths configured (`paths.local.json`), the defaults are the installed game and `te_event_counter` beside the deployed mod:
   `.venv/bin/python scripts/analysis/event_fire_counter.py instrument`
   Otherwise give `--vanilla <the game's game/ folder> --mod <the deployed mod's folder> --out <the game's mod/ folder>/te_event_counter`. It prints the files and events instrumented. For a long played game, `--countries players` logs the human countries only.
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

## Reading a start's first year

`--start 1946` (or `2026`, or a start mod's folder) stacks that start on the main mod as the playset does, and logs three things more:

- **Journal entries as they open**, `TE_EFJ side= id= tag= date=`, from each entry's `immediate`. One no country owns logs `tag=?` and then each country it involves.
- **Snapshots**, `TE_EFS kind= id= tag= date=`: from the day after the game starts, and in April, July, October and December of the first year (`--snapshots 1946.4,1946.12` picks others), what every country's player would find: entries `open` and `listed` in the journal, `decision`s on offer, and the `pool`, events of the country pulses and of open entries whose triggers hold, so they could come up whether they did or not. Tests for a human player count as true. About 2,000 checks a country, spread over eleven days.
- The start's own events, as `side=s` (they count on the mod's side in `tabulate`).

1. Deploy, or build a test copy; the start's folder is `<mod folder>_1946Start`.
2. `.venv/bin/python scripts/analysis/event_fire_counter.py instrument --start 1946`, and load the counter mod last, after the start.
3. Run an AI-only game to the end of the year, copying the log as it goes (a `fixture` run does; `follow` otherwise).
4. `.venv/bin/python scripts/analysis/event_fire_counter.py read <the log> --out reading.md`. It takes the trees from the counter mod's manifest and writes, with titles, texts and options: the events that fired, the entries that opened or were listed, the decisions, the events that could have come up, what only a human player can get (read from script, `event_fire_players.py`), and each country's year in order.
5. Read it for what the date rules out. A start's own events are named without their text.

What it can't show: an odd tooltip or screen, an event that needs something only a player does later, and notifications.

## Reading the report

- **Mod share** is mod fires over all fires. It needs no denominator and is the figure to hold against the target of about half.
- **Popups per country-year** counts a country-year only when the country logged at least one visible event that year, so small quiet countries make the all-country rate lean high. The per-country table divides by the period's years and is exact for a country that exists all through the period. A player's experience is closest to the great powers' rows.
- An AI country "gets" an event as a player does (the event fires and an option is picked), with two differences the count cannot see: an event whose trigger asks for a human player never fires in an AI-only run, and an event with `category = enactment` or `revolution` (358 of vanilla's, 151 of the mod's) is counted like any other.
- An AI-only run measures AI countries. A played game with `--countries players` measures the player, on one country and one game.

## In-game checks (first measured run)

None of these could be run when the tool was built (2026-12-18, no game); the first run's answers are below the table. Each rests on an engine fact; the row says what shows it and what to do if it fails.

| Engine fact relied on | How the run shows it | If not |
|---|---|---|
| A mod loaded later replaces an event file of the same relative path, vanilla's and an earlier mod's alike (the QA overlay does this for `gui/console.gui`; `git_workflow.md` records it for a Workshop copy of the mod) | The report shows fires on both sides, and Health has no "No vanilla event fired" or "No mod event fired" line | One side missing: check the playset order first. If the order is right and vanilla's side is missing, the engine merges event files by id instead: write the copies with only the changed ids, or switch to an `INJECT` of the logging line (unverified) |
| `immediate` runs once per fire, for AI countries too, after the event's `trigger` has passed | A `fire_only_once` event (for example a formation event) appears once per country; no namespace's count is a multiple of what its on-action allows | Counts doubled or missing for AI: log from `option` blocks instead (needs a second mode in the script) |
| `owner = { }` from a state's or a building's event root reaches the country (8 vanilla and 5 mod visible state events; the mod's three building events are hidden) | State events carry a real tag: the manifest's source files say which ids are state events; look one up in the capture | Those 13 events lose their tag: they still count in the share |

| Events sent to every country a few days ahead arrive (`on_game_started_after_lobby`, which sends them, does run in an unattended game: the 2026 start's opening relies on it) | `TE_EFS` lines dated in the first two weeks | Read the first dated snapshot instead, or start them from `on_monthly_pulse_country` |
| `has_inactive_journal_entry` with the entry's own `is_shown_when_inactive` is what the journal lists | Open one country's journal and compare it with its `listed` lines | The list is only what its conditions show; read it so |
| The game reads the counter's copies in the order it read the originals, so a start's retired events stay retired | No fire of an id in the start's `events/00_*_retired_events.txt` | Leave the files that hold those ids out of the copies |
| The game joins the blocks of an on-action's name, so a start's `trigger = { always = no }` closes a vanilla pool (seen closed in a 2026 test game) | No fire of an event of `tech_monthly_events` or `japan_yearly_events` | The `pool` lists leave out events that can come up: read each block's trigger alone in `event_fire_trees.py` |

## First run: the 1946 start, December 30, 2026

January 1, 1946 to January 5, 1947, AI only, on 1.15.3 with the 1.9.1 hotfix branch; no crash and no gap in the log. 652 fires of 230 events (vanilla 400, the main mod 182, the 1946 start 70: a mod share of 39%, for this one year) and 932 openings of 52 journal entries. What it confirmed:

- **A later mod's event files replace the earlier ones, for vanilla and for a mod alike**: both sides fire, each with its line.
- **Each line carries a country's tag.** State events were not looked up on their own.
- **`on_game_started_after_lobby` reaches every country**: the first snapshot's lines are dated January 2 to 12.
- **Retired events stay retired**, and a start's `trigger = { always = no }` closes a vanilla pool: no fire of a retired id, of `tech_monthly_events` or of `japan_yearly_events`.

Not checked: the `listed` lines against a country's journal on screen. They use the script as `read` merges it, so where two mods `REPLACE` one key, a line doesn't say which copy the game kept.

Two things for the next run. The December snapshot starts on December 2 and takes days, so end the game a week or more into January. And a `decision` line means only that the decision is shown: it may be greyed out.

The confirmed facts are also in `docs/guides/scripting_best_practices.md` § "Runtime Debugging with `debug_log`".
