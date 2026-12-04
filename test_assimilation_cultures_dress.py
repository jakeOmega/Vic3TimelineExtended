"""The hybrid cultures' dress: vanilla's clothes triggers restated so a hybrid answers each test of a culture as its
language's reference culture would, and every other culture as in vanilla
(scripts/generators/assimilation_cultures_dress.py; docs/systems/mod_systems/assimilation_cultures.md § Dress).

Run: /home/jakef/src/Vic3TimelineExtended/.venv/bin/python -m pytest test_assimilation_cultures_dress.py -q
"""

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import assimilation_cultures_config as cfg  # noqa: E402
import assimilation_cultures_dress as dress  # noqa: E402
import gen_assimilation_cultures as gen  # noqa: E402
import gen_culture_merges as cm_gen  # noqa: E402
import vanilla_parsed  # noqa: E402
from paradox_file_parser import ParadoxFileParser  # noqa: E402

Node = dress.Node


def setUpModule():
    global CULTURES, PLAN, ROSTER, TRIGGERS, OVERRIDES, FACTS, REFERENCE
    CULTURES = cm_gen.load_vanilla()
    PLAN = cm_gen.build_plan(CULTURES)
    ROSTER = dress.build_roster(CULTURES, PLAN)
    TRIGGERS = dress.load_vanilla_triggers(ROOT)
    OVERRIDES = {o.name: o for o in dress.overrides(TRIGGERS, ROSTER)}
    bodies = cfg.culture_bodies(CULTURES, PLAN)
    groups = cfg.culture_trait_groups(CULTURES, PLAN)
    # Every vanilla and merge culture, then every hybrid; and each hybrid's reference culture.
    FACTS = {c: dress.facts_of_culture(c, bodies, groups) for c in bodies}
    FACTS.update((pair.culture, own) for pair, own, _ in ROSTER.hybrids)
    REFERENCE = {pair.culture: reference for pair, _, reference in ROSTER.hybrids}


def tearDownModule():
    global CULTURES, PLAN, ROSTER, TRIGGERS, OVERRIDES, FACTS, REFERENCE
    CULTURES = PLAN = ROSTER = TRIGGERS = OVERRIDES = FACTS = REFERENCE = None


def parse_text(text: str) -> dict:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=False) as f:
        f.write(text)
        path = f.name
    try:
        parser = ParadoxFileParser()
        parser.parse_file(path)
        return parser.data
    finally:
        Path(path).unlink()


def body_of(name: str) -> dict:
    body = TRIGGERS[name]["body"]
    return body[1] if isinstance(body, tuple) else body


def site(trigger: str, contains: str) -> tuple:
    """The (vanilla, rewritten) site of a restated trigger whose vanilla text holds ``contains``."""
    for old, new in OVERRIDES[trigger].sites:
        if contains in "\n".join(dress.render_nodes((old,))):
            return old, new
    raise AssertionError(f"{trigger} has no rewritten site holding {contains}")


def unrewrite(nodes, back: dict):
    """The nodes with every rewritten site put back as vanilla wrote it."""
    out = []
    for node in nodes:
        if node in back:
            out.append(back[node])
        elif dress._is_block(node.value):
            out.append(Node(node.key, node.op, unrewrite(node.value, back)))
        else:
            out.append(node)
    return tuple(out)


