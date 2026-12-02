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
PARAGRAPH = "\\n\\n"  # an escaped blank line, as in a loc value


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
    """Append `sentence` as a paragraph of its own (after any signature line a text ends on) to n_texts
    texts of `kind`, spread over n_chains chains (renamed so they are distinct)."""
    out = list(texts)
    picks = [i for i, t in enumerate(out) if t.kind == kind][:n_texts]
    for j, i in enumerate(picks):
        t = out[i]
        value = t.value + PARAGRAPH + sentence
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
            sentence = "I will tell you plainly." if j < 4 else "So I will tell you plainly enough."
            value = out[i].value + " " + sentence
            out[i] = replace(out[i], value=value, prose=lc.prose(value), chain=f"grouped_{j}")
        found = [f for f in lct.detect_phrases(out, ref) if "tell you" in f.pattern
                 or any("tell you" in v for v in f.variants)]
        self.assertEqual(len(found), 1, [(f.pattern, f.variants) for f in found])
        self.assertEqual(len(found[0].keys), 8)

    def test_group_merges_overlapping_findings(self):
        def finding(pattern, keys, score):
            return lct.Finding(id=lct.finding_id("phrase", pattern), detector="phrase", pattern=pattern,
                               kinds=["event_flavor"], chains=[k.split(".")[0] for k in keys], keys=keys,
                               mod_rate=0, vanilla_rate=0, ratio=0, score=score)
        grouped = lct._group([finding("held its breath", ["a.1.f", "b.1.f", "c.1.f", "d.1.f"], 40),
                              finding("the world held its breath", ["a.1.f", "b.1.f", "c.1.f"], 30),
                              finding("the long winter", ["e.1.f", "f.1.f", "g.1.f"], 30)])
        self.assertEqual(sorted((g.pattern, g.variants) for g in grouped),
                         [("held its breath", ["the world held its breath"]), ("the long winter", [])])

    def varied(self, mod, phrase, chain_prefix, n=6, chains=4):
        """`phrase` ending n different sentences in `chains` chains, so only the phrase itself repeats."""
        leads = ["Bread was sold", "Nobody slept", "The carts waited", "A fire burned", "Soldiers drilled",
                 "Two clerks argued", "The band played", "Gulls circled"]
        out = rechain(mod, "event_flavor", n, chain_prefix, lambda v, j: f"{v} {leads[j]} {phrase}.")
        seen = 0
        for i, t in enumerate(out):
            if t.chain == chain_prefix:
                out[i] = replace(t, chain=f"{chain_prefix}_{seen % chains}")
                seen += 1
        return out

    def test_a_one_word_frame_is_register_not_a_habit(self):
        mod, ref = corpora()
        self.assertEqual(phrase_findings(lct.detect_phrases(self.varied(mod, "on the quay", "quay"), ref),
                                         "on the quay"), [])
        self.assertEqual(len(phrase_findings(lct.detect_phrases(self.varied(mod, "as the bells tolled", "bells"),
                                                                ref), "bells tolled")), 1)

    def test_a_phrase_no_more_overused_than_its_words_is_dropped(self):
        mod, ref = corpora()
        planted = self.varied(mod, "beside the harbor master", "harbor")
        self.assertEqual(len(phrase_findings(lct.detect_phrases(planted, ref), "harbor master")), 1)
        words = planted + [lc.Text(f"elsewhere_{j}.1.f", "x", f"The harbor froze. Every master was idle on day {j}.",
                                   "event_flavor", f"elsewhere_{j}", "f", 1, "") for j in range(40)]
        self.assertEqual(phrase_findings(lct.detect_phrases(words, ref), "harbor master"), [])

    def test_part_of_a_name_is_vocabulary(self):
        mod, ref = corpora()
        mod = self.varied(mod, "of the civil rights", "cr")
        mod.append(lc.Text("te_crm", "Civil Rights Movement", "Civil Rights Movement", "name", "te_x", "f", 1, ""))
        self.assertEqual(phrase_findings(lct.detect_phrases(mod, ref), "civil rights"), [])

    def test_a_long_name_is_vocabulary(self):
        mod, ref = corpora()
        mod = self.varied(mod, "under the convention on narcotic drugs", "nd")
        name = "Single Convention on Narcotic Drugs"
        mod.append(lc.Text("te_un_narcotics", name, name, "other", "te_un", "f", 1, ""))
        self.assertEqual(phrase_findings(lct.detect_phrases(mod, ref), "narcotic drugs"), [])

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


