# Moving System UI Out of the Journal — Feasibility

> **Status: feasibility study, 2026-09-28.** Checked against the vanilla 1.14.4 GUI files, the mod at `6a0a3c06`, and two Workshop mods installed locally: Community Mod Framework (CMF) 1.65.0 and Demography v14.
>
> **Prototypes (PR #567), 2026-09-28.** Each tab is on its panel's strip while its game rule is on, greyed until its journal entry is active, with the unlock conditions in the tooltip. Shared pieces: `gui/te_system_tab_widgets.gui` (a journal entry's bars, status description and button grid; `te_tab_buttons_six`) and the gates in `common/scripted_guis/te_system_tab_sguis.txt`.
> - **Banking as a Budget tab** (`gui/budget_panel.gui`; `mod_systems/banking_cycle.md` § Policy Dashboard). **Seen in game the same day:** the tab selects and all three panels render. So custom tab names work (§3.4, §8 test 1), and `GetPlayerJournalEntry` works for an active entry (§3.2). What it returns for an entry the player lacks or holds inactive is still untested (§8 test 2); the tabs never build the datacontext then.
> - **Cultural Hegemony as a Society tab** (`gui/culture_panel.gui`, the fifth slot). Not yet seen in game. CMF redefines `society_panel` (§7.4), so with CMF enabled one side's version is dropped.
> - **Nuclear Weapons as a Military tab** (`gui/panel_military.gui`, the fourth slot; 2026-09-30, the first of phase 2). Not yet seen in game. The Military panel was already a full-file override, so no new vanilla file is replaced. The first tab to draw an entry's goal bar (`te_je_goal_bar`). What the next tabs need: §5.1.
> - **Covert Warfare as a Military tab** (`gui/panel_military.gui`, the fifth slot; 2026-09-30, phase 2). Not yet seen in game. Five tabs fill `tab_buttons`, so no six-slot strip. The entry's three composers and nothing from `te_system_tab_widgets.gui`: no goal bar, scripted bars or status text, and only AI buttons. Like every system tab, neither Military tab carries an icon (style guide rule 9).
> - **Global Warming as a Market tab** (`gui/market_panel.gui`, the fifth slot, "Climate"; 2026-09-30). Not yet seen in game. The Market panel was already a full-file override. Vanilla fills four of `tab_buttons`' five slots and this tab and the next need six, so the strip is `te_tab_buttons_six`, as in Diplomacy. The tab shows on every market the panel opens. On another market (the owner, 2026-09-30) the market's parts show that market: the overview's market cells and the Mitigation Policies read the market's leader as a `Country` datacontext, `MarketPanel.GetMarket.GetOwner`, under a gate that asks the leader's entry is running, with every Adopt and Repeal greyed on `Country.IsLocalPlayer`. The first two builds read the leader's journal entry instead, through `Country.GetJournalEntry`, the country form of §3.2: after the const `Market.GetOwner` it failed at load and crashed the game when the panel switched market, and through `Market.AccessMarketCapital.AccessOwner` it loaded cleanly and logged nothing but silently kept the player's entry, so the other market showed the player's figures (play-tests 2026-09-30; GUI guide gotcha #35). The world's parts stay the player's: the temperature, Top Emitters (#590; its rows set their own `State` datacontext and its list tooltips take a state root), History and How Global Warming Works. The journal is unchanged: the market parts read `Country` from a block, `gw_market_country`, whose default is the entry's own country; only the tab overrides it. The entry mounts the bars-on-top marker, so no goal bar. No tab icon, as vanilla's tabs have none (the owner, 2026-09-30).
> - **The Strategic Reserve as a Market tab** (`gui/market_panel.gui`, the sixth slot, "Reserve"; 2026-09-30). Not yet seen in game. The system has no game rule, so the tab is on the strip from Logistics, when the greyed entry first shows in the journal. It shows only while the panel shows the player's own market (vanilla's `IsSame( GetPlayer.GetCapital.GetMarket )`, led or joined), because the reserve buys and sells there and every Market tab describes the market in the header. If the panel opens another market with Reserve still selected, the tab stays marked and a note links to the player's market (`OpenMarketPanelTab`). No tab icon.
> - **The Timeline Extended window: Space Race, Colonial Empire and Grand Monuments** (`gui/te_systems_window.gui`, 2026-09-30, phase 2). Not yet seen in game. The mod's own window (§9, item 3), a scripted widget that replaces no vanilla file: a small sidebar button under Map List opens a `default_block_window` with three tabs, Space Race, Colonial Empire and Grand Monuments, each greyed until its entry runs. The tabs carry no icon, as vanilla's don't (owner, 2026-09-30). Space Race has one gated block per `je_space_race_*` entry the player holds active (§5), so each milestone's journal root bodies became types. The open state is CMF's `com_open_window` key (§7.5, item 3). What was chosen: §3.1, §3.5 and §3.6. Since 2026-10-17 the window opens on a Nation tab, always open (`gui/te_nation_tab.gui`), and its five tabs, Nation, Space Race, Grand Monuments, Colonial Empire and Seabed, share one strip, as vanilla's Diplomacy panel holds five (before that, a second strip held the Seabed, then the Colonial Empire and the Seabed, until the owner asked for one). Since 2026-11-02 the strip, the selection templates and the tabs' mounts are generated from one registry (`scripts/generators/gen_te_systems_window.py`; spec `docs/superpowers/specs/2026-11-02-te-window-wide-mode-design.md`), and each tab's content is a body type on a shared frame. A Full Screen / Side Panel toggle switches the window between this frame and a copy of vanilla's full-screen frame (`te_systems_window_wide`). The window also shows the ten system tabs that live in vanilla panels, on two more strips of five (Budget's and Market's, then Population's, Society's, Diplomacy's and Military's); each host's tab and the window's mount one body type, so the two can't drift (2026-11-02).
> - **The UN as a Diplomacy tab** (`gui/diplomatic_overview.gui`; `journal_entry_systems.md` § Chamber Widget). Vanilla's five tabs fill `tab_buttons`, so the strip is `te_tab_buttons_six`, a copy with a sixth slot; the only vanilla line changed is that type name. Unlike the other two, the tab draws the entry's scripted buttons (founding, joining and leaving exist only there) and its status description. Seen in game 2026-09-28: six tabs fit. Then round 1 of a visual pass of the UN's panels, in both hosts (`docs/superpowers/archive/specs/2026-09-28-un-gui-pass-design.md`).
>
> Each claim carries a marker. **[verified]**: read in shipping vanilla or mod code. **[precedent]**: a shipping mod or vanilla does it. **[untested]**: plausible, needs an in-game check (§8).

## 1. The question

Most systems are played through their journal entry: widgets under `gui/journal_entry_widgets/` plus scripted buttons. The idea is to give each one a full GUI instead:
- a tab in a vanilla window (Banking in Budget, the UN in Diplomacy, Cultural Hegemony in Society);
- or a new window opened from a new sidebar button.

How possible is that, how hard, and what would it take?

## 2. Short answer

It is possible. It costs much less than a rewrite, because the existing widgets can be shown outside the journal unchanged (§3.2–3.3).
- **The mod's own windows are on solid ground.** They need no vanilla file replaced.
- **Tabs inside vanilla windows work.** Custom tab names are confirmed in game (§3.4). Each host window is another full-file replacement to merge every patch.
- **The journal entry stays** as the state carrier: completion, outliner pin, notifications, and the scripted buttons the AI presses. The window is a second view of the same entry, and no script moves.

## 3. Building blocks

### 3.1 New windows: scripted widgets [precedent]

Vanilla ships `game/gui/scripted_widgets/scripted_widgets.md`. Each line of a `.txt` in `gui/scripted_widgets/` has the form `gui/file.gui = widget_name` and creates that widget at startup. All such files load, so each mod ships its own. Three installed Workshop mods use it. The first two replace no vanilla `.gui` at all:
- **Historical Record** (`3772525185`): a small `sidepanel_button_small` pinned at `parentanchor = top|left position = { 74 93 }` beside the sidebar, and a 980×830 window.
- **Statistics** (`3429587193`): a movable launcher button and a window whose metric selector is a `GetVariableSystem` value (`statistics_selected_metric`).
- **Demography** (`3759720467`): two windows, opened from CMF's sidebar (§7). It also replaces two vanilla panels (§7.1).

Scripted widgets exist from the main menu on, so a window's root must be gated. Historical Record and Demography both use `visible = "[GetMetaPlayer.GetPlayedOrObservedCountry.IsValid]"`, which also hides them in observer mode.

**Built (2026-09-30):** `gui/scripted_widgets/te_systems_window.txt` registers two roots of `gui/te_systems_window.gui`, the launcher and the window. Both roots add `Not( GetMetaPlayer.IsObserver )` to that gate, as the Banking top bar does, because `GetPlayer` is empty for an observer and every gate below reads it. The deploy script syncs `gui/` whole, and no CI check or audit reads a `.txt` under `gui/`.

### 3.2 A journal entry as the data source, outside the journal [verified]

`GetPlayerJournalEntry( Arg0 )` is a global promote returning `JournalEntry` (`data_types_uncategorized.txt`, 1.14 digest); `Country.GetJournalEntry( Arg0 )` is the country form, but it did not work in game for another country (Climate tab, 2026-09-30; GUI guide gotcha #35): read another country's data through a `Country` datacontext. Vanilla uses the global with a literal key at `game/gui/states_panel.gui:1059`:

```
datacontext = "[GetPlayerJournalEntry('je_meiji_restoration')]"
```

Under that datacontext every `JournalEntry.*` expression works, so the widgets need no rewrite:
- they read nothing but `JournalEntry` and objects reached from it: 1,711 `JournalEntry.GetCountry`, 38 `JournalEntry.IsActive`, and the bar calls;
- their loc adds 885 more `JournalEntry.GetCountry`.

The one exception is already handled. A loc string shown as the `tooltip` of a `datamodel` item gets a fresh context holding only the item, with no `JournalEntry`, in the journal just as in a window (gotcha #24 in the GUI guide). The history-chart tooltips were moved off `JournalEntry` for that reason, and `test_history_chart_tooltip_context.py` guards them.

The `JournalEntry` object also exposes `GetScriptedButtons`, `GetScriptedProgressBars`, `GetStatusDesc`, `GetCurrentBarProgress` and `IsActive`. Vanilla's `scripted_journal_entry_button` type (`game/gui/journal_entry.gui:988`) is global. So a window can draw the entry's own scripted buttons (78 in banking) and bars **without converting them to scripted GUIs**.

**Guard it.** Vanilla shows the Meiji block only after a scripted GUI's `is_shown` passes `owner ?= { has_journal_entry = je_meiji_restoration }` (`journal_entry_sguis.txt:110`). Do the same, with the game rule in the same test, and put the datacontext on a *child* of the gated widget, never on the window root. What `GetPlayerJournalEntry` returns for an entry the player lacks, or holds inactive, is **[untested]**.

### 3.3 One layout, two hosts [precedent, in-repo]

A JE widget file is a `types` block plus top-level named widgets, which the entry attaches with `widget = { gui = … name = … container = … }`. `space_race_widget.gui` already splits them.
- *The wrappers.* Its top-level `flowcontainer`s are named wrappers (after the style guide pass: an overview and a live-sections root per milestone and one shared reference root, nearly all `blockoverride`s) around the shared composer types `te_sr_overview_milestone` and `te_sr_status_sections`.
- *Why the shared types still work.* They read `JournalEntry` themselves (18 references), because a type takes the datacontext of the place it is instanced. Under a `GetPlayerJournalEntry` datacontext in a window, the same types would work unchanged. Doing that to every widget lets the journal entry and a window instance the same body. Types are global across `.gui` files; `te_history_chart.gui` and `te_state_panel_widgets.gui` are already used from other files.

Width: every vanilla side panel is `@panel_width = 540`. The widgets are built at 520 (`@panel_width_minus_20`), so they fit any host without relayout.

### 3.4 Tabs inside vanilla windows [verified in game]

**Confirmed 2026-09-28** by the Banking prototype (`gui/budget_panel.gui`): `SelectTab('te_banking')` selects and holds a tab name vanilla does not define. The sidebar button's cycle (below) does not list it, so pressing Budget never lands on it. Adding it to the cycle means replacing `information_panel_bar.gui` (§3.5). The paragraph below is the reasoning from before the test.


Tabs are plain strings. The tab buttons call `InformationPanel.SelectTab('states')` and gate content on `InformationPanel.IsTabSelected('states')`. The sidebar opens panels with a tab cycle, `InformationPanelBar.OpenPanelCycleTabs('budget', 'default|states|assets')`, and `OpenPanelTab( panel, tab )` opens one tab directly. That points to `SelectTab('te_banking')` just working. There is one data point, but it doesn't settle this: an earlier Demography version shipped a fifth Society tab (§7.1), but its file is gone, so whether it used a new tab name is unknown. No mod installed today uses a tab name vanilla does not define: not this mod, not CMF, not Demography v14. **Fallback that certainly works:** the new tab button sets a `GetVariableSystem` flag, vanilla's tab contents are gated on its absence, and vanilla's tab buttons clear it.

| Host | File (vanilla lines) | Tabs today | Room |
|---|---|---|---|
| Budget | `budget_panel.gui` (2,112) | 3 | yes |
| Society | `culture_panel.gui` (1,875), type `society_panel` | 4 | yes; a fifth has shipped before (§7.1) |
| Diplomacy | `diplomatic_overview.gui` (1,827) | 5 | none in `tab_buttons`, which has five slots; the UN prototype uses a six-slot copy |
| Military | `panel_military.gui` | 3 | yes; the Nuclear tab takes the fourth slot and the Covert tab the fifth, which fills `tab_buttons`; the Air War tab (2026-12-29) is a sixth, on `te_tab_buttons_six` |
| Market | `market_panel.gui` | 4 | one slot in `tab_buttons`; Climate and Reserve use the six-slot copy |

Before the prototypes (header), this mod replaced none of the three; it now replaces all three. It already replaced the Military panel before its Nuclear tab, and the Market panel before its Climate and Reserve tabs. Each one added is another file to merge every patch (the 3-way merge in `docs/guides/gui_modding_guide.md`). It also collides with any other mod that replaces it (§7.4): Demography replaces `budget_panel.gui`, and CMF redefines `society_panel`.

### 3.5 A sidebar button

The sidebar (`information_panel_bar.gui`, 790 lines, instanced at `ingame_hud.gui:272`) sits at `position = { 0 200 }` and places each button at a hard-coded offset: politics 0, …, companies 520, map list 580. Three ways to add one:

| Way | Vanilla files replaced | Notes |
|---|---|---|
| Replace `information_panel_bar.gui` and add `@te_position = 620` | 1 (790 lines) | Native look, hover label, hides with the sidebar. Collides with CMF, which redefines the `information_panel_bar` type |
| A scripted-widget button pinned below Map List | 0 | Historical Record's shape. It does not get the sidebar's `_hide` animation, and its hover label is a copy of the bar's that slides out on its own button only (§3.5). `using = hud_visibility` (a `topbar.gui` template) hides it on the pause and game-over screens |
| Register with CMF's sidebar registry | 0, but needs CMF | §7.2 |

**Built (2026-09-30): the second way.** The owner supplied vanilla's `information_panel_bar.gui`: the small buttons are 42 × 40 on a 40 px pitch, the bar's button flowcontainer has a 5 px top margin, and Map List is at +580, so the next slot is at `{ 0 825 }` on screen. The launcher sits there, built as vanilla builds Map List (`sidepanel_button_small` inside `selected_sidepanel_animation_small`, lit while the window is open, under `sidebar_tooltip_area_small`), behind `hud_visibility`, and shows while any of the three systems' rules is on. The sidebar's wooden skin ends about 28 px below Map List, so the button hangs a little past it. Its hover label is a copy of the bar's: a dark strip and vanilla's `sidebar_label_button_small` / `sidebar_label_text_small`, slid out by `PdxGuiInterruptThenTriggerAllAnimations('hide_sidebar_labels','show_sidebar_labels')` on the launcher's own flowcontainer (`onmousehierarchyenter`, and the reverse on leave). So it slides out on hovering its own button. Whether that call also reaches the sidebar's widgets, which would slide out both together, is **[untested]**; the strip has no `start_sound` in case it does, so the sidebar's does not play twice. With CMF enabled, its custom column is in the same place (§7.5, item 4 would hide this button then).

### 3.6 Behaving like a vanilla panel [precedent]

A scripted-widget window is not in the engine's panel stack, so by default Budget opening does not close it, and it does not close Budget. Demography and CMF show the fix:
- Build the window from vanilla's `default_block_window` type (`game/gui/block_windows.gui:317`): native header, back and close buttons, a scroll area.
- Wrap it in a full-size widget whose `vbox` has `margin_top = 85`, so it sits where vanilla panels do (`demography_cmf_panel.gui`).
- In the window's `blockoverride "animation_state_block"`, the `_show` state runs `on_start = "[InformationPanelBar.ClosePanel]"` and `on_start = "[MapListPanelManager.CloseCurrentPanel]"`.
- A zero-size widget clears the window's flag when a vanilla panel or the ledger opens (CMF `com_gui_sidebar.gui:778-792`):

```
widget = { state = { trigger_when = "[InformationPanelBar.IsAnyPanelOpen]" on_finish = "[GetVariableSystem.Clear('com_open_window')]" } }
widget = { state = { trigger_when = "[MapListPanelManager.IsVisible]"      on_finish = "[GetVariableSystem.Clear('com_open_window')]" } }
```

`shortcut = "close_window"` on the close button gives Escape (68 vanilla uses). The journal entry can link to its window with `GetVariableSystem.Set(…)` or `InformationPanelBar.OpenPanelTab(…)`, and the window back to its entry with `InformationPanelBar.OpenJournalEntryPanel(JournalEntry.AccessSelf)` (vanilla `journal.gui:348`).

**Built (2026-09-30), with two changes to the recipe above.** The window's open state gates the registered root, as it must for §8 test 3, and each tab's content is up only while its tab is shown. So the `_show` that closes vanilla's panels is the root's own: a `_show` on the `default_block_window` inside would depend on the state reaching a child whose own visibility never changes. The two clearing widgets sit in the launcher's root, which is up whenever the window can be, so each fires when a panel opens and never on the window's first frame. Vanilla's `block_windows.gui` confirms that `default_block_window`'s close button carries `shortcut = "close_window"` outside its `header_close_button` block, so overriding that block keeps Escape. The back button, the `entire_back_button` block, is emptied. The value is CMF's `com_open_window` = `te_systems_window`; the chosen tab is `te_systems_window_tab`.

## 4. Options, cheapest first

| | What | Vanilla files replaced | Confidence |
|---|---|---|---|
| 0 | A button that opens the journal entry itself (`OpenJournalEntryPanel`) | none or 1 (sidebar) | verified |
| 1 | The mod's own window, one per system or one "Timeline Extended" window with its own tabs, showing the existing widgets under a JE datacontext | none, or 1 (sidebar) | precedent throughout; §8 items 2–3 untested |
| 2 | A tab inside a vanilla window | 1 per host, 1,800–2,100 lines each | custom tab names confirmed in game (§3.4); compat cost §7.4 |
| 3 | A redesign for a wider or two-column layout | as 1 or 2 | new work, not relocation |

## 5. What an implementation needs

- **Per system:** move each top-level widget body into a `type` and leave a named wrapper for the journal entry (§3.3).
- **The window shell** (once): a scripted-widget registration, a `default_block_window` host, a close button with `shortcut = "close_window"`, a tab strip if several systems share it, and the panel-stack handling from §3.6.
- **Gating:**
  - the root on a played country;
  - each system on `has_journal_entry` and its game rule, through a scope-free `is_shown` scripted GUI (gotcha #22 in the GUI guide);
  - the JE datacontext only under that gate.
- **Space race:** `GetPlayerJournalEntry` takes a literal key, so its nine entries need nine gated blocks.
- **The journal entry:** a shorter body and an "open the panel" button, or keep the widgets in both places.
- **Player guide:** this is a player-facing change, so update the chapters, screenshots and PDF.

### 5.1 Adding a tab: the checklist (from the Nuclear pilot, 2026-09-30)

Each later tab is a copy of the Nuclear one (`gui/panel_military.gui`, the two `### MOD: Nuclear tab` blocks). What it took:

- **Gates**, in `common/scripted_guis/te_system_tab_sguis.txt`: `te_<host>_<system>_tab_sgui` (the rule and `has_journal_entry`) and `te_<host>_<system>_tab_unlock_sgui` (`is_shown` the rule; `is_valid` the entry's own unlock test). If that test is an `OR`, or reads through one, wrap it in one `custom_tooltip` in a trigger of its own (`nuclear_program_entry_unlocked` wraps the entry's `possible`), and add that trigger to `UNLOCK_TRIGGERS` in `test_un_layout.py`.
- **The tab button:** six blockoverrides on a free slot of the host's strip (`*_button`, `_tooltip`, `_click` with `enabled` on the gate, `_visibility` and `_visibility_checked` both testing the unlock gate, `_selected`), and no icon (style guide).
- **The content:** a header outside the gate; the gate on a parent; the `GetPlayerJournalEntry('<key>')` datacontext on a child with `minimumsize = { 520 -1 }` and `parentanchor = hcenter`. In it, the types the journal roots wrap, in the entry's order, then Open Journal Entry.
- **What the journal draws that no composer does:** the goal bar of an entry with `progressbar = yes` and no bars-on-top marker (`te_je_goal_bar`; only Nuclear so far), scripted bars (`te_je_scripted_bars`, drawn by Banking's overview), the status description (`te_je_status_desc`; drawn only by the UN tab: Banking and Hegemony leave it to the journal, and Nuclear's is empty while the entry is active), and human scripted buttons (`te_je_scripted_buttons`). Every scripted button of the six systems still without a tab is the AI's (`is_ai = yes`), so none needs the grid.
- **Buttons and steppers need nothing more.** The panels' scripted GUIs take `JournalEntry.GetCountry.MakeScope` as their root, and that resolves to the player under the tab's datacontext as it does in the journal.
- **Loc:** the tab name, its tooltip, the tooltip for a greyed tab whose conditions are met (`te_system_tab_met_tt`: `IsValidTooltip` renders nothing when `is_valid` passes, so the tooltip asks `IsValid` first), the locked tooltip (ending `It opens once:\n`, which `check_gui_lint.py` warns about, as for every tab), the Open Journal Entry tooltip, and the unlock line.
- **Tests:** the tab block composes the roots' types in order and ends with the link, the gate sits above the datacontext, the button is greyed on the gate (`MilitaryTabTest` in `test_nuclear_layout.py`).
- **Docs:** the widget table in `gui_modding_guide.md`, the system's "Second host" line in `journal_entry_systems.md`, this file's header, and the player guide's chapter plus the PDF.
- **Per system:** Space Race is nine entries in one file (`je_space_race.txt`), so nine gated blocks. Global Warming, Space Race and the Colonial Empire mount the bars-on-top marker and draw their own progress, so they need no goal bar.
- **A panel that also shows others' objects** (the Market tabs): a tab that belongs to the player's own market tests the panel's market on its clickable half only. A tab that shows the other object's side (Climate on another market) reads that country as a `Country` datacontext, never its journal entry (gotcha #35), gated on the country; the shared types read `Country` in the parts that change hands, from a block whose default is `JournalEntry.GetCountry`, so the journal stays as it was; and every control greys on `Country.IsLocalPlayer`, with a script-side `is_player` in the handlers' effects (`gui_modding_guide.md` gotcha #31).

## 6. Size of each system

Widget lines, the entry's scripted buttons, and the number of top-level widgets attached. With reuse (§3.3), work grows with the third column, not the first.

| System | Widget lines | JE buttons | Top-level widgets | Natural host (owner's call) |
|---|---|---|---|---|
| Banking | 4,011 | 78 | 4 | Budget |
| United Nations | 3,369 | 25 | 2 | Diplomacy (crowded) or own window |
| Nuclear | 1,946 | 2 | 4 | Military (tab, 2026-09-30) |
| Cultural Hegemony | 1,434 | 10 | 3 | Society |
| Strategic Reserve | 1,165 | 2 | 1 | Market (tab, 2026-09-30) |
| Space Race | 1,061 | 32 over 9 entries | 9 | own window (the Timeline Extended window's Space Race tab, 2026-09-30) |
| Global Warming | 819 | 16 | 3 | Market (tab, 2026-09-30) |
| Covert Warfare | 694 | 2 | 3 | Military (tab, 2026-09-30) |
| Colonial Empire | 680 | 9 | 2 | own window (the Timeline Extended window's Colonial Empire tab, 2026-09-30) |
| Grand Monuments | 293 | 0 | 2 | own window (the Timeline Extended window's Grand Monuments tab, 2026-09-30) |

The first system carries most of the cost (the shell, gating and button). Each later one is mostly a wrapper, a tab and loc.

## 7. The Community Mod Framework and Demography

### 7.1 What Demography does

**An earlier version had a fifth "Demographics" tab in the Society panel; v14 does not.**
- *The earlier tab.* A screenshot of that version shows the tab next to Statuses, Cultures, Religions and Classes, with the section heading "Country Demographics (all owned states)". It was a `culture_panel.gui` replacement, and the header comment of `demo_country_panel.gui` still describes it.
- *What v14 ships instead.* No `culture_panel.gui`. The tab's loc key `DEMO_C_PANEL_TAB` ("Demographics") still ships, but no `.gui` references it. `DEMO_C_PANEL_HEADER`, the screenshot's heading, is now the title of a `default_block_window` in a scripted widget (`demography_cmf_panel.gui`), opened from CMF's sidebar (§7.2).
- *What that proves.* A mod-added Society tab has worked in-game, and five tabs fit that row. The old file is gone, so it is unknown whether the tab used a new tab name or one vanilla already defines. The latter would be something like `old_default`, which `culture_panel.gui` gates a dead block on.
- The same author later moved the country view to a sidebar window. The reason is not documented.
- Its per-state view is inside a full replacement of `states_panel.gui` (4,874 lines; `demo_demographics_panel` at line 2877).
- Its pension, child-benefit and retirement-age controls are inside a full replacement of `budget_panel.gui` (2,610 lines).

### 7.2 What CMF offers for this

CMF describes itself as a framework for mod inter-operability (GitHub `Victoria-3-Modding-Co-op/Community-Mod-Framework`, wiki "Custom Sidebar Buttons" and "UI Extensions").

**A sidebar registry.**
- *Registering:* CMF redefines the `information_panel_bar` type to add a `custom_sidebar` column below Map List (`com_gui_sidebar.gui`). A mod registers a button by adding `flag:<name>` to the global variable list `custom_button_list_flag`, or the country list of the same name. Demography does it in `common/history/global/`.
- *Defining:* the button's icon and label come from a never-used ideology `<name>` (`show_in_list = no`, `character_ideology = no`), its loc keys `<name>` / `<name>_desc` / `<name>_tooltip`, and a scripted GUI `<name>` for `is_shown` / `is_valid` / `effect`.
- *Clicking:* sets `GetVariableSystem('com_open_window', '<name>')`. The mod's window shows on `HasValue('com_open_window', '<name>')`, and CMF clears the value when a vanilla panel or the ledger opens (§3.6).

**Other pieces that apply here:**
- **A full-screen flag.** `com_fullscreen` hides vanilla's HUD while a full-screen custom window is open.
- **JE extras.** Journal-entry widget injects, styled progress bars, and per-entry variables that hide parts of the journal panel (`com_hide_status_desc`, …).
- **A detection trigger.** `zz_com_detection_trigger.txt` holds `REPLACE_OR_CREATE:community_framework_is_active = { always = yes }`, so a mod can ship its own `always = no` and branch on it.

### 7.3 How CMF changes vanilla

Two techniques:
- **Whole-file replacement:** `eventwindow.gui`, `error_deer.gui`, the 11 vanilla `common/parties/*.txt` files, and three `common/war_goal_types` files. It also applies `REPLACE_OR_CREATE:` to ten vanilla laws.
- **Redefining 29 vanilla GUI types from differently named files.** Examples: `00_MPM_production_methods.gui`, `com_gui_journal_entry.gui`, `com_gui_sidebar.gui`, `com_gui_society_panel.gui`. It replaces one type, not the file.

CMF's contributing guide asks files to be named by whether they must overwrite or be overwritten (`00_`/`com_` vs `ycom_`/`zz_`). Which of two definitions of one GUI type wins is **[untested]**, and two readings fit CMF's naming:
- *First-loaded wins*, with files interleaved alphabetically across vanilla and mods: `com_gui_sidebar.gui` sorts before `information_panel_bar.gui`.
- *Mod files load after vanilla and the last definition wins.*

This mod has since redefined vanilla types from `00_te_*` files (`gui_modding_guide.md` gotcha #30): the mod's `00_` file was read before vanilla's, and its definition won, seen in game for the Information tab (2026-10-18) and the alerts' `alert_icon` (2026-11-30, with no `gui.log` line for it). Between two mods it is still untested.

### 7.4 Collisions with this mod today (with or without adopting CMF)

- **Demography + this mod:** both replace `states_panel.gui` in full. The playset order keeps one and drops the other: the mod's tourism card and state tiles, or Demography's state view. A Banking tab in `budget_panel.gui` (§3.4) would add a second such collision.
- **CMF + this mod:** 11 GUI types are customized by both:
  - `condensed_building_information`, `condensed_building_information_pms` (`building_details_panel.gui`);
  - `building_browser_building_item`, `building_browser_building_type_item` (`building_browser_panel.gui`);
  - `buildings_production_method_item`, `old_buildings_production_method_item` (`production_methods.gui`);
  - `goods_state_panel_input_output_item` (`goods_state_panel.gui`);
  - `journal_entry_panel` (`journal_entry.gui`);
  - `mobilization_widget` (`panel_military.gui`);
  - `state_panel_buildings_content`, `state_panel_buildings_fixed_bottom` (`states_panel_buildings.gui`).

  Whichever reading of §7.3 holds, one side's changes to each type are dropped without a log line. If CMF's win, this mod loses among others its one-line `journal_entry_panel` change, so the banking bars would draw twice. CMF also redefines `society_panel` and `information_panel_bar`, the exact types a Society tab or a sidebar button would change.
- **Any mod that replaces `topbar.gui`:** since the Banking top-bar readings (2026-09-30), this mod replaces vanilla's `topbar.gui` in full, to put the Banking phase after MONEY. Top bars are a common target for UI mods, and the playset order keeps one file. If the other mod's wins, the phase icon is gone and nothing else of this mod's breaks; if this mod's wins, the other mod's top bar changes are dropped. The mod's changes are two lines, `te_banking_topbar_readings = {}` and the bar's declared width (765 in place of 705, so the alerts beside the bar move right: `gui_modding_guide.md` gotcha #34), so a compatibility patch is those two lines in the other mod's copy. CMF does not replace the file; whether `topbar` is among its 29 redefined types (§7.3) was not checked.
- **The top-bar alerts' clicks (#2179):** the mod redefines vanilla's `alert_icon` (`00_te_alert_clicks.gui`, four lines and a marked block) to lay buttons over its own alerts' pictures, so a Private Actors alert opens the mod's window. CMF redefines the whole `topfrontend` type (`00_com_topfrontend.gui`, to set `com_alert_action` on a click) but instances `alert_icon` unchanged, so the two don't collide, and the same holds under any mod that replaces `topfrontend.gui` and keeps the item's three `alert_icon` instances. Replacing `topfrontend.gui` in full, or redefining `topfrontend`, would have collided with CMF. Seen working in game without CMF on 2026-11-30; not seen in a CMF game.
- **CMF + this mod, script:** CMF's `REPLACE_OR_CREATE:` covers ten vanilla laws. This mod `INJECT:`s into eight of them (all but `law_no_schools` and `law_private_schools`), from five files. Tracked in #557. Directives don't apply in plain file order: every `*_OR_CREATE` applies before any INJECT, even when vanilla defines the key (`scripting_best_practices.md` § Load Order (probed 2026-10-26), facts 7–8, read in game for #1185). So all five files' INJECTs land on CMF's bodies, `colonial_empire_law_injections.txt` included, though it sorts before `com_*`. `GET /external-mod-overlap` reports `both_merge` for all eight laws. The tool says so from probed rules, but nobody has read it in a CMF game. **[untested in play]**

### 7.5 Should this mod use CMF?

**Not as a hard dependency.**
- Every player would need CMF, which changes parties, movements, laws and many of the panels this mod also changes.
- CMF is labelled `[1.13]` (`supported_game_version: 1.13.*`) against game 1.14.4. It is actively maintained (repo pushed 2026-09-28), but a dependency ties this mod's releases to its patch cadence.
- The mod state server and the audits would not see CMF's scripted GUIs or ideologies.

**Optional integration is possible and cheap:**
1. Ship `community_framework_is_active = { always = no }`. CMF's `REPLACE_OR_CREATE` overrides it when CMF is present.
2. Register a CMF button as in §7.2. Do it from `on_game_started`, guarded by `is_target_in_global_variable_list`, because `history/global` only runs on a new game. Without CMF, the list and the unused ideology do nothing. The ideology needs excluding from the ideology generator and audits.
3. Key the mod's windows on CMF's own `com_open_window` value. It is a client-side string, so this needs no dependency, and with CMF present the windows close along with every other CMF window.
4. Show the mod's own fallback button only when `community_framework_is_active` is false, through an `is_shown`-only scripted GUI.

Regardless of adoption, §7.4 is worth fixing or documenting for players who run CMF-based mods: a compatibility note, or a CMF-aware copy of the 11 types.

## 8. In-game tests before building

Each fits in one throwaway test file and one launch.

0. **CMF and this mod together:** which of the 11 shared types win (§7.4)? Check the banking entry's bars (drawn once or twice), the production-method rows and the building details; grep `debug.log` for GUI type messages. The same launch answers §7.3.
1. ~~**`InformationPanel.SelectTab('te_test')`** in a copy of `budget_panel.gui`: does the tab select and stay selected?~~ Yes (Banking prototype, 2026-09-28).
2. **`GetPlayerJournalEntry('je_x')`** for an entry the player lacks, and for one inactive with `is_shown_when_inactive`: is it null, is it the entry, and what is logged? (For an active entry it works: Banking prototype, 2026-09-28.)
3. **A hidden scripted widget:** does `visible = no` on the window root stop its children from updating? A JE widget exists only while the journal is open; a scripted widget exists all session. If a hidden 3,000-line body keeps updating, it floods the log like gotcha #14 in the GUI guide, for the whole session.
4. **Law directive order with CMF:** is `country_colonial_stability_drift_add` from `law_autocracy` in the modifier breakdown when CMF is enabled?

## 9. Recommendation

1. Run §8.
2. If custom tabs work, pilot Banking as a Budget tab. It is the headline case and exercises every piece. Note the Demography collision on `budget_panel.gui`.
3. Put systems with no natural vanilla home (space race, colonial, monuments) in one mod window with its own tabs, not a sidebar button each. Nuclear and Covert Warfare went to the Military panel, and Global Warming and the Strategic Reserve to the Market panel (owner, 2026-09-30). The Space Race, the Colonial Empire and Grand Monuments share that window, the Timeline Extended window (`gui/te_systems_window.gui`, 2026-09-30).
4. Take CMF as an optional integration (§7.5), not a dependency.
