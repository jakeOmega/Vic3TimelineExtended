"""A scripted GUI's `is_shown` tests that a saved scope arrived before it reads it.

The engine also runs a scripted GUI's `is_shown` on the country alone, with none
of the scopes the mod's `.gui` passes by `AddScope`. An unguarded `scope:X`
there logs "Undefined event target 'X'" and "Event target link 'scope'
returned an unset scope" for every read. The grant popup's Resented by row
(#2677) read `te_pa_row` on each of te_pa_gen_od_ig_hostile's 206 branches:
8,500 lines in the eleven minutes of the 2026-12-18 log that survived, in
bursts of one evaluation of each of the three scripted GUIs, which rotated
the session's other errors out of error.log.

The two safe forms are a test first (`exists = scope:X`, the block's children
are read in order and stop at the first false one) and the existence-safe
comparison (`scope:X ?= { ... }`). A read inside a scripted trigger the block
calls is not seen from here.
"""
import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))


def _code(text):
    return re.sub(r"#[^\n]*", "", text)


def _top_level(text):
    """(name, body) of each top-level `name = { ... }`."""
    depth, name, start, out = 0, None, None, []
    for m in re.finditer(r"[{}]|[\w.:\-$@?]+", text):
        tok = m.group()
        if tok == "{":
            if depth == 0:
                start = m.end()
            depth += 1
        elif tok == "}":
            depth -= 1
            if depth == 0 and name:
                out.append((name, text[start:m.start()]))
                name = None
        elif depth == 0:
            name = tok
    return out


def _block(body, key):
    """The inside of `key = { ... }` in body, or ''."""
    m = re.search(r"\b" + key + r"\s*=\s*\{", body)
    if not m:
        return ""
    depth = 0
    for i in range(m.end() - 1, len(body)):
        if body[i] == "{":
            depth += 1
        elif body[i] == "}":
            depth -= 1
            if depth == 0:
                return body[m.end():i]
    return ""


def unguarded_reads(text):
    """(scripted GUI, saved scope) for each saved scope an `is_shown` reads
    without testing for it."""
    hits = []
    for name, body in _top_level(_code(text)):
        saved = re.search(r"\bsaved_scopes\s*=\s*\{([^}]*)\}", body)
        shown = _block(body, "is_shown")
        for scope in (saved.group(1).split() if saved else []):
            test = f"exists = scope:{scope}"
            rest = re.sub(rf"\bscope:{re.escape(scope)}\s*\?=", "", shown.replace(test, ""))
            if re.search(rf"(?<!\w){re.escape(scope)}(?!\w)", rest) and test not in shown:
                hits.append((name, scope))
    return hits


class SavedScopeGuardTest(unittest.TestCase):
    def test_the_scan_finds_an_unguarded_read(self):
        text = """
a_sgui = {
	scope = country
	saved_scopes = { row ig }
	is_shown = {
		scope:ig = { some_trigger = { MV = row.var:firm } }
	}
}
b_sgui = {
	scope = country
	saved_scopes = { row ig st }
	is_shown = {
		exists = scope:row # a comment naming st
		scope:ig ?= { some_trigger = { MV = row.var:firm } }
	}
	is_valid = { scope:st = { always = yes } }
}
"""
        self.assertEqual(unguarded_reads(text), [("a_sgui", "row"), ("a_sgui", "ig")])

    def test_every_is_shown_tests_for_the_saved_scopes_it_reads(self):
        hits = []
        for path in sorted(glob.glob(os.path.join(ROOT, "common", "scripted_guis", "*.txt"))):
            with open(path, encoding="utf-8-sig") as f:
                hits += [f"{os.path.relpath(path, ROOT)}: {name} reads scope:{scope}"
                         for name, scope in unguarded_reads(f.read())]
        self.assertEqual(hits, [], "put `exists = scope:X` first in is_shown, or read it as `scope:X ?= { }`")


if __name__ == "__main__":
    unittest.main()
