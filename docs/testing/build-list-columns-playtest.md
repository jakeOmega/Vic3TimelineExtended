# Construction list columns: play-test list

The column that shows productivity in the list of states for a new building shows pollution for a National Park,
crowding for Public Housing and the price of Electricity for Carbon Conversion Works (`gui/00_te_build_list_columns.gui`, `docs/systems/mod_systems/state_and_nation_panels.md`
§ Construction List Columns; a Workshop request, 2026-11-15). It passed the offline gate only:
`test_build_list_columns.py`, the GUI lint and the GUI reference audit. In-game checks don't gate a merge (CLAUDE.md,
"In-game checks"); work through these the next time the game is up. They take a few minutes.

## How to run

- **A save:** any mid- or late-game country with Urban Planning (Public Housing) and a polluted state. The France test
  game serves. Check 3a needs Carbon Capture and Storage (era 10); research it from the console if the save lacks it.
- **Where to look:** the construction box (the hammer), pick a building, and read the list of states it opens. The list
  has two layouts, condensed and full; the Condensed / Full button among its filters switches them. Check both.
- **Log:** `gui.log` should have three lines `Type '<name>' already registered at 'gui/00_te_build_list_columns.gui:<n>'`,
  one each for `productivity_or_other_information`, `construction_headers_condensed` and `construction_headers_full`.

## Build in Every State

The bar under the list's filters for National Park, Network Infrastructure, State Youth Centers, Airport, Highway,
Railway, Port, Government Administration, University, Public Housing, Grid Transfer Station, the five power plants
(Power Plant, Hydro, Nuclear, Renewable, Fusion), Trade Center and Power Bloc Statue
(`gui/00_te_bulk_build.gui`, `state_and_nation_panels.md` § Build in Every State; Jake, 2026-12-14 and 2026-12-15). Offline gate
only: `test_bulk_build.py` and the GUI lint. `gui.log` should have one more line,
`Type 'build_building_map_list_panel' already registered at 'gui/00_te_bulk_build.gui:<n>'`. Use a save with
Highways and many states, and one you don't mind filling the queue of.

| # | Check | What to look for | If it fails |
|---|---|---|---|
| B5 | Gated buildings | Pick University in a country whose laws or rules forbid one somewhere (or Port: inland states): no level lands where the build list shows the state as unavailable. | A level in a forbidden state: `can_construct_building` skips the building's `possible`; copy the gate into `te_bulk_build_site` as the AI pass does. |
