"""companions/modern_start_2026: resources, money, budgets, companies and services. The tables hold together and the game files fit them."""

import csv
import importlib.util
import json
import re
import sys
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from unittest import mock

import conftest  # noqa: F401  (stands in for the game's paths)
from load_order_audit import load_state
from paradox_file_parser import ParadoxFileParser

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"
TOOLS = ("build_map", "build_nations", "build_money", "build_budgets", "build_companies", "build_services", "build_people",
         "build_population", "build_war_damage", "build_economy")


def load_tools():
    """This mod's tools, without leaving the 1946 start's of the same names replaced for other tests."""
    before = {name: sys.modules.pop(name, None) for name in TOOLS}
    path = list(sys.path)
    try:
        found = {}
        for name in TOOLS:
            spec = importlib.util.spec_from_file_location(name, MOD / "tools" / f"{name}.py")
            found[name] = sys.modules[name] = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(found[name])
        return found
    finally:
        sys.path[:] = path
        for name, module in before.items():
            sys.modules.pop(name, None)
            if module:
                sys.modules[name] = module


def table(name):
    with (MOD / "data" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def script(name):
    return (MOD / "common" / name).read_text(encoding="utf-8-sig")


def script_event(name):
    text = (MOD / "events/te_modern_start_nations_events.txt").read_text(encoding="utf-8-sig")
    return text.split(f"\n{name} = {{")[1].split("\n}")[0]


class EconomyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tools = load_tools()
        cls.money, cls.budgets, cls.companies = (cls.tools[f"build_{n}"] for n in ("money", "budgets", "companies"))
        cls.tags = set(cls.money.nations())


class ResourcesTest(EconomyTest):
    def test_rows_are_sound(self):
        known = {r["key"] for r in table("sources/resources.csv")}
        mines = set(re.findall(r"building_(\w+)_mine = \{", "".join(
            p.read_text(encoding="utf-8-sig") for p in (REPO / "common" / "buildings").glob("*.txt"))))
        mines |= {"coal", "iron", "copper", "lead", "sulfur"}       # vanilla's
        for name, amount, key in (("oil", "kbd", ("tag",)), ("gold", "tonnes", ("tag",)), ("minerals", "kt", ("tag", "mineral"))):
            rows = table(f"{name}.csv")
            twice = [k for k, n in Counter(tuple(r[k] for k in key) for r in rows).items() if n > 1]
            self.assertEqual([], twice, name)
            for r in rows:
                self.assertIn(r["tag"], self.tags, name)
                self.assertGreater(float(r[amount]), 0, r)
                self.assertTrue(r["sources"], r)
                self.assertLessEqual(set(r["sources"].split(";")), known, r)
                self.assertIn(r.get("mine", "coal"), mines, r)

    def test_world_totals_are_near_the_sources(self):
        self.assertAlmostEqual(85, sum(float(r["kbd"]) for r in table("oil.csv")) / 1000, delta=2)
        self.assertAlmostEqual(3300, sum(float(r["tonnes"]) for r in table("gold.csv")), delta=300)

    def test_old_oil_fields_keep_little_room(self):
        # Finding a field opens all the map has: Germany went from 1 rig to 60 in a test game
        rows = table("old_fields.csv")
        pumps = {r["tag"] for r in table("oil.csv")}
        known = {r["key"] for r in table("sources/resources.csv")}
        for r in rows:
            self.assertIn(r["tag"], pumps, r)
            self.assertLess(0, float(r["million_barrels"]), r)
            self.assertLess(float(r["million_barrels"]), 1000, r)
            self.assertIn(r["sources"], known, r)
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/buildings").glob("*.txt"))
        states = defaultdict(str)       # one may stand in several files: flagships have their own
        for m in re.finditer(r"^\ts:STATE_(\w+) = \{\n(.*?)^\t\}", text, re.M | re.S):
            states[m[1]] += m[2]
        drained = {s for s, block in states.items() if "change_resource_potential = { type = building_oil_rig amount = -" in block}
        # Of those that opened with rigs: a field nobody has found is left as the map has it
        pumping = {s for s, block in states.items() if "building_oil_rig" in block}
        self.assertLessEqual({"ELBE", "FRIESLAND", "WALLACHIA", "EAST_GALICIA"}, drained)
        self.assertLessEqual({"WEST_GALICIA"} & pumping, drained)
        self.assertFalse(drained & {"TEXAS", "NEJD", "SURGUT", "ZULIA", "WESTERN_NORWAY"}, "these have plenty left")
        land = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD.parents[1] / "map_data/state_regions").glob("*.txt"))
        caps = {m[1]: int(m[2]) for m in re.finditer(
            r"^STATE_(\w+) = \{(?:(?!^\}).)*?type = \"?building_oil_rig\"?\s+undiscovered_amount = (\d+)", land, re.M | re.S)}
        for s in drained:
            block = states[s]
            rigs = sum(int(n) for part in re.findall(r'building = "building_oil_rig".*?reserves = 1', block, re.S)
                       for n in re.findall(r"levels = (\d+)", part))
            gone, left = map(int, re.search(r"type = building_oil_rig amount = -(\d+) \}\s+change_resource_potential = "
                                            r"\{ type = building_oil_rig amount = (\d+) \}", block).groups())
            self.assertEqual(caps[s], gone, f"{s}: the whole field goes, and one of the right size takes its place")
            self.assertGreaterEqual(left, rigs, f"{s}: there must be room for the rigs that stand")
            self.assertLessEqual(left, 1.5 * rigs + 1, s)


class IndustryTest(EconomyTest):
    # What the world makes, from the same sources or their own totals (docs/industry_method.md), and how far off the rows may be
    WORLD = {"electricity": (31770, 0.02), "steel": (1849, 0.02), "semiconductor_capacity": (33700, 0.01),
             "electronics_exports": (3154, 0.04), "motor_vehicles": (96384, 0.03), "oil_refining": (83102, 0.02),
             "oil_refining_capacity": (103756, 0.03), "ships": (77300, 0.01),
             "refrigerator_exports": (66, 0.03), "air_conditioner_exports": (70.3, 0.05), "tourist_arrivals": (1520, 0.16),
             "air_passengers": (4269, 0.01), "grain": (3133, 0.01), "meat": (374, 0.01), "fertilizer": (215.6, 0.01),
             "cotton": (26570, 0.05), "cement": (3800, 0.02), "plastics": (430.9, 0.02)}

    def test_rows_are_sound(self):
        known = {r["key"] for r in table("sources/industry.csv")}
        rows = table("industry.csv")
        self.assertEqual([], [k for k, n in Counter((r["tag"], r["product"]) for r in rows).items() if n > 1])
        units = {}
        for r in rows:
            self.assertIn(r["tag"], self.tags, r)
            self.assertGreater(float(r["amount"]), 0, r)
            self.assertTrue(2017 <= int(r["year"]) <= 2025, r)
            self.assertTrue(r["sources"], r)
            self.assertLessEqual(set(r["sources"].split(";")), known, r)
            self.assertEqual(r["unit"], units.setdefault(r["product"], r["unit"]), r)
        self.assertEqual(known, {key for r in rows for key in r["sources"].split(";")})

    def test_world_totals_are_near_the_published_ones(self):
        made = Counter()
        for r in table("industry.csv"):
            group = r["product"].split("_")[0]
            made[group if group in ("electricity", "steel", "fertilizer") else r["product"]] += float(r["amount"])
        for product, (world, margin) in self.WORLD.items():
            self.assertAlmostEqual(1, made[product] / world, delta=margin, msg=product)

    def test_an_old_figure_says_so(self):
        for r in table("industry.csv"):
            if int(r["year"]) < 2022:
                self.assertIn("Old figure", r["note"], r)


