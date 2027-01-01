#!/usr/bin/env python3
"""Run what CI runs, before you push.

    .venv/bin/python scripts/preflight.py             # every check of a pull request's CI run
    .venv/bin/python scripts/preflight.py --quick     # all of it but the test suite
    .venv/bin/python scripts/preflight.py --daily     # the daily tier's tests too, as the daily run does
    .venv/bin/python scripts/preflight.py --changed   # only what your diff can affect
    .venv/bin/python scripts/preflight.py --only audits docs
    .venv/bin/python scripts/preflight.py --jobs 8    # 8 pytest workers and 8 audits at a time
    .venv/bin/python scripts/preflight.py --list

This file is the one list of CI's game-independent checks: the workflow
(`.github/workflows/ci.yml`) runs `preflight.py --ci --only <group>` once per
group, so a check added to `CHECKS` below runs in CI and here alike, and a
green preflight means a green pull request run. (The texture-dimension job is
separate: it needs `gfx/`.)

The daily tier (`DAILY_TESTS`) is the slow tests that ordinary pull requests
rarely break. Without `--daily` one runs only when the branch's diff against
`--base` touches what it reads, as on a pull request; the daily run and every
push to `main` run them all.

Checks run with CI's dummy game paths even on a machine with the game, so the
result here is CI's result; `--real-paths` uses the machine's own. Use the
venv's Python: the system one lacks numpy, pytest and ruff.

`--changed` is for the loop while you work, not the gate before a push. It
compares the branch and working tree with `origin/main` and drops groups the
diff cannot reach, and narrows the test run only when no mod content changed.

The test suite runs one pytest worker per CPU and the audits one per CPU at a
time; `--jobs N` caps both, for several runs sharing one machine (#1803).
While Victoria 3 is running on the machine, a run with no `--jobs` caps itself
(`game_running.py`), because a test run on every CPU starves the game.

Exit code: 0 when every check that ran passed, 1 otherwise.
"""
from __future__ import annotations

import argparse
import dataclasses
import fnmatch
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tokenize
from dataclasses import dataclass, field
from typing import Callable

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))

import game_running  # noqa: E402
import run_audits  # noqa: E402

PY = sys.executable

# Generator-owned files whose generator re-emits unformatted text, so
# normalizing them would be undone by the next reload (PR #272).
TAB_CHECK_PATHSPECS = (
    ":(glob)common/**/*.txt",
    ":(glob)events/**/*.txt",
    ":!:common/ideologies/modified.txt",
    ":!:common/scripted_effects/extra_law_consistency_generated.txt",
)

# Docs kept in CRLF. A Python rewrite without newline="" flips one to LF and
# turns a two-line edit into a thousand-line diff.
CRLF_DOCS = (
    "docs/systems/journal_entry_systems.md",
    "docs/guides/gui_modding_guide.md",
    "docs/vanilla/treaty_articles_reference.md",
    "docs/vanilla/wonder_buildings_reference.md",
)

MOD_CONTENT = ("common/*", "events/*", "localization/*", "gui/*", "map_data/*", ".metadata/*")
PYTHON = ("*.py",)
DOCS = ("docs/*", "*.md")


@dataclass
class Ctx:
    env: dict
    ci: bool
    changed: list | None
    """Changed paths under --changed, else None (run everything)."""
    jobs: int | None = None
    """--jobs: pytest workers and audits at a time; None, one per CPU."""
    daily: bool = False
    """--daily: run the daily tier's tests too (DAILY_TESTS), as the daily run and a push to main do."""
    diff: list | None = None
    """The branch's changed paths against --base, which decide which daily-tier tests a pull request still runs.
    None: unknown (no merge base), so all of them run."""
    shard: tuple | None = None
    """--shard K/N as (K, N): run only the K-th of N parts of the test files (CI's pull request jobs)."""
    base: str = "origin/main"
    """--base: the ref a check that compares the branch with its base reads (new-kept-vars)."""


@dataclass
class Result:
    ok: bool
    output: str = ""
    skipped: str = ""
    note: str = ""
    """Printed under the check's line when it passes: what to know, never a failure (the stale screenshots)."""


@dataclass
class Check:
    id: str
    group: str
    title: str
    run: Callable[[Ctx], Result]
    triggers: tuple = ()
    """Path globs. Under --changed the check runs when a changed path matches
    one. Empty: always runs."""
    fix: str = ""
    """What to do when it fails."""
    slow: bool = False
    extra: dict = field(default_factory=dict)


# --------------------------------------------------------------------------- helpers

FAULTHANDLER_TIMEOUT = 900     # seconds one test may run before its traceback is dumped (#2227)


def sh(ctx: Ctx, argv, **kwargs) -> Result:
    """Run a command. In CI its output streams into the log as it comes; locally
    it is captured and shown only if the check fails."""
    if ctx.ci:
        code = subprocess.run(argv, cwd=REPO_ROOT, env=ctx.env, **kwargs).returncode
        return Result(code == 0)
    proc = subprocess.run(
        argv, cwd=REPO_ROOT, env=ctx.env, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **kwargs,
    )
    return Result(proc.returncode == 0, proc.stdout)


def command(*argv) -> Callable[[Ctx], Result]:
    return lambda ctx: sh(ctx, list(argv))


def git(*argv) -> str:
    return subprocess.run(
        ["git", *argv], cwd=REPO_ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    ).stdout


def matches(path: str, globs) -> bool:
    return any(fnmatch.fnmatch(path, g) for g in globs)


def changed_paths(base: str, required: bool = True) -> list | None:
    """Paths that differ from the merge base with `base`, committed or not, plus
    untracked files. With no merge base: SystemExit, or None when not `required`."""
    merge_base = git("merge-base", "HEAD", base).strip()
    if not merge_base:
        if not required:
            return None
        raise SystemExit(
            f"--changed: no merge base with {base}. Fetch it (`git fetch origin main`) "
            "or pass --base <ref>."
        )
    # --no-renames: a renamed file counts under both names, and git reads no file's contents to pair them (CI's
    # checkout fetches contents on demand).
    paths = set(git("diff", "--name-only", "--no-renames", merge_base).split("\n"))
    paths |= set(git("ls-files", "--others", "--exclude-standard").split("\n"))
    paths.discard("")
    return sorted(paths)


# --------------------------------------------------------------------------- checks

