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

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 1 | The redefinition wins | The three `gui.log` lines above, naming `map_list_panel.gui` as the file whose definition was dropped. | Vanilla's definition won: the list looks as before. Report it; the only other route is a whole-file copy of `map_list_panel.gui`, which is the owner's call. |
| 2 | National Park | Pick National Park. The column shows each state's pollution impact in red (`12.3%`; `0.0%` where there is none), the same figure as the map's Pollution list, under a pollution icon. Hovering a cell shows vanilla's pollution tooltip (impact, trend, generated pollution); hovering the header names the column and says it can't be sorted. | A blank cell: `State` isn't in the cell's datacontext, so read the figure through `Building.GetState` instead. A raw key: a loc file didn't deploy. |
| 3 | Public Housing | Pick Public Housing. The column shows the crowding pull penalty: `0%` in an uncrowded state, a red percentage in a crowded one that matches the Pull Penalty row of that state's Migration Crowding tile. Hovering a cell lists the penalty, population and threshold; the header has a population icon. | A figure that differs from the tile's: the tile and the cell read the same script value, so look for a datacontext that isn't the listed state. |
| 3a | Carbon Conversion Works | Pick Carbon Conversion Works. The column shows each state's Electricity price (`£18.6`), under an Electricity icon; it matches the state's price in the Electricity good's local prices list. Hovering a cell lists the price and its share of base, the state's Electricity production and consumption, and the productivity a level would have (zero on Direct Air Capture). | Every state reads `£30.0`: the price read returns nothing in the GUI (it works in script: the grid's `grid_price` self-check), so the cell has no figure to show. Fall back to the state's production less consumption, `te_grid_electricity_production` and `_consumption`, which the tooltip already reads. |
| 4 | Zero's color | In check 3, `0%` is not red. | Cosmetic: if `\|%0-` colors zero red, switch the cell to two textboxes (red above zero, plain at zero). |
| 5 | Sorting | Clicking any of the three new headers does nothing, and the list keeps its order. Clicking vanilla's other headers still sorts. | A crash or a reordering on click: report it. The headers have no `onclick`, so neither is expected. |
| 6 | Vanilla unchanged | Government Administration still shows Tax under its own header; Trade Center its trade capacity; one factory (a Textile Mill) its productivity under the productivity icon, and sorting by it still works; one military building (Barracks) its units columns. | A building showing two figures in one slot, or none: a `visible` test in the file is wrong; `test_build_list_columns.py` should have caught it, so add the case there. |
| 7 | Frame rate | With Public Housing's list open on a large country (fifty or more states), the game is no slower than with a factory's list open. Each row reads one script value; the hover reads three more. | If it is slower: show the penalty the yearly crowding refresh stored instead (`migration_crowding_mult_applied` × 0.1, a variable read, no script value). |
| 8 | With CMF | Optional, if a playset with the Community Mod Framework is at hand: with it enabled, checks 2, 3 and 3a still hold. CMF redefines the list's row but keeps instancing the cell. | The column shows productivity: CMF's row no longer uses the cell type; note it in the GUI guide's compatibility notes. |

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
| B1 | The bar shows | Pick Highway: under Filters, "Build in every state:" with Where Missing and Everywhere. Pick a Textile Mill: no bar. | No bar for any building: the redefinition lost (the `gui.log` line is missing), or `MapListBuildingPanel` isn't reachable from the headers block. |
| B2 | Where Missing counts | Click Where Missing: the row turns into a question, a count and Confirm / Cancel. The count is the number of your states with no highway, built or queued, that can take one. Cancel puts the buttons back and queues nothing. | Count 0 with eligible states: the saved scope doesn't reach the script value (`GuiScope...AddScope(...).ScriptValue`); check the `te_bulk_build_mode` scope in `error.log`. |
| B3 | Confirm queues | Confirm: the government queue gains that many highways, one in each such state, and the bar goes back to its buttons. Click Where Missing again: the count is 0 and the buttons are greyed with the reason on hover. | Nothing queued: `start_building_construction` refused inside `every_scope_state`, or `can_construct_building` reads false; read `error.log`. |
| B4 | Everywhere | Pick Railway, Everywhere, Confirm: one more railway level in every state that can take one, including states that had none. | States at their level cap get a level that never starts: `can_construct_building` doesn't check the cap; add `any_scope_building = { can_queue_building_levels = 1 }` to `te_bulk_build_site`. |
| B5 | Gated buildings | Pick University in a country whose laws or rules forbid one somewhere (or Port: inland states): no level lands where the build list shows the state as unavailable. | A level in a forbidden state: `can_construct_building` skips the building's `possible`; copy the gate into `te_bulk_build_site` as the AI pass does. |
| B5a | Trade Center, Statue | Pick Trade Center under Free Trade: Where Missing counts the states with none; no `scope:investor_country` line in `error.log` while the bar is open. Under the Canton System only Guangdong counts. Pick Power Bloc Statue in a bloc: Everywhere's count equals Where Missing's (one level at most). | A Trade Center in a state the build list greys out, or an `investor_country` error: `can_construct_building` doesn't see the bar's saved `investor_country`; copy `trade_center_construction_allowed` into `te_bulk_build_site` for it. |
| B6 | Frame rate | With the confirmation row open on a large country (two hundred states or more), the game is no slower than with the buttons showing. | Slower: the count runs every frame; show it only on the Confirm button's hover. |
