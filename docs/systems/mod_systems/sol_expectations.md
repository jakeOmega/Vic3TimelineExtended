# Standard of Living Expectations

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## SoL Expectations System

**Purpose:** Adds adaptive standard of living expectations that create inertia around SoL changes. When SoL rises suddenly, people's expectations lag behind (contentment bonus). When SoL drops, expectations stay high for a while (dissatisfaction penalty). Expectations converge toward a target (actual SoL + permanent offsets) with a 10-year half-life.

**Mechanic:**
- Country variable `var:sol_expectations_shift` tracks the adaptive shift; `sol_expectations_monthly_update` runs from `on_monthly_pulse_country`.
- Monthly: `gap = (average_sol + target_add) - average_expected_sol` (cached in `var:sol_expectations_gap_cached` before anything is removed), then `shift += gap × rate + country_sol_expectations_shift_add`.
- Rate derived from half-life: `rate = ln(2) / (half_life_years × 12)`, scaled by `1 + country_sol_expectation_adaptation_rate_mult` and clamped to [0.001, 0.1] (default 10y → ~0.00578/month).
- **Clamp:** the shift is then clamped to [floor, ceiling]. The floor is 0 plus `country_sol_expectations_shift_min_add`, so by default the shift never goes negative: the adaptive shift can only raise expectations above vanilla's, and falling SoL lets it decay back toward 0, not below. Welfare laws raise the floor (`law_poor_laws` +1, `law_wage_subsidies` +2, `law_old_age_pension` +3, `law_universal_basic_income` +10, `law_post-scarcity` +15), so expectations can't adapt all the way down to hardship. The ceiling is 200 plus `country_sol_expectations_shift_max_add` (negative values, mostly from events, lower it). 200 is the mod's top wealth level (`NUM_WEALTH_LEVELS`, `extra_defines.txt`), so expectations follow SoL across the wealth range; `test_sol_expectations_ceiling.py` pins the ceiling to that define. Until #2147 it was 50, and expectations stopped following SoL above about 55–60, which an era 12–13 country passes (the owner's all-technology USA of 2050 sat at 124–133): the cached gap then stayed positive for good, so a fall in SoL never counted as one, job satisfaction was inflated and Algorithmic Governance's mandate sat at +40. The shift a country needs at equilibrium is its SoL plus the target offset, minus vanilla's base and the strata offsets, minus the awareness term below. That term is negative for a country richer than the world, so a rich, literate country needs a shift above its own SoL: at full literacy about 1.2 × its SoL − 0.2 × the world's − 5, and a ceiling of 200 binds only from about SoL 180. An old save's shift was stored clamped at 50, so after the change it climbs at the usual rate (a 70-point gap closes by half in ten years), with no jump on load.
- **Per-strata application:** three static modifiers, `sol_expectations_upper_strata_shift`, `sol_expectations_middle_strata_shift` and `sol_expectations_lower_strata_shift` (each +1 `state_<strata>_strata_expected_sol_add`), are re-applied every month. Each one's multiplier is `sol_expectations_<strata>_shift_value`: `(clamped shift × (1 + country_sol_expectations_offset_mult) + country_sol_expectations_<strata>_offset_add) × (1 + country_sol_expectations_<strata>_offset_mult) + global awareness`. A modifier is only applied when its multiplier is outside ±0.1 (avoids modifier clutter in steady state).
- **Global awareness:** `sol_expectations_global_awareness_value = (global_average_sol − average_sol) × literacy_rate × 0.2`, added to all three strata. Literate populations expect more when the world is richer than they are and less when it is poorer. `global_average_sol` is the population-weighted world mean from `cultural_hegemony_script_values.txt`.
- At equilibrium, while the shift is inside [floor, ceiling]: `average_expected_sol ≈ average_sol + target_add`. Because the gap reads `average_expected_sol` with the strata offsets and the awareness term already applied, the adaptive shift works back against their effect on the national average over time; what persists is the difference between classes. When the floor binds, expected SoL sits above the target.

