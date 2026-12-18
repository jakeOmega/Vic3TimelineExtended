# Mod Known Noise

Mod-side cosmetic log entries that are filtered from triage for cleanliness, but **tracked** in `docs/audits/open_issues.md` so they remain actionable. These are NOT vanilla bugs — they're mod issues we've chosen not to fix yet (zero functional impact, requires asset work or deeper investigation).

The registry parser at `game_log_reader.py` reads this file alongside `vanilla_known_bugs.md`. Entries here are tagged with `kind=mod_low_priority` and require a `- tracked: \`docs/audits/open_issues.md#anchor\`` cross-reference that the parser validates against the actual `open_issues.md` headings.

To audit "what's currently swept under the rug":

```
curl -s "http://localhost:8950/logs/<family>?vanilla_bugs=show&mod_noise=only" | \
  jq '.entries[] | {title: .vanilla_bug_ref.title, tracked: .vanilla_bug_ref.tracked_issue, msg: .message}'
```

The query parameter is `?mod_noise=hide|only|show` (parallel to `?vanilla_bugs=`). For a fully-clean triage view: `?vanilla_bugs=hide&mod_noise=hide`.

## Format

Same as `vanilla_known_bugs.md` — `### \`anchor\` — title` heading, optional `- source: \`<token>\``, mandatory `- tracked: \`docs/audits/open_issues.md#anchor\``, optional `- reviewed: helper anchor, signature cannot match a mod call (<why>)`, optional `- stack: vanilla only`, fenced code block of signature substrings (message text, never a bare file path: the loader warns on a path-only line, #873). The helper-anchor check covers this file too.

The `#anchor` must be the **GitHub** slug of the target `### ` heading in `open_issues.md`: lowercase, delete every character that is not a word char / hyphen / space (so `_` survives but `.`, `:`, backticks and parens vanish outright — they are *not* turned into dashes), then space → `-`; repeated headings get a `-N` suffix. Line-number fragments like `#L8` do **not** resolve on GitHub. `POST /validate/registries` re-checks every anchor in milliseconds.

## Entries

### `harvest_condition_graphics.cpp:52` — missing sound-entity states for mod market harvest conditions
- source: `harvest_condition_graphics.cpp:52`
- tracked: `docs/audits/open_issues.md#l7-mod-harvest-condition-sound-entity-states-missing`

```
Couldn't find any animation state for harvest condition type
```

Mod adds `bull_market` / `bear_market` / `market_downturn` / `financial_panic` as harvest condition types in `common/harvest_condition_types/extra_harvest_condition_types.txt` for banking-cycle visualization. Vanilla `harvest_condition_sound_entity` has no matching states. Functional impact: silent — engine just doesn't play a sound. Fix recipe in `docs/audits/open_issues.md#l7-mod-harvest-condition-sound-entity-states-missing`.

### `pdx_gui_factory.cpp:628` — `gui/tooltip.gui:328 - Could not find template 'vertical_scrollbar'`
- source: `pdx_gui_factory.cpp:628`
- tracked: `docs/audits/open_issues.md#l8-mod-tooltipgui-vertical-scrollbar-template-warning`

```
Could not find template 'vertical_scrollbar'
```

Mod's scrollable `FancyTooltipWidgetType` uses `scrollbar_vertical = { using = vertical_scrollbar }` — the same exact pattern vanilla uses successfully (vanilla `block_windows` and `building_browser_panel` files do the same and don't error). Likely parse-time false-positive resolved in pass-2; scrollable tooltip rendering works in-game. Tracked at `docs/audits/open_issues.md#l8-mod-tooltipgui-vertical-scrollbar-template-warning` until a way to silence it surfaces.

### `jomini_effect.cpp:1135` — variables set for localization tooltip read flagged unused
- source: `jomini_effect.cpp:1135`
- source: `jomini_effect.cpp:1140`
- tracked: `docs/audits/open_issues.md#l10-mod-loc-only-variables-flagged-unused`

```
is set but is never used. Note that use in localization doesn't count
```

