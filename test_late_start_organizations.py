"""The Arab League, the Red Cross, the standards union, UKUSA, GATT, the OAS and the Council of Europe in the 1946 start (docs/organizations_method.md there)."""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"
CODES = {"arab_league": 306, "red_cross": 701, "standards": 409, "ukusa": 911, "gatt": 912, "oas": 916, "council": 917}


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
        wanted = set(re.findall(r"\b(?:title|desc|flavor|custom_tooltip|text|name) = (te_ls_orgs(?:\.[\w.]+|_\w+_tt|_own_books|_free_hand))", self.script))
        self.assertEqual(wanted | {"te_ls_orgs_own_books_desc", "te_ls_orgs_free_hand_desc"}, set(self.loc))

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
        """Day one aside. UKUSA's two said yes by event; the other three seat the AI and the main mod asks a player."""
        for name in ("gatt", "oas", "council"):
            self.assertNotIn("te_io_join", self.found(name))
            self.assertNotIn("te_ls_orgs_seat", self.found(name))
        willing = self.effects["te_ls_orgs_willing"]
        self.assertLess(willing.index("is_ai = yes"), willing.index("name = te_io_w "))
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

        american = set(re.findall(r"c:(\w+) \?= this", blocks(read(MOD / "common/scripted_triggers/te_pact46_triggers.txt"))["te_pact46_is_american"]))
        self.assertEqual(20, len(american))
        self.assertEqual(american, set(re.findall(r"te_ls_orgs_list = \{ TAG = (\w+)", self.found("oas"))))
        nine = set(re.findall(r"te_ls_orgs_list = \{ TAG = (\w+)", self.found("council")))
        self.assertEqual(9, len(nine))
        self.assertEqual(nine, set(re.findall(r"c:(\w+) \?= this", self.triggers["te_ls_orgs_council_first"])))

    def test_the_standards_union(self):
        """Three old standards, for free: a seat with a price set takes influence, and adopting one would pay its owner and charge the rest."""
        body = self.found("standards")
        seats = re.findall(r"te_ls_orgs_seat = \{ TAG = (\w+)", body)
        self.assertEqual(len(seats), len(set(seats)))
        self.assertIn(f"| {len(seats) + 1} countries and colonies", self.guide)
        self.assertLess(set(re.findall(r"te_ls_orgs_seat = \{ TAG = (\w+)", self.found("red_cross"))), set(seats))
        self.assertNotIn("te_io_sp", body)
        self.assertNotIn("te_io_standard_", body)
        for kind in "123":
            self.assertLess(body.index(f"name = te_io_sd_{kind} "), body.index("te_io_activate = yes"))
            self.assertIn(f"name = te_io_sq_{kind} ", body)
        self.assertEqual(["1", "3"], re.findall(r"name = te_io_so_(\d)", body))
        self.assertEqual(["1", "3"], re.findall(r"name = te_io_hb_(\d)", body))
        self.assertNotRegex(body, r"te_io_s[dq]_[45]")

    def test_the_texts_give_the_price_of_a_seat(self):
        for name in ("arab_league", "ukusa", "gatt", "oas", "council"):
            self.assertIn("name = te_io_sp value = 25", self.found(name))
        for key in ("te_ls_orgs_ask_london_tt", "te_ls_orgs_ukusa_tt", "te_ls_orgs_join_tt", "te_ls_orgs_gatt_tt", "te_ls_orgs_oas_tt",
                    "te_ls_orgs_council_tt", "te_ls_orgs_council_without_tt"):
            self.assertIn("25 [concept_influence]", self.loc[key])
        self.assertIn("A seat costs 25 influence, except in the Red Cross and the standards union", self.guide)


if __name__ == "__main__":
    unittest.main()
