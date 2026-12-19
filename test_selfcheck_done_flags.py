"""No two self-checks share a once-a-game done flag (#2736).

A self-check that logs `TE_SELF_CHECK OK|BROKEN <name>` once a game guards itself with a global flag,
`NOT = { has_global_variable = <x>_done }`, and sets it with its verdict. Two checks that set the same flag silence
each other: whichever reaches its verdict first leaves the other unarmed for the rest of the game, with no line in
the log. `cc_names_firm` never logged in any run because `law_camp_chance` had taken its flag (`te_pa_sc_cc_done`),
and `ledger_size` was never judged because `firm_size` had taken its own (`te_pa_sc_size_done`).

What is pinned here: for each top-level scripted effect, event or other block under `common/` and `events/` that
logs a `TE_SELF_CHECK` line, the `*_done` globals it sets, directly or through a scripted effect it calls that sets
one and logs no line of its own (`te_pa_debug_cc_done`). Two such blocks may set one flag only if they share a
check name (one check split over several blocks, or a check re-armed under a later flag).

Run: .venv/bin/python -m pytest test_selfcheck_done_flags.py -q
"""
import re
import subprocess
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent

TOP_BLOCK = re.compile(r"^([A-Za-z0-9_.:\-]+)\s*=\s*\{(.*?)^\}", re.M | re.S)
SET_DONE = re.compile(r"set_global_variable\s*=\s*\{\s*name\s*=\s*([A-Za-z0-9_]+_done)\b")
CHECK = re.compile(r"TE_SELF_CHECK\s+[A-Z_]+\s+([A-Za-z0-9_]+)")
COMMENT = re.compile(r'^([^"#\n]*(?:"[^"\n]*"[^"#\n]*)*)#[^\n]*', re.M)


def script_files():
    out = subprocess.run(["git", "ls-files", "common/*.txt", "events/*.txt"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.split()
    return [ROOT / f for f in out]


def top_blocks():
    """(file, name, body) for each top-level block of a script file that sets a done flag or logs a self-check."""
    blocks = []
    for path in script_files():
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        if "_done" not in text and "TE_SELF_CHECK" not in text:
            continue
        text = COMMENT.sub(r"\1", text)
        for m in TOP_BLOCK.finditer(text):
            blocks.append((path.relative_to(ROOT).as_posix(), m.group(1), m.group(2)))
    return blocks


def done_flag_users():
    """Each done flag, with the (file, block, check names) of every block that logs a self-check and sets it."""
    blocks = top_blocks()
    helpers = {name: set(SET_DONE.findall(body)) for f, name, body in blocks
               if f.startswith("common/scripted_effects/") and SET_DONE.search(body) and not CHECK.search(body)}
    users = defaultdict(list)
    for f, name, body in blocks:
        checks = frozenset(CHECK.findall(body))
        if not checks:
            continue
        flags = set(SET_DONE.findall(body))
        for helper, helper_flags in helpers.items():
            if re.search(r"\b" + re.escape(helper) + r"\s*=\s*yes\b", body):
                flags |= helper_flags
        for flag in flags:
            users[flag].append((f, name, checks))
    return users


class SelfCheckDoneFlagTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.users = done_flag_users()

    def test_the_scan_finds_the_checks(self):
        # a guard against a scan that silently finds nothing: the flags of the two fixed collisions are each seen
        self.assertGreater(len(self.users), 100)
        names = {checks for uses in self.users.values() for _, _, checks in uses}
        flat = set().union(*names)
        for check in ("cc_names_firm", "law_camp_chance", "ledger_size", "firm_size"):
            self.assertIn(check, flat)
        self.assertIn("te_pa_sc_ccn_done", self.users)
        self.assertIn("te_pa_sc_lsize_done", self.users)

    def test_no_two_self_checks_share_a_done_flag(self):
        clashes = []
        for flag, uses in sorted(self.users.items()):
            for i, (fa, na, ca) in enumerate(uses):
                for fb, nb, cb in uses[i + 1:]:
                    if not ca & cb:
                        clashes.append(f"{flag}: {na} ({fa}; {', '.join(sorted(ca))}) and "
                                       f"{nb} ({fb}; {', '.join(sorted(cb))})")
        self.assertEqual(clashes, [], "two self-checks set one done flag, so the first to judge silences the other; "
                                      "give each its own flag")


if __name__ == "__main__":
    unittest.main()