Mod uses `set_global_variable` to expose values (cultural-hegemony per-rank breakdowns, nuclear stockpile per-rank) to tooltip text via `GetGlobalVariable('…')` in `localization/english/te_concepts_l_english.yml`. The engine explicitly notes loc reads don't count as uses, so each variable emits an "unused" warning at load. By-design; rearchitecting all loc tooltips to use script values instead would be a large refactor with no functional gain. Tracked at `docs/audits/open_issues.md#l10-mod-loc-only-variables-flagged-unused`.

### `jomini_custom_text.h:91` — banking-cycle JE title custom-loc scope-validation burst
- source: `jomini_custom_text.h:91`
- tracked: `docs/audits/open_issues.md#l11-banking-cycle-je-title-custom-loc-scope-validation-burst`

```
not valid for 'te_banking_cycle_title'
```

The Banking Cycle JE name varies by economic law via `[GetPlayer.GetCustom('te_banking_cycle_title')]` (a `type = country` custom loc). The title renders correctly, but the engine emits `Object of type 'country' is not valid for 'te_banking_cycle_title'` in a ~83-write burst per panel render (error.log only). No visual or gameplay effect — only a brief synchronous-write hitch on panel open. User opted to keep the dynamic title; candidate fix (match the JE render context's scope chain instead of `GetPlayer`) deferred. Tracked at `docs/audits/open_issues.md#l11-banking-cycle-je-title-custom-loc-scope-validation-burst`.

### `modifier_type_definition_database.cpp:43` — script-only mod modifier types have no engine-code consumer
- source: `modifier_type_definition_database.cpp:43`
- tracked: `docs/audits/open_issues.md#l12-script-only-modifier-types-emit-defined-in-script-but-not-in-code-by-design`

```
is defined in script but not in code
```

~120 mod-defined modifier types (covert_warfare, space_race, banking, strategic-reserve, ~50 `*_pb_principles_bool`, etc.) each emit this once at load. Verified benign (2026-05-24): same construct as vanilla's `03_modifier_types_script_only.txt`; recognized by `/modifier-search`, pass `modifier_visibility_audit`, applied via static_modifiers/techs, and read via `modifier:X` in script values. The warning only means no engine *code* reads them — correct for script-side custom modifiers. Unfixable without deleting the systems. Tracked at `docs/audits/open_issues.md#l12-script-only-modifier-types-emit-defined-in-script-but-not-in-code-by-design`.

### `jomini_eventmanager.cpp:440` — intentional vanilla-event override duplicate-ID notice
- source: `jomini_eventmanager.cpp:440`
- tracked: `docs/audits/open_issues.md#l13-mod-event-override-duplicate-event-id-notices`

```
Duplicated event ID 'formation.17' found
```

`events/te_formation_overrides.txt` deliberately redefines vanilla `formation.17`. The engine keeps `Previous` (the mod file) and rejects `New` (vanilla), so the override works; the notice is by-design. Signature pinned to the specific event ID so a *different* duplicated-ID collision still surfaces in triage. Tracked at `docs/audits/open_issues.md#l13-mod-event-override-duplicate-event-id-notices`.

### `jomini_effect.cpp:1139` — GUI-injected scopes flagged never-set
- source: `jomini_effect.cpp:1139`
- source: `jomini_effect.cpp:1144`
- tracked: `docs/audits/open_issues.md#l14-gui-injected-event-targets-flagged-never-set`

```
Event target 'base_market' is used but is never set
```

A `.gui` (or a loc string) that sets a scope with `AddScope('<name>', …)` for a script value to read as `scope:<name>` sets it where the parse-time validator cannot look, so the validator reports `Event target '<name>' is used but is never set` once per launch. The market-panel trade charts' `base_market` (`gui/market_panel.gui`, read in `common/script_values/gui_chart_script_values.txt`) was the first; the Strategic Reserve's `sr_rival` and the budget panel's rows (`gui/te_budget_generated_charts.gui`, read in `common/script_values/te_budget_generated_values.txt`, about 420 names) followed. They all work in game. The signature above is only the first name. The rest are tagged by `tag_gui_injected_scopes` in `game_log_reader.py`, which collects every `AddScope('<name>'` in the mod's `gui/` and English loc and tags exactly those names, so a never-set name that nothing sets still surfaces. Tracked at `docs/audits/open_issues.md#l14-gui-injected-event-targets-flagged-never-set`.

### `power_bloc_principle.cpp:139` — vanilla principles orphaned by REPLACE:principle_group
- source: `power_bloc_principle.cpp:139`
- source: `power_bloc_principle.cpp:138`
- tracked: `docs/audits/open_issues.md#l15-vanilla-principles-orphaned-by-replaceprinciple_group-overrides`

```
Principle principle_sacred_civics_
```

`REPLACE:principle_group_sacred_civics` swaps the vanilla group's members for the mod's `principle_sacred_civics_N_mod` variants; the vanilla `principle_sacred_civics_N` entries stay in the database groupless and log once each per launch. Group-less principles are unpickable → harmless. Tracked at `docs/audits/open_issues.md#l15-vanilla-principles-orphaned-by-replaceprinciple_group-overrides`.

### `country_law_manager.cpp:464` — deliberate historical law seeds lacking unlock tech (1.13.9 validation)
- source: `country_law_manager.cpp:474`
- source: `country_law_manager.cpp:464`
- source: `country_law_manager.cpp:462`
- tracked: `docs/audits/open_issues.md#l16-historical-law-seeding-vs-unlocking_technologies-retention-warnings-1139`

```
retain law Ministry of War Established
retain law National Bank Established
retain law Gold Standard
retain law Free & Mutual Banking
retain law Universal Banking (Light Prudence)
retain law Civic Monolingualism
retain law Multilingual Federalism
retain law Traditional IP Protection
retain law Colonial Slavery
retain law Legal Limbo
retain law Constitutional Review
retain law State-Led Language Reform
retain law Freedom of Contract
retain law Elected Bureaucrats
```

Vanilla 1.13.9 added load-time validation of active laws against `unlocking_technologies`. Two by-design mod cases (details at `docs/audits/open_issues.md#l16-historical-law-seeding-vs-unlocking_technologies-retention-warnings-1139`): deliberate historical seeds in `common/history/extra_history.txt` (Gold Standard, Kriegsministerium, the USA's Constitutional Review, Greece's and Serbia's State-Led Language Reform, …), and, since #1408 stopped the law sweep running mid-history, seeds the first monthly sweep replaces (Freedom of Contract, vanilla's Elected Bureaucrats). The lines for Intrusive Surveillance, Total War, State Secrets, Penal Labor Camps and Violent Hostility are not here: they were decentralized nations holding each group's first law for the whole game, not a transient, and are fixed (2026-11-05), so they should be gone and show if they return. Signatures enumerate these known laws ONLY, so a new law name appearing in this warning class still surfaces in triage. Tracked at `docs/audits/open_issues.md#l16-historical-law-seeding-vs-unlocking_technologies-retention-warnings-1139`.

### `jomini_eventmanager.cpp:376` — console-only debug test events reported orphaned
- source: `jomini_eventmanager.cpp:376`
- tracked: `docs/audits/open_issues.md#l23-console-only-debug-test-events-logged-as-orphaned-by-design`

```
Event te_debug_
Event te_tax_debug.
```

The `te_debug_<system>.1` test consoles in `events/te_debug_*_events.txt` are fired by hand with `event te_debug_<x>.1`. Nothing in script fires them, so each is logged as orphaned at load (ch, colonial_empire, covert, gw, nuclear, space_race, un as of 2026-09-19). The tax code's console (`te_tax_debug.1`–`.8`, `events/te_tax_debug_events.txt`) takes the other word order, so it has a signature of its own. By design. The signature is the `te_debug_` prefix only, not `is orphaned`, because signatures match if ANY line matches: an `is orphaned` line would also hide a real mod event that lost its trigger. A new console needs no change here. Tracked at `docs/audits/open_issues.md#l23-console-only-debug-test-events-logged-as-orphaned-by-design`.

### `event.cpp:358` — Grand Monuments v2 load-time notices
- source: `event.cpp:358`
- source: `event.cpp:410`
- source: `event.cpp:425`
- source: `jomini_effect.cpp:1139`
- source: `jomini_effect.cpp:1144`
- tracked: `docs/audits/open_issues.md#l26-grand-monuments-v2-load-time-notices`

```
No default option in event monument_events.11.
Flag 'leader' is used but is never set
```

Two lines once per launch. The skin choice has no `default_option` by design, and `flag:leader` is set as `flag:$DEDICATION$`, which the validator cannot see. Each signature names its own event or flag, so another event without a default or another never-set flag still shows up.

### `common/treaty_articles/31_ship_transfer.txt:58` — vanilla ship transfer's reciprocal check reads the mod's mutual articles
- tracked: `docs/audits/open_issues.md#l27-ship-transfer-reciprocal-check-reads-mod-mutual-articles`
- stack: vanilla only

```
Can only get target_country of directed article options.
Event target link 'target_country' returned an unset scope
Invalid left side during comparison 'target_country'
```

Vanilla's reciprocal-article check skips its own two mutual articles but not the mod's four, so a draft holding one logs these three lines; the check's outcome is still correct. Anchored on the vanilla article, with no mod frame in its stack, so the two generic lines can't hide a mod treaty's error. Tracked at `docs/audits/open_issues.md#l27-ship-transfer-reciprocal-check-reads-mod-mutual-articles`.

### `country.cpp:9608` — a construction queue with no construction to spend on it (unattributed)
- source: `country.cpp:9608`
- source: `country.cpp:9594`
- source: `country.cpp:9794`
- source: `country.cpp:9780`
- source: `country.cpp:9781`
- source: `country.cpp:9767`
- source: `country.cpp:9842`
- source: `country.cpp:9828`
- tracked: `docs/audits/open_issues.md#l28-zero-construction-speed-with-a-queued-project-unattributed`

```
The total construction speed is zero
```

The engine's estimate of a country's queue length divides by its construction speed, and logs this when that speed is zero. It names no country and no script, so the cause isn't known. 2026-10-24: 3,208 lines over three and a half hours of play, steady at 20 to 40 a minute from about half an hour after the launch, a third of every `error.log`; the 2026-10-11 observer runs logged it at `:9594` ("queues"), so it predates that day's builds. Vanilla 1.15 moved both lines, to `:9794` ("queue") and `:9780` ("queues"): 720 lines in the 2026-11-05/06 sessions, untagged until the two anchors were added. 2026-11-12 (1.15.1, a 1932–1939 game): about 1,000 an hour, all at `:9780`, so not grown. 2026-11-13 (a 1945–1946 game): about 650 an hour, and a first candidate for the cause: in an autosave of that game two countries (Canada and `E64`) had buildings queued and Construction Sites with no laborer at all, so no construction to spend, and a site hires only one laborer a week (`docs/testing/ai-economy-playtest.md`, "First verdict"). Not shown to be the line's only source. Vanilla 1.15.2 moved both again: `:9781` is the "queue" line (2026-11-19, the first 1.15.2 session, which this entry first read as "queues") and `:9767` the "queues" one, first logged on 2026-11-26 in a new 1836 game (136 lines in 33 minutes, beside 136 at `:9781`; the 1.15.2 exe, `57c82c481d9`, of every launch that week). Vanilla 1.15.3 moved the "queue" line to `:9842`: 883 lines on 2026-12-02 (the owner's campaign, 14:29 to 17:41, game 2001 to 2003). The "queues" line is `:9828` on 1.15.3, first logged on 2026-12-05 in a new 1836 observer game: 2,603 lines at each of `:9828` and `:9842`, always in pairs, from 17:24 to 18:22 and game 1836.8 to 1857.7. That is about 5,400 lines an hour, as the game ran 21 years in the hour, but about 250 a game year, against about 440 a game year on 2026-12-02, so the class has not grown. Tracked at `docs/audits/open_issues.md#l28-zero-construction-speed-with-a-queued-project-unattributed`.

