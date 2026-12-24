# Planets on the map (spike, not for main)

Can a hidden part of the map be the Moon or Mars, with real states, people, markets and wars?
Findings from the files of game 1.15.3, 2026-12-24. **Nothing here has run in the game yet**: see "Not tested".

## The prototype

`build_moon_variant.py` builds a variant folder from the installed game (about 13 s, 44 MB, no map editor): four states
of 20 provinces in the empty Southern Ocean, a ring of sea around them, and a "spaceport" building in Florida.
`make_setups.py <variant>` writes the harness setups. The variant holds the game's own map files, so don't commit it.

## What the files say

| Question | Answer | Evidence |
|---|---|---|
| Room on the map | Enough for the Moon and Mars at this size; 40,875 provinces used, and the limit looks like 65,535 | `provinces.png`, the save's 16-bit ranges |
| Editing the map offline | Works on paper, terrain included; the painted ground and the zoomed-out map are not done | packed heightmap decoded and compared with `heightmap.png` |
| Access | A `canal_*` row in `adjacencies.csv` plus a building with that `strait` joins two seas once built | how vanilla does Suez and Panama |
| Old saves | Province numbers follow strategic region file order, so regions in a file that sorts last change none. In an old save the Moon has no owner and needs `create_state` | 676 of 676 regions match an 1845 save |
| Unowned land | Vanilla has none in 1836: a placeholder country or `create_state` is needed | history files |
| Settling | No effect starts a colony; script hands a state over | effect docs |

## What the AI, people and armies would do (defines, not observed)

- **People.** An empty state gets +100 migration pull (`MIGRATION_PULL_EMPTY_STATE`) and a state under 20,000 people sends
  no emigrants (`MIGRATION_MIN_STATE_POPS`). Once connected, people would pour in, at up to about 500 a week plus
  infrastructure, unless a modifier holds them back.
- **Invasions.** The AI's sea reach halves at a supply distance of 2,000 (`MILITARY_REACH_SUPPLY_DISTANCE_HALF`); Florida
  to the Moon is about 2,600, less the friendly port discount. A war goal adds 500 to an invasion target against a
  minimum of 100, so the AI would try for a state it went to war over, and rarely otherwise.
- **Defense.** A front or headquarters below 50 importance gets no general; barracks give at most 20, a war goal 100.
  Moon garrisons would mostly be left alone until the Moon itself is fought over.
- **The spaceport.** The AI values a state with a strait province at +25, or +200 if its region is an important strait.
- **Travel time** is the distance drawn on the map. The Moon is an Atlantic crossing away, and Mars can't be much farther.
- **It would be ships.** Transports, convoys, blockades and naval battles would do the work of rockets, under their names.

## What in the mod would need work

24 test files that list regions, run on a scratch copy with the Moon added: 18 failed, 1,166 passed, 6 skipped.
The tables behind the failures: demographics towns, planned capital, local climate, journal map continents, seabed basins,
region area, demographics regions, grid sea reach. About 28 other places loop over every state (demographics, climate,
monuments, private actors, construction, culture merge, UN justice) and would treat the Moon as ordinary land.

Cost: the Demographics yearly pass is about 33 ms a state under the profiler, which inflates script about 3 times. Ten
more states are about 1.5% more of the per-state work. The per-state cost is not the obstacle.

## Not tested

Whether the game loads the changed map; whether an old save opens with it; whether ports, markets and armies work through
the canal; whether two countries get a front on the Moon; how any of it looks.
