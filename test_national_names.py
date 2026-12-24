"""National names: agencies, crews, institutes, political models, summits, ships.

None of these has an effect, so a wrong key shows only as raw text (or, for a
ship, as no name at all), and the engine logs neither.
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAMES = ROOT / "common/customizable_localization/te_national_names_custom_loc.txt"
SHIPS = ROOT / "common/ship_name_definitions/98_te_national_ship_names.txt"

CARRIERS = {"ship_type_fleet_carrier", "ship_type_nuclear_supercarrier"}


def loc() -> dict[str, str]:
    entries: dict[str, str] = {}
    for path in (ROOT / "localization/english").glob("*.yml"):
        entries.update(re.findall(r'^ ([\w.]+):\d* "(.*)"$', path.read_text(encoding="utf-8-sig"), re.M))
    return entries


def functions() -> dict[str, str]:
    text = NAMES.read_text(encoding="utf-8-sig")
    return dict(re.findall(r"^(\w+) = \{(.*?)^\}", text, re.M | re.S))


def ship_lists() -> dict[str, str]:
    text = SHIPS.read_text(encoding="utf-8-sig")
    return dict(re.findall(r"^(te_ship_names_\w+) = \{(.*?)^\}", text, re.M | re.S))


class NationalNamesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loc = loc()

    def test_every_name_has_text_and_a_fallback_last(self):
        for name, body in functions().items():
            keys = re.findall(r"localization_key = (\S+)", body)
            self.assertEqual([k for k in keys if k not in self.loc], [], name)
            self.assertEqual(keys[-1], f"{name}_default")
            self.assertEqual(body.count("trigger = {"), len(keys) - 1, f"{name}: only the last has no trigger")

    def test_every_name_is_shown_somewhere(self):
        shown = set(re.findall(r"GetCustom\('(\w+)'\)", "\n".join(self.loc.values())))
        self.assertEqual(set(functions()) - shown, set())

    def test_institute_names_follow_the_article_a(self):
        for key, text in self.loc.items():
            if key.startswith("te_cultural_institute_name_"):
                self.assertNotIn(text[0], "AEIOU", key)

    def test_both_model_styles_name_the_same_models(self):
        found = functions()
        exported, own = (
            re.findall(rf"localization_key = {name}_(\w+)", found[name])
            for name in ("ch_exported_model_style", "ch_country_model_style")
        )
        self.assertEqual(exported, own)


class TreatyNamesTest(unittest.TestCase):
    """Names for treaties; the engine logs neither a missing text nor an article type that doesn't exist."""

    @classmethod
    def setUpClass(cls):
        text = (ROOT / "common/dynamic_treaty_names/te_dynamic_treaty_names.txt").read_text(encoding="utf-8-sig")
        cls.names = dict(re.findall(r"^(treaty_name_\w+) = \{(.*?)^\}", text, re.M | re.S))

    def test_every_name_has_text_and_a_real_article(self):
        keys, articles = loc(), set()
        for path in (ROOT / "common/treaty_articles").glob("*.txt"):
            articles |= set(re.findall(r"^(?:\w+:)?(\w+) = \{", path.read_text(encoding="utf-8-sig"), re.M))
        for name, body in self.names.items():
            self.assertIn(name, keys)
            types = set(re.findall(r"has_type = (\w+)", body))
            self.assertTrue(types and types <= articles, f"{name}: {types - articles}")

    def test_a_mission_is_named_for_the_one_faith_that_sends_it(self):
        missions = {n: b for n, b in self.names.items() if "religious_mission_rights" in b}
        named, other = [], []
        for body in missions.values():
            self.assertIn("target_country = {", body)
            (other if "NOR = {" in body else named).extend(re.findall(r"rel:(\w+)", body))
        self.assertEqual(len(missions), 6)
        self.assertEqual(len(named), len(set(named)))
        self.assertEqual(sorted(named), sorted(other))


class NationalShipNamesTest(unittest.TestCase):
    def test_every_ship_name_has_text(self):
        vanilla = (ROOT / "vanilla_parsed/localization_english.json").read_text(encoding="utf-8")
        known = set(json.loads(vanilla)) | set(re.findall(r'"(s\w+)": ', vanilla)) | set(loc())
        for name, body in ship_lists().items():
            for keys in re.findall(r"name_list = \{(.*?)\}", body, re.S):
                self.assertEqual([k for k in keys.split() if k not in known], [], name)

    def test_the_lists_cover_every_mod_ship_type_and_only_those(self):
        types = (ROOT / "common/ship_types/extra_ship_types.txt").read_text(encoding="utf-8-sig")
        listed = {t for body in ship_lists().values() for t in re.findall(r"ship_type_\w+", body)}
        self.assertEqual(listed, set(re.findall(r"^(ship_type_\w+)\s*=", types, re.M)))

    def test_one_list_for_a_navy_and_ship_type(self):
        seen: dict[tuple[str, str], str] = {}
        for name, body in ship_lists().items():
            navy = re.search(r"^\t(?:country|culture) = (\w+)", body, re.M)
            assert navy, name
            for ship_type in re.findall(r"ship_type_\w+", body):
                key = (navy.group(1), ship_type)
                self.assertNotIn(key, seen, name)
                seen[key] = name
        self.assertTrue(CARRIERS <= {t for _, t in seen})


if __name__ == "__main__":
    unittest.main()
