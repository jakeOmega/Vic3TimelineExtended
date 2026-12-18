# Rows that drifted out of their panels, and doubled flags: play-test list

The play-test of 2026-10-28 found controls running out of the UN panel, two flags beside every country name in several
tables, and the trade-partner legends running past their boxes, all from the GUI audit's follow-up (#1215). The fixes
passed the offline gate only: the layout tests (`test_un_widths.py`, `test_gui_flag_names.py`,
`test_grand_monuments_layout.py`, `test_tax_code_layout.py`, `test_cultural_hegemony_layout.py`,
`test_market_trade_partners.py`), the GUI lint and the audits. What only the game can show is below. In-game checks
don't gate a merge (CLAUDE.md, "In-game checks"); work through these the next time the game is up.

The cause, and the two cures, are `gui_modding_guide.md` gotchas #43 and #44.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main` once merged).
- **The UN.** `event te_debug_un.1` founds the UN and seats the great and major powers, and can have another member
  table a condemnation (`events/te_debug_un_events.txt`). Play a great power.
- **Watch it change with the panel open.** The drift showed when a button appeared after the panel was first drawn, so
  each check below changes the state while the panel stays open, then closes and reopens it.
