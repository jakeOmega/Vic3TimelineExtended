# Tax code play-test runbook

The checks that decide whether the legislated tax code works in game, in the order to run
them. The design is `docs/superpowers/specs/2026-09-29-legislated-tax-code-design.md`
(packages 1–5) and `docs/superpowers/archive/specs/2026-10-03-tax-code-ai-and-release-design.md`
(the AI and this release). The mechanics are in `docs/systems/tax_code_schema.md`, and
`docs/testing/tax-code-capability-ledger.md` maps each check to a release scenario (its
"Evidence matrix"). The structural tests only show that the script is wired as designed;
whether the engine does what the design assumes is decided here.

## How to run a check

- **Rule.** Each check names its setting of the Legislated Tax Code game rule: *off*,
  *on* (Tax Code Enabled) or *customs* (Tax Code and Customs Enabled). Game rules are
  chosen in the lobby, so a check that needs *on* needs a new game with the rule set.
  The probe harness (`te_debug_tax*`, checks P05–P16 and the customs probe) refuses to
  arm under the rule: those checks run in a rule-*off* game.
- **Console.** Vic3's console has no `effect` command. Script runs as `event <id>`, on the
  player's country unless the check says to select another first. The tax code's console
  events are in the `te_tax_debug` namespace:

  | Event | Does |
  |---|---|
  | `te_tax_debug.1` | Activates Per-Capita Taxation over the carrier law, to test the re-assert |
  | `te_tax_debug.2` | Runs the AI step's managers and initiative now on the player's country, as if it were an AI country |
  | `te_tax_debug.3` | Logs the AI signals (ratio, debt, reserves, streaks) and the five pre-scores |
  | `te_tax_debug.4` | Sets the deficit streak to the need threshold and clears the AI cooldown |
  | `te_tax_debug.5` | Stores a package raising the wage tax one step from next month, with a 1-month expiry |
  | `te_tax_debug.6` | Makes the next monthly dispatch skip this country, so a package due then is missed |
  | `te_tax_debug.7` | Records an outside change to the wage tax, so a waiting package touching it is held as conflicting |
  | `te_tax_debug.8` | Names the capital's state for regional relief in the enacted code |

- **Logs.** Read `debug.log`, not `error.log`. Every tax-code line starts `TE_TAX`; the
  tags are listed in `docs/systems/tax_code_schema.md`, "Debug lines". Lines from player
  countries are complete; AI countries write one `TE_TAX ai_<verb>` line per action.
- **Saves.** `python3 scripts/analysis/tax_code_save_report.py <save> --country <TAG>`
  prints a country's whole code from a save (text or binary), and
  `--diff <before> <after>` compares two saves group by group. Use it for every check
  that says "save report". **Validate it once first** (part of PT-04): it was built
  before any save held the code, so two save layouts are assumed. On the first rule-on
  save, compare its report with the game for one country. If "carrier amendments" reads
  none while the code's indices are set, the amendment join is wrong; if "native tax
  level" is not medium, the medium-omission rule is wrong. Until it is fixed, read
  the save by hand rather than trust its verdicts.
- **Targeting.** The console's `event` runs on the player's country. The AI checks
  observe AI countries through their `TE_TAX ai_*` lines, and use `te_tax_debug.2` on the
  player's own country to run the same managers by hand.
- **Recording.** Copy the result cells into
  `docs/testing/tax-code-capability-ledger.md`'s evidence matrix: *passed*, *failed*,
  *unclear* or *skipped*, with the date, the game version and the log lines or save names
  that show it.

## First session: highest risk

### PT-01 One sync a day

Rule *on*. Day D: `event te_tax_debug.1` twice.
Expect on D+1 two `TE_TAX post-migration sync` lines (one per `te_tax.4`) and one
`TE_TAX sync_deferred`; on D+2 nothing changes.
The carrier law holds exactly one amendment per tax on D+1 and D+2. Also release a
country on the last day of a month: the release's sync and the 1st's processor share a
tick, and the released country must still hold one amendment per tax.
Serves S3. Result: ___

### PT-04 Game start under the rule

