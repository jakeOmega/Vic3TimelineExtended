"""companions/modern_start_2026: the landmarks standing in 2026 fit their tables, the map and the main mod."""
import importlib
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"


def load_tool():
    """build_landmarks and the tools it imports, leaving none of them behind: the 1946 start has tools of the same names."""
    before, path = dict(sys.modules), list(sys.path)
    folders = [str(p) for p in (REPO / "companions").glob("*/tools")]
    for name, module in before.items():
        if str(getattr(module, "__file__", None) or "").startswith(tuple(folders)):
            del sys.modules[name]
    sys.path.insert(0, str(MOD / "tools"))
    try:
        return importlib.import_module("build_landmarks")
    finally:
        for name, module in list(sys.modules.items()):
            if str(getattr(module, "__file__", None) or "").startswith(tuple(folders)):
                del sys.modules[name]
        sys.modules.update(before)
        sys.path[:] = path


tool = load_tool()


def read(path):
    return re.sub(r"#.*", "", (MOD / path).read_text(encoding="utf-8-sig"))


class ModernStartLandmarksTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.history = read("common/history/buildings/te_modern_start_landmarks.txt")
        cls.table = read("common/scripted_effects/te_modern_start_landmarks_table.txt")
        cls.effects = read("common/scripted_effects/te_modern_start_landmarks.txt")

    def test_tables_have_no_problems_and_files_match(self):
        self.assertEqual([], tool.problems())
        for path, text in tool.outputs().items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), path.name)

    def test_everyone_with_a_monument_or_trophy_opens_with_grand_monuments(self):
        """The main mod's first days read the mark (docs/systems/mod_systems/first_days.md), which history has to set."""
        owners = {tag for tag in re.findall(r"(?:ORIGIN_|SITE_|\b)TAG = (\w+)", self.table)}
        marked = re.findall(r"c:(\w+) \?= \{ set_variable = gm_opens_with_monuments \}", self.table)
        self.assertEqual(sorted(owners), marked)
        self.assertIn("te_modern_start_mark_monument_owners = yes", read("common/history/extra_history.txt"))
        entry = (REPO / "common" / "journal_entries" / "je_grand_monuments.txt").read_text(encoding="utf-8-sig")
        self.assertIn("has_variable = gm_opens_with_monuments", entry)

    def test_the_landmarks_jake_named_stand(self):
        for state, name in (("NEW_YORK", "wonder_empire_state_building"), ("CALIFORNIA", "wonder_golden_gate_bridge"),
                            ("NEVADA", "wonder_hoover_dam"), ("FLORIDA", "wonder_kennedy_space_center"), ("WASHINGTON", "wonder_ligo"),
                            ("WEST_SWITZERLAND", "wonder_large_hadron_collider"), ("NEW_YORK", "statue_of_liberty"),
                            ("NORTHERN_NORWAY", "wonder_svalbard_seed_vault"), ("VIRGINIA", "wonder_pentagon"),
                            ("NEW_YORK", "wonder_world_trade_center")):
            self.assertRegex(self.history, rf's:STATE_{state} = {{\s+region_state:\w+ = {{\s+create_building = {{\s+building = "building_{name}"')

    def test_a_missing_or_doubled_landmark_is_reported(self):
        rows = {name: tool.table(name) for name in ("buildings", "not_standing", "monuments", "trophies")}
        tower = next(row for row in rows["buildings"] if row["building"] == "eiffel_tower")
        for changed, said in (([r for r in rows["buildings"] if r is not tower], "say whether it stands"),
                              ([*rows["buildings"], tower], "one in the world"),
                              ([*(r for r in rows["buildings"] if r is not tower), tower | {"tag": "GER"}], "GER holds nothing")):
            with mock.patch.object(tool, "table", lambda name, changed=changed: changed if name == "buildings" else rows[name]):
                self.assertTrue(any("eiffel_tower" in line and said in line for line in tool.building_problems()), said)

    def test_owners_without_the_technology_get_the_building_without_it(self):
        """The game created none of these three in test game 30: "must have invented Advanced Structural Engineering"."""
        lacking = tool.out_of_reach()
        self.assertEqual({"building_wonder_statue_of_unity": {"BHT"}, "building_wonder_golden_bridge": {"VNM"},
                          "building_wonder_continental_union_hq": {"ETH"}}, lacking)
        ours = read("common/buildings/zz_te_modern_start_landmarks.txt")
        self.assertEqual(set(lacking), set(re.findall(r"^REPLACE:(\w+) = {", ours, re.M)))
        self.assertNotIn("unlocking_technologies", ours)
        self.assertIn("OR = { has_technology_researched = globalization c:ETH ?= this }", ours)
        self.assertEqual(ours.count("{"), ours.count("}"))

    def test_a_vanilla_building_out_of_reach_is_reported(self):
        with mock.patch.object(tool, "building_techs", lambda name: frozenset({"no_such_technology"} if "eiffel" in name else ())):
            self.assertTrue(any("eiffel_tower" in line and "without its technology" in line for line in tool.building_problems()))

    def test_expansion_buildings_ask_for_the_expansion(self):
        asked = re.findall(r'has_dlc_feature = (\w+) }\s+create_building = {\s+building = "building_(\w+)"', self.history)
        self.assertEqual({(r["dlc"], r["building"]) for r in tool.table("buildings") if r["dlc"]}, set(asked))

    def test_heritage_is_marked_before_the_monument(self):
        kept = re.findall(r"te_modern_start_landmark_heritage = { STATE = (\w+) TAG = (\w+) }\n"
                          r"\tgm_seed_landmark = { KEY = (\w+) STATE = \1 TAG = \2 ", self.table)
        self.assertEqual(self.table.count("te_modern_start_landmark_heritage"), len(kept))
        self.assertIn("temple_of_heaven", {key for _, _, key in kept})

    def test_the_checks_count_fits_the_trophies(self):
        count = int(re.search(r"count >= (\d+)", read("common/scripted_triggers/te_modern_start_landmarks_triggers.txt"))[1])
        self.assertLess(count, len(tool.table("trophies")))
        self.assertIn(f"{len(tool.table('trophies'))} were placed abroad and fewer than {count}", self.effects)

    def test_the_main_mods_own_seeding_is_marked_as_done(self):
        history = read("common/history/extra_history.txt")
        for mark in ("gm_landmarks_seeded", "gm_landmarks_seeded_2", "sagrada_familia_stage_complete_1_var"):
            self.assertRegex(history, rf"set_variable = {mark}\b|set_global_variable = {mark}\b")

    def test_no_landmark_speaks_of_1836_as_the_present(self):
        """The main mod's text stays for 1836. Where it changes, the start's copy has to be looked at again."""
        ours = read("localization/english/replace/te_modern_start_landmarks_l_english.yml")
        theirs = (REPO / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        for key, said in {"mont_saint_michel": "it has been a prison", "old_city_of_sanaa": "highlands: the seat", "palais_des_papes": "it has served",
                          "palmyra": "Villagers live", "red_fort": "still holds court", "stelae_of_aksum": "go to be crowned",
                          "temple_of_heaven": "sacrifices", "tipus_tiger": "It growls"}.items():
            texts = [re.search(rf'^ gm_landmark_{key}_desc:\d* "(.*)"$', text, re.M)[1] for text in (ours, theirs)]
            self.assertNotIn(said, texts[0])
            self.assertIn(said, texts[1])


if __name__ == "__main__":
    unittest.main()
