# National Politics tab: play-test list

The National Politics tab (`gui/te_national_politics_tab.gui`, `gui/politics_panel.gui`;
`docs/systems/mod_systems/state_and_nation_panels.md` § National Politics Tab; spec
`docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md` § 2.4). It passed the offline gate
only: `test_national_politics_tab.py`, the window and National Info tests, the GUI lint and the GUI reference audit.
In-game checks don't gate a merge (CLAUDE.md, "In-game checks"); work through these the next time the game is up.

## How to run

- **A save:** any country a few years in (the friction card's figure needs a year of arrivals), with the Cultural
  Friction rule on. An immigrant country (the United States in the 1840s) shows every row; for the court rows, one
  under Constitutional Review that has forced a law through.
- **Where to look:** the Politics panel's fifth tab; the Timeline Extended window's third strip, side panel and full
  screen; another country's National Info.
