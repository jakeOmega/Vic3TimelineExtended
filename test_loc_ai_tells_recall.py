"""Recall of the loc AI-tells screen on text known to read as machine-written, and its replay modes.

The "before" side of the November rewrite (#1535, #1623) is the house's own known-bad text; Wikipedia's
"Signs of AI writing" examples are the outside one. Both are committed fixtures, so no git history or
network is needed.
"""
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import scripts.analysis.extract_rewrite_pairs as erp
import scripts.analysis.loc_corpus as lc
import scripts.analysis.loc_corpus_tells as lct
import scripts.analysis.vale_rules as vr

FIXTURES = Path(__file__).resolve().parent / "test_fixtures" / "loc_ai_tells"


def git(repo, *argv):
    return subprocess.run(["git", *argv], cwd=repo, check=True, text=True, capture_output=True).stdout.strip()


class ExtractTests(unittest.TestCase):
    def test_changed_values_become_pairs(self):
        repo = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, repo)
        git(repo, "init", "-q")
        git(repo, "config", "user.email", "t@example.invalid")
        git(repo, "config", "user.name", "t")
        loc = repo / "localization" / "english"
        loc.mkdir(parents=True)
        path = loc / "te_x_l_english.yml"
        path.write_text('﻿l_english:\n x.1.d:0 "Old text."\n x.1.t:0 "Same"\n', encoding="utf-8")
        (loc / "other_l_english.yml").write_text('﻿l_english:\n y:0 "a"\n', encoding="utf-8")
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "one")
        path.write_text('﻿l_english:\n x.1.d:0 "New text."\n x.1.t:0 "Same"\n x.2.d:0 "Added."\n',
                        encoding="utf-8")
        (loc / "other_l_english.yml").write_text('﻿l_english:\n y:0 "b"\n', encoding="utf-8")
        git(repo, "commit", "-qam", "two")
        sha = git(repo, "rev-parse", "HEAD")
        self.assertEqual(erp.pairs_for_commit(sha, repo), [
            {"key": "x.1.d", "file": "te_x_l_english.yml", "before": "Old text.", "after": "New text.",
             "commit": sha[:9]},
        ])


def _fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def _side(pairs, side):
    return {p["key"]: p[side] for p in pairs}


class RecallTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = _fixture("rewrite_pairs.json")["pairs"]
        cls.vanilla = lc.vanilla_texts()
        cls.rules, _ = vr.load_all()
        cls.table = vr.load_table()

    REPETITION = ("phrase", "opening", "closing")

    def flagged(self, side):
        """One side's texts, and the keys hit by an active vendored rule (layer 1), by a layer-2 detector of
        repetition across chains, and by the other layer-2 detectors (shapes, kickers, punctuation)."""
        texts = lct.texts_from_values(_side(self.pairs, side), {p["key"]: p["file"] for p in self.pairs})
        layer1, by_rule = set(), {}
        for name, entry in self.table["rules"].items():
            rule = self.rules.get(name)
            if rule is None or entry["state"] == "off":
                continue
            for t in texts:
                if vr.applicable(entry, t) and vr.find_in_text(rule, entry, t):
                    layer1.add(t.key)
                    by_rule[name] = by_rule.get(name, 0) + 1
        findings = lct.run(texts, self.vanilla)
        repetition = {k for f in findings if f.detector in self.REPETITION for k in f.keys}
        shapes = {k for f in findings if f.detector not in self.REPETITION for k in f.keys}
        by_detector = {}
        for f in findings:
            by_detector[f.detector] = by_detector.get(f.detector, 0) + 1
        return texts, {"layer 1": layer1, "layer 2 repetition": repetition, "layer 2 shapes": shapes}, \
            by_rule, by_detector

    # The spec's floor is the builder's call, "a floor against regressions, not a target". Measured on
    # 2026-12-01: 28.3% of "before" keys flagged against 15.5% of "after" (1.83x). Layer 1 (9.7% / 1.2%)
    # and the shape detectors (15.9% / 2.5%) separate the two sides several times over, and each has its
    # own floor. The repetition detectors go the other way (6.7% / 13.2%): they flag the approved text's
    # own repeated motifs ("the duty officer", "my working life") and its documentary register. The owner
    # (2026-12-01): the rewrite is an improvement overall but not along every axis, and those motifs are
    # mostly bad repetition. So no floor holds the repetition detectors to favor the old text.
    MIN_SEPARATION = 1.5

    def test_rewrite_before_flagged_more_often(self):
        before, hit_before, rules_before, det_before = self.flagged("before")
        after, hit_after, rules_after, det_after = self.flagged("after")
        all_before = set().union(*hit_before.values())
        all_after = set().union(*hit_after.values())
        share_before, share_after = len(all_before) / len(before), len(all_after) / len(after)
        print(f"\nrewrite pairs: {len(self.pairs)}; flagged before {share_before:.1%}, after {share_after:.1%}")
        for layer in hit_before:
            print(f"  {layer}: before {len(hit_before[layer]) / len(before):.1%}, "
                  f"after {len(hit_after[layer]) / len(after):.1%}")
        print("  layer 1 before:", dict(sorted(rules_before.items(), key=lambda kv: -kv[1])))
        print("  layer 1 after: ", dict(sorted(rules_after.items(), key=lambda kv: -kv[1])))
        print("  layer 2 before:", det_before)
        print("  layer 2 after: ", det_after)
        self.assertGreaterEqual(share_before, self.MIN_SEPARATION * share_after)
        self.assertGreaterEqual(len(hit_before["layer 1"]), 3 * len(hit_after["layer 1"]))
        self.assertGreaterEqual(len(hit_before["layer 2 shapes"]), 3 * len(hit_after["layer 2 shapes"]))

    def test_wikipedia_examples_mostly_flagged(self):
        examples = _fixture("wikipedia_examples.json")["examples"]
        self.assertGreaterEqual(len(examples), 30)
        hit = active = 0
        for e in examples:
            hits = {name for name, rule in self.rules.items() if rule.find(lc.prose(e["text"]), e["text"])}
            hit += bool(hits)
            active += any(self.table["rules"].get(name, {}).get("state", "off") != "off" for name in hits)
        print(f"\nwikipedia examples hit by a vendored rule: {hit}/{len(examples)}; by an active one: {active}")
        # Measured 2026-12-01: 26/55 by any vendored rule, 14 by a report or gate one. Most misses are the
        # page's "undue significance" prose ("an important center", "reflected the growing influence"),
        # which neither package's patterns cover; passives and adverbs are off because vanilla uses them.
        self.assertGreaterEqual(hit, 0.4 * len(examples))
        self.assertGreaterEqual(active, 0.2 * len(examples))


class ModeTests(unittest.TestCase):
    def test_keys_mode_filters(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        long = "The council met in the long hall at dawn and argued over the grain tax until the candles burned low."
        values = {f"plant{j}.1.f": f"{long} The world held its breath." for j in range(6)}
        values.update({f"other{j}.1.f": f"{long} Nobody has yet said why." for j in range(6)})
        corpus = tmp / "corpus.json"
        corpus.write_text(json.dumps(values), encoding="utf-8")
        out = tmp / "out.json"
        with redirect_stdout(io.StringIO()):
            lct.main(["--corpus", str(corpus), "--keys", "plant0.1.f", "--json", str(out)])
        found = json.loads(out.read_text(encoding="utf-8"))
        self.assertTrue(found)
        self.assertTrue(all("plant0.1.f" in f["keys"] for f in found), [f["pattern"] for f in found])


class CorpusModeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_corpus_directory_is_a_loc_snapshot(self):
        (self.tmp / "te_x_l_english.yml").write_text('\ufeffl_english:\n x.1.d:0 "Old text."\n', encoding="utf-8")
        texts = lct.read_corpus(self.tmp)
        self.assertEqual([(t.key, t.kind) for t in texts], [("x.1.d", "event_desc")])

    def test_an_unknown_key_is_named(self):
        corpus = self.tmp / "c.json"
        corpus.write_text(json.dumps({"a.1.d": "Some text here."}), encoding="utf-8")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            lct.main(["--corpus", str(corpus), "--keys", "a.1.d", "no_such_key", "--json", str(self.tmp / "o.json")])
        self.assertIn("no_such_key", err.getvalue())
        self.assertNotIn("a.1.d", err.getvalue())


if __name__ == "__main__":
    unittest.main()
