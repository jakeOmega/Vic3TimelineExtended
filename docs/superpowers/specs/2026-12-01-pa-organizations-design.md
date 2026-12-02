# Private Actors: organizations that represent political movements, with a militancy ladder

**Status:** design, 2026-12-01. Nothing is built. The owner approved the approach (archetypes with staged kits, built in the order of § 18) on 2026-12-01 and settled what organizations themselves may do the same evening (§ 13.3); the coordinator's other decisions are written up in §§ 6 to 18 and tested against the code and the engine docs there, and § 22 lists every place the code or the engine said otherwise. The owner reads and approves this before anything is built.
**Builds on:** the chassis design `docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md` (cited "chassis § N"; its S1 to S3 are merged as #2238, #2241 and #2243, S4, the host, is being built) and the system as built, `docs/systems/mod_systems/private_actors.md` (cited "§ <Name>"). This is the chassis's "S5", grown from Organized Labor alone into the content for every movement type.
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
- **B. A kit per movement type.** 41 vanilla and 4 mod types, each with its own verbs. The most flavor, at a cost the effect budget (§ 19) and the owner's patience for one-off content cannot carry; most types would be thin.
- **C. Archetypes with staged kits** (this design; the owner's approach). Five archetypes (§ 7), each type mapped to one by a rule with listed exceptions; four stages; a kit for each archetype and stage held as generated data; a small set of parameterized verbs that the kits draw on. One machine, many faces.

## 3. Goals, non-goals, anti-goals

**Goals.**

1. Each hosted movement type is represented by an **organization** of one of five archetypes, or by none, by a rule the generator holds (§ 7).
2. A **militancy ladder** from the first slice: one figure of signed terms, four stages with hysteresis, and a different organization at each stage: its name, verbs, holdings, and what the government can do to it and ask of it (§ 8, § 10).
3. The top of the ladder is trouble of its own, beside vanilla's uprising and never the road into it; where vanilla's uprising comes, the organization joins it and runs no second crisis (§ 9).
4. The Union is the counterweight to the firms' Workforce chain, and the other archetypes meet firms through mechanisms that exist (§ 11).
5. The identity bar holds as rules and as an audit (§ 13).
6. Every slice is its own pull request, mergeable alone, inside the effect budget in its present size (§ 18, § 19).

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
| The anti-terrorism decree | `decree_antiterrorism_campaign`, `common/decrees/extra_decrees.txt` | read as emergency measures in its state (§ 10.5) |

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
| A type with `culture_selection_trigger` or `religion_selection_trigger` forms one movement a culture or religion: `movement_cultural_minority` (each non-primary culture with fervor 10), `movement_slave_revolt` (each enslaved culture), `movement_religious_minority` (each non-state religion of 10%), `movement_muslim_nationalist` (Sunni and Shia); `movement_religious_majority` and `movement_hindu_nationalist` select one religion only | vanilla files (`game/common/political_movements/02_cultural_movement.txt`, `05_slave_revolt_movements.txt`, `01_religious_movements.txt`, `04_national_movements.txt`); the owner sees several national movements in one country | slice C's in-game check (§ 18) |
| Activism (`political_movement_radicalism`) radicalizes supporters from 0.5, organizes a civil war from 0.75 (`is_insurrectionary`) and can start one at 1.0; it moves 0.01 a week toward its target | vanilla defines (`MOVEMENT_MONTHLY_RADICALS_THRESHOLD`, `MIN_RADICALISM_FOR_CIVIL_WAR_PROGRESSION`, `MIN_RADICALISM_FOR_CIVIL_WAR_START`, `MOVEMENT_WEEKLY_RADICALISM_CHANGE`) | |
| A movement links to its civil war (`civil_war`), a civil war to its movement (`political_movement`, for a secession as for a revolution) | engine docs; vanilla's `on_secession_start_set_civil_war_variables_effect` reads `random_civil_war = { is_civil_war_type = secession … } political_movement = { … }` | |
| `political_movement_pop_attraction_mult` and `political_movement_radicalism_add` on a movement move its support and activism at a month | read in game (chassis § 6) | |
| Acceptance statuses: violent hostility below 20, cultural erasure below 40, open prejudice below 60, second-rate citizen below 80 | vanilla files (`game/common/acceptance_statuses/`) | |
| A pop's acceptance reads as `pop_acceptance`; a state's for a culture or religion as `state_cultural_acceptance` / `state_religious_acceptance` | engine docs | |
| Killing and radicalizing take a culture, religion, pop type, strata or group, never an acceptance: `kill_population_percent_in_state`, `add_radicals_in_state` and their kin | engine docs | so a selection by standing must iterate pops by `pop_acceptance` and pass the pop's own culture, religion and type (§ 13.3) |
| `move_partial_pop = { state population_ratio }` moves part of a pop (pop scope) | engine docs | whether a state of another country is accepted: slice B's self-check (§ 18) |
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
| `org` | its open body: the Union's locals, a league's branches, a national council's committees | Moderate and Militant; closed while banned or Underground (its strength passes half to `cell`, § 8.5) | 40, ±20 posture; the speech law: Protected Speech +20, Right of Assembly +10, Censorship −10, Outlawed Dissent −20; its archetype's law (the Union's: Right to Associate +20, Corporatized Unions +10, Anti-Strike Laws −10, Combination Acts and the Guild System −20); − rivals' pressure (§ Rivals, a fifth key) |
| `cell` | its secret network | Underground and Armed (and Militant for the Vanguard's left flavor) | 30; + militancy ÷ 5; − 5 a level of the police law above Local Police; − Home Affairs' level × 2 |
| `arm` | its armed wing | Armed; Militant and up for the Paramilitary flavor, whose militia marches in the open (§ 7.2) | 20; + militancy ÷ 4; − 5 a level of the police law above Local Police; 0 for five years after a conviction (§ 10.5) |
| `press` | its press | slice D, with the Politics walks' presses (chassis § 7.3) | the firms' press ceiling as it stands |

`cell` is secret, and `arm` is secret for every flavor but the Paramilitary's (§ 7.2): both join `te_pa_st_hidden = { H }`, which today holds only the cartel and the regulator, and pay as `secret` spending. Their exposure reads the organization's own chance (§ 10.5), not the firms'.

## 7. Archetypes and the mapping (coordinator, decision 2)

### 7.1 The rule

The generator maps each type from its category and its own `ideology` key (one a type: `game/common/political_movements/*.txt`), in this order, and holds the result in `private_actors_config.ORG_ARCHETYPE` with a test that every type the generator knows is mapped, every exception carries a reason, and no type maps by accident:

1. Category `movement_category_cultural` or `movement_category_pan_national` → **National organization**.
2. Category `movement_category_religious`: a type whose `religion_selection_trigger` selects the state religion (`movement_religious_majority`) → **none** (§ 7.3); every other → **National organization**.
3. Category `movement_category_cultural_majority` → **Paramilitary**, flavor Supremacist (§ 7.3; mine, owner question 3).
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

All 45 types, the 41 of vanilla and the mod's four (`common/political_movements/new_ideological_movements.txt`). "Rule" gives the step of § 7.1 that maps it; "key" is how the mirror names it (§ 14): by type (one a country) or by identity slot. "Slice" is when it is hosted (§ 18).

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
| `movement_royalist_constitutional` | ideological | royalist | Reform league | exception | type | D |
| `movement_liberal` | ideological | liberal | Reform league | 4 | type | D |
| `movement_radical` | ideological | radical | Reform league | 4 | type | D |
| `movement_positivist` | ideological | positivist | Reform league | 4 | type | D |
| `movement_utilitarian` | ideological | utilitarian | Reform league | 4 | type | D |
| `movement_land_reform` | ideological | land reformer | Reform league | 4 | type | D |
| `movement_feminist` | ideological | feminist | Reform league | 4 | type | D |
| `movement_modernizer` | ideological | modernizer | Reform league | 4 | type | D |
| `movement_corporatist` | ideological | corporatist | Reform league | 4 | type | D |
| `movement_minority_rights` | ideological | pluralist | Reform league | 4 | type | D |
| `movement_environmental` (mod) | ideological | environmentalist | Reform league | 4 | type | D |
| `movement_civil_rights` (mod) | ideological | multicultural | Reform league | 4 | type | D |
| `movement_anti_war` (mod) | ideological | pacifist | Reform league | 4 | type | D |
| `movement_transhumanist` (mod) | ideological | transhumanist | Reform league | 4 | type | D |
| `movement_religious_majority` | religious | traditionalist | **none** | 2 | | |

Counts: Union 1, Vanguard or paramilitary 17 (Vanguard 4, Paramilitary 5 with the Supremacist, Legitimist 8), National 11, Reform league 15, none 1.

**The exceptions, with their reasons.**

- **The dynastic types** (absolutist, legitimist, Orléanist, Bonapartist, Carlist, Miguelist, Tokugawa loyalist, Meiji restorationist) → Vanguard, flavor Legitimist. Each is a cause to restore a house or a form of rule, not a reform the law can grant in parts; its history runs from royalist circles to conspiracies to armed bands in the countryside (the Carlist wars, the Bonapartist plots, the *shishi* of the restoration). Their organizations strike the state, not civilians, and not firms.
- **`movement_royalist_constitutional`** → Reform league: a constitutional monarchy is a law, pursued as one.
- **`movement_cossack`** → National: a host's autonomy and its estate's privileges, with a secession of its own in vanilla where no primary culture is East Slavic or Cossack; one a country, so keyed by type.
- **`movement_corporatist`** → Reform league (the rule's default, kept on purpose): a corporate state is a constitutional program, and the paramilitary road is the fascist type's.

**The cultural majority's organization** (the brief: "its own question"). Its movement is vanilla's "[Adj] Supremacist Movement", ideology ethno-nationalist (`game/localization/english/political_movements_l_english.yml`, `movement_cultural_majority_name`). Proposal (mine): a Paramilitary of the Supremacist flavor, hosted in slice B, keyed by type (it has no selection trigger, so one a country), carrying the violence of § 13.3. Its body is the "kind of people" bar's hardest case, so it waits for the identity audit, which slice A lands (§ 13.4). Owner question 3.

**The one with none: the state church** (`movement_religious_majority`). Its movement is a traditionalist pressure for the state religion's place; the body that bargains for it is the church hierarchy, which the game already seats as the Devout interest group, and the government deals with that group through vanilla's own levers. An organization beside it would be the Devout's double. A church archetype (missions abroad, support for co-religionists) is later work.

### 7.4 What each archetype is for, in one line

| Archetype | What it wants | Its weapons, low to high | Climbs |
|---|---|---|---|
| Union | recognition, wages and protections, labor laws | bargaining and petitions; strikes and boycotts; secret locals; workers' militias and sabotage | at the usual pace; rarely armed (§ 8.3) |
| Vanguard or paramilitary | power, its program whole | press and agitation; street fights and mass action; cells and expropriation; armed struggle | fastest |
| National organization | rights, autonomy, a state of its own, unification | petitions and elections; non-cooperation and boycotts; a parallel administration; insurgency | at the usual pace |
| Reform league | a law | petitions, press and campaigns; civil disobedience and direct action; rarely underground; armed only under long lockout | slowest |
