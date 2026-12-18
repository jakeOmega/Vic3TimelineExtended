# Event rate report

Static estimate of event popups per country per year, vanilla beside the mod, from `scripts/analysis/event_rate_report.py`. The script's docstring gives the model. These are what script allows when its conditions hold, not measurements: read the columns against each other, not as counts a game will show.

Run of 2026-12-18 against vanilla 1.15.3 (`.venv/bin/python scripts/analysis/event_rate_report.py --vanilla <game>/game --top 45`). A snapshot: rerun the script for the current tree.

## Inventory of visible events

| Fires | Vanilla | Mod |
|---|---:|---:|
| on a clock all game (a pulse, or a journal entry that never concludes) | 908 | 864 |
| on a clock only while a journal entry that concludes is running | 516 | 86 |
| only from something that happens (a law, a war, an entry starting or ending) | 634 | 117 |
| only from a button, decision or interaction | 198 | 15 |
| no route found | 82 | 22 |
| **All visible events** | 2338 | 1104 |
| of them `fire_only_once` | 353 | 32 |
| of them with a `cooldown` | 1213 | 478 |
| Journal entries whose pulses fire events: never conclude | 0 | 5 |
| Journal entries whose pulses fire events: conclude | 125 | 18 |

## Always-on load, generic country

Every condition passes except the ones that name a tag, culture, religion or region: the load on a country no flavor content is written for. Popups per country-year from the pulses and from journal entries that never conclude, once each era's technology gates are open.

| Era | From about | Vanilla random | Mod random | Mod share | Vanilla state-driven cap | Mod state-driven cap | Uncapped state-driven events (vanilla / mod) |
|---|---|---:|---:|---:|---:|---:|---:|
| 2 | 1836 | 10.26 | 136.84 | 93% | 13.79 | 2.87 | 12 / 233 |
| 3 | 1862 | 10.32 | 136.87 | 93% | 14.15 | 2.87 | 13 / 235 |
| 4 | 1887 | 10.36 | 136.97 | 93% | 14.16 | 2.87 | 13 / 235 |
| 5 | 1911 | 10.79 | 136.97 | 93% | 14.16 | 2.89 | 13 / 236 |
| 6 | 1919 | 10.79 | 142.01 | 93% | 14.16 | 3.47 | 13 / 249 |
| 7 | 1946 | 10.79 | 142.26 | 93% | 14.16 | 3.54 | 13 / 253 |
| 8 | 1968 | 10.79 | 142.11 | 93% | 14.16 | 3.55 | 13 / 254 |
| 9 | 1988 | 10.79 | 142.73 | 93% | 14.16 | 3.67 | 13 / 254 |
| 10 | 2013 | 10.79 | 142.80 | 93% | 14.16 | 3.73 | 13 / 254 |
| 11 | 2040 | 10.79 | 143.06 | 93% | 14.16 | 3.75 | 13 / 255 |
| 12 | 2070 | 10.79 | 143.15 | 93% | 14.16 | 3.75 | 13 / 255 |
| 13 | 2100 | 10.79 | 144.70 | 93% | 14.16 | 3.75 | 13 / 256 |

## Always-on load, every gate open

The flavor conditions pass too. No one country sees all of it; a major with its own content sits between this table and the one above. Popups per country-year from the pulses and from journal entries that never conclude, once each era's technology gates are open.

| Era | From about | Vanilla random | Mod random | Mod share | Vanilla state-driven cap | Mod state-driven cap | Uncapped state-driven events (vanilla / mod) |
|---|---|---:|---:|---:|---:|---:|---:|
| 2 | 1836 | 11.96 | 136.83 | 92% | 17.51 | 2.87 | 23 / 235 |
| 3 | 1862 | 15.07 | 136.86 | 90% | 17.99 | 2.87 | 26 / 237 |
| 4 | 1887 | 15.21 | 136.96 | 90% | 18.05 | 2.87 | 28 / 237 |
| 5 | 1911 | 15.29 | 136.96 | 90% | 18.05 | 2.89 | 28 / 238 |
| 6 | 1919 | 15.29 | 142.00 | 90% | 18.05 | 3.47 | 28 / 251 |
| 7 | 1946 | 15.29 | 142.26 | 90% | 18.05 | 3.54 | 28 / 255 |
| 8 | 1968 | 15.29 | 142.10 | 90% | 18.05 | 3.55 | 28 / 256 |
| 9 | 1988 | 15.29 | 142.73 | 90% | 18.05 | 3.67 | 28 / 256 |
| 10 | 2013 | 15.29 | 142.79 | 90% | 18.05 | 3.73 | 28 / 256 |
| 11 | 2040 | 15.29 | 143.05 | 90% | 18.05 | 3.75 | 28 / 257 |
| 12 | 2070 | 15.29 | 143.15 | 90% | 18.05 | 3.75 | 28 / 257 |
| 13 | 2100 | 15.29 | 144.69 | 90% | 18.05 | 3.75 | 28 / 258 |

