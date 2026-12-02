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

## 8. The militancy ladder (coordinator, decision 3)

### 8.1 The figure

**Militancy**, `te_pa_mil`, 0 to 100, is signed terms in points, summed and held to 0 to 100, read at each quarter, on the pattern of the firms' Boldness (§ Pulled Abroad, `te_pa_ladder_bold_value`: nine terms written to the record and copied to the row so they add up on screen). Each term is a value `te_pa_ml_<term>_value` in a new `te_pa_org_values.txt`, written to `te_pa_ml_<term>` and copied to the row as `te_pa_r_ml_<term>`. Every size is a first guess (mine), to be read against slice A's soak.

| Term | Points | Reads | The brief's driver |
|---|---|---|---|
| `base` | Union 10, Reform league 5, National 15, Vanguard 30, Paramilitary 25, Legitimist 20 | the archetype and flavor (generated) | |
| `temper` | the voice's Boldness × 10 + its Taste for force × 15 (−25 to +25) | `te_pa_bold_t`, `te_pa_force` (chassis § 7.2) | the voice's temperament |
| `griev` | 6 a point of Grievance | `te_pa_griev` (refusals, broken pledges, the state's hostile acts: § 10.5) | Grievance |
| `lockout` | out of government: 25 × activism × (1 − support ÷ 0.2, at least 0) + 5; × 1.5 when its group is marginalized or it influences none; 0 while its group is in government | `te_pa_ig_gov`, `te_pa_ig_marginal`, `political_movement_radicalism`, `te_pa_ma_support_value` | lockout: a fringe with high activism and no share of power climbs; a mass movement out of office barely does |
| `activism` | 20 × (activism − 0.25), at least 0 (up to 15) | `political_movement_radicalism` | reform backlash: vanilla's own activism already carries a law it hates being enacted or just enacted (`MOVEMENT_RADICALISM_FROM_ENACTED_LAW_STANCE`, `MOVEMENT_IMMEDIATE_RADICALISM_FROM_ENACTMENT`), so the backlash is read here and not counted twice (§ 22, item 5) |
| `enacting` | +8 while a law its movement opposes is being enacted | `law_enactment_stance` on the law in enactment below neutral | reform backlash, the fight itself |
| `repress` | banned +20; Restrained +5; its movement suppressed (`is_being_suppressed`) +8; +5 for each Sweep or Prosecute against it in the last three years, fading; at most 35 | the record, its movement | repression |
| `outrage` | the last harm done to it or to those it speaks for (`te_pa_org_outrage`: blood at a strike 10, a member killed in a street fight 10, an attack on the people it speaks for 15), fading in a straight line over five years | `te_pa_org_outrage`, `_month` | repression; the victims' side of § 13.3 |
| `hardship` | Union and Vanguard: +5 in a downturn or panic; the Union +2 a harsh company town at home, at most 10 | `te_pa_cycle`; the firms' `te_pa_town_harsh` | |
| `share` | −20 while its group is in government | `te_pa_ig_gov` | a share of government |
| `demand` | −15 while its movement has no most desired law (what it wants is in force) | `most_desired_law ?= { }` (chassis § 6, identity read in game) | demands met |
| `recog` | −15 while recognized | `te_pa_org_recog` | recognition |
| `deal` | −25 while an amnesty's pledge runs | `te_pa_org_deal_until` | deals |
| `favor` | − Favor ÷ 10 (0 to −10) | `te_pa_fv` | deals: a government it has done business with |
| `posture` | Favored −10 | `te_pa_posture` | |
| `defeat` | −15, fading over ten years after its movement lost a civil war | vanilla's `days_since_movement_defeated` (engine docs) | exhaustion after a defeat |
| `convict` | −15, fading over three years after its leaders were convicted | the case's verdict (§ 10.5) | |

Worked readings (first guesses): a Union under Combination Acts, its group (the Trade Unions) marginalized, activism 0.5, support 0.05, a bold voice (0.5), two Grievance, one harsh town: 10 + 5 + 12 + 30.1 + 5 + 0 + 2 = **64**, Underground once it holds there two quarters. The same Union under Right to Associate with the Trade Unions in government and recognized: 10 + 5 + 12 + 0 + 5 − 20 − 15 + 2 = **0**, Moderate. A small anarchist movement (support 0.02, activism 0.7, marginalized, a forceful voice 0.8, one Grievance): 30 + 12 + 6 + 37.9 + 9 = **95**, Armed within a year.

### 8.2 Four stages

| Stage | Number | What the organization is |
|---|---|---|
| **Moderate** | 1 | lawful and open: it petitions, campaigns, organizes, bargains |
| **Militant** | 2 | open and defiant: strikes, boycotts, mass marches, civil disobedience, street fights; still a public body with known leaders |
| **Underground** | 3 | clandestine: cells, an illegal press, secret strikes, expropriation; its leaders hidden; reached by militancy or forced by a ban |
| **Armed** | 4 | an armed wing beside its cells: sabotage, attacks on the state's presence, assassinations, and for some flavors violence against civilians |

Four, not the brief's three (open, clandestine, armed), because the open, unlawful middle is where most bargaining happens: the general strike, non-cooperation, the suffrage campaign's window-smashing, the paramilitary's marches. Without it an organization would go from petitioning to hiding with nothing a government could buy off in between (mine; owner question 1).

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
| Moderate → Militant | none | its Demand becomes an ultimatum (a refusal costs `outrage` 5 as well) | a feed notice; ledger 360 |
| Militant → Underground | `org` closes; half its strength passes to `cell` where that is higher | dues × 0.5 while Underground (beside the chassis's × 0.5 while suppressed); no petition but Terms; the shared requests close | a popup event, `te_pa_org.1`, "<Org> Goes Underground", naming the largest term; its options are the state's actions at their prices (Open an Inquiry, Offer Terms, Ban It if not banned, Let It Be), the default Let It Be; ledger 361 |
| Underground → Armed | `arm` opens at 10 bought from its Funds (at most what it holds); the wing is named (§ 12) | | a popup event, `te_pa_org.2`, "<Org> Takes Up Arms" (Sweep, Emergency Measures, Offer Terms, Let It Be); the red alert (§ 16); ledger 362 |
| Armed → Underground | `arm` halves at once; its ceiling is 0 outside Armed, so it wears down (§ Strength) | | a feed notice; ledger 363 |
| Underground → Militant | `cell` halves; `org` reopens at half the cells' strength | | a feed notice; ledger 364 |
| Militant → Moderate | none | | a feed notice; ledger 364 |

An AI government answers by § 15. A player who lets an event lapse gets Let It Be, which is what "declines to act" means everywhere in this design.

## 9. The top of the ladder, and vanilla's uprising (coordinator, decision 4)

### 9.1 Armed trouble of its own

An Armed organization does targeted damage and forces a response, whatever its movement's activism. The owner, 2026-12-01: "Agreed - and depending on the situation, it may not even raise activism." So no Armed verb touches its movement's activism or support, and militancy feeds neither (no `additional_radicalism_factors` reads it). Its verbs (§ 10.3): Sabotage of a firm's works, of infrastructure, or (National) of an outsider's concession; an Attack on the state's presence in a state; an Assassination; and, for the flavors that carry it, violence against civilians (§ 13.3). Each is a ledger line (author unknown until exposed for a secret wing), a notice to a player, and a cost on the state that lasts until it acts:

- **Political violence** (`te_pa_org_violence`, a country modifier from one refresh site, the month's end, `te_pa_osa_refresh`): legitimacy −2 for each organization that made an armed attack in the country in the last twelve months, at most −10, gone the month none has. It is the response the attacks force: an armed organization is a standing cost until it is broken, bought off or brought in.
- The attacks' own modifiers sit on the states and firms they strike (§ 10.3).

### 9.2 How the two meet

**Who reads what.** The chassis's monthly movement walk reads, for each organization, its movement's civil war: the link `civil_war ?= { }` on the movement (engine docs), and where that reads nothing, the country's civil wars, `owner = { any_civil_war = { political_movement ?= { this = <the movement> } } }`, which vanilla's own `on_secession_start_set_civil_war_variables_effect` uses for a secession as for a revolution. While it holds:

- `te_pa_org_cw` is 1 and the row reads "In the uprising"; ledger 367 once, "joins the uprising".
- No verb, petition, request or state action (each button greyed with "its fight is now the uprising's"); upkeep paused; militancy read but the stage frozen.
- The organization adds nothing to the war. In particular no `add_civil_war_progress`: that is the road into the uprising the owner ruled out. Vanilla's war is the crisis; the organization is in it.

While its movement is insurrectionary but no war has begun (activism 0.75 to 1.0, `is_insurrectionary`), the organization acts as its stage allows, and its page says "Its movement is organizing an uprising". The ladder and the uprising run side by side.

**At the end** (`te_pa_repair_after_civil_war`, inside `te_civil_war_on_won`, ROOT the winner, `var:te_cw_rebels_won` and `scope:te_cw_loser` set by the shared layer, chassis § 7.4), with the chassis's rule that "the winner continues the nation" (owner ruling, 2026-09-26):

| Outcome | What the chassis does | What this design adds |
|---|---|---|
| The government wins (a revolution or a secession put down) | nothing: the original keeps its movements and their records (465 of 478 in the 64-year run) | `te_pa_org_cw` cleared; the organization is **Underground** (its stage set there whatever it was), `arm` 0, `cell` halved, Grievance +2; the `defeat` term from vanilla's own defeat date; for a year a Ban costs no legitimacy (a defeated rebellion); ledger 368, "defeated in the uprising" |
| A revolution the uprising wins | the loser's mirror copied over the winner's; the winner's war-time records of those types dropped; the next attach restores the nation's organizations | the organization of the type that won (`var:civil_war_type_var` on the winner, which vanilla writes on the uprising at its start, `on_revolution_start_set_civil_war_variables_effect`) is marked as it is restored: stage **Moderate**, Grievance 0, outrage, ban, deal and immunity cleared, ledger 368, "takes power". The others come back as they were, and their stages move from the next quarter's readings under the new regime, by the rule of § 8.4 |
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

Prices on the firms' model (§ Favor, "The requests"): base × (1 + against), never below half the base, times the laws' factor (`country_firm_favor_price_mult`), rounded, 1 to 100. For an organization, **against** is militancy ÷ 50 plus a tenth a point of Grievance, so a militant organization's word costs more. One parameterized effect serves the new ones (`te_pa_ofv_do = { REQ }`); the shared three need the Politics conversion of slice A.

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

Every kit (§ 10.7) draws on these, each one scripted effect with its archetype's and flavor's numbers read from generated values. One verb a turn, chosen as a firm's is: the goal's list (§ 10.6) in the kit's order and weight, then the rolled chance (`te_pa_goal_chance_roll`, shared).

| Verb | Stages | Who | Does (first guesses) | Line |
|---|---|---|---|---|
| Organize | all but the uprising | all | the strength module buys `org`, `cell` or `arm` points in its stage's order (no effect of its own) | |
| Rally | Moderate, Militant | all | `political_movement_pop_attraction_mult` +0.10 on its own movement for a year (one copy), for half a year's dues | 370s block a slice |
| Campaign | Moderate, Militant | all (slice A converts the shared path's `te_pa_cm_pick` to read its group) | the firms' campaign money, `te_pa_campaign_spend`, for its Demand's law or its group | 43, 44 (shared) |
| Demand, Recognition, Terms | § 10.4 | | petitions | the frame's 30 to 33 |
| Drive | Moderate, Militant (open); Underground (secret) | Union | rivals' pressure on the company town of the firm whose town is harshest (`te_pa_rv_set = { H = town … WHY = in }`, the author the Union) | Union block |
| Strike | Militant (open); Underground (secret author) | Union | at that firm's seat for six months: the firm's Labor Peace +20 (a state mark `te_pa_st_strike_until` that `te_pa_p_labor` reads), `te_pa_org_strike` on the state (`building_throughput_add` −0.05), the town pressed, the Strike entry hardened 3 months where active (`te_pa_strike_harden`); a quarter's dues | Union block |
| Boycott | Militant | Union (the harshest town's firm), Reform league (the firm with most money against its Demand), National (an outsider's concession in its people's homeland) | a firm: Standing −5 and Connections −5 (`te_pa_stand_set`, `te_pa_conn_set`, `WHY = ev`); a concession: Trouble +15 for a year | each archetype's block |
| Disobedience | Militant, Underground | National (a homeland state of its people), Reform league (the capital) | `te_pa_org_disobey` on the state for a year: `state_tax_collection_mult` −0.15 | |
| Street Fight | Militant, Underground, Armed | Vanguard and Paramilitary | rivals' pressure on the opposite flavor's `org` or `cell` (the Union counts as the left's), the target's `outrage` +10; never a state, never pops | Vanguard block |
| Expropriate | Underground, Armed | Vanguard flavor | from the treasury, twice a year's dues (`add_treasury` negative), into its Funds (`te_pa_income`, a new source `expr`), secret until exposed | |
| Sabotage | Armed | Union (a firm's works), Vanguard (a firm's works, infrastructure), National (infrastructure, an outsider's concession), Reform league (a firm's works) | a firm: its strongest holding −15 and `te_pa_org_sabotaged` at its seat for a year (`building_throughput_add` −0.10); infrastructure: `te_pa_org_sabotaged_infra` on a state for a year (`state_infrastructure_mult` −0.20, `state_construction_mult` −0.10); a concession: strength −20, Trouble +20 | each block |
| Attack | Armed | all but the Union | `te_pa_org_attacked` on a state for a year: `state_tax_collection_mult` −0.15, `state_construction_mult` −0.10; the Political Violence term (§ 9.1) | |
| Assassinate | Armed; once in five years, a 10% chance at a turn where open | Union (the executive of the harshest town's firm), Vanguard and Legitimist (the leader of the governing interest group most hostile to it), National (the same), Paramilitary (the leader of the Trade Unions, or the voice of the Union or a left organization) | `kill_character` on the target where the attempt succeeds: 50%, less 5 a level of Home Affairs and 15 under Secret Police or its variants; a failure is a line too, and exposes its wing at once | each block |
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
| **Ban** / Lift the Ban | any | | `te_pa_org_banned`: `org` closed (half to `cell`), dues × 0.5, no petition, Favor halved, Underground at least, `repress` +20; its own movement's activism +0.05 for two years (`political_movement_radicalism_add` on the movement: the backlash among its own supporters, mild and incidental). Lift: Favor +10 | legitimacy for two years by the speech law (one refresh site, a multiplier of the bans in force): Outlawed Dissent 0, Censorship −3, Right of Assembly −8, Protected Speech −15; its group −3 approval for five years |
| **Prosecute** | when its leaders are known: always at Moderate and Militant; at Underground and Armed once a holding of it has been exposed in the last three years | no case running, not immune | a twelve-month case on the firms' clock (§ The State's Actions), kind `org`: chance 50; + evidence (Armed +15, an exposure in the last year +10, a known attack on civilians +20); − its Connections × 0.3 and − its support × 40 (sympathy), both times the court's share that can be swayed (Judicial Independence); + 15 under Executive Tribunals (`lawgroup_judiciary`). **Won**: `org`, `cell` and `arm` halved, `arm` held at 0 for five years, `convict` −15, Grievance +1. **Lost**: immune five years, Standing +10, Grievance +1 | `te_pa_sa_cost` full |
| **Sweep** | Underground, Armed | an exposure of it in three years, or Emergency Measures in force | six months: at its start each secret holding rolls exposure at its chance +40; `cell` and `arm` −30 at the start and −10 at the end; radicals 0.01 in the country (general) | authority: `country_authority_cost_add` +100 for six months (the court pressure's pattern: a capacity held, not spent); under Right of Assembly the Intelligentsia −2 approval for three years, under Protected Speech that and legitimacy −5 |
| **Emergency Measures** (a standing order on the country) | while any organization of the country is Armed | | every organization's exposure +20, a Sweep's cuts ×1.5, a Ban costs no legitimacy; counts from the month after it is set, so setting it and lifting it buys nothing (the owner's standing default) | authority +150 while held; legitimacy −5 a year under Right of Assembly, −10 under Protected Speech; the groups whose leader is liberal or radical −2 approval while held |
| **Offer Terms** | Underground, Armed | no pledge running; once in two years | it weighs the offer (§ 15). Accepted: as Lay Down Arms with no Favor spent, its Demand taken up (a law pledge) or Recognition. Refused: the wait | accepted: the governing groups hostile to its program −3 approval for five years; legitimacy −5 where it has attacked civilians |
| **Protect** a state | after an attack on civilians (slice B) | | two years with no further attack there; counts as acting (§ 13.3) | authority +50 for two years |

The firms' Workforce actions (Send Troops, Arbitrate, Break the Town) stay where they are, on the firm's page, and now move the Union too (§ 11).

**Its exposure chance** (`te_pa_org_expose_value`, the organization's own, never the firms' `te_pa_expose_chance_value`, which rises with a free press because a free press exposes a firm): 10; + the police law (Local 0, Dedicated +5, Militarized +10); + Home Affairs' level × 3; + the internal security law (Secret Police and its variants +15, National Guard +5, Guaranteed Liberties −10); + the speech law (Outlawed Dissent +5, Censorship +3, Right of Assembly −5, Protected Speech −10); + the mod's privacy law (Intrusive Surveillance +10, Strong Privacy Rights −10); + Inquiry +30; + Emergency Measures +20; + Restrained +10; + 10 where the anti-terrorism decree stands in its seat's state; − its support × 30 (a broad base hides its people); held to 0 to 60. Its hover says why the speech laws cut the other way here.

### 10.6 Goals

Codes from 301 (chassis § 7.5). Each archetype weighs a subset; the generator holds the table.

| Code | Goal | Pressure (first guesses) | Archetypes |
|---|---|---|---|
| 301 | The Demand | 40 + activism × 60 while its movement has a most desired law | all |
| 302 | Recognition | 50 while unrecognized and its group out of government; 70 while banned | Union, National, Reform league |
| 303 | Growth | 60 × (1 − `org` or `cell` strength over its ceiling) | all |
| 304 | Resistance | banned 40, Restrained 15, a case or Sweep in three years 20 | all |
| 305 | Power | militancy ÷ 1.5 at Underground and Armed | Vanguard flavors |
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
| Militant | the same | mass agitation and the street | Rally, Street Fight; the Paramilitary marches its militia in the open; the Vanguard builds cells | `org`; `cell` (Vanguard); `arm` (Paramilitary) |
| Underground | the same | conspiracy | Expropriate (Vanguard), Street Fight, Terms | `cell`; `arm` (Paramilitary) |
| Armed | the wing: "[Adj] People's Brigades", "[Adj] Volunteer Legions", "[MV] Volunteers" | armed struggle | Sabotage (Vanguard: firms and infrastructure), Attack, Assassinate, Street Fight; violence against civilians where its flavor carries it (§ 13.3) | `cell`, `arm` |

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
| Underground | the same | secret societies, a parallel administration | Disobedience, Terms | `cell` |
| Armed | the wing: "[Cul] Volunteer Army" (to 1900), "[Cul] Liberation Army" (from 1900) | insurgency (the owner's "freedom fighters/guerillas/terrorists/insurgents") | Attack (the state's presence in its people's homeland), Sabotage (infrastructure, outsiders' concessions), Assassinate | `cell`, `arm` |

| Stage | The state can do | The state can ask | Favor, earned |
|---|---|---|---|
| Moderate | Recognize, Inquiry, Ban, Prosecute | Stand Down, Back This Law, Back the Government, Suspend the Campaign | Recognition 15; its Demand enacted; the ban lifted 10 |
| Militant | the same | the same | the same |
| Underground | Inquiry, Prosecute once known, Sweep, Lift the Ban, Offer Terms | Come Into the Open | an amnesty 10 |
| Armed | Sweep, Emergency Measures, Prosecute, Offer Terms | Lay Down Arms | the same |

Its armed stage strikes the state, its officials and its works, and outsiders' property: never civilians (§ 13.3, "Who carries it").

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

**The Civil Rights entry.** While `je_civil_rights` runs, the civil-rights Reform league's Demand leaves out the laws the entry's buttons and outcomes settle, and its Rally does nothing (the entry's Movement Support bar is that movement's pull already).

## 11. The contest with firms (coordinator, decision 6)

### 11.1 The Union against the Workforce chain

The Union is the firms' Workforce chain's counterweight (§ The Workforce), the owner's first reason for movement actors ("a counterweight to firms"). Each wire uses a mechanism that exists; each new line in a firm's effect is one call to one shared effect, `te_pa_org_hit = { WHAT }`, which finds the country's Union (its labor movement's record, if any) and does nothing where there is none.

| The firm's side (§ The Workforce, § Favor) | What it does to the Union | Mechanism |
|---|---|---|
| Welfare (a firm's, or arbitration's) | `hardship` −2 for a year at that seat's town (the town turning mild); Favor +5 to the government where the state arbitrated | the record; `te_pa_favor_set` |
| Strikebreaking, open or secret | pressure on the Union's `org` (the firm the author, unknown while secret), and `outrage` +5 | `te_pa_rv_set = { H = org … }`, the fifth holding the rivals' cut reads (§ 6.3) |
| Bloodshed | Grievance +2, `outrage` +10 | `te_pa_griev`, the record |
| A harsh company town | `hardship` +2 a harsh town, at most 10; the Union's Drive aims at the harshest | the term reads `te_pa_town_harsh` |
| Send Troops (the state's) | Grievance +1, `repress` +5 (fading), Favor −5 | |
| Arbitrate (the state's) | Favor +5 | |
| Break the Town (the state's) | Favor +5 | |
| Keep the Peace (a request to a firm) | Favor +5; `hardship` −2 while it runs | |
| A labor case won by the government | Favor +5 | |
| The Strike entry | the Union's Strike hardens it 3 months; Call Off the Strike eases it 6; at Militant the Union's Labor's Share goal reads it (+30) | `te_pa_strike_harden`, `te_pa_strike_ease` |

And the Union's side on the firms: the Drive presses the harshest town's ceiling (the rivals' mechanism, the town's ceiling term already reads `te_pa_rv_cut_town`); the Strike raises that firm's Labor Peace pressure (`te_pa_p_labor` reads the seat's strike mark: a firm under a strike seeks Labor Peace and pays welfare or breaks the strike, which is the contest); the Boycott lowers its Standing and Connections; Sabotage and Assassination at Armed. The author of a press on a firm's holding (`te_pa_rv_town_by`) may now hold the Union, with its kind beside it (chassis § 7.6), and a firm's card names it with the movement's widgets.

### 11.2 The other archetypes

- **The National organization and outsiders' concessions** (§ Abroad): `te_pa_cn_trouble_value` gains one term, +10 while an organization of the host whose people's homeland includes the concession's state is Militant or above (a state test, `state_region = { is_homeland = <its movement's culture> }`, never a pop selection); its Boycott adds Trouble +15 for a year, and its Sabotage takes 20 of the concession's strength. A firm's hired force at a troubled concession (§ Abroad, the firm's answers) is the counter that exists.
- **A left Vanguard and firms' holdings**: Sabotage of a firm's works (its strongest holding −15, throughput at its seat), Expropriation from the treasury. The firms' answer is the state's (Sweep, Prosecute); their own is their campaign money against the movement (`te_pa_mvmoney_<type>`), which already lowers the movement's pull and so its dues.
- **A right Paramilitary and the unions**: Street Fight presses the Union's `org` (or a left organization's) through `te_pa_rv_set`, its `outrage` rising; the Union and the Vanguard fight back the same way. The Favored rival rule reads the opposite flavor: a Favored Paramilitary's opposite organizations lose Standing 2 a quarter, and the other way round.
- **Firms and paramilitaries**: no new channel. A firm's campaign money already reaches the paramilitary's movement (`te_pa_mvmoney_*`); its strikebreaking already hurts the Union. A "hire the league" verb is in the larger size (§ 19).
