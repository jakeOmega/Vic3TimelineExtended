# Grand Monuments: several monuments in one state, play-test checklist

What the next play-test should look at for monuments that share a state (spec
`docs/superpowers/archive/specs/2026-10-13-multiple-monuments-per-state-design.md`, plan
`docs/superpowers/archive/plans/2026-10-13-multiple-monuments-per-state.md`). In-game checks do not gate a merge (CLAUDE.md,
"In-game checks: self-checks and the play-test list"): the PR landed on the offline gate and this is what only the game
can show. A fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Start a game in 1836** with the Grand Monuments rule on. France holds the Luxor Obelisk and the Dendera Zodiac, which
  are Upper Egypt's; the Obelisks of Karnak stand there already.
- **Logs.** Read `debug.log`, not `error.log`; grep `TE_SELF_CHECK` and `TE_MONUMENTS`.
- **Console.** `event te_debug_monuments.5` seeds the landmarks and trophies again (option c), `.6` is the trophy debug.
  Vic3 has no `effect` command.

## Self-checks

Logged once at the start of a game, after the seeding. Nothing logged means the premise was absent (the monument did not
stand, the owner proved wrong, or the system is off).

| Line | Means | If BROKEN, take the fallback |
|---|---|---|
| `TE_SELF_CHECK OK/BROKEN monument_piece_rejoins` | A trophy that is a piece of the standing monument (the Parthenon's marbles in Attica) reads as one, so it will rejoin it. | The cross-scope flag comparison in `gm_state_stands_for_moving` (`var:gm_landmark = scope:gm_tr_moving.var:gm_tr_landmark`) does not hold. Stage the trophy's landmark on the origin state first with `set_variable = { name = gm_tr_ret_landmark value = scope:gm_tr_moving.var:gm_tr_landmark }` (the cross-scope read `gm_tr_copy_to_state` proves) and compare same-scope, `var:gm_landmark = var:gm_tr_ret_landmark` (as `te_tax_display_values.txt` compares two variables). Do the same for the secondaries in `gm_tr_rejoins_secondary`. |
| `TE_SELF_CHECK OK/BROKEN monument_artifact_stands_apart` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z: the Luxor Obelisk reads as apart from the Obelisks of Karnak; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) | A returned artifact with a monument already standing (the Luxor Obelisk in Upper Egypt) reads as apart from it, so it will stand beside it. | The same comparison, read the other way: with both BROKEN the comparison is always false or always true. |
| `TE_SELF_CHECK OK/BROKEN gm_occupation_read` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z: a state at peace counts 96 provinces and its owner holds half of them, so an occupier can be found; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) | Logged at the first monthly pass, in a save already under way too (log triage, 2026-10-16). A monument state whose owner is at peace counts its provinces (at least one) and finds its owner holding half of them, so the trophies' occupation read works: `gm_state_tr_holds_half`, a script value's `every_province` with a saved country. Before, `random_province` ran from the state, which the engine rejects, and no occupier was ever found. | Counts no provinces: read the state's own `controller` link (`controller = $WHO$` in `gm_state_tr_occupied_by`, `controller ?= { save_scope_as = gm_tr_occupier }` in `gm_state_tr_find_occupier`), whatever it returns under partial occupation. Counts them but the owner holds under half: the script value can't see the temporary scope, so store the country on the state first (`set_variable = { name = gm_tr_who value = <country> }` in the effects, compared with `var:gm_tr_who`) and drop the trigger form, which the Carry It Off buttons read from a scripted GUI. |
| `TE_SELF_CHECK OK/BROKEN monument_least_grandeur` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z: `state=Transjordan least=15.00 expected=15.00 primary=25.00`; OK in all 10 runs that read it, 6 fixtures since 2026-12-11) | Logged once a game, at the first monthly pass that finds a state whose least grand monument stands beside its first one (2026-10-31, Clear It Away). The least grandeur the script value reads (`gm_state_least_grandeur`: an `ordered_in_list` summed in a script value, a `max` inside its `if`) equals the one effects take, and that monument's `gm_mon_least_gap`, a container's value reading its state's through `var:gm_tr_origin = { subtract = … }`, is 0. So Clear It Away shows on the right row. | `least` 0 or wrong: write the least grandeur into a state variable in the monthly pass (`gm_monument_pass`, which walks every state's list) and after every Clear It Away, Pull Down and promotion, and have both values read it. `least` right but the gap not 0: compare in the container's own scope with a variable copied onto it in the same pass. |

## Carrying off

| Check | Expect | If it fails |
|---|---|---|
| **The AI.** Let an AI occupy such a state for a few years. | It carries off a monument now and then, any one of them. | |

## Panels

| Check | Expect | If it fails |
|---|---|---|
| **A civil war.** Have a civil war's winner take such a state. | The rows are back within a month (the pass rebuilds the lists). | Rows missing for good: check `gm_mon_lists_written`. |

## Civil wars (2026-10-25, #1136)

A civil war's winner takes over the monuments the loser raised at the win, wherever they stand
(`gm_repair_after_civil_war`), because the loser is deleted within about two weeks and nothing can name it after that.

| Check | Expect | If it fails |
|---|---|---|
| **A late arrival.** Let a revolution win in a country whose regime or Grand Shrine monument stands in a state a third country holds (conquered before the war). Wait until the loser is gone (about two weeks; `scripts/analysis/save_country_probe.py` shows when), then take that state back by treaty or peace deal. | The monument is the winner's own: a shrine is not heritage, and a regime monument is contested only if its message doesn't fit the winner's laws. The state's `gm_raised_by` names the winner. | A shrine turned heritage or a fitting monument contested: the raiser was not rewritten at the win. Check that `TE_CIVIL_WAR: the loser resolves at on_civil_war_won and is dead` was logged. |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

`gm_occupation_read`, `monument_piece_rejoins` and `monument_artifact_stands_apart` OK.