def check_compile_311(ctx: Ctx) -> Result:
    """A pull request's CI runs Python 3.12 alone, and a push to main and the daily run use 3.11 too: so byte-compile
    the tracked Python files with python3.11 as well, and 3.12-only syntax fails on the pull request. CI's checks job
    sets up 3.11 beside its own Python, so there it is required. A machine without python3.11 skips it, and
    check_py311_fstrings, the commonest case, stands in."""
    if sys.version_info[:2] == (3, 11):
        return Result(True, skipped="this Python is 3.11: the compile check already is")
    py311 = shutil.which("python3.11")
    if py311 is None:
        if ctx.ci:
            return Result(False, "No python3.11 on PATH: the CI job must set up 3.11 beside its own Python.")
        return Result(True, skipped="no python3.11 here: the py311 f-string scan stands in")
    # The tracked files that are on disk (CI's sparse checkout leaves gfx/ out), never a local .venv's packages.
    files = [f for f in git("ls-files", "*.py").split("\n") if f and os.path.isfile(os.path.join(REPO_ROOT, f))]
    if ctx.changed is not None:
        files = [f for f in files if f in set(ctx.changed)]
    if not files:
        return Result(True, skipped="no Python file changed")
    # The byte-code goes to a temporary folder (PYTHONPYCACHEPREFIX), not beside the files. Chunked: the list is long.
    out, ok = [], True
    with tempfile.TemporaryDirectory(prefix="preflight311-") as cache:
        ctx311 = dataclasses.replace(ctx, env={**ctx.env, "PYTHONPYCACHEPREFIX": cache})
        for i in range(0, len(files), 400):
            res = sh(ctx311, [py311, "-m", "compileall", "-q", *files[i:i + 400]])
            ok = ok and res.ok
            out.append(res.output)
    return Result(ok, "".join(out))


def check_py311_fstrings(ctx: Ctx) -> Result:
    """CI also runs Python 3.11, which rejects what 3.12 allows inside an
    f-string's braces (PEP 701): the string's own quote, a backslash, a comment.
    3.12's compileall can't see it, so scan the tokens. compile311 runs 3.11
    itself where python3.11 is installed (CI's checks job); this scan is the
    stand-in on a machine without it."""
    if sys.version_info < (3, 12):
        return Result(True, skipped="this Python is 3.11: compileall already rejects them")
    files = git("ls-files", "*.py").split("\n")
    if ctx.changed is not None:
        files = [f for f in files if f in set(ctx.changed)]
    problems = []
    for rel in filter(None, files):
        path = os.path.join(REPO_ROOT, rel)
        try:
            with open(path, "rb") as fh:
                source = fh.read()
            tokens = list(tokenize.tokenize(io.BytesIO(source).readline))
        except (OSError, tokenize.TokenError, SyntaxError):
            continue  # compileall reports a file that doesn't parse
        stack = []
        for tok in tokens:
            if tok.type == tokenize.FSTRING_START:
                quote = tok.string.lstrip("rRbBfFuU")
                stack.append((quote, tok.start[0]))
            elif tok.type == tokenize.FSTRING_END:
                if stack:
                    stack.pop()
            elif stack and tok.type != tokenize.FSTRING_MIDDLE:
                quote, line = stack[-1]
                why = None
                if tok.type == tokenize.COMMENT:
                    why = "a comment"
                elif "\\" in tok.string:
                    why = "a backslash"
                elif len(quote) == 1 and quote in tok.string:
                    why = f"its own quote ({quote})"
                elif len(quote) == 1 and tok.type in (tokenize.NL, tokenize.NEWLINE):
                    why = "a line break"
                if why:
                    problems.append(f"{rel}:{tok.start[0]}: f-string holds {why} inside its braces")
    if problems:
        return Result(False, "\n".join(sorted(set(problems))))
    return Result(True)


def check_tabs(ctx: Ctx) -> Result:
    files = [f for f in git("ls-files", *TAB_CHECK_PATHSPECS).split("\n") if f]
    if not files:
        # Never pass an empty argv to the formatter: it would check nothing and
        # still exit 0, so a broken pathspec would look like a pass.
        return Result(False, "The tab check matched no files: TAB_CHECK_PATHSPECS is stale.")
    if ctx.changed is not None:
        files = [f for f in files if f in set(ctx.changed)]
        if not files:
            return Result(True, skipped="no Paradox .txt file changed")
    # Chunked: the full list is thousands of paths.
    out, ok = [], True
    for i in range(0, len(files), 400):
        res = sh(ctx, [PY, "scripts/format_paradox_tabs.py", "--check", *files[i:i + 400]])
        ok = ok and res.ok
        out.append(res.output)
    return Result(ok, "".join(out))


def check_organize_loc(ctx: Ctx) -> Result:
    res = sh(ctx, [PY, "organize_loc.py", "--check"])
    if not res.ok or not ctx.ci:
        return res
    # CI also runs the writer and checks the tree: git diff catches tracked
    # edits and deletions, status catches newly created files (#613, #617).
    writer = sh(ctx, [PY, "organize_loc.py"])
    dirty = git("status", "--porcelain", "--untracked-files=all", "--", "localization/")
    if writer.ok and not dirty.strip():
        return Result(True)
    print(dirty)
    return Result(False, dirty)


def check_line_endings(ctx: Ctx) -> Result:
    problems = []
    for rel in CRLF_DOCS:
        try:
            with open(os.path.join(REPO_ROOT, rel), "rb") as fh:
                data = fh.read()
        except OSError:
            problems.append(f"{rel}: missing (update CRLF_DOCS in scripts/preflight.py if it moved)")
            continue
        lines = data.count(b"\n")
        crlf = data.count(b"\r\n")
        if crlf != lines:
            problems.append(f"{rel}: {lines - crlf} of {lines} lines end in LF; this file is CRLF")
    return Result(not problems, "\n".join(problems))


# Code whose tests are not named for it: a change to one also runs these. The
# server's routes moved into server/ (#1537), where no file has a test_<name>.
RELATED_TESTS = {
    "mod_state_server.py": ("test_server_split.py", "test_server_routes.py", "test_query.py",
                            "test_mod_state_server_endpoints.py"),
    "server/": ("test_server_split.py", "test_server_routes.py", "test_query.py",
                "test_mod_state_server_endpoints.py"),
}


