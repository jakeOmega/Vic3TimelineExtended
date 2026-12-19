# Nuclear Missile Fields — Design

System improvement proposals, Nuclear weapons item 2. Form ruled by the owner on 2026-12-18: **a hidden state variable, not a building.** A field is shown on the state's Overview only to its owner or to a country with enough intelligence on it; its upkeep rises with remoteness; the AI places fields by script. Fields stay separate from the Space Program's launch site (owner, 2026-12-18).

Read first: `docs/systems/mod_systems/nuclear.md` (Delivery and survivability, Delivery projects, Salvos) and `2026-11-20-nuclear-delivery-and-survivability-design.md` (§3 survivability, §4.2 ICBMs, §5 what each side sees).

## 1. Why

Today the ICBM leg is one country-wide switch (`nd_icbms_fielded`). Where the missiles stand changes nothing: a Forces salvo aims at any military building, a silo accident happens in a random state, and a rival's Deployment dispute has nothing to point at. A field gives placement four consequences (proposals doc): where counterforce lands, where silo accidents happen, warning time near a rival, and what a neighbour can demand you stand down.

## 2. The field

- **State variable** `nd_mf_levels` on an incorporated state of the country (1 to `nd_mf_max_levels`, 5). Each level holds `nd_mf_capacity_per_level` (10) missiles. A country's capacity is the sum over its ready levels (`nd_mf_capacity`, refreshed weekly in `nd_weekly_update` into the country variable `nd_mf_cap`).
- **Building a level** needs the ICBM leg fielded (`nd_fields_icbms`). It costs a one-off `nd_mf_level_cost` (0.5% of GDP × the state's remoteness factor, from the treasury) and is ready after `nd_mf_build_weeks_total` (52) weeks: until then it is `nd_mf_building` on the state (weeks left in `nd_mf_build_weeks`), counted by nothing but the AI's order book. **Dismantling** a level is free and immediate.
- **Upkeep**: `nd_upkeep_units_fields`, a new part of the nuclear upkeep (`nd_upkeep_units_fixed`), per level `nd_mf_units_per_level` (1 unit, about 0.05% of GDP a year) × the state's **remoteness factor**: 1, +0.5 outside the capital's strategic region, +0.5 in a state of under 500,000 people (no workforce to staff it). So a remote empty state, the best place to soak a strike, costs twice a populous heartland one. The cap `nd_upkeep_units_cap` rises by the most fields can cost (a stated ceiling of 25 levels × 2).
- **Lost with the state.** A state that changes owner loses its field (the new owner's weekly check removes `nd_mf_levels` from any state whose `nd_mf_owner` is not its owner). A revolution's winner keeps its states, and so its fields.
- **Seeding.** A country that fields ICBMs when this ships gets fields placed once by the AI's rule (§4) for capacity to cover its stockpile, ready at once (`nd_mf_seeded` global flag). A player's country instead gets the same number as free levels to place (`nd_mf_free_levels`, owner 2026-12-19), as it does when its ICBM project fields the leg.

## 3. What fields change

- **The ICBM force** (`nd_icbm_force`'s +0.5 attack success and +0.5 counterforce ratio, the ICBM factor 0.70 in the exposed share) scales with **cover**, `nd_mf_cover` = min(1, capacity ÷ stockpile): a force half in silos gets half the benefit; the exposed share's ICBM factor becomes 1 − 0.30 × cover. Global reach and the fast launch authorities (Launch on Warning, Automatic Retaliation) need at least one ready level. *Owner call A (§8).*
- **Counterforce.** A Forces warhead aims first at states with a field the attacker can see (§5), then as today. *Owner call B: what a hit on a field does.*
- **Silo accidents** (`nuclear_incident.30`, kind 2) happen in a state with a field, weighted by its levels, instead of a random state; with no field, no silo accident.
- **Warning time.** Unchanged: fields stand only on our own soil, and Nuclear Basing already covers weapons on a host's.
- **The Deployment dispute** (code 7) gains a clause: the target stands down every field in a state bordering the issuer (`nd_mf_stand_down_near`), barred for ten years like the rest of the code.

## 4. AI placement

Weekly, in `nd_mf_weekly` (first in `nd_weekly_update`), for an AI country fielding ICBMs and not in default: if ready-plus-building capacity is short of its stockpile (`nd_mf_ai_capacity_wanted`, at least 10) and fewer than two levels are on order, it builds one level in the best state; if capacity exceeds the stockpile by two levels or more, it dismantles one level from the worst. Score (`nd_mf_ai_site_score`): + a sparse population (soaks a strike), + inside the capital's strategic region (cheap), − bordering a rival or a crisis opponent (dispute bait), − a state already at the level cap. Not in default. Logged `TE_NUCLEAR: type=ai_field`.

## 5. Who sees a field

The owner always. Another country sees a state's field once its covert network in the owner reports at tier 1 (`iw_net_intel_tier >= 1`, covert slice 7's network intelligence). Everyone else, the world's view, sees nothing: the true count, capacity and cover never show for another country (`TRUE_VARS`), in a figure, a hover or a chart, per the delivery spec's rule. An attacker's Forces picker reads the same test, so a field the attacker can't see draws no aim. This is where "Intelligence on arsenals" (Later) will plug in: satellites could also reveal fields.

## 6. What the player sees

- A **Missile Field** tile on the state's Overview (`te_state_tiles`, left column), shown to the owner while it fields ICBMs or the state has a field, and to an entitled viewer while the state has one: levels ready and building, capacity, upkeep and its remoteness factor (hover), and for the owner Build Level and Dismantle Level buttons (`nd_mf_build_sgui`, `nd_mf_dismantle_sgui`, the state as root).
- **Forces** (nuclear panel): a Missile Fields row, capacity against the stockpile, the cover and what it scales, and the levels on order in the hover (phase 1 lists no states; a list by state is a later addition).
- Concept `concept_missile_field`, How Nuclear Weapons Work, the player guide's Delivery section.

## 7. Phases

1. The field, building and dismantling, upkeep, the tile, the Forces row, cover's scaling, seeding, AI placement, losing a state's field.
2. Counterforce aiming and the hit rule (call B), silo accidents, the Deployment clause, visibility to networks.

## 8. Owner calls

- **A. What scales with cover.** Recommended: attack success, the counterforce ratio and the exposed-share factor scale with cover; reach and the fast authorities need one ready level.
- **B. A Forces hit on a field.** RULED (owner, 2026-12-19, decision card): the recommended rule. Recommended: it damages the field (`nd_mf_damaged`, a year: half its capacity), and only the warheads that no longer fit in the country's remaining capacity are destroyed, counted into the salvo's destroyed figure in place of the abstract K × landed for that warhead; a Forces warhead elsewhere keeps today's abstract rule. The alternative is to keep today's abstract count and let the hit only damage the field.
- **C. Figures.** 10 missiles a level, 5 levels a state, a year to build, 1 upkeep unit a level, remoteness +0.5 outside the capital's region and +0.5 under 500,000 people.
- **D. The visibility bar.** Recommended: a covert network at tier 1 (strength 50, about two years of one operation).
