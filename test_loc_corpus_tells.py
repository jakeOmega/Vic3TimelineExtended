"""`scripts/analysis/loc_corpus_tells.py`: what the mod repeats far more than vanilla, on planted habits."""
import random
import shutil
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import scripts.analysis.loc_corpus as lc
import scripts.analysis.loc_corpus_tells as lct

PLANT = "The world held its breath."


def _vanilla_prose():
    return [t for t in lc.vanilla_texts() if t.kind in lc.PROSE_KINDS and len(lc.words(t.prose)) >= 8]


VANILLA = None


def corpora(seed=7, reference=3000, sample=1000):
    """(mod-like sample, reference): disjoint vanilla texts, by chain, so neither shares a chain's subject."""
    global VANILLA
    if VANILLA is None:
        VANILLA = _vanilla_prose()
    chains = sorted({t.chain for t in VANILLA})
    rng = random.Random(seed)
    rng.shuffle(chains)
    half = set(chains[: len(chains) // 2])
    a = [t for t in VANILLA if t.chain in half]
    b = [t for t in VANILLA if t.chain not in half]
    rng.shuffle(a)
    rng.shuffle(b)
    return a[:sample], b[:reference]


def plant(texts, sentence, n_texts, n_chains, kind="event_flavor"):
    """Append `sentence` to n_texts texts of `kind` spread over n_chains chains (renamed so they are distinct)."""
    out = list(texts)
    picks = [i for i, t in enumerate(out) if t.kind == kind][:n_texts]
    for j, i in enumerate(picks):
        t = out[i]
        value = t.value + " " + sentence
        out[i] = replace(t, value=value, prose=lc.prose(value), chain=f"planted_chain_{j % n_chains}")
    return out


def phrase_findings(findings, needle):
    """Phrase findings whose pattern, or a pattern grouped under it, contains `needle`."""
    return [f for f in findings if f.detector == "phrase" and any(needle in p for p in [f.pattern, *f.variants])]


class PhraseTests(unittest.TestCase):
    def test_planted_phrase_across_chains_is_found(self):
        mod, ref = corpora()
        found = phrase_findings(lct.detect_phrases(plant(mod, PLANT, 6, 4), ref), "held its breath")
        self.assertEqual(len(found), 1, found)
        self.assertEqual(len(found[0].chains), 4)
        self.assertEqual(len(found[0].keys), 6)

    def test_planted_phrase_in_two_chains_is_not(self):
        mod, ref = corpora()
        self.assertEqual(phrase_findings(lct.detect_phrases(plant(mod, PLANT, 6, 2), ref), "held its breath"), [])

    def test_split_half_vanilla_is_quiet(self):
        mod, ref = corpora(sample=3000)
        found = lct.detect_phrases(mod, ref)
        self.assertLessEqual(len(found), 3, [f.pattern for f in found])

    def test_mod_vocabulary_dropped(self):
        mod, ref = corpora()
        mod = plant(mod, "They asked about the strategic reserve again.", 6, 6)
        mod.append(lc.Text("building_te_reserve", "Strategic Reserve", "Strategic Reserve", "name", "te_sr", "f", 1, ""))
        self.assertEqual(phrase_findings(lct.detect_phrases(mod, ref), "strategic reserve"), [])

    def test_names_sharing_its_words_do_not_hide_a_stock_phrase(self):
        # Vocabulary is a name's word sequence, not its loose words: "weight" and "history" both name things.
        mod, ref = corpora()
        mod = plant(mod, "It bore the weight of history.", 6, 4)
        mod += [lc.Text("pm_weight_limit", "Weight Limit", "Weight Limit", "name", "te_pm", "f", 1, ""),
                lc.Text("building_history_museum", "History Museum", "History Museum", "name", "te_b", "f", 1, "")]
        self.assertEqual(len(phrase_findings(lct.detect_phrases(mod, ref), "weight of history")), 1)

    def test_overlapping_phrases_group(self):
        mod, ref = corpora()
        out = list(mod)
        flavor = [i for i, t in enumerate(out) if t.kind == "event_flavor"]
        for j, i in enumerate(flavor[:8]):
            sentence = "I will tell you plainly." if j < 4 else "So I will tell you nothing."
            value = out[i].value + " " + sentence
            out[i] = replace(out[i], value=value, prose=lc.prose(value), chain=f"grouped_{j}")
        found = [f for f in lct.detect_phrases(out, ref) if "tell you" in f.pattern
                 or any("tell you" in v for v in f.variants)]
        self.assertEqual(len(found), 1, [(f.pattern, f.variants) for f in found])
        self.assertEqual(len(found[0].keys), 8)
        self.assertTrue(found[0].variants)

    def test_tiny_texts(self):
        tiny = [lc.Text(f"x_{i}", "Hub", "Hub", "name", f"c{i % 9}", "f", 1, "") for i in range(500)]
        tiny += [lc.Text(f"e{i % 9}.{i}.a", "Do it.", "Do it.", "event_option", f"e{i % 9}", "f", 1, "")
                 for i in range(500)]
        self.assertEqual(lct.run(tiny, tiny), [])


class OpeningTests(unittest.TestCase):
    def test_planted_opening_across_chains(self):
        mod, ref = corpora()
        out = list(mod)
        picks = [i for i, t in enumerate(out) if t.kind == "event_desc"][:6]
        for j, i in enumerate(picks):
            value = "In the dim corridors, " + out[i].value
            out[i] = replace(out[i], value=value, prose=lc.prose(value), chain=f"planted_{j % 4}")
        found = [f for f in lct.detect_openings(out, ref) if f.pattern.startswith("in the dim")]
        self.assertEqual(len(found), 1, found)

    def test_a_short_stock_option_is_not_its_own_vocabulary(self):
        mod, ref = corpora()
        out = list(mod)
        picks = [i for i, t in enumerate(out) if t.kind == "event_option"][:6]
        self.assertEqual(len(picks), 6)
        for j, i in enumerate(picks):
            value = "Hold the line, whatever it costs us. " + out[i].value
            out[i] = replace(out[i], value=value, prose=lc.prose(value), chain=f"planted_{j % 4}")
        out += [lc.Text(f"short_{j}.1.a", "Hold the line.", "Hold the line.", "event_option", f"short_{j}", "f", 1, "")
                for j in range(3)]
        self.assertEqual(len([f for f in lct.detect_openings(out, ref) if f.pattern == "hold the line"]), 1)

    def test_a_one_word_name_is_not_vocabulary(self):
        mod, ref = corpora()
        mod = plant(mod, "Nobody slept in the government quarter that night.", 6, 4)
        mod.append(lc.Text("te_government", "Government", "Government", "name", "te_x", "f", 1, ""))
        self.assertEqual(len(phrase_findings(lct.detect_phrases(mod, ref), "slept in the government")), 1)

    def test_an_opening_on_a_mod_name_is_vocabulary(self):
        mod, ref = corpora()
        out = list(mod)
        picks = [i for i, t in enumerate(out) if t.kind == "event_desc"][:6]
        for j, i in enumerate(picks):
            value = "The General Assembly met again. " + out[i].value
            out[i] = replace(out[i], value=value, prose=lc.prose(value), chain=f"planted_{j % 4}")
        out.append(lc.Text("te_un_general_assembly", "General Assembly", "General Assembly", "name", "te_un", "f", 1, ""))
        self.assertEqual([f for f in lct.detect_openings(out, ref) if "general assembly" in f.pattern], [])


class FindingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_ids_stable(self):
        self.assertEqual(lct.finding_id("phrase", "Held its  breath"), lct.finding_id("phrase", "held its breath"))
        self.assertNotEqual(lct.finding_id("phrase", "held its breath"), lct.finding_id("closing", "held its breath"))
        self.assertRegex(lct.finding_id("phrase", "x"), r"^[0-9a-f]{10}$")

    def test_allowlisted_marked_not_dropped(self):
        mod, ref = corpora()
        mod = plant(mod, PLANT, 6, 4)
        target = phrase_findings(lct.run(mod, ref), "held its breath")[0]
        path = self.tmp / "allow.txt"
        path.write_text("# header\n" + "\t".join([target.id, "phrase", target.pattern, "2026-12-01", "test"]) + "\n",
                        encoding="utf-8")
        allow = lct.read_allowlist(path)
        again = [f for f in lct.run(mod, ref, allow) if f.id == target.id]
        self.assertEqual(len(again), 1)
        self.assertTrue(again[0].allowlisted)

    def test_a_verdict_on_any_variant_covers_the_group(self):
        f = lct.Finding(id=lct.finding_id("phrase", "i will tell you"), detector="phrase", pattern="i will tell you",
                        kinds=[], chains=[], keys=[], mod_rate=0, vanilla_rate=0, ratio=0, score=0,
                        variants=["so i will tell you nothing"])
        allow = {lct.finding_id("phrase", "so i will tell you nothing"): None}
        self.assertTrue(lct.is_allowlisted(f, allow))
        self.assertFalse(lct.is_allowlisted(f, {}))

    def test_report_round_trip(self):
        mod, ref = corpora()
        findings = lct.run(plant(mod, PLANT, 6, 4), ref)
        self.assertIn("held its breath", lct.to_markdown(findings))
        import json
        data = json.loads(lct.to_json(findings))
        self.assertEqual({d["id"] for d in data}, {f.id for f in findings})
        self.assertEqual(lct.smoothed_rate(0, 999), 0.5)


if __name__ == "__main__":
    unittest.main()
