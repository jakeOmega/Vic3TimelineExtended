# Event rate report

Static estimate of event popups per country per year, vanilla beside the mod, from `scripts/analysis/event_rate_report.py`. The script's docstring gives the model. These are what script allows when its conditions hold, not measurements: read the columns against each other, not as counts a game will show.

Run of 2026-12-18 against vanilla 1.15.3 (`.venv/bin/python scripts/analysis/event_rate_report.py --vanilla <game>/game --top 45`). A snapshot: rerun the script for the current tree. The mod's uncapped events are read one by one in `event_rate_uncapped_triage.md`.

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
| 2 | 1836 | 9.55 | 135.31 | 93% | 13.67 | 96.87 | 12 / 188 |
| 3 | 1862 | 9.61 | 135.34 | 93% | 13.87 | 96.87 | 13 / 190 |
| 4 | 1887 | 9.64 | 135.44 | 93% | 13.88 | 96.88 | 13 / 190 |
| 5 | 1911 | 9.67 | 135.44 | 93% | 13.88 | 96.90 | 13 / 191 |
| 6 | 1919 | 9.67 | 140.87 | 94% | 13.88 | 97.48 | 13 / 202 |
| 7 | 1946 | 9.67 | 141.46 | 94% | 13.88 | 97.55 | 13 / 206 |
| 8 | 1968 | 9.67 | 141.59 | 94% | 13.88 | 97.56 | 13 / 207 |
| 9 | 1988 | 9.67 | 142.18 | 94% | 13.88 | 97.68 | 13 / 207 |
| 10 | 2013 | 9.67 | 142.25 | 94% | 13.88 | 97.75 | 13 / 207 |
| 11 | 2040 | 9.67 | 142.44 | 94% | 13.88 | 97.77 | 13 / 207 |
| 12 | 2070 | 9.67 | 142.53 | 94% | 13.88 | 97.77 | 13 / 207 |
| 13 | 2100 | 9.67 | 143.79 | 94% | 13.88 | 97.77 | 13 / 208 |

## Always-on load, every gate open

The flavor conditions pass too. No one country sees all of it; a major with its own content sits between this table and the one above. Popups per country-year from the pulses and from journal entries that never conclude, once each era's technology gates are open.

| Era | From about | Vanilla random | Mod random | Mod share | Vanilla state-driven cap | Mod state-driven cap | Uncapped state-driven events (vanilla / mod) |
|---|---|---:|---:|---:|---:|---:|---:|
| 2 | 1836 | 10.67 | 135.31 | 93% | 15.09 | 96.89 | 15 / 189 |
| 3 | 1862 | 10.78 | 135.33 | 93% | 15.42 | 96.89 | 16 / 191 |
| 4 | 1887 | 10.88 | 135.44 | 93% | 15.48 | 96.90 | 18 / 191 |
| 5 | 1911 | 10.91 | 135.44 | 93% | 15.48 | 96.92 | 18 / 192 |
| 6 | 1919 | 10.92 | 140.87 | 93% | 15.48 | 97.50 | 18 / 203 |
| 7 | 1946 | 10.92 | 141.46 | 93% | 15.48 | 97.57 | 18 / 207 |
| 8 | 1968 | 10.92 | 141.59 | 93% | 15.48 | 97.58 | 18 / 208 |
| 9 | 1988 | 10.92 | 142.18 | 93% | 15.48 | 97.70 | 18 / 208 |
| 10 | 2013 | 10.92 | 142.24 | 93% | 15.48 | 97.76 | 18 / 208 |
| 11 | 2040 | 10.92 | 142.44 | 93% | 15.48 | 97.78 | 18 / 208 |
| 12 | 2070 | 10.92 | 142.53 | 93% | 15.48 | 97.78 | 18 / 208 |
| 13 | 2100 | 10.92 | 143.79 | 93% | 15.48 | 97.78 | 18 / 209 |

"Random" is the rate of events with a written chance on their route. "State-driven cap" is the most their cooldowns allow events with no chance on their route: a bound, not an expectation. "Uncapped" events have neither a chance nor a cooldown the script shows: they fire whenever their trigger is true, and are counted, not rated.

## Mod: namespaces, generic country, last era

"Always-on" as in the tables above. "In episodes" is the further rate while every journal entry that concludes is running at once, which never happens: it ranks, it does not add up. "From era" is the first era any of the namespace's clocked events can fire.