class FoodTest(unittest.TestCase):
    def test_big_countries_grow_grain(self):
        """Held to the 1% of people who farm today, Germany and the United States grew none (fourth test game)."""
        script = "".join(path.read_text(encoding="utf-8-sig")
                         for path in (MOD / "common/history/buildings").glob("te_modern_start_*.txt"))
        grown = {}
        for tag, block in re.findall(r"^\t\tregion_state:(\w+) = {\n(.*?)^\t\t}", script, re.S | re.M):
            for name, body in re.findall(r'building = "building_(\w+)_farm"(.*?)activate_production_methods', block, re.S):
                if name in ("wheat", "rye", "maize", "rice", "millet"):
                    grown[tag] = grown.get(tag, 0) + sum(map(int, re.findall(r"levels = (\d+)", body)))
        for tag in ("GER", "USA", "FRA", "POL", "CHI", "BHT", "RUS", "BRZ"):
            self.assertGreater(grown.get(tag, 0), 20, tag)


class EuropeanUnionTest(unittest.TestCase):
    def test_its_leader_has_the_standing_to_lead(self):
        """A bloc ends when its leader is less than a major power: Germany lost that rank on December 29, 2026 (fourth test game)."""
        script = (MOD / "common/history/power_blocs/te_modern_start_power_blocs.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(script, r"\n\t\tadd_modifier = \{ name = te_modern_start_eu_leader days = \d+ \}")
        modifiers = (MOD / "common/static_modifiers/te_modern_start_modifiers.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(modifiers, r"te_modern_start_eu_leader = \{[^}]*country_prestige_add = \d+")

    def test_it_is_not_weak_for_its_leaders_rank(self):
        """The rest of the trigger is vanilla's, and its file has to come before vanilla's to win."""
        folder = MOD / "common/scripted_triggers"
        name = "00_a_te_modern_start_vanilla_triggers.txt"
        self.assertLess(name, "00_scripted_triggers.txt")
        ours = re.search(r"^power_bloc_is_weak = \{\n.*?^\}", (folder / name).read_text(encoding="utf-8-sig"), re.S | re.M)[0]
        self.assertIn("NOT = { has_modifier = te_modern_start_eu_treaties }", ours)
        history = (MOD / "common/history/power_blocs/te_modern_start_power_blocs.txt").read_text(encoding="utf-8-sig")
        self.assertIn("name = te_modern_start_eu_treaties", history)

    def test_it_is_a_union_by_treaty_with_a_shared_market(self):
        """The Diplomatic Framework shares no market by itself. Without the expansion it doesn't exist, and a trade league does."""
        history = (MOD / "common/history/power_blocs/te_modern_start_power_blocs.txt").read_text(encoding="utf-8-sig")
        union, league = history.split("\t\telse = {")
        self.assertIn("identity = identity_diplomatic\n", union)
        self.assertIn("add_principle = principle_market_unification_2 ", union)
        self.assertIn("te_df_close_union = { UNTIL = 2028 }", union)
        self.assertIn("identity = identity_trade_league\n", league)
        members = [re.findall(r"\bmember = c:(\w+)", text) for text in (union, league)]
        self.assertEqual(26, len(set(members[0])))
        self.assertEqual(*members)
        self.assertEqual(set(members[0]), set(re.findall(r"add_leverage = \{ target = c:(\w+)", history)))

    def test_its_own_cohesion_is_logged_term_by_term(self):
        """The stand-in is worth what the log takes off, and every term of the main mod's is there."""
        values = script("script_values/zz_te_modern_start_systems.txt")
        modifiers = script("static_modifiers/te_modern_start_modifiers.txt")
        bonus = re.search(r"te_modern_start_eu_treaties = \{[^}]*power_bloc_cohesion_add = (\d+)", modifiers)[1]
        self.assertIn(f"subtract = {bonus}\n", values)
        identity = (REPO / "common/power_bloc_identities/extra_power_bloc_identities.txt").read_text(encoding="utf-8-sig")
        theirs = identity.split("identity_diplomatic = {")[1].split("\n\tcohesion = {")[1].split("\n\t}")[0]
        own = values.split("te_modern_start_eu_own_cohesion = {")[1].split("\n}")[0]
        self.assertEqual(set(re.findall(r"te_df_coh_\w+", theirs)), set(re.findall(r"te_df_coh_\w+", own)))
        self.assertEqual(9, theirs.count("desc = "), "a new term: add it to te_modern_start_eu_own_cohesion")


class MoneyTest(EconomyTest):
    def test_tables_and_files_have_no_problems(self):
        self.assertEqual([], self.money.problems())
        self.assertEqual([], self.budgets.problems())
        for path, text in self.money.outputs().items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), path.name)
        self.assertEqual(self.budgets.render(), self.budgets.OUTPUT.read_text(encoding="utf-8-sig"))

    def test_only_planned_economies_have_no_row(self):
        planned = {t for t, row in self.money.nations().items()
                   if "law_command_economy" in self.tools["build_nations"].nation_laws(row).values()}
        self.assertEqual(planned, self.tags - set(self.money.rows()))

    def test_growth_is_measured_from_march_as_the_main_mod_reads_it(self):
        """January's settling is no growth: a GDP noted before March is forgotten, or noted again, by the main mod's own names."""
        effects = (MOD / "common/scripted_effects/te_modern_start_economy.txt").read_text(encoding="utf-8-sig")
        again = effects[effects.index("\nte_modern_start_measure_growth_from_here = {"):].split("\n}")[0]
        for line, var, home in (("remove_variable = te_mon_gdp_last_year", "te_mon_gdp_last_year", "te_monetary_effects.txt"),
                                ("name = te_dg_wc_gdp value = te_mon_gdp_current", "te_dg_wc_gdp", "te_demog_wealth_effects.txt")):
            self.assertIn(line, again)
            self.assertIn(f"has_variable = {var}", (REPO / "common/scripted_effects" / home).read_text(encoding="utf-8-sig"))
        self.assertIn("name = te_mon_growth_term value = 0", again)
        month = (MOD / "common/on_actions/zz_te_modern_start_economy_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(month, r"game_date >= 2026\.2\.15\s*\}\s*set_global_variable = te_modern_start_growth_from_here\s*"
                                r"te_modern_start_measure_growth_from_here = yes")

    def test_independent_central_banks_open_with_their_act(self):
        """Without one, the main mod asks a player what the bank is for as the campaign opens (te_mandate.1)."""
        acts = {t: row["act"] for t, row in self.money.mandates().items()}
        self.assertEqual({"jobs"}, {acts[t] for t in ("USA", "AST", "ARG")})
        self.assertEqual({"prices"}, {acts[t] for t in ("GER", "FRA", "BUL", "GBR", "JAP", "CAN", "NZL", "BRZ")})
        for row in self.money.mandates().values():
            if row["act"] == "prices" and float(row["score"] or 0) < 0.6:
                self.assertTrue(set(row["sources"].split(";")) - {"garriga_2025"}, f"{row['tag']} goes against its score")
        self.assertIn("te_modern_start_central_bank_acts = yes", script("history/extra_history.txt"))
        effects = script("scripted_effects/te_modern_start_economy.txt")
        amendments = (REPO / "common/amendments/extra_amendments.txt").read_text(encoding="utf-8-sig")
        statute = (REPO / "common/script_values/te_monetary_script_values.txt").read_text(encoding="utf-8-sig")
        statute = statute.split("te_mon_statute_mandate = {")[1].split("\n}")[0]
        for effect, act, trigger in (("inflation_targeting", "amendment_cb_inflation_targeting", "te_mon_has_it_act"),
                                     ("dual_mandate", "amendment_cb_dual_mandate", "te_mon_has_dual_act")):
            block = effects.split(f"te_modern_start_{effect} = {{")[1].split("\n}")[0]
            self.assertIn(f"type = {act} ", block)
            self.assertIn(f"\n{act} = {{", amendments)
            # The bank must run what its act says, or the main mod starts a year's wait
            runs = re.search(r"te_mon_mandate value = (\d)", block)[1]
            self.assertEqual(runs, re.search(rf"{trigger} = yes \}}\s+value = (\d)", statute)[1])

    def test_members_of_the_euro_have_no_peg(self):
        """The opening script has them adopt the euro, which a country with a peg can't."""
        text = script("scripted_effects/te_modern_start_economy.txt")
        opening = text.split("\nte_modern_start_euro_members = {")[1].split("\n}")[0]
        self.assertIn("te_modern_start_euro_members = yes", text.split("\nte_modern_start_economy_opening = {")[1].split("\n}")[0])
        adopters = set(re.findall(r"c:(\w+) \?= \{ trigger_event = \{ id = te_modern_start_nations\.13 ", opening))
        event = (MOD / "events/te_modern_start_nations_events.txt").read_text(encoding="utf-8-sig")
        self.assertIn("te_mon_effect_union_adopt = yes", event.split("te_modern_start_nations.13 = {")[1])
        kept = set(re.findall(r"te_modern_start_keep_own_money = \{ TAG = (\w+) \}", script("scripted_effects/te_modern_start_economy.txt")))
        self.assertEqual({"CZE", "DEN", "HUN", "POL", "ROM", "SWE"}, kept)
        self.assertFalse(kept & adopters)
        self.assertGreater(len(adopters), 15)
        self.assertEqual([], [t for t in sorted(adopters | {"GER"}) if self.money.rows()[t]["peg"]])

    def test_a_country_above_the_crisis_line_is_spared_it(self):
        start = self.money.render_start()
        for tag, row in self.money.rows().items():
            block = re.search(rf"c:{tag} \?= \{{(.*?)\n\t\}}", start, re.S)[1]
            self.assertEqual(self.money.inflation(row) >= 50, "te_mon_hyper_cooldown" in block, tag)

    def test_every_treaty_has_a_name(self):
        names = (MOD / "localization/english/te_modern_start_economy_l_english.yml").read_text(encoding="utf-8-sig")
        for name, _, _ in self.money.AREAS.values():
            self.assertIn(f" {name}: ", names)

    def test_a_treasury_follows_debt_less_what_is_held(self):
        row = {"treasury": "", "debt": "100", "assets": "0"}
        self.assertEqual(-0.2, self.budgets.treasury(row))
        self.assertEqual(-0.35, self.budgets.treasury(row | {"debt": "300"}))
        self.assertEqual(1, self.budgets.treasury(row | {"assets": "400"}))
        self.assertEqual(0.25, self.budgets.treasury(row | {"assets": "101"}))
        self.assertEqual(-0.5, self.budgets.treasury(row | {"treasury": "-50"}))

    def test_the_log_is_read_as_it_is_written(self):
        effects = script("scripted_effects/te_modern_start_economy.txt")
        values = script("script_values/te_modern_start_values.txt")
        for kind, tool in (("money", self.money), ("budget", self.budgets)):
            line = re.search(rf'debug_log = "(TE_MODERN_START {kind} .*?)"\n', effects)[1]
            for field, value in re.findall(r"(\w+)=\[THIS\.ScriptValue\('(\w+)'\)", line):
                self.assertIn(f"{value} = {{", values)
                line = line.replace(f"{field}=", f"{field}=1 ")
            line = line.replace("[TimeKeeper.GetCurrentDate.GetString]", "January 1, 2026")
            self.assertEqual("USA", tool.LOG.search(line.replace("[THIS.GetCountry.GetTagName]", "USA"))[2])