class RendererTest(unittest.TestCase):
    def test_every_clothes_trigger_renders_back_to_its_snapshot(self):
        """The renderer loses nothing the snapshot holds, for all of vanilla's clothes triggers."""
        self.assertGreater(len(TRIGGERS), 100)
        text = "\n".join(f"{name} = {{\n" + "\n".join(dress.render_nodes(dress.nodes_of(body_of(name)))) + "\n}"
                         for name in TRIGGERS)
        parsed = parse_text(text)
        for name in TRIGGERS:
            with self.subTest(name):
                self.assertEqual(vanilla_parsed.encode(parsed[name]), vanilla_parsed.encode(TRIGGERS[name]["body"]))

    def test_the_generated_file_is_the_rendered_overrides(self):
        parsed = parse_text((ROOT / dress.DRESS_OUT).read_text(encoding="utf-8-sig"))
        self.assertEqual(list(parsed), [dress.IS_HYBRID] + list(OVERRIDES))
        for name, override in OVERRIDES.items():
            with self.subTest(name):
                self.assertEqual(vanilla_parsed.encode(parsed[name]),
                                 vanilla_parsed.encode(("=", dress.to_snapshot(override.nodes))))


class RewriteTest(unittest.TestCase):
    def test_only_the_sites_change(self):
        """Put back each rewritten site and the trigger is vanilla's again."""
        for name, override in OVERRIDES.items():
            with self.subTest(name):
                back = {new: old for old, new in override.sites}
                self.assertEqual(unrewrite(override.nodes, back), dress.nodes_of(override.vanilla))

    def test_every_other_culture_answers_as_in_vanilla(self):
        hybrids = {pair.culture for pair, _, _ in ROSTER.hybrids}
        others = [facts for culture, facts in FACTS.items() if culture not in hybrids]
        self.assertGreater(len(others), 300)
        for name, override in OVERRIDES.items():
            for old, new in override.sites:
                with self.subTest(name, site=dress.render_nodes((old,))[0]):
                    wrong = [f.culture for f in others if dress.subject_test(new, f) != dress.subject_test(old, f)]
                    self.assertEqual(wrong, [])

    def test_a_hybrid_answers_as_its_reference_culture(self):
        for name, override in OVERRIDES.items():
            for old, new in override.sites:
                with self.subTest(name, site=dress.render_nodes((old,))[0]):
                    wrong = [pair.culture for pair, own, reference in ROSTER.hybrids
                             if dress.subject_test(new, own) != dress.subject_test(old, reference)]
                    self.assertEqual(wrong, [])

    def test_no_trigger_left_out_answers_differently_for_a_hybrid(self):
        """A clothes trigger the file does not restate has no culture test a hybrid and its reference answer
        differently (walked here on its own, not through ``rewrite``)."""
        def sites(nodes):
            for node in nodes:
                if node.key in dress.BLOCK_SITE_KEYS and dress._is_block(node.value):
                    yield node
                elif node.key in dress.IDENTITY_SITE_KEYS and isinstance(node.value, str):
                    yield node
                elif dress._is_block(node.value):
                    yield from sites(node.value)

        checked = 0
        for name in TRIGGERS:
            if name in OVERRIDES:
                continue
            for node in sites(dress.nodes_of(body_of(name))):
                checked += 1
                with self.subTest(name, site=dress.render_nodes((node,))[0]):
                    wrong = [pair.culture for pair, own, reference in ROSTER.hybrids
                             if dress.subject_test(node, own) != dress.subject_test(node, reference)]
                    self.assertEqual(wrong, [])
        self.assertGreater(checked, 10)

    def test_greek_south_asian_dresses_greek_and_bengali_as_in_vanilla(self):
        """The owner's case: a Greek South Asian pop passes the European test and fails the Indian one."""
        indian_old, indian_new = site("indian_clothes_pop_trigger", "heritage_group_south_asian")
        european_old, european_new = site("european_clothes_pop_trigger", "heritage_group_european")
        greek_sa, bengali, greek = FACTS["hc_greek_south_asian"], FACTS["bengali"], FACTS["greek"]
        self.assertTrue(dress.subject_test(indian_old, greek_sa))  # vanilla's answer: Indian clothes
        self.assertFalse(dress.subject_test(indian_new, greek_sa))
        self.assertTrue(dress.subject_test(european_new, greek_sa))
        self.assertEqual(dress.subject_test(european_new, greek_sa), dress.subject_test(european_old, greek))
        self.assertTrue(dress.subject_test(indian_new, bengali))
        self.assertFalse(dress.subject_test(european_new, bengali))

    def test_a_named_culture_reaches_the_hybrids_of_its_language(self):
        """Japanese clothes test ``culture = cu:japanese``; the Japanese hybrids pass it, others don't."""
        old, new = site("japanese_clothes_pop_trigger", "cu:japanese")
        self.assertEqual(new.key, "OR")
        self.assertIn(old, new.value)
        self.assertTrue(dress.subject_test(new, FACTS["hc_japanese_european"]))
        self.assertFalse(dress.subject_test(new, FACTS["hc_korean_european"]))
        self.assertFalse(dress.subject_test(new, FACTS["han"]))

    def test_a_hybrid_is_excluded_only_where_its_own_traits_pass(self):
        """A test of a vanilla heritage trait (Nordic) no hybrid has needs no ``te_hcg_is_hybrid = no``; a test of
        a heritage group (South Asian) a hybrid has does."""
        _, nordic = site("nordic_clothes_pop_trigger", "heritage_nordic")
        _, indian = site("indian_clothes_pop_trigger", "heritage_group_south_asian")
        self.assertNotIn(f"{dress.IS_HYBRID} = no", "\n".join(dress.render_nodes((nordic,))))
        self.assertIn(f"{dress.IS_HYBRID} = no", "\n".join(dress.render_nodes((indian,))))

    def test_the_cheaper_test_comes_first(self):
        """Three languages are fewer trait tests than te_hcg_is_hybrid's ten, eighteen are more."""
        _, native = site("native_american_clothes_pop_trigger", "heritage_group_indigenous_american")
        _, european = site("european_clothes_pop_trigger", "heritage_group_european")
        hybrid_branch = lambda n: n.value[0].value[1].value  # noqa: E731  culture = { OR = { vanilla AND } }
        self.assertEqual(hybrid_branch(native)[1], Node(dress.IS_HYBRID, "=", "yes"))
        self.assertEqual(hybrid_branch(european)[0], Node(dress.IS_HYBRID, "=", "yes"))

    def test_an_unknown_culture_test_stops_the_generator(self):
        block = Node("culture", "=", (Node("culture_is_cool", "=", "yes"),))
        with self.assertRaises(dress.UnknownCultureTest):
            dress.rewrite_site(block, ROSTER)
        many = Node("culture", "=", (Node("NOT", "=", (Node("this", "=", "cu:greek"), Node("this", "=", "cu:serb"))),))
        with self.assertRaises(dress.UnknownCultureTest):
            dress.rewrite_site(many, ROSTER)

    def test_an_order_dependent_body_is_refused(self):
        with self.assertRaises(ValueError):
            dress._check_order_independent("x", (Node("trigger_if", "=", (Node("limit", "=", ()),)),))


