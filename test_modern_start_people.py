"""companions/modern_start_2026: the people of January 1, 2026, their cultures, faiths and ages."""
import re
import unittest

import conftest  # noqa: F401  (stands in for the game's paths)
import test_modern_start_2026 as shared

MOD = shared.MOD


def load_tools():
    names = shared.TOOLS
    shared.TOOLS = ("build_map", "build_nations", "build_people", "build_population", "build_economy", "build_ages")
    try:
        return shared.load_tools()
    finally:
        shared.TOOLS = names


class PeopleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tools = load_tools()
        cls.people = cls.tools["build_population"]
        cls.ages = cls.tools["build_ages"]

    def test_the_tables_have_no_problems(self):
        self.assertEqual([], self.people.problems())
        self.assertEqual([], self.ages.problems())

    def test_african_americans_open_with_a_penalty_and_not_as_primary(self):
        script = (MOD / "common/scripted_effects/te_modern_start_people.txt").read_text(encoding="utf-8-sig")
        usa = re.search(r"c:USA \?= \{\n(.*?)\n\t\}", script, re.S).group(1)
        self.assertEqual(["cm_american"], re.findall(r"CULTURE = (\w+)", usa))
        self.assertIn("c:USA ?= { te_modern_start_people_communities = { GROUP = heritage_group_african } }",
                      script.split("te_modern_start_people_opening = {")[1].split("\n}")[0])

    def test_the_files_are_up_to_date(self):
        for path, text in self.people.outputs().items():
            self.assertTrue(path.read_text(encoding="utf-8") == text, f"{path.name}: run build_population.py")
        for path, text in self.ages.outputs().items():
            self.assertTrue(path.read_text(encoding="utf-8-sig") == text, f"{path.name}: run build_ages.py")

    def test_countries_have_the_people_they_should(self):
        have = {}
        for (_, tag), n in self.people.people().items():
            have[tag] = have.get(tag, 0) + n / 1e6
        for tag, low, high in (("BHT", 1460, 1480), ("CHI", 1405, 1435), ("USA", 345, 356), ("NIG", 235, 245), ("JAP", 121, 124),
                               ("GER", 83, 85), ("UKR", 29, 30), ("RUS", 146, 151), ("TWN", 22.5, 23.5), ("NRU", 0.01, 0.014)):
            self.assertTrue(low < have[tag] < high, f"{tag} has {have[tag]:.2f} million")
        self.assertTrue(8230 < sum(have.values()) < 8280, sum(have.values()))

    def test_no_people_where_hardly_anyone_lives(self):
        """The first draft had 5.1 million Australians on Christmas Island and 640,000 Britons in the Chagos."""
        for place, most in ((("EAST_JAVA", "AST"), 5_000), (("CEYLON", "GBR"), 5_000), (("EASTERN_NEW_GUINEA", "AST"), 10_000),
                            (("TAHITI", "CHL"), 20_000), (("UZBEKIA", "KAZ"), 20_000), (("KOLA", "FIN"), 20_000)):
            self.assertTrue(0 < self.people.people()[place] < most, (place, self.people.people()[place]))

    def test_every_place_has_whole_mixes(self):
        self.assertEqual(set(self.people.people()), set(self.people.mixes()))
        for place, mix in self.people.mixes().items():
            self.assertAlmostEqual(1, sum(mix.values()), places=6, msg=place)
            self.assertFalse({c for c, _ in mix} & set(self.tools["build_map"].merged_cultures()), place)

    def test_a_people_with_faiths_of_its_own_keeps_them(self):
        mix = self.people.fit({"german": 90, "turkish": 10}, {"catholic": 50, "sunni": 9, "atheist": 41},
                              {"turkish": {"sunni": 90, "atheist": 10}})
        self.assertAlmostEqual(0.09, mix["turkish", "sunni"])
        self.assertAlmostEqual(0.01, mix["turkish", "atheist"])
        self.assertAlmostEqual(0.50, mix["german", "catholic"])
        self.assertNotIn(("german", "sunni"), {k for k, n in mix.items() if n > 1e-9})

    def test_a_countrys_largest_people_is_primary(self):
        """For the countries this mod defines: vanilla's definitions are not in the repository."""
        merged = self.tools["build_map"].merged_cultures()
        listed = {}
        for path in sorted((MOD / "common" / "country_definitions").glob("*.txt")):
            for tag, names in re.findall(r"^(?:REPLACE:)?([A-Z]{3}) = \{.*?cultures = \{ ([^}]*)\}",
                                         path.read_text(encoding="utf-8-sig"), re.M | re.S):
                listed[tag] = {merged.get(c, c) for c in names.split()}
        self.assertGreater(len(listed), 60)
        size = {tag: {} for tag in listed}
        for (state, tag), mix in self.people.mixes().items():
            for (culture, _), share in mix.items():
                if tag in size:
                    size[tag][culture] = size[tag].get(culture, 0) + share * self.people.people()[state, tag]
        for tag, cultures in size.items():
            if cultures and tag not in self.people.IMMIGRANT_STATES:
                self.assertIn(max(cultures, key=cultures.get), listed[tag], tag)
                self.assertEqual(set(), {c for c in listed[tag] if not cultures.get(c)}, f"{tag} lists a people that has nobody there")

    def test_the_check_on_primary_cultures_covers_every_country(self):
        wanted = self.people.primary_cultures()
        self.assertEqual(set(), {tag for _, tag in self.people.mixes()} - set(wanted) - self.people.IMMIGRANT_STATES)
        self.assertEqual({"sephardic"}, wanted["ISR"])
        self.assertEqual({"chilean"}, wanted["CHL"])
        self.assertIn("quechua", wanted["BOL"])

    def test_ages_are_those_of_2026(self):
        def share(code, ages):
            women, men = self.ages.un()[code]
            alive = [w + m for w, m in zip(women, men, strict=True)][self.ages.BORN_SINCE:]
            return sum(alive[a] for a in ages) / sum(alive)
        self.assertTrue(0.28 < share("JPN", range(65, 96)) < 0.32)
        self.assertTrue(0.44 < share("NER", range(15)) < 0.50)
        self.assertEqual(("UKR",), self.ages.countries_of("RUS", "CRIMEA"))


if __name__ == "__main__":
    unittest.main()
