# Nation tab: play-test list

The Nation tab (spec `docs/superpowers/archive/specs/2026-10-17-national-modifiers-tab-design.md`) passed the offline gate
only: `test_nation_tab.py`, `test_te_systems_window.py`, the GUI lint and the audits. What only the game can show is
below, from the spec's § 8. In-game checks don't gate a merge (CLAUDE.md, "In-game checks"); work through these the
next time the game is up.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main` once merged).
- **Where to look.** The Timeline Extended window (the button under the sidebar's Map List) and the country panel's
  Information tab, for your own country and for an AI's.
- **A save with something to show.** A mid- or late-game country carries the most: agricultural diffusion, a space
  race milestone, a demographic measure, UN conventions, Construction Cost Scaling. To get a timed modifier, force a
  law through with Forceful Legislation.
- **Logs.** Read `debug.log` first, then `error.log`. Search both for `te_nation_generated.gui`,
  `00_te_country_panel_information.gui` and `te_nation_tab.gui`.

## GDP by Good (2026-12-02)

The section sums the state panel's GDP hover over a player's states (`docs/systems/mod_systems/state_and_nation_panels.md` § GDP by Good). Offline gate: `test_gdp_goods.py`, the GUI lint and the audits. Look at your own country a week or more into a game, side panel and full screen.

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 27 | The self-check | `debug.log` has `TE_SELF_CHECK OK gdp_goods_scope` once, a week into a new game or at the first monthly pulse of a loaded one, with a good and its value a week. **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z: `country=BEL good=artillery value=232.83 a week`; OK in all 11 runs that read it, 6 fixtures since 2026-12-11). | BROKEN: a goods scope doesn't keep in a variable, and the rows have no name or icon. Store the good as a tag on its container (`tags = { te_gdpg $GOOD$ }`) and read it in the row with `GetGoods(...)` from `ScriptContainer.GetTagsString`, or generate one row type a good. |
| 29 | Against the state hovers | A country of two or three states: each good's value is about the sum of that good's line in each state's GDP hover (the states panel, the GDP figure). Small gaps are expected (§ GDP by Good, "How close to the hover"). | Far apart for every good by one factor: the engine values a state's output at the market's price, or the base price; drop `te_gdpg_price_factor` from `te_gdpg_good`, or read the market's price instead. Far apart for one good: a building the hover leaves out (a trade center, for an imported good); note which. |
