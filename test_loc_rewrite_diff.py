"""Unit tests for scripts/analysis/loc_rewrite_diff.py, the mechanical verifier of a loc rewrite (#2459)."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts", "analysis"))

import loc_rewrite_diff as lrd  # noqa: E402


def d(old: str, new: str) -> set[tuple[str, str, str]]:
    return {(i["change"], i["kind"], i["token"]) for i in lrd.diff_values(old, new)}


def findings(old: str, new: str) -> list[dict]:
    return [i for i in lrd.diff_values(old, new) if i["severity"] == "finding"]


class TokenTest(unittest.TestCase):
    def test_dropped_script_value_is_a_finding(self):
        old = "Costs [GetPlayer.MakeScope.ScriptValue('x')|0] gold"
        out = lrd.diff_values(old, "Costs gold")
        self.assertEqual([(i["change"], i["kind"], i["severity"]) for i in out],
                         [("dropped", "data-expression", "finding")])
        self.assertEqual(out[0]["token"], "GetPlayer.MakeScope.ScriptValue('x')|0")

    def test_moved_script_value_is_clean(self):
        old = "[Root.ScriptValue('x')|0] gold is lost. [ Root.GetName ]"
        new = "Lost: gold, [Root.GetName] and [Root.ScriptValue('x')|0]."
        self.assertEqual(d(old, new), set())

    def test_dropped_concept_link(self):
        self.assertEqual(d("See [concept_war] now", "See war now"), {("dropped", "concept", "concept_war")})

    def test_concept_call_form(self):
        old = "[Concept('concept_war', 'wars')]"
        self.assertEqual(d(old, "[concept_war]"), set())
        self.assertEqual(d(old, "wars"), {("dropped", "concept", "concept_war")})

    def test_added_concept_is_a_note(self):
        out = lrd.diff_values("war", "[concept_war] now")
        self.assertEqual([(i["change"], i["kind"], i["severity"]) for i in out], [("added", "concept", "note")])
        self.assertFalse(findings("war", "[concept_war] now"))

    def test_dropped_digit(self):
        self.assertEqual(d("Gain 25 and 0.5 now", "Gain 25 now"), {("dropped", "digit", "0.5")})
        self.assertEqual(d("Up 10% a year", "Up 15% a year"), {("dropped", "digit", "10"), ("added", "digit", "15")})

    def test_digits_in_brackets_splices_and_icons_ignored(self):
        self.assertEqual(d("[Root.Get2()] $A2$ @icon_2! #b 3#!", "#v 3#!"), {("dropped", "data-expression", "Root.Get2()"),
                                                                              ("dropped", "splice", "A2")})

    def test_multiset(self):
        self.assertEqual(d("[a.b] and [a.b]", "[a.b]"), {("dropped", "data-expression", "a.b")})
        self.assertEqual(len(findings("$X$ $X$", "$X$")), 1)

    def test_fraction_word_replaced_by_numeral(self):
        self.assertEqual(d("Cut by half", "Cut by 50%"), {("added", "digit", "50")})

    def test_fraction_word_vanishing_is_soft(self):
        out = lrd.diff_values("Cut by half", "Cut sharply")
        self.assertEqual([(i["kind"], i["severity"]) for i in out], [("number-word", "note")])

    def test_quoted_names_and_escaped_quotes(self):
        self.assertEqual(d(r'The \"Iron Pact\" holds', "The pact holds"), {("dropped", "quoted-name", "Iron Pact")})
        self.assertEqual(d("The 'Iron Pact' holds", "The 'Iron Pact' holds"), set())
        # An apostrophe is not a quote.
        self.assertEqual(d("The country's pride", "The country's honor"), set())

    def test_splice(self):
        self.assertEqual(d("$GOOD$ and $RANK|e$", "$GOOD$"), {("dropped", "splice", "RANK")})


class CompareTest(unittest.TestCase):
    def test_key_moved_between_files(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for root, files in ((a, {"x_l_english.yml": ' k1:0 "Gain [Root.ScriptValue(\'v\')|0] and 25"\n'
                                                       ' k2:0 "same"\n'}),
                                (b, {"y_l_english.yml": ' k1:0 "Gain a lot \\"Pact\\""\n k2:0 "same"\n'})):
                d_ = Path(root, "localization", "english")
                d_.mkdir(parents=True)
                for name, text in files.items():
                    (d_ / name).write_text("﻿l_english:\n" + text, encoding="utf-8")
            res = lrd.compare(lrd.read_dir(Path(a)), lrd.read_dir(Path(b)))
        self.assertEqual(list(res), ["k1"])
        self.assertEqual({(i["change"], i["kind"]) for i in res["k1"]},
                         {("dropped", "data-expression"), ("dropped", "digit"), ("added", "quoted-name")})
        self.assertEqual(lrd.summarize(res), (2, 1))

    def test_filters_and_added_keys(self):
        old = {"a_one": "1", "b_two": "2"}
        new = {"a_one": "3", "b_two": "4", "c_new": "5"}
        self.assertEqual(set(lrd.compare(old, new)), {"a_one", "b_two"})
        self.assertEqual(set(lrd.compare(old, new, substr="a_")), {"a_one"})
        self.assertEqual(set(lrd.compare(old, new, keys={"b_two"})), {"b_two"})

    def test_parse_escaped_quotes_and_comment(self):
        got = lrd.parse_text('﻿l_english:\n k:0 "say \\"hi\\" 5" # note\n')
        self.assertEqual(got, {"k": 'say \\"hi\\" 5'})

    def test_render(self):
        res = lrd.compare({"k": "[concept_a] 5"}, {"k": "6"})
        self.assertEqual(lrd.render(res), ["k: dropped concept: concept_a", "k: dropped digit: 5", "k: added digit: 6"])


if __name__ == "__main__":
    unittest.main()
