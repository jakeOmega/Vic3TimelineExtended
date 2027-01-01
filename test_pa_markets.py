"""Private Actors' Markets page (private_actors.md § The Markets Page; the owner, 2026-12-19: a per-good view of the
firms' Market Power and cartels, to choose which firm to give or sell new buildings to): the generated scan covers
every firm type's privatizable building types, the rows and entries keep what the page reads, the firms are ordered
safest first, Grant keeps the privatize list to the type, and the page is reached, refreshed and torn down."""
from __future__ import annotations

import re
import sys
import unittest

from test_private_actors_basis import ROOT, block, text

sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_pa_privatize as gen  # noqa: E402
import gen_private_actors as pa  # noqa: E402

EFFECTS = "common/scripted_effects/te_pa_mk_effects.txt"
VALUES = "common/script_values/te_pa_mk_values.txt"
SGUIS = "common/scripted_guis/te_pa_mk_sguis.txt"
PZ_EFFECTS = "common/scripted_effects/te_pa_pz_effects.txt"
PZ_SGUIS = "common/scripted_guis/te_pa_pz_sguis.txt"
CORE = "common/scripted_effects/te_pa_core_effects.txt"
WINDOW = "gui/te_pa_window.gui"
LOC = "localization/english/te_miscellaneous_l_english.yml"

_STATE = None


def state():
    global _STATE
    if _STATE is None:
        _STATE = pa.load_state()
    return _STATE


def tearDownModule():
    global _STATE
    _STATE = None


def risk(power: float, cartel: float) -> float:
    """te_pa_mke_risk by hand: Market Power, plus 1 and the strength over 100 while the firm holds a cartel."""
    return power + (1 + cartel / 100 if cartel > 0 else 0)


class ScanTest(unittest.TestCase):
    def test_every_firm_type_lists_its_privatizable_types(self):
        firms, buildings, _ = gen.sectors_and_buildings(state())
        index = {b: n for n, b in enumerate(buildings, start=1)}
        scan = block(text(str(gen.EFFECTS_OUT)), "te_pa_gen_mk_scan")
        for company, types in firms:
            with self.subTest(company=company):
                m = re.search(rf"if = \{{\n\t\tlimit = \{{ is_company_type = company_type:{company} \}}\n(.*?)\n\t\}}",
                              scan, re.S)
                self.assertIsNotNone(m)
                calls = re.findall(r"te_pa_mk_one = \{ B = (\w+) N = (\d+) \}", m.group(1))
                self.assertEqual([b for b, _ in calls], list(types))
                for b, n in calls:
                    self.assertEqual(int(n), index[b])
                    self.assertIn(f'"country_has_building_type_levels(bt:{b})"', m.group(1))
                    self.assertIn(f'"num_building_assets_of_type({b})"', m.group(1))

    def test_the_file_is_current(self):
        for path, content in gen.plan_outputs(state()).items():
            with self.subTest(path=str(path)):
                self.assertEqual(text(str(path)), content.lstrip("\ufeff"))


class RowsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = text(EFFECTS)
        cls.values = text(VALUES)

    def test_a_type_is_listed_once_and_only_where_the_country_holds_it(self):
        one = block(self.effects, "te_pa_mk_one")
        self.assertRegex(one, r"limit = \{\s*has_variable = te_pa_mk_lv\s*var:te_pa_mk_lv > 0\s*\}")
        self.assertIn("limit = { var:te_pa_pz_bt ?= $N$ }", one)
        self.assertLess(one.index("random_in_list"), one.index("te_pa_mk_type_new"))
        # its levels at home: the worldwide count times its last turn's part at home, held to the country's
        self.assertIn("multiply = var:te_pa_hf_$B$", one)
        self.assertIn("set_variable = { name = te_pa_mk_own value = var:te_pa_mk_lv }", one)

    def test_what_a_row_and_an_entry_keep(self):
        row = block(self.effects, "te_pa_mk_type_new")
        for name in ("te_pa_pz_bt", "te_pa_mk_btype", "te_pa_mk_lv", "te_pa_mk_gov", "te_pa_mk_cc", "te_pa_mk_cut",
                     "te_pa_mk_n"):
            self.assertIn(f"name = {name} ", row)
        self.assertIn("root.var:te_pa_cl_$B$", row)
        self.assertIn("root.var:te_pa_cc_$B$ multiply = te_pa_gen_cartel_cut_unit", row)
        entry = block(self.effects, "te_pa_mk_entry_new")
        for name in ("te_pa_mke_firm", "te_pa_pz_bt", "te_pa_mke_gov", "te_pa_mke_row", "te_pa_mke_lv",
                     "te_pa_mke_share", "te_pa_mke_tp", "te_pa_mke_power", "te_pa_mke_line", "te_pa_mke_cartel",
                     "te_pa_mke_cc", "te_pa_mke_risk"):
            self.assertIn(f"name = {name} ", entry)
        self.assertIn("scope:te_pa_mk_firm.var:te_pa_hp_$B$", entry)
        self.assertIn("scope:te_pa_mk_firm.te_pa_v_power", entry)
        self.assertIn("scope:te_pa_mk_firm.te_pa_v_cartel", entry)

    def test_a_building_not_built_yet_is_not_read(self):
        # ownership shares log an error on a level-0 building (28 lines in a second, 2026-12-19)
        self.assertIn("b:$B$ ?= { if = { limit = { level >= 1 } add = te_pa_pz_g_value } }",
                      block(self.effects, "te_pa_mk_type_new"))

    def test_safest_first(self):
        entry = block(self.effects, "te_pa_mk_entry_new")
        self.assertIn("set_variable = { name = te_pa_mke_risk value = var:te_pa_mke_power }", entry)
        self.assertIn("change_variable = { name = te_pa_mke_risk add = { value = var:te_pa_mke_cartel divide = 100 add = 1 } }",
                      entry)
        self.assertIn("subtract = var:te_pa_mke_risk", block(self.values, "te_pa_mke_order"))
        # a firm with no cartel always comes before one with, whatever their Market Power
        self.assertLess(risk(0.99, 0), risk(0.0, 1))
        self.assertLess(risk(0.2, 0), risk(0.5, 0))
        self.assertLess(risk(0.5, 10), risk(0.5, 40))
        build = block(self.effects, "te_pa_mk_build")
        self.assertIn("te_pa_mk_sort = { LIST = te_pa_mk_firms ORDER = te_pa_mke_order }", build)
        self.assertIn("te_pa_mk_sort = { LIST = te_pa_mk_rows ORDER = te_pa_mk_order }", build)
        sort = block(self.effects, "te_pa_mk_sort")
        self.assertIn("position = 0", sort)
        self.assertIn("order_by = $ORDER$", sort)

    def test_the_build_starts_clean_and_the_teardown_clears(self):
        build = block(self.effects, "te_pa_mk_build")
        self.assertLess(build.index("te_pa_mk_clear = yes"), build.index("te_pa_gen_mk_scan = yes"))
        self.assertIn("te_pa_hq_locate = yes", build)
        clear = block(self.effects, "te_pa_mk_clear")
        self.assertIn("variable = te_pa_mk_firms", clear)
        self.assertIn("destroy_container = yes", clear)
        self.assertIn("te_pa_mk_clear = yes", block(text(CORE), "te_pa_teardown"))


