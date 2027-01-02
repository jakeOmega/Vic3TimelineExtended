# The 2026 start (companion mod): alpha

A separate mod, switched on in the playset **after** Vic3TimelineExtended. It opens the campaign on January 1, 2026. It is an alpha:
playable and tested over the first year, not polished yet. [docs/player_guide.md](docs/player_guide.md) is for players, with what is
still rough, and [docs/workshop_description.md](docs/workshop_description.md) is the draft of its Workshop page. This file is for
whoever works on it.

`scripts/deploy.sh --apply` writes both mods, this one to `Vic3TimelineExtended_2026Start` beside the main mod's folder: the two have to
come from the same commit. `python3 companions/modern_start_2026/tools/build_mod.py OUT` writes this one alone to the mod folder `OUT`.

What is in it:

- **Map:** 202 countries by who controlled the land that day, with claims ([docs/map_method.md](docs/map_method.md)).
- **Governments, laws, technology:** `data/nations/`, from nine kinds of government in `data/law_profiles.csv` and published
  ratings, by one rule for every country ([docs/governments_method.md](docs/governments_method.md)), with technology by income.
  The game's "unrecognized" type goes to eleven governments that few others recognize or that fight for the capital; every other
  country is recognized.
- **Research under way:** `data/research.csv`, 30 head starts of twelve countries, most on technologies they lead in, such as AI Agents
  for the United States ([docs/research_method.md](docs/research_method.md)).
- **Leaders:** `data/leaders/`, the 369 people who were head of state, head of government or heir that day, and 130 who lead the
  interest groups of 29 countries, by one written rule
  ([docs/leaders_method.md](docs/leaders_method.md)). No event says or does anything in their name.
- **Commanders and luminaries:** the head of the armed forces of 174 countries (`data/leaders/`), and 81 scientists, artists, stars
  and astronauts (`data/luminaries.csv`, written by `tools/build_luminaries.py`), by the rules in the same file.
- **The Nobel Prize, the Olympic Games and other things the world already has:** `data/world_events.csv`, written by the same tool
  ([docs/world_events_method.md](docs/world_events_method.md)).
- **Parties:** `data/parties.csv`, today's parties in 25 countries and the interest groups that belong to each until 2036, written by
  `tools/build_parties.py` ([docs/parties_method.md](docs/parties_method.md)).
- **How the American states lean:** `data/us_leanings.csv`, from the vote of 2024, written by `tools/build_leanings.py`
  ([docs/leanings_method.md](docs/leanings_method.md)).
- **Whose towns keep their clergy:** `data/religious_practice.csv`, from how many people worship every week, written by
  `tools/build_town_faith.py` ([docs/town_faith_method.md](docs/town_faith_method.md)).
- **Workforce:** one worker stands for about 1.6 people at work, so the jobs planned for the opening stay enough
  ([docs/workforce_method.md](docs/workforce_method.md)).
- Who gets the first jobs as the game starts, and why some minorities open without work: [docs/first_jobs.md](docs/first_jobs.md).
- **What the American states' people have learned:** `data/graduates.csv`, from how many have a degree, written by `tools/build_graduates.py`
  ([docs/graduates_method.md](docs/graduates_method.md)).
- **Flags:** `data/flags/`, 135 flags that vanilla lacks or has in an older version, drawn by `tools/build_flags.py`.
- **People:** `data/people/`, by province from censuses and Eurostat, held to the UN's totals for January 1, 2026, with their
  cultures and faiths ([docs/population_method.md](docs/population_method.md)) and the UN's ages and sexes for the main mod's
  census ([docs/ages_method.md](docs/ages_method.md)).
- **Buildings:** `data/economy/`, from those people and the IMF's incomes. Oil, gold and other minerals are those of 2025
  ([docs/resources_method.md](docs/resources_method.md)). What each country makes, from power to phones, is in
  `data/industry.csv` ([docs/industry_method.md](docs/industry_method.md)), for placing them
  ([docs/economy_method.md](docs/economy_method.md)). Why China makes half its real part of the world's electricity:
  [docs/china_electricity.md](docs/china_electricity.md).
- Why many countries' GDP falls while the world's grows: [docs/growth_by_country.md](docs/growth_by_country.md),
  and why output jumps in December 2027: [docs/company_prosperity.md](docs/company_prosperity.md).
