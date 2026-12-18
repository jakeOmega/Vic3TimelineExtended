# City-states and formable flags play-test checklist

What the next play-test should look at in the releasable city-states (`common/country_creation/te_city_states.txt`)
and the new flags (`common/coat_of_arms/coat_of_arms/te_city_states.txt`, `te_formable_countries.txt`, and ZHO in
`common/flag_definitions/te_formable_countries.txt`). In-game checks do not gate a merge (CLAUDE.md, "In-game checks:
self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each
PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The Diplomacy panel's Releasable Countries list; the map and the state panel after a release; the
  flag in the top bar and the Countries list. Console: `tag GBR` to play the holder, then release from the panel.
- **Logs.** Read `debug.log`, not `error.log`. Search it for `te_city_states`, `country_creation`, `coat_of_arms` and
  each new tag (`SGP`, `HKG`, …).

## Releasable city-states (2026-10-31)

The mechanism is vanilla's (Hamburg, Bremen, Danzig, Krakow list `provinces`), so the release itself should work. What
nobody has read in this game is how a split divides pops and buildings, and whether a city that holds a capital state's
hub province can be released cleanly. The offline estimates assume pops divide as resources do (hub provinces count
five times); the guide only claims the resource share.

| Check | Expect | If it fails |
|---|---|---|
| **A capital state's hub.** As the Ottoman Empire, release Constantinople; as the Argentine Confederation, release Buenos Aires. | The release works and the capital stays in the rest of Eastern Thrace or Buenos Aires state. | The button is greyed (the engine refuses to release a capital province) or the capital jumps elsewhere: add a `possible` guard on the releasing country's capital, or accept it. |
