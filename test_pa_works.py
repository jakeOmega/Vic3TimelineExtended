"""Private Actors' Build Works (private_actors.md § Build Works; the owner's brief of 2026-12-14, Feature 2, Mechanism
A): the verb sits in te_pa_act after the concession, its search and its placing are generated for every firm type, its
money comes from the firm's Funds (never below the reserve) and the investment pool (never more than half of it), the
level is placed by the two-call read-and-set behind the cap guard read again at the end, the headquarters' purchase is
paid back by a fixed-price good (the owner, 2026-12-14), and a works stops cleanly when the rule goes off, the firm
dissolves or the state changes hands."""
from __future__ import annotations

import re
import sys
import unittest

from test_private_actors_basis import ROOT, block, text

sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_pa_privatize as gen  # noqa: E402
import gen_private_actors as pa  # noqa: E402

EFFECTS = "common/scripted_effects/te_pa_wk_effects.txt"
TRIGGERS = "common/scripted_triggers/te_pa_wk_triggers.txt"
VALUES = "common/script_values/te_pa_wk_values.txt"
GEN_EFFECTS = str(gen.EFFECTS_OUT)
CORE = "common/scripted_effects/te_pa_core_effects.txt"
TRUST = "common/scripted_effects/te_pa_trust_effects.txt"
LOC = "localization/english/te_miscellaneous_l_english.yml"


def value(name: str) -> str:
    m = re.search(rf"^{name} = (\S+)$", text(VALUES), re.M)
    assert m, name
    return m.group(1)


class VerbTest(unittest.TestCase):
    def test_it_follows_the_concession_without_a_shortage_note(self):
        act = block(text(TRUST), "te_pa_act")
        at_cn = act.index("te_pa_do_open_concession = yes")
        at_wk = act.index("te_pa_can_works = yes")
        self.assertLess(at_cn, at_wk)
        self.assertIn("te_pa_do_works = yes", act[at_wk:at_wk + 80])
        self.assertNotIn("VERB = works", act)

    def test_goals_and_gates(self):
        trig = text(TRIGGERS)
        home = block(trig, "te_pa_wk_home_ok")
        abroad = block(trig, "te_pa_wk_abroad_ok")
        self.assertIn("var:te_pa_goal ?= 5", home)
        self.assertIn("te_pa_dv_ready = yes", home)
        for goal in (1, 3, 5):
            self.assertIn(f"var:te_pa_goal ?= {goal}", abroad)
        self.assertIn("te_pa_pv_scr", abroad)
        can = block(trig, "te_pa_can_works")
        for needle in ("NOT = { has_variable = te_pa_wk_end }", "te_pa_retrenching = no",
                       "te_pa_wait_over = { VAR = te_pa_wk_again }", "te_pa_private_ownership_ended = no"):
            self.assertIn(needle, can)

    def test_the_cap_guard(self):
        cap = block(text(TRIGGERS), "te_pa_wk_cap_ok")
        self.assertIn("can_construct_building = $B$", cap)
        self.assertIn("can_queue_building_levels = 1", cap)
        self.assertIn("te_pa_pz_f_max", cap)
        self.assertIn("te_pa_wk_cap_ok = { B = $B$ }", block(text(TRIGGERS), "te_pa_wk_site_ok"))
        # read again before the level is placed
        self.assertIn("te_pa_wk_cap_ok = { B = $B$ }", block(text(EFFECTS), "te_pa_wk_place_at"))

    def test_the_home_has_the_technology(self):
        # A firm started a level of Advanced Material Fabricator its home had not unlocked (the owner, 2026-12-16):
        # the cap guard asks the home for each unlocking technology, by a generated trigger a building type.
        cap = block(text(TRIGGERS), "te_pa_wk_cap_ok")
        self.assertIn("scope:te_pa_home ?= { te_pa_gen_bt_tech_$B$ = yes }", cap)
        # Issue #2739: create_building refuses a state whose owner lacks the technology ("must have invented"), so
        # a works abroad, read only against the home, was paid for and never placed. The site's owner is asked too.
        self.assertIn("owner = { te_pa_gen_bt_tech_$B$ = yes }", cap)
        gen_trig = text(str(gen.TRIGGERS_OUT))
        self.assertIn("te_pa_gen_bt_tech_building_advanced_material_fabricator = "
                      "{ has_technology_researched = modern_material_science }", gen_trig)
        named = set(re.findall(r"^te_pa_gen_bt_tech_(\w+) = ", gen_trig, re.M))
        placed = set(re.findall(r"te_pa_wk_place_at = \{ B = (\w+) ", text(GEN_EFFECTS)))
        self.assertTrue(placed)
        self.assertLessEqual(placed, named)


