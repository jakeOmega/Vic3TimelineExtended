# Localization AI-tells screen: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Catch machine-writing habits in the mod's English localization in three layers:
- single-text rules (the existing lint plus vendored Vale packages) that fail CI on new text
- a corpus report comparing the mod's text with vanilla's
- a nightly review that turns real findings into GitHub issues

A monthly task keeps the packages current.

**Architecture:**
- One shared module (`loc_corpus.py`) reads mod and vanilla text into `Text` records with a kind and a chain.
- Layer 1 loads Vale YAML into Python regex rules, governed by a rule table. Gating rules join `check_loc_style.py`'s existing ratchet.
- Layer 2 (`loc_corpus_tells.py`) compares rates per kind against vanilla and emits findings with stable ids.
- Layer 3 (`loc_style_queue.py`) merges findings, baseline entries and issue state into a queue. The nightly selector renders it into its prompt.

**Tech stack:** Python 3.11/3.12, stdlib plus `pyyaml`, `unittest` tests run under pytest, `gh` CLI.

**Spec:** `docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md`. Read it first; this plan argues from it.

## Global Constraints

- `PY=/home/jakef/src/Vic3TimelineExtended/.venv/bin/python`. The worktree has no `.venv`; use the main checkout's. Run tests as `timeout 300 $PY -m pytest <files> -q`.
- Python 3.11 and 3.12. Stdlib plus `pyyaml` only. No Vale binary. No f-string reusing its own quote inside braces (PEP 701 breaks 3.11).
- **English only.** Mod scope is exactly `check_loc_style.py`'s:
  - files: `localization/english/te_*_l_english.yml`, minus files matching `_generated_|te_unused_|te_debug`
  - keys: minus keys matching `^(?:te_debug|TE_DEBUG|te_tp_|te_tax_debug)`
