"""Execute the budget allocation script offline and check chart reconciliation.

This verifies math and wiring, not the game's GUI renderer or weekly_profit
accounting. See docs/systems/budget_breakdown.md for the in-game checks.
"""
import json
from decimal import Decimal
from itertools import product
from pathlib import Path
import re
import unittest

from gui_test_helpers import _children, _strip_comments, _type_body, assert_wide_matches_narrow
from paradox_file_parser import ParadoxFileParser
from scripts.generators import gen_budget_breakdown as gen
from scripts.generators import gen_te_systems_window as window_gen
from test_cultural_hegemony_share import entries

ROOT = Path(__file__).resolve().parent


class BudgetHarness:
    def __init__(self, *, levels=None, production=2800, usage=1400, administration=39000, civil=50000, total=70000, private_construction=0, charges=None, military_fields=None, military_buildings=(), space_program=0, air_bases=0, seat=0, seat_goods=None, sectors=0, losses=0, first_week=False, owned=1):
        parser = ParadoxFileParser()
        self.values = {}
        for name in ("te_budget_values.txt", "te_budget_generated_values.txt"):
            text = (ROOT / "common/script_values" / name).read_text(encoding="utf-8-sig")
            self.values.update({key: val for key, _, val in entries(parser.parse_object(parser.tokenize("{" + text + "}"))[0])})
        self.levels = levels if levels is not None else {"institution_schools": 3, "institution_national_bank": 2}
        self.production = Decimal(production)
        self.building_definitions = json.loads((ROOT / "vanilla_parsed/common/buildings.json").read_text())
        # A mod building (common/buildings/extra_buildings.txt), not in vanilla's snapshot.
        self.building_definitions.setdefault("building_space_program", ["=", {"building_group": ["=", "bg_monuments"]}])
        self.building_definitions.setdefault("building_air_base", ["=", {"building_group": ["=", "bg_government"]}])
        self.scopes = {"total": Decimal(total), "institution_usage": Decimal(usage), "private_construction": Decimal(private_construction)}
        for key, _, getters in gen.EXPENSE:
            self.scopes.update({f"{key}_{i}": Decimal(0) for i in range(len(getters))})
        self.scopes.update({key: Decimal(0) for key in gen.MILITARY_FIELDS})
        self.scopes.update({key: Decimal(value) for key, value in (military_fields or {}).items()})
        for side in ("income", "expense"):
            self.scopes.update({"open_" + node.key: Decimal(0) for node, _ in gen.walk(gen.tree(side)) if node.children})
        self.scopes["civil_0"] = Decimal(civil)
        for key, value in (charges or {}).items():
            self.scopes[f"{key}_0"] = Decimal(value)
        self.buildings = [("building_government_administration", -Decimal(administration)), ("building_university", Decimal(-11000)),
                          *((key, -Decimal(cost)) for key, cost in military_buildings)]
        if space_program:
            self.buildings.append(("building_space_program", -Decimal(space_program)))
        if air_bases:
            self.buildings.append(("building_air_base", -Decimal(air_bases)))
        if sectors:
            self.buildings.append(("building_construction_sector", -Decimal(sectors)))
        self.first_week, self.owned = first_week, Decimal(str(owned))
        self.scopes["government_losses_0"] = Decimal(losses)
        # The building's deficit, and what each purchase is estimated at (seat_goods).
        self.scopes["seat_actual"] = Decimal(seat)
        for name, *_ in gen.SEAT_PURCHASES:
            self.scopes[f"seat_{name}_actual"] = Decimal((seat_goods or {}).get(name, 0))
        # A state holds at most one building of a type; here each building
        # stands in a state of its own, which is what `b:<type>` reads.
        self.states = [{key: profit} for key, profit in self.buildings]
        self.scopes["administration_actual"] = self("administration_actual")
        self.scopes["space_program_actual"] = self("space_program_actual")
        self.scopes["air_base_actual"] = self("air_base_actual")
        self.scopes["first_week_losses_actual"] = self("first_week_losses_actual")
        self.scopes["seat_scale"] = self("seat_scale")
        self.scopes["institution_levels"] = self("institution_levels")
        self.scopes["institution_pool"] = self("institution_pool")
        for branch in ("army", "navy"):
            self.scopes[branch + "_support_actual"] = self(branch + "_support_actual")
        self.scopes["positive_total"] = self("expense_positive_total")

    def __call__(self, name):
        if name.startswith(("income_", "expense_")):
            self.side = name.split("_")[0]
        return self.block(self.values["te_budget_" + name])

    def operand(self, item, context=None):
        if isinstance(item, (dict, list)):
            return self.block(item, context=context)
        if item.startswith("scope:"):
            key = item[6:]
            if key.startswith("positive_") and key != "positive_total":
                return self(key[9:] + "_positive")
            if key.startswith("row_") and key not in self.scopes and key != "row_slot":
                # The amount the section binds once a frame, before every
                # value that reads it (section()'s outermost list context).
                return self(f"{self.side}_{key[4:]}")
            return self.scopes[key]
        if item == "produced_bureaucracy":
            return self.production
        if item == "investment":
            return Decimal(self.levels[context])
        if item == "weekly_profit":
            return context[1]
        if item == "country_ownership_fraction":
            return self.owned
        if re.fullmatch(r"-?[\d.]+", item):
            return Decimal(item)
        assert item.startswith("te_budget_"), item
        return self(item[10:])

    def limit(self, node, context=None):
        results = []
        for key, op, value in entries(node):
            if key == "has_institution":
                results.append(value in self.levels)
            elif key == "has_global_variable":
                assert value == "te_budget_first_week", value
                results.append(self.first_week)
            elif key == "any_scope_state":
                (building, _, body), = entries(value)
                results.append(any(self.limit(body, (building[2:], state[building[2:]]))
                                   for state in self.states if building[2:] in state))
            elif key == "exists" and value.startswith("b:"):
                results.append(value[2:] in context)  # context: a state
            elif key == "exists":
                assert value.startswith("scope:"), value
                results.append(value[6:] in self.scopes)
            elif key == "is_building_type":
                results.append(context[0] == value)
            elif key == "is_building_group":
                results.append(self.building_definitions[context[0]][1]["building_group"][1] == value)
            elif key == "OR":
                results.append(any(self.limit({k: [op, v]}, context) for k, op, v in entries(value)))
            elif key == "NOT":
                results.append(not self.limit(value, context))
            else:
                left, right = self.operand(key, context), self.operand(value, context)
                results.append({">": left > right, ">=": left >= right, "=": left == right}[op])
            if not results[-1]:
                return False  # a limit stops at its first false line, so an `exists` guard holds
        return all(results)

    def block(self, node, acc=Decimal(0), context=None):
        for key, _, value in entries(node):
            if key == "limit":
                continue
            if key == "if":
                limit = next(v for k, _, v in entries(value) if k == "limit")
                if self.limit(limit, context):
                    acc = self.block(value, acc, context)
            elif key == "every_scope_state":
                limit = next(v for k, _, v in entries(value) if k == "limit")
                for state in self.states:
                    if self.limit(limit, state):
                        acc = self.block(value, acc, state)
            elif key.startswith("b:"):
                acc = self.block(value, acc, (key[2:], context[key[2:]]))
            elif key.startswith("institution:"):
                acc = self.block(value, acc, key[12:])
            else:
                operand = self.operand(value, context)
                if key == "value":
                    acc = operand
                elif key == "add":
                    acc += operand
                elif key == "subtract":
                    acc -= operand
                elif key == "multiply":
                    acc *= operand
                elif key == "divide":
                    acc /= operand
                elif key == "min":
                    acc = max(acc, operand)
                elif key == "max":
                    acc = min(acc, operand)
                else:
                    raise AssertionError(f"Unsupported operation: {key}")
        return acc


