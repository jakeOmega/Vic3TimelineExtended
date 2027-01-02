"""Shared space agencies: international organizations with purpose 10 (docs/systems/mod_systems/space_agency.md)."""

import re
import unittest
from pathlib import Path

from test_ai_space_mission_budget import blocks, parse
from test_te_io_league import CUSTOM, GUI, IO_EFFECTS, IO_TRIGGERS, LOC, MODIFIERS, SGUIS, block, code, flat

ROOT = Path(__file__).resolve().parent
TRIGGERS = code("common/scripted_triggers/te_io_agency_triggers.txt")
VALUES = code("common/script_values/te_io_agency_values.txt")
EFFECTS = code("common/scripted_effects/te_io_agency_effects.txt")
BUTTONS = code("common/scripted_guis/te_io_agency_sguis.txt")
SPACE = code("common/scripted_effects/space_race_effects.txt")
REWARDS = code("common/static_modifiers/space_race_modifiers.txt")
METHODS = code("common/production_methods/extra_pms.txt")
DECISIONS = code("common/decisions/extra_decisions.txt")
EVENTS = code("events/te_io_events.txt")
IO_VALUES = code("common/script_values/te_io_values.txt")

DEBT_LINE = float(re.search(r"^sr_ai_space_debt_line = ([\d.]+)", code("common/script_values/sr_ai_mission_budget_values.txt"), re.M).group(1))
MILESTONES = ("suborbital", "orbital", "moon_landing", "probe", "mars_landing")
PARTS = ("sam", "sah", "sai", "saj", "sag", "sap", "sagx", "sapx")


class Org:
    def __init__(self, members, **variables):
        self.members, self.vars = members, variables


class Country:
    def __init__(self, gdp, level=1, host=False, program=None, people=0, debt=0, balance=0, trouble=False):
        self.gdp, self.level, self.host = gdp, level, host
        self.program = host if program is None else program
        self.people, self.debt, self.balance, self.trouble = people, debt, balance, trouble
        self.vars = {}


class Sums:
    """A fail-closed evaluator for the values that divide the bill."""

    defs = {**blocks(VALUES), "te_io_jp_wealth": None}

    def __init__(self, org):
        self.org, self.host = org, next(c for c in org.members if c.host)

    def value(self, token, c):
        if isinstance(token, list):
            return self.steps(token, c)
        if re.fullmatch(r"-?[\d.]+", token):
            return float(token)
        if token.startswith("scope:te_io_o."):
            return self.value(token[len("scope:te_io_o."):], self.org)
        if token.startswith("var:"):
            return c.vars[token[4:]]
        if token == "gdp":
            return c.gdp
        if token == "total_population":
            return c.people
        if token == "scaled_debt":
            return c.debt
        if token == "sr_ai_space_debt_line":
            return DEBT_LINE
        if token == "te_io_sa_level":
            return c.level
        if token == "te_io_jp_wealth":
            return sum(m.gdp for m in self.org.members) / 1000
        return self.steps(parse(self.defs[token]), c)

    def steps(self, body, c, result=0.0):
        taken = False
        for key, _, value in body:
            if key in ("limit", "variable"):
                continue
            if key == "every_in_list":
                limit = next((v for k, _, v in value if k == "limit"), [])
                rest = [p for p in value if p[0] not in ("limit", "variable")]
                for m in self.org.members:
                    if all(self.true(*p, m) for p in limit):
                        result = self.add(result, rest, m)
            elif key == "scope:te_io_o":
                result = self.nested(result, value)
            elif key in ("if", "else_if", "else"):
                taken = False if key == "if" else taken
                limit = next((v for k, _, v in value if k == "limit"), [])
                if not taken and all(self.true(*p, c) for p in limit):
                    taken = True
                    result = self.steps(value, c, result)
            else:
                result = self.step(result, key, self.value(value, c))
        return result

    def nested(self, result, value):
        for key, _, inner in value:
            assert key == "every_in_list", key
            limit = next(v for k, _, v in inner if k == "limit")
            for m in self.org.members:
                if all(self.true(*p, m) for p in limit):
                    result = self.add(result, [p for p in inner if p[0] not in ("limit", "variable")], m)
        return result

    def add(self, result, rest, m):
        for k, _, v in rest:
            result = self.step(result, k, self.value(v, m))
        return result

    @staticmethod
    def step(result, key, x):
        return {"value": lambda: x, "add": lambda: result + x, "subtract": lambda: result - x, "multiply": lambda: result * x,
                "divide": lambda: result / x, "min": lambda: max(result, x), "max": lambda: min(result, x)}[key]()

    def true(self, key, op, value, c):
        if key == "NOT":
            return not all(self.true(*p, c) for p in value)
        if key == "this":
            assert value == "scope:te_io_sac", value
            return c is self.host
        if key == "has_variable":
            return value in c.vars
        if key == "te_io_brought":
            return value == "no"
        if key == "any_in_list":
            return any(all(self.true(*p, m) for p in value if p[0] != "variable") for m in self.org.members)
        if key in ("gdp", "net_fixed_income"):
            have = c.gdp if key == "gdp" else c.balance
            return {">": have > float(value), "<": have < float(value), "<=": have <= float(value)}[op]
        if key == "sr_ai_space_budget_in_trouble":
            return c.trouble == (value == "yes")
        if key == "te_io_sa_counts":
            return c.host or not c.program
        assert key.startswith("scope:te_io_o.var:"), key
        assert op == ">=", op
        return self.org.vars[key.split("var:")[1]] >= float(value)

    def split(self):
        """te_io_sa_split, in its own order."""
        org = self.org
        org.vars["te_io_sar"] = self.value("te_io_sa_rate", org)
        for c in org.members:
            if not c.host:
                c.vars["te_io_sau"] = self.value("te_io_sa_due", c)
                c.vars["te_io_sas"] = self.value("te_io_sa_part_paid", c)
        org.vars["te_io_sai"] = self.value("te_io_sa_repaid", org)
        self.host.vars["te_io_sas"] = self.value("te_io_sa_part_host", self.host)
        org.vars["te_io_saz"] = self.value("te_io_sa_counted", org)
        return org


