# Documentation Reference

This folder contains reference documents for Victoria 3 modding and this mod's content. **AI agents should read only the docs relevant to their current task.**

Files marked `[auto-gen]` are regenerated automatically and should not be hand-edited — see `auto_generated_files.md` for the canonical generator → output map.

## Layout

```
docs/
├── README.md                 (this file)
├── player_guide/             (the player-facing guide: Markdown chapters → PDF)
├── auto_generated_files.md   (generator → output ownership map)
├── guides/                   (curated authoring guides — read first)
├── systems/                  (mod-system writeups)
├── vanilla/                  (hand-curated vanilla-game references)
├── engine/                   (auto-generated engine dumps + audit reports)
├── audits/                   (active audits + living trackers)
├── data/                     (machine-readable inputs / baselines)
├── archive/                  (deferred / completed / orphaned reference)
├── testing/                  (probe runbooks, capability ledgers and play-test runbooks for in-game checks)
├── releases/                 (release notes: each GitHub release's body as <version>.md, from 1.1.9)
├── workshop/                 (the six images the Steam Workshop description embeds, linked from it at the release's tag)
└── superpowers/              (specs/ design specs and plans/ implementation plans; finished ones in archive/; index in README.md)
```

## Player Guide — `player_guide/`

The one part of `docs/` written for players rather than modders or agents: a guide to every mod system, in numbered Markdown chapters that build into [`player_guide/Vic3TimelineExtended_Player_Guide.pdf`](player_guide/Vic3TimelineExtended_Player_Guide.pdf).

| File | Contents | Read When... |
|------|----------|--------------|
| [`player_guide/README.md`](player_guide/README.md) | Chapter list, build and edit instructions | Finding or editing a chapter |
| [`player_guide/STYLE.md`](player_guide/STYLE.md) | House style: audience, accuracy rules, the AI-writing tells to avoid, the Markdown subset | Before writing or editing a chapter |
| `player_guide/NN-*.md` | The chapters, in reading order | Changing what the guide says; after changing a system players see |

Build with `scripts/build_player_guide.py` (pandoc + Typst from `requirements-docs.txt`); lint with `scripts/analysis/check_player_guide_style.py`. CI runs the lint with `--strict` and fails when the committed PDF was built from older sources.

## Mod Authoring Guides — `guides/`

| File | Contents | Read When... |
|------|----------|--------------|
| [`guides/scripting_best_practices.md`](guides/scripting_best_practices.md) | Modifier validation, scope chains, time units, expense scaling, scripted triggers/effects catalog, fast-scaling event-effect rules | Scripting modifiers, effects, debugging, or checking for reusable helpers |
| [`guides/event_creation_guide.md`](guides/event_creation_guide.md) | Event boilerplate, videos, icons, style guide, IG reactions, AI-weight pitfalls, amenability vs. enactment mechanics | Writing or modifying events |
| [`guides/loc_style_guide.md`](guides/loc_style_guide.md) | The house style for in-game text: the voice, no closing kicker, no detail a game could contradict, who speaks ("we"), what each kind of text is for and how long, varied flavor forms, with before and after examples from the mod | Before writing or editing any loc: an event, a tooltip, a modifier or law description, a concept |
| [`guides/event_text_guarantees.md`](guides/event_text_guarantees.md) | What each event chain's triggers guarantee, one row or a few per chain: what a writer may assume, and what looks safe but is not | Before writing or changing any event's text; when a chain's triggers change |
| [`guides/gui_style_guide.md`](guides/gui_style_guide.md) | The house style for system panels: who a panel is for, dynamic content visual and open, explanations collapsed into one "How X Works", brief labels with the detail on hover, tables/bars/pies, where a system's tab goes, placeholder art | Before designing or reworking any system's panel, tab or journal-entry widget |
| [`guides/gui_modding_guide.md`](guides/gui_modding_guide.md) | Widget types, layout, data binding, scripted GUIs, standalone panels, tooltips, format specifiers, GetVariableSystem | Creating or modifying GUI panels |
| [`guides/python_tools.md`](guides/python_tools.md) | All Python scripts, mod state server API, every endpoint, AI-agent workflow | Using Python tools or the mod state server |
| [`guides/vanilla_patch_runbook.md`](guides/vanilla_patch_runbook.md) | Step-by-step process for absorbing a new vanilla patch into the mod | Updating the mod after a vanilla version bump |
| [`guides/release_checklist.md`](guides/release_checklist.md) | Cutting a release: pre-release checks, what ships (`main`, or a branch that strips the Demographics census), how to write the notes, the Workshop description's images and links, deploy and upload, tag and GitHub release | Before a release |
| [`guides/quick_reference_ids.md`](guides/quick_reference_ids.md) | Vanilla law / IG / pop / strata IDs, script values, modifier durations | Looking up game IDs or script-value names quickly |
| [`guides/audits.md`](guides/audits.md) | `[auto-gen]` Every offline audit: what a flag means, how CI runs it, the suppression comment and where it goes. Generated from `audit_registry.py` | An audit flagged your change; adding an audit |
| [`guides/git_workflow.md`](guides/git_workflow.md) | Sparse worktrees, stacked PRs and squash-merged stacks, multi-branch agent waves, play-testing unmerged work, `gh` traps | Before opening a stacked PR, merging a stack, dispatching sub-agents on branches, or deploying an unmerged branch |

## Mod Systems — `systems/`