class BudgetAllocationTests(unittest.TestCase):
    def test_values_read_zero_without_the_panels_scopes(self):
        # #1310: the institution-pool child was evaluated once with none of the
        # parent's AddScope values set. Every value that reads a passed scope
        # must guard it with `exists` and read 0, not an unset scope.
        h = BudgetHarness()
        h.scopes = {}
        for name in ("administration_cost", "space_program_cost", "air_base_cost", "institution_pool", "seat_scale", "seat_art_cost", "first_week_losses", "first_week_note"):
            with self.subTest(name=name):
                self.assertEqual(h(name), 0)

    def test_requested_example(self):
        h = BudgetHarness()
        self.assertEqual(h("administration_actual"), 39000)
        self.assertEqual(h("institution_pool"), 19500)
        self.assertEqual(h("expense_institution_schools"), 11700)
        self.assertEqual(h("expense_institution_national_bank"), 7800)
        self.assertEqual(h("expense_administration"), 19500)
        self.assertEqual(h("expense_civil"), 11000)

    def test_bureaucracy_shortage_never_overallocates(self):
        h = BudgetHarness(usage=4200)
        self.assertEqual(h("institution_pool"), 39000)
        self.assertEqual(h("expense_administration"), 0)

    def test_zero_production_and_no_institutions_keep_general_administration(self):
        for kwargs in ({"production": 0}, {"levels": {}}, {"levels": {"institution_schools": 0}}, {"usage": 0}):
            with self.subTest(kwargs=kwargs):
                h = BudgetHarness(**kwargs)
                self.assertEqual(h("institution_pool"), 0)
                self.assertEqual(h("expense_administration"), 39000)

    def test_wage_change_limits_allocation_to_current_civil_total(self):
        h = BudgetHarness(civil=20000)
        self.assertEqual(h("administration_cost"), 20000)
        self.assertEqual(h("expense_civil"), 0)
        self.assertEqual(h("institution_pool"), 10000)

    def test_changed_level_changes_the_split(self):
        h = BudgetHarness(levels={"institution_schools": 2, "institution_national_bank": 3})
        self.assertEqual(h("expense_institution_schools"), 7800)
        self.assertEqual(h("expense_institution_national_bank"), 11700)

    def test_all_institutions_share_the_same_pool(self):
        h = BudgetHarness(levels=dict.fromkeys(gen.institutions(), 1))
        self.assertAlmostEqual(h("allocated_institutions"), h("institution_pool"))
        self.assertAlmostEqual(h("allocated_institutions") + h("expense_administration"), h("administration_cost"))

    def test_signed_totals_reconcile_and_positive_charts_normalize(self):
        for civil, total in ((50000, 70000), (50000, 25000), (0, 0)):
            h = BudgetHarness(civil=civil, total=total)
            keys = [key for key, _ in gen.categories("expense")]
            self.assertAlmostEqual(sum(h("expense_" + k) for k in keys), total)
            # Every group closed: only the top-level pies can be drawn (the
            # rest sit under their group's hidden container), and between two
            # of them lie only the closed group's empty slices.
            last, running = Decimal(0), Decimal(0)
            for i, (node, ancestors) in enumerate(gen.walk(gen.tree("expense"))):
                running += h(f"expense_{node.key}_slice")
                if ancestors:
                    continue
                cumulative = h(f"expense_cum_{i}")
                self.assertGreaterEqual(cumulative, last)
                self.assertLessEqual(cumulative, 1)
                self.assertAlmostEqual(cumulative, running / max(h.scopes["positive_total"], Decimal("0.001")))
                last = cumulative
            self.assertEqual(last, 1 if h("expense_positive_total") else 0)

    def test_negative_income_adjustments_are_preserved_in_list(self):
        h = BudgetHarness()
        h.scopes.update({key: Decimal(0) for key, _, _ in gen.INCOME})
        h.scopes.update(total=Decimal(70), income_tax=Decimal(100), additional=Decimal(-30))
        h.scopes["positive_total"] = h("income_positive_total")
        self.assertEqual(h("income_additional"), -30)
        self.assertEqual(h("income_additional_share"), 0)
        self.assertEqual(h("income_income_tax_share"), 1)
        self.assertEqual(h("income_other"), 0)

    def test_simultaneous_journal_costs_are_separate_without_double_counting(self):
        h = BudgetHarness(civil=0, administration=0, total=18000,
                          charges={"additional": 18000, "banking": 7000, "covert": 4000,
                                   "culture": 3000, "un": 2500, "nuclear": 1000})
        for key, value in (("banking", 7000), ("covert", 4000), ("culture", 3000), ("un", 2500), ("nuclear", 1000), ("additional", 500)):
            self.assertEqual(h("expense_" + key), value)
            self.assertEqual(h("expense_" + key + "_share"), Decimal(value) / 18000)
        self.assertEqual(h("expense_other"), 0)
        self.assertEqual(sum(h("expense_" + key) for key, _ in gen.categories("expense")), 18000)

    def test_space_program_moves_from_civil_buildings_to_space_race(self):
        # Civil getters cover administration 39000, a university 11000 and the
        # Space Program 8000. The debris-clearance charge is 500.
        h = BudgetHarness(civil=58000, total=58500, space_program=8000, charges={"additional": 500, "space": 500})
        self.assertEqual(h("space_program_actual"), 8000)
        self.assertEqual(h("expense_space"), 8500)
        self.assertEqual(h("expense_civil"), 11000)
        self.assertEqual(h("expense_additional"), 0)
        self.assertEqual(h("expense_programmes"), 8500)
        self.assertEqual(h("expense_other"), 0)
        self.assertEqual(sum(h("expense_" + key) for key, _ in gen.categories("expense")), 58500)

    def test_space_program_never_takes_more_than_civil_after_administration(self):
        h = BudgetHarness(civil=41000, total=41000, space_program=8000)
        self.assertEqual(h("administration_cost"), 39000)
        self.assertEqual(h("space_program_cost"), 2000)
        self.assertEqual(h("expense_space"), 2000)
        self.assertEqual(h("expense_civil"), 0)

    def test_air_bases_move_from_civil_buildings_to_a_row_under_military(self):
        """Owner, 2026-12-29. Civil getters cover administration 39000, a university 11000 and the bases 6000."""
        h = BudgetHarness(civil=56000, total=56000, air_bases=6000)
        self.assertEqual(h("expense_air_bases"), 6000)
        self.assertEqual(h("expense_military"), 6000)
        self.assertEqual(h("expense_military_adjustment"), 0)
        self.assertEqual(h("expense_civil"), 11000)
        self.assertEqual(h("expense_other"), 0)
        self.assertIn("air_bases", [node.key for node, parents in gen.walk(gen.tree("expense"))
                                    if parents and parents[-1].key == "military"])

    def test_the_two_buildings_moved_never_take_more_than_civil_holds(self):
        h = BudgetHarness(civil=41000, total=41000, space_program=1500, air_bases=6000)
        self.assertEqual(h("space_program_cost"), 1500)
        self.assertEqual(h("air_base_cost"), 500)
        self.assertEqual(h("expense_civil"), 0)

    def test_the_seats_purchases_move_to_the_rows_of_the_systems_they_serve(self):
        """Owner, 2027-01-01. Civil getters cover administration 39000, a university 11000 and the Seat's 10000,
        of which 9500 is goods: its wages stay in Other Civil Buildings."""
        goods = {"deterrent": 4000, "program": 1000, "art": 500, "event": 1500, "shelters": 300, "station": 700,
                 "launches": 600, "haze": 900}
        h = BudgetHarness(civil=60000, total=62000, seat=10000, seat_goods=goods,
                          charges={"additional": 2000, "nuclear": 1500, "climate": 200})
        for key, value in (("nuclear", 6500), ("culture", 2000), ("nuclear_taboo", 300), ("space", 1300),
                           ("climate", 1100), ("civil", 11500), ("additional", 300), ("other", 0)):
            self.assertEqual(h("expense_" + key), value, key)
        self.assertEqual(sum(h("expense_" + key) for key, _ in gen.categories("expense")), 62000)

    def test_the_seats_rows_never_take_more_than_it_cost_or_civil_holds(self):
        goods = {"deterrent": 6000, "art": 2000}
        h = BudgetHarness(civil=54000, total=54000, seat=4000, seat_goods=goods)
        self.assertEqual((h("expense_nuclear"), h("expense_culture"), h("expense_civil")), (3000, 1000, 11000))
        h = BudgetHarness(civil=41000, total=41000, seat=8000, seat_goods=goods)
        self.assertEqual((h("expense_nuclear"), h("expense_culture"), h("expense_civil")), (1500, 500, 0))

    def first_week(self, **kwargs):
        h = BudgetHarness(**{"total": 70000, "civil": 50000, "sectors": 30000, "first_week": True, **kwargs})
        h.side = "expense"
        h.scopes["row_other"] = h("expense_other")
        return h("expense_government_losses"), h("expense_other"), h("first_week_note")

    def test_first_week_losses_leave_other_expenses_for_their_own_row(self):
        # 20,000 of the total has no row; the sectors lost more, or less, than that.
        self.assertEqual(self.first_week(), (20000, 0, 0))
        self.assertEqual(self.first_week(sectors=15000), (15000, 5000, 1))
        self.assertEqual(self.first_week(owned=0.5, sectors=20000), (10000, 10000, 1))
        # A total below the rows is not made up for.
        self.assertEqual(self.first_week(total=45000), (0, -5000, 0))

    def test_first_week_losses_end_with_the_week_or_the_engines_own_figure(self):
        self.assertEqual(self.first_week(first_week=False), (0, 20000, 0))
        self.assertEqual(self.first_week(losses=12000), (12000, 8000, 0))

    def test_first_week_line_needs_a_sector_the_country_owns(self):
        self.assertEqual(self.first_week(sectors=0), (0, 20000, 0))
        self.assertEqual(self.first_week(owned=0), (0, 20000, 0))

    def test_no_space_program_leaves_space_race_to_its_charges(self):
        h = BudgetHarness(civil=50000, total=50300, charges={"additional": 300, "space": 300})
        self.assertEqual(h("expense_space"), 300)
        self.assertEqual(h("expense_civil"), 11000)
        self.assertEqual(h("expense_additional"), 0)

    def test_source_refunds_preserve_signed_amounts_and_do_not_become_other_costs(self):
        h = BudgetHarness(civil=0, administration=0, total=3000,
                          charges={"additional": 3000, "banking": -1000, "covert": 4000})
        self.assertEqual(h("expense_banking"), -1000)
        self.assertEqual(h("expense_banking_share"), 0)
        self.assertEqual(h("expense_covert_share"), 1)
        self.assertEqual(h("expense_additional"), 0)
        self.assertEqual(h("expense_other"), 0)

    def test_attributed_receipts_leave_only_unattributed_additional_income(self):
        h = BudgetHarness()
        h.scopes.update({key: Decimal(0) for key, _, _ in gen.INCOME})
        h.scopes.update(total=Decimal(2000), additional=Decimal(2000), un=Decimal(1200), reserve=Decimal(700))
        self.assertEqual(h("income_un"), 1200)
        self.assertEqual(h("income_reserve"), 700)
        self.assertEqual(h("income_additional"), 100)
        self.assertEqual(h("income_other"), 0)

    def test_private_construction_is_removed_once_and_totals_reconcile(self):
        h = BudgetHarness(civil=0, administration=0, total=50000, private_construction=30000,
                          charges={"construction": 50000, "military": 30000})
        self.assertEqual(h("expense_construction"), 20000)
        self.assertEqual(h("expense_other"), 0)
        self.assertEqual(sum(h("expense_" + key) for key, _ in gen.categories("expense")), 50000)
        self.assertEqual(h("expense_construction_share"), Decimal('0.4'))
        self.assertNotIn("investment", [key for key, _, _ in gen.INCOME])

    def test_empty_groups_have_no_display_rows(self):
        h = BudgetHarness(civil=0, administration=0, total=0)
        nodes = list(gen.walk(gen.tree("expense")))
        h.scopes.update({"subtree_" + node.key: h("expense_" + node.key + "_subtree_rows") for node, _ in nodes})
        self.assertEqual(h("expense_display_count"), 0)
        self.assertTrue(all(h("expense_" + node.key + "_visible") == 0 for node, _ in nodes))

    def test_military_branch_breakdowns_reconcile_wages_goods_and_ship_costs(self):
        h = BudgetHarness(civil=0, administration=0, total=20500,
                          charges={"military": 10000},
                          military_fields={"army_total": 10000, "army_goods": 4000,
                                           "navy_total": 6000, "navy_goods": 2000})
        h.scopes.update(military_1=Decimal(6000), military_2=Decimal(500),
                        military_3=Decimal(3000), military_4=Decimal(1000))
        for key, expected in (("army_wages", 6000), ("army_materials", 4000), ("army", 10000),
                              ("navy_wages", 4000), ("navy_materials", 6000), ("navy", 10000),
                              ("military_adjustment", 500), ("military", 20500)):
            self.assertEqual(h("expense_" + key), expected)
        self.assertEqual(h("expense_other"), 0)

    def test_screenshot_barracks_wages_are_not_subtracted_from_logistics_upkeep(self):
        # Rounded tooltip amounts: barracks wages are a separate country cost,
        # not part of the Army Logistics Center's weekly operating deficit.
        h = BudgetHarness(civil=0, administration=0, total=64773,
                          charges={"military": 23523, "shipping": 1560},
                          military_fields={"army_total": 18600, "navy_total": 2690},
                          military_buildings=(("building_barrack", 0),
                                              ("building_army_logistics_center", 30860),
                                              ("building_naval_administration", 2690),
                                              ("building_naval_logistics_center", 3743),
                                              ("building_naval_fortification", 3130)))
        h.scopes.update(military_1=Decimal(35500), military_4=Decimal(4190))
        self.assertEqual(h("expense_army_wages"), 18600)
        self.assertEqual(h("expense_army_materials"), 30860)
        self.assertEqual(h("expense_army"), 49460)
        self.assertEqual(h("expense_navy_materials"), 11063)
        self.assertEqual(h("expense_navy"), 13753)
        self.assertEqual(h("expense_military"), 63213)
        self.assertEqual(h("expense_shipping"), 1560)
        self.assertEqual(h("expense_military_adjustment"), 0)
        self.assertEqual(h("expense_other"), 0)

    def test_logistics_and_fortifications_belong_to_branch_support_not_other(self):
        # Modern branch goods getters return zero despite £8,470 of goods in
        # the military total. Support also includes £590 of logistics wages.
        h = BudgetHarness(civil=0, administration=0, total=15390,
                          charges={"military": 4340},
                          military_fields={"army_total": 2040, "navy_total": 1710},
                          military_buildings=(("building_barrack", 2040),
                                              ("building_army_logistics_center", 4640),
                                              ("building_naval_administration", 1710),
                                              ("building_naval_logistics_center", 2880),
                                              ("building_naval_fortification", 1540)))
        h.scopes.update(military_1=Decimal(8470), military_4=Decimal(2580))
        self.assertEqual(h("army_support_actual"), 4640)
        self.assertEqual(h("navy_support_actual"), 4420)
        self.assertEqual(h("expense_army_materials"), 4640)
        self.assertEqual(h("expense_army"), 6680)
        self.assertEqual(h("expense_navy_materials"), 7000)
        self.assertEqual(h("expense_navy"), 8710)
        self.assertEqual(h("expense_military_adjustment"), 0)
        self.assertEqual(h("expense_other"), 0)
        h.scopes["positive_total"] = h("expense_positive_total")
        h.scopes.update(open_military=Decimal(1), open_army=Decimal(1), open_navy=Decimal(1))
        self.assertEqual(h("expense_army_materials_slice"), 4640)
        self.assertAlmostEqual(h("expense_army_materials_share"), Decimal(4640) / 15390)

    def test_already_covered_branch_buildings_are_excluded_from_support(self):
        for actual in (0, 9000, 10000, 12500):
            with self.subTest(actual=actual):
                h = BudgetHarness(civil=0, administration=0, total=16000,
                                  charges={"military": 16000},
                                  military_fields={"army_total": 10000, "army_goods": 4000,
                                                   "navy_total": 6000, "navy_goods": 2000},
                                  military_buildings=(("building_barrack", actual),
                                                      ("building_conscription_center", actual),
                                                      ("building_naval_administration", actual)))
                self.assertEqual(h("army_support_actual"), 0)
                self.assertEqual(h("navy_support_actual"), 0)
                self.assertEqual(h("expense_army_wages"), 6000)
                self.assertEqual(h("expense_army_materials"), 4000)
                self.assertEqual(h("expense_navy_materials"), 2000)
                self.assertEqual(h("expense_military_adjustment"), 0)
                self.assertEqual(h("expense_other"), 0)

    def test_support_cost_is_independent_of_branch_wage_forecast(self):
        for wages in (0, 1000, 10000):
            h = BudgetHarness(civil=0, administration=0, total=wages + 500,
                              charges={"military": wages + 500},
                              military_fields={"army_total": wages},
                              military_buildings=(("building_army_logistics_center", 500),))
            self.assertEqual(h("expense_army_wages"), wages)
            self.assertEqual(h("expense_army_materials"), 500)
            self.assertEqual(h("expense_military_adjustment"), 0)
            self.assertEqual(h("expense_other"), 0)

    def test_only_branch_buildings_with_operating_deficits_are_attributed(self):
        h = BudgetHarness(military_buildings=(("building_army_logistics_center", -500),
                                               ("building_barrack", 5000),
                                               ("building_conscription_center", 3000),
                                               ("building_arms_industry", 10000)))
        self.assertEqual(h("army_support_actual"), 0)
        self.assertEqual(h("navy_support_actual"), 0)
        self.assertEqual(h("administration_actual"), 39000)

    def test_group_totals_equal_children_without_double_counting(self):
        h = BudgetHarness(charges={"military": 10000, "shipping": 1500, "additional": 800,
                                   "banking": -200, "covert": 1000})
        h.scopes.update({key: Decimal(100) for key, _, _ in gen.INCOME})
        for side in ("income", "expense"):
            for node, _ in gen.walk(gen.tree(side)):
                if node.children:
                    self.assertAlmostEqual(h(side + "_" + node.key),
                                           sum(h(side + "_" + child.key) for child in node.children))
            self.assertAlmostEqual(sum(h(side + "_" + node.key) for node in gen.tree(side)), h.scopes["total"])

    def test_every_expansion_state_partitions_positive_leaf_amounts(self):
        h = BudgetHarness(charges={"military": 15000, "additional": 800, "banking": -200, "covert": 1000},
                          military_fields={"army_total": 7000, "army_goods": 2000, "navy_total": 3000, "navy_goods": 1000},
                          military_buildings=(("building_barrack", 7000), ("building_army_logistics_center", 3000),
                                              ("building_naval_administration", 3000), ("building_naval_fortification", 2000)))
        h.scopes.update({key: Decimal(100) for key, _, _ in gen.INCOME})
        for side in ("income", "expense"):
            nodes = list(gen.walk(gen.tree(side)))
            # The other side's bound amounts share some keys (pacts, other).
            h.scopes = {key: value for key, value in h.scopes.items() if not key.startswith(("row_", "subtree_", "rank_", "active_"))}
            groups = [node for node, _ in nodes if node.children]
            total = h(side + "_positive_total")
            h.scopes["positive_total"] = total
            leaves = sum(max(h(side + "_" + node.key), 0) for node, _ in nodes if not node.children)
            self.assertAlmostEqual(total, leaves)
            for state in product((0, 1), repeat=len(groups)):
                h.scopes.update({"open_" + node.key: Decimal(value) for node, value in zip(groups, state)})
                h.scopes.update({"row_" + node.key: h(side + "_" + node.key) for node, _ in nodes})
                h.scopes.update({"subtree_" + node.key: h(side + "_" + node.key + "_subtree_rows") for node, _ in nodes})
                def sorted_visible(siblings):
                    # Stable descending sort at each level, then preorder.
                    for item in sorted(siblings, key=lambda item: -h(side + "_" + item.key)):
                        if not h(side + "_" + item.key + "_active"):
                            continue
                        yield item.key
                        if item.children and h.scopes["open_" + item.key]:
                            yield from sorted_visible(item.children)
                ordered = list(sorted_visible(gen.tree(side)))
                self.assertEqual(h(side + "_display_count"), len(ordered))
                h.scopes.update({"rank_" + node.key: h(side + "_" + node.key + "_display_rank") for node, _ in nodes})
                h.scopes.update({"active_" + node.key: h(side + "_" + node.key + "_visible") for node, _ in nodes})
                for rank, key in enumerate(ordered):
                    # Exactly the row of that rank fills each slot.
                    h.scopes["row_slot"] = Decimal(rank)
                    self.assertEqual([node.key for node, _ in nodes if h(side + "_" + node.key + "_in_slot")], [key])
                    self.assertEqual(h(side + "_" + key + "_cached_amount"), h(side + "_" + key))
                h.scopes["row_slot"] = Decimal(len(ordered))
                self.assertEqual([node.key for node, _ in nodes if h(side + "_" + node.key + "_in_slot")], [])
                self.assertEqual({node.key for node, _ in nodes if h(side + "_" + node.key + "_visible")}, set(ordered))
                slices = []
                for node, ancestors in nodes:
                    visible = all(h.scopes["open_" + p.key] for p in ancestors)
                    visible = visible and (not node.children or not h.scopes["open_" + node.key])
                    actual = h(side + "_" + node.key + "_slice")
                    self.assertEqual(actual, h(side + "_" + node.key + "_positive") if visible else 0)
                    slices.append(actual)
                self.assertAlmostEqual(sum(slices), total)
                self.assertEqual(h(side + "_cum_" + str(len(nodes) - 1)), 1)
                # A pie whose groups are all open draws to the sum of every
                # slice up to it, as when each pie re-summed them; another's
                # container is hidden (test_hidden_pies_and_rows_sit_under_their_group).
                running = Decimal(0)
                for i, (node, ancestors) in enumerate(nodes):
                    running += slices[i]
                    if all(h.scopes["open_" + p.key] for p in ancestors):
                        expected = min(max(running / max(total, Decimal("0.001")), Decimal(0)), Decimal(1))
                        self.assertAlmostEqual(h(side + "_cum_" + str(i)), expected)

    def test_zero_net_group_keeps_cost_and_refund_accessible(self):
        h = BudgetHarness(civil=0, administration=0, total=0, charges={"banking": -1000, "covert": 1000})
        self.assertEqual(h("expense_programmes"), 0)
        self.assertEqual(h("expense_programmes_active"), 1)
        self.assertEqual(h("expense_programmes_slice"), 1000)
        self.assertEqual(h("expense_programmes_share"), 1)
        h.scopes["open_programmes"] = Decimal(1)
        self.assertEqual(h("expense_programmes_slice"), 0)
        self.assertEqual(h("expense_banking_slice"), 0)
        self.assertEqual(h("expense_covert_slice"), 1000)
        self.assertEqual(h("expense_banking_active"), 1)
        self.assertEqual(h("expense_positive_total"), 1000)

    def test_parent_collapse_hides_previously_open_descendants(self):
        h = BudgetHarness(civil=0, administration=0, total=10000, charges={"military": 10000},
                          military_fields={"army_total": 10000, "army_goods": 4000})
        h.scopes["open_army"] = Decimal(1)
        self.assertEqual(h("expense_army_wages_slice"), 0)
        self.assertEqual(h("expense_military_slice"), 10000)
        h.scopes["open_military"] = Decimal(1)
        self.assertEqual(h("expense_military_slice"), 0)
        self.assertEqual(h("expense_army_slice"), 0)
        self.assertEqual(h("expense_army_wages_slice"), 6000)
        self.assertEqual(h("expense_army_materials_slice"), 4000)


