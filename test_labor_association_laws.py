"""Sectoral Bargaining, the mod's law in the base game's Labor Associations group (owner, 2026-12-22, issue #632)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAW = "law_sectoral_bargaining"
SCALE = ("strongly_disapprove", "disapprove", "neutral", "approve", "strongly_approve")


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def _blocks() -> dict[str, str]:
    """The Labor Associations block of every ideology that rates the new law, by ideology."""
    text = _read("common/ideologies/modified.txt")
    found = {}
    for name, body in re.findall(r"^(?:\w+:)?(ideology_\w+) = \{\n(.*?)^\}", text, re.M | re.S):
        group = re.search(r"^\tlawgroup_labour_associations = \{(.*?)^\t\}", body, re.M | re.S)
        if group:
            found[name] = group.group(1)
    return found


def _stance(block: str, law: str) -> int:
    m = re.search(rf"\b{law} = (\w+)", block)
    return SCALE.index(m.group(1)) if m else SCALE.index("neutral")


class LaborAssociationLawTests(unittest.TestCase):
    def test_every_ideology_with_a_view_on_the_group_rates_it(self):
        blocks = _blocks()
        self.assertEqual(len(blocks), 40)
        for ideology, block in blocks.items():
            self.assertRegex(block, rf"\b{LAW} = \w+", ideology)

    def test_its_backers_prefer_it_to_right_to_associate(self):
        """A law its backers rate level with the one before it is never asked for (National Quotas, 2026-12-22)."""
        blocks = _blocks()
        for ideology in ("ideology_populist", "ideology_labor_movement", "ideology_reformer", "ideology_state_socialist",
                         "ideology_state_socialist_movement"):
            # Factory Councils ties with it for some: only a revolution can enact that one.
            for other in ("law_right_to_associate", "law_corporatized_unions"):
                self.assertGreater(_stance(blocks[ideology], LAW), _stance(blocks[ideology], other), (ideology, other))

    def test_those_who_want_the_works_keep_factory_councils_first(self):
        blocks = _blocks()
        for ideology in ("ideology_communist", "ideology_vanguardist", "ideology_anarchist", "ideology_communist_movement",
                         "ideology_revolutionary_socialist_movement", "ideology_anarchist_movement"):
            self.assertGreater(_stance(blocks[ideology], "law_factory_councils"), _stance(blocks[ideology], LAW), ideology)

    def test_the_employers_oppose_it_most(self):
        blocks = _blocks()
        for ideology in ("ideology_individualist", "ideology_market_liberal"):
            self.assertEqual(_stance(blocks[ideology], LAW), 0, ideology)

    def test_the_wage_pressure_header_agrees_with_the_law(self):
        law = _read("common/laws/te_labor_association_laws.txt")
        pressure = float(re.search(r"country_wage_pressure_add = (\S+)", law).group(1))
        listed = float(re.search(rf"{LAW}\s+\+(\S+)", _read("common/laws/te_monetary_wage_pressure_injections.txt")).group(1))
        self.assertAlmostEqual(pressure * 100, listed)

    def test_labor_peace_weighs_between_the_neighboring_laws(self):
        values = _read("common/script_values/te_pa_workforce_values.txt")

        def number(name):
            return float(re.search(rf"^{name} = (\S+)", values, re.M).group(1))

        self.assertTrue(number("te_pa_p_labor_corporatized") < number("te_pa_p_labor_sectoral") < 1)


if __name__ == "__main__":
    unittest.main()
