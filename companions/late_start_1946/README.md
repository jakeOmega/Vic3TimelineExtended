# 1946 start (companion mod)

A separate mod, switched on in the playset **after** Vic3TimelineExtended. `scripts/deploy.sh` doesn't copy it.

Version 0.0.1 only tests the date change (plan step 1): the 1836 world, dated January 1, 1946, with the United
States given Texas, Hawaii and Alaska, eras 1 to 6 researched, slavery banned and women's suffrage. `debug.log`
carries three `TE_SELF_CHECK` lines: `late_start_date`, `late_start_setup` and, after a month, `late_start_month`.

- The date is `NGame.START_DATE`. The last define loaded wins, so the file keeps its `zz_` prefix.
- `replace_paths` in `.metadata/metadata.json` drops vanilla's files from the history folders this mod rewrites. The
  Workshop mod Cold War Era (1950) works this way on game 1.15.3. Ours hasn't been loaded in the game yet.

## The political map

`data/` says who owned and claimed each state on January 1, 1946, which countries are new and who was whose subject.
[docs/map_method.md](docs/map_method.md) has the rules and the format. After an edit, run
`python3 companions/late_start_1946/tools/build_map.py` to rewrite the game files, then `test_late_start_1946.py`.

## Countries

`data/nations/` gives each country's laws, technology and government, starting from a profile in `data/law_profiles.csv`.
`data/economy/` gives each territory's people and work. [docs/nations_method.md](docs/nations_method.md) has the rules.
`tools/build_nations.py` checks both and writes the laws and technology.

Phase 2 is under way: the tables are being filled, and nothing writes populations or buildings yet, so **this mod isn't
playable**.