class MoneyTest(unittest.TestCase):
    def test_shares(self):
        self.assertEqual(value("te_pa_wk_funds_share"), "0.10")
        self.assertEqual(value("te_pa_wk_funds_share_restrained"), "0.15")
        self.assertEqual(value("te_pa_wk_pool_share"), "0.90")
        self.assertEqual(value("te_pa_wk_pool_cap_share"), "0.5")

    def test_paid_from_funds_above_reserve_and_half_the_pool_at_most(self):
        do = block(text(EFFECTS), "te_pa_do_works")
        self.assertIn("te_pa_wk_room_value >= te_pa_wk_funds_value", do)
        self.assertIn("investment_pool >= scope:te_pa_cn_firm.te_pa_wk_pool_need", do)
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_wk_funds_value USE = works }", do)
        self.assertIn("add_investment_pool = scope:te_pa_cn_firm.te_pa_wk_pool_debit", do)
        self.assertIn("subtract = te_pa_st_reserve_value", block(text(VALUES), "te_pa_wk_room_value"))
        # the pool is taken only once the Funds were spent
        self.assertLess(do.index("var:te_pa_spent ?= 1"), do.index("add_investment_pool"))

    def test_a_stop_gives_back_what_was_not_spent(self):
        stop = block(text(EFFECTS), "te_pa_wk_stop")
        self.assertIn("te_pa_wk_refund_funds_value", stop)
        self.assertIn("add_investment_pool = scope:te_pa_wk_back_firm.var:te_pa_wk_back_pool", stop)
        self.assertIn("VERB = 265", stop)


class MechanismATest(unittest.TestCase):
    def test_the_fixed_price_good_pays_the_purchase_back(self):
        goods = text("common/goods/timeline_extended_extra_goods.txt")
        good = block(goods, "works_investment")
        self.assertIn("fixed_price = yes", good)
        self.assertIn("tradeable = no", good)
        price = re.search(r"^TE_CONSTRUCTION_MARKET_SERVICES_PRICE = (\d+)",
                          text("common/script_values/te_construction_market_current_values.txt"), re.M).group(1)
        self.assertIn(f"cost = {price}", good)
        mods = text("common/static_modifiers/te_pa_modifiers.txt")
        self.assertIn("goods_input_construction_mult = 1", block(mods, "te_pa_wk_hq_input"))
        self.assertIn("goods_output_works_investment_mult = 1", block(mods, "te_pa_wk_hq_output"))

    def test_the_modifiers_scale_a_line_of_the_headquarters_method(self):
        # #2843: an _add goods modifier from script moves nothing, so the method carries a base the _mult ones scale
        base = re.search(r"^te_pa_wk_hq_base = (\S+)$", text(VALUES), re.M).group(1)
        method = block(text("common/production_methods/te_pa_works_pms.txt"), "pm_te_pa_works")
        self.assertIn(f"goods_input_construction_add = {base}", method)
        self.assertIn(f"goods_output_works_investment_add = {base}", method)
        self.assertIn("unscaled = {", method)
        self.assertIn("divide = te_pa_wk_hq_base", block(text(VALUES), "te_pa_wk_in_units"))
        # the engine runs a goods line at the staffed levels, so the units are over them, stored before they are read
        self.assertIn("value = var:te_pa_wk_staff", block(text(VALUES), "te_pa_wk_in_units"))
        self.assertIn("value = occupancy", block(text(VALUES), "te_pa_wk_staffed"))
        monthly = block(text(EFFECTS), "te_pa_wk_monthly")
        self.assertLess(monthly.index("name = te_pa_wk_staff value = scope:te_pa_wk_hq_b.te_pa_wk_staffed"),
                        monthly.index("value = te_pa_wk_in_units"))
        self.assertIn("value = te_pa_wk_in_units", block(text(VALUES), "te_pa_wk_out_units"))
        self.assertIn("pmg_te_pa_works", block(text("common/buildings/zz_te_build_works_injects.txt"),
                                               "INJECT:building_company_headquarter"))
        types = text("common/modifier_type_definitions/mod_entity_modifier_types.txt")
        for name in ("goods_input_construction_mult", "goods_output_works_investment_mult"):
            self.assertIn(f"\n{name} = {{", types)

    def test_direct_construction_has_no_good_to_buy(self):
        rules = text("common/game_rules/extra_game_rules.txt")
        self.assertEqual(rules.count("flag = disable_pm_te_pa_works_none\n"), 4)
        direct = rules[rules.index("\tfree_market_construction_disabled = {"):]
        self.assertIn("flag = force_pm_te_pa_works_none\n", direct)
        self.assertIn("flag = disable_pm_te_pa_works\n", direct)

    def test_no_static_modifier_adds_goods_flat(self):
        # the engine ignores goods_(input|output)_<good>_add outside a production method, without a log line
        flat = [f"{p.name}: {m}" for p in sorted((ROOT / "common/static_modifiers").glob("*.txt"))
                for m in re.findall(r"^\s+(goods_(?:input|output)_\w+_add)\b", p.read_text(encoding="utf-8-sig"), re.M)]
        self.assertEqual(flat, [], "scale a method's own line with the _mult modifier instead "
                                   "(scripting_best_practices.md, A Goods Modifier Script Adds Must Be `_mult`)")

    def test_one_refresh_site(self):
        for name in ("te_pa_wk_hq_input", "te_pa_wk_hq_output"):
            sites = [p for p in (ROOT / "common").rglob("*.txt")
                     if f"name = {name} " in p.read_text(encoding="utf-8-sig")]
            self.assertEqual([p.name for p in sites], ["te_pa_wk_effects.txt"])
        monthly = block(text(EFFECTS), "te_pa_wk_monthly")
        self.assertLess(monthly.index("te_pa_wk_hq_off = yes"), monthly.index("add_modifier"))


