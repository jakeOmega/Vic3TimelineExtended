"""No GUI file calls an `Access…` promote on `GetPlayer`.

`GetPlayer` is the const country. The engine refuses `GetPlayer.Access…` at load ("Invalid promote 'GetPlayer' …
requires non const promote"), and where the call was a `datamodel` the widget kept the broken binding: the game crashed
with an access violation when it was drawn (the Core Public Funding grant popup, 2026-12-17). `AccessPlayer` is the
non-const one (docs/guides/gui_modding_guide.md, gotcha 4).
"""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
CONST_ACCESS = re.compile(r"\bGetPlayer\.Access\w+")


def const_accesses(body: str) -> list:
    """(line number, call) for each `GetPlayer.Access…` outside a comment."""
    return [(n, m.group()) for n, line in enumerate(body.splitlines(), 1)
            for m in CONST_ACCESS.finditer(line.split("#", 1)[0])]


class ConstPlayerTest(unittest.TestCase):
    def test_the_scan_sees_one(self):
        self.assertEqual(const_accesses('a\n datamodel = "[GetPlayer.AccessStates]"\n# GetPlayer.AccessStates\n'),
                         [(2, "GetPlayer.AccessStates")])
        self.assertEqual(const_accesses('datamodel = "[AccessPlayer.AccessStates]" x = "[GetPlayer.MakeScope]"'), [])

    def test_no_gui_file_reaches_through_the_const_player(self):
        files = sorted((REPO / "gui").rglob("*.gui"))
        self.assertTrue(files)
        found = [f"{path.relative_to(REPO)}:{n}: {call}" for path in files
                 for n, call in const_accesses(path.read_text(encoding="utf-8-sig"))]
        self.assertEqual(found, [], "use AccessPlayer for an Access… promote")


if __name__ == "__main__":
    unittest.main()