- **Vanilla comes from `vanilla_parsed/` only**, never from the game or `~/src/vic3`. Task 2's one rebuild is the exception.
- **One suppression comment:** `# REVIEWED YYYY-MM-DD (loc_style): why`. One baseline: `scripts/analysis/loc_style_baseline.txt`.
- **Existing text never fails CI.** Only new text breaking a `gate` rule does.
- **Vendored package files are never edited.** Each package directory holds its upstream `LICENSE` and a `SOURCE.json`.
- **Numbers from the spec** (starting points; tune on data and record the final values in the rule table's `thresholds`):

  | Threshold | Value |
  |---|---|
  | Gate | vanilla rate ≤ 5 per 1,000 texts of the rule's kinds |
  | Phrase | ≥ 3 chains and ≥ 5× vanilla's smoothed rate; or absent from vanilla and ≥ 4 chains |
  | Kicker shape | final sentence ≤ half the text's mean sentence length and ≤ 8 words, after ≥ 2 longer sentences |
  | Punctuation | chain above vanilla's 95th percentile for the kind |
  | Queue items per run | 5 |
  | Recall floor | "before" flagged ≥ 2× "after" |

- **Issues:** label `loc-style`; body marker `<!-- loc-style:<id> -->`; `id` is 10 lowercase hex characters.
- **Never `POST /reload` from the worktree.**
- **Commits:** stage by path, never `-a`. End every message with:
  ```
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_019WYmDH4paHPgJV2evJXbQy
  ```
- **PRs:** target `main`. Body has a "Player guide: no player-facing change" line. Run `timeout 1500 $PY scripts/preflight.py` before each push.
- **Docs:** American English.

## Review Focus

1. **Markup in loc values.** Data calls `[...]`, splices `$key$`, `#b … #!`, escaped `\n` and `\"`. Rules and detectors read `prose()`, so nothing inside markup matches, and `\n` never reads as the word "n". Pinned in Task 1 and Task 4.
2. **Upstream regex Python can't compile** (Go/RE2 syntax such as `\p{L}`). The loader reports the rule as unsupported and the lint keeps running. Pinned in Task 4.
3. **Tiny texts.** One-word names and one-sentence options never raise, divide by zero, or produce a closing or kicker finding. Pinned in Task 7 and Task 8.
4. **Quotes and dialogue in sentence splitting.** `\"We ask for more.\" He left.` is two sentences, and an em-dash attribution line is its own sentence, not part of the quote's last one. Pinned in Task 1.
5. **No network or no git base.** `gh` is missing, unauthenticated or rate-limited, or there is no merge base with `origin/main` (a shallow clone). The queue and the worth-a-look section print a note and carry on; nothing fails. Pinned in Task 6 and Task 11.

---

## File map

| File | Responsibility | Task |
|---|---|---|
| `scripts/analysis/loc_corpus.py` (new) | `Text` record, `prose()`, kinds, chains, sentences, mod and vanilla loaders | 1 |
| `vanilla_parsed.py`, `vanilla_parsed/localization_english_files.json` | Vanilla key → source file map | 2 |
| `scripts/analysis/vale_styles/` (new) | Vendored packages, `packages.json` manifest | 3 |
| `scripts/analysis/vale_sync.py` (new) | `fetch`, `calibrate`, `update`, `wikipedia` subcommands | 3, 5, 13 |
| `scripts/analysis/vale_rules.py` (new) | Vale YAML → `Rule` objects (`existence`, `occurrence`) | 4 |
| `scripts/analysis/loc_style_rules.json` (new) | Per-rule state, kinds, local exceptions, rates, thresholds | 5 |
| `docs/audits/loc_ai_tells_calibration.md` (new, generated) | Calibration table | 5 |
| `scripts/analysis/check_loc_style.py` | Gate rules as `vale:` ids; worth-a-look section | 6 |
| `scripts/analysis/loc_corpus_tells.py` (new) | Layer 2 detectors, findings, allowlist, report | 7, 8, 9 |
| `scripts/analysis/loc_corpus_allow.txt` (new) | Layer 3 "not real" verdicts for corpus findings | 7 |
| `scripts/analysis/extract_rewrite_pairs.py` (new) | Before/after fixture from rewrite commits | 9 |
| `test_fixtures/loc_ai_tells/` (new) | Rewrite pairs, Wikipedia examples (CC BY-SA, attributed) | 9 |
| `scripts/analysis/loc_style_queue.py` (new) | Review queue and issue lookup | 11 |
| `scripts/nightly_audit_select.py` | Loc-style section, flags | 12 |
| `docs/audits/nightly_checklists/loc_style.md` (new), `localization.md` | Review checklist; stale style lines replaced | 12 |
| Tests (new, repo root) | `test_loc_corpus.py`, `test_vale_rules.py`, `test_vale_sync.py`, `test_loc_style_rules.py`, `test_loc_corpus_tells.py`, `test_loc_ai_tells_recall.py`, `test_loc_style_queue.py` | per task |

**PR boundaries:**
- PR 1 = Tasks 1–6 (on the current branch `loc-ai-tells`, with the spec and this plan)
- PR 2 = Tasks 7–9
- PR 2b = Task 10 (gates on, owner reads)
- PR 3 = Tasks 11–12
- PR 4 = Tasks 13–14

Each PR after PR 1 branches from `origin/main` once its predecessor has merged. A PR opened before then still targets `main` (`docs/guides/git_workflow.md`).

---

## PR 1: layer 1

### Task 1: the shared corpus module

**Files:**
- Create: `scripts/analysis/loc_corpus.py`
- Modify: `scripts/analysis/check_loc_style.py`. Move `prose`, `_MARKUP`, `_SIGNED_AFTER_CODE`, `loc_files`, `_SKIP_FILE` and `_SKIP_KEY` into `loc_corpus.py`, and import them back, so `cls.prose` and `cls.loc_files` still resolve.
- Test: `test_loc_corpus.py`

**Interfaces (produces):**

```python
LOC_DIR: Path                      # localization/english
VANILLA_DIR: Path                  # vanilla_parsed/
KINDS: tuple[str, ...] = ("event_title", "event_desc", "event_flavor", "event_option",
    "modifier_desc", "law_desc", "tech_desc", "tooltip", "concept_desc", "je_text",
    "notification", "button", "setting_desc", "name", "other")
PROSE_KINDS: frozenset[str]        # KINDS minus event_title, button, name, other

@dataclass(frozen=True)
class Text:
    key: str; value: str; prose: str; kind: str; chain: str
    file: str; line: int; trailing: str   # vanilla: line 0, trailing ""

def prose(value: str) -> str
def kind_of(key: str, file: str) -> str
def chain_of(key: str, file: str) -> str
def sentences(text: str) -> list[str]     # on prose; "\n" escapes are breaks
def words(text: str) -> list[str]         # lowercased word tokens; the markup token "X" excluded
def loc_files(loc_dir: Path = LOC_DIR) -> list[Path]
def mod_texts(loc_dir: Path = LOC_DIR) -> list[Text]
def vanilla_texts(snapshot_dir: Path = VANILLA_DIR) -> list[Text]
```

**Kind rules:**
- **Event keys** match `^([A-Za-z_][\w]*)\.(\d+)\.(\w+)$`. The chain is group 1. The suffix's first letter decides the kind: `t` title, `d` desc, `f` flavor; any other single letter, optionally followed by `_…`, is an option, except a suffix ending in `_tt`/`_tooltip`, which is a tooltip.
- **Other keys, by suffix** (first match wins):
  - `concept_*_desc` → concept_desc
  - `law_*_desc` → law_desc
  - `*_modifier_desc` → modifier_desc
  - `setting_*_desc` → setting_desc
  - `notification_*` → notification
  - `je_*` → je_text
  - `*_button` / `*_button_desc` → button
  - `_tt` / `_tooltip` → tooltip
  - `*_desc` in a technologies file → tech_desc
  - remaining `*_desc` → other
  - no suffix and a value ≤ 4 words → name
- **Chain for non-event keys:** the mod's loc file name, or vanilla's source file from Task 2's map. Before Task 2 lands, fall back to the key's first `_`-separated token.
- **`vanilla_texts`** reads `localization_english.json` and, when present, `localization_english_files.json`.

- [ ] **Step 1: Write the failing tests** in `test_loc_corpus.py`:
  - `test_kind_of_event_keys`: `.3.t` → event_title, `.3.d` → event_desc, `.3.d_cause_war` → event_desc, `.3.f` → event_flavor, `.3.a` → event_option, `.3.b_tt` → tooltip.
  - `test_kind_of_other_keys`: one example per rule above.
  - `test_chain_of_event_is_namespace`: `chain_of("banking_cycle_events.3.d", "te_banking_l_english.yml") == "banking_cycle_events"`.
  - `test_prose_hides_markup` (Review Focus 1): `prose('[ROOT.GetCountry.GetName] fell $em_key$ #b sharply#!')` contains no `GetName`, `em_key` or `#b`.
  - `test_sentences_with_quotes_and_attribution` (Review Focus 4):
    - `sentences(prose(r'\"We ask for more.\" He left.'))` has length 2.
    - `sentences(prose(r'\"We held.\"\n— Lead Engineer'))[-1] == "— Lead Engineer"`.
  - `test_words_skip_markup_and_escapes`: `"n"` is not in `words(prose(r"One.\nTwo."))`.
  - `test_mod_texts_scope`: keys from `te_debug` files are absent; every `Text.kind` is in `KINDS`.
  - `test_vanilla_texts_loads`: more than 100,000 records; event flavor count > 2,000.
  - The existing `test_check_loc_style.py` must still pass unchanged.
- [ ] **Step 2: Run them to see them fail.** `timeout 300 $PY -m pytest test_loc_corpus.py -q`. Expected: `ModuleNotFoundError: loc_corpus`.
- [ ] **Step 3: Implement `loc_corpus.py`** and move the helpers out of `check_loc_style.py`. The sentence splitter breaks on `.`/`!`/`?` followed by a space or end of text, outside a quote's interior; on `\n`; and before a line that opens with `—`. A closing `\"` stays with its sentence.
- [ ] **Step 4: Run the tests to see them pass.** `timeout 300 $PY -m pytest test_loc_corpus.py test_check_loc_style.py -q`. Expected: all pass.
- [ ] **Step 5: Commit** `scripts/analysis/loc_corpus.py scripts/analysis/check_loc_style.py test_loc_corpus.py`: "loc_corpus: one reader of mod and vanilla text, with kinds and chains".

### Task 2: vanilla loc source files in the snapshot

**Files:**
- Modify: `vanilla_parsed.py`
  - `build`: write `LOC_FILES_FILE = "localization_english_files.json"`, `{key: path relative to game_root}`, where a later file wins as in `ModState.add_localization`
  - manifest section `"localization_files": {"dir": LOC_REL_DIR, "file": LOC_FILES_FILE, "keys": n}`
  - `check`: add the code reason "the localization source files are not in the snapshot" when that section's `file` differs
  - add `load_localization_files(snapshot_dir=DEFAULT_DIR, *, manifest=None) -> Optional[dict]` via `_section`
- Modify: `vanilla_parsed/` (rebuilt and committed)
- Test: `test_vanilla_parsed.py`

**Interfaces:**
- Produces: `vanilla_parsed.load_localization_files()`. Task 1's `vanilla_texts` already reads the file by name.

- [ ] **Step 1: Write the failing tests:**
  - `test_build_writes_loc_source_files`: build from the existing small fixture game tree used by `test_vanilla_parsed.py`. Every loc key has a file, and the files end in `_l_english.yml`.
  - `test_check_flags_missing_loc_files_section`: a manifest without the section gets the code reason.
- [ ] **Step 2: Run them to see them fail.** `timeout 300 $PY -m pytest test_vanilla_parsed.py -q`.
- [ ] **Step 3: Implement** in `vanilla_parsed.py`.
- [ ] **Step 4: Rebuild the snapshot** on this machine (the game is installed): `timeout 900 $PY vanilla_parsed.py build`, then `$PY vanilla_parsed.py check`. Expected: fresh. `git status vanilla_parsed/` should show only the new file and `manifest.json`.
- [ ] **Step 5: Run** `timeout 300 $PY -m pytest test_vanilla_parsed.py test_loc_corpus.py -q`. Expected: pass. `test_vanilla_texts_loads` now gets real chains.
- [ ] **Step 6: Commit** `vanilla_parsed.py vanilla_parsed/manifest.json vanilla_parsed/localization_english_files.json test_vanilla_parsed.py`: "vanilla_parsed: record each English loc key's source file".

### Task 3: vendoring (`vale_sync.py fetch`)

**Files:**
- Create: `scripts/analysis/vale_sync.py` (subcommand `fetch`)
- Create: `scripts/analysis/vale_styles/packages.json`
- Create: `scripts/analysis/vale_styles/<package>/…` (fetched)
- Test: `test_vale_sync.py`

**`packages.json`:**
```json
{"wikipedia_checked": {"date": "2026-12-01", "revision": null},
 "packages": [
  {"name": "AiTells", "repo": "krishnasunkam/vale-ai-tells", "style_dir": "AiTells",
   "fixtures": ["tests/fixtures.jsonl", "examples"], "license": "MIT"},
  {"name": "signs-of-ai-writing", "repo": "ammil-industries/vale-signs-of-ai-writing",
   "style_dir": "styles/signs-of-ai-writing", "fixtures": ["fixtures"], "license": "CC-BY-SA-4.0"}]}
```

**Interfaces (produces):**
```python
STYLES_DIR: Path                                   # scripts/analysis/vale_styles
def read_manifest(path: Path = STYLES_DIR / "packages.json") -> dict
def fetch_package(pkg: dict, dest_root: Path = STYLES_DIR, *, source: str | None = None) -> dict
    # clones https://github.com/<repo> at its default branch (or the local `source` path, for tests)
    # with `git clone --depth 1` into a temp dir; copies style_dir/*.yml to dest_root/<name>/rules/,
    # each fixtures path to dest_root/<name>/fixtures/, and LICENSE;
    # writes SOURCE.json {"repo", "commit", "fetched", "files": {name: git blob sha}}; returns it
```
CLI: `vale_sync.py fetch [--package NAME]`.

- [ ] **Step 1: Write the failing test.** `test_fetch_from_local_repo`:
  - Build a temp git repo with `AiTells/Dash.yml`, `tests/fixtures.jsonl` and `LICENSE`.
  - Call `fetch_package(pkg, tmp_dest, source=repo_path)`.
  - Assert `rules/Dash.yml`, `fixtures/fixtures.jsonl` and `LICENSE` exist, and that `SOURCE.json["commit"]` equals the repo's HEAD.
- [ ] **Step 2: Run it to see it fail.** `timeout 300 $PY -m pytest test_vale_sync.py -q`.
- [ ] **Step 3: Implement `fetch`.**
- [ ] **Step 4: Run it to see it pass.** Then fetch the real packages: `$PY scripts/analysis/vale_sync.py fetch`. Expected: 17 + 21 rule files, two `LICENSE` files and two `SOURCE.json` files.
- [ ] **Step 5: Commit** `scripts/analysis/vale_sync.py scripts/analysis/vale_styles test_vale_sync.py`: "Vendor two Vale packages of AI-writing tells (AiTells MIT, signs-of-ai-writing CC BY-SA 4.0)".

### Task 4: the rule loader

**Files:**
- Create: `scripts/analysis/vale_rules.py`
- Test: `test_vale_rules.py`

**Interfaces:**
- Consumes: `loc_corpus.sentences`, `loc_corpus.prose`; `vale_sync.STYLES_DIR`.
- Produces:
```python
@dataclass(frozen=True)
class Match:
    rule: str; text: str; start: int; end: int

@dataclass
class Rule:
    name: str          # "<package>.<RuleFile stem>"
    extends: str       # "existence" | "occurrence"
    level: str; message: str; scope: str   # scope: "text" | "sentence" | "paragraph" | "raw"
    def find(self, prose_text: str, raw: str = "") -> list[Match]

@dataclass(frozen=True)
class Unsupported:
    name: str; reason: str

def load_rule(path: Path, package: str) -> Rule | Unsupported
def load_all(styles_dir: Path = STYLES_DIR) -> tuple[dict[str, Rule], list[Unsupported]]
```

**Vale semantics to implement:**
- **`existence`:**
  - Without `raw`: `tokens` are joined as `(?:t1|t2|…)`, wrapped in `\b…\b` unless `nonword: true`.
  - With `raw`: the `raw` list is concatenated verbatim.
  - `ignorecase` adds `re.IGNORECASE`.
  - A match equal to an entry of `exceptions` (case-folded when `ignorecase`) is dropped.
- **`occurrence`:** count `token` matches per scope unit; a hit when the count is above `max` or below `min`.
- **Scope:**
  - `sentence`: each item of `sentences(prose)`
  - `paragraph`: prose split on the escaped `\n\n`
  - `raw`: the raw value
  - default: the whole prose
- **Anything else is `Unsupported`:** another `extends`, or a pattern Python's `re` rejects (catch `re.error` at compile time; Go's `\p{…}` classes land here).
- **The rule table's runtime helpers live here too**, so `check_loc_style.py` never imports the sync script. They are defined in Task 5.

