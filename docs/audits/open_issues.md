# Open Issues

A running log of known bugs, suspicious patterns, incomplete features, and tech-debt notes discovered during code review. Items are grouped by severity. Add new items at the top of their section with a date stamp when they are discovered.

Last full review: 2026-04-24 (during Strategic Reserve System implementation).
Last cleanup pass: 2026-05-04 (M4 verified clean and a regression audit added; M5 statistics-mod log filter landed).
Last project-wide review: 2026-09-10 (static review without a game install: script-layer read, server/parser code review, docs-vs-tree drift, asset + test + lint sweeps). New items carry a 2026-09-10 stamp. Entries that review found already stale: M_NEW2 #4 (done by `orphaned_event_audit.py`), L2 (`je_decline_of_religion.txt` no longer exists), L5 (covered by `effect_trigger_validity_audit.py`), L1/L3 (scripts moved under `scripts/image_pipeline/` and `scripts/generators/`), L8 (`tooltip.gui:231` is now `:293`).

---

## HIGH

_(no open HIGH items — H1–H3 from the 2026-09-10 review were fixed 2026-09-12)_

---

## MEDIUM

### Findings from writing the player guide (2026-09-26, branch `docs/player-guide`) — RESOLVED 2026-09-27
**Status:** every item below was addressed by the fix PRs that followed, each independently reviewed and merged; none was play-tested, so each PR carries in-game checks. By PR: #505 item 1 (with `change_variable_clamp_audit`); #506 items 6–8, 21, and the Enforce Cultural Acceptance and War Propaganda items of 22; #507 items 12 and 18, and the Mars reward, space race and custom-religion `NOR` items of 22; #508 items 2–5 and the Mandate System item of 22; #510 items 13–15 and 17; #511 items 9–11, 16, 19 and 20; #512 the `te_unused` detection item of 22. Some fixes needed owner decisions and differ from the "Fix" suggested here; the PR descriptions record what shipped. Kept below as the record of what was found.

Two agents read each system's script end to end while writing and fact-checking `docs/player_guide/`, and turned up the items below. The guide describes what the script does, so it doesn't promise the broken behaviour. The same PR's description also lists the localization strings that promise effects the script doesn't deliver, and the design docs that have drifted from the script.

Ordered by player impact. "Confirmed" means a reviewer traced it through the script. Nothing was play-tested.

1. **`change_variable { max = N }` used as a floor (10 sites).** In the engine's value operations `max` caps and `min` floors (vanilla script values clamp with `min = 0 max = 1`). So:
   - `events/nuclear_weapon_events.txt:1630,1653,1690,1762,1815`: the progress-costing options of "Critical Incident" and "Unexpected Dividends" set first-device progress to 0 (or leave it negative). The tooltips promise −5 to −25.
   - `common/scripted_effects/covert_warfare_effects.txt:1377,1381,1384`: `iw_election_worst_phase` stays 0, so Election Interference's penalty never applies.
   - `common/scripted_effects/treaty_article_effects.txt:69,99`: the Intelligence Sharing defence-shield boost is never positive. The comment even says "min 0".

   Fix: `min =`. Worth a debug probe first, and probably an audit for the pattern.
2. **Colonial collapse never runs.** `common/scripted_effects/colonial_collapse_effects.txt:25-27` has `any_civil_war = { always = no }` inside the implicit-AND limit. It runs yearly for every country and does nothing. The comment at :11-12 also claims a Decolonization-tech gate that isn't there.
3. **Post-independence decolonization events can't fire.** In `events/decolonization_events.txt`:
   - .7 (:806), .15 (:1772), .16, .17, .18 and .21 require `has_journal_entry = je_colonial_empire` on the freed colony itself.
   - So independence nationalization (.15, from `on_become_independent`) never happens.
   - .19 and .20, and .62 and .63, sit downstream of these and can't fire either.
   - Already noted in `common/scripted_effects/decolonization.txt:156-162`.
4. **Colonies freed in a colonial collapse get no legacy.** `je_colonial_empire.txt:258` runs `colonial_empire_je_cleanup_effect`, which removes `colonial_*_months`. That happens before the .201 and .204 options call `form_decolonized_country`, which reads them (`decolonization.txt:35-81`).
5. **Acceptance compared on the wrong scale.** `colonial_empire_triggers.txt:325` and `:523` test `state_average_culture_pop_acceptance … value < 0.6` on a 0–100 scale. The low-acceptance branch almost never fires, and `is_unintegrated_culturally_distinct_state` is effectively always false.
6. **Enforce Privatization is inverted.** `common/treaty_articles/105_enforce_privatization.txt:42-51` (`possible`) and `:59-74` (`can_ratify`) require the country forced to privatize to be the market economy. The receiver must be the state-led one.
7. **Religious Mission Rights non-fulfilment is inverted.** `106_religious_mission_rights.txt:77-88` counts the article as broken when the conceding country does *not* have State Atheism, so it stays frozen.
8. **Population Transfer checks** (`extra_treaty_articles.txt:2499-2525`):
   - The high-acceptance block looks for the conceding country's cultures in the receiver's states, so it blocks whenever the receiver hosts none.
   - The Universal Citizenship check sits on the conceding side, though the comment says the proposer.
9. **Strategic Reserve silo.** `common/production_methods/strategic_reserve_pms.txt:79` puts `building_employment_bureaucrats_add = 1000` in `country_modifiers`, so every silo level may add bureaucrat jobs to every building in the country.
10. ~~**Railways stop producing Bulk Transportation under Transport principle tier 3.**~~ Resolved: `extra_pms.txt` REPLACEs all three `pm_*_trains_principle_transport_3`, and since #1050 every railway method produces Transportation.
11. **Global warming:**
    - `common/script_values/extra_script_values.txt:863` (`gw_emission_multiplier_script_value`) has no floor. Policies, a level-9 ministry and principle tier 5 together pass −100%, so burning fossil fuels would remove carbon.
    - `common/on_actions/extra_on_actions.txt:719`: a country joining a market keeps its own market-wide policies and can't repeal them, because repeal needs market leadership.
