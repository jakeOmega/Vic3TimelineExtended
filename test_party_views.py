"""The parties' positions: the files the generator wrote, the terms in every join_weight, and who goes where by the offline model."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts" / "generators"), str(ROOT / "scripts" / "analysis")]

import gen_party_views as g  # noqa: E402
import party_model as model  # noqa: E402

MOD_PARTIES = ("green", "populist", "technocratic")


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8-sig")


class FilesTest(unittest.TestCase):
    def test_files_are_current(self):
        self.assertEqual(g.values(), g.VALUES.read_text(encoding="utf-8-sig"), "run scripts/generators/gen_party_views.py")
        self.assertEqual(g.effects(), g.EFFECTS.read_text(encoding="utf-8-sig"), "run scripts/generators/gen_party_views.py")

    def test_every_party_has_positions_on_known_issues(self):
        self.assertEqual(set(model.parties()), set(g.PLATFORMS))
        for party, platform in g.PLATFORMS.items():
            self.assertLessEqual(set(platform), set(g.ISSUES), party)
            self.assertNotIn(0, platform.values(), party)

    def test_every_issue_names_real_laws_and_moves_somebody(self):
        laws = set(model.state().get_data("Laws"))
        for issue, ends in g.ISSUES.items():
            self.assertLessEqual({f"law_{law}" for end in ends for law in end}, laws, issue)
            self.assertTrue(any(issue in platform for platform in g.PLATFORMS.values()), issue)

    def test_every_party_carries_its_terms(self):
        weights = read("common/parties/zz_te_party_join_weights.txt")
        for party in g.PLATFORMS:
            if party in MOD_PARTIES:
                text = read(f"common/parties/{party}_party.txt")
            else:
                text = weights[weights.index(f"INJECT:{party}_party = {{"):]
                text = text[:text.index("\n}\n")]
            lines = [line.strip() for line in text.splitlines()]
            terms = g.view_lines(f"{party}_party")
            at = next((i for i in range(len(lines)) if lines[i:i + len(terms)] == terms), None)
            self.assertIsNotNone(at, f"{party}: put gen_party_views.view_lines ahead of the First Past the Post bonus")
            self.assertTrue(lines[at + len(terms)].startswith("# First Past the Post"), party)

    def test_no_country_faith_or_date(self):
        text = read("common/script_values/te_party_views_weights.txt") + g.values() + g.effects()
        found = re.search(r"\bc:\w+|\bcu:\w+|\brel:\w+|game_date|\byear [<>=].*", text)
        self.assertIsNone(found, found and found[0])

    def test_loc(self):
        loc = "\n".join(path.read_text(encoding="utf-8-sig") for path in (ROOT / "localization" / "english").glob("*.yml"))
        for key in ("te_party_views", *(f"te_party_issue_{issue}" for issue in g.ISSUES)):
            self.assertTrue(f'\n {key}:0 "' in loc, key)


class LeadersTest(unittest.TestCase):
    """What the change is for: a leader takes the group along. By the model, so a shift here is a reason to look, not a bug by itself."""

    def test_a_leader_takes_a_modern_group_along(self):
        for kind, leader, party in (("petty_bourgeoisie", "moderate", "conservative"), ("petty_bourgeoisie", "liberal_leader", "liberal"),
                                    ("petty_bourgeoisie", "state_socialist", "socialist"), ("intelligentsia", "multicultural", "liberal"),
                                    ("intelligentsia", "environmentalists", "green"), ("intelligentsia", "traditionalist", "conservative"),
                                    ("trade_unions", "moderate", "socialist"), ("trade_unions", "ethno_nationalist", "populist"),
                                    ("rural_folk", "ethno_nationalist", "populist"), ("rural_folk", "moderate", "agrarian"),
                                    ("industrialists", "optimist_transhumanist", "technocratic")):
            self.assertEqual(party, model.modern_party(kind, leader), f"{kind} under a {leader} leader")

    def test_an_issue_of_the_day_can_turn_a_group(self):
        self.assertNotEqual("green", model.modern_party("petty_bourgeoisie", "environmentalists"))
        self.assertEqual("green", model.modern_party("petty_bourgeoisie", "environmentalists", issue="environment"))

    def test_parties_of_notables_have_no_platform(self):
        """Under Landed Voting nobody moves; under Wealth Voting only a leader with strong views could."""
        for ideology in ("moderate", "traditionalist", "royalist"):
            groups = {kind: (model.OLD[kind], ideology, 0.125) for kind in model.GROUPS}
            country = model.Country("XXX", ["law_landed_voting", "law_monarchy", "law_state_religion"], groups)
            self.assertEqual(model.settle(country, plain=True), model.settle(country), ideology)

    def test_the_model_knows_every_trigger_that_matters(self):
        """A new trigger in a join_weight reads as false in the model: teach it, or add it here."""
        model.Reader.unknown.clear()
        model.modern_party("intelligentsia", "moderate")
        known = {"active_law:lawgroup_distribution_of_power", "had_reformist_socialism_victory", "had_revolutionary_socialism_victory",
                 "has_template"}
        self.assertLessEqual(set(model.Reader.unknown), known)


class RefreshTest(unittest.TestCase):
    def test_refreshed_as_a_campaign_opens_and_monthly(self):
        text = read("common/on_actions/te_party_views_on_actions.txt")
        for pulse in ("on_game_started_after_lobby", "on_monthly_pulse_country"):
            self.assertRegex(text, rf"(?m)^{pulse} = \{{")
        self.assertEqual(2, len(re.findall("te_party_views_refresh = yes", text)))


if __name__ == "__main__":
    unittest.main()