| Namespace | Visible events | Always-on random / yr | In episodes, random / yr | State-driven cap / yr | Uncapped | From era |
|---|---:|---:|---:|---:|---:|---:|
| `monument_events` | 20 | 63.082 | 0.000 | 9.504 | 7 | 0 |
| `covert_warfare` | 3 | 24.000 | 0.000 | 0.000 | 3 | 0 |
| `nuclear_loose` | 8 | 13.122 | 0.000 | 0.000 | 0 | 0 |
| `arch_events` | 2 | 12.000 | 0.000 | 0.000 | 2 | 0 |
| `nuclear_crisis` | 13 | 4.456 | 0.000 | 0.003 | 12 | 0 |
| `minor_events_timelineextended` | 6 | 3.470 | 0.000 | 0.000 | 2 | 0 |
| `te_pa_org` | 11 | 3.426 | 0.000 | 0.000 | 7 | 0 |
| `decolonization_events` | 55 | 2.806 | 0.000 | 0.972 | 6 | 0 |
| `nuclear_incident` | 16 | 2.520 | 0.000 | 0.000 | 1 | 0 |
| `te_pb_summit` | 2 | 2.024 | 0.000 | 0.000 | 0 | 0 |
| `space_race_discovery_events` | 20 | 1.392 | 0.000 | 0.000 | 0 | 0 |
| `wonder_events` | 26 | 1.389 | 0.000 | 0.000 | 0 | 0 |
| `international_relations_events` | 18 | 1.264 | 0.000 | 0.000 | 0 | 0 |
| `te_orbital_debris` | 2 | 1.200 | 0.000 | 0.000 | 0 | 13 |
| `irredentism` | 14 | 0.865 | 0.000 | 0.500 | 0 | 0 |
| `amendment_petition_events` | 28 | 0.734 | 0.000 | 0.000 | 0 | 0 |
| `extra_law_events` | 90 | 0.634 | 0.000 | 1.377 | 0 | 0 |
| `banking_cycle_events` | 83 | 0.618 | 0.000 | 0.000 | 0 | 0 |
| `environmentalism_events` | 24 | 0.508 | 0.000 | 0.037 | 1 | 0 |
| `social_tensions_events` | 18 | 0.490 | 0.000 | 0.000 | 0 | 0 |
| `society_technology_events` | 37 | 0.454 | 0.000 | 0.000 | 0 | 0 |
| `movement_events_te` | 32 | 0.434 | 0.821 | 0.000 | 0 | 0 |
| `resettlement` | 10 | 0.432 | 0.000 | 0.000 | 2 | 0 |
| `space_race_events` | 123 | 0.413 | 96.000 | 77.571 | 15 | 0 |
| `treaty_article_events` | 12 | 0.395 | 0.000 | 0.000 | 0 | 0 |
| `repeatable_events` | 10 | 0.384 | 0.000 | 0.000 | 0 | 6 |
| `cultural_hegemony` | 20 | 0.326 | 0.000 | 0.337 | 0 | 0 |
| `inheritance_events` | 13 | 0.311 | 0.000 | 0.039 | 0 | 0 |
| `drugs_shortage` | 1 | 0.261 | 0.000 | 0.000 | 0 | 0 |
| `nuclear_weapon_events` | 34 | 0.133 | 0.000 | 0.003 | 7 | 0 |
| `te_demog_wave` | 11 | 0.100 | 0.000 | 0.000 | 11 | 0 |
| `religious_revival_events` | 7 | 0.081 | 0.000 | 0.000 | 0 | 7 |
| `un_events` | 38 | 0.047 | 0.000 | 0.152 | 34 | 0 |
| `te_judiciary_events` | 14 | 0.018 | 0.000 | 0.029 | 3 | 0 |
| `banking_debt_events` | 4 | 0.001 | 0.000 | 0.000 | 2 | 0 |
| `world_war_events` | 17 | 0.000 | 1.394 | 0.000 | 0 | 4 |
| `augmentation_events` | 7 | 0.000 | 0.531 | 0.000 | 0 | 11 |
| `mental_health_events` | 7 | 0.000 | 0.531 | 0.000 | 0 | 10 |
| `post_scarcity_events` | 6 | 0.000 | 0.451 | 0.000 | 0 | 12 |
| `heir_education_events` | 4 | 0.000 | 0.419 | 0.000 | 0 | 0 |
| `surveillance_events` | 7 | 0.000 | 0.176 | 0.000 | 0 | 9 |
| `morphological_freedom_events` | 9 | 0.000 | 0.058 | 0.000 | 0 | 12 |
| `te_mandate` | 1 | 0.000 | 0.000 | 2.427 | 0 | 0 |
| `te_peg` | 3 | 0.000 | 0.000 | 2.427 | 2 | 0 |
| `te_culture_merge` | 4 | 0.000 | 0.000 | 1.123 | 0 | 0 |

## Vanilla: namespaces, generic country, last era

