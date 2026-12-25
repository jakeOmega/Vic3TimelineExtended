# Political Violence: an attack, a foiled plot, the switch, the card

One check on the owner's laptop, one game, about 30 to 40 minutes. The panel itself was seen on 2026-12-24
([the first look](../new_features_2026_12_24/README.md)). This one answers:

1. Does an attack come out of the system's own month, and do `te_ct.1` and `te_ct.2` show their picture, text and options?
2. Turned off in a running game, is everything gone within a month, and does it come back when it is turned on?
3. Do the National Politics card and the Help page draw?

It does not show how often attacks come in play, or what AI countries do: that is for the long AI run.

**Before:** the coordinator's word that the laptop is yours, no game open, nobody using it, the wall charger in, Steam
signed in. Read `.claude/skills/game-qa/SKILL.md` first. A `held` or a refusal that the reply's `next` does not settle:
stop and report. Nothing is deployed.

**The laptop's marker:** `C:\vic3te-data\laptop_free.txt` exists only while the laptop is free. If it is missing, or a game is
open, stop and report. Delete it just before the launch, and write it again once `stop` has restored everything.

## 0. Prepare (no game)

In the QA checkout, clean, on a commit that has the Political Violence game rule (PR 3042) and this folder:

    P=docs/testing/probes/political_violence_2026_12_24
    V=/mnt/c/vic3te-data/variants
    .venv/bin/python scripts/analysis/qa_build_variant.py $V/ct_build
    python3 $P/ct_switch.py $V/ct_build $V/ct_switch
    cp docs/testing/probes/new_features_2026_12_24/te_qa_open_je.gui gui/
    python3 -m game_qa doctor

## 1. Start

    python3 -m game_qa start --permission "<his words>" --owner-confirmed-busy --slow-load 3 --unresponsive-s 120 --capture \
      --as GBR --add-mod 'C:\vic3te-data\variants\ct_build' --add-mod 'C:\vic3te-data\variants\ct_switch' \
      --setup ct_groups=$P/ct_groups.txt --setup ct_attack=$P/ct_attack.txt --setup ct_attack_late=$P/ct_attack_late.txt \
      --setup ct_foil=$P/ct_foil.txt --setup ct_off=$P/ct_off.txt --setup ct_on=$P/ct_on.txt

As written it makes a new game first (two loads). To save one, look in `save games/` for a `te_qa_fixture_<key>.v3` from
2026-12-24's second look and add `--save te_qa_fixture_<key>`: it has Private Actors on, and as it is older than the
game rule it also shows whether an older save runs the system. The country is Great Britain.

Keep `gui_load_errors` and `rules.settings` from the reply: Private Actors must be enabled. Then `enter-game`, `advance 35`.

## 2. The entry

    read "te_ct_on" "has_game_rule = te_political_violence_enabled" "te_pa_on"
    run-setup ct_groups ; advance 35
    read "has_journal_entry = je_te_political_violence" "te_ct_v_causes" "te_ct_v_threat" "te_ct_attempt_chance" "te_ct_foil_chance"

The entry is there and causes are above 0. If not, run `ct_groups` and `advance 35` once more; if still not, report and go to 5.

## 3. The attack

1. `run-setup ct_attack`, then `events`. The log says `TE_QA_CT attack sent`, with one or more `TE_CT strike` lines before it.
   `NOT sent` after 600 tries is a finding.
2. `shot`, then `crop --settle` on the event window: the picture (a wrecked storefront), the title, the text with a state's
   name and a cause, four options. `hover` each option once and crop its tooltip.
3. `read "te_ct_v_fear" "te_ct_v_resent" "te_ct_v_ready" "te_ct_is_powers"`, `pick 1 te_ct.1` (Extraordinary Powers), the same read.
   Expected after it: Powers yes, Readiness at least 35, Resentment 10 higher.
4. `read "any_scope_state = { OR = { has_modifier = te_ct_struck_serious has_modifier = te_ct_struck_major } }"`: yes.
5. `run-setup ct_attack_late`, `run-setup ct_attack`, `events`, crop: the second picture (the aftermath). Three options
   now, since Extraordinary Powers are in force. Read `te_ct_foil_chance`, pick "Find the rest of them" (index 2: the console
   counts the hidden option too), and read it again: 10 higher.

## 4. The foiled plot

`run-setup ct_foil`, `events`, crop the window and the two tooltips. Read `te_ct_credit_now`, `pick 0 te_ct.2`, read it again: above 0.

## 5. The card and the Help page

After each: `hover 0.1 0.98`, then `crop --settle --label <name>`.

| Label | Open with | Look for |
|---|---|---|
| `card_wide` | `view clear:te_popup set:te_systems_window_wide=yes set:com_open_window=te_systems_window set:te_systems_window_tab=national_politics` | the Political Violence card with the whole panel (scroll to it); no blank, no raw key, no text ending in "..." |
| `card_side` | the same with `clear:te_systems_window_wide` | the same at 480 wide |
| `help` | `view set:te_popup=help_political_violence` | the page with its five subheadings |
| `entry` | `gui-show te_qa_open_je --context je:je_te_political_violence` | the journal entry, for comparison (on this screen open it from the journal instead) |

## 6. Off and on

    run-setup ct_off ; advance 35
    read "te_ct_on" "has_journal_entry = je_te_political_violence" "has_variable = te_ct_threat" "has_variable = te_ct_doctrine" \
         "has_variable = te_ct_hunt_until" "te_np_ct_state"

All no or 0. Crop `card_side` again: the card is gone. Then:

    run-setup ct_on ; run-setup ct_groups ; advance 95
    read "te_ct_on" "has_journal_entry = je_te_political_violence" "te_ct_v_doctrine" "te_ct_v_resent"

The entry is back, with Protection at Effort 0 (doctrine 1, the default) and Resentment 0. `selfchecks` should say OK for `te_ct_entry_return`. This turns `te_ct_on` through a global
variable, not the rule itself: that the rule feeds `te_ct_on` is step 2's read and `test_te_ct.py`.

## 7. End

`selfchecks`, `stop`, remove `gui/te_qa_open_je.gui`, write `laptop_free.txt` again. In `error.log` and `debug.log`: every line with `te_ct`, and any `Unlocalized
text`, `FetchData failed` or `is not a valid widget`; then `python3 scripts/analysis/log_triage.py`. Report what each step showed,
and keep the pictures in `C:\vic3te-data\ct-check-<date>`.

## Results

**2026-12-24, the laptop, `6b3807a66`, Great Britain, on the harness's save of that afternoon** (older than the game rule; the system ran
on it). No GUI load error, no `error.log` line naming `te_ct`, `te_ct_entry_return` OK.

- **Entry:** open after a month, 6 for the causes, Threat 36.2, attempt chance 4.3%, Foil Chance 15%.
- **`te_ct.1`:** both pictures, the state's name, the cause and the options drew as they should. Extraordinary Powers took Readiness from 0 to 35 and
  Resentment from 0 to 10, and the struck state carries its mark. "Find the rest of them" took the Foil Chance from 27% to 37%.
- **`te_ct.2`:** picture, text and both options right. "Tell the public" gave 5 Legitimacy.
- **Card, full screen, and Help page:** complete, no raw key, no cut text.
- **Off:** within 35 days the entry and the Threat, doctrine and hunt variables were gone, and the card's state read 0. **On:** back within 95 days.

Mended after it: full Readiness was stored as 99.999 and drew as 99. Noted, left as it is: the later picture's shop sign is garbled
lettering. **Not seen:** the card in the narrow side panel, the entry's own page in this build, the rule itself switched.