- What drives growth from 2027 to 2031, and why so many people are out of work by then: [docs/long_run_growth.md](docs/long_run_growth.md).
- **Landmarks:** the 74 monuments and wonders that stood that day, from the Eiffel Tower to CERN, with the main mod's Grand Monuments
  and what museums abroad hold (`data/landmarks/`, written by `tools/build_landmarks.py`, which runs at any time
  without game files; [docs/landmarks_method.md](docs/landmarks_method.md)).
- **Money and debt:** inflation, interest rates and currency pegs ([docs/money_method.md](docs/money_method.md)), and treasuries by
  public debt ([docs/budgets_method.md](docs/budgets_method.md)).
- **Government services:** health, pensions, police, ministries and the rest, from published figures
  ([docs/services_method.md](docs/services_method.md)).
- **Companies:** 85 in `data/companies.csv`, handed their buildings by `build_economy.py` ([docs/companies_method.md](docs/companies_method.md)).
- **Foreign owners:** each country's private works belong to foreigners in the part published for 2023, by industry and owner
  (`data/foreign_owners.csv`, handed over by `build_economy.py` or `tools/build_foreign_owners.py`;
  [docs/foreign_owners_method.md](docs/foreign_owners_method.md)).
- **Company flagships:** the 60 that stand, such as Apple Park and TSMC's Fab 18 (`data/flagships.csv`, written by
  `tools/build_flagships.py`; run it after `build_economy.py`; [docs/flagships_method.md](docs/flagships_method.md)).
- **Old companies:** 62 large ones, such as Google and Toyota, give their country the bonus of a prosperous company from the first day, until
  their own prosperity reaches 100 (`data/old_firms.csv`, written by `tools/build_old_firms.py`, counted by `build_economy.py`;
  [docs/old_firms_method.md](docs/old_firms_method.md)).
- **Armies and navies:** `data/forces/`, 168 countries with an army and 54 with a navy, from published counts
  ([docs/forces_method.md](docs/forces_method.md)). The armies fighting in Ukraine and Sudan start at the front. Each navy
  opens with the supply ships to put to sea (`data/supply_ships.csv`).
- **Air forces:** 131 wings in 44 countries, one for each 100 combat aircraft (`data/air_forces.csv`), Military Bases for
  Ukraine's air defense, and a modifier that keeps Russia's aircraft back while the two are at war. Needs the main mod's Strategic Air War on ([docs/air_forces_method.md](docs/air_forces_method.md)).
- **Rebellions:** nine that were being fought that day, among them Myanmar's, al-Shabaab's and JNIM's. Needs the main mod's
  Rebellions on ([docs/rebellions_method.md](docs/rebellions_method.md)).
- **Nuclear weapons:** the nine arsenals as SIPRI counts them, one warhead for about 30 real ones, with missile fields and submarines
  (`common/scripted_effects/te_modern_start_forces.txt`). The AI keeps them, adds at most half and seldom strikes first, by the main mod's rule, and no other AI
  country builds a bomb before then (`common/script_values/zz_te_modern_start_forces_values.txt`).
