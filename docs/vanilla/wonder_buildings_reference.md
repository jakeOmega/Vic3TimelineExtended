# Wonder Buildings — Reference & Design

## Reference: The Space Elevator Pattern

All wonder buildings follow the two-building construction pattern established by the Space Elevator:

1. **Construction Site Building** (`building_X_construction_site`)
   - `buildable = yes`, `expandable = no`, single-level
   - `building_group = bg_government` (government-funded, no private investment)
   - Uses `required_construction = construction_cost_medium` (vanilla = 400 construction points, so it goes up fast via normal construction queue)
   - PM group with 3–4 PMs at different speeds: paused / slow / medium / fast
   - Construction PMs consume enormous quantities of goods and employ large workforces
   - Each month, `on_monthly_pulse_state` runs a scripted effect that increments a progress variable based on `(occupancy / 12) × speed_multiplier`
   - At progress ≥ 1.0: removes site, creates/upgrades the completed building
   - A `building_total_X_progress` modifier type is used for the visual progress display

2. **Completed Wonder Building** (`building_X`)
   - `buildable = no`, `expandable = no`
   - `building_group = bg_private_infrastructure` or `bg_exotic`
   - `ownership_type = self`
   - Created exclusively by the scripted effect (never by the player directly)
   - Can be upgraded by rebuilding the construction site (up to some max level)
   - Produces extraordinary quantities of a key good and/or provides powerful modifiers

### Key Design Constants (from Space Elevator)

| Parameter | Space Elevator Value | Notes |
|---|---|---|
| Construction PM speeds | 0.25× / 0.5× / 1× | = ~4 yr / ~2 yr / ~1 yr at full occupancy |
| Max level | 20 | Via repeated construction site rebuilds |
| Employment (construction) | 100,000 (50k eng + 50k acad) | Massive mobilization |
| Employment (operational) | 10,000/level (5k eng + 5k acad) | Still substantial |
| Construction cost (fast) | ~£290M/month goods input | Ruins your economy if you're not ready |
| Operational profit | ~£179M/level/month | Enormous payoff — the whole point |
| Key produced good | launch_capacity (1M/level @ £200) | Creates downstream demand chain |

### Goods Prices Reference (mod)

| Good | Price | Good | Price |
|---|---|---|---|
| electricity | £30 | electronic_components | £80 |
| steel | £50 | telephones | £70 |
| radios | £80 | advanced_materials | £4,000 |
| launch_capacity | £200 | digital_access | £60 |
| consumer_appliances | £60 | robotics | £120 |
| fertilizer (chemicals) | £30 | engines | £60 |
| glass (plastics) | £40 | tools | £40 |
| explosives | £50 | oil | £40 |
| automobiles | £100 | digital_assets (software) | £80 |
| lead (cond. metals) | £50 | iron (struct. metals) | £40 |
| tech_metals | £80 | coal (energy minerals) | £30 |

---

## Wonder 1: Solar Collector Array

**Fantasy:** The ultimate clean energy source. Massive orbital solar collectors beam power down to receivers on the ground, producing electricity so cheap it approaches free.

### Technology
- **Unlocked by:** `space_based_solar_power` (era 12, prereq: `quantum_communications`)
- **Current state of this tech:** Previously unlocked an orphan `pm_base_building_space_power` PM (never wired into a building). The PM has been removed; the wonder is the sole consumer of this tech.

### Building Design

**Construction Site: `building_solar_collector_construction_site`**
- `building_group = bg_government`
- `unlocking_technologies = { space_based_solar_power }`
- **Location:** Any state, unrestricted, since the receivers are the new building.
- **Max level:** 10 (each level = one more collector array in orbit)