class BudgetWiringTests(unittest.TestCase):
    def test_generated_values_are_current(self):
        self.assertEqual((ROOT / "common/script_values/te_budget_generated_values.txt").read_text(encoding="utf-8-sig"), gen.generated_values())
        self.assertEqual((ROOT / "gui/te_budget_generated_charts.gui").read_text(encoding="utf-8-sig"), gen.generated_gui())
        self.assertEqual((ROOT / "common/modifier_type_definitions/te_budget_generated_types.txt").read_text(encoding="utf-8-sig"), gen.generated_source_types())

    def test_every_recurring_source_has_an_exact_registered_mirror(self):
        parser = ParadoxFileParser()
        modifiers = {}
        for path in (ROOT / "common/static_modifiers").glob("*.txt"):
            obj = parser.parse_object(parser.tokenize("{" + path.read_text(encoding="utf-8-sig") + "}"))[0]
            modifiers.update({key: dict((k, v) for k, _, v in entries(block)) for key, _, block in entries(obj)})
        definitions = parser.parse_object(parser.tokenize("{" + gen.generated_source_types() + "}"))[0]
        definitions = {key: block for key, _, block in entries(definitions)}
        assigned = set()
        for side, groups in gen.SOURCES.items():
            native = gen.NATIVE[side]
            for key, (_, names) in groups.items():
                mirror = gen.source_type(side, key)
                self.assertEqual(dict((k, v) for k, _, v in entries(definitions[mirror]))["script_only"], "yes")
                for name in names:
                    self.assertNotIn(name, assigned)
                    assigned.add(name)
                    self.assertEqual(modifiers[name][mirror], modifiers[name][native], name)
                    self.assertEqual(sum(k.startswith("country_te_budget_") for k in modifiers[name]), 1, name)
        # The debug cheat remains unattributed. Newly added monetary modifiers
        # must deliberately join a source category rather than silently lumping.
        monetary = {key for key, block in modifiers.items() if "country_expenses_add" in block or "country_tax_income_add" in block}
        self.assertEqual(monetary - assigned, {"cheaty"})

    def test_an_event_cost_twin_is_charged_beside_its_program(self):
        # A `<program>_cost` modifier holds only the unit expense, so it charges
        # nothing unless script adds it with a multiplier, for as long as the
        # program runs. "Buy power from abroad" (repeatable_events.80.c) added
        # its program alone until #1616: free, and better than the blackouts
        # on every line but authority.
        events = (ROOT / "events/repeatable_events.txt").read_text(encoding="utf-8-sig")
        for program, days in (("re_sbsp_reserves", "short_modifier_time"), ("re_sbsp_imports", "normal_modifier_time")):
            with self.subTest(program=program):
                self.assertIn(f"add_modifier = {{ name = {program} days = {days} }}\n"
                              f"\t\tadd_modifier = {{ name = {program}_cost days = {days} multiplier = sv_money_flow_event_modest }}\n",
                              events)

    def test_mirror_lines_read_as_breakdown_labels(self):
        # A source modifier's tooltip lists the mirror beside its native field,
        # and no modifier-type key hides it. So the mirror prints the native
        # line's figure in the same format and is named as a label: the playtest
        # read "£+11570607.7 Government Expenses" over "£+11570607.74 Colonial
        # Development: Weekly Expenses" as a second charge.
        parser = ParadoxFileParser()
        definitions = parser.parse_object(parser.tokenize("{" + gen.generated_source_types() + "}"))[0]
        definitions = {key: dict((k, v) for k, _, v in entries(block)) for key, _, block in entries(definitions)}
        vanilla = json.loads((ROOT / "vanilla_parsed/common/modifier_types.json").read_text())
        loc = (ROOT / "localization/english/te_budget_l_english.yml").read_text(encoding="utf-8-sig")
        for side, groups in gen.SOURCES.items():
            native = {k: v[1] for k, v in vanilla[gen.NATIVE[side]][1].items()}
            for key, (label, _) in groups.items():
                mirror = gen.source_type(side, key)
                self.assertEqual(definitions[mirror]["decimals"], native["decimals"], mirror)
                self.assertEqual(definitions[mirror]["prefix"], native["prefix"], mirror)
                self.assertEqual(definitions[mirror]["color"], "neutral", mirror)
                # A short tag (GUI audit BNK-21): the line sits beside the native one.
                self.assertIn(f' {mirror}:0 "Breakdown: {label}"\n', loc)
                desc = re.search(rf'^ {mirror}_desc:0 "(.*)"$', loc, re.M).group(1)
                self.assertIn(f"${gen.NATIVE[side]}$ line already includes this amount", desc)

    def test_source_rows_show_the_applied_source_breakdown(self):
        for side in ("income", "expense"):
            chart = gen.chart(side)
            for key in gen.SOURCES[side]:
                self.assertIn(f'tooltip = "te_budget_chart_source_{side}_{key}_tt"', chart)
                loc = (ROOT / "localization/english/te_budget_l_english.yml").read_text(encoding="utf-8-sig")
                self.assertIn(f"GetPlayer.GetModifier.GetDescFor('{gen.source_type(side, key)}')", loc)

    def test_pie_follows_reverse_cumulative_order_without_bar(self):
        for side in ("income", "expense"):
            chart = gen.chart(side)
            found = re.findall(rf"ScriptValue\('te_budget_{side}_cum_(\d+)'\)", chart)
            expected = [str(i) for i in reversed(range(len(list(gen.walk(gen.tree(side))))))]
            self.assertEqual(found, expected)
            self.assertNotIn("progressbar =", chart)
            self.assertEqual(chart.count('framesize = { 128 128 }'), len(expected))

    def test_sorted_rows_use_flow_slots_instead_of_expression_vectors(self):
        from scripts.analysis.check_gui_lint import bare_vector_expressions
        gui = gen.generated_gui()
        self.assertEqual(bare_vector_expressions(gui), [])
        for side in ("income", "expense"):
            chart = gen.chart(side)
            keys = [node.key for node, _ in gen.walk(gen.tree(side))]
            self.assertIn(f"type te_budget_{side}_list_root = flowcontainer", chart)
            self.assertIn(f"type te_budget_{side}_slot_root = flowcontainer", chart)
            self.assertNotIn("position =", chart)
            slots = re.findall(r"AddScope\('row_slot', MakeScopeValue\('\(CFixedPoint\)(\d+)'\)\)", chart)
            self.assertEqual(slots, [str(i) for i in range(len(keys))])
            for key in keys:
                self.assertIn(f"te_budget_{side}_row_{key} = {{}}", chart)
                self.assertIn(f"te_budget_{side}_{key}_in_slot", chart)
                self.assertIn(f"te_budget_{side}_{key}_display_rank", gen.section(side))

    def test_expansion_controls_and_cached_visibility_share_the_same_state(self):
        for side in ("income", "expense"):
            chart, context = gen.chart(side), gen.section(side)
            for node, _ in gen.walk(gen.tree(side)):
                self.assertIn(f"AddScope('active_{node.key}', MakeScopeValue(TopScope.ScriptValue('te_budget_{side}_{node.key}_visible')))", context)
                if node.children:
                    state = gen.flag(side, node.key)
                    self.assertIn(f"GetVariableSystem.Toggle('{state}')", chart)
                    self.assertIn(f"AddScope('open_{node.key}', MakeScopeValue(Select_CFixedPoint(GetVariableSystem.Exists('{state}'), '(CFixedPoint)1', '(CFixedPoint)0')))", context)

    def test_both_public_headers_exclude_the_transfer(self):
        for side, getter in (("income", "PredictWeeklyIncome"), ("expense", "GetWeeklyExpenses")):
            scope = gen.scope(side)
            self.assertIn(f"Subtract_CFixedPoint(GetPlayer.{getter}, GetPlayer.GetInvestmentIncome)", scope)
            self.assertIn("TopScope.ScriptValue('te_budget_total')", gen.section(side))

    def test_budget_tab_is_always_available(self):
        gui = (ROOT / "gui/budget_panel.gui").read_text(encoding="utf-8-sig")
        self.assertIn("te_tab_buttons_six = {", gui)
        self.assertIn("InformationPanel.SelectTab('te_breakdown')", gui)
        # the tab's body: its header with the "?", then the panel
        self.assertIn("te_budget_breakdown_tab_body = {}", gui)
        self.assertNotIn("te_budget_breakdown_panel = {}", gui)

    def test_nested_chart_math_uses_passed_values_without_building_scans(self):
        values = gen.generated_values()
        self.assertNotIn("every_scope_building", values)
        self.assertIn("value = scope:institution_pool", values)
        self.assertIn("value = scope:positive_total", values)
        for branch in ("army", "navy"):
            self.assertIn(f"AddScope('{branch}_support_actual', MakeScopeValue(GetPlayer.MakeScope.ScriptValue('te_budget_{branch}_support_actual')))", gen.scope("expense"))
            self.assertTrue(f"add = scope:{branch}_support_actual" in values, f"{branch} support must use its cached sum")


