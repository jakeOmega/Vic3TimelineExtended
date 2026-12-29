# Journal entry map modes: play-test checklist

The in-game checks for vanilla 1.15's journal entry maps (`docs/systems/mod_systems/journal_map_modes.md`, issue
#1404), most important first. The first two passes (#1410, #1414, #1417) answered their lists (below), and the fourth
pass's repaint answered check 1 of the third's (sixth session, under Results). This is the sixth pass's list: checks
1–8 are the fifth pass's, still unreported but for check 2's fade, which works (the owner asked for 20% after seeing
30%: seventh session); checks 9–20 are the sixth pass's, the Map Room button in the Timeline Extended window, each
system tab's map button and the eight systems' maps; check 21 is the seventh pass's, its five Map Room
maps; checks 24 and 25 are the ninth pass's nine (2026-11-08); checks 26 and 27 the tenth pass's categories and five maps
(2026-11-11); check 28 the eleventh's Trade Capacity, which replaces 27's Trade Volume, and Investment (the same day);
check 29 the twelfth's Map Options, Area and Outliers (2026-11-14), with its two self-checks; check 30 the
thirteenth's Scale option (the same day), with one; check 31 the fourteenth's Color option (the same day), short
and for the eye alone; check 32 the fifteenth's Population Density map (2026-11-16); check 33 the seventeenth's class maps and their Count/Share switch (2026-11-23, #1975); check 34 the eighteenth's ten first-tier maps (the same day, #1976); check 35 the nineteenth's five second-tier maps (the same day, #1977), with four self-checks, which the Self-checks table lists with the earlier six. Check 39 is Firm Holdings, one firm's map from its page in the Private Actors window (2026-12-07), with one self-check. The ninth session (the same day, the owner's first look at the
options) answered part of 29 and 30 and read the open page's speed; the rest of both is open, and none of the three
self-checks has been read.
Record each answer under Results, in
`docs/audits/vanilla_1_15_prep.md` § 2 under C6, and each engine fact in `docs/guides/scripting_best_practices.md`
§ "Journal Entry Map Modes".

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work", from the full checkout: a sparse worktree's deploy would
  delete every texture.
- **A new game** or a save. No debug mode needed: the test strip is gone, and every check uses the map buttons in the
  Demographics and Banking tabs' headers (left of "?") and the Map Room's page.
- **Logs.** `grep TE_JMAP debug.log` (or `curl -s "http://localhost:8950/logs/debug?debug_log=only&mod_only=true&q=TE_JMAP"`):
  every pick writes `TE_JMAP pick <n> date=…`, and its reopen `TE_JMAP reopen date=…`; an option writes
  `TE_JMAP area <n>`, `TE_JMAP continent <n>`, `TE_JMAP outliers <n>`, `TE_JMAP scale <n>`, `TE_JMAP color <n>` or `TE_JMAP classes <n>` before the same reopen, and an area sent back
  to the world `TE_JMAP area reset`. `grep TE_SELF_CHECK debug.log` for the once-a-game checks.
- **At load**, check `error.log` for lines naming `te_map_widgets.gui`, `journal_entry.gui`,
  `te_map_room_widget.gui` or `te_systems_window.txt`, `failed reading callback` above all: the engine drops a
  callback it can't read and says so only there, once.

## The checks (fifth to twenty-first passes)