### `common/decrees/extra_decrees.txt` — the engine checks a decree's country_trigger with no country
- tracked: `docs/audits/open_issues.md#l29-a-decrees-country_trigger-checked-with-no-country`

```
untyped trigger [ Scoped object of type 'country' is not valid (Country  (4294967295))
```

The engine re-checks each decree's `country_trigger` weekly (vanilla's decree file header: it "should invalidate the Decree on a weekly basis if found invalid"), and now and then it does so with the null country. Vanilla's own decrees log the same message in the same second, and the `<unknown>:0` untyped-trigger entry in the vanilla registry tags those; its `- stack: vanilla only` leaves this file's lines visible. Medical Outreach's trigger logged once on 2026-10-25. Script can't guard a root that is invalid before the block runs. Tracked at `docs/audits/open_issues.md#l29-a-decrees-country_trigger-checked-with-no-country`.

### `jomini_effect.cpp:1144` — culture merges: absorb results' generic gate reads flagged never-set
- source: `jomini_effect.cpp:1144`
- tracked: `docs/audits/open_issues.md#l30-culture-merges-absorb-results-generic-gate-reads-flagged-never-set`

```
Variable 'te_cm_home_r_brazilian' is used but is never set
Variable 'te_cm_home_r_dutch' is used but is never set
Variable 'te_cm_home_r_finnish' is used but is never set
Variable 'te_cm_home_r_han' is used but is never set
Variable 'te_cm_home_r_hindustani' is used but is never set
Variable 'te_cm_home_r_hungarian' is used but is never set
Variable 'te_cm_home_r_japanese' is used but is never set
Variable 'te_cm_home_r_mongol' is used but is never set
Variable 'te_cm_home_r_persian' is used but is never set
Variable 'te_cm_home_r_polynesian' is used but is never set
Variable 'te_cm_joined_brazilian_brazilian' is used but is never set
Variable 'te_cm_joined_british_british' is used but is never set
Variable 'te_cm_joined_chinese_han' is used but is never set
Variable 'te_cm_joined_dutch_dutch' is used but is never set
Variable 'te_cm_joined_filipino_filipino' is used but is never set
Variable 'te_cm_joined_finnish_finnish' is used but is never set
Variable 'te_cm_joined_french_french' is used but is never set
Variable 'te_cm_joined_hindustani_hindustani' is used but is never set
Variable 'te_cm_joined_hungarian_hungarian' is used but is never set
Variable 'te_cm_joined_japanese_japanese' is used but is never set
Variable 'te_cm_joined_mongol_mongol' is used but is never set
Variable 'te_cm_joined_persian_persian' is used but is never set
Variable 'te_cm_joined_polynesian_polynesian' is used but is never set
Variable 'te_cm_switched_brazilian' is used but is never set
Variable 'te_cm_switched_dutch' is used but is never set
Variable 'te_cm_switched_finnish' is used but is never set
Variable 'te_cm_switched_han' is used but is never set
Variable 'te_cm_switched_hindustani' is used but is never set
Variable 'te_cm_switched_hungarian' is used but is never set
Variable 'te_cm_switched_japanese' is used but is never set
Variable 'te_cm_switched_mongol' is used but is never set
Variable 'te_cm_switched_persian' is used but is never set
Variable 'te_cm_switched_polynesian' is used but is never set
Variable 'te_cm_wait_years_anglophone' is used but is never set
```