12. **Heir Education:**
    - `heir_education_effects.txt:423,434,443,444,454,465` call `set_ideology` to `ideology_liberal`, `ideology_patriarchal` and `ideology_pious`, which lack `character_ideology = yes`. Those rolls are no-ops.
    - `je_heir_education.txt:142-150`: on an heir change, the focus variables are cleared but the `heir_ed_*_focus_active` modifiers stay. They keep charging 100 authority each, and the Stop buttons are hidden.
13. **World War:**
    - "Enter the War" (`world_war_buttons.txt:499-505`) is visible only to countries that can't use it. Late entry happens only through The Hour of Decision.
    - Lend-Lease's "world war under way" branch (`:198/207`) checks the country's own belligerent flag.
14. **UN:**
    - `un_buttons.txt:513`: lifting sanctions removes every sanctions regime, not just the enforcer's.
    - `un_state_effects.txt` (`un_state_on`): a country that signs the Charter before its journal entry is active stays outside. AI signers answer at once.
15. **Covert Warfare.** The defender event's cooldown decays only in `je_covert_warfare.txt:283-294`, so a country without that entry sees `covert_warfare.2` once per game. `iw_last_exposed_age` has the same problem.
16. **Tourism.** `common/script_values/tourism.txt:2850-2864`: the park bonus multiplies by (1 + appeal/200), but appeal is already on a 0–1 scale, so the scaling is at most +0.5%. Probably meant `divide = 2`.
17. **Nuclear:**
    - The Monopoly Window strike (`nuclear_incident_events.txt:1481`) skips the Rules of War gate.
    - "Give the launch order" (`:133`) skips every gate. The intent is unclear.
    - The monthly incident roll passes fractional per-mille chances (`nuclear_deterrence_effects.txt:1397`). If the engine truncates them, Routine incidents never fire.
18. **Civil rights.** The 75 milestone fires `movement_events_te.16` (`je_civil_rights.txt:387`), whose trigger (`movement_events_te.txt:900`) needs a discriminatory law. Other countries silently get no milestone.
19. **Navy:**
    - Sonar Suite, the ASW Destroyer bonuses and the era-7 sub-accuracy grant (`extra_utility_modifications.txt:17`, `extra_ship_types.txt:68-69`, `era_7.txt:336`) apply only to the base game's Submarine, not the mod's three new submarines.
    - Aegis Air Defense, Composite Armor Plating, Helicopter Pad and Underway Replenishment (`extra_utility_modifications.txt:106/131/156/181`) are in no ship's slot list.
20. **Banking status labels are swapped.** "Bubble Frenzy" fires at 65–85 but says "(85+)", and "Bubble Extreme" the reverse (`je_banking.txt:261,264`; `te_miscellaneous_l_english.yml:1164,1167`).
21. **Broken localization line.** `te_miscellaneous_l_english.yml:474` has `POWER_BLOC_COHESION_LEADER_INFAMY` glued onto the end of the `POPULATION_TRANSFER_BLOCKED_HIGH_ACCEPTANCE` line.
22. **Smaller items:**
    - The Mandate System decision has no retake guard (`extra_decisions.txt:241-284`).
    - Enforce Cultural Acceptance can't be used, because its unlock boolean is never granted.
    - `sr_mars_resource_extraction` is never granted.
    - `space_race_events.1` option b adds a timed `sr_suborbital` over a permanent one.
    - Custom-religion trait exclusivity uses multi-child `NOT = { … }` (`timeline_extended_scripted_buttons.txt:2534` and 17 siblings); `NOR` would be unambiguous.
    - The War Propaganda decree's +0.1 escalation rounds to 0 on its own.
    - Several live keys sit in `te_unused_l_english.yml`, pointing at `organize_loc` detection gaps: the `nd_tt_*` keys reached through `$VAR$` substitution, the "Reunify the Nation" war goal name, and the banking reason keys for other economic systems.

### Ticketed 2026-09-12 — items M6–M14 / L18–L22 from the 2026-09-10 review moved to GitHub issues
Detail lives on the issues; this tracker only keeps the pointer so the review header stays meaningful.

| Review item | Issue |
|---|---|
| M6 parser: `!=`/`?=` dropped, operator overwrite on repeated keys, duplicate collapse, dup top-level key aborts file | #241 |
| M7 `/reload`: crashing generator never reaches `warnings`; writers run after the parse | #242 |
| M8 `path_constants` eager resolution blocks audits/tests without the game | #243 |
| M9 red tests: stale `test_pm_costs` assertion, unconditional PIL import | #244 |
| M10 `format_paradox_tabs.py` is Python 3.12-only | #245 |
| M11 724 MB of uncompressed textures, 318 MB unreferenced `backup_originals/` | #246 |
| M12 no CI, `.github/` gitignored | #247 |
| M13 docs drift sweep | #248 |
| M14 anchor slug rule / registry cache key | #249 |
| Suggestion: iterator-`limit` and multiplier-variable parse-time audits | #250 |
| L18 pulse-wiring leftovers | #251 |
| L19 stray tracked files from the import commit | #252 |
| L20 `ruff --select F` findings | #253 |
| L21 server hardening nits | #254 |
| L22 packaging nits | #255 |

### M_NEW2. Event-tooling categories (#2-#4) — tooling landed 2026-09-25
**Tooling:** `event_magnitude_audit.py` covers category #1 of the four-part event-quality plan (2026-05-04, `docs/engine/event_magnitude_report.md`). The rest:

