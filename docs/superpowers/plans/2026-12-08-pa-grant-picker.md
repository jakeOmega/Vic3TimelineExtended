# The Grant Picker Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the Privileges and Liabilities card's text buttons with two rows of grant tiles, each opening a confirmation popup that shows what the grant does on granting, each year and as it ages, under the country's laws.

**Architecture:** `gen_private_actors.py` writes the tiles, the popup's per-grant sections, their figure strings and the "after" values from `PV_GRANTS` plus a display table (`PV_PICKER`) beside it; hand-written GUI types in `te_pa_widgets.gui` give the shapes, and the popup sits in `te_popups` on its own key over the Private Actors window.

**Tech Stack:** Paradox GUI and script, Python 3.11+ generator, pytest.

**Spec:** `docs/superpowers/specs/2026-12-08-pa-grant-picker-design.md` (and the privileges spec it builds on).

## Global Constraints

- Rows, values and buttons at 17, subheadings 20, tile captions 16 (`te_pa_fontsize_overview`); nothing ends in "...".
- Every `.gui`, `.txt` and loc `.yml` starts with one UTF-8 BOM; brace files use tabs.
- Never hand-edit a generated file: edit `private_actors_config.py` or `gen_private_actors.py` and rerun.
- Loc is American English, plain sentences (`tooltip_style_guide.md`); `#v N#!` for figures; run `organize_loc.py` after adding keys.
- A tooltip on a datamodel item sees only `ScriptContainer` and globals (`GetPlayer`), never `Country` (gotcha #24).
- Every control is the player's own (`te_own_country_only`) and hidden for an observer.

## Review Focus

- **A stale key:** the window closed by another route (a goto clears `te_popup`) leaves `te_pa_pv_pick` set; reopening must not show the popup. Every `Set('te_popup', 'pa_actor')` and every focus switch also clears `te_pa_pv_pick` (test: a GUI scan in `test_pa_privileges.py`).
- **Escape with the popup open** must close only the popup: the window's `popup_close` hides while the key exists (test: scan for the override).
- **An organization's row**: its grants live on the movement; the wrappers read `var:te_pa_r_firm`, which is the movement on an organization's row; a firm's grant tile never shows on an organization's page (test: each grid lists only its kind's grants).
- **Covert grants** stay hidden on another country's page (the tiles keep the line's covert test).
- **A grant added to `PV_GRANTS` without a `PV_PICKER` row** must fail a test, not ship a missing tile.

---

### Task 1: The display table and the "after" values

**Files:** Modify `scripts/generators/private_actors_config.py` (add `PvPick` and `PV_PICKER` after `PV_GRANTS`), `scripts/generators/gen_private_actors.py` (add `render_pv_picker_values`, called from `render_values`); test `test_pa_privileges.py`.

**Interfaces — produces:** actor-scope `te_pa_gen_pvp_e_p1`, `_e_p2`, `_b_p1`, `_b_p2`; the curve copies `te_pa_gen_pvp_bd_entr_p<n>`, `te_pa_gen_pvp_rest_p<n>`, `te_pa_gen_pvp_bgriev_p<n>`, `te_pa_gen_pvp_bmil_p<n>`; row-scope `te_pa_gen_pvr_<name>` for each of those and for `e`, `b`, `bd_entr`, `rest`, `bgriev`, `bmil` now; per grant `te_pa_gen_pvr_upk_<id>_<axis>`, `te_pa_gen_pvr_law_<id>`, `te_pa_gen_pvr_gfv_<id>` (0 when paid within ten years), `te_pa_gen_pvr_rvg_<id>`, `_rvf_<id>`, `_rva_<id>` (revocation now), and the same at fifteen years `te_pa_gen_pvr_rvg15_<id>` etc.

- [ ] Tests: `PickerTableTest.test_every_grant_has_one_pick` (ids of `PV_PICKER` == ids of `PV_GRANTS`, each once); `test_effect_rows_unique`; `CurveCopyTest.test_copies_follow_sources` (each copy's body equals its source's body with the input renamed, read from the generated file and the hand files).
- [ ] Implement; run `.venv/bin/python scripts/generators/gen_private_actors.py`; tests pass; commit.

### Task 2: The generated GUI and figure strings

**Files:** Modify `gen_private_actors.py` (`GUI_OUT = gui/te_pa_grants_generated.gui`, `render_pv_picker_gui`, `render_pv_picker_loc` into `LOC_OUT`); registry rows in `docs/auto_generated_files.md`, `scripts/nightly_audit_select.py`, `docs/guides/gui_modding_guide.md` (table + count).

**Interfaces — consumes:** Task 1's values; Task 3's types `te_pa_pv_tile`, `te_pa_pv_row`, `te_pa_pv_part_head`, `te_pa_pv_mode_column`, `te_pa_pv_act`. **Produces:** types `te_pa_pv_grid_firm`, `te_pa_pv_grid_org`, `te_pa_pv_popup_sections`.

- [ ] Tests: `PickerGuiTest.test_grid_has_each_kind_only`, `test_section_per_grant`, `test_buttons_use_existing_sguis`; the generator's `--check` is clean.
- [ ] Implement; regenerate; tests pass; commit.

### Task 3: The hand-written types, the popup and the card

**Files:** Modify `gui/te_pa_widgets.gui` (types; `te_pa_page_grants` and `te_pa_ma_page_grants` to the grid; the window's `popup_close` override; openers clear the key), `gui/te_popups.gui` (instance + header doc).

- [ ] Tests: `PickerGuiTest.test_openers_clear_pick`, `test_window_close_hides_under_pick`; `check_gui_lint.py` clean; `test_private_actors_window.py` passes.
- [ ] Implement; commit.

### Task 4: Text and concepts

**Files:** `localization/english/te_miscellaneous_l_english.yml` (labels, effect rows, tile hovers, popup head), `common/game_concepts/extra_concepts.txt` + loc (`concept_te_pa_pv_negotiated`, `concept_te_pa_pv_imposed`; the Liability concept links both).

- [ ] `check_gui_lint.py` reports no missing key; loc style lint clean; `organize_loc.py` run and its changes kept; commit.

### Task 5: Docs, icons list, guide, play-test items

**Files:** `docs/systems/mod_systems/private_actors.md` (§ Privileges and Liabilities: the picker), `docs/systems/private_actors_gui_icons.md` (placeholders), `docs/player_guide/03-economy.md` (and 07 if it names the buttons) + PDF, `docs/testing/private-actors-playtest.md`, the privileges spec's status line.

- [ ] `test_private_actors_icons.py` passes; guide rebuilt; commit.

### Task 6: Gate, in-game check, PR

- [ ] `timeout 600 .venv/bin/python scripts/preflight.py --quick`, then the full run; fix what fails.
- [ ] `game-qa`: `gui-show` of the grid and popup types; then a session on a copy with grants applied; screenshots.
- [ ] Independent review; PR into `main` with the "Player guide" line and the calls.
- [ ] Then (lower priority): paint the icons and wire the picks.