| # | Check | How | What each answer means | If it's the bad answer |
|---|---|---|---|---|
| 20 | Multiplayer (if anyone tries it) | Two players. | The maps of "your" country (Nuclear Weapons, Agent Networks) follow the last player to pick or press a map button, as the pick does: each sees that player's deterrent and networks. That is an intelligence leak: another player learns where your agent networks are and how strong, and which countries host your weapons or shelter under your umbrella (never your arsenal's true size: the guarantee band waits for the world to believe you armed). | A design call, not a bug: say whether to keep these two maps out of multiplayer. |
| 39 | Firm Holdings, one firm's map (2026-12-07, idea 2 of F5) | With Private Actors on, a few years in, open the Map Room's Economy group: **Firm Holdings** sits beside Concessions, greyed. Open the Private Actors window on a firm with a concession abroad, a laboratory or a company town (a large one in a colonial power), and click the map button right of its name. **Pause.** Hover its headquarters' state, its seat, a concession, a laboratory, a town and a state of its country it holds nothing in, and one abroad. Pick another map, then Firm Holdings again from the Map Room. Choose a second firm from its page. Unpause for a month. Save, load and pick it again. Then read `debug.log` for `TE_SELF_CHECK … jmap_firm_store` and `TE_JMAP pick 93`. | The window closes and the Map Room opens on the firm's map, paused too; the page's top line names the firm. Its headquarters and seat crimson, each concession blue, each laboratory teal, each company town ochre, each foundation violet, each regional headquarters gold, the weak ones pale and those near strength 100 full; a state with two kinds striped in the second's color; the rest of its country pale green, the world pale. Each hover names the firm and lists what it holds there, with the strengths the firm's page shows (a concession's Trouble too). A concession the firm keeps quietly against its orders is not on the map. The Map Room's pick shows the same firm; a second firm's button replaces it; a month on, a holding gained or lost shows. Firm Holdings stays greyed until a firm is chosen, and draws pressed while it is the pick. Say whether the six colors read apart, whether the stripes show on small states, and whether the button sits well beside the name. | **The window closes but the Map Room doesn't open**, or opens on the last map: the onclicks after the scripted GUI were lost when the window hid, though the close is last; put the close on the Map Room's own opening instead (a `te_popup` clear in the page's `onclick`). **The map pale everywhere, the hover "No firm is chosen"**: the button's scripted GUI didn't reach the row (`te_pa_row`; the button's `ScriptContainer` under the Map Room's datacontext), or the global didn't take the company: read `TE_SELF_CHECK jmap_firm_store`. **The map pale, the hover naming the firm**: the store marked nothing; read `TE_JMAP pick 93` and `error.log` for `te_journal_map_effects.txt`. **The name blank or raw in the hover or the page's line**: `GetGlobalVariable('te_jmap_fp_firm').GetCompany` doesn't render; store the firm's name in a flag-scope as the monuments' naming does, or drop the name. **Laboratories or towns missing for a firm with several**: the record walk (`te_jmap_fp_mark_kind`); say which kind. **Its country not green**: the global `te_jmap_fp_home` doesn't compare in a paint (the viewer's does, check 12). |

## Self-checks