class PerFrameWorkTest(unittest.TestCase):
    """What the tab reads every frame (late_game_performance.md § "The Budget
    Breakdown tab"): each amount once, in the section's list context; every
    value read per row, per slice or per slot reads that bound amount."""

    PER_ROW = ("_positive", "_active", "_share", "_cached_amount", "_in_slot", "_display_rank", "_slice", "_visible", "_subtree_rows")

    def test_no_per_row_value_recomputes_an_amount(self):
        parser = ParadoxFileParser()
        values = {key: json.dumps(val) for key, _, val in entries(parser.parse_object(parser.tokenize("{" + gen.generated_values() + "}"))[0])}
        for side in ("income", "expense"):
            amounts = {f"te_budget_{side}_{node.key}" for node, _ in gen.walk(gen.tree(side))}
            for name, body in values.items():
                if not name.startswith(f"te_budget_{side}_"):
                    continue
                if name.endswith(self.PER_ROW) or re.search(r"_cum_\d+$", name):
                    with self.subTest(name=name):
                        self.assertEqual(set(re.findall(r'"(te_budget_\w+)"', body)) & amounts, set())

    def test_hidden_pies_and_rows_sit_under_their_group(self):
        for side in ("income", "expense"):
            chart = gen.chart(side)
            pie = _type_body(chart, f"te_budget_{side}_charts")
            slot = _type_body(chart, f"te_budget_{side}_slot_root")
            position = {node.key: i for i, (node, _) in enumerate(gen.walk(gen.tree(side)))}
            for node, ancestors in gen.walk(gen.tree(side)):
                with self.subTest(side=side, key=node.key):
                    for body, mark in ((pie, f"ScriptValue('te_budget_{side}_cum_{position[node.key]}')"),
                                       (slot, f"te_budget_{side}_row_{node.key} = {{}}")):
                        at = body.index(mark)
                        # The flags of the containers still open at the mark,
                        # outermost first, are exactly its groups'.
                        opened = []
                        for match in re.finditer(r"[{}]|GetVariableSystem\.Exists\('(\w+)'\)", body[:at]):
                            if match.group(0) == "{":
                                opened.append(None)
                            elif match.group(0) == "}":
                                opened.pop()
                            elif opened and opened[-1] is None and re.search(r"visible = \"\[$", body[:match.start()]):
                                opened[-1] = match.group(1)
                        self.assertEqual([f for f in opened if f], [gen.flag(side, p.key) for p in ancestors])

    def test_slots_past_the_top_level_rows_wait_behind_one_test(self):
        for side in ("income", "expense"):
            body = _type_body(gen.chart(side), f"te_budget_{side}_list_root")
            top = len(gen.tree(side))
            gate = f"visible = \"[GreaterThan_CFixedPoint(TopScope.ScriptValue('te_budget_{side}_root_cached_count'), '(CFixedPoint){top}')]\""
            self.assertEqual(body.count(gate), 2)  # the slot of rank `top`, and the container around it and the rest
            self.assertLess(body.index("flowcontainer = {"), body.index(f"MakeScopeValue('(CFixedPoint){top}')"))
            self.assertGreater(body.index("flowcontainer = {"), body.index(f"MakeScopeValue('(CFixedPoint){top - 1}')"))


