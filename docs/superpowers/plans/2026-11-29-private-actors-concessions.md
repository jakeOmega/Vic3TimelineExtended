# Private Actors Second Pass: Concessions Implementation Plan

> **For agentic workers:** each task below goes to one Opus subagent on the branch named under **Where**. Read the
> spec sections a task names and the code it modifies before writing anything. This plan fixes names, storage,
> interfaces and the tests that prove each task; it does not repeat the spec's reasons. Steps use checkbox
> (`- [ ]`) syntax for tracking. A call this plan made where the design is silent is marked **P<n>**; its reason is
> under Notes for the coordinator.

**Goal:** A concession stands on a legal basis its firm's country holds in the host, pays its firm in privilege the
host's budget shows, draws investment to its state, and decays when its basis goes. A firm can petition for a basis
it lacks, and Corporate Concessions grants one firm a basis of its own.

**Spec:** `docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md` § 6.5 (track 3), with § 6.3's
ceiling table, § 7 facts 2, 3 and 7, §§ 8–9 and § 11's calls 4–8, 17, 18. The system as built:
`docs/systems/mod_systems/private_actors.md`. The first two tracks' plan,
`docs/superpowers/plans/2026-11-28-private-actors-second-pass.md`, is the model for format and constraints.

**Architecture:** one track, one pull request, eight tasks. C1 and C2 decide where a concession may stand and what
happens once it may not. Then two lines run side by side: **A** (C3 privilege and trade, C4 the draw) changes what
a concession yields; **B** (C5 the petition for rights, C6 Corporate Concessions) adds ways to get a basis. C7 puts
the new figures on the window, the Abroad section and the state card; C8 writes the docs, guide and play-test list.
The seam is the slot table under Global Constraints.

**Tech stack:** Paradox script (Victoria 3 1.15.2); `scripts/generators/gen_private_actors.py` with
`private_actors_config.py`, `gen_budget_breakdown.py`, `gen_nation_tab.py`, `gen_ai_probe.py`; pytest over the
parsed script; `organize_loc.py`; `scripts/preflight.py`.

**Who does what** (as the first plan): the coordinator dispatches each task to an Opus subagent, reads every diff,
merges line B into line A, and alone launches the game. A subagent commits by path, pushes once its first piece
stands, and ends with a report (what it built, deviations and why, self-checks added, what it could not verify).

**Where:**

| Work | Worktree | Branch | Base |
|---|---|---|---|
| C1, C2, line A, C7, C8 | `/home/jakef/src/vic3te-pa-conc` | `pa-concessions` | `pa-window` at its head when C1 starts (or `origin/main` once the first two tracks merge), plus this plan |
| Line B (C5, C6) | `/home/jakef/src/vic3te-pa-conc-b` | `pa-concessions-b` | `pa-concessions` after C2 |

Sparse worktrees made by the coordinator (`docs/guides/git_workflow.md`, "Parallel checkouts"), rerere on.
`pa-concessions-b` merges into `pa-concessions` after C4 and C6, before C7; `organize_loc.py` and the generators
then run once more on the merge and their output is committed.

**Order:** C1 → C2 → (A: C3 → C4) ∥ (B: C5 → C6) → merge → C7 → C8. Files both lines touch, each in its own block:
`te_pa_core_effects.txt` (C3: `te_pa_retain_quarter`, `te_pa_tally_year`, one call in `te_pa_quarter`; C5: one call
in `te_pa_monthly`), `te_pa_trust_effects.txt` (C3: the comment over `te_pa_income`; C5: the act lists),
`docs/testing/private-actors-playtest.md` (one Self-checks row each from C3, C4, C5, C6), and the loc files.

## Notes for the coordinator

