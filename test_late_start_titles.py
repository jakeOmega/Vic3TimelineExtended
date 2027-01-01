"""companions/late_start_1946: each ruler of January 1, 1946 has the title of their office (common/government_types)."""
import json
import re
import unittest

import conftest  # noqa: F401  (stands in for the game's paths)
import test_late_start_1946 as shared
from test_modern_start_titles import NO_VOTE, conditions, parse

MOD, REPO = shared.MOD, shared.REPO
SUBJECTS = {"EOT", "RHS", "CAN", "AST", "NZL", "SAF", "CEY", "BUR", "INC"}


class TitlesTest(unittest.TestCase):
    history = False     # True while laws are set and a country has no ruler and no overlord yet

    @classmethod
    def setUpClass(cls):
        people = shared.load_tool("build_people")
        cls.people = people
        cls.laws = {tag: set(laws) for tag, (_, _, laws) in people.nations().items()}
        cls.parents = {law: body.get("parent", ("", ""))[1] for law, body in people.entries("Laws", "laws").items()}
        cls.rows = [r for g in people.GROUPS for r in people.build_nations.read_rows("leaders", g)]
        cls.rulers = {r["tag"]: r for r in cls.rows if "ruler" in r["roles"].split(";")}
        folder = MOD / "common/government_types"
        cls.first = parse(folder / "00_te_late_start_government_types.txt")
        cls.replaced = parse(folder / "zz_te_late_start_government_types.txt", "REPLACE:")
        cls.triggers = parse(MOD / "common/scripted_triggers/te_late_start_titles.txt")
        cls.vanilla = json.loads((REPO / "vanilla_parsed/common/government_types.json").read_text(encoding="utf-8"))

    def holds(self, tag: str, key: str, value) -> bool:
        """One condition on January 1, 1946. An unknown one fails the test."""
        laws = self.laws[tag]
        if key == "is_subject" and self.history:
            return value == "no"
        if key in self.triggers:
            return all(self.holds(tag, k, v) for k, v in conditions(self.triggers[key][1])) == (value == "yes")
        if key == "OR":
            return any(self.holds(tag, k, v) for k, v in conditions(value))
        if key == "AND":
            return all(self.holds(tag, k, v) for k, v in conditions(value))
        if key == "NOT":
            return not all(self.holds(tag, k, v) for k, v in conditions(value))
        if key == "NOR":
            return not any(self.holds(tag, k, v) for k, v in conditions(value))
        if key.startswith("c:"):
            return key[2:] == tag
        if key == "has_law":
            return value.removeprefix("law_type:") in laws
        if key == "country_has_monarchy_law":
            return bool(laws & {"law_monarchy", "law_social_monarchy"}) == (value == "yes")
        if key == "has_law_or_variant":
            law = value.removeprefix("law_type:")
            return any(law in (mine, str(self.parents.get(mine)).removeprefix("law_type:")) for mine in laws)
        if key == "ruler":
            return not self.history and all(self.holds(tag, k, v) for k, v in conditions(value))
        if key == "has_template":
            return value == self.template(self.rulers[tag])
        known = {"country_has_voting_franchise": "no" if laws & NO_VOTE or "law_single_party_state" in laws else "yes",
                 "has_gov_regency": "no", "is_domain_alliance_gov": "no", "is_subject": "yes" if tag in SUBJECTS else "no"}
        if key in known:
            return known[key] == value
        if key in ("has_variable", "is_subject_type", "has_journal_entry", "var:former_overlord"):
            return False
        if key == "game_date":
            return True
        raise AssertionError(f"teach this test the condition {key}")

    def template(self, row) -> str:
        return f"te_late_start_{row['tag']}_{self.people.key(row['first'] + ' ' + row['last'])}"

    def government(self, tag: str) -> str | None:
        for types in (self.first, self.replaced):
            for name, (_, body) in types.items():
                if all(self.holds(tag, k, v) for k, v in conditions(body["possible"][1])):
                    return name
        return None

    def title(self, tag: str) -> str | None:
        name = self.government(tag)
        return name and {**self.first, **self.replaced}[name][1]["male_ruler"][1].strip('"').removeprefix("RULER_TITLE_")

    def test_the_titles_of_january_1946(self):
        wanted = {
            "GOVERNOR_GENERAL": "CAN AST NZL SAF",
            "GOVERNOR": "RHS BUR CEY",
            "TE_LATE_START_HIGH_COMMISSIONER": "INC",
            "TE_LATE_START_ADMINISTRATOR": "TAN",
            "TE_LATE_START_LIEUTENANT": "ITA",
            "REGENT": "BEL GRE",
            "KING": "ARA EGY NEP TNG",
            "EMIR": "EOT",
            "SHEIKH": "KUW QTR",
            "PRIME_MINISTER": "HUN FRA ICL IRE LAO POR",
            "PRESIDENT": "CZH FIN HAI IDN LEB POL SWI SYR VNM",
            "CHANCELLOR": "AUS",
            "GENERAL": "GSV NKO SKO",
        }
        self.maxDiff = None
        have: dict[str, set] = {}
        for tag in self.rulers:
            if self.title(tag):
                have.setdefault(self.title(tag), set()).add(tag)
        self.assertEqual({title: set(tags.split()) for title, tags in wanted.items()}, have)

    def test_the_type_picked_in_history_gives_way_or_is_the_right_one(self):
        """The game keeps a country's type while it still fits, and picks the first before the country has a ruler."""
        types = {**self.first, **self.replaced}
        for tag in self.rulers:
            wanted = self.government(tag)
            self.history = True
            picked = self.government(tag)
            self.history = False
            if picked != wanted:
                with self.subTest(tag):
                    self.assertIsNotNone(picked, f"one of vanilla's types holds the place of {wanted}")
                    self.assertFalse(all(self.holds(tag, k, v) for k, v in conditions(types[picked][1]["possible"][1])), picked)

    def test_a_stand_in_is_named_wherever_a_type_asks_for_one(self):
        named = {t for t, title in ((t, self.title(t)) for t in self.rulers) if title in ("REGENT", "GENERAL", "TE_LATE_START_LIEUTENANT")}
        effect = (MOD / "common/scripted_effects/te_late_start_titles.txt").read_text(encoding="utf-8-sig")
        leaves = effect.split("te_late_start_stand_ins_leave = {")[1].split("\n}")[0]
        self.assertEqual(named, set(re.findall(r"c:(\w+)", leaves)))
        self.assertEqual({self.template(self.rulers[t]) for t in named},
                         {v for _, v in conditions(dict(conditions(dict(conditions(self.triggers["te_late_start_has_stand_in"][1]))["ruler"]))["OR"])})
        for tag in named:
            self.assertIn(f"c:{tag} ?= {{ has_government_type = {self.government(tag)} }}", effect)

    def test_every_country_and_person_named_is_there(self):
        """A misspelled tag or template is no error in the game: the type just never applies."""
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (
            MOD / "common/scripted_triggers/te_late_start_titles.txt", MOD / "common/government_types/00_te_late_start_government_types.txt"))
        templates = {self.template(r) for r in self.rows}
        self.assertEqual(set(), set(re.findall(r"has_template = (\w+)", text)) - templates)
        vanilla = json.loads((REPO / "vanilla_parsed/localization_english.json").read_text(encoding="utf-8"))
        tags = set(vanilla) | {k for part in vanilla.values() if isinstance(part, dict) for k in part}      # each tag's name
        for folder in (MOD, REPO):
            for path in (folder / "common/country_definitions").glob("*.txt"):
                tags |= set(re.findall(r"^(?:\w+:)?([A-Z]{3}) = \{", path.read_text(encoding="utf-8-sig"), re.M))
        self.assertEqual(set(), set(re.findall(r"c:(\w+)", text)) - tags)

    def test_names_leave_the_title_out(self):
        self.assertEqual([], self.people.royal_name_problems())
        loc = (MOD / "localization/english/te_late_start_people_l_english.yml").read_text(encoding="utf-8-sig")
        text = dict(re.findall(r'^ (\S+?):\d* "(.*)"$', loc, re.M))
        templates = {}
        for path in (MOD / "common/character_templates").glob("te_late_start_*.txt"):
            templates.update(parse(path))
        for row in self.rows:
            if not {"ruler", "heir"} & set(row["roles"].split(";")) or row["tag"] in ("AST", "LAO"):
                continue
            body = templates[self.template(row)][1]
            first = text.get(body["first_name"][1]) if "first_name" in body else ""
            with self.subTest(row["tag"]):
                self.assertFalse(str(first).startswith(tuple(t + " " for t in self.people.TITLES)) or first in self.people.TITLES, first)

    def test_appointed_rulers_have_no_children_in_line(self):
        effect = (MOD / "common/scripted_effects/te_late_start_titles.txt").read_text(encoding="utf-8-sig")
        handled = set(re.findall(r"has_government_type = (\w+)", effect.split("te_late_start_check_titles = {")[0]))
        appointed = {n for n, (_, body) in self.first.items() if body["transfer_of_power"][1] == "hereditary"
                     and re.search("GOVERNOR|PRIME_MINISTER", body["male_ruler"][1])}
        self.assertEqual(appointed, handled)
        self.assertEqual(set(), set(re.findall(r"has_government_type = (\w+)", effect)) - set(self.first) - set(self.replaced))

    def test_the_new_countries_in_palestine_are_republics(self):
        for name, file in (("te_late_start_partition_palestine", "te_late_start_settlements"),
                           ("te_late_start_one_palestine", "te_late_start_settlements"), ("te_meaf46_one_palestine", "te_meaf46_effects")):
            text = (MOD / f"common/scripted_effects/{file}.txt").read_text(encoding="utf-8-sig")
            body = text.split(f"\n{name} = {{")[1].split("\n}")[0]
            self.assertIn("te_enact_law_checked = { LAW = law_type:law_parliamentary_republic AS = te_enact_law }", body, name)

    def test_the_replaced_types_are_vanillas_but_for_the_title(self):
        for name, (_, body) in self.replaced.items():
            theirs, body = dict(self.vanilla[name][1]), dict(body)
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