"Random" is the rate of events with a written chance on their route. "State-driven cap" is the most their cooldowns allow events with no chance on their route: a bound, not an expectation. "Uncapped" events have neither a chance nor a cooldown the script shows: they fire whenever their trigger is true, and are counted, not rated.

## Mod: namespaces, generic country, last era

"Always-on" as in the tables above. "In episodes" is the further rate while every journal entry that concludes is running at once, which never happens: it ranks, it does not add up. "From era" is the first era any of the namespace's clocked events can fire.

| Namespace | Visible events | Always-on random / yr | In episodes, random / yr | State-driven cap / yr | Uncapped | From era |
|---|---:|---:|---:|---:|---:|---:|
| `monument_events` | 20 | 60.937 | 0.000 | 0.000 | 8 | 0 |
| `covert_warfare` | 3 | 24.000 | 0.000 | 0.000 | 3 | 0 |
| `nuclear_loose` | 8 | 13.122 | 0.000 | 0.000 | 0 | 0 |
| `arch_events` | 2 | 12.000 | 0.000 | 0.000 | 2 | 0 |
| `minor_events_timelineextended` | 6 | 6.467 | 0.000 | 0.000 | 2 | 0 |
| `nuclear_crisis` | 13 | 4.523 | 0.000 | 0.000 | 13 | 0 |
| `te_pa_org` | 11 | 3.426 | 0.000 | 0.000 | 7 | 0 |
| `decolonization_events` | 55 | 2.806 | 0.000 | 0.049 | 7 | 0 |
| `nuclear_incident` | 16 | 2.520 | 0.000 | 0.000 | 1 | 0 |
| `te_pb_summit` | 2 | 2.024 | 0.000 | 0.000 | 0 | 0 |
| `wonder_events` | 26 | 1.418 | 0.000 | 0.000 | 0 | 0 |
| `space_race_discovery_events` | 20 | 1.392 | 0.000 | 0.000 | 0 | 0 |
| `international_relations_events` | 18 | 1.264 | 0.000 | 0.000 | 0 | 0 |
| `te_orbital_debris` | 2 | 1.200 | 0.000 | 0.000 | 0 | 13 |
| `irredentism` | 14 | 0.865 | 0.000 | 0.500 | 0 | 0 |
| `amendment_petition_events` | 28 | 0.734 | 0.000 | 0.000 | 0 | 0 |
| `extra_law_events` | 90 | 0.634 | 0.000 | 1.377 | 0 | 0 |
| `banking_cycle_events` | 83 | 0.618 | 0.000 | 0.000 | 0 | 0 |
| `inheritance_events` | 13 | 0.606 | 0.000 | 0.039 | 0 | 0 |
| `society_technology_events` | 37 | 0.553 | 0.000 | 0.100 | 0 | 0 |
| `environmentalism_events` | 24 | 0.508 | 0.000 | 0.000 | 12 | 0 |
| `social_tensions_events` | 18 | 0.490 | 0.000 | 0.000 | 0 | 0 |
| `movement_events_te` | 32 | 0.434 | 0.821 | 0.000 | 0 | 0 |
| `space_race_events` | 123 | 0.413 | 96.000 | 0.000 | 30 | 0 |
| `treaty_article_events` | 12 | 0.395 | 0.000 | 0.000 | 0 | 0 |
| `repeatable_events` | 10 | 0.384 | 0.000 | 0.000 | 0 | 6 |
| `cultural_hegemony` | 20 | 0.326 | 0.000 | 0.401 | 0 | 0 |
| `drugs_shortage` | 1 | 0.261 | 0.000 | 0.000 | 0 | 0 |
| `nuclear_weapon_events` | 34 | 0.133 | 0.000 | 0.000 | 9 | 0 |
| `te_demog_wave` | 11 | 0.100 | 0.000 | 0.000 | 11 | 0 |
| `religious_revival_events` | 7 | 0.081 | 0.000 | 0.000 | 0 | 7 |
| `un_events` | 38 | 0.047 | 0.000 | 0.000 | 36 | 0 |
| `te_judiciary_events` | 14 | 0.018 | 0.000 | 0.029 | 3 | 0 |
| `banking_debt_events` | 4 | 0.001 | 0.000 | 0.000 | 2 | 0 |
| `world_war_events` | 17 | 0.000 | 1.394 | 0.000 | 0 | 4 |
| `heir_education_events` | 4 | 0.000 | 0.720 | 0.000 | 0 | 0 |
| `augmentation_events` | 7 | 0.000 | 0.531 | 0.000 | 0 | 11 |
| `mental_health_events` | 7 | 0.000 | 0.531 | 0.000 | 0 | 10 |
| `post_scarcity_events` | 6 | 0.000 | 0.451 | 0.000 | 0 | 12 |
| `surveillance_events` | 7 | 0.000 | 0.176 | 0.000 | 0 | 9 |
| `morphological_freedom_events` | 9 | 0.000 | 0.058 | 0.000 | 0 | 12 |
| `ministry_law_events` | 59 | 0.000 | 0.000 | 0.949 | 0 | 0 |
| `modern_election_events` | 35 | 0.000 | 0.000 | 0.297 | 0 | 5 |
| `te_fptp_events` | 2 | 0.000 | 0.000 | 0.010 | 0 | 0 |
| `monument_trophy_events` | 1 | 0.000 | 0.000 | 0.000 | 1 | 0 |

