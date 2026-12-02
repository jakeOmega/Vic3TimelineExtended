# Nuclear Crisis Backers Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let an armed third power back the issuer's side of a running nuclear crisis, raising the target's yield pressure and staking credibility, from a World Crises row button (players) and hidden journal buttons (AI).

**Architecture:** The record lives on the backer only (`nd_backing`, `nd_backing_id`); the issuer keeps no list, and whoever needs the backers walks `every_country` with `nd_backs_crisis_of`. A new yield-pressure part, `nd_yp_backers`, is stored with the others by `nd_crisis_refresh_figures`. Every entry point (panel scripted GUI, AI scripted buttons, the proliferation alert's option) calls the same two effects, `nd_crisis_back` and `nd_crisis_unback`. The crisis's weekly tick lapses invalid backers, and `nd_crisis_close` settles them.

**Tech Stack:** Paradox script (`common/`, `events/`), `.gui`, loc YAML; Python `unittest` text tests.

**Spec:** `docs/superpowers/specs/2026-12-01-nuclear-crisis-backers-design.md` (read it first; section numbers below are its).

## Global Constraints

- Work in `/home/jakef/src/vic3te-crisis-backers` (branch `nuclear-crisis-backers`); Python is `/home/jakef/src/Vic3TimelineExtended/.venv/bin/python`. Never `POST /reload` from the worktree.
- Tabs in Paradox files; `.txt`, `.gui`, loc `.yml` start with exactly one UTF-8 BOM. American English.
- After adding loc keys: `python3 organize_loc.py`, and commit everything it changes.
- Effect budget: at most 6 new top-level scripted effects; check with `.venv/bin/python scripts/analysis/scripted_effect_budget.py`.
- An effect a button's or option's tooltip walks puts its body behind the click-only marker (`set_variable = X_click` then `if = { limit = { has_variable = X_click } remove_variable = X_click … }`), as `nd_crisis_open` does. The real effects the player should see (relations) stay outside it.
- A `has_variable` guard and its read never share a `NOT`; use `var:X ?= N` or `trigger_if`.
- `change_variable` shows nothing in a tooltip: every credibility change in an option or button goes through a `custom_tooltip`.
- Values (spec §6, §7): `nd_yp_backer_first` 15, `nd_yp_backer_more` 5, `nd_yp_backers_cap` 25. Back: relations with the target −15, with the issuer +10, taboo ledger `nd_taboo_ledger_warning`. Withdraw: credibility −5, relations with the issuer −10. Close: +5 (outcomes 1, 4), −5 (2, 5), −3 (8), 0 otherwise, nothing for 9.
- Per-commit tests: the touched system's set, `.venv/bin/python -m pytest -q -n 4 test_nuclear*.py test_nuclear_crisis_backing.py` (named below), and `timeout 600 .venv/bin/python scripts/preflight.py --quick` before the push. The full suite runs in CI.

## Review Focus

1. **The row button's tooltip walk every frame**: `nd_crisis_back`'s preview reads the issuer through `var:nd_crisis_opponent` on a target; an unguarded read after the crisis closes, while the panel is open, spams error.log. Expect guarded reads (`?=`) and the body behind the marker. Task 1's test pins the marker.
2. **Close ordering**: the settle must run while the issuer's `nd_crisis_id` still exists, or every backer stays "backing" a dead crisis and can never back again until the monthly cleanup. Task 2's test pins the order.
3. **The button on another country's panel**: National Info shows World Crises for any country, and an observer has no local player. The button must sit in a `te_own_country_only` wrapper under `Country.IsLocalPlayer`. Task 3's test pins it, and `test_nuclear_layout.py`'s `PrivateTest` must stay green.
4. **A backer who becomes the target's protector, goes to war with the issuer or disarms** keeps adding pressure unless the weekly lapse catches it. Task 2's test pins the lapse trigger's clauses.
5. **The AI backing every crisis**: an AI weight with no gate is a ratchet. Task 4's test pins that `nd_ai_would_back` requires `nd_can_back_crisis`, excludes a bluffing issuer (`nd_ft_reason` ≥ 5) and excludes the target's friends.

---

### Task 1: Eligibility, the record and the pressure part

**Files:**
- Modify: `common/scripted_triggers/nuclear_deterrence_triggers.txt` (new section `CRISIS BACKERS` after `nd_can_issue_proliferation_ultimatum`)
- Modify: `common/script_values/nuclear_deterrence_values.txt` (constants in TUNING CONSTANTS; values beside `nd_yp_protector_value`; both totals)
- Modify: `common/scripted_effects/nuclear_crisis_effects.txt` (`nd_crisis_refresh_figures`, `nd_crisis_clear_figures`, new section `BACKERS` after `nd_crisis_notify_guarantors`)
- Modify: `common/messages/extra_messages.txt`, `localization/english/te_notifications_l_english.yml`, `localization/english/te_miscellaneous_l_english.yml`
- Create: `test_nuclear_crisis_backing.py`

**Interfaces:**
- Produces, triggers (backer scope unless noted):
  - `nd_is_backing = yes`: `has_variable` both `nd_backing` and `nd_backing_id`.
  - `nd_backs_crisis_of = { ISSUER }`: backing, `var:nd_backing ?= $ISSUER$`, the issuer `nd_is_crisis_owner`, and `var:nd_backing_id` = `$ISSUER$.var:nd_crisis_id`.
  - `nd_can_back_crisis = { TARGET }`: spec §4, each clause its own `custom_tooltip` (keys `nd_tt_back_*`). Resolves the issuer with `$TARGET$ = { var:nd_crisis_opponent ?= { save_temporary_scope_as = nd_bk_issuer } }`. The quarrel clause is `OR = { nd_has_crisis_dispute_with = { TARGET = $TARGET$ } has_war_with = $TARGET$ is_diplomatic_play_enemy_of = $TARGET$ }`. The protector clause is `NOT = { $TARGET$ = { nd_is_guaranteed_by = { GUARANTOR = scope:nd_bk_backer } } }` (the backer saved first with `save_temporary_scope_as = nd_bk_backer`) plus no direct subject or overlord link either way. The withdrawn clause is a `trigger_if` on `nd_backing_withdrawn_id`.
  - `nd_backer_threat_credible = { TARGET }`: spec §6, the follow-through classifier's tests in our scope.
  - `nd_backing_still_valid = { ISSUER TARGET }`: armed, not at war with or a play enemy of the issuer, not the target's protector, no non-use pledge with the target. The lapse test, used by Task 2.
- Produces, values: `nd_yp_backer_weight_value` (backer scope, `scope:nd_target` saved: 1, ×0.5 if `nd_readiness_recessed`, ×0.5 if not credible); `nd_yp_backers_value` (target scope, `scope:nd_issuer` saved: the spec §6 formula over `every_country` with `nd_backs_crisis_of = { ISSUER = scope:nd_issuer }`, the `decolonization_war_values.txt` iterator shape, rounded); `nd_yp_backer_first`, `nd_yp_backer_more`, `nd_yp_backers_cap` and the §7 relation and credibility constants as bare named constants.
- Produces, effects: `nd_crisis_back = { TARGET }` and `nd_crisis_unback = yes` (backer scope), `nd_backing_clear = yes` (backer scope: removes `nd_backing`, `nd_backing_id`). Back and withdraw each save `scope:nd_backer`, `scope:nd_issuer`, `scope:nd_target`, write or clear the record, refresh the issuer's figures (`scope:nd_issuer = { nd_crisis_save_parties = yes nd_crisis_refresh_figures = yes }`), post the notices (back: `nd_backing_joined_issuer` to the issuer, `nd_backing_joined_target` to the target; withdraw: `nd_backing_withdrawn_issuer` to the issuer), and log `TE_NUCLEAR: type=crisis_backed|backing_withdrawn; date=…; crisis=…; backer=…; issuer=…; target=…`. The preview, outside the marker, has the relation changes as real effects and a `custom_tooltip` each for the pressure added (`nd_tt_back_pressure`) and the credibility at stake (`nd_tt_back_stake`; withdraw: `nd_tt_unback_credibility`, wrapping `nd_change_credibility = { AMOUNT = nd_backing_withdraw_credibility }` inside the marker).

- [ ] **Step 1: Write the failing tests** in `test_nuclear_crisis_backing.py`, importing `block`, `read`, `strip_comments` from `test_nuclear_deterrence`:
  - `test_both_totals_add_the_part`: `block(values, "nd_yield_pressure_value")` and `…_unstaked_value` each contain `add = nd_yp_backers_value`.
  - `test_part_is_stored_and_cleared`: `nd_crisis_refresh_figures` contains `nd_crisis_store_yp = { C = nd_yp_backers V = nd_yp_backers_value }`; `nd_crisis_clear_figures` contains `remove_variable = nd_yp_backers`.
  - `test_constants`: the values file matches `^nd_yp_backer_first = 15\b`, `^nd_yp_backer_more = 5\b`, `^nd_yp_backers_cap = 25\b` (multiline).
  - `test_formula_reads_backers_and_halves`: `nd_yp_backers_value` contains `nd_backs_crisis_of = { ISSUER = scope:nd_issuer }` and `nd_yp_backer_weight_value`; `nd_yp_backer_weight_value` contains `nd_readiness_recessed = yes` and `nd_backer_threat_credible`.
  - `test_eligibility_clauses`: `nd_can_back_crisis` contains `nd_is_armed = yes`, `nd_has_crisis_dispute_with`, `is_diplomatic_play_enemy_of = $TARGET$`, `nd_has_nonuse_pledge_with`, `nd_is_guaranteed_by`, `nd_backing_withdrawn_id`, `nd_is_backing = yes` (inside a NOT).
  - `test_back_and_unback_fenced`: in each of `nd_crisis_back` and `nd_crisis_unback`, the index of `set_variable = nd_backing_click` (or `nd_unback_click`) precedes `set_variable = { name = nd_backing ` / `nd_backing_clear = yes`; `nd_crisis_back` contains `change_relations` twice outside the `hidden_effect`, and `nd_taboo_ledger_add_weighted = { POINTS = nd_taboo_ledger_warning }` inside it.
  - `test_notices_defined`: each of the three message keys is in `extra_messages.txt`, and `notification_<key>_name` / `_desc` are in the loc file.
- [ ] **Step 2: Run** `.venv/bin/python -m pytest -q test_nuclear_crisis_backing.py`. Expected: FAIL (names missing).
- [ ] **Step 3: Implement** the triggers, values, effects, messages and loc named above. Loc wording follows `docs/guides/loc_style_guide.md`; the notices name the backer, issuer and target through `SCOPE.sCountry(...)`, as `notification_nd_crisis_ultimatum_issued_desc` does.
- [ ] **Step 4: Run** the test file, then `.venv/bin/python -m pytest -q -n 4 test_nuclear*.py`, `python3 organize_loc.py`, and the audits for the touched kinds: `.venv/bin/python scripts/run_audits.py` (read what it prints). Expected: all pass, no new audit flags.
- [ ] **Step 5: Commit** the files above with the message "Nuclear crisis backers: eligibility, the record and the pressure part".

### Task 2: Lapse, settle and stale records

**Files:**
- Modify: `common/scripted_effects/nuclear_crisis_effects.txt` (`nd_crisis_weekly_tick`, `nd_crisis_close`, `BACKERS` section)
- Modify: `common/scripted_effects/nuclear_deterrence_effects.txt` (`nd_country_monthly_cleanup`)
- Modify: `common/messages/extra_messages.txt`, `localization/english/te_notifications_l_english.yml`
- Test: `test_nuclear_crisis_backing.py`

**Interfaces:**
- Consumes: `nd_backs_crisis_of`, `nd_backing_still_valid`, `nd_backing_clear`, the constants (Task 1).
- Produces: `nd_crisis_backers_revalidate = yes` (issuer scope, parties saved): each backer failing `nd_backing_still_valid` is cleared, gets `nd_backing_lapsed`, and logs `type=backing_lapsed`. `nd_crisis_backers_settle = yes` (issuer scope, parties saved, `var:nd_crisis_outcome_now` set): each backer is cleared. Unless the outcome is 9, it also gets the credibility change of spec §7 and one notice, `nd_backing_won` (1, 4), `nd_backing_lost` (2, 5), `nd_backing_expired` (8) or `nd_backing_ended` (the rest), and logs `type=backing_end; outcome=N`.

- [ ] **Step 1: Write the failing tests:**
  - `test_tick_revalidates_before_figures`: in `nd_crisis_weekly_tick`, `nd_crisis_backers_revalidate = yes` appears inside the `nd_is_crisis_owner = yes` branch and before its first `nd_crisis_refresh_figures = yes`.
  - `test_close_settles_before_clearing`: in `nd_crisis_close`, `nd_crisis_backers_settle = yes` comes after `name = nd_crisis_outcome_now` and before the first `nd_crisis_clear_vars = yes`, and outside the `NOT = { var:nd_crisis_outcome_now = 9 }` limit (it runs for 9 too).
  - `test_settle_table`: `nd_crisis_backers_settle` names `nd_backing_cred_won`, `nd_backing_cred_lost` and `nd_backing_cred_expired`, the four notice keys, and `nd_backing_clear = yes`.
  - `test_lapse_clauses`: `nd_backing_still_valid` contains `nd_is_armed = yes`, `has_war_with = $ISSUER$`, `is_diplomatic_play_enemy_of = $ISSUER$`, `nd_is_guaranteed_by` and `nd_has_nonuse_pledge_with`.
  - `test_monthly_cleanup_drops_stale`: `nd_country_monthly_cleanup` contains `nd_is_backing = yes` and `nd_backing_clear = yes`.
- [ ] **Step 2: Run** the test file. Expected: the five new tests FAIL.
- [ ] **Step 3: Implement.** The stale check in the monthly cleanup: a backing whose `var:nd_backing` doesn't exist, or whose issuer fails `nd_backs_crisis_of` from our side, is cleared silently. Guard `var:nd_backing` with `exists` before scoping into it.
- [ ] **Step 4: Run** the test file, `.venv/bin/python -m pytest -q -n 4 test_nuclear*.py`, `python3 organize_loc.py`, `.venv/bin/python scripts/run_audits.py`, and the effect budget. Expected: pass; budget ≤ 6 new effects.
- [ ] **Step 5: Commit** "Nuclear crisis backers: a backer lapses, is settled at the close, and a stale record is dropped".

### Task 3: The player's panel

**Files:**
- Modify: `common/scripted_guis/nuclear_deterrence_sguis.txt` (beside `nd_world_crisis_item_detail_sgui`; the pressure breakdown)
- Modify: `common/scripted_effects/nuclear_crisis_effects.txt` (`nd_world_crisis_item_detail_sgui`'s lines live in the sgui's effect; no new effect)
- Modify: `gui/journal_entry_widgets/nuclear_deterrence_widget.gui` (`nd_world_crisis_row`, `nd_world_crisis_head`)
- Modify: `localization/english/te_miscellaneous_l_english.yml`, `localization/english/te_notifications_l_english.yml` (the opening notices' added sentence)
- Test: `test_nuclear_crisis_backing.py`

**Interfaces:**
- Consumes: `nd_can_back_crisis`, `nd_backs_crisis_of`, `nd_crisis_back`, `nd_crisis_unback` (Task 1).
- Produces: `nd_world_crisis_back_sgui`: root = the panel's country, plus `scope:nd_wc_row_issuer`. `is_shown`: the issuer owns a crisis, we're neither party, and we're armed or back it. `is_valid`: we back it, or `nd_can_back_crisis = { TARGET = scope:nd_wc_row_issuer.var:nd_crisis_opponent }`. `effect`: unback if we back it, else back. `ai_is_valid = { always = no }`. Also `nd_world_crisis_backing_sgui`: same root and scope, `is_shown` = we back it; it drives the label and the tint.

- [ ] **Step 1: Write the failing tests:**
  - `test_row_button_private`: the `nd_world_crisis_row` body contains a block with `using = te_own_country_only` whose subtree holds `nd_world_crisis_back_sgui`, a `visible` reading `Country.IsLocalPlayer`, `AddScope( 'nd_wc_row_issuer', State.GetOwner.MakeScope )`, and a tooltip of the form `Concatenate( ScriptedGui.IsValidTooltip(…), Concatenate( Localize( 'te_tt_break' ), ScriptedGui.ExecuteTooltip(…) ) )`.
  - `test_back_sgui_calls_shared_effects`: `nd_world_crisis_back_sgui`'s effect contains `nd_crisis_back = {` and `nd_crisis_unback = yes`, and `ai_is_valid = { always = no }`.
  - `test_breakdown_line`: `nd_crisis_pressure_breakdown_sgui` contains `nd_crisis_breakdown_line = { C = nd_yp_backers KEY = nd_yp_backers_line }` right after the protector line, and the loc key exists.
  - `test_hover_lists_backers`: `nd_world_crisis_item_detail_sgui` contains `nd_backs_crisis_of = { ISSUER = ROOT }` and `nd_wc_detail_backer`.
  - `test_row_width`: the row's fixed widths sum to at most 474 (cells 40, 20, 40, 120, 130, 84 plus spacing and the 6 margins), and the head's stage and danger cells match the row's (120, 130).
- [ ] **Step 2: Run** the test file. Expected: the new tests FAIL.
- [ ] **Step 3: Implement.** The button's label is `[SelectLocalization( GetScriptedGui('nd_world_crisis_backing_sgui').IsShown(…), 'nd_wc_btn_withdraw', 'nd_wc_btn_back' )]`. The slot is a fixed-size 84 × 28 `widget` (style guide: controls take a fixed slot), the button `default_button_action` at 80 × 26. The backing tint is a second `icon` in the row like the existing one, `color = { 0.9 0.75 0.35 0.1 }`, visible on `And( Country.IsLocalPlayer, <backing sgui shown> )`. Add one sentence to both opening notices' `_desc` (spec §8).
- [ ] **Step 4: Run** the test file, `.venv/bin/python -m pytest -q -n 4 test_nuclear_layout.py test_national_info.py test_nuclear_crisis_backing.py`, `python3 scripts/analysis/check_gui_lint.py`, `python3 gui_reference_audit.py --strict`, `python3 scripts/analysis/button_reason_audit.py` (if present; otherwise via `run_audits.py`), `python3 organize_loc.py`. Expected: pass, no new lint errors.
- [ ] **Step 5: Commit** "Nuclear crisis backers: Back and Withdraw on each World Crises row, the backers in its hover and the pressure line".

### Task 4: The AI and the proliferation alert

**Files:**
- Create: `common/scripted_buttons/nuclear_crisis_backing_buttons.txt` (BOM; header like `nuclear_program_buttons.txt`'s, saying these are the AI's only path to backing)
- Modify: `common/journal_entries/je_nuclear_program.txt` (list both buttons after the funding pair)
- Modify: `common/scripted_triggers/nuclear_deterrence_triggers.txt`, `common/script_values/nuclear_deterrence_values.txt`
- Modify: `events/nuclear_weapon_events.txt` (`.18`), `localization/english/` (buttons' `name`/`desc`, `nuclear_weapon_events.18.opt_a_back`)
- Test: `test_nuclear_crisis_backing.py`

**Interfaces:**
- Consumes: `nd_can_back_crisis`, `nd_is_backing`, `nd_crisis_back`, `nd_crisis_unback` (Task 1).
- Produces: `nd_ai_would_back = { TARGET }` and `nd_ai_would_withdraw_backing = yes` (spec §9, each condition as written there); `nd_ai_back_order_value` (candidate target scope, ROOT the AI: higher for a rival, lower for better relations). Buttons `nd_ai_back_crisis_button` and `nd_ai_withdraw_backing_button`. Weights: back `value = 10` × `nd_taboo_ai_use_factor` unless at war with a backable target; withdraw `value = 20`.

- [ ] **Step 1: Write the failing tests:**
  - `test_je_lists_ai_buttons`: `je_nuclear_program.txt` contains `scripted_button = nd_ai_back_crisis_button` and `scripted_button = nd_ai_withdraw_backing_button`.
  - `test_ai_buttons_hidden_and_shared`: each button's `visible` contains `is_ai = yes`; the back button's effect contains `nd_crisis_back = {` and `ordered_country`; the withdraw button's contains `nd_crisis_unback = yes`.
  - `test_ai_gate`: `nd_ai_would_back` contains `nd_can_back_crisis = { TARGET = $TARGET$ }`, a `nd_ft_reason` test against 5, `has_diplomatic_pact = { who = $TARGET$ type = alliance }` inside a NOT, and `ruler_is_cautious`.
  - `test_alert_option`: in `nuclear_weapon_events.18`, the option named `nuclear_weapon_events.18.opt_a_back` has a trigger with `nd_crisis_dispute = 4` and `nd_can_back_crisis = { TARGET = scope:proliferating_country }`, an effect with `nd_crisis_back = { TARGET = scope:proliferating_country }`, and an `ai_chance` zeroed by `nd_ai_would_back`.
- [ ] **Step 2: Run** the test file. Expected: the new tests FAIL.
- [ ] **Step 3: Implement.** The option's name loc names the issuer through the proliferator's `nd_crisis_opponent`. `opt_a_sabre` keeps its trigger.
- [ ] **Step 4: Run** the test file, `.venv/bin/python -m pytest -q -n 4 test_nuclear*.py test_ai_probe.py test_journal_entry_shape.py`, `.venv/bin/python scripts/run_audits.py`, `python3 organize_loc.py`. Expected: pass.
- [ ] **Step 5: Commit** "Nuclear crisis backers: the AI backs and withdraws through the entry's buttons; the proliferation alert offers to back".

### Task 5: Docs, play-test list, player guide

**Files:**
- Modify: `docs/systems/mod_systems/nuclear.md` (a **Backers** paragraph in the Deterrence section after **Crises**)
- Modify: `docs/systems/nuclear_crisis_design.md` (new `### 0.21 Backers (2026-12-01)`)
- Modify: `docs/systems/journal_entry_systems.md` (**CRLF**: edit with Edit, then check `grep -c $'\r$'` against `wc -l`): the World Crises row's button
- Modify: `docs/testing/nuclear-playtest.md`: items for backing from the row, the alert option, a lapse, each close result, and the running-save AI check (spec §9)
- Modify: `docs/player_guide/14-nuclear.md` (a short paragraph where crises and guarantees are explained), then `timeout 300 .venv/bin/python scripts/build_player_guide.py`
- Test: `test_mod_systems_index.py`, the player guide's lint and PDF check

- [ ] **Step 1: Write** the docs. Match each file's depth: the guide gets a paragraph, not a subsection (CLAUDE.md, "Current means accurate, not exhaustive").
- [ ] **Step 2: Run** `.venv/bin/python -m pytest -q test_mod_systems_index.py test_player_guide*.py`, and `timeout 600 .venv/bin/python scripts/preflight.py --quick`. Expected: pass.
- [ ] **Step 3: Commit** the docs, the chapter and the PDF together: "Nuclear crisis backers: docs, play-test items and the player guide".