# --------------------------------------------------------------------------- the daily tier

@dataclass(frozen=True)
class Daily:
    """A test that a pull request runs only when its diff touches what the test reads. The daily run (cron, on
    `main`) and every push to `main` run it whatever changed (`--daily`)."""
    test: str
    """A test file, a class in it (`test_x.py::Class`), or one test (`test_x.py::Class::test_name`)."""
    why: str
    """What it guards, and why an ordinary pull request rarely breaks that."""
    reads: tuple = ()
    """Path globs besides the test file itself and the module it is named for (`test_x.py`: any `x.py`)."""

    @property
    def file(self) -> str:
        return self.test.split("::", 1)[0]

    def touched_by(self, paths) -> bool:
        module = self.file[len("test_"):]
        return any(p == self.file or os.path.basename(p) == module or matches(p, self.reads) for p in paths)


# A test belongs here only when it is slow AND ordinary content pull requests rarely break it. Never a test that
# guards what the engine accepts in silence and content commonly gets wrong (duplicate keys, BOMs, missing loc, scope
# errors): those are the audits' and the PR run's. When unsure, leave it out. Each entry names what it reads, so the
# pull request that changes that still runs it.
DAILY_TESTS: tuple[Daily, ...] = (
    # Chosen 2026-12-04 from CI's slowest tests (--durations=25 of runs of 2026-12-03/04) and files timed locally a
    # batch at a time. A range of seconds in CI is over those runs: the runners differ about twofold in speed.
    Daily("test_econ_growth_sim.py",
          "The growth sim, a balance tool (#1034), on toy data, its committed dataset and the mod's own numbers: "
          "TestScenarios and TestSweep load the mod's buildings, production methods, technologies, goods, script "
          "values and defines (econ_sim_data.load_mod_data). A content pull request that renames or retunes one of "
          "those can break the tool, never the game, and the daily run reports it. Over 200 s timed locally beside "
          "other runs; TestCli alone 40 to 51 s in CI.",
          ("scripts/analysis/econ_*", "common/defines/extra_defines.txt")),
    Daily("test_econ_sim_data.py::TestNumbers::test_load_is_fast",
          "A CPU-time bound on the growth sim's data load (about 6 s alone): a busy machine stretches CPU time too, "
          "and it failed a full preflight at 30.4 s against its 30 s limit with the load average at 15, on a branch "
          "that never touched it (#2432). A pull request that changes the loader or the parsers under it still "
          "runs it.",
          ("scripts/analysis/econ_*", "mod_state.py", "paradox_file_parser.py", "vanilla_parsed.py")),
    Daily("test_script_argument_audit.py::LiveTreeTests",
          "script_argument_audit over the whole mod: the same check the audits run on every pull request "
          "(--strict). 32 to 51 s in CI.",
          ("script_argument_audit.py",)),
    Daily("test_culture_merge_census.py::CallsMatchTheirHelpersTest",
          "script_argument_audit over the whole mod again, read for the culture merge files (the audits run it on "
          "every pull request), and that the census helpers are called. 31 to 50 s in CI.",
          ("common/*/te_culture_merge*", "scripts/generators/gen_culture_merge*", "script_argument_audit.py")),
    Daily("test_culture_merge_entries.py::HelpersTest::test_every_call_matches_its_helper",
          "As the census one: script_argument_audit for the merge entries' files, and that their helpers are "
          "called. 31 to 48 s in CI.",
          ("common/*/te_culture_merge*", "scripts/generators/gen_culture_merge*", "script_argument_audit.py")),
    Daily("test_loc_root_context_audit.py::RepoTests",
          "loc_root_context_audit over the whole mod (the audits run it on every pull request), and that its walk "
          "reaches as far as it did. A one-line status_desc naming a missing key, which only its "
          "test_every_status_desc_gives_its_keys caught, is script_loc_reference_audit's since 2026-12-04, also on "
          "every pull request. Its setUpClass took 55 to 78 s in CI.",
          ("national_info_binding.py", "gui_test_helpers.py", "test_te_system_tab_bodies.py",
           "scripts/generators/gen_te_systems_window.py")),
    Daily("test_release_census_inputs.py",
          "scripts/release/comment_out_census_inputs.py, run on a copy of common/ and events/: only for a release "
          "cut without the census, which releases since 1.2.0 are not. 39 to 59 s in CI.",
          ("scripts/release/*", "common/modifier_type_definitions/demographics_*modifier_types.txt",
           "common/laws/te_demog_law_injections.txt", "common/technology/technologies/te_demog_tech_injections.txt",
           "common/production_methods/te_skill_levels_generated_injects.txt",
           "common/laws/te_migrant_skill_law_injections.txt")),
    Daily("test_journal_map_scales.py",
          "The Map Room's generated color scales against their generator, at 291,000 points. Only the generator "
          "and its own files change them. About 85 s in CI before passed subtests stopped making reports, about "
          "45 s timed locally after.",
          ("scripts/generators/*journal_map*", "common/*/te_journal_map*",
           "common/journal_entries/je_global_warming.txt", "common/journal_entries/je_nuclear_program.txt",
           "common/journal_entries/je_covert_warfare.txt", "common/journal_entries/je_united_nations.txt",
           "common/journal_entries/je_cultural_hegemony.txt", "common/journal_entries/je_grand_monuments.txt",
           "common/journal_entries/je_colonial_empire.txt")),
)


def daily_left_out(tests, diff):
    """What a run without --daily leaves out: (test files, test node ids to --deselect). A daily-tier test whose file is
    not in `tests` is not run anyway; one the diff touches stays in. `diff` None (unknown) keeps every one."""
    if diff is None:
        return [], []
    files, nodes = [], []
    for entry in DAILY_TESTS:
        if entry.file not in tests or entry.touched_by(diff):
            continue
        if "::" not in entry.test:
            files.append(entry.test)
        else:
            # --deselect takes a prefix of the node id: a class's ends in "::", or it would take ClassTwo too
            nodes.append(entry.test + "::" if entry.test.count("::") == 1 else entry.test)
    return files, nodes


# --------------------------------------------------------------------------- CI's test jobs

