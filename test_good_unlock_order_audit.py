"""Unit tests for good_unlock_order_audit (#2363).

The audit flags a consumer of a good that unlocks in an earlier technology era
than the good's first open producer. The fixture tests write a throwaway mod
tree and run the real `load_state` merge over it; the last class holds the mod
itself clean and shows that the fault #2344 fixed by hand would be flagged.

Run: python3 -m pytest test_good_unlock_order_audit.py -q
"""
from __future__ import annotations

import contextlib
import io
import os
import tempfile
import textwrap
import unittest

import good_unlock_order_audit as goa

REPO = os.path.dirname(os.path.abspath(__file__))

_TECHS = "\n".join(f"tech_{n} = {{ era = era_{n} }}" for n in range(1, 13))
_GOODS = "widgets = { cost = 10 }\niron = { cost = 10 }\n"
_GROUPS = """
pmg_widget_works = { production_methods = { pm_widgets } }
pmg_iron_mine = { production_methods = { pm_iron } }
pmg_user = { production_methods = { pm_user_basic pm_user } }
"""
_BUILDINGS = """
building_widget_works = {
    unlocking_technologies = { tech_5 }
    production_method_groups = { pmg_widget_works }
}
building_iron_mine = { production_method_groups = { pmg_iron_mine } }
building_user = { production_method_groups = { pmg_user } }
"""
_PMS = """
pm_widgets = { building_modifiers = { workforce_scaled = { goods_output_widgets_add = 10 } } }
pm_iron = { building_modifiers = { workforce_scaled = { goods_output_iron_add = 10 } } }
pm_user_basic = { building_modifiers = { workforce_scaled = { goods_input_iron_add = 5 } } }
"""


def _user(gates: str = "unlocking_technologies = { tech_5 }", comment: str = "") -> str:
    return (f"pm_user = {{{comment}\n    {gates}\n"
            "    building_modifiers = { workforce_scaled = { goods_input_widgets_add = 5 } }\n}\n")


class _Tree:
    """A temp mod tree with no vanilla under it."""

    def __init__(self, **files: str):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        texts = {
            "technology/technologies": _TECHS, "goods": _GOODS, "production_method_groups": _GROUPS,
            "buildings": _BUILDINGS, "production_methods": _PMS + _user(),
        }
        texts.update(files)
        for rel, text in texts.items():
            path = os.path.join(self.root, "common", rel, "test.txt")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(textwrap.dedent(text))

    def audit(self) -> goa.AuditResult:
        return goa.audit(goa.load_state(self.root, vanilla_data={}), mod_path=self.root)

    def close(self):
        self._tmp.cleanup()


class _Case(unittest.TestCase):
    def audit(self, **files: str) -> goa.AuditResult:
        tree = _Tree(**files)
        self.addCleanup(tree.close)
        return tree.audit()

    def flags(self, **files: str) -> list[tuple]:
        return [(f.kind, f.consumer, f.good, f.era, f.producer_era) for f in self.audit(**files).flags]

    def pms(self, gates: str, extra: str = "", comment: str = "") -> list[tuple]:
        return self.flags(production_methods=_PMS + extra + _user(gates, comment))


