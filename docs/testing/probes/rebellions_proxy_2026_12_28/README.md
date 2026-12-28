# Rebellions, Arm the Rebels, garrisons, Resistance: a first look

**Run on the desktop, 2026-12-28 17:27 to about 18:05 UTC:** every step done; the result is in `docs/testing/rebellions-playtest.md`.

**First run, 2026-12-28 07:49 to 08:16 UTC:** steps 1 to 6 done; no garrison was built, arms made no difference, `rr_abroad` started 67
rebellions instead of 2, and the Claude app's window came up over the game before step 7. The mod and the scripts are changed since.
Run it again whole, from a commit that holds the changes, with the Claude app minimized before `start`.

One game on the laptop, about 40 minutes, Great Britain in 1836. It answers: do the panels draw and read well, does
arming rebels work from the diplomatic menu, does the standing order build a garrison, does the Popups window work, and
does the log hold an error of ours?
Occupation stays off. It doesn't show how often rebellions come, or what the AI does with any of it.

**Before:** the coordinator's word that the laptop is ours, no game open, nobody using it, the wall charger in, Steam signed in, and
nothing else running in WSL. Read `.claude/skills/game-qa/SKILL.md` first. A `held` or a refusal that the reply's `next` does not
settle: stop and report. Nothing is deployed, so the installed mod stays as it is.

- **Memory** (after the restart): Windows' commit limit about 55 GB, 6 GB of RAM free. A limit near 37 GB can't hold this save: stop.
- **Disk:** about 9 GB free. The variant takes 0.15 GB for script and text, plus the pictures that differ, and the snapshot copies the
  autosaves. Read the free space before the build, after it and before `start`: under 6 GB, don't start. Under 4 GB during the
  game, `stop`. No autosaves are needed, so nothing here saves by hand.
- **Late start's saves** are neither loaded, copied, renamed nor deleted, and `prune` isn't run. Before `start` and after `stop`, write
  the name, size and time of every file in `save games/` to a list outside it, and compare the two: only this session's own may differ.
  The harness puts the autosaves back itself.

## Prepare (no game)

In the QA checkout, clean, on `main` with the order that pays for garrisons itself (`te_gar_level_price` is in `te_garrison_values.txt`):

    P=docs/testing/probes/rebellions_proxy_2026_12_28
    V=/mnt/c/vic3te-data/variants
    .venv/bin/python scripts/analysis/qa_build_variant.py $V/rr_build --switches $V/rr_switches --on te_reb_on --on te_proxy_war_on
    cp docs/testing/probes/new_features_2026_12_24/te_qa_open_je.gui gui/
    du -sh $V/rr_build $V/rr_switches ; df -h /mnt/c
    python3 -m game_qa doctor

## Run

    python3 -m game_qa start --permission "<his words>" --owner-confirmed-busy --slow-load 3 --unresponsive-s 120 --capture \
      --save te_qa_copy_laptoptrial_20261223 \
      --add-mod 'C:\vic3te-data\variants\rr_build' --add-mod 'C:\vic3te-data\variants\rr_switches' \
      --setup rr_home=$P/rr_home.txt --setup rr_abroad=$P/rr_abroad.txt --setup rr_list=$P/rr_list.txt
    python3 -m game_qa enter-game

1. `run-setup rr_home`, `run-setup rr_abroad`, `advance 35`, `events`, `run-setup rr_list`.
2. `read "te_reb_on = yes" "te_proxy_war_on = yes" "te_gar_on = yes" "has_journal_entry = je_te_rebellions" "te_gar_all_need" "te_gar_all_have"`.
3. `gui-show te_qa_open_je --context je:je_te_rebellions`, `hover 0.1 0.98`, `crop --settle --label rebellions`. Look for: the
   four answers with a forecast under each, the Garrisons section with two states, a figure and the standing order, no blank
   and no raw key. Scroll with `wheel` for the rest. Hover one answer, one garrison row and the order, and crop each tooltip.
4. Arm the Rebels, by hand from the menu: open a country `TE_QA_RR abroad started in` names, its diplomacy page, the action
   Arm the Rebels. Crop its tooltip and the confirmation. Confirm it. If the menu can't be worked in five minutes, say so and go on.
   Then `read "has_variable = te_px_rb_against" "te_px_rebels_on"` (yes, yes).
5. `advance 65`, `events`, `run-setup rr_list`. The months of the arms go up, that rebellion's Ground Held too, and the garrisons
   have soldiers. Crop the panel again (`je:je_te_rebellions`). `rr_list`'s `abroad` and `push` say what the arms add: over 0 in the
   armed rebellion, 0 in the other, and the armed one falls more slowly.
6. `advance 120`, `events`, `run-setup rr_list`, `selfchecks`. `gar_order_builds` should read OK by now.
7. Popups: `view set:te_popup=popup_settings`, crop: two rows of three buttons, Popup pressed in both. Click Notification in
   the second row and `read "var:te_pop_reb_start = 1"` (yes). Crop the window's button beside Map Room too.
8. Resistance: if `rr_list` names a country with it, `tag` to that country, then `gui-show te_qa_open_je --context
   je:je_te_resistance` and crop. If none does, leave it: it needs a tenth of a country occupied.
9. `selfchecks`, `stop`. Compare the list of saves. Remove `gui/te_qa_open_je.gui` and the two variant folders.

10. **Send Arms** (before step 9). `rr_list`'s `at war` lines name countries at war and how each army compares with its strongest enemy's.
   From the diplomatic menu, open one with a figure under 1 and one well over 1, neither of them bound to one of our friends' enemies.
   The action Send Arms should say what the country would answer and why ("from facing a stronger army"): yes for the first, no for the
   second. Crop both. Offer to the first, `advance 10`, `events`, and `read "has_variable = te_px_client"` (yes, only once it has agreed).

## On Jake's desktop (pickle)

Offered by Jake on 2026-12-28 (17:11 UTC). Nothing starts until he has said that his game is closed.

- The mod installed there has the changes and both switches on (`c09d4bd3f`, 15:45 UTC), so skip Prepare's variant and both
  `--add-mod`. Check first: `te_gar_level_price` is in the installed `te_garrison_values.txt`, and `te_reb_on` and `te_proxy_war_on` are
  `always = yes`. If not, stop and report: nothing is deployed for this test.
- `start --permission "<his words>" --as GBR --capture` with the three `--setup`, and no `--save`: a fresh save, one launch more if none is
  cached for this build. The laptop's slow-load, unresponsive and busy flags aren't needed. A busy graphics card is a question for Jake.
- The laptop's memory and disk limits don't apply. The rules for saves do, for all of Jake's.

## Read

From launch and again after the views: every `te_reb`, `te_gar`, `te_px` and `te_ins` line in `error.log`; `FetchData failed`,
`Unlocalized text` and `is not a valid widget` in any log; `TE_QA_RR`, `TE_REB` and `TE_GAR` lines in every `debug.log`
generation; then `python3 scripts/analysis/log_triage.py`.