Once-a-game lines in `debug.log`, each from the global monthly pulse (`te_jmap_monthly_ranges`,
`te_journal_map_on_actions.txt`); the effects are in `te_journal_map_effects.txt`. Each arms on a fact read another
way, so a read of none everywhere can't pass. None has been read yet. Grep `debug.log` for `TE_SELF_CHECK` and record
each line under Results.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `election_vote` | a player's first election after 2026-12-29, as the campaign ends (`te_el_selfcheck`, not the global pulse) | the Elections map's count finds votes. Read the `TE_EL party=` lines above it too: `counted` is the map's national share for each of the three largest parties, `engine` the game's own; within about 5 points is good | no party gets a vote, so the map is blank | paint by the groups' political strength alone |
| `TE_SELF_CHECK … hq_found` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, February 1, 1836: `states=6`; OK in all 10 runs that read it, 6 fixtures since 2026-12-11) (check 24) | the first month three countries have a company, after the headquarters' store | `TE_SELF_CHECK OK hq_found`: the store found headquarters by building group (`states` above 0) | `TE_SELF_CHECK BROKEN hq_found`: no state holds a building of group `bg_company_headquarter`, so Company HQs is gray everywhere | read the headquarters through the companies (`every_country`, `every_company`, and the regional ones through `every_scope_regional_hqs`) |
| `TE_SELF_CHECK … hq_profit` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, February 1, 1836: `states=6 nonzero=6`; OK in all 10 runs that read it, 6 fixtures since 2026-12-11) (check 24) | the first month three states hold a headquarters | `TE_SELF_CHECK OK hq_profit`: some headquarters reads a weekly profit other than 0 | `TE_SELF_CHECK BROKEN hq_profit`: every one reads exactly 0, so Company HQs paints each as a loss | color by the company's prosperity or its owned levels (a company is reached from its country, `every_company`) |
| `TE_SELF_CHECK … invest_rate` (check 28) | the first month Investment is the pick and three states hold an owners' building in profit | `TE_SELF_CHECK OK invest_rate`: some state stores a contribution | `TE_SELF_CHECK BROKEN invest_rate`: every state reads a reinvested share of 0, so Investment is pale everywhere | read the two shares from the owner (`owner.modifier:…`), or take the bases |
| `TE_SELF_CHECK … area_mark` (check 29) | the first month an area other than the world is set, with 20 states or more | `TE_SELF_CHECK OK area_mark`: states on both sides, and the viewer's capital inside its own market, bloc or country | `TE_SELF_CHECK BROKEN area_mark`: every state on one side, or the viewer's capital outside | by the area the line names: 1, `is_in_geographic_region` against regions of the mod's own; 2, compare the owners' markets or walk the viewer's market's states; 3, walk the bloc's members (`every_power_bloc_member`); 4, walk the viewer's states (`every_scope_state`) |
| `TE_SELF_CHECK … range_count` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, February 1, 1836: `states=1146 cut=4 low=0.052 high=2.222`; OK in all 10 runs that read it, 6 fixtures since 2026-12-11) (check 29) | the first month under the default options with a GDP per capita in 20 states | `TE_SELF_CHECK OK range_count`: GDP per capita's range through the count and the ladder is `position = 4`'s | `TE_SELF_CHECK BROKEN range_count`: the two differ, so every fitted map is on a wrong range | have `te_jmap_range_<map>` call `te_jmap_measure_<map> = { K = 4 }` outright under the default options |
| `TE_SELF_CHECK … rank_walk` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, February 1, 1836: `states=1146 seen=1146 out_of_order=0`; OK in all 10 runs that read it, 6 fixtures since 2026-12-11) (check 30) | the first month GDP per capita has a figure in 20 states, whatever the Scale option | `TE_SELF_CHECK OK rank_walk`: an ordered walk of the states visits every one, in order | `TE_SELF_CHECK BROKEN rank_walk`: it missed states or took them out of order, so a Ranked map's places are wrong | take the places from the ladder of literal positions (the state at each twentieth, colored in twenty bands), or mark the lowest unmarked state with `position = 0` and repeat |
| `TE_SELF_CHECK … market_access` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, February 1, 1836: `short=9 short_below_1=9 above_0=1151 above_1=0`; OK in all 10 runs that read it, 6 fixtures since 2026-12-11) (check 35) | the first month three states with people use more infrastructure than they have (`te_jmap_infra_balance < 0`), whatever the pick | `TE_SELF_CHECK OK market_access`: one of them reads a `market_access` between 0 and 1 (`short_below_1` above 0) and no state reads above 1 | `TE_SELF_CHECK BROKEN market_access`: none does (the read is none, or doesn't follow infrastructure), or some state reads above 1 (`above_1`: a percentage), so Market Access is one color or on the wrong scale | a read of none: work the access out from infrastructure, `infrastructure` over `infrastructure_usage`, at most 1, and 0 where `is_isolated_from_market`; a read above 1: divide it by 100 |
| `TE_SELF_CHECK … pollution_amount` (check 35) | the first month the trigger form `state_region = { pollution_amount > 0 }` (vanilla's ideologies', the mod's tourism's) passes in three states | `TE_SELF_CHECK OK pollution_amount`: the value `state_region.pollution_amount` agrees with the trigger form in every state, at 0 and at 10, and none reads above 255 | `TE_SELF_CHECK BROKEN pollution_amount`: they disagree somewhere (`disagree`), or a read is above 255, so Pollution is pale or wrong | store the figure in bands from the trigger form, a ladder of thresholds from 0 to 255, at a pick and monthly while picked, as Unemployment's `te_jmap_store_unemp` stores its figure |
| `TE_SELF_CHECK … available_jobs` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, February 1, 1836: `understaffed=807 read=782 disagree=0`; OK in all 10 runs that read it, 6 fixtures since 2026-12-11) (check 35) | the first month three states hold a building other than a subsistence farm under 90% staffed (`occupancy < 0.9`) | `TE_SELF_CHECK OK available_jobs`: one of them reads `available_jobs` above 0 as a value, and the value agrees with the trigger form `available_jobs > 0` in every state | `TE_SELF_CHECK BROKEN available_jobs`: none reads above 0, or the two disagree, so Vacant Jobs is pale or wrong | store the figure in bands from the trigger form (`available_jobs > N`, a ladder of doublings) at a pick and monthly while picked; or sum each building's open jobs from its occupancy and levels |
| `TE_SELF_CHECK … below_expected_sol` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, February 1, 1836: `below_expected=64 read=64 above_1=0`; OK in all 10 runs that read it, 6 fixtures since 2026-12-11) (check 35) | the first month three states with people live a point or more below what their people expect (`te_jmap_sol_expected < -1`) | `TE_SELF_CHECK OK below_expected_sol`: one of them reads a `population_below_expected_sol` above 0, and no state above 1 | `TE_SELF_CHECK BROKEN below_expected_sol`: none does (a read of none), or a state reads above 1 (a percentage), so Below Expected SoL is pale or on the wrong scale | a read above 1: divide it by 100; a read of none: retire the map, since script reads no pop's expected standard of living to count the people below it, and SoL vs Expected maps the same gap |
| `TE_SELF_CHECK … jmap_firm_store` (check 39) **Read OK 2026-12-13** (the owner's game of 2026-12-13, main at 1d382218d, 1959.6.1, `states=1`). | the first store a click on a firm's page asks for, of a firm with a seat (the store runs at the click, not the monthly pulse) | `TE_SELF_CHECK OK jmap_firm_store`: the global `te_jmap_fp_firm` reads back as the clicked company, and the seat's state is marked (`states` the count) | `TE_SELF_CHECK BROKEN jmap_firm_store`: the global didn't read back or the seat wasn't marked, so Firm Holdings is pale everywhere | keep the firm's row container (the holder of `te_pa_r_firm`) in the global and read the firm through it, as every page button does |

## The third pass's checks, answered

| # | Question | Answer |
|---|---|---|
| 1 | A pick repaints a paused map (the fourth pass's repainter) | Works: `te_jmap_repainter` closing the page a quarter second after the click and reopening it a tenth later (the owner, sixth session: "0.25 worked"). Check 1 above tries a twentieth. |

## The second pass's checks, answered

From #1417's list (its numbering), by the fourth session under Results:

| # | Question | Answer |
|---|---|---|
| 1 | One click opens the Map Room, picks on the page | Yes: a widget draws on a contextless page. |
| 2 | Picks on the page | Work, at the next tick, and the current pick's button draws pressed (`down` works). |
| 3 | Scope probe | Blue: `scope:journal_entry` isn't set in a contextless entry's map either. No white stripes over the player's states: the stripe condition was `owner ?= { is_player = yes }` (**settled, eighth session:** the Map Room's Leading Cause stripes draw, so it was `is_player`), and vanilla's own entries stripe through the state's `owner`, so most likely `is_player` doesn't resolve in the paint. The probe is gone. |
| 4 | Repaint while paused | (a) Reopening the page repaints. The picks now reopen it themselves (third-pass check 1). |
| 5 | The map with the page closed | Neither: the lens toolbar's lock doesn't keep it (the map went back to political), and the listed copy painted nothing with no page open and the open page's map otherwise. The copy is gone; the see-through page is the answer instead. |
| 6 | Does the Banking tab paint its map | No: only its button (opening the entry's page) does. |
| 7 | An inactive entry's page | Opens from a button and paints its map (magenta). (b), the wait for Potential, is moot. Banking's button lost its `IsActive` gate, which never mattered: the entry is active from the engine's first check. |
| 8 | Look and feel | Good for now. |
| 9 | Water, wasteland, unowned, decentralized | Land no branch paints draws dark grey; water keeps its normal look. |
| 10 | Cost | Somewhat slower, hard to tell; not measured. Read by the frame counter on 2026-11-14 (ninth session): about 100 frames a second with the page closed and with it open, paused and running. |

## The first pass's checks, answered

From #1410's list (its numbering), by the first three sessions under Results:

| # | Question | Answer |
|---|---|---|
| 2 | Several maps on one entry | Yes, on a selector: a pick shows at the next tick (paused, at unpause). |
| 3 | Can `map_color` read the player's country? | No: blue. Neither `scope:journal_entry` nor its owner resolved on a country entry, so the pick is a global variable, shared by every player in a multiplayer game. Stripes not yet reported (check 3 above). |
| 4 | Activation timing | An entry with activation triggers activates at the engine's own check, which looks fortnightly: four activations fell on Jan 13 plus a multiple of 14 days, 4–12 days after the click. |
| 5 | Closing (`can_deactivate`, variable removed) | Works: the entry went back to inactive (the adds that followed ran, and it reactivated). |
| 6 | One click: add and open | Moot. `add_journal_entry` was refused every time, and the open callback failed at load in both forms tried. |
| 7 | An entry outside every journal | Works: a contextless entry nobody is involved in opens from a button and paints. The Map Room is now one. |
| 8 (a), (d) | The map with the page closed; hover previews | The map goes with the page; `SetTempMapModeByKey` hovers paint nothing (grey). (b) and (c) are check 5 above. |
| 12 | How often the map redraws | As the game runs: the weekly tick map stepped with the page open. |
| 14 | A scripted button on a contextless page | Locked: "Countries that are not involved in the Journal Entry may not take this action". The Map Room's picks are scripted GUIs instead. |

## Results

### First launch, 2026-11-05 (build 43f4db80e)

The first launch on `main` after #1410: a new game as Britain in debug mode, run to 1837. No map button was clicked (no
`TE_JMAP` line in `debug.log`), so checks 1–13 are all still open. What the load and the 1837.1.1 autosave answered:

- **Everything loads.** No line names `te_journal_maps.txt`, `te_journal_map_colors.txt`, `te_map_modes.txt` or
  `je_banking.txt`, the engine enumerated `gfx/map/map_modes` without complaint, and the game started with the listed
  copy in place. So the "if the game won't start" step is closed; whether the copy shows in the dropdown is still
  check 8(c). Banking's new map fields didn't cost it the entry: `TE_SELF_CHECK OK banking_entry_everywhere`.
- **The strip's Add + Open button had lost its second click at load.** Its `onclick` passed
  `GetPlayerJournalEntry('je_te_map_host')` bare to `OpenJournalEntryPanel`, and the engine logged `Could not find data
  system function 'GetPlayerJournalEntry'` and `failed reading callback, at gui/te_map_widgets.gui:103`. The data-types
  dump lists `GetPlayerJournalEntry` only as a global promote, with no function form, so it can't stand as an argument
  on its own. The button would only have added the entry, and check 6 would have read "two clicks" whatever the engine
  does. It now passes `GetPlayerJournalEntry('je_te_map_host').AccessSelf`, the form vanilla's
  `GetBuildingType('building_shipyard').Self` takes (`construction_panel.gui`). Check 6 tests that form too. (That
  failed at load as well: third session.)
- **The hidden world entry exists.** `je_te_map_hidden_world` is active from 1836.1.1 with no country and an empty
  root: a contextless entry nobody is involved in is created and kept. Whether a button can open it is check 7.
- **The Map Room stays out of the journal while nobody asks.** `je_te_map_host` has an inactive record on all 286
  countries and an active one on none. Checks 4–5 (adding and closing it) are still to run.

### Second session, 2026-11-05 evening (same build)

The owner's report, with `debug.log` from 16:51 to 16:55:

- **Check 2: picks work, at the next tick.** The Map Room's buttons change its map, but only once the game runs: paused,
  the map stays until unpause; running, it changes within a tick, not a week. So one entry can host many maps. The data
  types dump has no map refresh function; what is left to try is closing and reopening the page while paused, and a
  map mode switch away and back (`SetTempMapModeByKey` then `RemoveTempMapMode`) after the pick.
- **Check 7: the hidden entry works.** Hidden Entry opens `je_te_map_hidden_world`'s page and the map turns magenta.
  An entry no country is involved in can host a map and be opened by a button, so a map never needs to show in the
  journal at all.
- **Check 8 (a): the map goes with the page.** Closing the page removes the map. (b), with the lens toolbar's lock, and
  (c), the dropdown copy, are still to try.
- **Check 8 (d): neither hover preview paints a journal map.** Both showed a blank map, grey everywhere.
- **Check 3: blue everywhere.** Neither `scope:journal_entry` nor its owner resolves inside `map_color`; only the
  global variable gets through. So the global pick stays, and two players in one game share the Map Room's pick (system
  doc). Not yet reported: whether the player's own states had white stripes (`map_color_second` and the state's `owner`).
