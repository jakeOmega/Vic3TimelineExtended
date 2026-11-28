"""The PreToolUse hook that refuses a long-running Bash command without its own `timeout`
(`.claude/hooks/bash_timeout.py`, registered in `.claude/settings.json`).

On 2026-11-28 a background preflight hung for half an hour after a pytest-xdist worker died, bounded only by the
Bash tool's 40-minute ceiling. The hook refuses a run of pytest, unittest, a test file, preflight, the audits, the
player guide build or `vanilla_parsed.py build` unless a coreutils `timeout` sits in the same simple command.
Each case here feeds the hook the JSON Claude Code sends on stdin and reads its decision: refused, or no opinion.

Also checked: the settings file runs the script by the documented command, `.gitignore` lets both be committed,
and every command the repo's own guidance gives (CLAUDE.md, `.claude/rules/`, the skills) passes the hook, so an
agent copying one is not refused.

Run: python3 -m pytest test_bash_timeout_hook.py -q
"""

import ast
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent
HOOK = ROOT / ".claude" / "hooks" / "bash_timeout.py"
SETTINGS = ROOT / ".claude" / "settings.json"

_spec = importlib.util.spec_from_file_location("bash_timeout", HOOK)
hook = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hook)


def payload(command, **tool_input):
    return {
        "session_id": "abc123",
        "cwd": str(ROOT),
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": dict({"command": command, "description": "a test"}, **tool_input),
    }


def decide(command, **tool_input):
    """The hook's reason for refusing `command`, or None when it lets it through (no output, exit 0)."""
    stdin = io.StringIO(json.dumps(payload(command, **tool_input)))
    stdout = io.StringIO()
    with mock.patch.object(sys, "stdin", stdin), mock.patch.object(sys, "stdout", stdout):
        code = hook.main()
    assert code == 0, code
    out = stdout.getvalue()
    if not out:
        return None
    decision = json.loads(out)["hookSpecificOutput"]
    assert decision["hookEventName"] == "PreToolUse"
    assert decision["permissionDecision"] == "deny"
    return decision["permissionDecisionReason"]


class HookCase(unittest.TestCase):
    def assertRefused(self, command, ceiling=None, **tool_input):
        reason = decide(command, **tool_input)
        self.assertIsNotNone(reason, "should be refused: %r" % command)
        if ceiling is not None:
            self.assertRegex(reason, r"run it as `[^`\n]*timeout %d " % ceiling, command)
        return reason

    def assertAllowed(self, command, **tool_input):
        self.assertIsNone(decide(command, **tool_input), "should be let through: %r" % command)


class TestUnwrapped(HookCase):
    """Each listed tool without a timeout is refused, with the ceiling for its size."""

    def test_the_whole_suite(self):
        self.assertRefused(".venv/bin/python -m pytest -n auto test_*.py", 1500)
        self.assertRefused("python3 -m pytest -n4 -q", 1500)
        self.assertRefused("pytest --numprocesses=4 .", 1500)

    def test_the_whole_suite_on_one_worker(self):
        self.assertRefused("python3 -m pytest", 3600)
        self.assertRefused("pytest -q test_*.py", 3600)
        self.assertRefused("pytest -n 0 test_*.py", 3600)
        self.assertRefused("python3 -m unittest discover -s . -p 'test_*.py'", 3600)
        self.assertRefused("python3 -m unittest", 3600)

    def test_one_or_a_few_files(self):
        self.assertRefused(".venv/bin/python -m pytest test_claude_md.py -q", 300)
        self.assertRefused("pytest test_a.py test_b.py::TestX::test_y -x", 300)
        self.assertRefused("python3 -m unittest test_claude_md -v", 300)
        self.assertRefused("python3 test_claude_md.py", 300)
        self.assertRefused(".venv/bin/python -m pytest test_demog*.py", 600)

    def test_preflight(self):
        self.assertRefused(".venv/bin/python scripts/preflight.py", 1500)
        self.assertRefused(".venv/bin/python scripts/preflight.py --changed", 1500)
        self.assertRefused(".venv/bin/python scripts/preflight.py --only tests", 1500)
        self.assertRefused(".venv/bin/python scripts/preflight.py --quick --jobs 2", 600)
        self.assertRefused(".venv/bin/python scripts/preflight.py --only audits docs", 600)
        self.assertRefused(".venv/bin/python scripts/preflight.py --skip tests", 600)
        self.assertRefused("./scripts/preflight.py", 1500)

    def test_the_other_tools(self):
        self.assertRefused(".venv/bin/python scripts/run_audits.py prev_scope silent_variable", 600)
        self.assertRefused(".venv/bin/python scripts/build_player_guide.py", 300)
        self.assertRefused("python3 vanilla_parsed.py build", 900)

    def test_python_flags_before_the_module(self):
        self.assertRefused("python3 -u -m pytest test_x.py")
        self.assertRefused("python3 -Bm pytest test_x.py")
        self.assertRefused("python3 -mpytest test_x.py")
        self.assertRefused("python3 -X dev -W ignore -m pytest test_x.py")
        self.assertRefused("python3 -I scripts/preflight.py --quick")

    def test_a_test_run_from_python_c(self):
        self.assertRefused(""".venv/bin/python -c "import sys, pytest; sys.exit(pytest.main(['test_x.py']))" """, 300)
        self.assertAllowed("""timeout 300 .venv/bin/python -c "import pytest; pytest.main(['test_x.py'])" """)

    def test_timeout_zero_is_no_timeout(self):
        self.assertRefused("timeout 0 pytest test_x.py")


