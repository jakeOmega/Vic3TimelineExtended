"""Trade in the Eastern Bloc in the 1946 start: Comecon as an international organization, and what North Korea sells to Moscow."""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"


def read(path: Path) -> str:
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def blocks(text: str) -> dict[str, str]:
    return {m[1]: m[0] for m in re.finditer(r"^([\w.]+) = \{\n.*?^\}", text, re.M | re.S)}


class ComeconTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = blocks(read(MOD / "events/te_ls_comecon_events.txt"))
        cls.effects = blocks(read(MOD / "common/scripted_effects/te_ls_comecon.txt"))
        cls.north = blocks(read(MOD / "common/scripted_effects/te_ls_north_trade.txt"))
        cls.triggers = blocks(read(MOD / "common/scripted_triggers/te_ls_comecon.txt"))
        cls.found = cls.effects["te_ls_comecon_found"]
        cls.script = "\n".join(
            read(p) for p in [*sorted((MOD / "common").glob("*/*.txt")), *sorted((MOD / "events").glob("*.txt"))]
        )
        loc = (MOD / "localization/english/te_ls_comecon_l_english.yml").read_text(encoding="utf-8-sig")
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"$', loc, re.M))

    def test_every_event_is_sent(self):
        self.assertEqual(set(self.events), set(re.findall(r"\bid = (te_ls_(?:comecon|north)\.\d+)", self.script)))

    def test_every_text_is_used_and_exists(self):
        wanted = set(re.findall(r"\b(?:title|desc|flavor|custom_tooltip|text|name|NAME) = (te_ls_(?:comecon|north)[\w.]*)", self.script))
        wanted -= set(re.findall(r"_variable = \{\s+name = (\w+)", self.script))
        mods = {"te_ls_comecon_influence", "te_ls_comecon_own_prices", "te_ls_north_contracts"}
        self.assertEqual(wanted | mods | {f"{m}_desc" for m in mods}, set(self.loc))

    def test_the_recipe_of_the_main_mod(self):
        """organizations.md, "Organizations a Start Date Has": a trade body for a named list. The AI's draft draws rules of its own,
        so ours come after it, and all of them before it opens."""
        self.assertIn("te_io_pk value = 2", self.found)
        self.assertIn("te_io_pb value = 6", self.found)
        draft, opens = self.found.index("te_io_draft = yes"), self.found.index("te_io_activate = yes")
        for rule in (1, 2, 3, 6, 7, 8, 9, 10, 11, 12, 14, 15):
            self.assertTrue(draft < self.found.index(f"name = te_io_u_{rule} value") < opens, rule)
        self.assertIn("te_io_u_9 value = 3", self.found, "East Germany is a subject")

    def test_its_name_is_in_both_lists(self):
        names = read(REPO / "common/customizable_localization/te_io_custom_loc.txt")
        code = re.search(r"te_io_nm value = (\d+)", self.found)[1]
        self.assertIn(f"var:te_io_nm = {code} ", names)
        self.assertIn(f"var:te_io_ev_nm ?= {code} ", names)
        self.assertIn(f"var:te_io_nm ?= {code} ", self.effects["te_ls_comecon_find"])
        table = REPO / "companions/modern_start_2026/common/scripted_effects/te_modern_start_organizations_table.txt"
        self.assertNotIn(f"te_io_nm value = {code}", read(table))
        loc = (REPO / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        self.assertIn(f' te_io_nm_{code}:0 "Comecon"', loc)

    def test_a_player_is_asked_and_never_seated(self):
        for name in ("te_ls_comecon_found", "te_ls_comecon_take_in"):
            joins = self.effects[name].index("te_io_join = yes")
            self.assertIn("limit = { is_ai = yes }", self.effects[name][:joins])
        self.assertIn("te_io_invite = yes", self.effects["te_ls_comecon_take_in"])

    def test_the_deals_go_both_ways_between_two_members(self):
        """te_favored_nation ends when either side has no seat, and a subject shares its overlord's market."""
        sign = self.effects["te_ls_comecon_sign"]
        self.assertEqual(2, sign.count("article = te_favored_nation"))
        may = self.triggers["te_ls_comecon_may_sign"]
        self.assertIn("is_subject = no", may)
        self.assertEqual(2, may.count("name = te_io_in target = scope:te_io_o"))
        article = read(REPO / "common/treaty_articles/133_members_deals.txt")
        cost = re.search(r"^te_favored_nation = \{.*?^\tcost = (\d+)", article, re.M | re.S)[1]
        back = blocks(read(MOD / "common/static_modifiers/te_ls_comecon.txt"))["te_ls_comecon_influence"]
        self.assertIn(f"country_influence_add = {cost}", back)

    def test_the_tooltip_gives_the_price_of_a_seat(self):
        price = re.search(r"te_io_sp value = (\d+)", self.found)[1]
        self.assertIn(f"costs each member {price} [concept_influence]", self.loc["te_ls_comecon_founded_tt"])
        self.assertIn(f"A seat costs {price} influence", (MOD / "docs/player_guide.md").read_text(encoding="utf-8"))

    def test_north_korea_sells_from_its_first_week(self):
        found = blocks(read(MOD / "common/scripted_effects/te_ecw_korea_effects.txt"))["te_ecw_found_north_korea"]
        self.assertIn("trigger_event = { id = te_ls_north.1 days = 7 }", found)
        self.assertLess(found.index("te_ls_north_output"), found.index("make_independent = yes"))
        self.assertIn("te_ls_north_sells = yes", self.events["te_ls_north.1"])
        goods = re.findall(r"te_ls_contract = \{ GOOD = (\w+) WITH = RUS", self.north["te_ls_north_sells"])
        self.assertEqual(8, len(set(goods)))
        self.assertIn("iron", goods)

    def test_what_a_contract_costs_is_handed_back_once_each(self):
        sells = self.north["te_ls_north_sells"]
        self.assertLess(sells.index("remove_modifier = te_ls_north_contracts"), sells.index("name = te_ls_north_contracts\n"))


if __name__ == "__main__":
    unittest.main()