| Speed | Duration | Key Inputs/month | Employment |
|---|---|---|---|
| Paused | — | 5 advanced_materials (maintenance) | 25k eng + 25k acad |
| Slow | ~4yr | 500 advanced_materials, 40,000 launch_capacity, 5,000 electronic_components, 2,000 steel | 25k eng + 25k acad |
| Medium | ~2yr | 1,000 advanced_materials, 80,000 launch_capacity, 10,000 electronic_components, 4,000 steel | 25k eng + 25k acad |
| Fast | ~1yr | 2,000 advanced_materials, 160,000 launch_capacity, 20,000 electronic_components, 8,000 steel | 25k eng + 25k acad |

**Rationale for inputs:** Orbital solar collectors are physically simpler than a space elevator (no tether) but still require massive amounts of launch_capacity to get the collector panels to orbit, plus advanced_materials for the panels and electronic_components for the power transmission system.

### Hub + Receivers Architecture

Electricity is a local good in Victoria 3 — it cannot be produced in one place and consumed in another. The Solar Collector Array uses a **three-building system:**

1. **Construction Site** (`building_solar_collector_construction_site`) — builds and launches orbital collector arrays
2. **Completed Hub** (`building_solar_collector`) — represents the orbital infrastructure. Produces no electricity itself. Each level allows 10 additional receivers to be built.
3. **Receiver** (`building_solar_receiver`) — cheap, buildable ground stations that convert beamed power into electricity. Each produces 200,000 electricity per level.

**Completed Hub: `building_solar_collector`**
- `building_group = bg_government` (infrastructure project, not a commercial enterprise)
- **Does not produce electricity.** Instead, each level enables 10 `building_solar_receiver` buildings.
- Consumes maintenance goods to keep the orbital arrays operational.

| Per Level | Input | Output |
|---|---|---|
| advanced_materials | 200 (£800k) | — |
| electronic_components | 500 (£40k) | — |
| launch_capacity | 2,000 (£400k) | — |
| steel | 200 (£10k) | — |
| digital_access | 500 (£30k) | — |
| Employment | 2,000 eng + 2,000 acad | — |
| **Total input** | ~£1.28M/level | (pure maintenance cost) |

**Receiver: `building_solar_receiver`**
- `building_group = bg_private_infrastructure` (commercial electricity production)
- `buildable = yes`, `expandable = yes`
- `required_construction = construction_cost_medium` (cheap to build, like the construction site)
- **Possible condition:** State must have enough solar collector capacity (hub level × 10 ≥ total receivers)

| Per Level | Input | Output |
|---|---|---|
| electronic_components | 20 (£1.6k) | — |
| steel | 10 (£500) | — |
| **electricity** | — | **200,000 (£6M)** |
| Employment | 500 eng + 500 machinists | — |
| **Total input** | ~£2.1k | — |
| **Total output** | £6M | — |
| **Profit** | ~£6M/level | — |

At 10 hub levels with 100 receivers total: 20,000,000 electricity output across all states with receivers. The low maintenance input means electricity approaches near-free once the orbital collectors are in place.

### Interaction with Existing Space Power PM
The legacy `pm_base_building_space_power` PM has been removed. The solar collector wonder is the sole consumer of `space_based_solar_power`; players who research that tech build the wonder instead of switching a PM. The old PM was orphaned (defined but never attached to renewable power plants) and absurdly profitable, so removing it is a net cleanup.

---

## Wonder 2: Orbital Battlestation

**Fantasy:** A weapons platform in orbit that provides military dominance to whoever controls it. "The high ground" made literal.

### Technology
- **Unlocked by:** `orbital_weapon_platforms` (era 12, prereqs: `space_militarization` + `asteroid_mining`)
- **Current state of this tech:** Provides +0.5 nuke attack/defense, +200 barracks max. No buildings currently tied to it.

### Building Design

**Construction Site: `building_orbital_battlestation_construction_site`**
- `building_group = bg_government`
- `unlocking_technologies = { orbital_weapon_platforms }`
- **Location:** Unrestricted.
- **Max level:** 5 TOTAL (not per state, global limit)

