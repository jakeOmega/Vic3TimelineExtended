# Key Mod Systems

<!-- mod_systems index -->

Reference for the gameplay systems the mod adds, one file per system in [`mod_systems/`](mod_systems/). Each covers its system's purpose, file locations and key mechanics. Before redesigning, rebalancing or extending a system, read its file.

- **Finding a section an older reference names.** Until 2026-10-31 this was one 1.2 MB file, and references from then name its sections ("`mod_systems.md` § Inheritance"). The tables list every file's `##` sections. A `###` subsection is a grep away: `grep -rn '^#.*Fast mode' docs/systems/mod_systems/`.
- **Adding a system or a `##` section.** A new system gets a file here and a row below; a new `##` section in a file gets named in that file's row. `test_mod_systems_index.py` fails on a file the index doesn't link or a `##` section it doesn't name.
- **A branch that edited the old single file.** After `git merge origin/main`, run `python3 scripts/mod_systems_split.py port`: it moves the branch's edits into the system files and puts this index back (details in the script's docstring).

## Conventions and cross-system references

| System | Covers | `##` sections |
|---|---|---|
| [Dynamic Modifier Pattern](mod_systems/dynamic_modifier_pattern.md) | Scaling a static modifier with `add_modifier`'s `multiplier`, and which pulse may refresh it | Dynamic Modifier Pattern (`add_modifier` with `multiplier`) |
| [On-Actions Reference](mod_systems/on_actions.md) | Which on-action file wires what; pulse and immediate hooks; the scope-chain limitation | On-Actions Reference |
| [Game Rules](mod_systems/game_rules.md) | Every game rule, its flag and default, and how a disabled system is gated | Game Rules |
| [AI Weights and Company AI](mod_systems/ai.md) | AI weight conventions for entries, buttons, actions and articles; how the AI picks companies; how often it changes laws; what tells the AI about the mod's own goods, buildings, laws and movements; the temporary AI telemetry probe; what an AI government buys of construction and the engine's gates around it; which Space Program mission it can afford; the yearly clear-out of AI conscripts eras out of date | AI Weights Guidelines<br>Company AI<br>Law-Change Cadence<br>AI Coverage of the Mod's Content<br>AI Telemetry Probe<br>AI Government Construction<br>Space Program Mission Budget<br>AI Conscript Refresh |
| [History Store and Charts](mod_systems/history_charts.md) | The save-persistent store of monthly samples and the reusable column chart | History Store and Charts |
| [Journal Entry Map Modes](mod_systems/journal_map_modes.md) | Vanilla 1.15's journal entry maps: the Map Room (several maps on one contextless entry in no journal, picked from its page, with options for the area it draws and the outliers its ranges leave out), the see-through journal page, the systems' maps (each on its own entry and in the Map Room), the Banking map and the map buttons | How a Journal Entry Paints the Map<br>The Map Room<br>The Map Room's Options<br>The Class Maps<br>The See-Through Page<br>The Systems' Maps<br>The Banking Map<br>Buttons<br>Adding a Map |
| [State Panel and Nation Tab](mod_systems/state_and_nation_panels.md) | The state panel's mod tiles, the construction list's columns for National Parks, Public Housing and Carbon Conversion Works, the Timeline Extended window's Nation tab, how the window's tabs are built, and National Info, which shows them for any country | State Panel GUI Enhancements<br>Construction List Columns<br>Nation Tab<br>Timeline Extended Window Tabs<br>National Info |
| [Legacy Narrative Events](mod_systems/legacy_narrative_events.md) | Older narrative events that now defer to, or feed, the banking, covert and space systems | Legacy narrative event integration |

## Economy, construction and infrastructure

