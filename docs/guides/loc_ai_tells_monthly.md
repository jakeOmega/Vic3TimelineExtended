# Loc AI tells: the monthly sync

The instructions for the monthly scheduled task that keeps the loc AI-tells screen current. The task's prompt says only "Follow docs/guides/loc_ai_tells_monthly.md in this repository", so editing this file changes what the task does. Design: `docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md` § "The monthly task".

The screen has three parts:
- Two vendored Vale packages of AI-writing rules, in `scripts/analysis/vale_styles/`. Each rule has a state in `scripts/analysis/loc_style_rules.json`: `gate` fails new text in CI, `report` shows notes, `off` does nothing.
- The corpus report, `scripts/analysis/loc_corpus_tells.py`.
- Wikipedia's "Signs of AI writing", which both packages draw from.

This task checks whether any of the three moved, and proposes changes in one PR. You run unattended, so decide what these steps leave open, and say in the PR what you decided. The owner decides on the PR; you never merge it.

## Setup

You run in a cloud container with no Victoria 3 install, which is enough: vanilla's text comes from the committed `vanilla_parsed/` snapshot. Run:

```bash
python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt
```

Use `.venv/bin/python` for everything below (written `$PY`). Run the tests and preflight under `timeout`, as `CLAUDE.md` says. Write scratch files under `/tmp`, never in the repository.

**GitHub from a cloud session.** These limits were found by a test run on 2026-12-01:
- `gh`'s usual commands (`gh pr list`, `gh pr create`, `gh issue create`) go through GraphQL, which cloud sessions refuse. Use the REST API through `gh api`, as the steps below do. The repository is `repos/jakeOmega/Vic3TimelineExtended`.
- Pushing a new branch works.
- Deleting a remote branch, by push or through the API, is refused.

## Steps

1. **Last month's PR.** Run `gh api 'repos/jakeOmega/Vic3TimelineExtended/pulls?state=open&per_page=100' --jq '.[] | select(.title | startswith("Loc AI tells: monthly sync")) | .number'`.
   - If a sync PR is still open, stop. Comment on it, if the session may (`gh api repos/jakeOmega/Vic3TimelineExtended/issues/<number>/comments -f body='…'`): "Monthly run YYYY-MM: this PR is still open, so this month's sync was skipped; the next run after it merges catches up." Then end the run.
   - The next run compares against whatever is vendored then, and reads Wikipedia from the date the manifest records, so nothing is lost by skipping.
2. **Branch.** `git fetch origin main && git switch -c loc-ai-tells-sync-YYYY-MM origin/main`, with this month's year and month.
   - Use a hyphen, not a slash. A branch named `loc-ai-tells` can exist, and Git can't hold both it and `loc-ai-tells/…`.
   - If `git ls-remote origin refs/heads/loc-ai-tells-sync-YYYY-MM` finds the name taken, add `-2`, `-3` and so on.