| Speed | Duration | Key Inputs/month | Employment |
|---|---|---|---|
| Paused | — | 5 advanced_materials | 20k eng + 20k officers + 10k acad |
| Slow | ~4yr | 3,000 advanced_materials, 30,000 launch_capacity, 3,000 electronic_components, 5,000 steel, 2,000 explosives | 20k eng + 20k officers + 10k acad |
| Medium | ~2yr | 6,000 advanced_materials, 60,000 launch_capacity, 6,000 electronic_components, 10,000 steel, 4,000 explosives | 20k eng + 20k officers + 10k acad |
| Fast | ~1yr | 12,000 advanced_materials, 120,000 launch_capacity, 12,000 electronic_components, 20,000 steel, 8,000 explosives | 20k eng + 20k officers + 10k acad |

**Rationale:** Military orbital platforms are heavy, armored, and weapon-laden. They need explosives for ordnance, more steel for armor, and lots of launch_capacity. Officers are part of the construction workforce (military oversight).

**Completed: `building_orbital_battlestation`**
- `building_group = bg_military`

| Per Level | Input | Output / Effect |
|---|---|---|
| advanced_materials | 300 (£1.2M) | — |
| electronic_components | 500 (£40k) | — |
| launch_capacity | 5,000 (£1M) | — |
| explosives | 500 (£25k) | — |
| steel | 300 (£15k) | — |
| Employment | 2,000 eng + 3,000 officers + 1,000 acad | — |
| **Total input** | ~£2.28M/level | — |
| **Country modifiers (per level):** | | |
| `unit_offense_mult` | +0.05 per level | — |
| `unit_defense_mult` | +0.05 per level | — |
| `unit_morale_recovery_mult` | +0.05 per level | — |
| `state_nuclear_weapon_defense_chance_add` (state-masked; the country block applies it to every state) | +0.10 per level | — |
| `unit_blockade_mult` | +0.10 per level | — |
| `unit_morale_damage_mult` | +0.05 per level | — |

At 5 levels: +25% offense, +25% defense, +25% morale recovery, +50% nuke defense, +50% blockade efficiency, +25% morale damage. This is a **massive** military bonus that costs roughly £11.4M/month in goods to maintain. The country modifiers should be applied via the wonder building's PM `country_modifier` block, not via `add_modifier`.

**Design notes:**
- This does NOT produce a tradeable good (unlike the space elevator/solar collector). It provides country-wide military buffs.
- The modifiers in the `orbital_weapon_platforms` tech should be **reduced** since the battlestation building now provides the main military payoff (the tech modifier was a placeholder).
- Very expensive to build AND maintain → balanced against enormous military benefit.
- At max level (5), the +25% offense/defense makes your armies dramatically stronger. This is comparable to having a full-tier technology advantage in weapons tech.

---

## Wonder 3: Antimatter Containment Facility

**Fantasy:** Antimatter is the densest energy storage medium physically possible. A single gram has the energy of 21.5 kilotons of TNT. A containment facility for industrial-scale antimatter production enables revolutionary propulsion, weapons, and energy applications.

### Technology
- **Unlocked by:** `antimatter_production` (era 12, prereqs: `fusion_power` + `quantum_communications`)
- **Current state of this tech:** Provides +0.25 aerospace throughput, +60 naval base max, +100% formation movement speed. No buildings tied to it.

### Brainstorming — What Does Antimatter Do Mechanically?

Antimatter is useful for three things:
1. **Propulsion** — antimatter rockets make interplanetary travel trivial. This means faster military formation movement, better convoys, enhanced naval projection.
2. **Weapons** — antimatter warheads are even more devastating than nuclear weapons. This provides nuke attack bonuses and conventional military throughput.
3. **Energy** — antimatter annihilation is the most efficient energy conversion process possible. But fusion already fills the "cheap power" niche, and the solar collector does too.

**Recommendation:** Focus on **military and logistical applications**. Antimatter as a good (like launch_capacity) that feeds military buildings and formations.

