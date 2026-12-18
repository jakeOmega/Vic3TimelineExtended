# Cultural Hegemony play-test checklist

What the next play-test should look at for the Cultural Hegemony panels after the 2026-10-27 GUI and localization audit
(CH-1 to CH-15, `docs/audits/gui_audit/hegemony_covert.md`). In-game checks do not gate a merge (CLAUDE.md, "In-game
checks: self-checks and the play-test list"): the branch landed on the offline gate, and these are the things only the
game can show. Strike a fixed item through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Console harness:** `event te_debug_ch.1` (Ministry of Culture, a funding cap and three programs running; us at rank
  1; us outside the top ten; an empty slot 5; the Ministry repealed). Each helper rebuilds the board
  (`ch_board_rebuild`), so the table follows at once.
- **Board rows:** the board fills at the first recount after the update (about six months, or the end of a war). On an
  older save, the table is replaced by "The board fills at the next recount." until then.
- **Logs.** Read `debug.log`, not `error.log`. Search `TE_SELF_CHECK` for the self-check below, and `Failed to fetch
  variable` and `Data error in loc string` for anything the panel's new reads get wrong.

## Self-checks

| Line | Means | Fallback if BROKEN |
|---|---|---|
| `TE_SELF_CHECK OK ch_board_rows` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z, January 2, 1836: `ranked=99`; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) | At the first recount with a leader, the board store (`ch_board_store`) holds the leader's row and its capital. | — |
| `TE_SELF_CHECK BROKEN ch_board_rows` | A leader with a capital is ranked, but the store lists no row for it, so the table draws nothing. | Restore the ten fixed rows of before (`ch_board_row_sgui` and `ch_board_row_N`, in git history before CH-2) and keep the head; or write the rows on each player's country instead of a parentless store, as `ch_leaders_display_write` writes the seats. |
| `TE_SELF_CHECK OK ch_art_market` | At the first census with two markets of different GDP, `ch_art_market_gdp` read in a country of another market than the census caller's is that country's own market's GDP (`got` = `own`). The fine-art import correction divides by the right market. | — |
| `TE_SELF_CHECK BROKEN ch_art_market` | It is not: `prev` in the value's `every_country` limit is not the country the value is read in. `got` = `caller` means it is the country that ran the census, as `root` was before 2026-12-18. | Compute the correction in the census instead: in the sweep, save the country (`save_temporary_scope_as`), sum its market's GDP into a country variable with an `every_country` matched on the saved scope, and have `country_fine_art_production` divide by that variable when it is set. |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

`ch_board_rows` OK (`ranked=70`).

## Milestones tried only where they could pass (#1724)

The entry's monthly pulse tries `cultural_hegemony.8` once the cached share (`var:ch_total`) reaches 5, and `.9` only for the leaderboard's #1. Both events still check the live share.

| Check | Expect | If it fails |
|---|---|---|
| **The 10% milestone.** A game where a country's share passes 10% (or read `has_variable = ch_total` and `var:ch_total` on a country above 10). | `cultural_hegemony.8` within two months of the share passing 10%. | No event while `var:ch_total` reads 10 or more: the gate's `var:ch_total >= 5` isn't evaluated as written; read it with `read "var:ch_total"` on that country. |

## The Technocratic Movement (2026-12-04)

The movement and its creation weight: `cultural_hegemony.md` § The Technocratic Movement. Each check reads a figure the console prints; none needs the harness.

| Check | Expect | If it fails |
|---|---|---|
| **How rare without a technocratic power.** An observer run to 1950 in which no major power enacts Technocracy (read `global_var:ch_ideology_technocratic_share`, 5 or less throughout). Switch the movements probe on (`te_mv_probe_on = 1`, `docs/testing/movements-probe.md`) and count living `movement_technocratic` movements at 1900 and at 1950: the `TE_MV_LONG formed` lines with `type=46`, less the `disbanded` lines with `type=46`. | A handful at most in 1900 and few in 1950, fewer than the positivists in Catholic countries; the movement is a soft cap, so some may form. | Many in 1900: the cap is too soft. Lower `te_tcm_pop_floor` (0.6) first, then `te_tcm_base_weight`. None at all by 1950 even under a later technocratic power: raise them. |
