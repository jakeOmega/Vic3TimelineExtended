# Vanilla events in a 1946 start

An inventory with a recommendation for each event of Victoria 3 1.15.3. Nothing has been switched off.

Of vanilla's 2,407 events:

| Recommendation | Events | Meaning |
|---|---|---|
| Already off | 844 | Can't fire in the 1946 start as it stands |
| **Disable** | **116** | Would fire, and belongs to another century |
| Optional | 27 | Dated in tone or unlikely, and harmless |
| Keep | 778 | Generic, or fits 1946 |
| Follows the entry | 575 | Only a journal entry that can still open fires it |
| Follows the decision | 67 | Only a decision, a diplomatic action or a treaty article fires it |

The work to disable all 116: 8 pools to close (which covers 63 of them), 16 flags to set and 19 events to replace. The remaining ones only follow from those.

The Conference of London is on the list: `treaty_of_london_events.1` needs only that the Netherlands exists, so it fires in the first month.

The table of all 2,407 events is [data/vanilla_events.csv](../data/vanilla_events.csv): what fires each, who could get it in January 1946, the recommendation, why, and how to stop it.

## Three ways to stop an event

1. **Set a flag** the event already reads, in `common/history/extra_history.txt`. This is how the companion closes entries today, and it is the safest. Each flag below was checked for what else reads it, in vanilla and in the main mod.
2. **Close a pool.** Vanilla's timed events sit in named on_actions, and the pools below have no trigger of their own. The companion can add one in its own file: `tech_monthly_events = { trigger = { always = no } }`. Paradox's `_on_actions.md` allows a second file to add a trigger where the first has none. **We haven't tried it in the game**, so check the log after the first run. Never do this to `on_yearly_events` or the country pulses: they carry the main mod's events.
3. **Replace the event** with a stub of the same id and `trigger = { always = no }`. The copy the game reads first wins, so the stub's file name has to sort before vanilla's (`00_...`). That order rests on one earlier observation, within one mod; it logs a `Duplicated event ID` line for each stub. Test one before writing all 19.

## Disable: whole pools

| Pool | What it holds | Would fire | Already off |
|---|---|---|---|
| `tech_monthly_events` | A technology comes into use for the first time: airships, dynamite, elevators, filing cabinets, the first dreadnoughts, the railway boom. The 1946 countries start with these researched, so the news arrives decades late, one event after another. Closing it loses four that could suit a later war (`trench_warfare.1`, `war_crimes.1`, `war_crimes.2`, `aviation.1`); they can be listed again in a pool of the companion. | 34 | 0 |
| `historical_agitators_yearly_events` | Vanilla's famous agitators. Most have a last date before 1946; Maurras, Proudhon and Rosa Luxemburg don't. | 6 | 20 |
| `japan_yearly_events` | Meiji-era Japan: names, calendars, prints, whalers. The companion marks the restoration complete, which opens the first five. | 8 | 1 |
| `japan_monarchy_yearly_events` | The imperial family. `japan_monarchy.6`, the death in 1840 of an emperor who retired in 1817, would fire in the first years. | 1 | 2 |
| `russia_yearly_events` | Grand dukes, Wanderers, Realists. `siberia.2` (an exile changes ideas) fits the USSR and can be listed again. | 3 | 0 |
| `portugal_single_fire_yearly_events` | Six stories of Lisbon, Madeira and the Azores from the 1840s to the 1880s. | 6 | 0 |
| `spain_single_fire_yearly_events` | The Catalan, Galician and Asturian literary revivals. | 3 | 0 |
| `sweden_events` | Emigration to Minnesota; the race biology institute of 1922. | 2 | 0 |

`japan_monarchy.5` would also fire at once if the companion's Hirohito were ever given vanilla's `dynasty_var` (`house_yamato`). Closing the pool settles that too.

## Disable: they start a story in the first months or years

All of these are tried every month.

