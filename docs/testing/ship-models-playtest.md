# Ship models play-test checklist

What the next play-test should look at in the mod's own 3D ship models (GitHub issue #2228; pipeline in
`docs/guides/ship_models.md`). In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the
play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own
section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** an unmerged model by copying its folders and the fleet file (`docs/guides/ship_models.md`, "Adding a
  model" step 9), or from `main` once it has merged.
- **Getting the ships.** Each ship type needs its technology (the table in "The fleet" below); grant them from the
  console in a late start rather than playing up to them. Compare each with vanilla's ship of its class.
- **Logs.** Read `debug.log`, not `error.log`; search for `te_` model and part names (`te_destroyer_modern`,
  `te_naval_weapons_modern`, `te_ship_vfx` and so on) and `02_extra_fleet_entities`.