def split(*members, bill=100_000, whole=None):
    org = Org(list(members), te_io_sab=bill, te_io_sak=bill if whole is None else whole)
    return Sums(org).split()


class BillTest(unittest.TestCase):
    """Who pays what, worked out by the script's own values."""

    def test_the_bill_goes_by_the_size_of_the_economies_and_adds_up(self):
        host, big, small = Country(500e6, host=True), Country(400e6), Country(100e6)
        org = split(host, big, small)
        self.assertAlmostEqual(big.vars["te_io_sau"], 40_000, delta=1)
        self.assertAlmostEqual(small.vars["te_io_sau"], 10_000, delta=1)
        self.assertAlmostEqual(org.vars["te_io_sai"], 50_000, delta=1)
        self.assertAlmostEqual(sum(c.vars["te_io_sas"] for c in org.members), 1, places=6)
        self.assertAlmostEqual(host.vars["te_io_sas"], 0.5, places=6)

    def test_the_others_cover_a_shortfall_up_to_twice_their_share(self):
        host, payer, shirker = Country(100e6, host=True), Country(100e6), Country(800e6, level=0)
        split(host, payer, shirker)
        self.assertEqual(shirker.vars["te_io_sau"], 0)
        self.assertAlmostEqual(payer.vars["te_io_sau"], 20_000, delta=1)   # a tenth of the economies, twice over
        self.assertAlmostEqual(host.vars["te_io_sas"], 0.8, places=6)      # and the host the rest

    def test_double_pays_twice_what_one_share_does(self):
        host, double, single = Country(100e6, host=True), Country(100e6, level=2), Country(100e6)
        split(host, double, single)
        self.assertAlmostEqual(double.vars["te_io_sau"], 2 * single.vars["te_io_sau"], delta=1)
        self.assertAlmostEqual(double.vars["te_io_sau"], 50_000, delta=1)

    def test_a_host_past_what_was_agreed_pays_the_difference(self):
        host, other = Country(100e6, host=True), Country(100e6)
        split(host, other, bill=30_000, whole=100_000)
        self.assertAlmostEqual(other.vars["te_io_sau"], 15_000, delta=1)
        self.assertAlmostEqual(other.vars["te_io_sas"], 0.15, places=6)
        self.assertAlmostEqual(host.vars["te_io_sas"], 0.85, places=6)

    def test_nobody_pays_for_an_unstaffed_program_yet_each_has_a_part(self):
        host, other = Country(300e6, host=True), Country(100e6)
        split(host, other, bill=0)
        self.assertEqual(other.vars["te_io_sau"], 0)
        self.assertAlmostEqual(other.vars["te_io_sas"], 0.25, places=6)

    def test_what_one_with_its_own_program_gives_up_goes_to_the_others(self):
        host, other, apart = Country(100e6, host=True), Country(100e6), Country(200e6, program=True)
        org = split(host, other, apart)
        self.assertAlmostEqual(org.vars["te_io_saz"], 0.5, places=6)


