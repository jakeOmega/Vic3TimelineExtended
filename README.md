# Vic3TimelineExtended

A large content mod for **Victoria 3** (Paradox Clausewitz engine) that extends the timeline well past the vanilla 1936 endpoint and adds a layered set of new gameplay systems on top — banking cycles, climate change, decolonization, nuclear weapons, a UN, a space race, cultural / cyber soft power, social-movement journal entries, treaty articles with entity selection, wonder buildings, a market-driven construction economy, and more. New eras run from 1919 (era 6) through "far future" (era 12), each with their own technologies, laws, buildings, production methods, ideologies, and events.

The repo is both a Paradox-script content mod *and* a Python toolchain that parses the mod (and vanilla) into a queryable HTTP service, regenerates derived files on save, and validates the script against engine constraints. Most of the systems below are layered — they share scripted-effect helpers, on-action wiring, and a common dynamic-modifier pattern documented in `docs/guides/scripting_best_practices.md` and `docs/systems/mod_systems/dynamic_modifier_pattern.md`.

> **Playing the mod?** The [player guide](docs/player_guide/Vic3TimelineExtended_Player_Guide.pdf) (PDF) explains every system for players who know Victoria 3 but not this mod. It can also be [read chapter by chapter on GitHub](docs/player_guide/). The rest of this README is about developing the mod.

## Setting up on a new machine

```bash
git clone <repo-url> Vic3TimelineExtended
cd Vic3TimelineExtended
python3 scripts/setup.py
```

The setup script creates a `.venv`, installs the Python tooling deps, then auto-detects (or prompts for) the Steam install of Victoria 3, your Paradox documents folder, and the deploy target. It writes a gitignored `paths.local.json` with the results and runs a dry-run deploy to verify everything resolves. Re-run any time paths move.

WSL is the supported primary platform — the autodetector reads Steam's `libraryfolders.vdf` and the Windows username via `cmd.exe`. On native Linux or Windows the script falls through to prompts.

For vanilla-vs-mod disambiguation, the tooling expects a vanilla `script_docs` snapshot at the path you give for `vanilla_snapshot_docs_path` (default `~/src/vic3/docs/`). Setup warns if it's missing and prints the manual refresh workflow (launch vanilla unmodded → `script_docs` in the in-game console → copy logs).

Per-path env-var overrides also work, useful for one-off invocations: `VIC3_BASE_GAME`, `VIC3_MOD_DEPLOY_TARGET`, `VIC3_VANILLA_DOCS_SNAPSHOT`, `VIC3_VANILLA_REPO`, `VIC3_VANILLA_DOCS_RUNTIME`, `VIC3_GAME_LOGS`. See `path_constants.py` for the resolution order.

> Most documentation under `docs/` is written for AI coding agents (Claude Code is the primary one). The prose may sound terse or workflow-heavy in places — the project's README index is `docs/README.md`.

---

## Table of contents

