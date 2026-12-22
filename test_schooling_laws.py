"""Compulsory Secondary Education (issue #629): its Schools levels all count, someone asks for it, and work starts later."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAW = "law_compulsory_secondary_education"
FIELD = "country_institution_schools_max_investment_add"
CAP = 9   # the define MAX_INSTITUTION_INVESTMENT, as the mod sets it
STANCES = ("strongly_disapprove", "disapprove", "neutral", "approve", "strongly_approve")


def text(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def body(source, name):
    return re.search(rf"^(?:\w+:)?{name} = \{{\n(.*?)^\}}", source, re.M | re.S).group(1)


def vanilla_sum(kind, only=None):
    """The base game's Schools levels on one kind of entity, by name."""
    data = json.loads(text(f"vanilla_parsed/common/{kind}.json"))
    out = {}
    for name, entry in data.items():
        found = re.findall(rf'"{FIELD}": \["=", "(\d+)"\]', json.dumps(entry))
        if found and (only is None or name in only):
            out[name] = sum(map(int, found))
    return out


def mod_sum(folder):
    out = {}
    for path in sorted((ROOT / folder).glob("*.txt")):
        name = None
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            top = re.match(r"(\w+:)?(\w+) = \{", line)
            if top:
                name = top.group(2)
            m = re.match(rf"\s+{FIELD} = (\d+)", line)
            if m:
                out[name] = out.get(name, 0) + int(m.group(1))
    return out


class SchoolingLawTests(unittest.TestCase):
    law = body(text("common/laws/te_childrens_rights_laws.txt"), LAW)

    def test_every_schools_level_the_law_adds_can_be_reached(self):
        """Every technology's level and the law's, at most the cap, so the last level does something; and all of it is
        needed, so no technology's level is idle under the law either."""
        techs = sum({**vanilla_sum("technologies"), **mod_sum("common/technology/technologies")}.values())
        mine = int(re.search(rf"{FIELD} = (\d+)", self.law).group(1))
        self.assertEqual(mine, 3)
        self.assertGreater(mine, vanilla_sum("laws")["law_compulsory_primary_school"])
        self.assertEqual(techs + mine, CAP)
        defines = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "common/defines").glob("*.txt"))
        self.assertRegex(defines, rf"MAX_INSTITUTION_INVESTMENT = {CAP}\b")

    def test_public_works_programs_unlocks_it_and_gave_up_its_level(self):
        self.assertRegex(self.law, r"unlocking_technologies = \{\s*public_works_programs\s*\}")
        self.assertNotIn("public_works_programs", mod_sum("common/technology/technologies"))

    def test_someone_prefers_it_to_primary_school(self):
        """A law its backers rate level with the one before it is never asked for."""
        source = text("common/ideologies/modified.txt")
        ahead = set()
        for name in re.findall(r"^(?:\w+:)?(ideology_\w+) = \{", source, re.M):
            stances = body(source, name)
            mine = re.search(rf"\b{LAW} = (\w+)", stances)
            primary = re.search(r"\blaw_compulsory_primary_school = (\w+)", stances)
            if mine and primary and STANCES.index(mine.group(1)) > STANCES.index(primary.group(1)):
                ahead.add(name)
        self.assertLessEqual({"ideology_reformer", "ideology_humanitarian", "ideology_modernizer",
                              "ideology_labor_movement"}, ahead)

    def test_every_ideology_with_a_view_on_childrens_rights_names_it(self):
        for rel in ("common/ideologies/modified.txt", "common/ideologies/extra_ideologies.txt"):
            for block in re.findall(r"lawgroup_childrens_rights = \{(.*?)\}", text(rel), re.S):
                self.assertIn(LAW, block, rel)
        views = {name for name, entry in json.loads(text("vanilla_parsed/common/ideologies.json")).items()
                 if "lawgroup_childrens_rights" in json.dumps(entry)}
        source = text("common/ideologies/modified.txt")
        for name in views:
            self.assertIn(LAW, body(source, name), name)

    def test_the_tooltip_restates_the_schools_lines(self):
        """The law's page shows the institution's own lines, so an enactment tooltip gives the law's."""
        lines = dict(re.findall(r"^\t\t(\w+) = ([\d.]+)", re.search(
            r"institution_modifier = \{(.*?)\n\t\}", self.law, re.S).group(1), re.M))
        loc = re.search(r"LAW_COMPULSORY_SECONDARY_EDUCATION_INSTITUTION_MODIFIER_TT:0 (.*)",
                        text("localization/english/te_miscellaneous_l_english.yml")).group(1)
        self.assertEqual(re.findall(r"#g \+(\d+)%#! \$(\w+)\$", loc),
                         [(f"{float(v) * 100:.0f}", k) for k, v in lines.items()])


if __name__ == "__main__":
    unittest.main()
