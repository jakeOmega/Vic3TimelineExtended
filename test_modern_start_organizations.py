"""companions/modern_start_2026: NATO, the CSTO, ASEAN and the African Union follow the main mod's recipe and names."""
import csv
import itertools
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"


def read(path):
    return path.read_text(encoding="utf-8-sig")


def block(text, name):
    """The body of a top-level `name = { }`."""
    return re.search(rf"^{name} = {{$(.*?)^}}", text, re.M | re.S)[1]


class ModernStartOrganizationsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (MOD / "data/systems/organizations.csv").open(encoding="utf-8", newline="") as f:
            cls.rows = {row["name"]: row for row in csv.DictReader(f)}
        cls.table = read(MOD / "common/scripted_effects/te_modern_start_organizations_table.txt")
        cls.effects = read(MOD / "common/scripted_effects/te_modern_start_organizations.txt")
        cls.main = read(REPO / "common/scripted_effects/te_io_effects.txt")

    def test_members_are_counted(self):
        seats = {name: 1 + len(row["members"].split()) for name, row in self.rows.items()}
        self.assertEqual({"nato": 32, "csto": 5, "asean": 11, "african_union": 48}, seats)
        self.assertEqual(7, len(self.rows["african_union"]["may_join"].split()))

    def test_every_ally_with_a_treaty_sits_in_nato(self):
        treaties = read(MOD / "common/history/treaties/te_modern_start_treaties.txt")
        allies = set(re.findall(r"name = te_modern_start_treaty_nato\s+first_country = c:USA\s+second_country = c:(\w+)", treaties))
        self.assertEqual(allies, set(self.rows["nato"]["members"].split()))

    def test_the_system_is_on_and_founded_as_the_campaign_opens(self):
        trigger = block(read(MOD / "common/scripted_triggers/te_start_date_triggers.txt"), "te_start_runs_organizations")
        self.assertIn("always = yes", trigger)
        opening = block(read(MOD / "common/scripted_effects/te_modern_start_systems.txt"), "te_modern_start_systems_opening")
        self.assertIn("te_modern_start_organizations_opening = yes", opening)

    def test_recipe_uses_what_the_main_mod_has(self):
        script = self.table + self.effects
        for name in ("te_io_store_make", "te_io_draft", "te_io_join", "te_io_activate"):
            self.assertRegex(self.main, rf"(?m)^{name} = {{", name)
            self.assertIn(f"{name} = yes", script)
        header = self.main[:self.main.index("te_io_store_make = {")]
        for name in ("te_io_pk", "te_io_pb", "te_io_nm", "te_io_sp", "te_io_hy", "te_io_d", "te_io_y0", "te_io_l", "te_io_fm"):
            self.assertRegex(header, rf"\b{name}\b", name)
            self.assertRegex(script, rf"\b{name}\b", name)
        for text in re.split(r"(?m)^\t# ", block(self.table, "te_modern_start_found_organizations"))[1:]:
            order = [text.index(step) for step in ("te_io_draft", "te_io_hy", "te_modern_start_take_seat", "te_io_activate")]
            self.assertEqual(sorted(order), order)

    def test_names_are_the_main_mods(self):
        names = read(REPO / "common/customizable_localization/te_io_custom_loc.txt")
        for row in self.rows.values():
            self.assertIn(f"localization_key = te_io_nm_{row['code']}", names)

    def test_checks_read_the_main_mods_modifiers_and_triggers(self):
        modifiers = read(REPO / "common/static_modifiers/te_io_modifiers.txt")
        for name in set(re.findall(r"has_modifier = (\w+)", self.effects)):
            self.assertRegex(modifiers, rf"(?m)^{name} = {{", name)
        war = read(MOD / "common/on_actions/zz_te_modern_start_organizations_on_actions.txt")
        triggers = read(REPO / "common/scripted_triggers/te_io_triggers.txt")
        for name in ("te_io_on", "te_io_play_no_attack", "te_io_defends_with"):
            self.assertIn(name, war)
            self.assertRegex(triggers, rf"(?m)^{name} = {{", name)
        event = re.search(r"trigger_event = { id = (\w+)\.1 ", war)[1]
        self.assertIn(f"namespace = {event}\n", read(MOD / "events/te_modern_start_organizations_events.txt"))

    def test_an_ally_by_treaty_is_asked_too(self):
        name = "00_a_te_modern_start_organizations_triggers.txt"
        self.assertLess(name, "te_io_triggers.txt")
        main = block(read(REPO / "common/scripted_triggers/te_io_triggers.txt"), "te_io_callable")
        for tie in ("alliance", "defensive_pact"):
            test = f"\tNOT = {{ has_treaty_{tie}_with = {{ TARGET = scope:te_io_target }} }}\n"
            self.assertEqual(1, main.count(test))
            main = main.replace(test, "")
        self.assertEqual(main, block(read(MOD / "common/scripted_triggers" / name), "te_io_callable"))

    def test_nato_is_readier_than_the_main_mod_makes_it(self):
        name = "zz_te_modern_start_organizations_values.txt"
        self.assertGreater(name, "te_io_values.txt")
        copy = block(read(MOD / "common/script_values" / name), "te_io_call_chance")
        added = re.compile(r"\t# Added: .*\n\tif = {\n.*te_modern_start_readiness } }\n.*te_modern_start_readiness\n\t}\n")
        self.assertEqual(1, len(added.findall(copy)))
        self.assertEqual(block(read(REPO / "common/script_values/te_io_values.txt"), "te_io_call_chance"), added.sub("", copy))
        self.assertEqual({"nato": "50", "csto": "0", "asean": "0", "african_union": "0"},
                         {key: row["readiness"] for key, row in self.rows.items()})
        self.assertEqual(1, self.table.count("name = te_modern_start_readiness value = 50"))

    def test_every_two_nato_members_have_relations(self):
        pairs = set()
        for file in ("te_modern_start_ties.txt", "te_modern_start_relations.txt"):
            for first, body in re.findall(r"(?ms)^\tc:(\w+) \?= {$(.*?)^\t}", read(MOD / "common/history/diplomacy" / file)):
                pairs |= {frozenset((first, second)) for second in re.findall(r"country = c:(\w+) value", body)}
        members = [self.rows["nato"]["founder"], *self.rows["nato"]["members"].split()]
        self.assertEqual([], [pair for pair in itertools.combinations(members, 2) if frozenset(pair) not in pairs])


if __name__ == "__main__":
    unittest.main()
