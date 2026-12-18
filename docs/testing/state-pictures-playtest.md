# State pictures play-test checklist

What the next play-test should look at in the state panel's banner pictures
(`common/terrain/te_state_pictures_generated.txt`, `docs/systems/mod_systems/state_pictures.md`). In-game checks do
not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and
adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through
with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The banner at the top of a state's panel. The picture can't be logged, so these are looks, not
  log reads. Nothing shows before its technology: in a new game, `research art_deco_architecture` and
  `research modern_tools` in the console as the country that owns the state (`tag GBR`).
- **No waiting a year.** The size a picture follows is stored by a yearly pass. From the console:
  - `event te_debug_state_picture.1` runs the pass at once in every state and logs a `TE_STATE_PICTURE debug:` line
    for each of your states: `size=` (1 town, 2 city, 3 metropolis, 4 megacity, 0 no walk yet), `city_people=`,
    the largest-city figure it came from, and `oil=` and `coal=` (1 where the state is tagged oil country or a
    colliery). It measures the world's average standard of living afresh first, and each line's `world=` is the
    figure the state's means were judged against.
  - `event te_debug_state_picture.2` makes your capital read as a metropolis whatever its people, so the metropolis
    painting and a weight's read of the variable can be checked without a city over the floor. The next pass (yearly,
    or `.1`) puts the size back.
- **Logs.** `debug.log` for `TE_SELF_CHECK` and `TE_STATE_PICTURE debug:`, `error.log` for `terrain.cpp`.

## Self-checks

| Line | Says | Fallback if BROKEN |
|---|---|---|
| `TE_SELF_CHECK OK state_picture_oil` | once a game: the first state the yearly pass tagged oil country, with `oil_levels=` (its Oil Rig levels, 10 or more) no larger than `all_levels=` (all its levels but subsistence) and at least a twentieth of it. The line also carries `mine_levels=` and `coal_levels=`: where the state has coal, `mine_levels` should be at least `coal_levels`; 0 beside coal means the mining group test misses the mod's mines and every state with 10 coal levels reads as a colliery | The walk takes `level` for a building's levels inside `every_scope_building` and its locals for sums that outlive the walk. BROKEN means one doesn't: read the oil field off the rigs' level in the weight (`any_scope_building = { is_building_type = building_oil_rig level >= 40 }`), which gives up the share |
| `TE_SELF_CHECK OK state_picture_size` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z: `state=Home Counties owner=GBR size=3 city_people=2283564 state_people=2781870`) | once a game: the first state the yearly pass stored at metropolis or larger, with `city_people=` (its largest city) no larger than `state_people=` (the state) | The pass takes `te_dg_urban` for a head count on `state_population`'s scale. BROKEN means it isn't: rescale the floors in `te_state_picture_values.txt` by the two figures' ratio, or read the size from `state_population` and `te_dg_urban_share` instead |
| `TE_SELF_CHECK OK state_picture_world` | once a game: the first measure of the world's average standard of living (the first state judged after a country's first city technology, or `event te_debug_state_picture.1`), with `year=` a game year, `states=` the states counted (owned, with people: about the world's state count), and `world_sol=` between `least=` and `greatest=`, which differ. **First verdict: OK, 2026-11-14**, in the owner's Singapore game on the build at `5e1a5deb4`, game date 12 March 1957: `year=1957 world_sol=15.18 states=862 least=1.00 greatest=75.73` | BROKEN with a year under 1836: `value = year` doesn't read the date in a script value; write it `value = 0 add = year`, as `te_demog_year` does. No states, or `least=` equal to `greatest=`: the reads inside `every_state` aren't the state it is at, or its locals don't carry; walk `every_country = { every_scope_state = { … } }` from the measuring state instead, or sum into global variables. An average outside the two: the sums; read them with `GetGlobalVariable` in a console log |
| `TE_SELF_CHECK OK state_picture_world_year` | once a game: the second measure, with `gap=1`, a calendar year after the first. **First verdict: OK, 2026-11-17**, in the owner's 1.15.1 game (a 1929 save, launch of 14:46), 3 January 1951: `last=1950 gap=1` | `gap=0`: the guard (`te_state_picture_world_year < te_state_picture_year`) passes every time, so the world is walked at every state's pulse: add a 330-day global flag beside the year, as the culture merges' census has. `gap=2` or more: a year with no state judged (every owner without its first city technology), or the guard holds a year too long: compare the stored year with a local set to `year`, the culture merges' form |