- **Check 12: the refresh tick works.** `map_color` is re-evaluated as the game runs, so a live figure shows live with
  the page left open.
- **Life expectancy errored on hover.** Its tooltip chose between two keys with `SelectLocalization`, and the key named
  there lost `THIS`: 649 lines of `Promote 'THIS' returned nullptr` / `Data error in loc string 'te_jmap_tt_e0_value'`
  and no figure. The choice is now two `map_tooltip` branches (the same trap as `ROOT` and `SCOPE`,
  `gui_modding_guide.md`).
- **Add + Open (check 6): the add takes about a week, and the page never opened.** (Wrong on both causes: see the third
  session. The add was refused, and `.AccessSelf` failed at load too.) It never could on this build: its
  open callback was dropped at load (above). But the week answers check 6 whatever the form: an entry `add_journal_entry`
  adds isn't in the journal until about a week later, so no click can add the Map Room and open it. The Demographics
  button stays two-state, and its tooltip now says the Map Room appears within about a week. The log fits: 25 `host
  added` lines, 21 of them in 12 seconds (each logs only while `has_journal_entry` is false), and the entry's
  `immediate` logged twice. For the next pass, check 7 removes the wait: a contextless entry like the hidden one exists
  from the start and opens at the first click, so the Map Room can be one, with no add, close or two-state button.
