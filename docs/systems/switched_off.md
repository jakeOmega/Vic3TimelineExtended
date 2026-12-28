# What is switched off

Every part of the mod that is built and in `main` but that a default game doesn't run, so that none is forgotten. **To decide what to switch on next, read the first table.** `test_switched_off_inventory.py` holds the tables to the script both ways: it fails on a switch or a game rule that is off and missing here, and on a row whose switch has gone on.

- **Merging a system switched off:** add its row to the first table in the same PR.
- **Switching one on:** take its row out in the same PR. If it becomes a rule that players may turn off, it needs no row.
- **Before a release:** go through the first table and ask of each row whether it ships on this time (`docs/guides/release_checklist.md` § 1).

A proposal still in an open pull request isn't here. It gets its row when it merges.

## Waiting to be switched on

Whole systems, built and merged, that no person has played yet. Each needs its play-test and the owner's word. The system's doc says how it works and what else its switch needs.

- **The last seven rows** were on in `main` for a day and went off again for the next release, because there was no time to play-test them enough before it (owner, 2026-12-25). One commit, "Seven features off for the next release", took them out: `git show` on it has the player guide text, the README and Workshop lines and the English texts to put back, with their translations. The boxes, Help topics and maps come back by themselves with the switch.
- **Test games so far.** Observed games from January 1946, partly staged by a test script, none of which crashed (2026-12-25). Six systems (#3068 to #3071, #3075, #3076) ran in four of them, three to January 1956. Five more (Occupation, self-government, loans and aid, coups and recognition, superpower rivalry) ran in the last one. Not seen yet: an armistice that the AI offers by itself or an ally is asked about, a foreign owner's ultimatum running its course, and a Regime Change that leads to an occupation. The fixes merged since the last of these games haven't been in one. The strategic air war hasn't been in a game. The play-test lists collect what each game showed.
- **Translation.** Everything here but the strategic air war is translated into the six languages (#3088, #3122), though no native speaker has read it. Before a switch goes on, translate what has changed since: `python3 scripts/i18n/translate_loc.py --language <language> status` counts it.
- **Audits.** For a system behind `always = no`, run them on a scratch copy with the switch on, since the text audits skip what stands behind it.
- **The 1946 start** is a companion mod, still in an open pull request (#2961). It has scripts of its own for some of what these systems do, and most of these docs say what has to change there when the system goes on.

| System | What it adds | Switch | Merged | Left before it goes on |
|---|---|---|---|---|
| [Rebellions](mod_systems/rebellions.md) | An angry political movement too weak for a civil war takes to the hills and holds ground; four ways to answer it. [Garrisons](mod_systems/garrisons.md) for land that rebelled or was taken in a war | `te_reb_on` | 2026-12-25, #3071 | [Play-test](../testing/rebellions-playtest.md); player guide text (drafted in [the design](../superpowers/specs/2026-12-25-rebellions-design.md), § 15); its concepts back into the encyclopedia |
| [Cease-fire lines](mod_systems/cease_fire_lines.md) | A war can end in an armistice along the front, leaving a divided country or a tense line | `te_cease_fire_on` | 2026-12-25, #3068 | [Play-test](../testing/cease-fire-playtest.md), with International Organizations on for one check; player guide text; an icon for the journal entry |
| [One-party leadership](mod_systems/one_party_leadership.md) | Who really rules a Single-Party State: backing in the party, army and police, rivals, plots and purges | `te_ops_on` | 2026-12-25, #3076 | [Play-test](../testing/one-party-playtest.md); player guide text (drafted in its doc); its concepts back into the encyclopedia |
| [Price controls and rationing](mod_systems/price_controls.md) | Hold prices down by law, and pay later as the pent-up inflation comes out | `te_prc_on` | 2026-12-25, #3070 | [Play-test](../testing/price-controls-playtest.md); player guide text (drafted in its doc); existing texts to reword (listed in its doc); its concepts back into the encyclopedia |
| [Occupation](mod_systems/occupation.md) | After a Regime Change, the winner can occupy the loser and shape what it becomes | `te_occ_on` | 2026-12-25, #3104 | [Play-test](../testing/occupation-playtest.md); player guide text; Renunciation of War's refusals to reword; icons for two journal entries |
| [The road to self-government](mod_systems/decolonization.md) | A colony can be promised independence on a set date, and governs itself in the last years before it | `te_sg_on` | 2026-12-25, #3109 | [Play-test](../testing/self-government-playtest.md); player guide text (drafted in the play-test list) |
| [Loans and aid between governments](mod_systems/loans_and_aid.md) | One government lends another money, repaid over twenty years with interest, or pays for new industry abroad, one country at a time or through an aid program | `te_ln_on` | 2026-12-25, #3113 | [Play-test](../testing/loans-and-aid-playtest.md); player guide text; an icon for the journal entry |
| [Coups and recognition](mod_systems/coups_recognition.md) | The army can start a coup for reasons of its own, and other countries can refuse a government that came by force | `te_coup_on` | 2026-12-25, #3102 | [Play-test](../testing/coups-recognition-playtest.md); a line out of a concept if Rebellions or Cease-fire lines stays off; player guide text; icons for its two diplomatic actions; its concepts back into the encyclopedia |
| [Superpower rivalry](mod_systems/superpower_rivalry.md) | Strain between the two strongest hostile bloc leaders, summits that lower it, and Non-Alignment for countries outside the blocs | `te_spr_on` | 2026-12-25, #3110 | [Play-test](../testing/superpower-rivalry-playtest.md); player guide text; its concepts back into the encyclopedia; an icon for the journal entry |
| [Nationalization of foreign property](mod_systems/nationalization.md) | Give a foreign owner notice, hear its answer, take its property at a price, and face its claim, boycott or ultimatum | `te_nationalization_rule` | 2026-12-25, #3075 | [Play-test](../testing/nationalization-playtest.md); then change the rule's default. Players can already turn it on, and the guide covers it |
| [International organizations](mod_systems/organizations.md) | Standing bodies for defense, trade or consultation beside the power blocs, with votes on members and targets | `te_organizations_rule` | 2026-12-25, #3069 | [Play-test](../testing/organizations-playtest.md); then change the rule's default. Players can already turn it on, and the guide covers it |
| [Strategic air war](mod_systems/air_war.md) | Form air wings at Air Bases and send them against an enemy's industry, railways or cities, or keep them for home defense | `te_air_war_rule` | 2026-12-25, #3116; redesigned 2026-12-28 | [Play-test](../testing/air-war-playtest.md); player guide text; icons for the journal entry and the Air Base; its concepts back into the encyclopedia; then change the rule's default |
| [Legislature](mod_systems/legislature.md) | An elected chamber with seats that help or hinder a bill, and whips, deals and confidence votes to work it | `te_leg_on` | 2026-12-24, #3002 | The owner's play-test ([list](../testing/legislature-playtest.md)); its concept back into the encyclopedia |
| [Landmark cases, wave 2](mod_systems/judiciary.md) | Seventeen cases the court decides, with a section on the National Politics tab. The older landmark cases (1.2.0) stay on | `te_jud_landmark_docket_on` | 2026-12-24, #3006, #3098 | The owner's play-test ([list](../testing/judiciary-playtest.md)) |
| [Political violence](mod_systems/counterterrorism.md) | Attacks by small cells, Threat, Public Fear and Resentment, and four security doctrines | `te_ct_on` | 2026-12-24, #2998 | The owner's play-test ([list](../testing/counterterrorism-playtest.md)); its game rule back (its doc says how); its concepts back into the encyclopedia |
| [Frontier AI Race](mod_systems/frontier_ai.md) | AI capability against control, up to a superintelligence and the crisis of losing one | `te_fai_on` | 2026-12-24, #3012 | The owner's play-test ([list](../testing/frontier-ai-playtest.md)); its game rule back (its doc says how); its concepts back into the encyclopedia |
| [Proxy warfare](mod_systems/proxy_war.md) | Send Arms to a country in someone else's war, arms for rebels (needs Rebellions on too), and Resistance in occupied land | `te_proxy_war_on` | 2026-12-24, #3000 | The owner's play-test ([list](../testing/proxy-war-playtest.md)) |
| [Geoengineering politics](mod_systems/global_warming.md) | A temperature to hold under Aerosol Injection, who objects, and two treaty articles. Plain Aerosol Injection stays on | `te_geoengineering_politics_on` | 2026-12-24, #3007, #3014, #3016 | The owner's play-test ([list](../testing/geoengineering-playtest.md)) |
| [Solar expansion](mod_systems/space_race.md) | Colony economies, five more sites and surface maps | `te_solar_expansion_on` | 2026-12-24, #3008, #3015, #3020 | The owner's play-test ([list](../testing/solar-colonies-playtest.md)); the texts that count and name the sites, back to forty-five |

The systems behind a `te_..._on` trigger are hidden from players altogether. A trigger goes on by setting it to `always = yes` in `common/scripted_triggers/`, a rule by changing its `default` in `common/game_rules/extra_game_rules.txt`.

## Game rules that start off

Older systems that players can turn on in the game rules menu. They are released and in the player guide, so nothing here is hidden. The owner means World War, Heir Education, aptitude traits and custom religion to stay off for now: good enough to offer, not to run in every game (2026-12-25).

| System | What it adds | Switch | Why it is off |
|---|---|---|---|
| World War | Ideological tension between great powers building to a world war and its aftermath | `world_war_rule` | Still a little undercooked (owner, 2026-12-25) |
| [Legislated tax code](mod_systems/tax_code.md) | Tax rates set by bills that interest groups must back, or (Light) set directly within the law's range | `te_tax_code_rule` | Experimental. Customs and treaty links, more kinds of promise and the carbon levy are unbuilt ([plans index](../superpowers/README.md)) |
| [Heir Education](mod_systems/heir_education.md) | Educating the heir, and aptitude traits for rulers and heirs | `heir_education_rule` | Still a little undercooked (owner, 2026-12-25) |
| Universal aptitude traits | Aptitude traits for every adult character | `universal_aptitude_traits_rule` | Still a little undercooked (owner, 2026-12-25) |
| Custom religion | Founding a religion of your own, rebuilt 2026-12-22 (#2896, #2919, #2921) | `custom_religions_allowed_rule` | Too "gamey" to be on for now (owner, 2026-12-25). The rebuilt version is unplayed ([play-test](../testing/custom-religion-playtest.md)) |
| [Small-economy construction](mod_systems/construction.md) | Cheaper construction for small economies, at three strengths | `te_small_economy_construction_rule` | New in 2026-11 and not play-tested (the rule's own comment) |

Four rules run but have a further setting that isn't the default: Early Unlock for the United Nations, Cultural Hegemony and Covert Warfare ([play-test](../testing/early-unlock-rules-playtest.md)), and Hybrid Cultures under Assimilation Across Heritages.

## Options a player turns on in a panel

Off in every new game on purpose, since each hands a decision to the game or narrows one. The list is by hand; no test covers it.

- **Let the doctrine answer petitions**, in Private Actors' Posture Doctrine window (`te_pa_doc_pt`, #2809).
- **Build only on local claims**, in the Seabed tab (`te_seabed_local_only`).
- **Strategic Reserve policies**, good by good ([strategic_reserve_system.md](strategic_reserve_system.md)).

## Probes and test switches

For measuring, never for players. They stay off in a release.

| Probe | What it does | Switch |
|---|---|---|
| Movements long run | Logs every movement formed, disbanded and in a civil war ([movements-probe.md](../testing/movements-probe.md)) | `te_mv_probe_on` |
| Private Actors movement host | Makes nearly every movement type an actor, for a soak | `te_pa_ma_debug_on` |
| Private Actors container host | Gives every country one debug actor, for a soak | `te_pa_ca_debug_on` |

## Hooks for another start date

Always no in this mod, and not candidates for switching on. A companion mod with another start date answers them by replacing `te_start_date_triggers.txt`.

| Hook | What a yes does | Switch |
|---|---|---|
| A subject with a settlement to come | The AI's monthly review doesn't free it before the event that decides its future | `te_awaits_scripted_settlement` |
| Land whose war of independence events tell | The general rules start no second rising there | `te_state_awaits_scripted_settlement` |
| A start that has international organizations | They run whatever the game rule says | `te_start_runs_organizations` |

## Retired, kept so that saves load

Not candidates for switching on.

- `decolonize_diplo_action`: an early Decolonize action with no effect; never selectable.
- Eleven generic company flagships with `potential = { always = no }` in `company_buildings.txt` ([vanilla_company_buildings_reference.md](../vanilla/vanilla_company_buildings_reference.md)).
- The Migration Controls institution (2026-12-22; the migration laws do its work).
- The base game's Sacred Civics principles, replaced by the mod's own.

The Capture Standard laws and the tax code's carrier law are also hidden from the law list, but they are in use: a panel sets them.