| Event | What it is | Who could get it in January 1946, at most | How to stop it |
|---|---|---|---|
| `treaty_of_london_events.1` The Belgian Question | The Belgian Question of 1838. Needs only that the Netherlands exists and the year is 1838 or later, so it fires in the first month. | NET | Flag: set treaty_of_london_initiation_var on NET. Takes treaty_of_london_events.2, treaty_of_london_events.3 with it. |
| `dominican_events.4` Liberty and Security | The 1844 republic asks France, Spain or the US for protection. Needs only an independent Dominican Republic at peace. | DOM | Flag: set global variable dominican_independence_happened_var. Takes dominican_events.5 with it. |
| `spanish_new_world_events.1` The Spanish Main | Spain weighs reconquering its lost American empire. Needs only Spain at peace; it opens Reconquista or Hispanoamerica. | SPA | Flag: set global variable je_spanish_new_world_dummy_happened_var. |
| `iberia.1` One Peninsula | Iberian union, a nineteenth-century idea; it opens The Iberian Union (je_iberia). Spain or Portugal, at once. | POR SPA | Flag: set against_iberian_unification on SPA and POR. Takes iberia.11 with it. |
| `positivism.1` To Venerate Mankind | Comte founds positivism (1842). Needs only the owner of Ile-de-France. | FRA | Flag: set global variable positivism_invented. The flag also lets the positivist ideology and The Positive Stage (je_positivist_movement) open, so close that entry too, or use a stub instead. |
| `opium_wars.1` Opium Crisis | The road to the Opium War. An unrecognized country of over 5 million that imports its opium; a flag on every country covers whichever qualify. | unrecognized countries of over 5 million that import opium | Flag: set opium_wars_start_var on every country. Takes opium_wars.2 with it. |
| `marx_events.1` The Communist Manifesto | Marx and Engels publish the Manifesto (1848). Any country with trade unions that matter and a free agitator slot. | nearly every country | Stub: redefine the event so it never fires. Not the flag marx_happened: it opens Reform or Revolution (je_reform_or_revolution). Takes marx_events.2, marx_events.3, marx_events.4 with it. |
| `amazonas.1` Taming Amazonia | The rubber boom of the 1880s; it opens Exploiting the Amazon (je_amazonas). Any country at peace with unused rubber land in the Amazon. | whoever holds unused rubber land in the Amazon | Stub: redefine the event so it never fires. |
| `anarchism_events.4` Propaganda by the Deed | Anarchist bombings of the 1880s and 1890s, in countries without mass surveillance. | 43 countries | Stub: redefine the event so it never fires. Not its flag: that starts anarchism_events.1 to .3. Takes anarchism_events.1, anarchism_events.2, anarchism_events.3 with it. |
| `hungary_events.13` The Crown of St. Stephen | The Diet settles the throne after independence from Austria. Needs only that Hungary is independent and at peace. Hungary became a republic on February 1, 1946. | HUN | Stub: redefine the event so it never fires. |

## Disable: single events with a flag

| Event | What it is | Who could get it in January 1946, at most | How to stop it |
|---|---|---|---|
| `fascism_events.8` The Voice of the Nation | The country notices that it has no national anthem. | nearly every country | Flag: set national_anthem_var on every country at the start. Countries founded later still get it, which fits. |
| `character_events.3` The Duel | A duel to the death between politicians. | nearly every country | Flag: set duels_banned on every country. |
| `oscar_wilde_events.1` Each Man Kills the Thing He Loves | Wilde's trial (1895), in any European country with behaviorism. | 34 countries | Flag: set oscar_wilde_var on every country. |
| `national_awakening.5` National Romanticism | A romantic painting of the founding myth, for Denmark, Norway and Sweden. | DEN NOR SWE | Flag: set national_romanticism on DEN, NOR and SWE. |
| `psychology_events.5` The Interpretation of Dreams | Freud publishes The Interpretation of Dreams (1899); he died in 1939. | 65 countries | Flag: set global variable freud_var. |
| `titanic.1` The Titanic | A country launches the Titanic. Any country with radio, metal shipyards and an ambitious government. | 52 countries | Flag: set global variable built_the_titanic. Takes titanic.2, titanic.3 with it. |
| `krakatoa.1` Days of Darkness | The eruption of 1883, for whoever holds West Java whole. Opens The Krakatoa Eruption (je_krakatoa). | DEI IDN | Flag: set global variable krakatoa_var. Takes krakatoa.2, krakatoa.5 with it. |
| `tunguska.1` The Tunguska Event | The Tunguska blast of 1908, no end date. The USSR. | RUS | Flag: set global variable tunguska_var. |
| `historical_events.1` First Flight | The first powered flight, credited to the next country to research military aviation. | 54 countries | Flag: set global variable flight_discovered. The main mod's first-flight deed (te_lum_deed_flight) closes with it, which is right. |