- The `TE_JMAP` lines printed no date, so checks 4–5 couldn't be timed from the log: at 16:51 four adds were followed by
  the activation 29 seconds later, and at 16:54 21 adds had no activation before the close, but in game days that could
  mean anything. All four lines now print `date=`, so 4–5 need a rerun.

### Third session, 2026-11-05 evening (build d733ebc76, with #1414)

The owner's report and screenshot, `debug.log` and `error.log` from 17:18 to 17:27, and the 17:29 autosave:

- **Add + Open still had no open.** The load logged `Invalid promote 'GetPlayerJournalEntry'(0) for
  'GetPlayerJournalEntry('je_te_map_host').AccessSelf', requires non const promote` and `failed reading callback, at
  gui/te_map_widgets.gui:103` (`error.1.log`). Inside a callback `GetPlayerJournalEntry` fails ended with
  `.AccessSelf` as well as bare: it is a const promote, and a function that changes the game (`OpenJournalEntryPanel`)
  needs a non-const one. The form proven in game is the entry as the button's `datacontext` and
  `JournalEntry.AccessSelf` in the click (the Hidden Entry and Banking buttons). Gotcha #29 and the GUI lint said
  otherwise; both are corrected.
- **`add_journal_entry` never added the Map Room.** Every add logged `Great Britain already has a journal entry of type
  je_te_map_host` (`journal_entry_manager.cpp:372`, 32 lines). The autosave holds 286 `je_te_map_host` records, one per
  country, only Britain's active: every country holds an inactive copy of a country entry with its own activation
  triggers (`is_shown_when_inactive`, `possible`) from the game's start, vanilla's too (`je_meiji_restoration`: 286).
  Entries vanilla adds by effect define neither and have no copy until added (`je_king_in_parliament`,
  `je_spanish_flu`, `je_iwakura_mission`, `je_sepoy_mutiny`: 0 each; `je_abolish_monarchy`: 3). `has_journal_entry`
  reads active copies only, so the button's guard passed, and the add was refused. The owner saw the copy in the
  journal's Potential section once the button's variable made it shown.