- **#2 Pulse-event narrative drift** and **#3 event-chain invisibility** — covered by `event_context_audit.py` (2026-09-25; `docs/engine/event_context_report.md`, `GET /event-context-audit`, `GET /event-dispatch/<id>`, `--strict` in CI). It builds a dispatch graph of every mod event (with scope switches, guards and chooser status) and flags `unchosen_self_action` (text claims the recipient's own action though it can arrive unchosen — `international_relations_events.106` "answered our information campaign" was the canonical case), `imputed_foreign_action` (the event picks another country, says it acted, and punishes it) and `system_ungated` (the event talks about a mod system without reading it — the class PR #418 fixed by hand). A manual sweep of all 820 events ran alongside; its findings were fixed across the event-agency PRs, and the checks are heuristics (27 of that sweep's 42 confirmed findings), so a judgement pass stays worthwhile for new content. The example given here originally — a `un_events.txt` veto flavour event firing without a veto — was `un_events.11`, already fixed by the UN redesign (#419).
- **#4 Orphan event-bug detection** — done by `orphaned_event_audit.py`.

Suppress an intentional `event_context_audit` flag with a check-tagged `# REVIEWED YYYY-MM-DD (<check>): rationale` line inside the event (not the opening line, which three other audits read).

---

## LOW

