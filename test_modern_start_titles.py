"""companions/modern_start_2026: each ruler of January 1, 2026 has the title of their office (common/government_types)."""
import json
import re
import tempfile
import unittest
from pathlib import Path

import conftest  # noqa: F401  (stands in for the game's paths)
import test_modern_start_2026 as shared
from paradox_file_parser import ParadoxFileParser

MOD, REPO = shared.MOD, shared.REPO
NO_VOTE = {"law_autocracy", "law_oligarchy", "law_elder_council"}
KINGS = {"ARA", "EOT", "BHN", "MOR", "SWZ", "BST", "TNG"}


def load_tools():
    names = shared.TOOLS
    shared.TOOLS = ("build_map", "build_nations", "build_people")
    try:
        return shared.load_tools()
    finally:
        shared.TOOLS = names


def parse(path: Path, strip: str = "") -> dict:
    """A file's entries, in order. The parser keeps repeated keys as a list of [operator, value]."""
    parser = ParadoxFileParser()
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "copy.txt"
        copy.write_text(path.read_text(encoding="utf-8-sig").replace(strip, "") if strip else path.read_text(encoding="utf-8-sig"),
                        encoding="utf-8")
        parser.parse_file(str(copy))
    return json.loads(json.dumps(parser.data))


def conditions(block: dict):
    for key, held in block.items():
        for _, value in held if isinstance(held[0], list) else [held]:
            yield key, value


class TitlesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tools = load_tools()
        people, nations = tools["build_people"], tools["build_nations"]
        cls.laws = {tag: laws for tag, (_, _, laws) in people.nations().items()}
        cls.parents = {law: body.get("parent", ("", ""))[1] for law, body in people.entries("Laws", "laws").items()}
        cls.rulers = {r["tag"]: r for g in people.GROUPS for r in nations.read_rows("leaders", g)
                      if "ruler" in r["roles"].split(";")}
        cls.armed = {r["tag"] for g in people.GROUPS for r in nations.read_rows("nations", g) if "armed_forces" in r["ruling"]}
        folder = MOD / "common/government_types"
        cls.first = parse(folder / "00_te_modern_start_government_types.txt")
        cls.replaced = parse(folder / "zz_te_modern_start_government_types.txt", "REPLACE:")
        cls.vanilla = json.loads((REPO / "vanilla_parsed/common/government_types.json").read_text(encoding="utf-8"))
        trigger = (MOD / "common/scripted_triggers/te_modern_start_nations_triggers.txt").read_text(encoding="utf-8-sig")
        cls.realms = set(re.findall(r"c:(\w+)", trigger.split("te_modern_start_british_realm = {")[1].split("\n}")[0]))

    def holds(self, tag: str, key: str, value) -> bool:
        """One condition on January 1, 2026. An unknown one fails the test."""
        laws = self.laws[tag]
        if key == "OR":
            return any(self.holds(tag, k, v) for k, v in conditions(value))
        if key == "NOT":
            return not all(self.holds(tag, k, v) for k, v in conditions(value))
        if key.startswith("c:"):
            return key[2:] == tag
        if key == "has_law":
            return value.removeprefix("law_type:") in laws
        if key == "has_law_or_variant":
            law = value.removeprefix("law_type:")
            return any(law in (mine, str(self.parents.get(mine)).removeprefix("law_type:")) for mine in laws)
        known = {"country_has_voting_franchise": "no" if laws & NO_VOTE else "yes", "has_gov_regency": "no",
                 "is_domain_alliance_gov": "no", "te_modern_start_british_realm": "yes" if tag in self.realms else "no"}
        if key in known:
            return known[key] == value
        if key in ("is_subject_type", "has_journal_entry"):
            return False
        if key == "ig:ig_armed_forces":
            return tag in self.armed
        raise AssertionError(f"teach this test the condition {key}")

    def government(self, tag: str) -> str | None:
        for types in (self.first, self.replaced):
            for name, (_, body) in types.items():
                if all(self.holds(tag, k, v) for k, v in conditions(body["possible"][1])):
                    return name
        return None

    def title(self, tag: str) -> str | None:
        name = self.government(tag)
        return name and {**self.first, **self.replaced}[name][1]["male_ruler"][1].strip('"').removeprefix("RULER_").removeprefix("TITLE_")

    def test_governors_general(self):
        office = {tag for tag, r in self.rulers.items() if r["note"].startswith("Governor-general")}
        self.assertEqual(14, len(office))
        self.assertEqual(office, {tag for tag in self.rulers if self.title(tag) == "GOVERNOR_GENERAL"})
        self.assertEqual(office | {"AOT"}, self.realms)

    def test_monarchs(self):
        self.assertEqual({"KING"}, {self.title(tag) for tag in KINGS})
        self.assertEqual({"EMIR"}, {self.title(tag) for tag in ("KUW", "QTR", "AFG")})
        for tag in ("GBR", "JAP", "SPA", "MLY", "OMA", "ABU", "BHU", "LUX"):
            self.assertIsNone(self.government(tag), tag)        # vanilla's title is right

    def test_republics(self):
        for tag, ruler in self.rulers.items():
            if "law_parliamentary_republic" not in self.laws[tag]:
                continue
            with self.subTest(tag):
                president = ruler["note"].startswith("President")
                self.assertEqual("PRESIDENT" if president else "CHANCELLOR" if tag in ("GER", "AUS") else "PRIME_MINISTER", self.title(tag))
        self.assertEqual({"TE_FIRST_SECRETARY"}, {self.title("CUB")})
        self.assertEqual({"GENERAL_SECRETARY"}, {self.title(tag) for tag in ("CHI", "VNM", "LAO", "NKO")})
        self.assertEqual({"PRESIDENT"}, {self.title(tag) for tag in ("SYR", "SDS", "MAD", "ERI")})
        self.assertEqual("TE_MODERN_START_LEADER", self.title("HOU"))

    def test_every_type_is_somebodys(self):
        used = {self.government(tag) for tag in self.rulers}
        self.assertEqual(set(), (set(self.first) | set(self.replaced)) - used)

    def test_the_replaced_types_are_vanillas_but_for_the_title(self):
        for name, (_, body) in self.replaced.items():
            theirs = dict(self.vanilla[name][1])
            for key in ("male_ruler", "female_ruler"):
                self.assertEqual('"RULER_TITLE_CHANCELLOR"', theirs.pop(key)[1])
                self.assertEqual('"RULER_TITLE_PRIME_MINISTER"', body.pop(key)[1])
            self.assertEqual(theirs, body, name)

    def test_every_name_is_there(self):
        keys = {k for path in (*(MOD / "localization/english").glob("*.yml"), *(REPO / "localization/english").glob("*.yml"))
                for k in re.findall(r"^ (\S+?):", path.read_text(encoding="utf-8-sig"), re.M)}
        vanilla = json.loads((REPO / "vanilla_parsed/localization_english.json").read_text(encoding="utf-8"))
        keys |= set(vanilla) | {k for part in vanilla.values() if isinstance(part, dict) for k in part}
        for name, (_, body) in self.first.items():
            wanted = {name, f"{name}_desc"} | {v[1].strip('"') for k, v in body.items() if re.fullmatch(r"(fe)?male_(ruler|heir)", k)}
            self.assertEqual(set(), wanted - keys, name)


if __name__ == "__main__":
    unittest.main()
