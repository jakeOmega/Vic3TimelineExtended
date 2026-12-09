# Local Climate play-test checklist

What the next play-test should look at in Local Climate (`docs/systems/mod_systems/local_climate.md`; spec
`docs/superpowers/specs/2026-11-01-local-climate-design.md`). In-game checks do not gate a merge (CLAUDE.md, "In-game
checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here.
Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The state panel's status grid: the Local Climate tile sits after Migration Crowding (or where
  Migration Crowding would be) on every state.
- **Logs.** Read `debug.log`, not `error.log`. Search it for `te_state_climate`, `local_climate` and `TE_CLIMATE_`.

## Readings (phase 1, 2026-11-01)

| Check | Expect | If it fails |
|---|---|---|
| The tile on an ordinary state (Georgia, the Home Counties) | Five rows: Summer and Winter in °C, Humidity, Water and Malaria as words; Georgia reads 28°C, Sultry, 8°C, Ample, Endemic | A raw key or `0°C`: the loc's `State.MakeScope.ScriptValue` read failed in the tile; check `debug.log` |
| The tile on a split region (Hamburg's or Bremen's piece of Elbe) | The same readings as Hanover's piece | The values aren't keyed on `state_region` |
| The words' nested `SelectLocalization` | Each class shows its own word (find a Dry, a Moderate and a Humid state; a Limited and a Scarce one; a Seasonal one) | Every state shows the same word: the nesting reads one test only |
| No row elides with "..." | "Humidity", "Seasonal" and "Moderate" fit their columns | Widen `te_state_climate_row`'s columns |
| Hovers | Each row's hover explains its reading; the tile's hover names Local Climate | |
| Fiji, Tonga, Namaqualand; Zambezi, Botswana | No malaria trait on the first three (the tile reads Malaria: None); the mild Malaria trait, not Severe, on the other two (Seasonal) | The deployed `12_indonesia.txt` is stale, or a later-loaded mod overrides it |

## Comfort (phase 2, 2026-11-01)