LONG = "The council met in the long hall at dawn and argued over the grain tax until the candles burned low."


def rechain(texts, kind, n, chain, value_of):
    """The first n texts of `kind`, moved into `chain`, their values rewritten by value_of(old value, j)."""
    out = list(texts)
    picks = [i for i, t in enumerate(out) if t.kind == kind][:n]
    assert len(picks) == n
    for j, i in enumerate(picks):
        value = value_of(out[i].value, j)
        out[i] = replace(out[i], value=value, prose=lc.prose(value), chain=chain)
    return out


def by(findings, detector):
    return [f for f in findings if f.detector == detector]


class ClosingTests(unittest.TestCase):
    def test_planted_kicker_closer(self):
        mod, ref = corpora()
        found = lct.detect_closings(plant(mod, "Nobody has yet said why.", 6, 4), ref)
        self.assertEqual(len([f for f in by(found, "closing")
                              if any("nobody has yet" in p for p in [f.pattern, *f.variants])]), 1, found)
        self.assertEqual([f.pattern for f in by(found, "kicker-lead")], ["nobody"])

    def test_kicker_shape_chain(self):
        mod, ref = corpora()
        mod = rechain(mod, "event_flavor", 10, "kicker_chain",
                      lambda v, j: f"{LONG} {LONG} " + ("The bell rang twice." if j < 8 else LONG))
        self.assertEqual([f.pattern for f in by(lct.detect_closings(mod, ref), "kicker-shape")], ["kicker_chain"])

    def test_a_data_line_is_not_a_kicker(self):
        stats = lc.Text("u.1.d", "x", lc.prose(f"{LONG} {LONG}\\nCost: [GetCost] [GetUnit]"), "entity_desc", "u", "f", 1, "")
        self.assertFalse(lct.is_kicker(stats))
        kicker = replace(stats, prose=lc.prose(f"{LONG} {LONG} The bell rang twice."))
        self.assertTrue(lct.is_kicker(kicker))

    def test_a_signature_is_not_the_closing(self):
        signed = lc.Text("x.1.f", "x", lc.prose(f'"{LONG} {LONG} We waited."\\n— Minister of the Interior'),
                         "event_flavor", "x", "f", 1, "")
        self.assertEqual(lct.closing(signed), "we waited")
        self.assertIsNone(lct.kicker_lead(replace(signed, prose=lc.prose(f'"{LONG} {LONG}"\\n— Only a dockworker'))))
        self.assertFalse(lct.is_kicker(replace(signed, prose=lc.prose(f"{LONG} {LONG}\\n— A clerk"))))

    def test_a_stock_closing_lead_with_varied_endings(self):
        mod, ref = corpora()
        endings = ["said why", "come forward", "asked the price", "counted the dead", "read the letter",
                   "paid the bill"]
        mod = rechain(mod, "event_flavor", 6, "lead", lambda v, j: f"{v}{PARAGRAPH}Nobody has yet {endings[j]}.")
        # Spread the six over four chains by their own count, not their place in the sample: a
        # pattern vanilla never uses needs four chains, and the sample's order moves with vanilla.
        leads = iter(range(6))
        mod = [replace(t, chain=f"lead_{next(leads) % 4}") if t.chain == "lead" else t for t in mod]
        found = by(lct.detect_closings(mod, ref), "closing")
        self.assertIn("nobody has yet …", [p for f in found for p in [f.pattern, *f.variants]])

    def test_closing_examples_show_the_end(self):
        mod, ref = corpora()
        found = by(lct.detect_closings(plant(mod, "Nobody has yet said why.", 6, 4), ref), "closing")
        self.assertTrue(all(e.endswith("Nobody has yet said why.") for e in found[0].examples), found[0].examples)


