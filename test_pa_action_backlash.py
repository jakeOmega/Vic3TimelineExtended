"""Private Actors: country_pa_action_backlash_mult (#2816), what laws and Rule of Experts make of the approval and
radicals an action against a firm or an organization costs (te_pa_sa_backlash_factor, private_actors.md § The State's
Actions, "The cost").

Run: .venv/bin/python -m pytest test_pa_action_backlash.py -q
"""

import re
import unittest
from pathlib import Path

from test_pa_secrets_laws import carriers, common_sources, loc
from test_private_actors_suit import Engine, Scope

ROOT = Path(__file__).resolve().parent
FIELD = "country_pa_action_backlash_mult"
EXPERTS = "principle_regime_technocratic_"


class BacklashTest(unittest.TestCase):
    def share(self, standing, backlash):
        country = Scope("country")
        country.values[f"modifier:{FIELD}"] = backlash
        firm = Scope("company", owner=country)
        firm.values["te_pa_v_stand"] = standing
        e = Engine()
        return e.ev("te_pa_sa_cost_share", firm), e.ev("te_pa_sa_backlash_factor", country)

    def test_the_share_moves_with_the_country(self):
        for standing, bare in ((0, 0), (30, 0), (65, 0.5), (100, 1)):
            for backlash, factor in ((0, 1), (-0.15, 0.85), (-0.4, 0.6), (-0.9, 0.5), (0.25, 1.25), (2, 1.5)):
                with self.subTest(standing=standing, backlash=backlash):
                    share, got = self.share(standing, backlash)
                    self.assertAlmostEqual(got, factor)
                    self.assertAlmostEqual(share, bare * factor)

    def test_the_carriers(self):
        self.assertEqual(carriers(FIELD), {"law_outlawed_dissent": -0.25, "law_censorship": -0.15,
                                           EXPERTS + "3": -0.05, EXPERTS + "4": -0.1, EXPERTS + "5": -0.15})
        for field in ("country_pv_ovs_cost_mult", "country_pv_ovo_cost_mult"):
            self.assertEqual({k: v for k, v in carriers(field).items() if k.startswith(EXPERTS)},
                             {EXPERTS + "3": -0.03, EXPERTS + "4": -0.04, EXPERTS + "5": -0.05})

    def test_one_value_reads_it(self):
        readers = [path.name for path, source in common_sources() for _ in re.findall(rf"modifier:{FIELD}\b", source)]
        self.assertEqual(readers, ["te_pa_actions_values.txt"])

    def test_it_is_registered_and_named(self):
        types = (ROOT / "common/modifier_type_definitions/te_pa_actions_modifier_types.txt").read_text(
            encoding="utf-8-sig")
        body = types.split(f"\n{FIELD} = {{")[1]
        self.assertIn("script_only = yes", body)
        self.assertIn("color = bad", body)
        names = loc("localization/english/te_modifiers_l_english.yml")
        self.assertIn(FIELD, names)
        self.assertIn(FIELD + "_desc", names)


if __name__ == "__main__":
    unittest.main()
