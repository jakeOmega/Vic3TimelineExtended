# Private Actors Phase 1: the Container Host (non-engine-hosted actor chassis) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** a third kind of Private Actors actor, held on a script container on its country (kind 3, a *container actor*), with its own make and end, turn and quarter, rows, teardown and resume, a revolution's inheritance and a generic place on the tab and in the window, so Phase 2 (Regional Blocs) and Phase 3 (the Criminal Network) are content on it. Nothing a player sees changes: no type is hosted on `main` outside a debug switch.

**Architecture:** the movement chassis's pattern (`docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md`, cited "chassis § N") with a container in the movement's place. A container has no `owner` link and outlives nothing but its parent country, so: no mirror (the record lives as long as the country), `parent` where the movement reads `owner`, `set_parent` to carry the nation's actors to a revolution's winner, and a country list (`te_pa_cas`) the walks iterate, since a country has no child list of its containers (`scripting_best_practices.md` § "Per-Entity State: Script Containers", rule 1).

**Tech Stack:** Paradox script (`common/`), GUI (`gui/`), loc, Python tests and the reach analysis (`scripts/analysis/pa_actor_reach.py`).

**Spec:** `docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md` § 2.2 and § 6 (Phase 1: "the shared host layer for script-managed actors, civil-war inheritance, teardown/resume, and generic tab/window mounting. Zero player-facing change"). § 7 leaves host storage, prefixes, ledger ranges and widget reuse to the implementer.

## Global Constraints

- Zero player-facing change: on `main` no container actor exists (`te_pa_ca_debug_on` is 0, no other type hosted), so every new section hides and every new walk finds nothing.
- Firms and movement actors do not change: every edited shared definition keeps its firm path and its movement path as they were (a container branch added beside them, or `te_pa_is_ca = no` added to a firm-only limit).
- Rule parity (spec § 2.3): rule off tears down rows only; records stay; rule on resumes with month stamps moved by the months off (the owner's rule for game rules: off pauses, on resumes).
- The winner continues the nation (owner, 2026-09-26): a revolution's winner takes the loser's container actors.
- Identity bar (spec § 2.3): the host reads no culture or religion.
- Container rules (`scripting_best_practices.md`): own reference list, `remove_list_variable` before `destroy_container`, no list edit while iterating it, no timed variable on a container, rebuild a list that may hold a dead entry.

## Decisions (the implementer's, spec § 7)

| Item | Decision |
|---|---|
| Kind | `te_pa_kind` 3 on the record; trigger `te_pa_is_ca` (`var:te_pa_kind ?= 3`, `te_pa_core_triggers.txt`) |
| Host object | a script container, tags `te_pa_ca`, parent the country; type `te_pa_ca_type` (1 the debug actor; 2 and 3 reserved for Phase 2's blocs and Phase 3's network) |
| Prefix | `te_pa_ca_` (container actor); none in use |
| Lists | `te_pa_cas` (the actors) and `te_pa_ca_rows` (their rows), on the country |
| The country from the actor | `parent` in the container's own code; `scope:te_pa_home` in shared code, as today |
| Ledger | entry kind `te_pa_l_akind` 3 and its type `te_pa_l_ca_type`; `te_pa_l_is_ma_value` reads −1 for it, so the firm row (`= 0`) and the movement row (`> 0`) both hide it and the container row (`< 0`) draws it. Codes **700–719** the container chassis (700 established, 701 dissolved); 720–859 kept for Phase 2, 860–999 for Phase 3 |
| Income | `te_pa_funds_year`'s third branch, `te_pa_ca_income_year`, by type; the debug actor's is the country's GDP × 0.00025 (the dues of a movement with a tenth's support), new money touching no pool |
| Standing's anchor | `te_pa_stand_neutral_now`'s third branch, `te_pa_ca_stand_neutral` (the neutral 50 until a type brings terms) |
| Holdings | none until a type brings them: the container's turn and quarter call no strength step (built so; a type with holdings adds container branches to `te_pa_strength_buy_quarter` and `te_pa_strength_buy_order` and calls them at the marks in `te_pa_ca_quarter_one`) |
| Window focus key | `Concatenate( 'te_pa_ca:', <name> )`, the name a custom loc on the row (`te_pa_ca_name`), so a type's names must be distinct within a country (one debug actor a country; Phase 2's blocs by their anchors) |
| Revolution | at `te_pa_repair_after_civil_war`, where the revolutionaries won and the loser is dead: the loser's are re-parented to the winner (`set_parent`), listed on it and re-seated, and the loser's list cleared (the winner's own are left alone: an uprising makes none, and ending them could only end the nation's were the repair run twice; the independent review). No self-check (built so): `set_parent` keeping a container alive past its parent's death, and the dead loser's lists read at `on_civil_war_won`, were read in game on 2026-11-12 (`docs/testing/charts-help-national-info-playtest.md`); play-test item 1049 reads the transfer |
| Debug host | `te_pa_ca_debug_on` (0 on `main`): while 1, a country with none (not an uprising, `te_cw_origin`) gets one debug actor; while 0, a debug actor ends at its country's next pulse |

## Review Focus

1. A country with no container actor (every country on `main`) runs exactly as before: no list made, no line written. Test: the host's monthly step and every walk are behind `has_variable_list = te_pa_cas` or the debug switch.
2. A container actor never takes a firm's branch that reads a company (prosperity, executive, `owner`): the reach analysis's container side (Task 3) fails on one.
3. The rule switched off and on: rows destroyed and rebuilt, records kept, stamps moved once. Test: teardown and resume name `te_pa_ca_rows` and `te_pa_cas`.
4. A revolution's winner: the nation's actors carried, the list rebuilt (the winner inherits no list). Test: the repair calls `te_pa_ca_cw_take` under `te_cw_rebels_won`.
5. A dead entry on `te_pa_cas` (a container culled with a parent that died) never breaks a walk: every walk filters by `has_tag = te_pa_ca`, and the monthly prune rebuilds the list.

