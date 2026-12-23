# 1946 start (companion mod)

A separate mod, switched on in the playset **after** Vic3TimelineExtended. `scripts/deploy.sh` doesn't copy it.

Version 0.0.1 only tests the date change (plan step 1): the 1836 world, dated January 1, 1946, with the United
States given Texas, Hawaii and Alaska, eras 1 to 6 researched, slavery banned and women's suffrage. `debug.log`
carries three `TE_SELF_CHECK` lines: `late_start_date`, `late_start_setup` and, after a month, `late_start_month`.

- The date is `NGame.START_DATE`. The last define loaded wins, so the file keeps its `zz_` prefix.
- The full history will list the `common/history/*` folders it rewrites under `replace_paths` in
  `.metadata/metadata.json`, which drops vanilla's files there. The Workshop mod Cold War Era (1950) works this
  way on game 1.15.3; use it as a reference for the method only, not its files.

## The political map

`data/state_owners.csv` says who owns each state on January 1, 1946, with the reason where it isn't obvious. Edit a
row, then run `python3 companions/late_start_1946/tools/build_states.py` to rewrite `common/history/states/`. The
script's header explains the `splits` column. A split by longitude and latitude in a state that had none also needs
`build_states.py centers <the game's map_data/provinces.png>`, and `build_states.py map` draws the result.
`test_late_start_1946.py` checks that every province has one owner and that the history file is current.

Populations, buildings, countries and treaties are still vanilla's 1836 ones, so **this branch isn't playable yet**.