class ShapeTests(unittest.TestCase):
    def test_planted_tagline_and_triad_chain(self):
        mod, ref = corpora()
        mod = rechain(mod, "event_flavor", 8, "shape_chain",
                      lambda v, j: v + " We rebuilt — stronger than ever. They shipped steel, grain and coal.")
        found = {(f.detector, f.pattern) for f in lct.detect_shapes(mod, ref)}
        self.assertIn(("tagline", "shape_chain"), found)
        self.assertIn(("triad", "shape_chain"), found)

    def test_title_tagline(self):
        mod, ref = corpora()
        titles = [lc.Text(f"tag_{j}.1.t", "Rebuild — A Nation Reborn", "Rebuild — A Nation Reborn", "event_title",
                          "tag_chain", "f", 1, "") for j in range(6)]
        vanilla_titles = [t for t in lc.vanilla_texts() if t.kind == "event_title"][:800]
        found = {(f.detector, f.pattern) for f in lct.detect_shapes(mod + titles, ref + vanilla_titles)}
        self.assertIn(("tagline", "tag_chain"), found)

    def test_shape_matchers(self):
        self.assertTrue(lct.has_triad("They shipped steel, grain and coal."))
        self.assertFalse(lct.has_triad("They shipped steel, grain, coal and oil."), "a longer list is not a triad")
        self.assertFalse(lct.has_triad("They shipped X, X and X."))
        self.assertTrue(lct.has_tagline("We rebuilt — stronger than ever."))
        self.assertFalse(lct.has_tagline("— Minister of the Interior"))
        self.assertTrue(lct.has_contrast("It was a reckoning, not a reform."))
        self.assertTrue(lct.has_contrast("This isn't a strike. It's a siege."))
        self.assertFalse(lct.has_contrast("They did not come."))
        self.assertTrue(lct.has_rhetorical_question("Who will pay for the dam? The answer came in spring."))
        self.assertFalse(lct.has_rhetorical_question('"Who will pay?" the clerk asked.'))


class PunctuationTests(unittest.TestCase):
    def test_punctuation_chain(self):
        mod, ref = corpora()
        plain = "The town waited for the harvest to come in late."
        dashed = "The town waited — for the harvest to come in late."
        # 7 dashes per 100 words: over three times vanilla's dashiest chain of either kind (1.9 per 100
        # in 1.15.3), so the reference sample's 95th percentile can't reach it whichever chains it draws.
        body = " ".join([dashed] * 7 + [plain] * 3)
        mod = rechain(mod, "event_flavor", 8, "dash_chain", lambda v, j: body)
        mod = rechain(mod, "event_desc", 8, "dash_chain_2", lambda v, j: body)
        found = [f for f in lct.detect_punctuation(mod, ref) if f.pattern.startswith("—")]
        self.assertEqual(len(found), 1, "one finding per mark, listing its chains")
        self.assertLessEqual({"dash_chain", "dash_chain_2"}, set(found[0].chains))
        self.assertEqual(found[0].variants, [f"— in {c}" for c in found[0].chains],
                         "each chain is a member, so a verdict covers only the chains it saw")


class MarkTests(unittest.TestCase):
    def test_a_label_colon_is_not_counted(self):
        self.assertEqual(lct.count_marks("Cost: 5. Role: Infantry. Effect: X", ":"), 0)
        self.assertEqual(lct.count_marks("One thing mattered: the river would rise.", ":"), 1)
        self.assertEqual(lct.count_marks("They came — all of them – at once.", "—"), 2)


class AllDetectorTests(unittest.TestCase):
    def test_split_half_quiet_all_detectors(self):
        from collections import Counter
        mod, ref = corpora(sample=3000)
        counts = Counter(f.detector for f in lct.run(mod, ref))
        self.assertTrue(all(n <= 3 for n in counts.values()), counts)

    def test_tiny_texts_all_detectors(self):
        tiny = [lc.Text(f"x_{i}", "Hub", "Hub", "name", f"c{i % 9}", "f", 1, "") for i in range(500)]
        tiny += [lc.Text(f"e{i % 9}.{i}.a", "Do it.", "Do it.", "event_option", f"e{i % 9}", "f", 1, "")
                 for i in range(500)]
        tiny.append(lc.Text("e1.1.d", "", "", "event_desc", "e1", "f", 1, ""))
        self.assertEqual(lct.run(tiny, tiny), [])
        self.assertEqual(lct.run(tiny, []), [])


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

    def test_a_verdict_must_cover_every_member(self):
        # A habit that joins an allowlisted group (a new phrasing, a new chain) raises the group again.
        f = lct.Finding(id=lct.finding_id("phrase", "i will tell you"), detector="phrase", pattern="i will tell you",
                        kinds=[], chains=[], keys=[], mod_rate=0, vanilla_rate=0, ratio=0, score=0,
                        variants=["so i will tell you nothing"])
        both = {lct.finding_id("phrase", p): None for p in ("i will tell you", "so i will tell you nothing")}
        self.assertTrue(lct.is_allowlisted(f, both))
        self.assertFalse(lct.is_allowlisted(f, {lct.finding_id("phrase", "i will tell you"): None}))
        self.assertFalse(lct.is_allowlisted(f, {}))
        self.assertEqual(lct.member_ids(f), sorted(both))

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
