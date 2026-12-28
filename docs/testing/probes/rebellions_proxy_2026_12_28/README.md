# Rebellions, Arm the Rebels, garrisons, Resistance: a first look

One game on the laptop, about 40 minutes, Great Britain in 1836. Not run yet. It answers: do the panels draw and read well, does
arming rebels work from the diplomatic menu, does the standing order build a garrison, does the Popups window work, and
does the log hold an error of ours?
It doesn't show how often rebellions come, or what the AI does with any of it.

**Before:** the coordinator's word that the laptop is ours, no game open, nobody using it, the wall charger in, Steam signed in, 6 GB
of memory free, nothing else running in WSL. About 9 GB of disk is free: check it before the launch and stop under 5. Leave
the pending Windows update alone. Late start's saves stay as they are. Read `.claude/skills/game-qa/SKILL.md` first. A `held` or a
refusal that the reply's `next` does not settle: stop and report. Nothing is deployed.

## Prepare (no game)

In the QA checkout, clean, on a commit with this folder:

    P=docs/testing/probes/rebellions_proxy_2026_12_28
    V=/mnt/c/vic3te-data/variants
    .venv/bin/python scripts/analysis/qa_build_variant.py $V/rr_build --switches $V/rr_switches --on te_reb_on --on te_proxy_war_on
    cp docs/testing/probes/new_features_2026_12_24/te_qa_open_je.gui gui/
    python3 -m game_qa doctor

## Run

    python3 -m game_qa start --permission "<his words>" --owner-confirmed-busy --slow-load 3 --unresponsive-s 120 --capture \
      --save te_qa_copy_laptoptrial_20261223 \
      --add-mod 'C:\vic3te-data\variants\rr_build' --add-mod 'C:\vic3te-data\variants\rr_switches' \
      --setup rr_home=$P/rr_home.txt --setup rr_abroad=$P/rr_abroad.txt --setup rr_list=$P/rr_list.txt
    python3 -m game_qa enter-game

1. `run-setup rr_home`, `run-setup rr_abroad`, `advance 35`, `events`, `run-setup rr_list`.
2. `read "te_reb_on" "te_proxy_war_on" "te_gar_on" "has_journal_entry = je_te_rebellions" "te_gar_all_need" "te_gar_all_have"`.
3. `gui-show te_qa_open_je --context je:je_te_rebellions`, `hover 0.1 0.98`, `crop --settle --label rebellions`. Look for: the
   four answers with a forecast under each, the Garrisons section with two states, a figure and the standing order, no blank
   and no raw key. Scroll with `wheel` for the rest. Hover one answer, one garrison row and the order, and crop each tooltip.
4. Arm the Rebels, by hand from the menu: open a country `TE_QA_RR abroad started in` names, its diplomacy page, the action
   Arm the Rebels. Crop its tooltip and the confirmation. Confirm it. If the menu can't be worked in five minutes, say so and go on.
   Then `read "has_variable = te_px_rb_against" "te_px_rebels_on"` (yes, yes).
5. `advance 65`, `events`, `run-setup rr_list`. The months of the arms go up, that rebellion's Ground Held too, and the garrisons
   have soldiers or are being built. Crop the panel again.
6. `advance 120`, `events`, `run-setup rr_list`, `selfchecks`. `gar_order_builds` should read OK by now.
7. Popups: `view set:te_popup=popup_settings`, crop: two rows of three buttons, Popup pressed in both. Click Notification in
   the second row and `read "var:te_pop_reb_start = 1"` (yes). Crop the window's button beside Map Room too.
8. Resistance: if `rr_list` names a country with it, `tag` to that country, then `gui-show te_qa_open_je --context
   je:je_te_resistance` and crop. If none does, leave it: it needs a tenth of a country occupied.
9. `selfchecks`, `stop`. Remove `gui/te_qa_open_je.gui`.

## Read

From launch and again after the views: every `te_reb`, `te_gar`, `te_px` and `te_ins` line in `error.log`; `FetchData failed`,
`Unlocalized text` and `is not a valid widget` in any log; `TE_QA_RR`, `TE_REB` and `TE_GAR` lines in every `debug.log`
generation; then `python3 scripts/analysis/log_triage.py`.
