"""The 1946 start's ownership table covers the whole map and its history file is up to date. No game install needed."""

import importlib.util
import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"


def tool():
    spec = importlib.util.spec_from_file_location("late_start_build_states", MOD / "tools" / "build_states.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class StateOwnersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = tool()
        cls.vanilla = cls.build.load_vanilla()
        cls.owners = cls.build.ownership()

    def test_every_province_has_one_owner(self):
        for state, entry in self.vanilla.items():
            # Vanilla lists three of Alaska's provinces twice
            want = sorted({p for part in entry["parts"] for p in part["provinces"]})
            have = sorted(p for provinces in self.owners[state].values() for p in provinces)
            self.assertEqual(want, have, state)

    def test_no_country_owns_two_parts_of_a_state(self):
        # The engine merges them, and one of the two state types is lost
        for state, parts in self.owners.items():
            tags = [t.rstrip("*") for t in parts]
            self.assertEqual(len(tags), len(set(tags)), state)

    def test_every_owner_is_defined(self):
        defined = set()
        for folder in (REPO, MOD):
            for path in (folder / "common" / "country_definitions").glob("*.txt"):
                defined |= set(re.findall(r"^([A-Z][A-Z0-9]{2}) = \{", path.read_text(encoding="utf-8-sig"), re.M))
        # The snapshot has no country definitions, but every vanilla tag has a name
        names = json.loads((REPO / "vanilla_parsed" / "localization_english.json").read_text(encoding="utf-8"))
        defined |= {key for key in names if re.fullmatch(r"[A-Z][A-Z0-9]{2}", key)}
        used = {t.rstrip("*") for parts in self.owners.values() for t in parts}
        self.assertEqual(set(), used - defined)

    def test_new_countries_hold_their_capital_and_have_names(self):
        text = (MOD / "common/country_definitions/zz_te_late_start_countries.txt").read_text(encoding="utf-8-sig")
        loc = (MOD / "localization/english/te_late_start_l_english.yml").read_text(encoding="utf-8-sig")
        for tag, body in re.findall(r"^([A-Z][A-Z0-9]{2}) = \{(.*?)^\}", text, re.M | re.S):
            capital = re.search(r"capital = STATE_(\w+)", body)[1]
            self.assertIn(tag, {t.rstrip("*") for t in self.owners[capital]}, tag)
            for key in (tag, f"{tag}_ADJ"):
                self.assertIn(f" {key}:0 ", loc)

    def test_history_file_is_current(self):
        self.assertEqual(self.build.render(), self.build.OUT.read_text(encoding="utf-8-sig"),
                         "run companions/late_start_1946/tools/build_states.py")


if __name__ == "__main__":
    unittest.main()