class GovernmentPayTest(unittest.TestCase):
    def test_cuts_come_later_than_vanillas_and_a_restored_level_is_not_cut_again(self):
        """The game ignores a define it doesn't know, so each has to be vanilla's by name. Going from very low to normal pay adds about
        half to the state's wages, at most a tenth of spending in the test games, and that alone must not bring the next cut."""
        vanilla = json.loads((REPO / "vanilla_parsed" / "defines.json").read_text(encoding="utf-8"))["NAI"]
        ours = dict(re.findall(r"^\t(WAGE_\w+) = ([\d.]+)", script("defines/zz_te_modern_start_defines.txt"), flags=re.M))
        self.assertEqual({"WAGE_CUT_INCOME_RATIO_THRESHOLD", "WAGE_RESTORE_INCOME_RATIO_THRESHOLD", "WAGE_CUT_SIGNIFICANT_DEBT_RATIO"}, set(ours))
        self.assertLess(set(ours), set(vanilla))
        cut, restore, debt = (float(ours[k]) for k in ("WAGE_CUT_INCOME_RATIO_THRESHOLD", "WAGE_RESTORE_INCOME_RATIO_THRESHOLD",
                                                       "WAGE_CUT_SIGNIFICANT_DEBT_RATIO"))
        self.assertLess(cut, float(vanilla["WAGE_CUT_INCOME_RATIO_THRESHOLD"]))
        self.assertGreater(debt, float(vanilla["WAGE_CUT_SIGNIFICANT_DEBT_RATIO"]))
        self.assertGreater(restore / (1 + 0.1 * 0.5), cut)

    def test_few_can_leave_a_state_in_a_year(self):
        """31 million Russians moved to America in two years of a test game. About 1% of a state's people a year, 3% in a mass migration."""
        vanilla = json.loads((REPO / "vanilla_parsed" / "defines.json").read_text(encoding="utf-8"))["NPops"]
        ours = {k: float(v) for k, v in re.findall(r"^\t(MIGRATION_\w+) = ([\d.]+)", script("defines/zz_te_modern_start_defines.txt"), flags=re.M)}
        self.assertEqual({"MIGRATION_MAX_EMIGRATION_AS_POPULATION_FRACTION", "MIGRATION_MAX_PER_STATE_UNEMPLOYMENT_ORIGIN_FRACTION"}, set(ours))
        self.assertTrue(all(0 < v < float(vanilla[k]) for k, v in ours.items()))
        year = 52 * ours["MIGRATION_MAX_EMIGRATION_AS_POPULATION_FRACTION"]
        self.assertTrue(0.005 <= year <= 0.02)
        self.assertLess(year * float(vanilla["MIGRATION_MAX_PER_STATE_MASS_EMIGRATION_MULT"]), 0.05)


class CompaniesTest(EconomyTest):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.before = cls.companies.without_companies(cls.companies.written())
        cls.after = cls.companies.hand_over(cls.before)

    def test_table_and_files_have_no_problems(self):
        self.assertEqual([], self.companies.problems())
        self.assertEqual([], self.companies.file_problems())

    def test_a_company_owns_enough_to_stay_open(self):
        has = self.companies.owned({p: self.after[p] for p in self.before})
        self.assertGreater(len(has), 50)
        self.assertEqual({}, {c: n for c, n in has.items() if n < self.companies.LEAST})
        founded = set(re.findall(r"add_company = company_type:company_(\w+)", self.after[self.companies.COUNTRIES]))
        self.assertEqual({name for _, name in has}, founded)

    def test_nothing_but_owners_changes(self):
        def rest(text):
            return self.companies.BLOCK.sub(r"\1\4", text)
        for path, text in self.before.items():
            self.assertEqual(rest(text), rest(self.after[path]), path.name)

    def test_checks_and_names_are_of_2026(self):
        text = self.after[self.companies.CHECKS]
        self.assertNotRegex(text, r"194\d|LATE_START|late_start")
        self.assertIn(' company_standard_oil: "ExxonMobil"', self.after[self.companies.NAMES])

    def test_slots_count_every_technology_and_law_that_gives_one(self):
        from load_order_audit import load_state
        game = load_state(str(REPO))
        gives = set()
        for kind in ("Technologies", "Laws"):
            for name, entry in game.get_data(kind).items():
                if "country_max_companies_add" in repr(entry):
                    gives.add(name)
        ahead = {"lab-grown_food", "neural_lace", "telepathic_communities", "law_algorithmic_governance"}     # nobody has them yet
        self.assertEqual(gives - ahead, set(self.companies.SLOTS) & gives)


class ServicesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tools()["build_services"]

    def test_table_and_file_have_no_problems(self):
        self.assertEqual([], self.tool.problems())
        for path, text in self.tool.outputs().items():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), path.name)

    def test_every_service_has_a_column_and_a_level_the_laws_allow(self):
        for tag in self.tool.nations():
            self.assertEqual(set(self.tool.held(tag)), set(self.tool.levels(tag)), f"{tag} has a service with no column")
            for institution, level in self.tool.levels(tag).items():
                self.assertTrue(1 <= level <= self.tool.most(tag, institution), (tag, institution, level))

    def test_every_country_has_figures_or_levels_by_hand(self):
        known = {tag for tag, found in self.tool.figures().items() if {"health_cover", "social_cover"} & set(found)}
        # Abkhazia, Western Sahara, Somaliland and Transnistria are in no table of the UN's, and small
        self.assertEqual({"ABK", "SAH", "SOL", "TNC"}, set(self.tool.nations()) - known - set(self.tool.rows()))

    def test_levels_follow_the_figures(self):
        def level(tag, column):
            return self.tool.levels(tag)[self.tool.SERVICES[column]]
        self.assertGreater(level("SWE", "health"), level("BRZ", "health"))
        self.assertGreater(level("BRZ", "health"), level("NIG", "health"))
        self.assertGreater(level("CHI", "commerce"), level("GER", "commerce"))
        self.assertEqual(1, level("SOM", "police"))
        self.assertEqual({1}, {n for i, n in self.tool.levels("TVL").items() if i != "institution_schools"})

    def test_schools_open_with_their_amendments_and_nobody_is_asked(self):
        """The main mod offers three in the first months to all who haven't been asked (te_schooling_events.1 to .3)."""
        have = {act: {t for t, a in self.tool.schooling() if a == act} for act in self.tool.SCHOOLING}
        self.assertLessEqual({"GER", "SWE", "BRZ", "ARG", "PER", "SLO", "SLV"}, have["tuition"])
        self.assertFalse(have["tuition"] & {"USA", "GBR", "JAP", "BHT", "CHI", "RUS", "FRA", "KEN"})
        self.assertLessEqual({"USA", "GBR", "CHI", "BHT", "SWE"}, have["adults"])
        self.assertEqual({"GER", "AUS"}, have["places"])
        # The self-check counts on Italy having none
        self.assertFalse({t for t, _ in self.tool.schooling()} & {"ITA"})
        self.assertIn("te_modern_start_schooling = yes", script("history/extra_history.txt"))
        effects = script("scripted_effects/te_modern_start_schools.txt")
        main = (REPO / "common/scripted_effects/te_schooling_effects.txt").read_text(encoding="utf-8-sig")
        amendments = (REPO / "common/amendments/te_schooling_amendments.txt").read_text(encoding="utf-8-sig")
        offered = set(re.findall(r"NOT = \{ has_variable = (te_edu_offered_\w+) \}", main))
        self.assertEqual(offered, set(re.findall(r"\t\tset_variable = (te_edu_offered_\w+)\n", effects)))
        self.assertEqual(len(self.tool.SCHOOLING), len(offered))
        # The main mod's second chance waits five years. Petitions for other amendments don't (te_ap_recent_petition locks them all)
        self.assertIn("set_variable = { name = te_edu_again_waits years = 5 }", effects)
        self.assertIn("set_variable = { name = te_ap_recent_petition days = 90 }", effects)
        again = (REPO / "common/on_actions/te_schooling_on_actions.txt").read_text(encoding="utf-8-sig")
        for offer in offered:
            self.assertIn("NOT = { has_variable = te_edu_again_waits }", again.split(f"\t\thas_variable = {offer}\n")[1].split("\n\t}")[0])
        for amendment, laws, needs, _ in self.tool.SCHOOLING.values():
            block = amendments.split(f"amendment_{amendment} = {{")[1].split("\n}")[0]
            allowed = re.search(r"allowed_laws = \{(.*?)\}", block, re.S)[1].split()
            self.assertEqual(laws, set(allowed))
            self.assertLessEqual(set(re.findall(r"has_technology_researched = (\w+)", block)), needs)

    def test_language_reforms_leave_nothing_to_ask(self):
        """The yearly pool asks for whichever of the three parts is missing (extra_law_events.25 to .27)."""
        history = script("history/extra_history.txt")
        for tag in self.tool.nations():
            if "law_state_led_language_reform" in self.tool.build_nations.nation_laws(self.tool.nations()[tag]).values():
                block = history.split(f"\tc:{tag} ?= {{\n\t\tactive_law:lawgroup_language_policy")[1].split("\n\t}")[0]
                self.assertRegex(block, "_(simplification|national_script|constructed|revival) ")
                self.assertRegex(block, "_(powerful_academy|advisory_panel) ")
                self.assertRegex(block, "_(minority_protection|national_focus) ")

    def test_treasuries_stay_in_the_budget_table(self):
        self.assertEqual({""}, {row["treasury"] for row in self.tool.rows().values()})