### L1. Bare `except Exception:` in Python generators
**File:** [convert_event_image.py#L78](../convert_event_image.py#L78) (and L185, L190), [generate_event_images.py](../generate_event_images.py)

**Problem:** Broad except clauses hide the actual error type. When a batch image job fails, it reports "failed" with no indication whether it was a network error, disk error, or model error.

**Fix:** Narrow to `except (IOError, OSError, RuntimeError, requests.RequestException):` and log the exception class. Trivial.

### L2. Design-note TODO in JE gating
**File:** [common/journal_entries/je_decline_of_religion.txt#L52](../common/journal_entries/je_decline_of_religion.txt#L52)

**Problem:** `# TODO: could also gate on total secularization / state atheism`. Design note, no behavioral bug.

**Fix:** Either implement the additional gate or delete the TODO. Trivial.

### L3. Generator template leaves TODO placeholders in output
**File:** [gen_event.py#L391-L399](../gen_event.py#L391)

**Problem:** The event scaffolding template emits `title = "TODO: Event Title"`-style placeholders. Expected for a scaffolding tool, but worth a reminder that any generated event must have its placeholders filled before shipping.

**Fix:** No code change needed. Consider adding a post-generation lint that greps generated events for `TODO:` and warns. Nice-to-have.

### L5. Scripted-effect-invocation false-positive audit
**Across:** repo-wide

**Problem:** No formal tool checks that every `foo = yes` call in a script body resolves to a defined `scripted_effect`. A typo like `sr_monthly_updatte_effect = yes` would silently do nothing.

**Fix:** Extend `mod_state_server.py` with an endpoint that cross-references scripted-effect invocations against definitions. Medium complexity; useful for the whole mod.

### L6. `PMG name =` override used in some older PMs
**File:** various (minor)

**Problem:** Some PMGs use `name = "UPPERCASE_LOC_KEY"` overrides instead of relying on the default id-based loc key. Not a bug, but inconsistent with the mod's prevailing convention and makes loc harder to find.

**Fix:** Standardize on id-based loc keys over time. Not urgent.

### L7. Mod harvest-condition sound-entity states missing
**File:** `gfx/models/environment/` (mod-side `.asset` override does not exist yet)

**Problem:** `common/harvest_condition_types/extra_harvest_condition_types.txt` defines `bull_market` / `bear_market` / `market_downturn` / `financial_panic`, but `harvest_condition_sound_entity` (in vanilla `gfx/models/environment/harvest_conditions.asset`) has no corresponding states. Engine emits `Couldn't find any animation state for harvest condition type 'bull_market'` (etc.) once per condition activation, source `harvest_condition_graphics.cpp:52`. Functional impact: silent — engine just doesn't play a sound. Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** Add a mod-side `.asset` file (e.g. `gfx/models/environment/harvest_conditions_extra.asset`) with ~16 silent-sound state entries (4 intensity levels × 4 mod conditions), modelled on vanilla `harvest_condition_sound_entity` entries like `drought_1`. Verify in-game by activating the conditions in a test save and watching `game.log` for the warning to disappear.

### L8. Mod tooltip.gui vertical scrollbar template warning
**File:** [gui/tooltip.gui:328](../gui/tooltip.gui#L328)

**Problem:** Mod's scrollable `FancyTooltipWidgetType` uses `scrollbar_vertical = { using = vertical_scrollbar }` — the same exact pattern vanilla uses successfully in `block_windows.gui` and `building_browser_panel.gui`. The engine emits `gui/tooltip.gui:328 - Could not find template 'vertical_scrollbar'` (source `pdx_gui_factory.cpp:628`) once at type registration. Likely a parse-time false-positive resolved in pass-2; scrollable tooltips render correctly in-game. Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** Investigate why vanilla's identical syntax doesn't trigger the warning while the mod's use does. Candidate angle: the surrounding `type FancyTooltipWidgetType = container { ... }` declaration may differ from the vanilla `type default_popup = window { ... }` used by `block_windows.gui` in a way that affects template resolution timing. If a syntactic change silences it, apply; otherwise leave filtered.

### L10. Mod loc-only variables flagged unused
**Files:**
- `common/scripted_effects/cultural_hegemony_effects.txt` — the Top Cultural Powers rows' `ch_board_*` variables (`ch_board_row_write`, since 2026-10-27; the `ch_rank_*_{sol,art,prs,tech,raw}` globals before)
- `common/scripted_effects/nuclear_weapon_effects.txt` — `nuke_rank_*_stockpile` globals
- `localization/english/te_concepts_l_english.yml` — `[GetGlobalVariable('…').GetValue]` reads; `te_miscellaneous_l_english.yml` and the board in `cultural_hegemony_widget.gui` — `ScriptContainer.GetVariableValue('ch_board_…')` reads

**Problem:** Mod uses `set_global_variable` to expose per-rank breakdown values (cultural-hegemony component scores, nuclear stockpiles) to tooltip text via `GetGlobalVariable('ch_rank_N_sol')` etc. in concept tooltips. The engine explicitly tracks variable reads but notes "use in localization doesn't count due to technical limitations," emitting `Variable 'X' is set but is never used` (source `jomini_effect.cpp:1140` from 1.15, `:1135` on 1.14.5) once per variable at load. Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** Re-architect the affected loc tooltips to compute their values from script values (which the engine tracks correctly) rather than globals exposed for read. Large refactor with no functional gain; deferred until the wider concept-tooltip system gets revisited. Or, if the engine ever adds loc-read tracking, this self-resolves.

### L11. Banking-cycle JE title custom-loc scope-validation burst
**Files:**
- `common/customizable_localization/zzz_extra_custom_loc.txt:1` — `te_banking_cycle_title` (`type = country`)
- `localization/english/te_journal_entries_l_english.yml:11` — `je_banking_cycle:0 "[GetPlayer.GetCustom('te_banking_cycle_title')]"`

**Problem:** The Banking Cycle JE name uses `[GetPlayer.GetCustom('te_banking_cycle_title')]` to vary the title by economic law ("Boom & Bust Cycle" / "Logistics & Allocation Gauge" / "Cooperative Finance Dashboard"). The title **renders correctly in-game**, but the engine emits `Object of type 'country' is not valid for 'te_banking_cycle_title'` (source `jomini_custom_text.h:91`) — measured at ~83 writes in a single ~1-second burst per panel render (error.log only, 0 in debug.log). No visual or gameplay effect; the only cost is a brief one-time hitch of synchronous error-log writes when the JE panel renders. Vanilla never uses `GetCustom` in a JE-name loc; the likely cause is that the JE name renders in a `journal_entry` data context that validates the country-typed `GetCustom` against the call-site rather than `GetPlayer`'s return. Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix (deferred — user opted to keep the dynamic title):** match the JE render context's scope chain instead of `GetPlayer` (e.g. resolve the country from the `journal_entry` scope), or convert the law-conditional title to a non-`GetCustom` mechanism. Requires in-game iteration to find the accessor that resolves cleanly — not worth it for a cosmetic per-render burst unless the hitch ever becomes noticeable.

### L12. Script-only modifier types emit "defined in script but not in code" (by-design)
**Files:** `common/modifier_type_definitions/*.txt` (~120 mod-defined modifier types across covert_warfare, space_race, mod_entity, banking, strategic-reserve, pb-principles, etc.)

**Problem:** Every mod-defined modifier type that no engine *code* system consumes emits `Modifier type definition X is defined in script but not in code, it should either be added to code or removed` (source `modifier_type_definition_database.cpp:43`) once at load — ~120 entries. **Verified benign (2026-05-24):** these are script-only modifier types, the same construct as vanilla's `00_modifier_types/03_modifier_types_script_only.txt`. They are recognized by `/modifier-search` (e.g. `country_intelligence_capacity_add` → entity_count 42), pass `modifier_visibility_audit`, are applied via `static_modifiers`/techs, and are read via `modifier:X` in script values (`space_race_values.txt:70`, `covert_warfare_script_values.txt:50`, `extra_effects.txt:1142`). The warning only notes they have no engine-code reader — correct for script-side custom modifiers. Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** None needed — unfixable without deleting the modifiers (which would break the systems that use them). Documented here only to satisfy the noise-registry cross-reference and so a future triage doesn't re-investigate. The signature `is defined in script but not in code` is specific to this benign case; a genuinely-invalid modifier is caught at parse time by `modifier_visibility_audit`, not this runtime warning.

### L13. Mod event override duplicate-event-ID notices
**Files:** `events/te_formation_overrides.txt:21` (vs vanilla `events/misc_unifications.txt:1042`)

**Problem:** Overriding vanilla `formation.17` logs `Duplicated event ID 'formation.17' found. New Location: 'events/misc_unifications.txt:1042', Previous Location: 'events/te_formation_overrides.txt:21'` once per launch. Benign **because the mod file is `Previous`** — the engine keeps `Previous` and rejects `New`, so the mod's copy wins (see the 2026-05-24 log-triage lesson). Only investigate if a future entry shows the **mod** file as `New`.

**Fix:** None needed while the override is intentional; delete this entry if `te_formation_overrides.txt` is ever retired.

### L14. GUI-injected event targets flagged never-set
**Files:** `common/script_values/gui_chart_script_values.txt` + `gui/market_panel.gui` (`base_market`), `common/script_values/te_budget_generated_values.txt` + `gui/te_budget_generated_charts.gui` (the budget rows), the Strategic Reserve panel (`sr_rival`)

**Problem:** A script value reads `scope:<name>` that a `.gui` sets with `GuiScope…AddScope('<name>', …)`. The parse-time validator can't see GUI `AddScope` calls, so it logs `Event target '<name>' is used but is never set` once per name per launch: about 420 lines since the budget panel's groups (2026-10-05). The charts work (documented at `gui_chart_script_values.txt:60-62`).

**Fix:** None possible script-side — the scope genuinely is set only from GUI data context. Triage hides them with `tag_gui_injected_scopes` (`game_log_reader.py`), which tags only names some mod `.gui` or loc string passes to `AddScope`.

### L15. Vanilla principles orphaned by REPLACE:principle_group overrides
**Files:** `common/power_bloc_principle_groups/extra_power_bloc_principle_groups.txt:173`

**Problem:** `REPLACE:principle_group_sacred_civics` swaps the group's member list to the mod's `principle_sacred_civics_N_mod` variants, leaving vanilla `principle_sacred_civics_1..N` in the database but in no group → `Principle principle_sacred_civics_1 is not part of any group` once per launch. Harmless: group-less principles are unpickable.

**Fix:** None needed — inherent to the REPLACE-group pattern. Same applies to any future `REPLACE:principle_group_*` that drops vanilla members.

### L16. Historical law seeding vs `unlocking_technologies` retention warnings (1.13.9+)
**Files:** `common/history/extra_history.txt`, `common/laws/extra_laws.txt` (lawgroup file order)

**Problem:** Vanilla 1.13.9 added a load-time validation that logs `Country <TAG> is not permitted to retain law <Name>` for every country holding a law whose `unlocking_technologies` it lacks. Two mod cases, both warning-only:

1. **Decentralized nations, not a transient (fixed 2026-11-05).** The mod's lawgroups list laws in menu order, so a tech- or law-gated law sits first in `lawgroup_privacy_rights`, `lawgroup_rules_of_war`, `lawgroup_right_to_information`, `lawgroup_criminal_justice` (since #520) and `lawgroup_minority_rights`, and the engine gives every country each group's first law. This entry used to call the 158 × 3 lines (and 146 for Penal Labor Camps) a transient that `extra_history.txt`'s GLOBAL `every_country` baseline then replaced. A save disproved it: every one of those lines names a decentralized nation, and in the first new game after #1408 all 158 still held Intrusive Surveillance, Total War, State Secrets, Penal Labor Camps and Violent Hostility in its 1837 save. `every_country` there never reaches decentralized nations, and they take no events and no monthly pulse, so nothing mended them later. Until #1408 the history-time law sweep (`on_law_activated`) had replaced Violent Hostility with Discrimination for them (and Penal Labor Camps for 11), which hid the gap; its start-date gate uncovered it, adding 146 Violent Hostility lines. `extra_history.txt` now repeats the baseline in an `every_decentralized_country` block (`test_history_law_baseline.py` keeps the lists equal), and the once-a-game `TE_SELF_CHECK … decentralized_law_baseline` says whether it lands. The five laws are no longer in `mod_known_noise.md`, so if their lines come back they show in triage.
2. **Deliberate historical seeds (~36 pairs):** GBR on Gold Standard since 1821, Prussian Kriegsministerium 1808, Statute of Anne 1710, north-German Civic Monolingualism (kept again since #1408), colonial-slavery seeds, the USA's Constitutional Review (Marbury v. Madison, 1803; Judiciary, registered 2026-10-25), Greece's and Serbia's State-Led Language Reform (before `mass_media`; registered 2026-11-05), … — history flavor trumps tech gates. Countries keep the law (they can never lose a tech requirement they never had). Serbia didn't: it starts on No Schools, which disallows the reform, and the first monthly sweep swapped it for Local Vernacular (#1411). Since 2026-11-06 its seed also enacts Religious Schools when it holds No Schools (the Principality's church schools), so the reform stands. Religious Schools needs Rationalism, so a Serbia without it logs one more retention line of this class, for Religious Schools; and Religious Schools is disallowed under Serfdom, which would lose both seeds to the sweep. Check in the next new game: the 1837.1.1 autosave's SER holds `law_state_led_language_reform` and `law_religious_schools`.
3. **History seeds the first monthly sweep swaps (since #1408, registered 2026-11-05).** The law sweep no longer runs mid-history, so a seed the law's own requirements reject is logged at load and replaced at the first monthly pulse instead of during history: Freedom of Contract for the five countries whose economic system doesn't unlock it (Mecklenburg, Persia, Mascara and the Papal States' and Congress Poland's dynamic tags; `extra_history.txt` seeds it wherever Guilds isn't held), and vanilla's Elected Bureaucrats for Portugal, Spain, Moldavia and Wallachia. None of the nine holds it in the 1837 save.

**Fix:** Class 1 is fixed (play-test row in `docs/testing/vanilla-1-15-playtest.md`). Classes 2 and 3 are by design; keep. If a *new* law name appears in these warnings that matches no class, investigate instead of assuming noise.

### L23. Console-only debug test events logged as orphaned (by design)
**Files:** `events/te_debug_*_events.txt` (seven today: ch, colonial_empire, covert, gw, nuclear, space_race, un)

**Problem (2026-09-19):** The test consoles are events fired by hand from the console (`event te_debug_<x>.1`). Nothing in script fires them, so the engine logs `Event te_debug_<x>.1 is orphaned` (source `jomini_eventmanager.cpp:376`) at load for each one. The event definitions already carry a `# REVIEWED` comment for `orphaned_event_audit`. Filtered from log triage via `docs/audits/mod_known_noise.md`. The signature there is only `Event te_debug_`, so a real mod event that becomes orphaned still shows up in triage.

**Fix:** None needed while the consoles exist. A new `te_debug_*` console needs no registry change. Delete this entry if the consoles are ever removed.

### L26. Grand Monuments v2 load-time notices
**Files:** `events/monument_events.txt` (`monument_events.11`), `common/scripted_effects/gm_commission_effects.txt` (`gm_com_begin`)

**Problem (2026-10-07):** Grand Monuments v2 (#759) logs two lines once per launch. (Another, `Database type building_gm_name_carrier_anchor has missing texture`, went on 2026-10-25, when the placeholder building was given a `background`: the slot `guitexturehandler.h:155` reports missing is the building panel's background, `scripting_best_practices.md`.)
- `No default option in event monument_events.11.` (`event.cpp:410` from 1.15, `:358` on 1.14.5). By design: the skin choice leaves out `default_option` so that an expired event takes its first valid option, the most specific skin (the note above its Hebrew option).
- `Flag 'leader' is used but is never set` (`jomini_effect.cpp:1144`, `:1139` on 1.14.5). `gm_com_dedication` is set as `flag:$DEDICATION$`, which the parse-time validator cannot see.

Filtered from log triage via `docs/audits/mod_known_noise.md`, whose signatures name these two. (`Flag 'memorial' is used but is never set` went with #1407 on 2026-11-06: 1.15 loads no save from before #909, which retired the Memorial form, so the branches that named it are gone.)

**Fix:** None needed.

---

### L27. Ship transfer reciprocal check reads mod mutual articles
**Files:** vanilla `common/treaty_articles/31_ship_transfer.txt:58`; the mod's mutual articles `joint_military_exercises`, `intelligence_sharing_pact` (`common/treaty_articles/extra_treaty_articles.txt`), `cultural_exchange_program`, `nuclear_arms_limitation`

**Problem (2026-10-11, registered 2026-10-17):** vanilla's `SHIP_TRANSFER_REQUIRES_RECIPROCAL_ARTICLE` check walks the draft's article options, skips `alliance` and `defensive_pact` (vanilla's only mutual articles) and reads `target_country` on the rest. A mod mutual article in the same draft logs three lines per evaluation: `Can only get target_country of directed article options. <article> is not directed`, `Event target link 'target_country' returned an unset scope` and `Invalid left side during comparison 'target_country'`. The outcome is still right: a mutual article can't be the reciprocal directed one, and the comparison fails as the check wants. Six lines on 2026-10-17, 34 across the 2026-10-10 and 2026-10-11 observer runs.

Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** only a whole-article override of vanilla's `ship_transfer` that skips every mutual article (`kind`, or the four by name), which the mod avoids for vanilla content (INJECT over REPLACE). Owner's call; nothing to do while the result stays correct.

### L28. Zero construction speed with a queued project (unattributed)
**Files:** none named; the engine's `country.cpp:9608` (`:9594`, worded "queues", in the 2026-10-11 logs); `:9794` and `:9780` since vanilla 1.15 (2026-11-06)

**Problem (2026-10-25):** `Failed to approximate weeks left in construction queue: The total construction speed is zero. Returning max int...` logs 20 to 40 times a minute through a long game, a third of `error.log` on 2026-10-24 (3,208 lines in three and a half hours), with no country and no script frame. The 2026-10-11 observer runs logged it too. Some country holds a construction queue and has no construction at all. Two candidates, neither checked: a country with no states (vanilla's base construction, `country_gdp_construction`, scales with GDP, which is 0 there), or a construction-market country whose sites produce nothing (§ Construction as a Market Good, `docs/systems/mod_systems/construction.md`).

Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** find the country first: on an autosave from such a session, list the countries with queued construction and their states and construction (`scripts/analysis/save_country_probe.py`). If they are stateless countries, it is vanilla's estimate and moves to `docs/vanilla/vanilla_known_bugs.md`; if they are construction-market countries, it is ours.

### L29. A decree's country_trigger checked with no country
**Files:** `common/decrees/extra_decrees.txt` (any decree with a `country_trigger`; `decree_medical_outreach` so far)

**Problem (2026-10-25):** now and then the engine evaluates a decree's `country_trigger` with the null country, and the trigger fails at its opening line: `untyped trigger [ Scoped object of type 'country' is not valid (Country  (4294967295)) ]`. Vanilla's decrees fail the same way in the same second. Once on 2026-10-25 (Medical Outreach, line 287); the archived observer runs logged it about as often as vanilla's decrees (as line 281, before the decree's comments grew).

Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** none in script: the root is invalid before the trigger's first line runs. Tracked so a rise in the count shows.

---

### L30. Culture merges: absorb results' generic gate reads flagged never-set
**Files:** `scripts/generators/gen_culture_merges.py` (the slot triggers and status rows), `common/scripted_effects/te_culture_merge_effects.txt` (`te_cm_census_part`)

**Problem (2026-11-08):** the engine's load-time validator logs `Variable '<name>' is used but is never set` for 34 culture-merge names, once per launch (28 until #2627 added the Mongol and Polynesian merges, 2026-12-14): for each of the thirteen absorbing merges, `te_cm_joined_<m>_<r>` (the merge's own result in its first core slot never joins) and, for the ten of those whose result no wider merge takes, `te_cm_switched_<r>` and `te_cm_home_r_<r>`; and `te_cm_wait_years_anglophone`, which Anglophone's optional parts' waits read and only a core wait adds to. Every read is guarded and reads false, as the design wants. The same triage pruned the other 129 names (`te_cmg_<m>_result_switched` is `always = no` for a result no wider merge takes; the console dump names only variables something sets).

Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** give the absorb result's slot its own trigger shapes in the generator (no joined or switched test where `_is_absorb_result` holds) and a `te_cm_census_part` variant without the joined and result-pop reads; let Anglophone's optional waits skip the cap test, since nothing raises that counter. Worth it only alongside other work on those emitters.

---

### L31. Culture merges: the restated vanilla trigger logs a duplicated key
**Files:** `common/scripted_triggers/00_a_te_culture_merge_vanilla_triggers.txt` (generated by `scripts/generators/gen_culture_merges.py`)

**Problem (2026-11-09):** the mod restates vanilla's `has_indian_primary_culture` with the Dravidian merged culture added, as a bare copy in a file that sorts before vanilla's `00_scripted_triggers.txt` (the first bare definition of a scripted trigger wins). The engine then drops vanilla's copy and logs `Duplicated key has_indian_primary_culture will not be created from file: common/scripted_triggers/00_scripted_triggers.txt` once per launch. That line is the override working. If it ever names the mod's file instead, the mod's copy lost.

Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** none wanted while the override stands (`docs/systems/mod_systems/culture_merges.md` § Leaving the Primary Cultures). It goes when the trigger leaves `culture_merge_primary_ledger.TRIGGER_OVERRIDES`.

### L32. Base Construction Capacity: the one-setting copy logs a duplicated key
**Files:** `common/game_rules/00_a_te_free_construction.txt`

**Problem (2026-11-13):** the mod cuts vanilla's `free_construction` rule to one setting with a bare copy in a file that sorts before vanilla's `00_game_rules.txt` (#1768). The engine keeps the first copy and logs `Duplicated key free_construction will not be created from file: common/game_rules/00_game_rules.txt:42` (`gamedatabase.h:394`, in `error.log` and `debug.log`), once a launch. Read in the harness run of 2026-11-13.

Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** none wanted while the copy stands (`docs/systems/mod_systems/game_rules.md` § A base-game rule the mod cuts down).

### L33. Terraforming: the save migration's per-site reads flagged never-set
**Files:** `common/scripted_effects/sr_sites_generated.txt` (`sr_terra_worlds_migrate_once`, generated by `scripts/generators/gen_solar_sites.py` `render_terra_migration`)

**Problem (2026-12-02, #2299):** the engine's load-time validator logs `Variable 'sr_site_terra_done_<key>' is used but is never set` for the nine sites that kept their own terraforming record from mod 1.3.0 to 1.4.0 (Venus, Titan, Callisto, Ganymede and Mars's five), once per launch. Since #2142 (2026-11-27) the work is the world's, nothing sets the per-site names, and only the once-a-save migration reads them, to move a 1.4.0 save's work into its world's record. A new game finds none and only sets the marker. The migration serves saves of the last release, which ran on vanilla 1.15, so it is not the 1.14-era code that 1.15's save break retired.

Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** remove the migration, with the Mars sites' `sr_site_terra_kept_<key>` floor it alone writes, once the owner decides 1.4.0 saves no longer need it (#2306 lists the pieces).

### L34. Space fleets: the battlestation's break-off read flagged never-set
**Files:** `common/scripted_effects/sr_fleet_combat_effects.txt` (`sr_bt_me`), `common/scripted_triggers/sr_fleet_triggers.txt` (`sr_bt_paired`)

**Problem (2026-12-02, #2299):** the engine's load-time validator logs `Variable 'sr_fl_bs_bt_broke' is used but is never set` once per launch. The battle's passes that read only a unit's figures run over the nine slots and the Orbital Battlestation (`sr_bt_each_unit`, `N = bs`), and the pair test reads whether a unit broke off. Only a slot's loss can set it (`sr_fl_bt_apply_at`); the battlestation's (`sr_bt_apply_bs`) fights until its strength is gone, by design, so for `bs` the read is always false, which is the right answer.

Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** none wanted: giving the battlestation its own copies of `sr_bt_me` and `sr_bt_paired` to skip one always-false read would double the pair test.

### L35. Hybrid cultures' dress: the restated clothes triggers log a duplicated key each
**Files:** `common/scripted_triggers/00_a_te_hybrid_dress_triggers.txt` (generated by `scripts/generators/gen_assimilation_cultures.py` through `assimilation_cultures_dress.py`)

**Problem (2026-12-04):** so that a hybrid culture dresses like its host's culture (owner, 2026-12-04), the mod restates 32 of vanilla's clothes triggers as bare copies in a file that sorts before vanilla's `00_clothes_triggers.txt` (the first bare definition of a scripted trigger wins). The engine then drops vanilla's copies and logs `Duplicated key <trigger> will not be created from file: common/scripted_triggers/00_clothes_triggers.txt` once per trigger per launch. Those lines are the override working. If one names the mod's file instead, the mod's copy lost.

Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** none wanted while the override stands (`docs/systems/mod_systems/assimilation_cultures.md` § Dress).

### L36. Colony ships: the count-to-strength migration's slot reads flagged never-set
**Files:** `common/scripted_effects/sr_colony_ship_effects.txt` (`sr_fl_cf_points_migrate`), `common/scripted_triggers/sr_fleets_generated.txt` (`sr_fl_any_legacy_colony`, generated by `scripts/generators/gen_space_fleets.py` from `LEGACY_COLONY_VARS`)

**Problem (2026-12-04):** the engine's load-time validator logs `Variable 'sr_fl_<n>_colony' is used but is never set` and the same for `sr_fl_<n>_colony_stage`, for the nine fleet slots, 18 lines once per launch. From #2374 to #2384 (both 2026-12-04) a fleet slot held colony ships as a count and a stage; since #2384 it holds colony ship strength, nothing sets the old names, and only the once-a-game migration and its self-check (`colony_points_migrated`) read them, to carry a game saved in between onto strength. A new game finds none.

Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** remove the migration and `LEGACY_COLONY_VARS` at the next save-breaking cut, as the migration's header says (no release holds colony ships as a count).

### L37. Private Actors: the per-kind cleanup's reads of names some kinds never set
**Files:** `common/scripted_effects/te_pa_pv_effects.txt` (`te_pa_pv_liab_end`), `common/scripted_effects/te_pa_brief_effects.txt` (`te_pa_brief_roll_one`)

**Problem (2026-12-13):** the engine's load-time validator logs `Variable '<name>' is used but is never set` for 30 `te_pa_pv_<id>_neg/_ask/_out` names and 12 `te_pa_br_<kind>_x` names, once per launch. Both helpers take the kind as a parameter and drop or read all three of a kind's names, whether or not that kind's code ever writes one; the reads are guarded and read false. Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** none needed. Splitting each helper by which names its kind writes would add scripted effects against the 8,190 ceiling (`docs/guides/scripting_best_practices.md`) to silence 42 notices.

### L38. Private Actors: the investigations' and foreign bids' older-save reads flagged never-set
**Files:** `common/scripted_effects/te_pa_di_effects.txt` (`te_pa_di_migrate`), `common/scripted_effects/te_pa_fb_effects.txt`

**Problem (2026-12-13, #2604):** the validator logs `te_pa_di_target`, `te_pa_di_pri`, `te_pa_di_power` and the list `iw_fb_seen` as used but never set, once per launch. #2604 replaced a country's single investigation with lists and retired the foreign bid's seen list; only the reads that carry an older save onto the new form are left. Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** remove `te_pa_di_migrate` and the `iw_fb_seen` clear at the next save-breaking cut, with these signatures.

### L39. The retired retooling cleanup's stub event logged as orphaned
**Files:** `events/minor_events.txt` (`minor_events_timelineextended.100`)

**Problem (2026-12-13):** `Event minor_events_timelineextended.100 is orphaned` once per launch. The weekly retooling cleanup was retired on 2026-12-08 and its event kept empty, so that a copy an older save has queued still finds it. Filtered from log triage via `docs/audits/mod_known_noise.md`.

**Fix:** delete the stub at the next save-breaking cut, with its signature.

---

## Vanilla 1.13.7 patch impact (2026-05-27)

Verify+flag pass after vanilla released **1.13.7**. The patch is overwhelmingly vanilla-internal (AI fleet logic, naval balance, Japan/USA content, bugfixes); the mod does not override Japan, USA decisions, tolls, treaty articles, or vanilla canals, so most of it needs no action. The real overlap is the **naval domain**.

### Verified safe (no action)
- **Map data absorbed via regen.** `map_data/state_regions/*.txt` are regenerated by `resources.py` (post-load chain) from the live 1.13.7 vanilla files, so map changes flow in for free. Confirmed: `POST /reload` flipped `STATE_SAKHALIN` `arable_resources` to `building_livestock_ranch` (`arable_land = 10`) — exactly the patch's "Fixed Sakhalin having no arable resources." Homelands (Cherokee/Caddoan/Muskogean) and Sinai/Suez province borders live in `history/`/the map bitmap, which the mod doesn't override, so they apply directly.
- **Sovereign Empire INJECT intact.** Patch made Social Monarchy valid for Sovereign Empire blocs; verified `power_bloc_leader_can_make_subjects_bool = yes` still present in `identity_sovereign_empire` (1.13.7), so `common/power_bloc_identities/te_subjugation_identity_overrides.txt` is safe.
- **New modding hooks obsolete nothing here.** Mod has no `can_queue_building_levels` usage and no effect-based maneuver workaround, so `add_maneuvers` / script-value queue changes don't enable any cleanup.
- **No tracked vanilla bugs to retire.** None of the 1.13.7 bugfixes (Sakhalin arable, Kuril/Alaska transfer, Feijó immortality, etc.) were tracked in `docs/vanilla/vanilla_known_bugs.md`.

### Pending verification gate — RESOLVED 2026-07-03
- ~~Engine-doc modifier surface is stale.~~ Resolved by the 1.13.9 migration (commit 2de1c4c): a fresh vanilla-pure `script_docs` dump from the live 1.13.9 game now lives at `~/src/vic3-docs-snapshots/1.13.9/` (`vanilla_snapshot_docs_path` in `paths.local.json`), and the breakage gate ran clean against it (0 unknown / 0 suspicious). Banners bumped to 1.13.9.

### Flagged for follow-up (GitHub issues — naval balance / design)
- **#161** — re-tune mod ship accuracy/speed/visibility for the new hit-chance model (accuracy vs speed+visibility; torpedo craft now fastest).
- **#162** — re-check the 6 mod utility modules (AI weights + usefulness) after vanilla's utility-module pass + AI slot-weighting change.
- **#163** — re-anchor mod blockade strength/resistance to the new `strength / total resistance` formula and rebalanced values.
- **#160** — add `fleet_compositions` so the new role-based AI actually fields the mod's 20+ modern ship types.
- **#164** — verify `merchant_marine` good economy after port-connection / goods-transfer cost cuts (canal companies + late-era PMs).
- **Minor (note only, no issue):** tolls halved + 6-month toll/strait cooldown make the mod's strait-control fortification PMs (`pm_naval_fortification_*` with `state_control_strait_bool`) marginally less rewarding; no balance dependency.

---

## Vanilla 1.13.9 "Matcha" migration (2026-07-03)

Full correctness pass for the cumulative 1.13.6–1.13.9 bump (commit 2de1c4c), per the runbook. Two engine-silent breakage classes found by the modifier-type-definitions name diff and fixed:

- **`country_law_enactment_time_mult` → `country_law_enactment_speed_mult`** with sign flip (4 sites; per-law variants also renamed, unused by mod).
- **Harvest-condition modifier deregistration**: 1.13.9 removed the `state_harvest_condition_{hailstorm,torrential_rains}_*` modifier *types* while keeping the conditions; the mod's global-warming lines silently no-opped. Re-registered in `global_warming_modifier_types.txt`.

Verified safe: all 55 mod define overrides exist in 1.13.9; no use of removed `days_obsolete` trigger or tobacco-export-tariff modifiers; all 66+6 vanilla loc keys the mod shadows are string-identical in 1.13.9; company INJECTs (append-only) preserve vanilla's 1.13.7/1.13.9 requirement changes (Rheinmetall, Fundição Ipanema, Witkowitzer); `migration_pull` engine docs unchanged → `te_map_mode_*` stays dormant. 13 GUI overrides re-merged (closes #208). #160's fleet_compositions verdict (ship_group-keyed, no change needed) re-verified against 1.13.9.

Follow-ups filed as GitHub issues: naval rebalance for 1.13.9's capital-ship/gun-module/crit changes; capacity-cost modifier migration; new-primitive adoption (variable maps, movement defeat, `should_target_state_in_unification_play`).

---

## Policy

- When fixing any item above, delete it from this file in the same PR.
- If a fix is partial, leave the entry but add a note describing what was done and what remains.
- New issues discovered during unrelated work should be appended here rather than silently left in the code.