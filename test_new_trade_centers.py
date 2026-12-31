"""Trade Centers for a new market (transport_goods.md): who starts the rule, that its sizing table matches the Trade Center's
methods, that no government count is ever written as 0, and that the offer costs what building costs."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PM = "pm_trade_center_trade_quantity_"


def text(path: str) -> str:
    return re.sub(r"#.*", "", (ROOT / path).read_text(encoding="utf-8-sig"))


def block(source: str, name: str) -> str:
    match = re.search(rf"^{re.escape(name)} = \{{\n(.*?)^\}}", source, re.S | re.M)
    assert match, name
    return match.group(1)


VALUES = text("common/script_values/te_new_trade_values.txt")
EFFECTS = text("common/scripted_effects/te_new_trade_effects.txt")
EVENTS = text("events/te_new_trade_events.txt")
HOOKS = text("common/on_actions/te_new_trade_on_actions.txt")


def table(name: str) -> list[float]:
    body = block(VALUES, name)
    out = {int(i): float(v) for i, v in re.findall(r"te_nct_method \?= (\d) \} value = ([0-9.]+)", body)}
    out[2] = float(re.search(r"value = ([0-9.]+)", body).group(1))
    return [out[i] for i in range(len(out))]


def numbers(method: str) -> tuple[float, float]:
    """(quantity against Regular Trading, Merchant Marine a level) of a method, the mod's or the base game's."""
    mod = text("common/production_methods/extra_pms.txt")
    if re.search(rf"^{method} = ", mod, re.M):
        body = block(mod, method)
    else:
        body = json.dumps(json.loads((ROOT / "vanilla_parsed/common/pms.json").read_text(encoding="utf-8"))[method])
    found = []
    for key in ("state_trade_quantity_mult", "goods_input_merchant_marine_add"):
        hit = re.search(rf'{key}"?(?: = |: \["=", )"?(-?[0-9.]+)', body)
        found.append(float(hit.group(1)) if hit else 0.0)
    return 1 + found[0], found[1]


class SizingTest(unittest.TestCase):
    def test_the_tables_match_the_methods(self):
        group = block(text("common/production_method_groups/extra_pm_groups.txt"),
                      "REPLACE:pmg_trade_quantity_trade_center")
        methods = re.findall(rf"{PM}\w+", group)
        want = [numbers(m) for m in methods]
        self.assertEqual(table("te_nct_quantity"), [q for q, _ in want])
        self.assertEqual(table("te_nct_ships_a_level"), [s for _, s in want])
        read = re.findall(rf"has_active_production_method = ({PM}\w+) \}} \}}\s*root = \{{ set_variable = "
                          r"\{ name = te_nct_method value = (\d)", block(EFFECTS, "te_nct_measure"))
        self.assertEqual(read, [(m, str(i)) for i, m in enumerate(methods)])
        made = re.findall(rf"te_nct_method \?= (\d) \}}\s*te_mark_script_pm_switch = yes\s*create_building = \{{[^#]*?activate_production_methods = "
                          rf"\{{ ({PM}\w+)", block(EFFECTS, "te_nct_change_levels"))
        self.assertEqual({(int(i), m) for i, m in made}, {(i, m) for i, m in enumerate(methods) if i != 1})

    def test_a_new_center_gets_a_method_its_country_has(self):
        mod = text("common/production_methods/extra_pms.txt")
        vanilla = json.loads((ROOT / "vanilla_parsed/common/pms.json").read_text(encoding="utf-8"))
        picks = dict((int(i), tech) for tech, i in re.findall(
            r"has_technology_researched = (\w+)[^\n]*\}\s*set_variable = \{ name = te_nct_method value = (\d)",
            block(EFFECTS, "te_nct_measure")))
        names = ["high", "very_high", "advanced_1", "advanced_2", "advanced_3", "advanced_4"]
        for i, name in enumerate(names, start=3):
            method = PM + name
            body = (block(mod, method) if re.search(rf"^{method} = ", mod, re.M) else json.dumps(vanilla[method]))
            self.assertRegex(body, rf"unlocking_technologies.*{picks[i]}", method)


class CountTest(unittest.TestCase):
    def test_every_count_is_written_and_none_is_zero(self):
        body = block(EFFECTS, "te_nct_change_levels")
        rungs = re.findall(r"^\s*(\d+) = \{ create_building = .*?levels = (\d+) ", body, re.M)
        self.assertEqual(rungs, [(str(k), str(k)) for k in range(1, 101)])
        self.assertNotRegex(EFFECTS, r"levels = 0\b")
        target = block(VALUES, "te_nct_target_value")
        self.assertIn("min = 1", target)
        self.assertIn("max = 100", target)

    def test_the_government_keeps_a_level_wherever_some_are_taken(self):
        take = block(VALUES, "te_nct_takeable")
        for guard in ("max = var:te_nct_given", "max = te_nct_spare_level", "max = te_nct_spare_government"):
            self.assertIn(guard, take)

    def test_bought_levels_are_not_marked_as_given(self):
        self.assertIn("NOT = { has_variable = te_nct_paid }", block(EFFECTS, "te_nct_hand_out"))


class StepsTest(unittest.TestCase):
    def test_every_road_to_independence_starts_it(self):
        for hook in ("te_nct_on_independence", "te_nct_on_release", "te_nct_on_secession_end", "te_nct_on_new_market"):
            self.assertIn("te_nct_begin = yes", block(HOOKS, hook))
        self.assertIn("te_nct_begin = yes",
                      block(text("common/scripted_effects/decolonization.txt"), "apply_decolonization_path"))
        self.assertIn("te_nct_begin = yes",
                      block(text("common/scripted_effects/decolonization_war_effects.txt"), "decol_iw_aftermath_bloody"))

    def test_the_hidden_steps_have_no_trigger(self):
        for n in (1, 2, 3, 4, 5, 7):
            body = block(EVENTS, f"te_new_trade.{n}")
            self.assertIn("hidden = yes", body)
            self.assertNotRegex(body, r"(?m)^\ttrigger = ")

    def test_the_offer_is_a_real_choice_at_the_building_price(self):
        ask = block(EVENTS, "te_new_trade.5")
        before = ask[:ask.index("te_new_trade.6")]
        self.assertIn("var:te_nct_need >= 1", before)
        self.assertIn("te_nct_can_pay = { COST = te_nct_cost_half }", before)
        offer = block(EVENTS, "te_new_trade.6")
        for cost in ("te_nct_cost_all", "te_nct_cost_half"):
            self.assertRegex(offer, rf"add_treasury = \{{\s*value = {cost}\s*multiply = -1")
        price = block(VALUES, "te_nct_level_price")
        self.assertIn("te_construction_market_price", price)
        self.assertIn("multiply = construction_cost_very_low", price)
        buildings = json.loads((ROOT / "vanilla_parsed/common/buildings.json").read_text(encoding="utf-8"))
        self.assertIn("construction_cost_very_low", json.dumps(buildings["building_trade_center"]))

    def test_the_bonus_has_its_own_switch_and_ends_by_itself(self):
        self.assertIn("te_nct_bridge_on = {",
                      text("common/scripted_triggers/te_new_trade_triggers.txt"))
        month = block(EVENTS, "te_new_trade.4")
        self.assertIn("months = 2", month)
        self.assertLess(month.index("remove_modifier = te_nct_first_traders"),
                        month.index("name = te_nct_first_traders"))


if __name__ == "__main__":
    unittest.main()