class ModernEconomyTest(EconomyTest):
    """The building files fit the tables of what countries really make (docs/economy_method.md)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.levels, cls.places, cls.sites = Counter(), Counter(), Counter()
        for path in sorted((MOD / "common" / "history" / "buildings").glob("*.txt")):
            tag = state = ""
            for part in re.split(r"(?=s:STATE_\w+ = \{|region_state:\w+ = \{|create_building = \{)", path.read_text(encoding="utf-8-sig")):
                if m := re.match(r"s:STATE_(\w+)", part):
                    state = m[1]
                elif m := re.match(r"region_state:(\w+)", part):
                    tag = m[1]
                elif m := re.match(r'create_building = \{\s*building = "?building_(\w+)', part):
                    n = sum(int(x) for x in re.findall(r"levels = (\d+)", part))
                    cls.levels[tag, m[1]] += n
                    cls.places[state, m[1]] += n
                    cls.sites[tag, state, m[1]] += n

    def test_no_state_has_more_rigs_than_its_field(self):
        """The map's fields are those of 1836, so a state with more rigs than that needs a bigger field. The game gives each owner of a
        divided state its share of the whole field: Kuwait opened the thirty-ninth test game with 15 of its 28 rigs"""
        text = "".join(f.read_text(encoding="utf-8-sig") for f in sorted((MOD / "common" / "history" / "buildings").glob("te_modern_start_*.txt")))
        rigs, more, state, owner = {}, {}, "", ""
        for part in re.split(r"(?=\ts:STATE_\w+ = \{|region_state:\w+ = \{|change_resource_potential = \{|create_building = \{)", text):
            if found := re.match(r"\ts:STATE_(\w+)", part):
                state = found[1]
            elif found := re.match(r"region_state:(\w+)", part):
                owner = found[1]
            elif found := re.match(r"change_resource_potential = \{ type = building_oil_rig amount = (-?\d+)", part):
                more[state] = more.get(state, 0) + int(found[1])
            elif 'building = "building_oil_rig"' in part:
                rigs[state, owner] = rigs.get((state, owner), 0) + sum(map(int, re.findall(r"levels = (\d+)", part)))
        self.assertGreater(len(rigs), 100)
        economy, shares = self.tools["build_economy"], {}
        for zone in economy.territories():
            for name, share in zone.share.items():
                shares[name, zone.owner] = shares.get((name, zone.owner), 0) + share
        for (name, tag), n in rigs.items():
            field = economy.regions()[name]["caps"]["building_oil_rig"] + more.get(name, 0)
            room = field * (shares[name, tag] if shares[name, tag] >= economy.SMALL_PART else 1)
            self.assertLessEqual(n, int(room + 0.5), (name, tag))

    def may_use(self, zone, group):
        """The methods of a group that a country may use."""
        economy = self.tools["build_economy"]
        entry = economy.game()["PM Groups"].get(group)
        known = [(n, economy.method(n)) for n in economy.plain(entry, "production_methods")] if entry else []
        return [n for n, m in known if set(m.techs) <= zone.techs and (not m.laws or zone.laws & set(m.laws))
                and not zone.laws & set(m.barred) and not m.special]

    def test_somebody_chose_every_opening_method(self):
        """Without one in its file a building opens on the first method of each group: no organized training, no canning, private owners.
        Jake found several of those in January 2027. Each is set in the files, or named with its reason in UNCHOSEN."""
        economy = self.tools["build_economy"]
        zones = {z.owner: z for z in economy.zones()}
        left: Counter = Counter()
        for path in sorted((MOD / "common").rglob("*.txt")):
            tag = ""
            for part in re.split(r"(?=region_state:\w+ = \{|create_building = \{)", path.read_text(encoding="utf-8-sig")):
                if m := re.match(r"region_state:(\w+)", part):
                    tag = m[1]
                elif m := re.match(r'create_building = \{\s*building = "?(building_\w+)', part):
                    chosen = {a or b for a, b in re.findall(r'"([\w-]+)"|\b(pm_[\w-]+)', part)}
                    zone = zones.get(tag, zones["USA"])
                    for group in economy.plain(economy.game()["Buildings"][m[1]], "production_method_groups"):
                        options = self.may_use(zone, group)
                        if len(options) > 1 and not chosen & set(options) and "$PM$" not in part:
                            left[m[1]] += 1
        self.assertEqual({}, {b: n for b, n in left.items() if b not in economy.UNCHOSEN})

    def test_what_the_game_puts_up_itself_is_named(self):
        """Barracks, headquarters and the like stand in no file of ours."""
        economy = self.tools["build_economy"]
        usa = next(z for z in economy.zones() if z.owner == "USA")
        for building in economy.UNCHOSEN:
            with self.subTest(building):
                groups = economy.plain(economy.game()["Buildings"][building], "production_method_groups")
                self.assertTrue(any(len(self.may_use(usa, g)) > 1 for g in groups) or "headquarter" in building)

    def test_barracks_and_districts_get_their_methods_by_script(self):
        """While history loads, and again as the campaign opens for any that were not there yet."""
        for name in ("history/production_methods/te_modern_start_barracks.txt", "scripted_effects/te_modern_start_forces.txt"):
            text = script(name)
            for building, method in (("building_barrack", "pm_officer_academies"),
                                     ("building_financial_district", "pm_financial_district_publicly_traded")):
                with self.subTest(name, building=building):
                    self.assertIn(f"te_modern_start_switch_on = {{ BUILDING = {building} PM = {method} }}", text)
                    self.assertNotIn(building, self.tools["build_economy"].UNCHOSEN)

    def test_rich_countries_pack_food_and_cut_wood_the_new_way(self):
        model = self.tools["build_economy"]
        nation = next(z for z in model.zones() if z.owner == "USA")
        for building, new in (("building_food_industry", "pm_flexible_packaging"), ("building_logging_camp", "pm_debarkers_and_chippers")):
            for gdp, all_new in ((model.MODERN, True), (model.MODERN - 1, False)):
                with self.subTest(building, gdp=gdp):
                    found = model.recipes(building, nation.techs, nation.laws, gdp)
                    self.assertTrue(found)
                    self.assertEqual(all(new in r.methods for r in found), all_new)

    def test_the_plan_counts_what_flagships_add(self):
        model, chips = self.tools["build_economy"], "building_electronic_components_and_semiconductor_industry"
        self.assertEqual(model.flagship("TWN", "FORMOSA", chips), 0.5)
        self.assertEqual(model.flagship("AST", "WESTERN_AUSTRALIA", "building_iron_mine"), 0.5, "for a whole group of buildings")
        self.assertEqual(model.flagship("CHI", "FORMOSA", chips), 0)

    def test_wood_is_cut_where_it_really_is(self):
        """Canada, the eighth of the world, opened without a logging camp."""
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/buildings").glob("*.txt"))
        camps = Counter()
        for part in re.split(r"(?=region_state:)", text):
            for block in re.findall(r'building = "building_logging_camp"(.*?)\n\t\t\t\}', part, re.S):
                camps[part[13:16]] += sum(map(int, re.findall(r"levels = (\d+)", block)))
        real = Counter({r["tag"]: float(r["amount"]) for r in table("industry.csv") if r["product"] == "roundwood"})
        for tag, _ in real.most_common(12):
            with self.subTest(tag):
                self.assertGreater(camps[tag], 20)

    def test_universities_teach_as_laws_allow(self):
        """Military research makes nothing more for its soldiers and officers, and was there only as the last in the list."""
        found = Counter(re.findall(r"pm_(military_research|secular_academia|religious_academia)\b",
                                   "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/buildings").glob("*.txt"))))
        self.assertEqual(0, found["military_research"])
        self.assertGreater(found["secular_academia"], found["religious_academia"])

    def test_shipyards_sell_what_the_plan_counts(self):
        """The naval focus sells a fifth fewer ships, which the plan doesn't know: by December of the thirty-fifth test game they were short."""
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/buildings").glob("*.txt"))
        self.assertIn("pm_focus_balanced_production", text)
        self.assertNotIn("pm_focus_naval_production", text)

    def test_town_centers_are_counted_as_the_game_counts_them(self):
        """Measured in the February save of the twenty-ninth test game: urbanization a level of a town center."""
        size = self.tools["build_economy"].town_size
        for tag, measured in {"USA": 42.5, "GER": 42.5, "GBR": 42.5, "CHI": 32.5, "RUS": 45, "BHT": 47.5}.items():
            with self.subTest(tag):
                self.assertAlmostEqual(size(tag), measured, delta=0.5)

    def test_industry_buys_services_only_where_there_are_some_to_spare(self):
        """A contract where services are dear would take them from people, and none at all leaves the AI to sign them as free growth."""
        dear = {(r["tag"], r["state"]) for r in table("service_prices.csv") if float(r["price"]) >= 1}
        self.assertTrue(dear)
        bought: Counter = Counter()
        for path in (MOD / "common" / "history" / "buildings").glob("*.txt"):
            state = tag = ""
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                if m := re.match(r"\ts:STATE_(\w+) = \{", line):
                    state = m[1]
                elif m := re.search(r"region_state:(\w+) = \{", line):
                    tag = m[1]
                elif "_services_building_" in line:
                    bought[tag, state] += 1
        self.assertEqual([], sorted(dear & set(bought)))
        for tag in ("USA", "CHI", "GER", "GBR", "BHT"):
            with self.subTest(tag):
                self.assertGreater(sum(n for (t, _), n in bought.items() if t == tag), 0)

    def test_universities_stand_where_the_graduates_live(self):
        people: Counter = Counter()
        for zone in self.tools["build_economy"].zones():
            for state, n in zone.people.items():
                people[zone.owner, state] += n
        graduates = {(r["tag"], r["state"]): float(r["graduates"]) * people[r["tag"], r["state"]] for r in table("graduates.csv")}
        for tag in {tag for tag, _ in graduates}:
            here = {state: n for (owner, state), n in graduates.items() if owner == tag}
            held = {state: self.places[state, "university"] for state in here}
            for state, n in here.items():
                fair = sum(held.values()) * n / sum(here.values())
                with self.subTest(state):
                    self.assertAlmostEqual(held[state], fair, delta=max(2.0, 0.1 * fair))

    def test_financial_districts_are_not_all_in_one_state(self):
        """Each one adds urbanization where it stands, and the town center that comes with it sells its services only there."""
        for tag in ("USA", "CHI", "GER", "GBR", "BHT"):
            held = Counter()
            for path in (MOD / "common" / "history" / "buildings").glob("*.txt"):
                for m in re.finditer(r'type = "?building_financial_district"?\s+country = "?c:(\w+)"?\s+levels = (\d+)\s+region = "?STATE_(\w+)',
                                     path.read_text(encoding="utf-8-sig")):
                    if m[1] == tag:
                        held[m[3]] += int(m[2])
            with self.subTest(tag):
                self.assertGreater(len(held), 5)
                self.assertLess(max(held.values()), 0.3 * held.total())

    def test_highways_nobody_uses_go(self):
        economy = self.tools["build_economy"]
        ways = next(r for r in economy.recipes("building_highway", frozenset(economy.build_nations.nation_techs(
            next(r for r in economy.build_nations.read_rows("nations", "europe") if r["tag"] == "GER"))), frozenset(), 40000)).methods
        each = sum(economy.method(m).goods.get("transportation", 0) for m in ways)
        self.assertGreater(each, 0)
        for bought, spare, left in ((0.1, 1e6, 0), (2.5, 1e6, 3), (4, 1e6, 4), (0.1, 0, 4)):
            sites = [economy.Site("building_highway", 4, ways)]
            local = defaultdict(float, {"transportation": (bought - 4) * each})
            lost = economy.fewer_highways("SMO", sites, local, spare)
            self.assertEqual(left, sum(b.levels for b in sites), (bought, spare))
            self.assertAlmostEqual((bought - left) * each, local["transportation"])
            self.assertEqual(left == 4, lost == 0)

    def test_a_small_countrys_factories_are_whole(self):
        """A third of a factory of every kind was rounded to none at all, and Barbados lost three fifths of its output."""
        economy = self.tools["build_economy"]
        kinds = [b for b in sorted(economy.FACTORIES)][:6]
        zone = mock.Mock(recipes=[economy.Recipe(b, ("pm_x",), {"steel": 20.0}, 5000.0, 1.0) for b in kinds], levels=[0.4 - i / 100 for i in range(6)])
        zone.output = sum(zone.levels) * 20 * economy.price("steel")
        levels, sold = economy.whole_works(zone)
        self.assertEqual([1.0, 1.0], levels[:2])
        self.assertAlmostEqual(zone.output, sum(round(x) for x in levels) * 20 * economy.price("steel"), delta=10 * economy.price("steel"))
        self.assertGreater(sold, 0)
        zone.levels = [3.1] * 6
        zone.output = 18.6 * 20 * economy.price("steel")
        self.assertEqual(([3.1] * 6, 0.0), economy.whole_works(zone))

    def test_poor_countries_have_few_airports(self):
        economy = self.tools["build_economy"]
        for t in economy.zones():
            if t.owner in ("NKO", "USA"):
                with self.subTest(tag=t.owner):
                    full = sum(v for tech, v in economy.growth("state_building_airport_max_level_add").items() if tech in t.techs)
                    self.assertEqual(t.owner == "USA", t.room("building_airport") == round(full))

    def test_every_large_country_keeps_highways(self):
        """Railways do the same work, so a plan once left America, France and Britain without a single highway."""
        for tag in ("USA", "GER", "FRA", "GBR", "ITA", "SPA", "CAN", "JAP", "CHI"):
            with self.subTest(tag):
                self.assertGreater(self.levels[tag, "highway"], 10)
                self.assertGreater(self.levels[tag, "railway"], 10)

    def most(self, building, among=6):
        """The countries with the most levels of a building, largest first."""
        found = Counter({tag: n for (tag, b), n in self.levels.items() if b == building})
        return [tag for tag, _ in found.most_common(among)]

    def test_industries_lead_where_they_really_do(self):
        self.assertEqual("CHI", self.most("steel_mill")[0])
        self.assertLessEqual({"CHI", "SKO", "JAP"}, set(self.most("shipyard")))
        self.assertIn("USA", self.most("aerospace_industry", 3))
        self.assertLessEqual({"CHI", "USA", "JAP", "SKO"}, set(self.most("electronic_components_and_semiconductor_industry", 8)))

    def test_no_country_takes_over_what_china_leaves_in_the_ground(self):
        # The United States had 43% of the world's lead and 46% of its sulfur in the plan, really 7% and 10%
        for ore in ("lead", "sulfur"):
            world = sum(n for (_, b), n in self.levels.items() if b == f"{ore}_mine")
            self.assertLess(self.levels["USA", f"{ore}_mine"], 0.38 * world, ore)

    def test_china_makes_the_most_cars_and_plastics(self):
        self.assertEqual("CHI", self.most("automotive_industry")[0])
        self.assertEqual("CHI", self.most("glassworks")[0])

    def test_chinas_car_plants_open_on_modern_methods(self):
        # China's went from it to electric cars within a month in the twenty-fifth test game, and made nearly three times as many cars
        text = script("history/buildings/te_modern_start_east_asia.txt")
        china = [part for part in text.split("create_building = {") if '"building_automotive_industry"' in part and '"c:CHI"' in part]
        self.assertTrue(china)
        self.assertFalse([part for part in china if '"pm_automobile_production"' in part])

    def test_chinas_rare_earth_mines_open_on_modern_methods(self):
        # On diesel pumps they made a fifth as much in the twenty-sixth test game, and America went from 24 such mines to 121
        text = script("history/buildings/te_modern_start_east_asia.txt")
        china = [part for part in text.split("create_building = {")
                 if '"building_rare_earth_metals_mine"' in part and '"c:CHI"' in part]
        self.assertTrue(china)
        size = {part: sum(int(x) for x in re.findall(r"levels = (\d+)", part)) for part in china}
        modern = sum(n for part, n in size.items() if "pm_smart_miners" in part or "pm_continuous_miners" in part)
        self.assertGreater(modern, 0.7 * sum(size.values()))

    def test_ores_are_dug_where_they_really_are(self):
        self.assertLessEqual({"AST", "BRZ", "BHT"}, set(self.most("iron_mine", 10)))
        self.assertLessEqual({"CHL", "PEU"}, set(self.most("copper_mine", 8)))
        self.assertLessEqual({"AST", "ARG"}, set(self.most("lithium_mine")))
        self.assertEqual("CHI", self.most("rare_earth_metals_mine")[0])
        self.assertEqual("CHI", self.most("graphite_mine")[0])
        self.assertLessEqual({"AST", "GIN", "BRZ"}, set(self.most("bauxite_mine")))
        self.assertLessEqual({"SAF", "GAB"}, set(self.most("manganese_mine", 8)))
        # Canada digs a fortieth of the world's nickel and cobalt. It had more such mines than Indonesia, for a quarter of its income
        self.assertEqual("IDN", self.most("nickel_cobalt_mine")[0])
        self.assertLess(self.levels["CAN", "nickel_cobalt_mine"], 60)

    def test_power_follows_each_countrys_own_mix(self):
        self.assertGreater(self.levels["FRA", "nuclear_plant"], 0)
        self.assertGreater(self.levels["NOR", "hydro_plant"], self.levels["NOR", "power_plant"])
        self.assertEqual(0, self.levels["AST", "nuclear_plant"])
        self.assertEqual(0, self.levels["ITA", "nuclear_plant"])

    def test_steel_comes_from_the_furnaces_each_country_has(self):
        electric, coal = Counter(), Counter()
        for path in (MOD / "common" / "history" / "buildings").glob("*.txt"):
            for part in path.read_text(encoding="utf-8-sig").split("create_building = {")[1:]:
                if 'building = "building_steel_mill"' in part:
                    tag = re.search(r'country = "c:(\w+)"', part)[1]
                    kind = coal if re.search(r"pm_(basic_oxygen_steelmaking|open_hearth|bessemer|blister_steel)", part) else electric
                    kind[tag] += sum(int(x) for x in re.findall(r"levels = (\d+)", part))
        self.assertGreater(coal["CHI"], 6 * electric["CHI"])
        self.assertGreater(electric["USA"], coal["USA"])
        self.assertGreater(coal["JAP"], electric["JAP"])

    def test_people_start_with_what_the_game_keeps_up(self):
        # Rich countries fell from 26 to 20 within the fifth test game, and none below 10
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common" / "history" / "population").glob("*.txt"))
        written = [int(n) for n in re.findall(r"WEALTH = (\d+)", text)]
        self.assertGreater(len(written), 700)
        self.assertGreaterEqual(min(written), 9)
        self.assertLessEqual(max(written), 24)

    def test_mines_have_people_to_work_in_them(self):
        # Trans-Baikal had eleven times as many jobs as workers. A newer method takes 2,500 people a level
        people = Counter()
        for path in (MOD / "common" / "history" / "pops").glob("*.txt"):
            state = ""
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                if m := re.match(r"\ts:STATE_(\w+)", line):
                    state = m[1]
                elif m := re.search(r"size = (\d+)", line):
                    people[state] += int(m[1])
        mines = Counter()
        for (state, building), n in self.places.items():
            if building.endswith("_mine") or building == "oil_rig":
                mines[state] += n
        self.assertEqual([], [s for s, n in mines.items() if n > 5 and 2500 * n > 0.25 * people[s]])

    def test_trade_centers_are_spread_out(self):
        for tag in ("CHI", "USA", "BHT", "GER"):
            most = max(n for (t, _, b), n in self.sites.items() if t == tag and b == "trade_center")
            self.assertLess(most, 0.5 * self.levels[tag, "trade_center"], tag)

    def test_there_are_about_as_many_trade_centers_as_earned_their_keep(self):
        # The sixth test game had 24,611: 20,780 staffed in February, 11,380 at the end of the year. The fifteenth had 11,867 and staffed 9,382 in July,
        # and the twenty-third 10,347 and 8,622
        total = sum(n for (_, b), n in self.levels.items() if b == "trade_center")
        self.assertTrue(9000 < total < 21000, total)

    def test_landlocked_countries_have_no_ports(self):
        for row in table("systems/transit.csv"):
            self.assertEqual(0, self.levels[row["tag"], "port"] + self.levels[row["tag"], "shipyard"], row["tag"])

    def test_dams_stand_on_rivers(self):
        rivers = {r["state"] for r in table("rivers.csv")}
        self.assertEqual(set(), {s for (s, b), n in self.places.items() if b == "hydro_plant" and n} - rivers)

    def test_small_countries_can_trade(self):
        for tag in ("CMO", "TNG", "VCT", "MLD", "BST"):
            self.assertGreater(self.levels[tag, "trade_center"], 0, tag)

    def test_credit_is_only_read_where_it_is_put_right(self):
        # The trigger wraps past 2^31 (docs/budgets_method.md)
        for path in (MOD / "common").rglob("*.txt"):
            if "te_modern_start_budget_credit = {" not in (text := path.read_text(encoding="utf-8-sig")):
                self.assertNotRegex(text, r"(?m)^[^#\n]*(= credit\b|\bcredit [<>])", path.name)

    def test_a_player_keeps_what_january_brought(self):
        text = (MOD / "common/scripted_effects/te_modern_start_budgets.txt").read_text(encoding="utf-8-sig")
        player = text.split("is_player = yes")[1].split("\t\telse = {")[0]
        self.assertIn("subtract = var:te_modern_start_budget_opened", player)
        self.assertNotIn("principal", player)

    def test_credit_is_put_right_at_the_opening_and_later(self):
        """Millions, from the fifth test game's logs and saves: GDP, what the trigger read, and the real credit (the opening's by the
        months after). GDP reads low on January 1, and counting by GDP alone took a whole 2^32 off China's."""
        text = (MOD / "common/script_values/te_modern_start_values.txt").read_text(encoding="utf-8-sig")
        body = text.split("te_modern_start_budget_credit = {")[1].split("\n}")[0]
        opening, later = (float(n) for n in re.findall(r"multiply = ([\d.]+)", body)[:2])
        self.assertIn("limit = { game_date < 2026.1.15 }", body)
        turn = 2**32 / 1e6
        for factor, gdp, read, real in ((opening, 3117, 1700, 5995), (opening, 1192, -2075, 2220), (opening, 1355, -1463, 2832),
                                        (opening, 231, 497, 497), (later, 4422, -2007, 6583), (later, 2101, -1651, 2644),
                                        (later, 1842, -1456, 2839), (later, 5687, -2093, 6497), (later, 1083, 1031, 1031)):
            self.assertAlmostEqual(real, read + round((gdp * factor - read) / turn) * turn, delta=2)


