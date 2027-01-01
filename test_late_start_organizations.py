"""The Arab League, the Red Cross, UKUSA and GATT in the 1946 start (docs/organizations_method.md there)."""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"
CODES = {"arab_league": 306, "red_cross": 701, "ukusa": 911, "gatt": 912}


def read(path: Path) -> str:
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def blocks(text: str) -> dict[str, str]:
    return {m[1]: m[0] for m in re.finditer(r"^([\w.]+) = \{\n.*?^\}", text, re.M | re.S)}


class OrganizationsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = blocks(read(MOD / "events/te_ls_orgs_events.txt"))
        cls.effects = blocks(read(MOD / "common/scripted_effects/te_ls_orgs.txt"))
        cls.triggers = blocks(read(MOD / "common/scripted_triggers/te_ls_orgs.txt"))
        cls.script = "\n".join(
            read(p) for p in [*sorted((MOD / "common").glob("*/*.txt")), *sorted((MOD / "events").glob("*.txt"))]
        )
        loc = (MOD / "localization/english/te_ls_orgs_l_english.yml").read_text(encoding="utf-8-sig")
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"$', loc, re.M))
        cls.guide = (MOD / "docs/player_guide.md").read_text(encoding="utf-8")

    def found(self, name: str) -> str:
        return self.effects[f"te_ls_orgs_found_{name}"]

    def test_every_event_is_sent(self):
        self.assertEqual(set(self.events), set(re.findall(r"\bid = (te_ls_orgs\.\d+)", self.script)))

    def test_every_text_is_used_and_exists(self):
        wanted = set(re.findall(r"\b(?:title|desc|flavor|custom_tooltip|text|name) = (te_ls_orgs(?:\.[\w.]+|_\w+_tt|_own_books))", self.script))
        self.assertEqual(wanted | {"te_ls_orgs_own_books_desc"}, set(self.loc))

    def test_every_call_names_a_block(self):
        known = {*self.effects, *self.triggers}
        calls = set(re.findall(r"\b(te_ls_orgs_\w+) = (?:yes|no|\{ [A-Z])", self.script))
        self.assertEqual(set(), calls - known)

    def test_names_are_in_both_lists(self):
        names = read(REPO / "common/customizable_localization/te_io_custom_loc.txt")
        for name, code in CODES.items():
            self.assertIn(f"CODE = {code} }}", self.found(name))
            self.assertIn(f"var:te_io_nm = {code} ", names)
            self.assertIn(f"var:te_io_ev_nm ?= {code} ", names)

    def test_rules_come_after_the_draft_and_before_it_opens(self):
        for name in CODES:
            body = self.found(name)
            draft, opens = body.index("te_ls_orgs_draft ="), body.index("te_io_activate = yes")
            for rule in (1, 2, 3, 6, 7, 9):
                self.assertTrue(draft < body.index(f"name = te_io_u_{rule} value") < opens, (name, rule))

    def test_everything_waits_for_the_game_rules(self):
        self.assertIn("te_io_on = yes", self.effects["te_ls_orgs_day_one"])
        monthly = blocks(read(MOD / "common/on_actions/zz_te_ls_orgs_on_actions.txt"))["te_ls_orgs_monthly"]
        self.assertIn("te_io_on = yes", monthly)
        self.assertIn("te_covert_warfare_on = yes", self.triggers["te_ls_orgs_may_share"])

    def test_no_player_is_seated_in_play(self):
        """Day one aside. UKUSA's two said yes by event; GATT seats the AI and the main mod asks a player."""
        gatt = self.found("gatt")
        self.assertNotIn("te_io_join", gatt)
        self.assertLess(gatt.index("is_ai = yes"), gatt.index("name = te_io_w "))
        self.assertIn("te_ls_orgs.3", self.events["te_ls_orgs.2"])
        self.assertNotIn("te_io_join", self.effects["te_ls_orgs_ask"])

    def test_the_agreement_is_kept_from_other_capitals(self):
        ukusa = self.found("ukusa")
        self.assertLess(ukusa.index("name = te_io_lg_old"), ukusa.index("te_io_activate = yes"))
        self.assertLess(ukusa.index("te_io_activate = yes"), ukusa.index("remove_variable = te_io_lg_old"))

    def test_members(self):
        seats = re.findall(r"te_ls_orgs_seat = \{ TAG = (\w+)", self.found("red_cross"))
        self.assertEqual(len(seats), len(set(seats)))
        self.assertNotIn("RUS", seats)
        self.assertIn(f"| {len(seats) + 1} countries, with Switzerland", self.guide)
        self.assertEqual(6, self.found("arab_league").count("te_ls_orgs_seat ="))
        listed = set(re.findall(r"TAG = (\w+)", self.found("gatt")))
        self.assertEqual(22, len(listed))
        self.assertEqual(listed, set(re.findall(r"c:(\w+) \?= this", self.triggers["te_ls_orgs_gatt_first"])))

    def test_the_texts_give_the_price_of_a_seat(self):
        for name in ("arab_league", "ukusa", "gatt"):
            self.assertIn("name = te_io_sp value = 25", self.found(name))
        for key in ("te_ls_orgs_ask_london_tt", "te_ls_orgs_ukusa_tt", "te_ls_orgs_join_tt", "te_ls_orgs_gatt_tt"):
            self.assertIn("25 [concept_influence]", self.loc[key])
        self.assertIn("A seat costs 25 influence, except in the Red Cross", self.guide)


if __name__ == "__main__":
    unittest.main()
