---
name: add-strategic-reserve-good
description: Add one or more new goods to the Strategic Reserve journal entry in the Vic3TimelineExtended mod (the JE that lets a country stockpile strategic goods in a Hub building). Use whenever the user mentions extending, adding to, or putting a new good into the Strategic Reserve / SR system / `je_strategic_reserve` — phrases like "add gold to the reserve", "extend SR to cover steel", "add a new strategic reserve good", "let players stockpile X". Also triggers when the user wants to change which goods the SR Hub buys/sells or adds a new good row to that journal's reserve inventory widget. Touches ~14 files in a strict per-good pattern; this skill walks through every one and surfaces the vanilla mult-axis registration gap that silently breaks new goods otherwise.
---

# Add a strategic-reserve good

## When to use

The Strategic Reserve is a country-scoped stockpile system anchored on `je_strategic_reserve` and the `building_strategic_reserve_hub` building. Each covered good has its own stored stockpile, configurable weekly storage/withdraw rate, decay rate, an optional **price-triggered policy** that re-decides that rate weekly, and one row in the **reserve inventory table** (`gui/journal_entry_widgets/strategic_reserve_widget.gui`): a table line with its fill bar (markers at the policy's stock band), status icon, policy icon and decrease/stop/increase controls, which expands into its figures (stored / capacity, rate setting, last week's net movement, decay, market price, policy) and a collapsed Policy Settings subsection. The system already covers `grain`, `ammunition`, `oil`, `small_arms`, `artillery`, `aeroplanes`, `tanks`, `fertilizer` (displayed as Chemicals). Adding any new good touches ~14 files with a strict copy-paste-modify pattern — miss one and the good silently does nothing in-game.

**Read this if you last worked on the SR before the inventory widget:** per-good `scripted_progress_bar`s, per-good `scripted_button`s and per-good journal-entry `status_desc` lines are **gone**. A good is now surfaced by an unlock scripted trigger, **two** scripted GUIs, a widget row and **four** customizable-localization blocks. Don't re-add the old shapes.

**Read this if you last worked on the SR before the style-guide pass (2026-09-29):** the row is now `te_st_res_good_row`, one instance per good inside the `te_st_res_sec_inventory` type, identical to the others but for the good's name (`test_strategic_reserve_layout.py` holds that). A good also needs four display values (`_disp_status`, `_disp_policy`, `_disp_target`, `_disp_floor`), two more row loc keys (`_last`, `_price`), a history series (one block in `te_history_strategic_reserve_effects.txt`) and its two chart-tooltip keys; `amount`, `flow`, `decay` and `policy` are now value cells rather than labelled lines. The gear button and the `st_res_row_expanded_<good>` / `st_res_policy_open_<good>` keys are gone (the keys are `st_res_row_<good>_open` / `st_res_policy_<good>_open`); the policy icon opens the settings. Cycle Step Size and Reset Reserve Rates are panel buttons now (their scripted buttons carry `is_ai = yes`), and they need nothing per good.

**Read this if you last worked on the SR before reserve policies:** a good also needs `st_res_policy_<GOOD>_sgui`, the `st_res_<GOOD>_policy_text` / `_policy_reason_text` custom loc, ten policy script values, its policy-panel blockoverrides in the widget row, and one line in `st_res_ai_seed_policies_effect`. The twelve per-good policy settings (and the running price average the smoothing keeps) are seeded and reset by effects that are already `$GOOD$`-parameterized, so they need no new code.

This skill is a workflow, not a script. The repetition is mechanical, but the decisions per good (tech gate, decay rate, mult-axis check) need judgment. Drive it file-by-file; the verification step at the end is non-optional.

## Decisions to make first (ask the user, don't guess)

For each good the user wants to add, lock these decisions before touching any file. Use `AskUserQuestion` if any are ambiguous.

