# War

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Rules of War (`lawgroup_rules_of_war`)

Five laws, one identity each (2026-10-09 redesign from a playtest: the old group was one dial at ×1/×2/×3, and the default was a pure malus). Laws in `common/laws/extra_laws.txt` (the RULES OF WAR header), AI trigger `te_row_serious_war` in `common/scripted_triggers/rules_of_war_triggers.txt`, strike bans in `nuclear_program_modifier_types.txt`, pins in `test_rules_of_war.py`. Every country starts on Traditional (`extra_history.txt`).

| Law (key) | Unlock | For | Signature | Other modifiers |
|---|---|---|---|---|
| Total War (`law_total_war`) | Chemical Warfare (was Bombing Aircraft) | the nation mobilized | mobilization speed +25%, war-support loss from casualties −50% | kill rate +0.10, devastation +100%, battles ±25% war support, Ministry of War impact +25%, Foreign Affairs cap −1, reputation −10, anti-war +20%, escalation +25% both ways, UN −2; unlocks three PMs |
| Traditional (`law_traditional_rules_of_war`) | start | the soldier's code | morale loss −5%, army experience +25% | none |
| War Crimes Forbidden (`law_war_crimes_forbidden`) | Wargaming | the law of occupation | radicals from conquest −25% | devastation −25%, kill rate −0.05, Foreign Affairs impact +10%, reputation +2, escalation −10%, UN +0.5 |
| Humanitarian Regulations (`law_humanitarian_regulations`) | Nuclear Weapons | the trusted partner | recovery rate +5% (+10% before 1.15.2 halved recovery), reputation +6 (the group's highest) | devastation −50%, kill rate −0.05, strategic strike ban, Foreign Affairs impact +25%, anti-war −10%, escalation −10%, UN +1 |
| Limited War (`law_limited_war`) | ICBMs | proportionality, limited aims | war goal maneuver cost +100% in plays it starts, infamy generation −25%, tactical strike ban, escalation −30% (the group's strongest) | battles −20% war support both ways, anti-war −20%, devastation −75%, kill rate −0.05, strategic strike ban, Foreign Affairs impact +25%, reputation +3, UN +1.5 |

- **The Code of the Warrior (2026-12-24)** replaces the plain soldier's code for a monarchy with powerful Landowners or the Warrior Caste law and a culture whose code has a name: Bushidō (Japanese), Kshatriya Dharma (Rajput, Marathi, Nepali), Furusiyya (Turkish, Misri, Mashriqi, Bedouin), Pashtunwali (Pashtun), Adyghe Khabze (Circassian). Built as five amendments on Traditional (`amendment_warrior_code_*`, `te_refresh_law_variant_amendments`), not five laws, so every `has_law` check, ideology stance, infamy standing and Private Actors law number holds. With the law they come to morale loss −10%, experience +10% and radicals from conquest −5%. Once attached, a code stays until the Landowners are marginal, so clout hovering at the line doesn't switch it. `test_law_variant_amendments.py`.
- **Limited War prices aims, it doesn't ban them** (owner, 2026-10-09). Gating the subjugation war goals would need `REPLACE:` copies of vanilla war goal types (an `INJECT` can't add to a `possible` block vanilla declares; read for diplomatic actions, `scripting_best_practices.md` § "A second trigger block is rejected at load"), so the law raises `country_initiator_war_goal_maneuver_cost_mult` instead: war goals in plays it starts cost double, still conquerable but fewer at once. A cost increase can't go below zero; Aggressive Coordination's −0.3 (any tier) softens it. Defensive counter-goals are untouched.
- **No law closes a ministry.** Caps move by at most 1 (Ministry of War's law cap is 3, Foreign Affairs' 2). An impact multiplier scales the whole institution block, wage and goods costs included, so it is a mixed lever; only Total War's Ministry of War +25% and the humane laws' Foreign Affairs boosts use one.
- **Nuclear bans are law modifiers**: `country_strategic_nuclear_strikes_forbidden_bool` (Humanitarian Regulations, Limited War) and `country_tactical_nuclear_strikes_forbidden_bool` (Limited War), `script_only` booleans that show in the law tooltip. `nd_war_law_permits_strategic_strike` / `_tactical_strike` read them; `nd_war_law_exception` (struck, a covered country struck, or `nd_fighting_for_existence`) lifts either.
- **AI** (`ai_enact_weight_modifier` only; vanilla's `ai_will_do` is a hard veto): Total War +200 in a serious war (`te_row_serious_war`: at war with a major or great power, or `nd_fighting_for_existence`), −100 at peace; the other four +150 while a country at peace still holds Total War. Enactment time is the default, so a switch costs months, a law slot and the law-change approval swing.
- **Stances** (`ideology_modifications.py`, TW Trad WCF HR LW): aggressive SA A N D SD; traditional N SA N D D; moderate D N A N D; liberal (liberal, liberal_modern, market_liberal, humanitarian) SD D N SA SA; pacifist (pacifist, anarchist) SD D N A SA. The nuclear posture classes compare Total War with Limited War (`nd_stance_*`), so liberals keep Limited War at strongly approve. The six hand-written custom-religion outlooks in `extra_ideologies.txt` name all five.
- **Kept fixed by the redesign:** the UN Authority values (`test_un_policy_pillar.py`), the UN AI hooks (most reward Humanitarian Regulations), the amendments (No-First-Strike Pledge on Humanitarian Regulations / Limited War, Military Necessity Clause on War Crimes Forbidden / Humanitarian Regulations) and the enactment events `extra_law_events.10`, `.11`, `.32`, `.46`, `.47`, `.70`, `.71` (all a humane bill against military pushback).
- **Infamy on taking effect** (`te_row_charge_infamy`, `common/scripted_effects/rules_of_war_effects.txt`). Each law's `on_activate` passes its standing (Total War +25, Traditional 0, War Crimes Forbidden −10, Humanitarian Regulations −15, Limited War −20), and `change_infamy` moves infamy by the difference from `te_row_charged_standing` (`te_row_infamy_standing`, the standing last charged; 0 when unset; `common/script_values/rules_of_war_values.txt`): the full difference toward a looser law, `te_row_infamy_reduction_share` (0.9) of it, rounded toward zero, toward a stricter one. So a move there and back costs 1 to 5 infamy (owner, 2026-10-16: a loop must be a net loss) and cycling the restrictive laws can't wipe it; leaving Total War takes 22 of its 25 back. Rounding to nearest would make the five-point steps (War Crimes Forbidden ↔ Humanitarian Regulations ↔ Limited War) free to loop, since 0.9 × 5 = 4.5. Nothing is charged for a law a country is given rather than enacts, and the standing is recorded all the same (#1595): not on the start date (`game_date > 1836.1.1`; Total War, the group's first law, is every country's at setup and history then activates Traditional, which charged everyone 3), and not to a country with no standing yet (one made mid-game, which takes the group's first law and then its origin's). Total War stays first so the group keeps its order (owner, 2026-11-12). A monthly backfill (`te_row_backfill_standing`, `te_rules_of_war_on_actions.txt`) records the held law's standing (`te_row_law_standing`) for a country that has none after the start, in case the engine gives a new country its laws without `on_activate`; the `row_standing_on_creation` self-check says which. No pulse resyncs a standing a country already holds, since that would hand it a cut. A rebel that wins keeps its own standing (the winner keeps its own variables where both sides hold one). It renders in the enactment preview.
- **War-crime scandal** `social_tensions_events.7` fires at war under Total War, Traditional or War Crimes Forbidden; its reform option needs Traditional or War Crimes Forbidden (it had needed a humane law the trigger excluded, so it never appeared).

## War Support Feeds (1.14 hook)

Vanilla 1.14 computes each country's weekly war support change in `common/script_values/war_support_values.txt`; its last term, `war_support_from_journal_entries`, is the only slot that accepts a per-line `desc` key. The mod injects into it from **`common/script_values/zz_te_war_support_injections.txt`** (a bare copy of `war_support_from_journal_entries`, vanilla's terms first; the `zz_` prefix was a hedge: directives apply after every bare definition, so an INJECT needn't sort after its target, `scripting_best_practices.md` § Load Order (probed 2026-10-26), fact 4). `root` = country, `scope:war` = the war being evaluated; no randomness; it runs per country per war per beat, so conditions are `has_modifier` / pact / war-participant checks only. Labels live in `te_miscellaneous_l_english.yml` (`WAR_SUPPORT_TE_*`).

| System | Condition (root = country) | Per beat |
|---|---|---|
| World War | `je:je_world_war ?= { has_modifier = ww_home_front_strain_modifier }` (2+ years) — the phase modifiers sit on the **journal entry**, not the country | −0.5 |
| World War | `else_if` to the first line: `ww_air_raid_relief_modifier`, the decaying modifier `world_war_events.11.a` puts on the entry (its own name since #1617; it never adds to the strain line) | −0.5 |
| World War | same for `ww_prolonged_war_exhaustion_modifier` (4+ years; stacks with the lines above) | −0.5 |
| United Nations | `un_condemned_modifier` on root (`else_if` `un_non_binding_rebuke_modifier`, −0.25) | −0.5 |
| United Nations | an enemy in `scope:war` carries `un_condemned_modifier` ("the world is with us") | +0.25 |
| Covert Warfare | root is `second_country` of a `covert_comms_disruption_action` pact whose attacker fights in `scope:war` (flat — operation phase lives on the attacker's containers) | −0.25 |
| Wars of independence | root holds `var:decol_iw_metropole` (a territory's rebels, a colonial subject or secessionists fighting the metropole) and the metropole fights in `scope:war`: "Fighting for independence"; while a great power arms them (`decol_iw_foreign_arms_modifier`), "Foreign arms" +0.25 | +0.5 |
| Wars of independence | an enemy in `scope:war` names root as its metropole: "A war to keep a colony"; "The world condemns it" −0.25 when the condemners hold a third of great-power prestige, −0.5 at two thirds (`decol_iw_condemner_share`, stored by the monthly settle); "Settlers to defend" +0.25 when that enemy carries `decol_iw_settlers` (our people were a tenth of the territory) | −0.25 |
| Proxy war | root holds the timed `te_px_refused` (six months) naming a client it fights in `scope:war`: that client's backer refused to stop arming it, "Foreign interference" ([proxy_war.md](proxy_war.md)) | +0.25 |
| Resistance | root occupies `var:te_ins_worst_in`, which fights in `scope:war`: "Resistance in the land we occupy" | −0.5 x that country's Resistance / 100, in full once half its people are held |
| Resistance | root is occupied and its occupier fights in `scope:war`: "Fighting on under occupation" | +1 x the share of its people held x Resistance / 100 |
| Strategic air war | root's cities are bombed by `var:te_aw_by`, which fights in `scope:war`: "Our cities are bombed" ([air_war.md](air_war.md)) | national city damage (0 to 1) x −3 at first, fading to −1 over a year |
| War in the News | root's Conduct is worse than two thirds of the worst enemy's in `scope:war`: "War in the News" ([war_news.md](war_news.md)) | -0.5 x objection / 100 x War Reporting, at most -0.5 |
| Modern wars | root knows War Propaganda, defends its own soil in `scope:war` (`te_mw_defends_home`) and less than half of it is occupied: "Defending our own soil" ([Modern Wars](#modern-wars)) | +1.5, falling to 0 as `enemy_occupation` reaches half |
| Modern wars | root knows War Propaganda and more than half of it is occupied: "Most of the country is lost" | 0 at half, −4 when all of it is |
| Modern wars | an enemy holds some of root's land and `te_mw_odds_against` is over 5: "Invaded against overwhelming odds" | 0 at five times root's side's army strength, −10 at ten times |
| Modern wars | root has called a General Mobilization | −0.75, or −0.25 where it defends its own soil |
| Nuclear | root lacks `nuclear_power`, an enemy in `scope:war` has it, and root has no armed guarantor (`nd_has_armed_guarantor_against`: an in-force `nuclear_guarantee` from a country believed armed, or an overlord's nuclear umbrella, removes the "Enemy nuclear arsenal" line — that is what extended deterrence is for). Strikes themselves already drain through devastation and the one-off in `nuclear_industrial_strike` | −0.25 |

Scale: vanilla's per-beat factors run from −5 (fully occupied) to about +2; the rival boost / taking loans are ±0.25. War support is 0–100, drifts toward 50, red band ≤ 25.

**Battle war-support modifiers** (`country_war_support_battles_increase_mult` / `_decrease_mult`, vanilla 1.14; every grant sums into `1 + Σ`, floored at 0, no upper clamp). Mod grants — laws in `common/laws/extra_laws.txt`, techs in `common/technology/technologies/era_7.txt` / `era_9.txt`:

| Entity | increase | decrease |
|---|---|---|
| `law_ministry_of_propaganda` (spin machine; always stacks on `law_outlawed_dissent`) | +0.15 | −0.15 |
| `law_state_controlled_internet` (mirrors `law_censorship`) | −0.10 | −0.20 |
| `law_unregulated_internet` / `law_net_neutrality` | +0.20 / +0.15 | same |
| `law_state_secrets` / `law_freedom_of_information` / `law_open_government` | −0.05 / +0.05 / +0.10 | same |
| `law_total_war` / `law_limited_war` (how much of society is invested) | +0.25 / −0.20 | same |
| `television_broadcasting` / `satellite_communications` / `social_media` (the living-room war) | +0.10 / +0.05 / +0.15 | +0.15 / +0.10 / +0.20 |

The worst-case mod-added negative `decrease` sum is −0.60 (`/modifier-grants/country_war_support_battles_decrease_mult?scope=mod`), so with vanilla `law_outlawed_dissent` (−0.4) it just reaches the floor (Limited War, State-Controlled Internet, State Secrets and the Ministry of Propaganda under Outlawed Dissent); vanilla's `war_propaganda` + `mass_propaganda` techs (−0.2 each) can then floor it, which is intentional — a fully censored state never hears about its defeats. `decrease_mult` is `color=bad`, so a beneficial negative renders red (vanilla's propaganda techs share the quirk). The casualties axis (`country_war_support_casualties_mult`) is deliberately untouched: the mod already saturates it (`law_total_war` −0.50 alone is twice vanilla's largest law value; it was −0.75 before the 2026-10-09 Rules of War redesign).

**Battlefield "losing" reads** — `is_losing_war_against = { ENEMY = scope:x }` in `common/scripted_triggers/nuke_triggers.txt`: most size-weighted battles in the shared war lost (`size_weighted_won_battles_fraction < 0.35` after `num_significant_battles >= 5`) or `enemy_occupation >= 0.25`. Used by the nuke AI `will_propose` (strategic and tactical; the previous war-support proxy also fired for merely unpopular wars) and as the +5 desperation term in the wartime covert ops. The nuke `propose_score` is ×1.5 in a war where `is_at_war_with_rival = ROOT`. `enemy_side_occupation` is the share of the *enemy* we hold (high = winning) and is not a losing read.

**World War stalemate event** `world_war_events.31` (weight 5 in the `je_world_war` monthly pulse): `ww_years_elapsed >= 2` (world-war-wide counter) **and** a war that is either in the engine's stalemate countdown (1.15 `war_is_in_stalemate`: both war leaders at minimum war support) with ROOT its leader (`is_warleader = ROOT`: only a leader's war support drives the countdown, so a co-belligerent gets the event only through the 1.14 reads) or has `war_duration_months >= 24`, `num_significant_battles >= 10`, `has_stalled_wargoal_held_by = ROOT` (the 1.14 reads, kept as the fallback). `immediate` saves a stalemated war first. In that case the options are the real decision: holding the line lifts us off the floor, armistice talks let the countdown run. Options use one-off `add_war_war_support` (+5 hold the line / −10 armistice talks); `add_war_support_change` is avoided because it accumulates for the war (see `docs/guides/scripting_best_practices.md`).

**Other war-state reads (1.15, #1449, #287).** The UN's Binding Ceasefire weighs a stalemated war up: `un_ceasefire_ai_chance` +20 when the proposer is in one with an eligible target, `un_lean_interests_ceasefire` +15 for a voter in one with the named country, on either side. A decolonization war's AI opens talks on a stalemate too (`decolonization.md`). World War late entry (`.20.a`) weighs +3 when our entry would connect important land theaters of the war (`connects_important_war_theaters`, 1.15's rule for violating sovereignty). Reconstruction aid (`.102`) reads `average_devastation` (0–1): a loser at 0.2 or more weighs acceptance +5, one under 0.05 weighs refusal +4.

**Not moved into the hook:** `war_propaganda_on_action` (`extra_on_actions.txt`, monthly per-state `add_war_war_support` driven by the state-scoped `state_war_support_monthly_add`, which does not cascade to a country-scope read) stays a one-off level change; a phase-scaled covert line would need a country variable written by the covert JE pulse.

## Wartime Munitions Demand

**Peacetime armies train with half of vanilla's ammunition. A mobilized battalion burns four times that, which is twice vanilla's peacetime figure.** Ammunition is the good a war uses up rather than wears out, so its demand should swing hard between peace and war. That swing is what makes a munitions industry, imports and the Strategic Reserve matter. In vanilla, mobilization raised ammunition only to 1.5× peacetime, or 2× with extra and luxurious supplies.

- **Peacetime side:** a unit's `upkeep_modifier` is what its barracks buys every week, whether or not it is mobilized. Mod units in `common/combat_unit_types/extra_combat_units.txt` carry half their former ammunition. Vanilla units take an `INJECT` diff of minus half vanilla's value, summed with vanilla's own (squad infantry: 3 − 1.5), so a vanilla patch to any other good flows through untouched. `REPLACE:combat_unit_type_heavy_tank` carries the halved value directly.
- **Wartime side:** `common/mobilization_options/te_wartime_munitions_injections.txt` raises `mobilization_option_basic_supplies`, which no army can switch off, from +50% to +300% ammunition while mobilized. It also cancels the +25% that extra and luxurious supplies each added, so ammunition has a single wartime knob. The per-battalion additions of the mod's own options (Entrenchment +5, Missile Defense +10, Exoskeleton Suits +40) come on top and were not changed.
- **Why ×4:** with `BUY_SELL_DIFF_AT_MAX_FACTOR = 4` and `GOODS_SHORTAGE_PENALTY_THRESHOLD = 0.25`, four times the demand pushes a good whose demand is almost all military to its maximum price, and shortage penalties start only beyond that. A war therefore strains the munitions market without, by itself, starving barracks, whose input shortages cut formation supply and organization.
- **Mobilization is not war.** The spike starts when an army mobilizes, including in a diplomatic play that never becomes a war, and it tapers over the 90-day demobilization.
- **The Strategic Reserve is the buffer.** Its hub is nearly free (`construction_cost_very_low`, 100 points), the AI values it at 2000 in peacetime for a major power and 10 000 more above 10 million GDP (100 million for a minor inside another country's market), and AI reserves run every good on Stabilize Prices, buying below −20% up to full capacity and releasing above +30% down to empty, on an 8-week average. A war's ammunition spike therefore draws AI stockpiles into the market (`docs/systems/strategic_reserve_system.md` §7).
- **Drift guard:** `test_wartime_munitions.py` checks every diff against `vanilla_parsed/`. It fails when a vanilla unit's ammunition changes, when a new vanilla unit starts using ammunition without a diff, or when a supplies option's vanilla value moves.
- **Not yet read in play:** whether an `INJECT` sums on combat unit types and mobilization options (it does for ranks, techs and static modifiers). The tells are a squad-infantry barracks buying 1.5 ammunition per battalion in peace, and basic supplies' tooltip showing +300% Ammunition next to +50% for the other goods. Two more things to read in the same launch: how formation supply consumption, which 1.14 derives from goods costs, responds; and whether the multiplier touches only the mobilized battalions' own upkeep or the whole barracks.

## Modern Wars

From the 2026 start's special rules, made general (owner, 2026-12-31): an even war between modern armies lasts, and an
overwhelming attack still wins quickly, because the loser's war support collapses. No rule names a country.
`test_modern_wars.py` runs both wars on the script's numbers. Three test games have run: `docs/testing/probes/modern_wars_2026_12_31/`.

**The draft.** Five vanilla technologies add 0.2 each to `state_conscription_rate_mult`, so from War Propaganda a country drafts
twice what its law says. Modern weapons need fewer, longer trained soldiers: Precision-Guided Munitions takes 0.4 back, Network
Centric Warfare and Unmanned Aerial Vehicles 0.5 each, Autonomous Weapons 0.2. By 2026 that leaves 30% of the full draft. The
reserve cadres' conscripts (`te_reserve_conscription_rate_value`) shrink with it.

**General Mobilization** (`amendment_general_mobilization`, `te_modern_war_*.txt`) brings most of it back, to 80%: +100%
conscription, −10 legitimacy, −25% migration attraction and war support each week, on top of the workers the draft takes. It
needs a war, Network Centric Warfare or Unmanned Aerial Vehicles (before them every draft is a mass draft), and one of four army
laws. A decision calls it and another ends it, and it lapses at peace. After ending one in the middle of a war a country waits a
year (`te_mob_spent`); a start date whose armies already count the called up sets that variable for as long as it likes. An AI
country calls it when an enemy has the larger army, conscripts counted, or holds 2% of its land, while its war support is 30 or more in a war for its
own soil, or 50 abroad. It ends it when war support abroad falls under 20.

**Drones** give a country that has Unmanned Aerial Vehicles +50% army defense: against an equal, the attacker needs about 1.2
times the men, and an army three times as large or a generation ahead still breaks through. Autonomous Weapons and Swarm
Technology each give +20% army offense, the attacker's answer. **Guided weapons** (Precision-Guided Munitions, Network Centric
Warfare) make a won battle take 25% more ground each (`unit_occupation_mult`).

**Overwhelming odds.** Each month `te_mw_weigh_sides` compares the army power projection of a country's side in its wars with its
enemies'. From five times the strength up to ten, home soil's war support fades to nothing for the weaker side, and a country with
Precision-Guided Munitions on the stronger one gets `te_mw_breakthrough_modifier`, up to +300% occupation: at full odds one won battle takes a state. Every enemy counts, once however many wars we share, so a
country with one weak enemy and one strong gets nothing. Once the enemy holds any of its land, the weaker side is routed: up to −10
war support a week (`te_mw_rout_support`).

Three test games (1946 start, 2026-12-31) set these. Argentina and Brazil, equal, were still fighting after eight months in all three,
with 6% occupied at most. The United States, about 60 times as strong as Mexico at the start, needed seven to eight months in the first
two, without the odds and with weaker ones (+200% occupation, no rout), and four with the numbers here: the first land fell in May, ten
weeks after the declaration, and Mexico gave in seven to eight weeks later with 10% occupied. Two facts behind that: a state falls whole
once wins add up to 400 points, and a win brings about 100 times 1 plus `unit_occupation_mult`, so +200% still took two wins a state; and
`enemy_occupation` weighs states by people and output, so seven of Mexico's fifteen states read as 0.19, too slow a measure of a lost
war. `te_mw_collapse_support` has not been seen in game: no country lost half its weight.

**Why five.** It was three until the owner doubted it (2026-12-31): outnumbered armies have held for long. In the field, by soldiers
([Wikipedia](https://en.wikipedia.org/wiki/Winter_War)'s article on each war):

| War | Attacker to defender | The defender held |
|---|---|---|
| Finland, 1939 to 1940 | about 2 to 1, and far more tanks and aircraft (2,514 to 32, 3,880 to 114) | 3.5 months, and kept its independence |
| Greece against Italy, 1940 to 1941 | 1.7 to 1 at first | 6 months, until Germany came in |
| Boer republics, 1899 to 1902 | about 8 to 1 or more, at the peak | 8 months to the fall of Pretoria, 31 with the guerrilla war |
| Chechnya, 1994 to 1996 | 7 to 1 or more | 20 months, and won |
| Poland, 1939 | 2 to 1, on two fronts | 5 weeks |
| Yugoslavia, 1941 | about even | 12 days |
| Albania, 1939 | nearly 3 to 1 | 5 days |
| Iraq, 2003 | about even with its active forces | 3 weeks to the fall of Baghdad |

Numbers alone don't sort them: the quick collapses came from better equipment, surprise and several fronts. `army_power_projection`
counts equipment, but also every army a country has rather than those it sent, so the game's ratio runs above these. The test games
point the same way: Brazil reached 2.5 times Argentina's strength in an even war. The United States was never under 15 times Mexico's
in the third game, past the full effect at ten, so five changes nothing there. An Iraq of 2003 rests on the gap in
equipment, since its soldiers were about as many: if that gap leaves the ratio under five, this rule stays out of it.

**Home soil.** `te_mw_defends_home` holds for a country with an incorporated state (or itself) as an enemy's war goal, in a war
that neither it nor its side started. Whoever joins a defender without being a target gets nothing, and neither side of a
revolution, secession or war of independence does. The line and its opposite meet at half the country occupied. In the model an even
war's defender reaches 25 war support after about 180 weeks, where vanilla's lines alone take 65, and a country overrun in six
weeks reaches it in the eighth, where vanilla's take ten. An even war's attacker takes about 100, or 50 with a mobilization.

## Infantry Minimum

**An army needs less infantry as technology advances, but never none** (owner, 2026-12-27). Two rules hold together:

- **Default units, the engine's rule.** Organization falls once special units outnumber default ones: `Target + excess ratio × MILITARY_FORMATION_ORGANIZATION_SPECIAL_UNITS_ADD` (−50). The 50% line is in the engine, the define is one figure for the whole game, and the only `military_formation_organization_*` modifiers change the speed of gain, not the target. What script picks is which groups count: `default_group = yes`, on infantry and marines in vanilla and on `combat_unit_group_tanks` here. Heavy Tanks come with Mobile Armor, so technology opens the room.
- **The minimum, the mod's rule.** Without it an army of half tanks would need no infantry. `te_infantry_minimum_pct` (`common/script_values/te_infantry_minimum_values.txt`): 40% with Combined Arms, 30% with Guided Missiles, 25% with Network Centric Warfare, 20% with Autonomous Weapons; infantry and marines count. `apply_combined_arms_bonuses` puts `te_infantry_short_modifier` on the general of an army under it, multiplied by the part of the minimum that is missing. At 1 (no infantry) it is half of vanilla's `low_organization_army`, what the engine's rule takes at its worst. A formation takes no modifiers, so an army without a general escapes it.

**What the player sees:** both shares above the unit groups in the army panel, from the live counts, red with vanilla's warning icon when short (`te_infantry_minimum_widgets.gui`); vanilla's "too many" tooltips and the Default Unit and Special Unit concepts restated with all six groups (`localization/english/replace/`); and an important action, `te_infantry_short_alert`, that opens the army and reads the modifier on its general, since an army holds no variables.

**The AI** doesn't know the minimum. Its `combat_unit_group_weights` aim at about 53% infantry and marines at the least, inside both rules, and it doesn't use the extra room. Play-test list: `docs/testing/infantry-minimum-playtest.md`. Pins: `test_infantry_minimum.py`.

## Infantry Draft

**From Guided Missiles on, drafted men serve as infantry only** (owner, 2027-01-01), under every army law and in every start. The technology carries `country_can_only_conscript_peasants_bool`, the base game's rule for Peasant Levies and the Warrior Caste. It is the technology of Main Battle Tanks and Guided Artillery, the first equipment too specialized for a drafted crew. Earlier years are unchanged; to widen the rule, move the line to the army laws. Barracks are untouched.

**Why.** Conscripts took the AI's full mix of arms. In the 2026 start's test game 37 they were 89% of Ukraine's base supply and 87% of Russia's in December, and army supply came to cost 211% of Ukraine's GDP. A railgun tank battalion needs 508 base supply a week, Armored Infantry 15.

**What they get.** The engine limits such conscripts to types marked `conscript_peasant_levies`: in the base game the infantry from Irregular to Squad and the three marine types, here Combined Arms Marines and, since this rule, Armored Infantry. Without that mark a draft of 2026 would be Squad Infantry of the 1930s. The robots and nanomachines of era 11 on stay unmarked, as does vanilla's Mechanized Infantry.

What an average battalion costs a week in equipment at base prices, before mobilization, and its strength (offense and defense by men), at the AI's mix of arms (`scripts/analysis/infantry_draft_model.py`):

| Era | Drafted battalion, every arm: cost, strength | As infantry: cost, strength | Army, one drafted to one regular, before | With the rule | With the rule and leaner AI weights |
|---|---|---|---|---|---|
| 7 | 3,875, 126 | 1,100, 63 | 7,750, 252 | 4,975 (-36%), 189 (-25%) | 3,498 (-55%), 163 (-35%) |
| 8 | 5,627, 156 | 1,100, 63 | 11,254, 311 | 6,727 (-40%), 219 (-30%) | 3,994 (-65%), 171 (-45%) |
| 9 | 8,017, 216 | 1,100, 63 | 16,035, 433 | 9,117 (-43%), 279 (-35%) | 5,712 (-64%), 230 (-47%) |
| 10 | 11,997, 320 | 1,100, 63 | 23,994, 639 | 13,097 (-45%), 383 (-40%) | 6,931 (-71%), 258 (-60%) |
| 11 | 23,718, 568 | 1,100, 63 | 47,435, 1,136 | 24,818 (-48%), 631 (-44%) | 17,449 (-63%), 458 (-60%) |
| 12 | 32,701, 705 | 1,100, 63 | 65,401, 1,411 | 33,801 (-48%), 768 (-46%) | 20,034 (-69%), 494 (-65%) |
| 13 | 41,516, 893 | 1,100, 63 | 83,032, 1,786 | 42,616 (-49%), 956 (-46%) | 33,297 (-60%), 720 (-60%) |

The rule weakens every drafted army alike, a player's too, so wars lean on the barracks more. The AI conscript refresh (ai.md) leaves drafted Armored Infantry and Combined Arms Marines alone, since nothing newer would come back.

**The AI asks for infantry while it drafts** (`te_ai_drafts_infantry_only`, `common/scripted_triggers/te_infantry_draft_triggers.txt`). It adds the unit group a formation is shortest of against its weights, and doesn't move on to the next when the draft can't supply it. In the first one-month 2026 game with the rule, Ukraine had drafted 1 battalion by February 1 and Russia 7, against 99 and 121 without it; countries with Guided Missiles had drafted 4,157 battalions in all, against 13,013, all of them infantry, while those without the technology (Sudan and the RSF among them) drafted as before. The 55 countries that had drafted only infantry without the rule kept almost all of it. So at war or in a diplomatic play the other groups' weights are 0; The cost: in a long war the AI adds no new regular artillery, tanks, reconnaissance, aircraft or marines. Those it has stay and refill with men. In peace the weights are whole: an AI then drafts few battalions, which stand empty in peace anyway.

**Leaner AI weights, weighed and not built.** The AI aims at infantry 100, artillery 25, reconnaissance 30, tanks 20, aircraft 10 and marines 10 in every formation, regulars too (`combat_unit_group_weights`), in all eras from Mobile Armor on. The last columns show 100, 40, 3, 5, 2, 2, the mix found to lose the least strength for the money. With drafted men as infantry the weights reach only the barracks, in peace and war. Armies a start date sets up keep their own mix; China's 407 regulars of 2026 cost about £1.3 million a week, which it can pay. Look again if a long game shows AI countries going bankrupt on their barracks.

Seen in game 2027-01-01: the one-month 2026 check with the AI's part. On February 1 Ukraine had drafted 106 battalions and Russia 126, all Armored Infantry, and their regulars were unchanged. They held 6,720 and 9,009 men, against 5,458 and 8,650 a month in without the rule, so the draft fills as fast. Still open: `docs/testing/infantry-draft-playtest.md`. Pins: `test_infantry_draft.py`.

## Seize Strait War Goal

**`te_seize_strait` takes only a state's strait shore and leaves the rest of the state with its owner** (2026-11-07). Base 1.15 names two shore provinces for each of its 12 straits (`common/strait_definitions/strait_definitions.txt`, `first_land_endpoint` / `second_land_endpoint`), and holding one makes a country that strait's controller. The goal is `kind = custom`, `target_type = state`, `contestion_type = control_target_state`; the play `dp_te_seize_strait` copies `dp_take_treaty_port`. Files: `common/war_goal_types/te_seize_strait.txt`, `common/diplomatic_plays/te_seize_strait_play.txt`, `common/scripted_triggers/te_seize_strait_triggers.txt`, `common/scripted_effects/te_seize_strait_effects.txt`, `common/script_values/te_seize_strait_values.txt`.

- **One goal per state** (owner, 2026-11-07). Malacca's shores are Singapore (`STATE_MALAYA`) and the Sumatran shore (`STATE_NORTH_SUMATRA`), so taking both is two goals, possibly against two countries; the same holds for Gibraltar, Bosporus, Bab-el-Mandeb, Øresund, Tsugaru, Sunda and Hormuz. Panama, Suez, Kiel and Lombok have both shores in one region, and one goal takes whichever of them the target state holds.
- **A canal zone only once its canal is built** (owner, 2026-11-07). `building_suez_canal`, `building_panama_canal` and `building_kiel_canal` need the whole state region (or, for the first two, a treaty port there), so a seized zone could never build one. `te_*_canal_built` reads a canal building of level 1 or more anywhere in the region.
- **The province list is written out twice.** Strait scope has no link to its shore provinces (1.15 `event_targets.log`), so `te_seize_strait_shore_provinces` (a script value; the offer is it being above 0) lists the 24 provinces and `te_seize_strait_shores` lists them again for `set_owner_of_provinces`, which takes literal keys in a `state_region` scope (the base game's `canal_events.3`/`.7` do the same). Both test "this state holds province X" as `this = p:xHEX.state`, the base game's form (`goa_macao_decisions.txt`): `any_province` and the other province iterators don't run from a state. `test_seize_strait_wargoal.py` pins the two lists against each other and the mod's `map_data/state_regions` and, with a game install, against vanilla's strait definitions: on a vanilla patch that moves a strait, update both.
- **Price.** Infamy is `take_treaty_port`'s (the target state's `state_infamy_value` and the two subject multipliers) times `te_seize_strait_infamy_share`: the share of the state's provinces taken, never below 0.25 and at most 1. Every region with a shore has five or more provinces, so a whole state pays the quarter; Britain's three-province Singapore in 1836 pays a third, its one-province Gibraltar the full figure, what `conquer_state` charges. Maneuvers are `take_treaty_port`'s base 5, half of `conquer_state`'s. `infamy_severity` is left out: undocumented, and `conquer_state` doesn't set it.
- **Conflicts and enforcement.** `validate_conflicts_conquer_state` + `conflicts_with_annex_state` keep it off a state another goal in the play conquers, as for `take_treaty_port`; no `annexes_entire_state`. `validate_target_not_treaty_port`, as for `conquer_state`: a treaty port's province belongs to a treaty article. `mirrored_wargoal = { method = no_mirror }` lets the goal enforce itself mid-war once the state is held long enough (20 weeks at the default 5% a week), as `conquer_state` does; until 2026-12-25 it had no such block and enforced only by capitulation or a peace deal. `method = territorial` derives its retake goal from an annexation a custom goal doesn't declare, so the loser gets no goal to retake the shore in the same war.
- **In the mod's war-goal lists** as a territorial goal beside `take_treaty_port`: the Standing UN Force's strike (`un_force_has_strikeable_goal`, `un_force_strike_war_goals`), the UN mandate's prohibited goals, and the nuclear crisis's goal checks (`nd_holds_any_goal_against`, the concession's `remove_war_goal` ladder, `nd_yp_stakes_territory_value`, `nd_yp_forfeit_territory_value`, `nd_core_threatened_by`).
- **AI.** No weight of its own. The AI's `wargoal_scores` are keyed by kind and vanilla has no `custom` entry, so whether the AI ever picks it is engine-side; the self-check below logs `ai=1` when one does.
- **Self-check.** Each enforcement logs `TE_SELF_CHECK OK|BROKEN te_seize_strait`: OK when the shore provinces the holder owns in the region went up (the holder usually owned part of the region already, so owning land there proves nothing), with the population each side holds in the region before and after, which shows how the engine split the state's people. `on_enforced` takes the shore only while the target still owns the state; otherwise it logs `TE_SEIZE_STRAIT skipped`. Play-test list: `docs/testing/strait-wargoal-playtest.md`.

## War Wounded (vanilla `je_war_nursing`)

**Every medic-support mobilization option counts as medics, and Field Hospitals or anything better completes the entry** (2026-11-14, a Workshop report). Vanilla's entry names First Aid and Field Hospitals, so with the mod's Medevac Helicopters in the same exclusive group an army entirely on Medevac started the entry (no medics, as vanilla read it) and could never complete it. `common/journal_entries/te_vanilla_war_nursing.txt` is a `REPLACE:` of the entry (an `INJECT` can't change `possible`) whose MOD lines read three triggers in `common/scripted_triggers/te_war_nursing_triggers.txt`: any medic option for "has medics", and Field Hospitals or better by `unit_recovery_rate_add` for completion, the 20% share counted over all of them together. `army_mobilization_option_fraction` reads one option and has no value form, so the combined share is a ladder of literal pairs adding to 20% in 1% steps (a share in [20%, 21%) can fall between rungs). The success outcome saves the two scopes `nursing_events.4` names before firing it, since the event looks for a Field Hospitals general only. Vanilla's `nursing_events.2` and `.3` still test First Aid or Field Hospitals, so a Medevac army doesn't get them. A new medical option goes in those triggers: `test_war_wounded_medics.py` derives the sets from the option files and fails until it does, and `test_vanilla_je_replacements.py` pins the copy to vanilla. Play-test list: `docs/testing/war-wounded-playtest.md`.

## Tsar Points: Rail Transport or Better (vanilla `je_tp_tsar_heir_of_alexander`)

**The Heir of Alexander agenda's Rail Transport button counts Air and Space Transport too** (#1796, 2026-11-27). Vanilla's `je_tp_tsar_heir_of_alexander_button_3` asks for 75% of the army's battalions on Rail Transport, and the mod's Air and Space Transport rule Rail Transport out on the same formation, so a Russia that moved its army onto them lost the button. `common/scripted_buttons/te_vanilla_tsarpoints_buttons.txt` is a `REPLACE:` of the button (an `INJECT` can't change `possible`, and this change widens a test rather than adding one) whose MOD line reads `te_army_rail_or_better_share` in `common/scripted_triggers/te_tsarpoints_triggers.txt`: Rail, Air or Space Transport alone at 75%, or two of them together, as a ladder of literal pairs adding to 75% in 1% steps under one custom line (a combined share in [75%, 76%) can fall between rungs; a mix of all three counts only when two reach a rung). Truck Transport stays out, as in vanilla. A new transport option that rules out Rail Transport goes in the trigger: `test_tsarpoints_rail_button.py` derives the set from the option files and fails until it does, and pins the copy to vanilla. War Wounded's monthly events (`nursing_events.2`, `.3`), which still test First Aid and Field Hospitals, are left as vanilla's (won't fix: it would mean overriding base-game events by id). Play-test list: `docs/testing/war-wounded-playtest.md`.
