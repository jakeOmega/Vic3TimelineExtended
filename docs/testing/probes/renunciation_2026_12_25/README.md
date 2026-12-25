# Renunciation of War: does it stop every play?

One check on the owner's laptop, one game, about 30 minutes. Prussia, January 1836. It answers the table in
[treaty-war-goal-playtest.md](../../treaty-war-goal-playtest.md) § "Renunciation of War (2026-12-25)":

1. Once bound, is every play the engine offers refused, unification and leadership ones too?
2. Can the bound country back the defender of someone else's play, and not the country that started it?
3. Do its defensive pacts, rivalry and embargo stand?
4. Can a bound subject still seek independence?
5. Does `create_diplomatic_play` skip the rule, as the docs assume?

Then, if time allows, pictures of the Political Violence map (PR 3120).

A widget (`make_probe.py`) asks the engine's own start command for 25 plays and prints YES or no, so nothing has to be
clicked. **A "no" proves nothing unless the same cell said YES before the country was bound**: read the tables as pairs.

**Before:** the coordinator's word that the laptop is free, `C:\vic3te-data\laptop_free.txt` there, no game open, nobody
using it, the wall charger in, Steam signed in. Read `.claude/skills/game-qa/SKILL.md` first. A `held` or a refusal that
the reply's `next` does not settle: stop and report. Nothing is deployed. Delete `laptop_free.txt` just before the
launch and write it again once `stop` has restored everything.

**Not pressed:** the game's Theme button and its menus. The era theme fixes of PR 3079 show only in an era theme.

## 0. Prepare (no game)

In the QA checkout, clean, on a commit that holds this folder:

    P=docs/testing/probes/renunciation_2026_12_25
    V=/mnt/c/vic3te-data/variants
    .venv/bin/python scripts/analysis/qa_build_variant.py $V/rw_build
    python3 $P/make_probe.py $V/rw_build $V/rw_probe
    python3 -m game_qa doctor

## 1. Start

    python3 -m game_qa start --permission "<his words>" --owner-confirmed-busy --slow-load 3 --unresponsive-s 120 --capture \
      --as PRU --add-mod 'C:\vic3te-data\variants\rw_build' --add-mod 'C:\vic3te-data\variants\rw_probe' \
      --setup rw_prep=$P/rw_prep.txt --setup rw_play=$P/rw_play.txt --setup rw_bind=$P/rw_bind.txt \
      --setup rw_script=$P/rw_script.txt --setup rw_subject=$P/rw_subject.txt \
      --setup ct_groups=docs/testing/probes/political_violence_2026_12_24/ct_groups.txt

Without `--save` it makes a new game first (two loads). Keep `gui_load_errors`. Then `enter-game`.
`show NAME` below stands for: `console "gui.createwidget gui/te_qa_rw.gui NAME"`, `crop --settle --label <label>`,
`console "gui.clearwidgets"`.

## 2. Before it is bound

1. `run-setup rw_prep`, `advance 2`, `run-setup rw_play`, `advance 22`: nobody can take a side during Opening Moves.
2. `read "te_has_renounced_plays = yes" "has_variable = te_qa_s1" "has_variable = te_qa_play"`: no, yes, yes.
3. `read "has_diplomatic_pact = { who = c:FRA type = rivalry }" "has_diplomatic_pact = { who = c:FRA type = embargo }"
   "has_treaty_defensive_pact_with = { TARGET = c:RUS }"`: note each. One that is already no can't be judged later.
4. `show te_qa_rw` (label `plays_before`), `show te_qa_rw_why` (`why_before`), `show te_qa_rw_join` (`join_before`).
   There must be YES in several rows, `dp_conquer_state`, `dp_unify_germany` and `dp_leadership_germany` above all.
   Where one of those three says no, `why_before` or a `hover` on the cell gives the reason: report it.

## 3. Bound

1. `run-setup rw_bind`, `advance 2`.
2. `read "te_has_renounced_plays = yes"`: yes, a few days after signing. If not, the treaty was not made: stop here and report.
3. The three pictures again (`plays_after`, `why_after`, `join_after`). Expected: no YES left in `plays_after`; `why_after`
   says "Not bound by a Renunciation of War" in both; Support Target as before, Support Initiator no, with its reason.
   `dp_force_nationalization` counts like the rest.
4. `advance 32`, then the pact reads of 2.3: as they were. `events` and `pick 0` for any window in the way.
5. `selfchecks`: no BROKEN `renounced_plays` yet.

## 4. A bound subject

`tag BIC`, `run-setup rw_subject`, `advance 1`, `show te_qa_rw_free` (`free_before`), `run-setup rw_bind`, `advance 2`,
`read "te_has_renounced_plays = yes" "is_direct_subject_of = c:GBR"` (yes, yes), `show te_qa_rw_free` (`free_after`),
`show te_qa_rw` (`subject_after`). Expected: `dp_independence` against Great Britain is the same as before, and its
reasons never name the article as failed. Then `tag PRU`.

## 5. By script

`run-setup rw_script`, `read "is_diplomatic_play_initiator = yes"`, `selfchecks`. If the play opened, `renounced_plays` must
now say BROKEN: the docs' assumption holds and the self-check works. If it did not open, the engine asks the rule here too.

## 6. Political Violence map, if time allows

`tag GBR`, `run-setup ct_groups`, `advance 35`, `run-setup ct_groups`, `advance 35`, then `read "te_ct_on" "te_ct_v_threat"`.
`view clear:te_popup set:te_systems_window_wide=yes set:com_open_window=te_systems_window set:te_systems_window_tab=national_politics`,
`crop --settle --label card`: the map button beside the card's "?". `view sgui:te_jmap_pick_political_violence_sgui`
picks the map; press the card's button (one HUD click) to open the Map Room on it, then `click --console --input-line 0.1 0.98`
and `crop --settle --label map`. Look for rose to crimson countries, stripes on a struck state if there is one, no raw key.

## 7. End

`selfchecks`, `stop`. In the run's logs: `te_qa_rw`, `renounced`, `te_renunciation`, `te_jmap`, `FetchData failed`.
Copy the crops, `summary.md`, `steps.jsonl` and the log lines to `C:\vic3te-data\rw-check-2026-12-25`.

## Results

**2026-12-25, the laptop, this folder's first commit on `main` at `080d62ecb`, the 24 December fixture, about 25 minutes.**

- **Plays, before and after.** Yes, then no: Regime Change, Make Protectorate, Investment Rights and Humiliation against
  Denmark and Bavaria, Ban Slavery against Denmark, Conquer State and Take Treaty Port on Jutland. Still yes: none. The
  other 18, and every play against Austria (a defensive pact), were no both times. The reason shown is ours.
- **Unification and leadership plays** were closed before too (Prussia was no candidate), so they give no pair. Once bound,
  Unify Germany, German Leadership and Force Nationalization list our reason as well, so the engine asks the rule.
- **`dp_default_treaty_article`** is never possible by itself, so enforcing an article stays unseen.
- **Sides** (France against the Netherlands): support for France went from yes to no, for the Netherlands it stayed yes.
- **Pacts:** the rivalry, the embargo and the defensive pact with Russia read yes throughout, last 32 days after binding.
- **The East India Company:** independence lacks only Liberty Desire (19 of 90) before and after, and never names the
  article; Humiliation of Denmark does. All 25 plays were closed to it from the start. Signed on 6 March, the ban read no
  on the 9th and yes on the 20th.
- **By script** the play opened, and `renounced_plays` logged BROKEN, as it should.
- **Logs:** nothing of ours. The Political Violence map (section 6) was not reached.