## Disable: single events that need a stub

| Event | What it is | Who could get it in January 1946, at most | How to stop it |
|---|---|---|---|
| `technology_events.1` Unregulated Automobiles | First calls to regulate cars. Any country whose market buys enough of them. | 73 countries | Stub: redefine the event so it never fires. |
| `technology_events.10` International Telephone Exchange | A first telephone line to a neighbor. | 57 countries | Stub: redefine the event so it never fires. |
| `technology_events.20` Fireside Chat | The ruler tries "the new and exciting radio technology". 52 countries have radio. | 52 countries | Stub: redefine the event so it never fires. |
| `technology_events.40` Photographs of … | The country is photographed for the first time. 92 countries have the camera. | 92 countries | Stub: redefine the event so it never fires. |
| `technology_events.50` Can-Do Attitude | Soldiers have no way to open tins. Every country has canneries. | nearly every country | Stub: redefine the event so it never fires. |
| `trains.1` The Great Train Smash | Two old locomotives are crashed for show (1896). | 88 countries | Stub: redefine the event so it never fires. |
| `vampire_panic.1` A Strange Superstition | The New England vampire panic (1892), wherever antibiotics are missing. 51 countries. | 51 countries | Stub: redefine the event so it never fires. |
| `prostitution.1` The Contagious Diseases Acts | The Contagious Diseases Acts of 1864. | nearly every country | Stub: redefine the event so it never fires. Takes prostitution.2 with it. |
| `crime_events.10` The Ripper: Gruesome Murders | Jack the Ripper. One new game in ten, for the player only. Opens The Ripper (je_serial_killer). | the player | Stub: redefine the event so it never fires. |
| `dreadnought_hoax.1` The Battleship Hoax | The hoax of 1910, on a player with battleships. | the player | Stub: redefine the event so it never fires. |
| `emu_war.1` The Emu War | Australia's emu war of 1932. | AST | Stub: redefine the event so it never fires. |
| `japan_politics.2` The Great Houses | The zaibatsu take shape. In 1946 the occupation was breaking them up. | JAP | Stub: redefine the event so it never fires. |
| `japan_politics.3` The Common Citizen | The Edo class system gives way to citizens, once Japan drops Closed Borders. | nobody yet | Stub: redefine the event so it never fires. |
| `japan_religion.10` Yōshoku | The Meiji court takes up Western food. Any new Japanese law fires it once the date is past 1836. | JAP | Stub: redefine the event so it never fires. |

## Disable: off at the start, but a war or a release would set them off

| Event | What it is | Who could get it in January 1946, at most | How to stop it |
|---|---|---|---|
| `dreyfus.1` … Convicted of Treason | Alfred Dreyfus is convicted (1894). Not at the start, but as soon as France loses a war or a home state while it has a rival. | nobody yet | Stub: redefine the event so it never fires. Takes dreyfus.2, dreyfus.3 with it. |
| `dei_breakup.1` The East Indies' End | The Dutch administration collapses once DEI is independent. Would compete with the companion's own Indonesian settlement. | nobody yet | Flag: set bic_collapse_var on DEI. The flag also ends the three vanilla East Indies entries, which only make sense under the Dutch. |

## Optional