class BuildingLookupTest(unittest.TestCase):
    """The four building sums look up each type in each state (`b:<type>`)
    instead of walking every building of the country, which cost 1.76 s of a
    13.9 s profile of the tab (late_game_performance.md § "The Budget
    Breakdown tab"). The lookup is the walk's sum only while its types are
    every member of the group the walk selected."""

    SELECTED = {
        "te_budget_administration_actual": {"building_government_administration"},
        "te_budget_space_program_actual": {"building_space_program"},
        "te_budget_first_week_losses_actual": {"building_construction_sector"},
        "te_budget_army_support_actual": {"group:bg_army_logistics_center"},
        "te_budget_navy_support_actual": {"group:bg_naval_fortification", "group:bg_naval_logistics_center"},
    }

    @classmethod
    def setUpClass(cls):
        parser = ParadoxFileParser()
        text = (ROOT / "common/script_values/te_budget_values.txt").read_text(encoding="utf-8-sig")
        cls.values = {key: val for key, _, val in entries(parser.parse_object(parser.tokenize("{" + text + "}"))[0])}
        groups = {key: body[1]["building_group"][1] for key, body in
                  json.loads((ROOT / "vanilla_parsed/common/buildings.json").read_text()).items()
                  if isinstance(body[1], dict) and "building_group" in body[1]}
        for path in sorted((ROOT / "common/buildings").glob("*.txt")):
            obj = parser.parse_object(parser.tokenize("{" + path.read_text(encoding="utf-8-sig") + "}"))[0]
            for key, _, body in entries(obj):
                if isinstance(body, dict) and "building_group" in body:
                    groups[key.split(":")[-1]] = body["building_group"][1]
        parents = {}
        for path in sorted((ROOT / "common/building_groups").glob("*.txt")):
            obj = parser.parse_object(parser.tokenize("{" + path.read_text(encoding="utf-8-sig") + "}"))[0]
            for key, _, body in entries(obj):
                if isinstance(body, dict) and "parent_group" in body:
                    parents[key.split(":")[-1]] = body["parent_group"][1]
        for key, body in json.loads((ROOT / "vanilla_parsed/common/building_groups.json").read_text()).items():
            if isinstance(body[1], dict) and "parent_group" in body[1]:
                parents.setdefault(key, body[1]["parent_group"][1])
        cls.groups, cls.parents = groups, parents

    def members(self, group):
        def within(g):
            while g:
                if g == group:
                    return True
                g = self.parents.get(g)
            return False
        return {key for key, g in self.groups.items() if within(g)}

    def looked_up(self, name):
        text = json.dumps(self.values[name])
        self.assertNotIn("every_scope_building", text)
        return set(re.findall(r'"b:(building_\w+)"', text))

    def test_each_sum_looks_up_every_building_of_its_selection(self):
        for name, selected in self.SELECTED.items():
            with self.subTest(name=name):
                expected = set()
                for item in selected:
                    expected |= self.members(item[6:]) if item.startswith("group:") else {item}
                self.assertTrue(expected)
                self.assertEqual(self.looked_up(name), expected)

    def test_a_state_walk_sums_each_buildings_deficit_once(self):
        h = BudgetHarness(administration=0, military_buildings=(("building_naval_fortification", 300),
                                                                ("building_naval_logistics_center", 200),
                                                                ("building_naval_fortification", 100),
                                                                ("building_army_logistics_center", 50),
                                                                ("building_army_logistics_center", -40)))
        h.states = [{"building_government_administration": Decimal(-1000), "building_naval_fortification": Decimal(-300),
                     "building_naval_logistics_center": Decimal(-200), "building_army_logistics_center": Decimal(-50)},
                    {"building_government_administration": Decimal(-500), "building_naval_fortification": Decimal(-100),
                     "building_army_logistics_center": Decimal(40), "building_university": Decimal(-9000)},
                    {}]
        self.assertEqual(h("administration_actual"), 1500)
        self.assertEqual(h("navy_support_actual"), 600)
        self.assertEqual(h("army_support_actual"), 50)
        self.assertEqual(h("space_program_actual"), 0)