**Target offset:** `country_sol_expectations_target_add` (script_only) — offsets the convergence target above/below actual SoL. Techs, laws, IG traits, and power bloc principles use this to represent permanent changes in societal expectations. Example: the egalitarianism tech adds `country_sol_expectations_target_add = 0.5`, meaning a society with that tech expects half a point above its actual average SoL.

**Per-strata offsets:** `country_sol_expectations_upper/middle/lower_offset_add` model class-relative comparison (aristocratic vs egalitarian societies): restrictive franchises (autocracy, landed, wealth and census voting) raise the upper-strata offset, universal suffrage and labour-rights laws the lower one; corporate and investment-banking techs raise the upper one, and egalitarianism lowers the middle one. Many event modifiers carry small offsets or ceiling cuts too (`event_modifiers.txt`).

**Vanilla modifier conversion:** All vanilla `state_expected_sol_from_literacy`, `state_expected_sol_mult`, and per-strata `state_*_strata_expected_sol_add` modifiers from techs, laws, and IG traits have been replaced with `country_sol_expectations_target_add` using `INJECT:` directives that cancel the original values with inverse modifiers and add the new target offset. Injection files:
- `common/technology/technologies/sol_expectations_vanilla_injections.txt` — egalitarianism, labor_movement, socialism, political_agitation, mass_propaganda (plus per-strata offsets on investment_banks, corporate_management and others)
- `common/laws/sol_expectations_vanilla_injections.txt` — law_industry_banned, law_women_in_the_fields, the voting and labour-rights offsets, and the welfare floors above
- `common/interest_group_traits/sol_expectations_vanilla_injections.txt` — ig_trait_biedermanner

**NOT converted** (intentionally): Engine-hardcoded code static modifiers (base_values, tax_modifier_*, unincorporated_state) and temporary DLC/event modifiers (expecting_riches_forever, etc.) — these are either unchangeable or correctly handled by the adaptive lag.

**Tuning:**
- `sol_expectations_half_life_years = 10` — script value controlling convergence speed. Change this single value to tune. 10y = ~50% adapted after 10y, ~75% after 20y, ~94% after 40y.

**Modifiers** (`sol_expectations_modifier_types.txt`, all script_only):
- `country_sol_expectation_adaptation_rate_mult` (percent) — scales the adaptation rate. +100% = twice as fast (5-year half-life).
- `country_sol_expectations_shift_add` (decimals=2) — persistent monthly bias added to shift. Positive = expectations rise faster.
- `country_sol_expectations_target_add` (decimals=1) — permanent offset to the convergence target. Positive = people expect more than actual SoL.
- `country_sol_expectations_shift_min_add` / `_shift_max_add` (decimals=1) — raise the floor (default 0) / lower the ceiling (default 200) of the shift.
- `country_sol_expectations_upper/middle/lower_offset_add` (decimals=1) — direct per-strata offsets, not adaptive.
- `country_sol_expectations_offset_mult` (percent) — scales the clamped shift for all three strata before the offsets; `country_sol_expectations_upper/middle/lower_offset_mult` (percent) — scales one stratum's total.

**Utility scripted effects** (in `sol_expectations_effects.txt`):
- `sol_expectations_instant_adjust = { AMOUNT = X }` — instantly add X to the shift
- `sol_expectations_close_gap = { FRACTION = X }` — close X fraction of the remaining gap (0.5 = half, 1.0 = full)
- `sol_expectations_reset = yes` — fully reset expectations to match current target
- `sol_expectations_reapply_modifier = yes` — internal: clamp the shift and re-apply the three strata modifiers (`sol_expectations_apply_strata_shifts`)

All four clamp the shift before re-applying, so an adjustment can't push it past the floor or ceiling.