| Event | What it is | Who could get it in January 1946, at most | How to stop it |
|---|---|---|---|
| `silkworm_diseases.1` The Pébrine Epidemic | The silkworm epidemic of the 1850s, for silk growers that can still research pasteurization. | silk growers without pasteurization | Pool: close silkworm_half_yearly_events. |
| `amazon.1` The Devil's Railroad | Railway deaths in malarial jungle, in the tone of 1910. | nearly every country | Stub: redefine the event so it never fires. |
| `amazon.2` Hell on Earth | Mutilation on rubber plantations, in the tone of the Congo Free State. | nearly every country | Stub: redefine the event so it never fires. |
| `amazon.4` The Most Dangerous Game | An aristocrat hunts a guest on an island (the 1924 story). | 77 countries | Stub: redefine the event so it never fires. |
| `eastern_question_russia.1` Protector of the South Slavs | Bulgaria set free with Russian help; the text speaks of South Slavs and regiments. Only if Bulgaria becomes a subject first. | nobody yet | Leave it, or replace it with a stub. |
| `commander_events.5` War of Progress | A general improves on the repeating rifle, in the few countries without machine guns. | BHN ETH HAI KUR LAO LIB | Stub: redefine the event so it never fires. |
| `commander_events.7` The Beardless Hero | A folk-tale woman soldier; harmless. | nearly every country | Stub: redefine the event so it never fires. |
| `egyptian_crisis_events.1` Reasserting Our Authority in Syria | Turkey retakes Syria from Muhammad Ali. Fires if Turkey ever starts a play for Egyptian land. | nobody yet | Flag: set egyptian_crisis on TUR. Takes egyptian_crisis_events.2, egyptian_crisis_events.4 with it. |
| `spanish_africa.2` Retribution | Spain conquers Morocco, Western Sahara and Guinea. Spain has Colonial Exploitation but shares Al Rif with Tangier; opens if it takes Tangier. | nobody yet | Flag: set spanish_africa_2_fired, _3_fired and _4_fired on SPA. |
| `spanish_africa.3` Into the Heart of Africa | Spain conquers Morocco, Western Sahara and Guinea. Spain has Colonial Exploitation but shares Al Rif with Tangier; opens if it takes Tangier. | nobody yet | Flag: set spanish_africa_2_fired, _3_fired and _4_fired on SPA. |
| `spanish_africa.4` Tying Loose Ends | Spain conquers Morocco, Western Sahara and Guinea. Spain has Colonial Exploitation but shares Al Rif with Tangier; opens if it takes Tangier. | nobody yet | Flag: set spanish_africa_2_fired, _3_fired and _4_fired on SPA. |
| `spanish_africa.9` Return to Glory | Spain conquers Morocco, Western Sahara and Guinea. Spain has Colonial Exploitation but shares Al Rif with Tangier; opens if it takes Tangier. | nobody yet | Flag: set spanish_africa_2_fired, _3_fired and _4_fired on SPA. |
| `indochina.1` Anti-Catholic Edict Enforcement | The pretext for France's conquest of 1858. Needs a Catholic great power with a state religion, which 1946 lacks. | nobody yet | Flag: set global variable indochina_intervention_happened. Takes indochina.3 with it. |
| `indochina.2` Intervention in Indochina? | The pretext for France's conquest of 1858. Needs a Catholic great power with a state religion, which 1946 lacks. | nobody yet | Flag: set global variable indochina_intervention_happened. |
| `industrial_accident_events.1` The Great Garment Factory Fire | Modeled on the Triangle fire (1911), but it could happen anywhere without safety laws. | 28 countries | Stub: redefine the event so it never fires. |
| `industrial_accident_events.3` The Brave Engineer | Modeled on Casey Jones (1900); steam still ran in 1946. | nearly every country | Flag: set casey_jones on every country. |
| `industrial_accident_events.4` The Great Molasses Flood | Modeled on the Boston molasses flood (1919). | nearly every country | Stub: redefine the event so it never fires. |
| `citizenship_laws.1` The Measure of a Skull | Professors measure skulls to argue for a race law, when one is being passed. | nearly every country | Stub: redefine the event so it never fires. |
| `formation.9` The Yugoslav Nation | Yugoslavia formed anew "from the yoke of the Ottoman and Austrian empires". Only if it breaks up first. | YUG | Leave it, or replace it with a stub. |
| `tsarpoints_events.7` In the City of Constantine | If the USSR takes Eastern Thrace: Constantinople freed after four centuries, in a tsarist voice. | nobody yet | Flag: set conquest_of_constantinople_var on RUS. |
| `slave_revolt.1` Slave Schooner Mutiny | A slave ship mutiny, in the eight countries of the Gulf, Yemen and Bhutan that start without Slavery Banned. | ABU ARA BHU IMO KUW OMA QTR YEM | Stub: redefine the event so it never fires. |
| `lobby_events.11` The Concert Interrupted | Speaks of the Concert of Europe. | nearly every country | Stub: redefine the event so it never fires. |
| `utopian.1` A Window to Utopia | Utopian socialist colonies, if a character holds that ideology. | nearly every country | Stub: redefine the event so it never fires. |
| `utopian.2` Without Illusions | Utopian socialist colonies, if a character holds that ideology. | 87 countries | Stub: redefine the event so it never fires. |