- [ ] **Step 1: Write the failing tests:**
  - `test_aitells_fixtures`: for every line of `vale_styles/AiTells/fixtures/fixtures.jsonl` whose rule `load_all` supports, `must_flag` rules appear in `find` and `must_not_flag` rules don't. Report each mismatch by fixture `id`.
  - `test_signs_fixtures`: for each `fixtures/<Rule>/test.md`, every paragraph under the heading containing "Should Flag" yields a hit of `signs-of-ai-writing.<Rule>`, and every paragraph under "Should Not Flag" yields none. Collect mismatches and assert the list is empty, so a known upstream disagreement can be listed in a module-level `KNOWN_UPSTREAM_MISMATCHES` set, each with a comment.
  - `test_go_only_regex_is_unsupported` (Review Focus 2): a temp rule with `tokens: ['\p{Lu}\w+']` returns `Unsupported`, and `load_all` on a temp dir holding it plus a good rule returns one rule and one `Unsupported`.
  - `test_markup_never_matches` (Review Focus 1): `Rule.find(prose(r'[GetName] $delve_key$ #b x#!'))` for a rule with `tokens: [delve]` finds nothing.
  - `test_occurrence_max`: a rule with `max: 2` on a scope of three hedges hits once; on two hedges, not at all.
- [ ] **Step 2: Run them to see them fail.** `timeout 300 $PY -m pytest test_vale_rules.py -q`.
- [ ] **Step 3: Implement `vale_rules.py`.** Read each package's fixture format from the vendored files, not from memory.
- [ ] **Step 4: Run them to see them pass.**
- [ ] **Step 5: Commit**: "vale_rules: load Vale existence and occurrence rules as Python regex, checked on the packages' own fixtures".

