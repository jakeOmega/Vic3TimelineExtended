# Unified Local Climate, Trait De-duplication and Climate Dislocation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Local Climate becomes the one state-level source of climate effects (Comfort plus three new penalty-only Harshness modifiers). Nine vanilla climate traits shrink to a landform residue. The latitude bands retire. A per-country Climate Dislocation penalty, driven by the gap between felt and adapted warming, takes over the economy-wide drag `global_warming` carried.

**Architecture:** There are three layers, and every effect field has one owner per cause (§ "Field ownership"). Local Climate (state scope, `on_yearly_pulse_state`, plus a monthly catch-up) adds `local_climate_works`, `local_climate_farming` and `local_climate_heat_stress` beside Comfort's two modifiers, each multiplied by a variable the refresh stores. Climate Dislocation (country scope) keeps `gw_t_adapted`, moved once a year toward `temperature_anomaly_display`, and `je_global_warming` declares `gw_climate_dislocation` as a scaling modifier at the capped gap. `global_warming` on `je_world_climate` keeps only weather and the other global lines.

**Tech Stack:** Paradox script (`common/`, `events/`, `gui/`, loc YAML). Python 3.12 for the calibration mirror and the model, unittest/pytest, and the `ScriptValues` interpreter in `test_local_climate_comfort.py`.