class TestWrapped(HookCase):
    def test_a_timeout_in_front(self):
        self.assertAllowed("timeout 1500 .venv/bin/python -m pytest -n auto test_*.py")
        self.assertAllowed("timeout 600 .venv/bin/python scripts/preflight.py --quick")
        self.assertAllowed("timeout 300 python3 test_claude_md.py")
        self.assertAllowed("timeout 25m .venv/bin/python scripts/preflight.py")
        self.assertAllowed("timeout 300 ./scripts/preflight.py --quick")
        self.assertAllowed("/usr/bin/timeout 300 pytest test_x.py")

    def test_timeout_options(self):
        self.assertAllowed("timeout -k 60 1500 .venv/bin/python scripts/preflight.py")
        self.assertAllowed("timeout --kill-after=60 1500 pytest")
        self.assertAllowed("timeout -s KILL --preserve-status 300 pytest test_x.py")
        self.assertAllowed("timeout --foreground 300 pytest test_x.py")

    def test_wrappers_on_either_side(self):
        self.assertAllowed("env -u PYTHONPATH timeout 300 .venv/bin/python -m pytest test_x.py")
        self.assertAllowed("timeout 300 env -u PYTHONPATH .venv/bin/python -m pytest test_x.py")
        self.assertAllowed("nice -n 10 timeout 300 pytest test_x.py")
        self.assertAllowed("timeout 300 nohup pytest test_x.py > log.txt 2>&1 &")
        self.assertAllowed("timeout 300 bash -c 'cd /x && pytest test_x.py'")