- **So the wait was the activation check, not the add.** Clicks (adds or requests) on Jan 1, Jan 20, Feb 17 and Apr 17
  led to activations on Jan 13, Jan 27, Feb 24 and Apr 21: each Jan 13 plus a multiple of 14 days. The Request and Add
  buttons were the same button.
- **Close works** (first-pass check 5): the Feb 17 and Apr 17 adds ran, which their guard allows only once the entry
  is no longer active, and the entry reactivated after each.
- **Check 14: a contextless page's scripted button is locked.** The screenshot shows Probe: Run a Button Here with
  "Countries that are not involved in the Journal Entry may not take this action" and the padlock; no `TE_JMAP world
  button ran` line. 1.15's `add_involved_country` could unlock it, but an involved country probably sees the entry in
  its journal, so the second pass uses scripted GUIs on a page widget instead.
- **Second pass built on these** (#1417): the Map Room is contextless, its picks are scripted GUIs on its page, the
  Demographics button is one click, and the first pass's host, hidden world entry, add, request, close and hover
  buttons are gone.

### Fourth session, 2026-11-05 night (build ef1e1cce1, #1417)

The owner's report and screenshot, `debug.log` and `error.log` from 20:49 to 21:05 (16 `TE_JMAP pick` lines, six of
them on Jan 1 while paused):

- **Check 1: works.** One click on the Demographics header's map button opens the Map Room with its picks above the
  description, so a widget draws on a contextless page.
- **Check 2: works, at the next tick.** Each pick changes the map once the game runs, and the current pick's button
  draws pressed: `down` bound to a scripted GUI's `IsValid` works (the owner, after the session's report).
- **Check 3: blue everywhere, no stripes.** Blue: `scope:journal_entry` isn't set in a contextless entry's map either.
  No stripes: `map_color_second` drew nothing under `owner ?= { is_player = yes }`. Vanilla's own entries draw stripes
  through the state's `owner` (the Great Game, the Forest of Bayonets), so the likely failure is `is_player` inside the
  paint, which fits a paint with no player or entry in reach. Not separated further: no map needs it, so the probe is
  gone.
- **Check 4 (a): reopening the page repaints.** Paused, after a pick, going to Demographics and clicking Open Map Room
  again showed the new pick. So each pick now closes and reopens the page itself, a quarter second after the click.
- **Check 5: the map exists only while its page is open.** (a) With the lens toolbar's lock on, closing the page sent
  the map back to political. (b) The listed copy, Journal Entry Map (Test), painted nothing (grey) with no page open;
  opening the Map Room or Banking showed that page's map, and closing it went grey again. It adds nothing to vanilla's
  journal map mode, so it is gone. The owner asked whether the page could stay open but transparent: the third pass
  adds the see-through eye (check 2).
- **Check 6: the Banking tab doesn't paint the map.** Only its map button, which opens the entry's page, does. So
  only the journal panel triggers a map: every system shown in a vanilla tab or the Timeline Extended window needs a
  button that opens a page.
