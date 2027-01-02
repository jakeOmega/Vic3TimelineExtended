"""Subsidies in default (common/scripted_effects/te_subsidy_effects.txt).

The airport and highway subsidies Interventionism and Command Economy force lapse in default, and the AI drops its
others. Nothing in the game reports a law that forces them again on its own, or a second site adding the modifier.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FORCED = ("country_building_airport_require_subsidies_bool", "country_building_highway_require_subsidies_bool")


def code(path):
    return re.sub(r"#[^\n]*", "", (ROOT / path).read_text(encoding="utf-8-sig"))


def squash(text):
    return re.sub(r"\s+", " ", text)


class DefaultSubsidies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effect = squash(code("common/scripted_effects/te_subsidy_effects.txt"))

    def test_no_law_forces_them_itself(self):
        for path in (ROOT / "common/laws").glob("*.txt"):
            text = code(path)
            for key in FORCED:
                self.assertNotIn(key, text, path.name)

    def test_the_modifier_forces_both(self):
        text = squash(code("common/static_modifiers/extra_modifiers.txt"))
        body = re.search(r"te_law_transport_subsidies = \{([^}]*)\}", text).group(1)
        for key in FORCED:
            self.assertIn(f"{key} = yes", body)

    def test_one_site_adds_and_removes_it(self):
        sites = [path.name for folder in ("common", "events") for path in (ROOT / folder).rglob("*.txt")
                 if re.search(r"(?:name|remove_modifier) = te_law_transport_subsidies\b",
                              path.read_text(encoding="utf-8-sig"))]
        self.assertEqual(sites, ["te_subsidy_effects.txt"])

    def test_suspended_from_default_until_debt_is_under_half(self):
        self.assertIn("limit = { OR = { in_default = yes has_variable = te_io_rf_t2 } } if = { limit = { NOT = { has_variable = te_subsidies_suspended } } "
                      "set_variable = { name = te_subsidies_suspended value = yes } } } else_if = { limit = { "
                      "has_variable = te_subsidies_suspended scaled_debt < 0.5 } "
                      "remove_variable = te_subsidies_suspended }", self.effect)
        self.assertIn("limit = { NOT = { has_variable = te_subsidies_suspended } "
                      "modifier:country_law_subsidizes_airport_bool = yes", self.effect)

    def test_only_the_ai_or_a_funds_borrower_drops_its_own_and_keeps_the_grid(self):
        self.assertIn("limit = { OR = { AND = { is_ai = yes in_default = yes } has_variable = te_io_rf_t2 } } "
                      "every_scope_state = { every_scope_building = { limit = { "
                      "is_subsidized = yes NOT = { is_building_type = building_grid_transfer_station } } "
                      "set_subsidized = no } }", self.effect)

    def test_flagship_subsidies_wait_too(self):
        text = squash(code("common/on_actions/te_company_on_actions.txt"))
        self.assertIn("is_ai = yes in_default = no NOT = { has_variable = te_subsidies_suspended }", text)

    def test_called_monthly_and_on_the_second_day(self):
        self.assertIn("te_law_subsidies_monthly = yes", code("common/on_actions/te_subsidy_on_actions.txt"))
        first = squash(code("common/scripted_effects/te_first_days_effects.txt"))
        self.assertIn("te_first_days_country = { te_law_subsidies_monthly = yes", first)


if __name__ == "__main__":
    unittest.main()