class ProductionMethodTests(_Case):
    def test_a_consumer_of_the_producers_era_passes(self):
        result = self.audit()
        self.assertEqual(result.flags, [])
        self.assertEqual(result.producer_eras["widgets"], (5, "`pm_widgets` in `building_widget_works`"))
        self.assertEqual(result.producer_eras["iron"][0], 1)
        self.assertEqual((result.goods_checked, result.consumers_checked), (2, 2))

    def test_a_consumer_an_era_early_is_flagged(self):
        self.assertEqual(self.pms("unlocking_technologies = { tech_4 }"),
                         [("early_consumer", "pm_user", "widgets", 4, 5)])

    def test_an_ungated_consumer_counts_from_era_1(self):
        self.assertEqual(self.pms(""), [("early_consumer", "pm_user", "widgets", 1, 5)])

    def test_every_listed_technology_is_needed(self):
        self.assertEqual(self.pms("unlocking_technologies = { tech_2 tech_6 }"), [])

    def test_the_buildings_technology_counts(self):
        buildings = _BUILDINGS.replace("building_user = {", "building_user = {\n unlocking_technologies = { tech_7 }")
        self.assertEqual(self.flags(buildings=buildings, production_methods=_PMS + _user("")), [])

    def test_a_buildings_potential_counts(self):
        buildings = _BUILDINGS.replace(
            "building_user = {",
            "building_user = {\n potential = { owner = { has_technology_researched = tech_5 } }")
        self.assertEqual(self.flags(buildings=buildings, production_methods=_PMS + _user("")), [])

    def test_an_or_counts_as_its_earliest_branch_and_a_negation_as_nothing(self):
        for potential, era in (
            ("OR = { has_technology_researched = tech_3 has_technology_researched = tech_9 }", 3),
            ("OR = { has_technology_researched = tech_9 is_player = yes }", 1),
            ("NOT = { has_technology_researched = tech_9 }", 1),
        ):
            buildings = _BUILDINGS.replace("building_user = {", f"building_user = {{\n potential = {{ {potential} }}")
            with self.subTest(potential):
                self.assertEqual(self.flags(buildings=buildings, production_methods=_PMS + _user("")),
                                 [("early_consumer", "pm_user", "widgets", era, 5)])

    def test_a_law_gate_takes_the_earliest_law(self):
        laws = "law_late = { unlocking_technologies = { tech_6 } }\nlaw_early = { unlocking_technologies = { tech_2 } }\n"
        self.assertEqual(self.flags(laws=laws, production_methods=_PMS + _user("unlocking_laws = { law_late }")), [])
        self.assertEqual(
            self.flags(laws=laws, production_methods=_PMS + _user("unlocking_laws = { law_late law_early }")),
            [("early_consumer", "pm_user", "widgets", 2, 5)])

    def test_an_unlocking_method_gate_takes_the_earliest_method_of_the_building(self):
        groups = _GROUPS.replace("pm_user_basic pm_user", "pm_user_basic pm_user_late pm_user")
        late = "pm_user_late = { unlocking_technologies = { tech_8 } }\n"
        gates = "unlocking_production_methods = { pm_user_late pm_not_in_this_building }"
        self.assertEqual(self.flags(production_method_groups=groups, production_methods=_PMS + late + _user(gates)), [])
        gates = "unlocking_production_methods = { pm_user_late pm_user_basic }"
        self.assertEqual(self.flags(production_method_groups=groups, production_methods=_PMS + late + _user(gates)),
                         [("early_consumer", "pm_user", "widgets", 1, 5)])

    def test_a_method_is_judged_in_its_earliest_building(self):
        groups = _GROUPS + "pmg_user_two = { production_methods = { pm_user } }\n"
        buildings = _BUILDINGS + (
            "building_user_two = {\n unlocking_technologies = { tech_9 }\n"
            " production_method_groups = { pmg_user_two }\n}\n")
        result = self.audit(production_method_groups=groups, buildings=buildings,
                            production_methods=_PMS + _user("unlocking_technologies = { tech_3 }"))
        self.assertEqual([(f.era, f.where) for f in result.flags], [(3, ["building_user"])])

    def test_a_negative_input_is_not_a_consumer(self):
        pms = _PMS + "pm_user = { building_modifiers = { workforce_scaled = { goods_input_widgets_add = -5 } } }\n"
        self.assertEqual(self.flags(production_methods=pms), [])

    def test_a_method_behind_a_principle_is_not_judged(self):
        result = self.audit(production_methods=_PMS + _user("unlocking_principles = { principle_x }"))
        self.assertEqual(result.flags, [])
        self.assertEqual(result.not_judged, [("widgets", "pm_user", 1, 5)])


