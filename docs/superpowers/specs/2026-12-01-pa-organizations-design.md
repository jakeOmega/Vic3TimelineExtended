# Private Actors: organizations that represent political movements, with a militancy ladder

**Status:** design, 2026-12-01; slices A1a to A2b built on 2026-12-01 and 2026-12-02, B1 (§ 18 B, all but the violence against civilians and the cultural majority's organization, which are B2) on 2026-12-03, C (§ 18 C, all but the first task's count on the fixtures, which needs the game: play-test item 554) the same day, B2 (the rest of § 18 B, with C's D6) the same day again, D (§ 18 D, the Reform league) on 2026-12-09, and E (§ 18 E, the pan-religious organization) the same day, `docs/systems/mod_systems/private_actors.md` § Organizations saying what was built. The owner approved the approach (archetypes with staged kits, built in the order of § 18) on 2026-12-01 and settled what organizations themselves may do the same evening (§ 13.3); the coordinator's other decisions are written up in §§ 6 to 18 and tested against the code and the engine docs there, and § 23 lists every place the code or the engine said otherwise. A fresh agent's builder check asked 47 questions; § 21 answers the designer's. The owner approved the design on 2026-12-01 with four changes, folded in: the base militancy by type and the voice's ideology (§ 8.1), the ruler or heir as a rare target (§ 10.10), the slots for the four largest (§ 14), and a pan-religious type as slice E (§ 7.5); § 26 records every answer. The slices are written at the size the design wants, the load line being gone on 1.15.3 (§ 19).
**Builds on:** the chassis design `docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md` (cited "chassis § N"; its S1 to S4 are merged as #2238, #2241, #2243 and #2244, S4 with its review's four changes, chassis § 7.4's last paragraph) and the system as built, `docs/systems/mod_systems/private_actors.md` (cited "§ <Name>"). This is the chassis's "S5", grown from Organized Labor alone into the content for every movement type.
**Evidence:** the owner's words (`/home/jakef/src/.vic3te-wave/scratch/pa7/owner_words.md`, outside the repository; quoted with their date, and nothing else attributed to the owner); the ideas list another session wrote, which the owner brought as ideas and not requirements (`/home/jakef/src/.vic3te-wave/scratch/pa5/labor_writeup.md`, cited "the ideas list"; § 4.4 says where this departs from it); the movement probes (`docs/testing/movements-probe.md` and its results, the scope probe, and S1's in-game check, play-test items 432 to 444); vanilla 1.15.3's files (`~/src/vic3`, cited by path under `game/`) and the engine dump (`~/src/vic3-engine-docs/1.15.3/docs/`, cited "engine docs").
**Marks:** **owner** = the owner said it or approved it in so many words; **coordinator** = a decision of the coordinator's brief; **mine** = the designer's call, listed in § 24.

## 1. Why

The owner, 2026-12-01, on why movement actors at all: "I think I mostly want them as a counterweight to firms and as an example of the political movement actor type, which we can extend later (the militancy ladder is important to do eventually)", and "I'd rather get to a state with labor and other political actors implemented in a good, fleshed out way sooner, even if it delays labor by itself."

On what a player bargains with:

> a decentralized movement isn't something you can really bargain with in the same way as a single actor. I do think the bargaining is an important part of it, though, so I think we might want to define some associations - a 'representative' of each type of movement (perhaps some movements would lack any - not sure). So, we might have: labor movement <-> unions; minority/nationalist movement <-> nationalist organization (low militancy being something like the Indian National Congress, high being freedom fighters/guerillas/terrorists/insurgents); extremist political (fascist, vanguardist communist, etc.) <-> paramilitaries; and so forth?

On the ladder: "I think the militancy ladder is fairly critical, to be honest - I think it might be better to have that early and flesh out each stage, the more I think about it, as the nature of these organizations changes significantly with militancy." And on the approach, archetypes with staged kits, all designed now and built Union and Vanguard or paramilitary first, the National organization once its key by culture is solved, the Reform league after: "That seems reasonable, I think it is a good plan."

So this document designs **organizations**: the bodies that represent a political movement and that the government bargains with, each of an archetype, each archetype with four stages of militancy and a kit at each stage. The chassis made a movement able to carry a record; this gives that record something to be.

## 2. Approaches considered

- **A. One generic movement actor with a ladder.** Every hosted movement gets the same verbs, scaled by militancy. Cheapest, but a union and a royalist conspiracy would do the same things, and the owner's point that "the nature of these organizations changes significantly with militancy" would be lost across types too.
- **B. A kit per movement type.** 41 vanilla and 4 mod types, each with its own verbs. The most flavor, but most types would be thin: 45 kits written once each, with little in common to tune, test or show the player as one system.
- **C. Archetypes with staged kits** (this design; the owner's approach). Five archetypes (§ 7), each type mapped to one by a rule with listed exceptions; four stages; a kit for each archetype and stage, its numbers held as generated data; a catalog of verbs the kits draw on. One machine, many faces.

## 3. Goals, non-goals, anti-goals

**Goals.**

1. Each hosted movement type is represented by an **organization** of one of five archetypes, or by none, by a rule the generator holds (§ 7).
2. A **militancy ladder** from the first slice: one figure of signed terms, four stages with hysteresis, and a different organization at each stage: its name, verbs, holdings, and what the government can do to it and ask of it (§ 8, § 10).
3. The top of the ladder is trouble of its own, beside vanilla's uprising and never the road into it; where vanilla's uprising comes, the organization joins it and runs no second crisis (§ 9).
4. The Union is the counterweight to the firms' Workforce chain, and the other archetypes meet firms through mechanisms that exist (§ 11).
5. The identity bar holds as rules and as an audit (§ 13).
6. Every slice is its own pull request, mergeable alone, with its scripted-effect estimate on record (§ 18, § 19).

**Non-goals.** The transnational layer (safe havens, diaspora, extradition, proxy funding: § 18, Later). A church archetype (§ 7.3). A rebalance of firms. Any change to vanilla's movements' support, activism, bolster or suppress beyond the modifiers named here. A second strike, revolution or secession of the mod's own.

**Anti-goals.**

- A state action that selects pops by culture or religion, or that expels, interns, strips status or kills by kind of people (§ 13.1).
- A choice whose effect depends on `is_ai` (§ 15).
- A militancy that feeds vanilla's activism as a matter of course. The owner, 2026-12-01, agreeing that the top of the ladder is its own trouble and not the road into the uprising: "Agreed - and depending on the situation, it may not even raise activism."
- A verb the player orders, steers or aims against civilians (§ 13.3).

## 4. What exists, what must not be doubled, and the ideas list

### 4.1 Built and reused

| What | Where | How organizations use it |
|---|---|---|
| The record on a movement, its turn and quarter, dues, the voice's temperament, its group | chassis §§ 7.1 to 7.5; § The Turn, "A movement actor's turn and quarter" | the organization *is* that record (§ 6) |
| The mirror, attach and suspend, the civil war's restore | chassis § 7.4 (S4) | unchanged for type-keyed organizations; identity slots for the culture- and religion-selected types (§ 14) |
| The row, the page, the ledger's movement lines (340 to 359) | § The Tab, "Movements"; § The Window, "Movement actors"; § The Ledger | each slice adds its sections, chips and lines (§ 16) |
| The posture (Favored, Tolerated, Restrained) | § The Tab, "The posture" | read for an organization in § 10.1 |
| Favor and its requests | § Favor | the shared three, converted for an organization, and new requests by stage (§ 10.2) |
| The declared move's frame | § Declared Moves | one new kind with three asks (§ 10.4) |
| Strength, ceilings, upkeep, secrecy, exposure | § Strength; § The Trust, "Secrecy against the state" | four holding keys (§ 6.3); the organization's own exposure chance (§ 10.5) |
| The court case's clock and chance | § The State's Actions, "The suit's chance and pressing the court" | Prosecute is a case kind of its own (§ 10.5) |
| Rivals' pressure, `te_pa_rv_set = { H TO WHY }` | § Rivals | the Union's locals press a firm's company town; a firm's strikebreaking and a paramilitary press the Union's locals (§ 11) |
| The Strike entry's timer and its two helpers | § The Workforce, "Vanilla's Strike entry" | the Union's strike hardens it; Call Off the Strike eases it (§ 11) |
| The firms' movement money | § Politics at Home, "Movement money" | untouched; it still moves a movement's pull, and so its organization's dues |
| The bloodshed blame | `te_pa_bloodshed_blame` (§ The Workforce) | the precedent for the patron's blame (§ 13.3) |
| The anti-terrorism decree | `decree_antiterrorism_campaign`, `common/decrees/extra_decrees.txt` | adds to the organization's exposure chance in its state (§ 10.5); it is not Emergency Measures |

### 4.2 What must not be doubled

- **Vanilla's movement.** Support, activism, agitators, bolster and suppress stay vanilla's. The posture never touches a movement's support; a ban is an action on the organization, not on the movement's pull (§ 10.1). Bolster and suppress cost authority in vanilla and do nothing under Protected Speech (`SUPPRESS_MOVEMENT_NO_SUPPRESSION_POWER`, `game/localization/english/interfaces_l_english.yml`; the Free Speech laws' `country_suppression_attraction_factor`, `game/common/laws/02_free_speech.txt`); the organization's page shows them, read only, and the AI pairs them with its posture (§ 15).
- **The firms' money to movements** (`te_pa_mvmoney_<type>`). An organization's own Rally (§ 10.3) is a modifier on its own movement, paid from its own Funds, capped, and never on the country's `state_pop_support_*` lines the firms' money uses, so the two do not share a channel.
- **The Strike entry.** The Union pushes vanilla's timer and never runs a strike entry of its own.
- **Revolutions and secessions.** An organization joins its movement's civil war and stops acting on its own (§ 9).
- **The Civil Rights entry** (`je_civil_rights`). While it runs, the civil-rights Reform league asks for nothing the entry already settles (§ 10.7).

### 4.3 Engine facts this design rests on

Each is marked as the chassis marks them. "Settles it" names the check where one is unread.

| Fact | Source | Settles it |
|---|---|---|
| A movement holds variables for decades, through a save and a reload; `days =` does not expire one | read in game (chassis § 6) | |
| One movement of a type per country, for a type without a selection trigger | read in game (`create_duplicate_allowed BROKEN`, an ideological type and labor) | |
| A type with `culture_selection_trigger` or `religion_selection_trigger` forms one movement a culture or religion: `movement_cultural_minority` (each non-primary culture with fervor 10), `movement_slave_revolt` (each enslaved culture), `movement_religious_minority` (each non-state religion of 10%), `movement_muslim_nationalist` may select Sunni or Shia, but its creation trigger allows one a country, as `movement_hindu_nationalist`'s does (both only for British India or the Mughals with Pan-Nationalism); `movement_religious_majority` selects the state religion only | vanilla files (`game/common/political_movements/02_cultural_movement.txt`, `05_slave_revolt_movements.txt`, `01_religious_movements.txt`, `04_national_movements.txt`); the owner sees several national movements in one country | slice C's in-game check (§ 18) |
| Activism (`political_movement_radicalism`) radicalizes supporters from 0.5, organizes a civil war from 0.75 (`is_insurrectionary`) and can start one at 1.0; it moves 0.01 a week toward its target | vanilla defines (`MOVEMENT_MONTHLY_RADICALS_THRESHOLD`, `MIN_RADICALISM_FOR_CIVIL_WAR_PROGRESSION`, `MIN_RADICALISM_FOR_CIVIL_WAR_START`, `MOVEMENT_WEEKLY_RADICALISM_CHANGE`) | |
| A movement links to its civil war (`civil_war`), a civil war to its movement (`political_movement`, for a secession as for a revolution) | engine docs; vanilla's `on_secession_start_set_civil_war_variables_effect` reads `random_civil_war = { is_civil_war_type = secession … } political_movement = { … }` | |
| `political_movement_pop_attraction_mult` and `political_movement_radicalism_add` on a movement move its support and activism at a month | read in game (chassis § 6) | |
| Acceptance statuses: violent hostility below 20, cultural erasure below 40, open prejudice below 60, second-rate citizen below 80 | vanilla files (`game/common/acceptance_statuses/`) | |
| A pop's acceptance reads as `pop_acceptance`; a state's for a culture or religion as `state_cultural_acceptance` / `state_religious_acceptance` | engine docs | |
| Killing and radicalizing take a culture, religion, pop type, strata or group, never an acceptance: `kill_population_percent_in_state`, `add_radicals_in_state` and their kin | engine docs | so a selection by standing must iterate pops by `pop_acceptance` and pass the pop's own culture, religion and type (§ 13.3) |
| `move_partial_pop = { state population_ratio }` moves part of a pop (pop scope), to a state of another country too | engine docs; vanilla moves pops abroad with it (`game/events/balkan_wars_events.txt`, `game/events/red_scare_events.txt`) | |
| No mortality or migration modifier is aimed by acceptance: `state_mortality_mult`, `state_migration_pull_mult`, `state_migration_quota_mult` reach every pop of the state | engine docs | |
| A variable can hold a culture scope | the mod (`te_culture_merge_selfcheck_effects.txt`: `set_global_variable = { … value = cu:$CULTURE$ }`) | a stored culture compared with a movement's `culture`: slice C's self-check |
| A variable can hold a movement type | read in game (chassis § 6, `identity_*`) | |
| `change_infamy`, `change_relations` take a country | engine docs | |
| No customizable localization in vanilla is scoped to a political movement (213 country, 201 character, 15 interest group and so on, none of a movement) | engine docs (`custom_localization.log`) | so names render through the row's and the entry's containers (§ 12) |

### 4.4 Where this departs from the ideas list

Kept: movements as the host and labor as one of them; Funds from dues, never the pool; the union local pressing a company town; the general strike feeding `je_strike` rather than doubling it; the ladder by escalation rather than a separate "terrorist" class; structural lockout, uncompromisable goals and reform backlash as drivers; the liberal policing dilemma; the state's toolkit (sweep, emergency powers, amnesty and negotiation); posture over bolster and suppress; the derived ideological profiles, here the archetypes and their flavors.

Departed from, each with its reason:

- **Organized Labor is not "a specialized subclass of movement actors"** but one of five archetypes on the same machine, because the owner's priority is the general case ("labor and other political actors").
- **Four stages, not three**: the ideas list's "Legal Movement", "Clandestine Network" and "Militant Wing" leave out the open, unlawful middle (mass strikes, non-cooperation, civil disobedience), where most bargaining happens (§ 8.3).
- **No Strike Fund, Mutual Aid Hall or Think Tank as holdings**: four holding keys serve every archetype (§ 6.3); a strike is paid from Funds.
- **The religious organizations** ("Seminaries / Charities, Missions Abroad, Zealot Cells") are not an archetype yet: the state church has no organization (§ 7.3), and the religious minorities and religious nationalists are National organizations.
- **The Anti-Tech / Luddite profile** is not an archetype: no type's own ideology is Luddite (it is a character ideology of land reform and reactionary movements), and Defend Jobs against Unrestricted Automation is a Union goal (§ 10.6).
- **The transnational layer** is later work (§ 18).
- **Paramilitaries do not blunt policing by aligned interest groups**: the exposure chance has no term for who governs, which would make the state's own police partisan by a hidden switch; the posture (a Favored paramilitary) does it in the open (§ 10.1).

## 5. Scope of a turn: what the organization does and when

The chassis gives a movement actor a yearly turn and a quarter (§ The Turn). This design adds, without new pulses:

- **At the quarter** (`te_pa_ma_quarter_one`, the chassis's): militancy is read and the stage moved (§ 8), after the dues and before the strength steps, so a stage change opens or closes holdings the same quarter.
- **At the turn** (`te_pa_ma_turn`): the goal is scored and chosen (codes 301 to 339, chassis § 7.5), and the kit for its archetype and stage gives the verbs open to it, one verb a turn as a firm's (§ 10.3).
- **At the monthly walk** (the chassis's sibling walk): the civil war check (§ 9.2) and the tolerance clock of an attack on civilians (§ 13.3).

## 6. The organization (coordinator, decision 1)

### 6.1 What it is

**The organization is the movement actor's record.** The movement stays vanilla's: diffuse support, activism, agitators, bolster and suppress. The organization is the body the government bargains with through the chassis's shared machinery (Favor and requests, the declared move's frame, the posture, the ledger). The chassis's record on the movement is the organization; it waits, whole, while the movement is gone (chassis § 7.4; the owner, 2026-12-01: "Agree, wait"). Some movement types have no organization (§ 7.3).

**It forms at a floor.** A hosted movement gets an organization only once its support reaches `te_pa_org_found_support` (0.03, mine): S4's attach reads one trigger, `te_pa_org_may_found`, before it makes a new record (a restore from the mirror reads none: an organization that existed comes back whatever its size). A quarter of movements end inside 13 months and many never pass a few percent (chassis § 6), so the floor keeps the tab, the ledger and the tick to organizations that matter.

### 6.2 Its fields

New record fields, each classed for the mirror (chassis § 7.4: a field written on a movement actor's path in none of the three lists fails the reach test):

| Field | Meaning | Mirror class |
|---|---|---|
| `te_pa_mil` | militancy, 0 to 100, the sum of its terms (§ 8.1) | derived (written at each quarter) |
| `te_pa_ml_<term>` | each term in points | derived |
| `te_pa_stage` | 1 Moderate, 2 Militant, 3 Underground, 4 Armed (§ 8.3) | lasting |
| `te_pa_stage_month` | the month the stage last changed (a month stamp, in `MA_MONTH_STAMPS`) | lasting |
| `te_pa_stage_up_n`, `te_pa_stage_down_n` | readings running past the next or the lower line (the hysteresis, § 8.4) | lasting |
| `te_pa_org_name`, `te_pa_org_wing` | the name part drawn at founding, and the armed wing's, drawn when it first takes up arms (§ 12) | lasting |
| `te_pa_org_banned` | the month it was banned; unset when not | lasting (a stamp) |
| `te_pa_org_recog` | the month it was recognized; unset when not | lasting (a stamp) |
| `te_pa_org_deal_until` | the month an amnesty's pledge ends (§ 10.5) | lasting (a stamp) |
| `te_pa_org_immune_until` | the month a lost prosecution's immunity ends | lasting (a stamp) |
| `te_pa_org_cw` | 1 while its movement's civil war runs (§ 9.2) | derived |
| `te_pa_org_outrage`, `te_pa_org_outrage_month` | the size and month of the last harm done to it or to those it speaks for (a martyr, an attack on its people, a massacre at a strike), which fades (§ 8.1) | lasting |
| `te_pa_<h>_*` for `org`, `cell`, `arm` | the holdings' figures (§ 6.3), as the strength module writes for any `H` | strengths lasting, the rest derived |

The **archetype and flavor are never stored**: they are read live from the type through generated values (`te_pa_gen_org_arch`, `te_pa_gen_org_flavor`), as the chassis reads the type live (chassis § 7.1, § 12 item 1), so a mod update that remaps a type remaps its organization with no lapse.

### 6.3 Holdings: four keys for every archetype

Each holding is a strength on the record (§ Strength: points bought with Funds, upkeep, a ceiling), so `te_pa_strength_step = { H }` and the buying need nothing new. The archetype names each (a generated loc key a key and archetype).

| Key | What it is | Open at | Ceiling terms (first guesses, mine) |
|---|---|---|---|
| `org` | its open body: the Union's locals, a league's branches, a national council's committees | Moderate and Militant; closed while banned or Underground (its strength passes half to `cell`, § 8.5) | 40, ±20 posture; the speech law: Protected Speech +20, Right of Assembly +10, Censorship −10, Outlawed Dissent −20; its archetype's law: the Union's Labour Associations law (Factory Councils and Right to Associate +20, Corporatized Unions +10, Anti-Strike Laws −10, Combination Acts and the Guild System −20), the National organization's citizenship law (Multicultural +10, Racial Segregation and National Supremacy −10, Ethnostate −20), none for the others; − rivals' pressure (§ Rivals, a fifth key) |
| `cell` | its secret network | Underground and Armed (and Militant for the Vanguard flavor) | 30, ±20 posture; + militancy ÷ 5; − 5 a level of the police law above Local Police; − Home Affairs' level × 2; − rivals' pressure (a sixth key) |
| `arm` | its armed wing | Armed; Militant and up for the Paramilitary flavor, whose militia marches in the open (§ 7.2) | 20, ±20 posture; + militancy ÷ 4; − 5 a level of the police law above Local Police; 0 outside its open stages and for five years after a conviction (§ 10.5) |
| `press` | its press | slice D, with the Politics walks' presses (chassis § 7.3) | the firms' press ceiling as it stands |

`cell` is secret, and `arm` is secret for every flavor but the Paramilitary's (§ 7.2): both join `te_pa_st_hidden = { H }`, which today holds only the cartel and the regulator, and pay as `secret` spending. Their exposure reads the organization's own chance (§ 10.5), not the firms'.

## 7. Archetypes and the mapping (coordinator, decision 2)

### 7.1 The rule

The generator maps each type from its category and its own `ideology` key (one a type: `game/common/political_movements/*.txt`), in this order, and holds the result in `private_actors_config.ORG_ARCHETYPE` with a test that every type the generator knows is mapped, every exception carries a reason, and no type maps by accident:

1. Category `movement_category_cultural` or `movement_category_pan_national` → **National organization**.
2. Category `movement_category_religious`: a type whose `religion_selection_trigger` selects the state religion (`movement_religious_majority`) → **none** (§ 7.3); every other → **National organization**.
3. Category `movement_category_cultural_majority` → **Paramilitary**, flavor Supremacist (§ 7.3; mine, confirmed by the owner, § 26 answer 3).
4. Category `movement_category_ideological`, by the type's own `ideology`:
   - `ideology_labor_movement` → **Union**;
   - a revolutionary ideology (`ideology_socialist_movement`, `ideology_communist_movement`, `ideology_anarchist_movement`, `ideology_nihilist_movement`) → **Vanguard**;
   - `ideology_fascist_movement`, `ideology_anti_communist_movement`, `ideology_reactionary_movement`, `ideology_pro_slavery_movement` → **Paramilitary**;
   - a dynastic ideology (the exceptions' list below) → **Vanguard**, flavor Legitimist;
   - every other → **Reform league**.

A rule on the types' character ideologies was tried and dropped: `movement_radical` lists `ideology_nihilist` among them and would have landed with the Vanguard, and `movement_anti_communist` lists liberal leaders beside `ideology_fascist`. The type's own ideology names its program; the character list only says whom it attracts.

### 7.2 The five archetypes, with flavors

The Vanguard and the Paramilitary are one archetype in the brief ("Vanguard or paramilitary"); they share the kit's shape and differ in three data columns, so they are one archetype, **Vanguard or paramilitary**, with three flavors. The columns are generated data (`ORG_FLAVOR`):

| Flavor | Its armed wing | Whom it strikes, beyond the state | Carries violence against civilians (§ 13.3) |
|---|---|---|---|
| **Vanguard** (left) | secret, from Armed; cells from Militant | firms' holdings, infrastructure | no |
| **Paramilitary** (right) | open, a marching militia from Militant | the Union and the left's organizations, their leaders | where the type's ideology carries it: fascist, pro-slavery, the cultural majority's |
| **Legitimist** (dynastic) | secret, from Armed | the state's presence | no |

The others: **Union** (labor), **National organization** (a people's or a faith's cause, and the unification causes), **Reform league** (a cause pursued through the law).

### 7.3 The mapping

All 45 types, the 41 of vanilla and the mod's four (`common/political_movements/new_ideological_movements.txt`), and the pan-religious type slice E adds (§ 7.5). "Rule" gives the step of § 7.1 that maps it; "key" is how the mirror names it (§ 14): by type (one a country) or by identity slot. "Slice" is when it is hosted (§ 18).

| Type | Category | Ideology | Archetype (flavor) | Rule | Key | Slice |
|---|---|---|---|---|---|---|
| `movement_labor` | ideological | labor | Union | 4 | type | A |
| `movement_socialist` | ideological | socialist | Vanguard (Vanguard) | 4 | type | B |
| `movement_communist` | ideological | communist | Vanguard (Vanguard) | 4 | type | B |
| `movement_anarchist` | ideological | anarchist | Vanguard (Vanguard) | 4 | type | B |
| `movement_nihilist` | ideological | nihilist | Vanguard (Vanguard) | 4 | type | B |
| `movement_fascist` | ideological | fascist | Vanguard (Paramilitary) | 4 | type | B |
| `movement_anti_communist` | ideological | anti-communist | Vanguard (Paramilitary) | 4 | type | B |
| `movement_reactionary` | ideological | reactionary | Vanguard (Paramilitary) | 4 | type | B |
| `movement_pro_slavery` | ideological | pro-slavery | Vanguard (Paramilitary) | 4 | type | B |
| `movement_cultural_majority` | cultural majority | ethno-nationalist | Vanguard (Paramilitary, Supremacist) | 3 | type (no selection trigger: one a country) | B |
| `movement_royalist_absolutist` | ideological | absolutist | Vanguard (Legitimist) | exception | type | B |
| `movement_legitimist` | ideological | legitimist | Vanguard (Legitimist) | exception | type | B |
| `movement_orleanist` | ideological | orleanist | Vanguard (Legitimist) | exception | type | B |
| `movement_bonapartist` | ideological | bonapartist | Vanguard (Legitimist) | exception | type | B |
| `movement_carlist` | ideological | carlist | Vanguard (Legitimist) | exception | type | B |
| `movement_miguelist` | ideological | miguelist | Vanguard (Legitimist) | exception | type | B |
| `movement_tokugawa_loyalist` | ideological | Tokugawa loyalist | Vanguard (Legitimist) | exception | type | B |
| `movement_meiji_restorationist` | ideological | restorationist | Vanguard (Legitimist) | exception | type | B |
| `movement_cultural_minority` | cultural | pluralist | National | 1 | identity slot (a culture) | C |
| `movement_slave_revolt` | cultural | slave revolt | National | 1 | identity slot (a culture) | C |
| `movement_religious_minority` | religious | traditionalist minoritarian | National | 2 | identity slot (a religion) | C |
| `movement_muslim_nationalist` | religious | traditionalist minoritarian | National | 2 | identity slot (a religion: Sunni or Shia) | C |
| `movement_hindu_nationalist` | religious | traditionalist minoritarian | National | 2 | type (selects Hinduism only) | C |
| `movement_india_pan_national` | pan-national | sovereignist | National | 1 | type | C |
| `movement_german_national` | pan-national | national liberal | National | 1 | type | C |
| `movement_italian_national` | pan-national | national liberal | National | 1 | type | C |
| `movement_yugoslav_national` | pan-national | national liberal | National | 1 | type | C |
| `movement_dominican_national` | pan-national | national liberal | National | 1 | type | C |
| `movement_cossack` | ideological | Cossack | National | exception | type | C |
| `movement_anti_slavery` | ideological | anti-slavery | Reform league | 4 | type | D |
| `movement_royalist_constitutional` | ideological | royalist | Reform league | 4 (noted) | type | D |
| `movement_liberal` | ideological | liberal | Reform league | 4 | type | D |
| `movement_radical` | ideological | radical | Reform league | 4 | type | D |
| `movement_positivist` | ideological | positivist | Reform league | 4 | type | D |
| `movement_utilitarian` | ideological | utilitarian | Reform league | 4 | type | D |
| `movement_land_reform` | ideological | land reformer | Reform league | 4 | type | D |
| `movement_feminist` | ideological | feminist | Reform league | 4 | type | D |
| `movement_modernizer` | ideological | modernizer | Reform league | 4 | type | D |
| `movement_corporatist` | ideological | corporatist | Reform league | 4 (noted) | type | D |
| `movement_minority_rights` | ideological | pluralist | Reform league | 4 | type | D |
| `movement_environmental` (mod) | ideological | environmentalist | Reform league | 4 | type | D |
| `movement_civil_rights` (mod) | ideological | multicultural | Reform league | 4 | type | D |
| `movement_anti_war` (mod) | ideological | pacifist | Reform league | 4 | type | D |
| `movement_transhumanist` (mod) | ideological | transhumanist | Reform league | 4 | type | D |
| `movement_pan_religious` (mod, slice E, § 7.5) | religious | pan-religious (new) | National (Faith) | 2 | identity slot (a religion) | E |
| `movement_religious_majority` | religious | traditionalist | **none** | 2 | | |

Counts: Union 1, Vanguard or paramilitary 17 (Vanguard 4, Paramilitary 5 with the Supremacist, Legitimist 8), National 11 and the pan-religious type (flavor Faith), Reform league 15, none 1.

**The exceptions, with their reasons** (nine types: the eight dynastic ones and the Cossacks; two more are noted where the default rule is kept on purpose, and the test treats a noted type as the rule's).

- **The dynastic types** (absolutist, legitimist, Orléanist, Bonapartist, Carlist, Miguelist, Tokugawa loyalist, Meiji restorationist) → Vanguard, flavor Legitimist. Each is a cause to restore a house or a form of rule, not a reform the law can grant in parts; its history runs from royalist circles to conspiracies to armed bands in the countryside (the Carlist wars, the Bonapartist plots, the *shishi* of the restoration). Their organizations strike the state, not civilians, and not firms.
- **Noted, `movement_royalist_constitutional`** → Reform league by the default rule: a constitutional monarchy is a law, pursued as one.
- **`movement_cossack`** → National: a host's autonomy and its estate's privileges, with a secession of its own in vanilla where no primary culture is East Slavic or Cossack; one a country, so keyed by type.
- **Noted, `movement_corporatist`** → Reform league by the default rule, kept on purpose: a corporate state is a constitutional program, and the paramilitary road is the fascist type's.

**The cultural majority's organization** (the brief: "its own question"). Its movement is vanilla's "[Adj] Supremacist Movement", ideology ethno-nationalist (`game/localization/english/political_movements_l_english.yml`, `movement_cultural_majority_name`). Proposal (mine): a Paramilitary of the Supremacist flavor, hosted in slice B, keyed by type (it has no selection trigger, so one a country), carrying the violence of § 13.3. Its body is the "kind of people" bar's hardest case, so it waits for the identity audit, which slice A lands (§ 13.4). Confirmed by the owner (§ 26, answer 3).

**The one with none: the state church** (`movement_religious_majority`). Its movement is a traditionalist pressure for the state religion's place; the body that bargains for it is the church hierarchy, which the game already seats as the Devout interest group, and the government deals with that group through vanilla's own levers. An organization beside it would be the Devout's double. A church archetype (missions abroad, support for co-religionists) is later work.

### 7.4 What each archetype is for, in one line

| Archetype | What it wants | Its weapons, low to high | Climbs |
|---|---|---|---|
| Union | recognition, wages and protections, labor laws | bargaining and petitions; strikes and boycotts; secret locals; workers' militias and sabotage | at the usual pace; rarely armed (§ 8.3) |
| Vanguard or paramilitary | power, its program whole | press and agitation; street fights and mass action; cells and expropriation; armed struggle | fastest |
| National organization | rights, autonomy, a state of its own, unification | petitions and elections; non-cooperation and boycotts; a parallel administration; insurgency | at the usual pace |
| Reform league | a law | petitions, press and campaigns; civil disobedience and direct action; rarely underground; armed only under long lockout | slowest |

### 7.5 A new type: the pan-religious movement (slice E)

The owner, 2026-12-01, on the National organization's types: "I might also include pan-religious ones (would be new probably) - jihadist and the like, even if they are not a minority". Vanilla has no such type. Its religious movements are a faith's place in one country: the state religion's traditionalists, and a non-state faith of 10% (`movement_religious_minority`, `game/common/political_movements/01_religious_movements.txt`). Its two religious nationalisms are India's: `movement_hindu_nationalist` and `movement_muslim_nationalist` (`04_national_movements.txt`), created only for British India or the Mughals with Pan-Nationalism, each allowing one a country. Its pan-national types are a heritage group's unification, keyed by named cultures and regions (`03_pan_national_movements.txt`). So the mod adds a fifth type of its own, **general across faiths**: one type, one set of names and verbs that fit any religion spread over several countries, never a type, a name or a text for one faith (the owner's bar, and the house rule on names). "Jihadist" is the owner's example in conversation, not a key, a name or a text in the game.

- **In vanilla's terms**: `movement_pan_religious` (working key), category `movement_category_religious`, with a new ideology, `ideology_pan_religious_movement`: a faith's cause across borders, its place in the law at home and its solidarity with its faithful abroad.
- **Its faith** (`religion_selection_trigger`; root a religion, `scope:country` the country, `game/common/political_movements/political_movements.md`): not atheism; at least 10% of the country's pops (`religion_percent_country`); and spread, at least 10% of the pops in at least two other countries. It may be the state religion: the owner's "even if they are not a minority". A country can hold one a faith, so it is a slot type (§ 14) and shares the four slots.
- **When it forms** (`creation_trigger`): the country has researched Pan-Nationalism (`pan-nationalism`, era 3, vanilla's gate for its pan movements); creation weight 50, below the religious minority's 200. It disbands below 5% of the country or when the faith is no longer spread.
- **Who supports it**: the faith's own pops of any culture (`pop_support_trigger = { religion = scope:religion }`), on vanilla's religious factors (`movement_support_religious_discrimination`, `movement_support_poverty`, `movement_support_clergymen`) and one new factor, support × 1.5 while a country where the faith is the state religion is at war with this one or is its subject (a reading of standing between countries, naming no faith).
- **Its ideology's stances**, the same for every faith: Theocracy approve; Total Separation and State Atheism strongly disapprove; State Religion approve; Religious Schools strongly approve. Its character ideologies: theocrat, traditionalist.
- **Its organization: a National organization of a second flavor, Faith.** It is a people's representative whose people is a faith, and its ladder runs as the National organization's: congresses, schools and charities at Moderate; boycotts of foreign firms and concessions, and non-cooperation, at Militant; its own courts and charity as a Parallel Administration, and cells, Underground; an armed wing at Armed that strikes the state's presence and foreign presence. What differs is a flavor column: its `[Who]` is the faith; its states are the three incorporated states with most turmoil where the faith is at least 10% of the pops (no homeland); its Boycott, Sabotage and Attack reach foreign presence beyond concessions, the holdings in its states of firms headquartered abroad; its Demand is its own ideology's; its base militancy is 17 (§ 8.1). A flavor of its own beyond that would duplicate the National kit for no new verb.
- **Names** (§ 12): `[Who] <part>`, parts Unity League, Solidarity Union, Assembly of the Faithful; its armed wing [Who] Volunteers, and [Who] Fighters from 1945. The deny-list test renders them with every religion's name (and holds out the real names that collide, such as a Catholic League or a World Jewish Congress, by changing the part).
- **Violence against civilians: none.** The owner, 2026-12-01: "I'd say no, at least for the first pass (we can revisit later if it feels wrong)". Its armed stage strikes the state and foreign presence; it is not in `ORG_CIVILIAN_VIOLENCE`. The reason against was that a selection by standing would aim it at the faiths the state's own laws discriminate against; the reason for, that history has sectarian massacres by such movements. Revisiting it is listed under Later (§ 18).
- **It carries the rare regicide** of § 10.10, as every National organization does.
- **The transnational layer** the ideas list wanted for it (co-religionist states funding it, fighters crossing borders) stays under Later.

## 8. The militancy ladder (coordinator, decision 3)

### 8.1 The figure

**Militancy**, `te_pa_mil`, 0 to 100, is signed terms in points, summed and held to 0 to 100, read at each quarter, on the pattern of the firms' Boldness (§ Pulled Abroad, `te_pa_ladder_bold_value`: nine terms written to the record and copied to the row so they add up on screen). Each term is a value `te_pa_ml_<term>_value` in a new `te_pa_org_values.txt`, written to `te_pa_ml_<term>` and copied to the row as `te_pa_r_ml_<term>`. Every size is a first guess (mine), to be read against slice A's soak.

| Term | Points | Reads | The brief's driver |
|---|---|---|---|
| `base` | by movement type, 0 to 34 (the table below) | the type (generated, `ORG_BASE`) | |
| `temper` | the voice's Boldness × 10 + its Taste for force × 15 (−25 to +25) | `te_pa_bold_t`, `te_pa_force` (chassis § 7.2) | the voice's temperament |
| `voice_ideo` | the voice's own ideology, +5 to −5 (the list below) | `has_ideology` on the voice (generated, `ORG_VOICE_IDEOLOGY`) | the voice's temperament |
| `griev` | 6 a point of Grievance, at any level. **Changed by the owner, 2026-12-02** ("hmm, I might suggest something like a cap in how much it can rise in a year or something - repeated bloodshed year after year does seem like something that could lead to issues. As is, once you're at 30 you have next to no incentive to avoid grievance, no?"): no ceiling on the term; instead the Grievance the Workforce chain's violence adds (bloodshed and Send Troops, § 11.1) is at most 3 points in a window of twelve months, and the deliberate acts (§ 10.5: a refused petition, a broken pledge, Revoke, a prosecution, a ban's) count in full outside it | `te_pa_griev` (refusals, broken pledges, the state's hostile acts: § 10.5) | Grievance |
| `lockout` | out of government: 25 × activism × (1 − support ÷ 0.2, at least 0) + 5; × 1.5 when its group is marginalized or it influences none; 0 while its group is in government | `te_pa_ig_gov`, `te_pa_ig_marginal`, `political_movement_radicalism`, `te_pa_ma_support_value` | lockout: a fringe with high activism and no share of power climbs; a mass movement out of office barely does |
| `activism` | 20 × (activism − 0.25), at least 0 (up to 15) | `political_movement_radicalism` | reform backlash: vanilla's own activism already carries a law it hates being enacted or just enacted (`MOVEMENT_RADICALISM_FROM_ENACTED_LAW_STANCE`, `MOVEMENT_IMMEDIATE_RADICALISM_FROM_ENACTMENT`), so the backlash is read here and not counted twice (§ 23, item 5) |
| `enacting` | +8 while a law its movement opposes is being enacted | `law_enactment_stance` on the law in enactment below neutral | reform backlash, the fight itself |
| `repress` | banned +20; Restrained +5; its movement suppressed (`is_being_suppressed`) +8; +5 for each Sweep or Prosecute against it in the last three years, fading; at most 35 | the record, its movement | repression |
| `outrage` | the last harm done to it or to those it speaks for (`te_pa_org_outrage`: blood at a strike 10, a member killed in a street fight 10, an attack on the people it speaks for 15), fading in a straight line over five years | `te_pa_org_outrage`, `_month` | repression; the victims' side of § 13.3 |
| `hardship` | Union and Vanguard: +5 in a downturn or panic; the Union +2 a harsh company town at home and its easings (§ 21.15), the sum held to 0 to 10 (A2a's review: the easings are added before the hold, so an easing takes its 2 off what the sources give) | `te_pa_cycle`; the firms' `te_pa_town_harsh` | |
| `share` | −20 while its group is in government | `te_pa_ig_gov` | a share of government |
| `demand` | −15 while its movement has no most desired law (what it wants is in force) | `most_desired_law ?= { }` (chassis § 6, identity read in game) | demands met |
| `recog` | −15 while recognized | `te_pa_org_recog` | recognition |
| `deal` | −25 while an amnesty's pledge runs | `te_pa_org_deal_until` | deals |
| `favor` | − Favor ÷ 10 (0 to −10) | `te_pa_fv` | deals: a government it has done business with |
| `posture` | Favored −10 | `te_pa_posture` | |
| `defeat` | −15, fading over ten years after its movement lost a civil war | vanilla's `days_since_movement_defeated` (engine docs) | exhaustion after a defeat |
| `convict` | −15, fading over three years after its leaders were convicted | the case's verdict (§ 10.5) | |

**The base by type.** The owner, 2026-12-01, on the socialists as a Vanguard: "I think this is fine, but perhaps different ideologies get a minor boost to militancy, so vanguardist or fascists are more likely to be militant, all else equal, versus socialists?" So the base is a figure a type, a generated column beside the archetype and flavor, kept within 10 points of what the flavor's one figure was, so it is a lean and not a second ladder. Within each archetype, the order (a reason where it is not plain):

| Archetype (flavor) | Types and base |
|---|---|
| Union | labor 10 |
| Vanguard (Vanguard; was 30) | nihilist 34 (the terror is its program), anarchist 32 (the propaganda of the deed), communist 30 (a party built to seize power), socialist 22 (a mass party with a road through elections and unions) |
| Vanguard (Paramilitary; was 25) | fascist 30 (a party built around its militia), cultural majority 27, pro-slavery 25 (planters' militias and night riders), reactionary 20 and anti-communist 20 (a counter-revolution that leans on the army and police more than on its own arms) |
| Vanguard (Legitimist; was 20) | Carlist 25 (three wars), Meiji restorationist 23 and Tokugawa loyalist 23 (the *shishi* and the Boshin war), Miguelist 22, Bonapartist 20 (the coup), absolutist 18, legitimist 18, Orléanist 15 (a parliamentary dynasty's party) |
| National (was 15) | slave revolt 22 (its cause is a revolt), Yugoslav national 17, pan-religious 17 (slice E, § 7.5), cultural minority 15, Dominican national 15, Cossack 15, Hindu nationalist 15, Muslim nationalist 15, Italian national 14, Indian pan-national 12 (a congress first), German national 10 (a liberal association), religious minority 10 (a faith's rights before its arms) |
| Reform league (was 5) | land reform 9 (peasant leagues and rent strikes), abolitionist 8, radical 8, corporatist 7, feminist 6, modernizer 5, minority rights 5, civil rights 5, environmentalist 5, liberal 4, constitutional royalist 3, positivist 3, transhumanist 3, utilitarian 3, anti-war 0 |

**The voice's ideology** adds a small signed term, `voice_ideo`, of its own in the hover, from a generated list of the character ideologies (`game/common/ideologies/01_character_ideologies.txt` and the mod's): **+5** vanguardist, anarchist, nihilist, fascist; **+3** communist leader, ethno-nationalist, jingoist, integralist, despotic utopian, the mod's anti-colonialist; **+2** authoritarian, slaver, *shojoi*, Carlist; **−2** liberal leader, market liberal, utilitarian leader, royalist, humanitarian royalist; **−3** moderate, reformer, humanitarian; **−5** pacifist; every other 0. A voice with two ideologies reads the larger in size.

The lockout's × 1.5 applies to the whole term, its +5 included. **Added by the owner, 2026-12-02** ("I think that makes sense, though I think large Unions that are excluded from government and fail to get laws passed they want for prolonged periods should probably also count as being shut out of power too, eventually."): the size discount fades with the years an organization has been shut out, none of it for ten years and then evenly to none at twenty-five (fade = (years − 10) ÷ 15, held to 0 to 1; the term's factor 1 − support ÷ 0.2 × (1 − fade), at least 0), the years counted from `te_pa_org_shut_since`, a lasting month stamp set at its founding and set to the present at any quarter its group is in government or its movement wants no law, and when a law its movement stands for passes (`on_law_activated`: a law merely in enactment, which may yet fail, does not count, as the owner's words are "fail to get laws passed"; slice A2b's kept petition pledge will set it too). A mass Union (support 0.15, activism 0.3) out of government reads 6.9 for ten years, 9.7 at seventeen and a half, and 12.5 at twenty-five, a fringe's figure; every worked reading below is at year 0 and unchanged. **Worked readings** (first guesses):

- **A Union** under Combination Acts, its group (the Trade Unions) marginalized, activism 0.5, support 0.05, a bold voice (Boldness 0.5, Force 0) of no listed ideology, two Grievance, one harsh town: base 10 + temper 5 + voice 0 + griev 12 + lockout 21.6 ((25 × 0.5 × 0.75 + 5) × 1.5) + activism 5 + hardship 2 = **55.6**, Underground (its line 55) once it holds there two quarters. The same Union under Right to Associate, the Trade Unions in government, recognized: 10 + 5 + 12 + 0 + 5 − 20 (share) − 15 (recog) + 2 = **−1**, held to **0**, Moderate.
- **A small anarchist movement** (support 0.02, activism 0.7, marginalized, an anarchist voice of Force 0.8, one Grievance): base 32 + temper 12 + voice 5 + griev 6 + lockout 31.1 ((25 × 0.7 × 0.9 + 5) × 1.5) + activism 9 = **95.1**, Armed (its line 70) within a year.
- **A mass socialist party** (support 0.15, activism 0.3, its group out of government but not marginalized, a moderate voice of Boldness 0 and Force 0, no Grievance): base 22 + temper 0 + voice −3 + lockout 6.9 (25 × 0.3 × 0.25 + 5) + activism 1 = **26.9**, Militant (its line 25): an open, legal party that marches and strikes. With a reformer for its voice it reads the same; with its group in government, 6.9, Moderate. **Under a ban**: `repress` +20, 46.9, and the ban's floor holds it Underground; the ban lifted, it reads 26.9 again and falls back to Militant after a year (below 35).
- **A communist party** on the same terms with a vanguardist voice: 30 + 0 + 5 + 6.9 + 1 = **42.9**, Militant close to Underground (45): sixteen points above the socialists, all else equal.
- **A fascist league and a reactionary one** on the same terms (support 0.05, activism 0.5, out of government and not marginalized, a voice of no listed ideology): fascist 30 + 14.4 + 5 = **49.4**, Militant a point from Underground (50); reactionary 20 + 14.4 + 5 = **39.4**, Militant. With a fascist voice the first reads 54.4, Underground.

### 8.2 Four stages

| Stage | Number | What the organization is |
|---|---|---|
| **Moderate** | 1 | lawful and open: it petitions, campaigns, organizes, bargains |
| **Militant** | 2 | open and defiant: strikes, boycotts, mass marches, civil disobedience, street fights; still a public body with known leaders |
| **Underground** | 3 | clandestine: cells, an illegal press, secret strikes, expropriation; its leaders hidden; reached by militancy or forced by a ban |
| **Armed** | 4 | an armed wing beside its cells: sabotage, attacks on the state's presence, assassinations, and for some flavors violence against civilians |

Four, not the brief's three (open, clandestine, armed), because the open, unlawful middle is where most bargaining happens: the general strike, non-cooperation, the suffrage campaign's window-smashing, the paramilitary's marches. Without it an organization would go from petitioning to hiding with nothing a government could buy off in between (mine, confirmed by the owner, § 26 answer 2).

### 8.3 The lines, by archetype

| Archetype (flavor) | To Militant | To Underground | To Armed |
|---|---:|---:|---:|
| Union | 30 | 55 | 80 |
| Vanguard (Vanguard) | 25 | 45 | 70 |
| Vanguard (Paramilitary) | 25 | 50 | 70 |
| Vanguard (Legitimist) | 30 | 50 | 75 |
| National | 30 | 55 | 75 |
| Reform league | 35 | 60 | 85 |

The Militant, Underground and Armed lines sit near the firms' Defiance Ladder's (30, 55, 75: § Pulled Abroad), so one Boldness-like figure reads alike on both kinds of actor. A Reform league's high last line is the ideas list's "high threshold for lethal violence": it takes up arms only under long lockout and repression.

### 8.4 Hysteresis

- **Up one stage** when militancy is at or above the next line at **two quarterly readings running** (`te_pa_stage_up_n` counts them; a reading below resets it).
- **Down one stage** when militancy is below its own stage's line **less 10** at two readings running, and the stage has been held at least **four quarters** (`te_pa_stage_month`).
- **One stage at a time**, both ways, except a ban (below).
- So an organization that reads 56 then 54 then 56 stays where it is, a stage lasts a year at least on the way down, and a change of stage is news rather than noise (the owner's standing default: a limit should not reward switching back and forth).

**A ban** sets a floor: a banned organization is Underground at least, at once, from Moderate or Militant (line 361 with the reason "banned"). Lifting the ban removes the floor and the stage falls by the rule above. **The uprising** (§ 9.2) freezes the stage.

### 8.5 What a change of stage does

| Change | Holdings | Money and moves | For the player |
|---|---|---|---|
| Moderate → Militant | the Vanguard flavor's `cell` and the Paramilitary flavor's `arm` open, each seeded at 5 (§ 21.1) | its Demand becomes an ultimatum (a refusal costs `outrage` 5 as well) | a feed notice; ledger 360 |
| Militant → Underground | `org` closes; half its strength passes to `cell` where that is higher | dues × 0.5 while Underground (one factor with the ban's and the chassis's suppression, never stacked: § 21.15); no petition but Terms; the shared requests close | a popup event, `te_pa_org.1`, "<Org> Goes Underground", naming the largest term; its options are the state's actions at their prices (Open an Inquiry, Offer Terms, Ban It if not banned, Let It Be), the default Let It Be; ledger 361 |
| Underground → Armed | `arm` opens, seeded at 10 (§ 21.1); the wing is named (§ 12) | | a popup event, `te_pa_org.2`, "<Org> Takes Up Arms" (Sweep, Emergency Measures, Offer Terms, Let It Be); the red alert (§ 16); ledger 362 |
| Armed → Underground | `arm` halves at once; its ceiling is 0 outside its open stages, so it wears down (§ Strength); the Paramilitary's open militia keeps it | | a feed notice; ledger 363 |
| Underground → Militant | `cell` halves; `org` reopens at half the cells' strength | | a feed notice; ledger 364 |
| Militant → Moderate | the Vanguard's `cell` and the Paramilitary's `arm` close (their ceilings 0) | | a feed notice; ledger 365 |

An AI government answers by § 15. A player who lets an event lapse gets Let It Be, which is what "declines to act" means everywhere in this design.

## 9. The top of the ladder, and vanilla's uprising (coordinator, decision 4)

### 9.1 Armed trouble of its own

An Armed organization does targeted damage and forces a response, whatever its movement's activism. The owner, 2026-12-01: "Agreed - and depending on the situation, it may not even raise activism." So no Armed verb touches its movement's activism or support, and militancy feeds neither (no `additional_radicalism_factors` reads it). Its verbs (§ 10.3): Sabotage of a firm's works, of infrastructure, or (National) of an outsider's concession; an Attack on the state's presence in a state; an Assassination; and, for the flavors that carry it, violence against civilians (§ 13.3). Each is a ledger line (author unknown until exposed for a secret wing), a notice to a player, and a cost on the state that lasts until it acts:

- **Political violence** (`te_pa_org_violence`, a country modifier from one refresh site, the month's end, `te_pa_osa_refresh`): legitimacy −2 for each organization that made an armed attack in the country in the last twelve months (Sabotage, Attack, Assassinate or the deed of § 13.3, stamped `te_pa_org_attack_month`), at most −10, gone the month none has. It is the response the attacks force: an armed organization is a standing cost until it is broken, bought off or brought in.
- The attacks' own modifiers sit on the states and firms they strike (§ 10.3).

### 9.2 How the two meet

**Who reads what.** The chassis's monthly movement walk reads, for each organization, its movement's civil war: the link `civil_war ?= { }` on the movement (engine docs), and where that reads nothing, the country's civil wars, `owner = { any_civil_war = { political_movement ?= { this = <the movement> } } }`, which vanilla's own `on_secession_start_set_civil_war_variables_effect` uses for a secession as for a revolution. While it holds:

- `te_pa_org_cw` is 1 and the row reads "In the uprising"; ledger 366 once, "joins the uprising".
- No verb, petition, request or state action (each button greyed with "its fight is now the uprising's"); upkeep paused; militancy read but the stage frozen.
- The organization adds nothing to the war. In particular no `add_civil_war_progress`: that is the road into the uprising the owner ruled out. Vanilla's war is the crisis; the organization is in it.

While its movement is insurrectionary but no war has begun (activism 0.75 to 1.0, `is_insurrectionary`), the organization acts as its stage allows, and its page says "Its movement is organizing an uprising". The ladder and the uprising run side by side.

**At the end** (`te_pa_repair_after_civil_war`, inside `te_civil_war_on_won`, ROOT the winner, `var:te_cw_rebels_won` and `scope:te_cw_loser` set by the shared layer, chassis § 7.4), with the chassis's rule that "the winner continues the nation" (owner ruling, 2026-09-26):

| Outcome | What the chassis does | What this design adds |
|---|---|---|
| The government wins (a revolution or a secession put down) | nothing: the original keeps its movements and their records (465 of 478 in the 64-year run) | `te_pa_org_cw` cleared; the organization is **Underground** (its stage set there whatever it was), `arm` 0, `cell` halved, Grievance +2; the `defeat` term from vanilla's own defeat date; for a year a Ban costs no legitimacy (a defeated rebellion); ledger 367, "defeated in the uprising" |
| A revolution the uprising wins | the loser's mirror copied over the winner's; the winner's war-time records of those types dropped; the next attach restores the nation's organizations | the organization of the type that won (`var:civil_war_type_var` on the winner, which vanilla writes on the uprising at its start, `on_revolution_start_set_civil_war_variables_effect`) is marked as it is restored: stage **Moderate**, Grievance 0, outrage, ban, deal, immunity and conviction (owner, 2026-12-25) cleared, ledger 368, "takes power". The others come back as they were, and their stages move from the next quarter's readings under the new regime, by the rule of § 8.4 |
| A secession the uprising wins | nothing on the original (it keeps its own movements); the seceded country's organizations start afresh at its first pulse, at the floor | the original's National organization of the people that left usually loses its movement (the culture is gone); its record waits as any (chassis § 7.4), and its identity slot can be taken (§ 14) |

**Self-checks.** `org_joins_uprising`: at the first organization whose movement's civil war begins, OK when `te_pa_org_cw` was set within one monthly walk of the war's start (the month the country's `any_civil_war` first reads it), BROKEN otherwise, with both months; fallback: the country-side walk alone. `org_took_power`: at the first revolution won by an uprising whose type hosts an organization, OK when `var:civil_war_type_var` read a type on the winner at `on_civil_war_won` and the restored record of that type is Moderate; fallback: read the type at `on_revolution_start` from the civil war's `political_movement` and keep it on the uprising under the mod's own name.

## 10. The bargaining, by stage (coordinator, decision 5)

### 10.1 The posture

The chassis's posture is shared and works on a movement actor as it stands (chassis § 10). For an organization, each reads (the hover of the page's posture, `te_pa_ma_posture_does`, gains these lines):

| Posture | Does | Default answer to its petitions |
|---|---|---|
| **Favored** | Connections ×1.5; its holdings' ceilings +20; Favor +1 a year below 20; militancy −10 (`posture`); the patron's blame for its violence (§ 13.3) | Grant |
| **Tolerated** | nothing | Stand aside |
| **Restrained** | Connections ×0.5; ceilings −20; Grievance +1 every five years; militancy +5; its exposure chance +10 (watched) | Refuse |

**With vanilla's bolster and suppress.** They act on the movement's pull; the posture acts on the organization. They are not merged and neither sets the other for a player: the page shows the movement's bolstered or suppressed state beside the posture, read only, with a link to the movement's panel. Suppression already halves dues (chassis § 7.2) and adds 8 to `repress`. An AI government pairs them (§ 15). The firms' Favored rival rule (a rival's Standing −2 a quarter) reads, for an organization, the organizations of the opposite flavor (§ 11.2).

### 10.2 What the government can ask, for Favor

Prices on the firms' model (§ Favor, "The requests"): base × (1 + against), never below half the base, rounded, 1 to 100, without the firms' laws' discount (`country_firm_favor_price_mult`, whose reason, that firms are asked from inside the house, does not fit an organization; confirmed by the owner, § 26 answer 11). For an organization, **against** is militancy ÷ 50 plus a tenth a point of Grievance, so a militant organization's word costs more. Each new request is its own effect (`te_pa_ofv_<req>`); the shared three need the Politics conversion of slice A.

| Request | Stages | Archetypes | Base | It does |
|---|---|---|---:|---|
| Stand Down (shared) | Moderate, Militant | all | 10 | no money or press against the law being enacted |
| Back This Law (shared) | Moderate, Militant | all | 15 | Stand Down and its campaign money for the law |
| Back the Groups in Government (shared) | Moderate, Militant | all | 15 | its campaign money for the government's side, once a year |
| **Hold Back**, named by archetype: "Industrial Truce" (Union), "Keep Off the Streets" (Vanguard, Paramilitary), "Suspend the Campaign" (National, Reform league, Legitimist) | Moderate, Militant | all | 20 | three years with no direct action: no Strike, Boycott, Disobedience or Street Fight |
| **Call Off the Strike** | Militant, a strike of its running or the Strike entry active | Union | 15 | its strikes end; the Strike entry eased 6 months (`te_pa_strike_ease` twice) |
| **Come Into the Open** | Underground, not banned | all | 20 | Militant at once; `cell` half to `org` |
| **Lay Down Arms** | Armed | all | 30 | `arm` 0; Underground (Militant if not banned); the amnesty's pledge, five years (`te_pa_org_deal_until`): no Prosecute, Sweep or Ban of it, or the pledge is broken (Grievance +2, Favor −30, `outrage` +15) |

No request names a target, a state or a people. No request asks an organization to strike someone.

### 10.3 What it does: the verb catalog

Every kit (§ 10.7) draws on these. A verb whose archetypes differ only in a key or a number is one parameterized effect reading generated values; one whose archetypes differ in what it does (Sabotage's targets, Assassinate's) is an effect for each where that reads better (§ 19). One verb a turn, chosen as a firm's is: the goal's list (§ 10.6) in the kit's order and weight, then the rolled chance (`te_pa_goal_chance_roll`, shared).

| Verb | Stages | Who | Does (first guesses) | Line |
|---|---|---|---|---|
| Organize | (not a verb) | all | the quarter's buying (§ 21.1); listed so a kit can name it, never chosen at a turn | |
| Rally | Moderate, Militant | all | `political_movement_pop_attraction_mult` +0.10 × reach (§ 21.1) on its own movement for a year (one copy, untimed with a stamp: § 21.9), for half a year's dues | § 21.20 |
| Campaign | Moderate, Militant | all (slice A converts the shared path's `te_pa_cm_pick` to read its group) | the firms' campaign money, `te_pa_campaign_spend`, for its Demand's law or its group | 43, 44 (shared) |
| Demand, Recognition, Terms | § 10.4 | | petitions | the frame's 30 to 33 |
| Drive | Moderate, Militant (open); Underground (secret) | Union | rivals' pressure on the company town of the firm whose town is harshest (`te_pa_rv_set = { H = town … WHY = in }`, the author the Union) | Union block |
| Strike | Militant (open); Underground (secret author) | Union | at that firm's seat for six months: the firm's Labor Peace +20 (a state mark `te_pa_st_strike_until` that `te_pa_p_labor` reads), `te_pa_org_strike` on the state (`building_throughput_add` −0.05), the town pressed, the Strike entry hardened 3 months where active (`te_pa_strike_harden`); a quarter's dues | Union block |
| Boycott | Militant | Union (the harshest town's firm), Reform league (the firm with most money against its Demand), National (an outsider's concession in its people's homeland) | a firm: Standing −5 and Connections −5 (`te_pa_stand_set`, `te_pa_conn_set`, `WHY = ev`); a concession: Trouble +15 for a year | each archetype's block |
| Disobedience | Militant, Underground | National (a homeland state of its people), Reform league (the capital) | `te_pa_org_disobey` on the state for a year: `state_tax_collection_mult` −0.15 |
| Parallel Administration | Underground, Armed | National | in the state with the most turmoil among its people's homeland states (a state test on its movement's own culture; for a faith's organization, among all the country's incorporated states), `te_pa_org_parallel` for two years: `state_tax_collection_mult` −0.25 and `state_bureaucracy_population_base_cost_factor_mult` +0.1; its Funds gain half a year's dues a year from it (`te_pa_income`, source `para`); a Sweep that touches the state ends it | National block | |
| Street Fight | Militant, Underground, Armed | Vanguard and Paramilitary | rivals' pressure on the opposite flavor's `org` or `cell` (the Union counts as the left's), the target's `outrage` +10; never a state, never pops | Vanguard block |
| Expropriate | Underground, Armed | Vanguard flavor | from the treasury, twice a year's dues (`add_treasury` negative), into its Funds (`te_pa_income`, a new source `expr`), secret until exposed | |
| Sabotage | Armed | Union (a firm's works), Vanguard (a firm's works, infrastructure), National (infrastructure, an outsider's concession), Reform league (a firm's works) | a firm: its strongest holding −15 and `te_pa_org_sabotaged` at its seat for a year (`building_throughput_add` −0.10); infrastructure: `te_pa_org_sabotaged_infra` on a state for a year (`state_infrastructure_mult` −0.20, `state_construction_mult` −0.10); a concession: strength −20, Trouble +20 | each block |
| Attack | Armed | all but the Union | `te_pa_org_attacked` on a state for a year: `state_tax_collection_mult` −0.15, `state_construction_mult` −0.10; the Political Violence term (§ 9.1) | |
| Assassinate | Armed; once in five years, a 10% chance at a turn where open | Union (the executive of the harshest town's firm), Vanguard and Legitimist (the leader of the governing interest group most hostile to it), National (the same), Paramilitary (the leader of the Trade Unions, or the voice of the Union or a left organization) | `kill_character` on the target where the attempt succeeds: 50%, less 5 a level of Home Affairs and 15 under Secret Police or its variants; a failure is a line too, and exposes its wing at once. **Rarely the ruler or the heir**, for the carriers of § 10.10 only | each block |
| Violence against civilians | Armed | the flavors that carry it (§ 7.2) | § 13.3 | Vanguard block |

The State and the scripted-GUI side never call a verb: the player has no button that makes an organization act.

### 10.4 What it petitions for

One new kind on the declared move's frame, `org` (the next free `te_pa_move_code_<token>`, 7 today), declared by an organization as a firm declares (`te_pa_move_nominate`), answered in the frame's event or early from the petition box, with three asks:

| Ask | Stages | Archetypes | What it asks | Granted | Refused (beside the frame's Grievance +1 and Connections −10) |
|---|---|---|---|---|---|
| 1, the Demand | Moderate, Militant | all | its movement's most desired law (`most_desired_law`) | the law pledge, as kind 3's grant (§ Politics at Home), kept when the law is in force (Favor ×2, § Favor) | at Militant, `outrage` +5 (an ultimatum ignored) |
| 2, Recognition | Moderate, Militant, not recognized | Union, National, Reform league | to be recognized | Recognize (§ 10.5) | |
| 3, Terms | Underground, Armed | all | an amnesty and its Demand | as Offer Terms accepted (§ 10.5) | `outrage` +10 |

A Demand names a law only where the law is in the generated law table (`te_pa_g_law_*`). The table holds the 53 laws firms ask for; slice A appends the laws the hosted types most desire, read from their ideologies' strongest stances (`game/common/ideologies/`), as an append the compatible-version rule already handles (`COMPATIBLE_VERSIONS`, § The Turn, "Numbers after a mod update"). A Demand whose law is not in the table is not declared. An AI government answers by the frame's lean (§ Declared Moves) with the governing groups' stance on the law, as kind 3 does.

### 10.5 What the state can do to it

Buttons on the organization's page (`te_pa_osa_<x>_sgui`, the firms' pattern: one scripted GUI an action, taking the row, its `is_valid` one `custom_tooltip` a condition). **The costs differ by law**, which is the liberal policing dilemma of the ideas list: under Protected Speech and Right of Assembly a clandestine organization is harder to expose and dearer to act against, and under Outlawed Dissent and a secret police it is easy to expose, cheap to ban, and bred by the bans.

| Action | Stages | Needs | Does | Costs |
|---|---|---|---|---|
| **Inquiry** | any | none open | a year of +30 on its exposure chance | `te_pa_sa_cost` half (its group as the backers, the chassis's executive dispatcher converted) |
| **Recognize** / Revoke | Moderate, Militant | Union, National, Reform league; not banned | `recog`: −15 militancy, Connections +10, Favor +15 (once in ten years), `org` ceiling +10 | the governing groups whose stance on its Demand is below 0: −2 approval for five years. Revoke: Grievance +2, Favor −30 |
| **Ban** / Lift the Ban | any | | `te_pa_org_banned`: `org` closed (half to `cell`), dues × 0.5, no petition, Favor halved, Underground at least, `repress` +20; its own movement's activism +0.05 for two years (`political_movement_radicalism_add` on the movement, untimed with a stamp, § 21.9: the backlash among its own supporters, mild and incidental); recognition lapses. Lift: Favor +10 | legitimacy for two years by the speech law (one refresh site, a multiplier of the bans in force): Outlawed Dissent 0, Censorship −3, Right of Assembly −8, Protected Speech −15; its group −3 approval for five years |
| **Prosecute** | when its leaders are known: always at Moderate and Militant; at Underground and Armed once a holding of it has been exposed in the last three years | no case running, not immune | a twelve-month case on the firms' clock (§ The State's Actions), kind `org`: chance 50; + evidence (Armed +15, an exposure in the last year +10, a known attack on civilians +20); − its Connections × 0.3 and − its support × 40 (sympathy), both times the court's share that can be swayed (Judicial Independence); + 15 under Executive Tribunals (`lawgroup_judiciary`). **Won**: `org`, `cell` and `arm` halved, `arm` held at 0 for five years, `convict` −15, Grievance +1. **Lost**: immune five years, Standing +10, Grievance +1 | `te_pa_sa_cost` full |
| **Sweep** | Underground, Armed | an exposure of it in three years, or Emergency Measures in force | six months: at its start each secret holding rolls exposure at its chance +40; `cell` and `arm` −30 at the start and −10 at the end; radicals 0.01 in the country (general) | authority: `country_authority_cost_add` +100 for six months (the court pressure's pattern: a capacity held, not spent); under Right of Assembly the Intelligentsia −2 approval for three years, under Protected Speech that and legitimacy −5 |
| **Emergency Measures** (a standing order on the country, `te_pa_c_emergency`) | while any organization of the country is Armed; it lapses six months after none is | | every organization's exposure +20, a Sweep's cuts ×1.5, a Ban costs no legitimacy; counts from the month after it is set, so setting it and lifting it buys nothing (the owner's standing default) | authority +150 while held; legitimacy −5 under Right of Assembly, −10 under Protected Speech, flat while held; the groups whose leader is liberal or radical −2 approval while held |
| **Offer Terms** | Underground, Armed | no pledge running; once in two years | opens talks (§ 10.8). Accepted: as Lay Down Arms with no Favor spent, its Demand taken up (a law pledge) or Recognition. Refused: the wait | accepted: the governing groups hostile to its program −3 approval for five years; legitimacy −5 where it has attacked civilians |
| **Protect** a state | after an attack on civilians (slice B) | | two years with no further attack there; counts as acting (§ 13.3) | authority +50 for two years |

The firms' Workforce actions (Send Troops, Arbitrate, Break the Town) stay where they are, on the firm's page, and now move the Union too (§ 11).

**Its exposure chance** (`te_pa_org_expose_value`, the organization's own, never the firms' `te_pa_expose_chance_value`, which rises with a free press because a free press exposes a firm): 10; + the police law (No Police −5, Local Police and the mod's Private Policing 0, Dedicated +5, Militarized +10); + Home Affairs' level × 3; + the internal security law (Secret Police, its variants Shinsengumi, Third Section and Okhrana, and the Extraordinary Commission +15, National Guard +5, No Home Affairs 0, Guaranteed Liberties −10); + the speech law (as a firm's since the owner's note of 2026-12-04: Outlawed Dissent −6, Censorship −3, Right of Assembly 0, Protected Speech +5; this design had it the other way, +5 to −10, on the ground that a free society is harder to watch, and the owner answered: "Is a free society, in this sense, harder to watch? That seems like a privacy law thing. It is at least conceptually possible to have a state where you have a protected right to say whatever you want, but the state watches you all the time for crimes (which do not include any from speech)"); + the mod's privacy law (Intrusive Surveillance +10, Strong Privacy Rights −10), which alone carries how hard a society is to watch; + the Ministry of Intelligence and Security's level × 3 (the owner, 2026-12-04); + Inquiry +30; + Emergency Measures +20; + Restrained +10; + 10 where the anti-terrorism decree stands in its seat's state; − its support × 30 (a broad base hides its people); held to 0 to 60. Since 2026-12-04 each law's and institution's figure sits on it as `country_org_exposure_add` (private_actors.md § The Trust, "Laws and institutions on secrets and cartels").

### 10.6 Goals

Codes from 301 (chassis § 7.5). Each archetype weighs a subset; the generator holds the table.

| Code | Goal | Pressure (first guesses) | Archetypes |
|---|---|---|---|
| 301 | The Demand | 40 + activism × 60 while its movement has a most desired law | all |
| 302 | Recognition | 50 while unrecognized, not banned, and its group out of government (a banned organization's want is Resistance, 304) | Union, National, Reform league |
| 303 | Growth | 60 × (1 − `org` or `cell` strength over its ceiling) | all |
| 304 | Resistance | banned 40, Restrained 15, a case or Sweep in three years 20 | all |
| 305 | Power | militancy ÷ 1.5 at Underground and Armed | the Vanguard or paramilitary, all three flavors |
| 306 | Labor's Share | 10 a harsh company town at home, 20 while a labor law it wants is open (the firms' labor pick), 30 while the Strike entry runs | Union |
| 307 | Autonomy | 60 less its people's acceptance in their homeland states (`state_cultural_acceptance` for its movement's culture, a reading), at least 0 | National |
| 308 | Defend Its Own | half the opposite flavor's strongest `org` or `arm` | Paramilitary, Union, Vanguard |

### 10.7 The kits

Each archetype's kit at each stage: what it is and does (first table), and what the government can do (second). The verbs are § 10.3's; the requests § 10.2's; the actions § 10.5's. "Favor, earned" lists what earns its Favor beyond the shared (a law it backs enacted, the petition's double: § Favor).

#### The Union

| Stage | Name (§ 12) | What it is | Its verbs | Holdings |
|---|---|---|---|---|
| Moderate | "[Adj] Labor Federation" and its kin | a lawful federation that bargains, petitions and organizes | Drive, Demand (a labor law), Recognition, Campaign, Rally | `org` (its locals) |
| Militant | the same | a union that strikes | Strike, Boycott, Drive, Demand as an ultimatum, Rally | `org` |
| Underground | the same | outlawed locals, secret strike committees | Drive and Strike in secret, Terms | `cell` |
| Armed | the wing: "[Adj] Workers' Defense Corps" | workers' militias: the mine wars | Sabotage (a firm's works), Assassinate (an employer), Street Fight against a paramilitary, Terms | `cell`, `arm` |

| Stage | The state can do | The state can ask | Favor, earned |
|---|---|---|---|
| Moderate | Recognize, Inquiry, Ban, Prosecute; at a firm, Arbitrate, Send Troops, Break the Town | Stand Down, Back This Law, Back the Government, Industrial Truce | Recognition 15; the ban lifted 10; Arbitrate 5; Break the Town 5; a labor case won against a firm 5; Keep the Peace asked of a firm 5 |
| Militant | the same | the same, Call Off the Strike | the same |
| Underground | Inquiry, Prosecute once known, Sweep, Lift the Ban, Offer Terms | Come Into the Open | an amnesty 10 |
| Armed | Sweep, Emergency Measures, Prosecute, Offer Terms | Lay Down Arms | the same |

Favor, lost: Send Troops 5, a Sweep 10, a Prosecute 5, a Ban halves it, Revoke 30, a refusal 10, a broken pledge 30.

#### The Vanguard or paramilitary

| Stage | Name | What it is | Its verbs (Vanguard / Paramilitary / Legitimist) | Holdings |
|---|---|---|---|---|
| Moderate | "[Adj] [MV] League", "[Adj] Patriotic League", "[MV] Circles" | a party of the cause, in the open | Rally, Campaign, Demand | `org` |
| Militant | the same | mass agitation and the street | Rally, Street Fight; the Paramilitary marches its militia in the open (the March, § 10.9); the Vanguard builds cells | `org`; `cell` (Vanguard); `arm` (Paramilitary) |
| Underground | the same | conspiracy | Expropriate (Vanguard), Street Fight, Terms | `cell`; `arm` (Paramilitary) |
| Armed | the wing: "[Adj] People's Brigades", "[Adj] Volunteer Legions", "[MV] Volunteers" | armed struggle | Sabotage (Vanguard: firms and infrastructure), Attack, Assassinate (rarely the ruler or heir for the anarchists, nihilists and Legitimists, § 10.10), Street Fight; violence against civilians where its flavor carries it (§ 13.3) | `cell`, `arm` |

| Stage | The state can do | The state can ask | Favor, earned |
|---|---|---|---|
| Moderate | Inquiry, Ban, Prosecute | Stand Down, Back This Law, Back the Government, Keep Off the Streets | its Demand enacted (the petition's double); the ban lifted 10; its group into government 5 |
| Militant | the same | the same | the same |
| Underground | Inquiry, Prosecute once known, Sweep, Lift the Ban, Offer Terms | Come Into the Open | an amnesty 10 |
| Armed | Sweep, Emergency Measures, Prosecute, Offer Terms, Protect | Lay Down Arms | the same |

#### The National organization

| Stage | Name | What it is | Its verbs | Holdings |
|---|---|---|---|---|
| Moderate | "[Cul] National Council" and its kin | a people's representative: petitions, elections, schools and papers (the owner's "something like the Indian National Congress") | Demand, Recognition, Campaign, Rally | `org` |
| Militant | the same | non-cooperation | Boycott (outsiders' concessions), Disobedience (tax refusal in its people's homeland), Rally | `org` |
| Underground | the same | secret societies, a parallel administration | Disobedience, Parallel Administration, Terms | `cell` |
| Armed | the wing: "[Cul] Volunteer Army" (to 1900), "[Cul] Liberation Army" (from 1900) | insurgency (the owner's "freedom fighters/guerillas/terrorists/insurgents") | Attack (the state's presence in its people's homeland), Sabotage (infrastructure, outsiders' concessions), Assassinate (rarely the ruler or heir, § 10.10), Parallel Administration | `cell`, `arm` |

| Stage | The state can do | The state can ask | Favor, earned |
|---|---|---|---|
| Moderate | Recognize, Inquiry, Ban, Prosecute | Stand Down, Back This Law, Back the Government, Suspend the Campaign | Recognition 15; its Demand enacted; the ban lifted 10 |
| Militant | the same | the same | the same |
| Underground | Inquiry, Prosecute once known, Sweep, Lift the Ban, Offer Terms | Come Into the Open | an amnesty 10 |
| Armed | Sweep, Emergency Measures, Prosecute, Offer Terms | Lay Down Arms | the same |

Its armed stage strikes the state, its officials and its works, and outsiders' property: never civilians (§ 13.3, "Who carries it"). The pan-religious organization (slice E) runs this kit with § 7.5's differences.

#### The Reform league

| Stage | Name | What it is | Its verbs | Holdings |
|---|---|---|---|---|
| Moderate | "[Adj] [MV] League" and its kin | a society for a law: lectures, petitions, the press (slice D) | Demand, Campaign, Rally | `org`; `press` (slice D) |
| Militant | the same | direct action: marches, civil disobedience, the windows of the suffrage campaign | Boycott (a firm against its Demand), Disobedience (the capital), Rally | `org`, `press` |
| Underground | the same | rare: an outlawed society, its press abroad | Terms | `cell` |
| Armed | the wing: "[Adj] [MV] Defense Corps" | rarer still: the physical-force wing after long lockout | Sabotage (a firm's works), Attack, Terms | `cell`, `arm` |

| Stage | The state can do | The state can ask | Favor, earned |
|---|---|---|---|
| Moderate | Recognize, Inquiry, Ban, Prosecute | Stand Down, Back This Law, Back the Government, Suspend the Campaign | its Demand enacted; Recognition 15 |
| Militant | the same | the same | the same |
| Underground | Inquiry, Prosecute once known, Sweep, Lift the Ban, Offer Terms | Come Into the Open | an amnesty 10 |
| Armed | Sweep, Emergency Measures, Prosecute, Offer Terms | Lay Down Arms | the same |

### 10.8 Talks

Offer Terms and, for the Union, the National organization and the Reform league, Recognition at Militant open **talks** rather than settling in one click: a chain of up to three events (`te_pa_org.10` to `.12`), one a round, a month apart.

1. **Its price.** The organization states what it wants for the deal, from its terms (§ 8.1) in order of size: its Demand (a law pledge); recognition; the ban lifted; an amnesty for its convicted (the `convict` term and the wing's hold cleared); the Restrained posture dropped. At most three asks, the largest terms first.
2. **The government's answer**, each option priced: accept all; **counter** by dropping one ask (Favor 10 an ask dropped, or, with too little Favor, its acceptance chance −15); or break off (Grievance +1, `outrage` +5, and no talks for two years).
3. **Its answer to a counter** by `te_pa_org_terms_value` (§ 15) less 10 an ask dropped; a second counter may follow in round three, after which it accepts or walks away.

An AI government takes the same steps by weights: accept where the asks' cost in its governing groups' approval is below the authority a Sweep would cost, counter once where its Favor allows, break off where its governing groups include the organization's opposite flavor. The chain's text varies by archetype through custom loc (a union's negotiators, a national council's delegates, a cell's go-between).

### 10.9 The Paramilitary's March

At Militant, the Paramilitary flavor marches its militia once in three years, at a turn where its verb is Rally or Street Fight: `te_pa_org.20` for a player, the same choice by weights for an AI. **Let It March**: its movement's attraction +0.05 for a year, the left's and the Union's `outrage` +5. **Police the Route**: authority +25 for six months (`country_authority_cost_add`), nothing else. **Forbid It**: a hostile act (Grievance +1, Favor −5) and its militancy +5 (`repress`); under Protected Speech, legitimacy −3 for a year. The march itself harms no one; it is the open militia's show of strength, and its options are about the organization, not about anyone it marches past.

### 10.10 The ruler or the heir as a target

The owner, 2026-12-01, on "never the ruler or heir": "I might include that but rarely, and suppressed strongly by police and intelligence laws."

- **Who carries it** (a per-type column, `ORG_REGICIDE`): the **anarchist and nihilist** types of the Vanguard flavor (Alexander II in 1881, Carnot in 1894, the Empress Elisabeth in 1898, Umberto I in 1900, McKinley in 1901); **every National organization** and the pan-religious one (the heir at Sarajevo in 1914; a king at Marseille in 1934, by a Croatian and Macedonian conspiracy; a head of state in 1981, by a pan-religious armed group); and **the Legitimist flavor**, against the ruler its house would replace (the Cadoudal plot, Fieschi's machine against Louis-Philippe). Not the Union or a Reform league, whose roads run through strikes and votes. Not the socialist or communist Vanguard, whose road was the seizure of the state, not the killing of its head. Not the Paramilitary: its killings struck ministers, party leaders and union men, whom Assassinate already reaches through interest-group leaders, and the killing of a king in 1934 was a national conspiracy's, which this list holds.
- **How rare.** Of a carrier's Assassinate attempts (themselves at most once in five years, at 10% of the turns where open), 5% aim at the ruler and 5% at the heir where one exists; never a character the engine holds immortal (`is_immortal`). At first guesses an Armed carrier aims at the head of state about once a century, and succeeds in a liberal state about once in four; across the world's Armed carriers that is a regicide somewhere about every ten to twenty game years.
- **Its chance**, `te_pa_org_regicide_chance`: 30 × the wing's reach (§ 21.1); the police law: No Police +5, Local and Private Policing 0, Dedicated −10, Militarized −20; Home Affairs −5 a level; Secret Police, its variants and the Extraordinary Commission −20, National Guard −5; the mod's privacy law: Intrusive Surveillance −15, Minimal Privacy Protection −8; Emergency Measures −10; held at 0. A strong police state (Militarized Police, Home Affairs at 4, a secret police, Intrusive Surveillance) reads 0: no chance at all. A liberal one (Local Police, Home Affairs at 1, Guaranteed Liberties, Strong Privacy Rights) reads 25 at full reach. The organization's page shows the figure with each law's cut ("Its chance against the head of state"), and says "none" where the laws close it.
- **Success.** `kill_character` on the ruler or heir; the engine's own succession follows, as for any death (vanilla's own regicide does exactly this, `assassination_events.5`, then `assassination_success_modifier`, authority −20%, and `on_character_death` and `on_new_ruler` run as for any ruler's death). For a ruler, the mod adds vanilla's own `assassination_success_modifier` for its normal time; for an heir, nothing beyond the death. The organization: its wing exposed at once (known three years), Standing −30, and its movement's attraction −0.15 for two years (revulsion; untimed with a stamp, § 21.9). The government: **a year of public anger** (`te_pa_org_outrage_until` on the country), in which Ban, Sweep, Prosecute and Emergency Measures against that organization cost half, a Ban costs no legitimacy under any speech law, and Prosecute's chance is +20.
- **Failure.** The wing exposed at once, `arm` −10, Standing −15, and the same year of public anger (an attempt on the head of state is itself an outrage).
- **Events** (a player country): `te_pa_org.30` "The <ruler's title> Is Killed", `.31` "The Heir Is Killed", `.32` "An Attempt on the <ruler's title>": plain text; options the state's actions at their halved prices, and **Hold Firm** (the default: nothing). An AI answers by weights: Prosecute first (the wing is known), then Ban where the speech law allows, a Sweep where the police law does, Emergency Measures where any organization is Armed.
- **Self-check `org_regicide_succession`**: at the first success, the kill stamps `te_pa_c_regicide_month` and the mod's entry on `on_new_ruler` stamps `te_pa_c_new_ruler_month`; a week later, OK when the country has a ruler and the two months agree (for an heir: the country has a ruler and the event chain ran), BROKEN otherwise, with both. Fallback: the ruler is dropped as a target and the heir kept.

**The Civil Rights entry.** While `je_civil_rights` runs, the civil-rights Reform league's Demand leaves out the laws the entry's buttons and outcomes settle (`law_multicultural`, `law_minority_rights_protection`, `law_minority_rights_affirmative_action`), and its Rally does nothing (the entry's Movement Support bar is that movement's pull already).

## 11. The contest with firms (coordinator, decision 6)

### 11.1 The Union against the Workforce chain

The Union is the firms' Workforce chain's counterweight (§ The Workforce), the owner's first reason for movement actors ("a counterweight to firms"). Each wire uses a mechanism that exists; each new line in a firm's effect is one call to one shared effect, `te_pa_org_hit = { WHAT }`, which finds the country's Union (its labor movement's record, if any) and does nothing where there is none. Nor does it touch a Union frozen in its movement's uprising (§ 9.2), as the state's month does nothing to one (A2a's review). Each kind of hook that pays the government Favor pays it at most once in twelve months, with nothing new on the hover or in the ledger: a repeat inside the year earns none (A2a's review: ten arbitrations in a year had earned 50 toward an Industrial Truce).

| The firm's side (§ The Workforce, § Favor) | What it does to the Union | Mechanism |
|---|---|---|
| Welfare (a firm's, or arbitration's) | `hardship` −2 for a year (the town turning mild) | the record |
| Strikebreaking, open or secret | pressure on the Union's `org` (the firm the author, unknown while secret), and `outrage` +5 | `te_pa_rv_set = { H = org … }`, the fifth holding the rivals' cut reads (§ 6.3) |
| Bloodshed | Grievance +2, `outrage` +10 | `te_pa_griev`, the record; its Grievance and Send Troops' together at most 3 in twelve months (§ 8.1, the owner's change) |
| A harsh company town | `hardship` +2 a harsh town, at most 10; the Union's Drive aims at the harshest | the term reads `te_pa_town_harsh` |
| Send Troops (the state's) | Grievance +1, `repress` +5 (fading), Favor −5 | past the Grievance cap it still does the rest |
| Arbitrate (the state's) | Favor +5, once in twelve months (A2a's review) | a month stamp on the record |
| Break the Town (the state's) | Favor +5, once in twelve months | a month stamp |
| Keep the Peace (a request to a firm) | Favor +5, once in twelve months; `hardship` −2 while it runs | a month stamp |
| A labor case won by the government | Favor +5, once in twelve months | a month stamp |
| The Strike entry | the Union's Strike hardens it 3 months; Call Off the Strike eases it 6; at Militant the Union's Labor's Share goal reads it (+30) | `te_pa_strike_harden`, `te_pa_strike_ease` |

And the Union's side on the firms: the Drive presses the harshest town's ceiling (the rivals' mechanism, the town's ceiling term already reads `te_pa_rv_cut_town`); the Strike raises that firm's Labor Peace pressure (`te_pa_p_labor` reads the seat's strike mark: a firm under a strike seeks Labor Peace and pays welfare or breaks the strike, which is the contest); the Boycott lowers its Standing and Connections; Sabotage and Assassination at Armed. The author of a press on a firm's holding (`te_pa_rv_town_by`) may now hold the Union, with its kind beside it (chassis § 7.6), and a firm's card names it with the movement's widgets.

### 11.2 The other archetypes

- **The National organization and outsiders' concessions** (§ Abroad): `te_pa_cn_trouble_value` gains one term, +10 while an organization of the host whose people's homeland includes the concession's state is Militant or above (a state test, `state_region = { is_homeland = <its movement's culture> }`, never a pop selection); its Boycott adds Trouble +15 for a year, and its Sabotage takes 20 of the concession's strength. A firm's hired force at a troubled concession (§ Abroad, the firm's answers) is the counter that exists.
- **A left Vanguard and firms' holdings**: Sabotage of a firm's works (its strongest holding −15, throughput at its seat), Expropriation from the treasury. The firms' answer is the state's (Sweep, Prosecute); their own is their campaign money against the movement (`te_pa_mvmoney_<type>`), which already lowers the movement's pull and so its dues.
- **The opposite flavor** is left against right: the Vanguard flavor and the Union on one side, the Paramilitary flavor on the other; the Legitimist has none.
- **A right Paramilitary and the unions**: Street Fight presses the Union's `org` (or a left organization's) through `te_pa_rv_set`, its `outrage` rising; the Union and the Vanguard fight back the same way. The Favored rival rule reads the opposite flavor: a Favored Paramilitary's opposite organizations lose Standing 2 a quarter, and the other way round.
- **Firms and paramilitaries**: no new channel. A firm's campaign money already reaches the paramilitary's movement (`te_pa_mvmoney_*`); its strikebreaking already hurts the Union. A verb for a firm to hire a paramilitary against a strike would be a new channel, which decision 6 does not ask for: it is later work (§ 18), a design choice and not a limit's.

The author of a press is a holding's `te_pa_rv_<h>_by`, which holds a company today and is compared with `?=`, so a movement there compares false against every firm and nothing on the firms' side breaks. Each author field gains a kind, `te_pa_rv_<h>_by_k` (2 for a movement, the chassis's kind codes), which the card's and the ledger's text read to name the author with the movement's widgets.

## 12. Names (coordinator, decision 7)

The owner, 2026-12-01: "Ideally, we could define a few name templates, like the pro and anti overlord lobby names?"

### 12.1 Vanilla's pattern

Vanilla names a lobby by a template and a part drawn once: `lobby_anti_overlord_name: "[COUNTRY.GetAdjectiveNoFormatting] $CUSTOM_NAME$"`, where `initialize_lobby_custom_name` (`game/common/scripted_effects/00_lobby_effects.txt`) draws `lobby_custom_name_var_N` by `random_list`, and a custom localization renders the part (`game/common/customizable_localization/00_ep1_custom_loc.txt`: Union, Association, Society, Friendship Committee, League, National Congress, National Council, Brotherhood, Covenant, Loyal Order and others).

### 12.2 The design

- **One part drawn at founding** (`te_pa_org_name`, an index into the archetype's list), weighted by era with the `MIN_YEAR` the generator already holds for other names, so a name does not change for the rest of the organization's life. **The armed wing's part** (`te_pa_org_wing`) is drawn the first time it reaches Armed and kept. The organization is named by its own name at every stage; the wing's name is used for the wing's deeds and the Armed row, "<Org> and its <Wing>".
- **Three templates**: `[Adj] <part>` (the country's adjective, `GetCountry.GetAdjectiveNoFormatting`, as vanilla's lobbies); `[Adj] $movement_<type>_short$ <part>` (the movement's own short name spliced from vanilla's key, the single-source rule: "Liberal", "Abolitionist", "Peasant", "Carlist"); and for the National organization `[Who] <part>` (its people's or faith's name).
- **Rendering.** No customizable localization in the engine is scoped to a movement (§ 4.3), and the names live on the record, not on a localizable scope. So the row and every ledger entry carry the index (`te_pa_r_oname`, `te_pa_l_oname`) and a container custom loc, `te_pa_org_name_c` (`type = container`, the mod's 83 others' form), picks the key, `te_pa_oname_<arch>_<n>`, whose text reads the row's movement as the tab already does (`ScriptContainer.MakeScope.Var('te_pa_r_firm').GetPoliticalMovement.GetCountry.GetAdjectiveNoFormatting`). The generator writes the entries, one per archetype and part, and the type's short name for the second template by type (the generated `te_pa_gen_org_short_c`).
- **[Who]** reads the culture or religion the identity slot holds (§ 14), copied to the row as `te_pa_r_who` and read as `.GetCulture.GetNameNoFormatting` or `.GetReligion.GetNameNoFormatting`. Whether a scope held in a container variable gives its culture to localization is unread: slice C's in-game check; fallback, the second template with "National" (`[Adj] National <part>`), which reads wrong for a minority, and so is only the fallback.
- **The movement keeps its vanilla name**, and the page and the row show it under the organization's ("the Labor Movement"), so the vanilla panel a click opens is recognizable. This supersedes the chassis's working answer to its question 5 for the organization (§ 23, item 2).

### 12.3 The parts (first lists; the generator holds them)

| Archetype (flavor) | Template | Parts | Its armed wing |
|---|---|---|---|
| Union | `[Adj] <part>` | Labor Federation, Workers' Alliance, Trades Council, Confederation of Labor, Union of Trades | Workers' Defense Corps, Workers' Guards (from 1900), Workers' Self-Defense |
| Vanguard (Vanguard) | `[Adj] $short$ <part>`, `[Adj] <part>` | League, Party, Revolutionary Committee, Workers' Vanguard | People's Brigades, Fighting Detachments, Combat Organization |
| Vanguard (Paramilitary) | `[Adj] <part>`, `[Adj] $short$ <part>` | Patriotic League, Veterans' Association, Defense League, Order | Volunteer Corps, Volunteer Legions, Patriotic Militia |
| Vanguard (Legitimist) | `[Adj] $short$ <part>` | Circles, Committee, Society, League | Volunteers, Partisans |
| National | `[Who] <part>` | National Union, People's Council, Cultural Association, Rights Committee, Autonomy Congress (from 1900; as built in slice C: the deny-list test with every people's name refused "Association", "Rights League" and "National Assembly", § 12.4) | Volunteer Army (to 1900), Liberation Army (from 1900), Freedom Fighters (from 1945) |
| National (Faith, slice E) | `[Who] <part>` | Unity League, Solidarity Union, Assembly of the Faithful | Volunteers, Fighters (from 1945) |
| Reform league | `[Adj] $short$ <part>` | League, Society, Association, Union | Defense Corps |

Words left out because they misread (the house rule: misreading is worse than obscurity, `docs/guides/loc_style_guide.md`, "Names"): "National Guard" (a law of the internal security group), "Red Guards", "Young [Adj]", "National Congress" (a lobby's part and an Indian party), "Front" (a war's front), "Brotherhood" (two lobbies and a religion's).

### 12.4 The deny-list test

No real organization's proper name (coordinator, decision 7). A combinatorial name will sometimes land on a real one (vanilla's own lobby parts do; vanilla itself names a movement "All-India Muslim League"), so the generator's test renders every template with every vanilla and mod country adjective and every culture and religion name, and fails on any rendered name in a curated list of real organizations' names (`scripts/generators/data/org_name_denylist.txt`, about a hundred: the American Federation of Labor, the Trades Union Congress, the Indian National Congress, the African National Congress, the Irish Republican Army, the Red Army Faction, the Red Brigades, the Muslim League, the Catholic League, the American Legion, the Freikorps, the Iron Guard, the Black Hundreds, the Ku Klux Klan, the Anti-Slavery Society, the German National Association, the Slovak National Council, and their kin), or within one word of one. The fix is to change the part: the generator never excludes a part for a named country or culture, which would put a culture's name in the organizations' script (§ 13.4).

## 13. The identity bar (coordinator, decision 8, settled by the owner)

### 13.1 The bar

The owner, 2026-12-01:

> I think the bar should be - is this action targeting the organization or the kind of people? If the former, it is okay (even if tyrannical - it is good to have 'bad guys'), but let's avoid the latter except in mild or general forms. No internment camps for all Japanese culture pops or anything; even if that is reflective of real life, I don't want to make the mod attractive for those who want to act that out.

### 13.2 The state's side

Every state action (§ 10.5) targets an organization: its holdings, its leaders, its Funds, its legal standing. **None selects pops by culture or religion, and none expels, interns, strips status or kills by kind of people.** The general forms the bar allows: a Sweep's radicals in the whole country, Emergency Measures' authority and legitimacy, a ban's backlash among the movement's own supporters (a modifier on the movement, never on pops by kind).

**Tyranny is in scope.** A government under Outlawed Dissent with a secret police and executive tribunals bans for nothing, sweeps cheaply, convicts easily, and breeds the underground it hunts; it is a "bad guy" the mod lets a player be. Said of firms the same day, the owner's tone carries over: "A government that really wants to crack down on cartels and has invested in the mechanisms to do it should be able to end them usually."

### 13.3 What organizations themselves may do: violence against civilians

The owner, asked whether the bar binds organizations too:

> This is an interesting one, because it is a rule vanilla breaks. I think the rule for the organizations can be looser, as the player does not directly control the actions. But I would still probably say the targets should typically be the state, not civilians. The holocaust happened [well] after the Nazi's were the leaders, not when they were a non-state actor. I recognize that isn't always the case, but idk. Thoughts? I also don't want to whitewash history, and having the ultranationalists not harm anyone could be read that way.

And, settled the same evening (about 19:50), on the coordinator's five conditions (1, the player never orders, steers or aims it; 2, nobody chooses the victims, the game derives them from standing; 3, it never pays off demographically; 4, tolerating it costs the government; 5, it is rare, and the text is plain):

> I think driving emigration and even killing people may be included, but we need to emphasize the downsides. The emigrant communities bring stories of atrocities that may turn other countries against you or even earn infamy if you tolerate it, the instability hurts construction and investment, the people in the targeted groups and maybe even the majority culture that aren't part of the ultra nationalists turn against the government, etc. I think that, combined with rules 1, 2, 4, and 5 would be sufficient.

So the verb exists, may kill and drive emigration, and is bound by conditions 1, 2, 4 and 5. This section designs it.

**Who carries it.** The Paramilitary flavor's types whose program is a hierarchy of peoples: `movement_fascist`, `movement_pro_slavery`, `movement_cultural_majority` (a per-type column of the generated tables, `ORG_CIVILIAN_VIOLENCE`). Not the reactionary or anti-communist types (their targets are the left and the state), not a Legitimist, not a Vanguard, not the pan-religious organization (§ 7.5, the owner's "no, at least for the first pass"), and not a National organization: its victims would have to be the majority people, and a selection by standing (condition 2) picks out the people the state discriminates against, which is the supremacist's target and never a liberation movement's. An insurgency's harm to civilians is the Attack's and the Sabotage's damage to the state and its works (§ 10.3), which is general.

**Condition 1: nobody orders it.** No button, request, petition, posture or event option makes it happen, aims it, or picks its state. The organization does it at its own turn. Favored does not make it more likely; the posture only changes who is blamed (below).

**Condition 2: the victims by standing.** The victims are the pops of one state whose acceptance (`pop_acceptance`) is below **40**, the band of Violent Hostility and Cultural Erasure (`game/common/acceptance_statuses/`): the people the country's own laws already treat worst. The state is the one of the country's incorporated states with the most such pops, of at least 5% of its population, passing over a state under Protect; with none, the verb is not open. No culture or religion is named anywhere: the script iterates the state's pops by `pop_acceptance`, and the engine's killing effect takes a culture and a religion, not an acceptance (§ 4.3), so for each pop below the line it passes **that pop's own** culture and religion, which in one country share one acceptance; a pair handled once is not handled twice (a temporary list of the pops handled, compared by culture and religion; the form is the builder's, § 24).

**Condition 5: rare, and plain.** Open only at **Armed**, with `arm` at 10 or more, outside an amnesty's pledge and outside its movement's uprising; at most **once in two years**; at a turn where open, a **20%** chance (the verb is then that turn's verb). An organization that stays Armed for five years does it about once on average. The text is plain: what happened, where, how many, who was blamed; no picture of the deed, no number on a button, no flavor that relishes it (the `event-text` skill when built).

**The deed** (first guesses, mine):

- **Deaths**: `kill_population_percent_in_state`, **0.5%** of each victim (culture, religion) pair in the state.
- **Flight abroad**: `move_partial_pop`, **3%** of each victim pop, to the capital of the largest country whose primary cultures include the pop's culture, or with none, of the neighbor whose law of citizenship accepts it best (a derived destination, never a named one). Vanilla moves pops abroad with this effect (§ 4.3). `create_mass_migration` is not a fallback: it moves a culture whatever its religion and standing, which would break condition 2.

**The downsides, designed first.** Six named effects, each with its size. "Tolerated" means the organization was **Favored** when it acted, or the government did not **Prosecute, Ban, Sweep or Protect** against it within **six months** of the deed (the paramilitary's wing marches openly, so its authorship is known at once). An AI or a player who lets the event lapse has tolerated it. Protect needs only authority, so a government can always act. The window and its verdict are kept on the country, not the organization, so they run on if it disbands (§ 21.19, which also says which costs land at the deed and which at the verdict).

| # | Effect | Where tolerated | Where the government acted |
|---|---|---|---|
| D1 | **The story abroad** (`te_pa_org_atrocity`): the emigrants and the victims' kin carry it | infamy +5; relations −20 with every country that received the emigrants or whose primary cultures include a victim's culture (at most −40 from these) | relations −5 with the same countries; no infamy |
| D2 | **Instability** in the state (`te_pa_org_unrest`, one refresh site) | five years: `state_construction_mult` −0.25, `state_migration_pull_mult` −0.5, `building_throughput_add` −0.05; no firm may Invest Here; concession Trouble +20 | the same for two and a half years |
| D3 | **The targeted turn against the government** | radicals among the victim pairs: 30% in the state (`add_radicals_in_state` with the pair's own culture and religion, as the deed), 10% in the country's other states | 20% in the state, none elsewhere |
| D4 | **The others turn against the government** (the majority outside the movement) | radicals 5% among the state's pops at full acceptance (80 or more, by standing again); every interest group but the organization's own −2 approval for five years | none |
| D5 | **The patron's blame** (`te_pa_org_patron_blame`, one copy, refreshed) | legitimacy −10 for five years (`country_legitimacy_base_add`) | none |
| D6 | **Its victims organize** | the victims' own National organization, where one exists (slice C), Grievance +2 and outrage +15 | the same organization's Favor +5 |

And always, tolerated or not: the political-violence legitimacy of § 9.1 for a year after each of its attacks, and the deaths and the flight themselves, which take workers, taxpayers and their market from the country (condition 3, which the owner dropped, is not designed in; the deed is still a loss to the country's economy, and no effect pays it back).

**What a government pays over five years** (one Armed supremacist organization, two deeds in the same state, years 1 and 3; the first-guess sizes above):

| | Looks away (both tolerated) | Prosecutes after the first (won), and bans |
|---|---|---|
| Deeds | 2 | 1 (a won case holds its wing at 0 for five years) |
| Infamy | +10 | 0 |
| Relations with the victims' kin and the receiving countries | −40 | −5 |
| Legitimacy | −10 for the five years (D5), and −2 (§ 9.1) in each year it attacks | the ban's: 0 under Outlawed Dissent, −3 Censorship, −8 Right of Assembly, −15 Protected Speech, for two years; −2 (§ 9.1) for the year after the deed |
| Construction and investment in the state | −25% for the five years and more; no firm investment | −25% for two and a half years |
| Radicals | 30% of the victims there twice, 10% of their kin elsewhere twice, 5% of the accepted there twice | 20% of the victims there once |
| Interest groups | every group but its own −2 approval for five years | its own group −3 approval for five years (the ban) |
| The organization | Favored or Tolerated; militancy unchanged | Grievance +1 (case) and the ban's +20 `repress`; its movement's activism +0.05 for two years; authority for a Sweep if it goes on |

The looking-away column is meant to hurt more on every line a government cares about, and to be visible: each line is a named modifier or a ledger line, the event says which, and the page's hover lists what tolerating has cost.

**The events** (a player country): `te_pa_org.3`, "Attack in <State>", fires when the deed is done: who did it, how many died and fled, and where they went; its options are the state's actions open against the organization at their prices (Prosecute, Ban, Sweep, Protect the State), and **Look Away**, the default, which says what it will cost. Each option shows D1 to D6 for its column. Six months later, if nothing was done, `te_pa_org.4` notes the costs taking hold; nothing in it is a choice.

### 13.4 The audit

`pa_identity_audit` (a new module on `audit_common.py`, one `Audit(...)` in `audit_registry.py`, `ci=STRICT`, in `POST_LOAD_AUDITS`, `where=None`: no comment suppresses it). It reads the organizations' script: every definition whose name starts `te_pa_org_`, `te_pa_osa_`, `te_pa_orgv_`, `te_pa_ofv_` or `te_pa_ma_`, the generated `te_pa_gen_org_*` and `te_pa_gen_ma_*`, and the organizations' events and scripted GUIs, and what each of them calls. It fails on:

- **(a) A named identity anywhere in them**: a `cu:` or `rel:` literal, a culture or religion key as a value, a `$CULTURE$` or `$RELIGION$` parameter, a stored culture or religion that was not read from the organization's own movement (`culture`, `religion` links) or from the pop being iterated.
- **(b) In a state action** (roots: the `te_pa_osa_*` scripted GUIs and effects, `te_pa_org_ai_quarter`, the government's options in the organizations' events): any culture, religion or acceptance argument at all, and any of `change_pop_culture`, `change_pop_religion`, `move_pop`, `move_partial_pop`, `kill_population*`, `create_mass_migration`, `add_radicals*` or `add_loyalists*` with an identity argument, or an effect that changes a law of citizenship, acceptance or discrimination. **Decided by the owner, 2026-12-02; held by the reviewed list since the coordinator's decision of the same day.** Asked whether a government action may read an organization's own people when deciding only its availability or price, and never whom it affects, the owner said: "I think this is fair to allow, I think." The audit does not tell such a read from one that targets: two break-it reviews of a rule built for it (#2277) found 34 of 64 and then 63 of 67 forbidden forms passing (a read in the clicked state, through `owner` or `root` of a foreign scope, in an existence test narrowed to one target, behind a call the text does not spell, through a name filled from a pop, a reward in a price's place, the AI's bookkeeping), and no legitimate case of the next slices needed the loosening (0 of 40). So the audit flags every such read under (b), and the coordinator, after reading the flagged script, lists it in `pa_identity_audit.py`'s `OWNER_ALLOWED` resting on `availability_or_price` and quoting the owner's sentence; a builder never adds an entry. Before an entry the coordinator checks that the read decides availability or price for the action as a whole, never per target (an action offered only where the people live is refused: the coordinator's reading of "never whom it affects"); a price is a cost, never a reward (the coordinator's reading of "what it costs": authority given back, legitimacy or approval gained, money or Favor received, a standing cost lifted are rewards); an AI weight sized by the people is a bounded factor on a base, never 0 and never forcing the choice; the read is of the acted-on organization's own movement, reached from the action's own scope; and it is not one piece of a pattern that works as a campaign against a people. The rule that was tried, and the forms it pinned, are kept on the branch `pa7-audit-avail-rule`; the reviews' forms are test data, and the forms such an entry would be for are pinned as flagged.
- **(c) In an organization's verb** (roots: the `te_pa_orgv_*` effects): an identity argument to `add_radicals*` anywhere but inside an iterator whose `limit` tests `pop_acceptance` against one of two named lines, `te_pa_org_victim_line` or `te_pa_org_accepted_line` (or `state_cultural_acceptance` / `state_religious_acceptance` against them), with the argument the iterated pop's own; `kill_population*`, `move_partial_pop` or `create_mass_migration` anywhere but inside such an iterator below `te_pa_org_victim_line`; a `te_pa_org_victim_line` above 40, or a `te_pa_org_accepted_line` below 80. **Organizations' verbs may select by acceptance status; nothing may select by a named culture or religion**, and the audit's description says so in those words.
- **(d) A read of identity** from the organization's own movement (its homeland states for the concession term, its people's acceptance for the Autonomy goal, its slot key, its name) is allowed in triggers and values, and in an effect only to store the slot key (§ 14).
- **What "its own movement" means to the audit in (c) and (d)** (#2287, 2026-12-02; narrowed by its review the same day). Until then the audit took any `scope:<s>.culture` for the movement's own, so a verb could pick states by the homeland of a pop's, a rival movement's or a firm executive's culture. The first fix judged a read by whose scope it was; its review found 34 of 45 forbidden forms passing (a test that reads a people with no link, an iteration over peoples, a block that changes scope and acts, the pop's people tested at its own level), so a culture or religion read in the organizations' own doing (a value through a `culture` or `religion` link, a block entered through one, a test that reads a people with no link such as `pop_has_primary_culture` or `is_homeland_of_country_cultures`, an iteration over peoples, in any limit, `if`, value, list or argument) now counts as its own only in these forms:
  - **the acting organization's two names**, `scope:te_pa_org_mv` (saved at the top of `te_pa_org_month`) and `scope:te_pa_orgv_mv` (the verbs': `te_pa_orgv_turn`, `te_pa_orgv_suspend`, `te_pa_orgv_reveal_cell`, `te_pa_orgv_reveal_arm`): as a test's value anywhere (a state chosen by its homeland, Disobedience and Parallel Administration; its people's acceptance, Autonomy; whether its people live in a state) but inside a pop iteration that chooses, or in a definition one calls; or a block of tests that changes no scope. A builder reads the movement's people only so: `scope:te_pa_orgv_mv.culture`, never `prev.culture`, an alias of its own or a slot's key;
  - **its voice** `scope:te_pa_exec_now` (a firm's executive, a movement's most popular supporting character or the leader of the interest group it influences most): only in a block of `is_primary_culture_of` tests;
  - **its own scope where that scope is the acting organization** (every call of the definition made in a dispatcher's walk over movements or companies, in a block of one of those names, in the row's or a stage event's organization, in a movement's on-action by the engine's root; a verb nothing calls is its organization's, any other definition nothing calls fails closed), **and a walked organization's in its walk's own condition**: only compared (`culture ?= { this = … }`, `culture =`, `religion =`) with the slot key (§ 14's attach) or the iterated pop's own (D6 raises the victims' own organization's Grievance). A walk's test at a definition's own level fails where a condition in an iteration over states, pops, characters or countries reads it. A walked organization's people read any other way (the concession's Trouble term, § 10.8) pass only once its definition is named in the audit's `WALK_TERMS`, which is empty;
  - **the slot key** (`te_pa_mai<n>_who`) only in that comparison and in its store from the movement's own culture or religion; a display copy (`te_pa_l_who`, `te_pa_r_who`) stored for text only;
  - **the iterated pop's own** (`culture`, `prev.culture` one below it, a scope saved at its own level): an argument of an act on it, or a test of `culture`, `religion`, `this`, `country_has_primary_culture` or `country_has_state_religion` in the own condition of a country, a list's element or an organization it chooses (the flight's destination, the kin, the pair seen, the victims' organization), that chooser only saving, listing or changing relations, and what it saves used only as the flight's destination and the relations' target, or stored on the home country for the text alone (`CHOSEN_TEXT_VARS`, read by no script: the owner, 2026-12-03, on naming where the victims fled, "If you are not directing those people, I don't see how this violates the spirit of the rule"). Above an act it is compared only with the list the victims' own iteration fills (the pairs handled); never a state, a pop or a character chosen by it, and never the victims narrowed by it or by anything but standing (`order_by` and script values included; an act made in a saved scope, such as the deed's state, is chosen by whatever chose that scope, so a deed whose state is chosen among its own people's homeland states fails, as the same deed written inline does; whether it should is open to the coordinator).

  Any other is another people's (`c_people`). What the narrowing gives up, each pinned as flagged: its own scope read as a value (`prev.culture`, an alias) and a slot key read as a value (Parallel Administration by the slot), both written with `scope:te_pa_orgv_mv.culture` instead; the Trouble term (`WALK_TERMS`); and a flight gated on whether a kin state exists (the design gives every victim a destination). The trusted names are filled only from the acting organization (`c_fill`): each saved at a definition's own scope or under its own links (`executive`, `leader`, `ordered_supporting_character`, the interest group it influences), every call of that definition made in an actor's scope, the four that carry its people only at their pinned definitions (a new site is added to the audit's `TRUSTED_SITES` on purpose); or from a variable every write of which, anywhere in the mod, is a `set_variable` from a name only the acting organization saves, or from another such variable (the petition's `te_pa_move_org`). A save in any other scope, through a parameter that makes the name, or at the top of a definition no readable call reaches, fails.

Its test holds a fixture of each forbidden form and each allowed one. It lands in slice A, before any verb that could need it, and the cultural majority's organization waits for it (§ 7.3).

Extended 2026-12-02 (#2258): the audit follows calls into vanilla's scripted effects, triggers and script values through the committed snapshot under the same rules, flagging at the mod's call site and failing closed on a vanilla event or a name it cannot read, and it reads every static modifier a state action or a verb adds or removes, failing on any line that acts by kind of people (and on a change of any law group whose laws' modifiers do). Its break-it review (#2262) extended it to the entities an action starts (a journal entry, a decree, a trait, an amendment, a building), to law groups whose laws' script acts by kind, to the organizations' own effects that are not verbs (held to (c)), and to what chooses an act's people: in a verb, a kill, a move or a radicalization reaches pops chosen by standing and the pop's own identity only, never narrowed by the movement's people, a religion, a homeland or a trait (condition 2 of § 13.3); a mass migration fails in a verb outright (§ 13.3 rejects it).

Changed 2026-12-02 on the owner's word: "The false positives aren't terrible if we can mark them as reviewed, so rare over-firing is not a problem, but if it is tuned to what we have but over fires on many new cases, we'll start ignoring it by habit, and then it is no longer useful." So a flag the owner allows is listed, with their words quoted and dated, in one reviewed list in the audit's module, which the report prints; still no comment in script suppresses a flag, and an entry that matches no live flag fails.

Clarified 2026-12-04 by the owner, after slices B1 and C had kept every law of a group that acts by kind of people out of the organizations' Demands (§ 21.5): "the rule I had ... was that you cannot deliberately target a specific ethnic or religious group - i.e. you cannot enact a 'expel the Jews' decision or destroy Mecca or the like. Having fascists unable to oppose minority protections is nonsensical at best and whitewashing at worst." A law names no people, so an organization may ask for a law of any group, in either direction; (b)'s and (c)'s law groups bind only script that changes a law or adds a modifier type named for one of their laws. The review of the same day held each kind to its own way on citizenship and minority rights: a minority's organization asks only for a broader law than the one in force, one whose program ranks peoples only for a narrower one (the breadth gate). The owner also ruled that day that an organization petitions only for laws that bear on the people it speaks for: a law "orthogonal to the reason for the organization" is not its Demand, though nothing forbids it (each type's law groups, `ORG_DEMAND_GROUPS`). The rule's statement and its history: `docs/systems/mod_systems/private_actors.md`, "The rule the identity bar serves, and laws".

## 14. The key by culture or religion (coordinator, decision 9)

The chassis refused the cultural and religious types (chassis § 7.1: "Cultural and religious types are never hosted", the generator's guard and its test), so its mirror is keyed by type: one movement of a type a country. Decision 9 reverses that refusal for the types that host a National organization. Four of them form **one movement a culture or religion** (§ 4.3): the cultural minority's, the slave revolt's, the religious minority's and the Muslim nationalists'. Keyed by type, two such movements would share one mirror and one would overwrite the other.

Three ways were weighed:

| Way | How | Cost | Verdict |
|---|---|---|---|
| **A key a culture** | the mirror's fields keyed `…_<type>_<culture>`, generated | 322 cultures and 15 religions × four types × the mirror's fields: tens of thousands of country variables possible, and a 322-branch dispatch at every write | rejected: the size, and every culture named in generated script (§ 13.4 (a)) |
| **Containers** | each organization's mirror a container parented to the country | none on the variable count; but a revolution's winner inherits variables and no lists (the chassis's reason for variables), and the restore reads country variables | rejected |
| **Identity slots** (this design) | N numbered slots a country; each holds the movement type (`te_pa_mai<n>_type`) and its culture or religion (`te_pa_mai<n>_who`, a scope read from the movement's own `culture` or `religion` link); the mirror's fields keyed by slot (`te_pa_mam_<field>_i<n>`) | the generated mirror write, read, clear and civil-war restore take a slot `N` (four effects, § 19); N × fields variables | **chosen** |
| **A limit** | one National organization of each of these types a country, for its largest movement | none beyond the type key | the trade-off: simple, but a country's second minority has no organization; kept as the fallback if slots fail slice C's checks |

**The slots hold the four largest.** The owner, 2026-12-01: "Good, as long as it is the 4 largest, I think this works." N = 4. At attach, a movement of a slot type looks for the slot whose type and `who` are its own (`culture ?= { this = prev.owner.var:te_pa_mai1_who }`, and so for each slot); found, it restores that slot's mirror (a waiting record of its own coming back). Otherwise the country's quarter ranks them (`te_pa_org_slots_rank`), reading every movement of a slot type above the founding floor:

- **A free slot** is taken by the largest movement without one.
- **With none free**, the largest movement without a slot challenges the smallest slotted one: a **waiting** record first (its movement gone, it reads 0), else the **live** organization of least support. It displaces it when its support is at least **1.25 times** the other's and at least **1 point (0.01) more**, at **two quarterly readings running** (`te_pa_mv_slot_chal_n`, on the challenger's movement, reset by a reading that fails), and the slotted one has held its slot **four quarters** at least (`te_pa_mai<n>_since`). A waiting record goes at the first reading.
- So two movements of like size never swap: within a quarter of each other neither moves, and a newly slotted one is safe for a year (§ 8.4's pattern, and the owner's standing default against switching back and forth).

**A displaced live organization** has its record closed, as at a suspend with nothing mirrored, and its slot's mirror cleared: its holdings go with the record (state marks it placed run to their end); a pledge lapses with no breach on either side; a running case, Sweep or talks close with no verdict; pressure it authored loses its author (§ 21.8); its ledger lines are marked gone and stay in the ledger, rendering from their copied name (§ 21.13). Its movement stays vanilla's and may challenge again (a new organization, a new name). **The player sees** line 369 on the old ("no longer among the four largest; its record is closed"), line 340 on the new ("organized"), a feed notice ("<Org> has lost its place to <New Org>"), the old row gone and the new one come. The pan-religious type of slice E shares the four slots. The types with one movement a country (the Hindu and Muslim nationalists, by their creation triggers; the pan-national types; the Cossacks) can keep the type key; S4 excludes every type with a selection trigger from type keys, so slice C keys the two nationalisms by slot too, and they rank with the rest.

**After a civil war**, the restore copies the slots with the type-keyed fields (the generated restore takes the slot list as it takes the type list). **A seceded country** starts with empty slots.

Unread: whether a stored culture compares equal to a movement's `culture` link (self-check `org_slot_key`: at the first restore by slot, OK when the slot's `who` equals the movement's culture, with both names in the log; fallback, the limit); whether two cultural-minority movements in one country take two slots (self-check `org_two_slots`); and that the slots end with the four largest (self-check `org_slots_largest`: at the first displacement, OK when no unslotted movement of a slot type then has 1.25 times the support of the smallest slotted one, the figures logged).

## 15. AI

No choice's effect depends on `is_ai` (the house rule: asymmetric outcomes through shared mechanics). The AI's own choices are the same buttons with weights.

**The organization's choices** (every country's, the player's too): its goal by § 10.6's pressures, its verb by its kit's weights at its stage, scaled by its voice's temperament (a forceful voice weighs Sabotage and Street Fight up; a cautious one, Demand and Rally), by its posture (Restrained weighs Resistance up), and its answer to Offer Terms by `te_pa_org_terms_value`: 30 + Favor × 0.5 + 15 if the offer takes up its Demand + 10 if recognized − (militancy − its Underground line) − 10 for the Vanguard flavor (power is its goal) − 20 if the government broke a pledge to it in ten years; accepted at 50 or more.

**An AI government** (`te_pa_org_ai_quarter`, at the country's quarter, one action a quarter across its organizations, the firms' pattern):

1. **The posture**, at the organization's yearly turn (where the chassis sets it), `te_pa_ai_posture` given an organization branch that replaces the firms' rules for it (so Dirigisme does not Favor an organization): Restrained at Underground and Armed unless its group is in government; Favored only where its group is in government and it is Moderate or Militant, or where its group leads the government (the "bad guys" case: a fascist government favors its militia, and pays the patron's blame).
2. **Vanilla's bolster and suppress** paired with the posture where vanilla allows it (suppress where Restrained and the speech law gives the capacity).
3. **An attack on civilians** (§ 13.3): within the window, Prosecute if possible, else Ban, else Protect; unless its governing groups include the organization's group, in which case it looks away and pays.
4. **Armed**: Offer Terms if `te_pa_org_terms_value` would be 50 or more; else Sweep if the police law allows and authority is spare; else Emergency Measures if two or more are Armed; else Prosecute if known.
5. **Underground**: Inquiry; then Prosecute once known; Offer Terms where its Grievance and lockout terms make most of its militancy.
6. **Militant**: Recognize a Union or National organization where its group is in government; ask Call Off the Strike while the Strike entry runs and Favor allows; Ban where the speech law makes it free and its group is marginalized.
7. **Moderate**: Recognize where its group is in government; nothing else.

The ladder's AI tuning is read from slice A's soak (§ 18): the share of organizations at each stage at 1900, 1936 and 2000, and the share of AI governments that end an Armed organization within ten years. The owner's tone for firms: a government that invests in the means should usually win.

## 16. Where it shows

- **The tab's Movements section** (S3): the row gains the organization's name over the movement's, its stage as a chip (Moderate, Militant, Underground, Armed, colored on Banking's ladder so that a worse stage never looks calmer than a better one), its militancy (the terms in the hover, adding up), and chips for Banned, Recognized, Pledge and In the Uprising.
- **The organization's page** (S3's movement page): a section "Organization" (name, archetype, stage and the lines to the next and back, the militancy's terms); "Holdings" (the firms' holding rows with the archetype's names); "Requests" and "The State's Actions" (the firms' button rows, each greyed with its reason); the movement's own bolster and suppress, read only, beside the posture.
- **Alerts** (`common/alert_types/te_pa_alerts.txt`): "An organization has taken up arms" (red, while any is Armed), "An organization has gone underground" (amber, three months after the change), "An attack on civilians" (red, during the six-month window).
- **The ledger**: lines 360 to 399 (§ 18 lists each slice's), with the movement's widgets.
- **A firm's card**: a press authored by an organization names it.
- **Events**: the stage changes up to Underground and Armed (`te_pa_org.1`, `.2`), the attack on civilians (`.3`, `.4`), a prosecution's verdict (the case's existing event with a new kind's text), and the organization joining and leaving an uprising (feed notices).

## 17. Tick cost

The movement probe: 1,329 movements alive in 1900 in 194 countries, 6.85 a country on average and 15 at most (`docs/testing/movements-probe.md`). The founding floor (3%, § 6.1) leaves the organizations a fraction of those (the 1900 soak counts it before slice A merges).

- **At the quarter**: about 18 terms read and summed, two counters, one comparison: below a firm's quarter (the firms' Boldness reads nine terms and the strength steps more). The terms that read the movement's activism and support are read once into scopes.
- **At the turn**: one goal, one verb; the attack on civilians iterates one state's pops only when it fires.
- **Monthly**: the uprising check (`civil_war ?= { }`) on each organization in the chassis's existing walk; the tolerance clock only while a window is open.
- **At the country's quarter**: one AI action, reading its organizations' rows.

The chassis's last soak's speed (0.62 s a game day over 1838 to 1900, chassis § 8) is the baseline, or S4's soak once it has run; slice A's soak runs the same fixture and reports the change, and a slowdown above 3% is a finding for a follow-up, not a gate on the merge (in-game checks gate no merge, CLAUDE.md).

## 18. Build order and slices (coordinator, decision 10)

The owner's order (2026-12-01, "That seems reasonable, I think it is a good plan"): the frame and every archetype designed now; the Union and the Vanguard or paramilitary built first; the National organization once its key by culture is solved; the Reform league after; and, from the owner's answers, the pan-religious type last (E). Each slice is one pull request (A in two), mergeable alone, on the chassis's S4. Every in-game check goes on the play-test list (`docs/testing/private-actors-playtest.md`, after the last item at build time; S4 takes 445 to 453) and gates no merge (the owner's rule of 2026-10-12); every engine fact the build rests on unread ships with a once-a-game self-check, `TE_SELF_CHECK OK|BROKEN <name>` with the numbers (the pattern of `te_debug_demog_pr_selfcheck_start` / `te_debug_demog.5`), named with its fallback in the list's Self-checks table.

### A1. The frame, with the Union under the debug switch

**Builds.** The generator's tables: `ORG_ARCHETYPE` for all 45 types with the exceptions' reasons, `ORG_FLAVOR`, `ORG_CIVILIAN_VIOLENCE`, the lines of § 8.3, the name parts and the deny list. The record fields of § 6.2, each in its mirror list. The founding floor on S4's attach. Militancy and its terms, the stages and their hysteresis, the stage change and its holdings' moves, the events `te_pa_org.1` and `.2` (their text by archetype through custom loc) and their notices. The uprising: the join, the freeze and the end (§ 9.2). The political-violence modifier. The state's actions of § 10.5 but Protect, with the organization's exposure value, and the `te_pa_sa_cost` conversion (the executive's read, chassis § 7.3). The requests Hold Back, Come Into the Open and Lay Down Arms. Organize and Rally. The AI quarter. The page's Organization, Holdings, Requests and State's Actions sections and the posture's three buttons (§ 21.14), the row's chips, the two stage alerts, ledger lines 360 to 368. **`pa_identity_audit`**. And the mechanics of § 21 that A1 needs: seeds and buying (21.1), the fields (21.2), the organization gate and the hosting guard (21.3), the verb choice (21.4), the organizations' law list (21.5), the case (21.6), exposure (21.7), the modifiers' stamps (21.9), suspend and rule-off duties (21.12), names' rendering (21.13), the posture buttons and Standing (21.14), the ledger block (21.20) and the probe's counters (21.21). `MA_HOSTED` stays empty: the Union is hosted only while `te_pa_ma_debug_on` is 1, the chassis's pattern, so nothing reaches a player until A2.

**What the player sees.** Nothing on `main` (the debug switch is 0).

**In-game checks** (a debug build, Britain on the 1900 fixture): the Union forms at the floor and is named; militancy's terms add up in the hover; a stage change fires its event and moves its holdings; each state action greys and prices as § 10.5 says under two speech laws; a ban forces Underground; the AI quarter acts.

**Self-checks.** `org_stage_moves` (the first stage change: OK when the two readings and the line agree with the change, the numbers logged); `org_joins_uprising` and `org_took_power` (§ 9.2).

**Tests.** The mapping: all 45 types mapped, every exception with a reason, no type mapped by the default rule that the table lists as an exception. Militancy: a Python model of the terms with § 8.1's worked readings as cases, and the base table's order within each archetype held by a test. Hysteresis: a model run over sequences (56, 54, 56 stays; a fall needs four quarters). The names' deny-list test. The audit's fixtures. The reach test's field classes. Ledger codes unique.

**Scripted effects, for the record:** about 28 (the case's monthly step and the rule-off clear beside: the founding, the name draw, the quarter, the stage set, the holdings' move at a stage change, the month's checks, the uprising's end, the state actions' refresh, an effect for each state action (Inquiry, Recognize, Revoke, Ban, Lift the Ban, Prosecute, Sweep, Emergency Measures on and off, Offer Terms: 10), the case's end for the new kind, the exposure roll, the three requests, Rally, the AI quarter, the self-checks).

### A2. The Union's kit and the contest with firms

**Builds.** `MA_HOSTED = ("movement_labor",)`. The turn's goal and verb choice for an organization. Drive, Strike, Boycott, Sabotage and Assassinate. The petition kind `org` with its three asks (the declared move's frame opened to a movement actor: `te_pa_actions_clear` in S4's suspend, the sides and the petition box converted; chassis § 7.3, the "S5" row of its seams table). The shared requests and Call Off the Strike (Favor's sides converted). Campaign (`te_pa_cm_pick` converted). Talks (§ 10.8). The firms' hooks, `te_pa_org_hit`, the rivals' author kind, and the rivals' keys for `org` and `cell` (§ 21.8). Labor's Share. The Union's holdings' names and its law ceilings. The player guide's section (§ 20).

**What the player sees.** A Union in every country whose labor movement has 3% support: its row and page, its ladder, its strikes at a harsh firm's seat, its petitions for labor laws, the requests a government can buy, the state's actions against it, and the Workforce chain now answered.

**In-game checks**: a strike marks a firm's seat and the firm's Labor Peace rises; strikebreaking presses the Union's locals; Call Off the Strike eases the Strike entry; a petition for a labor law opens, is answered and is kept; an assassination of an employer kills the character and replaces the executive.

**Self-checks.** `org_strike_seat` (at the first strike: OK when the firm's `te_pa_p_labor` rose by the strike's term).

**Tests.** The reach test passes with the converted modules; the workforce tests gain the hooks' cases; the requests' prices.

**Scripted effects, for the record:** about 20 (the rivals' fade for the two keys beside: the turn's choice, five verbs, the hooks, about four for the petition kind's answers, three conversions, Call Off the Strike, four for the talks: open, a round, settle, break off).

### B. The Vanguard or paramilitary

**Builds.** Hosts its 17 types. Street Fight (and the Union's, against a paramilitary), Expropriate, Attack, Sabotage of infrastructure, Assassinate of leaders, and of the ruler or heir (§ 10.10: its chance, success, failure, the year of public anger, the events `te_pa_org.30` to `.32`, the AI's answer, `org_regicide_succession`; the National carriers take it in C). The Paramilitary's open militia. The Favored rival rule by flavor. **Violence against civilians**, with D1 to D6, its window, Protect, the events `te_pa_org.3` and `.4`, its alert, and the AI's step 3. The March (§ 10.9). The cultural majority's organization, after the audit (A1) has merged.

**What the player sees.** Socialist, communist and anarchist organizations that build cells and take up arms under lockout; fascist and reactionary leagues that march and fight the unions; dynastic circles that plot; and, rarely, an attack on the country's most discriminated people, with its costs laid out.

**In-game checks**: a street fight presses the target's holding; an expropriation takes from the treasury and is exposed; the attack's event names the state and the costs; the costs fall on the tolerating government and not on the acting one.

**Self-checks.** `org_flight_abroad` (the receiving state's pop of the victims' culture grew by the moved share; fallback, no flight, and D1 counts the deaths alone); `org_victims_by_standing` (a week after the first deed: OK when the state's pops at acceptance 40 or more are within 0.1% of their size before it and the victims' fell by about the deed's share, both logged).

**Tests.** The audit passes on the verb; a fixture verb that names a culture fails it; the downsides' sizes against the five-year table.

**As built, B1 (2026-12-03).** B is built in two parts. **B1** hosts sixteen of the 17 types (`ORG_VANGUARD_B1`) and builds Street Fight (the Union's at Armed), Expropriate, Attack, Sabotage of infrastructure, Assassinate of leaders and of the ruler or heir (§ 10.10, with its events, the AI's answer and `org_regicide_succession`), the March (§ 10.9) and the Favored rival rule by side (§ 11.2: the left, the Union and the Vanguard flavor, against the Paramilitary flavor; the Legitimist on neither side). The goal 305 Power is the Vanguard or paramilitary's alone. **B2** is the violence against civilians (D1 to D6, its window, Protect, the events `te_pa_org.3` and `.4`, its alert, the AI's step 3, the self-checks `org_flight_abroad` and `org_victims_by_standing`) and the cultural majority's organization. Where B1 departs from the text above: the year of public anger is a stamp on the organization (`te_pa_org_anger_until`), not on the country, since its prices are the actions against that organization; it halves a Ban's cost and waives its legitimacy, halves Prosecute's cost and adds 20 to its chance, and counts a Sweep as half against the police's capacity, but leaves Emergency Measures' price as it is (a country-wide action whose cost is not one organization's); a head of state killed takes the mod's own `te_pa_org_regicide_shock`, a copy of vanilla's `assassination_success_modifier`, so the rule's teardown can remove it. The Demand's law list grows by each law a hosted type's ideology approves, less every law group that acts by kind of people (§ 13.4), and four name parts that formed real parties' names were renamed.

**As built, B2 (2026-12-03).** B2 hosts the cultural majority's organization by type (`ORG_VANGUARD_B2`; `MA_HOST_WAITS` is now empty) and builds the attack on civilians with D1 to D6 (slice C's D6 among them), the six-month window and its verdict on the country, Protect, the events `te_pa_org.3` and `.4`, the alert, the AI's step 3, the self-checks `org_victims_by_standing` and `org_flight_abroad`, and the ledger's 450 to 453 (`te_pa_orgv_b2_values.txt`, `_triggers.txt`, `_effects.txt`; `private_actors.md` § Organizations, "The attack on civilians"). The figures are § 13.3's. Where B2 departs from the text above, and why:

- **One window a country at a time.** § 21.19 keeps one set of window variables on the country, so while a window runs no organization of that country attacks (`te_pa_orgv_can_deed`); the next deed waits for the verdict.
- **D1's cap is two variable lists, not a count.** A kin country holds `te_pa_deed_rel_1` and `_2`, the countries a tolerated deed has counted against it once and twice, since one country's count against several others needs a list. A country counted twice takes neither a verdict's −15 nor a later deed's −5, so the −40 bounds the at-deed −5 as well.
- **D2 is re-added for 1,642 days** at the verdict (five years from the deed, less the window's 183), since `add_modifier`'s `days` takes a literal.
- **The flight.** Enslaved pops do not flee (`move_partial_pop` would free them); a destination needs a capital. The neighbor "whose law of citizenship accepts it best" is ranked by the law alone (Multicultural, then Cultural Exclusion, then any bordering country, the most populous within each): the identity audit lets a country chosen through a pop's people be tested only for kinship, and the neighbor's walk reads no people at all. A victim with no destination still counts its kin for D1.
- **The text.** `.3` names the country the largest group fled to (`te_pa_c_deed_dest`, the destination of the largest victim pop that moved), not every destination. The audit first forbade even that, since a country chosen through the victims' people could only move pops and change relations; on the owner's word (2026-12-03, above, § 13.4) it now lets such a country be stored on the home country for the text alone (`CHOSEN_TEXT_VARS`), and fails a script read of it. `.4`'s title names no state, and its text names the state's region, since the state may have changed hands in six months; it names the author from the country's copy of its name, since the author may have disbanded. The picture is `unspecific_politicians_arguing` (condition 5: no picture of the deed).
- **The alert** shows while the window runs and nothing has been done (`te_pa_c_deed_acted` 0), not for the whole window as § 16 says: once the government has acted there is nothing left for it to do. Its icon is derived from `org_armed.dds` until a painted one is made.
- **The verdict's line** (452 or 453) is written only where the author still stands; the costs land either way.
- **The AI's step 3** runs at the quarter after step 2's pairing and before steps 4 to 7, and also in a quarter with no organization left but a window open. It skips an author Favored at the deed: the costs fall whatever is done, and step 1 Favors only where the author's group governs, where step 3 looks away in any case.
- **The self-checks** read within the deed's own effect, not a week later: a pop's size moves at once, and a census a week on has moved for other reasons. Neither reads a verdict under 1,000 victims, nor `org_victims_by_standing` with no spared pop, so OK cannot be a false pass.
- **A revolution won inside the window** loses the kin list (a variable list is not inherited); the verdict lands with no kin to count.
- **Protect's authority** is one untimed `te_pa_osa_protect_auth` (`country_authority_cost_add` 1) multiplied by 50 a protected state at `te_pa_osa_refresh`, the one site, as a Sweep's capacity is held. Its button sits beside Emergency Measures on every organization's page, and its hover lists what tolerating would cost (§ 13.3's "the page's hover").
- **Invest Here** is closed to new requests for a state under `te_pa_org_unrest`; an investment already asked for runs on.

The attack's text and costs have not had the owner's read, which § 22 asks for before B merges ("the owner reads every line of it"): the PR asks for it, and play-test item 572 reads the text again in the game.

**Scripted effects, for the record:** about 21 (the regicide's success and failure beside: five verbs, the deed, the flight's destination, D1 to D6 an effect each, the window's verdict and its at-deed half, Protect, the March's three options).

### C. The National organization and its key

**Builds.** The identity slots (§ 14): the generated mirror write, read, clear and restore by slot, and the slot's assignment. Hosts its 11 types. Disobedience; Parallel Administration; Assassinate's ruler-or-heir branch for the National carriers (§ 10.10); Boycott and Sabotage of an outsider's concession; the concession's Trouble term; Autonomy; Recognition for it; `[Who]` names; D6 made live. The generator's guard and its test reworded (the slot types hosted through slots, never by type key).

**First task**: count, on the 1900 and 1936 fixtures, the movements of the slot types a country and their support (a probe setup; S4's debug host does not host them), to read how far the fourth largest stands from the fifth, which sets the margin and confirms N.

**What the player sees.** A national council for each organized minority, from petitions to boycotts of outsiders' concessions, to tax refusal, to an insurgency in its homeland; and a government's choice of whether to recognize it.

**In-game checks**: two minorities' organizations in one country, each named by its people; `[Who]` renders.

**Self-checks.** `org_slot_key`, `org_two_slots`, `org_slots_largest` (§ 14).

**Scripted effects, for the record:** about 11 (the four slot effects, the ranking, the assignment, the displacement, Disobedience, Parallel Administration, the concession's Boycott and Sabotage).

### D. The Reform league

**Builds.** Hosts its 15 types. The press holding (the Politics walks' presses converted: the rest of the chassis's "S5" row). Boycott of a firm that funds against its Demand; Disobedience in the capital; the Civil Rights entry's exclusion.

**What the player sees.** Abolitionist, liberal, feminist and other leagues that petition, campaign and print, and rarely march or break windows.

**Scripted effects, for the record:** about 3 (the presses' conversion, two; the firm Boycott).

**As built, D (2026-12-09).** D hosts the league's types (`ORG_REFORM_D`) and builds its Boycott, its Disobedience in the capital, Sabotage and Attack opened to it, the press holding on an organization, and the Civil Rights entry's exclusion (`private_actors.md` § Organizations, "The Reform league"; modeled in `test_pa_orgv_rl.py`). Where D departs from the text above, and why:

- **Sixteen types, not fifteen.** The Technocratic Movement, which the mod added on 2026-12-04, falls to the league by the default rule. Its attraction modifier and the environmental movement's are registered here, since neither vanilla nor the mod had them and a local's modifier needs its type's. The minority rights league holds no locals (`LC_NO_LOCALS`): a local raises its own movement's attraction, and that movement's is a modifier by kind of people, which the identity audit pins.
- **The league's two Militant verbs have names of their own** (`boycott_rl`, `disobey_rl`), so the Union's Boycott and the National organization's Disobedience, with their lines and notices, are left as they were. The Demand's list (301) is Demand, Boycott, Disobedience, Campaign, Rally; Resistance's (304) tries the league's Disobedience before the shared one, so a league never writes the National organization's lines.
- **Boycott runs only while its country enacts the league's Demand**, at the firm whose open side money is against that law and spends most on it. With no law being enacted there is no firm "against its Demand" to name: the firms' sides are read on the law in enactment alone (§ Politics at Home). Its hit is the Union's (`te_pa_orgv_boycott_hit`), line 444, and its local at the firm's seat counts as the Union's does.
- **Disobedience is slice C's tax refusal in one state, the capital**, once in two years; line 445 and the notice "Tax Strike".
- **The AI recognizes a league at Moderate only**, as § 15 step 6 has it: that step names the Union and the National organization at Militant, and D leaves it so.
- **The press** is the firms' holding on the league: seeded free at the firms' starting strength while the league is Moderate or Militant and the firms' speech rules allow a press (none under Outlawed Dissent, none for a Restrained league under Censorship), stepped on the firms' ceiling with its Demand as the law at stake (1 while it holds one, 2 while its country enacts it), closed at the fall to Underground and taken off its country's list of presses when its movement disbands. A closed press reopens no sooner than five years on (`te_pa_press_again`, mirrored for a revolution's winner). What it does: the league's campaign money counts up to 25% more, and, while the Demand is enacted, each firm spending against it is up to 30 more likely a year to be exposed. No firm's press war picks a league's press; the war is between firms.
- **The Civil Rights entry's exclusion** has four parts: the turn drops a Demand for a law the entry settles; the generated choice of a Demand passes over those laws; the overmighty far end keeps the rung it had where the far end is one of them; and the league's Rally does nothing while the entry runs.
- **Ledger** 444 and 445; 446 to 449 stay free.

Scripted effects, for the record: six (the press's quarter and end and its rivals' fade, empty; the league's Boycott and the hit it shares with the Union's; the league's Disobedience).

### E. The pan-religious organization

**Builds.** The new movement type of § 7.5 (its definition in `common/political_movements/`, its ideology, its pop support factor, its loc), mapped to the National organization's Faith flavor and keyed by slot; its flavor column (its states, its reach to foreign firms' holdings); its names; its row in `ORG_BUILT`.

**What the player sees.** A faith's movement across borders and its organization, from congresses and schools to an armed wing that strikes the state and foreign firms.

**In-game checks**: the movement forms in a country where a spread faith is 10% and not where it is not; its organization takes a slot by size; `[Who]` names the faith.

**Self-checks.** `org_pan_religious_forms` (once a game, at the first such movement: OK when its religion is at least 10% of the country and of two other countries, the figures logged; fallback, the creation trigger tightened to the state religion's neighbors).

**Tests.** The type's definition parses and names no faith; the deny-list test covers its parts with every religion's name.

**Scripted effects, for the record:** about 2 (the reach to foreign firms' holdings; the support factor's reading is a trigger and values).

**As built, E (2026-12-09).** E adds `movement_pan_religious` (`common/political_movements/te_pan_religious_movement.txt`), `ideology_pan_religious_movement`, the support factor `movement_support_te_country_of_the_faith` and its loc, maps it to the National organization's Faith flavor (`ORG_FLAVOR_N` 4) as a slot type keyed by religion (`ORG_FAITH_E`, in `ORG_BUILT`; movement number 47), and builds its states, its reach, its names and the self-check `org_pan_religious_forms` (`private_actors.md` § Organizations, "The Faith flavor"; modeled in `test_pa_org_faith.py`). Where E departs from the text above, and why:

- **Its reach to foreign firms' holdings is the concessions.** A firm's works, seat and towns stand in its own country, so the only holding of a firm headquartered abroad in one of its states is a concession. Its Boycott and Sabotage of a concession are the National organization's, aimed at its states, and its Attack, landing on a state where a concession stands, strikes the concession too, through the Sabotage's own strike (`te_pa_orgv_c_cn_strike`, lines 441 and 442, no notice of its own).
- **It disbands at 8%, not 10%.** It forms where the faith is 10% of two other countries and disbands once fewer than two hold it at 8%, the gap vanilla's religious minority keeps (10% to form, 8% to disband) so a faith on the line does not form and disband month by month.
- **Its support's figures** are the religious minority's with a lower base: 3, poverty up to 10, clergymen 25, discrimination by vanilla's formula, so a state religion's movement does not take every pop of the faith. Its revolution is possible where the faith is the state religion, its secession where it is not and a state holds the faith at 10%.
- **Part 42 is "Unity Congress"**, not "Unity League": the deny-list test, with every religion's name, flagged "Catholic Unity League" and "Muslim Unity League" (the Catholic League's and the Muslim League's words and one more). The test renders the Faith parts with religion names alone ("Irish Volunteers", a culture's name before a Faith part, was a false hit).
- **The Demand lists Religious Schools** (`ORG_DEMAND_LAWS`, law 206): its ideology strongly approves it. The list is shared, so the modernizers' education candidate also reads it where a country has no schools.
- **The National organization's unflavored kind tests flavor 0** in the generated chains, so a chain that tests it before the Faith kind does not take the Faith organization.

Scripted effects, for the record: two (the shared concession strike, and the self-check).

### Later

Each needs a design of its own, not room: the transnational layer (safe havens abroad, diasporas funding home organizations, extradition, foreign sponsors, co-religionist states funding a pan-religious organization); revisiting whether the pan-religious organization carries violence against civilians (the owner: "we can revisit later if it feels wrong"); a church archetype for the state religion; a firm hiring a paramilitary against a strike (a new channel, § 11.2); an assassin's trial. Organizations of a movement type the mod adds later are a row in the mapping and nothing else.

## 19. Scripted effects: the estimate, for the record

**What changed.** Decision 10 asked for each slice's budget in two sizes, the present one and one for a game without the load line. The line is gone on vanilla 1.15.3: the re-measure of 2026-12-01 (issue #2237) loaded the game at 7,200, 8,195, 16,390, 40,000 and 70,000 scripted effects in all, the effects past the old line running their own bodies and the mod's own effects reading right at every size. So the slices above are written at the size the design wants, not at the size the 570 spare effects of `6eb13c3ca` allowed (which would have been about 49 in all). The budget tool (`scripts/analysis/scripted_effect_budget.py`) will count against 70,000 (a PR is being made). A kit's verb may be a hand-written effect where that reads better than generated data; a parameterized effect is still preferred where a family of effects differs only in a key (good practice, no longer a constraint). The figures below are estimates for the record, with no cap to argue; what bounds the design is the tick (§ 17) and the player's attention.

| Slice | Scripted effects (about) | Running total |
|---|---:|---:|
| A1 | 28 | 28 |
| A2 | 20 | 48 |
| B | 21 | 69 |
| C | 11 | 80 |
| D | 3 | 83 |
| E | 2 | 85 |

What the larger size did not take, though nothing now stops it: the Union's locals as a holding on each state, as a firm's works (the strike lands at a firm's seat already, and a map of locals would double the works' bookkeeping and cost tick); an event chain for each civil-disobedience campaign (the Reform league's rarity makes it thin); and the items under Later, which need designs of their own.

## 20. The player guide

Slice A1 changes nothing a player sees. When A2 lands it adds a section to `docs/player_guide/07-social-movements.md`, "Organizations and militancy": what an organization is, the four stages and what moves them, what a government can ask and do at each, the Union's strike and its contest with firms, and the costs of looking away from an organization's violence (one paragraph). `03-economy.md` § Private actors, "The workforce", gains one sentence pointing to it. Each later slice adds its archetype as a row of the section's table and a sentence where its peers sit, matching the depth already there (CLAUDE.md, "Current means accurate, not exhaustive"). Per-verb numbers stay in tooltips.

## 21. Mechanics in detail (settled after the builder check)

A fresh agent read this document as the engineer who must build it and asked 47 questions. The designer-level answers are here, each under its topic; the owner's are in § 26. Every number is a first guess (mine).

### 21.1 Holdings: seeds, buying, and what strength does

- **Seeds.** `te_pa_strength_buy` buys only a holding above 0, so each key is seeded, not bought: `org` 10 at founding; `cell` 5 when it first opens (or half of `org` at a fall to Underground, where that is more, § 8.5); `arm` 5 when the Paramilitary's opens at Militant, 10 when any wing opens at Armed. A seed costs nothing; the ceiling and upkeep take it from there. Changed by A1a's review: the holding that keeps the organization alive (`org` while open, else `cell`) never wears below half `org`'s seed, and a return from Underground reopens `org` at the larger of half the cells and its seed.
- **Buying** is the quarter's, as a firm's: `te_pa_ma_quarter_one` gains `te_pa_strength_step` for the three keys (the chassis left it out because a movement had no holdings), after the stage is read (§ 5). `te_pa_strength_buy_order` and the trend gain an organization's branch under the kind gate (`te_pa_is_ma`): Moderate `org`; Militant `org`, then `cell` (Vanguard) or `arm` (Paramilitary); Underground `cell`, then `arm` (Paramilitary); Armed `arm`, then `cell`. Prices and upkeep on the firms' curve, with base prices `org` as the press's, `cell` and `arm` as the cartel's (secret), values in `te_pa_org_values.txt`. **Organize is not a turn's verb** (§ 10.3).
- **What strength does.** Each holding's **reach**, `te_pa_org_reach_<h>` = strength ÷ 50, held to 0.2 to 1.5, scales what the organization does with it: `org` scales Rally's attraction, Drive's pressure step, Strike's Labor Peace term and throughput cut, Boycott's cuts, Disobedience's tax cut and the petition's weight in the frame's AI lean; `cell` scales secret Strike and Drive, Expropriation's take and Parallel Administration's tax cut; `arm` scales Sabotage's and Attack's sizes and multiplies Assassinate's success chance. The deed of § 13.3 is not scaled (its sizes and rarity are fixed). A Sweep, a won case or a street fight that cuts a holding cuts what the organization can do.

### 21.2 The record's fields, complete

Beside § 6.2, each classed for the mirror (lasting unless marked; every month stamp in `MA_MONTH_STAMPS`):

| Field | Meaning |
|---|---|
| `te_pa_org_cell_known`, `te_pa_org_arm_known` | stamps: the month each was last exposed (known for three years) |
| `te_pa_org_sweep_until` | stamp: a running Sweep's end |
| `te_pa_org_repress_pts` | the fading part of `repress` (Sweeps, cases, Send Troops), points that fade 5 a year at the turn |
| `te_pa_org_convict_month` | stamp: the last conviction (the `convict` term, the wing's hold) |
| `te_pa_org_hold_until` | stamp: Hold Back's end |
| `te_pa_org_recog_fv_month`, `te_pa_org_terms_month`, `te_pa_org_assn_month`, `te_pa_org_march_month` | stamps for the once-in-N rules |
| `te_pa_org_deed_month` | stamp: its last attack on civilians |
| `te_pa_org_broke_month` | stamp: the government's last broken pledge to it |
| `te_pa_org_attack_month` | stamp: its last armed attack (§ 9.1) |
| `te_pa_org_free_ban_until` | stamp: the year after a defeat in which a Ban costs no legitimacy |
| `te_pa_org_strike_firm`, `te_pa_org_strike_until` | the firm it strikes and the strike's end (derived and a stamp) |
| `te_pa_org_demand` | its Demand's index in the organizations' law list (§ 21.5), derived at each turn |
| `te_pa_org_slot` | its identity slot, 1 to N (slice C) |
| `te_pa_org_talks_*` | the talks' round, asks and stamp (§ 10.8), lasting while talks run |
| `te_pa_mai<n>_since` (country), `te_pa_mv_slot_chal_n` (on a movement, not a record) | a slot's month taken, and a challenger's readings past the margin (§ 14), slice C |
| `te_pa_c_outrage_until`, `te_pa_c_regicide_month`, `te_pa_c_new_ruler_month` (country) | the year of public anger after an attempt on the ruler or heir, and the self-check's stamps (§ 10.10) |
| `te_pa_rv_org`, `te_pa_rv_org_by`, `te_pa_rv_org_by_k`, `te_pa_rv_org_known`, and the same for `cell` | rivals' pressure on its holdings (§ 21.8) |

On the country (not on the record): `te_pa_c_emergency` (a stamp while Emergency Measures stand), `te_pa_c_armed_n` and `te_pa_c_banned_n` (counts the refresh writes for the alerts and the ban's legitimacy), the deed's window (§ 21.19), and, with slice C, each slot's `te_pa_mai<n>_type`, `_who` and `te_pa_mam_sup_i<n>` (its support at the last sync, so a waiting record's size can be compared at eviction).

### 21.3 Which types run the organization's logic

S4 as merged (#2244) hosts, under its debug switch, the 38 types a country can hold only once and that are not cultural or religious (`MOVEMENT_MONEY_EXCLUDED`), and never a type with a culture or religion selection trigger (`Plan.ma_keyed`, read off the parsed types); it hosts nothing on an uprising while its war runs. So the organization's logic reads its own gate, `te_pa_gen_org_built`, generated from a list that grows a slice at a time (`ORG_BUILT`: A labor; B the 17; C the 11; D the 15; E the pan-religious type). A type hosted under debug outside it is a chassis actor with no organization (no militancy, stages or verbs). A separate hosting guard, `MA_NEVER_HOSTED` (the state church's type), takes over from `MOVEMENT_MONEY_EXCLUDED` as the hosting guard, which stays the firms' movement-money list (so firms never fund the supremacist movement): B lets the generator host the cultural majority by type key; C hosts the `Plan.ma_keyed` types (the cultural and religious minorities, the slave revolts, the Hindu and Muslim nationalists) through the slots, which is what S4's guard and its message point to ("which the organizations design ... will give").

### 21.4 How the verb is chosen

As a firm's: the goal is scored and held (§ 10.6), its temperament weighting the goals (`te_pa_org_w_<g>`: Force raises Resistance, Power and Defend Its Own; Boldness raises the Demand and Labor's Share), and the turn takes the **first open verb that passes** in the goal's ordered list for its archetype and stage (`ORG_GOAL_VERBS`, generated). The two rare verbs carry their own roll in their own condition (a fresh `random`, not `te_pa_goal_chance_roll`): Assassinate passes 10% of the time it is open, the deed 20%.

| Goal | Its verbs, in order |
|---|---|
| 301 The Demand | Demand (petition), Campaign, Rally |
| 302 Recognition | Recognition (petition), Rally |
| 303 Growth | Rally, Drive (Union), Expropriate (Vanguard) |
| 304 Resistance | Disobedience, Street Fight, Attack, Sabotage, Terms (petition) |
| 305 Power | Assassinate, the deed (its carriers), Attack, Sabotage, Expropriate, Street Fight, Rally |
| 306 Labor's Share | Strike, Drive, Boycott, Sabotage, Assassinate |
| 307 Autonomy | Parallel Administration, Disobedience, Boycott, Attack, Sabotage |
| 308 Defend Its Own | Street Fight, the deed (its carriers), Assassinate |

A verb not in the organization's kit at its stage is skipped. Autonomy's pressure is in bands, since `state_cultural_acceptance` is a comparison: 60 where its people's acceptance is below 40 in any homeland state, 40 below 60, 20 below 80, else 0; for a faith's organization the same by `state_religious_acceptance` in the states with most turmoil; 0 for the pan-national types and the Cossacks, whose Demand carries their cause.

### 21.5 Petitions and the organizations' law list

- **A list of their own.** Organizations' Demands index a separate, append-only list, `ORG_DEMAND_LAWS` (`te_pa_gen_od_law_n`), not the firms' `LAW_TABLE`, so no firm gains a stance row on suffrage or citizenship. A1 builds it with the Union's laws (Labour Associations, labor rights, children's rights, ministry of labor: the groups the Union's ideology ranks) and each later slice appends its types' most desired laws, read from the ideologies (`game/common/ideologies/`); a test holds it append-only, so no `COMPATIBLE_VERSIONS` entry is needed. A Demand whose law is not in the list scores 0 (goal 301 passes to the next).
- **One petition at a time.** Organizations share the declared move's one slot a country with firms (the player answers one thing at a time), ranked by the same goal score (0 to 100), and the country-wide five-year wait between petitions for a law binds a Demand too.
- **The AI's lean.** Ask 1 as kind 3's (the governing groups' stance on the law). Ask 2, Recognition: grant where its group is in government, or where it is Militant and the governing groups' stance on its Demand is not below 0; else refuse. Ask 3, Terms: the talks' rules (§ 10.8).
- **Offer Terms' content** is the organization's, stated in the talks' first round (§ 10.8); the government chooses only what to drop.

### 21.6 Prosecute's case

The organization's case is its own, `te_pa_org_case_*`, on the firms' arithmetic (a twelve-month clock, the chance of § 10.5) but with month stamps (no `days =` on a movement, chassis § 7.4), no `te_pa_fv_sued` and no good's note, and its monthly step in the chassis's movement walk (§ 5). Pressing the court applies as for firms (authority bought against the court's share); the "Connections in court" term reads the organization's Connections.

### 21.7 Exposure and authorship

The organization's exposure is rolled at its yearly turn for each secret holding (`cell`; `arm` but the Paramilitary's open one), at its chance (§ 10.5), and at a Sweep's start at the chance +40. An exposure stamps the holding known for three years, opens Prosecute and Sweep against it, writes a ledger line, and names it as the author of every secret act since its last exposure (a secret Strike, Drive, Expropriation, Sabotage or Attack, and its secret campaign money, which rolls this chance). An open Paramilitary wing is always known.

### 21.8 Rivals' pressure on an organization's holdings

The rivals' module gains `org` and `cell` as keys (`te_pa_rv_v_`, `_reach_` and `_cut_` generated for them), the cut in both ceilings (§ 6.3). Steps: Drive 10, Street Fight 10, a firm's strikebreaking 5 (a Workforce act; it does not use the firm's one rival attack a year, `te_pa_rv_again`). Pressure on an organization fades at its yearly turn (`te_pa_ma_turn` calls the rivals' fade for the two keys), with the firms' ledger lines for pressure under the kind gate. When a movement is suspended, its authorship is cleared from every firm's `_by` field (the pressure fades as any).

### 21.9 Modifiers on a movement

Whether a timed `add_modifier` expires on a movement is unread, and a timed variable does not (chassis § 6). So Rally's attraction and the ban's backlash are **untimed** modifiers with an end stamp on the record, removed at the organization's quarter when the stamp passes (`te_pa_org_quarter`, their one refresh site).

### 21.10 The National organization's people

| Types | Its people | Its states | `[Who]` |
|---|---|---|---|
| cultural minority, slave revolt (slots) | the movement's `culture` | its people's homeland states | the slot's culture |
| religious minority, Muslim nationalist, Hindu nationalist (slots: § 14 keys the two nationalisms by slot) | the movement's `religion` | the three incorporated states with most turmoil | the slot's religion; the Hindu nationalists' by `$movement_hindu_nationalist_short$` |
| pan-religious (slots, slice E) | the movement's `religion` | the three incorporated states with most turmoil where the faith is at least 10% | the slot's religion |
| pan-national types, Cossacks (type) | its cause | the three incorporated states with most turmoil | `$short$ <part>`, no adjective ("Cossack People's Council"); for the pan-national types, as built, the cause's adjective (`ORG_WHO_NAMES`, "German National Union"), since their short names end in "National" |

"Its states" is where Disobedience, Parallel Administration and Attack land, and where the concession's Trouble term reads (a state test on its movement's own culture, `is_homeland`, or none).

### 21.11 Emergency Measures

Its legitimacy cost is flat while held. It lapses six months after no organization of the country is Armed (a line says so). The anti-terrorism decree is not Emergency Measures: it adds 10 to the exposure chance in its state (§ 10.5).

### 21.12 Suspend, rule off and back on

- **Its movement disbands** (S4's suspend): the record waits as any; state marks and timed state modifiers it placed run to their end (on states they expire); the country's counts and modifiers drop at the next refresh; interest-group approval modifiers run to term; pressure it authored loses its author (§ 21.8); a running case, Sweep or talks close with no verdict; a pledge's stamp is kept in the mirror; Rally's and the ban's movement modifiers go with the movement.
- **Rule off**: `te_pa_teardown` removes the organizations' rows, alerts and country modifiers (Political Violence, the ban's legitimacy, Emergency Measures) with the firms'; records, mirrors and stamps stay. **Rule on**: `te_pa_resume` moves every organization stamp by the months off (`MA_MONTH_STAMPS`), and the country's window and Emergency stamp with them; the refresh rebuilds the country modifiers. `test_rule_off_teardown.py` gains the organizations' modifiers.

### 21.13 Names in detail

- **Era** by the parts table's own columns (`ORG_NAME_PARTS`: each part with the archetypes it serves and `from_year`, `to_year`), read against `game_date` at the draw.
- **Short names**: the generator writes `te_pa_org_short_<type>` for every type: `$movement_<type>_short$` where vanilla has one, and a mod key where it has none (the Carlists and the Miguelists); a test fails on a hosted type whose short key does not resolve.
- **Stable**: the part is an index into one append-only list of parts (a test holds it), so a reordered list or a remapped type renames nothing.
- **Rendering**: rows read their movement; a **ledger entry** copies the name's pieces when written (`te_pa_l_oname`, the part; `te_pa_l_mvn`, the type's generated number for the short name; `te_pa_l_country`; `te_pa_l_who` for `[Who]`), so a line of a disbanded movement still renders. Loc reaches them through container custom loc nested in the line's text, as the ledger's `GetCustom('te_pa_ledger_law')` already is. **Events and notices** have no proven route to a container: A1's debug check reads one (a saved row scope in the event's loc); fallback, events name the movement ("the Labor Movement's organization").

### 21.14 Posture buttons and Standing

A1 adds the posture's three buttons to the organization's page (the firms' `te_pa_posture_*_sgui` with the row; the chassis left the movement page's posture read only). An organization's Standing has its own neutral value, `te_pa_org_stand_neutral`: 50 + its support × 100 (at most +20) + recognized 15 + its group in government 10 − banned 30 − convicted 15 (fading over three years) − Armed 20, held to 0 to 100; Standing drifts to it as a firm's. It sets `te_pa_sa_cost`'s scaling and takes a lost Prosecute's +10.

### 21.15 Dues, outrage, hardship

- **Dues** take one factor, 0.5, while any of banned, Underground or Armed, or suppressed holds: never stacked.
- **Outrage** adds: each harm adds its points to `te_pa_org_outrage`, held to 30, which fades 1.5 a quarter (30 to 0 in five years).
- **Hardship** (Union and Vanguard): +5 in a downturn or panic; the Union +2 a harsh company town at home, −2 for a year after a firm's welfare or a state's arbitration, −2 while Keep the Peace runs; the sum held to 0 to 10 (A2a's review). Arbitration's Favor +5 to the government is counted once (the Arbitrate row of § 11.1).

### 21.16 The uprising's end in script

- **Found by the walk.** At the monthly walk, an organization with `te_pa_org_cw` 1 whose movement reads no civil war is resolved: its country continued (the shared layer's `var:te_cw_rebels_won` 0 or no war won by an uprising) → the defeat of § 9.2. With two wars, each organization resolves by its own movement's link.
- **A waiting record.** Where the government won and the movement is gone, the defeat is written into the mirror by the generated per-type write (`te_pa_gen_ma_type_do`), as fields the next attach restores.
- **Took power.** `var:civil_war_type_var` is a type scope: a generated dispatch from a type scope to its key (`te_pa_gen_ma_key_of_type = { DO }`) sets `te_pa_mam_took_power_<key>` in the winner's mirror, which attach reads and clears.
- **Secessions.** The engine docs describe the two links for revolutions; vanilla's own secession effect reads `political_movement` through `?=`, which is the evidence; `org_joins_uprising` reads it in game.

### 21.17 Pledges, forced stages, recognition

- **Hold Back** bars Strike, Boycott, Disobedience and Street Fight for three years; a rise to Underground ends it with no breach on either side.
- **Lay Down Arms and Terms**: while the pledge runs the organization takes no Armed verb and its `deal` term holds militancy down; the government's Prosecute, Sweep and Ban stay clickable, each hover saying it breaks the pledge (Grievance +2, Favor −30, `outrage` +15).
- **Forced stage changes** (a ban, Come Into the Open, Lay Down Arms, a defeat, taking power) reset `te_pa_stage_up_n` and `_down_n` and set `te_pa_stage_month`.
- **Recognition** lapses at Underground or a ban (a line, no Revoke cost); Revoke is offered while recognized.

### 21.18 Targets

- **Attack and Sabotage of infrastructure** (not National): the incorporated state with most turmoil; **Disobedience**: § 21.10's states, or the capital for a Reform league.
- **"Most hostile" governing group**: among the groups in government, the one whose stance on the organization's Demand is lowest, ties to the most clout; with no Demand, the largest governing group.
- **"The harshest town"**: among the firms whose town is harsh (`te_pa_town_harsh`), the one whose town is strongest.
- **The flight's destination**: the country with the largest population whose primary cultures include the pop's culture; with none, the neighboring country whose citizenship law is most open (Multicultural, then Cultural Exclusion, then the rest), ties to population; the receiving state is its capital.

### 21.19 The deed in script

- **The window lives on the country**: `te_pa_c_deed_until` (a stamp), `te_pa_c_deed_state` (a state scope), `te_pa_c_deed_by` (the author's movement type, for the line) and `te_pa_c_deed_acted` (0 or 1, set by Prosecute, Ban, Sweep or Protect against the author or in that state). It runs on if the organization disbands.
- **At the deed**: the deaths and flight; D2 at the acted size (two and a half years); D3 at the acted size (20% in the state); D1's relations −5 with each receiving and kin country, the kin countries written to a variable list on the country (countries, not cultures: `te_pa_c_deed_kin`, derived from the victims' cultures as they are iterated).
- **At the verdict** (the window's end), if not acted: D1's remainder (infamy +5, relations −15 more each, at most −40 in all from these, tracked by a count on each kin country), D2 re-added for five years from the deed, D3's remainder (10% more in the state, and 10% among the pops below the line in the country's other states, by standing again), D4 and D5. If acted, D6's Favor +5.
- **Pairs.** That culture and religion passed together act as AND in `kill_population_percent_in_state` is undocumented (vanilla passes culture alone). `org_victims_by_standing` reads it; fallback, pass the culture alone and only for a culture with no pop at acceptance 40 or more in the state (checked by `any_scope_pop` first), so no accepted pop can be hit.
- **The audit and stored identity.** Nothing stores a culture or religion: the kin are stored as countries and the state as a state, and the verdict re-reads victims by standing. Reading a scope's own culture in a trigger or value (the chassis's attachment term reads the voice's) is allowed by § 13.4 (d); the audit flags literals, parameters and stored identities.

### 21.20 Ledger codes

The organizations take 360 to 499; A1 moves the test's cap (`test_private_actors.py`, today 301 to 399) to 499. 360 to 369: the stages and the record (360 Militant, 361 Underground, 362 Armed, 363 down to Underground, 364 down to Militant, 365 down to Moderate, 366 joins an uprising, 367 defeated in it, 368 takes power, 369 its record closed for a slot). 370 to 399: the state's actions, the talks and the requests. 400 to 449: the verbs (a block an archetype). 450 to 469: the deed and its costs. 470 to 499 spare. Each code gets a tier in `gen_ai_probe.py`'s `PA_LEDGER` in the slice that adds it.

### 21.21 Telemetry

A1 adds organizations to the AI probe (`gen_ai_probe.py`): a count by archetype and stage, bans, Sweeps, talks and their outcomes, armed attacks and deeds a year. The tuning of § 15 reads them on the chassis's soak to 1900 and on an observer run to 1936 and 2000; they tune, they gate no merge.

## 22. Risks

| Risk | What would show it | Answer |
|---|---|---|
| The ladder runs away: most organizations Armed by 1900 | the soak's stage shares | the terms' sizes and the lines are data; the soak's readings tune them after merge (in-game checks gate no merge) |
| The ladder never moves | the same | the same |
| The attack on civilians reads as the mod endorsing it | the owner's read of the text and the costs | conditions 1, 2, 4, 5; the downsides first and visible; plain text; the audit; the owner reads every line of it before B merges |
| **A player loses a ruler or an heir to an organization** | play | It can happen: the owner asked for it, rarely (§ 10.10). What keeps it rare: only the anarchists, nihilists, Legitimists and National organizations carry it; it is 10% of attempts that are themselves at most once in five years; its chance is 25% at best in a liberal state and 0 in a strong police state; the organization's page shows the chance and each law's cut, so a player can see and close it (police, Home Affairs, a secret police, surveillance, Emergency Measures). Other assassinations reach executives, interest-group leaders and organizations' voices, at most once in five years |
| Two movements of like size swap the slots back and forth | `org_slots_largest`, play | the 1.25 margin with a 1-point floor, two readings running and four quarters held (§ 14) |
| A sweep or ban looks free under Outlawed Dissent | play | it is meant to be cheap in a police state; its price is the militancy it breeds (`repress`) |
| The founding floor admits too many organizations, and the tick rises | the soak's count and speed | the floor is a value; 3% to 5% halves the count (the chassis's support spread) |
| Identity slots overflow in a diverse empire | slice C's count | N is generated; the four largest hold them (§ 14); the limit as fallback |
| A movement's civil war is missed (a secession read only from the country) | `org_joins_uprising` | the self-check's fallback |
| `move_partial_pop` abroad moves less than asked (vanilla does move pops abroad with it) | `org_flight_abroad` | no flight; D1 counts the deaths alone |
| The organization's name does not render | the A1 debug check | a container custom loc reads what the tab already reads; the fallback name is its movement's |
| Two legitimacy costs stack past sense (political violence, the patron's blame, a ban) | play | the political-violence term is capped at −10; the patron's blame is one copy; the ban's by law |
| The mod stops loading on a game older than 1.15.3 | the load line was real on 1.15.2 (8,189 loaded, 8,190 hung; #2237) | once the mod and vanilla pass about 8,189 scripted effects together, the mod no longer loads on 1.15.2 or older. They hold about 7,114 today (vanilla 1,383, the mod 5,731 at `00608bd86`); the work that waited on the ceiling spends much of the gap, and the first organizations slice is likely the change that crosses it. The mod's metadata already names 1.15.3 (`.metadata/metadata.json`, `supported_game_version`); the crossing slice's PR body says so, and the release notes name 1.15.3 as the oldest version |

## 23. Where the brief's decisions, or the code, said otherwise

1. **The chassis refuses the cultural and religious types, and its guard does not cover them all** (decision 9). Chassis § 7.1 and § 3 say the cultural and religious types are never hosted, in play or in debug, and `test_gen_private_actors.py` holds it. But the guard is `MOVEMENT_MONEY_EXCLUDED` (`scripts/generators/private_actors_config.py`), which names four types: the cultural majority's and minority's and the religious majority's and minority's. The debug branch of `te_pa_gen_ma_hosted` (`common/scripted_triggers/te_pa_gen_triggers.txt`) therefore lists `movement_hindu_nationalist` (religious), `movement_muslim_nationalist` (selected by religion, Sunni or Shia, though its creation trigger allows one a country) and `movement_slave_revolt` (selected by culture: one an enslaved culture). Keyed by type, S4's mirror would merge two such movements of one country. **S4 as merged (#2244) settled it**: no type with a selection trigger is hosted (`Plan.ma_keyed`), so the debug host now takes 38 types and none of these; slice C hosts them through the slots (§ 21.3). (The Muslim nationalists' creation trigger in fact allows one a country, so the merge this item feared could not happen for them; it could for the slave revolts.)
2. **An organization's name is not its movement's vanilla name.** The chassis's working answer to its question 5 named a movement actor by its movement. The owner's "name templates" (2026-12-01) supersede it for the organization (§ 12); the movement keeps its name, shown under the organization's.
3. **"No selection of pops by a named culture or religion" meets an engine that offers no other selection.** Killing, radicalizing and moving take a culture, a religion, a pop type, a stratum or a group, never an acceptance (§ 4.3). So an organization's verb, selecting by standing, must iterate pops by `pop_acceptance` and pass each one's own culture and religion; the audit is written to allow exactly that and nothing else (§ 13.4 (c)).
4. **No migration or mortality modifier can be aimed.** `state_mortality_mult` and `state_migration_pull_mult` reach every pop of a state; so the deed's deaths and flight are direct effects on the victims, and the modifiers only appear in the general downsides (D2).
5. **Reform backlash is already in vanilla's activism.** The brief's drivers include reform backlash; vanilla raises a movement's activism while a law it opposes is enacted and once it is (§ 8.1's `activism` term). The ladder reads activism, so it adds only the fight itself (`enacting`), not a second backlash.
6. **Vanilla's suppression has no legal capacity under Protected Speech.** The liberal dilemma's "suppress" is vanilla's and simply stops; this design's Ban works under every speech law, its price rising with liberty, so a liberal state can still act and pays for it.
7. **The civil war's link runs both ways for a secession too.** The chassis reads a movement's `civil_war` for a revolution; vanilla's own secession effects read the civil war's `political_movement` (`on_secession_start_set_civil_war_variables_effect`). This design reads both (§ 9.2).
8. **A movement's `days =` variables do not expire, and vanilla uses one.** Vanilla sets `spawned_civil_war_var` on a movement for five years at an uprising's start; on a movement it will never expire (chassis § 6). It does not touch this design (which reads the war, not the variable), but it is a vanilla bug candidate for `docs/vanilla/vanilla_known_bugs.md` once read in game.
9. **One body of "Vanguard or paramilitary" is three in practice.** The brief's archetype holds a left vanguard, a right paramilitary and the dynastic plotters; they share a kit's shape and differ in whom they strike and whether their militia is open, so they are one archetype with three flavors (§ 7.2).
10. **A rendered name may still collide with a real one.** Decision 7's "no real organization's proper name" cannot be guaranteed by templates alone (vanilla's own lobby parts and movement names collide); the deny-list test enforces it against a curated list (§ 12.4).
11. **In-game checks cannot gate this design.** No subagent launches the game; every check is a play-test item or a self-check.
12. **The chassis's and S4's code, read by the builder check**, said otherwise in nine places, each now answered in § 21: the strength module buys only a holding above 0 and a movement's quarter has no strength step (21.1); S4's debug switch hosts 38 types, not the Union alone (21.3); S4's generator leaves out the cultural majority and every type with a selection trigger, and uses the firms' movement-money list as the hosting guard (21.3); the firms' case sets a `days =` variable on the actor and runs in the firms' walk only (21.6); rivals' pressure fades only at a firm's turn and exists for four firm holdings (21.8); the ledger test caps codes at 399 (21.20); the prefix `te_pa_ov_` is the overview's (the verbs are `te_pa_orgv_`); no era column for names exists, and vanilla has no short name for the Carlists or the Miguelists (21.13); the posture's AI gives Favored under Dirigisme to any actor (21.14, § 15).
13. **Two of this document's first claims were wrong**, found by the builder check: the worked readings of § 8.1 were miscomputed (corrected: 55.6 and 88.1), and `move_partial_pop` abroad is not unread (vanilla does it).
14. **Decision 10's two budget sizes became one.** The re-measure of 2026-12-01 found no load line on 1.15.3 up to 70,000 scripted effects (#2237), so the coordinator asked for the slices at the size the design wants, with each slice's estimate on record and no cap (§ 19). The squeezed size (about 49 effects) is not kept.

## 24. Left to the builders

- Every text: the event-text skill and `docs/guides/loc_style_guide.md`; the attack's text gets the owner's read.
- The pages' and rows' layout under `docs/guides/gui_style_guide.md`; the stage chip's colors on Banking's ladder.
- The pair dedupe of the deed (§ 13.3), and how the D3 radicals reach the victims' kin in other states.
- File names (`te_pa_org_effects.txt`, `te_pa_org_values.txt`, `te_pa_org_sgui.txt`, `events/te_pa_org_events.txt`), and the ledger codes inside 360 to 399.
- Whether a state action or a verb is one body or several, as reads best (§ 19).
- The deny list's names (about a hundred), and which part lists' entries pass it.
- The AI weights' exact numbers within § 15's order.
- How the row copies the terms (`te_pa_r_ml_<term>`), following the Boldness copy.

## 25. Calls (mine)

1. Four stages (Moderate, Militant, Underground, Armed), with lines by archetype. *Confirmed by the owner.*
2. Hysteresis: two readings to move, ten points below to fall, a year at a stage before falling, one step at a time; a ban sets a floor.
3. Five archetypes, the Vanguard or paramilitary with three flavors; the dynastic types are the Legitimist flavor; the constitutional royalists and the corporatists are Reform leagues; the Cossacks are National; the socialists are a Vanguard. *Confirmed by the owner, with the base militancy by type (§ 8.1) and a pan-religious type in the National organization (§ 7.5).*
4. The state church has no organization. *Confirmed by the owner.*
5. The cultural majority's organization is a Supremacist Paramilitary, hosted in B after the audit. *Confirmed by the owner.*
6. The founding floor at 3% support. *Confirmed by the owner.*
7. Four holding keys for every archetype, named by archetype.
8. The organization's own exposure chance, rising with policing and falling with liberty: the opposite of the firms'.
9. The Ban works under every speech law at a price that rises with liberty.
10. Militancy reads vanilla's activism and adds only the fight over a law in enactment.
11. No general militancy-to-activism feed; only a ban's mild backlash on its movement. *Confirmed by the owner.*
12. The organization joins its movement's uprising by stopping, never by adding progress; after a defeat it is Underground; after a victory the winning type's is Moderate.
13. The victims' line at acceptance below 40; the deed's sizes (0.5% killed, 3% fled); its rarity (Armed, once in two years, 20% a turn). *Confirmed by the owner.*
14. The carriers of violence against civilians: fascist, pro-slavery, cultural majority; not the pan-religious organization. *Confirmed by the owner.*
15. "Tolerated" = Favored at the deed, or no action within six months; an unanswered event is looking away.
16. Identity slots, four a country. *Changed by the owner: the four largest hold them; my margin of 1.25 with a 1-point floor, two readings and four quarters held (§ 14).*
17. The name's part drawn once at founding, the wing's at first arms; the movement keeps its name.
18. The deny-list test changes parts and never excludes by country or culture.
19. A1 hosts the Union only in debug; A2 turns it on.
20. Assassinations reach the ruler or heir only rarely. *Changed by the owner; my carriers, shares and the laws' cuts are in § 10.10.*
21. Offer Terms and Recognition at Militant open talks of up to three rounds (§ 10.8).
22. The Paramilitary's March at Militant, with three answers about the organization (§ 10.9).
23. Parallel Administration for an Underground or Armed National organization (§ 10.3).
24. Written at the size the design wants now that the load line is gone on 1.15.3; no locals on each state, no hire-the-league channel (§ 19, § 18 Later).
25. Every answer of § 21: among them, holdings seeded and their strength as reach; organizations' Demands on a law list of their own; one petition slot shared with firms; movement modifiers untimed with stamps; the deed's window on the country, its costs split between the deed and the verdict, no stored culture; no `create_mass_migration` fallback; Recognition lapsing at Underground or a ban; ledger codes 360 to 499.
26. Organizations' requests take no laws' discount. *Confirmed by the owner.*
27. The base militancy by type within 10 points of the flavor's old figure, and the voice's ideology from +5 to −5 (§ 8.1), keeping both minor as the owner asked.
28. The pan-religious type: one a faith a country by slot, the National organization's Faith flavor, Pan-Nationalism as its gate, its faith spread across two other countries at 10% (§ 7.5).
29. Regicide: the anarchists, nihilists, Legitimists and National organizations carry it; the socialists, communists and Paramilitary do not, with the reasons in § 10.10.

## 26. The owner's answers

The owner, 2026-12-01 (about 21:20), on the design as a whole: "Looks good! Apart from above, I agree with your suggestions." Each question as asked, with its answer:

1. **The attack on civilians' sizes and carriers** (fascist, pro-slavery, cultural majority; the downsides of § 13.3). *Approved as the working answer.*
2. **Four stages.** *Approved as the working answer: four.*
3. **The cultural majority's organization**, a Supremacist Paramilitary in slice B. *Approved as the working answer.*
4. **Assassinations** of executives, interest-group leaders and voices, never the ruler or heir. *Changed*: "I might include that but rarely, and suppressed strongly by police and intelligence laws." The ruler or the heir is now a rare target, cut hard by policing (§ 10.10).
5. **Identity slots**, four a country, evicting waiting records only. *Changed*: "Good, as long as it is the 4 largest, I think this works." The four largest movements hold them, with a margin against swapping (§ 14).
6. **The ban's backlash on activism.** *Approved as the working answer: keep it.*
7. **The state church.** *Approved as the working answer: no organization.*
8. **The founding floor.** *Approved as the working answer: 3%.*
9. **Expropriation from the treasury.** *Approved as the working answer: yes.*
10. **The socialists as a Vanguard.** *Approved, with a change*: "I think this is fine, but perhaps different ideologies get a minor boost to militancy, so vanguardist or fascists are more likely to be militant, all else equal, versus socialists?" The base is now by type and the voice's ideology adds a small term (§ 8.1).
11. **No laws' discount on organizations' requests.** *Approved as the working answer.*
12. **(Raised by the owner) pan-religious organizations**: "I might also include pan-religious ones (would be new probably) - jihadist and the like, even if they are not a minority". A new type, general across faiths, and slice E (§ 7.5).
13. **Whether a pan-religious organization carries violence against civilians.** The owner, a few minutes later: "I'd say no, at least for the first pass (we can revisit later if it feels wrong)". It does not; revisiting is under Later (§ 18).

No question is open.