Rule *on*, new game.
Expect one `TE_TAX migrated` per country that isn't decentralized and none for a
decentralized one, and no `migration_discrepancy`. Spot-check migrated indices: a
Consumption-Based country at medium has consumption 5; Land-Based at medium land 28 and
consumption 5; Per-Capita at medium wage 4, land 14, head 14, consumption 5. On Jan 2
the Budget's income lines equal Jan 1's. On Feb 1 the log shows `dispatch` and `process`
and collections don't change. `event te_tax.3` twice logs nothing the second time. The
journal entry activates, the tab unlocks, and Open Budget opens the tab.
Serves S11. Result: ___

### PT-10 Civil war, both outcomes, release and transfer

Rule *on*. A revolution where each side passes a different wartime bill. Once with the
rebels winning, once with the loyalists, once with a seceder winning. Also release a
country, and cede a state named for regional relief. Save before the outbreak and after
the end, and diff the two saves with the save report.
Expect `uprising_copy` and `adopted`, the winner's code and passed bills only, the
history line "The tax code was restored after a civil war", a sync the next day, and no
drift line for the rebels' first sync. A loser's package never commences. Promises
repaired with their clocks unchanged. No "blocked" customs line the winner never had.
The released country starts with its parent's rates and no packages.
Serves S8, S9. Result: ___

### PT-11 Customs under the rule

Rule *customs*. The capability ledger's "Customs schedule in game" items 1–10: owner and
member at the start, a bill raising a level, the cooldown, a `no_tariffs` treaty, a
junior's setter (console), customs-union entry and exit, AI owners, frame cost,
unreadable goods, layout.
Expect adoption only after 4 failed monthly re-asserts, unreadable goods at the vanilla
default with no retry, `customs_lost` and `customs_gained` on market changes, and a
customs-only bill withdrawn when its market is lost.
Serves S5. Result: ___

### PT-13 AI countries legislate

Rule *on*. A ten-year observer run, then a played run with an AI neighbour in deficit.
Expect `TE_TAX ai_introduced`, `ai_passed` or `ai_withdrawn` lines from AI countries with
fiscal need, and the rates their code sets changing only on the 1st after an
`ai_passed` (native changes between 1sts are the drift the counters measure). Each
January every AI country writes a `TE_TAX ai_year` line with its drift counters, template
and streaks: record the counters' yearly change per country (owner question 2: does the
native AI keep moving its tax level?) and count the `ai_introduced`, `ai_passed` and
`ai_withdrawn` lines per country per year. A country never logs `ai_no_viable` twice in a
row for the same episode.
Serves S10, S13. Result: ___

## AI legislation

### PT-21 AI promises

Rule *on*. An AI bill that accepts a Ministry of Education or Ministry of Health promise;
let it run to the deadline.
Expect one `TE_TAX obl_deadline result=met` or `result=unmet` line per promise, for
player and AI countries alike. For an AI country short a month before its deadline,
`TE_TAX ai_obl_enacted` and the institution at the promised level on the next 1st (if
P16 shows the effect sets a target rather than a level, the promise still breaks: raise
`te_tax_ai_enact_lead_months`). Record how often the AI met a promise on its own, from
the met lines without an enactment before them. A bureaucracy or budget promise about
to break is renegotiated (`ai_renegotiated`), never broken by neglect.
Serves S6, S13. Result: ___

## Further checks

### PT-24 Relief