**Script values** (in `extra_script_values.txt`):
- `sol_expectations_half_life_years` — half-life parameter in years (default 10)
- `sol_expectations_adaptation_rate_value` — derived monthly rate, scaled by modifier, clamped [0.001, 0.1]
- `sol_expectations_gap_value` — (average_sol + target_add) - average_expected_sol
- `sol_expectations_shift_clamped_value` — the shift variable clamped to [floor, ceiling]
- `sol_expectations_global_awareness_value` — the literacy-scaled world comparison
- `sol_expectations_upper_shift_value` / `_middle_shift_value` / `_lower_shift_value` — each stratum's modifier multiplier. `sol_expectations_apply_strata_shifts` reads each once a month into `sol_expectations_<class>_shift_applied`, which the threshold test and `multiplier = var:…` read: each value adds `global_average_sol`, a pass over every country

**Files:**
- Scripted Effect: `common/scripted_effects/sol_expectations_effects.txt` (`sol_expectations_monthly_update` + utilities)
- On_action: `common/on_actions/sol_expectations_on_actions.txt`
- Static Modifiers: `common/static_modifiers/sol_expectations_modifiers.txt` (the three strata modifiers)
- Modifier Types: `common/modifier_type_definitions/sol_expectations_modifier_types.txt`
- Script Values: `common/script_values/extra_script_values.txt` (search `sol_expectations`)
- Vanilla Injections: `sol_expectations_vanilla_injections.txt` in `technologies/`, `laws/`, `interest_group_traits/`
- Loc: `localization/english/te_modifiers_l_english.yml`

### Interaction with vanilla wage targets