**What the design asks that the code makes hard**
- **Privilege against upkeep.** The target (strength 50 worth a tenth of the firm's retained earnings) is about £71
  a year for the median firm (1836 pounds; median 707), against £80 a year of upkeep (£20 a quarter). A median
  concession at 50 with four owned levels earns about 90% of its upkeep, and under Corporate Concessions or the
  open world (the flat rate, a third) much less: a concession costs most firms Funds. The plan keeps the design's
  target (C3's guesses and balance test); the alternative is to size the rates against upkeep.
- **The draw speeds every builder in the state.** Script cannot place foreign levels (§ 10), so construction
  efficiency speeds the host's government and investors too. The design accepts it ("the host gains"); C4's
  self-check logs the state's levels for a read a year on.
- **Construction efficiency exists for 14 groups only** (vanilla's 10, the mod's `bg_power`, `bg_clean_power`,
  `bg_high_tech`, `bg_ship_construction`). A type whose chain reaches none draws nothing; C4 pins that list.
- **Foreign Investment IV and V.** The bloc basis reads tiers 3–5 (tiers replace the one below). Vanilla's
  `acquire_monopoly_for_company` reads tier 3 alone, so the mod's tiers 4 and 5 lose its bloc route: a side
  finding for an issue, not this track.
- **The pledge's list.** The design says "any basis there", then lists three (treaty, article, subject). P18.
- **First-version saves:** three of the owner's four concessions have no basis; each writes line 160 once at its
  first quarter and decays, as the design expects.
- **Corporate Concessions' company is the target's.** The plan takes the treaty docs' convention (a valid
  trigger's root is the source, `scope:other_country` the target); the one precedent, `102_seize_company.txt`,
  reads `root`. If the window offers no target company, fact 3 is "no" and C6's fallback applies.
- **The host pays a quarter behind** its firms' payments: each country keeps its own quarter counter (P11).

**The plan's calls** (one line of reason each)
- P1. The bloc basis adds +20 like a subject or treaty: it licenses the same real investment.
- P2. The bloc basis reads Foreign Investment 3–5: tiers 4 and 5 restate the lower-rank investment rule.
- P3. A decentralized host reads only the frontier basis: it has no treaties or bloc, and a post is its only kind.
- P4. Closed applies to kind 1 hosts and removes only basis 5 and new openings: the design's words; 1–4 stand.
- P5. The home's player is notified when a basis is lost, not regained: only the loss calls for action.
- P6. Line 160 on unset → 0 (each first-version slot without a basis gets one line); 161 only on a set 0 → >0.
- P7. No upkeep without a basis: it decays at the unpaid rate anyway; upkeep would bill for nothing.
- P8. No privilege and no draw without a basis: what the basis licensed goes with it.
- P9. The ask is kept only when its site ranks above the best site with a basis; the firm still opens where it can.
- P10. No self-check on the regional-headquarters read: a wrong read only loses a preference (play-test 203).
- P11. Firm paid at its slot quarter, host charged from its own quarter's sum: one refresh site; the lag accepted.
- P12. Concession Privileges in Energy and Industry Programs: the relief line's; a new category reflows every Breakdown.
- P13. Named `te_pa_cn_host_privileges`: `gen_nation_tab.py` files `te_pa_concession_*` as state modifiers.
- P14. Real-investment bases pay the larger of the two figures: else rights with nothing owned earn below the open world.
- P15. Frontier trade is its own source `trade`: the page must show it as new money, apart from privilege.
- P16. The family's throughput lines go in C4 with the draw: the generator changes the family once.
- P17. Draw groups from `Sector.plain`, as the laboratory: a flagship's group would speed others' buildings.
- P18. Any basis keeps a rights pledge: the design says "any basis" and the firm can open under each.
- P19. Rights pledges in `te_pa_rp_*`, not `te_pa_pl_*`: a firm may hold both, and `te_pa_pl_kind` is the law's.
- P20. A kept pledge opens at once if the firm has the Funds, else at its next turn: it grants the right, not money.
- P21. A broken rights pledge costs what a broken law pledge does: "counts as a refusal", one size for one breach.
- P22. Only an AI home makes the treaty (`is_ai = yes`): a player negotiates their own, and would not have signed it.
- P23. Rights asked only of kind 1 hosts: a frontier's basis is the home's own law and interest.
- P24. A quiet row writes basis −1, "not disclosed": a basis names the home or the firm, which a quiet row hides.
- P25. The Corporate Concessions self-check runs from `te_pa_rights_monthly`: keeps line B out of `te_pa_quarter`.
- P26. No self-investment chance (refines § 11 call 17): it sets the workforce's share of new levels, the wrong kind.
- P27. A new `## Legal Bases and Privilege` section in the system doc with an index row: one place to read it.

**Engine facts nobody has verified**
1. `create_treaty` of `foreign_investment_rights` from script (fact 2): self-check `rights_treaty` (C5);
   `te_cede_state_by_treaty` is the shape's precedent with another article.
2. A state's building-group construction efficiency reaching investment (fact 7): `concession_draw` (C4) reads the
   sum; the levels a year on are data for the owner.
3. The treaty window offering the target's company (fact 3): largely answered by 102's visible company input;
   `cc_names_firm` and play-test 210 settle it.
4. `input_company` compared with a company scope in an article scope: `cc_names_firm` (C6).
5. `"levels_owned_by_country(scope:te_pa_home)"` as a value (precedent only the `fraction_of_` form,
   `nuclear_raze_values.txt`): C3's `cn_privilege_cost` logs the owned-level count it saw.
6. `every_scope_regional_hqs` yielding buildings with a `state` link: play-test 203.
7. A hand-written country modifier's `country_expenses_add` and Breakdown mirror: `cn_privilege_cost` (C3).
8. `modifier:` reading a state's sum of a building-group field: `concession_draw` (C4) itself.

## Global Constraints

Carried over unchanged from the first plan: everything behind `te_pa_on`; secrecy against the state; never
hand-edit a generated file; every number a named first guess; a call passes exactly its callee's `$X$`; the
dynamic-modifier pattern; self-checks with a play-test row and fallback; first-version saves run clean (unset reads
as its fallback); American English loc then `organize_loc.py`; one BOM, tabs; commits by path, signed
`Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`; `PY=/home/jakef/src/Vic3TimelineExtended/.venv/bin/python`;
`timeout 300 $PY -m pytest test_<name>.py -q` per file and `timeout 600 $PY scripts/preflight.py --changed
--jobs 8` before handing back; the player guide with its PDF; scratch under `/mnt/d/vic3te-data/pa-second-pass/<task>/`.

This track adds:
- **No test, audit, lint, preflight, generator or `organize_loc.py` while
  `/mnt/d/vic3te-data/pa-second-pass/GAME_RUNNING` exists.** Write the code, commit it, and report the gate as not
  run; the coordinator runs it once the game ends. A subagent never launches the game.
- **A new slot field rides the slot** in its task's commit: `te_pa_cn_load`, `_save`, `_unload`, `_w_copy` and
  `te_pa_cn_slot_drop` (C1's `test_every_slot_field_rides_the_slot` holds a `FIELDS` list C2 and C3 extend). Every
  `te_pa_ab_` field is written in `te_pa_abroad_effects.txt` (`test_every_abroad_field_the_page_reads_is_written`).
- **This track's numbers:** ledger 160–161 (C1), 162–165 (C5), 166–179 free; why codes 17–20 (C5); expulsion reason
  5 (C3); event `te_pa.160` (C5). A ledger code has a `te_pa_ledger_line` branch, loc `te_pa_ledger_verb_<code>`, a
  `PA_LEDGER` row in `gen_ai_probe.py` and that generator's rerun.
- **Money** is the firm's pounds, scaled by `te_pa_world_factor_value` as upkeep is. Rates are named per quarter at
  strength 100 in 1836 pounds; a slot stores weekly figures (a budget's unit); a firm is paid
  `te_pa_cn_weeks_quarter` (13) weeks of them a quarter.

### The seam: basis codes and new fields

| Code | Basis | Trigger (state scope) | Ceiling term | Pays |
|---|---|---|---|---|
| 0 | none | | 0 | nothing; decays (C2) |
| 1 | host is a subject of the home | `te_pa_cn_b_subject` | `te_pa_ceiling_cn_legal_rights` 20 | privilege: owned levels, or flat if larger (P14) |
| 2 | a `foreign_investment_rights` article, source host, target home | `te_pa_cn_b_treaty` | 20 | the same |
| 3 | same bloc on Foreign Investment 3–5, host of lower rank | `te_pa_cn_b_bloc` | 20 (P1) | the same |
| 4 | a `corporate_concessions` article, source host, target home, naming this firm | `te_pa_cn_b_cc` | `te_pa_ceiling_cn_legal_cc` 10 | privilege: flat |
| 5 | home has `globalization`, host not closed | `te_pa_cn_b_open` | `te_pa_ceiling_cn_legal_open` 0 | privilege: flat |
| 6 | decentralized host; home not on `law_no_colonial_affairs`, interest in the region | `te_pa_cn_b_frontier` | 0 | frontier trade |

| Slot `te_pa_c<N>_` / work `te_pa_cn_w_` | Row `te_pa_ab_` | Meaning | Task |
|---|---|---|---|
| `basis` | `basis` | the code, read every quarter; −1 on a quiet row (P24) | C1 |
| `came` | | 1 came for its main building, 2 for its input's maker; unset reads 1 | C2 |
| `st` (exists) | `st` | adds 3: no basis | C2 |
| `pw`, `tw` | `pw`, `tw` | privilege a week (the host's cost, the firm's income); frontier trade a week | C3 |
| | `legal` | the ceiling's legal term | C7 |

Elsewhere: on the firm `te_pa_cn_ask` (a state) and `te_pa_cn_ask_host` (C2), `te_pa_rp_state`, `_host`, `_until`,
`_reminded` (C5); on its row `te_pa_r_inc_trade` (C3); on a country `te_pa_cn_priv_wk` and the modifier
`te_pa_cn_host_privileges` (C3). Transient state variables `te_pa_cn_basis_now` and `te_pa_cn_rhq_of` are removed
by the effect that writes them.

## Review Focus

1. **A host that becomes a subject, then breaks free:** its basis reads 0 at the next quarter, its line is written,
   and the concession buys nothing, decays, carries +30 Trouble, and pays and draws nothing. Pinned in C2
   (`test_a_basis_that_ends_stops_buying_and_decays`) and C3 (`test_no_privilege_without_a_basis`).
2. **A treaty that ends in the opening month:** the opening's basis is never trusted past a quarter. Pinned in C1
   (`test_the_basis_is_read_every_quarter_before_the_strength_step`).
3. **Two firms of one home in one state, one under Corporate Concessions:** only the named firm reads basis 4.
   Pinned in C1 (`test_the_cc_basis_names_the_firm`).
4. **A host that cannot pay** (an empty treasury, a decentralized nation): the host pays only through its budget,
   so an empty treasury is ordinary debt; a frontier pays new trade money, no privilege. Pinned in C3
   (`test_the_host_pays_only_through_its_budget`, `test_a_frontier_pays_trade_not_privilege`).
5. **The rule switched off with Concession Privileges on a budget:** the teardown removes it. Pinned in C3
   (`test_the_teardown_takes_the_privileges`).

---

### Task C1: Legal bases, closure and the ceiling's legal term

**Spec:** § 6.5 "Where one may open", "Closed"; § 6.3's ceiling table.

**Files:**
- Modify: `common/scripted_triggers/te_pa_abroad_triggers.txt`, `common/script_values/te_pa_abroad_values.txt`,
  `common/scripted_effects/te_pa_abroad_effects.txt`, `common/customizable_localization/te_pa_custom_loc.txt`,
  `common/messages/te_pa_messages.txt`, `scripts/generators/gen_ai_probe.py` (rerun), loc
- Test: `test_private_actors_basis.py` (new); pins in `test_private_actors_strength.py` (line 220) and
  `test_private_actors_abroad.py` (the search, `site_ok`); `test_ai_probe.py`

**Interfaces:**
- The six triggers in the seam table, state scope, each reading `scope:te_pa_cn_bhost` (the owner),
  `scope:te_pa_cn_bstate`, `scope:te_pa_home` and `scope:te_pa_cn_firm`. `_treaty` is `te_pa_cn_rights` with
  `scope:te_pa_cn_bhost` (keep `te_pa_cn_rights` for the price). `_bloc` takes vanilla's
  `acquire_monopoly_for_company` form: `scope:te_pa_home.power_bloc ?= { ... }`, an OR of the three principles,
  `any_power_bloc_member = { this = scope:te_pa_cn_bhost }`, the host's `country_rank` below the home's. `_cc`: an
  article in the host's treaties, `has_type = corporate_concessions`, source the host, target the home,
  `input_company ?= scope:te_pa_cn_firm`. `_open`: `has_technology_researched = globalization` on the home and the
  host not closed. `_frontier`: `te_pa_cn_ceiling_value`'s interest form on `scope:te_pa_cn_bstate`.
- `te_pa_cn_host_closed = { HOME }` (country scope, the host): `te_pa_cn_trade_closed`,
  `te_pa_private_ownership_ended`, or `has_diplomatic_pact = { who = $HOME$ type = embargo }` (no `is_initiator`,
  so either direction).
- `te_pa_cn_basis_code` (value): `value = 0`, then one `if`/`else_if` chain: `te_pa_cn_b_frontier` gives 6; a
  decentralized `scope:te_pa_cn_bhost` gives 0; then `_subject` 1, `_treaty` 2, `_bloc` 3, `_cc` 4, `_open` 5. The
  first match wins, so the largest ceiling term and the real-investment rate come first.
- `te_pa_cn_basis_write` (effect, state scope; needs `scope:te_pa_home`, `scope:te_pa_cn_firm`): saves `this` as
  `te_pa_cn_bstate` and `owner` as `te_pa_cn_bhost`, sets `te_pa_cn_basis_now`; the caller removes it. Only it
  evaluates the code.
- `te_pa_cn_basis_read = { N }` (state scope, slot loaded; the slot quarter has saved the firm and home): the
  write, copied to `te_pa_cn_w_basis`; lines 160/161
  under P6 through `te_pa_ledger_add` as `te_pa_cn_close` writes its VERB, to each ledger line 120 reaches; on 160
  the notice `te_pa_cn_basis_lost` to the home (P5). In `te_pa_cn_slot_quarter`, after `te_pa_cn_w_kind` is set and
  before `te_pa_cn_strength_step`.
- `te_pa_cn_search_sites`: on each state its limit passes, `te_pa_cn_basis_write`, then `te_pa_cn_site_try` only
  under `var:te_pa_cn_basis_now > 0` and `owner = { NOT = { te_pa_cn_host_closed = { HOME = scope:te_pa_home } } }`
  (closed forbids an opening under any basis). `te_pa_cn_open` writes the code to `te_pa_cn_w_basis`.
- `te_pa_cn_legal_value` (state, slot loaded): 20 for codes 1–3, 10 for 4, else 0; replaces
  `te_pa_ceiling_cn_legal` in `te_pa_cn_ceiling_value`.
- `PA_LEDGER` 160 `("outcome", "loses the legal basis for its concession")`, 161 `("outcome", "regains a legal
  basis for its concession")`.

- [ ] **Step 1: Write the failing tests**: `test_the_basis_code_reads_the_six_bases_in_order` (frontier 6,
  decentralized 0, then 1–5, else 0); `test_the_bloc_basis_reads_every_tier_and_rank` (the three principles, a
  `country_rank` comparison); `test_closed_reads_trade_ownership_and_embargo`; `test_closed_takes_only_the_open_world`
  (of the six triggers only `_open` reads `te_pa_cn_host_closed`; the search reads it for every opening); `test_the_cc_basis_names_the_firm` (Review Focus 3: type,
  source, target and `input_company` against `scope:te_pa_cn_firm`);
  `test_the_basis_is_read_every_quarter_before_the_strength_step` (Review Focus 2); `test_no_site_without_a_basis`
  (each `te_pa_cn_site_try` under the limit, after the write); `test_the_ceiling_reads_the_legal_term` (20, 10, 0,
  and the value added); `test_every_slot_field_rides_the_slot` (`FIELDS = ["basis"]`);
  `test_a_lost_basis_writes_its_line_once` (P6's three cases).
- [ ] **Step 2: Run them (expect each to fail), then implement; rerun `gen_ai_probe.py`; `organize_loc.py`.**
- [ ] **Step 3: Run the four test files and `test_private_actors_moves.py`.**
- [ ] **Step 4: Commit** ("Private Actors concessions: legal bases and closure (C1)") **and push.**

### Task C2: The site preference, the ask, and a basis that ends

**Spec:** § 6.5 "The site", "When the basis ends".

**Files:**
- Modify: `common/script_values/te_pa_abroad_values.txt`, `common/scripted_triggers/te_pa_abroad_triggers.txt`,
  `common/scripted_effects/te_pa_abroad_effects.txt`, `common/scripted_effects/te_pa_strength_effects.txt`,
  `scripts/generators/gen_private_actors.py` (rerun)
- Test: `test_private_actors_site.py` (new); pins in `test_private_actors_abroad.py` (lines 136, 173, 178);
  `test_private_actors_basis.py` (`FIELDS` gains `came`)

**Interfaces:**
- `te_pa_cn_site_order` = `te_pa_cn_site_tier × te_pa_cn_tier_step + 100 / te_pa_cn_site_factor`;
  `te_pa_cn_tier_step` = 1000 (above the 400 the factor's two halvings allow); `te_pa_cn_site_tier` 3 under
  `var:te_pa_cn_rhq_of ?= scope:te_pa_cn_firm`, 2 under `te_pa_gen_cn_owned_levels > 0`, else 1.
- `te_pa_cn_search_sites` first walks `scope:te_pa_cn_firm = { every_scope_regional_hqs = { state ?= {
  set_variable = { name = te_pa_cn_rhq_of value = scope:te_pa_cn_firm } } } }`, and after the state walk the same
  walk removes the marks.
- Generated, one branch per registered type on `scope:te_pa_cn_firm = { is_company_type = company_type:<t> }` as
  `render_power_values` does: `te_pa_gen_cn_owned_levels` (state scope: over the type's plain buildings,
  `every_scope_building = { limit = { is_building_type = <b> } add = "levels_owned_by_country(scope:te_pa_home)" }`)
  and `te_pa_gen_cn_came_levels` (state scope, slot loaded: the level of `s.expand[0]` when `te_pa_cn_w_came` is 1
  or unset, of `plan.input_maker(s)` when 2).
- The ask: a candidate with `te_pa_cn_basis_now` 0 that passes `te_pa_cn_ask_ok` (state: host not closed for the
  home, not decentralized, P23) goes to `te_pa_cn_ask_try` (largest order in `te_pa_cn_ask_best`, the state in
  `scope:te_pa_cn_ask_pick`). After the walk the firm gets `te_pa_cn_ask` and `te_pa_cn_ask_host` when
  `te_pa_cn_ask_best` exceeds `te_pa_cn_best` or there is no pick, else both are dropped (P9). `te_pa_cn_open`
  writes `te_pa_cn_w_came` (2 for goal 1, 1 for goal 5).
- `te_pa_cn_has_basis = { N }` (trigger): `has_variable = te_pa_c$N$_basis` and `var:te_pa_c$N$_basis > 0`.
- In `te_pa_cn_strength_step`, under `te_pa_cn_w_basis ?= 0`: no upkeep charged (P7), `te_pa_cn_str_after_decay`,
  `_st` 3, and `te_pa_cn_strength_buy` not reached. `te_pa_cn_trouble_value` adds `te_pa_cn_t_no_basis` (30) under
  the same test.

- [ ] **Step 1: Write the failing tests**: `test_the_site_order_ranks_tiers_first`;
  `test_the_tier_reads_hq_then_levels_then_goal`; `test_the_hq_marks_are_cleared`;
  `test_the_owned_levels_cover_every_type` (both values have a branch for every registered type; `came_levels`
  picks the main building under 1 and the input maker under 2, against `Plan.building_index`);
  `test_the_ask_needs_a_host_that_could_grant`; `test_the_ask_is_kept_only_above_the_best_site`;
  `test_a_basis_that_ends_stops_buying_and_decays` (Review Focus 1); `test_no_basis_adds_trouble`;
  `test_a_first_version_slot_starts_without_a_basis` (every read of `_basis`, `te_pa_cn_w_basis` and `_came` is
  `?=` or guarded, and the basis is written before the strength step reads it).
- [ ] **Step 2: Run them (expect each to fail), then implement; rerun the generator.**
- [ ] **Step 3: Run the three files and `test_private_actors_strength.py`.**
- [ ] **Step 4: Commit and push.** The coordinator then branches `pa-concessions-b`.

### Task C3: Privilege, the host's cost, frontier trade, the old yields, the expel term (line A)

> **Sizing changed on 2026-11-29, on the owner's word ("Agreed - size against upkeep").** Where this task's text
> below sizes privilege as a tenth of median retained earnings (`te_pa_cn_priv_per_level` 9, the flat rate a
> third of it, the test `test_a_concession_at_50_is_a_tenth_of_median_earnings`), build this instead: a
> concession's privilege a quarter is **its own upkeep that quarter at its strength** (the strength rules' upkeep
> value for the slot, before a Restrained firm's multiplier, so a posture does not raise what the host pays)
> **times a multiple**: `te_pa_cn_priv_mult_base` 0.75 with no real property behind it, rising linearly with the
> home investors' levels of the firm's building types in that state (`te_pa_gen_cn_owned_levels`, only under a
> real-investment basis, codes 1 to 3) to `te_pa_cn_priv_mult_full` 1.5 at `te_pa_cn_priv_levels_full` 4 levels
> or more. Without a basis: 0 (P8). The host's weekly cost is still the sum of what its concessions pay. The
> balance test becomes `test_privilege_is_sized_against_upkeep`: at strengths 25, 50 and 100 the pay equals the
> upkeep times the multiple; with four owned levels it exceeds the upkeep; with none it is below it. The design's
> § 6.5 "What it yields" has the rule. A trading post's frontier trade (P15) is sized the same way against its
> own upkeep, at `te_pa_cn_trade_mult` 0.5.


**Spec:** § 6.5 "What it yields", "A trading post pays", "What the host gets" (the lean term); § 11 calls 6, 18.

**Files:**
- Modify: `common/script_values/te_pa_abroad_values.txt`, `te_pa_core_values.txt`, `te_pa_strength_values.txt`;
  `common/scripted_effects/te_pa_abroad_effects.txt`, `te_pa_core_effects.txt`, `te_pa_trust_effects.txt` (the
  comment over `te_pa_income`); `common/static_modifiers/te_pa_modifiers.txt`;
  `scripts/generators/gen_budget_breakdown.py` (rerun it and `gen_nation_tab.py`); the play-test Self-checks row; loc
- Test: `test_private_actors_privilege.py` (new); pins in `test_private_actors_funds.py` (185–195),
  `test_private_actors_abroad.py` (351), `test_private_actors_scales.py` (405–412); `test_private_actors_basis.py`
  (`FIELDS` gains `pw`, `tw`); `test_nation_tab.py`; the budget breakdown's tests

**Interfaces:**
- Named values (first guesses, 1836 pounds a quarter at strength 100; the working goes in the file's header beside
  the strength header's medians): `te_pa_cn_priv_per_level` 9 (a tenth of median earnings at 50 with four levels),
  `te_pa_cn_priv_flat_per_level` 3, `te_pa_cn_trade_quarter_full` 4, `te_pa_cn_weeks_quarter` 13.
- `te_pa_cn_priv_week_value` (state, slot loaded): 0 without a basis, under a protector's flag (`te_pa_cn_tally`'s
  test) or for kind 2; else str / 100 × the basis figure × world factor / weeks. The figure for codes 1–3 is the
  larger of `te_pa_gen_cn_owned_levels × te_pa_cn_priv_per_level` and `te_pa_gen_cn_came_levels ×
  te_pa_cn_priv_flat_per_level` (P14); for 4–5 the flat figure.
- `te_pa_cn_trade_week_value`: 0 unless kind 2, basis 6 and not quiet; else str / 100 ×
  `te_pa_cn_trade_quarter_full` × world factor / weeks.
- `te_pa_cn_pay_write = { N }` in `te_pa_cn_slot_quarter` before `te_pa_cn_save`: writes `te_pa_cn_w_pw` and
  `te_pa_cn_w_tw`. `te_pa_cn_pay = { N }` in the branch where `te_pa_cn_tally` runs: the firm gets
  `te_pa_income = { AMOUNT = te_pa_cn_priv_paid_value SRC = conc }` (firm scope:
  `scope:te_pa_cn_state.var:te_pa_cn_w_pw` × weeks); a quiet slot's sum is also added to `te_pa_inc_conc_hid_acc`,
  as `te_pa_retain_quarter` tallied `te_pa_ret_conc_hid_value`; trade goes as
  `te_pa_income = { AMOUNT = te_pa_cn_trade_paid_value SRC = trade }`.
- The `trade` source (P15): `te_pa_inc_trade_acc`/`_y` in `te_pa_tally_year`'s K list, `te_pa_r_inc_trade` in
  `te_pa_row_sync`, `trade` in `te_pa_income`'s list of sources.
- `te_pa_cn_host_privileges` in `te_pa_modifiers.txt` (P12, P13): `te_pa_pr_defiance`'s icon, exactly
  `country_expenses_add = 1` and `country_te_budget_expense_energy_industry_add = 1`; loc "Concession Privileges"
  with a `_desc`; a line in `SOURCES["expense"]["energy_industry"]`. Its nation-tab place comes from `SOURCES`.
- `te_pa_cn_host_refresh` (country scope, in `te_pa_quarter` after `te_pa_ab_refresh`): saves itself as
  `te_pa_cn_payer`, sets `te_pa_cn_priv_wk` to 0, walks `every_in_global_list = { variable =
  te_pa_concession_states limit = { owner = scope:te_pa_cn_payer } }` with `te_pa_cn_host_add = { N = 1 }` and
  `{ N = 2 }` (each set slot whose home is not the payer adds its `_pw`), then removes the modifier and adds it with
  `multiplier = var:te_pa_cn_priv_wk` while that is above 0. `te_pa_abroad_teardown` removes the modifier and the
  variable (Review Focus 5).
- Removed: `te_pa_cn_funds_factor` (from `te_pa_funds_year` and `te_pa_ret_rent_value`'s divide),
  `te_pa_cn_funds_full`, `te_pa_ret_conc_value`, `te_pa_ret_conc_hid_value`, with their credit and tally in
  `te_pa_retain_quarter`. `te_pa_cn_yield` stays: Boldness reads it.
- `te_pa_ex_cost_part` = min(`te_pa_ex_cost_max` 0.5, `var:te_pa_cn_w_pw` × 52 / `te_pa_ex_host_gdp` ×
  `te_pa_ex_cost_per_gdp` 500), `te_pa_ex_host_gdp` the host's `gdp` with a floor of 1; added to
  `te_pa_ex_lean_value`. `te_pa_ex_declare_ai` gains `WHY = 5`, "what it costs us", when it is the largest part,
  with its loc where reasons 1–4 have theirs.
- Self-check `cn_privilege_cost`, modelled on `relief_line_cost` (`te_pa_relief_effects.txt`, line 781): armed once
  at the first host refresh with `te_pa_cn_priv_wk` ≥ 1, before the add, storing `want` and `before`
  (`modifier:country_te_budget_expense_energy_industry_add`); read in `te_pa_ex_monthly` at the host's next month.
  OK when `after` ≥ `before` + 0.99 × `want`. It also logs `owned`, the count of slots paying at the owned rate
  (fact 5). Fallback: a monthly `add_treasury` of the cost outside the budget, with an `OUTSIDE_THE_BUDGET` line.

- [ ] **Step 1: Write the failing tests**: `test_privilege_follows_the_basis`; `test_no_privilege_without_a_basis`
  (Review Focus 1); `test_a_frontier_pays_trade_not_privilege` (Review Focus 4);
  `test_the_host_pays_only_through_its_budget` (Review Focus 4: no `add_treasury` or `te_pa_spend_funds` in the
  refresh or the pay; the modifier has exactly the two fields; `SOURCES` names it);
  `test_the_host_modifier_follows_the_pattern` (removed before added; the refresh is its only `add_modifier` in
  `common/`); `test_the_teardown_takes_the_privileges` (Review Focus 5); `test_privilege_is_paid_as_concessions_income`;
  `test_trade_is_its_own_source`; `test_the_old_yields_are_gone` (no reference left in `common/`);
  `test_the_expel_lean_counts_the_cost`; `test_a_concession_at_50_is_a_tenth_of_median_earnings` (0.5 × 4 ×
  `te_pa_cn_priv_per_level` × 4 within 25% of 70.7; a balance guideline, moved deliberately under an "Intended
  balance" note in the PR).
- [ ] **Step 2: Run them (expect each to fail), then implement; rerun `gen_budget_breakdown.py` and
  `gen_nation_tab.py`; add the self-check row; `organize_loc.py`.**
- [ ] **Step 3: Run the new file, the pinned files, `test_nation_tab.py`, `test_budget_breakdown*.py` and
  `test_private_actors_protect.py`.**
- [ ] **Step 4: Commit and push.**

### Task C4: The draw of investment (line A, after C3)

**Spec:** § 6.5 "What the host gets"; § 7 fact 7; § 11 call 17.

**Files:**
- Modify: `scripts/generators/gen_private_actors.py`, `private_actors_config.py` (rerun),
  `common/scripted_effects/te_pa_abroad_effects.txt`, `common/script_values/te_pa_card_values.txt`, the play-test
  Self-checks row
- Test: `test_private_actors_draw.py` (new); pins in `test_private_actors_abroad.py` (232) and
  `test_private_actors_state_card.py` (63); `test_private_actors_generator*.py`

**Interfaces:**
- `NUMBERS["concession_throughput"]` becomes `NUMBERS["concession_draw"]` = 0.2 (a first guess); the generated
  `te_pa_gen_concession_throughput` becomes `te_pa_gen_concession_draw`.
- `Plan.draw_groups(s)`: for each building in `s.plain` (P17), the nearest group in `Data.group_chain(b)` whose
  `building_group_<bg>_construction_efficiency_add` is in `registered_types()`, deduped in a stable order;
  `Plan.drawless_types()` lists the types with none.
- `render_static_modifiers` gives `te_pa_concession_<type>` one `building_group_<bg>_construction_efficiency_add =
  <draw>` line per draw group and no throughput lines (P16).
- `te_pa_cn_mult_write` writes 0 unless `te_pa_cn_has_basis = { N }`, as it does for a quiet slot (P8).
- `te_pa_gen_cn_draw_read` (generated, state scope, a branch per type): the type's first draw group's
  `modifier:building_group_<bg>_construction_efficiency_add`.
- Self-check `concession_draw`: armed once in `te_pa_cn_state_monthly` at the first slot with a basis whose
  multiplier is at least 0.5, storing `want` (mult × draw), `before` and the state's levels of that group; read at
  the state's next month, OK when `after` ≥ `before` + 0.99 × `want`. Twelve months on, an info line
  `TE_PA_INFO concession_draw_levels` logs the levels again. Fallback: no draw (`concession_draw` 0; the card hides
  the figure at 0).

- [ ] **Step 1: Write the failing tests**: `test_the_draw_replaces_throughput`; `test_every_draw_group_is_registered`;
  `test_the_draw_groups_are_the_types_groups` (two config types, worked out from `Data.group_chain` in the test);
  `test_types_with_no_draw_are_listed` (pins `drawless_types()`); `test_no_draw_without_a_basis`;
  `test_the_card_reads_the_draw`.
- [ ] **Step 2: Run them (expect each to fail), then implement; rerun the generator; `organize_loc.py`.**
- [ ] **Step 3: Run the files above and the modifier-validity audit (`$PY scripts/run_audits.py`, its registry id).**
- [ ] **Step 4: Commit and push.**

### Task C5: The petition for investment rights (line B)

**Spec:** § 6.5 "The petition for investment rights"; § 7 fact 2; § 11 call 8. The frame:
`te_pa_moves_effects.txt`'s "ADDING A KIND" steps 1–9.

**Files:**
- Create: `common/scripted_effects/te_pa_rights_effects.txt`, `common/scripted_triggers/te_pa_rights_triggers.txt`,
  `common/script_values/te_pa_rights_values.txt`
- Modify: `te_pa_moves_effects.txt` (`te_pa_move_end`, `te_pa_move_answer_now`), `te_pa_moves_values.txt`,
  `te_pa_trust_effects.txt` (the two act lists), `te_pa_core_effects.txt` (one call), `te_pa_custom_loc.txt`
  (`te_pa_ledger_kind`, `te_pa_row_move_kind`, `te_pa_ledger_line` 162–165), `events/te_pa_abroad_events.txt`,
  `common/messages/te_pa_messages.txt`, `scripts/generators/gen_ai_probe.py` (rerun), the play-test Self-checks
  row, loc
- Test: `test_private_actors_rights.py` (new); `test_private_actors_moves.py` (KindTest, EarlyAnswerTest pass);
  `test_private_actors_protect.py` (LegibilityTest: `FOREIGN` gains `create_treaty`); `test_ai_probe.py`

**Interfaces:**
- `te_pa_move_code_rights = 6`; `te_pa_move_end`'s branch `te_pa_move_close = { KIND = rights EVENT = te_pa.160 }`;
  `PA_KINDS` gains `"rights"`.
- `te_pa_can_declare_rights` (company): `te_pa_move_open = yes`, `te_pa_can_open_concession_but_money = yes`,
  `has_variable = te_pa_cn_ask`, no `te_pa_rp_state`, the ask's state not the home's. `te_pa_do_declare_rights`:
  `var:te_pa_cn_ask = { save_scope_as = te_pa_move_nom_target }`, then `te_pa_move_nominate = { KIND = rights }`.
  Placed after the law's line in `te_pa_act_inputs` and after the charter's in `te_pa_act_dominance`.
- The answers (company; `scope:te_pa_mv_target` the state). `te_pa_answer_rights_grant`: if the basis already
  stands, `te_pa_rights_keep` at once (the moot grant); else `te_pa_rp_state`, `te_pa_rp_host`, and
  `te_pa_rp_until` (written as `te_pa_pl_until` is, `te_pa_rp_years` 3 on), then, under
  `scope:te_pa_home = { is_ai = yes }` (P22), `te_pa_rights_ai_treaty`. `_stand` and `_refuse` add nothing; the
  frame's line, Grievance and `te_pa_move_again_until` (five years) apply.
- `te_pa_rights_ai_treaty`, the shape of `te_cede_state_by_treaty`, with `scope:te_pa_rp_host_now` the host (the
  target's owner, saved by the grant):

  ```
  if = {
  	limit = {
  		can_create_treaty = {
  			first_country = scope:te_pa_rp_host_now
  			second_country = scope:te_pa_home
  			is_draft = no
  			binding_period = { years = 5 }
  			articles_to_create = {
  				{ article = foreign_investment_rights source_country = scope:te_pa_rp_host_now target_country = scope:te_pa_home }
  			}
  		}
  	}
  	# Keep identical to the can_create_treaty above.
  	create_treaty = { <the same five keys> }
  	<line 165 through te_pa_ledger_add>
  }
  ```
  The years are a literal held to `te_pa_rp_treaty_years` (5) by a test, as `te_pa_pr_col_rights` is. When the
  guard fails, the pledge stands as a player's would.
- `te_pa_rights_monthly` (country, in `te_pa_monthly` after `te_pa_politics_monthly`), over
  `every_company = { limit = { has_variable = te_pa_rp_state owner = root } }`, in this order. **Lapse:** the
  state's owner is not `te_pa_rp_host`: line 164. **Keep:** `te_pa_cn_basis_write` on the state gives more than 0
  (P18): `te_pa_rights_keep` writes 162, adds `te_pa_rp_kept_conn` (10) Connections through the Connections writer
  with `WHY = ev`, and opens through `te_pa_cn_open` when `te_pa_can_open_concession` holds and the state has a free
  slot, else drops `te_pa_cn_again` (P20). **Remind:** six months before, `te_pa_rights_due` once
  (`te_pa_rp_reminded`). **Break:** at the deadline, 163, Grievance +1, `te_pa_conn_set = { TO =
  te_pa_conn_after_pt_refuse WHY = ev }` and `te_pa_rights_broken` (P21). Each ending drops the four `te_pa_rp_`
  variables and `te_pa_cn_ask`.
- `te_pa_ai_lean_rights` (company) sums `te_pa_ai_rp_rank` (+0.5 if the home outranks the host, else −0.5),
  `te_pa_ai_rp_bloc` (+0.5 in the same bloc), `te_pa_ai_rp_rel` (+0.25 at cordial or better, −0.5 at poor or worse)
  and `te_pa_ai_rp_ig` (+0.25 under `var:te_pa_ig_gov ?= 1`). `te_pa_ai_why_rights`: the largest, as why 17 rank,
  18 bloc, 19 relations, 20 the executive's group, each with loc where 11–15 have theirs.
- `te_pa_move_answer_now`'s branch for code 6 takes protection's form: the clear, `te_pa_row_sync`, why 0,
  `te_pa_move_$SHAPE$ = { KIND = rights }`.
- `te_pa.160`: four options (grant, stand, refuse, `te_pa_move_default`), each checking `te_pa_on`; Grant's says the
  three-year pledge in a `custom_tooltip`; it names the firm, the host and the state; `event_image` with
  `unspecific_signed_contract` in `te_pa.120`'s form.
- `PA_LEDGER` 162 `("outcome", "has its government obtain the rights it asked for")`, 163 `("outcome", "is let
  down: its government did not obtain the rights it pledged")`, 164 `("state", "loses its pledge of rights: the
  state changed hands")`, 165 `("outcome", "has its government sign an investment treaty for it")`.
- Self-check `rights_treaty`: armed at the first AI grant whose `can_create_treaty` passed (host, home and date in
  globals); read in `te_pa_rights_monthly` a month later, OK when the host holds a `foreign_investment_rights`
  article with source the host and target the home (`te_pa_cn_rights`'s form). Fallback (the design's): an AI's
  Grant weighed only where the home outranks the host, and the right held in script as a state variable read as a
  seventh basis licensing a concession only.

- [ ] **Step 1: Write the failing tests**: `test_rights_asks_for_the_ask`; `test_rights_sits_in_both_lists`;
  `test_grant_is_a_pledge` (with the moot grant); `test_the_pledge_is_kept_broken_or_lapses` (each ending drops all
  four); `test_the_ai_treaty_is_guarded` (identical blocks, the source host, the target home, years equal to
  `te_pa_rp_treaty_years`); `test_the_treaty_is_for_an_ai_home_only`; `test_the_ai_lean_terms`;
  `test_rights_has_its_lines` (162–165 in the custom loc and `PA_LEDGER`, why codes 17–20 with loc); and
  `PA_KINDS[5] == "rights"`.
- [ ] **Step 2: Run them (expect each to fail), then implement; rerun `gen_ai_probe.py`; `organize_loc.py`.**
- [ ] **Step 3: Run the new file, `test_private_actors_moves.py`, `test_private_actors_protect.py`, `test_ai_probe.py`
  and the event-image audit (`--strict`).**
- [ ] **Step 4: Commit and push.**

### Task C6: Corporate Concessions revived (line B, after C5)

**Spec:** § 6.5 "Corporate Concessions, revived"; § 7 fact 3; § 11 call 7.

**Files:**
- Modify: `common/treaty_articles/104_corporate_concessions.txt`; `common/scripted_effects/te_pa_rights_effects.txt`
  (the self-check); its loc (`corporate_concessions`, `_desc`, `_effects_desc`, which leaves
  `te_unused_l_english.yml` through `organize_loc.py`); `README.md` (line 135); `docs/systems/mod_systems/treaties.md`
  (lines 72, 93); `docs/vanilla/treaty_articles_reference.md` (§ "Article 3: Corporate Tax Exemption / Corporate
  Concessions"); the play-test Self-checks row
- Test: `test_private_actors_corporate.py` (new)

**Interfaces:**
- `visible = { te_pa_on = yes }`.
- `company_valid_trigger = { scope:input = { owner = scope:other_country has_variable = te_pa_init } }`: a firm of
  the target with a Private Actors record.
- `can_ratify` keeps its duplicate check and adds
  `scope:source_country = { NOT = { te_pa_cn_host_closed = { HOME = scope:target_country } } }`.
- Removed: `source_modifier`, `target_modifier`. Kept: the cost, `maintenance_paid_by`, the flags (hostile,
  enforceable, renegotiable), `usage_limit`, `non_fulfillment`, `ai`, the wargoal.
- Self-check `cc_names_firm`: `te_pa_cc_check` (country), called at the end of `te_pa_rights_monthly` (P25); armed
  once at the first country that is the source of an in-force `corporate_concessions` article (found by `has_type`
  and `source_country` alone); OK when the article's `input_company` resolves to a company with `te_pa_init` whose
  owner is the target. Fallback: a scripted button on the host's Abroad section granting a named foreign firm the
  right, held in script and read as basis 4.

- [ ] **Step 1: Write the failing tests**: `test_the_article_is_visible_under_the_rule`;
  `test_the_article_names_a_firm_of_the_target`; `test_closed_forbids_ratifying`;
  `test_the_article_carries_no_modifiers` (with the kept keys still there); `test_the_docs_no_longer_call_it_hidden`.
- [ ] **Step 2: Run them (expect each to fail), then implement; rewrite the three docs at their present depth;
  `organize_loc.py`.**
- [ ] **Step 3: Run the new file, the treaty and loc audits through `$PY scripts/run_audits.py`, and
  `test_private_actors_basis.py`.**
- [ ] **Step 4: Commit and push.** The coordinator then merges `pa-concessions-b` into `pa-concessions`.

### Task C7: The surfaces (after the merge)

**Spec:** § 6.5 ("each concession's share is on its card and its Abroad row", "on the state card with its figure",
"named as new money"); § 6.6.

**Files:**
- Modify: `common/scripted_effects/te_pa_abroad_effects.txt` (`te_pa_ab_row_fill`),
  `common/scripted_effects/te_pa_card_effects.txt` (`te_pa_k_cn_line`), `common/script_values/te_pa_window_values.txt`,
  `common/customizable_localization/te_pa_custom_loc.txt`, `gui/te_pa_widgets.gui`, `gui/te_state_panel_widgets.gui`,
  loc
- Test: `test_private_actors_window.py`, `test_private_actors_state_card.py`

**Interfaces:**
- `te_pa_ab_row_fill` copies `basis`, `pw` and `tw` through `te_pa_ab_copy`, and sets `te_pa_ab_legal` =
  `te_pa_cn_legal_value` with the slot loaded; a quiet slot writes `te_pa_ab_basis = -1` (P24).
- `te_pa_ab_basis_name` (custom loc on the row), one branch for each of −1 to 6: `te_pa_basis_hidden`, `_none`,
  `_subject`, `_rights`, `_bloc`, `_cc`, `_open`, `_frontier`.
- The concession row's status `SelectLocalization` gains `te_pa_aw_status_no_basis` for `st` 3;
  `te_pa_page_cn_unsound` counts `st` 3.
- `te_pa_aw_cn_row_money` gains the basis name and the privilege (or trade) a week; the row's tooltip gives the
  ceiling's legal term from `te_pa_ab_legal`. A host's list of foreign concessions shows the privilege as its cost.
- The firm's Funds section gains "Frontier trade (new money)" on `te_pa_r_inc_trade`; the funds-read OR in
  `te_pa_window_values.txt` (near line 427) gains it.
- `te_pa_k_cn_line` sets `te_pa_k_cost` from the slot's `_pw` (the "0 until the Concessions track" comment goes);
  V1 is relabeled as the draw ("Draws investment: +X% construction" on its groups).

- [ ] **Step 1: Write the failing tests**: `test_the_basis_has_a_name_per_code`;
  `test_a_concession_without_a_basis_says_so`; `test_the_card_shows_the_privilege`;
  `test_frontier_trade_is_named_new_money`; `test_a_quiet_concession_hides_its_basis`; the existing
  `test_every_abroad_field_the_page_reads_is_written` must pass.
- [ ] **Step 2: Run them (expect each to fail), then implement; `organize_loc.py`.**
- [ ] **Step 3: `python3 scripts/analysis/check_gui_lint.py`, `python3 gui_reference_audit.py --strict`, the two
  files.** Report the GUI types for the coordinator's `game_qa gui-show`.
- [ ] **Step 4: Commit and push.**

### Task C8: Docs, Help, the play-test list, the guide and the PR body

**Files:** `docs/systems/mod_systems/private_actors.md` (a new `## Legal Bases and Privilege`, and the abroad
section's yields, P27); `docs/systems/mod_systems.md` (the index row); the Help text `te_pa_how_abroad`
(`te_miscellaneous_l_english.yml`, line 11213); `docs/testing/private-actors-playtest.md`;
`docs/player_guide/03-economy.md` and the PDF.

- [ ] **Step 1: The play-test list:** items 201–212 under "### Second pass: concessions (Tasks C1–C6)": 201 a
  subject host's concession shows "Subject" and +20 on the ceiling; 202 a first-version concession without a basis
  (line 160, the status, decay, +30 Trouble, a protection petition); 203 a firm with a regional headquarters abroad
  opens in that state (fact 6); 204 Concession Privileges on the host's budget and in the Breakdown's Energy and
  Industry row; 205 privilege on the firm's page as concessions income, a quiet one's as retained earnings; 206
  frontier trade on a trading post's firm; 207 the card's draw and the state's construction efficiency; 208 a
  rights petition from the box and from the event, Grant's pledge, a kept pledge opening at once; 209 an AI grant's
  treaty; 210 Corporate Concessions in the treaty window naming a firm of the other country, the concession it
  licenses reading basis 4 (fact 3); 211 the rule off, Concession Privileges gone; 212 an embargoing host gets no
  new concession while a treaty concession there stands. Check the four Self-checks rows are present.
- [ ] **Step 2: The system doc and the Help text, at their present depth.**
- [ ] **Step 3: The guide:** in § "Concessions abroad", the bases (a short list), privilege, the draw and frontier
  trade replace the yield bullets, and a basis that ends is added; the petitions table gains "Investment rights";
  the holdings ceiling table (near line 811) gains the legal term. Match the length of the section's neighbors.
  Then `timeout 300 $PY scripts/build_player_guide.py`.
- [ ] **Step 4: The PR body** at `/mnt/d/vic3te-data/pa-second-pass/concessions_pr_body.md`: a Player guide line
  naming § Private actors' subsections, an "Intended balance" note for C3's rates, the play-test items and
  self-checks, and the side finding (vanilla's monopoly article reads Foreign Investment 3 alone).
- [ ] **Step 5: `timeout 1500 $PY scripts/preflight.py` (full) once the game is not running; commit and push.**
