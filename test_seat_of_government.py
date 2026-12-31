"""The Seat of Government: one small building a capital, which buys the art the cultural programmes cost
(docs/systems/mod_systems/seat_of_government.md).

What the engine never complains about is held here: a purchase script sets with `_mult` needs the method's own 1-unit
line, a purchase refreshed twice in one effect stacks, and a programme's button that forgets the refresh leaves the
building buying last month's art.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EFFECTS = "common/scripted_effects/te_seat_of_government_effects.txt"
CH_EFFECTS = "common/scripted_effects/cultural_hegemony_effects.txt"
CH_VALUES = "common/script_values/cultural_hegemony_script_values.txt"


def read(path):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    return re.sub(r"#[^\n]*", "", text)


def block(text, name):
    start = re.search(rf"(?m)^{name} = \{{", text).start()
    return " ".join(text[start:text.index("\n}", start) + 2].split())


class Building(unittest.TestCase):
    def test_only_script_places_or_removes_it(self):
        body = block(read("common/buildings/07_zz_te_seat_of_government.txt"), "building_te_seat_of_government")
        for line in ("buildable = no", "expandable = no", "downsizeable = no", "building_group = bg_public_infrastructure"):
            self.assertIn(line, body)

    def test_the_method_carries_the_line_the_purchase_scales(self):
        method = block(read("common/production_methods/te_seat_of_government_pms.txt"), "pm_te_seat_of_government")
        self.assertIn("goods_input_fine_art_add = 1 ", method)
        purchase = block(read("common/static_modifiers/extra_modifiers.txt"), "te_seat_art_purchase")
        self.assertIn("goods_input_fine_art_mult = 1 ", purchase)
        self.assertIn("goods_input_fine_art_mult = {",
                      read("common/modifier_type_definitions/mod_entity_modifier_types.txt"))
        # so the multiplier is the units wanted less the method's one
        self.assertIn("value = te_seat_art_units divide = te_seat_throughput_factor subtract = 1", block(
            read("common/script_values/te_seat_of_government_values.txt"), "te_seat_art_mult"))

    def test_a_hundred_people_staff_it(self):
        method = block(read("common/production_methods/te_seat_of_government_pms.txt"), "pm_te_seat_of_government")
        self.assertEqual(sum(int(n) for n in re.findall(r"building_employment_\w+_add = (\d+)", method)), 100)

    def test_the_pulse_never_refreshes_what_it_has_just_placed(self):
        pulse = block(read(EFFECTS), "te_seat_monthly")
        for refresh in ("te_seat_refresh = yes", "te_seat_nuclear_refresh = yes", "te_seat_program_refresh = yes",
                        "te_seat_haze_refresh = yes", "te_seat_event_refresh = yes"):
            self.assertEqual(pulse.count(refresh), 1)
            self.assertGreater(pulse.index(refresh), pulse.index("} else = {"))
        self.assertLess(pulse.index("create_building"), pulse.index("} else = {"))
        # a new building buys nothing, so nothing comes off the deterrent's bill
        self.assertLess(pulse.index("remove_variable = te_seat_nuclear_sets"), pulse.index("} else = {"))


class NuclearPurchase(unittest.TestCase):
    GOODS = ("steel", "oil", "explosives", "electronic_components")

    def test_one_modifier_scales_the_whole_set(self):
        purchase = block(read("common/static_modifiers/extra_modifiers.txt"), "te_seat_nuclear_purchase")
        self.assertEqual(re.findall(r"goods_input_(\w+)_mult = 1 ", purchase), list(self.GOODS))
        types = read("common/modifier_type_definitions/mod_entity_modifier_types.txt")
        for good in self.GOODS:
            if good != "oil":  # vanilla's own
                self.assertIn(f"goods_input_{good}_mult = {{", types)
        values = read("common/script_values/te_seat_of_government_values.txt")
        self.assertIn("value = te_seat_nuclear_sets_wanted divide = te_seat_throughput_factor subtract = 1", block(values, "te_seat_nuclear_mult"))

    def test_only_the_monthly_pulse_orders_it(self):
        calls = [path.name for folder in ("common", "events") for path in (ROOT / folder).rglob("*.txt")
                 if "te_seat_nuclear_refresh = yes" in path.read_text(encoding="utf-8-sig")]
        self.assertEqual(calls, ["te_seat_of_government_effects.txt"])

    def test_a_new_building_starts_with_no_purchase(self):
        built = block(read("common/on_actions/te_seat_on_actions.txt"), "te_seat_on_building_built")
        for name in ("te_seat_art_purchase", "te_seat_nuclear_purchase", "te_seat_program_purchase",
                     "te_seat_haze_purchase", "te_seat_event_purchase"):
            self.assertIn(f"add_modifier = {{ name = {name} multiplier = -1 }}", built)


class ProgramPurchase(unittest.TestCase):
    """A nuclear program's goods, and what their scarcity costs it."""
    VALUES = "common/script_values/extra_script_values.txt"

    def test_a_set_is_what_the_method_and_the_button_say(self):
        method = block(read("common/production_methods/te_seat_of_government_pms.txt"), "pm_te_seat_of_government")
        values = read(self.VALUES)
        for good, units in (("steel", 4), ("engines", 5), ("tools", 5), ("electricity", 10)):
            self.assertIn(f"goods_input_{good}_add = {units} ", method)
            self.assertIn(f"nuclear_program_step_{good} = {{ value = nuclear_program_goods_per_step multiply = {units} }}", values)

    def test_the_steel_line_loses_its_one_unit_once(self):
        modifiers = read("common/static_modifiers/extra_modifiers.txt")
        self.assertNotIn("steel", block(modifiers, "te_seat_program_purchase"))
        self.assertIn("goods_input_steel_mult = 1 ", block(modifiers, "te_seat_program_steel_purchase"))
        self.assertNotIn("subtract", block(read("common/script_values/te_seat_of_government_values.txt"),
                                           "te_seat_program_steel_mult"))

    def test_scarcity_slows_the_step_and_every_shown_rate(self):
        self.assertEqual(read(self.VALUES).count("multiply = nuclear_program_goods_factor"), 3)
        step = block(read("common/scripted_effects/nuclear_weapon_effects.txt"), "nuclear_program_weekly_progress")
        self.assertIn("multiply = nuclear_program_goods_factor", step)