| System | Covers | `##` sections |
|---|---|---|
| [Production Methods](mod_systems/production_methods.md) | PM group icons, drugs and pharmaceuticals, barracks training, deep-sea and extraplanetary logistics, Aneutronic Fusion's methods, the mod's mines' co-products, the ranch and plantation ladders, late tobacco, the consumer industries' ladders | Production Methods (PMs) |
| [Construction](mod_systems/construction.md) | Construction cost scaling, excess private construction, batched private investment, and construction as a market good | Construction Cost Scaling<br>Excess Private Construction<br>Batched Private Investment<br>Construction as a Market Good (FMC architecture) |
| [Transport Goods](mod_systems/transport_goods.md) | Transportation inside a state and Merchant Marine between markets | Transport goods: Transportation and Merchant Marine (#1050) |
| [Power Grids](mod_systems/power_grids.md) | Grid Transfer Stations and the monthly balancing of Electricity between states | Power Grids (`building_grid_transfer_station`) |
| [Banking Cycle](mod_systems/banking_cycle.md) | The boom-and-bust cycle, the policy dashboard and its tools, the simplified rule, banking laws | Banking Cycle (`je_banking_cycle`) |
| [Monetary Policy](mod_systems/monetary_policy.md) | The central bank: rates, mandates, the delegated bank, currencies and pegs (phases 1 to 6) | Monetary Policy (part of `je_banking_cycle`) |
| [Global Warming and Resource Transition](mod_systems/global_warming.md) | Emissions, carbon capture, climate policy, geoengineering and the fossil-fuel transition laws | Global Warming (`je_global_warming`)<br>Geoengineering (Stratospheric Aerosol Injection)<br>Resource Transition (`lawgroup_resource_transition`, #660) |
| [Automation Policy](mod_systems/automation_policy.md) | Robots and AI in place of workers: the automated share, Human Labor Quotas' withdrawn methods, the Robot Tax and the Automation Dividend | Automation Policy (`lawgroup_automation_policy`) |
| [Private Actors](mod_systems/private_actors.md) | Every company as a firm (behind its default-off rule): the record on the company, the yearly turn and the quarterly step, eight goals scored from the sector generator's readings, Funds, Connections and Standing, the ledger and the rows the tab reads, the threshold notices, the teardown; the Private Actors tab (roster, firm detail, posture buttons, ledger); the trust (verbs, spending, the cartel and its secrecy, the captured regulator, stalling a law, exposure, buyers) and the foundation; declared moves (the petition frame every chain reuses, the charter and the buyers' petitions, AI answers, the top-bar alerts) and the state's actions (Inquiry, Bring Suit, Audit the Regulator, Levy on Rents, Grant a Charter); politics at home (sides on the law being enacted and their settlement, stall and speed, campaign money and patronage under the Electoral Finance laws, secret money, the wager, the press, Close the Press, the Politics section; tariffs read per good, the petition for a law or a tariff with its sides, the government's pledge and its breach, the AI's pledge by `start_enactment`, the Tax Code tie); technology (research through generated literal ladders, the laboratory and its throughput modifiers under the Intellectual Property laws, espionage on a rival's country, the Favored aim); the workforce (the Labour Associations laws' strikebreaking rules, welfare and strikebreaking by Paternalism, bloodshed, secret strikebreaking and its labor case, the company town of two kinds and its state modifiers, Send Troops, Arbitrate and Break the Town, the petition for a labor law, the tie to vanilla's Strike entry) | The Firm Record<br>The Turn<br>Goals<br>Currencies<br>The Ledger<br>The Tab<br>The Trust<br>Declared Moves<br>The State's Actions<br>Politics at Home<br>Technology<br>The Workforce<br>The Rule |
| [Wonder Buildings](mod_systems/wonder_buildings.md) | The megaprojects' construction-site pattern | Wonder Buildings (Construction Site Pattern) |

## Politics and law