## Keep

778 events, by what fires them. I judged these by batch, from their conditions, their titles and a sample of their texts, and didn't read every text in full.

- **Law debates** (about 290), **elections** (88), **revolutions** (75) and **secessions** (21), and the pools for lobbies, exiles, movements, coups, famines, strikes, disasters, discrimination, petitions and regencies. These are generic.
- **Resource discoveries and production** events: gold, oil and rubber, and production methods.
- **Some fit better than their era suggests**: a new flu (`plague.1`, close to 1957), the fascist march (`cable_street.1`), the independence conspiracy in India (`india_events.6` and `.7`), India asking for the Koh-i-Noor (`india_events.4`), exile to Siberia (`siberia.1`), the end of a revolution (`independence.1` and `.2`).
- **Formation events** (`formation.*`) fire only for countries formed later, such as a united Arabia.

## Events that follow a journal entry

These 143 entries can still open by my reading, and 575 events depend on them alone. Whether to close an entry is for the inventory of journal entries; closing one takes its events with it. Four of them open only through an event on the disable list, so they go with it: `je_conference_of_london` (`treaty_of_london_events.1`), `je_amazonas` (`amazonas.1`), `je_krakatoa` (`krakatoa.1`) and `je_dreyfus_affair` (`dreyfus.1`). `je_iberia` mostly follows `iberia.1`; the provisional government events of Spain and Portugal can open it too.