# Seconds a test file took, for splitting the files between CI's parts in about equal time (--shard). Only the balance
# rests on these figures, never which tests run: a file not listed counts SHARD_DEFAULT_SECONDS, and a stale figure
# only makes one part a little longer. Refresh them from a CI log's "slowest 40 files" (--file-durations).
SHARD_WEIGHTS: dict[str, float] = {
    # 2026-12-24: the 40 slowest files of each part in PR 3009's run, each part's runner scaled to the figures before
    # it; the files the next pull request made faster are halved.
    "test_econ_growth_sim.py": 176.0,
    "test_journal_map_scales.py": 105.0,
    "test_seabed_allocation.py": 101.7,
    "test_pa_actor_reach.py": 96.8,
    "test_release_census_inputs.py": 87.0,
    "test_launch_windows.py": 80.7,
    "test_culture_merge_entries.py": 79.5,
    "test_script_argument_audit.py": 73.0,
    "test_colony_ships.py": 72.6,
    "test_pa_identity_audit.py": 71.7,
    "test_gen_culture_merges.py": 59.3,
    "test_un_layout.py": 56.6,
    "test_delayed_event_trigger_audit.py": 54.0,
    "test_event_guarantees.py": 51.9,
    "test_on_action_index.py": 50.8,
    "test_tax_code_ai.py": 46.6,
    "test_gen_private_actors.py": 46.0,
    "test_batch_investment.py": 45.9,
    "test_demographics_harness.py": 45.9,
    "test_culture_merge_census.py": 44.5,
    "test_demographics_fixed_point.py": 43.1,
    "test_flatten_scripted_effects.py": 42.7,
    "test_space_fleets.py": 40.8,
    "test_construction_market_ai_purchase.py": 40.2,
    "test_te_rebind_country.py": 39.9,
    "test_grand_monument_registry.py": 39.7,
    "test_demographics_registry.py": 38.6,
    "test_pa_privileges.py": 37.6,
    "test_private_actors_rivals.py": 37.3,
    "test_banking_overdraft_shed.py": 36.5,
    "test_private_actors_trust.py": 36.2,
    "test_tax_code_generated.py": 34.9,
    "test_check_gui_lint.py": 34.7,
    "test_colonial_empire_layout.py": 34.6,
    "test_solar_sites.py": 34.6,
    "test_banking_sim_extensions.py": 32.9,
    "test_culture_merge_switch.py": 31.4,
    "test_te_system_tab_bodies.py": 30.7,
    "test_private_actors_favor.py": 30.5,
    "test_nation_tab.py": 30.4,
    "test_nuclear_layout.py": 29.4,
    "test_space_race_layout.py": 29.0,
    "test_banking_crash_no_raise.py": 28.9,
    "test_private_actors_politics.py": 28.4,
    "test_demographics_late.py": 28.3,
    "test_gen_non_english_loc.py": 28.3,
    "test_culture_merge_mod_refs.py": 27.8,
    "test_loc_style_rules.py": 27.7,
    "test_ebase_assignment.py": 27.6,
    "test_debug_log_scope_audit.py": 27.0,
    "test_journal_map_modes.py": 26.9,
    "test_pa_container_actor.py": 26.7,
    "test_gen_assimilation_cultures.py": 26.2,
    "test_loc_ai_tells_recall.py": 25.9,
    "test_nuclear_deterrence.py": 25.3,
    "test_un_state_mirror.py": 24.9,
    "test_check_localization_files.py": 24.5,
    "test_private_actors_tech.py": 23.3,
    "test_market_capital_guard.py": 23.1,
    "test_check_loc_style.py": 20.4,
    "test_rb_politics.py": 20.1,
    "test_local_climate_comfort.py": 19.7,
    "test_pa_od_best.py": 19.6,
    "test_journal_entry_shape.py": 19.5,
    "test_te_help_pages.py": 19.3,
    "test_pa_org_tech_gates.py": 19.2,
    "test_culture_merge_notices.py": 19.1,
    "test_hidden_state_modifiers.py": 19.1,
    "test_demographics_family_census.py": 19.0,
    "test_tax_code_customs.py": 18.8,
    "test_tax_code_estimates.py": 18.8,
    "test_button_reason_audit.py": 18.5,
    "test_banking_layout.py": 18.3,
    "test_demographics_wave.py": 18.2,
    "test_loc_root_context_audit.py": 18.1,
    "test_private_actors_privilege.py": 18.0,
    "test_assimilation_cultures_pass.py": 17.8,
    "test_gen_demographics.py": 17.8,
    "test_local_climate_harshness.py": 17.8,
    "test_culture_merge_primary_reads.py": 17.6,
    "test_colony_people.py": 17.5,
    "test_global_warming_layout.py": 17.5,
    "test_engine_literal_forms.py": 17.3,
    "test_private_actors_favor_price.py": 17.2,
    "test_private_actors_scales.py": 16.8,
    "test_loc_style_queue.py": 16.5,
    "test_flat_crews.py": 16.4,
    "test_private_actors_holding_records.py": 16.3,
    "test_private_actors_workforce.py": 15.8,
    "test_seabed_local_only.py": 15.7,
    "test_gen_covert_tech_theft.py": 15.6,
    "test_private_actors_relief.py": 15.0,
    "test_space_fleet_battle.py": 15.0,
    "test_once_only_events.py": 14.8,
    "test_pa_movement_actor.py": 14.7,
    "test_private_actors_abroad.py": 14.7,
    "test_tax_code_console.py": 13.8,
    "test_construction_retooling.py": 13.7,
    "test_modifier_duration_audit.py": 13.7,
    "test_private_actors_power.py": 13.7,
    "test_game_qa_session.py": 13.5,
    "test_loc_corpus_tells.py": 13.5,
    "test_pa_secrets_laws.py": 13.1,
    "test_private_actors_suit.py": 13.1,
    "test_change_variable_init_audit.py": 13.0,
    "test_cultural_hegemony_layout.py": 13.0,
    "test_long_tooltip_audit.py": 12.8,
    "test_state_references.py": 12.8,
    "test_demographics_uploads.py": 12.6,
    "test_te_full_screen_layout.py": 12.5,
    "test_nuclear_delivery.py": 12.4,
    "test_demographics_model.py": 12.3,
    "test_terraforming.py": 12.3,
    "test_nuclear_survivors.py": 12.2,
    "test_random_list_weight_audit.py": 11.8,
    "test_modifier_field_audit.py": 11.7,
    "test_gui_reference_audit.py": 11.5,
    "test_monetary_rate_reach.py": 11.4,
    "test_resource_transition.py": 11.4,
    "test_nuclear_taboo.py": 11.3,
    "test_private_actors.py": 11.3,
    "test_colony_hold.py": 11.2,
    "test_game_qa_server.py": 11.2,
    "test_banking_scaling_modifiers.py": 11.1,
    "test_building_emissions.py": 10.9,
    "test_colony_costs.py": 10.9,
    "test_blanked_text.py": 10.7,
    "test_banking_points_live.py": 10.6,
    "test_private_actors_holding_requests.py": 10.6,
    "test_un_scaling_modifiers.py": 10.2,
    "test_hidden_modifier_audit.py": 10.1,
    "test_je_multiplier_scope_audit.py": 10.1,
    "test_delayed_state_events.py": 10.0,
    "test_pa_org.py": 10.0,
    "test_pa_org_names.py": 10.0,
    "test_private_actors_basis.py": 10.0,
    "test_rule_off_teardown.py": 10.0,
    "test_private_actors_moves.py": 9.9,
    "test_cultural_hegemony_specialties.py": 9.7,
    "test_space_program_decisions.py": 9.6,
    "test_budget_breakdown.py": 9.5,
    "test_culture_merge_threshold.py": 9.5,
    "test_faith_scene_audit.py": 9.5,
    "test_variable_guard_audit.py": 9.5,
    "test_private_actors_resume.py": 9.4,
    "test_trigger_range_audit.py": 9.4,
    "test_banking_monthly_change.py": 9.2,
    "test_engine_docs_render.py": 8.9,
    "test_private_actors_site.py": 8.9,
    "test_private_actors_window.py": 8.7,
    "test_deep_sea_rebalance.py": 8.4,
    "test_sr_solar_scaling_modifiers.py": 8.4,
    "test_mod_state_server_endpoints.py": 8.3,
    "test_audit_common.py": 8.2,
    "test_audit_registry.py": 8.2,
    "test_fold_vanilla_loc_accessors.py": 8.1,
    "test_private_actors_petition.py": 8.1,
}
SHARD_DEFAULT_SECONDS = 3.0


