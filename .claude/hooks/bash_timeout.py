#!/usr/bin/env python3
"""PreToolUse hook on Bash: a long-running tool must run under its own `timeout`.

On 2026-11-28 a background `scripts/preflight.py` lost a pytest-xdist worker to
the out-of-memory killer and then waited forever at zero CPU; the Bash call's
own 40-minute ceiling was the only bound, and half an hour went before anyone
asked. So a command that runs one of the tools below is refused unless each
such invocation has a coreutils `timeout <duration>` (options such as `-k 60`
allowed) in the same simple command:

    pytest, python -m pytest, python -m unittest, a test_*.py file run as a
    script, scripts/preflight.py, scripts/run_audits.py,
    scripts/build_player_guide.py, vanilla_parsed.py build

The reason names the ceiling to give, about twice the tool's expected time
(`CEILINGS`): 1500 s for the whole suite on xdist workers or a full preflight,
600 for `--quick` or the audits, 300 for one or a few test files, 3600 for the
whole suite on one worker.
Exempt: mod_state_server.py (it is meant to run for hours), `--help`,
`--version` and preflight's `--list`, and any command carrying the comment
`# no-timeout: <reason>`. A background call follows the same rule: the Bash
tool's own `timeout` parameter can be far longer than the job and puts no exit
code 124 in the output.

Parsing is deliberately small: heredoc bodies are dropped, the rest is split
into simple commands at unquoted `; & | && || ( ) $( ` and newlines, and each
piece goes through shlex. Only a command word counts, so a tool's name in an
echo, a grep pattern, a quoted commit message or a heredoc body is never read
as a run. `bash -c '...'` is read recursively. A run hidden where this cannot
see it (inside "$(...)" in double quotes, a heredoc fed to a shell, xargs) goes
through: the hook prefers a missed case to a refused harmless one.

Standard library only, Python 3.8 or later: it runs wherever Claude Code runs,
without the repo's venv. Its tests are test_bash_timeout_hook.py.

Input: the PreToolUse JSON on stdin. Output: nothing (no opinion; the normal
permission flow goes on) or a `permissionDecision: "deny"` whose reason Claude
sees. An internal error lets the command through and exits 1, which Claude Code
reports as a non-blocking hook error.
"""
import json
import os
import re
import shlex
import sys

# kind -> (seconds to suggest, what it is and roughly how long it takes)
CEILINGS = {
    "suite": (1500, "the whole test suite, about 12 minutes"),
    "suite-serial": (3600, "the whole test suite on one worker, about 25 minutes"),
    "preflight": (1500, "the full preflight, about 12 minutes"),
    "preflight-quick": (600, "a preflight without the test suite, about 3 minutes"),
    "tests-few": (300, "one or a few test files"),
    "tests-many": (600, "many test files"),
    "audits": (600, "the audits, 1 to 3 minutes"),
    "guide": (300, "the player guide build, under a minute"),
    "vanilla-build": (900, "the vanilla_parsed/ rebuild"),
}

EXEMPT_FLAGS = {"-h", "--help", "-V", "--version"}
FEW_FILES = 5  # up to this many named test files take the one-or-a-few ceiling

# A comment that lets the command run unbounded: `# no-timeout: <reason>`.
ESCAPE = re.compile(r"^\s*no-timeout:\s*\S")

# Words skipped before the command word.
KEYWORDS = {"!", "{", "if", "then", "elif", "else", "do", "while", "until"}
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\+?=")
PYTHON = re.compile(r"^python(\d+(\.\d+)?)?$")
SHELLS = {"sh", "bash", "dash", "zsh", "ksh"}

# Commands that run the rest of their words as a command, with their options that take a value.
TIMEOUTS = {"timeout", "gtimeout"}
TIMEOUT_VALUE_OPTIONS = {"-k", "--kill-after", "-s", "--signal"}
WRAPPERS = {
    "env": {"-u", "--unset", "-C", "--chdir", "-S", "--split-string"},
    "nice": {"-n", "--adjustment"},
    "ionice": {"-c", "--class", "-n", "--classdata"},
    "stdbuf": {"-i", "--input", "-o", "--output", "-e", "--error"},
    "nohup": set(),
    "exec": {"-a"},
    "time": {"-o", "--output", "-f", "--format"},
    "command": set(),
}