## Vanilla: namespaces, generic country, last era

"Always-on" as in the tables above. "In episodes" is the further rate while every journal entry that concludes is running at once, which never happens: it ranks, it does not add up. "From era" is the first era any of the namespace's clocked events can fire.

| Namespace | Visible events | Always-on random / yr | In episodes, random / yr | State-driven cap / yr | Uncapped | From era |
|---|---:|---:|---:|---:|---:|---:|
| `nemo_events` | 4 | 4.500 | 0.000 | 0.000 | 0 | 0 |
| `ip4_coup` | 5 | 2.420 | 0.000 | 0.000 | 0 | 0 |
| `garibaldi_events` | 4 | 0.706 | 0.000 | 0.000 | 0 | 0 |
| `spooky_halloween_events` | 6 | 0.480 | 0.000 | 0.000 | 0 | 0 |
| `oscar_wilde_events` | 1 | 0.406 | 0.000 | 0.000 | 0 | 5 |
| `government_petition_events` | 1 | 0.300 | 0.000 | 0.000 | 0 | 0 |
| `nomenklatura` | 6 | 0.288 | 0.000 | 0.003 | 0 | 0 |
| `lobby_events` | 50 | 0.218 | 0.000 | 0.000 | 0 | 0 |
| `movement_events` | 15 | 0.192 | 0.000 | 0.000 | 0 | 0 |
| `fund_lobbies_events` | 5 | 0.097 | 0.000 | 0.000 | 0 | 0 |
| `lobby_proposal` | 4 | 0.093 | 0.000 | 0.000 | 0 | 0 |
| `exiles_events` | 11 | 0.082 | 0.000 | 0.000 | 0 | 0 |
| `slavery_law_events` | 7 | 0.067 | 0.000 | 0.043 | 0 | 0 |
| `famine_political` | 5 | 0.064 | 0.000 | 0.000 | 0 | 0 |
| `exiles_more_events` | 10 | 0.064 | 0.000 | 0.005 | 0 | 0 |
| `oil_rush` | 5 | 0.061 | 0.000 | 0.000 | 0 | 0 |
| `decree_events` | 16 | 0.056 | 0.000 | 0.000 | 0 | 0 |
| `production_tech_events` | 13 | 0.043 | 0.000 | 0.000 | 0 | 0 |
| `siberia` | 2 | 0.042 | 0.000 | 0.000 | 0 | 0 |
| `famine_events` | 2 | 0.039 | 0.000 | 0.000 | 0 | 0 |
| `anarchism_events` | 7 | 0.038 | 0.000 | 0.099 | 0 | 3 |
| `strike` | 9 | 0.033 | 0.461 | 0.000 | 0 | 0 |
| `neighbor_events` | 7 | 0.027 | 0.000 | 0.000 | 0 | 0 |
| `psychology_events` | 6 | 0.023 | 0.000 | 0.000 | 0 | 2 |
| `character_events` | 5 | 0.022 | 0.000 | 0.000 | 0 | 0 |
| `prostitution` | 4 | 0.020 | 0.000 | 0.000 | 0 | 0 |
| `trade_route_events` | 5 | 0.019 | 0.000 | 0.000 | 0 | 0 |
| `trench_warfare` | 1 | 0.018 | 0.000 | 0.000 | 0 | 0 |
| `ig_leaders` | 7 | 0.017 | 0.000 | 0.007 | 0 | 0 |
| `technology_events` | 6 | 0.017 | 0.000 | 0.000 | 0 | 2 |
| `naval_tech_events` | 5 | 0.017 | 0.000 | 0.000 | 0 | 4 |
| `pm_events` | 5 | 0.015 | 0.019 | 0.000 | 0 | 0 |
| `discrimination_events` | 4 | 0.015 | 0.000 | 0.000 | 0 | 0 |
| `industrial_accident_events` | 6 | 0.014 | 0.000 | 0.000 | 0 | 0 |
| `law_events` | 3 | 0.014 | 0.000 | 0.006 | 0 | 0 |
| `military_tech_events` | 4 | 0.013 | 0.000 | 0.000 | 0 | 0 |
| `regency` | 3 | 0.013 | 0.000 | 2.799 | 0 | 0 |
| `cultural_homeland_events` | 6 | 0.013 | 0.000 | 0.000 | 0 | 0 |
| `commander_events` | 5 | 0.012 | 0.000 | 0.000 | 0 | 0 |
| `goldrush` | 5 | 0.011 | 0.000 | 0.000 | 0 | 0 |
| `obligation_events` | 6 | 0.011 | 0.000 | 0.000 | 0 | 0 |
| `national_awakening` | 7 | 0.010 | 0.378 | 0.000 | 0 | 0 |
| `plague` | 7 | 0.010 | 11.726 | 0.000 | 0 | 0 |
| `india_events` | 18 | 0.010 | 0.000 | 0.099 | 0 | 0 |
| `society_tech_events` | 4 | 0.010 | 0.000 | 0.000 | 0 | 0 |