def heaviest_first(tests):
    """The test files by their SHARD_WEIGHTS seconds, slowest first, ties by name."""
    return sorted(tests, key=lambda t: (-SHARD_WEIGHTS.get(t, SHARD_DEFAULT_SECONDS), t))


def shard_files(tests, parts):
    """The test files in `parts` parts of about equal time: the heaviest first, each to the lightest part so far (ties
    by name, so files of one family alternate). The same list always splits the same way."""
    split = [[] for _ in range(parts)]
    load = [0.0] * parts
    for test in heaviest_first(tests):
        lightest = load.index(min(load))
        split[lightest].append(test)
        load[lightest] += SHARD_WEIGHTS.get(test, SHARD_DEFAULT_SECONDS)
    return [sorted(part) for part in split]


def parse_shard(text):
    """'K/N' as (K, N), 1 <= K <= N; '' or None as None."""
    if not text:
        return None
    match = re.fullmatch(r"(\d+)/(\d+)", text.strip())
    if not match or not 1 <= int(match.group(1)) <= int(match.group(2)):
        raise argparse.ArgumentTypeError(f"--shard takes K/N with 1 <= K <= N, not {text!r}")
    return int(match.group(1)), int(match.group(2))


# pytest's lines that name a failure: its short summary (-rfE) and xdist's word on a worker that died. A failing check
# shows the last 80 lines of its output, and a long traceback can fill them (an xdist INTERNALERROR on 2026-12-03 hid
# both FAILED lines), so check_tests repeats these at the end, where the tail always shows them.
TEST_FAILURE_LINE = re.compile(r"^(FAILED|ERROR) |\bnode down\b|replacing crashed worker|crashed while running")
TEST_FAILURES_SHOWN = 40


def failures_last(output: str) -> str:
    """The suite's output with the lines naming its failures repeated at the end (at most TEST_FAILURES_SHOWN)."""
    found = [line for line in output.splitlines() if TEST_FAILURE_LINE.search(line)]
    if not found:
        return output
    shown = found[:TEST_FAILURES_SHOWN]
    if len(found) > len(shown):
        shown.append(f"... and {len(found) - len(shown)} more: rerun with --only tests and read the full output")
    return output.rstrip() + "\n\nWhat failed (pytest's summary, repeated):\n" + "\n".join(shown) + "\n"


def check_tests(ctx: Ctx) -> Result:
    tests = sorted(f for f in git("ls-files", "test_*.py").split("\n") if f)
    tests += sorted(
        f for f in git("ls-files", "--others", "--exclude-standard", "test_*.py").split("\n") if f
    )
    if ctx.changed is not None and not any(matches(p, MOD_CONTENT + DOCS) for p in ctx.changed):
        # Python-only diff: the changed tests, and the test named for each
        # changed module. Anything touching mod content or docs runs the lot,
        # because any test may read them.
        wanted = set()
        for path in ctx.changed:
            base = os.path.basename(path)
            if base.startswith("test_") and base in tests:
                wanted.add(base)
            elif base.endswith(".py") and f"test_{base}" in tests:
                wanted.add(f"test_{base}")
            for prefix, related in RELATED_TESTS.items():
                if path == prefix or (prefix.endswith("/") and path.startswith(prefix)):
                    wanted.update(t for t in related if t in tests)
        if not wanted:
            return Result(True, skipped="no test is named for a changed file")
        tests = sorted(wanted)
    left_files, left_nodes = ([], []) if ctx.daily else daily_left_out(tests, ctx.diff)
    tests = [t for t in tests if t not in left_files]
    if not tests:
        return Result(True, skipped="only daily-tier tests are named for a changed file (run them with --daily)")
    if ctx.shard:
        part, parts = ctx.shard
        tests = shard_files(tests, parts)[part - 1]
        if not tests:
            return Result(True, skipped=f"part {part} of {parts} has no test file")
    # --dist loadfile runs each file whole on one worker, as unittest does;
    # under loadscope a file's classes are split and tearDownModule runs early.
    workers = str(ctx.jobs) if ctx.jobs else "auto"
    # The slowest files first, and xdist told to keep that order (its own is by number of tests): a six-minute file
    # started last leaves the other workers idle to the end.
    tests = heaviest_first(tests)
    argv = [PY, "-m", "pytest", "-n", workers, "--dist", "loadfile", "--no-loadscope-reorder",
            "-p", "no:cacheprovider", "-q", "-rfE"]
    # A test still running after this long has stalled (the slowest take a few minutes): pytest's faulthandler then
    # prints every thread's traceback while the job is alive, and an xdist worker's reaches the log. Twice a CI job hit
    # its 45-minute limit and was cancelled with no log at all, so nothing showed which test hung (#2227).
    argv += ["-o", f"faulthandler_timeout={FAULTHANDLER_TIMEOUT}"]
    argv += [f"--deselect={node}" for node in left_nodes]
    if ctx.ci:
        argv += ["--durations=25", "--file-durations=40"]
    if left_files or left_nodes:
        print(f"The daily tier: {len(left_files)} file(s) and {len(left_nodes)} test(s) left out, none touched by "
              f"this diff (--daily runs them).", flush=True)
    result = sh(ctx, argv + tests)
    if not result.ok and isinstance(result.output, str):
        result.output = failures_last(result.output)
    return result