---

### Task 1: The kind, the record and the host (script)

**Files:** Create `common/scripted_effects/te_pa_ca_effects.txt`, `common/script_values/te_pa_ca_values.txt`, `common/scripted_triggers/te_pa_ca_triggers.txt`. Modify `te_pa_core_triggers.txt` (`te_pa_is_ca`), `te_pa_core_effects.txt` (`te_pa_monthly`, `te_pa_quarter`, `te_pa_rows_check`, `te_pa_rows_sweep`, `te_pa_teardown`, `te_pa_resume`, `te_pa_repair_after_civil_war`, `te_pa_row_make`, `te_pa_row_sync`, `te_pa_tally_year`), `te_pa_core_values.txt` (`te_pa_funds_year`, `te_pa_stand_neutral_now`), `te_pa_ledger_effects.txt` (`te_pa_ledger_add`), `te_pa_ledger_values.txt` (`te_pa_l_is_ma_value`), `te_pa_favor_effects.txt` (`te_pa_fv_turn`), `gen_ai_probe.py` (its declared-move hook holds no container actor's line as a firm's).

**Interfaces (produces):**
- `te_pa_ca_make = { TYPE = <n> }`: country scope with `scope:te_pa_home` the country; leaves `scope:te_pa_ca_new`.
- `te_pa_ca_end`: container-actor scope with `scope:te_pa_home` its country.
- `te_pa_ca_turn`, `te_pa_ca_quarter_one`, `te_pa_ca_row_copy`: container-actor scope (`scope:te_pa_home` set by the walk).
- `te_pa_ca_monthly`, `te_pa_ca_quarter`, `te_pa_ca_cw_take`, `te_pa_ca_prune`: country scope.
- Row fields a container actor's row carries beyond the movement row's shared set: `te_pa_r_ca_type`, `te_pa_r_inc_ca` (its income over its last turn-year).
- Values: `te_pa_ca_debug_on` (0), `te_pa_ca_income_year`, `te_pa_ca_income_quarter`, `te_pa_ca_stand_neutral`, `te_pa_ca_tab_n` (country: its `te_pa_ca_rows`).

- [ ] Write `test_pa_container_actor.py` first: the debug switch is 0; `te_pa_is_ca` reads kind 3; every walk of `te_pa_cas` filters `has_tag = te_pa_ca`; teardown destroys `te_pa_ca_rows`; resume shifts the actors' stamps; the repair calls `te_pa_ca_cw_take` only under `te_cw_rebels_won`; `te_pa_funds_year`'s firm and movement branches are today's text; codes 700–719 used only in `te_pa_ca_effects.txt`. Run it: fails.
- [ ] Write the script. Run the test and the system's tests (`test_private_actors*.py`, `test_pa_*.py`, `test_rule_off_teardown.py`): pass.
- [ ] Commit.

### Task 2: The tab and the window (GUI, loc)

**Files:** Create `gui/te_pa_ca.gui` (types `te_pa_ca_roster_panel`, `te_pa_ca_row`, `te_pa_ca_actor_list`, `te_pa_ca_switch_row`, `te_pa_ca_page` with header, currencies and Recent, `te_pa_ca_ledger_row`); custom loc `te_pa_ca_name` (type container) in `te_pa_custom_loc.txt`; loc keys. Modify `gui/te_pa_tab.gui` (the section after the movement actors' in `te_pa_tab_layout` and `te_pa_wide_sections`; the ledger's third kind), `gui/te_pa_window.gui` (the list's section, the page's mount, the pick note's third case).

- [ ] Each section visible only while `te_pa_ca_rows` holds a row; no type reads a company or a political movement. The page is read-only in Phase 1 (no posture or action buttons: their click paths read `owner`).
- [ ] Run the GUI tests (`test_private_actors_tab.py`, `test_private_actors_window.py`, `test_te_system_tab_bodies.py`) and the loc audits. Commit.

### Task 3: The reach analysis's container side

**Files:** Modify `scripts/analysis/pa_actor_reach.py`, `test_pa_actor_reach.py`.

- [ ] A third side, `container`: THIS a container; it enters the `te_pa_is_ma = no` side and the `te_pa_is_ca = yes` side of a gate and skips `te_pa_is_ca = no`; it fails on an engine token or link the summaries do not support for a container at the actor's scope (`owner`, `prosperity`, `political_movement_support`, …), a company walk, and a timed mark on the actor. Roots `CA_ROOTS`: `te_pa_ca_turn`, `te_pa_ca_quarter_one`, `te_pa_ca_make`'s and `te_pa_ca_end`'s bodies, the walks' bodies. The firm side and the movement side still enter none of the container branches (`te_pa_ca_*` called only from a container scope, a kind gate's container side or a country entry). The walk table classes the new walks.
- [ ] Run `test_pa_actor_reach.py`: pass with no allowlist entry the PR does not argue. Commit.

### Task 4: Docs, play-test rows, the AI probe's tiers

- [ ] `private_actors.md` § The Container Host and its row in `docs/systems/mod_systems.md`; the play-test list's rows (items 1043 to 1050); `gen_ai_probe.py`'s `PA_LEDGER` tiers for 700 and 701, regenerated.
- [ ] `timeout 600 .venv/bin/python scripts/preflight.py --quick`, then the system's tests; commit; open the PR (Player guide: no player-facing change).