Thirty-four lines once per launch, from the culture merges (#1509). Thirteen merges absorb their parts into an existing culture (Hungarian, Han, Japanese ...; Mongol and Polynesian since #2627, their six names added from the 2026-12-18 log), and that culture is the merge's first core slot, held and acceptance-tested but never joined, converted or switched (see the culture merges system file). The generator writes its slot's triggers and the census helper's call like any other part's, so its joined, switched and result-pop reads name variables nothing sets; Anglophone's wait counter is read by its optional parts' waits and only a core wait adds to it, as documented. The reads sit behind `has_global_variable` or `?=` and read false, as they should. Each signature names its own variable, so a new never-set culture-merge name still shows. The 2026-11-08 triage removed the other 129 such names (results no wider merge takes, and the console dump). Tracked at `docs/audits/open_issues.md#l30-culture-merges-absorb-results-generic-gate-reads-flagged-never-set`.

### `gamedatabase.h:378` — culture merges: the restated vanilla trigger drops vanilla's copy
- source: `gamedatabase.h:378`
- source: `gamedatabase.h:394`
- tracked: `docs/audits/open_issues.md#l31-culture-merges-the-restated-vanilla-trigger-logs-a-duplicated-key`

```
Duplicated key has_indian_primary_culture will not be created from file: common/scripted_triggers/00_scripted_triggers.txt
```

One line per launch, and it is the override working: `00_a_te_culture_merge_vanilla_triggers.txt` sorts before vanilla's file, the first bare definition of a scripted trigger wins, and the engine names the copy it dropped, vanilla's. The signature names vanilla's file on purpose: a line naming the mod's file means the mod's copy lost, and that one must not be filtered.

### `gamedatabase.h:394` — hybrid cultures' dress: the restated clothes triggers drop vanilla's copies
- source: `gamedatabase.h:394`
- tracked: `docs/audits/open_issues.md#l35-hybrid-cultures-dress-the-restated-clothes-triggers-log-a-duplicated-key-each`

```
will not be created from file: common/scripted_triggers/00_clothes_triggers.txt
```

One line per restated trigger per launch (32 in 1.15.3), and it is the override working: `00_a_te_hybrid_dress_triggers.txt` (generated by `gen_assimilation_cultures`) sorts before vanilla's `00_clothes_triggers.txt`, the first bare definition of a scripted trigger wins, and the engine names the copy it dropped, vanilla's. The signature names vanilla's file on purpose: a line naming the mod's file means the mod's copy lost, and that one must not be filtered.

### `gamedatabase.h:394` — Base Construction Capacity: the one-setting copy drops vanilla's rule
- source: `gamedatabase.h:394`
- tracked: `docs/audits/open_issues.md#l32-base-construction-capacity-the-one-setting-copy-logs-a-duplicated-key`

```
Duplicated key free_construction will not be created from file: common/game_rules/00_game_rules.txt
```

One line per launch, and it is the copy working: `00_a_te_free_construction.txt` sorts before vanilla's file and `game_rules` keeps the first bare definition (read 2026-11-13, #1768). The signature names vanilla's file on purpose: a line naming the mod's file means the mod's copy lost, and that one must not be filtered.

### `jomini_effect.cpp:1144` — Terraforming: the save migration's per-site reads flagged never-set
- source: `jomini_effect.cpp:1144`
- tracked: `docs/audits/open_issues.md#l33-terraforming-the-save-migrations-per-site-reads-flagged-never-set`

```
Variable 'sr_site_terra_done_arcadia_planitia' is used but is never set
Variable 'sr_site_terra_done_callisto' is used but is never set
Variable 'sr_site_terra_done_ganymede' is used but is never set
Variable 'sr_site_terra_done_hellas_planitia' is used but is never set
Variable 'sr_site_terra_done_olympus_mons' is used but is never set
Variable 'sr_site_terra_done_titan' is used but is never set
Variable 'sr_site_terra_done_utopia_planitia' is used but is never set
Variable 'sr_site_terra_done_valles_marineris' is used but is never set
Variable 'sr_site_terra_done_venus' is used but is never set
```

Nine lines once per launch, from the Terraforming save migration (`sr_terra_worlds_migrate_once`, generated by `gen_solar_sites.render_terra_migration`). From mod 1.3.0 to 1.4.0 each of these sites kept its own record; since #2142 the work is the world's and nothing sets the per-site names, so the once-a-save migration that moves a 1.4.0 save's records into its worlds' is their only reader. Every read sits behind `has_global_variable` and reads false in a new game, as it should. The migration stays while a save from the last release may need it (`docs/guides/release_checklist.md` § 1; #2306 is its removal). Each signature names its own variable, so a new never-set Terraforming name still shows.

### `jomini_effect.cpp:1144` — Space fleets: the battlestation's break-off read flagged never-set
- source: `jomini_effect.cpp:1144`
- tracked: `docs/audits/open_issues.md#l34-space-fleets-the-battlestations-break-off-read-flagged-never-set`

```
Variable 'sr_fl_bs_bt_broke' is used but is never set
```

One line per launch, from the fleet battle (`sr_fleet_combat_effects.txt`). The passes that read only a unit's battle figures run over the nine slots and the Orbital Battlestation (`sr_bt_each_unit`, `N = bs`), and `sr_bt_me` and the pair test `sr_bt_paired` read whether a unit broke off. Only a slot's loss sets that (`sr_fl_bt_apply_at`); the battlestation's (`sr_bt_apply_bs`) fights until its strength is gone, by design, so for it the read is always false, which is the right answer. The signature names only the battlestation's variable: a slot's (`sr_fl_<n>_bt_broke`) listed would mean the break-off's set went missing, and must not be filtered.

### `jomini_effect.cpp:1144` — Colony ships: the count-to-strength migration's slot reads flagged never-set
- source: `jomini_effect.cpp:1144`
- tracked: `docs/audits/open_issues.md#l36-colony-ships-the-count-to-strength-migrations-slot-reads-flagged-never-set`

```
Variable 'sr_fl_1_colony' is used but is never set
Variable 'sr_fl_1_colony_stage' is used but is never set
Variable 'sr_fl_2_colony' is used but is never set
Variable 'sr_fl_2_colony_stage' is used but is never set
Variable 'sr_fl_3_colony' is used but is never set
Variable 'sr_fl_3_colony_stage' is used but is never set
Variable 'sr_fl_4_colony' is used but is never set
Variable 'sr_fl_4_colony_stage' is used but is never set
Variable 'sr_fl_5_colony' is used but is never set
Variable 'sr_fl_5_colony_stage' is used but is never set
Variable 'sr_fl_6_colony' is used but is never set
Variable 'sr_fl_6_colony_stage' is used but is never set
Variable 'sr_fl_7_colony' is used but is never set
Variable 'sr_fl_7_colony_stage' is used but is never set
Variable 'sr_fl_8_colony' is used but is never set
Variable 'sr_fl_8_colony_stage' is used but is never set
Variable 'sr_fl_9_colony' is used but is never set
Variable 'sr_fl_9_colony_stage' is used but is never set
```

Eighteen lines once per launch, from the colony-ship migration (`sr_fl_cf_points_migrate` in `sr_colony_ship_effects.txt`) and its self-check's trigger (`sr_fl_any_legacy_colony`, generated by `gen_space_fleets.py` from `LEGACY_COLONY_VARS`). From #2374 to #2384 a fleet slot held colony ships as a count and a stage; since #2384 it holds colony ship strength and nothing sets the old names, so the once-a-game migration that carries a game saved in between onto strength is their only reader (2026-12-04, the owner's 2029 save). It goes at the next save-breaking cut. Each signature names its own variable, so a new never-set fleet name still shows.