- **Check 7: an inactive entry's page opens and paints.** The strip's Open Potential Probe, clicked before anything
  else, opened the inactive `je_te_map_potential_probe` ("Potential Probe (Test)", a Domestic Affairs entry), and the
  map turned magenta at once (screenshot). So `GetPlayerJournalEntry` returns an inactive copy, the panel opens it,
  and its map paints: a map button needn't wait for its entry. Banking's button lost its `IsActive` gate on that
  ground, though it gated nothing a player meets: the entry is active for every country from the engine's first check
  (`possible = { always = yes }`), and the Banking tab waits for that. (b) wasn't answered and is moot: the log's
  `potential probe on` (Jan 4) and `off` (Jan 7) are the toggle, not the day the entry showed in Potential. The
  inactive page listed a long run of countries under Involved Countries, over a hundred flags and running off the
  screen; nothing opens an inactive page now, so it waits for a map that does.
- **Check 8: good for now.**
- **Check 9: land no branch paints draws dark grey, and water keeps its normal look.** A branch that matches paints
  any land: the probe's flat magenta covered all of it in the screenshot.
- **Check 10: somewhat slower, hard to tell.** Not measured; nothing to change yet.
- **Logs.** No load line names a map file. The in-game error counter (2849) was mostly Grand Monuments'
  `gm_arch_country_has_any`, which reads its counts despite a `has_variable` guard in the same `AND` (1,104 lines;
  issue #1418), and vanilla's Indian Famines outcome (270 lines; `docs/vanilla/vanilla_known_bugs.md`).
- **Third pass built on these** (this list): picks reopen the page to repaint, every journal page has a see-through
  eye, Banking's button has no `IsActive` gate, and the scope probe, the Potential probe, the test strip and the listed
  copy are gone.

### Fifth session, 2026-11-05 night (build f0c8135f0, #1420)

The owner's report and `debug.log`/`error.log` from 22:06 to 22:18 (six `TE_JMAP pick` lines, all on Jan 1, 1836):

- **Check 1: the page closed and never reopened.** Every pick closed the Map Room's page, and a quarter second later
  nothing came back, so no map but the one the page opened on could be seen at all: worse than the second pass, whose
  picks showed at unpause. Nothing in either log names `te_map_widgets.gui` or a callback, so the state's two lines
  both read at load. The close ran; the open (`OpenJournalEntryPanelDontToggle`) didn't, or did nothing. Either the
  button, on the page, went with it before the second line ran, or the close landed after the open had found the page
  still open. The logs can't tell them apart, and the fourth pass doesn't need to: the close and the open run from a widget
  outside the page, two states apart, with the plain open (check 1 above).
- Checks 2–4 not reported.

### Sixth session, 2026-11-05 night (#1424)

The owner's report, "0.25 worked": **check 1 works**, the repainter's quarter-second close and its reopen a tenth
later. Not said: whether paused and running both, or how the blink feels while running (check 1 asks again). Checks
2–4 not reported. The fifth pass tries a twentieth of a second for each (check 1 above) and, from the owner's asks, adds
Devastation, Urban People, Gini Coefficient, Dynastic Wealth and eight census maps and drops Literacy, which vanilla's
own literacy map mode shows.

### Seventh session, 2026-11-06 (#1425 merged)

The owner asked for the see-through page at 20% (it was 30%): the fade works, so **check 2's first half is answered**,
`alpha` binds on the side panel's root. The sixth pass makes it 20% and asks again whether that is right. The same
message asked for the systems' maps, each system tab's map button and a Map Room button in the Timeline Extended
window (checks 9–20), and emissions as a share of the world's rather than an amount.

### Eighth session, 2026-11-06 (#1487 merged)

**The Leading Cause stripes draw** (the owner's screenshot, after running on a save from before the build): orange chronic
illness stripes over most of Britain and France, whose pale fill is infection's, and Home Counties' hover reads
"Leading cause of death: Chronic Illness, 38%" and "Close behind, in the stripes: Infection, 38%". So
`map_color_second` draws on a contextless entry, and the fourth session's missing stripes were `is_player`, not the
Map Room. The first look showed none: the save's 893 counted states held no `te_dg_dc_second` until their next yearly
count (the census counts each state in its own month). Check 7's fade question, whether the palest causes read apart,
is still open.

### Ninth session, 2026-11-14 (`main` at `5e1a5deb4`, with #1804 and #1814 deployed)

The owner's first look at Map Options, in two answers. The first setting of Scale was still labelled "Map's Own" on
that build (Map Default since).

**The look.** The coordinating session asked for four things: (1) open the Map Room, pick GDP per Capita, open Map
Options and switch Scale through Map's Own, Linear, Logarithmic and Ranked: each should repaint, also while paused,
and Linear should push most states toward the low color; (2) Area and Outliers: limit to a continent, your market,
your bloc and your country: states outside should turn slate and the colors stretch over what is left; (3) speed, by
the debug frame counter; (4) on Fertility or Net Migration under Logarithmic the midpoint should stay cream. The
owner: "All looks good except speed. I hadn't launched in debug mode. I am loading with it enabled now." The answer
covers each item as a whole: it doesn't say which of the four areas were tried, or which of the two midpoint maps.

- **Check 30, in part.** Asked for and seen: a Scale click repaints GDP per Capita under each setting, paused too;
  Linear pushes most states toward the low color; the midpoint stays cream under Logarithmic. So a factor's branch on
  `te_jmap_scale` is taken in a paint, and the first bad answer (every scale looking like the default) is ruled out.
- **Check 29, in part.** Asked for and seen: under an area the states outside turn slate, and the colors stretch
  over the states left.
- **Still open in both**, since nobody asked: the hovers inside and outside an area, a pick's tooltip under an
  option and the section's last line; the header's summary and whether it fits; each button's label and its pressed
  state; the three Outliers settings and what each leaves out; the greyed rows on Leading Cause; a system's own page
  while the Map Room is limited; a save; leaving a bloc or taking a state; how Ranked spreads its colors, how old a
  Ranked map gets, and Outliers greyed under it; Ranked or Logarithmic with an area; and the look-and-feel questions
  each check ends on. Of its self-checks, `range_count` and `rank_walk` read OK in the QA harness on 2026-12-14 (Self-checks above); `area_mark` has not been read.

**The speed** (item 3), read later the same day with the game in debug mode, by its frame counter. Asked for: the
Map Room's page closed; open with GDP per Capita on Map's Own; the same map on Ranked; open with a three-color map
such as Fertility on Logarithmic; each paused, and then running at speed 5. The owner: "Paused: closed - ~100; GDP/c
on Map's own - same; ranked - same; fertility [left blank]; unpaused - same" (the bracket marks a line that came back
with no figure, so there is none to record for the three-color map).

- **The open page does not pull the frame rate down**: about 100 frames a second with the page closed, with GDP per
  Capita on its own curve and with it on Ranked, paused and running. That reads the second pass's check 10
  ("somewhat slower, hard to tell") and this list's "slower with the page open" lines.
- **The live factor reads as the stored one does.** GDP per Capita's own curve works two twenty-piece ladders out
  for each state and Ranked reads one stored number, and the counter shows the same under both. That was the
  question a rebuild of the paint on a stored factor (the Scale assessment's option B) turned on, and it is not
  pursued (`journal_map_modes.md`, § The Map Room's Options).
- **What the reading can't show.** It is a counter read by eye, not frame times: at 100 a second a frame is 10 ms,
  and half a millisecond is five frames a second, about what "~100" and "same" can tell apart. If the game holds its
  frames near 100, a saving beneath that would not show at all. And it says nothing of how long a game day takes.
- **A measurement by the QA harness was tried first and measured nothing** (run `20261115T015031Z`, the 1931 save,
  the Scale branch as an add-on): a scripted widget was to open the Map Room's page from a timer 20 seconds after
  the HUD appeared, and the page was never seen open. The run's logs begin after the load, so they don't say whether
  the open ran. The harness can't click the game's own interface, and the owner's own look took its place.

## Not tested here

- Whether `map_color` takes a scope path (`value = owner.color`, prep C21): left out, since a field the engine rejects at
  load can drop the whole entry it sits in. Try it in an entry of its own.
- Multiplayer: two players share the Map Room's pick, its options and the maps' viewer (global variables), so the
  Market, Power Bloc and Country areas are drawn around whichever player the viewer is. Whether that is acceptable is
  a design call (check 20).
- `add_involved_country` on the Map Room (its own scripted buttons would unlock), and whether an involved country sees
  a contextless entry in its journal.

## When it's done

- Delete the `TE_JMAP pick` debug line in `te_jmap_set_selector` and the repainter's `TE_JMAP reopen` line
  (`te_jmap_reopen_log_sgui`) once check 1 settles the repaint's timing, and the options' `TE_JMAP area`,
  `continent`, `outliers`, `scale` and `color` lines (`te_jmap_set_area`, `te_jmap_set_continent`, `te_jmap_set_trim`,
  `te_jmap_set_scale`, `te_jmap_set_color`) once checks 29 to 31 do. `TE_JMAP area reset` stays: it is the only record of an option the script changed.
- Give the Banking and Demographics chapters a line each if a map grows beyond the introduction's paragraph
  (`docs/player_guide/01-introduction.md`, which covers the map buttons, the Map Room and the eye).