**Spec:** `docs/superpowers/specs/2026-12-09-unified-local-climate-design.md` (the owner's brief, as given). Background: `docs/systems/mod_systems/local_climate.md`, `docs/systems/mod_systems/global_warming.md`, and the regional-warming spec it retires, `docs/superpowers/archive/specs/2026-11-13-regional-climate-warming-design.md`.

## Global Constraints

- Harshness is penalty-only: every Works, Farming and Heat Stress term is `>= 0` for every row, era 1–13 and felt anomaly −1…4 °C. Winter mildness, sunshine and malaria stay on Comfort alone (spec, "Amenity never leaks").
- Comfort is unchanged: its six terms, its constants, the 80% cap, the +10% best-climate draw at era 13. `test_local_climate_comfort.py` must pass untouched apart from the interpreter's new operations.
- No latitude-band gate on any state warming effect. `in_tropics` stays only where it is now: the disease outbreak's draw weight (`global_warming_event_values.txt`).
- Era relief, as the calibration prints it today: cold 0.45 at era 3 and 0.60 at eras 6–9; heat 0.45 at era 6 and 0.80 at era 7; water 0.55 at era 6, 0.70 at era 7. Every kind reaches 1.0 at era 13.
- The dynamic-modifier pattern: each new state modifier is removed and re-added with `multiplier = var:X` by `te_update_local_climate_modifier` only, called from state pulses (ROOT is the state). The country modifier is a `scaling_modifiers_while_active` declaration, with no add or remove anywhere.
- A vanilla trait changes by a delta `INJECT:` (the owner's preference: `feedback-inject-over-replace-vanilla`), never a REPLACE unless Task 5's in-game check forces it.
- Never hand-edit `common/script_values/local_climate_generated.txt` (generator output). Tabs, exactly one UTF-8 BOM on `.txt`, `.gui` and `.yml`. American English. Run `python3 organize_loc.py` after loc edits.
- The work happens in a sparse worktree (`docs/guides/git_workflow.md`): never `POST /reload` from it. One PR targeting `main` (§ "Shipping").

## Field ownership (the no-double-count rule)

| Effect field | Owner after this plan | What it loses |
|---|---|---|
| `state_migration_pull_mult` from climate | Local Climate Comfort only | Northern Canadian and Siberian Terrain's −50% (cancelled by INJECT) |
| `state_construction_mult`, `state_infrastructure_mult` | `local_climate_works` (level), trait residue (landform), `gw_climate_dislocation` (rate) | Traits trimmed (Task 5) |
| `bg_agriculture`, `bg_plantations`, `bg_ranching` throughput | `local_climate_farming` (level: cold, scarce water, heat stress), trait residue (soil), `gw_climate_dislocation` (rate) | `global_warming`'s −10%/°C farms; both bands |
| `building_throughput_add` | `gw_climate_dislocation` only | `global_warming`'s −2.5%/°C |
| `state_mortality_mult`, `state_death_cause_chr_mult`, `state_standard_of_living_add` from warming | `local_climate_heat_stress` only | `global_warming`'s +5%/°C and −1 SoL/°C; both bands |
| `state_harvest_condition_*`, `state_migration_quota_mult`, `goods_input_construction_mult` | `global_warming` (unchanged) | Nothing; the high-latitude band's frost, heatwave and wildfire lines retire |

Climate Adaptation loses its flat −2.5% mortality and +1 standard of living (owner call 6). In their place it carries the faster adaptation rate (D6) and −25% drought, heatwave and flood impact. The termination shock modifier is unchanged.

## Decisions this plan makes

The brief leaves these open. Each value comes from a model run on the calibration mirror against all 676 rows (`scripts/analysis/local_climate_calibration.py`'s `terms`, the relief schedule from the tech files). The tables under § "Evidence" are its output. The implementer adds the code to the calibration script (Task 1), so the tables can be reprinted.

**D1. Works (construction and infrastructure), in percent, both fields alike.**

```
frost     = max(0, 0 - winter')                       # winter' as Comfort computes it (warming, amplification)
cold      = min(15, max(0, frost * (1 - cold relief) - 10) * 0.6)      # post-relief knee
dry       = 10 * max(0, aridity - 1) * (1 - water relief)              # class map 0/0/10, no knee
works     = cold + dry
```

Works has no heat term. The brief allows a high post-relief knee on urban heat ("modern Phoenix and Doha build fast"). But a knee that spares 1836's hottest row (Mecca, HI′ 34.0, 8.02 above Comfort's 26 start) leaves the term almost nothing once relief arrives. At a knee of 8.5 and +4 °C, its highest value on any row is 4.1% in eras 1–2, 2.4% in eras 3–5 and 0 from era 6 on. Halving the relief, as D2 does for water, leaves 0.3% at era 6 and 0 after. At +1 °C it never passes 0.48% in any era, under D4's 0.5 gate. So it is dropped (review, 2026-12-09). Outdoor heat stays on the unrelieved Heat Stress (D3), which carries mortality, standard of living and farms. Constants: `te_climate_works_cold_knee` 10, `_cold_per_degree` 0.6, `_cold_max` 15, `_dry_scarce` 10.

**D2. Farming (farms and plantations 1% a unit, ranching 0.5%), in percent.**

```
cold      = min(25, max(0, frost - 10) * 1.0)                          # no relief: the growing season
dry       = 15 * max(0, aridity - 1) * (1 - 0.6 * water relief)        # damped: irrigation never fully replaces rain
stress    = heat stress points (D3)
farming   = cold + dry + 3.5 * stress
```

Cold farming has no technology relief. Warming alone moves it, through winter′, so a thawing state gains smoothly and nothing in `global_warming` counts against the gain (the brief's "warming and cold agriculture"). Constants: `te_climate_farm_cold_knee` 10, `_cold_per_degree` 1, `_cold_max` 25, `_dry_scarce` 15, `_water_relief_share` 0.6, `te_climate_stress_farm_per_point` 3.5.

**D3. Heat stress points, unrelieved, relative to 1836.**

```
q(h)      = e + 0.15 e^2,  e = max(0, h - 27)
HI_1836   = heat index - 1.1 * 0.8                     # the record's index at anomaly 0
points    = max(0, q(HI') - q(HI_1836))
```

The points are zero in 1836 and zero for any felt anomaly at or below 0. No heat relief enters, so era-7 air conditioning leaves the outdoor harm whole (the brief's critical gotcha). Per point, `local_climate_heat_stress` carries mortality +1.5%, the `chr` cause +1.5% (the `chr` tag covers "the climate's heat", `demographics_params.DEATH_CAUSE_TAGS`) and standard of living −0.25. The farm share is D2's 3.5% a point. Constants: `te_climate_stress_start` 27, `_linear` 1, `_quadratic` 0.15. The modifier's per-unit fields are fixed in the static modifier, not script values.

**D4. Application thresholds.** Works and Farming apply above 0.5 (percent) and Heat Stress above 0.35 points (0.5% mortality), so no breakdown shows "−0%". The same gates hide the tile rows.

**D5. Refresh cadence.** The yearly refresh stays the one refresh effect. `local_climate_first_on_action` becomes the monthly pass, which calls the same effect on a state with no `te_climate_warming_applied` (a new game, a new state, every state of an old save once) or whose felt anomaly has moved 0.25 °C or more since its last refresh (`te_climate_refresh_step`). That bounds a termination shock or a `te_debug_gw.1` jump to a month and a quarter degree. It reads one variable and one global value per state a month.

**D6. Climate Dislocation.**

- `gw_t_adapted` (country variable). The yearly step is `T_adapted += rate * (T_felt - T_adapted)`, with `rate = gw_dislocation_rate_base (0.05) + modifier:country_climate_adaptation_rate_add`, clamped 0–1. `climate_adaptation_modifier` carries `country_climate_adaptation_rate_add = 0.05`, so Climate Adaptation doubles the rate, and the tooltip shows the figure. The gap halves in 13.5 years, or 6.6 with the policy. The plan's first rate, 0.10, left a 0.30 °C gap at steady warming (−1.2% throughput), too small to register outside a termination shock (review, 2026-12-09). The new type is percent and `script_only`, in `global_warming_modifier_types.txt`.
- `gw_dislocation_scale = min(|T_felt - T_adapted|, 2.0)`, and 0 when the variable is unset, the rule is off, or the gap is under 0.01.
- `gw_climate_dislocation`, per °C of scale: `building_throughput_add` −0.04, farms and plantations −0.15, construction −0.05, infrastructure −0.05. At the 2.0 cap that is −8% throughput and −30% farms. Its loc name is "Climate Dislocation".
- Seeding: a monthly country pulse seeds an unset variable to `temperature_anomaly_display`. That covers 1836 (0), an old save, a release and a formable. `te_civil_war_on_start` copies ROOT's value to `scope:target`, and a winner keeps its variables anyway.
- With the rule off, the yearly step sets the variable to `temperature_anomaly_display`, which is held at 0 then, and the scale reads 0. So switching the rule back on starts with no gap, as the warming itself restarts from 0.
- Cadence: yearly, as the brief writes it. The sawtooth between steps is 5% of the gap at steady warming.

**D7. Vanilla traits** (Task 5), as INJECT deltas:

| Trait | Construction / infrastructure | Farms / plantations | Ranching | Migration pull |
|---|---|---|---|---|
| `state_trait_northern_canadian_terrain` | −20 → −10 | −20 → −5 (farms only) | — | −50 → 0 |
| `state_trait_siberian_terrain` | −20 → −10 | — | −10 → 0 | −50 → 0 |
| `state_trait_sahara_desert`, `_gobi_desert`, `_taklamakan_desert`, `_the_great_basin_desert`, `_australian_desert` | −25 → −15 | −20 → −5 | −10 → −5 | — |
| `state_trait_arabian_desert` | −25 → −15 | −20 → −5 | — | — |
| `state_trait_atacama_desert` | −10 → 0 | −10 → 0 | — | — |

Atacama keeps its sulfur and the mod's lithium lines, so its icon still means something. Nothing else changes: malaria, Hudson Bay, mountains, wetlands, forests, soils, rivers, plains and the two steppes, whose −10% farms is grassland soil. No vanilla trait other than these two carries climate migration pull: the brief's "Arctic terrain" has no vanilla counterpart (audited 2026-12-09 across all thirteen files). The two Amazon rainforest levels carry +10% and +20% pull, which is settlement, not climate.

**D8. AI.** Add a sixth signal, `gw_ai_sig_dislocation = min(1, gw_dislocation_gap)` (full at a 1 °C gap; steady warming without the policy gives about 0.57), weighted +15 on Climate Adaptation's will and 0 on the other ten. The table's rule is that every will lists every signal. The existing urgency reads the level of warming. Dislocation is the one condition Climate Adaptation now answers directly, so the AI should see it.

**D9. Old saves** (precedent: #1466's `gw_migrate_flat_policies`). In an older save, a state's first refresh finds no `te_climate_warming_applied`, whichever pulse runs it. So `te_update_local_climate_modifier` opens with `if = { limit = { NOT = { has_variable = te_climate_warming_applied } } … }`, before anything sets the variable. That block removes `global_warming_tropics` and `global_warming_high_latitudes` and the variables `gw_regional_band`, `gw_regional_applied` and `gw_regional_rooted`. A strip in the monthly pass alone would miss a state whose yearly pulse came first, since that refresh sets the variable the monthly pass waits on (review, 2026-12-09). The two static modifier definitions, their loc and their `gen_nation_tab.py` and `demographics_params.py` entries stay until the strip goes. Each carries `# PENDING REMOVAL at the next save-breaking vanilla patch`. Countries seed `gw_t_adapted` to today's felt anomaly, so an old save takes no shock.

## Evidence

Model output with D1–D6's constants (scratch model on the calibration mirror; Task 1 makes it the calibration's `--harshness` and `--traits` output).

**1836, Local Climate plus residue against vanilla**, on every state region carrying a trimmed trait:

| Region (record) | Construction: vanilla → new | Farms: vanilla → new | Ranching: vanilla → new |
|---|---|---|---|
| Yukon (Dawson City) | 20 → 21.2 | 20 → 23.6 | 0 → 9.3 |
| Northwest Territories (Hay River) | 20 → 19.3 | 20 → 20.5 | 0 → 7.8 |
| Nunavut (Rankin Inlet) | 20 → 24.2 | 20 → 28.6 | 0 → 11.8 |
| Yakutsk / Kolyma | 20 → 25.0 | 0 → 25.0 | 10 → 12.5 |
| Ob (Salekhard) | 20 → 19.4 | 0 → 15.8 | 10 → 7.9 |
| Upper Yeniseysk / Okhotsk | 20 → 18.0 | 0 → 13.4 | 10 → 6.7 |
| Nenetsia (Mezen) | 20 → 14.0 | 0 → 6.7 | 10 → 3.4 |
| Alaska (Fairbanks, since the owner's call 3) | 20 → 18.8 | 0 → 14.7 | 10 → 7.3 |
| Sahara, Libyan Desert, East Sahara, Matruh, West Sahara, Inner Mauritania, Nejd, Hail, Alxa | 25 → 25.0–25.3 | 20 → 20.0–20.5 | 10 → 12.5–12.8 (Nejd and Hail 0 → 7.5) |
| Egyptian Desert (Aswan), Libya (Benghazi), Nevada, Tianshan (Kashgar), South and Western Australia, Northern Territory | 25 → 15.0 | 20 → 5.0 | 10 → 5.0 |
| Tarapacá, Antofagasta | 10 → 10.0 | 10 → 15.0 | 0 → 7.5 |

Aswan, Perth and Darwin (aridity 0, the `DESERT_TRAIT_EXCEPTIONS`) keep only the residue: the hinterland stays a desert while the Nile valley's record stays wet. Kashgar, Carson City, Adelaide and Benghazi (aridity 1) take the residue alone, since semi-arid costs nothing (Madrid and Denver are aridity 1 too).

**Temperate heartlands in 1836:** Works and Farming are 0.0 for the Home Counties, Île-de-France, Ohio, Illinois, Moscow, New Castile, Colorado, Svealand, Massachusetts, Catalonia and Lazio.

**Eras** (felt anomaly 0; eras 1, 3, 6, 7, 10, 13). Works: Yukon 11.2, 3.5, 0.9, 0.9, 0, 0; Yakutsk 15.0, 7.4, 3.7, 3.7, 0, 0; scarce-water deserts 10.0, 10.0, 4.5, 3.0, 1.5, 0. Farming: Yakutsk 25 in every era (warming alone moves it); scarce-water deserts 15.0, 15.0, 10.0, 8.7, 7.3, 6.0. So the subarctic hasn't cleared by era 3 and has by era 10. Deserts keep 4.5 plus the 15 residue at era 6, and farming in a desert is still 8.7 plus 5 at era 7.

**Heat stress points at +1/+2/+3/+4 °C** (any era): Bogotá, Quito and Mexico City 0 at every step; Basra 2.4/5.1/7.9/10.9; Sindh 2.5/5.2/8.1/11.2; Delhi 2.3/4.9/7.6/10.5; Beijing 1.6/3.4/5.4/7.6; Calcutta 2.2/4.5/7.1/9.8; Singapore 1.5/3.1/5.0/7.1; Ohio 1.0/2.3/3.7/5.3; London 0/0/0/0.8. At +4 °C Delhi's farms are −37% and its mortality +16%, against −40% and +20% under today's world modifier. Bogotá's farms are 0, against −60% today with Tropical Warming. Both figures are before Dislocation, which adds about −8.6% to farms everywhere at steady warming (−4.5% with Climate Adaptation).

**Dislocation, three warming paths** (1.1 °C at 2015, as the observer runs give it; then +0.03 °C/yr to 3.0, +0.05 °C/yr to 3.0, or an aerosol mask holding 1.5 °C from 2040 that ends in 2060, the felt anomaly then rising to 3.0 °C at the mask's 8% a month). Gap at the base rate (0.05), then with Climate Adaptation (0.10):

- Steady: 0.32 and 0.18 at 2015; 0.57 and 0.30 at 2060, the plateau (−2.3% throughput and −8.6% farms, halved with the policy); 0.19 and 0.03 at 2100.
- Rapid: 0.85 and 0.49 at 2045, 0.38 and 0.08 at 2070.
- Shock: 1.37 and 1.20 at 2063, 1.01 and 0.62 at 2070, 0.61 and 0.22 at 2080, 0.22 and 0.03 at 2100.

Under the rapid path, the net farm effect of Yukon, Ob, Nunavut, Yakutsk and Upper Yeniseysk, against its 2015 level, stays at or below −0.39 every year from 2016 to 2035. At 2075, 22 years after warming stops, it is +1.8 (Yakutsk) to +5.1, and at 2090 +4.1 to +7.5. Manitoba, whose cold gain is small, is −2.2 at 2075 and +0.2 at 2090. So a cold region gains only once warming slows, as the brief asks.

## Owner calls (the plan builds the recommended form)

1. **The world-mean warming harm falls.** Today `global_warming` costs every state −10% farms, −2.5% throughput, +5% mortality and −1 standard of living per degree; the tropics pay 50% more. After this plan the harm follows the record. At +4 °C the hot basins pay about what the whole world pays today, mid-latitudes much less (London 0.8 points, Ohio 5.3) and highlands nothing. The mean heat stress over all rows is 4.4 points at +4 °C, so mean mortality is +6.6% where it was +20%. That matches the published estimates. Vicedo-Cabrera et al. (*Climatic Change*, 2018) project heat-related mortality rising 3.5–8.9% at +4 °C across the central and southern Americas, Europe and East Asia. Here Paris is +6.3%, Rome +8.0%, Ohio +8.0% and Berlin +3.3%. Lowering `te_climate_stress_start` to 25 would put London at +5.7% and the mean at +9.7%, above that range. What makes +4 °C hurt everywhere is Dislocation (−2.3% throughput and −8.6% farms at steady warming without the policy) and the harvest conditions, which still hit every farm. Recommended: as built. To raise the harm, raise `te_climate_stress_farm_per_point` and the modifier's per-point mortality.
2. **68 regions without a climate trait take 1836 Harshness above 0.5%.** They are the Siberian and Kazakh steppe (Tomsk 5.6% works and 9.3% farms, Surgut 7.5/12.5, Tuva 13.9/23.1), Manchuria and Mongolia, the Canadian prairies (Manitoba 4.8/8.0, Saskatchewan 4.2/7.0), and the 16 scarce-water regions with no vanilla desert trait (Arizona, Sonora, Baja California, Oman, Abu Dhabi, Hedjaz, Laristan, Kerman, Sistan, Semnan, Turkmenia, Gansu, Niger, Namaqualand, Sinai, Cape Verde): 10% works and 15% farms each. That is the single source of truth reaching regions vanilla's traits missed. Recommended: as built. To narrow it, raise `te_climate_farm_cold_knee` and `te_climate_works_cold_knee`: at 15, Manitoba's farms fall from 8% to 3% and Samara's to 0.
3. **Alaska's record moves inland to Fairbanks** (owner, 2026-12-09). Its record was Sitka (1 °C winters, a `COLD_BAND_EXCEPTIONS` row), which would have taken Alaska's migration pull from −55% to −5% once Siberian Terrain lost its −50%. Owner's decision: re-point the record at Fairbanks (−22 °C January, 1991–2020 normals; heat figures by analog with Dawson City, whose typical hottest day is 0.4 °C below Fairbanks's). Alaska then reads −40% migration pull in 1836, 18.8% construction (vanilla 20) and 14.7% farms, and the cold-band exception goes, since the record now agrees with vanilla's cold. Every other stripped region stays heavily penalized by Comfort alone in 1836: Yakutsk −64%, Kolyma −64%, Nunavut −55%, Dawson −46%, Salekhard −43%, Hay River −41%, Yeniseysk −38%, Okhotsk −38%, Mezen −29% (Moscow −17%, Winnipeg −28%).
4. **Siberian Terrain's regions gain a farm penalty** they never had (Yakutsk −25%), since vanilla gave them ranching only. Recommended: accept, since the record says Yakutsk farming is marginal.
5. **Old-save strip code** (D9). Recommended: keep it. The bands are added with no duration, so an old save would carry them for good otherwise.
6. **Climate Adaptation trades its flat buffs for adaptation** (review, 2026-12-09). Today it gives −2.5% mortality and +1 standard of living in every state. Now that heat harm follows the record, those flat lines would leave a cool country better off at +4 °C than in 1836: London's heat stress costs 0.2 standard of living against the policy's +1. The plan removes the mortality, `chr` and standard-of-living lines. In their place the policy doubles the adaptation rate (D6) and gives −25% drought, heatwave and flood impact in every state. That cancels one degree of `global_warming`'s drought and flood lines and half a degree of its heatwave line. The authority cost and the −10% environmental movement radicalism stay. The UN adaptation regime (`un_regime_climate_adaptation_modifier`: −1% mortality, +0.2 standard of living, +2% farms) stays as it is, since it is small and it is the UN's. Recommended: as built. The alternative is to halve the two flat lines instead.

## Review Focus

1. **The rule switched off mid-game, then on.** Expected: Dislocation reads 0 at once, since the scale is gated on the rule, and `gw_t_adapted` becomes 0 at the next yearly step. Local Climate keeps its 1836 Harshness and Comfort, and no heat stress shows. Switching back on starts with no gap. Tests: Task 7's `test_unset_or_rule_off_is_zero`, Task 8's `test_rule_off_zeroes_dislocation` and `test_yearly_effect_snaps_when_rule_off`.
2. **A felt-anomaly jump** (termination shock, `te_debug_gw.1`, carbon removal below 0). Expected: every state's Harshness follows within a month, each refresh within 0.25 °C, and nothing goes negative below 0 °C. Tests: Task 3's `test_monthly_pass_catches_up_on_drift` and Task 1's `test_harshness_is_penalty_only`.
3. **A country created late** (release, rebels, formable). Expected: no gap from a seed of 0. Tests: Task 8's `test_monthly_seed_reads_the_felt_anomaly` and `test_uprising_copies_the_parent`.
4. **A region with no climate record** (a vanilla patch's new region). Expected: all three Harshness values are 0 whatever the warming. Test: Task 2's `test_no_record_no_harshness_in_script`.
5. **Another market's Climate tab.** The Market panel shows the overview for any market, and its market cells read that market's leader. Expected: the Dislocation cell shows the player's own country, as the temperature does, not the leader's. Test: Task 9's `test_cell_reads_the_entry_country`. (A state that changes owner keeps its Harshness until its next refresh, then reads the new owner's relief: Comfort's existing behavior, which Task 10 documents.)

---

## File structure

| File | Change |
|---|---|
| `common/script_values/local_climate_values.txt` | Harshness constants at the head; the Works, Farming and Heat Stress values |
| `common/static_modifiers/local_climate_modifiers.txt` | `local_climate_works`, `local_climate_farming`, `local_climate_heat_stress` |
| `common/scripted_effects/local_climate_effects.txt` | the refresh stores and applies all five; the old-save strip |
| `common/on_actions/local_climate_on_actions.txt` | the first application becomes the monthly pass (D5) |
| `common/state_traits/te_climate_trait_injections.txt` (new) | D7's eight INJECTs |
| `common/state_traits/te_mining_traits.txt` | Atacama's trim, inside its existing INJECT |
| `common/static_modifiers/extra_modifiers.txt` | `global_warming` trimmed; `gw_climate_dislocation`; `climate_adaptation_modifier` (the rate and three harvest lines in, the flat mortality and standard of living out); the two bands marked PENDING REMOVAL |
| `common/modifier_type_definitions/global_warming_modifier_types.txt` | `country_climate_adaptation_rate_add` |
| `common/script_values/climate_dislocation_values.txt` (new) | rate, gap, scale, display values |
| `common/scripted_effects/climate_dislocation_effects.txt` (new) | seed, yearly step, uprising copy |
| `common/on_actions/climate_dislocation_on_actions.txt` (new) | yearly and monthly country pulses |
| `common/on_actions/te_civil_war_on_actions.txt` | the uprising call |
| `common/journal_entries/je_global_warming.txt` | the scaling declaration |
| `common/script_values/global_warming_ai_values.txt`, `test_gw_ai_policy_table.py` | D8's signal |
| `common/script_values/global_warming_regional_values.txt`, `common/scripted_effects/global_warming_regional_effects.txt`, `common/on_actions/global_warming_regional_on_actions.txt`, `test_gw_regional.py` | deleted |
| `common/on_actions/extra_on_actions.txt` | the regional self-check call and `gw_g_world_climate_open` removed |
| `events/te_debug_gw_events.txt` | option `o`, Adapt Now |
| `gui/states_panel.gui`, `common/script_values/gui_chart_script_values.txt` | the hidden filters and count for the three modifiers |
| `gui/te_state_panel_widgets.gui` | the tile's Harshness rows |
| `gui/journal_entry_widgets/global_warming_widget.gui` | the Dislocation cell |
| `scripts/analysis/local_climate_calibration.py` | the mirror's `harshness()`, `--harshness`, `--traits` |
| `scripts/analysis/climate_dislocation_model.py` (new) | the model and its three paths |
| `scripts/generators/gen_nation_tab.py`, `scripts/analysis/demographics_params.py` | registry entries |
| `test_local_climate_harshness.py`, `test_climate_dislocation.py` (new) | Tasks 1–8's tests |
| loc: `te_concepts_l_english.yml`, `te_miscellaneous_l_english.yml`, `te_journal_entries_l_english.yml` | names, descs, tile, hovers, panel text |
| docs: `local_climate.md`, `global_warming.md`, `mod_systems.md`, `dynamic_modifier_pattern.md`, player guide 08 and 15, `docs/testing/local-climate-playtest.md`, `docs/testing/vanilla-1-15-playtest.md`, `docs/superpowers/README.md` | Task 10 |

---

### Task 1: The Harshness mirror and its calibration tables

**Files:**
- Modify: `common/script_values/local_climate_values.txt` (constants only, at the head, under a `# Harshness (2026-12-09 plan, D1–D3)` heading)
- Modify: `scripts/analysis/local_climate_calibration.py`
- Create: `test_local_climate_harshness.py`

**Interfaces:**
- Produces: `harshness(row, era, c, schedule, warming=0.0) -> dict` with keys `works_cold`, `works_dry`, `works`, `farm_cold`, `farm_dry`, `stress`, `farm` (percent, or points for `stress`), all `>= 0`. Also `HARSH_ERAS = (1, 3, 6, 7, 10, 13)` and `VANILLA_CLIMATE_TRAITS` and `TRAIT_RESIDUE`: trait → `{"construction": %, "infrastructure": %, "farms": %, "plantations": %, "ranching": %, "migration": %}`, both positive percent, from D7's table. The CLI gains `--harshness` (anchors plus every trait region, per `HARSH_ERAS`, at `--warming`) and `--traits` (the 1836 table under § Evidence, plus the list of rows above 0.5% with no climate trait).
- Constants (names exact, one per line in the form `load_constants` reads): `te_climate_works_cold_knee = 10`, `te_climate_works_cold_per_degree = 0.6`, `te_climate_works_cold_max = 15`, `te_climate_works_dry_scarce = 10`, `te_climate_farm_cold_knee = 10`, `te_climate_farm_cold_per_degree = 1`, `te_climate_farm_cold_max = 25`, `te_climate_farm_dry_scarce = 15`, `te_climate_farm_water_relief_share = 0.6`, `te_climate_stress_start = 27`, `te_climate_stress_linear = 1`, `te_climate_stress_quadratic = 0.15`, `te_climate_stress_farm_per_point = 3.5`, `te_climate_refresh_step = 0.25`.

- [ ] **Step 1: Write the failing tests** in `test_local_climate_harshness.py`, class `Mirror`, using the calibration's `_load_rows()`, `load_constants()` and `relief_schedule()`:

```python
HEARTLANDS = ("STATE_HOME_COUNTIES", "STATE_ILE_DE_FRANCE", "STATE_OHIO", "STATE_ILLINOIS", "STATE_MOSCOW",
              "STATE_NEW_CASTILE", "STATE_COLORADO", "STATE_SVEALAND")
def test_temperate_heartlands_unharsh_in_1836(self):        # each: works < 0.5 and farm < 0.5 at era 1, warming 0
def test_semi_arid_costs_nothing(self):                     # every aridity-0 or -1 row, every era: works_dry == farm_dry == 0
def test_subarctic_eases_with_cold_relief(self):            # YAKUTSK, NUNAVUT, YUKON_TERRITORY: works > 2 at era 3, == 0 at era 10
def test_deserts_survive_era_6(self):                       # SAHARA, NEJD, ARIZONA: works >= 4 at era 6; farm(era 7) >= 0.55 * farm(era 1)
def test_heat_stress_zero_in_1836(self):                    # every row: stress == 0 at warming 0 and at -0.5
def test_heat_stress_ignores_relief(self):                  # DELHI at +3 (aridity 0, no frost): stress and farm equal at era 1 and era 13
def test_highlands_spared_basins_hit(self):                 # CUNDINAMARCA, ECUADOR, MEXICO: stress == 0 at +4; BASRA, SINDH, DELHI >= 9 at +4; BEIJING >= 6
def test_cold_farming_eases_with_warming(self):             # YUKON_TERRITORY farm_cold strictly falls over warming 0, 1, 2, 3, 4
def test_harshness_is_penalty_only(self):                   # every row x eras 1..13 x warming (-1, 0, 1.1, 2, 3, 4): every key >= 0
def test_works_has_no_heat(self):                          # every row with no frost at warming 0 and aridity < 2: works == 0 at warming 4, every era
def test_trait_table_matches_vanilla_ballpark(self):        # with TRAIT_RESIDUE: SAHARA and NEJD construction 25.0 +- 0.5,
                                                            # YUKON_TERRITORY 21.2 +- 0.5, YAKUTSK 25.0, ALASKA 10.0
```

- [ ] **Step 2: Run them to verify they fail.** Run `timeout 300 .venv/bin/python -m pytest test_local_climate_harshness.py -q`. Expected: FAIL (`harshness` not defined).

- [ ] **Step 3: Add the constants to the values file and implement `harshness()`** with D1–D3's formulas. The winter′ and HI′ are those `terms()` already computes (factor them into `_winter_eff(row, c, warming)` and `_heat_index_eff(row, c, warming)` and use them in both). `HI_1836` is `row.heat_index - c["te_climate_normals_warming"] * c["te_climate_index_per_degree"]`.

- [ ] **Step 4: Run the tests to verify they pass.** Same command. Expected: PASS. Then run `.venv/bin/python scripts/analysis/local_climate_calibration.py --traits` and confirm it prints § Evidence's 1836 table and the 68-row list.

- [ ] **Step 5: Commit** (`git add` by path): `Local Climate: the Harshness mirror and its calibration tables`.

### Task 2: Harshness script values, held to the mirror

**Files:**
- Modify: `common/script_values/local_climate_values.txt`
- Modify: `test_local_climate_comfort.py` (the interpreter only)
- Modify: `test_local_climate_harshness.py`

**Interfaces:**
- Consumes: Task 1's constants and `harshness()`.
- Produces (state scope, script values): `te_climate_frost` (`max(0, 0 - te_climate_winter_eff)`), `te_climate_scarce_water` (`max(0, te_climate_aridity - 1)`: arithmetic, no `if` on a class), `te_climate_works_cold`, `te_climate_works_dry`, `te_climate_works_penalty`, `te_climate_farm_cold`, `te_climate_farm_dry`, `te_climate_heat_index_1836`, `te_climate_heat_stress`, `te_climate_farm_penalty`. Each `_penalty` and `te_climate_heat_stress` is 0 for a region with no row (`te_climate_has_record > 0` gate, as `te_climate_penalty` has). Also the tile's `te_climate_works_now`, `te_climate_farm_now`, `te_climate_stress_now` (the applied variables, 0 when unset) and `te_climate_stress_mortality_now` (points × 1.5).

The Harshness tests sit in a sibling file, `test_local_climate_harshness.py`, rather than in the 861-line `test_local_climate_comfort.py`. The comfort file's interpreter is what they extend, and that file changes only where the interpreter learns `has_game_rule` (Task 8). If the full-era grid runs past about 30 s, move the class to the daily tier (`.claude/rules/python.md`).

- [ ] **Step 1: Write the failing tests** in `test_local_climate_harshness.py`, class `ScriptMatchesMirror`, built like the comfort file's class of that name (reuse its `ScriptValues`, `carrier_sums`, `record_env` and `neutral_row` by import):

```python
ERAS = tuple(range(1, 14)); WARMING = (-1.0, 0.0, 1.1, 2.0, 3.0, 4.0)   # the acceptance's eras 1-13 and 0-4 °C
def test_every_row_matches_the_mirror(self):     # te_climate_works_penalty, te_climate_farm_penalty, te_climate_heat_stress
                                                 # == harshness()'s works, farm, stress within 1e-6, every row x era x warming
def test_no_record_no_harshness_in_script(self): # record_env(row, has_record=0): all three read 0 at warming 4
def test_constants_match_script(self):           # every Task 1 constant name is in load_constants() with D1-D3's value
```

- [ ] **Step 2: Run them to verify they fail.** Run `timeout 300 .venv/bin/python -m pytest test_local_climate_harshness.py -q`. Expected: FAIL (`KeyError` for `te_climate_works_penalty`).

- [ ] **Step 3: Write the script values.** Use only operations the interpreter knows (`value add subtract multiply divide min max if save_temporary_value_as`). `te_climate_heat_stress` saves its own `max(0, HI′ − 27)` and `max(0, HI_1836 − 27)` as temporaries (`save_temporary_value_as`, as `te_climate_heat_raw` does; `docs/audits/late_game_performance.md` item 12). It doesn't read `te_climate_heat_excess`, which starts at Comfort's 26. Each value carries a one-line comment naming its D-number.

- [ ] **Step 4: Run them to verify they pass**, and run `timeout 300 .venv/bin/python -m pytest test_local_climate_comfort.py -q`. Expected: both PASS.

- [ ] **Step 5: Commit**: `Local Climate: Harshness script values, held to the mirror row by row`.

### Task 3: The three modifiers and their refresh

**Files:**
- Modify: `common/static_modifiers/local_climate_modifiers.txt`, `common/scripted_effects/local_climate_effects.txt`, `common/on_actions/local_climate_on_actions.txt`
- Modify: `gui/states_panel.gui` (both `TimedModifier.GetName` filter lines), `common/script_values/gui_chart_script_values.txt` (`gui_state_hidden_modifier_count`)
- Modify: `scripts/generators/gen_nation_tab.py` (`NOT_ON_COUNTRY`: the three as `"states"`), then rerun it; `scripts/analysis/demographics_params.py` (`local_climate_heat_stress` under `"chr"`)
- Modify: `localization/english/te_concepts_l_english.yml`
- Modify: `test_local_climate_harshness.py`

**Interfaces:**
- Produces: static modifiers, all with `icon = gfx/interface/icons/timed_modifier_icons/modifier_system.dds`:
  - `local_climate_works`: `state_construction_mult = -0.01`, `state_infrastructure_mult = -0.01`.
  - `local_climate_farming`: `building_group_bg_agriculture_throughput_add = -0.01`, `building_group_bg_plantations_throughput_add = -0.01`, `building_group_bg_ranching_throughput_add = -0.005`.
  - `local_climate_heat_stress`: `state_mortality_mult = 0.015`, `state_death_cause_chr_mult = 0.015`, `state_standard_of_living_add = -0.25`.
- State variables, set on every refresh and never removed: `te_climate_works_applied`, `te_climate_farm_applied`, `te_climate_stress_applied`, `te_climate_warming_applied` (the felt anomaly at the refresh). Plus the script value `te_climate_warming_drift` (|`temperature_anomaly_display` − `var:te_climate_warming_applied`|, 0 when unset).
- Loc: `local_climate_works` and `local_climate_farming` are named "Local Climate", and `local_climate_heat_stress` "Extreme Heat". Each `_desc` links `[concept_local_climate]` and says what the modifier does, to `docs/guides/tooltip_style_guide.md`.

- [ ] **Step 1: Write the failing tests** (class `Modifier` in `test_local_climate_harshness.py`):

```python
def test_static_modifiers(self):             # the three blocks' fields and values exactly as above
def test_refresh_applies_each_above_its_gate(self):  # te_update_local_climate_modifier removes then re-adds each:
                                             # works/farm when var > 0.5, heat stress when var > 0.35, multiplier = var:<its applied>
def test_refresh_never_removes_variables(self):      # no remove_variable of the four *_applied names
def test_monthly_pass_catches_up_on_drift(self):     # local_climate_first_on_action's trigger is an OR of
                                             # NOT has_variable = te_climate_warming_applied and te_climate_warming_drift >= te_climate_refresh_step
def test_modifier_loc(self):                 # names and _desc keys exist; _desc names concept_local_climate
```

The existing `test_hidden_state_modifiers.py` and `test_nation_tab.py` must fail before Step 3 (the new blank-icon modifiers are unfiltered) and pass after it.

- [ ] **Step 2: Run them to verify they fail.** Run `timeout 300 .venv/bin/python -m pytest test_local_climate_harshness.py test_hidden_state_modifiers.py test_nation_tab.py -q`. Expected: FAIL.

- [ ] **Step 3: Implement.** The refresh grows from two modifiers to five. Store the three values first (each read once), then remove and re-add each modifier past its gate. Keep the existing comfort half as it is. Make the first-application on-action D5's monthly pass. Add the three names to both GUI filter lines in name order and to the count, rerun `gen_nation_tab.py`, then run `python3 organize_loc.py`.

- [ ] **Step 4: Run them to verify they pass.** Same command, plus `timeout 300 .venv/bin/python -m pytest test_local_climate_comfort.py test_demographics_modifiers.py -q`. Expected: PASS.

- [ ] **Step 5: Commit**: `Local Climate: the Works, Farming and Extreme Heat modifiers and their refresh`.

### Task 4: The tile shows Harshness

**Files:**
- Modify: `gui/te_state_panel_widgets.gui` (`te_state_climate_tile`), `localization/english/te_miscellaneous_l_english.yml`, `common/game_concepts/extra_concepts.txt` if the concept's text lives there, and `te_concepts_l_english.yml` (`concept_local_climate_desc`)
- Modify: `test_local_climate_harshness.py` (class `Tile`)

**Interfaces:**
- Consumes: Task 2's `*_now` values and the part values (`te_climate_works_cold` and the others).
- Produces: three rows after Comfort, each a `te_state_climate_row`:
  - Building: `te_climate_works_now`, red, "None" at 0.5 or less. Its hover gives cold and scarce water, each with its relief, and says the figure slows construction and infrastructure alike.
  - Farming: `te_climate_farm_now`. Its hover gives cold, scarce water and heat stress, and says ranching takes half.
  - Extreme Heat: `te_climate_stress_mortality_now` as +% mortality, visible only while `te_climate_stress_now > 0.35`. Its hover gives the points, the heat index now against 1836's and the standard-of-living cut, and says air conditioning doesn't ease it.
  
  The labels must fit the row's 80 px label column. Check with the GUI preview (`docs/guides/gui_modding_guide.md`) and shorten a label rather than widen the column. Keys: `TE_STATE_CLIMATE_WORKS*`, `TE_STATE_CLIMATE_FARM*`, `TE_STATE_CLIMATE_HEAT_STRESS*`.

- [ ] **Step 1: Write the failing tests:** `test_harshness_rows_read_applied` (each row's value reads its `_now` value, not the live `_penalty`), `test_heat_row_gates_on_points` (the Extreme Heat row's `visible` compares `te_climate_stress_now` with 0.35), `test_rows_gate_on_the_record` (the comfort file's test of that name, extended to the new rows).
- [ ] **Step 2: Run** `timeout 300 .venv/bin/python -m pytest test_local_climate_harshness.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement** the rows and hovers after `docs/guides/gui_style_guide.md`, splicing the knees and gates from their constants (`te_climate_works_cold_knee` and the rest) rather than typing figures. Run `python3 organize_loc.py`.
- [ ] **Step 4: Run** the same tests plus `timeout 300 .venv/bin/python -m pytest test_local_climate_comfort.py -q`. Expected: PASS.
- [ ] **Step 5: Commit**: `Local Climate tile: Building, Farming and Extreme Heat rows`.

### Task 5: Nine vanilla climate traits trimmed to their landform

**Files:**
- Create: `common/state_traits/te_climate_trait_injections.txt`
- Modify: `common/state_traits/te_mining_traits.txt` (Atacama's existing INJECT gains its trim, with a comment pointing at the new file)
- Modify: `test_local_climate_harshness.py` (class `Traits`)
- Modify: `docs/testing/local-climate-playtest.md` (the in-game check)

**Interfaces:**
- Consumes: Task 1's `VANILLA_CLIMATE_TRAITS` and `TRAIT_RESIDUE`.
- Produces: one `INJECT:<trait> = { modifier = { ... } }` per trait, holding each field's delta (residue − vanilla, positive). The file's header says why each exists and names the spec.

- [ ] **Step 1: Write the failing tests:**

```python
def test_inject_nets_to_the_residue(self):     # for each of D7's nine traits and fields: VANILLA_CLIMATE_TRAITS + the INJECT's
                                               # delta (both files summed) == -TRAIT_RESIDUE, to 1e-9
def test_migration_pull_cancelled(self):       # northern_canadian_terrain and siberian_terrain net exactly 0 state_migration_pull_mult
def test_only_climate_traits_touched(self):    # the new file INJECTs exactly D7's eight; no other vanilla trait gains a climate field
@unittest.skipUnless(os.path.isdir(VANILLA_TRAITS), "needs the game")
def test_pinned_vanilla_matches_the_game(self):  # VANILLA_CLIMATE_TRAITS equals the game's common/state_traits values
```

- [ ] **Step 2: Run** `timeout 300 .venv/bin/python -m pytest test_local_climate_harshness.py -q`. Expected: FAIL.
- [ ] **Step 3: Write the INJECTs.** INJECT sums nested `modifier` blocks for every type read so far (`scripting_best_practices.md` § "CONFIRMED: an `INJECT:` block sums"). State traits haven't been read, so add the check below to the play-test list, and add `state_traits` to that section's pending reads. No `TE_SELF_CHECK` stands in for it: every field the traits touch has other carriers in the same state (laws, buildings, Local Climate itself), so no reading isolates a trait's line. The tooltip is the test.
- [ ] **Step 4: Run** the tests. Expected: PASS. Add the play-test row to `docs/testing/local-climate-playtest.md`. It asks for two trait tooltips. Nunavut's should show −10% construction, −10% infrastructure and −5% farms, with **no** migration line and no "0%". Tarapacá's (Atacama, all four climate fields netted to 0) should show only the sulfur and the mod's lithium lines. If it shows "+0%" migration pull or both vanilla and injected lines, REPLACE the nine traits, restating vanilla's block with the residue (the brief's fallback), and record the result in `scripting_best_practices.md`. Also run `.venv/bin/python scripts/analysis/local_climate_calibration.py --traits` and check it matches § Evidence.
- [ ] **Step 5: Commit**: `Vanilla climate traits: migration pull to Local Climate, the rest trimmed to a landform residue`.

### Task 6: Regional warming retired, Climate Warming made lean

**Files:**
- Delete: `common/script_values/global_warming_regional_values.txt`, `common/scripted_effects/global_warming_regional_effects.txt`, `common/on_actions/global_warming_regional_on_actions.txt`, `test_gw_regional.py`
- Modify: `common/on_actions/extra_on_actions.txt` (drop `gw_regional_selfcheck_effect` and the `gw_g_world_climate_open` block; nothing else reads it)
- Modify: `common/static_modifiers/extra_modifiers.txt`: remove `global_warming`'s `state_mortality_mult`, `state_death_cause_chr_mult`, `state_standard_of_living_add`, `building_group_bg_agriculture_throughput_add` and `building_throughput_add`, and rewrite its comment to point at the field ownership. Mark the two band modifiers `# PENDING REMOVAL`.
- Modify: `common/scripted_effects/local_climate_effects.txt` (D9's strip, at the head of `te_update_local_climate_modifier`)
- Modify: `scripts/analysis/demographics_params.py` (drop `global_warming` from `"chr"` if its mortality line is gone, as the census's tests require)
- Modify: loc `gw_cond_penalty_tt`, `gw_how_penalty`, `gw_how_penalty_2`, `je_world_climate_reason` and `global_warming_desc`. They stop naming bands and counts and say where state harms now come from: the state's Local Climate, and the country's Dislocation from Task 8.
- Modify: `test_local_climate_harshness.py` (class `Retired`)

- [ ] **Step 1: Write the failing tests:**

```python
def test_world_modifier_keeps_only_global_lines(self):  # global_warming has none of the five removed fields; still has
                                                        # state_harvest_condition_wildfire_duration_mult = 0.5 (the World Climate self-check's field)
def test_no_band_refresh_remains(self):                 # no add_modifier of global_warming_tropics/_high_latitudes anywhere in common/ or events/;
                                                        # no gw_regional_* script value, effect or on-action
def test_old_save_strip(self):                          # te_update_local_climate_modifier opens with an if on NOT has_variable = te_climate_warming_applied
                                                        # removing both bands and the three gw_regional_* variables, before its first set_variable;
                                                        # no on-action holds a strip of its own
def test_no_latitude_gate_on_state_warming(self):       # no script value read by the five Local Climate modifiers mentions in_tropics or a latitude literal
def test_panel_text_names_no_band(self):                # the five loc keys contain neither "Tropical Warming" nor "High-Latitude"
```

- [ ] **Step 2: Run** `timeout 300 .venv/bin/python -m pytest test_local_climate_harshness.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement**, then run `python3 organize_loc.py`. Grep the whole tree for `gw_regional` and both band names. What remains is the strip, the two marked definitions, their loc, and the registry and census entries.
- [ ] **Step 4: Run** the tests plus `timeout 600 .venv/bin/python scripts/preflight.py --changed`. Expected: PASS; any audit flag explained by `scripts/run_audits.py`'s output.
- [ ] **Step 5: Commit**: `Global warming: retire the latitude bands; Climate Warming keeps the weather`.

### Task 7: The Dislocation model

**Files:**
- Create: `scripts/analysis/climate_dislocation_model.py`
- Create: `test_climate_dislocation.py`

**Interfaces:**
- Consumes: the calibration's `harshness()` (for net farm effects).
- Produces: `RATE_BASE = 0.05`, `RATE_ADAPTATION = 0.05`, `GAP_MAX = 2.0`, `MIN_GAP = 0.01`, and the per-degree effects as `EFFECTS = {"throughput": 4, "farms": 15, "construction": 5, "infrastructure": 5}` (percent). The functions are `step(t_adapted: float, t_felt: float, rate: float) -> float`, `scale(t_adapted: float | None, t_felt: float, rule_on: bool = True) -> float`, `PATHS: dict[str, dict[int, float]]` (`steady`, `rapid`, `shock`, as § Evidence builds them), `simulate(path, rate) -> dict[int, tuple[float, float]]` (year → (T_adapted, scale)) and `net_farm(state, path, rate) -> dict[int, float]`. The CLI prints § Evidence's dislocation tables. The constants are module constants. Task 8's `test_constants_match_the_model` holds the script's copies equal to them.

- [ ] **Step 1: Write the failing tests:**

```python
def test_exponential_convergence(self):        # from gap 1.0 at constant T_felt, after n years gap == 0.95**n (n = 1..30), to 1e-9
def test_adaptation_doubles_the_rate(self):    # rate 0.1: gap 0.9**n; after 5 years base 0.774, adapted 0.590
def test_two_sided(self):                      # T_felt falls 2.0 -> 1.0 at once: scale == 1.0, then shrinks every year
def test_gap_cap(self):                        # scale(0.0, 3.2) == 2.0
def test_unset_or_rule_off_is_zero(self):      # scale(None, 2.5) == 0; scale(0.0, 2.5, rule_on=False) == 0
def test_no_free_boom_in_a_rapid_ramp(self):   # PATHS["rapid"], base rate: for YUKON_TERRITORY, OB, NUNAVUT, YAKUTSK, UPPER_YENISEYSK,
                                               # net_farm(y) - net_farm(2015) <= 0 for y in 2016..2035, and >= 1.5 at 2075
def test_shock_tail(self):                     # PATHS["shock"], base rate: scale >= 1.2 at 2063, <= 0.65 at 2080, <= 0.25 at 2100
def test_adaptation_is_visibly_faster(self):   # adapted scale < 0.6 * base at 2060 on PATHS["steady"], < 0.5 * base at 2080 on PATHS["shock"]
```

- [ ] **Step 2: Run** `timeout 300 .venv/bin/python -m pytest test_climate_dislocation.py -q`. Expected: FAIL (no module).
- [ ] **Step 3: Implement** the module. `net_farm` is the cold farming gained since 1836, less 3.5 × heat stress, less the farm dislocation at that year's scale.
- [ ] **Step 4: Run** the tests. Expected: PASS.
- [ ] **Step 5: Commit**: `Climate Dislocation: the adapted-temperature model and its three warming paths`.

### Task 8: Dislocation in script

**Files:**
- Create: `common/script_values/climate_dislocation_values.txt`, `common/scripted_effects/climate_dislocation_effects.txt`, `common/on_actions/climate_dislocation_on_actions.txt`
- Modify: `common/static_modifiers/extra_modifiers.txt` (`gw_climate_dislocation`, beside `global_warming`; `climate_adaptation_modifier` gains `country_climate_adaptation_rate_add = 0.05` and `state_harvest_condition_drought_impact_mult`, `_heatwave_impact_mult` and `_flood_impact_mult` at −0.25, and loses `state_mortality_mult`, `state_death_cause_chr_mult` and `state_standard_of_living_add`)
- Modify: `scripts/analysis/demographics_params.py` (drop `climate_adaptation_modifier` from `"chr"`)
- Modify: `common/modifier_type_definitions/global_warming_modifier_types.txt` (`country_climate_adaptation_rate_add`: `percent = yes`, `decimals = 0`, `color = good`, `script_only = yes`)
- Modify: `common/journal_entries/je_global_warming.txt` (one `scaling_modifiers_while_active` with `modifier = gw_climate_dislocation` and `value = gw_dislocation_scale`)
- Modify: `common/on_actions/te_civil_war_on_actions.txt` (`te_civil_war_on_start` calls `gw_dislocation_on_uprising`)
- Modify: `events/te_debug_gw_events.txt` (option `o`: every country's `gw_t_adapted` set to the felt anomaly, and one `GW_DISLOCATION` line for the player's country with T_felt, T_adapted, rate and scale)
- Modify: `test_local_climate_comfort.py` (`ScriptValues._limit` learns `has_game_rule = X`, true when the env holds `rule:X`)
- Modify: `test_climate_dislocation.py`; loc for the modifier, the type and the debug option

**Interfaces:**
- Consumes: Task 7's constants.
- Produces (country scope): `gw_dislocation_rate_base = 0.05`, `gw_dislocation_gap_max = 2`, `gw_dislocation_rate`, `gw_t_adapted_now` (the variable, or the felt anomaly while unset), `gw_dislocation_gap` (absolute; 0 when unset or the rule is off), `gw_dislocation_scale`. Effects: `gw_dislocation_seed_effect`, `gw_dislocation_yearly_effect` (rule off: set to the felt anomaly; unset: seed; else step) and `gw_dislocation_on_uprising` (ROOT's value to `scope:target`, copied as `te_tax_on_uprising` copies the tax code). On-actions: `gw_dislocation_yearly_on_action` on `on_yearly_pulse_country`, and `gw_dislocation_seed_on_action` on `on_monthly_pulse_country` (trigger: no `gw_t_adapted`).

- [ ] **Step 1: Write the failing tests** (class `Script` in `test_climate_dislocation.py`, using `ScriptValues(path=DISLOCATION_VALUES)` with `var:gw_t_adapted`, `modifier:country_climate_adaptation_rate_add`, `temperature_anomaly_display` and `rule:global_warming_enabled` stubbed):

```python
def test_scale_matches_the_model(self):            # T_felt x T_adapted grids (-1..4 by 0.25): gw_dislocation_scale == model.scale
def test_rate_reads_the_modifier(self):           # gw_dislocation_rate: 0.05 at modifier 0, 0.10 at 0.05, 1.0 at 2.0, 0 at -0.2 (clamped 0-1)
def test_rule_off_zeroes_dislocation(self):        # no rule: gw_dislocation_scale == 0 whatever the variable holds
def test_constants_match_the_model(self):          # gw_dislocation_rate_base, gw_dislocation_gap_max, the modifier's five fields, the adaptation line == Task 7's
def test_yearly_effect_snaps_when_rule_off(self):  # the effect's text: an if on has_game_rule that sets gw_t_adapted = temperature_anomaly_display
def test_monthly_seed_reads_the_felt_anomaly(self):# the seed on-action triggers on NOT has_variable and sets the variable to temperature_anomaly_display
def test_uprising_copies_the_parent(self):         # te_civil_war_on_start calls gw_dislocation_on_uprising, which writes scope:target's gw_t_adapted from ROOT's
def test_entry_declares_dislocation(self):         # je_global_warming has the scaling declaration at gw_dislocation_scale; no add_modifier of gw_climate_dislocation anywhere
def test_adaptation_trades_flat_buffs(self):       # climate_adaptation_modifier: no mortality, chr or standard-of-living line; the rate 0.05;
                                                   # drought, heatwave and flood impact -0.25; country_authority_cost_add still 250
```

- [ ] **Step 2: Run** `timeout 300 .venv/bin/python -m pytest test_climate_dislocation.py test_local_climate_comfort.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement.** Write the absolute value as `te_climate_abs_latitude` does (an `if` that multiplies by −1). Register the modifier and type loc, and check the type's name against the `modifier_name_audit` rules ("Climate Adaptation Rate"). Add the JE-declared modifier wherever `gen_nation_tab.py` files the entry's other scaling modifiers, then rerun it.
- [ ] **Step 4: Run** the same tests plus `timeout 300 .venv/bin/python -m pytest test_nation_tab.py test_global_warming_layout.py -q`. Expected: PASS.
- [ ] **Step 5: Commit**: `Climate Dislocation: the adapted temperature, its yearly step and the entry's modifier`.

### Task 9: What the player and the AI see of Dislocation

**Files:**
- Modify: `gui/journal_entry_widgets/global_warming_widget.gui` (a Dislocation cell beside the Warming Penalty cell, around line 529)
- Modify: `common/script_values/global_warming_ai_values.txt`, `test_gw_ai_policy_table.py`
- Modify: loc `GW_CLIMATE_ADAPTATION_DESC` (it now names the faster adaptation and the harvest lines, and no longer the mortality or standard of living), the new cell's keys, and the help page (`gw_how_*`: a paragraph on Dislocation)
- Modify: `test_climate_dislocation.py` (class `Surface`)

**Interfaces:**
- Consumes: Task 8's values.
- Produces: the cell, which shows `gw_dislocation_gap` as "0.18 °C gap" or "Adapted". Its tooltip `gw_cond_dislocation_tt` says whether the climate is warmer or cooler than the country is adapted to (by the sign of T_felt − T_adapted, so rapid cooling and a geoengineering ramp read right), then gives the adapted temperature, the felt temperature, the share of the gap closed each year (the rate) and the modifier's five lines at the current scale. When Climate Adaptation isn't adopted, it adds a line saying the policy would double the rate. The cell reads the entry's own country (`JournalEntry.GetCountry`), not `gw_market_country`, so the Market panel's Climate tab shows the player's own figure. D8's signal is `gw_ai_sig_dislocation`, in every will's list, at +15 on Climate Adaptation.

- [ ] **Step 1: Write the failing tests:** `test_cell_reads_the_entry_country` (the cell's values name `JournalEntry.GetCountry`), `test_tooltip_names_the_direction` (`gw_cond_dislocation_tt` picks a warmer or a cooler key by comparing the felt and adapted temperatures, and both keys exist), `test_adaptation_text_names_the_rate` (`GW_CLIMATE_ADAPTATION_DESC` splices the rate's value, not a typed figure), and, in `test_gw_ai_policy_table.py`, the header table and each will listing six signals with D8's weights.
- [ ] **Step 2: Run** `timeout 300 .venv/bin/python -m pytest test_climate_dislocation.py test_gw_ai_policy_table.py test_global_warming_layout.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement** after `docs/guides/gui_style_guide.md`, then run `python3 organize_loc.py`.
- [ ] **Step 4: Run** the same tests plus `timeout 300 .venv/bin/python -m pytest test_gw_ai_movement_pressure.py test_country_climate_policies.py -q`. Expected: PASS.
- [ ] **Step 5: Commit**: `Global Warming panel: the Dislocation cell; the AI weighs it for Climate Adaptation`.

### Task 10: Docs, player guide and the whole-branch gate

**Files:**
- Modify: `docs/systems/mod_systems/local_climate.md` (new `## Harshness` and `## Extreme Heat` sections; the refresh section gains D5 and D9; the calibration section gains `--harshness` and `--traits`)
- Modify: `docs/systems/mod_systems/global_warming.md` (the Regional warming bullet replaced by a `## Climate Dislocation` section; the World Climate bullet lists what `global_warming` keeps)
- Modify: `docs/systems/mod_systems.md` (index rows for every new `##`), `docs/systems/mod_systems/dynamic_modifier_pattern.md` and `docs/guides/scripting_best_practices.md` (their regional-warming examples)
- Modify: `docs/testing/local-climate-playtest.md` (rows: Task 5's trait tooltip; the tile's three rows; a construction breakdown naming "Local Climate"; the Dislocation cell after `te_debug_gw.1` options `c` then `o`; the termination shock's tail; the rule off and on), `docs/testing/vanilla-1-15-playtest.md` (its regional row marked retired)
- Modify: `docs/player_guide/08-states.md` § Local climate, `docs/player_guide/15-climate.md` (the warming section around line 195, Climate Adaptation), and `17-reference.md` or an appendix if either lists a retired modifier; then rebuild the PDF
- Modify: `docs/superpowers/README.md` (this plan and its spec under Active, Migration and climate; the 2026-11-13 regional spec superseded by this plan, archived once it ships)

- [ ] **Step 1:** Write the docs, keeping to the guide's depth (CLAUDE.md, "Current means accurate"). Chapter 15 gets one paragraph on what follows each state's own climate and one on Dislocation and Climate Adaptation's rate, and its policy table's Climate Adaptation row ("Mortality −2.5% and standard of living +1 in every state") gets the new effects. Chapter 08 gets the three tile rows in its table and one sentence on the trimmed traits.
- [ ] **Step 2:** Run `timeout 300 .venv/bin/python scripts/build_player_guide.py` and `timeout 300 .venv/bin/python -m pytest test_mod_systems_index.py -q`. Expected: the PDF rebuilds and the test passes.
- [ ] **Step 3:** Run `timeout 1500 .venv/bin/python scripts/preflight.py`. Expected: green. Read any audit flag in `scripts/run_audits.py`'s output before calling it clean.
- [ ] **Step 4:** Commit: `Unified Local Climate: docs, play-test rows and the player guide`.
- [ ] **Step 5:** A fresh reviewer on the most capable model reviews the whole branch. Its brief is the spec, this plan and the diff, plus the break-it questions from `feedback-protective-code-needs-adversarial-review`: what reads a band after Task 6, what a state with no record does, what a revolution in 1990 at +2.5 °C does.

## Shipping

One PR to `main`, one commit per task. Split PRs would leave `main` either double-counting (Harshness beside the bands) or without the throughput drag (bands retired before Dislocation). The PR body carries the owner calls above, and a "Player guide" line naming chapters 08 and 15. Its "Intended balance" section quotes § Evidence (`feedback-balance-tests-are-guidelines`).
