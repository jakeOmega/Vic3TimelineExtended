# Private Actors Phase 2: Regional Blocs — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Subnational Governments as container actors of type 2 (spec § 3): blocs that form and take states by affinity, drawn on a Regional Blocs map (slice a); a national Regional Diversity figure that costs a unitary country and that federal or devolved law, with cooperative blocs, relieves (slice b); the blocs' holdings, aims, verbs, the state's actions against them and their grants (slice c, three PRs); and a view into each bloc's politics: the groups and parties it backs and what holds it together (slice a2, built right after slice a).

**Architecture:** each bloc is a container actor (`te_pa_ca_type` 2, `docs/systems/mod_systems/private_actors.md` § The Container Host) held in one of a country's five **bloc slots** (`te_rb_b1` to `te_rb_b5`, country variables naming the container, as the organizations' identity slots name a movement). A state holds only small numbers: its slot (`te_rb_slot`), its map color and the copies its hover reads. The geography is a country's yearly **bloc refresh** (`te_rb_refresh`): read each incorporated state's profile, fill the ring distances from each bloc, seed or dissolve blocs, assign states, move anchors, recolor. The actors run the chassis's turn and quarter with a bloc branch at each mark Phase 1 left. Everything a map or a hover reads is stored by the refresh (spec § 2.5, "stored reads only").

**Tech Stack:** Paradox script (`common/`), GUI (`gui/`), loc, the Map Room generators, Python tests, an offline assignment model (`scripts/analysis/rb_bloc_model.py`) and the reach analysis (`scripts/analysis/pa_actor_reach.py`).

**Spec:** `docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md` § 3 (all of it), § 2.3, § 2.5 (the Regional Blocs map and its button), § 6 item 3, § 7. Appendix A.1 names the laws. Built on Phase 1, `docs/superpowers/plans/2026-12-09-pa-container-host.md` (#2498).

## Global Constraints

- **Identity bar (spec § 2.3).** Culture is read only by the refresh's affinity term and the seeding score (`te_rb_aff_culture`, `te_rb_profile_culture`), as a generic match with the anchor's stored culture; nothing after assignment reads it (a bloc's aims, stances, verbs and Leverage read its states' economy and politics). `pa_identity_audit.py` gets those two definitions as its only bloc allowance, with the reason; a test fails on any other culture or religion read in `te_rb_*`.
- **Rule parity.** Under `te_private_actors_rule` off: no refresh, no new bloc, the drag and relief modifiers removed at the next pulse (§ The Rule's teardown), the map pick hidden, the records kept; on: the stamps moved by the months off (`te_pa_ca_resume`), the refresh runs at the next pulse.
- **The winner continues the nation.** A revolution's winner takes the blocs through `te_pa_ca_cw_take` (Phase 1); the slot variables and the states' slot numbers come with the merge; the next refresh repairs anything stale. An uprising seeds no bloc while its war runs (`te_pa_ca_may_make`).
- **Design defaults (owner, 2026-10-16).** Soft caps over gates: no law or rank bars blocs outright, the law sets their ceilings. No micromanagement: a law switched off and on keeps the blocs, their holdings and their tenure (the reason behind the answer proposed for question 2).
- **Dynamic modifiers.** One refresh site each, removed before re-added; a state-scoped one from a state pulse (`.claude/rules/script.md`). Every modifier name checked with `/modifier-search` or `scripts/query.py modifier-search` before use.
- **Firms, organizations and the debug actor do not change:** each shared definition a bloc branch touches keeps its other branches' text (test: text equivalence as Phase 1's Task 1).
- **Performance.** The refresh runs once a year per country, staggered by the country's turn month, and only in a country holding at least `te_rb_min_states` incorporated states or a bloc; a ring fill is at most `te_rb_ring_max` passes; no walk of pops (the profile reads the census's stored class counts).

## Decisions (the implementer's, spec § 7)