# A heredoc operator (not a <<< here-string) and its delimiter, bare, quoted or backslashed.
HEREDOC = re.compile(r"(?<!<)<<(?!<)(-?)[ \t]*(?:'([^'\n]+)'|\"([^\"\n]+)\"|\\?([A-Za-z_][\w.-]*))")


def strip_heredocs(text):
    """The text without its heredoc bodies and their terminator lines. An operator with no terminator line
    after it (`echo "a << b"`) is left alone."""
    lines = text.split("\n")
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        i += 1
        for match in HEREDOC.finditer(line):
            delimiter = match.group(2) or match.group(3) or match.group(4)
            strip_tabs = match.group(1) == "-"
            j = i
            while j < len(lines) and (lines[j].lstrip("\t") if strip_tabs else lines[j]) != delimiter:
                j += 1
            if j < len(lines):
                i = j + 1
    return "\n".join(out)


def split_commands(text):
    """(simple commands, comments): `text` cut at every unquoted separator, and the text of each unquoted `#`
    comment."""
    segments, comments, current = [], [], []
    quote = None
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if quote == "'":
            current.append(c)
            if c == "'":
                quote = None
        elif quote == '"':
            current.append(c)
            if c == "\\" and i + 1 < n:
                current.append(text[i + 1])
                i += 1
            elif c == '"':
                quote = None
        elif c == "\\" and i + 1 < n:
            current.append(c)
            current.append(text[i + 1])
            i += 1
        elif c in "'\"":
            quote = c
            current.append(c)
        elif c == "#" and (not current or current[-1].isspace()):
            end = text.find("\n", i)
            end = n if end < 0 else end
            comments.append(text[i + 1:end])
            i = end
            continue
        elif c in ";|()`\n" or (c == "&" and not (current and current[-1] in "<>") and text[i + 1:i + 2] != ">"):
            segments.append("".join(current))
            current = []
        else:
            current.append(c)
        i += 1
    segments.append("".join(current))
    return [s for s in segments if s.strip()], comments


def skip_options(words, i, with_value):
    """The index of the first word from `i` on that is not an option (or an option's value)."""
    while i < len(words) and words[i].startswith("-") and words[i] != "-":
        if words[i] == "--":
            return i + 1
        i += 2 if words[i] in with_value else 1
    return i


def is_zero(duration):
    """`timeout 0` disables the timeout."""
    return re.match(r"^0*(\.0*)?[smhd]?$", duration) is not None and any(ch == "0" for ch in duration)


def has_any(args, flags):
    return any(a in flags for a in args)


def named_targets(args):
    """The arguments of a test run that name test files, test ids, globs or directories."""
    return [a for a in args
            if not a.startswith("-") and (".py" in a or "*" in a or a in (".", "./") or a.endswith("/"))]


def parallel(args):
    """Whether a pytest run spreads over pytest-xdist workers (`-n auto`, `-n4`, `--numprocesses=4`)."""
    for i, a in enumerate(args):
        value = None
        if a in ("-n", "--numprocesses"):
            value = args[i + 1] if i + 1 < len(args) else ""
        elif a.startswith("--numprocesses="):
            value = a.split("=", 1)[1]
        elif a.startswith("-n") and len(a) > 2 and not a.startswith("--"):
            value = a[2:]
        if value is not None:
            return value not in ("0", "")
    return False


def pytest_run_kind(args):
    targets = named_targets(args)
    whole = [a for a in targets if re.match(r"^(\./)?test_\*\.py$", a) or not re.search(r"\.py(::|$)|\*", a)]
    if not targets or whole:  # no targets (pytest collects everything), test_*.py, or a directory
        return "suite" if parallel(args) else "suite-serial"
    if any("*" in a for a in targets):
        return "tests-many"  # a narrower glob
    return "tests-few" if len(targets) <= FEW_FILES else "tests-many"