- **EU and NATO:** a union by treaty of 27 (the main mod's Diplomatic Framework) led by Germany, with a shared market and no new members before 2028.
  Leverage and the European Treaties modifier still hold it for 20 years, until a test game shows it can do without,
  whose euro members adopt the shared currency on the first day, and a
  defense treaty between the United States and each NATO ally, Japan, South Korea, Australia, the Philippines and Thailand.
- **Wars:** Russia and Ukraine, and Sudan's two governments, are at war as the campaign opens.
- **UN, climate, space and expectations:** the UN with its members, permanent five and conventions, 1.4 °C of warming, who did what
  in space, no collapse of today's overseas territories, and people who expect the living standards they have. Defense treaties
  outside NATO, Russia's alliance among them ([docs/systems_method.md](docs/systems_method.md)).
- **Organizations:** NATO, the CSTO, ASEAN, the African Union, ANZUS, Five Eyes, the Gulf Cooperation Council, Mercosur, RCEP, the
  Red Cross, the European Space Agency and ITER in the main mod's International Organizations, which this start
  switches on whatever the game rule says ([docs/organizations_method.md](docs/organizations_method.md)).
- **Disputes in motion** as events: Venezuela's claim on Guyana, the Nile dam, the treaty of Armenia and Azerbaijan,
  southern Yemen, the return to the Moon, and Bougainville
  ([docs/disputes_method.md](docs/disputes_method.md)).
- **Ready on the first day:** the main mod fills its pages in the first ten days of any start; this one adds who owns monuments
  ([docs/day_one_method.md](docs/day_one_method.md)).
- **Opening briefings:** a window on the first day that says where the player's country stands, for 15 countries and a general one
  ([docs/briefings_method.md](docs/briefings_method.md)).
- **Country selection screen:** a paragraph about each of the 202 countries as it stood that day. A country new to the map needs one
  ([docs/country_intros_method.md](docs/country_intros_method.md)).
- **Relations and embargoes:** who was on good or bad terms, and who kept sanctions on whom ([docs/ties_method.md](docs/ties_method.md)).
- **AI limits:** the AI founds no unions such as a Balkan Federation before 2046, and no regional ones such as the Atlantic
  Union before 2036 (`te_start_date_triggers.txt`). `common/country_formation/` does the same for Scandinavia, Yugoslavia and
  Turkestan. The AI founds no power blocs before 2036 either, and `common/defines/` keeps members from leaving one over trifles.
  Players may found a bloc or a unified market at any time.
- **Unions for everyone, players included:** nobody is a candidate to unite a region before 2036, since a candidate's supporters are annexed
  with the union. On January 1, 2026 NATO's treaties let a player's United States found the Atlantic Union and take in eight allies.
  Regional unions then ask for the main mod's ten years of partnership as well; the EU's years since 1993 count
  (`common/scripted_triggers/00_a_te_modern_start_union_triggers.txt`). India, Indonesia, China, the Balkans, Scandinavia and
  Yugoslavia wait for the year alone, and only for supporters: whoever holds enough of the land may form the country at once.
  India, Indonesia and China themselves never see the main mod's formation of the same name: it would only swap the tag (BHT, IDN, CHI).
  The year is a choice, the one of the AI's other limits.
- **Country selection screen:** `gui/multiplayer_lobby_types.gui` is vanilla's file without the Unique Journal Entries it lists under
  a country's description, which are the 1800s' (Russia's Emperor and Autocrat, for one). After a game patch, copy vanilla's
  new file to `test_fixtures/vanilla_gui/` and take the section out again.
- **Opening script:** `common/history/extra_history.txt` replaces the main mod's file of that name and closes vanilla's story
  content of the 1800s, with `common/journal_entries/` and `events/00_te_modern_start_retired_events.txt`
  ([docs/old_events_method.md](docs/old_events_method.md)).

`common/on_actions/zz_te_modern_start_on_actions.txt` writes `TE_SELF_CHECK` lines named `modern_start_*` to `debug.log` (eight
as the campaign opens, three in February and eight in April 2026, one in January 2027) and a census of every country each month of the first year
(`TE_MODERN_START census`). The forces' own file and event add one line as the campaign opens (the arsenals), one on January 6
(the armies at the front) and four in April (arsenals kept, no nuclear use, no new nuclear countries, missile fields). The supply ships add one in April and in
September, and the air forces and the rebellions one each in February, when the main mod has those systems on.

The files under `common/history` are written by `tools/`, from the tables in `data/`. Run them in this order:
`build_map.py`, `build_nations.py`, `build_people.py`, `build_population.py`, `build_ages.py`, `build_money.py`, `build_budgets.py`,
`build_economy.py` (about four minutes, on eight processes), `build_supply_ships.py`. `build_systems.py`, `build_flags.py`, `build_luminaries.py`, `build_air_forces.py`, `build_aid.py`, `build_research.py`, `build_parties.py`, `build_leanings.py`, `build_town_faith.py` and `build_graduates.py` can run at any time; the last four need no game files.
`VIC3_BASE_GAME` names the game's folder. The tool for war damage is still a copy of the 1946 start's and has no table here. [docs/economy_trial.md](docs/economy_trial.md) has the first results of the economy model.

## Working on it side by side

- The tables in `data/` are edited by hand; the files that say AUTO-GENERATED never are. When two branches both changed a
  generated file, merge the tables and run the tools again.
- Script for one part of the start goes in `common/scripted_effects/te_modern_start_<part>.txt`, where `_setup` runs while
  history loads and `_opening` when the campaign opens. The parts are nations, people, forces, economy and systems. New
  on_actions, localization and tests go in files of their own named after the part, not in the shared ones.
- Set `TE_WORKERS` to 2 or 3 for `build_economy.py` when others are building on the same computer.