Buildings aim wages at `BUILDING_WAGES_EXPECTED_SOL_TARGET_FACTOR` (0.67, a vanilla define the mod doesn't override) of their workers' expected SoL, so the shift moves wage targets as well as radicals. While expectations follow SoL, that target sits about a third below what pops already have and doesn't push wages up; it binds after a fall, when expectations stay high for years and the target with them. Raising the ceiling from 50 to 200 (#2147) gives the richest countries the behaviour every country below SoL 60 already had: under the old ceiling an SoL-130 country's target sat near 40 whatever happened, and now it sits near 90 and follows SoL. Nobody has read wages in game before and after the change; `docs/testing/sol-expectations-playtest.md` has the check.

### Interaction with vanilla loyalist/radical generation

> Cross-reference: `docs/vanilla/vanilla_economy_reference.md` § 5.6.

Vanilla generates loyalists when a pop's SoL **rises** and radicals when it **falls** — the channel is the *delta*, not the *level*. The SoL Expectations System above hooks the *expected SoL* side of that channel (delaying when the delta registers) but does **not** replace the delta-driven loyalist/radical flow itself. That continues to run autonomously inside the engine for every pop in every state.

What this means for mod authors:

- When the banking cycle drops country-wide SoL through a panic phase, vanilla automatically converts that into radicals over the following months. Mod systems don't need to call `add_radicals` to model "the bust radicalized people" — the engine is already doing it.
- Conversely, when global-warming pollution pushes SoL down in a polluted state, vanilla autoaments the radical fraction without any explicit hook. Mod-side `add_radicals` calls in events should reflect *additional* sources beyond the SoL channel (e.g. movement supporters losing a key vote, a discriminated minority hit by a specific event).
- The autonomous channel is *generational-decay slow* — loyalists and radicals turn over with the country's death rate, not on a feedback timescale. Sharp short-term shocks register quickly; the country's long-run political alignment shifts slowly.
- High legitimacy (a separate mechanic) generates loyalists too. Mods that flip legitimacy via events get loyalist generation as a side effect.

The risk to be aware of: if a mod system *also* adds loyalists/radicals tied to economic state (e.g. on an event where SoL crashed), it can double-count vanilla's autonomous response. Prefer to model unique additional triggers (a riot, a discriminatory incident, a political win) and let vanilla handle the SoL-delta side.

Two mod systems scale that delta channel in one state rather than add to it, so neither double-counts: Resource Transition's Transition Assistance (`state_radicals_and_loyalists_from_sol_change_mult` −0.5) and Private Actors' mild company town (−0.25 at full strength, in proportion below; `private_actors.md` § The Workforce). Neither touches expected SoL.

---

## Interest Group Attraction

Built 2026-11-28 from `docs/superpowers/specs/2026-11-28-ig-attraction-expectations-design.md`. Vanilla's four Petty Bourgeoisie attraction terms grow with absolute SoL and have no ceiling; tuned for 1836–1936, they left the Petty Bourgeoisie holding 34% of clout in the 20 largest economies of the owner's 2050 save. The rework ties the group's size to how pops fare against the expectations above instead.

- **The cap (§ 6.1).** Each of the Petty Bourgeoisie's SoL-scaled terms reads min(SoL, reference): the lower strata's Base Attraction and the Clerks term `te_ig_attraction_ref_lower` (10), the middle strata's Base Attraction `te_ig_attraction_ref_middle` (20), Non-Agricultural Employment the pop's own (lower 10, anyone else 20). A pop below its reference is exactly vanilla. Vanilla's level gates (lower strata SoL > 10, non-agricultural SoL ≥ 10) stay. The Trade Unions' falling SoL terms stay as vanilla's: capped too, the offline model made the Unions the new giant (§ 6.5).
- **Boom and bust (§ 6.2).** The gap is the country's `sol_expectations_gap_cached`, read as max(gap, −`sol_expectations_shift`), so a country at the default floor (shift 0), where the gap is negative although pops sit above their expected SoL, has no bust. Falling behind, middle-strata pops add 10 × min(−g, 15) to the Petty Bourgeoisie and lower-strata pops the same to the Trade Unions: the owner's Weimar polarization. Running ahead, non-agricultural pops add 2 × min(g, 10) to the Petty Bourgeoisie. The terms read the pop's own `strata`, so they follow each country's hierarchy (under the Strict Edo System, shopkeepers and clerks are lower strata and a bust sends them to the Unions). Both terms sit ahead of vanilla's multipliers, so popularity, government and radicals scale them; a missing variable (a country released this month) reads as no term.
- **The per-pop term (§ 6.3).** At the end of each field: middle-strata radicals multiply the Petty Bourgeoisie's weight, lower-strata radicals the Trade Unions', lower-strata loyalists the Petty Bourgeoisie's, each by 1 + 0.25 × the fraction.
- **Laws (§ 6.4).** Pro-Labor Ministry of Labor: Petty Bourgeoisie attraction −15%, Trade Unions +15%. Pro-Capital Ministry of Labor: Petty Bourgeoisie and Industrialists +10% each. Antitrust Enforcement (`law_trust_busting`): Petty Bourgeoisie +15%. The two starting antitrust laws carry none, so 1836 doesn't move.
- **How it is written.** `scripts/generators/gen_ig_attraction.py` restates vanilla's two `pop_weight` fields from the game files into `common/interest_groups/zz_te_ig_attraction.txt` (one `INJECT` each; an injected script value replaces vanilla's whole field), and runs on every `/reload` with the game files. The coefficients are script values in `common/script_values/te_ig_attraction_values.txt`, so tuning needs no rerun. The Petty Bourgeoisie's restated field opens with a `value = 0` vanilla's lacks, so `paradox_file_parser` replaces the field as the engine does. A new SoL read in a vanilla patch makes the generator raise rather than ship uncapped.
- **Tests and play-test.** `test_ig_attraction.py` runs the restated fields through a small step-by-step evaluator: a pop below the cap weighs what it does in vanilla, a clerk at SoL 30 reads Clerks 85 and Non-Agricultural Employment 20 (vanilla 105 and 60), and the bust, boom and per-pop terms come to the design's figures. In-game checks: `docs/testing/ig-attraction-playtest.md`. The one unverified engine fact is a variable read (`owner.var:`) inside `pop_weight`; vanilla's own reads `modifier:` there, which is the fallback.
- **Ties.** A Banking panic lowers SoL, so the gap falls and the country polarizes with no wiring of its own. Algorithmic Governance's mandate reads the same gap.
