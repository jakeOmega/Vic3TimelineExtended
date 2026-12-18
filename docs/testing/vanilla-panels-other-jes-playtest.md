# Additions to vanilla panels and the entries with no panel: play-test list

The 2026-10-27 GUI audit's slice VAN / JE (`docs/audits/gui_audit/vanilla_panels_other_jes.md`, issue #1212) passed the
offline gate only: `test_vanilla_panel_additions.py`, `test_tax_code_bypass.py`, the GUI lint and the audits. What
only the game can show is below. In-game checks don't gate a merge (CLAUDE.md, "In-game checks"); work through these
the next time the game is up.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main` once merged).
- **Where to look.** The state view's status tiles (a state of your own and one of another country's), the
  construction panel's Construction Market section, and the journal entries named in each row.
- **Logs.** Read `debug.log` first, then `error.log`. Search both for `states_panel.gui`, `construction_panel.gui`,
  `te_state_panel_widgets.gui`, `Failed to fetch variable` and the loc keys named below.

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 17 | The Corporate Empire (vanilla `je_zaibatsu`, `zz_te_zaibatsu_values.txt`) | As Japan with two or more zaibatsu, the 10% and 25% goal lines read "… of the Japanese building levels in farms, mines, industry, power and private infrastructure (currently N%)", and N is well above the zaibatsu's owned levels over every Japanese level. No `Invalid building group` for the script value in `error.log`. | N reads 100%: `te_zaibatsu_ownable_levels`' walk matched nothing and fell to its floor of 1, so `is_building_group` does not match a parent group in a walk; list the child groups instead. |