"Always-on" as in the tables above. "In episodes" is the further rate while every journal entry that concludes is running at once, which never happens: it ranks, it does not add up. "From era" is the first era any of the namespace's clocked events can fire.

| Namespace | Visible events | Always-on random / yr | In episodes, random / yr | State-driven cap / yr | Uncapped | From era |
|---|---:|---:|---:|---:|---:|---:|
| `nemo_events` | 4 | 4.500 | 0.000 | 0.000 | 0 | 0 |
| `ip4_coup` | 5 | 2.420 | 0.000 | 0.000 | 0 | 0 |
| `garibaldi_events` | 4 | 0.373 | 0.000 | 0.000 | 0 | 0 |
| `government_petition_events` | 1 | 0.300 | 0.000 | 0.000 | 0 | 0 |
| `nomenklatura` | 6 | 0.288 | 0.000 | 0.003 | 0 | 0 |
| `lobby_events` | 50 | 0.218 | 0.000 | 0.000 | 0 | 0 |
| `movement_events` | 15 | 0.192 | 0.000 | 0.000 | 0 | 0 |
| `spooky_halloween_events` | 6 | 0.124 | 0.000 | 0.000 | 0 | 0 |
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
| `anarchism_events` | 7 | 0.038 | 0.000 | 0.000 | 0 | 3 |
| `strike` | 9 | 0.033 | 0.461 | 0.000 | 0 | 0 |
| `neighbor_events` | 7 | 0.027 | 0.000 | 0.000 | 0 | 0 |
| `character_events` | 5 | 0.021 | 0.000 | 0.000 | 0 | 0 |
| `prostitution` | 4 | 0.020 | 0.000 | 0.000 | 0 | 0 |
| `trade_route_events` | 5 | 0.019 | 0.000 | 0.000 | 0 | 0 |
| `psychology_events` | 6 | 0.018 | 0.000 | 0.000 | 0 | 2 |
| `trench_warfare` | 1 | 0.018 | 0.000 | 0.000 | 0 | 0 |
| `ig_leaders` | 7 | 0.017 | 0.000 | 0.007 | 0 | 0 |
| `technology_events` | 6 | 0.017 | 0.000 | 0.000 | 0 | 2 |
| `naval_tech_events` | 5 | 0.017 | 0.000 | 0.000 | 0 | 4 |
| `pm_events` | 5 | 0.015 | 0.019 | 0.000 | 0 | 0 |
| `discrimination_events` | 4 | 0.015 | 0.000 | 0.000 | 0 | 0 |
| `law_events` | 3 | 0.014 | 0.000 | 0.006 | 0 | 0 |
| `military_tech_events` | 4 | 0.013 | 0.000 | 0.000 | 0 | 0 |
| `regency` | 3 | 0.013 | 0.000 | 2.799 | 0 | 0 |
| `cultural_homeland_events` | 6 | 0.013 | 0.000 | 0.000 | 0 | 0 |
| `industrial_accident_events` | 6 | 0.013 | 0.000 | 0.000 | 0 | 0 |
| `commander_events` | 5 | 0.012 | 0.000 | 0.000 | 0 | 0 |
| `goldrush` | 5 | 0.011 | 0.000 | 0.000 | 0 | 0 |
| `obligation_events` | 6 | 0.011 | 0.000 | 0.000 | 0 | 0 |
| `india_events` | 18 | 0.010 | 0.000 | 0.099 | 0 | 0 |
| `society_tech_events` | 4 | 0.010 | 0.000 | 0.000 | 0 | 0 |
| `autocracy` | 4 | 0.008 | 0.035 | 0.000 | 0 | 0 |
| `diplomatic_friction` | 4 | 0.008 | 0.000 | 0.000 | 0 | 0 |
| `natural_disaster_events` | 8 | 0.008 | 0.000 | 0.000 | 0 | 0 |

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

