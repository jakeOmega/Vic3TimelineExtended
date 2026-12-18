# Private Actors: Protection as a Treaty Goal, and Every Pledge in the Journal — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A petition for protection becomes a pledge to win the firm a Corporate Concessions treaty within five years, the treaty actually protects the concession, and law, investment-rights and protection pledges are tracked in one family of journal entries.

**Architecture:** Paradox script under `common/` and `events/`, held by static Python tests that parse the script (the repo's pattern: `block(src, name)` reads a top-level body, assertions on its text). The protection pledge moves from the concession slot and the country-wide redress (`te_pa_rd_*`) to a record on the firm (`te_pa_gp_*`), read each month by one step, like the investment-rights pledge (`te_pa_rights_pledge_monthly`). The journal entries stay a view over the pledges' own records (`te_pa_pje_*`).

**Tech Stack:** Victoria 3 1.15.3 script, Python 3.12 unittest/pytest, the mod's generators (`scripts/generators/gen_private_actors.py`), `organize_loc.py`, `scripts/preflight.py`.

**Spec:** `docs/superpowers/specs/2026-12-13-pa-pledges-abroad-design.md` (approved by the owner 2026-12-13). Section numbers below (§ N) are the spec's.

## Global Constraints

- Work in `/home/jakef/src/vic3te-pa-pledges` (branch `pa-pledges-abroad`). Never `POST /reload` from it. First, once: `ln -s /home/jakef/src/Vic3TimelineExtended/.venv .venv` (gitignored) so `.venv/bin/python` works.
- Brace files use tabs; `.txt`, `.gui` and loc `.yml` start with exactly one UTF-8 BOM. Loc is American English.
- Never hand-edit a generated file (`docs/auto_generated_files.md`): `te_pa_gen_custom_loc.txt` and `te_pa_generated_l_english.yml` come from `.venv/bin/python scripts/generators/gen_private_actors.py`.
- Scripted-effect budget: 6,166 of 6,356 at the start. The branch must end at or under 6,180 (`python3 scripts/analysis/scripted_effect_budget.py`). Parameterize by slot, kind and cause; the redress's ~12 effects go.
- Every scripted effect or trigger call passes exactly the `$X$` names its callee uses, each one token (`script_argument_audit`). A `var:` passed into a block that changes scope is read in the new scope: save a temporary scope first.
- A button's or option's tooltip walk writes nothing: no `var:X` read after a `set_variable = X` in the same body (`tooltip_walk_variable_audit`); `change_variable`/`set_variable` that the player should see sit in a `custom_tooltip`.
- A `trigger_event` with no `days` runs inside its effect: close what the cycle re-reads before firing `te_pa.143` (`trigger_event_cycle_audit`).
- Every effect on another country sits in an effect that writes a ledger line, or a `custom_tooltip` (`test_private_actors_protect.py`'s `LegibilityTest`).
- Text: tooltips per `docs/guides/tooltip_style_guide.md`, events per the `event-text` skill; after adding keys run `python3 scripts/analysis/check_localization_files.py`, then `python3 organize_loc.py`, and commit what it moves. Translate the branch's new and changed keys before the PR (German, Spanish, Russian TMs, `i18n/README.md`).
- Test commands: `timeout 300 .venv/bin/python -m pytest <files> -q`. The gate: `timeout 1500 .venv/bin/python scripts/preflight.py`.
- Commit by path (never `git add -A`/`-a`), one theme a commit, ending with the session's attribution lines.

## Review Focus

1. **The taker dies or is annexed during the avenge clock**: the pledge lapses, no penalty (today `te_pa_rd_monthly` clears on a dead host). Test in Task 3.
2. **The concession's state changes hands during the avenge clock**: the avenge clock runs on against the saved taker; only a change of hands in the treaty clock lapses it. Test in Task 3.
3. **The firm is disbanded mid-pledge**: `te_pa_protect_clear` drops `te_pa_gp_*` and the slot's mark, and the journal entry ends invalid. Test in Task 3.
4. **The rule off and on mid-pledge**: `te_pa_gp_until` and `te_pa_gp_pressed` move on by the months off (`te_pa_month_shift`), and nothing else drops the record. Test in Task 3.
5. **A firm loses another, unpledged concession**: `te_pa_pr_lost` opens the avenge clock only when the lost slot's state is the record's (`var:te_pa_gp_state`). Test in Task 3.

---

### Task 1: Corporate Concessions protects its concessions (§ 5 grantor, § 6)

**Files:**
- Modify: `common/scripted_triggers/te_pa_abroad_triggers.txt` (`te_pa_cn_b_cc`, `te_pa_ab_can_expel_row`; new triggers below)
- Modify: `common/scripted_effects/te_pa_abroad_effects.txt` (`te_pa_ex_weigh`, `te_pa_ex_monthly`, `te_pa_cn_rival_win`)
- Modify: `common/script_values/te_pa_abroad_values.txt` (`te_pa_cn_str_minus_take_1`/`_2`)
- Modify: `common/scripted_triggers/te_pa_protect_triggers.txt` (`te_pa_pr_slot_asks`)
- Modify: `localization/english/te_miscellaneous_l_english.yml`; `localization/english/te_concepts_l_english.yml` (`corporate_concessions_effects_desc`)
- Test: create `test_private_actors_cc_protect.py`

**Interfaces:**
- Produces: `te_pa_cn_cc_held = { HOST HOME FIRM }` (any scope; HOST and HOME country scopes, FIRM a company scope, each a saved scope): HOST granted HOME the article naming FIRM (`te_pa_cn_cc_own`), or HOST is a subject whose top overlord, not HOME, did (`te_pa_cn_cc_via_overlord`), the two shaped as `te_pa_cn_rights_own` / `te_pa_cn_rights_via_overlord`.
- Produces: `te_pa_cn_protected = { N }` (state scope, slot N): saves temporary scopes `te_pa_cnp_host` (owner), `te_pa_cnp_home` (`var:te_pa_c$N$_home`), `te_pa_cnp_firm` (`var:te_pa_c$N$_firm`), then `te_pa_cn_cc_held` on them OR the host `is_subject_of` the home.
- Produces: `te_pa_cn_take_protected_mult = 0.5` (`te_pa_abroad_values.txt`).

- [ ] **Step 1: Write the failing tests** in `test_private_actors_cc_protect.py` (reuse `block`/`text`/`strip_comments` from `test_private_actors_pledge_je.py`'s shape):
  - `test_basis_4_reads_the_grantor`: `te_pa_cn_b_cc`'s body contains `te_pa_cn_cc_held = { HOST = scope:te_pa_cn_bhost HOME = scope:te_pa_home FIRM = scope:te_pa_cn_firm }`; `te_pa_cn_cc_via_overlord` contains `is_subject = yes`, `top_overlord ?=`, `NOT = { this = $HOME$ }`, `has_type = corporate_concessions`, `input_company ?= $FIRM$`.
  - `test_protected_reads_both_forms`: `te_pa_cn_protected` contains `te_pa_cn_cc_held = {` and `is_subject_of = scope:te_pa_cnp_home`.
  - `test_an_ai_host_never_weighs_a_protected_concession`: `te_pa_ex_weigh`'s limit contains `NOT = { te_pa_cn_protected = { N = $N$ } }`.
  - `test_the_expel_button_names_the_treaty`: `te_pa_ab_can_expel_row` has `text = te_pa_ab_expel_treaty_tt` around a `te_pa_cn_protected` read of the row's slot.
  - `test_a_declared_expulsion_ends_once_protected`: `te_pa_ex_monthly` reads `te_pa_cn_protected` before counting down, and that branch ends the expulsion with ledger verb 132 and `te_pa_ex_clear = yes`.
  - `test_a_rival_takes_half_and_never_closes_it`: `te_pa_cn_take_protected_mult` equals 0.5; `te_pa_cn_str_minus_take_1` and `_2` read `te_pa_cn_protected` and `te_pa_cn_take_protected_mult`, and floor at 1 when protected (`min = 1` inside that branch).
  - `test_a_protected_concession_never_asks`: `te_pa_pr_slot_asks` contains `NOT = { te_pa_cn_protected = { N = $N$ } }`.
  - `test_the_new_keys_have_text`: `te_pa_ab_expel_treaty_tt` is in `te_miscellaneous_l_english.yml`.
- [ ] **Step 2: Run** `timeout 300 .venv/bin/python -m pytest test_private_actors_cc_protect.py -q`. Expected: FAIL (names not defined).
- [ ] **Step 3: Implement** the triggers, value and the five reads above. `te_pa_ex_monthly`'s protected branch: the expulsion's state's slot (`var:te_pa_ex_state`, slot `var:te_pa_ex_n`) protected → the 132 line in both ledgers and the notice the relent already sends (`te_pa_ex_relent`'s), then `te_pa_ex_clear`. Loc: `te_pa_ab_expel_treaty_tt` ("Its firm holds a Corporate Concessions treaty with us, so we cannot expel it."); `corporate_concessions_effects_desc` adds: "While it is in force, the host cannot expel the firm's concessions, and a rival firm takes half as much of their strength and can never close one."
- [ ] **Step 4: Run** the new file and `test_private_actors_abroad.py test_private_actors_basis.py`. Expected: PASS.
- [ ] **Step 5: Commit** "Corporate Concessions protects its firm's concessions: no expulsion, rivals take half".

### Task 2: The protection pledge's record, its gate and the treaty clock (§ 5)

**Files:**
- Modify: `common/scripted_effects/te_pa_protect_effects.txt` (`te_pa_pr_back`, `te_pa_pr_back_do`; new section "The pledge")
- Modify: `common/scripted_triggers/te_pa_protect_triggers.txt`, `common/scripted_triggers/te_pa_moves_triggers.txt`
- Modify: `common/script_values/te_pa_protect_values.txt`, `common/script_values/te_pa_favor_values.txt` if a figure moves
- Modify: `common/scripted_effects/te_pa_favor_effects.txt` (`te_pa_fv_back_record`, `te_pa_fv_back_kept`)
- Modify: `events/te_pa_abroad_events.txt` (`te_pa.140` option a), `common/scripted_guis/te_pa_sguis.txt` (`te_pa_move_grant_sgui`), `common/scripted_effects/te_pa_moves_effects.txt` (`te_pa_move_default`)
- Modify: `common/scripted_effects/te_pa_core_effects.txt` (`te_pa_monthly`: `te_pa_pje_month` after `te_pa_pr_monthly`)
- Test: create `test_private_actors_pledge_abroad.py`; update `test_private_actors_protect.py` (`te_pa_pr_pledge_years` stays 10 for the frontier)

**Interfaces:**
- Produces (company variables, the firm): `te_pa_gp_state` (state), `te_pa_gp_host` (its owner at Back), `te_pa_gp_grantor` (the state's grantor, rewritten monthly via `te_pa_rp_grantor_save`), `te_pa_gp_until` (month index the current clock ends), `te_pa_gp_phase` (1 treaty clock, 2 avenge clock, 3 waiting on a war or play), `te_pa_gp_taker`, `te_pa_gp_cause` (1 expelled, 2 driven out, 3 nationalized, 4 deadline), `te_pa_gp_pressed` (month), `te_pa_gp_ext` (1), `te_pa_gp_reminded` (1), `te_pa_gp_hum` (1: the humiliation's halved infamy used).
- Produces (effects, company scope, `scope:te_pa_home` saved): `te_pa_gp_open` (from `te_pa_pr_back`, scopes `te_pa_cn_state`/`te_pa_cn_host` saved), `te_pa_gp_monthly`, `te_pa_gp_keep`, `te_pa_gp_lapse`, `te_pa_gp_drop`, `te_pa_gp_mark_slot` (writes the slot's `te_pa_c<N>_pledge = var:te_pa_gp_until`, found by `te_pa_cn_slot_of`), `te_pa_gp_line = { VERB }`.
- Produces (triggers): `te_pa_gp_kept_now` (company scope: `te_pa_cn_cc_held` with HOST the record state's owner, HOME the firm's owner, FIRM this), `te_pa_move_can_grant` (country scope, the move's kind: for protection, the home has `corporate_charters` or the target's owner is decentralized; any other kind `always = yes`).
- Produces (values): `te_pa_gp_treaty_months = 60`, `te_pa_gp_left_value`, `te_pa_gp_kept_conn = 10`.
- Ledger verbs: 135 kept by treaty, 137 lapsed (136 is Task 3's).

- [ ] **Step 1: Write the failing tests** in `test_private_actors_pledge_abroad.py`:
  - `test_back_is_gated_on_corporate_charters`: `te_pa_move_can_grant` contains `has_technology_researched = corporate_charters` and `is_country_type = decentralized`; `te_pa.140`'s option a has `trigger = {` reading `te_pa_move_can_grant = yes` inside a `custom_tooltip`; `te_pa_move_grant_sgui`'s `is_valid` reads it; `te_pa_move_default`'s grant branch reads it.
  - `test_back_writes_the_record_on_the_firm`: `te_pa_pr_back`'s country branch calls `te_pa_gp_open`; `te_pa_gp_open` sets `te_pa_gp_state`, `te_pa_gp_host`, `te_pa_gp_until value = te_pa_gp_until_value`, `te_pa_gp_phase value = 1`, and calls `te_pa_gp_mark_slot`; the frontier branch does not.
  - `test_five_years`: `te_pa_gp_treaty_months` is 60; `te_pa_pr_pledge_years` is still 10.
  - `test_the_month_reads_lapse_then_kept_first`: in `te_pa_gp_monthly`, `te_pa_gp_lapse = yes` precedes `te_pa_gp_kept_now = yes`, which precedes every deadline read.
  - `test_kept_pays_and_drops`: `te_pa_gp_keep` calls `te_pa_gp_line = { VERB = 135 }`, sets Connections through `te_pa_conn_set`, calls `te_pa_fv_back_kept = yes`, `te_pa_pje_end = { KIND = 4 HOW = 1 }` before `te_pa_gp_drop = yes`.
  - `test_the_drop_clears_every_field`: `te_pa_gp_drop` drops all eleven `te_pa_gp_*` fields above and the slot's mark.
  - `test_the_journal_month_runs_after_the_pledges`: in `te_pa_monthly`, `te_pa_rights_monthly = yes` and `te_pa_pr_monthly = yes` both precede `te_pa_pje_month = yes`.
  - `test_one_pledge_a_firm`: `te_pa_can_declare_protection` contains `NOT = { has_variable = te_pa_gp_until }`.
- [ ] **Step 2: Run** `timeout 300 .venv/bin/python -m pytest test_private_actors_pledge_abroad.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement.** `te_pa_gp_monthly` (from `te_pa_pr_monthly`'s `every_company = { limit = { has_variable = te_pa_gp_until owner = root } }`), modeled on `te_pa_rights_pledge_monthly`: save `te_pa_gp_st_now`, `te_pa_gp_host_now`, the grantor; lapse (firm's state gone, or its owner no longer `te_pa_gp_host` while phase 1) → `te_pa_gp_lapse`; `te_pa_gp_kept_now` → `te_pa_gp_keep`; phase 1 past `te_pa_gp_until` → the grantor saved as `scope:te_pa_gp_taker_new`, then `te_pa_gp_avenge_open = { CAUSE = 4 }` (Task 3; until Task 3 lands, a stub is not allowed: land Tasks 2 and 3 on the branch before running the full gate); phase 1, six months left, a player's home, not reminded → `post_notification = te_pa_gp_due`. `te_pa_fv_back_record` records the pledge's state with no term (`te_pa_fv_bk_until` goes); `te_pa_fv_back_kept` pays `te_pa_fv_pts_back`, multiplied by `te_pa_pl_ext_fv_mult` when `te_pa_gp_ext` is set. The Trouble term's read of `te_pa_c<N>_pledge` is unchanged (the slot's mark now ends when the pledge does).
- [ ] **Step 4: Run** the new file with `test_private_actors_protect.py test_private_actors_favor.py test_private_actors_moves.py`. Expected: PASS once the obsolete ten-year Favor assertions are updated to the new rule (say so in the commit).
- [ ] **Step 5: Commit** "Protection pledge: a record on the firm, gated on Corporate Charters, kept by the treaty".

### Task 3: The avenge clock and the endings, replacing the redress (§ 5)

**Files:**
- Modify: `common/scripted_effects/te_pa_protect_effects.txt` (`te_pa_pr_lost`, delete `te_pa_rd_open`…`te_pa_rd_clear`, `te_pa_protect_teardown`, `te_pa_protect_resume`, `te_pa_protect_clear`, `te_pa_pr_monthly`)
- Modify: `common/scripted_triggers/te_pa_protect_triggers.txt` (`te_pa_rd_acted`, `te_pa_rd_can_press`, `te_pa_rd_ai_presses` renamed `te_pa_gp_acted`, `te_pa_gp_can_press`, `te_pa_gp_ai_presses`, reading `scope:te_pa_gp_taker_now`)
- Modify: `common/scripted_effects/te_pa_favor_effects.txt`, `common/scripted_triggers/te_pa_favor_triggers.txt` (`te_pa_fv_rd_*` → `te_pa_fv_gp_kept`/`_broken`)
- Modify: `common/scripted_effects/te_pa_abroad_effects.txt` (the `te_pa_pr_lost` calls keep their `N`/`CAUSE` and add `HOW`: 2 at the rival's drive-out in `te_pa_cn_rival_win`, 1 at the expulsion, 3 at the nationalization in `te_pa_cn_nationalize`)
- Modify: `events/te_pa_abroad_events.txt` (`te_pa.143`), `common/messages/te_pa_messages.txt`, `common/script_values/te_pa_protect_values.txt`
- Test: `test_private_actors_pledge_abroad.py`; update `test_private_actors_protect.py`, `test_private_actors_resume.py`, `test_rule_off_teardown.py`, `test_private_actors_favor.py`, `test_pa_actor_reach.py`, `test_private_actors_moves.py` where they pin `te_pa_rd_*`

**Interfaces:**
- Consumes: Task 2's record and effects.
- Produces: `te_pa_gp_avenge_open = { CAUSE }` (company scope; `scope:te_pa_gp_taker_new` the taker; sets phase 2, `te_pa_gp_cause`, `te_pa_gp_taker`, `te_pa_gp_until = now + te_pa_pr_redress_months`, re-marks the slot if the concession stands; a player's home gets `te_pa.143` last, after every write); `te_pa_gp_honor` (verb 136, `te_pa_pje_end = { KIND = 4 HOW = 3 }`); `te_pa_gp_break` (today's `te_pa_rd_break` body on the firm: `te_pa_pr_pb_until`, the swing, every firm's Connections, `te_pa_fv_gp_broken`, verb 152, `te_pa_pledge_broken_abroad`, `te_pa_pje_end = { KIND = 4 HOW = 2 }`).
- Produces: `te_pa_pr_lost = { N CAUSE HOW }` (state scope): the slot's firm opens its avenge clock only when `var:te_pa_gp_state` is this state and phase is 1.

- [ ] **Step 1: Write the failing tests:**
  - `test_a_loss_opens_the_firms_avenge_clock`: `te_pa_pr_lost` calls `te_pa_gp_avenge_open = { CAUSE = $HOW$ }` inside a limit reading `var:te_pa_gp_state ?= prev` (or a saved scope equal to this state); no `te_pa_rd_` token remains in any `common/` or `events/` file.
  - `test_the_month_order`: in `te_pa_gp_monthly`: taker not alive → `te_pa_gp_lapse`; `te_pa_gp_kept_now`; phase 3 with `te_pa_gp_acted = no` → `te_pa_gp_honor`; phase 2 with `te_pa_gp_acted = yes` → phase 3 and verb 151; phase 2 past its end → `te_pa_gp_break`; a press unseen a month on → `te_pa_gp_pressed` dropped (today's `te_pa_rd_press_failed`, its halved-infamy term with it).
  - `test_the_state_changing_hands_in_the_avenge_clock_does_not_lapse` (Review Focus 2): the lapse's owner test sits under `var:te_pa_gp_phase ?= 1`.
  - `test_a_dead_taker_lapses` (Review Focus 1).
  - `test_the_firms_clear_drops_the_record` (Review Focus 3): `te_pa_protect_clear` calls `te_pa_gp_drop = yes`.
  - `test_the_rule_off_moves_the_clock_on` (Review Focus 4): `te_pa_protect_resume` shifts `te_pa_gp_until` and `te_pa_gp_pressed` on every firm holding them; `te_pa_protect_teardown` no longer clears any pledge.
  - `test_another_concession_does_not_open_it` (Review Focus 5): covered by the first test's state match.
  - `test_143_closes_before_it_fires`: in `te_pa_gp_avenge_open`, every `set_variable` precedes `trigger_event = { id = te_pa.143 }`; `te_pa.143`'s trigger reads `var:te_pa_gp_phase ?= 2` on `scope:te_pa_gp_firm_now`.
- [ ] **Step 2: Run** the file. Expected: FAIL.
- [ ] **Step 3: Implement.** `te_pa.143` becomes a country event over one firm (`scope:te_pa_gp_firm_now`, saved before the fire): option a `te_pa_gp_press` (Task 4) gated by `te_pa_gp_can_press`, option b the default (nothing; its tooltip says the months and the consequence), option c `te_pa_gp_break`. Its description and flavor by `te_pa_gp_cause` via `first_valid` (Task 7 writes the prose; here, keys `te_pa.143.d_expelled`, `_driven`, `_nationalized`, `_deadline` and `te_pa.143.f_*` with draft text). A Back given to a concession already lost (`te_pa_pr_back_do`'s else branch) writes the record and calls `te_pa_gp_avenge_open` with the nationalizer as taker.
- [ ] **Step 4: Run** the new file and every updated test file listed above. Expected: PASS.
- [ ] **Step 5: Commit** "Protection pledge: the avenge clock and its three endings replace the redress".

### Task 4: The play, and the article's AI and infamy (§ 5, § 7, § 11)

**Files:**
- Modify: `common/scripted_effects/te_pa_protect_effects.txt` (new `te_pa_gp_press`; `te_pa_debug_play_arm`/`_read` → `te_pa_debug_ccd_arm`/`_read`)
- Modify: `common/treaty_articles/104_corporate_concessions.txt` (receiving side's −100, `company_input_filter`, `wargoal.infamy`)
- Modify: `common/scripted_triggers/te_pa_rights_triggers.txt` (new `te_pa_cc_firm_pledged`), `common/scripted_triggers/te_pa_protect_triggers.txt` (new `te_pa_gp_pledged_against = { TARGET }`)
- Modify: `common/script_values/te_pa_protect_values.txt` (`te_pa_gp_infamy_mult = 0.5`)
- Test: `test_private_actors_pledge_abroad.py`; update `test_private_actors_corporate.py` where it pins the receiving side's −100 or the input filter

**Interfaces:**
- Consumes: Task 3's `te_pa_gp_can_press`, record fields.
- Produces: `te_pa_gp_press` (company scope, `scope:te_pa_home`; `scope:te_pa_gp_taker_now` in the avenge clock, else the grantor): cause 2 → `dp_humiliation` and, once (`te_pa_gp_hum`), `te_pa_pr_play_until` with `te_pa_pr_country_refresh`; otherwise `create_diplomatic_play = { target_country = <grantor> type = dp_default_treaty_article add_war_goal = { holder = scope:te_pa_home type = enforce_treaty_article primary_demand = yes article = { article = corporate_concessions source_country = <grantor> target_country = scope:te_pa_home inputs = { { company = this } } } } }`; then `te_pa_gp_pressed = te_history_month_index`, `te_pa_debug_ccd_arm`, and the line 151 waits for `te_pa_gp_acted`.
- Produces: `te_pa_gp_pledged_against = { TARGET }` (country scope): any company of this country has `te_pa_gp_until` and `var:te_pa_gp_grantor ?= $TARGET$`.

- [ ] **Step 1: Write the failing tests:**
  - `test_the_demand_names_the_firm`: `te_pa_gp_press` contains `type = dp_default_treaty_article`, `type = enforce_treaty_article`, `article = corporate_concessions`, `company = this`, `primary_demand = yes`, and reads `te_pa_gp_can_press = yes` before `create_diplomatic_play`; contains `dp_humiliation` under `var:te_pa_gp_cause ?= 2`; contains none of `dp_give_foreign_investment_rights`, `dp_open_market`, `dp_make_protectorate`.
  - `test_the_discount_is_the_demands_own`: the article's `wargoal.infamy` contains `te_pa_gp_pledged_against = { TARGET = scope:target_country }` and `multiply = te_pa_gp_infamy_mult`; `te_pa_gp_infamy_mult` is 0.5; `te_pa_gp_press`'s non-humiliation branch does not set `te_pa_pr_play_until`.
  - `test_a_pledged_firm_wants_the_article`: the receiving side's `AI_CC_INVESTS_ALREADY` branch and `company_input_filter`'s `te_pa_cc_home_invests` read both sit under `NOT = { te_pa_cc_firm_pledged = yes }`.
  - `test_the_self_check_is_registered`: `cc_demand_play` is in the self-check names set (`test_private_actors_protect.py` line ~629, replacing `play_from_script`), and `docs/testing/private-actors-playtest.md`'s Self-checks table has a `cc_demand_play` row.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.** The self-check line: `TE_SELF_CHECK OK|BROKEN cc_demand_play` read a month after the first press: OK when the home leads a play the target is party to; the line adds `goals=<count>` of the play's war goals if a trigger reads it, else omits it.
- [ ] **Step 4: Run** the file and `test_private_actors_protect.py test_private_actors_rights.py test_private_actors_corporate.py test_private_actors_basis.py`. Expected: PASS.
- [ ] **Step 5: Commit** "Protection pledge: Demand the Treaty presses the article for the firm, its infamy halved".

### Task 5: AI homes (§ 11)

**Files:**
- Modify: `common/script_values/te_pa_moves_values.txt` (`te_pa_ai_withhold_protection`), `common/scripted_effects/te_pa_protect_effects.txt` (new `te_pa_gp_ai_treaty`, AI branches in `te_pa_gp_monthly` and `te_pa_gp_open`), `common/scripted_triggers/te_pa_rights_triggers.txt` (new `te_pa_cc_treaty_ok`), `common/scripted_effects/te_pa_moves_effects.txt` (`te_pa_move_ai_stage`'s protection branch)
- Modify: loc for reasons 24 and 25 (`te_pa_why_24`, `te_pa_why_25`) and their `te_pa_custom_loc.txt` lines
- Test: `test_private_actors_pledge_abroad.py`

**Interfaces:**
- Produces: `te_pa_cc_treaty_ok` (the shape of `te_pa_rp_treaty_ok`: the grantor an AI's, not closed, not at war, a `can_create_treaty` identical to `te_pa_gp_ai_treaty`'s `create_treaty`); `te_pa_gp_ai_treaty` (company scope: `create_treaty` of `corporate_concessions`, source the grantor, target the home, `inputs = { { company = this } }`, `binding_period = { years = 5 }`, then `te_pa_gp_keep`).
- Produces: `te_pa_ai_withhold_protection`: 24 when the home lacks `corporate_charters` and the target isn't decentralized; 25 when neither `te_pa_cc_treaty_ok` nor `te_pa_gp_ai_presses` holds; else 0.

- [ ] **Step 1: Write the failing tests:** `test_an_ai_promises_only_what_it_can_deliver` (the value's two codes and reads); `test_an_ai_signs_with_an_ai_grantor` (`te_pa_gp_open` and `te_pa_gp_monthly` call `te_pa_gp_ai_treaty` under `scope:te_pa_home = { is_ai = yes }`; the effect reads `te_pa_cc_treaty_ok = yes` before `create_treaty`); `test_an_ai_presses_a_player_host_in_the_last_year` (`te_pa_gp_monthly`'s AI branch calls `te_pa_gp_press` when phase 1, `te_pa_gp_left_value <= 12`, the grantor `is_ai = no` and `te_pa_gp_ai_presses = yes`); `test_an_ai_in_the_avenge_clock_presses_or_breaks` (today's `te_pa_rd_ai_presses` logic on the firm).
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement**, the `create_treaty` and `can_create_treaty` kept identical (a comment says so, as `te_pa_rights_ai_treaty` does; a test compares the two blocks).
- [ ] **Step 4: Run** the file and `test_private_actors_moves.py`. Expected: PASS.
- [ ] **Step 5: Commit** "Protection pledge: AI homes promise only what they can deliver".

### Task 6: One family of pledge entries: four kinds, six slots (§ 8, § 9)

**Files:**
- Modify: `scripts/generators/private_actors_config.py` (`PLEDGE_JE_SLOTS = 6`), `scripts/generators/gen_private_actors.py` (a per-slot `te_pa_pje_kind_name_<n>` custom loc by `var:te_pa_pje_kind_<n>`), then regenerate
- Modify: `common/journal_entries/je_te_pa_pledges.txt` (six copies; text branches; a fourth outcome; a second button)
- Modify: `common/scripted_buttons/te_pa_pledge_je_buttons.txt` (six extends; six `te_pa_pje_demand_<N>`)
- Modify: `common/scripted_effects/te_pa_pledge_je_effects.txt` (take kinds 3 and 4; refresh copies per kind; extend kinds 3 and 4; new `te_pa_pje_demand`), `common/scripted_triggers/te_pa_pledge_je_triggers.txt` (`te_pa_pje_lost`, `te_pa_pje_can_extend` per kind, `te_pa_pje_tracked`, `te_pa_pje_holds`)
- Modify: `common/scripted_effects/te_pa_rights_effects.txt` (`te_pa_rights_keep` / `_break` / `_lapse` mark `te_pa_pje_end = { KIND = 3 HOW = 1|2 }`; extension field `te_pa_rp_ext`, dropped in `te_pa_rp_drop`, halving `te_pa_conn_after_rp_kept`'s gain)
- Modify: `localization/english/te_journal_entries_l_english.yml`
- Test: update `test_private_actors_pledge_je.py`

**Interfaces:**
- Consumes: Task 2's and 3's `te_pa_gp_*`; the rights pledge's `te_pa_rp_*`.
- Produces: slot copies on the country, `te_pa_pje_st_<N>` (the state), `te_pa_pje_ctry_<N>` (the grantor in phase 1, the taker in 2 and 3; the rights pledge's grantor), `te_pa_pje_phase_<N>`; `te_pa_pje_end_<N>` 1 kept, 2 broken, 3 honored; kinds 1 law, 2 organization, 3 rights, 4 protection.

- [ ] **Step 1: Update the failing tests** in `test_private_actors_pledge_je.py`: `test_add_only_with_four_outcomes` (outcome count 4, `var:te_pa_pje_end_1 ?= 3` present, `te_pa_pje_close = { N = 1 }` ×4); `test_one_entry_and_two_buttons_a_slot_identical_but_for_the_number` (extends and demands, six of each); `test_the_effects_cover_every_slot` (unchanged, now six); `test_every_kind_is_taken` (`te_pa_pje_month` takes `te_pa_rp_state` holders with `KIND = 3` and `te_pa_gp_until` holders with `KIND = 4`); `test_rights_and_protection_mark_their_ends` (the HOW values in `te_pa_rights_keep`/`_break` and Tasks 2-3's effects); `test_the_demand_button` (`te_pa_pje_demand_1` visible only for `var:te_pa_pje_kind_1 ?= 4`, its `possible` reads `te_pa_gp_can_press` on `var:te_pa_pje_1`, its effect `te_pa_pje_demand = { N = 1 }`); `test_the_extension_by_kind` (kind 4 only in phase 1; kind 3 sets `te_pa_rp_until` on and `te_pa_rp_ext`).
- [ ] **Step 2: Run** `timeout 300 .venv/bin/python -m pytest test_private_actors_pledge_je.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement.** Kind 4's extension moves `te_pa_gp_until` on by `te_pa_pl_ext_months`, sets `te_pa_gp_ext` and calls `te_pa_gp_mark_slot`, so the guarantee follows the new deadline. Then `.venv/bin/python scripts/generators/gen_private_actors.py` and `.venv/bin/python scripts/generators/gen_private_actors.py --check` (expect "current"). Status text, one `triggered_desc` a kind and phase, keys `je_te_pa_pledge_<N>_rights`, `_protect`, `_protect_avenge`, `_protect_wait` beside the existing four; the title `Pledge: [ROOT.GetCountry.GetCustom('te_pa_pje_kind_name_<N>')]` with names "Promised Enactment", "Investment Rights", "A Protected Concession".
- [ ] **Step 4: Run** `test_private_actors_pledge_je.py test_private_actors_rights.py test_gen_private_actors.py`. Expected: PASS.
- [ ] **Step 5: Commit** the generator, its outputs and the script together: "Pledge entries: investment rights and protection join the law pledges, six slots".

### Task 7: The player's text (§ 10)

**Files:**
- Modify: `localization/english/te_events_l_english.yml` (`te_pa.140.d_country`, `.d_lost`; `te_pa.143.*`), `localization/english/te_miscellaneous_l_english.yml` (`te_pa_pr_back_tt`, `te_pa_ledger_verb_135`–`137`, `_140`, `_151`, `te_pa_gp_due` notice, `te_pa_why_24`/`25`), `localization/english/te_journal_entries_l_english.yml`
- Modify: `i18n/<language>/tm/` per `i18n/README.md`
- Test: `scripts/analysis/check_loc_style.py --check`, `flavor_forms.py --check`, `loc_coverage_audit`

- [ ] **Step 1:** Invoke the `event-text` skill for `te_pa.140`'s two descriptions (they state Back's terms in the text: Involvement +1,500 in the region at once, the concession's Trouble −30 while the pledge holds, relations with the host −20, and the promise: a Corporate Concessions treaty within five years or moving against the host), `te_pa.143`'s four causes and flavors (a drive-out reads as a rival firm's win, not a governor's order), and the journal entries' texts (the spec § 9 sketch is the model).
- [ ] **Step 2:** `python3 scripts/analysis/check_localization_files.py && python3 organize_loc.py && python3 scripts/analysis/check_loc_style.py --check && python3 scripts/analysis/flavor_forms.py --check`. Expected: no failures.
- [ ] **Step 3:** Translate the branch's new and changed keys (`i18n/README.md`: prepare `--files`, reuse sibling TM lines, merge, expand).
- [ ] **Step 4: Commit** "Protection pledge and pledge entries: the player's text, with translations".

### Task 8: Docs, play-test rows and the player guide

**Files:**
- Modify: `docs/systems/mod_systems/private_actors.md` (§ Pulled Abroad: Back, "The redress" → "The pledge", ledger codes 135–137; § Politics at Home's journal paragraph; § Legal Bases: basis 4 via the overlord), `docs/systems/mod_systems/treaties.md` § Corporate Concessions
- Modify: `docs/testing/private-actors-playtest.md` (rows: `cc_demand_play`; the entry's title renders the kind; two buttons show; whether a grantor without Corporate Charters can grant the article, with the spec § 12 fallback)
- Modify: `docs/player_guide/03-economy.md` ("Pulled abroad", the petitions table's investment-rights and protection rows, the law pledge's journal paragraph, "Concessions abroad"), then `timeout 300 .venv/bin/python scripts/build_player_guide.py`
- Test: `test_mod_systems_index.py`, the guide lint in preflight

- [ ] **Step 1:** Write the doc and guide changes, at the depth the guide already has (CLAUDE.md, "Keep the player guide current").
- [ ] **Step 2:** Build the PDF; run `timeout 300 .venv/bin/python -m pytest test_mod_systems_index.py -q`. Expected: PASS.
- [ ] **Step 3: Commit** the chapter and the PDF together: "Docs and player guide: protection as a treaty pledge, pledge entries".

### Task 9: The gate

- [ ] **Step 1:** `python3 scripts/analysis/scripted_effect_budget.py`. Expected: at or under 6,180.
- [ ] **Step 2:** `git grep -n "te_pa_rd_\|play_from_script\|te_pa_debug_play_" -- common events localization docs '*.py'`. Expected: no output except history in `docs/superpowers/`.
- [ ] **Step 3:** `timeout 1500 .venv/bin/python scripts/preflight.py`. Expected: every check green; fix what fails by what it prints, commit each fix by theme.
- [ ] **Step 4:** Push and open the PR (target `main`): body with the spec link, the owner's decisions, the designer's calls (spec § 14), the self-checks and play-test rows, and the "Player guide" line naming `03-economy.md`.