1. **Good ID.** Must be an existing Vic3 good — check `grep -l "^<good> = {" "$(python3 -c 'from path_constants import base_game_path; print(base_game_path)')/game/common/goods/"*.txt`. The good's name in script is just the bare ID (e.g. `grain`, `small_arms`). Modded-only goods work too if they're registered, but that's rare for SR additions.
2. **Tech gate.** When does this good become available in the SR UI? Mirrors existing precedent:
   - **Always available** (no tech): for war-materiel-from-game-start (grain, small_arms, artillery have this).
   - **Single tech** (the most common): the tech that marks the good as a strategic concern. E.g. `military_aviation` (aeroplanes), `mobile_armor` (tanks), `percussion_cap` (ammunition), `fractional_distillation` (oil). Verify the tech exists: `grep -rE "^<tech> = \{" "$(python3 -c 'from path_constants import base_game_path; print(base_game_path)')/game/common/technology/technologies/"`.
3. **Base annual decay rate.** Fraction of stockpile lost per year. Existing reference: grain=0.25 (perishable food), aeroplanes=0.04 (fabric/engines age), fertilizer (Chemicals)=0.04, tanks=0.025, ammunition=0.02, small_arms=0.015, artillery=0.01, oil=0.005 (stable). Pick by analogy. This also fixes how many decimals the row's *Decay: X%/yr* cell needs — enough to show the good's finest tech step (file 14).
4. **Optional: per-tech decay reduction `INJECT:`s** in `common/technology/technologies/modified.txt`. Existing examples: `canneries`/`vacuum_canning`/`pasteurization`/`flash_freezing`/`lab-grown_food` reduce grain decay; `dynamite`/`military_grade_cybersecurity`/`modern_chemical_processes` reduce ammunition; `fractional_distillation`/`supply_chain_management`/`advanced_workflow_optimization`/`modern_chemical_processes`/`predictive_logistics` reduce oil. Optional polish; skip unless user asks.

## CRITICAL pre-flight: vanilla mult-axis registration gap

**This is the bug class that broke aeroplanes the first time.** Vanilla auto-registers `goods_input_<good>_add` and `goods_output_<good>_add` for every vanilla good, but `goods_input_<good>_mult` and `goods_output_<good>_mult` are **partially registered** — only for the axis combinations vanilla itself uses. The SR hub-flow static modifiers (`st_res_<good>_store_flow` uses `goods_input_<good>_mult`, `st_res_<good>_withdraw_flow` uses `goods_output_<good>_mult`) need BOTH mult axes registered or the modifier silently no-ops and the engine logs `Unknown modifier type: goods_input_<good>_mult` to debug.log.

Before writing the static flow modifiers, run this audit for the new good(s):

```bash
VAN="$(python3 -c 'import path_constants; print(path_constants.base_game_path)')/game/common/modifier_type_definitions/01_building_modifier_types.txt"
for good in <NEW_GOOD_1> <NEW_GOOD_2>; do
  printf "%-15s input_mult=%s output_mult=%s\n" "$good" \
    "$(grep -c "^goods_input_${good}_mult={" "$VAN")" \
    "$(grep -c "^goods_output_${good}_mult={" "$VAN")"
done
```

`0` = vanilla doesn't register that axis. **Any 0 means you must add a registration entry to `common/modifier_type_definitions/mod_entity_modifier_types.txt`.** The mod already pre-registers `goods_input_grain_mult`, `goods_output_grain_mult`, `goods_input_aeroplanes_mult` and `goods_input_fertilizer_mult` for exactly this reason — follow that pattern (search the file for the existing `goods_input_grain_mult = { color = bad percent = yes ... }` block to see the format).

Reference: `docs/guides/scripting_best_practices.md` § goods modifier registration.

## File layout

All paths are repo-relative (`mod_path` in `path_constants`). The pattern is identical for every good — most lines are mechanical copies. Snippet templates with the `<GOOD>` placeholder live in `references/per_good_templates.md`; this section names every file and what to add.