class SeatOfGovernmentTest(unittest.TestCase):
    """SEAT_PURCHASES restates what the building's method and purchase modifiers buy; hold the two together."""

    MODIFIERS = {
        "art": ("te_seat_art_purchase",), "event": ("te_seat_event_purchase", "te_seat_event_art_purchase"),
        "deterrent": ("te_seat_nuclear_purchase",),
        "program": ("te_seat_program_purchase", "te_seat_program_steel_purchase"),
        "shelters": ("te_seat_shelter_purchase",), "station": ("te_seat_station_purchase",),
        "launches": ("te_seat_launch_purchase",), "haze": ("te_seat_haze_purchase", "te_seat_haze_fuel_purchase"),
    }

    def test_a_sets_goods_are_what_its_modifiers_buy(self):
        method = (ROOT / "common/production_methods/te_seat_of_government_pms.txt").read_text(encoding="utf-8-sig")
        lines = {g: float(n) for g, n in re.findall(r"^\s*goods_input_(\w+)_add = ([\d.]+)", method, re.M)}
        text = (ROOT / "common/static_modifiers/extra_modifiers.txt").read_text(encoding="utf-8-sig")
        purchases = set(re.findall(r"^(te_seat_\w+_purchase) = \{", text, re.M))
        self.assertEqual(purchases, {m for names in self.MODIFIERS.values() for m in names},
                         "a new purchase needs a SEAT_PURCHASES line, or the Breakdown leaves it in Other Civil Buildings")
        self.assertEqual({name for name, *_ in gen.SEAT_PURCHASES}, set(self.MODIFIERS))
        for name, row, _, variable, goods in gen.SEAT_PURCHASES:
            with self.subTest(name=name):
                bought = {}
                for modifier in self.MODIFIERS[name]:
                    body = re.search(rf"^{modifier} = \{{(.*?)^\}}", text, re.M | re.S).group(1)
                    for good, factor in re.findall(r"goods_input_(\w+)_mult = ([\d.]+)", body):
                        bought[good] = bought.get(good, 0) + lines[good] * float(factor)
                self.assertEqual(bought, {g: float(n) for g, n in goods.items()})
                self.assertIn(row, gen.SOURCES["expense"])
                effects = (ROOT / "common/scripted_effects/te_seat_of_government_effects.txt").read_text(encoding="utf-8-sig")
                self.assertRegex(effects, rf"set_variable = \{{ name = {variable} value = (?!yes)\w+ \}}")
                self.assertIn(f"remove_variable = {variable}\n", effects)