def check_loc_style(ctx: Ctx) -> Result:
    """The style ratchet (a failure), then the report-only Vale rules' hits on the keys this branch changed (a note:
    "worth a look", never a failure). The note is kept out of a failing check's output, whose tail must show the
    findings, and out of CI."""
    verdict = sh(ctx, [PY, "scripts/analysis/check_loc_style.py", "--check", "--no-worth-a-look"])
    if not verdict.ok or ctx.ci:
        return verdict
    proc = subprocess.run([PY, "scripts/analysis/check_loc_style.py", "--worth-a-look"], cwd=REPO_ROOT, env=ctx.env,
                          text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return Result(True, verdict.output, note=proc.stdout.strip())


def check_effect_count(ctx: Ctx) -> Result:
    """Over the budget fails; past the lower warning line (WARN_LINE in the script) is a note, never a failure."""
    result = sh(ctx, [PY, "scripts/analysis/scripted_effect_budget.py", "--check"])
    if result.ok and isinstance(result.output, str):
        result.note = "\n".join(line for line in result.output.splitlines() if line.startswith("WARNING:"))
    return result


def check_guide_shots(ctx: Ctx) -> Result:
    """The shot manifest is valid (a failure), and the pictures whose files changed since they were taken (a note:
    CI can't take pictures, and the release checklist refreshes them). Under --changed, only the pictures this diff
    reaches."""
    valid = sh(ctx, [PY, "scripts/image_pipeline/guide_shots.py"])
    if not valid.ok:
        return valid
    proc = subprocess.run([PY, "scripts/image_pipeline/guide_shots_stale.py", "--json"], cwd=REPO_ROOT, env=ctx.env,
                          text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        found = json.loads(proc.stdout)
    except ValueError:
        return Result(True, note="the staleness report did not run: " + (proc.stderr.strip().splitlines() or ["?"])[-1])
    if found.get("shallow"):
        return Result(True)
    stale = found.get("stale") or {}
    if ctx.changed is not None:
        mine = set(ctx.changed)
        stale = {sid: info for sid, info in stale.items() if mine & set(info["files"])}
    if not stale:
        return Result(True)
    lines = ["%s: %s" % (sid, ", ".join(info["files"][:3]) + (" ..." if len(info["files"]) > 3 else ""))
             for sid, info in list(stale.items())[:6]]
    if len(stale) > 6:
        lines.append("... and %d more" % (len(stale) - 6))
    lines.append("%d picture(s) may be stale: python3 scripts/image_pipeline/guide_shots_stale.py. Refresh them on "
                 "a major release (docs/guides/release_checklist.md)" % len(stale))
    return Result(True, note="\n".join(lines))


def jobs_beside_game(jobs: int | None, ci: bool, running: Callable[[], bool] | None = None) -> int | None:
    """`--jobs` as given. With none given, the cap a run keeps to while Victoria 3 is running on the machine: every
    CPU busy in WSL tripled the game's weekly ticks (`game_running.py`). Never in CI."""
    if jobs is not None or ci:
        return jobs
    if running is None:
        running = lambda: game_running.game_running(max_age=0)  # noqa: E731
    return game_running.workers_beside_game() if running() else None


def check_audits(ctx: Ctx) -> Result:
    argv = [PY, "scripts/run_audits.py"]
    if ctx.jobs:
        argv += ["--jobs", str(ctx.jobs)]
    return sh(ctx, argv)


def check_tooltip_new_vars(ctx: Ctx) -> Result:
    """A variable the branch adds and other code keeps set is still unset on a save from before the branch, until
    the keeper next runs: flag its reads after a write in a body a tooltip walks (#2404). Needs the base, so it is a
    check of its own and not one of run_audits.py's."""
    if not git("merge-base", "HEAD", ctx.base).strip():
        return Result(True, skipped=f"no merge base with {ctx.base} (fetch it, or pass --base <ref>)")
    return sh(ctx, [PY, "tooltip_walk_variable_audit.py", "--base", ctx.base, "--strict"])


CHECKS: tuple[Check, ...] = (
    # --- python ---------------------------------------------------------------
    Check("compile", "python", "Byte-compile every Python file",
          command(PY, "-m", "compileall", "-q", "."), PYTHON),
    Check("compile311", "python", "Byte-compile every Python file with Python 3.11 too",
          check_compile_311, PYTHON,
          fix="Rewrite what 3.11 rejects (the error names the file and line), or install python3.11 to see it."),
    Check("py311", "python", "No f-string syntax Python 3.11 rejects",
          check_py311_fstrings, PYTHON,
          fix="Lift the quoted or backslashed part out of the braces into a variable."),
    Check("ruff", "python", "Lint (ruff, pyflakes rules)",
          command(PY, "-m", "ruff", "check", "."), PYTHON + ("ruff.toml",)),
    # --- tests ----------------------------------------------------------------
    Check("tests", "tests", "Unit tests (pytest, one worker per CPU)",
          check_tests, slow=True,
          fix="Rerun one file with `.venv/bin/python -m pytest test_<name>.py -q`."),
    # --- content --------------------------------------------------------------
    Check("tabs", "content", "Paradox tab indentation",
          check_tabs, ("common/*", "events/*", "scripts/format_paradox_tabs.py"),
          fix="Run `python3 scripts/format_paradox_tabs.py <files>` on the files it names."),
    Check("loc-files", "content", "Localization file sanity (BOM, header, duplicate keys, quotes)",
          command(PY, "scripts/analysis/check_localization_files.py"),
          ("localization/*", "i18n/*", "scripts/analysis/check_localization_files.py")),
    Check("spelling", "content", "Localization and player guide spelling (American)",
          command(PY, "scripts/analysis/check_loc_spelling.py", "--check"),
          ("localization/*", "docs/player_guide/*", "scripts/analysis/check_loc_spelling.py"),
          fix="Run `python3 scripts/analysis/check_loc_spelling.py` (no --check) and commit what it rewrote."),
    Check("organize-loc", "content", "Localization keys sit where organize_loc files them",
          check_organize_loc, ("localization/*", "organize_loc.py"),
          fix="Run `python3 organize_loc.py` and commit everything it rewrote, new files and deletions included."),
    Check("loc-style", "content", "In-game text: no new stock phrases (ratchet against a baseline)",
          check_loc_style,
          ("localization/*", "scripts/analysis/check_loc_style.py", "scripts/analysis/loc_style_baseline.txt",
           "scripts/analysis/check_player_guide_style.py", "scripts/analysis/vale_styles/*",
           "scripts/analysis/loc_style_rules.json", "scripts/analysis/vale_rules.py", "scripts/analysis/loc_corpus.py"),
          fix="Rewrite the text (docs/guides/loc_style_guide.md). If only baseline lines are stale, run "
              "`python3 scripts/analysis/check_loc_style.py --update` and commit the baseline."),
    Check("flavor-forms", "content", "Event flavor: no chain's dominant form has grown",
          command(PY, "scripts/analysis/flavor_forms.py", "--check"),
          ("localization/*", "scripts/analysis/flavor_forms.py", "scripts/analysis/flavor_forms_baseline.json"),
          fix="Write the new flavor text in a form the chain is short of "
              "(`python3 scripts/analysis/flavor_forms.py <namespace>`)."),
    Check("line-endings", "content", "The CRLF docs are still CRLF",
          check_line_endings, CRLF_DOCS,
          fix="Restore the file's line endings (`unix2dos <file>`, or redo the edit with "
              "newline=\"\" on read and write)."),
    Check("effect-count", "content", "Scripted effects stay under the line a player's game hangs at",
          check_effect_count,
          # Any script file: a second call of a one-caller effect keeps it in the deployed count.
          ("common/*", "events/*", "scripts/analysis/scripted_effect_budget.py", "scripts/flatten_scripted_effects.py",
           "game_qa/overlay.py"),
          fix="The count is of what deploy.sh ships, after it writes each one-caller effect into its caller. "
              "Free room rather than raise the budget: fold a family of near-copies into one parameterized effect "
              "(`python3 scripts/analysis/scripted_effect_budget.py --families` lists them), or drop a wrapper "
              "whose whole body is one call. Past about 8,190 with vanilla's, a player's game never finishes "
              "loading, and neither CI nor the QA harness can see it."),
    Check("script-size", "content", "The script the game expands at load stays well under the size seen to hang it",
          command(PY, "scripts/analysis/expansion_cost.py", "--check"),
          ("common/*", "events/*", "scripts/analysis/expansion_cost.py", "scripts/flatten_scripted_effects.py"),
          fix="Find the copies with `python3 scripts/analysis/expansion_cost.py --deployed --top 20`, and move the part of "
              "a big parameterized effect that uses no $PARAM$ to an effect of its own. Don't raise the budget: past "
              "about 223 M tokens a player's game has hung on load, and neither CI nor the QA harness can see it."),
    Check("template-reentry", "content", "No effect or trigger with parameters leads back to itself",
          command(PY, "scripts/analysis/template_reentry.py", "--check"),
          ("common/*", "events/*", "companions/*", "scripts/analysis/template_reentry.py"),
          fix="Give the inner call an effect of its own, as `sr_bt_each_foe_unit` is to `sr_bt_each_unit`: the same body "
              "under another name. The game locks an effect while it builds a copy of it, and a new game hung on load "
              "waiting for its own lock; most launches load all the same, so a launch doesn't clear one."),
    # --- audits ---------------------------------------------------------------
    Check("audits", "audits", "The offline audits (audit_registry.py), in parallel",
          check_audits, MOD_CONTENT + PYTHON + ("docs/engine/*", "vanilla_parsed/*"),
          fix="Each failing audit prints its own fix and suppression comment above."),
    Check("new-kept-vars", "audits",
          "A variable new on this branch is guarded where a tooltip walks a write and then a read of it",
          check_tooltip_new_vars,
          ("common/*", "events/*", "tooltip_walk_variable_audit.py", "variable_guard_audit.py",
           "event_context_audit.py", "script_call_graph.py", "audit_common.py"),
          fix="Guard each read it lists with `has_variable = <name>` (or compare with `?=`): a save from before "
              "this branch has no such variable until the code that keeps it next runs. "
              "`python3 tooltip_walk_variable_audit.py --base origin/main` prints the reads and the comment that "
              "suppresses an intended one."),
    # --- docs -----------------------------------------------------------------
    Check("audit-docs", "docs",
          "docs/guides/audits.md and python_tools.md's audit counts match the audit registry",
          command(PY, "audit_registry.py", "--check"),
          ("audit_registry.py", "docs/guides/audits.md", "docs/guides/python_tools.md",
           "mod_state_server.py"),
          fix="Run `python3 audit_registry.py --write`, make the hand edits it prints, and commit "
              "docs/guides/audits.md and docs/guides/python_tools.md."),
    Check("rosters", "docs", "Post-load rosters are documented",
          command(PY, "scripts/analysis/check_post_load_rosters.py"),
          ("mod_state_server.py", "server/post_load.py", "audit_registry.py", "docs/*", "CLAUDE.md",
           "scripts/analysis/check_post_load_rosters.py")),
    Check("guide-style", "docs", "Player guide style lint",
          command(PY, "scripts/analysis/check_player_guide_style.py", "--strict"),
          ("docs/player_guide/*", "companions/*/docs/player_guide.md", "localization/*",
           "scripts/analysis/check_player_guide_style.py")),
    Check("guide-shots", "docs", "The screenshot manifest is valid; stale pictures noted, never failed",
          check_guide_shots, ("docs/player_guide/*", "scripts/image_pipeline/guide_shots*", "gui/*", "common/*",
                              "localization/*", "game_qa/capture*"),
          fix="Run `python3 scripts/image_pipeline/guide_shots.py` and fix what it prints (a new picture or "
              "`<!-- screenshot: -->` spot needs an entry in its SHOTS)."),
    Check("guide-pdf", "docs", "Player guide PDF matches its sources",
          command(PY, "scripts/build_player_guide.py", "--check"),
          ("docs/player_guide/*", "scripts/build_player_guide.py", "scripts/player_guide_figures.py"),
          fix="Run `.venv/bin/python scripts/build_player_guide.py` and commit the PDF with the chapters."),
)

GROUPS = tuple(dict.fromkeys(c.group for c in CHECKS))


def select(args, changed):
    chosen = []
    for check in CHECKS:
        if args.only and check.group not in args.only and check.id not in args.only:
            continue
        if check.group in args.skip or check.id in args.skip:
            continue
        if args.quick and check.slow:
            continue
        if changed is not None and check.triggers and not any(matches(p, check.triggers) for p in changed):
            continue
        chosen.append(check)
    return chosen


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    names = ", ".join(GROUPS)
    parser.add_argument("--only", nargs="+", default=[], metavar="NAME",
                        help=f"Run only these groups ({names}) or check ids.")
    parser.add_argument("--skip", nargs="+", default=[], metavar="NAME",
                        help="Leave out these groups or check ids.")
    parser.add_argument("--quick", action="store_true", help="Leave out the test suite.")
    parser.add_argument("--daily", action="store_true",
                        help="Run the daily tier's tests too (DAILY_TESTS), as the daily run and a push to main do. "
                             "Without it a daily-tier test runs only when the diff against --base touches what it "
                             "reads, as on a pull request.")
    parser.add_argument("--changed", action="store_true",
                        help="Run only what the diff against --base can affect.")
    parser.add_argument("--shard", type=parse_shard, default=None, metavar="K/N",
                        help="Run only part K of N of the test files, split in about equal time (CI runs a pull "
                             "request's tests as 1/4 to 4/4).")
    parser.add_argument("--base", default="origin/main",
                        help="Ref the branch's diff is taken against, for --changed, the daily tier and "
                             "the new-kept-vars check.")
    parser.add_argument("--ci", action="store_true",
                        help="CI mode: stream each check's output, and run organize_loc's writer.")
    parser.add_argument("--real-paths", action="store_true",
                        help="Use this machine's game paths instead of CI's dummy ones.")
    parser.add_argument("--jobs", type=int, default=None, metavar="N",
                        help="Run the tests on N pytest workers and the audits N at a time (default: one per "
                             "CPU). Cap it when several runs share the machine.")
    parser.add_argument("--list", action="store_true", help="List the checks and exit.")
    args = parser.parse_args(argv)
    if args.jobs is not None and args.jobs < 1:
        parser.error("--jobs takes a whole number of 1 or more")

    known = set(GROUPS) | {c.id for c in CHECKS}
    unknown = [n for n in args.only + args.skip if n not in known]
    if unknown:
        parser.error(f"unknown group or check: {', '.join(unknown)} (known: {', '.join(sorted(known))})")

    if args.list:
        for check in CHECKS:
            print(f"{check.group:8} {check.id:13} {check.title}")
        return 0

    changed = changed_paths(args.base) if args.changed else None
    if changed is not None and not changed:
        print(f"Nothing differs from {args.base}; nothing to check.")
        return 0
    jobs = jobs_beside_game(args.jobs, args.ci)
    if jobs != args.jobs:
        print(f"Victoria 3 is running: tests and audits run {jobs} at a time so the game keeps its CPUs. A full "
              f"suite takes over an hour this way: prefer --quick and the system's own test files, and leave the rest to "
              f"CI. "
              f"{game_running.ENV_SWITCH}=off, or --jobs N, overrides.", flush=True)
    ctx = Ctx(env=run_audits.child_env(args.real_paths), ci=args.ci, changed=changed, jobs=jobs,
              daily=args.daily, shard=args.shard, base=args.base)
    checks = select(args, changed)
    if not checks:
        print("No check applies to this selection.")
        return 0
    if not args.daily and any(c.id == "tests" for c in checks):
        ctx.diff = changed if changed is not None else changed_paths(args.base, required=False)
        if ctx.diff is None:
            print(f"No merge base with {args.base}, so the daily tier runs too (fetch it, or pass --base <ref>).",
                  flush=True)

    failed = []
    started = time.monotonic()
    for check in checks:
        if args.ci:
            print(f"::group::{check.title}", flush=True)
        elif check.slow:
            print(f"....  {check.id:13} {check.title} (a few minutes)", flush=True)
        t0 = time.monotonic()
        result = check.run(ctx)
        seconds = time.monotonic() - t0
        if args.ci:
            print("::endgroup::", flush=True)
        if result.skipped:
            print(f"skip  {check.id:13} {result.skipped}", flush=True)
            continue
        if result.ok:
            print(f"ok    {check.id:13} {check.title}  ({seconds:.0f}s)", flush=True)
            for line in result.note.splitlines():
                print("      note: " + line, flush=True)
            continue
        failed.append(check)
        if args.ci:
            print(f"::error title={check.title}::{check.title} failed. {check.fix}", flush=True)
        print(f"FAIL  {check.id:13} {check.title}  ({seconds:.0f}s)")
        tail = result.output.rstrip().splitlines()[-80:]
        for line in tail:
            print("      " + line)
        if check.fix:
            print(f"      Fix: {check.fix}")
        print(f"      Rerun: {os.path.basename(PY)} scripts/preflight.py --only {check.id}", flush=True)

    total = time.monotonic() - started
    ran = len(checks)
    if failed:
        print(f"\n{len(failed)} of {ran} checks failed in {total:.0f}s: " + ", ".join(c.id for c in failed))
        return 1
    scope = " (scoped to the diff: run without --changed before you push)" if args.changed else ""
    left_out = " The test suite was left out." if args.quick else ""
    print(f"\nAll {ran} checks passed in {total:.0f}s{scope}.{left_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