| # | File | What to add per new good |
|---|---|---|
| 1 | `common/modifier_type_definitions/st_res_modifier_types.txt` | 2 modifier defs: `country_st_res_<GOOD>_capacity_add` (color=good, decimals=0) + `country_st_res_<GOOD>_decay_add` (color=bad, decimals=3, percent=yes) |
| 2 | `common/modifier_type_definitions/mod_entity_modifier_types.txt` | **Only if the pre-flight audit flagged a missing mult axis.** Add the missing `goods_input_<GOOD>_mult` and/or `goods_output_<GOOD>_mult` entry, modeled on the existing `goods_input_grain_mult` block. |
| 3 | `common/static_modifiers/extra_modifiers.txt` | (a) one base decay value in the `INJECT:base_values` block near the top, (b) two hub-flow static modifiers (`st_res_<GOOD>_store_flow` with `goods_input_<GOOD>_mult = 1`, `st_res_<GOOD>_withdraw_flow` with `goods_output_<GOOD>_mult = 1`) added next to the existing `st_res_oil_*_flow` entries near the bottom of the file |
| 4 | `common/production_methods/strategic_reserve_pms.txt` | (a) one capacity line in `pm_st_res_hub_reserve` `country_modifiers > level_scaled` (`country_st_res_<GOOD>_capacity_add = 5000`), (b) two goods-I/O lines in `pm_st_res_hub_reserve` `building_modifiers > workforce_scaled` (`goods_input_<GOOD>_add = 1`, `goods_output_<GOOD>_add = 1`), (c) one capacity line in `pm_st_res_silo_capacity` `country_modifiers > level_scaled` (`country_st_res_<GOOD>_capacity_add = 1000`). Even a coal or oil good needs no emissions work: `pm_st_res_hub_reserve` is exempt (`EXEMPT_METHODS` in `pm_emissions.py`), so its I/O is never read as burnt fuel |
| 5 | `common/script_values/st_res_script_values.txt` | One full per-good section (11 script values: annual_decay_rate, decay_rate, weekly_decay, actual_rate, actual_rate_base_applied, weekly_delta, capacity, good_mult, max_withdrawable, max_storable, sale_profit) appended after the existing `--- TANKS ---` section, plus **two** widget accessors at the end with their siblings: `st_res_<GOOD>_fill_pct` and `st_res_<GOOD>_last_net`, plus **four** panel display values (`st_res_<GOOD>_disp_status`, `_disp_policy`, `_disp_target`, `_disp_floor`), plus **ten** reserve-policy values (`_price_up`, `_price_down`, `_price_rel`, `_price_signal`, `_unit_price`, the four `_policy_*_limit` stepper guards, and `_policy_budget_max`, the budget stepper's ceiling), plus **three** panel values from 2026-10-27: the rate buttons' `st_res_<GOOD>_rate_after_up` / `_rate_after_down` and the overview's `st_res_<GOOD>_purchase_cost`, added to `st_res_total_purchase_cost`; the good also gets one branch in each of `st_res_disp_full_count` and `st_res_disp_empty_count`. The two accessors, the four display values and `_price_signal` **must be `has_variable`-guarded** — the widget evaluates them every frame. See template. |
| 6 | `common/scripted_triggers/st_res_triggers.txt` | 1 trigger: `st_res_<GOOD>_unlocked_trigger`, holding the tech gate (or `always = yes`). This is the only place the unlock condition may live. Plus 1 line in `st_res_reserve_filling_up` (the silo's AI storage signal). |
| 7 | `common/scripted_effects/st_res_effects.txt` | Add the good to six per-good call lists (`st_res_init_effect`, `st_res_reset_vars_effect`, `st_res_rebuild_hub_flow_modifiers_effect` — both halves, `st_res_weekly_update_effect` — both branches, `st_res_refresh_hub_flow_effect` — cached rate write **and** status call); add `st_res_policy_tick_good_effect = { GOOD = <GOOD> }` to **both** branches of `st_res_weekly_update_effect` and `st_res_refresh_preset_magnitudes_effect = { GOOD = <GOOD> }` to its hub branch, `st_res_switch_to_manual_base` to `st_res_reset_rates_effect`, `st_res_bulk_policy_good_base = { GOOD = <GOOD> POLICY = 3 PRESET = standard }` to `st_res_all_goods_stabilize_effect`, `st_res_bulk_manual_good_base` to `st_res_all_goods_manual_effect` and `st_res_ai_seed_good_effect` to `st_res_ai_seed_policies_effect` (a **military** good also goes in `st_res_military_goods_stockpile_effect` and both branches of `st_res_ai_review_policies_effect`, and in `MILITARY` in `test_strategic_reserve_policies.py`, which pins that set); extend `st_res_clamp_stockpiles_effect`, `st_res_reset_rates_effect`, `st_res_apply_sell_profit_effect`; the hub rebuild's building half calls `st_res_rebuild_good_flow_modifiers_effect = { GOOD = <GOOD> }`. **No per-good wrapper effects**: every scripted effect counts against the engine's load ceiling. See template. |
| 7g | `common/scripted_effects/te_history_strategic_reserve_effects.txt` | One block in `te_history_record_strategic_reserve_samples`: the good's unlock trigger gating `te_history_record_sample = { METRIC = st_res_<GOOD> VALUE = st_res_<GOOD>_fill_pct }`. It feeds the fill-by-month chart in the good's expanded row. See template 7g. |
| 8 | `common/scripted_guis/st_res_scripted_gui.txt` | **2** scripted GUIs: `st_res_adjust_<GOOD>_sgui`, with `saved_scopes = { dir }` (0 decrease / 1 stop / 2 increase), and `st_res_policy_<GOOD>_sgui`, with `saved_scopes = { op }` (the op-code table is in the file header). Copy the grain blocks and swap the good name — do not hand-write the 20-branch `is_valid`; the policy GUI's `is_shown` carries the `st_res_policy_op_in_force = { GOOD = <GOOD> }` test that draws the policy in force selected. Also add the good's two lines (full, empty) to `st_res_ov_held_sgui`, the overview's Blocked list. |
| 9 | `common/customizable_localization/st_res_custom_loc.txt` | **4** blocks: `st_res_<GOOD>_mode_text` (4 branches on `st_res_<GOOD>_last_status`), `st_res_<GOOD>_reason_text` (9 branches), `st_res_<GOOD>_policy_text` (5 branches on `st_res_<GOOD>_policy`, Stockpile the fifth) and `st_res_<GOOD>_policy_reason_text` (11 branches on `st_res_<GOOD>_policy_status`, 10 Holding the newest). Copy the grain set. |
| 10 | `gui/journal_entry_widgets/strategic_reserve_widget.gui` | 1 `te_st_res_good_row` instance inside the `te_st_res_sec_inventory` type, after the other goods' rows in `st_res_triggers.txt` order: **copy an existing good's row and swap the good's name**. It carries the good's two scripted GUIs, its `st_res_row_<GOOD>_open` and `st_res_policy_<GOOD>_open` GUI keys, its loc keys, its fill and display values and, nested, its `widget_je_st_res_policy_panel` with 8 value cells. **No `type` needs to change.** `test_strategic_reserve_layout.py` fails if the row differs from the others beyond the name. Its chart, `te_hist_st_res_<GOOD>`, is generated: add the good to `ST_RES_GOODS` in `scripts/generators/gen_te_history_charts.py` and run it (`--check` exits 0 after). |
| 11 | `common/journal_entries/je_strategic_reserve.txt` | **Nothing.** No per-good bar, button or status line exists any more. |
| 12 | `localization/english/te_modifiers_l_english.yml` | 4 keys: `country_st_res_<GOOD>_capacity_add` + `_desc`, `country_st_res_<GOOD>_decay_add` + `_desc`. Insert in alphabetical position among the existing `country_st_res_*` keys. |
| 13 | `localization/english/te_journal_entries_l_english.yml` | **Nothing.** `je_strategic_reserve_reason` says "strategic goods" without listing them. (The entry had a `_desc` naming every good until 2026-11-02; nothing rendered it, #1212.) |
| 14 | `localization/english/te_miscellaneous_l_english.yml` | 24 keys: `st_res_<GOOD>_store_flow`, `st_res_<GOOD>_withdraw_flow`, `st_res_row_<GOOD>_name`, `st_res_row_<GOOD>_status`, the cells' own hovers `st_res_row_<GOOD>_stock_tt`, `_auto_tooltip`, `_rate_tt`, `_decay_tt` (the row has no hover of its own since 2026-10-27), the rate between the - and + buttons `st_res_row_<GOOD>_rate_short`, the three buttons' effect lines `_rate_up_tt`, `_rate_down_tt`, `_rate_stop_tt`, the overview's Blocked lines `st_res_ov_held_<GOOD>_full` and `_empty`, the expanded row's value cells `st_res_row_<GOOD>_amount`, `_flow`, `_last`, `_decay` (pick its `%N` decimals per decision 3), `_price`, `_policy`, plus `st_res_row_<GOOD>_policy_reason`, the history chart's bar tooltip `st_res_hist_tt_<GOOD>` with its `st_res_hist_tt_<GOOD>_row` (these two may read only `ScriptContainer`), and its full-screen viewer's header `te_chart_st_res_<GOOD>_title`. Every other string (the value cells' labels, the chart's title and legend, policy names, presets, settings labels, tooltips, all ten explanations, How the Strategic Reserve Works) is shared and already exists. |
| 15 | `localization/english/te_concepts_l_english.yml` | 2 keys: `st_res_<GOOD>_store_flow_desc`, `st_res_<GOOD>_withdraw_flow_desc`. (`organize_loc.py` files the `_desc` pair here and the row's hovers in misc.) |
| 16 | `localization/english/te_buildings_l_english.yml` | (Optional polish) Update `building_strategic_reserve_hub_desc` to include the new good's name in its enumeration, same for `pm_st_res_silo_capacity_desc` in `te_production_methods_l_english.yml`. |

**Goods texticon.** The row name and tooltip header use `@<GOOD>!`. Vanilla goods already have one (`grep -n "icon = <GOOD>$" "$VIC3/game/gui/goods_texticons.gui"`); a mod-only good needs an entry added to `gui/zzz_extra_goods_texticons.gui` or the icon renders as literal text.

**Conventions enforced by this list:**
- Identifiers use the bare good ID with underscores (`small_arms`, never `smallarms` or `SmallArms`).
- Tab-indented `.txt` files; YAML uses spaces. Run `python scripts/format_paradox_tabs.py --check <files>` before claiming done.
- The existing pattern is established 8× over — when in doubt, grep for an existing good's name in each file (e.g. `grep -n "tanks" common/scripted_effects/st_res_effects.txt`) and clone its block.

## Snippet templates

Open `references/per_good_templates.md` for the verbatim template blocks for files 5 (script values), 6 (unlock trigger), 7 (effects), 8 (scripted GUI), 9 (custom loc), 10 (widget row) and the localization keys. Each template uses `<GOOD>` (lowercase good ID) and `<GOOD_DISPLAY>` (the prose form: e.g. "Small Arms" for the good_id `small_arms`) as placeholders — copy and substitute.

## Capacity & rate baselines (already established)

These come from `pm_st_res_hub_reserve` and `pm_st_res_silo_capacity` and are **shared across all goods** — every good gets the same per-level capacity:
- Hub: +5000 capacity per level per good.
- Silo: +1000 capacity per level per good.
- Hub weekly rate cap: +1000/level (shared across all goods, not per-good).
- Silo weekly rate cap: +100/level (also shared).

Don't change these for one good in isolation — they're a single global pool. If the user wants asymmetric capacity (e.g. tanks-only silo), that's a different design conversation.

## Verification (every time)

Run all five after the edits, in order:

1. **Parse.** `.venv/bin/python -c "from paradox_file_parser import ParadoxFileParser; p = ParadoxFileParser(); [p.parse_file(f) for f in [<list of edited .txt files>]]; print('OK')"` — catches brace mismatches before the engine sees them.

2. **Reload mod_state_server.** Make sure it's running (`curl -s http://127.0.0.1:8950/status` returns OK; if not, `.venv/bin/python mod_state_server.py &` and wait ~90s). Then `curl -s -X POST http://127.0.0.1:8950/reload`. Cold reload takes 70-110 s.

3. **Engine coverage.** `curl -s http://127.0.0.1:8950/validate/engine-coverage | python3 -c "import json,sys; d=json.load(sys.stdin); print('unknown:', len(d.get('unknown_modifiers',[]))); print('suspicious:', len(d.get('suspicious_modifiers',[])))"`. Both must be 0. Anything non-zero — likely a missed mult-axis registration — go back to the pre-flight section.

4. **debug.log spot check.** `curl -s 'http://127.0.0.1:8950/logs/debug?summary=false&dedupe=true&q=<NEW_GOOD>' | python3 -c "import json,sys; d=json.load(sys.stdin); print('entries:', d.get('total_unique', 0)); [print(e.get('message','')[:200]) for e in d.get('entries',[])]"`. 0 entries is the goal. The debug.log is from the **previous** game session, so this confirms no historical errors; for a true runtime check the user has to launch the game.

5. **Goods-name splices.** `python3 scripts/analysis/check_goods_label_splices.py` must print nothing. The `country_st_res_<GOOD>_*` labels and their `_desc`s are goods-keyed, so naming the good in them, even in flavor text ("Copper ingots keep indefinitely"), fails CI's `test_check_goods_label_splices` (copper, #1422). Write the good in lowercase prose as the other goods' lines do, or splice `$<GOOD>$`.

## In-game verification caveat (mention this proactively)

The widget's rows are plain GUI, so a new good's row **does** appear immediately on script reload — no rebuild needed for the UI. What still needs care:

- `st_res_<GOOD>_last_delta` / `st_res_<GOOD>_last_status` do not exist until `st_res_init_effect` runs (JE activation or the next weekly pulse). Until then the row reads "Idle" with net 0. That is intentional and save-safe; wait a week of in-game time before judging the numbers.
- The row's history chart has no bars until the first monthly pulse after the good unlocks; its series is recorded from then on, for players and major powers only (`te_history_country_is_tracked`).
- The journal entry still binds `scripted_button` declarations at **activation** time, so if you ever change the two shared buttons the user must demolish and rebuild the hub for them to re-bind.
- The **Reset Reserve Rates** button reaches new goods even on an old JE instance, because its effect (`st_res_reset_rates_effect`) is what was updated, not the button itself.

Things only a running game can confirm for a new good: the goods texticon actually renders, the name fits its 110px cell, the fill bar tracks the stockpile, and the three controls move only that good's rate.

## Gotchas

- **Engine modifier-type definitions live in two places.** `st_res_modifier_types.txt` defines the SR-specific country modifiers. `mod_entity_modifier_types.txt` is for goods-mult axes vanilla skipped. Don't conflate them.
- **Don't rename existing goods.** Removing or renaming `grain`/`ammunition`/`oil`/etc. would orphan saved variables (`st_res_<old>_stored`, `_rate`) and require a save-migration effect. The existing system is additive-only by design.
- **Adding a NEW non-vanilla good** (e.g. a mod-only good called `helium`) is in scope, but ALSO requires registering `goods_input_<good>_add` / `goods_output_<good>_add` in `mod_entity_modifier_types.txt` because the good itself isn't in vanilla. Confirm the good exists before treating this as an SR-only task.
- **The `disable_input_flow` / `disable_output_flow` static modifiers** that exist for grain/ammunition in `extra_modifiers.txt` are dead code (no effect references them). Don't add new ones for the new goods — store_flow + withdraw_flow are sufficient. The else-branch of `st_res_rebuild_good_flow_modifiers_effect` applies these two with `multiplier = -1` to neutralize the hub PM's base 1-unit goods I/O when the good is idle (rate=0), which is the only thing that matters.
- **Never re-derive a good's status in GUI or loc.** `st_res_set_good_status_effect` is the only place the Storing / Withdrawing / Idle / Blocked state and its reason are decided; the widget and the custom loc only read `st_res_<GOOD>_last_status`. Same for net movement: `st_res_apply_weekly_good_effect` records the post-clamp delta, and the widget reads it. If you find yourself writing a rate comparison in a `.gui` expression, stop.
- **`dir` and `op` are implicit contracts.** The widget passes `AddScope('dir', …)` / `AddScope('op', …)` and the scripted GUIs branch on `scope:dir` / `scope:op`. `dir`: 0 decrease, 1 stop, 2 increase. `op`: 0-4 select policy (4 Stockpile also loads its preset), 10-13 preset (13 Stockpile), 20-35 the eight steppers (32/33 price memory, 34/35 response ramp), 44/45 · 64/65 and 50/51 · 70/71 the shift- and ctrl-click steps of maximum weekly flow and weekly budget. The sgui header, the widget header and `docs/systems/strategic_reserve_system.md` §5 all carry the tables — keep all three in sync.
- **The Strategic Reserve is no longer player-only, but its UI is.** Every SR button still carries `ai_chance = { value = 0 }` and both scripted GUIs carry `ai_is_valid = { always = no }` — those exist to validate *player* clicks. The AI reaches the reserve through script instead: it founds its hub through the decision Establish a Strategic Reserve, whose `ai_chance` has the shape of the hub's `ai_value` (rank, plus the GDP tier `st_res_ai_hub_gdp_tier`; `docs/systems/strategic_reserve_system.md` §7), and `st_res_ai_seed_policies_effect` hands an AI reserve the Conservative preset once, on Stabilize Prices for every good. (Its second block, `st_res_ai_stabilize_good_effect`, only migrates pre-2026-09-26 saves off Buy When Cheap; a new good needs no line there.) **A new good must be added to that effect** or the AI will simply never touch it. Then `st_res_ai_review_policies_effect`, weekly, moves the six military goods to Stockpile while the treasury allows and back to Conservative Stabilize Prices when it does not; add a new good there (both branches) only if it is war materiel. Don't give a good an AI path through a button or an sgui.
- **`st_res_policy_tick_good_effect` goes in BOTH branches of the weekly pulse.** It advances the good's running price average and then calls `st_res_policy_evaluate_good_effect`, the single derivation site for `st_res_<GOOD>_policy_status`, whose no-hub branch is what writes status 9. In the hub branch it sits *after* the `st_res_apply_weekly_good_effect` loop and *before* the shared refresh/clamp tail. The policy panel's click path calls the **evaluator** directly, never the tick — a click must not advance the price average.
- **The evaluator reads `st_res_<GOOD>_price_signal`, never the live price.** That is the running average (or the live price until the first tick seeds it). Reading `_price_rel` in the evaluator would silently defeat the smoothing for that good.
- **Automation writes rates only through `st_res_apply_rate_target_base`.** Never let a policy path call `st_res_{increase,decrease,stop}_rate_base` — those deliberately switch the good to Manual, so a policy calling one would cancel itself on its first tick.
- **Don't simplify the price signal.** `st_res_<GOOD>_price_rel` is `max(pricier,0) - max(cheaper,0)` on purpose; a bare `market_goods_pricier` read is only correct if the engine returns signed values, which the docs don't state. See `docs/systems/strategic_reserve_system.md` §4.6.

## Reference

- `references/per_good_templates.md` — verbatim per-good snippet bodies for files 5–10 and the loc keys.
- `docs/systems/strategic_reserve_system.md` — the system reference (§4 status codes, §5 panel layout, §7 AI).
- `docs/guides/scripting_best_practices.md` § goods modifier registration — the mult-axis registration rule.
- `docs/guides/gui_modding_guide.md` § "One scripted GUI, several buttons" — the `AddScope` parameterization pattern the row controls use.