- [What's added at a glance](#whats-added-at-a-glance)
- [Game rules (toggleable systems)](#game-rules-toggleable-systems)
- [Gameplay systems](#gameplay-systems)
- [Repository layout](#repository-layout)
  - [Mod data (`common/`, `events/`, `gui/`, `localization/`, `gfx/`, `map_data/`)](#mod-data)
  - [Python tooling (repo root)](#python-tooling-repo-root)
  - [Scripts (`scripts/`)](#scripts-scripts)
  - [Documentation (`docs/`)](#documentation-docs)
- [Developer workflow](#developer-workflow)
- [Credits](#credits)
- [License](#license)

---

## What's added at a glance

- **7 new eras** (eras 6–12, ~1919 → far future) with ~160 mod-side technologies covering modern industry, computing, biotech, aerospace, AI, post-scarcity manufacturing, and beyond. Tech costs scale aggressively (era 6 = 25k, era 12 = 2M innovation).
- **20+ custom journal entries** (banking cycle, global warming, colonial empire, civil rights, heir education, UN, nuclear program, world war, 9 space-race JEs, 5 social-movement JEs, cultural hegemony, covert warfare, strategic reserve, state collapse, custom religion, …).
- **30+ events files** covering banking crises, decolonization, social movements, modern elections, religious revival, treaty articles, the world war lifecycle, the space race, and more.
- **37 wonders** (36 real-world monuments, one per world, plus the Continental Union HQ, one per continent), the UN and power-bloc headquarters, and **7 megaprojects** (Space Elevator, Solar Collector, Orbital Battlestation, Mind Upload Nexus, Antimatter Facility, Nanofabrication Center, Consciousness Network).
- **~280 vanilla company-flavored buildings** (one per company), plus mod-side companies and charters.
- **132 mod-side laws** spanning new lawgroups (financial regulation, ministries of education / science / culture / environment / intel / urban planning / thought control, modern justice, civil rights, augmentation, women's rights, LGBTQ+ rights, post-scarcity welfare, …).
- **100+ extra goods, PMs, ship types, ship modifications, mobilization options, decrees, treaty articles, diplomatic actions, character traits, ideologies, and political movements.**
- **Engine extensions**: a market-driven construction system (built on the third-party Free Market Construction architecture), construction-cost-scaling vs GDP, migration crowding, dynamic homeland change, tourism, transport goods (Transportation inside a state, Merchant Marine between markets), pollution, SoL-expectation lag, formable countries, and dynamic country/treaty naming.

The toggleable subset of these (banking cycle, world war, etc.) is gated on per-game *game rules*; see the next section.

---

## Game rules (toggleable systems)

The mod's thirty-three rules turn its systems on or off at game setup, and can be changed mid-game from the change-country screen. Defaults below; full list in `common/game_rules/extra_game_rules.txt`. Disabled systems hide their journal entry, bypass their on-actions, and skip their events — but baseline content (laws, techs, buildings, modifiers) still applies.

| Rule | Default | What it gates |
|---|---|---|
| `banking_system_rule` | enabled | Banking cycle JE, crash contagion, fiscal-policy modifier. **Three settings**: *enabled* (cycle + the full monetary-policy layer), *simplified* (the cycle only — no policy rate, no inflation, no exchange rate, no currency pegs or shared currencies; your government still borrows at the world rate plus its own risk premium, it just cannot steer it), *disabled* (no JE at all) |
| `global_warming_rule` | enabled | CO₂ tracking, climate JE, warming modifiers |
| `cultural_hegemony_rule` | enabled | Soft-power JE and on-action |
| `covert_warfare_rule` | enabled | Covert operations command-centre JE (`je_covert_warfare`), 17 covert diplomatic actions |
| `heir_education_rule` | **disabled** | Heir education JE and focus modifiers; also turns on aptitude traits for rulers and heirs |
| `united_nations_rule` | enabled | UN JE, vote events, specialized agencies |
| `nuclear_weapons_rule` | enabled | Nuclear program JE, strike events, nuclear-disarmament treaty article |
| `decolonization_rule` | enabled | Decolonization events, colonial-collapse absorption |
| `space_race_rule` | Full Colonies | Space race JEs and events. *Races Only*: the milestones, with colonies founded at once and kept by their holder. *Simple Colonies*: colony fleets that travel, settlers, modules, Extraplanetary Mine room, Cede Colony, colony autonomy, abandonment and free colonies. *Full Colonies*: Simple Colonies plus space fleets: Space Command, warships, battles, blockade, seizure and destruction of colonies, interdiction in peace and a contested Earth orbit. *Disabled*: no space race |
| `social_movements_rule` | enabled | 5 social-movement JEs (civil rights, human augmentation, digital rights, post-scarcity, mental health) and the events they fire |
| `world_war_rule` | **disabled** | World War JE leadup → active → post-war lifecycle |
| `custom_religions_allowed_rule` | **disabled** | Custom-religion creator JE and events |
| `universal_aptitude_traits_rule` | **disabled** | Assigns admin/diplo/military aptitude traits to *all* adult characters, not just rulers and heirs — independent of Heir Education. With both rules off, no character has aptitude traits |
| `free_market_construction_rule` | enabled, *without retooling costs* | The construction market: construction as a tradeable good bought by the government and investors, construction maintenance on industry and infrastructure, a private share that follows the purchases. *Without AI Retooling Costs*: the same, but AI countries pay no retooling surcharge while players still do. *Without Retooling Costs* (the default): the same, but switching a building's production methods no longer multiplies its construction maintenance. *Enabled* keeps that multiplier. *Without Maintenance*: the market with no construction maintenance at all (and so no retooling cost). *Disabled*: base-game construction — the Construction Site becomes the construction sector (built and expanded by the government, points straight from its production method), no construction good or maintenance, and the economic-system law sets the private share; every country gets a small base of construction (+5 a week), and AI countries can't shed their Construction Sites outside default. Changed in a running game, Construction Sectors and Construction Sites are converted into each other within a day |
| `internal_resettlement_rule` | enabled | The Settlement Authority and government resettlement programs. *AI voluntary only*: AI countries run only voluntary programs (penal transportation, special settlements and rustication stay open to players). *Disabled*: no Settlement Authority |
| `grand_monuments_rule` | enabled | The Grand Monument building, its dedication ceremony, contests, trophies and the Monuments journal entry |
| `demographics_rule` | **full** | **Experimental; shipped from 1.2.0, on (Full) by default.** The census: every state's people by single year of age and sex, with a Demographics tab in the Population panel and a Demographics subtab in the state panel (pyramid, children per woman, life expectancy, Gini, urban pattern, history charts) and Dynastic Wealth kept per state. **Three settings**: *full* (the census, which sets each state's births and deaths), *display only* (the census and its panels without those effects), *disabled* (no census and no tab; Dynastic Wealth, which the inheritance laws need, keeps running). |
| `te_principle_slots_rule` | eight | Power bloc principle slots. *Up to Eight*: each of Intergovernmental Organizations, Containerization, Globalization and Universal Digital Identity researched by the bloc leader adds a slot to the base game's rank and member slots. *Four*: the base game's two to four slots |
| `te_tax_code_rule` | **disabled** | **Experimental.** The legislated tax code (`docs/superpowers/specs/2026-09-29-legislated-tax-code-design.md`). AI countries legislate through the same bills and passage rules as the player (the player guide's Taxation chapter). *Tax Code Enabled*: the five vanilla taxation laws can no longer be enacted and every country holds `law_te_tax_code`, a zero-rate carrier whose generated amendments (`amendment_te_tax_<instrument>_<index>`) set each rate. *Tax Code and Customs Enabled*: the same, and a market owner's tariffs and subsidies become legislated too, through the same bills. *Light Tax Code*: the vanilla taxation laws stay and set each tax's range; the country sets each rate at once from the Tax Code tab, the native tax level follows the heaviest tax, interest groups react to each change, and AI countries keep choosing their tax level (`docs/superpowers/archive/specs/2026-10-09-tax-code-light-design.md`). *Disabled*: base-game taxes, untouched. Every check is positive (`te_tax_code_on`, `te_tax_code_full`, `te_tax_code_light_on`), so a save from before the rule existed is never migrated |
| `global_commons_rule` | enabled | Seabed licenses: five ocean basins' license pools, shared yearly among coastal countries, cap the Deep-Sea Mine; the UN's Law of the Sea seabed terms, Antarctic research stations and the Antarctic Treaty. *Disabled*: the mine is uncapped and none of the rest exists |
| `culture_merges_rule` | enabled | Checked positively. A game begun while the default was off (1.3.1 to 1.3.4) keeps the setting it was begun with. A save begun before the rule existed has no object for its 41 new cultures, so whatever the rule reads there, only the merges into a culture that already exists can start. The yearly culture-merge census, the 54 merge journal entries and their start buttons, the conversion and the switch. Switched off mid-game, every merge pauses where it stands and resumes when it is switched back on |
| `culture_merges_cross_family_rule` | enabled | Merges of cultures that speak unrelated languages, once Universal Translation is researched. Needs `culture_merges_rule` |
| `assimilation_cultures_rule` | **hybrid** | Assimilation across heritage groups. A define keeps the engine's assimilation inside a pop's heritage group in every game; the mod's yearly pass does the rest. *Hybrid Cultures*: a pop takes up the majority's language in a generated hybrid culture and keeps its heritage, joining the majority only under a Bodily Autonomy law. *Unrestricted*: it joins the majority primary culture, as in the base game. *None*: nothing crosses until a Bodily Autonomy law allows it. Checked positively; a game begun before the hybrid cultures existed plays as Unrestricted. *Unrestricted* was the default up to 1.9.0 |
| `te_small_economy_construction_rule` | **disabled** | **Experimental.** Cheaper construction for small economies, at one of three strengths: construction and construction maintenance cost a country with almost no GDP *half* the price, *a fifth* or *a tenth*, rising in a straight line to the full price at a GDP of 10 million under all three. AI countries get the same. Switched in a running game, on, off or to another strength, it reaches each country at its next yearly update. Off by default until it has been play-tested. |
| `te_private_actors_rule` | **enabled** | Every company becomes a firm with an aim of its own: each year it reads its markets, the laws in force and being enacted, its workers' unrest and its executive's temperament, picks one of eight goals and gives its reason, and keeps three currencies (Funds, Connections, Standing). Threshold notices when a firm starts failing or holds 40% of its sector. AI countries' firms play the same way. Switched off in a running game, the firms stop and resume from where they were when it is switched back on. On by default from 1.8.0. |
| `cultural_friction_rule` | enabled | A yearly figure of how strongly a country's primary cultures react to newcomers: how many arrive, how many have not yet settled in, and how unlike them they are in heritage, language and religion, with the heritage part fading with two late social technologies and Cultural Plurality. It raises support for the cultural majority and fascist movements, adds to their organizations' militancy and can bring on the nativist backlash event. *Disabled*: none of it; switched off in a running game, it ends at each country's and state's next yearly update |
| `te_luminaries_rule` | enabled | Named scientists and artists make their names in countries with good schools, and film stars, singers and athletes from Film on, and explorers, aviators and astronauts after great deeds. Each speeds research, raises the output of the arts, draws migrants and cultural pull or adds prestige where they live, and leaves for a country that suits them better, unless home gives them a reason to stay. *Disabled*: none appear |
| `te_rebellions_rule` | enabled | Rebellions and Proxy Warfare together: a people's movement can take up arms in the hills before it becomes a revolution, land taken in a war needs a garrison, and a country can arm the enemies or the rebels of a rival. Written against the *disabled* setting, so a game begun before the rule existed runs both. *Disabled*: both end within a month; garrison barracks already built stay |
| `te_nationalization_rule` | **disabled** | **Untested.** A country where foreigners own much of the economy gets a Foreign Property journal entry: it can give one owner's government notice, hear its answer (a price, a share in the profits or a refusal), and take its property for the full price, a third or nothing. An owner who isn't paid in full presses a claim, organizes a boycott or threatens war. Disabled: nationalization as in the base game, and the Nationalization Question for new countries |
| `te_service_workers_rule` | **disabled** | **Untested.** A ninth interest group, Service Workers, for people in services and small firms outside the unions. It grows with services and is weaker where labor law favors the unions. A trial: no event or law knows it yet, and it joins an existing party rather than having its own |
| `te_batch_investment_rule` | enabled | A late-game speed measure. Once a country's investors queue hundreds of building levels a week, each building they pick at home is queued as a batch (a tenth of its size, a hundred levels at most; a fiftieth and ten for a building that makes a local good), so the engine's weekly investment pass makes a small fraction of its decisions. Investment abroad stays a level at a time, so less of it goes abroad. Disabled: one level at a time, as in the base game |
| `te_organizations_rule` | **enabled** | International organizations beside the power blocs: countries found and join standing bodies for defense, trade or consultation, several at once, and vote on members, on how closely they are bound and on whom they act against. A save from before the rule runs it. On by default from 1.9.0 |
| `te_air_war_rule` | **enabled** | Strategic air war: a country forms air wings at its Air Bases and at war can send them each month against an enemy's industry, railways or cities, or keep them for home defense. Raids damage states, kill people and change war support. A save from before the rule runs it. *Disabled*: aircraft only fight in armies. On by default from 1.9.0 |

Every rule but `banking_system_rule`, `free_market_construction_rule`,
`internal_resettlement_rule`, `demographics_rule`, `te_tax_code_rule`, `te_small_economy_construction_rule` and
`assimilation_cultures_rule` is a
straight on/off pair; the first has a third, *simplified* setting, the second three more market settings, *without AI
retooling costs*, *without retooling costs* and *without maintenance*, the third an *AI voluntary only* setting, the
fourth a *display only* setting between full and disabled, the fifth a second enabled setting that adds customs and a
third, light setting, the sixth three strengths besides off, and the last three settings none of which switches it
off (see the table above).

Loc keys for each rule live in `localization/english/te_game_rules_l_english.yml`, except the tax code's, which sit with the rest of its loc in `te_tax_l_english.yml`. The gating pattern (`is_shown_when_inactive`, on-action `return = yes` guards, etc.) is documented in `docs/systems/mod_systems/game_rules.md` § Game Rules.

---

## Gameplay systems

This section is a high-level catalog. Each system has a more detailed file in `docs/systems/mod_systems/` (indexed by `docs/systems/mod_systems.md`) and (for journal-entry-driven systems) `docs/systems/journal_entry_systems.md`. File-path pointers below cover the *script* side; localization is split across `localization/english/te_*_l_english.yml` (auto-organized by `organize_loc.py` — never hand-edit categorization, only keys).

### Economy & finance

- **Banking cycle (`je_banking_cycle`)** — 7-tier phase economy (panic → frenzy) with momentum, bubble pressure, asymmetric crash detection, and contagion via trade ties. 60+ scripted buttons spanning market, command-economy, and cooperative-ownership tool sets. Two `script_only` modifiers (`country_banking_random_momentum_mult`, `country_banking_crash_chance_mult`) let laws and techs tune volatility and crash chance.
  - Files: `common/journal_entries/je_banking.txt`, `common/scripted_effects/banking_cycle_effects.txt`, `common/scripted_buttons/banking_alt_economy_buttons.txt`, `common/scripted_progress_bars/extra_progress_bars.txt`, `events/banking_cycle_events.txt` (83 event blocks).
- **Legislated tax code (`je_tax_code`, experimental, `te_tax_code_rule` off by default)** — replaces the taxation law and tax level with one enacted code: wage, dividend, rural, head and consumption rates, taxed goods and relief, changed only by tax bills that interest groups commit to (offers, promises, force-through) and that take effect on the 1st of a month; AI countries legislate through the same commands. A light setting keeps the taxation laws as bounds and sets each rate at once, with interest groups reacting to each change. Budget panel's Tax Code tab plus the journal entry.
  - Files: `common/journal_entries/je_tax_code.txt`, `common/scripted_effects/te_tax_*.txt`, `common/scripted_triggers/te_tax_*.txt`, `common/script_values/te_tax_*.txt`, `gui/journal_entry_widgets/te_tax_*.gui`, `scripts/generators/gen_tax_code.py`; design of record `docs/systems/tax_code_schema.md`.
- **Construction as a market good (FMC architecture)** — replaces the monolithic country-construction resource with a three-layer chain: vanilla construction sector produces a `construction` good → market clears it → an auto-placed `fmc_building_construction_site` consumes it and produces vanilla `country_construction_add` for the FCFS queues. Buildings consume the construction good as ongoing maintenance; richer countries pay more (see below).
  - Files: `common/buildings/te_construction_market_site.txt`, `common/production_methods/te_construction_market_pms.txt`, `common/scripted_effects/te_construction_market_*.txt`, `common/script_values/te_construction_market_*.txt`, `events/te_construction_market_*.txt`.
- **Construction cost scaling** — `goods_input_construction_mult` scales with GDP per capita and with slack, making construction more expensive for rich countries whose workforce is fully employed: a GDP part rising about 10 percentage points per £1 of GDP per capita above £1, to +1000% at £100, times the share of it that applies, all of it while peasants and unemployed are at most 3% of the workforce and none at 15% or more (moving a third of the way each year). Wired through `on_yearly_pulse_country`. Files: `common/static_modifiers/extra_modifiers.txt`, `common/script_values/extra_script_values.txt`, `common/on_actions/extra_on_actions.txt`.
- **Excess private construction penalty** — same pattern, multiplier-scaled static modifier reapplied yearly when private construction exceeds capacity.
- **Strategic reserve (`je_strategic_reserve`)** — national stockpile system for grain, ammunition, and oil. Storing/withdrawing interacts with the market through transient hub-building modifiers; per-good signed weekly rate plus a shared step size, decay continuously. Skill `add-strategic-reserve-good` walks through extending it.
  - Files: `common/journal_entries/je_strategic_reserve.txt`, `common/buildings/07_zz_te_strategic_reserve.txt`, `common/scripted_buttons/st_res_buttons.txt`, `common/scripted_effects/st_res_effects.txt`, `common/script_values/st_res_script_values.txt`, `common/static_modifiers/extra_modifiers.txt` (search `sr_`), `common/modifier_type_definitions/st_res_modifier_types.txt`, `gui/journal_entry_widgets/strategic_reserve_widget.gui`, `docs/systems/strategic_reserve_system.md`.
- **Transport goods** — Transportation (local) is all movement inside a state, pops' travel and industry's freight alike, made by railways, highways, airports and logistics companies; Merchant Marine is shipping between markets, made by ports and shipping companies and bought by Trade Centers. Railway and port infrastructure counts per level. See `docs/systems/mod_systems/transport_goods.md` § Transport goods.
- **Resource deposits** — `deposits_config.json` + `resources.py` regenerate map state-region files with mod-tuned deposits.
- **Pop needs curves & buy packages** — `pop_needs_curves.py` regenerates `common/buy_packages/00_buy_packages.txt`; covers convenience, services, and luxury good consumption against SoL/strata.
- **SoL Expectations System** — adaptive expectation lag: when SoL rises suddenly, expectations follow with a configurable half-life (default 5 years), creating contentment-then-correction dynamics. Vanilla `state_expected_sol_*` modifiers from techs/laws/IG traits are converted to `country_sol_expectations_target_add` via `INJECT:` files. Files: `common/scripted_effects/sol_expectations_effects.txt`, `common/static_modifiers/sol_expectations_modifiers.txt`, `common/on_actions/sol_expectations_on_actions.txt`, plus `sol_expectations_vanilla_injections.txt` under `technologies/`, `laws/`, `interest_group_traits/`.

### Diplomacy & geopolitics

- **United Nations (`je_united_nations`)** — full UN simulation: founding, membership, an authority bar (0–100) that follows the state of the world, five tiers whose enforcement scales resolutions, charter reforms that raise the ceiling, a crisis that can end in dissolution and a later refounding, Security Council with veto power, expulsion votes, 18 vote topics, 8 specialized agencies (WHO, UNESCO, ICJ, UNHRC, IAEA, UNEP, UNHCR, UNOOSA), graduated-binding-resolution model, and a `join_united_nations` treaty article.
  - Files: `common/journal_entries/je_united_nations.txt`, `common/scripted_buttons/un_buttons.txt`, `common/scripted_effects/un_vote_effects.txt`, `common/scripted_progress_bars/un_progress_bars.txt`, `common/script_values/un_script_values.txt`, `common/scripted_triggers/un_permanent_member_triggers.txt`, `common/scripted_triggers/un_resolution_triggers.txt`, `common/on_actions/un_on_actions.txt`, `events/un_events.txt`, `events/un_vote_events.txt`. Generator `gen_un_button_descs.py` keeps loc in sync with effect bodies.
- **Decolonization (`je_colonial_empire`)** — stability progress bar (0–100), three colonial programmes and three decolonization decisions, 21 events covering negotiations, crackdowns, releases, GP stances, the Suez-crisis model, and post-independence partition / strongman / non-alignment events. Designed so most colonial powers except top GPs lose most colonies after the `decolonization` tech.
  - Files: `common/journal_entries/je_colonial_empire.txt`, `common/scripted_progress_bars/extra_progress_bars.txt`, `common/scripted_buttons/colonial_empire_buttons.txt`, `common/script_values/colonial_empire_values.txt`, `common/scripted_triggers/colonial_empire_triggers.txt`, `common/scripted_effects/decolonization.txt`, `common/scripted_effects/colonial_collapse_effects.txt`, `events/decolonization_events.txt`. Reviewed in `docs/archive/decolonization_review.md`.
- **Colonial collapse** — separate from the JE; tiny, poor AI countries are absorbed by AI neighbours or revert to decentralized once any country has researched decolonization tech (see `colonial_collapse_effects.txt`).
- **Nuclear weapons (`je_nuclear_program`)** — one entry for the programme, posture and crises: a Great Power-only warhead programme (progress bar, first-mover bonuses, stockpile, world-first detection), plus doctrine, readiness, launch authority, upkeep, incidents and nuclear crises for anyone armed or party to a crisis. Diplomatic actions: `nuke_diplo_action`, `tactical_nuke_diplo_action`. Treaty articles: `nuclear_disarmament`, `nuclear_program_aid`, `nuclear_program_pause`. Files: `common/journal_entries/je_nuclear_program.txt`, `common/scripted_buttons/nuclear_program_buttons.txt`, `common/scripted_effects/nuclear_weapon_effects.txt`, `common/scripted_triggers/nuke_triggers.txt`, `common/diplomatic_actions/nuke.txt`, `events/nuclear_weapon_events.txt`.
- **World War (`je_world_war`)** — leadup → active → post-war lifecycle; ideology classification (democratic/communist/fascist/authoritarian/non-aligned); rearm/appease/lend-lease leadup buttons; total-war-economy / propaganda / rationing wartime buttons; strain & exhaustion at 2y / 4y; peace conference + war crimes + new order + new rivalry events. **Disabled by default.** Files: `common/journal_entries/world_war_je.txt`, `common/scripted_buttons/world_war_buttons.txt`, `common/scripted_triggers/world_war_triggers.txt`, `common/script_values/world_war_values.txt`, `events/world_war_events.txt`.
- **Treaty articles with entity selection** — extends vanilla treaty system with articles that target *companies*, states, goods, laws, etc. Implemented articles include corporate (`seize_company`, `disband_company`, `enforce_privatization`, `free_port_concession`, and `corporate_concessions`, which licenses one named company's concessions abroad while the Private Actors rule is on), humanitarian (`minority_protection`, `cultural_exchange`, `religious_mission_rights`, `population_transfer`), military (`dmz_and_disarmament`, `nuclear_disarmament`, `nuclear_program_pause`, `intelligence_sharing_pact`, `joint_military_exercises`), aid/influence (`request_influence`, `extend_influence`, `crisis_resolution`, `education_aid`, `healthcare_aid`, `security_aid`, `science_aid`), environmental (`enforce_emissions_reduction`), Grand Monument trophies (`surrender_monument`, `return_cultural_property`), and more.
  - Files: `common/treaty_articles/*.txt`, `common/scripted_effects/treaty_article_effects.txt`, `common/dynamic_treaty_names/te_dynamic_treaty_names.txt`, GUI hooks in `gui/right_click_menu.gui` / `gui/treaty_draft_panel.gui` / `gui/treaty_panel.gui`, `events/treaty_article_events.txt`. Design doc: `docs/vanilla/treaty_articles_reference.md`.
- **Diplomatic-play escalation** — additional events and script values modeling mounting tensions during diplo plays. Files: `common/scripted_effects/dp_escalation_effects.txt`, `common/script_values/dp_escalation_script_values.txt`, `events/dp_escalation_events.txt`.
- **Modern elections** — events covering modern campaign dynamics, debates, and results in advanced suffrage countries. Files: `events/modern_election_events.txt`, `common/on_actions/modern_election_on_actions.txt`.
- **International relations** — assorted bilateral events tied to character interactions, diplo plays, and power blocs. Files: `events/international_relations_events.txt`.
- **Cultural hegemony (`je_cultural_hegemony`)** — share-based soft-power score from art production, prestige, SoL delta, recent tech firsts, monuments, megaprojects, and modifier hooks. Drives migration attraction, foreign-country expectation pressure, and legitimacy reduction on rivals. Player controls: cultural-program funding, world expositions, cultural institutes, global media campaign, cultural protectionism.
  - Files: `common/journal_entries/je_cultural_hegemony.txt`, `common/script_values/cultural_hegemony_script_values.txt`, `common/scripted_effects/cultural_hegemony_effects.txt`, `common/scripted_buttons/cultural_hegemony_buttons.txt`, `common/static_modifiers/extra_modifiers.txt` (search `cultural_hegemony`), `common/modifier_type_definitions/cultural_hegemony_modifier_types.txt`, `common/on_actions/cultural_hegemony_on_actions.txt`, `events/cultural_hegemony_events.txt`, `events/international_relations_events.txt` (events 2/3).
- **Covert / cyber warfare (`je_covert_warfare`)** — pact-based diplomatic actions for election interference, financial subversion, industrial / military / space espionage, influence campaigns, ideological subversion, destabilization, regime change, nuclear sabotage, cultivate assets, secure loose material, inciting colonial autonomy and sabotaging a colony (Space Race colony settings), (wartime) infrastructure sabotage / comms disruption, and Counterintelligence Support, which raises a friend's covert defences. Intelligence Capacity (literacy + GDP + rank + modifiers), six funding levels, per-target agent networks, Tradecraft, monthly per-operation detection rolls, electoral-confidence reduction on `on_election_campaign_end`. A target that catches an operation can expose it or let it run and watch it (Known Foreign Operations panel); being caught spying on a friend costs the attacker legitimacy and lobby appeasement at home, and an exposure turns the target's public against the attacker's friends. Covert defences sourced from techs/laws/institutions.
  - Files: `common/journal_entries/je_covert_warfare.txt`, `common/diplomatic_actions/covert_operations.txt`, `common/scripted_effects/covert_warfare_effects.txt`, `common/scripted_buttons/covert_warfare_scripted_buttons.txt`, `common/script_values/covert_warfare_script_values.txt`, `common/static_modifiers/extra_modifiers.txt` (search `iw_` / `covert_`), `common/modifier_type_definitions/covert_warfare_modifier_types.txt`, `common/on_actions/covert_warfare_on_actions.txt`, `events/covert_warfare_events.txt`.
- **Rebellions (`je_te_rebellions`) and Proxy Warfare** — an angry movement too weak for a civil war can take up arms in the hills: it holds ground from 0 to 100, and the government picks one of four answers. Land taken in a war needs a garrison, and a country occupied in a war resists (`je_te_resistance`, `je_te_occupation`). Send Arms and Arm the Rebels let a country supply a rival's enemies. One rule, `te_rebellions_rule`, switches it all. Documented at `docs/systems/mod_systems/rebellions.md` and `docs/systems/mod_systems/proxy_war.md`.
- **Strategic air war (`je_te_air_war`)** — air wings formed by Air Bases, separate from the aircraft of the armies, bomb industry, railways or cities each month, or defend home. Documented at `docs/systems/mod_systems/air_war.md`.

### Climate & environment

- **Global warming (`je_global_warming`)** — persistent JE tracking `temperature_anomaly_display` against a 4°C goal. 7 status tiers (negligible → apocalyptic). Dynamic `global_warming` modifier scaled by current anomaly. 8 climate policies (carbon tax, renewables, climate adaptation, emission standards, reforestation, public transit, fossil fuel divestment, green building codes): players adopt and repeal them on the JE's climate dashboard widget, and the 16 scripted buttons (an adopt/repeal pair per policy, visible only to the AI) are how the AI picks them. Threshold + reversal events at 0.5°C / 1.0°C / 2.0°C / 3.0°C and (cooling) recovery events at the same milestones.
  - Files: `common/journal_entries/je_global_warming.txt`, `common/scripted_buttons/global_warming_buttons.txt`, `events/environmentalism_events.txt`. The `enforce_emissions_reduction` treaty article (`common/treaty_articles/109_enforce_emissions_reduction.txt`) forces a market leader to keep all major mitigation policies active.
- **Pollution per state** — `pollution_on_action` (monthly state pulse) drives state-scoped pollution modifiers; consumed by GW and several event flows.

### Society, culture & demographics

Several **social-movement journal entries** model major modern movements. Most carry a `modifiers_while_active` modifier (`je_civil_rights` does not), and each has monthly pulse events and AI-tuned multi-option choices. Fail states vary: `je_human_augmentation` fails on `law_human_purity`, `je_digital_rights` on the full surveillance state, `je_mental_health` on punitive justice past its era, `je_civil_rights` when support drains to 0 — while `je_post_scarcity` has `fail = { always = no }` and can only time out. Documented at `docs/systems/mod_systems/social_movements.md` § Social Movement Journal Entries; the JE files themselves are the authority — `ls common/journal_entries/` is the live roster.

| JE | Trigger tech | Win condition (`complete`) | Files |
|---|---|---|---|
| Human augmentation | `biohacking_and_human_augmentation` OR `brain_computer_interfaces` (via `has_augmentation_tech`) | any of `law_regulated_augmentation_market` / `law_mandatory_augmentation` / `law_unrestricted_augmentation` | `common/journal_entries/je_human_augmentation.txt`, `events/augmentation_events.txt` |
| Digital rights | `automated_surveillance` OR `cybersecurity` | `law_strong_privacy_rights` | `common/journal_entries/je_digital_rights.txt`, `events/surveillance_events.txt` |
| Post-scarcity | `universal_basic_income` | `law_post-scarcity` | `common/journal_entries/je_post_scarcity.txt`, `events/post_scarcity_events.txt` |
| Mental health | `mental_health_awareness` | `law_rehabilitation_focused_criminal_justice` **and** `institution_social_security` investment ≥ 4 | `common/journal_entries/je_mental_health.txt`, `events/mental_health_events.txt` |
| Civil rights | `civil_rights_movement` | `civil_rights_support_bar` ≥ 100, **or** `law_minority_rights_affirmative_action`, **or** (`law_multicultural` **and** `law_minority_rights_protection`) | `common/journal_entries/je_civil_rights.txt`, `common/scripted_effects/civil_rights_effects.txt`, `events/movement_events_te.txt` |

Movements **without** a dedicated journal entry are carried by event content instead: LGBTQ+ rights (`LGBTQ_rights_movement`) and second-wave feminism (`second_wave_feminism`) in `events/society_technology_events.txt` + `events/social_tensions_events.txt`, decline of organized religion (`decline_of_organized_religion`) in `events/social_tensions_events.txt` (counterbalanced by `events/religious_revival_events.txt`), and environmentalism (`environmental_movement`) in `events/environmentalism_events.txt` under the Global Warming JE.

Plus:

- **Religious revival** — 7 events (television, pop culture, social media, civil rights, globalization, sexual revolution, social-justice movements) counterbalance Devout-IG decline; per-religion variant text (Islamic, Dharmic, Jewish, default). `events/religious_revival_events.txt`, `common/static_modifiers/extra_modifiers.txt` (`rre_*`).
- **Custom religion (`je_create_new_religion`)** — player-only multi-stage wizard for creating a custom religion (ideologies, traits, name, religious group). `common/journal_entries/timeline_extended_journal_entries.txt`, `common/religions/custom_religion.txt`, `common/customizable_localization/zzz_extra_custom_loc.txt`, `common/scripted_buttons/timeline_extended_scripted_buttons.txt`.
- **Political lobbies extension** — *not shipped.* Additional lobby types beyond vanilla were implemented and then **reverted** after they crashed new-game start; no `common/political_lobbies/` content exists in the mod today, and `common/political_lobby_appeasement/` holds a single always-usable factor, Covert Warfare's `appeasement_covert_spying_exposed`. The design and the engine findings from that attempt are preserved for a re-attempt in `docs/archive/political_lobbies_design.md`.
- **Modern political movements & parties** — three new parties (`green_party`, `populist_party`, `technocratic_party`), modifications to vanilla movements, new ideological movements. `common/parties/`, `common/political_movements/`, `common/political_movement_pop_support/`.
- **Heir education (`je_heir_education`)** — EU4/CK3-style heir mentorship: 8 focus toggles across attribute / ideology / IG axes, monthly probabilistic gain, 5-tier trait resolution, hidden intelligence stat, rebel-child mechanic. 15 ruler aptitude traits. `common/journal_entries/je_heir_education.txt`, `common/scripted_effects/heir_education_effects.txt`, `common/scripted_buttons/heir_education_buttons.txt`, `common/character_traits/ruler_aptitude_traits.txt`, `events/heir_education_events.txt`.
- **State collapse (`je_state_collapse`)** — failed-state mechanic: while average SoL stays below 4, a counter fills over 52 weeks; when it fills, every state loses its barracks, naval, military base, port, railway, university and administration buildings, all institutions and ministries reset, `failed_state_modifier` applies, and the counter starts again. The entry never completes: it goes inactive when SoL recovers. `common/journal_entries/timeline_extended_journal_entries.txt`, `common/scripted_effects/extra_effects.txt`.
- **Migration crowding** — density-based (`state_population / arable_land`) reduction in migration pull, scaled quadratically up to a 10× density knee then linearly. Counter-modifier `state_migration_crowding_density_mult` from `institution_ministry_of_urban_planning`.
- **Dynamic homelands** — monthly progress bars that create / remove homelands based on primary-culture status and population thresholds, with live blocker explanations in the state panel.
- **Culture merges** — 54 merges of related cultures (North and South German into German, Yankee and Dixie into American, French, Italian, Spanish and Portuguese into Latin), seventeen of them across language families once Universal Translation is researched (Flemish and Wallonian into Belgian, every Romance, Germanic and Slavic culture into European). A yearly census measures each part's hold, acceptance and standard of living across a country's sphere; each merge has a journal entry and a start button; a share of every joined part's pops converts each year, and once the merged culture holds 60% of a part's homeland, every remaining pop of that part switches. Generated by `scripts/generators/gen_culture_merges.py` from `culture_merges_config.py`; documented at `docs/systems/mod_systems/culture_merges.md`.
- **Cultural acceptance** — extended yearly cultural-acceptance accumulation tied to homeland status and policies.
- **Tourism** — per-state tourism modifier scaled by city ranks, excess infrastructure, art production, parks, and monuments. ~3000 lines of state-region script values in `common/script_values/tourism.txt`. Re-applied via `on_monthly_pulse_state`.
- **City rank tiering** — city tier updates monthly, used in tourism and cultural displays.
- **Pop ideology / IG-feminism** — `apply_ideologies.py` regenerates `common/ideologies/modified.txt` from `ideology_modifications.py`; `ig_feminism.py` regenerates `common/interest_groups/zz_te_ig_female_chance.txt`, which INJECTs higher female commander/politician/agitator chances into vanilla's interest groups.

### Military & defense

- **Combined arms** — barracks composition (mix of unit types in formations) drives a country-scope bonus when `country_combined_arms_bonus_enabled_bool` is set. `common/scripted_effects/combined_arms_effects.txt`, `common/scripted_triggers/combined_arms_triggers.txt`, `common/character_traits/combined_arms_traits.txt`. Wired in `extra_on_actions.txt` via `on_building_built` / `on_character_recruitment` / `on_military_formation_created`.
- **New combat unit types** — modern formations (mechanized, aviation, missile, drones, etc.). `common/combat_unit_types/extra_combat_units.txt`, `common/combat_unit_groups/extra_combat_unit_groups.txt`, `common/mobilization_options/extra_mobilization_options.txt`.
- **Ship types & modifications** — extended naval roster (modern ship classes) with utility modifications. `common/ship_types/`, `common/ship_modifications/`.
- **Resettlement** — special government program to relocate populations between states. `common/buildings/07_zz_te_resettlement.txt`, `common/production_methods/resettlement_pms.txt`, `common/scripted_effects/extra_effects.txt`.

### Space & post-scarcity

- **Space race (`je_space_race_*`)** — 6 milestones (suborbital → orbital → moon landing → outer-system probe / Mars landing → interstellar probe; the Moon Base milestone is retired and kept only for old saves), a passive 11-year transit JE after the probe launches, and repeatable Solar System Colonization with 40 globally-claimed colony sites across 6 stages, the Moon's six first. Per-JE Safe vs Ambitious approach, funding levels (a cap from 3, raised by techs, and up to six levels past it at diminishing pace), "The First" bonuses, decaying-failure modifiers. Cross-system tied to the UN, the SpaceX / Lockheed Martin / Roscosmos companies, the Space Elevator, the Space Mine (an event), and tourism. The Interstellar Probe lands one of 30 results across 4 categories (dead worlds, astrophysical wonders, biological discovery, intelligence/tech-signatures).
  - Files: `common/journal_entries/je_space_race.txt`, `common/scripted_buttons/space_race_buttons.txt`, `common/scripted_effects/space_race_effects.txt`, `common/scripted_triggers/space_race_triggers.txt`, `common/script_values/space_race_values.txt`, `common/static_modifiers/space_race_modifiers.txt`, `common/on_actions/space_race_on_actions.txt`, `events/space_race_events.txt`, `events/space_race_colony_events.txt`, `events/probe_result_events.txt`.
- **Wonder buildings & megaprojects** — `common/buildings/08_zz_te_wonders.txt` holds 39 buildings built through the normal construction queue: 36 real-world wonders (`unique = yes`, one per world), the Continental Union HQ (one per continent), and the UN and power-bloc headquarters. Plus 7 megaprojects with two-phase construction (buildable construction site → completed building via scripted effect on accumulated progress; `common/buildings/extra_buildings.txt`): Space Elevator, Solar Collector hub + receivers, Orbital Battlestation, Mind Upload Nexus, Antimatter Facility, Nanofabrication Center, Consciousness Network. `common/buildings/08_zz_te_wonders.txt`, `common/scripted_effects/extra_effects.txt`, `common/scripted_triggers/wonder_triggers.txt`, `common/on_actions/wonder_events_on_actions.txt`, `events/wonder_events.txt`. Design pattern documented in `docs/vanilla/wonder_buildings_reference.md`.
- **Vanilla company buildings** — 206 of vanilla's 221 companies get a flagship building/PM cluster (289 active company buildings in all, counting the mod's own companies). `common/buildings/company_buildings.txt`, `common/company_types/extra_companies_vanilla_updates.txt`, `common/scripted_effects/company_building_cleanup_effects.txt` (cleanup on company disband). Reference: `docs/vanilla/vanilla_company_buildings_reference.md`.

### Country shape

- **Formable countries** — additional formable nations with optional government-flavored dynamic names. `common/country_definitions/te_formable_countries.txt`, `common/country_formation/te_formable_countries.txt`, `common/dynamic_country_names/te_formable_countries.txt`, `common/geographic_regions/te_formable_regions.txt`, `common/diplomatic_plays/te_unification_plays.txt`. Skill `add-formable-country` automates additions. `common/dynamic_country_names/te_vanilla_country_names.txt` renames a vanilla tag's government-flavored names (today the USA's, via `REPLACE:USA`).
- **Power blocs** — extra principles, principle groups, identities, and names: historical names any bloc can take and names from the founder's capital city ("Berlin Pact", "League of Vienna"), while the AI no longer draws the base game's catch-all names (Grand Coalition, United Front, …). `common/power_bloc_*/`. The `gen_pb_principle_unlock_descs.py` generator keeps unlock-boolean loc descriptions in sync.
- **Government types** — additions for modern political forms. `common/government_types/timeline_extended_governments.txt`.
- **Country ranks** — no threshold changes; the mod only `INJECT`s modifiers into the vanilla ranks: cultural pull, covert operation slots and intelligence capacity for great and major powers (`common/country_ranks/extra_country_ranks.txt`), and credit standing plus loan interest by rank (`common/country_ranks/te_monetary_rank_injections.txt`).

### UI / GUI extensions

The `gui/` folder contains overrides for vanilla panels (treaty draft, market panel, military formation panel, power-bloc panel, states panel, production methods, building details, building browser, …), plus mod-specific additions:

- **States panel** — extra status widgets (Homeland Dynamics, Arable Land, Migration Crowding, Solar Collector slots), plus a tourism breakdown.
- **Treaty draft / right-click menu** — entity-selection plumbing for treaty articles that target companies / states / goods / laws.
- **Power bloc formation / panel** — formation flow extensions and principle selection window.
- **Strategic Reserve widget** — `gui/journal_entry_widgets/strategic_reserve_widget.gui`.
- **Construction panel** — FMC integration (visualizes the construction-good market).

GUI modding patterns are documented in `docs/guides/gui_modding_guide.md`.

---

## Repository layout

### Mod data

The Clausewitz engine reads only these top-level entries (everything else stays in the repo):

| Path | Contents |
|---|---|
| `common/` | All Paradox entity types — laws, technologies, buildings, journal entries, events triggers / effects / buttons, static modifiers, modifier-type definitions, treaty articles, decrees, decisions, ideologies, interest groups, …. The mod uses every vanilla entity type plus a few mod-only directories. |
| `events/` | One event file per system (banking_cycle, decolonization, world_war, space_race, …). 38 files. |
| `gui/` | Overridden / extended panels and widgets. Many vanilla panels are copied wholesale and then patched. |
| `localization/english/` | YAML loc files. The 29 `te_*_l_english.yml` files are auto-categorized by `organize_loc.py`. The `replace/` subfolder contains overrides for vanilla loc keys (e.g. `fertilizer` → "Chemicals"). The mod is written in English: `scripts/deploy.sh` builds each of the game's ten other languages at deploy time (not committed), from the English plus that language's translation memory where one exists (German, Spanish and Russian, machine-translated; `i18n/README.md`), so no player sees raw keys. |
| `gfx/` | Event pictures, interface icons, portraits, unit illustrations. |
| `map_data/state_regions/` | Per-region resource deposits, regenerated from `deposits_config.json` by `resources.py`. |
| `.metadata/metadata.json` | Mod metadata — name, version, supported game version, tags. Vic3 reads this instead of a top-level `descriptor.mod`, which this mod does **not** have; the deploy script copies the whole directory. The launcher's picture is `thumbnail.png` at the repo root, which `scripts/deploy.sh` ships beside it. |

The `common/` directory is the bulk of the mod. Highlights of less-obvious subdirectories:

- `common/_meta/` — repo-side metadata: `modifier_patterns.yml` (catalog seed for the mod-state-server's pattern engine), `duplicate_image_allowlist.yml` (allowlist for the `/duplicate-images` validator), `generated_standin_icons.yml` (generator stand-in icon globs for `/placeholder-icons`).
- `common/script_values/` — keep big systems' math in their own files (`tourism.txt`, `colonial_empire_values.txt`, `un_script_values.txt`, `world_war_values.txt`, `dp_escalation_script_values.txt`, `te_construction_market_*.txt`, `space_race_values.txt`, `cultural_hegemony_script_values.txt`, `covert_warfare_script_values.txt`, `st_res_script_values.txt`, `gui_chart_script_values.txt`); the catch-all is `extra_script_values.txt`.
- `common/scripted_effects/` and `common/scripted_triggers/` — same per-system split. Cross-cut helpers live in `extra_effects.txt`, `ig_approval_effects.txt`, `build_effects.txt`, etc.
- `common/scripted_buttons/` — per-system button files (banking, colonial empire, covert warfare, cultural hegemony, global warming, heir education, nuclear program, space race, strategic reserve, UN, world war) plus a catch-all `timeline_extended_scripted_buttons.txt` (central-bank `cb_*` tools and the custom-religion wizard).
- `common/scripted_progress_bars/` — per-system bars (`extra_progress_bars.txt`, `heir_education_progress_bars.txt`, `st_res_progress_bars.txt`, `un_progress_bars.txt`).
- `common/static_modifiers/` — `extra_modifiers.txt` is the catch-all (large); per-system files for SOL expectations, space race, heir education, law / ministry-law enactment, FMC.
- `common/modifier_type_definitions/` — every dynamic modifier type registered for mod entities. The catch-all is `mod_entity_modifier_types.txt`, plus per-system files (`st_res_modifier_types.txt`, `tech_gate_modifier_types.txt`, …). Note the per-entity registration requirement for `building_*`, `goods_output_*`, `state_building_*`, and `ship_battle_against_ship_type_*` axes (see `docs/guides/scripting_best_practices.md`).
- `common/on_actions/` — 19 files; the spine is `extra_on_actions.txt`, which wires monthly/yearly pulses, immediate triggers (on_company_disbanded, on_building_built, on_law_activated, …), and FMC market hooks. Pulse routing for every system is enumerated in `docs/systems/mod_systems/on_actions.md` § On-Actions Reference.
- `common/customizable_localization/` — custom loc functions (e.g. dynamic strategic-reserve labels, lobby naming).
- `common/game_concepts/` — concept definitions (`extra_concepts.txt`) used in tooltip cross-links.
- `common/institutions/_institutions.info`, `common/diplomatic_plays/_diplomatic_plays.info`, etc. — Paradox `.info` schema files (informational, not loaded by the engine).

A few directories are owned by **generators** — never hand-edit:

- `common/buy_packages/00_buy_packages.txt` ← `pop_needs_curves.py`
- `common/ideologies/modified.txt` ← `apply_ideologies.py` (input: `ideology_modifications.py`)
- `common/interest_groups/zz_te_ig_female_chance.txt` ← `ig_feminism.py`
- `common/interest_groups/zz_te_ig_attraction.txt` ← `scripts/generators/gen_ig_attraction.py`
- `common/scripted_effects/extra_law_consistency_generated.txt` ← `gen_law_consistency.py`
- `localization/english/te_*_l_english.yml` ← `organize_loc.py` (categorization)
- `localization/english/te_un_button_effects_l_english.yml` ← `gen_un_button_descs.py` (effect descs)
- `localization/english/te_power_bloc_unlocks_l_english.yml` (`*_pb_principles_bool_desc` keys) ← `gen_pb_principle_unlock_descs.py`
- `map_data/state_regions/*.txt` ← `resources.py` (input: `deposits_config.json`)
- Cost-comment headers in `common/production_methods/extra_pms.txt` and `unique_pms.txt` ← `pm_costs.py`

A machine-readable map of file → owning generator is at `/auto-generated` on the mod-state server, and as documentation in `docs/auto_generated_files.md`.

### Python tooling (repo root)

Files at the repo root form the data-server spine plus a handful of one-shot generators that auto-run as post-load passes when the server reloads.

| File | Role |
|---|---|
| `paradox_file_parser.py` | Tokenizer + recursive-descent parser for Paradox `.txt`. Handles `REPLACE:` / `INJECT:` directives, BOM, brace nesting, comments. |
| `mod_state.py` | `ModState` class — loads vanilla + mod data via the parser, builds reverse-localization index, exposes `localize` / `unlocalize` / `search_localization`. |
| `mod_state_server.py` | Long-running HTTP service over `ModState` (port 8950). Logs to console (INFO) and `mod_state_server.log` (DEBUG). Auto-runs the post-load generators below on startup and `POST /reload`. Holds the state and the route table; the handlers and the post-load chain are in `server/` (#1537). |
| `mod_state_client.py` | CLI client over the server. `python mod_state_client.py <command> [args]`. |
| `mod_state_script.py` | Regenerates `docs/engine/laws.txt`, `docs/engine/technologies.txt`, `docs/engine/buildings.txt`, `docs/engine/goods.txt`, `docs/engine/combat_units.txt` from parsed mod state. Auto-runs on server startup/reload. |
| `engine_docs_render.py` | Renders engine-doc logs into grep-able reference files in `docs/engine/` (`vic3_triggers_effects_reference.md`, `triggers_summary.txt`, `effects_summary.txt`, `modifiers_summary.txt`, `country_triggers.txt`, …). |
| `event_magnitude_audit.py` | Detects hardcoded delta values in events for fast-scaling resources (prestige, treasury, bureaucracy, construction). Powers `/event-magnitude-audit`. |
| `game_log_reader.py` | Parses Vic3 runtime `error.log` / `debug.log` / `game.log` / `gui.log`. Powers `/logs`, generates `docs/engine/error_log_digest.md`. |
| `pm_balance_lib.py` | Library: parses cost-comment annotations on PMs, computes balance flags (HIGH-PROFIT / DEEP-LOSS / THROUGHPUT / etc.). Used by the `balance` annotator. |
| `tech_unlocks_lib.py` | Library: walks every `common/<dir>/*.txt`, builds a tech → entities inverted index. Used by `/tech-unlocks` and `/unlocked-by`. |
| `annotators.py` | Tiny annotator registry — enriches entity-listing endpoint responses with audit-derived metadata via `?annotate=<name>` post-processing. |
| `path_constants.py` | Single source of truth for repo and Paradox install paths. Imported almost everywhere. |
| `pop_needs_curves.py`, `apply_ideologies.py`, `ig_feminism.py`, `pm_costs.py`, `resources.py`, `gen_pb_principle_unlock_descs.py`, `gen_un_button_descs.py`, `gen_carbon_capture_pms.py`, `gen_law_consistency.py`, `organize_loc.py`, `gen_event_inventory.py`, `bom_normalizer.py` (+ `scripts/generators/gen_company_building_cleanup.py`, `scripts/generators/gen_covert_tech_theft.py`, `scripts/generators/gen_seabed_basins.py`) | The 16 file-rewriting post-load transformers (`POST_LOAD_REGENERATORS`). Each exposes a `regenerate(mod_state=None)` entry point and runs on every full server `/reload` (skip via `VIC3_SKIP_POST_LOAD_GENERATORS=1`); each also has a standalone CLI with `--dry-run` where applicable. Canonical roster + per-module outputs: `docs/guides/python_tools.md` § Auto-run on server reload. |
| The `*_audit.py` modules in `POST_LOAD_AUDITS` (`server/post_load.py`) | The read-only post-load audits. `docs/guides/audits.md`, generated from `audit_registry.py`, lists every one with what it catches. Same `regenerate(mod_state=None)` contract, but they write only their reports under `docs/engine/`, so `POST /reload?audits_only=true` leaves the working tree otherwise untouched. Findings come back in the `/reload` response's `warnings` array. |
| `ideology_modifications.py` | Plain Python data file: ideology attitude modifications consumed by `apply_ideologies.py`. |
| `deposits_config.json` | Resource-deposit declarations consumed by `resources.py`. |
| `vanilla_companies.txt` | Reference list of vanilla companies (input to company-building generators). |
| `test_*.py` | Unit / integration tests (parser, event balance, engine-coverage validator, post-load generators, pm-balance lib, pattern engine, annotators, tech-unlocks lib, duplicate-image detection, engine-log parsers, engine-docs renderer, event magnitude audit, game-log reader). Each module has a runnable `__main__`. |
| `requirements.txt` | Core deps: `requests`, `pyyaml`, `regex`, `numpy`. Image-generation deps (`torch`/`diffusers`/etc.) are commented out. Use `.venv/bin/python` for server-touching commands. |

### Scripts (`scripts/`)

| Path | Role |
|---|---|
| `scripts/deploy.sh` | rsync the engine-required top-level entries (`common/`, `events/`, `gui/`, `gfx/`, `localization/`, `map_data/`, `.metadata/`, plus `thumbnail.png`) into the Paradox mod folder, then the non-English loc copies staged by `gen_non_english_loc.py`. The 1946 and 2026 starts (`companions/late_start_1946`, `companions/modern_start_2026`) go beside it as mods of their own, `<mod folder>_1946Start` and `<mod folder>_2026Start`. Dry-run by default; pass `--apply` to actually copy. Override target via `VIC3_MOD_DEPLOY_TARGET=...`. |
| `scripts/local_edits.py` | Your own changes to the deployed mod, put back by every deploy: listed in `<mod folder>.local_edits.json` beside the mod folder (`add FILE FIND REPLACE [--entry NAME]` records one), staged into `build/local/` by `deploy.sh`. An edit that no longer fits stops the deploy; `deploy.sh --apply --release` leaves them all out, for a Workshop upload. |
| `scripts/watch_deploy_on_edit.sh` | Continuous deploy watcher (inotifywait with polling fallback). Auto-started by VS Code via `.vscode/tasks.json`. |
| `scripts/format_paradox_tabs.py` | Re-tabs brace-based Paradox `.txt` files from inferred brace depth. Only safe for brace-format `.txt` — *never* on YAML / JSON / Python. `--check` for CI-style verification. |
| `scripts/snapshot_balance.py` | Snapshots PM balance metrics into `docs/data/balance_snapshot.json` for diff-based reviews. |
| `scripts/analysis/pm_balance.py` | Newton-Raphson solver for PM input amounts given target outputs and profit. |
| `scripts/analysis/pm_balance_audit.py` | Audits PM costs/profits across the catalog and prints the outlier tables that `docs/audits/pm_building_balance_review.md` is written from. |
| `scripts/analysis/pop_growth.py` | Pop-growth model (birthrate / mortality vs SoL). `--plot` for charts. |
| `scripts/analysis/combat_unit_balance_audit.py` | Combat-unit balance audit; prints the per-unit power / cost-effectiveness table behind `docs/audits/combat_unit_balance_review.md`. |
| `scripts/analysis/tech_balance_audit.py` | Tech-tree modifier balance audit against the vanilla baseline. `--refresh-baseline` rewrites `docs/data/tech_modifier_baseline.json` and bootstraps `docs/audits/mod_only_tech_modifier_baseline.md`. |
| `scripts/analysis/check_post_load_rosters.py` | Fails if a `POST_LOAD_REGENERATORS` / `POST_LOAD_AUDITS` module in `server/post_load.py` is not documented in `docs/guides/python_tools.md` and `docs/auto_generated_files.md`. Guarded by `test_post_load_rosters.py`. |
| `scripts/generators/gen_event.py` | Event scaffolder. `next-id` / `batch` / `scaffold` subcommands. Generates Paradox event boilerplate + loc keys from compact JSON specs. |
| `scripts/generators/gen_loc_files.py` | Historical one-shot: dumped loc YAML for `extra_law_events` / `ministry_law_events`. `organize_loc.py` has since folded those keys into the `te_*` files, so re-running it would resurrect stale duplicates. |
| `scripts/generators/gen_non_english_loc.py` | Stages one copy of `localization/english/` per non-English game language (`build/localization/<language>/`, header and file suffix renamed, `replace/` included), with that language's translations from `i18n/<language>/tm/` swapped in where they exist. Run by `scripts/deploy.sh` on every deploy; writes only changed files and prunes copies whose English source is gone. `--list-languages` prints the ten folder names. Pinned by `test_gen_non_english_loc.py`. |
| `scripts/i18n/translate_loc.py` | Machine-translation harness (`prepare` / `merge` / `expand` / `status`). Splits pending English into chunks with per-chunk glossaries for translation agents, checks every returned line's markup against the English, and keeps the results in the committed translation memory `i18n/<language>/tm/`. A generated file's repeated line templates go to the agents once (`prepare --templates`), and `expand` writes the other copies from that translation. Workflow and the stale-translation rule: `i18n/README.md`. Pinned by `test_translate_loc.py`. |
| `scripts/generators/gen_formable_regions.py`, `gen_fleet_entities.py` | Generate `common/geographic_regions/te_formable_regions_generated.txt` and `gfx/map/fleet_entities/02_extra_fleet_entities.txt`. Manual rerun after a vanilla strategic-region or fleet-entity change. |
| `scripts/ship_models/build_ship_model.py` | Builds the mod's own 3D ship models (#2228) in headless Blender: geometry from a script per model, a baked texture atlas, `.mesh` export through a patched io_pdx_mesh, DDS packing, install under `gfx/models/military/navy_modular/`. `--preview` renders the assembled ship. Needs Blender 4.2+. Guide: `docs/guides/ship_models.md`. |
| `scripts/generators/gen_banking_events.py` | Generator for banking-cycle event templates. |
| `scripts/generators/gen_vanilla_company_buildings.py`, `gen_vanilla_company_injects.py` | Generates the vanilla-company-building cluster (one building/PM set per vanilla company) and the corresponding `INJECT:` blocks for vanilla company definitions. |
| `scripts/generators/gen_company_building_cleanup.py` | Generates the on-disband cleanup mapping in `common/scripted_effects/company_building_cleanup_effects.txt`. |
| `scripts/generators/add_tech_modifiers.py` | Registers tech-gate booleans (`country_*_pb_principles_bool`, `country_can_use_*_bool`) and rewrites the matching `has_technology_researched` triggers into `modifier:X = yes` checks, so the tech tree shows what each tech unlocks. **Additive and idempotent** — a run on a clean tree leaves no diff. Its outputs, notably `common/modifier_type_definitions/tech_gate_modifier_types.txt`, are hand-maintained; the script only appends what is missing and never prunes, so *deleting* a gate is a manual edit in both the script's tables and the files. Pinned by `test_add_tech_modifiers.py`. Takes `--root` to target another checkout. |
| `scripts/image_pipeline/` | AI-image / DDS / video pipeline for event art and PM / law / aptitude icons. `gen_image.py` (FLUX.1-schnell), `convert_event_image.py`, `create_event_video.py`, `gen_pm_icons.py`, `gen_law_icons.py`, `gen_aptitude_icons.py`, `gen_batch_pm_icons.py`, `gen_company_logos.py`, `gen_placeholder_company_icons.py`, `convert_company_icon.py`, `gen_marines.py`, `event_image_prompts.py` (prompt registry; `--validate`), `generate_event_images.py` (3-phase orchestrator), `event_image_inventory.py`, `contact_sheet.py` (look at pictures before reusing them), `generate_icons.py` (UI icons from the `icon_prompts.py` registry, rendered, composed into vanilla's layouts, written as DDS and wired), `icon_samples.py` (the prototype sheet). Optional GPU/CUDA dependencies, normally commented out. |

### Documentation (`docs/`)

`docs/README.md` is the index — start there. The rest of the folder contains design docs, generated reference files, and per-system notes. Selected highlights:

**Reference (auto-generated, do not hand-edit):**
All under `docs/engine/`:
- `laws.txt`, `technologies.txt`, `buildings.txt`, `goods.txt`, `combat_units.txt` — flat reference of every entity, regenerated on server reload.
- `vic3_triggers_effects_reference.md`, `vic3_modifier_type_definitions_reference.md`, `triggers_summary.txt`, `effects_summary.txt`, `iterator_targets_summary.txt`, `modifiers_summary.txt`, `country_triggers.txt`, `triggers_parsed.txt`, `event_targets_summary.txt`, `on_actions_summary.txt`, `custom_localization_summary.txt`, `modifier_patterns.md` — engine docs rendered for grep.
- `engine_coverage_report.md` — output of `/validate/engine-coverage`.
- `error_log_digest.md` — game-log digest (gitignored, machine-local).
- `event_image_inventory.md` — events ↔ image/video map (gitignored, machine-local).
- `*_report.md` — one per post-load audit (the list is `docs/guides/audits.md`) plus `kill_character_audit.md`. `effect_trigger_valid_keys.txt` and `effect_trigger_context_keys.txt` are the exceptions in this folder: hand-refreshed bootstrap catalogs, not per-reload dumps.

**Player guide:** `player_guide/` holds the player-facing guide: numbered Markdown chapters, the Typst page template, `STYLE.md` (house style) and the built PDF. `scripts/build_player_guide.py` builds the PDF (needs `requirements-docs.txt`); `scripts/analysis/check_player_guide_style.py` lints the chapters. Both run in CI (the build as `--check`, which fails if the PDF is older than its sources).

**Design docs (hand-written):**
- `systems/mod_systems.md` — index over `systems/mod_systems/`, one file per gameplay system covering its files and mechanics. The single most useful design reference.
- `systems/journal_entry_systems.md` — detailed reference for the JE-driven systems.
- `systems/strategic_reserve_system.md` — architecture of the Strategic Reserve JE + Hub building.
- `guides/python_tools.md` — full mod-state-server endpoint list and AI-agent workflow.
- `guides/scripting_best_practices.md` — engine quirks, scope-chain rules, modifier validation, scripted-trigger/effect catalog. Read first when scripting modifiers or effects.
- `guides/event_creation_guide.md` — event boilerplate, image/video inventory, IG approval modifiers, AI-weight pitfalls, option-balance verification.
- `guides/gui_modding_guide.md` — comprehensive GUI modding (widgets, layout, data binding, scripted GUIs, format specifiers, GetVariableSystem, workshop patterns).
- `guides/vanilla_patch_runbook.md` — playbook for absorbing a vanilla update.
- `guides/quick_reference_ids.md` — vanilla law / IG / pop / strata IDs and modifier-duration cheatsheet.
- `vanilla/CLAUDE.md` — condensed cross-system vanilla summary; auto-loads when working under `docs/vanilla/`.
- `vanilla/vanilla_economy_reference.md` and its siblings (`vanilla_politics_`, `vanilla_states_`, `vanilla_technology_`, `vanilla_pops_`, `vanilla_war_`, `vanilla_diplomacy_`, `vanilla_colonization_`, `vanilla_formable_countries_`) — concept primers on the base game.
- `vanilla/treaty_articles_reference.md`, `vanilla/wonder_buildings_reference.md`, `vanilla/vanilla_company_buildings_reference.md` — per-system design references.
- `vanilla/vanilla_known_bugs.md` — vanilla bugs the mod can't fix, and the debug.log noise to ignore.
- `auto_generated_files.md` — file-ownership map (also at `/auto-generated`).
- `audits/script_parameterization_audit.md` — refactor patterns and helper inventory.
- `audits/combat_unit_balance_review.md`, `audits/pm_building_balance_review.md`, `audits/tech_era_appropriateness_audit.md` — system-level balance reviews.
- `audits/open_issues.md` — the running task list.
- `audits/nightly_audit_README.md` + `audits/nightly_checklists/` — the rotating judgement-based audit.
- `archive/` — deferred or superseded design docs kept for rationale (`political_lobbies_design.md`, `decolonization_review.md`, `dynamic_country_naming_feasibility.md`, `future_journal_entry_ideas.md`, `event_inspiration.md`).

---

## Developer workflow

This is a brief operations summary; canonical instructions live in `CLAUDE.md` and `docs/guides/python_tools.md`.

### Mod state server (the primary lookup)

Start manually:
```bash
.venv/bin/python mod_state_server.py
```
Loads in ~60–110 s, then listens on `http://127.0.0.1:8950`. The server **auto-starts** when VS Code opens the workspace (`.vscode/tasks.json`).

Common operations:
- `curl http://localhost:8950/status` — verify alive.
- `curl -X POST http://localhost:8950/reload` — re-parse files from disk after editing (runs the post-load generators).
- `curl -X POST 'http://localhost:8950/reload?engine_only=true'` — refresh only the engine-doc snapshot after regenerating logs in-game (skips the slow ModState rebuild and the post-load generators).
- `python mod_state_client.py <command> [args]` — CLI client.
- See `docs/guides/python_tools.md` for the full endpoint list (entity data, vocabularies, modifier patterns, engine docs, validation, event balance, game logs, search).

### Auto-deploy

`scripts/deploy.sh --apply` rsyncs only engine-required files into the Paradox mod folder (Python, docs, tests, `.git`, logs stay in the repo). The watcher (`scripts/watch_deploy_on_edit.sh`) runs continuously while VS Code is open and re-syncs on save. Manual edits made outside the editor still need a manual `./scripts/deploy.sh --apply`.

The deploy target is autodetected by `scripts/setup.py` (typically `/mnt/c/Users/<winuser>/OneDrive/Documents/Paradox Interactive/Victoria 3/mod/Vic3TimelineExtended`) and cached in the gitignored `paths.local.json`; override per-invocation via `VIC3_MOD_DEPLOY_TARGET=...`. `path_constants.mod_deploy_target` is the canonical accessor.

### Editing conventions

- Brace-based Paradox files use **tab** indentation. After large edits, run `python scripts/format_paradox_tabs.py <files>` (or `--check`).
- Don't hand-edit auto-generated files (see § Mod data ownership map). Edit the generator's input and re-run.
- Localization: prefer adding to existing `*_l_english.yml` files; `organize_loc.py` will sort and re-categorize on the next server reload. Add a new prefix to its `categorize_key` when introducing a new content family.
- After editing mod files, `POST /reload` (the watcher rsync runs independently). After editing Python tooling, restart the server.
- The Clausewitz engine **silently ignores invalid modifier names**. Validate via `/modifier-search?q=` or `/engine-docs/modifiers?q=` before introducing one. Boolean modifier types must be explicitly declared in `common/modifier_type_definitions/` — there is no auto-registration. See `docs/guides/scripting_best_practices.md` for the full set of validation rules.

### Continuous integration

Every pull request — and every push to `main`, and a daily run — runs `.github/workflows/ci.yml` on GitHub Actions: byte-compilation, the unittest suite, `ruff check .`, the Paradox tab-indentation check, a localization sanity pass (UTF-8 BOM, an `l_<language>:` header matching the file name, no duplicate keys within a file), a post-load roster / docs-drift check, a DDS header scan that rejects block-compressed textures whose dimensions are not multiples of 4, and the offline audits. (The `push` trigger is scoped to `main` on purpose: `pull_request` already covers branches, so an unscoped `push` would run the whole matrix twice per commit.) A pull request runs Python 3.12 (and byte-compiles on 3.11), with a daily tier of slow tests left out unless its diff touches what they read; a push to `main` adds the daily tier, and the daily run Python 3.11 as well. None of it needs a Victoria 3 install, so any failing step reproduces locally with the same command; audits that require the vanilla game deliberately stay out of CI.

### Dependencies

```bash
.venv/bin/pip install -r requirements.txt
```
Core deps (`requests`, `pyyaml`, `regex`, `numpy`) are required for the server plus its post-load generators. Always run server-touching commands through `.venv/bin/python` so the post-load generators can resolve their deps.

---

## Credits

The construction-market subsystem (files prefixed `te_construction_market_*` in `common/` and `events/`, plus the integration in `gui/construction_panel.gui`) is based on the third-party **Free Market Construction** mod. Credit and thanks to that mod's author.

Vanilla event picture / icon assets are © Paradox Interactive, used under their modding terms. AI-generated event art produced by the `scripts/image_pipeline/` toolchain.

## License

The repository's own work (the mod's script, interface and localization files, the Python tooling, the tests and the documentation) is under the MIT License: see [`LICENSE`](LICENSE). It does not cover Victoria 3's content, which belongs to Paradox Interactive (the files that override or quote vanilla, and `vanilla_parsed/`), or third-party material such as images under `gfx/` from other sources, which keep their own terms.