### Task 5: the rule table and calibration

**Files:**
- Create: `scripts/analysis/loc_style_rules.json`
- Modify: `scripts/analysis/vale_rules.py` (the table helpers)
- Modify: `scripts/analysis/vale_sync.py` (subcommand `calibrate`)
- Create (generated): `docs/audits/loc_ai_tells_calibration.md`
- Modify:
  - `docs/auto_generated_files.md` (one row: owner `vale_sync.py calibrate`, input the vendored packages and both corpora)
  - `scripts/nightly_audit_select.py` (`EXCLUDED_REGISTRY_GLOBS` gets the calibration doc)
- Test: `test_loc_style_rules.py`

**`loc_style_rules.json`:**
```json
{"thresholds": {"gate_vanilla_per_1000": 5, "report_min_ratio": 2.0},
 "rules": {"AiTells.Dash": {"state": "report", "kinds": ["event_desc", "event_flavor"],
   "exceptions": ["^\\s*—", "—\\s*\\\\\""], "upstream_blob": "<sha from SOURCE.json>",
   "vanilla_per_1000": 0.0, "mod_per_1000": 0.0, "why": "…", "decided": "2026-12-0X"}}}
```

**Rules for the table:**
- Every rule `load_all` returns has an entry.
- All states in PR 1 are `report` or `off` (owner, 2026-12-01).
- `off` with a `why` for:
  - rules aimed at documents: `CodeToken`, `FilePath`, `LinkText`, `SectionCode`, `StatusBracket`, `WeakResume`, `UTMParameters`, `CitationArtifacts`, `Placeholders`, `ChatGPTArtifacts`
  - rules duplicating a native rule (for example `AiTells.NegParallel` against `neg-parallel`)
  - rules the guide contradicts outright (`ColonOveruse` on tooltips: restrict its kinds instead if it is useful in flavor)
- `exceptions` are regexes tested against the *line* that holds the hit. A line is the stretch of the raw value between `\n` escapes. So an attribution `\n— Lead Engineer` at the end of a flavor text is its own line. A hit is excused when any exception matches its line.

**Interfaces (produces):**
```python
# vale_rules.py (runtime; check_loc_style imports these)
RULES_TABLE: Path   # scripts/analysis/loc_style_rules.json
def load_table(path: Path = RULES_TABLE) -> dict
def applicable(rule_entry: dict, text: "loc_corpus.Text") -> bool        # kind in entry["kinds"]
def excused(rule_entry: dict, line: str) -> bool
def find_in_text(rule: Rule, entry: dict, text: "loc_corpus.Text") -> list[Match]   # applicable, found, not excused

# vale_sync.py (offline tooling)
def rate_per_1000(rule: "vale_rules.Rule", entry: dict, texts: list["loc_corpus.Text"]) -> float
def calibrate(table: dict, rules: dict, mod: list, vanilla: list) -> tuple[dict, str]  # (table with rates, markdown)
def proposed_state(entry: dict, thresholds: dict) -> str   # "gate" | "report" | "off", never written into "state"
```
CLI: `vale_sync.py calibrate [--write]` rewrites the rates in the table and the calibration doc. It never changes a `state`.

- [ ] **Step 1: Write the failing tests:**
  - `test_table_covers_every_rule`: the table's keys equal the supported rules' names.
  - `test_states_are_known`: every state is in `{"gate", "report", "off"}`, every `off` has a `why`, and every kind is in `loc_corpus.KINDS`.
  - `test_gate_rules_quiet_on_vanilla`: every `gate` rule's computed vanilla rate ≤ `gate_vanilla_per_1000`. Vacuous in PR 1, binding from PR 2b. This is the CI guard against a noisy sync or vanilla patch.
  - `test_dash_attribution_excused`:
    - `excused(table["rules"]["AiTells.Dash"], "— Lead Propulsion Engineer")` is true
    - `excused(…, r'\"In my day —\"')` is true
    - `excused(…, "We rebuilt the port — a new dawn.")` is false
  - `test_calibration_doc_is_current`: `calibrate(...)`'s markdown equals the committed doc. This is the generated-file freshness check, like other generated docs.
- [ ] **Step 2: Run them to see them fail.**
- [ ] **Step 3: Implement** `calibrate` and its helpers, then write the table: one entry per rule, with kinds, states and reasons chosen by reading each rule and its vanilla hits. Run `vale_sync.py calibrate --write`.
- [ ] **Step 4: Run them to see them pass.** Read the calibration doc; every `off` and `report` decision should be defensible from its row.
- [ ] **Step 5: Commit**: "Rule table and calibration: every vendored rule measured against vanilla and the mod".