class TestCompound(HookCase):
    """The timeout has to be in the tool's own simple command."""

    def test_after_cd_and_other_commands(self):
        self.assertRefused("cd /x && .venv/bin/python -m pytest test_x.py", 300)
        self.assertRefused("ls; pytest test_x.py")
        self.assertRefused("git status || pytest test_x.py")
        self.assertRefused("echo start\npytest test_x.py")
        self.assertAllowed("cd /x && timeout 300 .venv/bin/python -m pytest test_x.py")
        self.assertAllowed("cd /x; timeout 300 pytest test_x.py; echo done")

    def test_a_timeout_on_another_command_does_not_count(self):
        self.assertRefused("timeout 60 git fetch && pytest test_x.py")
        self.assertRefused("pytest test_x.py | timeout 60 tail -5")

    def test_pipes(self):
        self.assertRefused(".venv/bin/python scripts/preflight.py --quick 2>&1 | tail -20", 600)
        self.assertAllowed("timeout 600 .venv/bin/python scripts/preflight.py --quick 2>&1 | tail -20")
        self.assertAllowed("timeout 300 pytest test_x.py |& tee out.txt")

    def test_variable_prefixes(self):
        reason = self.assertRefused("VIC3_X=1 FOO='a b' .venv/bin/python -m pytest test_x.py", 300)
        self.assertIn("`VIC3_X=1 FOO='a b' timeout 300 .venv/bin/python -m pytest test_x.py`", reason)
        self.assertRefused("env -u PYTHONPATH .venv/bin/python -m pytest test_x.py")
        self.assertAllowed("VIC3_X=1 timeout 300 .venv/bin/python -m pytest test_x.py")

    def test_groups_subshells_and_keywords(self):
        self.assertRefused("( cd /x && pytest test_x.py )")
        self.assertRefused("{ pytest test_x.py; }")
        self.assertRefused("if pytest test_x.py; then echo ok; fi")
        self.assertRefused("out=$(pytest test_x.py)")
        self.assertRefused("for f in a b; do pytest test_x.py; done")
        self.assertRefused("time -p pytest test_x.py")
        self.assertRefused("nohup .venv/bin/python scripts/preflight.py > log.txt 2>&1 &")

    def test_a_shell_command_string(self):
        self.assertRefused("bash -c 'pytest test_x.py'")
        self.assertRefused("bash -lc \"cd /x && pytest test_x.py\"")
        self.assertAllowed("bash -c 'timeout 300 pytest test_x.py'")

    def test_a_line_continuation(self):
        self.assertRefused(".venv/bin/python scripts/run_audits.py a b \\\n    c d")
        self.assertAllowed("timeout 600 .venv/bin/python scripts/run_audits.py a b \\\n    c d")
        self.assertAllowed("timeout 600 \\\n  .venv/bin/python scripts/run_audits.py a b")

    def test_each_unbounded_run_is_named(self):
        reason = self.assertRefused("timeout 300 pytest test_a.py && pytest test_b.py; scripts/preflight.py")
        self.assertIn("`timeout 300 pytest test_b.py`", reason)
        self.assertIn("`timeout 1500 scripts/preflight.py`", reason)
        self.assertNotIn("test_a.py", reason)


class TestMentions(HookCase):
    """A tool's name that is not a command word is not a run."""

    def test_echo_grep_and_friends(self):
        for command in (
            "echo pytest",
            'echo "run scripts/preflight.py first"',
            "grep -rn 'preflight.py' docs/",
            "grep -n pytest requirements.txt",
            'rg "python -m pytest" .claude/',
            'git grep -n "scripts/run_audits.py"',
            "git log --grep=pytest --oneline",
            "which pytest",
            "command -v pytest",
            "ls test_*.py",
            "cat test_claude_md.py",
            "sed -n 1,20p scripts/preflight.py",
            ".venv/bin/ruff check test_x.py scripts/preflight.py",
            ".venv/bin/pip install pytest-timeout",
            "pip show pytest",
            'python3 -c "import pytest; print(pytest.__version__)"',
            "python3 vanilla_parsed.py check",
            "python3 scripts/generators/gen_demographics.py --check",
            "python3 organize_loc.py",
        ):
            with self.subTest(command=command):
                self.assertAllowed(command)

    def test_quoted_messages(self):
        self.assertAllowed('git commit -m "Run pytest; then scripts/preflight.py && done"')
        self.assertAllowed("gh pr create --title 'Wrap pytest' --body 'run: pytest | tail; preflight.py'")
        self.assertAllowed('echo "it\'s ok: \\"pytest\\" (quoted); scripts/preflight.py"')

    def test_heredoc_bodies(self):
        self.assertAllowed("cat <<'EOF'\npytest -q\n.venv/bin/python scripts/preflight.py\nEOF")
        self.assertAllowed("cat > notes.md <<EOF\n- run pytest\npytest test_x.py\nEOF\necho written")
        self.assertAllowed("cat <<-EOF\n\tpytest\n\tEOF")
        self.assertAllowed("python3 - <<'PY'\nimport subprocess\nsubprocess.run(['pytest'])\nPY")
        self.assertAllowed(
            "git commit -m \"$(cat <<'EOF'\nAdd the hook\n\nIt refuses \"pytest\" and\n"
            "scripts/preflight.py without a timeout; see `timeout 1500`.\nEOF\n)\""
        )

    def test_a_heredoc_does_not_hide_what_follows_it(self):
        self.assertRefused("cat <<EOF > notes.txt\nhello\nEOF\npytest test_x.py")
        self.assertRefused("echo 'a << b'\npytest test_x.py")


