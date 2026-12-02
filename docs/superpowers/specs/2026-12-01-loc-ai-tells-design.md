# Localization AI-tells screen: design

**Status:** approved by the owner, 2026-12-01. The owner chose the approaches below in conversation and approved the design with the calls marked *(my call)*, which are the designer's.

## Why

Most of the mod's English text is drafted by language models. The house style (`docs/guides/loc_style_guide.md`, adopted 2026-11-09) bans the habits that make such text read as machine-written, and two lints (`scripts/analysis/check_loc_style.py`, `scripts/analysis/flavor_forms.py`) catch the habits a word list can catch. Three gaps remain:

1. **Patterns that only show across many texts.** "The world held its breath" is fine once and a tell in six events. No tool looks across texts for a repeated phrase, a repeated closing line or a repeated sentence shape. The style guide says the kicker (a last line built to land) "cannot be" machine-checked; a corpus view of final sentences is the first real attempt.
2. **The word lists are hand-kept.** The community keeps Vale packages of AI tells, built from Wikipedia's "Signs of AI writing", and updates them as models change. The mod should pick those updates up without someone re-reading them by hand.
3. **Old text that would fail if it were new sits silently in a baseline.** `loc_style_baseline.txt` holds 312 findings that predate the guide. Nobody is prompted to look at them.

The goal is a cheap, mostly automatic screen for the egregious cases, not a perfect detector.

## Goals

- **Layer 1, single-text rules.** The existing lint plus rules loaded from vendored Vale packages. A rule that hardly ever fires on vanilla's text fails CI on *new* text, as the lint does today (ratchet and baseline).
- **Layer 2, corpus report.** A script that compares the mod's text with vanilla's, like for like, and lists what the mod does far more often: repeated phrases, repeated openings and closings, sentence shapes, punctuation habits. It never blocks anything.
- **Layer 3, review.** A step in the nightly audit works through what layers 1 and 2 surface on existing text, a few items a night. A real problem becomes a GitHub issue, or a comment on the open issue that already covers that pattern. A false alarm is recorded so it does not come back.
- **Tested both ways.** Against vanilla's English text for false positives, and against known-bad text (the packages' fixtures, Wikipedia's examples, and the mod's own pre-rewrite text) for recall.
- **A monthly scheduled Claude task** that pulls the Vale packages' updates, re-measures each rule against vanilla, checks Wikipedia's page for new tells, and opens a PR.

## Non-goals

- Other languages. English only; translations are trusted to follow the English.
- Rewriting the flagged text. Issues drive that work, done with the `event-text` skill.
- Reviving the whole nightly audit (its other seven checklists, the headless wrapper, the Windows scheduled task). That is the next project. This one adds only the loc-style step and fixes the localization checklist's style lines, and its review step runs through the existing `nightly-audit` skill until the schedule is back.
- Judging whether a sentence is particular or whether a game could make it false. Those stay the writer's (the guide, § "What the machine checks").

## Anti-goals

What would make this a failure even if it works:

- **Blocking a PR over old text.** Existing text never fails CI; only new text meeting a gating rule does.
- **Flagging vanilla's plain prose.** Vanilla is the definition of acceptable. A gating rule that fires often on vanilla is wrong for this mod, whatever the package says.
- **A second way to mark a deliberate use.** Single-text hits keep the one `# REVIEWED YYYY-MM-DD (loc_style): why` comment on the loc line.
- **Alert fatigue.** Hundreds of issues nobody acts on, or the same false alarm re-reviewed every night.
- **Counting the mod's own subject matter as a tic.** "The launch window" in six space-race events is vocabulary, not a habit.

## Constraints