| Check | Expect | If it fails |
|---|---|---|
| The modifier's size | A state's migration attraction breakdown shows "Local Climate" at minus the tile's Comfort figure (Georgia about −14.6 in 1836, Yakutsk about −32) | −1: the multiplier was applied as ×1, not read from `var:te_climate_penalty_applied`, so `add_modifier`'s multiplier didn't resolve against the state |
| First application | Within the first month of a new game every state has the Comfort figure, not Pending, and a state with a cost carries the modifier; an old save gets them within a month of loading | The monthly on-action's `trigger` isn't read, or `te_update_local_climate_modifier` fails at state scope |
| One copy | A year on, the breakdown shows one Local Climate line, not two | The remove before the add misses the old copy |
| Hidden from the rows | "Local Climate" isn't among the state panel's modifier rows, in the full or the condensed view; the condensed box still fades when the state carries nothing else | The name filter compares against markup: the modifier's loc must stay plain "Local Climate" |
| Comfort rows | London and Paris read None; Georgia a red figure; a state in the first month reads Pending | The `And(...)` visibility chains |
| Hovers | Summer's hover gives today's normal and a negative shift in 1836 (about −1.2°C at Savannah), heat before and after relief, and the relief as a percentage; Comfort's hover splits the total into heat, cold, dry land and malaria | A `0` relief with the technology held: `modifier:state_climate_heat_relief_add` doesn't reach the state from a technology |
| Relief arrives | After Personal Appliances, Georgia's heat relief reads 35% more than before, and its Comfort falls at the next yearly refresh | The INJECT on a vanilla technology didn't merge (`te_local_climate_tech_injections.txt`) |
| End of the game | A country holding every carrier (era 13, Programmable Matter) shows Comfort None in every state | A relief sums to 0.99999, not 1, in fixed point |
| Warming | At 1.1 °C of world warming the tile's Summer and Winter read the record's normals (Savannah 28°C, Yakutsk −38°C winter); past it they read warmer, most at high latitude | `te_climate_normals_warming`, or `temperature_anomaly_display` read from state scope |
| The define | No `defines.cpp:167 … MASS_MIGRATION_TARGET_MIN_ARABLE_LAND not valid` line at load (0 logged one, 2026-11-01). `TE_LOCAL_CLIMATE yearly_targets_summed=N under_10_arable=M years=Y` in debug.log in 1836 and each decade after, with numbers (seen 2026-11-01, so the accessors work); `under_10_arable` above 0 in some decade (a city-state or a small partial state picked as a mass migration target) | Blanks: the global variable accessors; always 0: the define isn't read, or small states never win on attraction |
| The concept | The Migration Target concept's text says nothing about arable land | The `replace/` override isn't loaded |
| Internal migration in a hot, poor market | India's or Brazil's internal migration to about 1880, against a run with comfort off: migrants still move from the poorer states to the richer, at a volume near the comfort-off run's | Attraction floors at 0, so a penalty every state shares can pin the poorer states there and erase the gaps between them; pops don't move for a gap under 5 points, so internal migration stalls. Fallback: a percentage cut (`state_migration_pull_mult`) in place of points, which scales every state alike, or a lower cap |
| Observer run to 1930 | The US South's net migration below the North's; no desert state (Sahara, Nejd, Arizona) a mass migration target before era 4 | The calibration's heat or dry weights are too low |
| Destination shares to 1914 | Against an observer run without comfort (the formula's constants at 0): fewer mass migrations to the tropics and Siberia, more to temperate coasts | |

## Heat v2 (2026-11-01)

Heat from each region's hottest days, a steepening curve, and the cost in percent (spec § 11). It supersedes phase 2's
figures above: Georgia's Comfort is now about −28%, not −14.6 points.

| Check | Expect | If it fails |
|---|---|---|
| The modifier's size | The migration attraction breakdown shows "Local Climate" as a percentage equal to the tile's Comfort (Georgia about −28% in 1836, Yakutsk about −65%, Oman −80%) | −1%: the multiplier didn't resolve against the state, so the modifier applied once; a points figure: the old static modifier is still deployed |
| Hot days row | Georgia reads 35 or 36°C in 1836; its hover gives the record's 37°C, a −1.1°C shift and a heat stress reading near 29.3 | A raw key or `0°C`: the renamed loc keys (`te_state_climate_hot_day_*`) didn't deploy |
| The owner's case | Hawaii's Comfort is about −1%, below Norrland's (about −14%) and Paris's (about −3%) | The heat index column or the curve |
| Small costs | London reads None; no Comfort row reads −0% (a hover may list a term at −0%) | The 0.5 gates in the tile and the refresh disagree |
| Old save | A save from before heat v2 shows its old points as a percentage (Georgia −15%, Hawaii −8%) until the state's yearly refresh, then the new figure (Georgia −28%, Hawaii −1%) | The variable is not rewritten at the yearly pulse |
| Internal migration in a hot, poor market | India's or Brazil's internal migration to about 1880, against a run with comfort off: migrants still move from the poorer states to the richer, at a volume near the comfort-off run's. The percentage cut keeps the gaps in proportion, so this should now pass where phase 2's points could stall it | A share every state pays still pinning poor states at 0: lower the heat curve or the cap |
| Warming and the cold north | At +3 °C, Yakutsk's Comfort falls (cold eases faster than its hot days start to cost) and Georgia's rises | Winter amplification not applied (`te_climate_winter_warming`) |

## Winter's mildness (2026-11-01)

Winters measured against London's, a small bonus for milder ones, and Winter Relief (spec § 12). It supersedes the
heat v2 figures above where they differ: Georgia is now about −27%, Hawaii about +5%.

| Check | Expect | If it fails |
|---|---|---|
| The bonus | Madeira's tile reads Comfort +7% in green, and its migration attraction breakdown shows "Local Climate +7%"; Hawaii about +5%, Cape Colony +5% | No line: `local_climate_amenity` wasn't added (`te_climate_bonus_applied` not set); "−7%": the cost modifier applied a negative penalty |
| Hot states | Khartoum, Singapore and Calcutta never show a green Comfort, in any era | `te_climate_summer_share` |
| London | Comfort reads None; Glasgow about −1% (red); Paris about −4% | The neutral point (`te_climate_winter_neutral`) |
| Hidden | Neither "Local Climate" modifier appears among the state panel's modifier rows | `local_climate_amenity` missing from the `TimedModifier.GetName` filters |
| Winter hover | Madeira's Winter hover: a +7% draw before relief, Winter Relief 0%, +7% left; Massachusetts' a −4% draw and a frost cost | `te_climate_winter_draw` signs |
| Winter Relief | Water-tube Boiler's tooltip lists Winter Relief +10%; after it, Madeira's bonus and Massachusetts' winter cost both shrink a tenth at the next yearly refresh | The INJECT line in `te_local_climate_tech_injections.txt` |
| The Sun Belt | In an observer run to era 7, the US South's migration attraction overtakes New England's | Heat relief or the winter term's weights |
| A save from heat v2 | Every state refreshes within a month of loading (the first application keys on `te_climate_bonus_applied`), so Madeira shows its bonus by then | The monthly on-action's trigger |
| Signed hover figures | Madeira's Winter hover shows its draw as a green +7%, Massachusetts' as a red −4%; London's draw of −0.02 may print −0% or +0% | `|+=0` shows a sign but no color: wrap the figures in `#G`/`#R` by sign |

## Winter sunshine (2026-11-06)

A sixth term, signed like winter's mildness: London's 2.4 h of winter sun neutral, 1% per hour either way, the draw
capped at 6 h and cancelled by a hot summer (spec § 13). It supersedes the figures above where they differ: Madeira is
now about +10%, Hawaii +9%, Cape Colony +8%, Glasgow −2%.

| Check | Expect | If it fails |
|---|---|---|
| The row | A Sunshine row between Winter and Water: Denver (Colorado) 5.5 h, London 2.4 h, Seattle 2.2 h, Kola 0.6 h; "Sunshine" fits its column | A raw key or `0 h`: `te_climate_winter_sun` not read; "Sunsh...": widen the label |
| Sunshine hover | Colorado's: +3.1% before relief, Winter Sun Relief 0%, +3.1% left; Bergen's (Western Norway) −1.1% | `te_climate_sun_draw` signs |
| Comfort hover | Lists sunshine between winter and dry land | |
| Hot states | Khartoum, Riyadh and Calcutta still never show a green Comfort | The sun draw missing `te_climate_summer_share` |
| Relief | Geoengineering's and Terraforming's tooltips list Winter Sun Relief +30% and +70%; with both, every state's Sunshine hover reads 0% left | The relief lines in `era_12.txt` and `era_13.txt` |
| Old save | A save from before this shows the sunshine part in the Comfort hover at once, and the total takes it at each state's next yearly refresh | |
| The Map Room | Base Comfort paints Madeira and Hawaii the deepest green (the scale's end is now −10.8) | `gen_journal_map_scales.py`'s comfort knots |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

"The modifier's size": the amenity side OK (Madeira's pull is exactly its bonus × 0.01, so the multiplier is read from the state); the discomfort side not shown, since a state's total pull mixes every source and only the breakdown separates them. "First application" OK for the USA's states. The breakdown and the tile's rows were not looked at.

## The bonus from the stored penalty (#1724)

The yearly refresh writes `te_climate_bonus_applied` from the stored penalty instead of evaluating `te_climate_bonus`.

| Check | Expect | If it fails |
|---|---|---|
| **A mild-winter state.** Madeira, or another state whose penalty is negative, a year in. | The tile's Comfort row and the attraction breakdown show "Local Climate" as a bonus, the same size as before this change. | No bonus where there was one: read `var:te_climate_bonus_applied` and `var:te_climate_penalty_applied` on the state; the first should be the second times −1. |

## Relief toward the best climate (2026-12-03)

Relief closes each term's gap to its best, not to 0: winter's toward a mild winter's +7.2%, sunshine's toward a bright
one's +2.8% (now capped at 5.2 h), so no technology lowers comfort and every state reads +10% with every carrier
(spec § 14). It supersedes the figures above where they differ: Hawaii now about +8%, Cape Colony +7%, Colorado's sun
+2.8%, and the Map Room's comfort scale ends at −10.

| Check | Expect | If it fails |
|---|---|---|
| Comfort hover | The last sentence reads "the best climate … draws +10%", the figure in green | A raw `[...]` or 0: `te_climate_comfort_best` not read at state scope |
| Winter hover | "the gap between that and a mild winter's +7.2%"; Sunshine's "a bright winter's +2.8%" | `te_climate_winter_draw_max`, `te_climate_sun_draw_max` |
| London | With Water-tube Boiler, London's Comfort turns green, about +1%, at the next yearly refresh; about +3% by era 10's technologies | The `subtract` block in `te_climate_winter_term` |
| A good climate keeps its draw | Guadalajara (Jalisco) reads about +10% at every era, never less as technologies arrive | The relief multiplying the draw again |
| Relief descriptions | Winter Relief's and Winter Sun Relief's descriptions say they move the state toward a mild or bright winter's draw | |

## Unified Local Climate: the climate traits trimmed (2026-12-09)

Plan `docs/superpowers/plans/2026-12-09-unified-local-climate.md` D7. Local Climate now carries the climate that
vanilla's nine climate traits counted (Northern Canadian and Siberian Terrain, seven deserts), and an `INJECT` in
`common/state_traits/te_climate_trait_injections.txt` trims each trait to a landform residue. That an `INJECT`'s
`modifier` block sums with vanilla's on a **state trait** hasn't been read; these two tooltips read it. No
`TE_SELF_CHECK` stands in: every field the traits touch has other carriers in the same state (laws, buildings, Local
Climate itself), so no figure isolates a trait's line.

| Check | Expect | If it fails |
|---|---|---|
| **Nunavut's trait tooltip** (Northern Canadian Terrain, the state panel's traits) | −10% construction, −10% infrastructure and −5% farms. **No** migration-pull line and no "0%" line | "+0%" migration pull, or vanilla's −20%/−50% lines beside the injected ones: state traits don't sum. REPLACE the nine traits, restating vanilla's block with the residue (the brief's fallback), and record the read in `scripting_best_practices.md` § "CONFIRMED: an `INJECT:` block sums" |
| **Tarapacá's trait tooltip** (Atacama Desert; Antofagasta's reads the same) | Only +15% sulfur mines and the mod's +20% lithium mines: the four −10% climate lines net to nothing | As above. Lithium missing as well: the mining INJECT itself isn't read |
| **Alaska** | Siberian Terrain reads −10% construction and −10% infrastructure; the tile's Building row about −9% and Farming about −15% in 1836, its Comfort about −40% | Building and Farming None and Comfort near −10%: the record still reads Sitka's mild coast (`local_climate_generated.txt` not regenerated) |