A roll behind `NOT = { has_variable = V }` that sets V when it fires. 616 more are flags nothing removes, which hold their events to once a game.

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
| `ch_ldr_lock` | 0.49 |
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
| `heir_education_event_cooldown` | 1.00 |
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
| `nd_loose_demand_from` | 0.16 |
| `nd_razed_today` | 0.00 |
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
| `sr_site_aut_asked_amalthea` | 5.00 |
| `sr_site_aut_asked_arcadia_planitia` | 5.00 |
| `sr_site_aut_asked_ariel` | 5.00 |
| `sr_site_aut_asked_callisto` | 5.00 |
| `sr_site_aut_asked_ceres` | 5.00 |
| `sr_site_aut_asked_daedalus` | 5.00 |
| `sr_site_aut_asked_enceladus` | 5.00 |
| `sr_site_aut_asked_eris` | 5.00 |
| `sr_site_aut_asked_europa` | 5.00 |
| `sr_site_aut_asked_ganymede` | 5.00 |
| `sr_site_aut_asked_haumea` | 5.00 |
| `sr_site_aut_asked_hellas_planitia` | 5.00 |
| `sr_site_aut_asked_himalia` | 5.00 |
| `sr_site_aut_asked_hygiea` | 5.00 |
| `sr_site_aut_asked_iapetus` | 5.00 |
| `sr_site_aut_asked_imbrium` | 5.00 |
| `sr_site_aut_asked_io` | 5.00 |
| `sr_site_aut_asked_makemake` | 5.00 |
| `sr_site_aut_asked_marius_hills` | 5.00 |
| `sr_site_aut_asked_mercury` | 5.00 |
| `sr_site_aut_asked_mimas` | 5.00 |
| `sr_site_aut_asked_miranda` | 5.00 |
| `sr_site_aut_asked_oberon` | 5.00 |
| `sr_site_aut_asked_olympus_mons` | 5.00 |
| `sr_site_aut_asked_pallas` | 5.00 |
| `sr_site_aut_asked_peary` | 5.00 |
| `sr_site_aut_asked_pluto` | 5.00 |
| `sr_site_aut_asked_proteus` | 5.00 |
| `sr_site_aut_asked_psyche` | 5.00 |
| `sr_site_aut_asked_rhea` | 5.00 |
| `sr_site_aut_asked_sedna` | 5.00 |
| `sr_site_aut_asked_shackleton` | 5.00 |
| `sr_site_aut_asked_titan` | 5.00 |
| `sr_site_aut_asked_titania` | 5.00 |
| `sr_site_aut_asked_tranquility` | 5.00 |
| `sr_site_aut_asked_triton` | 5.00 |
| `sr_site_aut_asked_utopia_planitia` | 5.00 |
| `sr_site_aut_asked_valles_marineris` | 5.00 |
| `sr_site_aut_asked_venus` | 5.00 |
| `sr_site_aut_asked_vesta` | 5.00 |
| `sr_site_heir_notice_queued` | 0.08 |
| `sr_site_petition_amalthea` | 1.00 |
| `sr_site_petition_arcadia_planitia` | 1.00 |
| `sr_site_petition_ariel` | 1.00 |
| `sr_site_petition_callisto` | 1.00 |
| `sr_site_petition_ceres` | 1.00 |
| `sr_site_petition_daedalus` | 1.00 |
| `sr_site_petition_enceladus` | 1.00 |
| `sr_site_petition_eris` | 1.00 |
| `sr_site_petition_europa` | 1.00 |
| `sr_site_petition_ganymede` | 1.00 |
| `sr_site_petition_haumea` | 1.00 |
| `sr_site_petition_hellas_planitia` | 1.00 |
| `sr_site_petition_himalia` | 1.00 |
| `sr_site_petition_hygiea` | 1.00 |
| `sr_site_petition_iapetus` | 1.00 |
| `sr_site_petition_imbrium` | 1.00 |
| `sr_site_petition_io` | 1.00 |
| `sr_site_petition_makemake` | 1.00 |
| `sr_site_petition_marius_hills` | 1.00 |
| `sr_site_petition_mercury` | 1.00 |
| `sr_site_petition_mimas` | 1.00 |
| `sr_site_petition_miranda` | 1.00 |
| `sr_site_petition_oberon` | 1.00 |
| `sr_site_petition_olympus_mons` | 1.00 |
| `sr_site_petition_pallas` | 1.00 |
| `sr_site_petition_peary` | 1.00 |
| `sr_site_petition_pluto` | 1.00 |
| `sr_site_petition_proteus` | 1.00 |
| `sr_site_petition_psyche` | 1.00 |
| `sr_site_petition_rhea` | 1.00 |
| `sr_site_petition_sedna` | 1.00 |
| `sr_site_petition_shackleton` | 1.00 |
| `sr_site_petition_titan` | 1.00 |
| `sr_site_petition_titania` | 1.00 |
| `sr_site_petition_tranquility` | 1.00 |
| `sr_site_petition_triton` | 1.00 |
| `sr_site_petition_utopia_planitia` | 1.00 |
| `sr_site_petition_valles_marineris` | 1.00 |
| `sr_site_petition_venus` | 1.00 |
| `sr_site_petition_vesta` | 1.00 |
| `stairs_sol_variable` | 5.00 |
| `subsistence_farms_var` | 50.00 |
| `suffrage_cooldown` | 2.50 |
| `suspected_conversions` | 3.00 |
| `tanzimat_cooldown` | 2.50 |
| `te_cm_census_lock` | 0.90 |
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