| Entry | Events only it fires |
|---|---|
| `je_abolish_monarchy` | `1848` 2 |
| `je_acre_dispute` | `acre_dispute` 3, 4 |
| `je_age_of_princes` | `ethiopia` 1; `formation` 4 |
| `je_agricultural_development` | `coffee_with_milk` 1, 2, 3, 5 |
| `je_amazonas` | `acre_dispute` 1, 2; `amazonas` 2, 3, 4, 5, 6, 7, 8 |
| `je_anarchy` | `communism` 4 |
| `je_andean_federation` | `andean_federation` 1, 2 |
| `je_antarctica` | `cold` 1, 2, 3, 4, 5, 6, 8, 9, 11, 12, 13; `expedition_events` 20 |
| `je_atocha_railway` | `atocha_railway` 1, 2 |
| `je_australia` | `can_aus` 3, 4, 7, 8 |
| `je_austrian_neo_absolutism` | `austria_events` 1, 2, 5 |
| `je_autocracy` | `autocracy` 1 |
| `je_belarus_cultural_renaissance` | `cultural_renaissances_events` 6, 7, 8, 9, 10 |
| `je_bolsheviks` | `bolsheviks` 1, 2, 3, 4, 5 |
| `je_brazil_navy` | `brazil_navy` 1, 2, 3, 4 |
| `je_canada` | `can_aus` 1, 2, 5, 6 |
| `je_caudillo` | `caudillo` 2, 3, 4, 6 |
| `je_cement_the_rightful_dynasty` | `french_pretenders_pulse` 1, 4, 5 |
| `je_central_africa_expedition` | `expedition_events` 520, 530, 540, 541, 542, 550, 560, 570, 695, 20, 30, 31, 32, 41, 70, 90, 130, 140, 150, 160 |
| `je_central_america_migration` | `sa_migration` 1, 2, 3 |
| `je_circassian_expulsions` | `caucasus_expulsions` 1, 2, 3 |
| `je_coffee_with_milk` | `coffee_with_milk` 4, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16 |
| `je_colonial_administration` | `colonial_administration_events` 1 |
| `je_colonize_korea` | `korea_colonization` 2, 3 |
| `je_communism_1` | `communism` 1, 10, 11 |
| `je_confederation_of_the_rhine` | `rhine_confederation` 1 |
| `je_conference_of_london` | `treaty_of_london_events` 4, 5 |
| `je_congo_expedition` | `expedition_events` 560, 620, 630, 640, 641, 642, 650, 651, 652, 660, 670, 680, 690, 695, 20, 30, 31, 32, 40, 41, 50, 51, 52, 53, 70, 90, 120, 130, 140, 150, 160 |
| `je_conquest_of_central_asia` | `russian_central_asia` 1, 2 |
| `je_conquest_of_tetouan` | `spanish_africa` 1, 10 |
| `je_cristo_redentor` | `cristo_redentor` 1, 2 |
| `je_danubian_federation` | `austria_federation` 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `je_danubian_federation_observer` | `austria_federation` 14, 15, 16 |
| `je_divided_monarchists` | `french_pretenders` 1, 5, 6, 10, 11; `french_pretenders_pulse` 2, 3, 10, 11, 12, 13, 14, 15, 16, 17, 18 |
| `je_donghak_movement` | `gg_korea` 1, 2, 4 |
| `je_dreyfus_affair` | `dreyfus` 4, 5, 6, 7, 8, 9 |
| `je_earn_recognition` | `earn_recognition_events` 1 |
| `je_eastern_question_austria` | `eastern_question_austria` 2 |
| `je_elevate_buddhism` | `japan_religion` 6, 7, 8, 9, 12 |
| `je_ethical_policy` | `east_indies` 3 |
| `je_ethno_nationalist` | `fascism_events` 6 |
| `je_extraordinary_commission` | `communism` 3, 5 |
| `je_filipino_ethnogenesis` | `philippines` 11, 12 |
| `je_five_year_plan` | `communism` 12, 13 |
| `je_forest_of_bayonets` | `1848` 4; `peoples_springtime` 1 |
| `je_free_state` | `congo_free_state_events` 1, 2, 3, 4, 5, 6 |
| `je_french_natural_borders` | `natural_borders` 1, 2, 4 |
| `je_gran_colombia` | `gran_colombia` 1, 2 |
| `je_gran_teatro` | `gran_teatro` 1, 2 |
| `je_grand_exhibition` | `exhibition_events` 1, 2, 3, 4, 5, 6, 7, 8 |
| `je_guinean_conquest` | `spanish_africa` 10 |
| `je_gyojo_shinwon` | `gg_korea` 5, 6 |
| `je_hispanoamerica` | `spanish_new_world_events` 3 |
| `je_iberia` | `iberia` 2, 3 |
| `je_ig_suppression_1` | `ig_suppression_events` 2, 3, 4, 5, 6, 7, 1000, 1001, 1003 |
| `je_indian_famines` | `indian_famines` 1, 4 |
| `je_indochina` | `indochina` 4 |
| `je_ip4_coup` | `coup_pulse_events` 1, 2, 3, 4, 5, 6, 7, 8, 9, 10; `ip4_coup` 3, 4 |
| `je_isabel` | `pedro` 13 |
| `je_king_in_parliament` | `autocracy` 4 |
| `je_krakatoa` | `krakatoa` 3, 4 |
| `je_la_plata` | `la_plata` 1, 2 |
| `je_land_reclamation` | `land_reclamation` 1 |
| `je_law_imposition` | `law_imposition_events` 2 |
| `je_manifest_destiny_frontier_wars` | `manifest_destiny` 3 |
| `je_manila_cathedral` | `manila_cathedral` 1, 2 |
| `je_moroccan_conquest` | `spanish_africa` 10 |
| `je_new_republic` | `BRZ_vargas` 2, 3, 4, 5, 6, 7, 8 |
| `je_niger_river_expedition` | `expedition_events` 560, 695, 20, 30, 31, 32, 40, 41, 50, 51, 52, 53, 60, 70, 80, 81, 82, 83, 90, 100, 101, 102, 120, 130, 140, 150, 160 |
| `je_nihilist_movement` | `nihilism` 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 |
| `je_opium_obsession` | `tenpo_events` 6; `opium_wars` 3, 4, 6, 7 |
| `je_opium_wars` | `opium_wars` 5 |
| `je_oregon` | `oregon` 2, 3, 4 |
| `je_panama_survey` | `canal_events` 101 |
| `je_pedro_brazil` | `pedro` 2, 4, 5, 6, 7, 8, 9, 11, 12; `lusofonia` 4 |
| `je_pena_palace` | `pena_palace` 1, 2 |
| `je_philippines_main` | `philippines` 1, 2, 3, 5 |
| `je_populist_unrest` | `BRZ_populism` 1, 2, 3, 4, 5, 6, 7, 8, 9; `BRZ_vargas` 1 |
| `je_portugal_and_brazil` | `lusofonia` 2 |
| `je_portugal_regeneration` | `portugal_regeneration` 1, 2, 3 |
| `je_portugal_regeneration_agriculture` | `portugal_regeneration` 4 |
| `je_portugal_regeneration_institutions` | `portugal_regeneration` 6 |
| `je_portugal_regeneration_public_works` | `portugal_regeneration` 5 |
| `je_portugal_united_kingdom` | `lusofonia` 3 |
| `je_portuguese_colonialism` | `portuguese_colonialism` 1, 2, 3 |
| `je_positivist_movement` | `positivism` 2, 3, 4; `positivism_pulse` 1, 2, 3, 4, 5 |
| `je_princely_states` | `princely_states` 1, 2, 3, 4 |
| `je_reconquista` | `spanish_new_world_events` 2, 4 |
| `je_red_summer` | `peoples_springtime` 7, 8, 71 |
| `je_reform_indies` | `east_indies` 2 |
| `je_reform_or_revolution` | `reform_or_revolution` 1, 2, 3 |
| `je_reunify_china` | `warlord_china_events` 101 |
| `je_risorgimento` | `italian_unification` 2, 4, 5, 6, 10 |
| `je_rlit_crossroads` | `rlit` 016, 017, 018, 019, 020, 021, 022, 023, 024, 025, 026, 027, 029, 033, 035, 036 |
| `je_russification` | `russification` 1, 2, 3, 4, 5, 6 |
| `je_sagrada_familia` | `sagrada_familia` 1, 4 |
| `je_scotland_yard` | `scotland_yard` 1 |
| `je_serial_killer` | `crime_events` 11, 12, 13 |
| `je_shinbutsu_bunri` | `japan_religion` 1, 2, 3, 4, 5, 6, 11, 13 |
| `je_silkworm_diseases` | `silkworm_diseases` 2, 3, 4, 5, 6, 7, 8, 9 |
| `je_skyscraper_construction` | `skyscraper` 2 |
| `je_skyscraper_site` | `skyscraper` 1 |
| `je_social_revolution` | `communism` 6 |
| `je_sol_1` | `sol_events` 1, 2, 3, 4, 5, 6 |
| `je_south_america_migration` | `sa_migration` 1, 2, 3 |
| `je_south_american_national_identity` | `culture_south_america` 2, 3 |
| `je_south_american_national_identity_emergence` | `culture_south_america` 1, 4 |
| `je_spa_economic_regeneration_land_reform` | `spa_economic_regeneration_events` 2 |
| `je_spa_economic_regeneration_light_industry` | `spa_economic_regeneration_events` 2 |
| `je_spa_economic_regeneration_master` | `spa_economic_regeneration_events` 1, 4, 5, 6 |
| `je_spa_economic_regeneration_mining` | `spa_economic_regeneration_events` 2, 3 |
| `je_spa_economic_regeneration_modernise_agriculture` | `spa_economic_regeneration_events` 2 |
| `je_spa_economic_regeneration_railways` | `spa_economic_regeneration_events` 2 |
| `je_spa_economic_regeneration_ultramar` | `spa_economic_regeneration_events` 2 |
| `je_spain_provisional_government` | `spain_provisional_government` 1, 2, 4, 5, 6, 7, 8, 11, 41, 71 |
| `je_spanish_anarchism` | `anarchism_events` 5, 6, 7 |
| `je_spanish_flu` | `plague` 2, 7, 8, 9, 200 |
| `je_spoils_of_war` | `balkan_wars` 9 |
| `je_standestaat` | `austrian_fascism` 1, 2, 3 |
| `je_state_and_revolution` | `communism` 14 |
| `je_strike` | `strike` 1, 2, 3, 4, 8, 9 |
| `je_suez_survey` | `canal_events` 100 |
| `je_suffragists` | `suffragist_events` 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| `je_technocracy` | `technocracy` 4 |
| `je_the_balkan_league` | `balkan_wars` 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14 |
| `je_the_eastern_border` | `russo_chinese` 1, 2, 3, 4 |
| `je_the_pink_map` | `portuguese_colonialism` 8, 9 |
| `je_the_red_scare` | `red_scare` 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20 |
| `je_the_two_spains` | `carlist_war` 3, 4; `two_spains` 1, 2, 3 |
| `je_tibet_expedition` | `tibet_expedition_events` 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18, 19, 20, 21, 22, 26, 27, 29 |
| `je_tp_fav_rasputin` | `rasputin` 2, 3, 4, 5 |
| `je_ukraine_cultural_renaissance` | `cultural_renaissances_events` 1, 2, 3, 4, 5 |
| `je_unify_afghanistan` | `gg_afghanistan` 3 |
| `je_urbanization_events_1` | `urbanization_events` 1 |
| `je_urbanization_events_2` | `urbanization_events` 2, 4, 5, 6 |
| `je_veiled_protectorate` | `veiled_protectorate` 1 |
| `je_vernacular_policy` | `vernacular_events` 1, 2, 3 |
| `je_victoria_terminus` | `victoria_terminus` 1, 2 |
| `je_war_nursing` | `nursing_events` 1, 2, 3, 4 |
| `je_west_america_expedition` | `expedition_events` 560, 20, 140, 220, 221, 222, 230, 231, 232, 233, 240, 250, 251, 252, 253, 260, 261, 262, 263, 270, 280, 281, 282, 290, 291, 292, 293, 294, 295, 296, 297 |
| `je_western_saharan_conquest` | `spanish_africa` 10 |
| `je_zaibatsu` | `zaibatsu` 1, 2 |
| `slave_owner_paranoia` | `slave_owner_paranoia_events` 1, 2, 3 |