class IsHybridTest(unittest.TestCase):
    def test_it_holds_for_every_hybrid_and_no_other_culture(self):
        parsed = parse_text((ROOT / dress.DRESS_OUT).read_text(encoding="utf-8-sig"))
        nodes = dress.nodes_of(parsed[dress.IS_HYBRID][1])
        hybrids = {pair.culture for pair, _, _ in ROSTER.hybrids}
        self.assertEqual(len(hybrids), 584)
        for culture, facts in FACTS.items():
            # The test reads the culture's traits and name, not the flag the evaluator also knows.
            plain = dress.Facts(facts.culture, facts.traits, facts.groups)
            self.assertEqual(dress.culture_test(nodes, plain), culture in hybrids, culture)

    def test_the_african_hybrids_are_named_behind_the_diaspora_trait(self):
        text = (ROOT / dress.DRESS_OUT).read_text(encoding="utf-8-sig")
        african = [pair.culture for pair, _, _ in ROSTER.hybrids if pair.group.key == "african"]
        self.assertTrue(african)
        for culture in african:
            self.assertIn(f"cu:{culture} ?= this", text)
        self.assertNotIn("cu:afro_american ?= this", text)


class VanillaPinTest(unittest.TestCase):
    def test_the_restated_triggers_are_vanillas_as_last_read(self):
        """Fails when a vanilla patch changes a clothes trigger the file restates, or which triggers it restates.
        Read what vanilla changed, check the regenerated copy, then set VANILLA_PIN to what this prints."""
        manifest = vanilla_parsed.read_manifest(str(ROOT / dress.SNAPSHOT_DIR))
        pin = {"game_version": manifest["game_version"], "triggers": dress.pin_of(TRIGGERS, ROSTER)}
        self.assertEqual(dress.VANILLA_PIN, pin, "VANILLA_PIN = " + json.dumps(pin, indent=4))

    def test_vanilla_defines_each_restated_trigger_once_in_its_clothes_file(self):
        """The snapshot keeps the last of two vanilla copies and the engine the first: a trigger the file restates
        has one."""
        for name in OVERRIDES:
            self.assertEqual(TRIGGERS[name]["file"], dress.VANILLA_FILE)