LAYOUT = ROOT / "gui/te_budget_breakdown.gui"


def _loc():
    out = {}
    for path in sorted((ROOT / "localization/english").glob("*.yml")):
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r'\s+([\w.\-]+):\d*\s*"(.*)"\s*$', line)
            if m:
                out[m.group(1)] = m.group(2)
    return out


class BreakdownTooltipTest(unittest.TestCase):
    """GUI audit BNK-17 to BNK-19 (2026-10-27): each row's hover is about that
    row, and the rules are said once, in How the Breakdown Works."""

    @classmethod
    def setUpClass(cls):
        cls.loc = _loc()
        cls.gui = gen.generated_gui()

    def rows(self, side):
        for node, _ in gen.walk(gen.tree(side)):
            body = self.gui[self.gui.index(f"type te_budget_{side}_row_{node.key} = flowcontainer {{"):]
            yield node, body[:body.index("\n\t}")]

    def test_every_row_has_its_own_hover(self):
        for side in ("income", "expense"):
            for node, body in self.rows(side):
                with self.subTest(side=side, row=node.key):
                    self.assertNotIn("te_budget_chart_row_tt", body)
                    template = gen.TOOLTIP_TEMPLATES[side].get(node.key)
                    tip = re.search(r'tooltip = "(\w+)"', body.split("blockoverride")[0])
                    if template and not node.children:
                        # vanilla's graph, on the amount as the Overview has it
                        self.assertIsNone(tip)
                        self.assertIn(f'using = {template} }}', body)
                    else:
                        self.assertIsNotNone(tip)
                        self.assertIn(tip.group(1), self.loc)
                    # style rule 3 (owner, 2026-10-30): no row's label is underlined
                    self.assertNotIn("tooltippable", body)
                    self.assertNotIn("label_format", body)
        self.assertNotIn("te_budget_chart_row_tt", self.loc)

    def test_templates_are_the_overviews_own(self):
        panel = (ROOT / "gui/budget_panel.gui").read_text(encoding="utf-8-sig")
        for side in ("income", "expense"):
            for key, template in gen.TOOLTIP_TEMPLATES[side].items():
                with self.subTest(side=side, row=key):
                    self.assertIn(f"using = {template}\n", panel)

    def test_source_rows_end_on_their_sources(self):
        for side in ("income", "expense"):
            for key in gen.SOURCES[side]:
                tip = self.loc[f"te_budget_chart_source_{side}_{key}_tt"]
                with self.subTest(side=side, source=key):
                    self.assertTrue(tip.endswith(f"GetDescFor('{gen.source_type(side, key)}')]"), tip)
                    self.assertNotIn("\\n\\n", tip)
        banking = self.loc["te_budget_chart_source_expense_banking_tt"]
        self.assertIn("ScriptValue('banking_external_surrender_purchase_display')", banking)
        self.assertIn("banking_external_sterilization_charge", gen.SOURCES["expense"]["banking"][1])
        self.assertIn("banking_external_import_charge", gen.SOURCES["expense"]["banking"][1])

    def test_an_institution_goes_by_its_own_countrys_name(self):
        """The row and its tooltip read the institution's dynamic name (owner, 2027-01-01: "e.g. OSHA for USA")."""
        names = gen.institution_names()
        self.assertGreaterEqual(len(names), 19)
        path = ROOT / "common/customizable_localization/te_institution_names_generated_custom_loc.txt"
        self.assertEqual(path.read_text(encoding="utf-8-sig"), gen.generated_names())
        gui = (ROOT / "gui/te_budget_generated_charts.gui").read_text(encoding="utf-8-sig")
        loc = (ROOT / "localization/english/te_budget_l_english.yml").read_text(encoding="utf-8-sig")
        for key in names:
            with self.subTest(institution=key):
                name = f"[GetPlayer.GetCustom('{gen.name_loc(key)}')]"
                self.assertIn(f'raw_text = "{name}"', gui)
                self.assertNotIn(f'text = "{key}"', gui)
                self.assertIn(f'te_budget_chart_{key}_tt:0 "#b {name}#!', loc)

    def test_every_institution_name_read_exists(self):
        """GetCustom of a name that isn't there shows nothing and logs nothing."""
        known = {gen.name_loc(key) for key in gen.institution_names()}
        for path in (ROOT / "localization/english").glob("*.yml"):
            used = set(re.findall(r"GetCustom\('(te_institution_name_\w+)'\)", path.read_text(encoding="utf-8-sig")))
            self.assertEqual(used - known, set(), path.name)

    def test_institution_rows_give_their_share_and_the_group_the_pool(self):
        for key in gen.institutions():
            tip = self.loc[f"te_budget_chart_{key}_tt"]
            with self.subTest(institution=key):
                self.assertIn(f"te_budget_expense_{key}", tip)
                self.assertNotIn("te_budget_administration_cost", tip)
                self.assertNotIn("×", tip)
        group = self.loc["te_budget_chart_administration_group_tt"]
        for figure in ("te_budget_administration_cost", "te_budget_produced_bureaucracy",
                       "GetInstitutionInvestmentBureaucracyCost", "te_budget_institution_pool"):
            self.assertIn(figure, group)
        self.assertIn('tooltip = "te_budget_chart_administration_group_tt"', self.gui)

    def test_short_generic_hovers(self):
        for key in ("pie_tt", "expand_tt", "group_tt"):
            self.assertLessEqual(len(self.loc["te_budget_chart_" + key]), 80, key)


