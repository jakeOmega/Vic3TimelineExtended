# The features of 24 December 2026, looked at in game

One check on the owner's laptop, about 40 minutes with two loads. It answers:

1. **Does `main` load for a player?** Take the figure with `expansion_cost.py --deployed` (172.0 M tokens at `faae28c`); 222.8 M loaded and 229.7 M hung.
2. **With the seven switches on, do the new panels draw, and is the log clean?**

Nothing is deployed. The build is a variant folder over the installed mod, and the switches a second one.

**Before:** the owner's go-ahead, the laptop free (three projects share it), no game open, the wall charger in, and Steam
signed in. Read `.claude/skills/game-qa/SKILL.md` first. Any `held` or refusal the reply's `next` does not settle: stop and report.

## 0. Prepare (no game)

In the QA checkout, clean and on this branch or newer `main`:

    .venv/bin/python scripts/analysis/qa_build_variant.py /mnt/c/vic3te-data/variants/nf_build \
      --switches /mnt/c/vic3te-data/variants/nf_switches --on te_leg_on --on te_ct_on --on te_proxy_war_on --on te_fai_on \
      --on te_geoengineering_politics_on --on te_jud_landmark_docket_on --on te_solar_expansion_on
    cp docs/testing/probes/new_features_2026_12_24/te_qa_open_je.gui gui/
    python3 -m game_qa doctor

It prints how many files differ and which old ones it emptied. On a laptop mod of `db40442` and `main` at `faae28c`: 280 and 2.

## 1. The load, as a player's (no debug mode, no switches, no harness overlay)

