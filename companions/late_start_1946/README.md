# 1946 start (companion mod)

A separate mod, switched on in the playset **after** Vic3TimelineExtended. `scripts/deploy.sh` doesn't copy it.

The 1946 map, governments, laws, technology, people and buildings are in. There are no armies, leaders, treaties or
scripted events yet. **It hasn't been loaded in the game**: only the date change has.

- The date is `NGame.START_DATE`. The last define loaded wins, so the file keeps its `zz_` prefix.
- `replace_paths` in `.metadata/metadata.json` drops vanilla's files from the history folders this mod rewrites. The
  Workshop mod Cold War Era (1950) works this way on game 1.15.3.
- `common/history/extra_history.txt` replaces the main mod's file of that name, which gives every country its 1836 laws.
  What a new system in the main mod adds there has to be added here too.
- `debug.log` carries five `TE_SELF_CHECK` lines: `late_start_date`, `late_start_map`, `late_start_people`,
  `late_start_buildings` and, after a month, `late_start_month`.

## The political map

`data/` says who owned and claimed each state on January 1, 1946, which countries are new and who was whose subject.
[docs/map_method.md](docs/map_method.md) has the rules and the format. After an edit, run
`python3 companions/late_start_1946/tools/build_map.py` to rewrite the game files, then `test_late_start_1946.py`.

## Countries

`data/nations/` gives each country's laws, technology and government, starting from a profile in `data/law_profiles.csv`.
`data/economy/` gives each territory's people and work. [docs/nations_method.md](docs/nations_method.md) has the rules.
`tools/build_nations.py` checks both and writes the laws and technology.

`data/capitals.csv` gives every country's capital, because many definitions have none or the one of 1836.

## People and buildings

`tools/build_economy.py` turns `data/economy/` into populations and buildings.
[docs/economy_method.md](docs/economy_method.md) says how, and what is still rough. Run it after any edit to `data/`.
