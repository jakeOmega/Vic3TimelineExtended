"""Compulsory Secondary Education and the schooling amendments (issue #629): the law's Schools levels all count, someone
asks for it, and work starts later; each amendment is offered when, and only when, its law can take it."""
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


class SchoolingAmendmentTests(unittest.TestCase):
    """The three amendments to the schools laws, each offered once when it fits (te_schooling_events.1-.3)."""
    SHORT = {"tuition_free": ("amendment_tuition_free_higher_education", 1),
             "guaranteed_places": ("amendment_guaranteed_places", 2),
             "adult_education": ("amendment_adult_education", 3)}
    amendments = text("common/amendments/te_schooling_amendments.txt")
    triggers = text("common/scripted_triggers/te_schooling_triggers.txt")
    effects = text("common/scripted_effects/te_schooling_effects.txt")
    events = text("events/te_schooling_events.txt")
    on_actions = text("common/on_actions/te_schooling_on_actions.txt")

    def test_an_offer_asks_for_all_that_the_amendment_asks_for(self):
        """add_amendment does nothing, without a word, on a law or a country the amendment doesn't take."""
        for short, (name, _) in self.SHORT.items():
            with self.subTest(amendment=name):
                mine, ok = body(self.amendments, name), body(self.triggers, f"te_edu_ok_{short}")
                hosts = re.findall(r"law_\w+", re.search(r"allowed_laws = \{(.*?)\}", mine, re.S).group(1))
                self.assertEqual(re.findall(r"has_law = law_type:(\w+)", ok), hosts)
                possible = re.search(r"\tpossible = \{\n(.*?)\n\t\}", mine, re.S).group(1)
                for line in possible.splitlines():
                    self.assertIn(line.strip(), ok)
                self.assertIn(f"NOT = {{ has_amendment = amendment_type:{name} }}", ok)

    def test_each_is_sent_by_its_offer_and_asked_for_again(self):
        offer = body(self.effects, "te_edu_offer")
        for short, (name, n) in self.SHORT.items():
            with self.subTest(amendment=name):
                self.assertRegex(offer, rf"te_edu_offered_{short} \}}\s+te_edu_ok_{short} = yes\s+\}}\s+"
                                        rf"trigger_event = \{{ id = te_schooling_events\.{n} ")
                event = body(self.events, rf"te_schooling_events\.{n}")
                self.assertIn(f"type = {name}\n", event)
                self.assertIn(f"te_edu_open_offer = {{ X = {short} ", event)
                again = body(self.on_actions, f"te_edu_again_{short}")
                self.assertIn(f"has_variable = te_edu_offered_{short}", again)
                self.assertIn(f"25 = te_schooling_events.{n}\n", again)
                self.assertIn(f"remove_variable = te_edu_offered_{short}", self.effects)

    def test_the_schools_law_lists_name_the_whole_group(self):
        laws = {name for name, entry in json.loads(text("vanilla_parsed/common/laws.json")).items()
                if '"lawgroup_education_system"]' in json.dumps(entry)}
        for path in (ROOT / "common/laws").glob("*.txt"):
            source = path.read_text(encoding="utf-8-sig")
            laws |= {n for n in re.findall(r"^(law_\w+) = \{", source, re.M)
                     if "group = lawgroup_education_system" in body(source, n)}
        self.assertEqual(len(laws), 5, laws)
        for name in ("te_edu_enacting_schools_law", "te_edu_is_schools_law"):
            self.assertEqual(set(re.findall(r"law_type:(\w+)", body(self.triggers, name))), laws, name)

    def test_guaranteed_places_goes_when_what_it_stands_on_goes(self):
        self.assertIn(f"has_law = law_type:{LAW}", body(self.triggers, "te_edu_places_fit"))
        upkeep = body(self.effects, "te_edu_amendment_upkeep")
        self.assertIn("NOT = { te_edu_places_fit = yes }", upkeep)
        self.assertIn("remove_amendment = yes", upkeep)
        self.assertIn("te_edu_amendment_upkeep = yes", body(self.on_actions, "te_edu_country_pulse"))

    def test_the_texts_figures_are_the_scripts(self):
        adult = float(re.search(r"state_adult_training_add = ([\d.]+)", self.amendments).group(1))
        base = float(re.search(r"^te_demog_k_sk_adult = ([\d.]+)",
                               text("common/script_values/te_demog_skills_values.txt"), re.M).group(1))
        self.assertEqual(adult, base, "te_demog_how_skills says the amendment doubles what adults add")
        self.assertIn(f"make up another #v {adult * 100:g}%#!", text("localization/english/te_concepts_l_english.yml"))
        self.assertIn(f"The usual share is {base * 100:g}%", text("localization/english/te_modifiers_l_english.yml"))


if __name__ == "__main__":
    unittest.main()