class ProductionMethods(unittest.TestCase):
    def test_farmland_comes_while_history_loads(self):
        """And once only: the opening adds it when it is not there."""
        setup = script("scripted_effects/te_modern_start_economy.txt").split("te_modern_start_economy_setup = {")[1].split("\n}")[0]
        self.assertIn("te_modern_start_add_farmland = yes", setup)
        opening = script("on_actions/zz_te_modern_start_on_actions.txt")
        self.assertIn("te_modern_start_farmland_at_opening = yes", opening)
        self.assertNotIn("te_modern_start_add_farmland", opening)

    def test_the_unemployed_take_up_farming_at_once(self):
        groups = script("building_groups/zz_te_modern_start_building_groups.txt")
        for group in ("bg_subsistence_agriculture", "bg_subsistence_ranching"):
            self.assertRegex(groups, rf"INJECT:{group} = {{[^}}]*max_hiring_rate = 1\b")

    def test_investors_start_with_money(self):
        # Their pools were empty, and building sites used four times as much by July as in February
        opening = script("scripted_effects/te_modern_start_economy.txt").split("te_modern_start_economy_opening = {")[1].split("\n}")[0]
        self.assertLess(opening.index("te_modern_start_fill_investment_pools"), opening.index("te_modern_start_building_work"))

    def test_gas_plants_burn_gas(self):
        """The method is known to its group and has a name, and only countries on gas start with it."""
        name = "pm_te_modern_start_natural_gas"
        self.assertIn(name, script("production_method_groups/zz_te_modern_start_gas_groups.txt"))
        names = (MOD / "localization/english/te_modern_start_economy_l_english.yml").read_text(encoding="utf-8-sig")
        self.assertIn(f" {name}: ", names)
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/buildings").glob("*.txt"))
        users = {part[:3] for part in re.split(r"region_state:", text)[1:] if name in part}
        self.assertLessEqual({"USA", "RUS", "GBR", "ITA"}, users)
        self.assertFalse({"CHI", "BHT", "GER", "POL"} & users)

    def test_members_with_their_own_money_are_held_back_before_the_ai_acts(self):
        setup = script("scripted_effects/te_modern_start_economy.txt").split("te_modern_start_economy_setup = {")[1].split("\n}")[0]
        for tag in ("CZE", "DEN", "HUN", "POL", "ROM", "SWE"):
            self.assertIn(f"te_modern_start_keep_own_money = {{ TAG = {tag} }}", setup)
        # The AI gives an opt-out up from 60 support, and Denmark's reads 61 until its survey is set
        self.assertNotIn("te_mon_union_give_opt_out", setup)

    def test_the_opening_price_level_is_forgotten(self):
        """The main mod takes its average of prices anew where te_basket_seeded is 0, so that is what the first months set."""
        main = (REPO / "common/scripted_effects/te_monetary_effects.txt").read_text(encoding="utf-8-sig")
        fresh = main.split("var:te_basket_seeded = 0\n")[1].split("else = {")[0]
        for line in ("name = te_basket_avg value = var:te_basket_index", "name = te_basket_seeded value = 1", "name = te_cost_push value = 0"):
            self.assertIn(line, fresh)
        ours = script("scripted_effects/te_modern_start_economy.txt").split("te_modern_start_forget_opening_prices = {")[1].split("\n}")[0]
        self.assertIn("name = te_basket_seeded value = 0", ours)
        settle = script("on_actions/zz_te_modern_start_economy_on_actions.txt").split("te_modern_start_prices_settle = {")[1].split("\n}")[0]
        self.assertIn("game_date < 2026.4.1", settle)
        self.assertIn("te_modern_start_forget_opening_prices = yes", settle)

    def test_support_for_the_euro_waits_for_the_members(self):
        """It counts them, so it is set days after they adopt, for the six outside, and checked there: an election moves it."""
        text = script("scripted_effects/te_modern_start_economy.txt")
        block = text.split("te_modern_start_euro_support = {")[1].split("\n}")[0]
        self.assertLess(block.index("te_mon_union_set_support"), block.index("c:DEN ?= { te_mon_union_give_opt_out = yes }"))
        said = dict(re.findall(r"c:(\w+) \?= \{ te_mon_union_set_support = \{ TO = (\d+) \} \}", block))
        self.assertEqual({"CZE", "DEN", "HUN", "POL", "ROM", "SWE"}, set(said))
        names = {"CZE": "Czechia", "DEN": "Denmark", "HUN": "Hungary", "POL": "Poland", "ROM": "Romania", "SWE": "Sweden"}
        method = (MOD / "docs/money_method.md").read_text(encoding="utf-8")
        for tag, share in said.items():
            self.assertIn(f"| {names[tag]} | {share}% |", method)
        month = script("on_actions/zz_te_modern_start_on_actions.txt")
        self.assertIn("id = te_modern_start_nations.14 days = 3 }", month)
        event = script_event("te_modern_start_nations.14")
        self.assertLess(event.index("te_modern_start_euro_support = yes"), event.index("te_modern_start_euro_support_check = yes"))
        check = text.split("te_modern_start_euro_support_check = {")[1].split("\n}")[0]
        self.assertEqual(said, dict(re.findall(r"te_modern_start_supports_euro = \{ TAG = (\w+) SHARE = (\d+) \}", check)))

    def test_methods_need_no_power_on_the_opening_day(self):
        """The copies are the main mod's methods but for the need of electricity or digital access, and cover all in use."""
        def body(entry):
            return entry[1][0] if isinstance(entry[1], list) else entry[1]
        parser = ParadoxFileParser()
        parser.parse_file(str(MOD / "common/production_methods/zz_te_modern_start_free_methods.txt"))
        copies = {name.removeprefix("REPLACE:"): body(entry) for name, entry in parser.data.items()}
        methods = {name: body(entry) for name, entry in load_state(str(REPO)).get_data("PMs").items()}
        for name, copy in copies.items():
            self.assertEqual({k: v for k, v in methods[name].items() if k != "required_input_goods"}, copy, name)
        used = set()
        for path in (MOD / "common/history").rglob("*.txt"):
            text = path.read_text(encoding="utf-8-sig")
            for block in re.findall(r"activate_production_methods = \{([^}]*)\}", text):
                used.update(re.findall(r'"(\w+)"', block))
            used.update(re.findall(r"production_method = (\w+)", text))
        self.assertEqual({name for name in used if "required_input_goods" in methods.get(name, {})}, set(copies))

    def test_nothing_switches_a_building_to_a_method_it_has(self):
        """The game then runs the method twice: in the seventh test game 2,796 buildings used, made and employed double."""
        switches = 0
        for path in sorted([*(MOD / "common").rglob("*.txt"), *(MOD / "events").glob("*.txt")]):
            lines = path.read_text(encoding="utf-8-sig").split("\n")
            for i, line in enumerate(lines):
                if not re.match(r"\s*(te_)?activate_production_method = ", line):
                    continue
                switches += 1
                name = re.search(r"(?:PM|production_method) = ([\w$]+)", line)[1]
                building = re.search(r"(?:BUILDING|building_type) = ([\w$]+)", line)[1]
                asked = f"limit = {{ b:{building} ?= {{ NOT = {{ has_active_production_method = {name} }} }} }}"
                self.assertEqual(asked, lines[i - 1].strip(), f"{path.name}:{i + 1}")
        self.assertGreater(switches, 500)

    def test_each_building_is_put_on_one_method_of_a_group(self):
        """The effect runs twice. Were a state's building named for two methods of a group, it would go back and forth."""
        text = (MOD / "common/scripted_effects/te_modern_start_power.txt").read_text(encoding="utf-8-sig")
        everywhere, seen = set(), Counter()
        for tag, block in re.findall(r"^\tc:(\w+) \?= \{(.*?)^\t\}", text, re.S | re.M):
            everywhere |= {(tag, *pair) for pair in re.findall(r"BUILDING = (\w+) PM = (\w+)", block)}
        for state, tag, block in re.findall(r"^\ts:(\w+)\.region_state:(\w+) \?= \{(.*?)^\t\}", text, re.S | re.M):
            for pair in re.findall(r"BUILDING = (\w+) PM = (\w+)", block):
                self.assertNotIn((tag, *pair), everywhere)
                seen[state, tag, *pair] += 1
        self.assertGreater(len(everywhere), 500)
        self.assertEqual([], [k for k, n in seen.items() if n > 1])

    def test_a_switch_for_a_whole_country_meets_no_other_method(self):
        """It did in 50 countries: 7,684 levels, radio makers and glassworks above all, lost the method the plan had given their state."""
        text = (MOD / "common/scripted_effects/te_modern_start_power.txt").read_text(encoding="utf-8-sig")
        given = defaultdict(list)
        for path in sorted((MOD / "common/history/buildings").glob("te_modern_start_*.txt")):
            history = path.read_text(encoding="utf-8-sig")
            for tag, block in re.findall(r"^\t\tregion_state:(\w+) = \{(.*?)^\t\t\}", history, re.S | re.M):
                for building, methods in re.findall(r'building = "?(\w+)"?.*?activate_production_methods = \{([^}]*)\}', block, re.S):
                    given[tag, building].append(set(re.findall(r"\w+", methods)))
        self.assertGreater(len(given), 2000)
        for tag, block in re.findall(r"^\tc:(\w+) \?= \{(.*?)^\t\}", text, re.S | re.M):
            for building, name in re.findall(r"BUILDING = (\w+) PM = (\w+)", block):
                if building != "building_urban_center":     # history leaves towns to the script
                    self.assertEqual([], [m for m in given[tag, building] if name not in m], (tag, building, name))

    def test_the_methods_come_on_in_january(self):
        nations = (MOD / "common/scripted_effects/te_modern_start_nations.txt").read_text(encoding="utf-8-sig")
        event = (MOD / "events/te_modern_start_nations_events.txt").read_text(encoding="utf-8-sig").split("te_modern_start_nations.8 = {")[1]
        self.assertIn("te_modern_start_nations.8 days = 8", nations)
        self.assertIn("te_modern_start_power_on = yes", event)

    def test_unions_are_of_countries_on_the_map(self):
        tags = [r["tag"] for r in table("unions.csv")]
        self.assertEqual(len(tags), len(set(tags)))
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/buildings").glob("*.txt"))
        self.assertEqual([], [t for t in tags if f"region_state:{t} " not in text])