class PlacingTest(unittest.TestCase):
    def test_two_call_read_and_set(self):
        place = block(text(EFFECTS), "te_pa_wk_place_at")
        order = [place.index(s) for s in ("name = te_pa_wk_l0 value = scope:te_pa_wk_b.level",
                                          "name = te_pa_pz_fc value = 1",
                                          "name = te_pa_pz_fp value = $P$",
                                          "te_pa_gen_pz_firm_write = yes",
                                          "subtract = scope:te_pa_wk_b.level add = 1",
                                          "value = var:te_pa_pz_c add = 1")]
        self.assertEqual(order, sorted(order))
        self.assertIn("pa_works_place", place)

    def test_generated_for_every_firm_type(self):
        firms, buildings, rural = gen.sectors_and_buildings(pa.load_state())
        src = text(GEN_EFFECTS)
        pick = block(src, "te_pa_gen_wk_pick")
        place = block(src, "te_pa_gen_wk_place")
        index = {b: n for n, b in enumerate(buildings, start=1)}
        pair = gen.pair_numbers(firms)
        for company, types in firms:
            for b in types:
                r = "yes" if b in rural else "no"
                if b in gen.WORKS_EXCLUDED:  # handed over, never built (the Antimatter Containment Facility)
                    self.assertNotIn(f"te_pa_wk_try = {{ B = {b} ", pick)
                    continue
                self.assertIn(f"te_pa_wk_try = {{ B = {b} N = {index[b]} R = {r} }}", pick)
                self.assertIn(f"te_pa_wk_place_at = {{ B = {b} P = {pair[company, b]} }}", place)
        self.assertIn("building_iron_mine", rural)
        self.assertNotIn("building_steel_mill", rural)


class LifecycleTest(unittest.TestCase):
    def test_hooks(self):
        core = text(CORE)
        self.assertIn("te_pa_wk_end_now = yes", block(core, "te_pa_teardown"))
        self.assertIn("te_pa_wk_end_now = yes", block(core, "te_pa_clear_firm"))
        self.assertIn("te_pa_wk_monthly = yes", block(core, "te_pa_monthly"))
        self.assertIn("te_pa_wk_quarter = yes", block(core, "te_pa_quarter"))

    def test_owner_change_stops_it(self):
        monthly = block(text(EFFECTS), "te_pa_wk_monthly")
        self.assertIn("NOT = { var:te_pa_wk_owner ?= scope:te_pa_wk_o }", monthly)
        self.assertLess(monthly.index("te_pa_wk_stop = yes"), monthly.index("te_pa_wk_finish = yes"))

    def test_a_state_takes_one_works_at_a_time(self):
        self.assertIn("NOT = { has_variable = te_pa_wk_pending }", block(text(TRIGGERS), "te_pa_wk_site_ok"))
        self.assertRegex(block(text(EFFECTS), "te_pa_do_works"),
                         r"name = te_pa_wk_pending value = scope:te_pa_cn_firm months = \d+")

    def test_ledger_lines(self):
        loc = text(LOC)
        for verb in (263, 264, 265):
            self.assertIn(f" te_pa_ledger_verb_{verb}:0 ", loc)


if __name__ == "__main__":
    unittest.main()