### Task 6: wire the rules into `check_loc_style.py`

**Files:**
- Modify:
  - `scripts/analysis/check_loc_style.py`
  - `scripts/preflight.py`: the `loc-style` check's path globs gain `scripts/analysis/vale_styles/*`, `scripts/analysis/loc_style_rules.json`, `scripts/analysis/vale_rules.py` and `scripts/analysis/loc_corpus.py`
  - `docs/guides/loc_style_guide.md` § "What the machine checks"
  - `docs/guides/python_tools.md` (the new scripts, one line each)
- Test: `test_check_loc_style.py`

**Interfaces:**
- Consumes: `vale_rules.load_all`, `load_table`, `find_in_text`; `loc_corpus.kind_of`.

**Behavior:**
- **Gate rules** load from the table and run on each `Text` whose kind applies, with exceptions excused. They report as rule `vale:<name>`, share the baseline and the `# REVIEWED` comment, and appear in `RULES` and `--rule` choices.
- **`lint_value(value, kind=None)`** keeps its signature. With `kind=None` it runs only native rules, so existing tests are unchanged.
- **Worth a look:**
  - New flag `--worth-a-look [--base REF]` (default `origin/main`). "Changed keys" are the keys whose value differs from the version at `git merge-base HEAD <base>`; a new key counts as changed. It prints `report`-rule hits for those keys.
  - `--check` runs the same section after its verdict unless the environment has `CI` set. The section never changes the exit code.
  - With no merge base, `git` missing, or a shallow history, it prints `worth a look: skipped (<reason>)` and carries on.

**Interfaces (produces):**
```python
def changed_keys(base: str = "origin/main", loc_dir: Path = LOC_DIR) -> set[str] | None   # None: no base
def worth_a_look(keys: set[str]) -> list[tuple[str, str, str, str, int]]   # (rule, key, matched, file, line)
```

- [ ] **Step 1: Write the failing tests** in `test_check_loc_style.py`:
  - `test_gate_rule_joins_ratchet`: patch the table so a test rule is `gate`. A temp loc dir with one hit fails `--check`; adding `# REVIEWED 2026-12-01 (loc_style): test` passes.
  - `test_report_rule_never_fails`: the same rule as `report` gives exit 0.
  - `test_worth_a_look_without_base` (Review Focus 5): `changed_keys("no/such/ref")` is `None`, and `main(["--check"])` still returns its normal code and prints `skipped`.
  - `test_ci_env_skips_worth_a_look`: with `CI=1` the section is absent.
- [ ] **Step 2: Run them to see them fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `timeout 300 $PY -m pytest test_check_loc_style.py test_loc_style_rules.py test_vale_rules.py test_loc_corpus.py test_vale_sync.py -q`, then `$PY scripts/analysis/check_loc_style.py --check`. Expected: pass, with the baseline unchanged (no gate rules yet).
- [ ] **Step 5: Commit** and run `timeout 1500 $PY scripts/preflight.py`. Expected: green.
- [ ] **Step 6: Open PR 1.**
  - Title: "Loc AI tells, layer 1: vendored Vale rules, calibrated on vanilla, report-only".
  - The body carries the calibration table's summary (rules per state) and "Player guide: no player-facing change".

---

## PR 2: layer 2

### Task 7: findings, phrases, openings, the allowlist

**Files:**
- Create: `scripts/analysis/loc_corpus_tells.py`
- Create: `scripts/analysis/loc_corpus_allow.txt` (a header comment only)
- Test: `test_loc_corpus_tells.py`

**Interfaces (produces):**
```python
@dataclass
class Finding:
    id: str; detector: str; pattern: str; kinds: list[str]; chains: list[str]; keys: list[str]
    mod_rate: float; vanilla_rate: float; ratio: float; score: float
    examples: list[str]; allowlisted: bool = False

@dataclass(frozen=True)
class AllowEntry:
    id: str; detector: str; pattern: str; date: str; why: str

ALLOWLIST: Path   # scripts/analysis/loc_corpus_allow.txt, tab-separated: id, detector, pattern, date, why
def finding_id(detector: str, pattern: str) -> str   # sha1(detector + "\0" + normalized pattern)[:10]
def smoothed_rate(hits: int, total: int) -> float     # (hits + 0.5) / (total + 1) * 1000
def read_allowlist(path: Path = ALLOWLIST) -> dict[str, AllowEntry]
def detect_phrases(mod: list[Text], vanilla: list[Text], *, n_min=3, n_max=6,
                   floor_chains=3, min_ratio=5.0, absent_floor=4) -> list[Finding]
def detect_openings(mod: list[Text], vanilla: list[Text], *, n=3, floor_chains=3, min_ratio=5.0) -> list[Finding]
def run(mod: list[Text], vanilla: list[Text], allow: dict[str, AllowEntry] | None = None) -> list[Finding]   # sorted by score
def to_json(findings: list[Finding]) -> str
def to_markdown(findings: list[Finding]) -> str
```
CLI: `loc_corpus_tells.py [--json PATH] [--markdown PATH]`. No arguments prints the markdown.

**Detector rules (spec § Layer 2):**
- Only `PROSE_KINDS`, compared within each kind.
- A phrase is counted once per text.
- Phrases that are all stopwords, or contain the markup token, are dropped.
- Overlapping phrases collapse to the longest phrase with the same key set.
- **Mod vocabulary:** content words of mod `Text`s of kind `name`, plus concept titles. A phrase whose content words are all mod vocabulary is dropped.
- `score = ratio × chains`, with an absent-from-vanilla phrase taking a ratio of `min_ratio × 2`.

- [ ] **Step 1: Write the failing tests.** Use a fixed vanilla sample of 3,000 prose texts (seeded); as the mod corpus, a copy of 1,000 other vanilla texts with plants.
  - `test_planted_phrase_across_chains_is_found`: "the world held its breath" appended as a final sentence to 6 texts in 4 chains gives one `phrase` finding whose pattern contains "held its breath", with 4 chains and 6 keys.
  - `test_planted_phrase_in_two_chains_is_not`: the same plant in 2 chains gives no finding.
  - `test_split_half_vanilla_is_quiet`: vanilla split by chain into halves, run against each other, gives ≤ 3 phrase findings.
  - `test_mod_vocabulary_dropped`: "the strategic reserve" planted in 6 chains, with "Strategic Reserve" present as a name text, gives no finding.
  - `test_ids_stable`: `finding_id("phrase", "Held its  breath")` equals `finding_id("phrase", "held its breath")`.
  - `test_allowlisted_marked_not_dropped`: an allowlist entry for the planted id gives `allowlisted=True`, still in `run`'s output.
  - `test_tiny_texts` (Review Focus 3): a corpus of 500 one-word names and 500 one-sentence options gives no exception and no finding.