3. **The packages.** Run `$PY scripts/analysis/vale_sync.py update --write`. It reports, for each package:
   - The rules added, changed or removed upstream, and each added or changed rule's vanilla and mod rates with the state the numbers suggest.
   - **Added rules** enter the table as `report`, and **removed rules** leave it.
   - A rule whose pattern Python can't compile is **unsupported** and enters as `off`, or goes `off` if it was already in the table. Say so in the PR. Propose a local rewrite only if the rule is worth having.
   - A **changed rule that has local `exceptions`** in the table keeps its old `upstream_blob`. `test_loc_style_rules.py::TableTests::test_exceptions_written_for_the_vendored_rule` fails until you read the new YAML and check that each exception still excuses what it was written for. Adjust the exceptions if needed, then set `upstream_blob` to the blob in the package's `SOURCE.json`.
   - `update --write` re-measures every rate and rewrites `docs/audits/loc_ai_tells_calibration.md`.
   - If it exits 1 (a clone failed, or a package's rule folder moved upstream), it has written nothing. Go to **If something fails**.
4. **The baseline.** Run `$PY scripts/analysis/check_loc_style.py --check`. A package change can move it in three ways:
   - A **removed or unsupported gate** leaves stale `vale:` baseline lines. Run `check_loc_style.py --update`.
   - A **changed gate** that now fires on existing mod text gives new findings. Run `check_loc_style.py --update --grow` and say in the PR how many baseline lines each rule added.
   - A changed gate that fires on **vanilla** above the table's `gate_vanilla_per_1000` fails `test_gate_rules_quiet_on_vanilla`. Propose `report` for it (step 7).
5. **Wikipedia.** Run `$PY scripts/analysis/vale_sync.py wikipedia`.
   - It lists the page's revisions since the date in `vale_styles/packages.json` (`wikipedia_checked`), and their combined diff.
   - Read the diff for tells the packages and the native lint lack: a new word list, a new sentence shape, a new formatting habit.
   - "No revisions" means the API answered and nothing changed.
   - An error exits 1. If it says `agent proxy: no rule or network setting allows this host`, the cloud environment doesn't allow `en.wikipedia.org`:
     - skip this step and step 8, and carry on with the rest;
     - say so at the top of the PR body;
     - if there will be no PR, open the failure issue (below), so that a check that can't run doesn't go silent.
   - Any other error: go to **If something fails**.
6. **The corpus report.** Run `$PY scripts/analysis/loc_corpus_tells.py --markdown /tmp/corpus.md` and read the top findings for habits no rule names yet. Its findings are the nightly review's to file; here, look only for a pattern a rule could catch.
7. **Propose.** Each proposal gives its vanilla and mod rates, from the table after step 3 or a quick count over `loc_corpus.vanilla_texts()` and `loc_corpus.mod_texts()`:
   - **A state change** for a new or changed rule.
     - A gate needs vanilla at or below the table's `gate_vanilla_per_1000`, and hits that are the tic itself, not ordinary prose.
     - Put the change in `loc_style_rules.json`, with its `why` and `decided`.
     - Then run `$PY scripts/analysis/vale_sync.py calibrate --write`: the calibration doc shows each state, and a test fails while the doc lags the table.
     - If a new gate fires on existing mod text, also run `check_loc_style.py --update --grow`.
   - **A new native pattern**, for a word or phrase list the lint should carry: the lists in `scripts/analysis/check_loc_style.py` and `scripts/analysis/check_player_guide_style.py`.
   - **A new detector**, when catching a habit needs code: open an issue labeled `loc-style` and `tooling` with the pattern, examples from the mod, and vanilla's rate. Don't write the detector here.
8. **Record the Wikipedia check.** Only if step 5 listed revisions, run `$PY scripts/analysis/vale_sync.py mark-checked --date <today, YYYY-MM-DD> --revision <the newest revision it listed>`. Do this even when the diff held nothing new. With no revisions, leave the manifest alone.
9. **Anything to do?** Run `git status --short`. If nothing changed and you propose nothing, end the run: no commit, no PR, no comment.
10. **Test.**
    - Run `timeout 900 $PY -m pytest test_vale_sync.py test_vale_rules.py test_loc_style_rules.py test_check_loc_style.py test_loc_style_queue.py -q`.
    - Run `timeout 900 $PY scripts/preflight.py --quick`.
    - Some tests pin what was vendored, and a package update can move them legitimately:
      - `test_vale_rules.py` counts known fixture mismatches per rule (`KNOWN_UPSTREAM_MISMATCHES`) and checks the packages' own fixtures.
      - `test_loc_style_rules.py` names a few rules (`AiTells.Dash`, `signs-of-ai-writing.Vocabulary`).
      - When one of these fails because upstream changed, update the test to the new upstream and say why in the PR.
    - A failure your change didn't cause belongs in the PR body, not in a fix.
11. **Commit, push, open one PR.** Commit by path (never `git add -A`), then push the branch: `git push -u origin <branch>`. Open the PR through the REST API, with the body in a file: `gh api repos/jakeOmega/Vic3TimelineExtended/pulls -f title='Loc AI tells: monthly sync, YYYY-MM' -f head=<branch> -f base=main -F body=@/tmp/pr-body.md`. Add `-F draft=true` for a draft. The body has:
    - What moved upstream, with commits, and any unsupported or overridden rule.
    - What Wikipedia's diff added, in a sentence or two per change.
    - Each proposal with its rates.
    - The baseline lines that changed, by rule.
    - Any test you updated, and why.
    - The line "Player guide: no player-facing change".

    Never merge it.

## If something fails

- **A command fails on the network** (`update` or `wikipedia` exits 1 naming a clone or the API): wait a minute and run it once more.
- **It still fails, or a step can't be completed:** open an issue titled "Loc AI tells: monthly sync, YYYY-MM failed", labeled `loc-style` and `tooling`, giving the step, the command and its last lines of output. Commit nothing. Open it through the REST API: `gh api repos/jakeOmega/Vic3TimelineExtended/issues -f title='…' -F body=@/tmp/issue.md -f 'labels[]=loc-style' -f 'labels[]=tooling'`. If the session may not open issues either, end with the same text as your final message; the run's session keeps it.
- **The tests or preflight fail and you can't see the right fix:** open the PR as a draft, with the failures at the top of its body.
- **The session cannot push a branch:** open the issue above instead, with the PR body and the full diff in a fenced block.