class MeansTest(unittest.TestCase):
    """What an AI pays by its debt, and a start's first day (both found while building the 2026 agency, 2027-01-01)."""

    def means(self, **country):
        c = Country(1e9, host=True, **country)
        return Sums(Org([c])).value("te_io_sa_means", c)

    def test_an_ai_pays_by_what_its_debt_leaves_it(self):
        self.assertEqual(self.means(), 1)
        self.assertEqual(self.means(debt=0.9, balance=5), 1)        # in surplus it is paying its debt down
        self.assertEqual(self.means(debt=0.4, balance=-5), 1)
        self.assertAlmostEqual(self.means(debt=0.75, balance=-5), 0.5)
        self.assertEqual(self.means(debt=1, balance=-5), 0)
        self.assertEqual(self.means(debt=1.2, balance=-5), 0)
        self.assertEqual(self.means(trouble=True), 0)
        level = flat(block(VALUES, "te_io_sa_level"))
        self.assertIn("limit = { is_player = no } value = te_io_sa_means", level)
        self.assertNotIn("gold_reserves", VALUES + TRIGGERS + block(IO_VALUES, "te_io_why_agency"))

    def parts(self, *members):
        org = Org(list(members))
        return [Sums(org).value("te_io_sa_start_part", c) for c in members]

    def test_a_start_splits_by_size_on_a_day_gdp_reads_nothing(self):
        self.assertEqual(self.parts(Country(300e6, host=True, people=6e6), Country(100e6, people=9e6)), [0.75, 0.25])
        parts = self.parts(Country(300e6, host=True, people=6e6), Country(0, people=2e6), Country(100e6, people=2e6))
        self.assertAlmostEqual(parts[1], 0.2)       # two million at 50 a head, like the others
        self.assertAlmostEqual(sum(parts), 1)
        self.assertEqual(self.parts(Country(0, host=True, people=3e6), Country(0, people=1e6)), [0.75, 0.25])
        self.assertIn("name = te_io_saq_$M$ value = te_io_sa_start_part", flat(block(EFFECTS, "te_io_sa_start_milestone")))


class ChoiceTest(unittest.TestCase):
    def test_a_choice_to_pay_counts_from_the_next_month(self):
        """Paying double on the last day of a month alone counted as a month of it."""
        buttons = (ROOT / "common/scripted_guis/te_io_agency_sguis.txt").read_text(encoding="utf-8-sig")
        self.assertNotIn("te_io_sa_split", buttons)
        for button in ("none", "share", "double"):
            self.assertIn("from next month", LOC[f"te_io_sa_btn_{button}_tt"])