class ProducerTests(_Case):
    def closed(self, line: str) -> list[tuple]:
        buildings = _BUILDINGS.replace("building_widget_works = {", "building_widget_works = {\n " + line)
        return self.flags(buildings=buildings)

    def test_a_unique_or_unbuildable_or_script_placed_building_is_not_an_open_producer(self):
        for line in ("unique = yes", "buildable = no", "potential = { has_building = building_widget_works }",
                     "building_group = bg_company_buildings",
                     "potential = { owner = { has_company = company_type:company_x } }"):
            with self.subTest(line):
                self.assertEqual(self.closed(line), [("no_open_producer", "pm_user", "widgets", 5, None)])

    def test_the_earliest_open_producer_sets_the_era(self):
        groups = _GROUPS + "pmg_second = { production_methods = { pm_widgets } }\n"
        buildings = _BUILDINGS + (
            "building_second = {\n unlocking_technologies = { tech_3 }\n production_method_groups = { pmg_second }\n}\n")
        result = self.audit(production_method_groups=groups, buildings=buildings)
        self.assertEqual(result.producer_eras["widgets"], (3, "`pm_widgets` in `building_second`"))

    def test_a_pass_through_building_neither_makes_nor_takes(self):
        hub = next(iter(goa.PASS_THROUGH))
        groups = _GROUPS + "pmg_hub = { production_methods = { pm_hub } }\n"
        buildings = _BUILDINGS + f"{hub} = {{ production_method_groups = {{ pmg_hub }} }}\n"
        pms = _PMS + _user() + (
            "pm_hub = { building_modifiers = { workforce_scaled = "
            "{ goods_output_widgets_add = 1 goods_input_widgets_add = 1 } } }\n")
        result = self.audit(production_method_groups=groups, buildings=buildings, production_methods=pms)
        self.assertEqual(result.producer_eras["widgets"][0], 5)
        self.assertEqual(result.flags, [])

    def test_a_flagship_consumer_takes_its_earliest_companys_era(self):
        buildings = _BUILDINGS.replace("building_user = {", "building_user = {\n building_group = bg_company_buildings")
        companies = (
            "company_a = { building_types = { building_user } "
            "attainable = { has_technology_researched = tech_6 } }\n"
            "company_b = { building_types = { building_user } "
            "attainable = { has_technology_researched = tech_4 } }\n")
        self.assertEqual(self.flags(buildings=buildings, company_types=companies, production_methods=_PMS + _user("")),
                         [("early_consumer", "pm_user", "widgets", 4, 5)])
        # A company with no technology to ask for leaves the flagship undated.
        companies += "company_c = { building_types = { building_user } }\n"
        result = self.audit(buildings=buildings, company_types=companies, production_methods=_PMS + _user(""))
        self.assertEqual(result.flags, [])
        self.assertEqual(result.not_judged, [("widgets", "pm_user", 1, 5)])


class OtherConsumerTests(_Case):
    def test_units_options_and_ship_types_are_judged_by_their_own_technologies(self):
        body = "unlocking_technologies = { tech_2 }\n upkeep_modifier = { goods_input_widgets_add = 1 }"
        flags = self.flags(combat_unit_types=f"unit_x = {{ {body} }}\n",
                           mobilization_options=f"option_x = {{ {body} }}\n",
                           ship_types=f"ship_x = {{ {body} }}\n")
        self.assertEqual(sorted(f[1] for f in flags), ["option_x", "ship_x", "unit_x"])
        self.assertEqual({f[3:] for f in flags}, {(2, 5)})

    def test_a_ship_modification_takes_its_earliest_ship_types_era(self):
        ships = (
            "ship_old = { unlocking_technologies = { tech_3 } modifications = { slot = { mod_x } } }\n"
            "ship_new = { unlocking_technologies = { tech_8 } modifications = { slot = { mod_x mod_y } } }\n")
        mods = ("mod_x = { construction_goods = { goods_input_widgets_add = 1 } }\n"
                "mod_y = { construction_goods = { goods_input_widgets_add = 1 } }\n")
        result = self.audit(ship_types=ships, ship_modifications=mods)
        self.assertEqual([(f.consumer, f.era, f.where) for f in result.flags], [("mod_x", 3, ["ship_old"])])

    def test_an_option_that_asks_the_market_for_the_good_is_not_its_consumer(self):
        option = ("option_x = {\n possible = { market ?= { mg:widgets = { market_goods_sell_orders > 0 } } }\n"
                  " upkeep_modifier = { goods_input_widgets_add = 1 }\n}\n")
        self.assertEqual(self.flags(mobilization_options=option), [])
        self.assertEqual(self.flags(mobilization_options=option.replace("mg:widgets", "mg:iron")),
                         [("early_consumer", "option_x", "widgets", 1, 5)])

    def test_an_options_law_gate_in_possible_counts(self):
        laws = "law_x = { unlocking_technologies = { tech_6 } }\n"
        option = ("option_x = {\n possible = { OR = { has_law = law_type:law_x } }\n"
                  " upkeep_modifier = { goods_input_widgets_add = 1 }\n}\n")
        self.assertEqual(self.flags(laws=laws, mobilization_options=option), [])


