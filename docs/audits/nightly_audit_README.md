# Nightly mod audit

A scheduled Claude Code Routine that audits a small rotating slice of mod content for things the procedural audits (modifier visibility, magnitude, kill_character, loc coverage, concept refs, accessor chains, mod_structure) can't catch — design intent, mod-convention adherence, balance / coherence vs peers, localization tone. Coverage spreads across the repo over time.

## How it works

Each run:

1. **Selector** (`scripts/nightly_audit_select.py`) walks `common/`, `events/`, `gui/`, `localization/english/`, `map_data/`, `gfx/`; excludes auto-generated files; scores each remaining file by `days_since_last_audit + recency_boost + jitter`; iteratively greedy-picks under a 2500-line / 15-file budget, applying a per-new-doc penalty after the seed pick so picks cluster by shared docs (minimizes the auditor's pre-reading list). Large files are sliced to ≤600 lines, picking the contiguous range with least overlap to prior coverage.
2. The selector writes:
   - `docs/audits/nightly/<date>/prompt.md` — the audit prompt with doc-reading list, targets, checklists, focus ranking, auto-fix rule, wrap-up instructions.
   - `docs/audits/nightly/<date>/targets.json` — machine-readable manifest.
3. **Claude reads the prompt** and audits the targets against the per-area checklists under `docs/audits/nightly_checklists/`.
4. **Findings**: each finding is either fixed via PR (if "no more effort than filing an issue") or filed as a GitHub issue. Cap: 5 files / 50 lines changed per night across all auto-fix PRs.
5. **State**: the run's results are recorded as `docs/audits/nightly/<date>/findings.json` (a `{path: finding_count}` delta) via `scripts/nightly_audit_state_update.py`, committed in the run's PR alongside `targets.json`. Per-file coverage state is *reconstructed on read* (see [State model](#state-model)), not stored in one shared file — so each night's PR touches only its own dated dir and concurrent nightly PRs never conflict. Never direct-push to `main`.
6. **Failure**: if the audit can't complete (context exhaustion, tool failure), Claude opens a `priority:critical` `nightly-audit:failure` issue and writes no `findings.json` for the run, so the next run re-selects the same targets.

## Components

| Path | Purpose |
|---|---|
| `scripts/nightly_audit_select.py` | Target selector, prompt generator. Stdlib only. |
| `scripts/nightly_audit_state_update.py` | Records a run's `findings.json` delta; reconstructs effective state via `fold_state()` (baseline + replayed deltas). |
| `docs/audits/.nightly_coverage_baseline.json` | Frozen, committed snapshot of per-file state as of its `as_of` date. The replay base. |
| `docs/audits/nightly/<run-label>/findings.json` | Generated per run — `{path: finding_count}` delta. Committed; the per-run source of truth for state. |
| `docs/audits/.nightly_coverage.json` | **Derived, git-ignored cache** of the folded aggregate. Rebuilt on demand; never committed. |
| `docs/audits/nightly_checklists/*.md` | 8 per-area checklists (events, journal_entries, laws_and_politics, production_methods_and_buildings, technologies, localization, gui, scripted_effects_and_triggers), and `loc_style.md` for the loc-style review. |
| `scripts/analysis/loc_style_queue.py` | The loc-style review's queue (see **Loc-style review**). The selector runs it as a subprocess, so the selector stays stdlib-only. |
| `docs/audits/nightly/<run-label>/prompt.md` | Generated per run — the audit prompt. `<run-label>` is `<date>` for the first/scheduled run of the day, `<date>-v2`, `-v3`, ... for manual skill re-runs. |
| `docs/audits/nightly/<run-label>/targets.json` | Generated per run — machine-readable target list. Includes the `run_label` field, and `loc_style_items`, the ids of the run's loc-style items. |
| `docs/audits/nightly/<run-label>/report.md` | Optional summary. Off by default; enable with `--report`. |

## Execution model

Local-only as of issues #93/#99/#100 — the Anthropic Routines proxy is hard-scoped to one repo per session and cannot reach private `jakeOmega/vic3` for the vanilla clone, with no safe in-sandbox workaround (env vars and setup scripts are both public, the OAuth token lives on a parent-process file descriptor not reachable from a subshell). The cloud routine was retired; the audit now runs against the user's local `mod_state_server` (which already has vanilla on disk via `path_constants.base_game_path`).

Two entry points share the same per-day catch-up gate (`docs/audits/.nightly_last_run`):

1. **`/nightly-audit` slash command** — runs the audit in your current Claude Code session. Defined at `.claude/skills/nightly-audit/SKILL.md`. Use this for on-demand runs or to manually catch up. Invokes the selector, then has Claude read and follow the generated prompt directly.

2. **`scripts/run_nightly_audit.sh`** — headless wrapper. Verifies the server, runs the selector, pipes today's prompt into `claude --print --permission-mode auto`, writes the date marker on success. Idempotent — `--force` re-runs even if today's marker is already set.

The headless wrapper is fired by a Windows Scheduled Task (registered via `scripts/install_nightly_audit_task.ps1`) that triggers **at every logon AND daily at 04:00**. The script's date-marker gate dedups, so booting at 11 AM, 4 PM, and 9 PM only runs the audit once — and a missed 04:00 because the machine was off still gets caught up at the next logon.

### One-time setup

From a Windows PowerShell session — open `powershell.exe` (not `cmd`; cmd refuses UNC paths as CWD), `cd \\wsl.localhost\<distro>\home\<you>\src\Vic3TimelineExtended`, then:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_nightly_audit_task.ps1
```

Use built-in `powershell.exe` (Windows PowerShell 5.1) — not `pwsh.exe`, which requires a separate PowerShell 7 install. The script's cmdlets (`Register-ScheduledTask`, etc.) ship with the Windows `ScheduledTasks` module since Windows 8, so PS 5.1 is sufficient. No admin needed.

Auto-detects your default WSL distro; pass `-WslDistro <name>`, `-RepoPathInWsl <path>`, `-DailyTime HH:MM`, or `-TaskName <string>` to override. Re-runnable — overwrites any existing task with the same name. The task runs as your current user so the WSL identity (and `claude` CLI auth) match interactive use.

Prereqs:
- `mod_state_server` running on `:8950` at audit time. It auto-starts under VS Code; if you don't keep VS Code open continuously, either add it to startup, run it as a separate scheduled task, or accept the audit will be skipped (the wrapper exits clean and the marker stays stale, so the next invocation retries).
- `claude` CLI on `$PATH` for the WSL user. Confirm via `wsl -- bash -lc 'which claude'`.

### Failure handling

If the wrapper aborts (server unhealthy, selector errors, `claude --print` non-zero exit), the marker is NOT updated — the next trigger retries. Stderr from each run lands in `docs/audits/nightly/logs/<date>.log`. The audit prompt itself owns the "file a `priority:critical` `nightly-audit:failure` issue" rule for in-audit failures.

## Invoking manually

```bash
# Selection preview without writing files
python3 scripts/nightly_audit_select.py --dry-run

# Specific date
python3 scripts/nightly_audit_select.py --dry-run --date 2026-05-22

# Real run that writes prompt.md + targets.json
python3 scripts/nightly_audit_select.py

# With optional report
python3 scripts/nightly_audit_select.py --report

# Custom output directory (for testing)
python3 scripts/nightly_audit_select.py --out-dir /tmp/audit-test

# Manual re-run on a day that's already been audited — picks the next available
# -v2/-v3/... suffix instead of clobbering the existing dir. This is what the
# /nightly-audit skill uses; the scheduled wrapper deliberately omits it.
python3 scripts/nightly_audit_select.py --allow-rerun
```

Since today's targets get bumped to `last_audited=<today>` after the first run wraps up, a same-day v2 invocation naturally picks a different slice — the recency-based scoring deprioritizes files that were already audited today. To re-examine the same v1 slice, read `docs/audits/nightly/<date>/prompt.md` directly rather than re-generating.

## Targeted audits

The selector can scope a run to a subset of the candidate pool. Useful when you want a deep pass on one area without burning the day's coverage on unrelated files.

| Flag | Purpose |
|---|---|
| `--areas <comma-sep>` | Restrict to the named areas. Valid: `events`, `gui`, `journal_entries`, `laws_and_politics`, `localization`, `production_methods_and_buildings`, `scripted_effects_and_triggers`, `technologies`. Unknown name exits 2 with the valid list. |
| `--include <glob>` | Repeatable. Keep only paths matching at least one glob via `fnmatch` against the repo-relative path. Combines with `--areas` via intersection. |
| `--exclude <glob>` | Repeatable. Drop paths matching any glob. Applied after `--include`. |
| `--budget <int>` | Override the per-run line budget (default `LINE_BUDGET`). Tuning knob only — does not on its own make a run "targeted". |
| `--areas loc_style` | The loc-style review. Alone, it is the whole run: no files are selected. With other areas or globs, both run. |
| `--no-loc-style` | Leave the loc-style review out of an untargeted run. |
| `--loc-style-items <int>` | How many queue items the review section holds (default 5). |

Examples:

```bash
# Event localization only
python3 scripts/nightly_audit_select.py --areas localization --include '*event*'

# Just the UN events files, smaller budget
python3 scripts/nightly_audit_select.py --include 'events/un_*.txt' --budget 1000

# Everything except gfx and gui
python3 scripts/nightly_audit_select.py --exclude 'gfx/*' --exclude 'gui/*'
```

Targeted runs:

- Write to `docs/audits/nightly/<date>-<filter-slug>/` (e.g. `2026-05-17-localization-event/`). Re-run versioning (`-v2`, `-v3`) layers on top.
- Set `targeted: true` and `skip_nightly_marker: true` in `targets.json`.
- Do **not** update `docs/audits/.nightly_last_run` on completion — the partial slice doesn't satisfy the day's full-audit promise, so tonight's scheduled wrapper still fires. The skill's step 4 reads `skip_nightly_marker` and branches accordingly.
- Do record per-file results via the prompt's wrap-up (`findings.json` for the dated dir) — those files naturally age and are less likely to be picked again by the next full nightly.
- Exit 2 with a clear error if filters yield zero candidates (typo'd glob, empty intersection). Don't fall back to the unfiltered pool — that silently defeats the user's intent.

The `/nightly-audit` skill (`.claude/skills/nightly-audit/SKILL.md`) accepts targeted-run requests in natural language and translates them into selector flags — see the translation table there.

## Loc-style review

The third layer of the loc AI-tells screen (`docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md` § Layer 3). Every untargeted run, and any run whose `--areas` names `loc_style`, ends its prompt with a `## Loc-style review` section: the next five items of `scripts/analysis/loc_style_queue.py`, with the steps for each.

- **The queue** holds the corpus report's findings not on `scripts/analysis/loc_corpus_allow.txt`, the style lint's baseline grouped by rule and loc file, and the report-only lint rules' hits grouped the same way. It leaves out what a GitHub issue labeled `loc-style` already covers, read from the `<!-- loc-style:<id> -->` markers and the backticked keys in its body and comments. The categories take turns, each in order of its own score.
- **No state.** The queue is rebuilt each run from the issues, the allowlist and the `# REVIEWED` comments, so an item a run did not reach comes up again. It stays out of the file budget and the per-file coverage state.
- **Verdicts waiting in a PR.** A "not real" verdict lives in the run's PR until it merges. The PR body names the item's markers, and the queue skips any item whose marker is in an open PR's body, so a re-run or the next night doesn't judge it again. A REVIEWED comment names the item's rule, `(loc_style: <rule>)`, so it leaves the line's other findings standing.
- **A loc-style-only run** (`--areas loc_style`) selects no files and skips the per-file state helper; its dated dir rides in the run's PR.
- **Each item's action:** `review` (no issue yet: file one if real), `comment` (its open issue lacks keys), `reopen` (its issue was closed as completed and the pattern is back), or `record-not-real` (its issue was closed as not planned: allowlist it or mark its lines REVIEWED). A "not real" verdict goes in the run's PR, within the auto-fix cap.
- **Failure never stops the run.** Without `gh` every item says `review`, and the section says to search before filing; if the queue itself fails, the section says "loc-style queue unavailable" with the reason.
- **What to read and how to judge:** `docs/audits/nightly_checklists/loc_style.md`.

## State model

Per-file coverage state (`audit_count`, `last_audited`, `recent_findings`, `partial_coverage`) is **not** stored in one committed file. It's reconstructed on every read as:

```
effective state  =  frozen baseline  +  replay(per-run findings.json deltas, in date order)
```

- **Baseline** — `docs/audits/.nightly_coverage_baseline.json`: a committed, immutable snapshot with an `as_of` date. Replayed deltas dated on/before `as_of` are skipped (already baked in), so it can never double-count. Only re-frozen by an explicit maintenance step.
- **Deltas** — `docs/audits/nightly/<run-label>/findings.json`: one `{path: finding_count}` map per run, written by `nightly_audit_state_update.py`. Paired with that run's `targets.json` (file list + slice bounds + date) it fully describes the run's effect. This is the committed source of truth for everything after the baseline.
- **Cache** — `docs/audits/.nightly_coverage.json`: the folded aggregate, **git-ignored and derived**. Refreshed by the selector and the state-update helper for human/tool inspection. Reading it is never authoritative; `nightly_audit_select.load_state()` always rebuilds from baseline + deltas.

The replay reuses `update_state` per run, so recency/decay scoring is identical to the old write-time path (verified by `test_nightly_audit_state_update.py`).

**Why:** the old single committed aggregate was the only file every nightly PR edited, so two unmerged nightly PRs conflicted on GitHub the moment either merged (#202/#204). A custom git merge driver can't fix that — GitHub's mergeability check and merge button don't run merge drivers. Splitting state into disjoint per-run delta files removes the shared merge surface entirely: each PR touches only its own dated dir, so they merge in any order, conflict-free. **Never commit the `.nightly_coverage.json` cache** — doing so re-creates the conflict surface.

When the delta list grows unwieldy (years of nights), re-freeze: fold to a fresh baseline, bump `as_of`, and the older `findings.json` files become inert history.

## Tuning knobs

At the top of `scripts/nightly_audit_select.py`:

| Constant | Default | Purpose |
|---|---|---|
| `LINE_BUDGET` | 2500 | Total mod-content lines per night. Raise for deeper coverage / lower for tighter focus. |
| `FILE_CAP` | 15 | Max files per night. |
| `SLICE_CAP` | 600 | Max lines per file slice. Larger slice = fewer files per night. |
| `RECENT_FINDINGS_CAP` | 3 | Cap on `recent_findings` for the recency boost. |
| `DECAY_DAYS` | 90 | After this many days, `recent_findings` decays by half. |
| `NEW_DOC_PENALTY` | 5.0 | Per-new-doc penalty when greedy-picking later files (each new doc the candidate would add to the auditor's reading list costs this many days of staleness equivalent). Higher = tighter clustering by doc affinity; lower = recency dominates. |

Add to or remove from `EXCLUDED_REGISTRY_GLOBS` when a generator starts/stops wholly-regenerating a file.
Add to or remove from `INTENTIONALLY_NOT_EXCLUDED` when a file's relationship to its generator changes (partially-managed vs hand-authored vs out-of-scope).

## Per-area checklists

Each checklist is short and specific — 6 to 10 bullets tied to a doc reference, a memory entry, or a vanilla mechanic. The current set is a first draft. The selector picks the matching checklist based on the file path.

### Checklist tuning

After **2–4 weeks** of nightly runs, review the issues + PRs the audit produced and ask, per bullet:

- Did this catch real things?
- Did it produce ignored noise (issues closed without action, PRs that the user reverted or rewrote)?
- Did the audit find things consistently that aren't on the checklist? Add them.
- Are there bullets that never fire? Cut them.

This tuning is manual, not scheduled. The checklists are deliberately first-draft — they'll get sharper once you have real data in hand. Cut, rewrite, or add accordingly. Don't try to make them comprehensive; keep them short enough to read.

## Registry drift

Every selector run diffs `docs/auto_generated_files.md` against `EXCLUDED_REGISTRY_GLOBS` and `INTENTIONALLY_NOT_EXCLUDED`. If a registry entry isn't covered by either list (or vice versa), the prompt grows a `## Registry drift` section listing the deltas, and night Claude is instructed to investigate as part of the audit.

This means the agent's narrowing decision ("which registry entries are wholly-regenerated vs partially-managed") gets re-validated continuously, without requiring scheduled manual review.

## Local execution notes

- **`/status` precondition** (from issue #93's fix, still useful): `mod_state_server` returns HTTP 503 from `/status` when `base_game_path/game/common` is missing or near-empty. The headless wrapper's `curl -sf` health check catches this and aborts loud rather than running against missing vanilla.
- **`claude --print` permission mode**: the wrapper uses `--permission-mode auto` so the audit runs unattended. Avoid `--dangerously-skip-permissions` unless you really mean it.
- **Catch-up marker**: `docs/audits/.nightly_last_run` is a one-line file holding the YYYY-MM-DD of the last successful run. Both entry points update it; both gate on it. The wrapper exits 0 (not error) when today's marker is already set — that's the "missed schedule but already caught up" case.
- **Per-run log**: `docs/audits/nightly/logs/<date>.log` captures the headless run's stdout + stderr. Tail it if you want to see what the unattended Claude did.

## What this audit does NOT do

- It does not duplicate the post-load procedural audits (`modifier_visibility_audit`, `event_magnitude_audit`, `kill_character_audit`, `loc_coverage_audit`, `concept_reference_audit`, `localization_accessor_audit`, `mod_structure_audit`). Those run on every `POST /reload` and cover bugs that have a procedural signature.
- It does not audit the Python tooling. The tooling has its own unittest coverage. Exception: if a generator visibly breaks while the audit is running, file an issue for it — don't fix it as part of the audit.
- It does not auto-fix anything that requires understanding designer intent. Those become issues.

## Schedule

Set via Windows Task Scheduler (see "Execution model" above for the one-time install). Default: every logon + daily at 04:00, dedup'd by the date marker. Adjust `-DailyTime HH:MM` when re-running `install_nightly_audit_task.ps1` if you want a different fixed slot. Lower the cadence (every 2 nights, weekly) by editing the catch-up gate in `scripts/run_nightly_audit.sh` to compare against `today - N days`.
