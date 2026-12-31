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

    def _block(self, rel: str, name: str) -> str:
        return re.search(rf"^{name} = \{{\n(.*?)^\}}", _read(rel), re.M | re.S).group(1)

    def test_board_seats_offers_restate_the_amendment(self):
        """add_amendment does nothing, silently, where `allowed_laws` or `possible` fails."""
        amendment = self._block("common/amendments/extra_amendments.txt", "amendment_worker_board_seats")
        hosts = set(re.findall(r"law_\w+", re.search(r"allowed_laws = \{(.*?)\}", amendment, re.S).group(1)))
        possible = re.search(r"^\tpossible = \{\n(.*?)^\t\}", amendment, re.M | re.S).group(1)
        ok = self._block("common/scripted_triggers/amendment_petition_triggers.txt", "te_ap_law_ok_worker_board_seats")
        self.assertEqual(set(re.findall(r"has_law = law_type:(\w+)", ok)), hosts)
        debate = self._block("events/extra_law_events.txt", r"extra_law_events\.93")
        self.assertEqual(set(re.findall(r"is_enacting_law = law_type:(\w+)", debate)), hosts)
        petition = self._block("events/amendment_petition_events.txt", r"amendment_petition_events\.29")
        for event in (debate, petition):
            self.assertIn(possible, event)

    def test_a_law_change_in_the_group_closes_the_petition(self):
        listed = self._block("common/scripted_triggers/amendment_petition_triggers.txt",
                             "te_ap_enacting_in_labour_associations")
        self.assertEqual(set(re.findall(r"law_type:(\w+)", listed)),
                         {"law_guild_system", "law_combination_acts", "law_anti_strike_laws", "law_right_to_associate",
                          "law_corporatized_unions", "law_factory_councils", LAW})

    def test_the_wage_pact_outweighs_the_laws_own_wage_push(self):
        def number(text, key):
            return float(re.search(rf"^\s*{key} = (\S+)", text, re.M).group(1))

        law = _read("common/laws/te_labor_association_laws.txt")
        pact = self._block("common/static_modifiers/te_labor_modifiers.txt", "te_wage_pact_modifier")
        self.assertLess(number(law, "country_wage_pressure_add") + number(pact, "country_wage_pressure_add"), 0)
        self.assertAlmostEqual(number(law, "building_minimum_wage_mult") + number(pact, "building_minimum_wage_mult"), 0)



class PartyLedUnionsTests(unittest.TestCase):
    """amendment_party_led_unions: the Trade Unions' approval follows the ruling party's."""

    _block = LaborAssociationLawTests._block

    def test_every_way_in_restates_the_amendment(self):
        amendment = self._block("common/amendments/extra_amendments.txt", "amendment_party_led_unions")
        hosts = set(re.findall(r"law_\w+", re.search(r"allowed_laws = \{(.*?)\}", amendment, re.S).group(1)))
        possible = re.search(r"^\tpossible = \{\n\t\t(.*?)\n\t\}", amendment, re.M | re.S).group(1)
        fit = self._block("common/scripted_triggers/te_party_led_unions_triggers.txt", "te_plu_laws_fit")
        self.assertEqual(set(re.findall(r"has_law = law_type:(\w+)", fit)), hosts)
        self.assertIn(possible, fit)
        debate = self._block("events/extra_law_events.txt", r"extra_law_events\.97")
        self.assertEqual(set(re.findall(r"is_enacting_law = law_type:(\w+)", debate)), hosts)
        self.assertIn(possible, debate)
        self.assertIn("te_plu_laws_fit = yes", self._block("common/scripted_triggers/amendment_petition_triggers.txt",
                                                           "te_ap_law_ok_party_led_unions"))

    def test_only_the_country_pulse_applies_the_shift(self):
        """ROOT holds the multiplier's variable, and a second run on one day would count the shift twice."""
        adds = [p.relative_to(ROOT).as_posix() for folder in ("common", "events") for p in (ROOT / folder).rglob("*.txt")
                if re.search(r"add_modifier = \{ name = te_party_led_unions_shift", p.read_text(encoding="utf-8-sig"))]
        self.assertEqual(adds, ["common/on_actions/te_labor_on_actions.txt"])
        text = _read("common/on_actions/te_labor_on_actions.txt")
        hook = re.search(r"^(\w+) = \{\n\ton_actions = \{\n\t\tte_party_led_unions_monthly", text, re.M)
        self.assertEqual(hook.group(1), "on_monthly_pulse_country")

    def test_a_multiplier_on_an_interest_group_names_the_variables_holder(self):
        """A bare var: is read on the interest group, which lacks it, and the modifier counts as 1 (2026-12-31)."""
        bare = re.compile(r"\big:\w+ \??= \{\s*(?:remove_modifier = \w+\s*)?add_modifier = \{[^{}]*multiplier = var:")
        found = [p.relative_to(ROOT).as_posix() for folder in ("common", "events") for p in (ROOT / folder).rglob("*.txt")
                 if bare.search(p.read_text(encoding="utf-8-sig"))]
        self.assertEqual(found, [])
        self.assertIn("multiplier = root.var:te_plu_shift", _read("common/on_actions/te_labor_on_actions.txt"))

    def test_the_limit_is_the_same_both_ways_and_in_the_text(self):
        values = _read("common/script_values/te_party_led_unions_values.txt")
        cap = re.search(r"^te_plu_max = (\d+)", values, re.M).group(1)
        due = self._block("common/script_values/te_party_led_unions_values.txt", "te_plu_shift_due")
        self.assertIn(f"min = -{cap}\n", due)
        self.assertIn("max = te_plu_max\n", due)
        self.assertRegex(_read("localization/english/te_concepts_l_english.yml"),
                         rf"amendment_party_led_unions_desc:0 .*by up to {cap} points")

    def test_no_country_is_named(self):
        for rel in ("common/script_values/te_party_led_unions_values.txt",
                    "common/scripted_triggers/te_party_led_unions_triggers.txt", "common/on_actions/te_labor_on_actions.txt"):
            self.assertNotRegex(_read(rel), r"\bc:[A-Z]{3}\b", rel)


if __name__ == "__main__":
    unittest.main()
