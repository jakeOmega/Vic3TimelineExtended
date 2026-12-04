"""Nothing takes Advanced Materials before anyone can make it.

Owner's play-test note (2026-12-04): "There are some era 10 Advanced Materials
consumers, which is a little odd." The good's own fabricator
(building_advanced_material_fabricator) comes with Modern Material Science, era 11,
and its Advanced Materials Laboratory and company only after a fabricator stands. The
only earlier maker is CATL's gigafactory, one flavored company's flagship (Clean Energy
Technologies, era 9). Arcologies (Advanced Structural Engineering, era 10) took 5 a
level, two-thirds of their bill, so an era-10 country picked a method whose main input
nobody could supply; it now takes steel, glass and electronic components at the same
bill. Orbital Assembly and the Component Depot had the same fault in #1935
(test_solar_sites.py holds those two).

This test holds every production method, combat unit, mobilization option and ship
module that takes Advanced Materials to an era no earlier than the fabricator's: the
latest era among the technologies its own block and (for a method) its buildings need.
A consumer no technology gates (a Grand Monument's methods, a company's flagship) is
gated by its building's own rules and is left out.

Run: python3 -m pytest test_advanced_materials_era.py -q
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMMON = ROOT / "common"
INPUT = "goods_input_advanced_materials_add"


def _text(path):
    return re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))


def _blocks(directory):
    """name -> body of every top-level `name = { ... }` in the directory's .txt files, an INJECT:/REPLACE: prefix
    dropped; a later definition of a name is added to the earlier one's body (an INJECT adds to its target)."""
    out = {}
    for path in sorted(directory.glob("*.txt")):
        text = _text(path)
        for m in re.finditer(r"(?m)^(?:INJECT:|REPLACE:)?([\w.]+) = \{", text):
            depth, i = 1, m.end()
            while depth:
                depth += {"{": 1, "}": -1}.get(text[i], 0)
                i += 1
            out[m.group(1)] = out.get(m.group(1), "") + "\n" + text[m.end():i - 1]
    return out


def _techs(body):
    m = re.search(r"unlocking_technologies = \{([^}]*)\}", body)
    return m.group(1).split() if m else []


def _tech_eras():
    eras = {}
    vanilla = json.loads((ROOT / "vanilla_parsed" / "common" / "technologies.json").read_text(encoding="utf-8"))
    for name, body in vanilla.items():
        text = json.dumps(body)
        m = re.search(r"era_(\d+)", text)
        if m:
            eras[name] = int(m.group(1))
    for name, body in _blocks(COMMON / "technology" / "technologies").items():
        m = re.search(r"\bera = era_(\d+)", body)
        if m:
            eras[name] = int(m.group(1))
    return eras


class AdvancedMaterialsEraTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.eras = _tech_eras()
        buildings = _blocks(COMMON / "buildings")
        fabricator = _techs(buildings["building_advanced_material_fabricator"])
        cls.fabricator_era = max(cls.eras[t] for t in fabricator)
        groups = _blocks(COMMON / "production_method_groups")
        pm_buildings = {}
        for building, body in buildings.items():
            for group in re.findall(r"\bpmg_\w+", body):
                for pm in re.findall(r"\bpm_\w+", groups.get(group, "")):
                    pm_buildings.setdefault(pm, set()).add(building)
        cls.consumers = {}
        for name, body in _blocks(COMMON / "production_methods").items():
            if INPUT in body:
                techs = _techs(body)
                for building in sorted(pm_buildings.get(name, ())):
                    techs += _techs(buildings[building])
                cls.consumers[name] = techs
        for folder in ("combat_unit_types", "mobilization_options", "ship_modifications"):
            for name, body in _blocks(COMMON / folder).items():
                if INPUT in body:
                    cls.consumers[name] = _techs(body)

    def era(self, tech):
        self.assertIn(tech, self.eras, f"no era for {tech}")
        return self.eras[tech]

    def test_the_fabricator_comes_in_era_11(self):
        self.assertEqual(self.fabricator_era, 11)

    def test_no_consumer_comes_before_the_fabricator(self):
        self.assertGreater(len(self.consumers), 100)
        early = {}
        for name, techs in self.consumers.items():
            if techs:
                era = max(self.era(t) for t in techs)
                if era < self.fabricator_era:
                    early[name] = (era, techs)
        self.assertEqual(early, {}, "takes Advanced Materials before its fabricator's era")

    def test_arcologies_keep_their_era_and_bill(self):
        """Arcologies stay at Advanced Structural Engineering (era 10, Tokyo in 2020: test_public_housing_cap.py) and
        cost what they did a level at base prices, 29,900 (pops_and_migration.md's £30-45 per 1,000 people)."""
        body = _blocks(COMMON / "production_methods")["pm_public_housing_arcologies"]
        self.assertEqual(_techs(body), ["advanced_structural_engineering"])
        self.assertEqual(self.era("advanced_structural_engineering"), 10)
        self.assertNotIn(INPUT, body)
        prices = {"steel": 50, "glass": 40, "electronic_components": 80, "electricity": 30, "robotics": 80}
        goods = _text(ROOT / "common" / "goods" / "timeline_extended_extra_goods.txt")
        for good in prices:
            m = re.search(rf"(?m)^(?:REPLACE:)?{good} = \{{[^}}]*?cost = (\d+)", goods)
            if m:
                prices[good] = int(m.group(1))
        bill = sum(float(q) * prices[g] for g, q in re.findall(r"goods_input_(\w+)_add = ([\d.]+)", body))
        self.assertEqual(bill, 29900)


if __name__ == "__main__":
    unittest.main()