class ProgramTest(unittest.TestCase):
    def test_the_running_programs_figures_are_the_methods(self):
        for name, mission, tier in (("earth_orbit", 1, "= 1"), ("moon_mission", 2, "= 2"), ("mars_mission", 3, ">= 3")):
            method = block(METHODS, f"pm_{name}")
            for field, value in (("country_weekly_innovation_add", "innovation"), ("country_prestige_add", "prestige")):
                figure = re.search(rf"\b{field} = (\d+)", method).group(1)
                self.assertIn(f"te_io_sa_tier_shared {tier} }} value = {figure} ", flat(block(VALUES, f"te_io_sa_gives_{value}")), name)
            self.assertEqual(re.search(r"\bcountry_weekly_innovation_add = (\d+)", method).group(1),
                             re.search(r"\bcountry_weekly_innovation_max_add = (\d+)", method).group(1))

    def test_the_most_advanced_mission_asks_what_the_decisions_do(self):
        opens = flat(block(VALUES, "te_io_sa_open_to"))
        for word in ("space_exploration", "sr_completed_orbital", "knowledge_economy", "sr_completed_moon_landing", "sr_completed_probe"):
            self.assertIn(word, opens)
            self.assertIn(word, DECISIONS)

    def test_every_milestone_up_to_mars_is_handled_and_no_other(self):
        for name, call in (("te_io_sa_open", "te_io_sa_bring"), ("te_io_sa_seat_host", "te_io_sa_grant"), ("te_io_sa_release", "te_io_sa_keep"),
                           ("te_io_sa_month", "te_io_sa_count"), ("te_io_sa_enter", "te_io_sa_hand"), ("te_io_sa_rewards", "te_io_sa_reward")):
            self.assertEqual(re.findall(rf"\b{call} = \{{ M = (\w+) \}}", block(EFFECTS, name)), list(MILESTONES), name)
        for m in MILESTONES:
            self.assertIn(f"name = te_io_sap_{m} value = 0", block(EFFECTS, "te_io_sa_draft"))
            self.assertIn(f"te_io_sa_part_{m} = {{ value = var:te_io_saq_{m} }}", VALUES)
            self.assertIn(f"divide = sr_{m}_goal", VALUES)
            self.assertIn(f"te_io_sa_ms_{m}_t", LOC[f"te_io_sa_ms_{m}_line"])  # a cell with a bar for each since 2027-01-01, no more one line for all

    def test_research_speed_comes_in_full_beside_the_part(self):
        """part x the reward's own speed + the rest of it, in hundredths."""
        for m in ("moon_landing", "probe", "mars_landing"):
            value = flat(block(VALUES, f"te_io_sa_research_{m}"))
            first, later = re.findall(r"multiply = (\d+)", value)
            for name, hundredths in ((f"sr_first_{m}", first), (f"sr_{m}", later)):
                speed = float(re.search(r"country_tech_research_speed_mult = ([\d.]+)", block(REWARDS, name)).group(1))
                self.assertAlmostEqual(speed * 100, float(hundredths), msg=name)
            self.assertIn("country_tech_research_speed_mult = 0.01", block(MODIFIERS, f"te_io_mod_sr_{m}"))
        for m in ("suborbital", "orbital"):
            for name in (f"sr_first_{m}", f"sr_{m}"):
                self.assertNotIn("research_speed", block(REWARDS, name), name)


