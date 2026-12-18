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


def _unguarded_in(block, scopes):
    """The saved scopes read in block where no earlier `exists = scope:X` covers
    the read. A test covers the rest of the block it sits in, and of the blocks
    inside that; a test inside a `limit` also covers the rest of the limit's
    parent (the branch it opens), but not a later `else_if`, whose limit is read
    when the first one failed."""
    found = []
    stack = [set()]  # the scopes tested in each open block
    names = [None]
    tokens = list(re.finditer(r"[{}]|\?=|[\w.:\-$@]+|=", block))
    i = 0
    while i < len(tokens):
        tok = tokens[i].group()
        if tok == "{":
            prev = tokens[i - 2].group() if i >= 2 else None
            stack.append(set())
            names.append(prev)
        elif tok == "}":
            tested = stack.pop()
            if names.pop() == "limit" and stack:
                stack[-1] |= tested
        elif tok == "exists" and i + 2 < len(tokens) and tokens[i + 1].group() == "=":
            m = re.fullmatch(r"scope:(\w+)", tokens[i + 2].group())
            if m:
                stack[-1].add(m.group(1))
                i += 3
                continue
        else:
            m = re.match(r"(?:scope:)?(\w+)", tok)
            nxt = tokens[i + 1].group() if i + 1 < len(tokens) else ""
            for scope in scopes:
                read = (tok.startswith(f"scope:{scope}") and re.match(rf"scope:{scope}(?!\w)", tok)) or \
                    re.search(rf"(?<![\w:]){re.escape(scope)}\.", tok)
                if read and not (tok == f"scope:{scope}" and nxt == "?="):
                    if not any(scope in t for t in stack) and scope not in found:
                        found.append(scope)
        i += 1
    return found


def unguarded_reads(text):
    """(scripted GUI, saved scope) for each saved scope an `is_shown` reads
    without testing for it first."""
    hits = []
    for name, body in _top_level(_code(text)):
        saved = re.search(r"\bsaved_scopes\s*=\s*\{([^}]*)\}", body)
        scopes = saved.group(1).split() if saved else []
        hits += [(name, scope) for scope in _unguarded_in(_block(body, "is_shown"), scopes)]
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
        self.assertEqual(unguarded_reads(text), [("a_sgui", "ig"), ("a_sgui", "row")])

    def test_a_test_in_one_branch_does_not_cover_the_next(self):
        # ch_we_boycott_sgui (#2735): 15,000 lines in twelve minutes from the second and third branches.
        text = """
c_sgui = {
	saved_scopes = { op }
	is_shown = {
		trigger_if = { limit = { exists = scope:op scope:op = 1 } a = yes }
		trigger_else_if = { limit = { scope:op = 2 } b = yes }
	}
}
d_sgui = {
	saved_scopes = { op }
	is_shown = {
		exists = scope:op
		trigger_if = { limit = { scope:op = 1 } a = yes }
		trigger_else_if = { limit = { scope:op = 2 } b = yes }
	}
}
e_sgui = {
	saved_scopes = { op }
	is_shown = {
		trigger_if = { limit = { exists = scope:op } scope:op = 1 }
	}
}
"""
        self.assertEqual(unguarded_reads(text), [("c_sgui", "op")])

    def test_every_is_shown_tests_for_the_saved_scopes_it_reads(self):
        hits = []
        for path in sorted(glob.glob(os.path.join(ROOT, "common", "scripted_guis", "*.txt"))):
            with open(path, encoding="utf-8-sig") as f:
                hits += [f"{os.path.relpath(path, ROOT)}: {name} reads scope:{scope}"
                         for name, scope in unguarded_reads(f.read())]
        self.assertEqual(hits, [], "put `exists = scope:X` first in is_shown, or read it as `scope:X ?= { }`")


if __name__ == "__main__":
    unittest.main()