### No New Good
Antimatter will NOT be a tradeable good (new goods are computationally expensive). Instead, the antimatter facility follows a similar pattern to the Solar Collector Array: each level enables a number of downstream buildings or provides scaling country modifiers for military applications.

### Building Design

**Construction Site: `building_antimatter_facility_construction_site`**
- `building_group = bg_government`
- `unlocking_technologies = { antimatter_production }`
- **Location:** Any state with electricity level ≥ 10 (antimatter production requires enormous power)
- **Max level:** 10

| Speed | Duration | Key Inputs/month | Employment |
|---|---|---|---|
| Paused | — | 5 advanced_materials | 25k eng + 25k acad |
| Slow | ~4yr | 5,000 advanced_materials, 10,000 electronic_components, 50,000 electricity, 5,000 steel | 25k eng + 25k acad |
| Medium | ~2yr | 10,000 / 20,000 / 100,000 / 10,000 (2×) | 25k eng + 25k acad |
| Fast | ~1yr | 20,000 / 40,000 / 200,000 / 20,000 (4×) | 25k eng + 25k acad |

**Rationale:** Antimatter production is fundamentally an energy-conversion process — you smash particles together at enormous energy cost to produce tiny amounts of antimatter. Hence the huge electricity input.

**Completed: `building_antimatter_facility`**
- `building_group = bg_exotic` (or new `bg_advanced_military`)
- `ownership = self`

| Per Level | Input | Output |
|---|---|---|
| electricity | 50,000 (£1.5M) | — |
| advanced_materials | 200 (£800k) | — |
| electronic_components | 500 (£40k) | — |
| steel | 200 (£10k) | — |
| **antimatter** | — | **500 (£250k)** |
| Employment | 3,000 eng + 3,000 acad | — |
| **Total input** | ~£2.35M | — |
| **Total output** | £250k | — |

**Wait, this loses money!** Yes — deliberately. Antimatter production is **staggeringly** energy-intensive and inherently unprofitable. You produce antimatter because you need it for military applications and interstellar travel, not because it makes money. This mirrors how real militaries spend vast sums producing materials with no direct commercial value.

**But the game needs the building to not bankrupt itself.** The building should either:
- (A) Be `ownership = self` government-funded (like a government building) with subsidies built in, OR
- (B) Also produce a commercial byproduct (advanced_materials from the supercollider waste, research speed bonus) that offsets costs, OR
- (C) Have country_modifier bonuses baked in (like the battlestation) that justify the expense

**Recommendation: Approach C** — The antimatter facility provides country-wide military modifiers (formation speed, naval projection, weapons potency) that justify its operating cost, AND produces the `antimatter` good consumed by military PMs and the interstellar ship.

**Revised outputs:**

| Per Level | Input | Output / Effect |
|---|---|---|
| electricity | 50,000 (£1.5M) | — |
| advanced_materials | 200 (£800k) | — |
| electronic_components | 300 (£24k) | — |
| **antimatter** | — | **500 (£250k)** |
| Country modifiers: | | |
| `military_formation_movement_speed_mult` | +0.10 per level | — |
| `country_convoys_capacity_mult` | +0.05 per level | — |
| Employment | 3,000 eng + 3,000 acad | — |
| **Net operating cost** | ~£2.07M/level | (offset by military value + antimatter for downstream uses) |

The `antimatter_production` tech modifiers remain unchanged — these techs are deliberately chosen as wonder hooks because they are currently underpowered for endgame. The building adds on top of the tech bonuses.

### Downstream Uses of Antimatter
- **Military buildings (future):** Each facility level could enable downstream military installations (like the solar receiver pattern) providing combat bonuses.
- **Interstellar Colony Ship (Wonder 5):** Requires antimatter facility at a minimum level as a build prerequisite.
- **Potential new combat unit type:** Antimatter strike craft.

---

## Wonder 4: Mind Upload Nexus

