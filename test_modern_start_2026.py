"""companions/modern_start_2026: its tables are sound and its game files fit the map, the tables and the main mod."""
import importlib.util
import json
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

import conftest  # noqa: F401  (stands in for the game's paths)
from load_order_audit import load_state

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"
TOOLS = ("build_map", "build_nations", "build_people", "build_economy")


def load_tools():
    """This mod's tools, without leaving the 1946 start's of the same names replaced for other tests."""
    before = {name: sys.modules.pop(name, None) for name in TOOLS}
    path = list(sys.path)
    try:
        found = {}
        for name in TOOLS:
            spec = importlib.util.spec_from_file_location(name, MOD / "tools" / f"{name}.py")
            found[name] = sys.modules[name] = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(found[name])
        return found
    finally:
        sys.path[:] = path
        for name, module in before.items():
            sys.modules.pop(name, None)
            if module:
                sys.modules[name] = module


def blocks(folder):
    """(state, owner, text) for each region_state block of a history folder."""
    for path in sorted((MOD / "common" / "history" / folder).glob("*.txt")):
        text = path.read_text(encoding="utf-8-sig")
        for part in re.split(r"^\ts:STATE_", text, flags=re.M)[1:]:
            state = re.match(r"\w+", part)[0]
            for region in part.split("region_state:")[1:]:
                yield state, re.match(r"\w+", region)[0], region


class ModernStartTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tools = load_tools()
        cls.build = cls.tools["build_economy"]
        cls.owners = {s: {tag.rstrip("*") for tag in o} for s, o in cls.tools["build_map"].ownership().items()}
        cls.on_map = set().union(*cls.owners.values())
        cls.game = load_state(str(REPO))

    def test_tables_have_no_problems(self):
        for name in ("build_map", "build_nations", "build_people"):
            self.assertEqual([], self.tools[name].problems(), name)

    def test_every_owned_state_has_people(self):
        for folder in ("pops", "population"):
            have = {(state, owner) for state, owner, _ in blocks(folder)}
            self.assertEqual({(s, o) for s, tags in self.owners.items() for o in tags}, have, folder)

    def test_people_add_up_to_the_tables(self):
        want, have = Counter(), Counter()
        for path in (MOD / "data" / "economy").glob("*.csv"):
            for row in self.tools["build_map"].read_table(path):
                want[row["owner"]] += float(row["population"]) * 1000
        for _, owner, text in blocks("pops"):
            have[owner] += sum(int(n) for n in re.findall(r" size = (\d+)", text))
        for owner, people in want.items():
            self.assertAlmostEqual(have[owner], people, delta=max(2000, people / 100), msg=owner)     # pops round to 100s

    def test_pops_and_buildings_name_things_the_game_has(self):
        text = "".join(t for _, _, t in blocks("pops"))
        self.assertEqual(set(), set(re.findall(r"culture = (\w+)", text)) - set(self.game.get_data("Cultures")))
        self.assertEqual(set(), set(re.findall(r"religion = (\w+)", text)) - set(self.game.get_data("Religions")))
        buildings, methods = self.game.get_data("Buildings"), set(self.game.get_data("PMs"))
        own = (MOD / "common/production_methods/te_modern_start_gas_methods.txt").read_text(encoding="utf-8-sig")
        methods |= set(re.findall(r"^(pm_\w+) = \{", own, flags=re.M))
        for state, owner, text in blocks("buildings"):
            self.assertIn(owner, self.owners.get(state, ()), f"{owner} does not hold {state}")
            self.assertEqual(set(), set(re.findall(r'building = "(building_\w+)"', text)) - set(buildings))
            self.assertEqual(set(), set(re.findall(r'"(pm_[\w-]+)"', text)) - methods)

    def test_scripts_written_by_hand_name_countries_on_the_map(self):
        for rel in ("power_blocs", "treaties", "diplomatic_plays"):
            for path in (MOD / "common" / "history" / rel).glob("*.txt"):
                named = set(re.findall(r"\bc:(\w+)|region_state:(\w+)", path.read_text(encoding="utf-8-sig")))
                self.assertEqual(set(), {a or b for a, b in named} - self.on_map, path.name)

    def test_every_script_called_is_there(self):
        """The game logs a call to a trigger that nothing defines once, and then takes it as true: a self-check can't fail (test game 34)."""
        texts = [re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig")) for folder in ("common", "events") for path in (MOD / folder).rglob("*.txt")]
        main = [path.read_text(encoding="utf-8-sig") for path in (REPO / "common").rglob("*.txt")]
        defined = {name for text in texts + main for name in re.findall(r"^(?:\w+:)?(te_\w+) = ", text, flags=re.M)}
        called = {name for text in texts for name in re.findall(r"(?<![:\w])(te_\w+) = (?:yes|no|\{)", text)}
        self.assertEqual(set(), called - defined)

    def test_each_side_of_a_war_holds_the_land_named(self):
        text = (MOD / "common/history/diplomatic_plays/te_modern_start_wars.txt").read_text(encoding="utf-8-sig")
        for state, tag in re.findall(r"s:STATE_(\w+)\.region_state:(\w+)", text):
            self.assertIn(tag, self.owners[state])

    def test_no_opening_war_can_hand_over_a_whole_country(self):
        """An exhausted side grants the goals wherever the front is: the RSF annexed Sudan's 35 million without holding them."""
        text = (MOD / "common/history/diplomatic_plays/te_modern_start_wars.txt").read_text(encoding="utf-8-sig")
        self.assertNotRegex(text, r"annex|target_country")
        self.assertEqual({"RUS", "UKR", "SUD", "RSF"}, set(re.findall(r"region_state:(\w+)", text)))

    def test_no_country_is_left_a_decentralized_nation(self):
        """The first test game left nine out of every_country, because vanilla's definitions made them tribes."""
        kinds = {}
        for path in sorted((MOD / "common" / "country_definitions").glob("*.txt")):
            for tag, body in re.findall(r"^(?:REPLACE:)?([A-Z0-9]{3}) = \{(.*?)^\}", path.read_text(encoding="utf-8-sig"), re.M | re.S):
                kinds[tag] = re.search(r"country_type = (\w+)", body)[1]
                self.assertRegex(body, r"cultures = \{ \w", tag)
        for tag in ("FJI", "MCR", "MOS", "NRU", "PPU", "SAH", "TNG", "TSW", "VNT"):
            self.assertEqual("recognized", kinds.get(tag), tag)
        self.assertNotIn("decentralized", kinds.values())

    def test_no_law_comes_before_its_technology(self):
        self.assertEqual([], self.tools["build_people"].early_laws())

    def test_start_date_triggers_cover_the_main_mods(self):
        """This mod's file replaces the main mod's, so a trigger only the main mod has would be gone."""
        name = Path("common/scripted_triggers/te_start_date_triggers.txt")
        ours, theirs = (set(re.findall(r"^(\w+) = \{", (root / name).read_text(encoding="utf-8-sig"), re.M)) for root in (MOD, REPO))
        self.assertEqual(theirs, ours)

    def test_the_ai_waits_with_every_union(self):
        """In the second test game an Atlantic Union had swallowed nine countries by February 1, 2026."""
        text = (REPO / "common/country_formation/te_formable_countries.txt").read_text(encoding="utf-8-sig")
        text += (MOD / "common/country_formation/zz_te_modern_start_formations.txt").read_text(encoding="utf-8-sig")
        for tag, body in re.findall(r"^(?:REPLACE:)?([A-Z]{3}) = \{(.*?)^\}", text, re.M | re.S):
            if "is_major_formation = yes" in body and tag != "UNE":  # needs technology of eras 11 and 12
                self.assertRegex(body, r"te_ai_may_found_unions|te_union_ai_long_partners", tag)

    def test_vanilla_history_is_dropped(self):
        meta = json.loads((MOD / ".metadata" / "metadata.json").read_text(encoding="utf-8-sig"))
        dropped = set(meta["game_custom_data"]["replace_paths"])
        for folder in ("states", "countries", "pops", "buildings", "population", "diplomatic_plays", "treaties", "power_blocs"):
            self.assertIn(f"common/history/{folder}", dropped)


if __name__ == "__main__":
    unittest.main()