def unittest_run_kind(args):
    if not args or args[0] == "discover" or not [a for a in args if not a.startswith("-")]:
        return "suite-serial"
    named = [a for a in args if re.search(r"(^|/)test_\w*", a)]
    if not named:
        return "suite-serial"
    return "tests-few" if len(named) <= FEW_FILES else "tests-many"


def preflight_kind(args):
    if "--quick" in args:
        return "preflight-quick"
    for flag in ("--only", "--skip"):
        if flag in args:
            start = args.index(flag) + 1
            values = []
            for a in args[start:]:
                if a.startswith("-"):
                    break
                values.append(a)
            if (flag == "--only") != ("tests" in values):
                return "preflight-quick"
    return "preflight"


def script_kind(path, args):
    """The kind of a Python script run with these arguments, or None when it is not a long tool."""
    base = os.path.basename(path)
    if base == "mod_state_server.py":
        return None  # meant to run long
    if base == "preflight.py":
        return None if "--list" in args else preflight_kind(args)
    if base == "run_audits.py":
        return "audits"
    if base == "build_player_guide.py":
        return "guide"
    if base == "vanilla_parsed.py":
        return "vanilla-build" if "build" in args else None
    if re.match(r"^test_\w*\.py$", base):
        return "tests-few"  # a test file run as a script runs its unittest main block
    return None


def python_kind(args, bounded):
    """The kinds of `python <args>`."""
    i = 0
    while i < len(args):
        a = args[i]
        if a == "-":
            return []  # a script read from stdin
        if a.startswith("--"):
            i += 2 if a == "--check-hash-based-pycs" else 1
            continue
        if not a.startswith("-"):
            kind = script_kind(a, args[i + 1:])
            return [kind] if kind and not bounded and not has_any(args[i + 1:], EXEMPT_FLAGS) else []
        # a cluster of one-letter flags; m, c, X and W take a value, attached or the next word
        i += 1
        for k in range(1, len(a)):
            if a[k] in "mcXW":
                value = a[k + 1:]
                if not value and i < len(args):
                    value = args[i]
                    i += 1
                if a[k] == "m":
                    return module_kind(value, args[i:], bounded)
                if a[k] == "c":
                    return code_kind(value, bounded)
                break
    return []  # an interactive interpreter


def module_kind(module, args, bounded):
    if bounded or has_any(args, EXEMPT_FLAGS):
        return []
    if module in ("pytest", "py.test"):
        return [pytest_run_kind(args)]
    if module == "unittest":
        return [unittest_run_kind(args)]
    return []


def code_kind(code, bounded):
    """`python -c` code that starts a test run."""
    if bounded or not re.search(r"\b(pytest|unittest)\.main\s*\(", code):
        return []
    return ["suite-serial" if "test_*" in code or "discover" in code else "tests-few"]


def shell_code(args):
    """The command string of `bash -c '...'`, or None."""
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-o", "+o", "-O", "+O"):
            i += 2
            continue
        if a.startswith("-") and len(a) > 1 and "c" in a[1:] and not a.startswith("--"):
            return args[i + 1] if i + 1 < len(args) else None
        if not a.startswith(("-", "+")):
            return None  # a script file
        i += 1
    return None


def command_findings(words, bounded):
    """[(kind, shown)] for the unbounded long tools one simple command runs; `shown` is None for the command
    itself, or the inner command a `bash -c` string runs."""
    i = 0
    while i < len(words) and (words[i] in KEYWORDS or ASSIGNMENT.match(words[i])):
        i += 1
    while i < len(words):
        name = os.path.basename(words[i])
        if name in TIMEOUTS:
            j = skip_options(words, i + 1, TIMEOUT_VALUE_OPTIONS)
            if j >= len(words):
                return []
            if not is_zero(words[j]):
                bounded = True
            i = j + 1
        elif name in WRAPPERS:
            if name == "command" and has_any(words[i + 1:i + 3], {"-v", "-V"}):
                return []  # `command -v pytest` looks the name up, runs nothing
            i = skip_options(words, i + 1, WRAPPERS[name])
            if name == "env":
                while i < len(words) and ASSIGNMENT.match(words[i]):
                    i += 1
        else:
            break
    if i >= len(words):
        return []
    argv = words[i:]
    name = os.path.basename(argv[0])
    args = argv[1:]
    if name in SHELLS:
        code = shell_code(args)
        return analyze(code, bounded)[0] if code else []
    if PYTHON.match(name):
        kinds = python_kind(args, bounded)
    elif bounded or has_any(args, EXEMPT_FLAGS):
        kinds = []
    elif name in ("pytest", "py.test"):
        kinds = [pytest_run_kind(args)]
    elif argv[0].endswith(".py"):  # a script run directly: ./scripts/preflight.py
        kind = script_kind(argv[0], args)
        kinds = [kind] if kind else []
    else:
        kinds = []
    return [(kind, None) for kind in kinds]