- [ ] **Step 2: Run them to see them fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run them to see them pass.** Then run `$PY scripts/analysis/loc_corpus_tells.py | head -60` on the real mod. Expected: a reviewable list. If the top 50 are mostly the mod's own subject matter, tighten the vocabulary filter and add that case to the tests.
- [ ] **Step 5: Commit**: "loc_corpus_tells: phrases and openings the mod repeats far more than vanilla".

### Task 8: closings, shapes, punctuation

**Files:**
- Modify: `scripts/analysis/loc_corpus_tells.py`
- Test: `test_loc_corpus_tells.py`

**Interfaces (produces):**
```python
def detect_closings(mod, vanilla, *, floor_chains=3, min_ratio=5.0) -> list[Finding]
    # detector "closing" (same closing or same first three words, across chains),
    # "kicker-shape" (per chain: share of texts ending on a final sentence <= half the mean and <= 8 words
    #   after >= 2 longer sentences, against vanilla's share for the kind; flagged at >= min_ratio x and >= 3 texts),
    # "kicker-lead" (closings opening on Nobody / No one / Only / Still, / And yet / Whether / For now, as a rate)
def detect_shapes(mod, vanilla, *, min_ratio=5.0) -> list[Finding]
    # "triad" (A, B and C with items of 1-3 words; "stacked-triad" for >= 2 in one text),
    # "tagline" (clause then "—" or ":" then <= 5 words ending the sentence, or "X — Y" / "X: Y" titles),
    # "contrast" (not X, but Y / X, not Y / isn't X. It's Y.), "rhetorical-question" (descriptions only);
    # each per chain, against vanilla's rate for the kind
def detect_punctuation(mod, vanilla, *, percentile=95) -> list[Finding]
    # em dashes, colons, semicolons, exclamation marks per 100 words; a chain above vanilla's 95th percentile
```
`run` calls all five detectors.

- [ ] **Step 1: Write the failing tests:**
  - `test_planted_kicker_closer`: "Nobody has yet said why." closing 6 texts in 4 chains gives a `closing` finding *and* a `kicker-lead` finding.
  - `test_kicker_shape_chain`: one planted chain where 8 of 10 flavor texts end on a 4-word sentence after two 20-word sentences gives a `kicker-shape` finding for that chain only.
  - `test_planted_tagline_and_triad_chain`: one chain whose texts each carry "We rebuilt — stronger than ever." and "steel, grain and coal" gives `tagline` and `triad` findings for that chain.
  - `test_punctuation_chain`: a chain with 3 em dashes per 100 words gives a `punctuation` finding.
  - `test_split_half_quiet_all_detectors`: ≤ 3 findings per detector.
  - `test_tiny_texts_all_detectors` (Review Focus 3).
- [ ] **Step 2: Run them to see them fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run them to see them pass.** Run on the real mod and read the top of each detector's list.
- [ ] **Step 5: Commit**: "loc_corpus_tells: closings, kicker shape, sentence shapes and punctuation against vanilla".

### Task 9: recall, replay modes, the writer's check

**Files:**
- Create: `scripts/analysis/extract_rewrite_pairs.py`
- Create: `test_fixtures/loc_ai_tells/rewrite_pairs.json`
- Create: `test_fixtures/loc_ai_tells/wikipedia_examples.json`, with `{"source", "license": "CC BY-SA 4.0", "retrieved", "examples": [{"section", "text"}]}`
- Create: `test_fixtures/loc_ai_tells/LICENSE-wikipedia.txt`
- Modify:
  - `scripts/analysis/loc_corpus_tells.py`: `--keys KEY…` keeps findings that involve those keys; `--corpus FILE` reads `{key: value}` JSON as the mod corpus. That is the spec's replay of the pre-rewrite text, run on the committed pairs so CI needs no git history. Kinds come from the keys, and chains from the keys plus the pair's `file`.
  - `.claude/skills/event-text/SKILL.md` (after writing, run `loc_corpus_tells.py --keys <changed keys>` and read the worth-a-look section)
  - `docs/guides/loc_style_guide.md` and `docs/guides/python_tools.md` (layer 2 in a few lines)
- Test: `test_loc_ai_tells_recall.py`

**`extract_rewrite_pairs.py --commit SHA… --out PATH`:** for each commit, each key in `localization/english/te_*_l_english.yml` whose value differs between `SHA^` and `SHA` becomes `{"key", "file", "before", "after", "commit"}`. Commits:
- #1623 is `bce801bb4`
- #1535 is found with `gh pr view 1535 --json mergeCommit`

The fixture is committed, so CI needs no history.

**Wikipedia examples:** fetch `https://en.wikipedia.org/w/api.php?action=parse&page=Wikipedia:Signs_of_AI_writing&prop=wikitext&format=json`. Take the example passages the page quotes (not its prose about them); 30 to 80 examples is plenty. Record the revision id in the fixture.

- [ ] **Step 1: Generate the fixtures** with the extractor and the fetch. Check the pair count is in the low thousands and read ten pairs by eye.
- [ ] **Step 2: Write the failing tests:**
  - `test_rewrite_before_flagged_twice_as_often`:
    - Layer-1 `report` and `gate` vendored rules over the pairs' texts, plus layer-2 `run` with the "before" set as the mod corpus.
    - Separately, the "after" set as the mod corpus, both against `vanilla_texts()`.
    - The share of "before" keys flagged is ≥ 2 × the share of "after" keys flagged.
    - Print both shares and the per-detector counts, to go in the PR body.
  - `test_wikipedia_examples_mostly_flagged`: at least half of the examples are hit by some vendored rule (report or gate). This floor is set low on purpose: the examples are document prose, not game text.
  - `test_keys_mode_filters`: `--keys` with a planted key returns only findings listing it.