### `jomini_effect.cpp:1144` — Private Actors: the per-kind cleanup's reads of names some kinds never set
- source: `jomini_effect.cpp:1144`
- tracked: `docs/audits/open_issues.md#l37-private-actors-the-per-kind-cleanups-reads-of-names-some-kinds-never-set`

```
Variable 'te_pa_pv_acc_out' is used but is never set
Variable 'te_pa_pv_afo_out' is used but is never set
Variable 'te_pa_pv_aml_out' is used but is never set
Variable 'te_pa_pv_asm_ask' is used but is never set
Variable 'te_pa_pv_asm_neg' is used but is never set
Variable 'te_pa_pv_asm_out' is used but is never set
Variable 'te_pa_pv_csp_out' is used but is never set
Variable 'te_pa_pv_cus_out' is used but is never set
Variable 'te_pa_pv_frz_ask' is used but is never set
Variable 'te_pa_pv_frz_neg' is used but is never set
Variable 'te_pa_pv_frz_out' is used but is never set
Variable 'te_pa_pv_gold_out' is used but is never set
Variable 'te_pa_pv_inj_out' is used but is never set
Variable 'te_pa_pv_ip_out' is used but is never set
Variable 'te_pa_pv_lcd_out' is used but is never set
Variable 'te_pa_pv_mcr_out' is used but is never set
Variable 'te_pa_pv_neu_out' is used but is never set
Variable 'te_pa_pv_ovs_out' is used but is never set
Variable 'te_pa_pv_pob_ask' is used but is never set
Variable 'te_pa_pv_pob_neg' is used but is never set
Variable 'te_pa_pv_pob_out' is used but is never set
Variable 'te_pa_pv_pol_ask' is used but is never set
Variable 'te_pa_pv_pol_neg' is used but is never set
Variable 'te_pa_pv_pol_out' is used but is never set
Variable 'te_pa_pv_scr_out' is used but is never set
Variable 'te_pa_pv_stf_out' is used but is never set
Variable 'te_pa_pv_thr_ask' is used but is never set
Variable 'te_pa_pv_thr_neg' is used but is never set
Variable 'te_pa_pv_util_out' is used but is never set
Variable 'te_pa_pv_wit_out' is used but is never set
Variable 'te_pa_br_attack_x' is used but is never set
Variable 'te_pa_br_boycott_x' is used but is never set
Variable 'te_pa_br_defy_x' is used but is never set
Variable 'te_pa_br_fb_x' is used but is never set
Variable 'te_pa_br_fight_x' is used but is never set
Variable 'te_pa_br_nuke_x' is used but is never set
Variable 'te_pa_br_plot_x' is used but is never set
Variable 'te_pa_br_pol_x' is used but is never set
Variable 'te_pa_br_rob_x' is used but is never set
Variable 'te_pa_br_sanct_x' is used but is never set
Variable 'te_pa_br_strike_x' is used but is never set
Variable 'te_pa_br_un_x' is used but is never set
```