class TestExemptions(HookCase):
    def test_the_mod_state_server(self):
        self.assertAllowed(".venv/bin/python mod_state_server.py")
        self.assertAllowed(
            "cd /x && VIC3_SKIP_POST_LOAD_GENERATORS=1 nohup .venv/bin/python mod_state_server.py > s.log 2>&1 &"
        )
        self.assertAllowed(".venv/bin/python mod_state_server.py", run_in_background=True)

    def test_the_escape_hatch(self):
        self.assertAllowed(".venv/bin/python -m pytest test_x.py -s  # no-timeout: stepping through a hang")
        self.assertAllowed("# no-timeout: a debugging session\npytest test_x.py")

    def test_the_escape_hatch_needs_a_reason_and_a_real_comment(self):
        self.assertRefused("pytest test_x.py  # no-timeout:")
        self.assertRefused("pytest test_x.py  # long one")
        self.assertRefused('echo "# no-timeout: not a comment"; pytest test_x.py')
        self.assertRefused("cat <<EOF\n# no-timeout: inside a heredoc\nEOF\npytest test_x.py")

    def test_the_message_names_the_escape_hatch(self):
        self.assertIn("# no-timeout: <reason>", self.assertRefused("pytest"))

    def test_help_and_listings(self):
        self.assertAllowed("pytest --version")
        self.assertAllowed(".venv/bin/python -m pytest --help")
        self.assertAllowed(".venv/bin/python scripts/preflight.py --list")
        self.assertAllowed(".venv/bin/python scripts/run_audits.py -h")


class TestBackground(HookCase):
    """The Bash tool's own `timeout` and `run_in_background` change nothing."""

    def test_a_background_run_follows_the_rule(self):
        reason = self.assertRefused(".venv/bin/python scripts/preflight.py", 1500, run_in_background=True)
        self.assertIn("Bash tool's own `timeout` parameter does not count", reason)
        self.assertAllowed(
            "timeout 1500 .venv/bin/python scripts/preflight.py > /tmp/pf.log 2>&1", run_in_background=True
        )

    def test_the_tool_timeout_parameter_is_not_enough(self):
        reason = self.assertRefused(".venv/bin/python -m pytest test_x.py", timeout=600000)
        self.assertIn("does not count", reason)

    def test_a_foreground_refusal_skips_that_sentence(self):
        self.assertNotIn("does not count", self.assertRefused("pytest"))


class TestOtherInput(HookCase):
    def test_plain_commands(self):
        self.assertAllowed("ls")
        self.assertAllowed("git status --short && git log --oneline -3")
        self.assertAllowed("")

    def test_not_a_bash_call_or_not_json(self):
        for stdin in ("not json", json.dumps({"tool_name": "Read", "tool_input": {"file_path": "x"}}), "[]",
                      json.dumps({"tool_name": "Bash", "tool_input": {}})):
            with self.subTest(stdin=stdin):
                out = io.StringIO()
                with mock.patch.object(sys, "stdin", io.StringIO(stdin)), mock.patch.object(sys, "stdout", out):
                    self.assertEqual(hook.main(), 0)
                self.assertEqual(out.getvalue(), "")

    def test_unbalanced_quotes_are_let_through(self):
        self.assertAllowed("echo 'unterminated")

    def test_an_internal_error_lets_the_command_through(self):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(hook, "analyze", side_effect=RuntimeError("boom")), \
                mock.patch.object(sys, "stdin", io.StringIO(json.dumps(payload("pytest")))), \
                mock.patch.object(sys, "stdout", out), mock.patch.object(sys, "stderr", err):
            self.assertEqual(hook.main(), 1)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("let through", err.getvalue())


