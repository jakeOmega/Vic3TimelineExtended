# Design Brief: Unified Local Climate, Vanilla Trait De-duplication & Climate Dislocation

The owner's brief of 2026-12-09, kept as given, with Markdown headings added. The plan that builds it is `docs/superpowers/plans/2026-12-09-unified-local-climate.md`. It settles the choices the brief leaves open, with the evidence for each.

## Problem & Intent

Right now, local climate effects are split awkwardly across three places that don't talk to each other:

* Local Climate models human comfort (`state_migration_pull_mult`) dynamically with warming and tech, but ignores construction, infrastructure, and agriculture.
* Vanilla climate/terrain traits (e.g., Northern Canadian Terrain, Siberian Terrain, Great Basin/Gobi/Taklamakan Deserts) apply static penalties to migration pull, construction, infrastructure, and farming—double-counting migration penalties alongside Local Climate and never responding to warming or technology.
* Regional Warming (`#1681`) bolts two latitude-band modifiers (`global_warming_tropics` and `global_warming_high_latitudes`) onto states on top of `je_world_climate`'s global modifier, even though Local Climate already knows every state's actual heat index, winter temperature, and aridity.

The goal is to unify state-level climate effects under Local Climate, trim overlapping climate lines out of vanilla traits, retire the latitude-band regional warming modifiers in favor of Local Climate's actual state data, and introduce a per-country Climate Dislocation (rate-of-change) penalty to model transition friction during rapid warming or cooling.

## Core Architecture: Three Distinct Layers

Keep these three layers cleanly separated in concept and math so they never double-count each other:

1. Local Climate (per-state, absolute conditions): Becomes the single source of truth for both Comfort (migration pull; existing 6 terms, can be a penalty or up to `+10%` amenity bonus) and Harshness / Physical Effects (penalty-only economic and environmental friction: construction, infrastructure, climate-driven farming/ranching/plantations, and extreme-heat warming harms). Absorbs what `global_warming_tropics` and `global_warming_high_latitudes` were approximating.
2. Climate Dislocation (per-country, rate-of-change): Models infrastructure, crop-zone, and institutional mismatch while the climate is actively shifting. Each country tracks a lagging adapted temperature baseline ($T_{\text{adapted}}$, starting at `0` in 1836) that exponentially chases `temperature_anomaly_display` ($T_{\text{felt}}$) each year:
$$T_{\text{adapted}} \leftarrow T_{\text{adapted}} + \alpha \cdot (T_{\text{felt}} - T_{\text{adapted}})$$
Dislocation scales on $\vert{}T_{\text{felt}} - T_{\text{adapted}}\vert{}$. It absorbs economy-wide retooling friction (like `global_warming`'s all-building throughput drag, a share of its agricultural disruption, and modest construction/infra drag). The Climate Adaptation policy increases that country's $\alpha$ (e.g., roughly doubling adaptation speed), giving it a direct mechanical hook into how fast a society retools.
3. Global Systemic Warming (`je_world_climate`, kept lean): Retains global/weather phenomena that Local Climate's static CSV cannot model—specifically extreme weather (`state_harvest_condition_*` droughts, wildfires, storms, etc.) and any baseline ecological pressure. This also preserves a clear global stakes readout on the Global Warming panel and keeps `gw_world_climate_selfcheck_effect` (which reads `state_harvest_condition_wildfire_duration_mult`) intact.

## Emergent Properties to Preserve

If implementation constraints push toward a simplification, do not lose these properties—they are the main reasons for doing this redesign:

* True climate fidelity over latitude cliffs: Replacing the 23.5° / 55° regional warming bands with Local Climate data means cool tropical highlands (Bogotá, Addis Ababa, Nairobi) stop taking tropical warming penalties, brutal non-tropical heat hubs (Persian Gulf, Indus Valley, North China Plain) actually feel severe warming, and artificial step-changes at latitude lines disappear. Do not reintroduce latitude-band gates for state warming effects.
* No instant "free boom" for cold regions during rapid warming: While warming is fast, thawing permafrost and mismatched infrastructure/agriculture mean Siberia and northern Canada feel Dislocation alongside everyone else. Their improved steady-state Local Climate only turns into a net advantage once warming slows or stabilizes and $T_{\text{adapted}}$ catches up.
* Two-sided dislocation (`abs`): Using $\vert{}T_{\text{felt}} - T_{\text{adapted}}\vert{}$ means rapid cooling (aggressive carbon removal or geoengineering ramp-up) and sudden aerosol unmasking also generate dislocation—giving `gw_termination_shock_modifier`'s 5-year acute hit a natural medium-term adjustment tail.
* Amenity never leaks into economic buffs: `winter` mildness, `sun`, and `malaria` stay strictly on Comfort (migration pull). Harshness is penalty-only (`<= 0`). Reaching full relief in Era 13 should still give every state the `+10%` Comfort migration draw, never a free construction/infrastructure/farming bonus.
* "Where people live" CSV semantics stay intact: Local Climate records settled-area climate, not empty hinterland (hence `DESERT_TRAIT_EXCEPTIONS` like Aswan/Perth and `COLD_BAND_EXCEPTIONS` like Kathmandu/Sitka). Keeping a non-climate terrain residue on vanilla traits lets Aswan's desert hinterland still exist without corrupting the Nile Valley's climate record.
* Temperate heartlands stay unpenalized in 1836: Comfort's `cold` term begins at `0 °C` and `aridity = 1` carries 16 comfort points. Economic harshness must use deadzones/weights so 1836 Moscow, Stockholm, Chicago, Denver, and Madrid aren't suddenly taking construction or farming penalties.

## Knee & Relief Philosophy

Do not force one uniform knee/relief rule across every effect—choose pre-relief vs. post-relief knees and relief coupling based on what is physically happening:

* Urban/industrial cold harshness (construction & infrastructure) → Post-relief knee works well. Once insulated concrete, heated cabs, and snow-clearing tech make a `-20 °C` winter behave like a `-10 °C` winter, the freeze-up penalty should vanish. Calibration warning: because a post-relief knee zeroes out once $\text{relief} \ge 1 - \text{knee}/\text{raw}$, check Era 3 (`cold_relief = 0.45`) and Era 6 (`0.60`) carefully so subarctic regions don't clear in the 1880s while still clearing comfortably by Eras 7–10.
* Aridity (construction, infrastructure, farming) → Do NOT use a post-relief knee. `aridity` is discrete (`0 / 1 / 2`, comfort raw `0 / 16 / 32`). Any post-relief knee high enough to spare semi-arid `1` in 1836 (`>= 16`) will zero out full deserts (`2`, Sahara/Taklamakan) the moment `water_relief` passes `0.50`—which happens in Era 6. Use a pre-relief class mapping (e.g., `0` / minor or `0` / heavy for `0 / 1 / 2`) multiplied by a relief factor (and consider damping the relief factor for desert agriculture if Era-7 farming parity feels too early).
* Extreme heat — split urban vs. outdoor carefully (CRITICAL GOTCHA): By Era 7, `Personal Appliances` and `Prefab Construction` push `heat_relief` to `0.80` (and `1.0` by Era 13).
   * For urban construction, a high post-relief knee on `heat_term` is plausible (modern Phoenix and Doha build fast despite brutal summers).
   * For outdoor agriculture and lethal wet-bulb mortality/SoL, air-conditioned offices do not save outdoor crops or outdoor labor. Never let warming-driven farming or mortality harms inherit full comfort `heat_relief`. Use either un-relieved heat index above a high threshold, a heavily capped/damped relief fraction, or tie mitigation to separate agricultural/adaptation techs/policies. Otherwise +4 °C becomes nearly toothless by the 1960s.
* Warming & cold agriculture: Decide cleanly how cold states' baseline farming interacts with warming so thawing high-latitude states gain agricultural productivity smoothly as `winter'` rises—without double-counting against `global_warming`.

## Vanilla State Trait Audit

Audit all vanilla climate-related state traits across the trait files and sort them into three buckets:

1. Strip migration pull completely: Remove/cancel `state_migration_pull_mult` on pure climate and climate-terrain traits (e.g., `state_trait_northern_canadian_terrain`, `state_trait_siberian_terrain`, Arctic terrain, etc.). Local Climate is now the sole migration-pull source for climate.
2. Keep permanent landform/soil residue on hybrids: Even at +4 °C, the Canadian Shield is still bedrock, thin acidic soil, and muskeg; Siberia is still bog and vast remoteness; the Taklamakan/Gobi/Great Basin are still sand, salt flats, and empty terrain. Trim their construction/infrastructure (and farming, where Local Climate takes over aridity/cold) down to a smaller permanent residue (e.g., `-10%` instead of `-20%`/`-25%`) rather than zeroing traits out and leaving empty icons.
3. Leave non-climate traits untouched: Keep `state_trait_malaria` / `state_trait_severe_malaria` (colonization & non-homeland mortality), sea-ice traits like `state_trait_hudson_bay`, mountains, wetlands/swamps (`state_trait_floridian_wetlands`), jungles, soils, and plains as-is.

(Implementation gotcha: check in-game whether `INJECT:` with opposite values cleanly hides a zeroed modifier line in the trait tooltip or renders `0%`. If it displays `0%`, use `REPLACE:` on those specific climate traits instead.)

## Gotchas & Edge Cases to Watch Out For

* New countries, civil wars, and released nations (`T_adapted` initialization): A country created in 1990 at `+2.5 °C` must not initialize `T_adapted = 0` and immediately suffer a catastrophic fake dislocation shock. Civil war winners/rebels should inherit the parent's `T_adapted`, and any newly formed/initialized country without the variable should seed `T_adapted` to current `temperature_anomaly_display` (or parent's value if available).
* 1836 migration balance after removing `-50%` trait pull: Double-check 1836 migration pull in Northern Canada, Siberia, and Arctic states once vanilla's `-50%` is removed. Verify Comfort alone still keeps them appropriately unattractive in 1836 (without needing arbitrary hacks).
* Global Warming rule OFF: With `global_warming_enabled` off, `T_felt = 0` and `T_adapted = 0` (zero dislocation, no global warming modifier), while Local Climate's 1836 Comfort + Harshness + vanilla trait adjustments still operate normally.
* Refresh cadence & sudden jumps: Retiring `global_warming_tropics`/`_high_latitudes` lets us delete `gw_regional_monthly_on_action` and fold everything into Local Climate's yearly state pulse (`on_yearly_pulse_state`). Make sure first-month initialization (for new games/states/old saves), debug commands (`te_debug_gw.1`), and termination shock handle immediate or cleanly-bounded refreshes without stale modifiers lingering.
* Modifier visibility & UI surfaces: Local Climate modifiers are hidden from the state panel's badge strip (`gui/states_panel.gui` + `gui_state_hidden_modifier_count` + `NOT_ON_COUNTRY` in `gen_nation_tab.py`) and surfaced in `te_state_climate_tile`, while still appearing by name in construction/infra/throughput breakdown tooltips. Update:
   * Hidden-modifier filters for any new Local Climate static modifiers.
   * `te_state_climate_tile` (and hovers) so players can see Harshness / physical effects alongside Comfort without cluttering the tile.
   * `gw_cond_penalty_tt`, How Global Warming Works, and `je_world_climate` text (remove stale references to the old latitude-band counts and explain Dislocation + state-level climate shifts).
   * Dislocation display on `je_global_warming` (and Market Climate tab if appropriate) so the player can see their current adapted baseline, gap, and how Climate Adaptation speeds convergence.
* AI awareness (check scope): Check whether any AI climate will / policy weights need awareness of Dislocation (especially for Climate Adaptation) or whether existing urgency logic is sufficient.
* Save compatibility: Document or cleanly migrate saves coming from `global_warming_tropics`/`_high_latitudes` so old modifiers come off cleanly and existing countries initialize `T_adapted` sensibly (e.g., to current `temperature_anomaly_display` rather than `0`).

## Acceptance Criteria

* No double-counting: No state pays both a vanilla climate trait migration penalty and Local Climate Comfort, and no agricultural/mortality warming effect is counted twice between `je_world_climate`, Dislocation, and Local Climate.
* 1836 sanity check: Temperate heartlands (London, Paris, Ohio, Moscow, Madrid, Denver) have zero or near-zero economic Harshness in 1836 (or provide sources indicating they suffered real economic issues from climate in the era); boreal and desert regions (Northern Canada, Siberia, Yakutsk, Sahara, Taklamakan, Great Basin) have combined Local Climate + trait residue penalties in the same ballpark as vanilla's economic penalties, with cleaner migration pull.
* Tech progression makes physical sense: Mid-to-late-game tech substantially relieves urban cold/desert/heat construction friction, while deserts don't collapse to zero penalty by Era 6 and Era-7 air conditioning doesn't neutralize `+3–4 °C` outdoor agricultural or heat-mortality harms.
* Warming & dislocation dynamics work as designed:
   * Tropical highlands aren't unfairly penalized by warming; hyper-hot subtropical basins are.
   * Under rapid warming, high latitudes suffer Dislocation first and only realize steady-state climate gains as warming stabilizes.
   * Under rapid cooling or termination shock, Dislocation spikes from the reverse gap and decays smoothly.
   * Running Climate Adaptation visibly accelerates a country's `T_adapted` convergence relative to a non-adapting country.
   * Newly formed/rebel countries never spawn with a bogus `T_adapted = 0` shock late in the game.
* Clean tooltips & UI: No `0%` ghost lines on modified vanilla traits; new Local Climate modifiers stay hidden from the state badge strip while surfacing cleanly on the Local Climate tile and in economic breakdown tooltips; Global Warming panels reflect Dislocation and no longer reference retired latitude bands.
* Calibration & automated tests: `local_climate_calibration.py` and the `ScriptValues` mirror tests (`test_local_climate_comfort.py`) are extended to cover the new Local Climate terms across Eras 1–13 and warming `0–4 °C`; a unit test verifies `T_adapted` exponential convergence (with and without Climate Adaptation) and two-sided dislocation; `gw_world_climate_selfcheck_effect` stays green and obsolete `gw_regional` checks/tests are cleanly retired or updated.
