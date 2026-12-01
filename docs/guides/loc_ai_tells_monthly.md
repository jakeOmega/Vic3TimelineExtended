# Loc AI tells: the monthly sync

The instructions for the monthly scheduled task that keeps the loc AI-tells screen current. The task's prompt says only "Follow docs/guides/loc_ai_tells_monthly.md in this repository", so editing this file changes what the task does. Design: `docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md` § "The monthly task".

The screen has three parts:
- Two vendored Vale packages of AI-writing rules, in `scripts/analysis/vale_styles/`. Each rule has a state in `scripts/analysis/loc_style_rules.json`.
- The corpus report, `scripts/analysis/loc_corpus_tells.py`.
- Wikipedia's "Signs of AI writing", which both packages draw from.

This task checks whether any of the three moved, and proposes changes in one PR. The owner decides; the task never merges.

## Setup

You run in a cloud container with no Victoria 3 install, which is enough: vanilla's text comes from the committed `vanilla_parsed/` snapshot. Run:

```bash
python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt
```

Use `.venv/bin/python` for everything below (written `$PY`). Run the tests and preflight under `timeout`, as `CLAUDE.md` says.

## Steps

1. **Branch.** `git fetch origin main && git switch -c loc-ai-tells/sync-YYYY-MM origin/main`, with this month's year and month.
2. **The packages.** Run `$PY scripts/analysis/vale_sync.py update --write`. It reports, for each package:
   - The rules added, changed or removed upstream, and each added or changed rule's vanilla and mod rates with the state the numbers suggest.
   - An added rule enters the table as `report`, a removed one leaves it, and the rates are measured again.
   - A changed rule that has local `exceptions` in the table is named. Read its new YAML, check each exception still excuses what it was written for, and then set its `upstream_blob` to the blob in the package's `SOURCE.json`.
3. **Wikipedia.** Run `$PY scripts/analysis/vale_sync.py wikipedia`. It lists the page's revisions since the last check and their combined diff. Read the diff for tells the packages and the native lint lack: a new word list, a new sentence shape, a new formatting habit.
4. **The corpus report.** Run `$PY scripts/analysis/loc_corpus_tells.py --markdown <scratch file>` and read the top findings for habits no rule names yet. Its findings are the nightly review's to file. Here, look only for a pattern a rule could catch.
5. **Propose.** Each proposal gives its vanilla and mod rates, from `vale_sync.py calibrate` or a quick count over `loc_corpus.vanilla_texts()` and `loc_corpus.mod_texts()`:
   - **A state change** for a new or changed rule. A gate needs vanilla at or below the table's `gate_vanilla_per_1000` and hits that are the tic itself, not ordinary prose. Put the change in `loc_style_rules.json` with its `why` and `decided`. If a gate fires on existing mod text, run `$PY scripts/analysis/check_loc_style.py --update` and say how many baseline lines it added, by rule.
   - **A new native pattern**, for a word or phrase list the lint should carry: the lists in `scripts/analysis/check_loc_style.py` and `scripts/analysis/check_player_guide_style.py`.
   - **A new detector**, when catching a habit needs code: open an issue labeled `loc-style` and `tooling` with the pattern, examples from the mod, and vanilla's rate. Don't write the detector here.
6. **Record and check.**
   - Run `$PY scripts/analysis/vale_sync.py mark-checked --date <today> --revision <the newest revision step 3 listed>`, even when the diff held nothing new.
   - Run the tests for what you touched: `timeout 600 $PY -m pytest test_vale_sync.py test_vale_rules.py test_loc_style_rules.py test_check_loc_style.py -q`.
   - Run `timeout 600 $PY scripts/preflight.py --quick`.
7. **Open one PR** titled "Loc AI tells: monthly sync, YYYY-MM", targeting `main`. The body has:
   - What moved upstream, with commits.
   - What Wikipedia's diff added, in a sentence or two per change.
   - Each proposal with its rates.
   - The baseline lines any new gate added.
   - The line "Player guide: no player-facing change".

   Never merge it.
8. **Nothing to do.** If no package changed, Wikipedia had no revision, and you propose nothing, open no PR and post nothing. The manifest's `wikipedia_checked` stays as it was, so the next run looks back to the same date.

## If the session cannot push

A cloud session that cannot push a branch opens an issue labeled `loc-style` and `tooling` instead, titled "Loc AI tells: monthly sync, YYYY-MM". The issue holds the PR body and the full diff of the proposed changes in a fenced block.