class HookTest(unittest.TestCase):
    def test_a_milestone_is_shared_before_it_is_told_and_forgotten(self):
        base = flat(block(SPACE, "sr_complete_milestone_effect_base"))
        done = base.index("hidden_effect = { te_io_sa_done")
        self.assertLess(base.index("sr_was_first_$MILESTONE$"), done)
        self.assertLess(done, base.index("sr_notify_milestone_achievement"))
        self.assertLess(done, base.index("remove_variable = sr_progress_$MILESTONE$"))

    def test_a_part_is_put_on_where_root_is_the_country(self):
        self.assertIn("te_io_sa_rewards = yes", block(EVENTS, "te_io_events.14"))
        calls = [p for p in ROOT.glob("common/**/*.txt") if "te_io_sa_rewards = yes" in code(str(p.relative_to(ROOT)))]
        self.assertEqual(calls, [])

    def test_a_member_has_no_program_of_its_own(self):
        self.assertEqual(DECISIONS.count("te_io_sa_may_run = yes"), 1)
        self.assertIn("te_io_sa_hosts = no", DECISIONS)
        self.assertIn("is_ai = no", block(TRIGGERS, "te_io_sa_past_mars"))

    def test_a_host_gets_its_progress_after_the_agency_has_ended(self):
        drop = block(EFFECTS, "te_io_sa_drop")
        self.assertLess(drop.index("te_io_sa_forget"), drop.index("te_io_sa_owe"), "forgetting takes what it is owed")
        for m in MILESTONES:
            self.assertIn(f"te_io_sa_owe = {{ M = {m} }}", drop)
            self.assertIn(f"te_io_sa_collect_one = {{ M = {m} }}", block(EFFECTS, "te_io_sa_collect"))
            self.assertIn(f"N = te_io_sao_{m} }}", block(EFFECTS, "te_io_sa_forget"))
        self.assertIn("has_variable = sr_active_$M$", block(EFFECTS, "te_io_sa_collect_one"))
        month = block(IO_EFFECTS, "te_io_month")
        self.assertLess(month.index("te_io_dissolve = yes"), month.index("te_io_sa_collect = yes"))

    def test_a_member_is_judged_by_the_agencys_mission(self):
        """Its own program is closed, so by its own the next one is always Earth Orbit."""
        self.assertIn("te_io_sa_next_room_with < 0", block(IO_VALUES, "te_io_why_agency"))
        room = flat(block(VALUES, "te_io_sa_next_room_with"))
        self.assertIn("te_io_outsider = no", room)
        self.assertIn("limit = { scope:te_io_o.var:te_io_sam <= 1 } value = sr_ai_mission_room_moon", room)

    def test_an_organization_without_a_host_ends(self):
        self.assertIn("te_io_sa_over = yes", block(IO_EFFECTS, "te_io_month"))
        self.assertIn("te_io_sa_patience = 120", VALUES)

    def test_a_country_sits_in_one_agency(self):
        self.assertIn("AND = { te_io_is_agency = yes scope:te_io_o = { te_io_is_agency = yes } }", flat(block(IO_TRIGGERS, "te_io_clashes")))


class SeatTest(unittest.TestCase):
    def test_multipliers_and_calls_match_the_modifiers(self):
        zero, put = block(EFFECTS, "te_io_sa_zero"), block(EFFECTS, "te_io_sa_put")
        for part in PARTS:
            with self.subTest(part=part):
                block(MODIFIERS, f"te_io_mod_{part}")
                self.assertIn(f"te_io_mult_{part} = {{ value = var:te_io_v_{part} }}", VALUES)
                self.assertIn(f"set_variable = {{ name = te_io_v_{part} value = 0 }}", zero)
                self.assertIn(f"te_io_apply = {{ N = {part} }}", put)
                self.assertIn(f"te_io_mod_{part}", LOC)
        refresh = block(IO_EFFECTS, "te_io_refresh")
        for call in ("te_io_sa_zero", "te_io_sa_seat", "te_io_sa_put"):
            self.assertIn(f"{call} = yes", refresh)

    def test_all_of_an_account_is_forgotten(self):
        forget = block(EFFECTS, "te_io_sa_forget")
        for name in ("te_io_sa_h", "te_io_sal", "te_io_sas", "te_io_sau", *(f"te_io_say_{m}" for m in MILESTONES)):
            self.assertIn(f"te_io_var_forget = {{ N = {name} }}", forget)


class VoteTest(unittest.TestCase):
    CODES = {12, 13, 14, 15, 16}

    def test_each_motion_is_moved_settled_judged_and_worded(self):
        moved = {int(n) for n in re.findall(r"te_io_sa_move = \{ C = (\d+) \}", EFFECTS + BUTTONS)}
        self.assertEqual(moved, self.CODES)
        for text in (block(EFFECTS, "te_io_sa_adopt"), block(VALUES, "te_io_sa_view")):
            self.assertEqual({int(n) for n in re.findall(r"te_io_ms \?= (\d+)", text)}, self.CODES)
        for kind, ms in (("te_io_mt", "te_io_ms"), ("te_io_ev_mt", "te_io_ev_ms"), ("te_io_aqm", "te_io_aqn")):
            self.assertEqual({int(n) for n in re.findall(rf"var:{kind} \?= 11 var:{ms} \?= (\d+)", CUSTOM)}, self.CODES | {17, 18}, kind)  # 17: a joint project's host (test_te_io_joint.py), 18: a rescue (test_te_io_fund.py)