class GrantTest(unittest.TestCase):
    def test_grant_keeps_the_list_to_the_type(self):
        grant = block(text(EFFECTS), "te_pa_mk_grant")
        self.assertIn("set_variable = { name = te_pa_pz_only_bt value = scope:te_pa_mk_entry.var:te_pa_pz_bt }", grant)
        self.assertLess(grant.index("te_pa_pz_only_bt value"), grant.index("te_pa_pz_list_open = yes"))
        self.assertIn("te_pa_drop = { VAR = te_pa_pz_only_bt }", grant)
        opened = block(text(PZ_EFFECTS), "te_pa_pz_list_open")
        self.assertLess(opened.index("te_pa_gen_pz_scan = yes"), opened.index("has_variable = te_pa_pz_only_bt"))
        self.assertIn("limit = { NOT = { var:te_pa_pz_bt = root.var:te_pa_pz_only_bt } }", opened)

    def test_the_buttons(self):
        sguis = text(SGUIS)
        grant = block(sguis, "te_pa_mk_grant_sgui")
        self.assertIn("saved_scopes = { te_pa_mk_entry }", grant)
        self.assertIn("te_pa_pz_law_open = yes", grant)
        self.assertIn("var:te_pa_mke_gov > 0", grant)
        self.assertIn("te_pa_mk_build = yes", block(sguis, "te_pa_mk_open_sgui"))
        # a transfer rebuilds the page while it is open
        self.assertIn("te_pa_mk_refresh = yes", block(text(PZ_SGUIS), "te_pa_pz_confirm_sgui"))
        self.assertIn("limit = { has_variable = te_pa_mk_open }", block(text(EFFECTS), "te_pa_mk_refresh"))


class PageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gui = text(WINDOW)
        cls.loc = text(LOC)

    def test_the_page_is_reached_and_mounted(self):
        self.assertIn("te_pa_mk_switch_row = {}", self.gui)
        self.assertIn("GetVariableSystem.HasValue( 'te_pa_actor_focus', 'te_pa_markets' )", self.gui)
        self.assertIn("te_pa_mk_page = {}", self.gui)
        self.assertIn("GetPlayer.MakeScope.GetList('te_pa_mk_rows')", self.gui)
        self.assertIn("ScriptContainer.MakeScope.GetList('te_pa_mk_firms')", self.gui)
        self.assertIn("AddScope( 'te_pa_mk_entry', ScriptContainer.MakeScope )", self.gui)

    def test_names_and_figures_are_not_cut(self):
        """The card's head holds the name alone, its levels on lines of their own under it; a firm's name takes two
        lines, and its button's hover gives it whole."""
        card = self.gui[self.gui.index("type te_pa_mk_card = "):self.gui.index("type te_pa_mk_head = ")]
        self.assertIn("size = { 442 36 }\n\t\t\t\tfontsize_min = 14", card)
        self.assertIn('te_pa_line = {\n\t\t\ttooltip = "te_pa_mk_card_levels_tt"', card)
        entry = self.gui[self.gui.index("type te_pa_mk_entry = "):self.gui.index("type te_pa_mk_cell = ")]
        self.assertIn("maximumsize = { 148 44 }", entry)
        self.assertRegex(self.loc, r"\n te_pa_mk_open_firm_tt:0 \"#b \[[^\]]*te_pa_mke_firm[^\]]*GetNameNoFormatting\]#!")

    def test_every_key_the_page_names_has_text(self):
        names = set(re.findall(r'(?:text|tooltip) = "(te_pa_mk_\w+)"', self.gui))
        # the keys the cells' SelectLocalization picks, and the buttons' tooltips
        names |= {"te_pa_mk_power_hot", "te_pa_mk_power_cool", "te_pa_mk_cartel_some", "te_pa_mk_dash",
                  "te_pa_mk_open_does_tt", "te_pa_mk_grant_does_tt", "te_pa_mk_grant_gone_tt", "te_pa_mk_grant_none_tt"}
        self.assertTrue(names)
        for key in sorted(names):
            with self.subTest(key=key):
                self.assertRegex(self.loc, rf"\n {key}:0 ")


if __name__ == "__main__":
    unittest.main()