class TestAsConfigured(unittest.TestCase):
    """The hook as Claude Code runs it: the settings file's command, in a shell, on the system Python."""

    def settings_command(self):
        settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
        groups = settings["hooks"]["PreToolUse"]
        commands = [h["command"] for g in groups if g.get("matcher") == "Bash" for h in g["hooks"]
                    if h["type"] == "command"]
        self.assertEqual(len(commands), 1, commands)
        return commands[0]

    def run_configured(self, command):
        env = dict(os.environ, CLAUDE_PROJECT_DIR=str(ROOT))
        return subprocess.run(
            ["sh", "-c", self.settings_command()], input=json.dumps(payload(command)), env=env,
            capture_output=True, text=True, timeout=60, cwd="/",
        )

    def test_the_settings_run_the_script_by_the_project_dir(self):
        self.assertIn('"$CLAUDE_PROJECT_DIR/.claude/hooks/bash_timeout.py"', self.settings_command())

    def test_it_refuses_and_allows_end_to_end(self):
        refused = self.run_configured("cd /x && .venv/bin/python scripts/preflight.py")
        self.assertEqual(refused.returncode, 0, refused.stderr)
        decision = json.loads(refused.stdout)["hookSpecificOutput"]
        self.assertEqual(decision["permissionDecision"], "deny")
        self.assertIn("timeout 1500", decision["permissionDecisionReason"])
        allowed = self.run_configured("timeout 1500 .venv/bin/python scripts/preflight.py")
        self.assertEqual((allowed.returncode, allowed.stdout), (0, ""), allowed.stderr)

    def test_git_tracks_the_settings_and_the_hook(self):
        for path in (".claude/settings.json", ".claude/hooks/bash_timeout.py"):
            with self.subTest(path=path):
                ignored = subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT).returncode
                self.assertEqual(ignored, 1, "%s is hidden by .gitignore" % path)
        ignored = subprocess.run(["git", "check-ignore", "-q", ".claude/settings.local.json"], cwd=ROOT).returncode
        self.assertEqual(ignored, 0, "settings.local.json is per-machine and stays ignored")

    def test_the_hook_runs_on_old_pythons(self):
        source = HOOK.read_text(encoding="utf-8")
        ast.parse(source, str(HOOK), feature_version=(3, 8))
        imports = set(re.findall(r"^import (\w+)|^from (\w+)", source, re.M))
        modules = {a or b for a, b in imports}
        self.assertLessEqual(modules, {"json", "os", "re", "shlex", "sys"}, "standard library only")


# Prose that names a tool rather than giving a command to run.
MENTIONS = {"pytest", "python3 -m unittest"}

# Commands in the guidance an agent copies: inline code spans and fenced blocks of CLAUDE.md, the rules files
# and the skills that start like a command.
GUIDANCE = [ROOT / "CLAUDE.md", *sorted((ROOT / ".claude" / "rules").glob("*.md")),
            *sorted((ROOT / ".claude" / "skills").glob("*/SKILL.md"))]
COMMAND_START = re.compile(r"^(?:[A-Z_]+=\S*\s+)*(?:timeout\b|env\b|pytest\b|\S*python3?\s|\./scripts/)")


def guidance_commands(text):
    commands = []
    for block in re.findall(r"^```[a-z]*\n(.*?)^```", text, re.M | re.S):
        commands.extend(c for c in re.split(r"(?<!\\)\n", block) if c.strip())
    text = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
    commands.extend(re.findall(r"(?<!`)`([^`\n]+)`(?!`)", text))
    return [c for c in commands if COMMAND_START.match(c.strip()) and c.strip() not in MENTIONS]


class TestGuidance(unittest.TestCase):
    def test_every_command_the_guidance_gives_passes_the_hook(self):
        found = 0
        for path in GUIDANCE:
            for command in guidance_commands(path.read_text(encoding="utf-8")):
                found += 1
                with self.subTest(file=path.relative_to(ROOT).as_posix(), command=command):
                    findings, escaped = hook.analyze(re.sub(r"<([\w ./|-]+)>", r"\1", command))
                    self.assertFalse(findings and not escaped, "add `timeout N` in front of the tool")
        self.assertGreater(found, 20)


if __name__ == "__main__":
    unittest.main()