class PageTest(unittest.TestCase):
    def test_the_window_offers_every_button(self):
        for op in range(1, 7):
            self.assertIn(f"'te_io_sao', MakeScopeValue( '(CFixedPoint){op}' )", GUI)
        for op in (20, 81, 82):
            self.assertIn(f"limit = {{ scope:op = {op} }}", SGUIS)
            self.assertIn(f"'op', MakeScopeValue( '(CFixedPoint){op}' )", GUI)

    def test_its_lines_read_nothing_a_page_has_not_saved(self):
        for name in re.findall(r"^(te_io_sa_\w+_t) = \{", CUSTOM, re.M):
            self.assertNotIn("te_io_sa_hosted", block(CUSTOM, name), name)
            self.assertNotIn("scope:", block(CUSTOM, name), name)

    def test_every_key_of_the_window_exists(self):
        for key in re.findall(r'(?:text|tooltip) = "(te_io_sa_\w+|te_io_found_missions)"', GUI) + re.findall(r"Localize\('(te_io_sa_\w+)'\)", GUI):
            self.assertIn(key, LOC)

    def test_the_reason_is_told(self):
        self.assertIn("te_io_why_agency = {", IO_VALUES)
        self.assertIn("te_io_why_agency", LOC["te_io_why_agency"])

    def test_the_notice_of_a_milestone_stands_while_it_waits(self):
        """te_io_ev_* is rewritten by the next organization's news, and named another one in the first game (2027-01-01)."""
        texts = [LOC[key] for key in LOC if key.startswith("te_io_events.15.")]
        self.assertTrue(texts)
        for text in texts:
            self.assertNotIn("te_io_ev_", text)
        self.assertIn("te_io_sa_won'", LOC["te_io_events.15.a_tt"])
        self.assertIn("name = te_io_sa_won ", flat(block(EFFECTS, "te_io_sa_award")))


class SavedOrganizationTest(unittest.TestCase):
    """What a country's own list of seats is asked has to know which organization it is about.

    te_io_sa_shares didn't save it, so te_io_outsider read an unset scope:te_io_o, the host counted as no member, and the
    22 members beside it had no Satellite Network (2026 start, test game of 2027-01-01)."""

    SAVES = ("save_scope_as", "save_temporary_scope_as")

    @classmethod
    def setUpClass(cls):
        texts = {path: code(path.relative_to(ROOT)) for folder in ("scripted_triggers", "scripted_effects", "script_values")
                 for path in (ROOT / "common" / folder).glob("*.txt")}
        cls.defs = {name: parse(body) for path, text in texts.items() if path.name.startswith("te_io_") for name, body in blocks(text).items()}
        cls.walkers = {name: parse(body) for text in texts.values() if "= te_io_in" in text
                       for name, body in blocks(text).items() if "= te_io_in" in body}
        cls.needs, before = set(), None
        while before != len(cls.needs):
            before = len(cls.needs)
            cls.needs |= {name for name, body in cls.defs.items() if name not in cls.needs and cls.unsaved(body)}

    @classmethod
    def unsaved(cls, body, saved=False):
        """The first thing in the body that reads scope:te_io_o before it is saved."""
        for key, op, value in body:
            if key in cls.SAVES and value == "te_io_o":
                saved = True
            if saved:
                return None
            for word in (key, value):
                if isinstance(word, str) and (word.startswith("scope:te_io_o") and op != "?=" or word.split(".")[-1] in cls.needs):
                    return word
            if isinstance(value, list):
                found = cls.unsaved(value)
                if found:
                    return found
                saved = str(value).count("'te_io_o'") > 0
        return None

    def walks(self, body):
        for _, _, value in body:
            if isinstance(value, list):
                if ("variable", "=", "te_io_in") in value:
                    yield value
                yield from self.walks(value)

    def test_every_walk_over_a_country_s_seats_saves_the_organization(self):
        self.assertIn("te_io_outsider", self.needs)
        self.assertIn("te_io_sa_hosted", self.needs)
        self.assertFalse("te_io_sa_shares" in self.needs, "te_io_sa_shares asks about scope:te_io_o without saving it")
        seen = 0
        for name, body in self.walkers.items():
            for walk in self.walks(body):
                seen += 1
                self.assertIsNone(self.unsaved(walk), name)
        self.assertGreater(seen, 10)


if __name__ == "__main__":
    unittest.main()