A harness session runs in debug mode, which has loaded builds that hung for a player (#2658), so this one goes without:

    python3 -m game_qa snapshot
    python3 -m game_qa launch <id> --permission "<his words>" --owner-confirmed-busy --playset mod_only \
      --add-mod 'C:\vic3te-data\variants\nf_build' -- -gdpr-compliant -handsoff -run_until=1836.1.4
    python3 -m game_qa watch <id>        # at once, in the same long-lived shell
    python3 -m game_qa restore <id>

It starts a new game by itself and quits on 4 January. **Loaded:** the game ends by itself and its log has game dates.
**Hung:** the logs stop at the game-rules line (`Duplicated key free_construction`) for three minutes and more, then `stop --force`.
On this laptop a load takes about 5 minutes: judge by the log, not the clock. Note the time from launch to the first date.
Keep `error.log` and `debug.log` of the run. **If it hung, stop here and report.**

## 2. The panels

    P=docs/testing/probes/new_features_2026_12_24
    python3 -m game_qa start --permission "<his words>" --owner-confirmed-busy --slow-load 3 --unresponsive-s 120 --capture \
      --as GBR \
      --add-mod 'C:\vic3te-data\variants\nf_build' --add-mod 'C:\vic3te-data\variants\nf_switches' \
      --setup nf_prep=$P/nf_prep.txt --setup nf_groups=$P/nf_groups.txt --setup nf_arms=$P/nf_arms.txt --setup nf_case=$P/nf_case.txt \
      --setup nf_queue=$P/nf_queue.txt --setup nf_clear=$P/nf_clear.txt

Without `--save` it makes a new game first, on the rules last used in the lobby (see Results), so it is two loads. The laptop's old copy
(`te_qa_copy_laptoptrial_20261223`) is one load, but its rules have no contested colonies and no Private Actors.
On the laptop's 1920x1200 screen `gui-show` clicks beside the console: open those three entries from the journal instead.

Keep the reply's `gui_load_errors`. Then, paused:

1. `run-setup nf_prep`, `run-setup nf_case`, `run-setup nf_groups`, `run-setup nf_arms`, then `console "event te_jud_docket_events.2"` and `pick 0`.
2. `advance 35`. If an event window is up, `events` and `pick 0`. Then `run-setup nf_groups` again: Private Actors may have founded the organizations only now. `advance 35` once more.
3. `read` these. All but the last two should be yes or above 0:

       read "te_leg_ui_state" "te_np_lc_on" "te_np_lc_state" "has_journal_entry = je_frontier_ai" \
            "has_journal_entry = je_te_political_violence" "has_journal_entry = je_global_warming" \
            "has_journal_entry = je_cultural_hegemony" "sr_in_space_race = yes" "has_variable = te_px_client" \
            "any_country = { has_variable = te_ins_level }"

   The colonies' trade, which the monthly refresh writes: `read "sr_econ_exports_value" "sr_econ_imports_value" "has_variable = sr_econ_exports"
   "has_modifier = sr_offworld_exports" "has_variable = sr_econ_shipping_stopped"`. Expect yes to both middle ones if exports are above 0, and no to the last.
   In the Budget panel, Colony Exports is an income line of about that size; the imports are in the Space Program's Launch Capacity (`sr_earth_imports` on the building).
   The module queue: `run-setup nf_queue`, `read "has_variable = sr_mq_1_site"` (yes), `run-setup nf_clear`, the same read (no).
4. The views. After each: `hover 0.1 0.98`, then `crop --settle --label <name>`. Scroll with `wheel`, then `click --console --input-line 0.1 0.98`.
   `W` stands for `clear:te_popup set:te_systems_window_wide=yes set:com_open_window=te_systems_window`.

   | Label | Open with | Look for |
   |---|---|---|
   | `politics` | `view W set:te_systems_window_tab=national_politics` | Legislature card: seats, benches, the bill, four moves with figures. Landmark Cases: the case and the lean bar from -50 to 50 |
   | `politics_side` | the same with `clear:te_systems_window_wide` | the same cards at 480 wide: long group names fit |
   | `violence` | `gui-show te_qa_open_je --context je:je_te_political_violence` | three meters, four doctrines, the Effort stepper, a row for each cause |
   | `ai_race` | `gui-show te_qa_open_je --context je:je_frontier_ai` | three bars, the posture buttons, the status line |
   | `warming` | `view W set:te_systems_window_tab=global_warming` | Aerosol Injection's row: the goals, the effort line, the wind-down |
   | `space` | `view W set:te_systems_window_tab=space_race` | the Colonies section with two colonies, its People view |
   | `colony_old` | `view set:sr_colony_focus=valles_marineris set:te_popup=sr_colony` | the colony's page with its economy: focus, births and deaths, exports |
   | `colony_new` | `view set:sr_colony_focus=kraken_mare set:te_popup=sr_colony` | the same for a new site |
   | `map_moon`, `map_titan` | `view set:sr_surface_body=moon set:te_popup=sr_surface`, then with `titan` | the picture, readable names, a pin on each site on `map_moon` the target's mark on Shackleton's pin and no other, the row under the map after a click on a pin |
   | `hegemony` | `view W set:te_systems_window_tab=cultural_hegemony` | the models legend: a Corpocratic row and its swatch |

   One hover each on a bench's votes, a doctrine and a goal: `hover X Y`, then `crop`.
5. Shareholder Compact: from a `shot`, click the power bloc button in the sidebar and open the principle picker. The group is listed, named, and gives its reason for being closed. Skip it after five minutes.
6. If a country holds Resistance (`TE_QA_NF resistance` in `debug.log` names it): `run-setup nf_arms` for a fresh list, `tag` to it, and open `je_te_resistance` as above.
7. `selfchecks`, then `stop`. Remove `gui/te_qa_open_je.gui`.

**In the log**, from launch and again after the views: every `te_leg`, `te_ct`, `te_px`, `te_ins`, `te_fai`, `gw_aerosol`, `te_jud_lc`,
`sr_econ`, `corpocratic` and `kraken` line in `error.log`; `FetchData failed`, `Unlocalized text` and `is not a valid widget` in any log;
then `python3 scripts/analysis/log_triage.py`. Which copy of `formation.17` won (`New Location` should be `events/00_te_formation_overrides.txt`).

## What this can't show, and needs a late save

Skipped from the space colonies' list, because each needs a second country with fleets in space and a war, or a switch change in one game:
a fleet closing in on a colony with Defenses, fighting and seizing it; a blockaded colony going hungry; terraforming that survives the switch.
The module queue is checked with the switch on, though it works the same with it off: the load with the switches off has nobody at the controls.

Real figures for AI capability, haze and colonies; loss of control and superintelligence; what AI countries do with any of it; networks
abroad; treaties signed; Bitter Peace; a revolution's winner; the switches turned off again; speed late in a game. Each feature's own
list in `docs/testing/` has the steps.

## Results

**2026-12-24, the laptop, `main` at `2a0c1e3`, on the old copy.** Load 1 reached 1 January 1836 in 7 min 39 s without debug mode
and quit by itself. Load 2 had no GUI load errors and no new error from the seven features. Drew as they should: the Legislature
card at both widths, Landmark Cases, Political Violence with one cause, the AI race, Aerosol Injection, the Colonies section, the
Moon and Titan maps, Resistance. The module queue filled and cleared.
Mended after it: a lean of "-0", five "-0.0%" lines on the Nation tab, and a self-check (`hc_redirect`) that judged too early.
Not seen, for want of the rules: the colonies' economy, Colony Exports in the budget, Cultural Hegemony, organizations' causes.
The principle picker did not open (the bloc has no mandate), so the Shareholder Compact is unseen too.
Global Warming's 194 nations with a Carbon Tax are the AI answering the 3.2 degrees `nf_prep` sets.

**2026-12-24, the second look, `main` at `77cd69e`, a new game.** Drew as they should: both colonies' economy (growth, exports,
imports, the focus button), the set-all buttons, the exports as budget income, three causes of violence, the hegemony history chart.
The "-0.0%" lines are gone and `hc_redirect` reads OK. Mended after it: the shares of the political models added up to 104.6%, and the
specialty picker lacked its eighteenth row (`ch_sp_picker`). Not seen: a Corpocratic row (no country runs that model in 1836, and the
legend lists only models in use), the Shareholder Compact (no mandate), Launch Capacity on the building.
**The harness's new game takes the rules last used in the game's lobby, not the defaults:** on the laptop it needs
`--switch-rule space_race_rule=space_race_colonies_full` for the colonies' economy.
