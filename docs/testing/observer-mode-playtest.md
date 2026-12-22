# The system tabs in observer mode: play-test list

An observer has no `GetPlayer`, so a tab button whose `visible` reads its scripted GUI gate through
`GuiScope.SetRoot( GetPlayer.MakeScope )` logs `untyped trigger [ Scoped object of type 'country' is not valid
(Country  (4294967295)) ]` every frame the panel draws. The Market panel's Climate and Reserve tabs were fixed after
the observer session of 2026-10-25; on 2026-11-02 the same guard, `Not( GetMetaPlayer.IsObserver )` first in an
`And`, went on every other vanilla panel's system tabs (`gui_modding_guide.md`, the gotcha starting "An observer has
no `GetPlayer`"). The change passed the offline gate only: `test_gui_observer_guard.py`, the GUI lint and the audits.
What only the game can show is below. In-game checks don't gate a merge (CLAUDE.md, "In-game checks"); work through
these the next time the game is up.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main` once merged).
- **Rules.** Leave every system's game rule on (Banking, Tax Code, Cultural Hegemony, Nuclear Weapons, Covert
  Warfare, United Nations, Demographics, Global Warming), so each tab would be on a player's strip.
- **Observe.** Load a save, note the current size of `error.log`, then type `observe` in the console.
- **Logs.** After the checks, search what `error.log` gained, then `debug.log`, for `untyped trigger` and
  `te_system_tab_sguis.txt`. The tab gates' `is_shown` lines are `:48` (Banking), `:98` (Tax Code), `:120` (Cultural
  Hegemony), `:144` (UN), `:169` (Nuclear), `:193` (Covert), `:223` (Climate), `:269` (Reserve) and `:295`
  (Demographics).

| # | Check | Expect | If it fails |
|---|---|---|---|
| 2 | **Budget's tax and tariff buttons** (guarded since 2026-12-22, #2429: before, the tax-level bar and the add-consumption-tax button logged about 900 lines a second for an observer). On the budget panel's first tab, hover the tax-level bar and the add-consumption-tax button. | No `te_tax_native_sguis.txt` line. | A line each frame: an `enabled` in `test_gui_observer_guard.py`'s native-control files lacks the guard. A line on hover only: a `tooltip`'s `Not( And( … ) )` form reads both sides. |