- [ ] **Step 3: Run them to see them fail** (if the modes are missing), then implement the modes.
- [ ] **Step 4: Run** `timeout 300 $PY -m pytest test_loc_ai_tells_recall.py test_loc_corpus_tells.py -q`. Expected: pass. If the 2× floor fails, read which detectors miss; tune thresholds within the spec's intent before lowering the floor, and record any lowering in the PR.
- [ ] **Step 5: Commit**, run preflight, and **open PR 2**. The body carries the recall numbers, the top 20 findings on today's mod and the player guide line.

### Task 10: switching the gates on (PR 2b; the owner reads before merge)

**Files:**
- Modify:
  - `scripts/analysis/loc_style_rules.json` (states)
  - `scripts/analysis/loc_style_baseline.txt`
  - `docs/audits/loc_ai_tells_calibration.md`

- [ ] **Step 1: Re-run calibration** on `main` after PR 2: `$PY scripts/analysis/vale_sync.py calibrate --write`.
- [ ] **Step 2: Set `state: "gate"`** on each rule whose `proposed_state` is `gate` *and* whose vanilla hits (print ten per rule) are acceptable losses. Give each a `why` naming its vanilla rate.
- [ ] **Step 3: Grow the baseline:** `$PY scripts/analysis/check_loc_style.py --update --grow`, then `--check`. Expected: OK, with the new `vale:` lines in the baseline.
- [ ] **Step 4: Run** `timeout 300 $PY -m pytest test_loc_style_rules.py test_check_loc_style.py -q`. Expected: pass; `test_gate_rules_quiet_on_vanilla` is now binding.
- [ ] **Step 5: Commit, preflight, open PR 2b.**
  - Title: "Loc AI tells: switch on the gating rules".
  - The body has three parts:
    - the calibration table for the gated rules
    - the recall numbers from PR 2
    - the count of baseline lines added per rule
  - **Ask the owner to read it before merging.**

---

## PR 3: layer 3

### Task 11: the review queue

**Files:**
- Create: `scripts/analysis/loc_style_queue.py`
- Test: `test_loc_style_queue.py`

**Interfaces:**
- Consumes:
  - `loc_corpus_tells.run`, `finding_id`, `read_allowlist`
  - `check_loc_style.read_baseline`, `scan`
  - the rule table's `report` rules
- Produces:
```python
@dataclass
class IssueRef:
    number: int; state: str; state_reason: str | None; keys: set[str]   # keys: every `key` in backticks, body + comments

@dataclass
class QueueItem:
    id: str; source: str            # "corpus" | "baseline" | "report"
    title: str; pattern: str; keys: list[str]; score: float
    action: str                     # "review" | "comment" (open issue, new keys) | "reopen" (closed completed, still present)
                                    # | "record-not-real" (closed not planned)
    issue: int | None; detail: dict

MARKER_RE = re.compile(r"<!-- loc-style:([0-9a-f]{10}) -->")
def fetch_issues(run=subprocess.run) -> dict[str, IssueRef] | None
    # gh issue list --label loc-style --state all --limit 500 --json number,state,stateReason,body,comments;
    # None when gh is missing, unauthenticated or fails
def baseline_items(texts_by_key: dict[str, Text]) -> list[QueueItem]   # grouped by (rule, file); id = finding_id("baseline", rule + "\0" + file)
def report_items(texts: list[Text]) -> list[QueueItem]                 # report-rule hits on existing text, same grouping, id prefix "report"
def corpus_items(findings: list[Finding]) -> list[QueueItem]           # allowlisted findings excluded
def build_queue(items: list[QueueItem], issues: dict[str, IssueRef] | None) -> list[QueueItem]
    # open issue: keep with action "comment" only when it has keys the issue lacks, else drop;
    # closed completed: action "reopen"; closed not planned: action "record-not-real"; none: "review";
    # issues None: every item "review", with detail["issues_unknown"] = True; sorted by score
```
CLI: `loc_style_queue.py --json [--limit N] [--offline]` prints the first N items as JSON. Exit 0 even when `gh` fails.

- [ ] **Step 1: Write the failing tests** (`fetch_issues` takes an injected `run`):
  - `test_open_issue_with_all_keys_drops_item`
  - `test_open_issue_missing_a_key_gives_comment`
  - `test_closed_completed_gives_reopen`
  - `test_closed_not_planned_gives_record_not_real`
  - `test_gh_failure_is_offline` (Review Focus 5): `run` raising `FileNotFoundError`, and `run` returning exit 1, both give `fetch_issues(...) is None`; `build_queue` marks `issues_unknown`.
  - `test_baseline_grouping`: the real baseline gives between 30 and 60 baseline items (309 lines made 46 groups on 2026-12-01).
  - `test_marker_parsing`: a body with `<!-- loc-style:0123456789 -->` maps to that id.
- [ ] **Step 2: Run them to see them fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run them to see them pass**, then run `$PY scripts/analysis/loc_style_queue.py --json --limit 5` against the real repo. Expected: five items, every action `review` (no issues exist yet).
- [ ] **Step 5: Commit**: "loc_style_queue: what the nightly review works through, minus what is filed or ruled out".

### Task 12: the nightly section, the checklists, the label

**Files:**
- Modify: `scripts/nightly_audit_select.py`
  - `LOC_STYLE_AREA = "loc_style"`, accepted by `--areas` alongside `VALID_AREAS`
  - `--no-loc-style`
  - `--loc-style-items N` (default 5)
- Create: `docs/audits/nightly_checklists/loc_style.md`
- Modify:
  - `docs/audits/nightly_checklists/localization.md`: replace the "Tone matches the style guide" and "Flavor text form distribution" bullets with one bullet deferring to `docs/guides/loc_style_guide.md`
  - `.claude/skills/nightly-audit/SKILL.md` (area table row; `loc_style` in the valid areas)
  - `docs/audits/nightly_audit_README.md` (a short section)
- Test: `test_nightly_audit_select.py`

**Behavior:**
- **When the section runs:** every untargeted run, and any run whose `--areas` includes `loc_style`, unless `--no-loc-style`.
- **Fetching the queue:** the selector stays stdlib-only. It runs `loc_style_queue.py --json --limit N` as a subprocess with the same interpreter.
  - On failure, the section says "loc-style queue unavailable: <stderr's last line>" and the run continues.