## Events that follow a decision or an action

- **Expeditions** (`niger_river_`, `congo_river_`, `central_africa_`, `west_america_`, `antarctica_` and `tibet_expedition`): `expedition_events`, `ai_expedition_simulator`, `cold`, `tibet_expedition_events`. Only Antarctica was still a place to explore in 1946.
- **Canals** (`suez_canal_purchase`, `panama_canal_purchase`): `canal_events.1` to `.8`. Both canals were built.
- **Portugal and Spain** (`pink_map`, `goa_decision`, `macao_decision`, `revoke_fernando_po`): `portuguese_colonialism`, `spanish_africa.6` to `.8`.
- **France** (`france_annex_savoy`, `sell_savoy`, `france_annex_luxembourg`, `france_retour_des_cendres`): `natural_borders.3` and `.5`, `french_pretenders_pulse.19`.
- **Others from the nineteenth century**: `manifest_destiny`, `aus_organise_trialism`, `aus_revisit_federation_proposal`, `decision_found_budapest`, `jap_abolish_edo_system`, `rus_settle_ecumenical_question`.
- **Generic, keep**: coups, royal marriages, colonial governors, violating sovereignty, the flu response.

## How sure this is

- It comes from reading the script, not from the game. I followed every event back to what fires it, and checked its conditions against the companion's 1946 countries, laws, technologies, flags and dates.
- An event is marked already off only when some condition can't be met, or when it needs one of vanilla's own characters, whom the companion doesn't use. If the companion later sets a new flag or adds a tag, that can change.
- The "who" column says which countries pass the conditions the script states about themselves. Conditions I couldn't settle count as passed, so it is an upper limit.
- A side finding: vanilla's Karl von Vogelsang (born 1818) may still be drawn as an Austrian politician, because his template runs until 1990.
