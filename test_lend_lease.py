"""Lend-Lease and arms shipments (docs/systems/mod_systems/lend_lease.md).

Holds the parts a mistake would hide: the wanted amount keeps to the markets' caps, the five goods are handled in every
pass, the shipment's mark gives back the influence goods_transfer costs, nothing grants the old
modifier, and one effect alone makes the goods treaties.
"""
import re
import unittest

from test_proxy_war import ROOT, _block, _read

GOODS = ["small_arms", "ammunition", "artillery", "tanks", "aeroplanes"]
EFFECTS = _read("common/scripted_effects/te_ll_effects.txt")
VALUES = _read("common/script_values/te_ll_values.txt")
ARTICLES = _read("common/treaty_articles/135_lend_lease.txt")


class Shipments(unittest.TestCase):
    def test_least_is_what_a_treaty_moves(self):
        least = re.search(r"te_sh_least = (\d+)", VALUES).group(1)
        transfer = _block(_read("common/treaty_articles/13_goods_transfer.txt"), "goods_transfer")
        self.assertRegex(transfer, rf"quantity_min_value = \{{\s*value = {least}\s*\}}")

    def test_the_wanted_amount_keeps_to_the_caps(self):
        """create_treaty signs an order far over them (laptop, 2026-12-30)."""
        want = _block(EFFECTS, "te_sh_want")
        self.assertIn("market_import_cap", want)
        self.assertIn("market_export_cap", want)

    def test_each_pass_handles_the_five_goods(self):
        for effect, call in (("te_sh_plan", "te_sh_want"), ("te_sh_month", "te_sh_count"), ("te_sh_ship", "te_sh_good")):
            with self.subTest(effect=effect):
                self.assertEqual(re.findall(rf"{call} = \{{ GOOD = (\w+) \}}", _block(EFFECTS, effect)), GOODS)
        for good in GOODS:
            self.assertIn(f"remove_variable = te_sh_want_{good}", _block(EFFECTS, "te_sh_tidy"))

    def test_the_mark_gives_back_the_influence(self):
        cost = re.search(r"\bcost = (\d+)", _read("common/treaty_articles/13_goods_transfer.txt")).group(1)
        self.assertIn(f"country_influence_add = {cost}", _block(ARTICLES, "te_arms_shipment"))

    def test_one_effect_makes_goods_treaties(self):
        self.assertEqual(EFFECTS.count("article = goods_transfer"), 1)
        self.assertIn("article = goods_transfer", _block(EFFECTS, "te_sh_sign"))

    def test_can_create_treaty_is_asked_what_it_can_answer(self):
        """The trigger rejects a goods input at load, and never passes without a binding period (laptop, 2026-12-30)."""
        for path in sorted(ROOT.glob("common/**/*.txt")) + sorted(ROOT.glob("events/*.txt")):
            text = path.read_text(encoding="utf-8-sig")
            for m in re.finditer(r"\bcan_create_treaty = \{", text):
                depth, end = 0, m.end() - 1
                while True:
                    depth += {"{": 1, "}": -1}.get(text[end], 0)
                    end += 1
                    if not depth:
                        break
                self.assertNotRegex(text[m.start():end], r"\bgoods = ", f"{path.name}")
                self.assertIn("binding_period = {", text[m.start():end], f"{path.name}")

    def test_a_shipment_of_the_wanted_size_stays(self):
        grow = float(re.search(r"te_sh_grow = ([\d.]+)", VALUES).group(1))
        shrink = float(re.search(r"te_sh_shrink = ([\d.]+)", VALUES).group(1))
        self.assertGreater(grow, 1)
        self.assertLess(shrink, 1)


class LendLease(unittest.TestCase):
    def test_a_refusal_is_remembered(self):
        refusal = _read("events/te_ll_events.txt").split("name = te_ll.2.b", 1)[1]
        self.assertIn("name = te_ll_declined days = 365", refusal)
        self.assertIn("NOT = { has_variable = te_ll_declined }", _block(_read("common/scripted_triggers/te_ll_triggers.txt"), "te_ll_suitable"))

    def test_signing_again_gives_no_more_approval(self):
        button = _block(_read("common/scripted_buttons/world_war_buttons.txt"), "ww_lend_lease_button")
        self.assertLess(button.index("NOT = { has_variable = te_ll_industry_pleased }"), button.index("ig_approval_positive_modifier"))
        self.assertIn("name = te_ll_industry_pleased days = normal_modifier_time", button)

    def test_nothing_grants_the_old_modifier(self):
        for rel in ("common/scripted_buttons/world_war_buttons.txt", "events/world_war_events.txt"):
            self.assertNotIn("ww_lend_lease_modifier", _read(rel))
        self.assertIn("remove_modifier = ww_lend_lease_modifier", _read("common/journal_entries/world_war_je.txt"))

    def test_lend_lease_alone_hands_the_money_back(self):
        self.assertIn("te_ll_lends_to = { CLIENT = scope:te_sh_c }", _block(EFFECTS, "te_sh_hand_back"))

    def test_both_systems_call_the_shipments(self):
        self.assertIn("te_sh_call = yes", _block(EFFECTS, "te_ll_sign"))
        self.assertIn("te_sh_call = yes", _block(_read("common/scripted_effects/te_proxy_war_effects.txt"), "te_px_begin"))


if __name__ == "__main__":
    unittest.main()