class Purchase(unittest.TestCase):
    def test_every_button_that_changes_the_art_refreshes_it_once(self):
        text = read(CH_EFFECTS)
        for name in ("increase_program_funding", "decrease_program_funding", "world_exposition",
                     "disable_world_exposition", "sponsor_orgs", "disable_sponsor_orgs"):
            with self.subTest(button=name):
                self.assertEqual(block(text, f"ch_effect_{name}").count("te_seat_refresh = yes"), 1)

    def test_each_programme_is_counted_only_while_it_runs(self):
        units = block(read(CH_VALUES), "ch_programs_art_units")
        for gate, art in (("ch_program_funding_in_force", "ch_program_funding_art"),
                          ("ch_active_world_exposition", "ch_program_art_step"),
                          ("ch_active_sponsor_orgs", "ch_sponsor_art_step")):
            self.assertIn(f"{gate} = yes }} add = {art} }}", units)

    def test_no_programme_costs_a_share_of_gdp(self):
        for name in ("ch_program_art_step", "ch_sponsor_art_step", "ch_program_funding_art", "ch_programs_art_units"):
            self.assertNotRegex(block(read(CH_VALUES), name), r"\bgdp\b")

    def test_the_ai_stops_well_above_where_it_starts(self):
        share = {name: float(re.search(r"multiply = ([\d.]+)", block(read(CH_VALUES), name)).group(1))
                 for name in ("ch_ai_art_bill_start", "ch_ai_art_bill_stop")}
        self.assertGreaterEqual(share["ch_ai_art_bill_stop"], 2 * share["ch_ai_art_bill_start"])


if __name__ == "__main__":
    unittest.main()