class SuppressionTests(_Case):
    def test_a_tagged_comment_on_the_opening_line_suppresses(self):
        result = self.audit(production_methods=_PMS + _user(
            "", " # REVIEWED 2026-12-18 (good_unlock_order): imported until era 5"))
        self.assertEqual(len(result.flags), 1)
        self.assertEqual(result.flags[0].exemption["rationale"], "imported until era 5")
        self.assertFalse(result.failed)

    def test_a_plain_comment_does_not(self):
        result = self.audit(production_methods=_PMS + _user("", " # REVIEWED 2026-12-18: another audit's"))
        self.assertTrue(result.failed)

    def test_a_tag_that_suppresses_nothing_is_stale(self):
        result = self.audit(production_methods=_PMS + _user(
            "unlocking_technologies = { tech_5 }", " # REVIEWED 2026-12-18 (good_unlock_order): no longer early"))
        self.assertEqual(result.flags, [])
        self.assertEqual([(t.line, t.tag) for t in result.stale], [(5, "good_unlock_order")])
        self.assertTrue(result.failed)

    def test_a_vanilla_only_flag_is_listed_and_never_fails(self):
        tree = _Tree(production_methods="", production_method_groups="", buildings="", goods="")
        self.addCleanup(tree.close)
        source = _Tree(production_methods=_PMS + _user(""))
        self.addCleanup(source.close)
        state = goa.load_state(source.root, vanilla_data={})
        data = {et: state.get_data(et) or {} for et in goa.ENTITY_TYPES}
        result = goa.check(data, goa.scan_openers(tree.root))
        self.assertEqual([f.mod_relevant for f in result.flags], [False])
        self.assertFalse(result.failed)
        self.assertIn("## Vanilla-only (informational)\n\nThe consumer", goa.render_report(result))


class ReportAndCommandLineTests(_Case):
    def test_the_report_names_the_flag_and_the_producer(self):
        report = goa.render_report(self.audit(production_methods=_PMS + _user("unlocking_technologies = { tech_4 }")))
        self.assertIn(
            "- production method `pm_user` in `building_user` takes `widgets` from era 4; the first open "
            "producer comes in era 5 (`pm_widgets` in `building_widget_works`) "
            "(common/production_methods/test.txt:5)", report)
        self.assertIn("| `widgets` | 5 | `pm_widgets` in `building_widget_works` |", report)

    def test_strict_exits_1_on_a_flag_and_0_without(self):
        original = goa.load_state
        goa.load_state = lambda mod_path, vanilla_data=None: original(mod_path, vanilla_data={})
        self.addCleanup(setattr, goa, "load_state", original)
        for gates, code in (("unlocking_technologies = { tech_4 }", 1), ("unlocking_technologies = { tech_5 }", 0)):
            tree = _Tree(production_methods=_PMS + _user(gates))
            self.addCleanup(tree.close)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(goa.main(["--strict"], mod_path=tree.root), code)


class TheModTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        state = goa.load_state(REPO)
        cls.data = {et: state.get_data(et) or {} for et in goa.ENTITY_TYPES}
        cls.openers = goa.scan_openers(REPO)

    def test_the_mod_has_no_unreviewed_flag(self):
        result = goa.check(self.data, self.openers)
        self.assertEqual([f.message for f in result.failing if hasattr(f, "message")], [])
        self.assertEqual(result.stale, [])
        self.assertGreater(result.consumers_checked, 5000)
        self.assertGreater(result.goods_checked, 50)

    def test_advanced_materials_first_comes_from_the_fabricator_in_era_11(self):
        result = goa.check(self.data, self.openers)
        era, producer = result.producer_eras["advanced_materials"]
        self.assertEqual(era, 11)
        self.assertIn("building_advanced_material_fabricator", producer)

    def test_the_arcologies_of_2344_would_be_flagged(self):
        """Arcologies (era 10) took Advanced Materials (era 11) until #2344."""
        pms = dict(self.data["PMs"])
        op, body = pms["pm_public_housing_arcologies"]
        pms["pm_public_housing_arcologies"] = (
            op, {**body, "upkeep": ("=", {"goods_input_advanced_materials_add": ("=", "5")})})
        result = goa.check({**self.data, "PMs": pms}, self.openers)
        self.assertEqual(
            [(f.consumer, f.good, f.era, f.producer_era) for f in result.failing],
            [("pm_public_housing_arcologies", "advanced_materials", 10, 11)])


if __name__ == "__main__":
    unittest.main()
