# Laptop game: the monetary fund (PR 3614), one game, about 25 minutes

Play-test items 84 and 85 of `docs/testing/organizations-playtest.md`; the system is `docs/systems/mod_systems/monetary_fund.md`.

## Result (run 2027-01-02, commit 1ef975fa, the laptop)
Loaded in 7 min 24 s, 50.6 GB at most. All nine steps were right but for the first line below, no script error named `te_io_`, and both self-checks were OK.
- The borrower took one of the three lenders' places (France had paid in second most), so Belgium, fourth, got no rights. Mended since: `te_io_rf_top_lender`.
- France got 1% of its GDP at once, the vote came seven weeks later, the second part half a year after the first. Two treaties were made and both were gone in the month the debt was cleared.
- Italy, put in default by script with a debt of 1.05 of its limit, was rescued five days later, was in default again two weeks on, and restructured its debt. It didn't go bankrupt.
- Britain's relations with France fell from 85 to 78 around the repayment and Italy's stayed at 55, so the treaty's end is probably not why.
- Not seen: ten years of repayment (the debt was cleared by script), the review from the third part on, breaking off, and the button that opens the window (the console covers it).

**Permission, Never, Before launching, and what counts as hung:** as in `../space_agency_2027_01_01/README.md`, but its "ORDER", its branch and its launch without debug mode don't apply. Write nothing to the installed mod. Read `.claude/skills/game-qa/SKILL.md` first.

## Build
In `~/src/Vic3TimelineExtended-qa` (`git status` first; uncommitted work there: use a separate worktree), fetch `claude/project-thread-594u8x` and check it out detached. It is main cf91e975 plus this folder.
1. `.venv/bin/python scripts/analysis/qa_build_variant.py /mnt/c/vic3te-data/variants/fund`
2. `python3 companions/late_start_1946/tools/build_mod.py /mnt/c/vic3te-data/variants/fund_1946`
3. `python3 scripts/analysis/qa_see_through_console.py /mnt/c/vic3te-data/variants/fund_console`
4. `*_1957.4.1.v3` from `C:\vic3te-data\nuclear_war_save_1957` copied into `save games` as `te_qa_copy_fund_19570401.v3`; `cmp` the two. Never load the file itself.

## Start
`python3 -m game_qa start --permission "..." --as FRA --slow-load 3 --owner-confirmed-busy --unresponsive-s 120 --capture --wake-screen --save te_qa_copy_fund_19570401 --add-mod 'C:\vic3te-data\variants\fund' --add-mod 'C:\vic3te-data\variants\fund_1946' --add-mod 'C:\vic3te-data\variants\fund_console'` and one `--setup NAME=FILE` for each `.txt` file here (nine). Drop `--capture` or `--wake-screen` if the verb refuses it.

## Steps
France is the player's country and the borrower; Britain founds; Italy and Belgium are members. After every `advance`, read debug.log for `QA `, `TE_ORGANIZATIONS` and `TE_SELF_CHECK`, and error.log for `te_io_`.

| # | Do | Right if |
|---|---|---|
| 1 | `prep`, `found`, `advance 2`, `look` | members=4, and nobody left at once |
| 2 | `fill`, `advance 35`, `look` | `has` and `accounts` are equal within 1%; votes follow the accounts; places 1 to 4; cheaper credit on all, largest contributor on one |
| 3 | `owe_fra`, `advance 2`, `look` | France's debt between 0.75 and 1 |
| 4 | France's Diplomacy panel, Overview, the button at the foot, the fund's page. Picture. Hover the seven terms and both buttons. Press two terms, one of them Investment Rights. Picture. `wc -l` of error.log, half a minute with the page open, `wc -l` again | no raw keys, no blanks, the buttons fit; the picked terms look pressed; not more than a few new lines |
| 5 | Press Ask for a Rescue (can't: `ask`, and say why), `look` | `fund_rescue`; parts=6; France got about 1% of its GDP; the cash fell by as much and `lent` rose; term modifiers on |
| 6 | `advance 100`, `look`; if France is asked for a vote, leave it | `fund_agreed`, rights to up to three countries, a TREATY line for each, and a month later `TE_SELF_CHECK OK io_fund_rights`. `fund_refused`: a finding, with each member's votes and relations; go on with 8 |
| 7 | `pay_off`, `advance 95`, `look`, picture of the page | `parts=5`, a second part paid, both budget figures of France still right; `TE_SELF_CHECK OK io_fund_accounts` |
| 8 | `clear`, `advance 40`, `look` | `fund_repaid`; France owes nothing, no term is left, no TREATY line, and the lenders' relations are no worse than in step 7 |
| 9 | `owe_ita`, `advance 45`, `look` | Italy in default, and `fund_rescue` for Italy within about a week of it, before any bankruptcy |

If time runs short: 2, 4, 5, 6 and 8 matter most.

## End
`stop`, always. Copy debug.log and error.log out of the run folder first. Report each step's numbers, every distinct error line that names `te_io_`, the peak of memory, and the pictures. Then remove only what this check made: the three variant folders and `te_qa_copy_fund_19570401.v3`. Tell the coordinator that the laptop is free.
