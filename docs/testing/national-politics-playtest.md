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

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 1 | The Politics panel's fifth tab | "National Politics" after Institutions; clicking it shows the overview's two boxes and the Judiciary card in the left column, Cultural Friction in the right, centred under a header across the screen, with the "?" at its right. Overview, Government, Laws and Institutions still switch as before. | No fifth tab: vanilla's `tab_buttons` in this window may not take a fifth slot; put the tab's button in the strip's row as the Society panel's Hegemony tab does. Content off-centre: drop the flowcontainer's `parentanchor` or give it `layoutpolicy_horizontal = expanding`. |
| 2 | The third strip's sixth | "National Politics" after Covert Warfare, side panel and full screen, on two lines with no "...". "Demographics", first on that strip, whole, a little smaller than its neighbours. | "Demograph..." or a cut name: `fontsize_min = 10` didn't take inside vanilla's tab textbox; the owner's other option was a fourth strip of its own (the branch's first commit has it). |
| 3 | Judiciary | "Judicial Independence: 42 → 60 (+4 next year)", the bar's solid part to 42 and its pale part to 60, the ceiling's line, "Forced Laws" saying whether the courts can strike them down, and the courts' modifiers listed with their tooltips. Under Executive Tribunals: "cannot review". | Next year's change wrong at a ceiling within 4: `te_np_jud_next`'s clamp. |
| 4 | Cultural Friction | The figure of 3 with the bar and a line at 1 (hover names nativist unrest); Arrivals, Above Usual and Unsettled Newcomers as bars that add up to the figure before the standard of living (the figure's hover); the support rows match a state's Cultural Friction modifier hover (the friction part) after its yearly update. Red, not green, for a rise. | A support figure that differs from the state's: the mood is read live and the state's at its pulse; compare in January. |
| 5 | Friction states | With the rule off: one line saying so, and the overview box reads "Off". In a new game's first year: one line saying when the first figure comes, the box "Not yet". | |
| 6 | Another country | National Info, another country's National Politics tab: its own figures, and no "you" or "our" in any hover. | |
| 7 | The Nation tab | Governance has no Judicial Independence rows; the overview's Judiciary box remains, and its hover ends by pointing at the National Politics tab. | |
| 8 | An observer | Observe a game: the Politics panel shows no fifth tab, and `error.log` has no null-country lines from it. | |
| 9 | Regional Diversity | Under Private Actors, a country with four incorporated states or more (the United States in 1837): the card in the third column, full screen, and after Cultural Friction narrow; the overview's second row has a Diversity box ("Drag 12%" over 50, "Cohesion 32%" under it, and the figure). The figure matches the Private Actors tab's Regional Diversity card, and the three states named are the same. By Law: four bars, the law in force marked "(in force)", Unitary State and Traditional Vassalage equal, Federal half, Devolved about a third, each figure negative under 50. Effects: Bureaucracy and Movement Radicalism equal the Regional Diversity (or Regional Cohesion) modifier's lines in the list under them (hover it); Outlying States counts the states with Outlier Region; under Federal or Devolved, the relief row, and the give-back and member rows once a bloc cooperates halfway. With the rule off, one line; with three incorporated states, one line naming the count. `error.log` has no line naming `te_national_politics_tab.gui`. | A state's name blank: the `te_rb_dtop` line's `GetState` failed in this host; show the Private Actors card's line instead. Figures that differ from the modifier's: compare after the monthly refresh. |
