# Probe: the privatize popup (screenshots for a UI critique)

This is the same session setup as `README.md` in this folder: deploy `main` once the popup PR has merged; use the fresh 1836 BEL fixture with `--switch-rule te_private_actors_rule=te_private_actors_enabled`; give `--setup pzp_prep=/tmp/pzp_prep.txt --setup pzp_read=/tmp/pzp_read.txt` and start with `--capture`, so the see-through console doesn't cover the firm list. Then run `enter-game`, `advance 35`, and `run-setup pzp_prep` (check that it logs `init=1`).

Shots are full-resolution crops of the popup (`crop`, or `profiler-roots --as-shown --box`), with the cursor parked except where a hover is wanted. Name them as below and push them to an orphan branch, `qa/pzp-popup-<round>` (round 2 also: P1, P3 and P9 again, and hover each term), folder `popup/`.

1. **P0_page**: on John Cockerill's page in the Private Actors window, the "Privatize to This Firm" section with its one Privatize button.
2. **P1_open**: click Privatize. The popup opens over the window, showing the intro, "Government Buildings" with two rows (each with a building icon, "Steel Mills in Wallonia" or "Tooling Workshops in Flanders", and the government's levels), and the hint to choose one.
3. **P2_row_hover**: hover a row (its tooltip).
4. **P3_picked**: click the steel mill row. It lights up, and Terms (Sell, Discount, Grant, with Sell lit), Levels (- n + "of N the firm can take") and the preview lines appear.
5. **P4_discount**: click Discount. Then **P5_grant**: click Grant (the Favor line should appear, and the pay line should read "pays nothing").
6. **P6_stepper**: on Sell, click - twice, then shift-click +. Shot the levels and preview after each step, and hover - and + once each.
7. **P7_confirm_hover**: hover Confirm.
8. **P8_after**: click Confirm. The popup closes. Then run `run-setup pzp_read`, and take a shot of the page's ledger (Recent).
9. **P9_disabled**: reopen Privatize and pick a row the firm can't afford on Sell (after the purchase, or by choosing Sell on the mill again). Shot Confirm grayed, then hover it for its reason.
10. **P10_escape**: press Esc. The popup closes and the window stays open.

**Report** the shot paths, the `TE_PZP` lines, the `selfchecks` output, any error.log lines that name `te_pa_pz` (with `wc -l` taken before and after the session's clicks), and anything that drew wrong: a missing icon, a raw key, text overflowing, a row that doesn't light up, or a preview figure that didn't follow a click.