- **`--areas loc_style` alone** skips file selection; an empty target list is then not an error.
- **`targets.json`** gains `"loc_style_items": [ids]`.
- **`render_prompt`** gains `loc_style_items: list[dict] | None = None` and renders `## Loc-style review` before `## Bar for filing`. For each item it shows id, source, action, issue, pattern, keys and score. Then it shows the six review steps from the spec § Layer 3, verbatim in substance:
  - the issue title format
  - the body contents and the marker
  - comment / reopen / record-not-real
  - `# REVIEWED` for single-text items, an allowlist line for corpus items, within the auto-fix cap

**`loc_style.md` checklist:** the reading list (`loc_style_guide.md` §§ "No kicker", "Sentences", "Punctuation and formatting", "Flavor text: vary the form") and the test for "real":
- Real: the pattern is a habit across these texts, and rewriting would make them better by the guide.
- Not real: the repetition is the subject's own vocabulary, a deliberate form (the space program's attributed quotes), or vanilla's own register.

- [ ] **Step 1: Write the failing tests:**
  - `test_untargeted_run_has_loc_style_section`: with the queue subprocess stubbed to return two items, the prompt contains `## Loc-style review` and both ids, and `targets.json` lists them.
  - `test_areas_loc_style_alone`: `main(["--areas", "loc_style", "--dry-run"])` returns 0 with no file targets.
  - `test_no_loc_style_flag`: the section is absent.
  - `test_queue_failure_does_not_abort`: the stub exits 1; the prompt has the "unavailable" line, and `main` returns 0.
  - The existing selector tests stay green.
- [ ] **Step 2: Run them to see them fail.** `timeout 300 $PY -m pytest test_nightly_audit_select.py -q`.
- [ ] **Step 3: Implement**, and write the checklist and doc edits.
- [ ] **Step 4: Run them to see them pass.** Run `$PY scripts/nightly_audit_select.py --areas loc_style --dry-run` and read the section.
- [ ] **Step 5: Create the label** (approved in the design): `gh label create loc-style --description "In-game text with machine-writing habits (loc AI-tells review)" --color C5DEF5`.
- [ ] **Step 6: Commit**, run preflight, **open PR 3**.

---

## PR 4: the monthly update

### Task 13: `vale_sync.py update` and `wikipedia`

**Files:**
- Modify: `scripts/analysis/vale_sync.py`
- Test: `test_vale_sync.py`

**Interfaces (produces):**
```python
def update(manifest: dict, *, sources: dict[str, str] | None = None) -> dict
    # per package: fetch to a temp dir; compare SOURCE.json "files" blob shas with the vendored copy;
    # copy changed and new files in, remove deleted ones; returns
    # {"package": {"commit_from", "commit_to", "added": [...], "changed": [...], "removed": [...],
    #   "overridden_changed": [...]}}   # changed rules whose table entry has exceptions (upstream_blob differs)
    # New rules get a table entry with state "report" and kinds = PROSE_KINDS, then calibrate runs.
def wikipedia_revisions(since: str, *, get=urllib.request.urlopen) -> list[dict]
    # MediaWiki API: action=query&prop=revisions&titles=Wikipedia:Signs_of_AI_writing&rvprop=ids|timestamp|comment
    # &rvend=<since>T00:00:00Z&rvlimit=50; returns [{"revid", "timestamp", "comment"}]
def wikipedia_diff(from_rev: int, to_rev: int, *, get=urllib.request.urlopen) -> str   # action=compare, as plain text
```
CLI:
- `vale_sync.py update [--write]` prints the changes and the proposed states; `--write` applies, recalibrates, and bumps nothing else.
- `vale_sync.py wikipedia --since DATE` prints revisions and the combined diff.
- `vale_sync.py mark-checked --date DATE --revision ID` writes `wikipedia_checked`.

- [ ] **Step 1: Write the failing tests:**
  - `test_update_detects_added_changed_removed`: fake upstream repos built in temp dirs, one rule changed, one added, one removed.
  - `test_update_flags_overridden_rule`: the changed rule has `exceptions` in the table, so it lands in `overridden_changed`.
  - `test_new_rule_enters_as_report`.
  - `test_wikipedia_revisions_parses`: the injected `get` returns a canned API response.
  - `test_no_change_writes_nothing`: the tree is unchanged after `update(--write)` on an unchanged upstream.
- [ ] **Step 2: Run them to see them fail.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run them to see them pass.** Run `$PY scripts/analysis/vale_sync.py update` against the real upstreams. Expected: "no changes" (or a real diff since vendoring).
- [ ] **Step 5: Commit.**

### Task 14: the scheduled task

**Files:**
- Create: `docs/guides/loc_ai_tells_monthly.md`, the task's instructions. The scheduled prompt says only "follow docs/guides/loc_ai_tells_monthly.md", so editing the file changes the task.
- Modify: `docs/guides/python_tools.md` (pointer)

**`loc_ai_tells_monthly.md` steps:**
1. Branch `loc-ai-tells/sync-YYYY-MM` from `origin/main`.
2. Run `vale_sync.py update --write`.
3. Run `vale_sync.py wikipedia --since <manifest date>`. Read the diff for tells the packages lack.
4. Run `loc_corpus_tells.py --markdown` and read the top findings for habits no rule names.
5. Propose, each with its vanilla and mod rates from `calibrate` or a quick count:
   - state changes for new or overridden rules
   - new native patterns (`check_loc_style.py` lists)
   - new detectors (as an issue, labeled `loc-style` and `tooling`, if code is needed)
6. Run `vale_sync.py mark-checked`, the tests for the touched files, and `preflight.py --quick`.
7. Open one PR titled "Loc AI tells: monthly sync, YYYY-MM", with a "Player guide: no player-facing change" line. Never merge it.
8. If nothing changed and nothing is proposed, open no PR, and post nothing.

- [ ] **Step 1: Write the instructions file.**
- [ ] **Step 2: Ask the owner to confirm** before creating the task. It runs on their account. Then create it with the `schedule` skill: monthly, on the 1st at 09:00 owner-local time, cloud, repository `jakeOmega/Vic3TimelineExtended`, prompt "Follow docs/guides/loc_ai_tells_monthly.md in this repository."
- [ ] **Step 3: Trigger one run now** through the skill's run-once option and read its result. Expected: a PR, or the "nothing changed" outcome, and no other side effects. Confirm the cloud session could push a branch. If it can't, record that in the instructions file and fall back to opening an issue with the proposed diff.
- [ ] **Step 4: Commit**, run preflight, **open PR 4**.