| System | Covers | `##` sections |
|---|---|---|
| [Judiciary](mod_systems/judiciary.md) | The judiciary law group, defying the court, its amendments and landmark cases | Judiciary (`lawgroup_judiciary`) |
| [Amendments](mod_systems/amendments.md) | Temporary amendments (sunset clauses), amendment petitions, First Past the Post | Temporary Amendments (Sunset Clauses)<br>Amendment Petitions (`amendment_petition_events`)<br>First Past the Post (`amendment_first_past_the_post`) |
| [Legislated Tax Code](mod_systems/tax_code.md) | The experimental rule that replaces the taxation laws with a legislated code | Legislated Tax Code (`je_tax_code`, `te_tax_code_rule`) |
| [Governance, Bureaucracy and Policing Laws](mod_systems/governance_laws.md) | Collective Governance, the bureaucracy laws, machine administration and rule, liquid democracy, policing, penal labor, Frontier AI Control | Collective Governance (`law_direct_democracy`)<br>Bureaucracy Laws: Who Staffs the Administration (`law_contracted_administration`, `law_communal_administration`, `amendment_spoils_system`)<br>Machine Administration and Machine Rule (`law_automated_bureaucracy`, `law_algorithmic_governance`)<br>Liquid Democracy (`law_liquid_democracy`, `te_continuous_vote`)<br>Policing: Private Policing and Its Amendments (`law_private_policing`, `amendment_corporate_security_powers`, `amendment_civilian_police_oversight`, #628)<br>Penal Labor Camps (`law_penal_labor_camps`)<br>Frontier AI Control (`lawgroup_frontier_ai_control`) |
| [Inheritance](mod_systems/inheritance.md) | The inheritance laws and what they do through script | Inheritance: Who Inherits (`lawgroup_inheritance`) |
| [Heir Education](mod_systems/heir_education.md) | Educating the heir: tiers, traits, intelligence and the rebel child | Heir Education System (`je_heir_education`) |
| [Social Movements and Religious Revival](mod_systems/social_movements.md) | The social-movement journal entries, where the retired ones' content went, the Bodily Autonomy laws and their debate, religious revival events | Social Movement Journal Entries (history)<br>Morphological Freedom Debate and Bodily Autonomy<br>Religious Revival Events |

## Population, culture and society

| System | Covers | `##` sections |
|---|---|---|
| [Demographics](mod_systems/demographics.md) | The census by age and sex, Dynastic Wealth, births and deaths, the workforce, the late game | Demographics (`demographics_rule`): the census (phase 1; phase 2 steps 1, 2 and 4; phase 3: event wave, late game and Family Limitation) |
| [Pops, Migration and Resettlement](mod_systems/pops_and_migration.md) | Migration crowding and Public Housing, unemployment as a workforce share, homelands, resettlement, population transfer | Migration Crowding<br>Public Housing<br>Unemployment as a Share of the Workforce<br>Dynamic Homeland Progress<br>Internal Resettlement (Settlement Authority)<br>Population Transfer (Treaty Article) |
| [Culture Merges](mod_systems/culture_merges.md) | Related cultures merging into one national culture: the 32-merge roster and its generator, the yearly census and the gates to start, each merge's bespoke historical gate, the per-pop conversion and its speed sources, the per-part switch, the events and notices that tell the other human players, when a switched culture leaves the primary cultures, and what vanilla content a switch affects | Culture Merges System<br>Config and Generator<br>Census and Gates<br>Bespoke Gates<br>Conversion<br>The Switch<br>The Notices<br>Leaving the Primary Cultures<br>Compatibility |
| [Assimilation Cultures](mod_systems/assimilation_cultures.md) | Heritage as a limit on assimilation: the define that keeps the engine's assimilation inside a heritage group, the 584 generated hybrid cultures and their roster, the yearly pass that converts the rest (the host, the local culture, the rate), the three-setting rule, the Bodily Autonomy laws' crossing share and Ancestral Citizenship's block, how it meets Culture Merges, where Unrestricted differs from the engine, and the self-checks and tests | Assimilation Cultures System<br>The Cultures and the Roster<br>The Yearly Pass<br>The Rule<br>The Laws<br>With Culture Merges<br>What Unrestricted Gets Wrong<br>Self-Checks and Tests |
| [Local Climate](mod_systems/local_climate.md) | Each region's climate record, the comfort penalty on migration attraction it sets, the technologies that ease it, and the Local Climate tile | The Climate Record<br>Comfort<br>Relief<br>The Modifier and Its Refresh<br>The Local Climate Tile<br>Calibration |
| [State Pictures](mod_systems/state_pictures.md) | The banner at the top of the state panel: later pictures by the owner's technology, city size and prosperity, the registry and generator behind them, the yearly pass, and the hover that says which picture shows and why | State Pictures |
| [Standard of Living Expectations](mod_systems/sol_expectations.md) | Adaptive standard-of-living expectations and their loyalist and radical effects | SoL Expectations System |
| [Cultural Hegemony](mod_systems/cultural_hegemony.md) | Global cultural influence and the ideology drift it drives abroad | Cultural Hegemony System |
| [Grand Monuments](mod_systems/grand_monuments.md) | Monuments as political instruments: raising them, their legacy, archaeology, trophies | Grand Monuments (Political Instrument) |

## Diplomacy, war and intelligence

| System | Covers | `##` sections |
|---|---|---|
| [Nuclear Weapons](mod_systems/nuclear.md) | The nuclear program, deterrence and crisis diplomacy, the Nuclear Program Pause article | Nuclear Weapons (`je_nuclear_program`)<br>Nuclear Deterrence and Crisis Diplomacy (part of `je_nuclear_program`)<br>Nuclear Program Pause (Treaty Article) |
| [Covert Warfare](mod_systems/covert_warfare.md) | Covert operations, networks, tradecraft, backlash, counterintelligence; the intelligence-sharing shield | Covert Warfare System<br>Intelligence Sharing Defense Shield |
| [Treaty Articles](mod_systems/treaties.md) | Treaty articles with entity selection, Emissions Reduction, the AI demand weight of each enforceable article, dynamic treaty names, the Involvement each article builds, proposal checks and the lens, cessions and reparations as treaties | Treaty Articles with Entity Selection<br>Dynamic Treaty Names<br>Involvement<br>Proposal Checks and the Lens<br>Cessions and Reparations as Treaties |
| [Power Blocs](mod_systems/power_blocs.md) | Bloc summits, which spend a spare mandate on a ten-year initiative, what script can do with mandates since 1.15, External Trade's interest grades, the mod identities' statue pieces, the Creditors' Consortium identity, and the Research Commons identity's pooled research | Power Bloc Summits (`te_pb_summit.1`)<br>Mandates in Script (1.15)<br>External Trade IV and V (#1458)<br>Statue defaults (#1916)<br>Creditors' Consortium<br>Research Commons |
| [War](mod_systems/war.md) | The Rules of War laws, war support feeds, wartime munitions demand, the Seize Strait war goal, the medical options in vanilla's War Wounded entry, the transport options in vanilla's Tsar-points Rail Transport button | Rules of War (`lawgroup_rules_of_war`)<br>War Support Feeds (1.14 hook)<br>Wartime Munitions Demand<br>Seize Strait War Goal<br>War Wounded (vanilla `je_war_nursing`)<br>Tsar Points: Rail Transport or Better (vanilla `je_tp_tsar_heir_of_alexander`) |

## Colonies, space and the global commons

| System | Covers | `##` sections |
|---|---|---|
| [Decolonization](mod_systems/decolonization.md) | The colonial empire entry, the colony test, wars of independence, nationalization, colonial collapse | Decolonization System (`je_colonial_empire`)<br>Independence Nationalization Event (`decolonization_events.15`)<br>Colonial Collapse (`colonial_collapse_effect`) |
| [Space Race](mod_systems/space_race.md) | Milestones, the space program, colonies and their fleets, Space Command, orbital debris | Space Race (`je_space_race_*`) |
| [Global Commons](mod_systems/global_commons.md) | Seabed licences and claims, and the UN's Law of the Sea, Antarctica and anti-satellite terms | Global Commons (`global_commons_rule`): seabed licences<br>Global Commons: the UN layer |
