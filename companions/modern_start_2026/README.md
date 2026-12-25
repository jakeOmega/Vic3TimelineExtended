# 2026 start (companion mod): phase 2, a rough world

A separate mod, switched on in the playset **after** Vic3TimelineExtended. It opens the campaign on January 1, 2026. This is
a skeleton to load and test, not yet a start to play: nobody holds office by name, most laws and technology are first drafts,
and the economy has not been tuned in the game.

What is in it:

- **Map:** 202 countries by who controlled the land that day, with claims ([docs/map_method.md](docs/map_method.md)).
- **Governments, laws, technology:** `data/nations/`, drafted from nine kinds of government in `data/law_profiles.csv`, with
  technology by income. From memory, to be checked country by country. The game's "unrecognized" type goes to eleven governments
  that few others recognize or that fight for the capital; every other country is recognized.
- **People and buildings:** `data/economy/`. Country totals are the UN's for 2026 and incomes the IMF's; how people spread
  within a country follows the 1946 start. Oil and gold are from memory.
- **Armies:** `data/forces/`, one a country, with round sizes from memory. No navies yet.
- **EU and NATO:** a trade league of 27 led by Germany, held together for 20 years by leverage and the European Treaties modifier,
  whose euro members adopt the shared currency in February, and a
  defense treaty between the United States and each NATO ally, Japan, South Korea, Australia and the Philippines.
- **Wars:** Russia and Ukraine, and Sudan's two governments, are at war as the campaign opens.
- **UN, climate, space and expectations:** the UN with its members, permanent five and conventions, 1.4 °C of warming, who did what
  in space, no collapse of today's overseas territories, and people who expect the living standards they have. Defense treaties
  outside NATO, Russia's alliance among them ([docs/systems_method.md](docs/systems_method.md)).
- **Disputes in motion** as events: Venezuela's claim on Guyana, the Nile dam, the treaty of Armenia and Azerbaijan,
  southern Yemen, the return to the Moon, and Bougainville
  ([docs/disputes_method.md](docs/disputes_method.md)).
- **AI limits:** the AI founds no unions such as Bharat or a Balkan Federation before 2046, and no regional ones such as the Atlantic
  Union before 2036 (`te_start_date_triggers.txt`). `common/country_formation/` does the same for Scandinavia, Yugoslavia and
  Turkestan, and `common/defines/` keeps members from leaving a bloc over trifles
  and the AI from founding blocs of its own. Players may form them at any time.
- **Opening script:** `common/history/extra_history.txt` replaces the main mod's file of that name and closes vanilla's story
  content of the 1800s, with `common/journal_entries/`.

`common/on_actions/zz_te_modern_start_on_actions.txt` writes `TE_SELF_CHECK` lines named `modern_start_*` to `debug.log` (seven
as the campaign opens, one in February, three in April 2026) and a census of every country each month of the first year
(`TE_MODERN_START census`).

The files under `common/history` are written by `tools/`, from the tables in `data/`. Run them in this order:
`build_map.py`, `build_nations.py`, `build_people.py`, `build_economy.py` (about four minutes, on eight processes).
`tools/build_systems.py` writes script from `data/systems/` and needs no game. `VIC3_BASE_GAME` names the game's folder. The tools for companies, services, money, ages and war damage are still copies of the
1946 start's and have no tables here. [docs/economy_trial.md](docs/economy_trial.md) has the first results of the economy model.

## Working on it side by side

- The tables in `data/` are edited by hand; the files that say AUTO-GENERATED never are. When two branches both changed a
  generated file, merge the tables and run the tools again.
- Script for one part of the start goes in `common/scripted_effects/te_modern_start_<part>.txt`, where `_setup` runs while
  history loads and `_opening` when the campaign opens. The parts are nations, people, forces, economy and systems. New
  on_actions, localization and tests go in files of their own named after the part, not in the shared ones.
- Set `TE_WORKERS` to 2 or 3 for `build_economy.py` when others are building on the same computer.