class PartyLedUnions(unittest.TestCase):
    def test_the_five_have_the_laws_it_needs(self):
        """Without either law the game leaves the amendment out and says nothing."""
        effects = (MOD / "common/scripted_effects/te_modern_start_economy.txt").read_text(encoding="utf-8-sig")
        tags = re.findall(r"te_modern_start_party_leads_unions = \{ TAG = (\w+) \}", effects)
        self.assertEqual({"CHI", "VNM", "LAO", "CUB", "NKO"}, set(tags))
        history = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/countries").glob("*.txt"))
        for tag in tags:
            block = "".join(re.findall(rf"^\tc:{tag} \?= \{{\n(.*?)^\t\}}", history, re.S | re.M))
            for law in ("law_single_party_state", "law_corporatized_unions"):
                self.assertIn(f"activate_law = law_type:{law}\n", block, tag)
            self.assertGreater(len(re.findall(r"add_ruling_interest_group = yes", block)), 1, f"{tag}: nobody for the unions to follow")
            self.assertIn(f"c:{tag} ?= {{ te_plu_attached = yes }}", effects)

    def test_the_log_takes_off_chinas_whole_bonus(self):
        modifiers = (MOD / "common/static_modifiers/te_modern_start_modifiers.txt").read_text(encoding="utf-8-sig")
        bonus = re.search(r"^te_modern_start_party_unions = \{.*?interest_group_approval_add = (\d+)", modifiers, re.S | re.M)[1]
        value = (MOD / "common/script_values/te_modern_start_values.txt").read_text(encoding="utf-8-sig").split(
            "te_modern_start_unions_without_bonus = {")[1].split("\n}")[0]
        self.assertEqual([bonus, bonus], re.findall(r"(?:subtract|add) = (\d+)", value))


if __name__ == "__main__":
    unittest.main()