## Journal entries that conclude, by what their own pulses fire while they run

Generic country; only events the pulse fires directly, each capped by its own cooldown.

| Journal entry | Side | Pulses | Popups / yr while active |
|---|---|---|---:|
| `je_springtime_of_the_peoples` | vanilla | weekly/monthly | 104.92 |
| `je_fascism_1` | vanilla | weekly/monthly | 52.17 |
| `je_iberia` | vanilla | weekly | 52.00 |
| `je_state_collapse` | mod | weekly | 52.00 |
| `je_pedro_brazil` | vanilla | monthly | 49.27 |
| `je_space_race_solar_colonization` | mod | monthly | 46.36 |
| `je_civil_rights` | mod | monthly | 33.27 |
| `je_rlit_crossroads` | vanilla | monthly | 18.00 |
| `je_world_war` | mod | monthly | 13.33 |
| `je_russia_provisional_government` | vanilla | monthly | 12.00 |
| `je_space_race_suborbital` | mod | monthly | 12.00 |
| `je_space_race_orbital` | mod | monthly | 12.00 |
| `je_space_race_moon_landing` | mod | monthly | 12.00 |
| `je_space_race_probe` | mod | monthly | 12.00 |
| `je_space_race_mars_landing` | mod | monthly | 12.00 |
| `je_space_race_interstellar_probe` | mod | monthly | 12.00 |
| `je_congo_expedition` | vanilla | monthly | 10.21 |
| `je_niger_river_expedition` | vanilla | monthly | 8.90 |
| `je_west_america_expedition` | vanilla | monthly | 8.88 |
| `je_antarctica` | vanilla | monthly | 8.43 |
| `je_central_africa_expedition` | vanilla | monthly | 8.33 |
| `je_spanish_flu` | vanilla | monthly | 7.91 |
| `je_tibet_expedition` | vanilla | monthly | 3.96 |
| `je_meiji_restoration` | vanilla | monthly | 3.77 |
| `je_shinbutsu_bunri` | vanilla | monthly | 2.77 |
| `je_elevate_buddhism` | vanilla | monthly | 2.77 |
| `je_fascism_2` | vanilla | monthly | 2.45 |
| `je_ukraine_cultural_renaissance` | vanilla | monthly | 2.40 |
| `je_bolsheviks` | vanilla | monthly | 2.00 |
| `je_corn_laws` | vanilla | monthly | 1.87 |
| `je_ip4_coup` | vanilla | weekly/monthly | 1.81 |
| `je_the_two_spains` | vanilla | monthly | 1.20 |
| `je_donghak_movement` | vanilla | monthly | 1.09 |
| `je_silkworm_diseases` | vanilla | monthly | 1.00 |
| `je_coffee_with_milk` | vanilla | monthly | 1.00 |
| `je_scotland_yard` | vanilla | monthly | 0.97 |
| `je_populist_unrest` | vanilla | monthly | 0.97 |
| `je_the_red_scare` | vanilla | monthly | 0.96 |
| `je_new_republic` | vanilla | monthly | 0.91 |
| `je_suffragists` | vanilla | monthly | 0.78 |
| `je_nihilist_movement` | vanilla | monthly | 0.75 |
| `je_heir_education` | mod | monthly | 0.72 |
| `je_tenpo_crisis` | vanilla | monthly | 0.72 |
| `je_prohibition` | vanilla | monthly | 0.69 |
| `je_free_state` | vanilla | monthly | 0.67 |