## Unified Local Climate: Harshness and Climate Dislocation (2026-12-09)

Plan `docs/superpowers/plans/2026-12-09-unified-local-climate.md`. Harshness is three state modifiers beside Comfort (`docs/systems/mod_systems/local_climate.md` § Harshness, § Extreme Heat). Climate Dislocation is a country modifier on the Global Warming entry (`global_warming.md` § Climate Dislocation). The figures are the calibration's, for a country holding every carrier up to the era, so a real 1836 country can read a little higher.

| Check | Expect | If it fails |
|---|---|---|
| **The tile's three rows**, a month into a new game | Yakutsk: Building −15%, Farming −25%, no Extreme heat row. Arizona (Tucson): Building −10%, Farming −15%. London: Building None, Farming None. Comfort's rows unchanged | No rows at all: `te_climate_harshness_shown` (the monthly pass hasn't run). A raw key: the row loc |
| **Breakdowns name "Local Climate"** | Yakutsk's construction and infrastructure breakdowns list Local Climate −15%, and a farm's throughput breakdown Local Climate −25%. None of the three shows among the state panel's modifier rows | The line missing: the gate (0.5) or the multiplier variable. A row in the state panel: the `TimedModifier.GetName` filters in `states_panel.gui` |
| **Extreme heat after a jump**: `te_debug_gw.1` option c (warming to 2 °C), then wait a month | Delhi's tile shows an Extreme heat row of about +7% mortality and Farming about −17%; its mortality breakdown names Extreme Heat. London still shows no heat row | No row after a month: the monthly pass's drift trigger (`te_climate_warming_drift`). The row in 1836: the 1836 baseline (`te_climate_heat_index_1836`) |
| **The Dislocation cell**, right after option c | The Climate tab's overview has a Climate Dislocation cell under the first row: "2.00 °C gap" and "−30.0% farms". Its hover says the climate is 2.00 °C warmer than the country is adapted to, gives 0.00 °C adapted, 2.00 °C felt and a 5% rate, says adopting Climate Adaptation would double it, and lists the modifier's lines at ×2.00. Within a few days a building's throughput breakdown lists Climate Dislocation −8% | "Adapted": the variable was never seeded or the scale's rule gate. No breakdown line: the entry's `scaling_modifiers_while_active` |
| **Option o** (Adapt Now) after c | `debug.log` has `GW_DISLOCATION: … felt=2.00 adapted=0.00 rate=0.05 scale=2.00`; the cell then reads Adapted | The line missing: the option's effect |
| **Climate Adaptation** | Its tooltip names a 10% rate against 5% and lists −25% drought, heatwave and flood impact, with no mortality or standard of living line. Adopted, the cell's hover gives a 10% rate and says it is in force | A raw `[...]`: `gw_dislocation_rate_with_adaptation` |
| **A termination shock's tail** (a game where aerosol injection ends, or c then o then a drop with the console) | The cell shows the gap and shrinks about 5% of it a year (10% under Climate Adaptation): read it a year apart. The states' Extreme heat rows follow the jump within a month | The gap frozen: the yearly step. The rows a year late: the monthly pass |
| **The rule off, then on**, mid-game at 1 °C or more | Off: within days Climate Dislocation leaves every breakdown, and within a month the Extreme heat rows go and Farming falls back to its cold and dry part. Back on, a month or two later: no breakdown lists Climate Dislocation, and option o's `GW_DISLOCATION` line reads adapted=0.00 (the entry itself reopens only at 0.1 °C) | Dislocation listed after switching back on, or adapted above 0: the snap in `global_warming_events_on_action`'s rule-off branch |
| **An older save** (from before 2026-12-09) at 1 °C or more | Within a month no state lists Tropical Warming or High-Latitude Warming, every state shows the three tile rows, and the cell reads Adapted (no shock) | A band still listed: the strip at the head of `te_update_local_climate_modifier` |