> **As built (2026-10-19):** the design below predates the build. Under the Demographics rule's Full setting the Nexus hosts uploaded minds (1,000,000 a level, country-wide) and its goods and research follow how full it is; outside Full it produces as its production method says. `docs/systems/mod_systems/demographics.md` § Demographics, Uploaded minds.

**Fantasy:** True digital immortality. Consciousness can be copied and uploaded to digital substrate, granting a form of immortality. The societal implications are staggering.

### Technology
- **Unlocked by:** `mind_backups` (era 12, prereqs: `biological_immortality` + `neural_lace`)
- **Current state of this tech:** Provides +10 economy_of_scale cap, +50 max weekly construction progress, -5% mortality, +10000 character health.
- **Note:** User mentioned "mind_uploading" but the mod has `mind_backups`. We'll use `mind_backups` as the prerequisite.

### What Does Mind Uploading Do Mechanically?

This is the most philosophically interesting wonder. Possible mechanical effects:
1. **Effective immortality** → massive reduction in mortality, character health
2. **Knowledge preservation** → tech research speed, innovation
3. **Population dynamics** → uploaded minds don't die but do they reproduce? Do they count as pops?
4. **Labour force transformation** → uploaded minds can work virtually (digital services, software, research)
5. **Societal upheaval** → massive radicals from those who oppose it, loyalists from those who embrace it
6. **IG reactions** — devout HATE this (it's blasphemy), intelligentsia LOVE it, trade unions fear job displacement

Since we can't actually create digital pops or fundamentally change the pop system, the mechanical translation should focus on:
- **Research and innovation boost** (uploaded minds contribute to intellectual output)
- **Mortality reduction** (biological backups available)
- **Service/software throughput** (digital labor)
- **Massive IG polarization** (this is the most socially disruptive technology imaginable)

### Building Design

**Construction Site: `building_mind_upload_nexus_construction_site`**
- `building_group = bg_government`
- `unlocking_technologies = { mind_backups }`
- **Location:** Any state with a university at level ≥ 5 (intellectual infrastructure requirement)
- **Max level:** 5 (each nexus is a continent-scale data center for human consciousness)

| Speed | Duration | Key Inputs/month | Employment |
|---|---|---|---|
| Paused | — | 5 advanced_materials | 30k eng + 30k acad |
| Slow | ~4yr | 3,000 advanced_materials, 10,000 electronic_components, 5,000 digital_access, 20,000 electricity | 30k eng + 30k acad |
| Medium | ~2yr | 2× slow | 30k eng + 30k acad |
| Fast | ~1yr | 4× slow | 30k eng + 30k acad |

**Completed: `building_mind_upload_nexus`**
- `building_group = bg_private_infrastructure`
- `ownership = self`

| Per Level | Input | Output / Effect |
|---|---|---|
| electricity | 30,000 (£900k) | — |
| electronic_components | 1,000 (£80k) | — |
| digital_access | 2,000 (£120k) | — |
| advanced_materials | 100 (£400k) | — |
| **digital_assets (software)** | — | **5,000 (£400k)** |
| **services** | — | **5,000 (£200k)** |
| Country modifiers: | | |
| `country_tech_research_speed_mult` | +0.05 per level | — |
| `country_weekly_innovation_mult` | +0.10 per level | — |
| `state_mortality_mult` | -0.02 per level | — |
| `character_health_add` | +500 per level | — |
| Employment | 3,000 eng + 5,000 acad + 2,000 clerks | — |
| **Net operating cost** | ~£900k/level (offset by digital_assets + services output) | — |

At 5 levels: +25% tech speed, +50% innovation, -10% mortality, +2500 character health. The research/innovation boost is the primary reason to build this. The mortality reduction stacks with `biological_immortality` tech (-20%) for a total of -30% mortality.

**Design notes:**
- The output goods (software, services) keep it from being a pure money sink.
- The big output is intellectual: tech speed + innovation. This accelerates the endgame tech race.
- Character health bonus means rulers and generals effectively cannot die of natural causes.
- The `mind_backups` tech modifiers should be reduced since the building provides the main effects.
- Consider an event chain: "First Uploaded Mind" one-time event when the first nexus completes. Massive IG reactions.

**Design revision:** Focus on massive services and software output representing the digital labor of uploaded minds. Drop mortality reduction (would stack below 0% with existing techs), innovation (cheap by endgame), and character health (already covered by `mind_backups` tech). Keep the tech research speed buff as the sole country modifier; the main value of this wonder is the enormous goods output.

## Wonder 5: Nanofabrication Center

*Added after this document's four designs; described here as built (`common/buildings/extra_buildings.txt`, `pm_nanofabrication_center` in `common/production_methods/extra_pms.txt`).*

- **Unlocked by:** `molecular_assemblers` (era 12, prereq: `advanced_nanofabrication`).
- **Construction site:** `building_nanofabrication_center_construction_site`, four speed PMs (paused / slow / medium / fast) like the others. Max level 10.
- **Completed: `building_nanofabrication_center`** (`bg_private_infrastructure`, `ownership_type = self`). Per level at full employment: consumes electricity, launch capacity, digital assets, electronic components and steel, and produces 2,500 `advanced_materials`; country modifier `country_space_race_risk_mult` −1%. Employs 3,000 engineers and 3,000 academics per level.

## Wonder 6: Consciousness Network

*Added after this document's four designs; described here as built (`common/buildings/extra_buildings.txt`, `pm_consciousness_network*` in `common/production_methods/extra_pms.txt`).*

- **Unlocked by:** `telepathic_communities` (era 12, prereqs: `neural_lace` + `mental_health_awareness`).
- **Construction site:** `building_consciousness_network_construction_site`, four speed PMs. Max level 10.
- **Completed: `building_consciousness_network`** (`bg_government`, `ownership_type = no_ownership`). It produces no goods. The base PM consumes digital access, digital assets, electronic components, electricity and advanced materials, and grants state infrastructure, tax capacity, institution impact and education access, plus country bureaucracy, economy-of-scale cap and innovation cap.
- **Mode group (`pmg_consciousness_network_mode`):** *Open* (SoL, loyalists from movements, research speed, innovation, prestige, influence) is disallowed under secret police, a single-party state, autocracy, mandatory augmentation or intrusive surveillance; *Social Control* (authority, government IG approval and attraction, less turmoil and fewer radicals, monthly loyalists) is unlocked by those same laws.

## FAQ

1. **Should wonders be limited to one per country?** No. The cost is the limiting factor, not a hard cap. Only the Ark should be unique (one per world, first to complete wins). (No Ark was built. The seven megaprojects have no per-country cap: the site's level check is per state.)

   **What `unique = yes` means.** One level of the building in the whole world, never built by private investors. That is the engine's own definition (vanilla `_buildings.info`, mirrored in Modding-Digests `documentation/types/buildings.md`). So the 36 real-world wonders in `common/buildings/08_zz_te_wonders.txt`, including the build-anywhere ones (Peace Palace, Palais des Nations, LHC, ISS, ITER, Svalbard, LIGO), are one in the world, first to finish wins. Their `te_wonder_not_elsewhere` guard only takes one that stands off every other country's list. `building_unique_per_owner_potential` is the limit of the non-unique UN and power-bloc headquarters alone. A 2026-10-02 review misread it and called the palaces "one per owner".

2. **Should wonders have maintenance concepts?** No. Goods consumption in the operational PM IS the maintenance.

3. **Should there be events tied to each wonder?** Would add flavor but not strictly necessary. Can be added later.

4. **AI behavior:** The AI needs to know when to build these. High `ai_value` on the PM modifier types and appropriate `ai_weight` on the tech. The pricetag means only Great Powers will realistically build them.

5. **Antimatter as a good vs. just modifiers:** No new good — too computationally expensive. Use hub+downstream or pure modifier pattern instead.

6. **Tech rebalancing scope:** No rebalancing planned. The selected techs are deliberately underpowered and the wonders add on top.