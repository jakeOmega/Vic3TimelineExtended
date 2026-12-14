# Culture Merge Carry-On Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Any country that qualifies can bring outstanding cultures into a complete culture merge, each converted in the sphere of the country that brought it in, with the merge's journal entry on offer to it.

**Architecture:** The generator `scripts/generators/gen_culture_merges.py` writes the per-merge triggers, effects, entries and loc; the hand-written helpers live in `common/scripted_effects/te_culture_merge_effects.txt`. A complete merge's late cultures get a sponsor (global `te_cm_by_<c>`, country `te_cm_brought_<m>_<c>`); everything that read "the starter" for a complete merge reads the culture's driver (sponsor, else starter).

**Tech Stack:** Paradox script (Victoria 3 1.15.3), Python 3.12 generator, unittest/pytest.

**Spec:** `docs/superpowers/archive/specs/2026-12-12-culture-merge-carry-on-design.md`

## Global Constraints

- Running merges (state 1) behave exactly as before.
- No new scripted effect beyond one shared helper (budget: 205 to spare).
- Player text: American English, cultures spliced (`$tajik$`), figures from script values, no digits; "constituent culture", never "part".
- Never hand-edit generated files: change the generator and rerun `gen_culture_merges.py`, then `organize_loc.py`.
- A culture joined before completion keeps no sponsor and stays the starter's.

## Review Focus

- A starter's entry concluded before this change, re-added by the net: it must not fire the gold outcome a second time.
- A continuer whose entry the old invalid outcome removed: the net must add it back, and the invalid outcome must not remove it again while it carries on.
- A sponsor that loses a civil war: the winner, holding `te_cm_brought_<m>_<c>`, keeps the culture.
- Two eligible countries in one census: only the first joins a culture; the second's `can_join` fails on `joined`.
- A complete merge whose starter is dead and no one carries on: no census walk at all (`census_wanted` false), as before.

---

### Task 1: The new triggers

**Files:** Modify `scripts/generators/gen_culture_merges.py` (`render_triggers`); Test `test_culture_merge_census.py` (new `CarryOnTriggersTest`).

**Produces:** `te_cmg_<m>_can_carry_on`, `te_cmg_<m>_outstanding`, `te_cmg_<m>_<c>_drives` (joinable cultures), `te_cmg_<m>_drives_any`, `te_cmg_<m>_carries_on`.

- [ ] Test: each merge's `can_carry_on` holds `is_candidate`'s lines but with `global_var:te_cm_state_<m> ?= 2` and without `core_left`; `carries_on` = state 2 and OR of `drives_any` and (`can_carry_on`, `outstanding`); `<c>_drives` reads `te_cm_by_<c>` behind `has_global_variable` and falls back to `is_starter`.
- [ ] Implement, regenerate, run the test file.

### Task 2: Sponsors, letting go, the switch's popup

**Files:** `common/scripted_effects/te_culture_merge_effects.txt` (`te_cm_join_part`, `te_cm_unjoin_part`, `te_cm_convert_part`, `te_cm_switch_part`, new `te_cm_release_part`); generator `te_cmg_release_lost_starters`; Test `test_culture_merge_switch.py`.

- [ ] Test: `te_cm_join_part` sets `te_cm_by_<c>` and `te_cm_brought_<m>_<c>` only under state 2; `te_cm_unjoin_part` removes both; the release runs `te_cm_release_part` per joinable culture for a complete merge in place of the unconditional unjoins; the switch's popup goes to the driver.
- [ ] Implement; `te_cm_convert_part` stops saving `te_cm_starter` itself (its caller saves the driver).

### Task 3: Census, join and the entry net

**Files:** generator (`census_wanted`, `te_cmg_census`, `_write_settle`); Test `test_culture_merge_census.py`, `test_culture_merge_entries.py`.

- [ ] Test: a complete merge's census runs every country that `carries_on`; `census_wanted` for state 2 needs no living starter but needs a country that can carry on or a joined culture; settle joins when `OR { AND { state 1, is_starter } can_carry_on }`; the net adds the entry to a country that carries on, and marks a starter with no record of a complete merge `te_cm_done_<m>` first.

### Task 4: Conversion, dominance, the tell

**Files:** generator (`te_cmg_yearly_country`, `te_cmg_dominance_all`, `_write_tell`); Test `test_culture_merge_switch.py`, `test_culture_merge_notices.py`.

- [ ] Test: state 2 converts per culture in its driver's sphere with the gates read on the driver; dominance runs for state 2 whatever the starter; the tell's `.3` skips the culture's driver.

### Task 5: The journal entry

**Files:** generator (`render_journal_entries`, `status_rows`, `optional_rows`, `entry_loc`); `localization/english/te_miscellaneous_l_english.yml` (`te_cm_tt_carries_on`); Test `test_culture_merge_entries.py`.

- [ ] Test: shown and possible take `carries_on`; the gold outcome has a hidden `NOT has_variable te_cm_done_<m>` and sets it; the invalid outcome's state-2 branch is `NOT carries_on` with `OR { NOT is_starter, has done }`, and `has_other_starter` alone no longer ends a carrier; new rows `carry_driving`, `carry_open`, optional `joined_other`; `ready_running` reads eligibility.

### Task 6: Docs, guide, gate

- [ ] `docs/systems/mod_systems/culture_merges.md` (system, variables, outcomes, census, conversion, switch, known limitations), `docs/testing/culture-merges-playtest.md` (the Persian case), `docs/player_guide/08-states.md` § When a culture switches, rebuild the PDF.
- [ ] `organize_loc.py`; `scripted_effect_budget.py`; targeted tests; `scripts/preflight.py --quick`; commit; PR.