- **CI has no game.** Vanilla's English text is committed in `vanilla_parsed/localization_english.json` (108,217 keys, a key-to-value dict, version 1.15.2). Everything here reads that, never `~/src/vic3`. Vanilla has about 2,300 each of event titles, descriptions and flavor texts, about 5,000 options, 7,100 `_desc` and 3,400 `_tt` keys.
- **Mod scope** is what `check_loc_style.py` already scans: `localization/english/te_*_l_english.yml` without generated files, `te_unused` and debug keys. Reuse its `prose()` (data calls, spliced keys and formatting codes replaced by a neutral token) and `mod_state.split_loc_line`.
- **Python 3.11 and 3.12**, stdlib plus `pyyaml` (already in `requirements.txt`). No Vale binary.
- **Licenses.**
  - [`krishnasunkam/vale-ai-tells`](https://github.com/krishnasunkam/vale-ai-tells) (package `AiTells`, 17 rules) is MIT.
  - [`ammil-industries/vale-signs-of-ai-writing`](https://github.com/ammil-industries/vale-signs-of-ai-writing) (package `signs-of-ai-writing`, 21 rules, built from Wikipedia's page) is CC BY-SA 4.0. So is Wikipedia's page.
  - The mod is MIT. *(owner confirmed, 2026-12-01)* Vendor each package in its own directory with its `LICENSE` and a source note, unmodified; the CC BY-SA files stay under that license as separate data files. Our loader is our own code. A fixture quoting Wikipedia's examples is likewise its own file with attribution.
  - `ydistri/vale-ai-writing` has no license and is not used.
- **Rule types.** Every rule in both packages extends `existence` (a token or regex list, with `ignorecase`, `nonword`, `raw`, `exceptions` and `scope`), except `signs-of-ai-writing.Hedging`, which extends `occurrence` (`max: 2`). The loader supports those two types. A future rule of another type is reported by the sync as unsupported and can be hand-ported.
- **Style-guide conflicts.** Some package rules contradict the house style and must be restricted or off. For example, `AiTells.Dash` flags every em dash, but the guide allows one in an attribution line (`— Lead Propulsion Engineer`) and in cut-off speech. `ColonOveruse` would flag every "Label: value" tooltip line. And `CodeToken`, `FilePath`, `UTMParameters` and `CitationArtifacts` target documents, not game text.

## Approaches

Three decisions, each picked by the owner (2026-12-01).

**Layer 1: how to take Vale's rules.**
- (a) Copy them by hand into `check_loc_style.py`'s word lists. Least new code, but every update is a judgment job.
- (b) Vendor the packages' YAML and have the lint read it, with a table in the repo switching each rule on or off and recording its vanilla rate.
- (c) Run the real Vale binary. Ruled out: a new binary in CI, a second suppression mechanism and a second baseline.

**Chosen: (b).** Updates become mechanical (fetch, re-measure, PR), and the decision per rule is recorded beside its evidence.

**Layer 2: what counts as "too repeated".**
- (a) Fixed counts: flag a phrase or ending found in N or more texts. Simple, but flags ordinary wording.
- (b) Relative to vanilla: flag what the mod does far more often than vanilla, within the same kind of text, above a floor.

**Chosen: (b).** Vanilla's rate is the false-positive guard, built in.

**The monthly update.**
- (a) A GitHub Actions cron. Free and deterministic, but it can only sync.
- (b) A monthly scheduled Claude task. It runs the same deterministic sync, then reads changes to Wikipedia's page and the latest layer-2 report, and proposes new rules with evidence.

**Chosen: (b).** New models bring new habits, and spotting them needs judgment.

**How findings flow (owner, 2026-12-01).**
- New text that breaks a gating rule fails CI.
- Everything on existing text, and everything layer 2 finds, goes to review.
- What review finds real becomes an issue, or a comment on an existing issue for the same pattern.
- Layer 3 lives in the nightly audit, which is to be revived.

## Design

### Text kinds (shared by all layers)

Classify each key, mod and vanilla alike, into the kinds of the style guide's table (§ "Each kind of text"), by key suffix and file:

- event title (`.t`), description (`.d`), flavor (`.f`) and option (`.a`, `.b`, …)
- modifier description (`*_modifier_desc`), law description (`law_*_desc`), technology description
- tooltip (`_tt`, `_tooltip`), concept description (`concept_*_desc`)
- journal entry text, notification, button, name, and other

Comparisons are always within a kind, because vanilla's mix of kinds differs from the mod's. A rule's applicability is also stated by kind: for example, a dash rule could apply to descriptions and flavor but not to names. The exact suffix map is the builder's; it lives in one module both layers import.

**Chain.** For an event key, its namespace (`banking_cycle_events`). For any other key, its loc file. Layer 2 counts *distinct chains*, not texts, as its main signal: a phrase spread over five systems is a habit, while the same phrase within one system is usually its subject.

**Vanilla's source files.** `vanilla_parsed/localization_english.json` is a flat key-to-value dict, so vanilla keys have no file today. *(my call)* `vanilla_parsed.py build` also writes a key-to-source-file map beside it, for example `localization_english_files.json`, and `check` covers its freshness. The owner's machine has the game, so the snapshot is rebuilt and committed there once, in phase 1. Until then, the chain of a vanilla non-event key falls back to its key's first underscore-separated token. That stand-in is only for local work before the rebuild; nothing ships on it.

### Layer 1: vendored rules in the existing lint

- **Vendored packages:** `scripts/analysis/vale_styles/<package>/`. Each holds:
  - the rule YAML, as fetched
  - the package's `LICENSE`
  - the package's fixtures and examples
  - `SOURCE.json`: repository, commit, date fetched
- **Manifest:** `vale_styles/packages.json` lists the packages (name, repo, path of the style inside it, license) and the date Wikipedia's page was last read for the monthly task.
- **Loader** (`scripts/analysis/vale_rules.py`): compiles `existence` and `occurrence` rules into matchers over a loc value's `prose()`. Vale's `scope` maps onto loc as follows: a value is the paragraph; sentences come from the same splitter layer 2 uses; `raw` reads the value before markup is stripped.
- **Rule table** (`scripts/analysis/loc_style_rules.json`). One entry per vendored rule:
  - `state`: `gate`, `report` or `off`
  - `kinds` it applies to
  - its vanilla rate and its mod rate (hits per 1,000 texts of those kinds)
  - a one-line reason and the date decided

  - optional local `exceptions`: extra regexes that excuse a match in context, applied after the vendored rule. *(my call)* For example, `AiTells.Dash` keeps its upstream file but is excused where the em dash opens a line (an attribution, `— Lead Propulsion Engineer`) or sits before a closing quote (cut-off speech, `"In my day —"`). The space-race chains carry attributed quotes in 40 to 50% of their flavor, so without this the rule is useless there.

  The vendored files are never edited. The sync script writes the rates and flags any upstream change to a rule that has local exceptions, so they can be re-checked. A PR sets the state.
- **Thresholds.** *(my call; the builder tunes them on the data and records the final numbers in the table's header)*
  - `gate` needs a vanilla rate at or below 5 per 1,000 texts of its kinds, and the vanilla hits read as acceptable losses.
  - A rule above that, but with a mod rate well over vanilla's, is `report`.
  - A rule that duplicates a native rule (e.g. `NegParallel` against the lint's `neg-parallel`), contradicts the guide, or targets non-game text is `off`, with the reason.
- **Integration.** `check_loc_style.py` loads the `gate` rules as extra rule ids, `vale:<package>.<rule>`. They work exactly like the native rules: same output, same baseline, same `# REVIEWED` comment.
  - Turning a rule to `gate` runs `--update --grow` once in the same PR, so its hits on old text enter the baseline. They become review material, not CI failures.
  - `report` rules never fail and never enter the baseline. *(my call)* "New text" for them means a key whose value differs from the merge base with `origin/main`, the same base `preflight.py --changed` uses (`--base` overrides it). Locally, `check_loc_style.py` prints those keys' `report` hits in a separate "worth a look" section, and preflight shows it without failing. CI skips the section. Their hits on existing text need no baseline: the review queue recomputes them each run and subtracts what is reviewed or already filed.
- **Who switches gates on.** *(my call)* Phase 1 ships every vendored rule at `report` or `off`. The gates are switched on in a separate small PR after phase 2, whose body carries the calibration table, the before/after recall numbers and the first layer-2 report. The owner reads that PR before it merges, since a new gate grows the baseline and touches every PR's CI.
- **Native structural rules** (triads, dash taglines and the like) start in layer 2. One graduates to a layer-1 `gate` rule only if its vanilla rate meets the same threshold.

### Layer 2: corpus report

`scripts/analysis/loc_corpus_tells.py` reads mod and vanilla texts (both through `prose()`), classified by kind and chain.

**Detectors (initial set).**

1. **Repeated phrases.**
   - Word n-grams, 3 to 6 words, counted once per text.
   - Dropped: n-grams that are all stopwords or that touch the markup token.
   - Overlapping n-grams collapse to the longest maximal phrase, so "held its breath" and "the world held its breath" report once.
   - Flagged when the phrase appears in at least 3 chains *(my call: the floor)* and its smoothed mod rate is at least 5× vanilla's within the kind, or it is absent from vanilla and appears in at least 4 chains.
   - The mod's own vocabulary must not dominate. Phrases whose content words all appear in the mod's names and concept titles rank last or drop out *(the builder picks the method; the requirement is the "subject matter" anti-goal)*.
2. **Closings.** The final sentence of each prose text.
   - (a) The same closing, or the same first three words of a closing ("Nobody has yet …", "For now, …"), across chains.
   - (b) Kicker shape: a final sentence at most half the text's mean sentence length and at most 8 words, after at least two longer sentences. Reported as each chain's share against vanilla's share for the kind.
   - (c) Closings that open on a stock lead ("Nobody", "No one", "Only", "Still,", "And yet", "Whether", "For now"), as a rate against vanilla.
3. **Openings.** The same first three words across chains.
4. **Sentence shapes**, each a rate per kind and per chain against vanilla's rate:
   - triads ("A, B and C" with short items), and stacked triads (two or more in one text)
   - dash or colon taglines (a clause, then "—" or ":", then a short phrase ending the sentence or forming a title, as in "Rebuild — A Nation Reborn")
   - contrast frames ("not X, but Y", "X, not Y", "isn't X. It's Y.")
   - rhetorical questions in descriptions
5. **Punctuation density.** Em dashes, colons, semicolons and exclamation marks per 100 words, per kind. A chain is flagged when it sits above vanilla's 95th percentile for the kind.

**Output.** `--json` (the queue's input) and a markdown report, both sorted by score. Each finding carries:
- a stable `id`: a hash of the detector and the normalized pattern, so it survives reordering
- detector, pattern and kinds
- chains and texts (every key)
- mod rate, vanilla rate and their ratio
- three example texts

**Modes.**
- Default: the report on today's mod.
- `--keys <key>…`: only findings that involve these keys, for a writer checking new text. The `event-text` skill gains this step.
- `--corpus <dir>`: run on another copy of the loc (a git snapshot), for the replay tests below.

**Allowlist** (`scripts/analysis/loc_corpus_allow.txt`), one line per verdict: `id`, detector, pattern, date, why. Written by layer 3 for false alarms. Allowlisted findings drop out of the queue; the report still shows them, marked.

Layer 2 is not a CI check. Its tests run in CI.

### Layer 3: review in the nightly audit

**The queue** (`loc_corpus_tells.py --queue`, or a small sibling script; the builder's call). It holds:
- (a) layer-2 findings not on the allowlist
- (b) layer-1 baseline entries, grouped by rule and loc file *(my call: today's 309 findings make about 46 groups, not 309 issues)*
- (c) layer-1 `report` hits on existing text, grouped the same way

Minus anything that already has an issue. The script makes one `gh issue list --label loc-style --state all` call, reads the marker `<!-- loc-style:<id> -->` from each body, and has an offline flag for tests.

**The selector.** `scripts/nightly_audit_select.py` has no notion of a queue: its areas come from the paths of the files it selects. *(my call)* So the loc-style review is a section of its own, outside the file budget and the per-file coverage state.
- Every untargeted run (a bare `/nightly-audit`, and the scheduled run once it is revived) appends the next N queue items by score *(my call: N = 5)*, with the review instructions below.
- `--areas loc_style` runs that section alone; `--no-loc-style` leaves it out.
- The section needs no state of its own. The queue is recomputed each run from the issues, the allowlist and the `# REVIEWED` comments, so an item the run did not reach simply comes up again.
- The skill's area table gains the row.

**The review**, for each item:

1. Read every text in it, in context, against the style guide. Decide whether the pattern is a real problem for these texts.
2. **Real, with no issue:** open one labeled `loc-style`, titled "Loc style: <pattern> in <n> texts across <m> chains". The body holds:
   - the pattern
   - the guide section it breaks
   - every key with `file:line` and its text
   - a suggested direction (no rewrites)
   - the marker
3. **Real, with an open issue:** comment with the keys it does not list yet.
4. **Real, with an issue closed as completed:** the pattern came back. Comment and reopen.
5. **Not real:**
   - a single-text hit gets the `# REVIEWED … (loc_style): why` comment on its loc line
   - a corpus finding gets an allowlist line

   Both go in the nightly run's PR, within its auto-fix cap.
6. **An issue closed as not planned** counts as "not real": add the allowlist line so the finding stops returning.

**The checklist.** `docs/audits/nightly_checklists/localization.md` drops its stale style lines (the "sardonic / wry register" and the "dialogue-dominant" flavor contradict the guide) and points at `loc_style_guide.md`. The loc-style area gets its own short checklist. The new label `loc-style` is created once.

### The monthly task

**The script** (`scripts/analysis/vale_sync.py`) is deterministic and runs locally too. For each package in the manifest, it:
1. fetches the default branch's head and compares it with the vendored commit
2. copies new or changed rule files and fixtures
3. measures each new or changed rule against vanilla and the mod, by kind
4. proposes a state by the thresholds
5. writes the calibration table: `docs/audits/loc_ai_tells_calibration.md`, generated, with a row in `docs/auto_generated_files.md`

Without changes it says so and writes nothing.

**The scheduled task** is a cloud Claude task, set up with the `schedule` skill, on the 1st of each month. It:
1. runs the sync
2. reads the revisions of Wikipedia's "Signs of AI writing" since the date in the manifest (the public MediaWiki API) and the latest layer-2 report on main
3. proposes rule-state changes, new native patterns or new detectors, each with its vanilla and mod rates
4. opens one PR, or an issue if a detector needs real code, and bumps the manifest's date

It never merges. The repository is public and the vanilla text is committed, so the cloud task needs no game and no private repo. The builder confirms the task can push a branch and open a PR.

### Docs to update

- `loc_style_guide.md` § "What the machine checks": the new rules, the report, the review loop.
- `docs/guides/python_tools.md`: the new scripts.
- The `event-text` skill: run `--keys` after writing, and read the "worth a look" section.
- `docs/audits/nightly_audit_README.md`: the new area.
- No player guide change.

## Testing

**Loader conformance.** For the rule types supported, our matcher flags what each package's own fixtures say Vale flags. Sources: `AiTells` `tests/fixtures.jsonl` (`must_flag` and its negatives) and `examples/`; `signs-of-ai-writing` `fixtures/<Rule>/test.md`. The builder reads how each package states its expected results.

**False positives (vanilla).** A CI test computes each `gate` rule's vanilla rate by kind and fails if it exceeds the threshold. So a vanilla patch, or a sync that makes a rule noisy, fails loudly instead of silently filling the baseline. For layer 2:
- **split-half:** vanilla against itself, split by chain, yields almost no findings
- **planted tics:** a vanilla sample with "the world held its breath" planted as the final sentence of 6 texts in 4 chains is flagged by the phrase and closing detectors; planted in 2 chains it is not; a planted triad-and-dash habit in one chain is flagged by the shape and punctuation detectors

**Recall (known-bad).**
- *Generic:* the packages' bad examples, and a fixture of Wikipedia's "Signs of AI writing" examples (CC BY-SA, attributed).
- *In-domain, the strongest set:* the mod's own text before and after the event-text rewrite. PR #1535 was the election pilot, and PR #1623 rewrote every chain, about 3,000 changed loc lines. The owner judged the "before" text machine-like and approved the "after".
  - Extract the pairs once into a fixture. "Before" is the parent of each PR's squash commit (#1623's is `bce801bb4`), and "after" is the commit itself.
  - Run both layers on the pre-#1623 snapshot (`--corpus`).
  - Report the share of "before" texts flagged against "after" texts, per layer and per detector.
  - Native layer-1 rules pass "after" by construction, so the interesting numbers are the new rules' and layer 2's.
  - Assertion *(my call, a floor against regressions, not a target)*: "before" texts are flagged at least twice as often as "after" texts by the new rules and detectors together.

**Unit tests.** Kind classification, sentence splitting, id stability, allowlist handling, queue building with the `gh` call mocked, sync with a fake upstream.

**What the owner sees at the end.**
- The calibration table (every rule's state with its vanilla and mod rates).
- The before/after recall numbers.
- The first layer-2 report on today's mod.

Those three are the evidence for which rules gate.

## Suggested phasing

One PR each, in order:

1. Layer 1: vendoring, loader, rule table, calibration, integration, conformance and vanilla tests.
2. Layer 2: the corpus report and its tests, including the before/after replay.
3. Layer 3: the queue, the selector area, the checklists, the label, the docs.
4. The sync script and the scheduled task.

The nightly audit's wider revival follows as its own project.

## Left to the builder

- Exact thresholds, floors and n-gram sizes, tuned on the data and recorded.
- The suffix-to-kind map.
- The sentence splitter.
- The method for discounting the mod's own vocabulary.
- File names beyond those named here.
- The report's layout.
- The issue body's exact template.
