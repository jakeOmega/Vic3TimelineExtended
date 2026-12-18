# All Goods tariffs play-test checklist

What the next play-test should look at in the Market panel's All Goods rows, which set one import or export level on
every tradeable good at once. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the
play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own section,
newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** Market panel, Trade tab, on your own market: the two All Goods rows sit above the goods list, and
  each good's own import and export bars below them show the level that took. Tick "Show All" to see goods with no
  trade.
- **Benches.** A market owner on Protectionism (every level allowed), one on Free Trade (no tariffs), and a junior
  partner in a customs union. For the treaty check, sign a No Tariffs article on one good with another country, as the
  source.
- **Logs.** Read `debug.log`, not `error.log`.

## The rows (2026-10-17)

The rows are `gui/te_bulk_tariff_widgets.gui`; each button is a scripted GUI
(`common/scripted_guis/te_bulk_tariff_sguis.txt`) that calls `set_<direction>_tariff_level` for each good of the Tax
Code's customs catalog (`te_bulk_tariff_effects.txt`). The engine's per-good buttons check ownership, the trade policy, a
treaty and a cooldown; the script setter is not known to, so the scripted GUIs restate the first three and keep their
own cooldown (`te_bulk_tariff_triggers.txt`). Offline, `test_bulk_tariffs.py` pins the goods list, the 14 scripted GUIs,
the gates and the loc; the checks below are what only the game shows.

| Check | Expect | If it fails |
|---|---|---|
| **Treaty.** With a No Tariffs article on grain as its source, set Imports to Maximum Tariffs, then to Maximum Subventions. | Grain keeps its level for the tariff, and takes the subvention. | `te_bulk_tariff_barred` did not match the article: check `source_country` against the article's direction in the Diplomacy panel. |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

"Days left" and the two timed variables OK: 91 on the day of the set, 81 ten days on with the grace gone, 57, 41, and the cooldown gone on day 91. Whether each good's level took was not read.
