"""Every `$key$` a mod loc value splices in is defined, by the mod or by vanilla.

A splice of a key nothing defines prints the key itself and logs nothing. The Criminal Networks' grants shipped that
way: `gen_private_actors.py` builds `$te_pa_pvg_side_liab_<kind>$` from the grant's kind, and the hand-written keys for
the kind "crim" were never added, so a card read "te_pa_pvg_side_liab_crim Weight 1."

An all-capitals name (`$VALUE$`) is taken for a parameter the engine fills in, and isn't judged.
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from mod_state import split_loc_line

ROOT = Path(__file__).resolve().parent
LOC_DIR = ROOT / "localization" / "english"
SPLICE_RE = re.compile(r"\$([A-Za-z0-9_.\-]+)(?:\|[^$\s]*)?\$")


def mod_loc() -> dict[str, str]:
    values: dict[str, str] = {}
    for path in sorted(LOC_DIR.rglob("*.yml")):
        for raw in path.read_text(encoding="utf-8-sig").splitlines():
            parsed = split_loc_line(raw)
            if parsed is not None:
                values[parsed[0]] = parsed[1]
    return values


def vanilla_keys() -> set[str]:
    snapshot = ROOT / "vanilla_parsed"
    return (set(json.loads((snapshot / "localization_english.json").read_text(encoding="utf-8")))
            | set(json.loads((snapshot / "localization_engine_english_keys.json").read_text(encoding="utf-8"))))


def missing_splices(values: dict[str, str], known: set[str]) -> dict[str, list[str]]:
    """Each spliced key nothing defines, with the keys that splice it."""
    missing: dict[str, list[str]] = {}
    for key, value in values.items():
        for name in set(SPLICE_RE.findall(value)):
            if not name.isupper() and name not in values and name not in known:
                missing.setdefault(name, []).append(key)
    return missing


class LocSpliceTargetsTest(unittest.TestCase):
    def test_a_missing_splice_is_found(self):
        values = {"a": "$b$ $gone_x$ $gone.1.t|q$ $VALUE$ $van$", "b": "costs $5"}
        self.assertEqual(missing_splices(values, {"van"}), {"gone_x": ["a"], "gone.1.t": ["a"]})

    def test_every_splice_resolves(self):
        values = mod_loc()
        self.assertGreater(len(values), 10000)
        missing = missing_splices(values, vanilla_keys())
        self.assertEqual(missing, {}, "a $key$ that no loc file defines prints as the raw key")


if __name__ == "__main__":
    unittest.main()