Forty-two lines once per launch (2026-12-13, launch #6). Two helpers build the name from their caller's parameter and drop it whether or not that kind ever wrote one. `te_pa_pv_liab_end` (`te_pa_pv_effects.txt`) drops `te_pa_pv_<id>_neg`, `_ask` and `_out` for every liability it ends, but a liability is negotiated (`_neg`), asked for (`_ask`) or set aside (`_out`) only for the kinds whose code writes it: the 30 names here are the ones no caller's `ID` reaches a write of. `te_pa_brief_roll_one` (`te_pa_brief_effects.txt`) rolls each kind of the brief from its `_n`, `_u` and `_x` tallies, and only the killings and the lost tax (`kill`, `tax`) ever add to `_x`: the 12 other kinds' reads sit behind `has_variable` and its drop. Each read is guarded (`has_variable`, or `te_pa_drop`'s own), so it reads false, which is the right answer. Each signature names its own variable, so a new never-set name still shows.

### `jomini_effect.cpp:1144` — Private Actors: the investigations' and foreign bids' older-save reads
- source: `jomini_effect.cpp:1144`
- tracked: `docs/audits/open_issues.md#l38-private-actors-the-investigations-and-foreign-bids-older-save-reads-flagged-never-set`

```
Variable 'te_pa_di_target' is used but is never set
Variable 'te_pa_di_pri' is used but is never set
Variable 'te_pa_di_power' is used but is never set
Variable 'iw_fb_seen' is used but is never set
```

Four lines once per launch, since #2604 (2026-12-13). A country held one investigation (`te_pa_di_target`, its priority `te_pa_di_pri` and its weight `te_pa_di_power`) until #2604 gave it several, by list; `te_pa_di_migrate` (`te_pa_di_effects.txt`) moves an older save's one into its list and drops the three names. The foreign bid's seen list `iw_fb_seen` is only cleared now, in `te_pa_fb_effects.txt`, for a save that has one. Nothing sets any of them in a new game, and each read sits behind `has_variable` or `has_variable_list`.

### `jomini_eventmanager.cpp:376` — the retired retooling cleanup's stub reported orphaned
- source: `jomini_eventmanager.cpp:376`
- tracked: `docs/audits/open_issues.md#l39-the-retired-retooling-cleanups-stub-event-logged-as-orphaned`

```
Event minor_events_timelineextended.100 is orphaned
```

One line per launch since 2026-12-08: the weekly retooling cleanup was retired, and `events/minor_events.txt` keeps its event empty so that a copy an older save still has queued finds it. Nothing fires it, by design. The signature names this event only, so a real event that loses its trigger still shows.
