---
paths:
  - "companions/late_start_1946/**"
  - "test_late_start*.py"
  - "docs/testing/late-start-1946-playtest.md"
---

# The 1946 start: `companions/late_start_1946/`

Loaded when you open a file of the 1946 start, a mod of its own that is played with this one. `companions/late_start_1946/README.md`
says what each folder and tool is; `docs/*_method.md` there holds the rules, figures and sources of each subject, so read the one you
are about to change.

## What the owner decided (December 23 to 27, 2026)

- **Accurate on day one, free after it.** Borders, governments, laws and technology are right for January 1, 1946. People and industry
  are right per country and as close as possible per state. "Things just need to be a good initial starting point."
- **Events in numbers for the first five to ten years, the main mod's systems after that.** By then the world has diverged.
- **No railroading.** An event checks that its history still holds (is Stalin alive and in office, are the two at war, does the country
  exist) and offers real alternatives. The first option is what happened. It waits for its cause, not for a date, where there is one: the
  Soviet bomb follows the Soviet program.
- **Every choice has a real tradeoff, taken from history.** No answer is better than another in everything its tooltip shows. Give the
  poorer one the reason people had then before making the good one worse. `test_late_start_event_sets.py` (`WEIGHED`) holds the prices.
- **Balance: find the cause before keeping a change.** Too little unemployment is better than too much. No economic bonuses for the USA.
- **Treaties of the time mostly ask partners for help** and don't bind them to a war.
- **Names stay short and are the ones used then**: "British Commonwealth", "Soviet Union".
- **Built from scratch.** The Workshop mod Cold War Era (1950) was read for its method only; nothing of its content may be used.
  Paradox's `provinces.png` never goes into the repository.

## Working on it

- **Edit `data/`, then run the tools in this order:** `build_map`, `build_nations`, `build_people`, `build_services`, `build_money`,
  `build_ties`, `build_economy` (needs SciPy, takes about a minute, and founds the companies). Forces, laws and incomes all change what
  `build_economy.py` writes. In a merge, take either side of a generated file and run the tools again.
- **Give a country a law by the name and description the player reads, not by its key.** Several keys kept an old name:
  `law_equal_inheritance` is Forced Heirship, `law_professional_navy` is Capital Fleet (`docs/nations_method.md` there has the traps).
- **A trigger added to the main mod's `te_start_date_triggers.txt` goes into this mod's copy too**, which replaces that file. So does
  anything added to `extra_history.txt`, `te_demog_start_ring.txt` or `zz_te_party_join_weights.txt`.
- **Changed English text ships in English in the other languages until it is translated again**:
  `python3 scripts/i18n/translate_loc.py --companion late_start_1946 --language <language> outdated`.
- **A new event, journal entry or AI limit gets its row in `docs/player_guide.md` there** (not a little-known law, `te_annals`: those stay a surprise), and what only the game can show goes on
  `docs/testing/late-start-1946-playtest.md`.
- **The audits don't read this folder.** Copy `common/`, `events/` and `localization/` over a scratch copy of the repository and run
  `scripts/run_audits.py` there. `mod_structure`, `orphaned_event`, `modifier_name`, `vanilla_override` and two `te_dg_frontier` lines of
  `dangling_name` fail by design; read those for anything new.
- **Something added to history can greet the player as news.** `activate_law`, `force_resource_discovery` and technologies fire the hooks of play
  (`docs/guides/scripting_best_practices.md`, "The start date is `te_past_start_date`"). `DayOneTest` in
  `test_late_start_event_sets.py` says which counterpart a new council republic, language reform or oil field lacks. So can a journal
  entry whose goal the country has already met: it opens and completes at once (Winds of Change).
- **A new country needs a flag** in `common/flag_definitions/te_late_start_flags.txt`, or the game draws a random one and logs nothing.
  `test_late_start_event_sets.py` fails on one without.
- **Every change shows only in a new campaign**, and both mods must come from the same commit (`scripts/deploy.sh` writes both).

## Script that is easy to get wrong here

- With the one-party struggles on, script that seats a leader in a party-state sets `keep_current_ruler_var` for 7 days, or the old
  leader returns (`te_ecw_seat_ruler` does it).
- `create_diplomatic_play` skips Renunciation of War, so script that opens a play tests `te_has_renounced_plays = no` itself.
- Any script that enacts a law goes past the main mod's law sweep afterwards. An event gave Britain Factory Councils, which
  Interventionism forbids; the sweep then swapped the economic law and Britain lost its steel.
- A truce stops the main mod's covert operations and proxy wars between the two countries. It doesn't stop alliances, guarantees or NATO.
- As a new game opens the engine makes up literacy, wealth and cabinets of its own and turns off methods that need electricity. Effects
  put ours back: `te_late_start_effects.txt`, `te_late_start_cabinets.txt` and `te_late_start_power.txt` in `common/scripted_effects/`.