class BreakdownHowItWorksTest(unittest.TestCase):
    """GUI audit BNK-20: How the Breakdown Works is subheaded notes in the
    generator's order, with no UI help the panel already shows."""

    def test_the_topics_are_drawn_in_order(self):
        gui = LAYOUT.read_text(encoding="utf-8-sig")
        drawn = re.findall(r'text = "te_budget_chart_(how_\w+)"', gui)
        expected = [k for sub, _, note, _ in gen.HOW_TOPICS for k in (sub, note)]
        self.assertEqual(drawn, expected)
        self.assertNotIn("te_budget_chart_how_text", gui)
        first = gui.index("te_budget_how_subheader = {", gui.index("type te_budget_breakdown_help_body"))
        self.assertRegex(gui[first:first + 200], r'blockoverride "subheader_margin" \{\}')

    def test_the_panel_is_its_two_sections(self):
        """The panel instances Income and Expenses, in that order and nothing
        else, so the full-screen layout can place each (spec
        2026-11-02-te-window-wide-mode § 7). How the Breakdown Works is the
        Help page (te_budget_breakdown_help_popup, on te_popup =
        help_budget_breakdown), which the "?" in the tab's header opens
        (te_budget_breakdown_tab_body; test_te_help_pages.py): the link that
        stood for it at the panel's foot is gone."""
        gui = _strip_comments(LAYOUT.read_text(encoding="utf-8-sig"))
        panel = _children(_type_body(gui, "te_budget_breakdown_panel"))
        self.assertEqual([name for kind, name, _ in panel if kind != "property"],
                         ["te_budget_income_section", "te_budget_expense_section"])
        self.assertNotIn("te_budget_sec_how", gui)
        self.assertNotIn("te_budget_chart_how_open", gui)
        self.assertIn('text = "te_budget_chart_how_sub_admin"', _type_body(gui, "te_budget_breakdown_help_body"))

    def test_the_tab_body(self):
        """te_budget_breakdown_tab_body: the frame for the header (the tab's name
        and the "?"), the panel in its layout block, no gate, no entry and no
        Open Journal Entry. The Budget panel and the window mount it."""
        gui = _strip_comments(LAYOUT.read_text(encoding="utf-8-sig"))
        self.assertRegex(gui, r"(?m)^\ttype te_budget_breakdown_tab_body = te_system_tab_frame \{")
        body = _children(_type_body(gui, "te_budget_breakdown_tab_body"))
        overrides = {name: inner.strip() for kind, name, inner in body if kind == "blockoverride"}
        self.assertEqual(sorted(overrides), ["tab_content", "tab_header", "tab_open_journal"])
        self.assertEqual(overrides["tab_open_journal"], "")
        self.assertIn('text = "te_window_tab_budget_breakdown"', overrides["tab_header"])
        self.assertIn("GetVariableSystem.Set('te_popup', 'help_budget_breakdown')", overrides["tab_header"])
        self.assertRegex(overrides["tab_content"],
                         r'^block "te_budget_breakdown_tab_layout" \{\s*te_budget_breakdown_panel = \{\}\s*\}$')

    def test_no_ui_help(self):
        text = " ".join(note for _, _, _, note in gen.HOW_TOPICS)
        for gone in ("Click the arrow", "largest to smallest", "colors stay fixed", "palette"):
            self.assertNotIn(gone, text)


class BreakdownWidthBudgetTest(unittest.TestCase):
    """GUI audit BNK-20: the Breakdown is on the house ladder (rows 17,
    subheadings 20), and its cells hold their text at that size. Units as
    test_banking_layout.WidthBudgetTest's: 10 a character at 20, scaled, plus
    10%."""

    @classmethod
    def setUpClass(cls):
        cls.gui = LAYOUT.read_text(encoding="utf-8-sig")
        cls.sizes = {m.group(1): int(m.group(2)) for m in re.finditer(
            r"template te_budget_fontsize_(\w+) \{\s*fontsize = (\d+)", cls.gui)}

    def per_char(self, font):
        return 10.0 / 20 * self.sizes[font] * 1.1

    def test_the_ladder(self):
        self.assertEqual(self.sizes, {"row": 17, "heading": 20})
        row = self.gui[self.gui.index("type te_budget_chart_row"):self.gui.index("type te_budget_how_subheader")]
        self.assertNotIn("fontsize_medium", row)
        self.assertEqual(row.count("using = te_budget_fontsize_row"), 3)
        note = self.gui[self.gui.index("type te_budget_how_note"):self.gui.index("type te_budget_breakdown_panel")]
        self.assertIn("using = te_budget_fontsize_row", note)
        self.assertIn("using = te_budget_fontsize_heading",
                      self.gui[self.gui.index("type te_budget_how_subheader"):self.gui.index("type te_budget_how_note")])

    def test_the_row_adds_up(self):
        row = self.gui[self.gui.index("type te_budget_chart_row"):self.gui.index("type te_budget_how_subheader")]
        width = int(re.search(r"minimumsize = \{ (\d+) 28 \}", row).group(1))
        label = int(re.search(r'block "label_width" \{ minimumsize = \{ (\d+) 28 \}', row).group(1))
        self.assertEqual(label, gen.LABEL_WIDTH)
        toggle = int(re.search(r"widget = \{ size = \{ (\d+) 28 \}", row).group(1))
        swatch = int(re.search(r"icon = \{\s*size = \{ (\d+) \d+ \}", row).group(1))
        amount, share = (int(w) for w in re.findall(r"textbox = \{\s*size = \{ (\d+) 28 \}", row))
        cells = [0, toggle, swatch, label, amount, share]   # the indent is 0 at depth 0
        spacing = int(re.search(r"spacing = (\d+)", row).group(1))
        self.assertEqual(sum(cells) + spacing * (len(cells) - 1), width)
        self.assertLessEqual(width, 520)

    def test_amounts_and_shares_fit(self):
        row = self.gui[self.gui.index("type te_budget_chart_row"):self.gui.index("type te_budget_how_subheader")]
        amount, share = (int(w) for w in re.findall(r"textbox = \{\s*size = \{ (\d+) 28 \}", row))
        # the widest a weekly amount prints (|D: three digits, a decimal and a unit) and a share
        self.assertLessEqual(len("-£999.9M") * self.per_char("row"), amount)
        self.assertLessEqual(len("100.0%") * self.per_char("row"), share)

    def test_most_labels_fit_one_line(self):
        """The label wraps (multiline), so a long institution name does not
        elide; the row's own labels fit one line at depth 1."""
        loc = _loc()
        vanilla = json.loads((ROOT / "vanilla_parsed/localization_english.json").read_text(encoding="utf-8"))
        vanilla = dict(vanilla) if not isinstance(vanilla, dict) else vanilla
        for side in ("income", "expense"):
            for node, ancestors in gen.walk(gen.tree(side)):
                if node.key.startswith("institution_"):
                    continue
                text = loc.get(node.label) or vanilla.get(node.label)
                self.assertIsNotNone(text, node.label)
                text = re.sub(r"\[[^\]]*\]|#\w+ |#!|\$\w+\$", "", text)
                with self.subTest(label=node.label):
                    self.assertLessEqual(len(text) * self.per_char("row"), gen.LABEL_WIDTH - 14 * len(ancestors))


class WideLayoutTest(unittest.TestCase):
    """te_budget_breakdown_wide_sections, the window's full-screen Budget
    Breakdown (spec 2026-11-02-te-window-wide-mode § 7): income and expenses
    side by side, on two columns. The registry mounts it in the tab body's
    layout block, in place of the panel, whose root carries no gate."""

    def test_the_columns(self):
        columns = assert_wide_matches_narrow(self, "te_budget_breakdown_wide_sections",
                                             layout=("te_budget_breakdown_tab_body", "te_budget_breakdown_tab_layout"),
                                             composers={"te_budget_breakdown_panel"})
        self.assertEqual(columns, [
            ["te_budget_income_section"],
            ["te_budget_expense_section"]])

    def test_the_window_mounts_it_full_screen(self):
        tab = next(t for t in window_gen.TABS if t.key == "budget_breakdown")
        self.assertEqual((tab.body, tab.layout, tab.wide),
                         ("te_budget_breakdown_tab_body", "te_budget_breakdown_tab_layout",
                          "te_budget_breakdown_wide_sections"))
        panel = _children(_strip_comments(_type_body(LAYOUT.read_text(encoding="utf-8-sig"),
                                                     "te_budget_breakdown_panel")))
        self.assertFalse([k for kind, k, _ in panel if kind == "property" and k in ("visible", "datacontext")])


if __name__ == "__main__":
    unittest.main()
