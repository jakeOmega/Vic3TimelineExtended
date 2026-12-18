# Rules of War play-test checklist

What the next play-test should look at in the Rules of War law group. In-game checks do not gate a merge (CLAUDE.md,
"In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can
show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The law's enactment preview (hover the law in the Politics panel before enacting), and the country's
  infamy in the Diplomacy panel before and after the law takes effect.
- **Unlocks.** Total War needs Chemical Warfare, War Crimes Forbidden Wargaming, Humanitarian Regulations Nuclear
  Weapons and Limited War ICBMs.
- **Logs.** Read `debug.log`, not `error.log`.

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

**Charge** and **Cut** read OK (+25, −22, −40, +5, −4, in whole numbers). **Game start** is BROKEN: every country starts with 3 infamy (#1595; the start-date gate below is the change for it, re-check it there). The preview, the `infamy_generation` rule and "Law in force" were not run.

## No charge at game start or for a country made mid-game (#1595)

`te_row_charge_infamy` now charges nothing on the start date (`game_date > 1836.1.1`) or for a country holding no
standing yet, and records the standing either way; Total War stays the group's first law (owner, 2026-11-12). A monthly
backfill (`te_row_backfill_standing`, `common/on_actions/te_rules_of_war_on_actions.txt`) records the standing of the
law held by a country that has none after the start. The **Game start** row above is the check for the first half.

| Check | Expect | If it fails |
|---|---|---|
| **Self-check `row_standing_on_creation`.** **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, February 1, 1836: `path=other country=NIC standing=0`; OK in both runs that read it, 2 fixtures since 2026-12-11; `path=revolution` not yet read). Release a country (or let decolonization make one), and separately let a revolution break out; read `debug.log` within a month of each. It logs once a game per path (`path=revolution`, `path=other`), with the country, the standing recorded and the date. | `TE_SELF_CHECK OK row_standing_on_creation` for each path: the new country's first law ran `on_activate` with no standing and was charged nothing. | `BROKEN`: the engine gave it its laws silently, and the monthly backfill recorded the law it held. Nothing to fix; the no-standing gate is then idle. |