| File | Contents | Read When... |
|------|----------|--------------|
| [`systems/mod_systems.md`](systems/mod_systems.md) | Index over [`systems/mod_systems/`](systems/mod_systems/), one file per mod system: banking cycle, monetary policy, global warming, construction, demographics, nuclear, space race, covert warfare, decolonization, etc. | Understanding or modifying a mod system |
| [`systems/journal_entry_systems.md`](systems/journal_entry_systems.md) | All 10+ custom journal-entry systems in detail | Working on or debugging a journal entry system |
| [`systems/economy_growth_sim.md`](systems/economy_growth_sim.md) | The economy growth sim and its calibration dataset (#1034): France → EU playthrough series 1867–2045, why the structural hindcast fails, the construction-cost counterfactual from data, and the cost-curve recommendation | Tuning growth, construction costs, automation or the peasant/unemployment shape; reading a save's economy series |
| [`systems/budget_breakdown.md`](systems/budget_breakdown.md) | Budget charts, institution cost allocation and recurring journal-system source attribution | Editing or validating the Budget Breakdown tab |
| [`systems/modifier_scope_reference.md`](systems/modifier_scope_reference.md) | The mod's own modifier types by scope: already state-level (and which of those actually vary per state), country-level ones that could move to states with the cost of each move, and ones that must stay national with the reason | Designing a mechanic that should differ between a country's states; moving a modifier from country to state level |
| [`systems/tax_code_schema.md`](systems/tax_code_schema.md) | The legislated tax code's design of record: canonical variables (tokens, sentinels, index encoding), the single collection writer `te_tax_sync_collection` (one sync a day), migration, the monthly scheduler and its package slots and history, civil wars and new countries, native controls and drift, the draft–bill–passage lifecycle with the support model, offers and force-through, policy obligations and trust, the economy snapshot, fiscal record and estimates, the panels, and the customs schedule | Before reading or writing any `te_tax_*` variable or native tax setting under `te_tax_code_rule` |
| [`testing/tax-code-capability-ledger.md`](testing/tax-code-capability-ledger.md) | One row per engine capability the tax code depends on, with its status (verified, partial, static-only, untested, failed), evidence and next check; the first-playable catalog, vanilla content under the rule, open probes, the items recorded for later, the evidence matrix and known limitations | Before widening the tax code's catalog or promising a behaviour in loc; before a tax-code play-test |
| [`testing/tax-code-playtest.md`](testing/tax-code-playtest.md) | The tax code's play-test runbook: how to run a check (rule setting, console events `te_tax_debug.*`, `TE_TAX` log tags, the save report), then 42 checks highest risk first, each with its expected result and the release scenario it serves | Before an in-game test of the tax code; to record results in the ledger's evidence matrix |
| [`testing/tax-code-probes.md`](testing/tax-code-probes.md) | The developer probe harness's runbook (rule-off engine probes, including the customs probe P09b/P09c) | Before running or retiring the probe harness |
| [`testing/event-text-playtest.md`](testing/event-text-playtest.md) | In-game checks of rewritten event text (#1539): how list, document and quotation flavor render, and per batch the gated descriptions and live figures to look at; the election chain is the first | Before a release play-test; when a rewrite batch adds a flavor form or a gated description |
| [`testing/event-pictures-playtest.md`](testing/event-pictures-playtest.md) | In-game checks of event pictures against the offline window preview: the 63 pictures mirrored or shifted so their subject clears the text panel (#1608) | Before a release play-test; after changing `contact_sheet.py`'s window measurement |
| [`testing/company-icons-playtest.md`](testing/company-icons-playtest.md) | In-game checks of company icons: the four historical company icons re-exported at 256×256 (#246), their load warning gone and each logo at its true shape | Before a release play-test; after re-exporting a company icon |
| [`testing/production-building-icons-playtest.md`](testing/production-building-icons-playtest.md) | In-game checks of the 39 production buildings' icons in vanilla's two-layer look (2026-11-27): the set beside vanilla's in the building browser, the fifteen mines' ores told apart, the five repainted goods | Before a release play-test; after re-picking a production building's icon |
| [`testing/space-race-playtest.md`](testing/space-race-playtest.md) | In-game checks of the space race's progress in months (2026-10-25): the setback and windfall tooltips' months and amounts, the bar dropping by what the tooltip said, the pace recorded when the event fires, and the panel's setback text | Before a release play-test; when touching a space race event's progress |
| [`testing/colonial-holdings-playtest.md`](testing/colonial-holdings-playtest.md) | The Colonial Empire panel's Colonial Holdings section (2026-10-24) as in-game checks: the territory and subject lists, each row's buttons and the confirmation popups they open (`decolonization_events.402`-`.404`), with the fallback if a saved scope or a vanilla getter does not work | Before a release play-test; when touching Colonial Holdings |
| [`testing/colonial-wars-playtest.md`](testing/colonial-wars-playtest.md) | The colony test and the wars of independence (2026-10-24) as in-game checks: the census console event, the three `TE_SELF_CHECK` lines (a war starts, the rebels arm, talks end a war) with their fallbacks, and the declarations, war, endings, backers, regime crisis and wave to look at | Before a play-test of decolonization; when touching the colony test or a war of independence |
| [`testing/told-of-effects-playtest.md`](testing/told-of-effects-playtest.md) | In-game checks of the events and notices that tell a country what another country's choice or a hidden pulse did to it (2026-11-10, #1554 to #1559): State Collapse, a UN verdict, a forced exit from a common currency, a new currency after dollarization, a bloc leader's ruling on a union, a summit's communiqué, an answer on nuclear reparations, and nine feed notices | Before a release play-test; when adding an event or notice of this kind |
| [`testing/un-tooltips-playtest.md`](testing/un-tooltips-playtest.md) | The UN panel's terms tooltips (2026-10-16) as in-game checks: the agency icons, proposal titles, the card's Its Terms hover and Our Obligations, what each should show, and the fallback if one does not render | Before a release play-test; when touching a UN tooltip |
| [`testing/gui-drift-playtest.md`](testing/gui-drift-playtest.md) | The 2026-10-28 fixes for rows that drifted out of their panels (UN controls, the ballot, Grand Monuments' Rename, the Tax Code bill footer, Global Warming and Cultural Hegemony overview rows), doubled flags beside country names, and the trade-partner legends, as in-game checks | Before a release play-test; when a centred row's buttons or cells come and go |
| [`testing/banking-font-playtest.md`](testing/banking-font-playtest.md) | The Banking panel's type-size pass (2026-10-13) as eleven in-game checks: what must still fit after the overview, rows, buttons and notes went up a step, and what to widen if it does not | Before a release play-test; when touching a Banking cell width or font |
| [`testing/strait-wargoal-playtest.md`](testing/strait-wargoal-playtest.md) | In-game checks of the Seize Strait war goal (2026-11-07): where it is offered, its infamy against Conquer State, the province transfer and its `TE_SELF_CHECK` line, how the state's people split, conflicts and whether the AI uses it | Before a release play-test; when touching the strait war goal |
| [`testing/law-consistency-playtest.md`](testing/law-consistency-playtest.md) | In-game checks of the laws the mod puts in place by script (the consistency sweep, `fix_incompatible_laws`, the banking cascade): the `TE_SELF_CHECK` lines `law_sweep_unbuilt_country` and `law_sweep_new_country` on whether a replacement lands in a revolution's country the engine is still building (#1852), with the fallback | Before a release play-test; when touching a law-activated hook or the sweep |
| [`testing/rules-of-war-playtest.md`](testing/rules-of-war-playtest.md) | In-game checks of the Rules of War law group: the infamy each law charges when it takes effect (its enactment preview, the charge and refund, the game rule, game start) | Before a release play-test; when touching a Rules of War law |
| [`testing/diplomatic-play-escalation-playtest.md`](testing/diplomatic-play-escalation-playtest.md) | In-game checks of the mod's extra diplomatic-play escalation (2026-11-11): that it stops while vanilla has a play's escalation paused, the `TE_SELF_CHECK` line `dp_esc_pause` (a play keeps its mark, the escalation ladder reads) with each fallback, and the target's share | Before a release play-test; when touching `dp_escalation_effects.txt` |
| [`testing/nuclear-treaty-ai-playtest.md`](testing/nuclear-treaty-ai-playtest.md) | In-game checks of when the AI demands a Nuclear Program Freeze or Nuclear Disarmament, in a treaty or as a war goal (only of a country the article would stop), and which side an enforced freeze binds | Before a release play-test; when touching a nuclear treaty article's AI |
| [`testing/treaty-war-goal-playtest.md`](testing/treaty-war-goal-playtest.md) | In-game checks of war goals that enforce a treaty article (2026-11-08): which country the tooltip's two modifier headings name, which side an enforced Privatization binds, when the AI demands it and every other enforceable article (their AI demand weights), the demander tests moved into `possible`, and the war goal name of the renamed Emissions Reduction, with the fallback for each | Before a release play-test; when touching an enforceable article's AI or the war goal headings |
| [`testing/all-goods-tariffs-playtest.md`](testing/all-goods-tariffs-playtest.md) | In-game checks of the Market panel's All Goods tariff rows: the layout, a set on every good, the grace week and cooldown, the trade-policy and treaty exceptions, a junior partner and the Tax Code's customs option | Before a release play-test; when touching the All Goods rows or tariff gates |
| [`testing/building-list-order-playtest.md`](testing/building-list-order-playtest.md) | The building list's order (2026-11-03) as in-game checks: the mod's buildings beside their vanilla peers under the default sort, carbon capture after the production groups in six vanilla buildings, and an old save keeping its methods | Before a release play-test; when adding a building or renaming a `common/buildings` file |
| [`testing/ai-economy-playtest.md`](testing/ai-economy-playtest.md) | In-game checks of the AI's budgets and production-method choices: how to read switches, retooling and subsidies from a fast run's plain-text saves, the power plants' `most_productive` base group against its baseline, the AI's dropped coal and oil power-plant subsidies (#933), and the AI's construction purchase against its budget, in the AI telemetry probe's fields | Before a release play-test; when touching AI production-method selection, subsidies or the AI's construction purchase |
| [`testing/country-names-playtest.md`](testing/country-names-playtest.md) | In-game checks of the vanilla countries' dynamic names the mod renames (the USA's nine, a `REPLACE:USA` over vanilla's block; Byzantium's, an `INJECT:BYZ`, with its ruler titles): that the override takes, one name per government law, how Technocracy splits the republics, Byzantium's names without Constantinople, and the fallbacks if `REPLACE:`, `INJECT:` or the government types' load order is not as assumed | Before a release play-test; when touching `te_vanilla_country_names.txt` or `00_te_byzantium_government_types.txt` |
| [`testing/formables-playtest.md`](testing/formables-playtest.md) | In-game checks of the mod's formable countries and their formation events: Operation Polo ("The Holdout") offered against a Muslim-ruled holdout governed from India's core and never against a neighbor outside it, such as Persia | Before a release play-test; when touching `te_formable_countries.txt`, `te_formable_formation_events.txt` or `te_operation_polo_triggers.txt` |
| [`testing/spanish-localization-playtest.md`](testing/spanish-localization-playtest.md) | In-game checks of the machine-translated Spanish: no raw keys, concept links that still open, labels that fit the mod's panels, «…» quotes and Spanish number formats, bare country names, and a clean `debug.log` | Before a release play-test in Spanish; after a Spanish translation pass |
| [`testing/russian-localization-playtest.md`](testing/russian-localization-playtest.md) | In-game checks of the machine-translated Russian: the base game's terms against vanilla's own Russian (the run had no game files), no raw keys, concept links that still open, labels that fit the mod's panels, «…» quotes and Russian number formats, country names after a noun that carries the case, Cyrillic in the mod's fonts, and a clean `debug.log` | Before a release play-test in Russian; after a Russian translation pass |
| [`testing/te-window-wide-playtest.md`](testing/te-window-wide-playtest.md) | In-game checks of the Timeline Extended window's full-screen mode (2026-11-02): the side panel unchanged by the registry, the top bar and outliner over the full-screen frame, the sidebar, sideways scrolling at 1600 × 900, Escape, Back, Close and panels closing it, the toggle keeping the tab, and the world's sound | Before a release play-test; when touching `te_systems_window.gui` or its generator |
| [`testing/homelands-playtest.md`](testing/homelands-playtest.md) | In-game checks of the dynamic homelands' reach into base-game content (2026-11-08): the Ukrainian and Byelorussian Cultural Renaissances closing once their culture has no homeland left, and the `TE_SELF_CHECK` line for the injected outcome that closes them, with its fallback | Before a release play-test; when touching homeland removal or a base-game entry that involves a culture's homelands |
| [`testing/direct-construction-playtest.md`](testing/direct-construction-playtest.md) | Direct construction (Free Market Construction off), 2026-11-13: why Base Construction came and went (a rule setting's `apply_modifier` does not follow the save but the player's last lobby, with the probe readings and the readings of #1767's check by hand), the rule switched in a running game in both directions, the live results with the fix, the two `TE_SELF_CHECK` lines with their fallbacks, and what is left for a player to look at | Before touching direct construction or any game rule that carries a modifier; before a play-test of the construction rule |
| [`testing/rules-off-midgame-playtest.md`](testing/rules-off-midgame-playtest.md) | In-game checks of each system with its game rule switched off mid-game (2026-11-08): the journal entry closing, what the system left on the country, its states or the world going with it, what stays (rewards, buildings, converted pops), the two that pause, and which come back when the rule is switched on again | Before a release play-test; when adding a rule-gated journal entry or changing a system's rule-off teardown |
| [`testing/early-unlock-rules-playtest.md`](testing/early-unlock-rules-playtest.md) | In-game checks of the early-unlock settings of Covert Warfare, World War, United Nations and Cultural Hegemony (2026-11-13): each opens at its earlier technology with the later parts still locked, late unlock unchanged, and a switch between the two mid-game | Before a release play-test; before making an early setting a default |
| [`testing/charts-help-national-info-playtest.md`](testing/charts-help-national-info-playtest.md) | In-game checks of the Help pages, the full-screen charts and National Info (2026-11-02), one section a PR: the Help popups over the Timeline Extended window, the vanilla panels, the journal and the Census window, Escape, the "?" and the links | Before a release play-test; when touching `te_popups.gui`, a Help page or a chart viewer |
| [`testing/city-states-playtest.md`](testing/city-states-playtest.md) | In-game checks of the releasable city-states and the new country flags (2026-10-31): a start-date release, how a split divides pops and buildings, New York's two provinces, the Hong Kong treaty port, releasing a capital state's hub, the game rule, the Aden overlap, Liberate Country, and the formables' flags and China's government variants | Before a release play-test; when touching `te_city_states.txt` or a country's coat of arms |
| [`testing/observer-mode-playtest.md`](testing/observer-mode-playtest.md) | In-game checks of the system tabs in observer mode (2026-11-02): each vanilla panel's mod tabs off the strip for an observer, no `untyped trigger` lines in error.log, the budget panel's tax and tariff buttons, and every tab back once playing again | Before a release play-test; when adding a system tab or a `GetPlayer` gate to a vanilla panel |
| [`testing/treaty-involvement-playtest.md`](testing/treaty-involvement-playtest.md) | In-game checks of the Involvement the mod's treaty articles build (2026-11-03): which side each article's tooltip names as the gainer (aid, a currency peg, Request Influence, a mutual article), the interest-tier breakdown, the articles that build none and the 5,000 treaty cap, with the fallback if the side reads backwards | Before a release play-test; when adding or changing a treaty article |
| [`testing/naval-modules-playtest.md`](testing/naval-modules-playtest.md) | In-game checks of the ship modules sized to their hull and the utility and accuracy rework (2026-11-03): medium-module totals and the light-to-high spread, ships and templates from a save before the update, the module tiers the AI fits, expected miss rates for three named pairings under both readings of how the engine combines suffered accuracy, each new utility's listed effects and the three-slot capitals | Before a release play-test; when changing a ship type, a ship module or naval accuracy |
| [`systems/decolonization_ui_followups.md`](systems/decolonization_ui_followups.md) | Open questions and unbuilt ideas left by the Colonial Holdings pass (2026-10-24): dominion status's reward, the AI and the per-target paths, stacking Peaceful Decolonization, font sizes; listing every territory, sort orders, negotiated independence for subjects, per-colony programmes | Before reworking the Colonial Empire panel or its decolonization decisions |
| [`systems/strategic_reserve_system.md`](systems/strategic_reserve_system.md) | Architecture and file layout of the Strategic Reserve journal-entry system | Adding goods to the SR; touching the SR JE / Hub building |
| [`systems/building_emissions_design.md`](systems/building_emissions_design.md) | **Phases 0–2 implemented; initial engine checks confirmed, expanded production capture pending regression.** Carbon capture as its own tiered methods (25/50/75%), generated per building and per fuel class and gated on the fuel method, with a state-level `state_greenhouse_gas_emissions_add`: building-driven market accounting, calibrated household heating and atmospheric removal, three rounds of owner answers, a display-only 1000× emission scale, coverage, real-world cost anchors converted at base prices, the coal-vs-oil factor (0.87) from power-plant yields, the steel arc-furnace coal cut, a Tier II mandate on Managed Fossil Phaseout, the building-level alternative, phases (engine checks first) and what waits for later | Before touching `market_greenhouse_gas_emissions_script_value`, the emissions-control methods, the coal/oil emission weights or synthetic-fuel capture |
| [`systems/monetary_policy_design.md`](systems/monetary_policy_design.md) | **Phases 1–5 implemented, pending in-game verification.** Policy-rate dial, risk premium, inflation, currency-regime ladder, gold flows, the exchange-rate index and international monetary arrangements (treaty pegs, swap lines, a lender of last resort, a power-bloc common currency, subject currency boards) for the banking JE; §0 holds what each phase shipped (§0.8 for phase 5), the deviations and the in-game checklists | Implementing or reviewing any phase of the monetary-policy rework; touching interest-rate modifiers |
| [`systems/nuclear_crisis_design.md`](systems/nuclear_crisis_design.md) | **Phases 1–3 implemented, 4–5 in part; pending in-game verification.** Nuclear doctrine, readiness, launch authority, crisis bargaining, guarantees, domestic incentives, accident chains, and alternate-history AI; the nuclear taboo (§0.11); §0 holds what shipped (posture and crises live in `je_nuclear_program`, "Nuclear Weapons"), the deviations and the in-game checklist | Before touching `je_nuclear_program`'s posture or crisis halves, the nuclear strike actions' gates, or any `nd_*` script |
| [`systems/un_redesign_design.md`](systems/un_redesign_design.md) | **Phase 1 (authority model) implemented and play-tested; phases 2 (tiers, charter reforms, crisis, dissolution, refounding), 3 (dossier and grounds, itemised vote lean, AI voting in script, recess) and 4 (the docket replacing the random event roll, the event rewrite) implemented, pending in-game verification; phases 5–6 designed.** United Nations redesign: UN authority as an equilibrium computed from power-weighted pillars, tiers with charter caps, dissolution and refounding, resolutions whose teeth scale with authority, grounds and itemised vote leans, a situation-driven docket, and missions in states. §1 surveys the UN as it stood | Before changing anything in the UN system |
| [`systems/system_panels_feasibility.md`](systems/system_panels_feasibility.md) | **Feasibility study; seven tabs built (PR #567: Banking, Hegemony and UN; the Nuclear and Covert tabs in the Military panel; Climate and Reserve in the Market panel), and the Timeline Extended window with five more (Nation, Space Race, Grand Monuments, Colonial Empire, Seabed).** Moving a system's UI out of its journal entry into a full GUI: a new window (scripted widgets, `GetPlayerJournalEntry` as the data source, reusing the JE widgets unchanged), a tab in a vanilla window, or a sidebar button; per-system sizing; the Community Mod Framework and Demography, and where they collide with this mod; an in-game test list | Before giving any system its own window or tab; when a player reports a clash with CMF or Demography |
| [`systems/un_gui_icons.md`](systems/un_gui_icons.md) | The UN overview's and General Assembly's 43 icons and pie pair (PR #572): what each shows, which display-value code draws it, its file under `un_icons/`, and how to remake one through the icon pipeline | Before changing UN art or adding a state that needs an icon |

## Vanilla & Patch References — `vanilla/`

The directory has its own [`vanilla/CLAUDE.md`](vanilla/CLAUDE.md) — a condensed "what you need to know" summary that auto-loads when working in `docs/vanilla/`. Read that first for fast orientation; the per-system docs below are the deep dives.

**External companion**: the [Modding-Digests](https://github.com/Victoria-3-Modding-Co-op/Modding-Digests/) repo (cloned to `vic3_modding_digests_path`, auto-pulled on server cold start) holds upstream-maintained per-patch breaking-change + script-doc diffs. The reference docs here cover *what is*; the digests cover *what changed* version-by-version. First stop for "what broke in vanilla 1.x" questions.

| File | Contents | Read When... |
|------|----------|--------------|
| [`vanilla/vanilla_economy_reference.md`](vanilla/vanilla_economy_reference.md) | Concept primer on vanilla Vic3 economy (pops, ownership / IP, markets / MAPI, companies, power blocs, naval economy) | Need shared context on the base-game economy before touching mod content that hooks it |
| [`vanilla/vanilla_war_reference.md`](vanilla/vanilla_war_reference.md) | Concept primer on vanilla Vic3 war systems (formations, units, commanders, mobilization, supply, war support, capitulation) | Need shared context on the base-game war layer before touching anti-war / wartime / mobilization-related mod content |
| [`vanilla/vanilla_diplomacy_reference.md`](vanilla/vanilla_diplomacy_reference.md) | Concept primer on vanilla Vic3 diplomacy (rank, prestige, relations, attitudes, interests, infamy, actions, treaties, subjects, power blocs) | Need shared context on the base-game diplomatic layer before touching mod content that hooks ranks / infamy / plays / subjects / power blocs |
| [`vanilla/vanilla_politics_reference.md`](vanilla/vanilla_politics_reference.md) | Concept primer on vanilla Vic3 politics (legitimacy, laws, IGs, parties, ideologies, movements, characters, institutions, decrees) | Need shared context on the base-game political layer before touching mod content that hooks laws / IG approval / movements / characters / institutions |
| [`vanilla/vanilla_states_reference.md`](vanilla/vanilla_states_reference.md) | Concept primer on vanilla Vic3 states (incorporation, infrastructure, market access, capital, turmoil, obstinance, devastation, food security, pollution, hubs, split states) | Touching state-level mechanics: incorporation cost, infrastructure / market-access modifiers, turmoil/obstinance penalties, food-security or pollution effects |
| [`vanilla/vanilla_technology_reference.md`](vanilla/vanilla_technology_reference.md) | Concept primer on vanilla Vic3 technology (three trees, five eras, innovation generation and cap, technology spread, slingshot strategy) | Adding mod technologies; reasoning about era-cost penalties or spread; refreshing tech-balance baselines |
| [`vanilla/vanilla_pops_reference.md`](vanilla/vanilla_pops_reference.md) | Concept primer on vanilla Vic3 pops (definition, culture/religion/acceptance, assimilation, conversion, the 15 professions, social hierarchies, qualifications, literacy, education access, workforce/dependents, job satisfaction) | Touching pop-side mechanics not covered by economy/politics: assimilation/conversion, social-hierarchy partitions, qualifications gating |
| [`vanilla/vanilla_colonization_reference.md`](vanilla/vanilla_colonization_reference.md) | Concept primer on vanilla Vic3 colonization (gating, malaria, growth, native uprising, Colonial Administration JE, company colonization) | Touching colonization mechanics, colonial-admin JEs, native uprisings, or Civilizing Mission tech-gated content |
| [`vanilla/vanilla_formable_countries_reference.md`](vanilla/vanilla_formable_countries_reference.md) | Concept primer on vanilla Vic3 formable countries (minor / major unification, candidacy, leadership plays, unification plays, special unifications) | Touching formable-country mechanics; complement to the `add-formable-country` skill |
| [`vanilla/vanilla_known_bugs.md`](vanilla/vanilla_known_bugs.md) | Vanilla bugs the mod *cannot* fix; debug.log noise to ignore | Triaging log entries; deciding whether an issue is mod-side |
| [`vanilla/vanilla_company_buildings_reference.md`](vanilla/vanilla_company_buildings_reference.md) | System architecture + all implemented vanilla company buildings | Implementing company buildings for vanilla companies |
| [`vanilla/treaty_articles_reference.md`](vanilla/treaty_articles_reference.md) | Treaty article engine constraints + all implemented article designs | Implementing new treaty articles |
| [`vanilla/wonder_buildings_reference.md`](vanilla/wonder_buildings_reference.md) | Two-phase construction pattern + all implemented wonder designs | Implementing new wonder / megastructure buildings |
| [`vanilla/modding-reference.md`](vanilla/modding-reference.md) | Compressed Clausewitz engine reference (data types, scope rules, file formats) | Wider engine context not covered by the trigger/effect references |

## Engine Reference & Auto-Generated Dumps — `engine/`

All files in this directory are `[auto-gen]` (see `auto_generated_files.md`). Most regenerate on `POST /reload`; the engine dumps below regenerate from the engine-doc snapshots at server start, and `engine/effect_trigger_valid_keys.txt` and `engine/effect_trigger_context_keys.txt` are **one-shot bootstraps** refreshed by hand on a vanilla bump (`effect_trigger_validity_audit.py bootstrap` / `bootstrap-context`) — never per reload.

### Mod data dumps

| File | Contents |
|------|----------|
| [`engine/buildings.txt`](engine/buildings.txt) | All buildings with their PM groups and PMs in tree format |
| [`engine/combat_units.txt`](engine/combat_units.txt) | All combat unit types with unlocking technologies |
| [`engine/goods.txt`](engine/goods.txt) | All tradeable goods (one per line) |
| [`engine/laws.txt`](engine/laws.txt) | All law groups and laws with unlock techs |
| [`engine/technologies.txt`](engine/technologies.txt) | All technologies by era with prerequisites and descriptions |

### Engine references (triggers, effects, modifiers)

| File | Contents |
|------|----------|
| [`engine/vic3_triggers_effects_reference.md`](engine/vic3_triggers_effects_reference.md) | Full compressed reference: 96 iterator families, 895 standalone triggers, 380 standalone effects (counts are in the file's own generated header — trust that, not this table, after a vanilla bump) |
| [`engine/vic3_modifier_type_definitions_reference.md`](engine/vic3_modifier_type_definitions_reference.md) | All 7,783 vanilla modifier type keys — 1,113 standalone (grouped by mask) + 6,670 members of 155 dynamic patterns |
| [`engine/triggers_summary.txt`](engine/triggers_summary.txt) | Compact pipe-delimited trigger index (scope \| name \| description) |
| [`engine/effects_summary.txt`](engine/effects_summary.txt) | Compact pipe-delimited effect index (scope \| name \| description) |
| [`engine/modifiers_summary.txt`](engine/modifiers_summary.txt) | Compact pipe-delimited modifier index |
| [`engine/triggers_parsed.txt`](engine/triggers_parsed.txt) | Fully parsed triggers with syntax examples and comparison operators |
| [`engine/country_triggers.txt`](engine/country_triggers.txt) | Country-scope triggers only, with descriptions |
| [`engine/event_targets_summary.txt`](engine/event_targets_summary.txt) | Engine event-target accessors |
| [`engine/on_actions_summary.txt`](engine/on_actions_summary.txt) | Vanilla `on_action` hooks |
| [`engine/custom_localization_summary.txt`](engine/custom_localization_summary.txt) | Custom localization function documentation |
| [`engine/modifier_patterns.md`](engine/modifier_patterns.md) | Auto-discovered modifier patterns (`building_*`, `goods_*`, `state_building_*`, …) with placeholders |

### Vanilla annotated dumps (gitignored)

| File | Contents |
|------|----------|
| [`engine/commented_vanilla_pms.txt`](engine/commented_vanilla_pms.txt) | Vanilla production methods with input/output cost annotations |
| [`engine/commented_vanilla_military_units.txt`](engine/commented_vanilla_military_units.txt) | Vanilla `combat_unit_type` definitions, annotated |

### Audit + validation reports

| File | Contents |
|------|----------|
| [`engine/engine_coverage_report.md`](engine/engine_coverage_report.md) | Output of `/validate/engine-coverage` — unknown / suspicious modifier flags |
| [`engine/modifier_visibility_report.md`](engine/modifier_visibility_report.md) | Modifier values too small to display given the type's `decimals = N` |
| [`engine/kill_character_audit.md`](engine/kill_character_audit.md) | `kill_character` calls audited for void6 / exists guards |
| [`engine/event_magnitude_report.md`](engine/event_magnitude_report.md) | Hardcoded fast-scaling event effects flagged by the magnitude audit |
| [`engine/event_image_inventory.md`](engine/event_image_inventory.md) | Every mod event with title, description, flavor, and current image path (gitignored; rewritten on every reload) |
| [`engine/loc_render_report.md`](engine/loc_render_report.md) | Bracket-style formatting tags (`[b]`, `[/i]`, …) in loc values — render-breaking, cause log-spam lag — and `#` formatting tags left open (`#bold` with no `#!`) |
| [`engine/any_limit_report.md`](engine/any_limit_report.md) | `limit = { }` placed as an immediate child of an `any_*` trigger (silently ignored → meaning flip), and `always = no` in the same place (always false → the enclosing block never passes) |
| [`engine/iterator_limit_report.md`](engine/iterator_limit_report.md) | An iterator's `limit = { }` written after an effect sibling — the limit gates that effect too |
| [`engine/modifier_multiplier_var_report.md`](engine/modifier_multiplier_var_report.md) | Permanent `add_modifier { multiplier = var:X }` whose backing variable is removed later in the same block |
| [`engine/loc_coverage_report.md`](engine/loc_coverage_report.md) | Mod-introduced entities with no `*_l_english.yml` key — the engine shows the raw key with no warning |
| [`engine/concept_reference_report.md`](engine/concept_reference_report.md) | `[concept_X]` loc references to concepts not declared in `common/game_concepts/` — three error lines per render plus in-game lag |
| [`engine/localization_accessor_report.md`](engine/localization_accessor_report.md) | `[X.Y.Z]` accessor chains in loc YAML the engine silently resolves to the empty string |
| [`engine/mod_structure_report.md`](engine/mod_structure_report.md) | Brace-balance failures, silent-INJECT failures, within-namespace top-level collisions |
| [`engine/pm_employment_report.md`](engine/pm_employment_report.md) | Professions whose employment total goes negative in some valid PM combination |
| [`engine/orphaned_event_report.md`](engine/orphaned_event_report.md) | `is_triggered_only` events no dispatch path ever references |
| [`engine/effect_trigger_validity_report.md`](engine/effect_trigger_validity_report.md) | Effect/trigger keywords absent from the frozen valid-key catalog |
| [`engine/effect_trigger_valid_keys.txt`](engine/effect_trigger_valid_keys.txt) | The frozen catalog that report reads. **One-shot bootstrap**, not regenerated per reload — refresh on a vanilla bump via `effect_trigger_validity_audit.py bootstrap` |
| [`engine/effect_trigger_context_keys.txt`](engine/effect_trigger_context_keys.txt) | The effect-only and trigger-only names behind the same report's context check (#1142). **One-shot bootstrap** — refresh on a vanilla bump via `effect_trigger_validity_audit.py bootstrap-context` |
| [`engine/duplicate_key_report.md`](engine/duplicate_key_report.md) | Repeated scalar keys *inside* one block (the engine only warns on top-level entity collisions) |
| [`engine/attitude_key_report.md`](engine/attitude_key_report.md) | `attitude = <bareword>` values outside the engine's fixed 15-key catalog — silently never match |
| [`engine/error_log_digest.md`](engine/error_log_digest.md) | Mod-only summary of `error.log` + diff vs. `error.1.log` (gitignored) |

## Audits & Living Trackers — `audits/`

| File | Contents | Read When... |
|------|----------|--------------|
| [`audits/open_issues.md`](audits/open_issues.md) | Living tracker of known mod bugs / followups not yet ticketed elsewhere | Looking for the current to-do queue; before starting unrelated work |
| [`audits/mod_known_noise.md`](audits/mod_known_noise.md) | Mod-side cosmetic log entries filtered from triage but tracked in `open_issues.md` | Triaging logs; auditing what's swept under the rug |
| [`audits/gui_localization_audit.md`](audits/gui_localization_audit.md) | The 2026-10-27 audit of every mod panel and the loc it renders, against the owner's five concerns (over-explaining, lists, spread-out information, hidden information, prose where modifier lines belong): ten cross-cutting patterns, a work table per system, the owner decisions it needs. Detail per slice in `audits/gui_audit/` | Reworking a system panel or its tooltips; picking up a GUI clean-up; before writing a new panel |
| [`audits/civil_war_inheritance_audit.md`](audits/civil_war_inheritance_audit.md) | What a revolution's winner inherits (read from saves) and the 16 places the mod loses state because of it: JE modifiers wiped, `immediate` re-run, completed entries re-armed, lists and containers dropped, the loser's stocks discarded. Findings open unless marked | Touching a system that keeps country state across a civil war; fixing one of its findings; adding an `on_civil_war_won` repair |
| [`audits/vanilla_1_14_5_migration.md`](audits/vanilla_1_14_5_migration.md) | The 1.14.4 → 1.14.5 migration: what broke and was fixed, the war-goal-flip scan, and the open owner decisions with evidence (mod reunification/subjugation infamy vs vanilla's new formula, mod ships' navy prestige and vulnerability scale, a stale right-click menu override) | Deciding #387, tuning naval prestige or screening, or starting the next vanilla bump |
| [`audits/vanilla_1_15_prep.md`](audits/vanilla_1_15_prep.md) | Preparing for vanilla 1.15 (released 2026-11-05) from Paradox's modding notes, the release changelog and the 1.15.0 Modding-Digest: the engine-surface diff, the release-day checks and what to pull from the install, what breaks (the full state-region copies, the `law_communal_administration` and copper mine collisions, the restated ideologies and party weights, the new laws, journal entry outcomes, progress bar presets, the copied journal entry panel, required art, `\|q` loc escaping, defines, the tooling and tests), the new features ranked against the mod, where 1.15 overlaps the mod without needing a change, the mechanics that silently change under mod content (UN docket devastation, colonies in civil wars), and the opportunities the new mechanics and hooks open per system (war support and stalemates, military reach, world journal entries, latitude and cold, institution and formal names), marking which hooks 1.14.5 already has | Starting the 1.15 migration; deciding copper or Communal Administration; building a map mode, a scaling modifier or a multi-outcome entry; picking 1.15 follow-up work for a system |
| [`audits/vanilla_1_15_migration.md`](audits/vanilla_1_15_migration.md) | The 1.15 migration as carried out on 2026-11-05: how it was run (nine streams on one integration branch, GUI overrides rebuilt with no 1.14.5 base), the first launch of the unconverted mod, what changed per area (journal entry outcomes, bars and group art, the ideology and party renames, vanilla's Communal Administration, copper as Conductive Metals and lead as Base Metals, the new and renamed states, `\|q`, the rebuilt panels, the tooling), the answers to the prep's release-day checks and where it was wrong, and the owner calls left open | Checking what the 1.15 move changed or decided; picking up a 1.15 follow-up; the next vanilla bump |
| [`audits/vanilla_1_15_1_migration.md`](audits/vanilla_1_15_1_migration.md) | The 1.15.0 → 1.15.1 hotfix migration (2026-11-11): the three `REPLACE:` copies re-based (Stake Colonial Claim, Telephones, Arc-Welded Buildings), copper deposits regenerated, the GUI overrides 3-way merged on their exact base, what was verified clean, what the hotfix changes without touching a mod file (AI subsidies and production-method scoring, Regime Change, `can_secede_during_revolution`), and the owner calls left open | Deciding the open calls, checking what 1.15.1 did to a system, or starting the next vanilla bump |
| [`audits/late_game_performance.md`](audits/late_game_performance.md) | Late-game script performance: how to capture with the script profiler and compare runs, the 2026-10-03 measurements (−25% script per tick), what changed, and the ranked open list | Making the late game faster; reading a new profiler capture; touching a building `potential`/`possible`, a monthly pulse or an AI-evaluated `visible`/`possible` |
| [`audits/late_game_performance_2050.md`](audits/late_game_performance_2050.md) | Late-game performance on the USA save of 2050: the baseline, where the week goes with a full construction queue, what was changed and what is proposed | Making the 2050s faster; a slow week with a long construction queue |
| [`audits/buildings_panel_performance.md`](audits/buildings_panel_performance.md) | Why the Buildings panel crawled on the USA of 2050 (341 ms a frame): its rows are a `flowcontainer`, worked out every frame on screen or not, and the mod's PM strip lost vanilla's off-screen skip; the one-item `fixedgridbox` fix (18 ms), the A/B table and the method | A slow panel with a long list; changing the Buildings panel, the Building Registry or a PM strip |
| [`audits/combat_unit_balance_review.md`](audits/combat_unit_balance_review.md) | Era-by-era combat-unit balance audit | Tuning unit stats or adding new units |
| [`audits/banking_cycle_simulation.md`](audits/banking_cycle_simulation.md) | Monte-Carlo study of the banking-cycle + monetary loop across currency law x delegation mandate x intervention-point budget, with a measured retune. Regen via `scripts/analysis/banking_cycle_sim.py` | Tuning crash frequency/severity, the dashboard tools, the stance channel, or a mandate formula (§12: the delegated bank's overshoot under standing wage pressure, `--wage-pressure`) |
| [`audits/concept_usage_audit.md`](audits/concept_usage_audit.md) | Semantic audit of every `[concept_X]` / `[Concept(...)]` loc reference: which link the right meaning vs a homonym (e.g. "genetic screening" → naval screening). Full inventory + misuse/borderline findings. Regen via `scripts/analysis/concept_usage_inventory.py` + `render_concept_usage_audit.py` | Adding concept links to loc; checking a common-word concept isn't misused. Complements `concept_reference_audit.py` (which only checks a ref *exists*) |
| [`audits/pm_building_balance_review.md`](audits/pm_building_balance_review.md) | Per-building production-method balance audit | Tuning a PM's input/output ratios or unlocking conditions |
| [`audits/mod_only_tech_modifier_baseline.md`](audits/mod_only_tech_modifier_baseline.md) | User-supplied baseline targets for mod-only tech modifiers | Re-tuning tech modifier targets or refreshing the audit anchor |
| [`audits/script_parameterization_audit.md`](audits/script_parameterization_audit.md) | Catalog of helper scripted_effects / scripted_triggers and the parameterization pattern used | Considering whether to introduce a new helper vs. inlining |
| [`audits/steam_workshop_description.md`](audits/steam_workshop_description.md) | The Steam Workshop description as of the last release (BBCode, with its length), how images are embedded in it and hosted (`docs/workshop/`), and what changed from the text before | Updating the Workshop listing copy; before a release |
| [`audits/grand_monument_buried_sites_audit.md`](audits/grand_monument_buried_sites_audit.md) | The buried archaeological sites by region, checks on the existing rows, and proposals: real sites to fill the gaps (no sub-Saharan Africa, Iran, Central Asia, Southeast Asia, North America) and plausible speculative ones (Genghis Khan's tomb, Cleopatra's, the lost army of Cambyses) | Adding a buried site; choosing which to build next |
| [`audits/tech_era_appropriateness_audit.md`](audits/tech_era_appropriateness_audit.md) | Manual review of every mod-added tech against real-world invention/adoption years vs its assigned era (issue #40) | Adding a tech, or re-checking an era assignment |
| [`audits/strata_social_axis_report.md`](audits/strata_social_axis_report.md) | Generated report (manual run only, not in the reload chain): events using mirrored upper/lower-strata radicals+loyalists as a stand-in for the social-progressivism axis. Regen: `scripts/analysis/strata_social_axis_audit.py` | Writing or reviewing an event's strata effects |
| [`audits/strata_social_axis_exceptions.md`](audits/strata_social_axis_exceptions.md) | Hand-maintained exemption list the audit above reads | Exempting an event whose strata shape is genuinely economic |
| [`audits/concept_term_candidates.md`](audits/concept_term_candidates.md) | Generated report (manual run only): loc terms that could carry a `[concept_X]` or `[glossary_X]` link but don't. Regen: `scripts/analysis/concept_term_audit.py` | Adding concept links across a loc family |
| [`audits/concept_term_uncategorized.md`](audits/concept_term_uncategorized.md) | Generated report (manual run only, same script): concept ids with a single-word surface form not yet classified safe/unsafe to auto-link | Same pass; deciding which surface forms may be auto-linked |
| [`audits/nightly_audit_README.md`](audits/nightly_audit_README.md) | How the rotating judgement-based nightly audit picks its slice; per-area checklists index | Running or changing the nightly audit (`scripts/nightly_audit_select.py`) |
| `audits/nightly_checklists/` | Per-area checklists (`events.md`, `gui.md`, `journal_entries.md`, `laws_and_politics.md`, `localization.md`, `production_methods_and_buildings.md`, `scripted_effects_and_triggers.md`, `technologies.md`) the nightly prompt splices in | Auditing one of those areas, by hand or via the `nightly-audit` skill |
| `audits/nightly/<date>/` | Per-run nightly audit artifacts: `targets.json`, `prompt.md`, and the run's `findings.md` / `report.md` | Reviewing what a past nightly covered and found |

## Machine-Readable Data — `data/`

| File | Contents | Read When... |
|------|----------|--------------|
| [`data/balance_snapshot.json`](data/balance_snapshot.json) | JSON dump of mod balance state for vanilla-bump comparisons (`scripts/snapshot_balance.py`) | Bumping vanilla; diffing balance against a previous snapshot |
| [`data/tech_modifier_baseline.json`](data/tech_modifier_baseline.json) | Vanilla tech modifier baseline cache (per-modifier min/median/max) | Refresh after vanilla bumps via `scripts/analysis/tech_balance_audit.py --refresh-baseline` |
| [`data/tech_modifier_pattern_baseline.json`](data/tech_modifier_pattern_baseline.json) | Vanilla pattern-grouped baseline (e.g. `building_*_throughput_add` median) | Same audit cache, parametric-pattern half |
| [`data/tech_modifier_pattern_overrides.yml`](data/tech_modifier_pattern_overrides.yml) | Hand overrides for parametric pattern medians | When a pattern's vanilla median needs a designer adjustment |
| [`data/tech_modifier_polarity.yml`](data/tech_modifier_polarity.yml) | Override registry for tech-modifier polarity classification | When the heuristic mis-labels a modifier's polarity |

## Archive — `archive/`

Reference material kept for historical or design-rationale purposes. Not actively maintained; check git history for the surrounding work.

| File | Why it's here |
|------|---------------|
| [`archive/political_lobbies_design.md`](archive/political_lobbies_design.md) | DEFERRED — implementation reverted after a new-game crash; design + engine findings preserved for re-attempt |
| [`archive/dynamic_country_naming_feasibility.md`](archive/dynamic_country_naming_feasibility.md) | Feasibility study; not implemented |
| [`archive/decolonization_review.md`](archive/decolonization_review.md) | Audit + redesign work shipped — preserved as design rationale |
| [`archive/future_journal_entry_ideas.md`](archive/future_journal_entry_ideas.md) | MVP shipped; expansion ideas for social-movement JEs |
| [`archive/event_inspiration.md`](archive/event_inspiration.md) | Historical economic / financial crises as event seeds |

## Auto-Generation Registry

[`auto_generated_files.md`](auto_generated_files.md) — canonical map of generator scripts → output files (mod data, docs, GFX). Read before hand-editing anything.

## Session Plans and Specs — `superpowers/`

[`superpowers/README.md`](superpowers/README.md) is the index: every active spec and plan with what's left to build, and every archived one with the PRs that shipped it.

| Path | Contents |
|------|----------|
| `superpowers/specs/` | Design specs still being built or awaiting the owner's calls |
| `superpowers/plans/` | Multi-step implementation plans authored by Claude Code via `/writing-plans`, each self-contained and dated, still being built |
| `superpowers/archive/` | Specs and plans whose work has all shipped, kept as design rationale. The living docs (`systems/`, `testing/`) describe the systems as they are now |

## Engine-Generated Logs (outside the repo)

These files are generated by running `script_docs` in the in-game console **without the mod loaded**, then copied to `~/src/vic3/docs/` (the vanilla snapshot path used by `mod_state_server`'s engine-doc loader). The compressed `.md` references in `engine/` are produced from these logs — read the raw `.log` files only when cross-referencing.

| File | Contents |
|------|----------|
| `event_targets.log` | All scope-to-scope accessors and value properties |
| `triggers.log` | Engine-canonical trigger documentation (raw source for `engine/vic3_triggers_effects_reference.md`) |
| `effects.log` | Engine-canonical effect documentation |
| `modifiers.log` | Engine-canonical modifier documentation (raw source for `engine/vic3_modifier_type_definitions_reference.md`) |
| `on_actions.log` | Engine-canonical on_actions documentation |
| `custom_localization.log` | Custom localization function documentation |
