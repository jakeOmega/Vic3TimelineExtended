"""Lend-Lease and arms shipments (docs/systems/mod_systems/lend_lease.md).

Holds the parts a mistake would hide: the steps a wanted amount rounds to are the ones script can sign, the five goods
are handled in every pass, the shipment's mark gives back the influence goods_transfer costs, nothing grants the old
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
    def test_every_step_can_be_signed(self):
        steps = [int(n) for n in re.findall(r"value = (\d+)", _block(VALUES, "te_sh_step"))[1:]]
        signed = [(int(a), int(b)) for a, b in re.findall(
            r"te_sh_order >= (\d+) \}\s*te_sh_sign = \{ GOOD = \$GOOD\$ QTY = (\d+) \}", _block(EFFECTS, "te_sh_sign_good"))]
        self.assertEqual(steps, sorted(steps))
        self.assertEqual(signed, [(n, n) for n in reversed(steps)])

    def test_first_step_is_the_least_a_treaty_moves(self):
        least = re.search(r"te_sh_least = (\d+)", VALUES).group(1)
        self.assertEqual(re.findall(r"value = (\d+)", _block(VALUES, "te_sh_step"))[1], least)
        transfer = _block(_read("common/treaty_articles/13_goods_transfer.txt"), "goods_transfer")
        self.assertRegex(transfer, rf"quantity_min_value = \{{\s*value = {least}\s*\}}")

    def test_each_pass_handles_the_five_goods(self):
        for effect, call in (("te_sh_plan", "te_sh_want"), ("te_sh_month", "te_sh_review"), ("te_sh_fill", "te_sh_sign_good")):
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

    def test_can_create_treaty_is_asked_no_goods(self):
        """The trigger rejects a goods input at load and then never passes (laptop, 2026-12-30)."""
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

    def test_growing_and_shrinking_leave_a_step_alone_at_its_own_size(self):
        grow = float(re.search(r"te_sh_grow = ([\d.]+)", VALUES).group(1))
        shrink = float(re.search(r"te_sh_shrink = ([\d.]+)", VALUES).group(1))
        self.assertGreater(grow, 1)
        self.assertLess(shrink, 1)


class LendLease(unittest.TestCase):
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
