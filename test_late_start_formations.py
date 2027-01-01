"""The nations the 1946 start takes out of the Nation Formation tab (companions/late_start_1946/common/country_formation)."""

import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"
FOLDER = MOD / "common" / "country_formation"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def entries(text):
    return {tag: (how, body) for how, tag, body in re.findall(r"^(?:(INJECT|REPLACE):)?([A-Z]{3}) = \{\n(.*?)^\}", text, re.M | re.S)}


def potential(body):
    found = re.search(r"^\tpotential = \{(.*?\}|.*?)\s*\}$", body, re.M | re.S)
    return found and found[0]


class HiddenFormationsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hidden = entries(read(FOLDER / "zz_te_late_start_hidden_formations.txt"))
        cls.ours = {**entries(read(FOLDER / "zz_te_late_start_formations.txt")), **cls.hidden}
        cls.main = entries(read(REPO / "common/country_formation/te_formable_countries.txt"))
        cls.vanilla = json.loads((REPO / "vanilla_parsed/common/country_formation.json").read_text(encoding="utf-8"))

    def test_an_injected_potential_is_the_only_one(self):
        for tag, (how, body) in self.hidden.items():
            with self.subTest(tag):
                self.assertEqual(1, len(re.findall(r"^\tpotential = ", body, re.M)))
                if how == "INJECT":
                    self.assertNotIn("potential", self.vanilla.get(tag, ["=", {}])[1])
                    self.assertNotRegex(self.main.get(tag, ("", ""))[1], r"(?m)^\tpotential = ")

    def test_the_copies_differ_from_the_main_mod_in_the_added_lines_alone(self):
        own = {"ZHO": "NOT = { te_ls_is_china = yes }", "BHA": "NOT = { c:HND ?= this }", "NUS": "NOT = { c:IDN ?= this }"}
        for tag, line in own.items():
            with self.subTest(tag):
                body = self.ours[tag][1]
                added = f"\t\t# Added: already this nation\n\t\t{line}\n"
                self.assertEqual(1, body.count(added))
                body = body.replace(added, "")
                body = body.replace(f"\t# Added: already this nation, or no part of it\n{potential(body)}\n\n", "")
                self.assertEqual(self.main[tag][1], body)

    def test_indonesias_copy_asks_for_vanillas_states(self):
        body, vanilla = self.ours["IDN"][1], self.vanilla["IDN"][1]
        self.assertEqual(vanilla["states"][1], re.findall(r"STATE_\w+", body))
        self.assertIn(f"required_states_fraction = {vanilla['required_states_fraction'][1]}", body)
        self.assertEqual({"states", "required_states_fraction", "ai_will_do", "possible"}, set(vanilla))
        self.assertIn(potential(self.main["IDN"][1]).split("\n")[1], body)

    def test_no_country_is_offered_its_own_name(self):
        names = {key: text for key, text in json.loads((REPO / "vanilla_parsed/localization_english.json").read_text(encoding="utf-8")).items()
                 if re.fullmatch("[A-Z]{3}", key)}
        for root in (REPO, MOD):
            for path in (root / "localization/english").rglob("*.yml"):
                names.update(re.findall(r'^ ([A-Z]{3}):\d* "(.*?)"', read(path), re.M))
        states = "".join(read(path) for path in (MOD / "common/history/states").glob("*.txt"))
        on_map = {names[tag]: tag for tag in set(re.findall(r"country = c:(\w+)", states))}
        same = {tag: on_map[names[tag]] for tag in {*self.vanilla, *self.main} if on_map.get(names[tag], tag) != tag}
        self.assertEqual({"ZHO": "CHI", "BHA": "HND", "BHT": "HND", "NUS": "IDN"}, same)
        china = read(MOD / "common/scripted_triggers/te_late_start_china.txt").split("te_ls_is_china = {")[1].split("\n}")[0]
        self.assertIn("c:CHI ?= this", china)
        for tag, country in same.items():
            with self.subTest(tag):
                self.assertIn("te_ls_is_china = yes" if tag == "ZHO" else f"c:{country} ?= this", potential(self.ours[tag][1]))

    def test_china_is_open_to_the_side_that_lost_it(self):
        """te_ls_is_china reads the variables the end of the civil war sets."""
        effects = read(MOD / "common/scripted_effects/te_late_start_china.txt")
        for name in ("te_china_1946_on_the_island", "te_china_1946_holds_the_mainland"):
            self.assertIn(f"set_variable = {name}", effects)

    def test_no_event_forms_a_hidden_nation(self):
        gone = {tag for tag, (_, body) in self.hidden.items() if "potential = { always = no }" in body}
        self.assertEqual({"HRE", "RHN", "NGF", "PRU", "SGF", "BYZ", "RME", "FRK", "CLT"}, gone)
        for path in [*(MOD / "common").rglob("*.txt"), *(MOD / "events").rglob("*.txt")]:
            self.assertFalse(re.search(rf"(?:change_tag|can_form_nation|has_potential_to_form_country|country_formation) = (?:{'|'.join(gone)}|ZHO|BHA|BHT|NUS)\b",
                                       re.sub(r"#.*", "", read(path))), path.name)


if __name__ == "__main__":
    unittest.main()