## Shared cooldown variables found

| Variable | Cooldown (years) |
|---|---:|
| `anarchist_terror_var` | 5.00 |
| `armed_forces_petition_var` | 5.00 |
| `article_sol_variable` | 5.00 |
| `bad_article_cooldown_modifier` | 2.50 |
| `banking_event_cooldown` | 1.50 |
| `bison_hunting_var` | 2.50 |
| `blackshirts_var` | 2.50 |
| `bread_riots_variable` | 5.00 |
| `bribery_scandal` | 50.00 |
| `british_dictate_cooldown` | 10.00 |
| `cable_street_var` | 2.50 |
| `church_sol_variable` | 5.00 |
| `circassian_expulsion_stall` | 0.25 |
| `coalition_coupons_cooldown` | 10.00 |
| `command_economy_law_debate_timer` | 2.00 |
| `command_economy_law_stall_timer` | 2.00 |
| `congo_free_state_cooldown` | 2.50 |
| `conscientious_objection` | 5.00 |
| `council_elections_var` | 2.50 |
| `coup_event_active` | 0.25 |
| `decol_iw_crisis_cooldown` | 1.00 |
| `delayed_expedition_events` | 0.25 |
| `devout_petition_var` | 5.00 |
| `dismissed_ig_suppresion_var` | 5.00 |
| `election_event_cooldown` | 0.25 |
| `exhibition_controversy_var` | 2.50 |
| `gm_adopt_orphans_relay_queued` | 0.01 |
| `gm_ceremony_pending` | 0.08 |
| `gm_mon_orders_relay_queued` | 0.01 |
| `gp_accepted_nationalization` | 10.00 |
| `gp_colonial_policy_cooldown` | 3.00 |
| `industrialists_favouring_var` | 5.00 |
| `industrialists_petition_var` | 5.00 |
| `intelligentsia_disapprove_religious_schools` | 5.00 |
| `intelligentsia_petition_var` | 5.00 |
| `international_socialism_var` | 2.50 |
| `japan_port_incident` | 4.00 |
| `landowners_petition_var` | 5.00 |
| `law_debate_timer` | 2.00 |
| `law_stall_timer` | 2.00 |
| `legislative_failures_event` | 0.27 |
| `mineowners_request` | 5.00 |
| `monarchist_law_stall_timer` | 2.00 |
| `monarchy_law_debate_timer` | 2.00 |
| `nationalization_cooldown_var` | 20.00 |
| `nd_custody_arrival_pending` | 0.08 |
| `nd_doctrine` | 0.08 |
| `nd_exchange_offer_sent` | 0.02 |
| `nd_loose_demand_from` | 0.16 |
| `nd_razed_today` | 0.00 |
| `nuclear_proliferation_alert_sent` | 0.02 |
| `nursing_cooldown` | 0.50 |
| `ongoing_government_conflicts` | 152.08 |
| `petite_petition_var` | 5.00 |
| `pillaged_tibet` | 2.50 |
| `plague_antimask_timer` | 1.00 |
| `plague_poverty_timer` | 1.00 |
| `plague_war_timer` | 1.00 |
| `playwright_var` | 5.00 |
| `police_cooldown` | 2.00 |
| `red_scare_var` | 2.50 |
| `religious_serfs_timer` | 5.00 |
| `revolution_event_cooldown` | 0.08 |
| `rre_recent_cooldown` | 5.00 |
| `rs_event_cooldown` | 1.48 |
| `ruler_statue_cooldown` | 20.00 |
| `rural_petition_var` | 5.00 |
| `scandal_event_chain_variable` | 2.50 |
| `secret_societies_timer` | 5.00 |
| `slave_law_debate_timer` | 2.00 |
| `slave_law_stall_timer` | 2.00 |
| `slavery_event_cooldown` | 5.00 |
| `spanish_regionalism_cooldown_var` | 5.00 |
| `sr_battle_notice_pending` | 0.02 |
| `sr_discovery_cooldown` | 0.49 |
| `sr_site_heir_notice_queued` | 0.08 |
| `stairs_sol_variable` | 5.00 |
| `subsistence_farms_var` | 50.00 |
| `suffrage_cooldown` | 2.50 |
| `suspected_conversions` | 3.00 |
| `tanzimat_cooldown` | 2.50 |
| `te_dr_leak_recent` | 2.00 |
| `te_ea_cr_condemned` | 0.25 |
| `te_ea_ir_arms_declined` | 1.00 |
| `te_ea_ir_meddling_declined` | 1.00 |
| `te_ea_ir_militants_declined` | 2.00 |
| `te_ea_ir_propaganda_declined` | 1.00 |
| `te_ea_ir_spy_declined` | 1.00 |
| `te_jud_case_filed` | 0.74 |
| `te_mf_event_recent` | 2.00 |
| `te_mon_mandate_asked` | 0.33 |
| `te_pa_ch_asked` | 0.08 |
| `te_pa_osa_ai_done` | 0.08 |
| `te_peg_resume_asked` | 0.33 |
| `the_gamble_var` | 5.00 |
| `trade_unions_petititon_var` | 5.00 |
| `trail_of_tears_stall` | 1.00 |
| `transantarctic_mountains_var` | 2.50 |
| `triangle_shirtwaist_factory_fire` | 4.25 |
| `un_icc_indicted_cd` | 10.00 |
| `un_sov_leave_demand_cd` | 10.00 |

## Assumptions and what this leaves out

- Campaign length for `fire_only_once` events: 300 years.
- Law checkpoints: a country always enacting a law reaches one every 100 days, split evenly over success, advance, debate and stall (`ASSUMED_RATES`).
- A `random_list` weight counts every conditional `add`; an option of an event is one of equally likely choices; an iterator counts once.
- `random` chances the script computes, taken as certain: 259.
- Conditions on game state are taken as true. An event behind `if = { limit = { <state> } }` and a 10% roll is rated at 10% a pulse however rarely the state holds.
- Loops between events (an option that reopens its event, a chain that returns to its start) are walked once: 69 edges that close one are dropped.
- Reactive and player-started events have no rate here.