def analyze(command, bounded=False):
    """([(kind, simple command)], escaped): the unbounded long-tool runs in `command`, and whether it carries
    the `# no-timeout:` comment."""
    text = strip_heredocs(command).replace("\\\n", "")
    segments, comments = split_commands(text)
    escaped = any(ESCAPE.match(c) for c in comments)
    findings = []
    for segment in segments:
        try:
            words = shlex.split(segment)
        except ValueError:
            continue  # unbalanced quotes: the shell will refuse it anyway
        for kind, shown in command_findings(words, bounded):
            findings.append((kind, shown or segment.strip()))
    return findings, escaped


# The words before the command word, for showing where `timeout` goes.
PREFIX = re.compile(
    r"""^\s*((?:(?:[A-Za-z_]\w*\+?=(?:'[^']*'|"(?:[^"\\]|\\.)*"|[^\s'"])*"""
    r"""|!|\{|if|then|elif|else|do|while|until)\s+)*)"""
)


def with_timeout(segment, seconds):
    match = PREFIX.match(segment)
    shown = segment[:match.end()] + "timeout %d " % seconds + segment[match.end():]
    return shown if len(shown) <= 160 else shown[:157] + "..."


def deny_reason(command, background=False, tool_timeout=None):
    """The reason to refuse `command`, or None to let it through."""
    findings, escaped = analyze(command)
    if not findings or escaped:
        return None
    lines = [
        "Refused by the project's timeout hook (.claude/hooks/bash_timeout.py): this command runs a long tool "
        "with no `timeout` in front of it, so a hang would wait until someone notices instead of failing with "
        "exit code 124.",
        "",
    ]
    seen = set()
    for kind, segment in findings:
        if (kind, segment) in seen:
            continue
        seen.add((kind, segment))
        seconds, what = CEILINGS[kind]
        lines.append("- %s: run it as `%s`" % (what, with_timeout(segment, seconds)))
    lines.append("")
    lines.append(
        "Give each about twice its expected time: `timeout 1500` for the whole test suite (`-n auto`) or a "
        "full preflight, `timeout 600` for `preflight.py --quick` or the audits, `timeout 300` for one or a "
        "few test files, `timeout 3600` for the whole suite on one worker. The `timeout` must be in the same "
        "simple command as the tool (`cd x && timeout 300 pytest ...`, `VAR=1 timeout 300 pytest ...`)."
    )
    if background or tool_timeout:
        lines.append(
            "The Bash tool's own `timeout` parameter does not count, in the background or not: it can be far "
            "longer than the job, and it puts no exit code 124 in the output."
        )
    lines.append("To run it unbounded on purpose, end the command with `# no-timeout: <reason>`.")
    return "\n".join(lines)


def main():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(payload, dict) or payload.get("tool_name") != "Bash":
        return 0
    tool_input = payload.get("tool_input") or {}
    command = tool_input.get("command")
    if not isinstance(command, str):
        return 0
    try:
        reason = deny_reason(command, bool(tool_input.get("run_in_background")), tool_input.get("timeout"))
    except Exception as exc:  # a broken hook must not block every Bash call
        sys.stderr.write("bash_timeout hook: internal error (%s: %s); the command was let through\n"
                         % (type(exc).__name__, exc))
        return 1
    if reason:
        json.dump({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