| Item | Decision |
|---|---|
| Type | `te_pa_ca_type` 2; trigger `te_rb_is_bloc` (`te_pa_is_ca = yes` and `var:te_pa_ca_type ?= 2`) |
| Prefix | `te_rb_` (bloc geography, bloc-only fields, the diversity figure); none in use |
| Slots | country `te_rb_b<n>` (n 1 to 5) the container; the container's `te_rb_n` its slot; `te_rb_cap` the country's bloc count |
| A state | `te_rb_slot` (0 none), `te_rb_col` (1 to 12), `te_rb_is_anchor`, and the hover's copies (`te_rb_h_lev`, `te_rb_h_post`, `te_rb_h_mr`, `te_rb_h_db`) written by the refresh and the bloc's quarter |
| How many | none below `te_rb_min_states` (14) incorporated states; then `min(5, floor(n / 7))` (USA 26 → 3, RUS 38 → 5, TUR and CHI 30 → 4, FRA 19 → 2, BRZ 14 → 2, PRU 13 and GBR 10 → none), first guesses for the model and the soak |
| Seeding | the state of largest weight (population share + GDP share, halves) first; each next seed the state maximizing weight × (ring distance to every existing bloc, capped at `te_rb_ring_max` 4) × (1 + profile distance), so a distant or unlike region seeds and a populous neighbor does not |
| Affinity | Geography: contiguity (a neighboring state of the bloc) +40, else −10 a ring beyond the first, from no ring −40 (soft: never a wall), market area shared +5, eased by `te_rb_geo_ease` with the communications techs (× 0.85 at each of two). Profile: −30 × distance on the class shares (agrarian, industrial, urban), the slave share and, if readable, the landowners' and industrialists' clout. Culture: +15 if the state's plurality culture, +8 if a sizable minority (≥ 20%), is the anchor's stored culture. Stickiness +10 for its current bloc. First guesses, set by the model then the soak |
| Anchor | the bloc's state of largest weight; it moves after `te_rb_anchor_checks` (2) refreshes running at ≥ 1.25 × the anchor's weight; the bloc keeps everything; ledger 723 |
| Dissolve | a bloc under `te_rb_floor` (6% of the country's weight, or one state) at two refreshes running ends (`te_pa_ca_end`); its states join their next best; ledger 724 |
| Displace | at the cap, a region that would seed (weight ≥ 1.25 × the weakest bloc's and 0.01 more) at two refreshes running, the weakest having stood 4 refreshes: the identity slots' rule (`private_actors.md` § Organizations, "The identity slots"); ledger 725 |
| Name | "The <anchor state> Bloc" through `te_pa_ca_name`'s bloc branch (the anchor's state name, read from the actor's stored anchor); distinct within a country since anchors are |
| Map | the next free Map Room selector (94 at writing), Politics group, beside Discrimination; twelve colors by the Power Grids' greedy coloring, the anchor striped white (`map_color_second`), unincorporated states and countries without blocs the pale "none" |
| Ledger | 720–739 slice a; 740–759 slice b; 760–799 slice c1; 800–829 c2; 830–859 c3; slice a2 writes none |
| Leverage | the bloc's fourth reading where a firm has Boldness and an organization Militancy (spec § 3.3), 0–100, from Grievance, extraction (the drag its states bear), distance of its aims from the government's laws, and Entrenchment; slice c1 |
| National Politics tab | spec § 2.4's tab gathers four systems, one of them Phase 3's; it is its own plan. Slice b's Regional Diversity card is a GUI type mounted on the tab's Regional Blocs section and the Private Actors window's country page, so the tab can take it unchanged |

## Questions for the owner (both answered 2026-12-10)

1. **Feudal Contracts** (Appendix A.1). **Answered (owner, 2026-12-10): decentralized without a constitution.** No unitary drag (the center imposes nothing uniform to resist); blocs form at full ceilings, read as the regional magnates; Regional Administration gives back bureaucracy but restores no tax capacity, Laboratories of Democracy are off, and Leverage rests 15 higher. So Feudal → Federal gains tax capacity, laboratories and calmer blocs, and Feudal → Unitary is the centralizer's gamble, paying off only in a uniform country. Alternatives: count it as unitary (drag in full; harsh on Russia, the Ottomans, Austria and every unrecognized country, which all start on it), or as federal (it would then beat Federal, since it carries no constitutional friction).
2. **Unitary countries: no blocs, or weak blocs.** **Answered (owner, 2026-12-10): weak blocs**, informal provincial lobbies at a third of the ceilings, with no Regional Administration give-back and no grants but the Regional Caucus and a petition. The blocs then persist through a change of the state-power law (a law switched off and on loses nothing, the micromanagement default), the map works for every large country, and a unitary player sees in its lobbies' Grievance the regions the drag falls on, which is the case for federalizing. No blocs would be cleaner on the tab but would make and end actors at each law change.

## Review Focus

1. A country under `te_rb_min_states` incorporated states and without a bloc runs exactly as before: no refresh, no variable (test: the refresh's entry gate).
2. **No orphan** (spec § 3.5 item 6): after conquest, a split, a release, a secession or a revolution, every state with `te_rb_slot` > 0 names a slot whose `te_rb_b<n>` is a live bloc of its owner, and every bloc holds at least one state, at the next refresh at the latest; a state that changed owner is cleared at `on_state_owner_change` (test: the on-action calls `te_rb_state_clear`; self-check `rb_no_orphans` counts them once a year).
3. A bloc never takes a firm's or a movement's branch (the reach analysis's container side, Phase 1's Task 3, with `te_rb_*` roots added).
4. The identity bar: culture read only in the two allowed definitions (test, and `pa_identity_audit.py` clean).
5. The map reads only stored state variables and never a container (test: the paint's branch names only `te_rb_col`, `te_rb_is_anchor`, `te_rb_slot`).

---

## Slice (a): forming, assignment and the map — no effects

One PR. Blocs exist, take states, show on the tab, the window and the map; they hold Funds and run the chassis's turn, but nothing they do touches the country (no holding, no modifier, no verb). Live on `main` (not behind a debug switch), so the play-test and the 1836 observer run read the geography.

### Task a1: The offline model (Python first)

**Files:** Create `scripts/analysis/rb_bloc_model.py`, `test_rb_bloc_model.py`. Reads `vanilla_parsed/history/states.json` (owners, incorporation, homelands as the culture proxy), the adjacency file and a weights table it shares with the generator (`scripts/generators/data/rb_weights.py`, the one source the script values are generated from in Task a2).

- [ ] Prerequisite: #2420 (split-state adjacency). The US in 1836 is not split, so the model may start on the region-level file with a printed warning, but the Germany, Austria and Brazil checks wait for #2420. (Done 2026-12-22: the model reads `split_state_adjacency.json`.)
- [ ] The model runs the seeding, assignment, stickiness and anchor rules of the Decisions table over a start, prints each country's blocs, and `--check` asserts the 1836 US gives three blocs: a North (New York's, with New England, New Jersey, Pennsylvania), a South (Virginia's or South Carolina's, with the Carolinas, Georgia, Alabama, Mississippi, Louisiana) and a West of the incorporated Ohio valley (Ohio, Indiana, Illinois, Missouri); Kentucky, Tennessee, Maryland and Delaware may fall either way. The thirteen unincorporated states join by contiguity: Michigan, Wisconsin, Iowa, Minnesota and the plains the West (so it reads as the spec's Frontier/West), Arkansas and Florida the South; none seeds or anchors. Write the test first; it fails; tune the weights until it passes and the other countries' outputs read sensibly (printed in the PR body).
- [ ] Commit.

### Task a2: The profile, the refresh and the bloc actor (script)

**Files:** Create `common/scripted_effects/te_rb_effects.txt`, `common/script_values/te_rb_values.txt` (generated part from `rb_weights.py` by `scripts/generators/gen_rb_weights.py`, registered in `docs/auto_generated_files.md`), `common/scripted_triggers/te_rb_triggers.txt`. Modify `te_pa_ca_triggers.txt` (`te_pa_ca_hosted`'s type-2 branch: the rule on), `te_pa_ca_values.txt` (`te_pa_ca_income_year`'s and `te_pa_ca_stand_neutral`'s bloc branches), `te_pa_ca_effects.txt` (the turn's and quarter's marks call `te_rb_turn`, `te_rb_quarter`), `te_pa_custom_loc.txt` (`te_pa_ca_name`'s bloc branch), `common/on_actions/extra_on_actions.txt` (`te_on_state_owner_change` calls `te_rb_state_clear`), `te_pa_core_effects.txt` (`te_pa_monthly` calls `te_rb_country_month` in the country's refresh month).

**Interfaces (produces):**
- `te_rb_refresh` (country): `te_rb_profile_all`, `te_rb_ring_fill`, `te_rb_seed_or_dissolve`, `te_rb_assign_all`, `te_rb_anchor_check`, `te_rb_color`, `te_rb_store_hover`, in that order.
- State fields: `te_rb_w` (weight), `te_rb_p_agr`, `te_rb_p_ind`, `te_rb_p_urb`, `te_rb_p_slv` (0–1, from `te_dg_cls_<pop>` and `total_urbanization`), `te_rb_ring_<n>` (this refresh's hops to bloc n, 1 to 4, unset beyond), `te_rb_slot`, `te_rb_col`, `te_rb_is_anchor`.
- Bloc fields: `te_rb_n`, `te_rb_anchor` (the state), `te_rb_culture` (the anchor's plurality culture, stored from the state's own link), the profile means `te_rb_m_*`, `te_rb_states_n`, `te_rb_w_sum`, and the refresh counters (`te_rb_anchor_chal_n`, `te_rb_floor_n`, `te_rb_disp_n`, `te_rb_since`).
- Values: `te_rb_min_states`, `te_rb_cap_value`, `te_rb_aff_geo`, `te_rb_aff_profile`, `te_rb_aff_culture`, `te_rb_aff_stick`, `te_rb_aff_total` (state scope, with `scope:te_rb_bloc`), `te_rb_income_year` (a share of member states' GDP, × 0.0002 as a first guess, under the Funds cap; never the investment pool).
- Ledger 720 (a bloc forms), 721 (a state joins, at most a line a refresh per bloc, naming the count), 722 (a state leaves), 723 (anchor moves), 724 (dissolves into its neighbors), 725 (displaced).

- [ ] Engine facts to read before building on them, each with `scripts/lessons.py` first, and a `TE_SELF_CHECK` where none is read: `total_urbanization`'s scale in a value; whether `ig_state_pol_strength_share` can be read as a number (if not, the clout terms are dropped and the class shares stand in); `any_neighbouring_state` across a strait (lesson "No Trigger Says Whether a State Is Joined to the Capital by Land": take the colonial fill's strait list). Self-checks: `rb_ring_fill` (the capital's ring 1 is its land neighbors of the same owner), `rb_no_orphans`, `rb_culture_key` (the anchor's stored culture reads equal to its plurality culture).
- [ ] Tests first, `test_rb_blocs.py`: the entry gate; each refresh step's order; no culture read outside the two allowed definitions; every walk of a country's states filters `is_incorporated = yes` and owner; `te_rb_state_clear` on the owner-change hook; the slot variables written only by `te_rb_slot_take` and `te_rb_slot_free`; ledger 720–739 only in `te_rb_effects.txt`; the generated weights match `rb_weights.py`. Run: fail.
- [ ] Write the script. Run the test, Phase 1's (`test_pa_container_actor.py`, `test_pa_container_gui.py`), `test_pa_actor_reach.py` and `test_private_actors*.py`: pass. Commit.

### Task a3: The Regional Blocs map and the page's map button

**Files:** Modify `scripts/generators/gen_journal_map_picks.py` (`MAPS`: `dict(key="regional_blocs", sel=94, gate="te_pa_on = yes")`; Politics `rows`: `["turmoil", "radicals_loyalists", "discrimination", "regional_blocs"]` or a row of its own if the width test objects), the Map Room's `map_color`, `map_color_second` and `map_tooltip` branches, `te_journal_map_colors.txt` (`te_jmap_rb_<n>`, the twelve, reusing the Power Grids' twelve if the colorblind check passes them), `te_jmap` loc (`te_jmap_pick_regional_blocs`, `_desc`, the hover lines), `gui/te_pa_ca.gui` (a Show on Map button in a bloc page's header, as `te_jmap_fp_map_button`, opening the Map Room on 94 with Area: Country).

- [ ] The paint: a state with `te_rb_slot` > 0 in `te_jmap_rb_<te_rb_col>`, an anchor striped white, every other state `te_jmap_none`. The hover: the bloc's name (the anchor's state name, read from `te_rb_anchor` on the state's own copy), and in slice c the posture and Leverage copies. Greedy color in `te_rb_color`: the bloc's last color unless a neighboring bloc, in this country or across a border, holds it, else the first free of twelve (`journal_map_modes.md` § What the systems keep for the maps, Power Grids).
- [ ] Run the generators, `test_journal_map_modes.py`, `test_journal_map_scales.py`, `check_gui_lint.py`. Commit.

### Task a4: The tab, the window, docs, the probe

**Files:** Modify `gui/te_pa_ca.gui` (a bloc's row: its states' count, its anchor, its share of the country's weight; the page's States list, read from a list the refresh writes on the actor, `te_rb_states`); loc; `docs/systems/mod_systems/private_actors.md` (§ Regional Blocs, new, and the Container Host's "Adding a type" marked done for type 2); `docs/systems/mod_systems.md` row; `gen_ai_probe.py` (`PA_LEDGER` tiers for 720–725; a `TE_RB` line a country a year: blocs, anchors, states each, the Leverage once slice c gives it); `scripts/analysis/pa_save_scan.py --blocs`; the play-test list; the player guide.

- [ ] The player guide: a short subsection under Private Actors (what a bloc is, how states join, the map), at its peers' depth; rebuild the PDF.
- [ ] **The observer check:** ask the owner before any launch (the `game-qa` skill). An 1836 observer run to 1900 with `TE_RB` lines; the acceptance read against spec § 3.5 items 1, 2 and 6 and § 2.5 acceptance item 1 (the US's North, South and West with anchors marked; a non-contiguous outlier somewhere in the soak, or the reason none occurred; the US Civil War and German unification leave no orphan). The figures in the PR body and `private_actors.md`.
- [ ] `timeout 1500 .venv/bin/python scripts/preflight.py`; commit; open the PR (Player guide: the subsection named).

---

## Slice (a2): the bloc's politics

One PR, second, right after slice a (the owner, 2026-12-10: "additional views into the bloc's politics - what parties and IGs they support, what makes them cohesive blocs, and so forth"; and on its place, "as soon as possible - I think it'll be useful for debugging edge cases and sanity checking the blocs (e.g. if states are in blocs that don't seem to make sense, why are they members and things like that)"). Read-only: it adds no effect, only what the refresh stores, and what the page, the row's hover and the map's hover show. It reads only slice a's stores, so the 1836 observer run of slice a can be read with it; the lean on a law waits for c1's aims. Each member state's page line also gives its affinity by term for its own bloc and its second-best, so a state that seems out of place shows why it joined.

**Files:** `te_rb_effects.txt` (`te_rb_politics_store`, at the refresh after the assignment), `te_rb_values.txt`, `gui/te_pa_ca.gui` (a Politics card and a Cohesion card on a bloc's page, a line on the row's hover), the Map Room's bloc hover, loc, concepts (`concept_te_rb_cohesion`, `concept_te_rb_swing_state`), `private_actors.md`, the guide's Regional Blocs subsection, the play-test list.

- [ ] **The groups it backs.** Each of the country's interest groups' clout in the bloc: the weighted share of the bloc's states where `ig_state_pol_strength_share` reaches each of a few thresholds (the trigger takes a threshold and gives no number, so a ladder from 0.1 to 0.5 reads it; check the form with `scripts/lessons.py` first), stored on the bloc as `te_rb_ig_<n>` by the group's place in the country's list, beside the group's national clout. The card lists the three groups most over-represented in the bloc against the nation, and the bloc's lean (those groups' stance on the law its Policy Alignment aim names, once c1 gives aims).
- [ ] **The parties it backs.** Each party's strength in the bloc, read through its member groups (each group's party link) as the sum of their clout in the bloc. The card names the strongest party in the bloc and whether it governs. No state-level vote is invented: the line says it is the backing of the party's groups.
- [ ] **What holds it together.** The refresh already computes each member state's affinity by term. It stores the bloc's mean contribution of each (`te_rb_c_geo`, `_prof`, `_cult`, `_stick`) and its **defining traits**: the two profile terms where its mean departs most from the nation's (Agrarian, Industrial, Urban, Slave-holding, Landowner-led, Industrialist-led; generic words, never a culture's name). **Cohesion** (0–100): its states' mean margin of affinity over their second-best bloc. **Swing states**: the members with the smallest margin, named on the card and marked on the map's hover (the state's `te_rb_swing` copy). The culture term is shown as a share ("shared heritage") without naming the culture, which keeps the identity bar (spec § 2.3).
- [ ] Tests (`test_rb_politics.py`): the store reads only stored state fields and the group trigger; no culture or religion is named in its loc; the cards show only fields that `te_rb_politics_store` writes (as `test_pa_container_gui.py` holds the page to the row copy). Preflight; commit; PR (Player guide: the lines added to the subsection).

---

## Slice (b): the unitary cost and the federal relief

One PR. The first slice with effects; it needs slice a's profile and blocs, and none of slice c (cooperation is read from the bloc's posture and Standing until c gives it holdings).

**The figure.** **Regional Diversity** `te_rb_div` (0–100, country, yearly at the refresh, in every country with at least `te_rb_div_min_states` (4) incorporated states, blocs or not): the weight-weighted mean distance of each incorporated state's profile from the country's mean, plus the culture term (the share of the country's weight in states whose plurality culture is not one of the country's primary cultures; identity bar: a generic match, never a named culture). Each state also stores its own divergence `te_rb_dv` (0–1), the outlier term below.

**The drag** (`te_rb_drag`, the effective drag, 0–1): `te_rb_div / 100` × the law's factor × (1 − relief).

| State power | Law factor | Relief from blocs | Notes |
|---|---|---|---|
| Unitary State | 1 | none | weak blocs (question 2): lobbies, a third of the ceilings |
| Federal System | 0.5 | up to 0.8 from cooperative blocs | full ceilings; the law's own −10% tax capacity stays, so a uniform country gains little (§ 3.5 item 3) |
| Devolution | 0.35 | up to 0.8 | full ceilings, Leverage rests 5 higher (more autonomy, more to defend) |
| Feudal Contracts | 0 | none (question 1) | full ceilings; Regional Administration's give-back only; Leverage rests 15 higher |

**What the drag does** (first guesses, sized against `te_fric` and the privileges' give-backs):
- Country: `te_rb_unitary_drag` × `te_rb_drag`: `country_bureaucracy_mult` −0.10 (the one-size-fits-all administration) and `political_movement_radicalism_add` +0.10; the National organization's militancy term `te_pa_ml_div` (up to +15, beside Cultural Friction's term), so regions with no constitutional outlet radicalize.
- States, from the state pulse: `te_rb_outlier` on a state with `te_rb_dv` ≥ 0.25, × `te_rb_dv` × the drag: `state_tax_capacity_mult` −0.20 and `state_bureaucracy_population_base_cost_factor_mult` +0.20.

**The relief:** each bloc's cooperation `te_rb_coop` (0–1: its posture, Standing over 50 and Grievance under 2, then slice c1's Regional Administration strength) × its share of the country's weight, summed and × 0.8. Under Federal and Devolution only, a bloc at cooperation ≥ 0.5 also gives back a share of an institution level's bureaucracy (the privileges' give-back, § Privileges and Liabilities "Upkeep": `te_rb_giveback` into the `te_pa_pv_bur` sum, never a second refresh site), and its states take `te_rb_member_relief` (`state_tax_capacity_mult` up to +0.10). Laboratories of Democracy wait for slice c2.

### Task b1: The figure, the drag, the relief (script)

**Files:** Modify `te_rb_effects.txt` (`te_rb_div_store` at the refresh; `te_rb_drag_refresh`, from the country's monthly pulse; `te_rb_state_pulse`, from the mod's state pulse file), `te_rb_values.txt`, `common/static_modifiers/extra_modifiers.txt` (`te_rb_unitary_drag`, `te_rb_outlier`, `te_rb_member_relief`, unit values), `te_pa_org_values.txt` (`te_pa_ml_div`, read only from the stored `owner.var:te_rb_drag`), `te_pa_pv_effects.txt` (the give-back joins the bureaucracy sum), the teardown (the three modifiers removed). Ledger 740 (the drag crosses a band, at most once a year), 741 (a bloc starts giving back).

- [ ] Before any modifier: `scripts/lessons.py` and `/modifier-search` on each of the five names; the drag's year is the refresh's, the modifier's refresh monthly from the stored figure (one site each).
- [ ] Tests first, `test_rb_diversity.py`: each modifier removed before added at its one site; the state one only from the state pulse; the law factors match the table, Feudal's 0; `te_pa_ml_div` reads only the stored figure; the relief never exceeds 0.8; a country without the figure takes no modifier. Run: fail. Write; run with the system's tests: pass. Commit.

### Task b2: The Regional Diversity card, the law tooltips, docs

**Files:** Create the card type `te_rb_div_card` in `gui/te_pa_ca.gui` (score, law factor, relief, the drag's effects, the three most divergent states), mounted on the tab's Regional Blocs section and the window's country page; a `script_only` modifier type per law factor (`te_rb_law_factor`, `common/modifier_type_definitions/`) set on each state-power law, so the law tooltip shows it (spec § 7 "cross-system modifiers"); loc; `private_actors.md`; the player guide (State Power's chapter rows and the Regional Blocs subsection); the play-test list.

- [ ] **The soak:** an 1836 observer run to 1936 (ask the owner first), read for § 3.5 items 3 and 4: the US, Brazil and Austria-Hungary under their laws against a console switch to Unitary at 1850; France and Japan nearly unchanged by federalizing; AI federations and unitary empires solvent (the AI probe's budget lines). The sizes set from it, the run in the PR body.
- [ ] Preflight; commit; open the PR.

---

## Slice (c): holdings, aims, verbs, actions and grants

Three PRs, each after the last. Phase 1's "Adding a type" list is the checklist of chassis work: the strength steps' container branches (c1), the posture and action buttons' click paths for a container (c2: Phase 1's page is read-only since they read `owner`), the grants card's container kind and the ledger's kind filters that read a non-movement as a firm (c3), and `te_pa_ca_resume` moving each new month stamp.

### c1: Leverage, aims and holdings

**Files:** `te_rb_effects.txt`, `te_rb_values.txt`; `te_pa_strength_effects.txt` (`te_pa_strength_buy_quarter`'s and `te_pa_strength_buy_order`'s container branches, called at the mark in `te_pa_ca_quarter_one`); `te_pa_goals_effects.txt` (a bloc branch beside the firm and organization goal pickers); `gui/te_pa_ca.gui` (the holdings and aims cards); loc; concepts (`concept_te_pa_rb_leverage`, one a holding). Ledger 760–799.

- [ ] **Leverage** (`te_rb_lev`, 0–100), the page's fourth reading and the row's figure: Grievance, the drag its states bear, its aims' distance from the government's laws, Entrenchment (c3), the law's rest (Devolution +5, Feudal +15), held under 1/3 of its range for a unitary lobby.
- [ ] **Aims** (spec § 3.3): Fiscal Share, Regional Development, Jurisdictional Autonomy, Policy Alignment, picked from its member states' stored profile and the drag, as an organization picks its Demand; Policy Alignment's law (tariffs, slavery, labor, taxation) by the profile's agrarian, industrial and slave shares, never culture.
- [ ] **Holdings** (open by default): Regional Administration (cooperative: slice b's cooperation term and give-back read its strength; hostile: the foot-dragging slice c2's Non-Compliance reads), Development Board (migration attraction and the Firms' HQ pull in its states, `state_migration_pull_mult` and the Firms' relocation weight), Regional Caucus (its pressure on a law, as an organization's petition weight), State Guard (gated by Local Police or a decentralizing law; turmoil damped when cooperative, the Authority and Grievance cost of Federal Enforcement raised when defiant). Ceilings × 1/3 for a unitary lobby, which holds only the Caucus.
- [ ] Tests (`test_rb_holdings.py`), the reach analysis's new roots; the map's hover copies; play-test rows; the guide. Commit, PR.

### c2: Verbs and the state's actions

**Files:** `te_rb_effects.txt`, `te_pa_actions_effects.txt` (container branches), `gui/te_pa_ca.gui` (posture and actions; the click paths read `parent` through `scope:te_pa_home` for a bloc), events in `events/te_rb_events.txt` (the add-event skill; images), loc. Ledger 800–829.

- [ ] **Verbs** (spec § 3.3): Massive Resistance / Non-Compliance (a timed state mark `te_rb_mr` on its member states that lowers the named law's effect and the tax take there; Phase 3's Criminal Network reads the same mark for the "wet state" boom, spec § 4.4, so its name and meaning are fixed here), Nullification and Fiscal Demand, Race-to-the-Bottom Firm Competition (Firms' Boldness and HQ pull in its states), Laboratory of Democracy / Sanctuary Policy (the cooperative bloc's local tech spread or qualifications; the defiant bloc's refusal), Interstate Compact (two aligned blocs' petitions summed), Constitutional Challenge (a case before the Judiciary, reading Judicial Independence and Constitutional Review).
- [ ] **State actions** (spec § 3.4): Audit Regional Accounts, Negotiate Fiscal Compact (the multi-round talks of the organizations' Negotiate), Federal Enforcement (ends Massive Resistance at Authority + Grievance, raised by a defiant State Guard; Little Rock), Invoke Supremacy (the court case the other way).
- [ ] Tests, AI weights against the AI probe's soak (no bankruptcy of Authority or Bureaucracy, spec § 2.3), play-test rows, guide. Commit, PR.

### c3: Grants

**Files:** `scripts/generators/private_actors_config.py` (`PV_GRANTS` and `PV_PICKER` rows of a new kind `bloc`, the variable on the container), `gen_private_actors.py` (the kind's branch in the grants' values, the row copy and the picker grid `te_pa_pv_grid_bloc`), `te_pa_pv_effects.txt`, the ledger's kind filters (`te_pa_ledger_add_replacing`, the campaign's and patronage's line walks), concepts. Ledger 830–859.

- [ ] **Privileges:** Fiscal Autonomy, Block Grants, Regulatory Carve-Out, Upper-House / Regional Veto, Local Police Control (Phase 3 reads it). **Liabilities:** Interstate Commerce Preemption, Revenue Clawback, Conditional Grants, Federal Receivership / Direct Rule (weight 2, overrides its holdings while held). Each with the table's upkeep, revocation, era names and concept; a unitary lobby can take only the Caucus-related grant and liabilities.
- [ ] **Entitled:** a bloc past `te_pa_pv_line` blocks reforms through its Caucus and demands a permanent fiscal concession (an event), spec § 3.4.
- [ ] Tests (`test_pa_privileges.py`'s kind tests extended: each grid lists only its kind's grants), the reach analysis, play-test rows, guide. Commit, PR.

## After Phase 2

Phase 3 (Criminal Networks and Systemic Corruption) reads two of this phase's names: the Non-Compliance mark `te_rb_mr` and the Local Police Control grant. The National Politics tab (spec § 2.4) is its own plan once Corruption exists; it takes slice b's card as it stands.