Rule *on*. Agricultural and regional relief; Choose States, Name, Drop; capture a named
state; `event te_tax_debug.8` (names the capital's state).
Expect only incorporated states listed and a fourth refused; Regional Tax Relief on the
named states from the 1st; a captured state loses it within a month (`relief_cleared`);
Cost to Members scaling with the population covered. Record whether agricultural relief
also reduces the rural assessment.
Serves S5. Result: ___

### PT-30 Moved capital and formations

Rule *on*. Move the capital of a country with regional relief; form Germany or Italy.
Expect the relief to stay on the states named (it follows states, not the capital); the
formed country to migrate from its taxation law with no `migration_discrepancy`.
Serves S9. Result: ___

### PT-31 Scheduler retest

Rule *on*. `event te_tax_debug.5` in January; then the same after `event
te_tax_debug.6`; `event te_tax.1` twice in one month; an extension and a permanent bill
before an existing expiry.
Expect `TE_TAX commenced` on Feb 1 and `TE_TAX sunset` on Mar 1; `skip already
processed`; a late package `held_missed`, never commenced late; the watchdog never
followed by `commenced` without `process`; December and January dates printed right.
Serves S2, S3. Result: ___

### PT-32 Base-game journal entries and Traditionalism

Rule *on*. Russia's Great Reforms, Portugal's Our Fortunate Regeneration and
Imperialism of Promise with a qualifying code; a draft levying wage tax under
Traditionalism.
Expect the entries to complete with the counts-as line in their tooltips (rule *off*: the
vanilla tooltip), and Introduce refused under Traditionalism with its tooltip line.

For the AI regression, start with a code levying wage tax, dividend tax, then both,
and enact Traditionalism. With no bill open and an income/expense ratio below
the AI raise threshold, use `event te_tax_debug.4` to set the deficit streak,
then `event te_tax_debug.2` to run the AI. Expect `ai_introduced`, with
the bill showing permanent zero rates for each prohibited tax; support may still
cause `ai_withdrawn reason=support`, but Traditionalism alone must not cause
`ai_withdrawn reason=draft`. Also test an emergency (T2's earlier due date) and a
wage or dividend tax scheduled to commence before the draft is due. With neither
tax levied in the due month, expect the AI to leave both provisions untouched.
When a repeal bill passes, verify both enacted rates become zero at commencement.
Serves S1, S11, S13. Result: ___

### PT-39 Mod and base-game content under the rule

Rule *on*. Spectrum Crunch's option A; Cultural Hegemony's law pressure; the base game's
tax negotiation option.
Expect the spectrum option to add its two modifiers and change no dividend tax (rule
*off*: the original effect); Cultural Hegemony never to pick a taxation law; the
negotiation's tax level pinned back to Medium on the 1st (a known limitation).
Serves S11. Result: ___

### PT-42 Script forms never used before in the mod

Rule *on* (*customs* for the two customs items). A watchdog sync after an expiry (a
local variable on a comparison's right side); a customs-only bill when its market is lost;
an adoption count in the history; a regional estimate (`multiply = owner.<value>`). The AI
layer's forms: `modulo = te_tax_ai_cadence_months` (a named value as the operand: if no AI
country ever introduces a bill outside an emergency, try a literal 3), the stored
`random_list` phase draw (AI countries' `te_tax.8` lines should spread over days 5, 12, 19
and 26), a local variable read inside a scripted trigger in the same execution (the
initiative's raise pick, `te_tax_pick`), the same local variable passed through a
parameter into a `limit` (`$INST$`, the picked instrument's step), the inline
`ig:<group>.ig_clout` multiply in each pre-score `te_tax_ai_cost_<key>`, and the
128-branch offer-acceptance chain's cost. Observables for the pre-score: `event
te_tax_debug.3` prints five pre-scores that are nonzero and differ by tax, and a T1 bill
then raises the taxes it ranks cheapest.
Expect each to load without a `debug.log` error and to print or do the right thing.
Serves S3, S5. Result: ___

## The light code's low dividend tax

Owner, 2026-11-15. Under the light setting a law that levies no dividend tax (Consumption-Based,
Land-Based, Per-Capita) lets the code levy one from nothing up to 5%, closed under Traditionalism
(`docs/systems/tax_code_schema.md` § "The low dividend tax"). The law collects none of it, so it
is the entry's scaling modifier `te_tax_light_levy_div`, a positive tax rate from a journal entry.
The structural tests are `test_tax_code_light_extra.py`; these are the things only the game can
show.

**It collects (owner, 2026-11-16):** "I've confirmed that dividend taxes with the light code (and
per capita taxes) appear to be working." That is PT-47's Budget line, read on `main` with the levy
declared on the entry.

### Self-checks

| Line | When it logs | OK | BROKEN | Then |
|---|---|---|---|---|
| `TE_SELF_CHECK … tax_light_div_levy` (retired 2026-11-16) | once a game under the light setting, from the third global monthly pulse: AI countries that follow their level, with the code in force and a dividend tax above nothing, in a levy group (the tax open, the entry active) and a control on Proportional or Graduated; `modifier:tax_dividends_add` against the code's rate. **Script can't measure collection**, so the Budget panel's Dividends Taxes line (PT-47) was always the check of collection | 80% or more of each group matching, 5 or more in each | 80% or more of the levy group reading 0 while 80% or more of the control matched | **Read BROKEN twice, a false negative both times.** The unattended observer game on `main` at `81b947368` (2026-11-16): `levy=0/70 matched, 70 at 0; control=5/5 matched; date=July 1, 1881`. A 1925 world on `main` at `2d26c6b5a` (the evening of 2026-11-16): `levy=0/92 matched, 92 at 0; control=31/32 matched; date=April 1, 1925`. The owner's Budget reading (above) shows the levy collected, so the read is blind to a tax rate a journal entry declares, while it sees a law's own rate (`scripting_best_practices.md`, "A Tax Rate a Journal Entry Declares Is Collected but Invisible to `modifier:`"). Its fallback, a flat country modifier from the light sync, was built as #1873 for the owner to merge or close. Retired as the row said to on a Budget line that reads it: the self-check's two files are deleted, since every game logged the false BROKEN |

### PT-48 Law changes, Traditionalism, the AI and old saves

Rule *light*. (a) With the low tax at 5%, enact Land-Based Taxation: it stays at 5%
(`light_law_changed`). Enact Proportional: the dividend tax is Proportional's rate for the tax
level and the levy is off the entry. Back to Per-Capita: it is at nothing, the range 0–5%.
(b) Enact Traditionalism on Land-Based with the low tax raised: the row hides, the tax level and
Set By follow the next day (`te_tax_light.3` from the law's activation), and the levy and the
Budget line go to zero within days. (c) Observer mode, an AI country on Per-Capita at Medium:
its Budget's dividend rate reads 5% and the save report `te_tax_en_div = 2`. (d) Switch the rule
to Disabled mid-game: the levy ends within days. (e) Load a save begun before this build: the
player's dividend row reads 0%, and after the 1st each AI country on a law without one levies 5%
from Low up (save report) and its Industrialists show the reaction to the rise, once.
Serves S14. Result: ___

## Script profiler

In the console, `Script.Profiling.Gui` opens the profiler; `Script.Profiling.Start`,
`Stop` and `Restart` control capture. The binary also carries `ScriptProfiling.Enable`
and `ScriptProfiling.Dump`, which write `logs/script_profiling.txt` with call counts
(verified 2026-10-03; the dump records triggers, script values and some effects, not events or on_actions, so read `te_tax.8` from the GUI). The profiler names files by basename only, and a
journal entry's monthly pulse appears as `event (immediate) @ <file>:<line>`. Scripted
GUI `is_shown` blocks and display values appear only while their panel is open, so note
which panels were open. (From the late-game performance work, commit 6815868c.)

## Retiring the probe harness

After the owner's probe pass, the harness is deleted in its own PR. Its files: the
`te_debug_tax*` script, GUI and loc files (`common/amendments/`, `common/laws/zz_te_debug_tax_carrier.txt`,
`common/on_actions/`, `common/script_values/`, `common/scripted_effects/`, `common/scripted_guis/`,
`common/scripted_triggers/`, `common/static_modifiers/`, `events/te_debug_tax_events.txt`,
`gui/te_debug_tax_widgets.gui`, `localization/english/te_debug_tax_l_english.yml`), and, unless
P09b or P09c passed and a customs follow-up kept them, the customs probe's registrations
(`common/modifier_type_definitions/te_tax_probe_modifier_types.txt` and its 24 loc keys in
`localization/english/te_modifiers_l_english.yml`). The tax code's own console
(`events/te_tax_debug_events.txt`, `te_tax_debug.*`) is not harness and stays.

Its hooks in production files must change with it: the Tax Probes tab in
`gui/te_systems_window.gui`; the
`te_tp_observe_controls` calls in `banking_policy_effects.txt` and
`te_monetary_arrangement_effects.txt`; the `te_tp_lock` test in both gates of
`common/scripted_guis/te_tax_native_sguis.txt`; `organize_loc.py`'s `DEBUG_TAX` category and its
tests; `scripts/i18n/translate_loc.py`'s `DEV_ONLY_FILES`; and the harness exemptions in
`test_tax_code_bypass.py`, `test_tax_code_customs.py` and `test_tax_code_state.py`.
`gui/budget_panel.gui` holds no harness mark any more, whatever
`docs/testing/tax-code-probes-extended.md`'s older list says. `te_tp_` is not unique to the
harness: the trade-partner chart's `te_tp_import_markets` and kin stay.

Saves made since #585 hold the probe carrier's law records, so PT-35 runs before and after the
deletion.