class LoadOrderTest(unittest.TestCase):
    def test_the_file_sorts_before_vanillas(self):
        self.assertLess(dress.DRESS_OUT.name.encode("ascii"), dress.VANILLA_FILE.encode("ascii"))
        self.assertEqual(gen.DRESS_OUT, dress.DRESS_OUT)
        self.assertIn(dress.DRESS_OUT, gen.plan_outputs())

    def test_no_other_mod_file_defines_a_restated_trigger(self):
        pattern = re.compile(r"^(%s) = \{" % "|".join([dress.IS_HYBRID] + list(OVERRIDES)), re.M)
        found = {path.name: pattern.findall(path.read_text(encoding="utf-8-sig"))
                 for path in sorted((ROOT / "common/scripted_triggers").glob("*.txt"))}
        self.assertEqual(len(found.pop(dress.DRESS_OUT.name)), len(OVERRIDES) + 1)
        self.assertEqual({name: keys for name, keys in found.items() if keys}, {})

    def test_the_header_marks_a_vanilla_override(self):
        text = (ROOT / dress.DRESS_OUT).read_text(encoding="utf-8-sig")
        self.assertTrue(text.startswith(gen.HEADER))
        self.assertIn("# VANILLA OVERRIDE.", text)
        self.assertEqual(text.count("# vanilla: common/scripted_triggers/00_clothes_triggers.txt;"), len(OVERRIDES))

    def _tag(self, message: str):
        from game_log_reader import LogEntry, _vanilla_bug_cache, load_mod_noise_registry, tag_vanilla_bugs

        _vanilla_bug_cache.clear()
        _, by_basename, by_source, warnings = load_mod_noise_registry(str(ROOT / "docs/audits/mod_known_noise.md"))
        self.assertEqual(warnings, [])
        entry = LogEntry("10:21:16", "gamedatabase.h:394", message)
        tag_vanilla_bugs([entry], by_basename, by_source, mod_root=str(ROOT))
        return entry.vanilla_bug_ref

    def test_the_log_line_of_each_dropped_vanilla_copy_is_registered(self):
        for name in ("indian_clothes_pop_trigger", "european_clothes_trigger"):
            ref = self._tag(f"Duplicated key {name} will not be created from file: "
                            f"common/scripted_triggers/{dress.VANILLA_FILE}:2280")
            self.assertIsNotNone(ref, name)
            self.assertIn("hybrid cultures' dress", ref["title"])

    def test_a_line_naming_the_mods_copy_is_not_tagged(self):
        """The mod's file in that place means the mod's copy lost."""
        self.assertIsNone(self._tag("Duplicated key indian_clothes_pop_trigger will not be created from file: "
                                    f"{dress.DRESS_OUT.as_posix()}:120"))


if __name__ == "__main__":
    unittest.main()
