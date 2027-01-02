"""Joint projects: international organizations with purpose 8 (docs/systems/mod_systems/joint_projects.md)."""

import re
import unittest
from pathlib import Path

from test_te_io_league import CUSTOM, GUI, IO_EFFECTS, IO_TRIGGERS, LOC, MODIFIERS, SGUIS, block, code, flat

ROOT = Path(__file__).resolve().parent
TRIGGERS = code("common/scripted_triggers/te_io_joint_triggers.txt")
VALUES = code("common/script_values/te_io_joint_values.txt")
EFFECTS = code("common/scripted_effects/te_io_joint_effects.txt")
IO_VALUES = code("common/script_values/te_io_values.txt")
EVENTS = code("events/te_io_events.txt")
MODIFIER_VALUES = VALUES + code("common/script_values/te_io_values.txt")

# work: (building, technology, the building's file)
WORKS = {
    1: ("suez_canal", "colonization"),
    2: ("panama_canal", "civilizing_mission"),
    3: ("wonder_channel_tunnel", "globalization"),
    4: ("wonder_international_space_station", "satellite_communications"),
    5: ("wonder_large_hadron_collider", "world_wide_web"),
    6: ("wonder_iter", "fusion_power"),
}
# The two that may begin early, by the cost of their technology's era.
RESEARCH = {5: "era_9", 6: "era_11"}
WONDERS = code("common/buildings/08_zz_te_wonders.txt")


def number(name):
    return float(re.search(rf"^{name} = (-?[\d.]+)", VALUES, re.M).group(1))


def figure(modifier, field):
    return float(re.search(rf"\b{field} = (-?[\d.]+)", block(MODIFIERS, modifier)).group(1))


class WorkTest(unittest.TestCase):
    def test_each_work_has_its_building_and_technology_everywhere(self):
        tech, scan, raised = (flat(block(TRIGGERS, "te_io_jp_tech")), block(EFFECTS, "te_io_jp_scan"), block(EFFECTS, "te_io_jp_finish"))
        for p, (building, technology) in WORKS.items():
            with self.subTest(work=p):
                begins = f"te_io_jp_begins_{p} = yes" if p in RESEARCH else f"has_technology_researched = {technology}"
                self.assertIn(f"var:te_io_jp_k = {p} {begins} ", tech)
                self.assertIn(f"te_io_jp_scan_one = {{ P = {p} B = {building} }}", scan)
                self.assertIn(f"te_io_jp_stand = {{ P = {p} B = {building} }}", block(EFFECTS, "te_io_jp_over"))
                self.assertIn(f"te_io_jp_raise = {{ P = {p} B = {building} T = {technology} }}", raised)
                self.assertIn(f"te_io_jp_ai_open = {{ P = {p} T = {technology} }}", TRIGGERS)
                self.assertIn(f"trigger = {{ te_io_jp_ai_open = {{ P = {p} T = {technology} }} }}", EFFECTS)
                self.assertIn(f"GetTechnology('{technology}')", LOC[f"te_io_jp_c_{p}_tt"])
                self.assertIn(f"te_io_nm_{800 + p}", LOC)

    def test_the_wonders_ask_the_technology_the_work_does(self):
        """create_building builds nothing where the owner lacks it."""
        for p in (3, 4, 5, 6):
            building, technology = WORKS[p]
            body = block(WONDERS, f"building_{building}")
            self.assertRegex(body, rf"unlocking_technologies = \{{\s*{technology}\s*\}}")
            self.assertRegex(body, r"possible = \{\s*owner = \{\s*te_io_jp_alone = yes")

    def test_a_destroyed_work_can_be_built_again(self):
        """Both the mark and the organization that finished it keep the work closed (te_io_jp_open)."""
        scan, stand = (flat(block(EFFECTS, name)) for name in ("te_io_jp_scan_one", "te_io_jp_stand"))
        for body in (scan, stand):
            self.assertIn("remove_global_variable = te_io_jpw_$P$", body)
        self.assertIn("else_if = { limit = { has_global_variable = te_io_jpw_$P$ NOT = { any_country = {", scan)
        self.assertIn("set_variable = { name = te_io_jpx value = 1 }", stand)
        self.assertIn("te_io_jp_scan = yes", block(EFFECTS, "te_io_jp_ai_pick"))

    def test_every_part_of_an_account_is_forgotten(self):
        forget = block(EFFECTS, "te_io_jp_forget")
        for name in set(re.findall(r"\bte_io_jp[lkyq]_\$P\$", EFFECTS)):
            self.assertIn(f"te_io_var_forget = {{ N = {name} }}", forget)
        for name in ("te_io_jp_drop", "te_io_jp_teardown"):
            self.assertTrue(set(re.findall(r"P = (\d)", block(EFFECTS, name))) == set("123456"), name)

    def test_the_owners_terms_are_read_for_the_canals_alone(self):
        """The game logs te_io_jpo_4 as used and never set where any call reads it for a work that isn't a canal."""
        forget = block(EFFECTS, "te_io_jp_forget_terms")
        readers = {name for name, body in re.findall(r"^(te_io_jp_\w+) = \{\n(.*?)^\}", EFFECTS, re.M | re.S)
                   if re.search(r"te_io_jp[oi]_\$P\$", body)}
        self.assertEqual(readers, {"te_io_jp_terms_one", "te_io_jp_settle_up", "te_io_jp_forget_terms"})
        for name in readers | {"te_io_jp_drop_terms"}:
            self.assertEqual(set(re.findall(rf"\b{name} = \{{ P = (\d)", EFFECTS)), set("12"), name)
        for part in "oi":
            self.assertIn(f"te_io_var_forget = {{ N = te_io_jp{part}_$P$ }}", forget)


class FinishedTest(unittest.TestCase):
    """te_io_events.18 tells the members that are players, as they chose under Popups."""

    def test_every_work_has_its_words_and_its_part(self):
        event = flat(block(EVENTS, "te_io_events.18"))
        words = (ROOT / "localization/english/te_events_l_english.yml").read_text(encoding="utf-8-sig")
        for p in WORKS:
            with self.subTest(work=p):
                for kind in "df":
                    self.assertIn(f"var:te_io_jp ?= {p} }} }} desc = te_io_events.18.{kind}_{p} }}", event)
                self.assertIn(f"var:te_io_jpq_{p} > 0 }} custom_tooltip = te_io_events.18.a_{p} }}", event)
                line = re.search(rf"^ te_io_events\.18\.a_{p}:0 (.*)$", words, re.M).group(1)
                self.assertIn(f"Var('te_io_jpq_{p}')", line)
                self.assertIn(f"$te_io_jp_gift_{p}$", line)
                self.assertIn(f"+{figure(f'te_io_mod_jp{p}', 'country_prestige_mult') * 100:g}%", line)

    def test_it_comes_after_the_parts_are_weighed(self):
        finish = flat(block(EFFECTS, "te_io_jp_finish"))
        tell = finish.index("te_pop_tell = { KEY = io_works EVENT = te_io_events.18 NOTICE = te_io_msg_work_done }")
        self.assertLess(finish.index("te_io_jp_weigh = { P = 6 }"), tell)
        self.assertLess(finish.index("save_scope_as = te_io_c"), tell)
        self.assertLess(finish.index("te_io_ev_carry = yes"), tell)


class EarlyTest(unittest.TestCase):
    """The collider and the reactor begin before their technology is known, and bring research toward it."""

    def test_what_leads_to_each_is_what_its_technology_asks(self):
        technologies = "".join(code(str(p.relative_to(ROOT))) for p in sorted(ROOT.glob("common/technology/technologies/era_*.txt")))
        eras = code("common/technology/eras/00_eras.txt")
        for p, era in RESEARCH.items():
            with self.subTest(work=p):
                technology = WORKS[p][1]
                body = block(technologies, technology)
                self.assertIn(f"era = {era}", body)
                asked = set(re.search(r"unlocking_technologies = \{([^}]*)\}", body).group(1).split())
                leads = re.search(rf"^te_io_jp_leads_{p} = \{{(.*?)\}}", TRIGGERS, re.M | re.S).group(1)
                self.assertEqual(asked, set(re.findall(r"has_technology_researched = (\w+)", leads)))
                for lead in asked | {technology}:
                    self.assertIn(f"GetTechnology('{lead}')", LOC[f"te_io_jp_c_{p}_tt"])
                cost = float(re.search(r"technology_cost = (\d+)", block(eras, era)).group(1))
                self.assertIn(f"te_io_jp_teach_one = {{ P = {p} T = {technology} N = {cost * 0.0025:g} }}", EFFECTS)
                self.assertIn(f"te_io_jp_ai_early_open = {{ P = {p} T = {technology} }}", TRIGGERS)

    def test_the_texts_give_the_research(self):
        quarter = number("te_io_jp_research_steps") * 0.25
        self.assertIn(f"+{quarter:g}%", LOC["te_io_jp_ours_tt"])
        self.assertIn(f"+{number('te_io_jp_research_most') * 0.25:g}%", LOC["te_io_jp_ours_tt"])
        self.assertEqual(number("te_io_jp_research_most"), 4 * number("te_io_jp_research_steps") * number("te_io_jp_part_most"))
        for p in RESEARCH:
            self.assertIn(f"+{4 * quarter:g}%", LOC[f"te_io_jp_c_{p}_tt"])

    def test_a_steady_member_has_the_whole_and_no_second_project_gives_more(self):
        def given(share, had=0):
            for quarter in range(1, 5):
                effort = min(share * quarter / 4, number("te_io_jp_part_most"))
                steps = round(min(effort * 4 / quarter, number("te_io_jp_part_most")) * number("te_io_jp_research_steps"))
                had += min(steps, number("te_io_jp_research_most") - had)
            return had * 0.25
        self.assertEqual(given(1), 10)
        self.assertEqual(given(2), 15)
        self.assertEqual(given(0), 0)
        self.assertEqual(given(1, had=40), 15)
        self.assertNotIn("te_io_jpe", block(EFFECTS, "te_io_jp_forget"))

    def test_it_opens_only_once_the_host_knows(self):
        month = flat(block(EFFECTS, "te_io_jp_month"))
        self.assertLess(month.index("te_io_jp_waits = yes"), month.index("te_io_jp_finish = yes"))
        self.assertIn("else_if = { limit = { has_variable = te_io_jpb var:te_io_jpd >= var:te_io_jpb te_io_jp_hosted = yes }", month)

    def test_the_host_is_voted_on_and_pays_double(self):
        self.assertIn("te_io_jp_adopt = yes", block(IO_EFFECTS, "te_io_motion_close"))
        self.assertIn("te_io_jp_ai_bid = yes", block(IO_EFFECTS, "te_io_ai_move"))
        for name, key in (("te_io_motion_rule_t", "te_io_jp_m_17"), ("te_io_ev_rule_t", "te_io_jp_ev_m_17"), ("te_io_ask_rule_t", "te_io_jp_ask_m_17")):
            self.assertIn(key, CUSTOM, name)
        for value in ("te_io_jp_level", "te_io_jp_level_now"):
            self.assertRegex(flat(block(VALUES, value)), r"te_io_jp_hosts(_now)? = yes \} value = 2")
        self.assertIn("is_player = no } value = te_io_sa_means if = { limit = { te_io_jp_hosts = yes } multiply = 2 }", flat(block(VALUES, "te_io_jp_level")))
        self.assertIn('text = "te_io_jp_btn_host"', GUI)

    def test_an_ai_pays_by_its_debt_and_not_its_gold(self):
        # Members with any gold were 3% of a 2026 ITER's economy, and its host had none (2027-01-01).
        for text in (VALUES, TRIGGERS, block(IO_VALUES, "te_io_why_joint")):
            self.assertNotIn("gold_reserves", text)
        self.assertIn("value = te_io_sa_means subtract = 1 multiply = 40", flat(block(IO_VALUES, "te_io_why_joint")))
        for name in ("te_io_jp_ai_stands", "te_io_jp_ai_any", "te_io_jp_ai_early"):
            self.assertIn("te_io_sa_means >= 1", block(TRIGGERS, name), name)


class SeatTest(unittest.TestCase):
    def test_multipliers_and_calls_match_the_modifiers(self):
        zero, put = block(EFFECTS, "te_io_jp_zero"), block(EFFECTS, "te_io_jp_put")
        for part in ("jpd", "jpg", *(f"jp{p}" for p in WORKS)):
            with self.subTest(part=part):
                block(MODIFIERS, f"te_io_mod_{part}")
                self.assertIn(f"te_io_mult_{part} = {{ value = var:te_io_v_{part} }}", MODIFIER_VALUES)
                self.assertIn(f"set_variable = {{ name = te_io_v_{part} value = 0 }}", zero)
                self.assertIn(f"te_io_apply = {{ N = {part} }}", put)
                self.assertIn(f"te_io_mod_{part}", LOC)
        refresh = block(IO_EFFECTS, "te_io_refresh")
        for call in ("te_io_jp_zero", "te_io_jp_seat", "te_io_jp_put"):
            self.assertIn(f"{call} = yes", refresh)

    def test_it_stands_alone(self):
        self.assertIn("limit = { var:te_io_pk = 8 } te_io_jp_free = yes", flat(block(IO_TRIGGERS, "te_io_pick_open")))
        pick = block(EFFECTS, "te_io_jp_pick")
        for k in (1, 2, 3, 4, 6, 7):
            self.assertIn(f"te_io_var_forget = {{ N = te_io_pk_{k} }}", pick)
        self.assertIn("te_io_jp_unpick = yes", SGUIS)
        self.assertIn("te_io_btn_joint = yes", block(SGUIS, "te_io_found_sgui"))

    def test_a_founder_may_build_alone(self):
        self.assertIn("te_io_is_joint = yes", block(TRIGGERS, "te_io_found_enough"))

    def test_only_a_host_that_walks_out_is_punished(self):
        self.assertIn("te_io_jp_walk_out = yes", block(IO_EFFECTS, "te_io_leave"))
        for name in ("te_io_part", "te_io_seat_empty"):
            self.assertNotIn("te_io_jp_walk_out", block(IO_EFFECTS, name))
        self.assertIn("var:te_io_jpz ?= scope:te_io_c", block(EFFECTS, "te_io_jp_watch"))

    def test_a_vote_on_the_host_begun_in_time_counts(self):
        self.assertNotIn("te_io_jp_site_open", block(EFFECTS, "te_io_jp_adopt"))

    def test_a_subject_brought_in_has_no_part(self):
        self.assertIn("NOT = { te_io_sits_under = { C = te_io_jpt } }", block(TRIGGERS, "te_io_jp_seated"))

    def test_the_rewards_stop_without_the_host(self):
        self.assertIn("te_io_jp_runs = yes", block(EFFECTS, "te_io_jp_reap"))
        self.assertIn("te_io_jp_hosted = yes", block(TRIGGERS, "te_io_jp_runs"))


class MoneyTest(unittest.TestCase):
    """The formulas of te_io_joint_values.txt, by hand: what a month asks and what the end gives."""

    def rate(self, bill, payers):
        """payers: (GDP, level)."""
        pledged = sum(gdp / 1000 * level for gdp, level in payers)
        return min(bill / number("te_io_jp_years") / max(pledged, 1), number("te_io_jp_most")) if pledged > 0 else 0

    def test_a_large_group_pays_the_bill_in_the_years_set(self):
        payers = [(200e6, 1), (100e6, 1), (50e6, 2)]
        bill = 4e6
        rate = self.rate(bill, payers)
        self.assertLess(rate, number("te_io_jp_most"))
        a_year = sum(gdp / 52000 * rate * level * 52 for gdp, level in payers)
        self.assertAlmostEqual(a_year * number("te_io_jp_years"), bill, delta=1)

    def test_a_start_may_give_a_work_more_years(self):
        self.assertIn("divide = te_io_jp_span", block(VALUES, "te_io_jp_rate"))
        self.assertIn("value = var:te_io_jpn", block(VALUES, "te_io_jp_span"))
        self.assertIn("min = te_io_jp_years", block(VALUES, "te_io_jp_span"))

    def test_no_share_passes_the_cap(self):
        rate = self.rate(4e6, [(10e6, 1)])
        self.assertEqual(rate, number("te_io_jp_most"))
        self.assertAlmostEqual(10e6 / 52000 * rate * 52 / 10e6, 0.005)
        self.assertIn("0.5%", LOC["te_io_seat_8"])

    def test_nobody_pays_nothing_is_asked(self):
        self.assertEqual(self.rate(4e6, [(10e6, 0)]), 0)

    def test_a_reward_follows_the_part_paid(self):
        def effort(paid, gdp, bill, wealth):
            return max(0, min(paid / bill * wealth / gdp, number("te_io_jp_part_most")))
        self.assertAlmostEqual(effort(4e6, 10e6, 4e6, 10e6), 1)  # alone
        self.assertAlmostEqual(effort(2e6, 10e6, 4e6, 20e6), 1)
        self.assertAlmostEqual(effort(1e6, 10e6, 4e6, 20e6), 0.5)
        self.assertEqual(effort(4e6, 10e6, 4e6, 40e6), 1.5)
        self.assertEqual(effort(0, 10e6, 4e6, 20e6), 0)
        self.assertIn("150%", LOC["te_io_jp_ours_tt"])


    def test_a_member_is_credited_with_what_it_was_charged(self):
        """Paying double on the last day of a month alone counted as a month of it."""
        for name in ("te_io_jp_credit", "te_io_jp_charge"):
            self.assertIn("te_io_jpk_$P$", block(EFFECTS, name))
            self.assertNotIn("te_io_jp_due", block(EFFECTS, name))
        self.assertIn("name = te_io_jpk_$P$ value = te_io_jp_due", block(EFFECTS, "te_io_jp_ask"))
        month = flat(block(EFFECTS, "te_io_jp_month"))
        self.assertLess(month.index("te_io_jp_collect = yes"), month.index("te_io_jp_ask = {"))
        self.assertLess(month.index("name = te_io_jpr value = te_io_jp_rate"), month.index("te_io_jp_ask = {"))

    def test_a_lone_payer_is_quoted_what_it_would_pay(self):
        share, double = (flat(block(VALUES, f"te_io_jp_{n}_now")) for n in ("share", "double"))
        self.assertIn("te_io_jp_idle = yes } } value = gdp divide = 52000 multiply = te_io_jp_most divide = te_io_jp_tip_now max = te_io_jp_alone_now", share)
        self.assertIn("max = { value = te_io_jp_alone_now multiply = te_io_jp_tip_now }", double)
        self.assertIn("divide = var:te_io_vo.te_io_jp_span", block(VALUES, "te_io_jp_alone_now"))


class TermsTest(unittest.TestCase):
    """Rules 17 and 18: what the owner of a canal's land gets, and what it accepts on tolls."""

    def test_only_a_new_canal_has_them(self):
        draft = flat(block(EFFECTS, "te_io_jp_draft_terms"))
        for rule in (17, 18):
            self.assertIn(f"name = te_io_u_{rule} value = 2", draft)
            self.assertIn(f"te_io_rule_fill = {{ N = {rule} D = 1 }}", block(IO_EFFECTS, "te_io_rules_late"))
        self.assertIn("te_io_jp_terms = yes", draft)
        self.assertIn("te_io_jp_canal = yes", block(TRIGGERS, "te_io_jp_terms"))

    def test_the_owner_pays_nothing_unless_it_chooses_to_and_has_all_of_the_reward(self):
        self.assertIn("if = { limit = { te_io_jp_spared = yes te_io_jp_chose = no } value = 0 }", flat(block(VALUES, "te_io_jp_level")))
        self.assertIn("if = { limit = { te_io_jp_spared = yes } min = 1 }", flat(block(VALUES, "te_io_jp_won")))
        self.assertIn("te_io_jp_paid > 0", block(VALUES, "te_io_jp_wealth"))
        self.assertIn("te_io_brought = no", block(TRIGGERS, "te_io_jp_spared"))  # somebody else can pay

    def test_the_payment_and_the_rent_are_what_the_texts_say_and_pass_no_cap(self):
        tip, rent, most = number("te_io_jp_tip"), number("te_io_jp_rent_part"), number("te_io_jp_most")
        self.assertIn(f"{(tip - 1) * 100:.0f}%", LOC["te_io_u_17_3_tt"])
        self.assertIn(f"{rent * 100:.0f}%", LOC["te_io_u_17_4_tt"])
        # A payer at the cap: its share and the part on top are 0.5% of its GDP together.
        gdp = 10e6
        self.assertAlmostEqual(gdp / 52000 * (most / tip) * tip * 52 / gdp, 0.005)
        self.assertIn("divide = te_io_jp_tip", block(VALUES, "te_io_jp_rate_most"))
        self.assertIn("max = te_io_jp_most", block(VALUES, "te_io_jp_rent_rate"))
        # Five million, by 400 million of GDP: 100,000 a year.
        payers, bill = [300e6, 100e6], 5e6
        rate = bill * rent / (sum(payers) / 1000)
        self.assertAlmostEqual(sum(g / 52000 * rate for g in payers) * 52, 100000)

    def test_an_ai_owner_joins_at_the_relations_the_design_gives(self):
        """Joining takes te_io_join_at; the stance is half the relations, 20 for the fit and 25 for the project, and the terms' worth."""
        join = float(re.search(r"^te_io_join_at = (\d+)", IO_VALUES, re.M).group(1))
        worth = flat(block(VALUES, "te_io_jp_worth"))
        gets = [float(n) for n in re.findall(r"value = (-?\d+)\b", worth)]
        self.assertEqual(gets, [-30, -10, 10])
        self.assertIn("multiply = 10", block(VALUES, "te_io_jp_worth_tolls"))
        need = {(g, c): (join - 20 - 25 - w + 10 * c) * 2 for g, w in enumerate(gets) for c in range(3)}
        self.assertEqual([need[0, c] for c in range(3)], [30, 50, 70])
        self.assertEqual([need[1, c] for c in range(3)], [-10, 10, 30])
        self.assertEqual([need[2, c] for c in range(3)], [-50, -30, -10])
        why = flat(block(IO_VALUES, "te_io_why_joint"))
        self.assertIn("add = scope:te_io_o.te_io_jp_worth } else_if = { limit = { te_io_jp_holds = yes } add = 40 }", why)
        self.assertIn("te_io_jp_spared = no", why)  # its debt doesn't count

    def test_a_player_that_owns_the_land_is_asked_once_for_each_offer(self):
        welcome = flat(block(EFFECTS, "te_io_jp_welcome"))
        asked = welcome[:welcome.index("te_io_jp_invite = yes")]
        self.assertIn("te_io_jp_told = no", asked)
        self.assertIn("is_player = yes", asked)
        self.assertNotIn("te_io_u_1 ", asked)
        for kept in ("te_io_jpa value = var:te_io_jps.owner", "te_io_jpao value = te_io_jp_offer"):
            self.assertIn(kept, asked)
        self.assertEqual(block(EFFECTS, "te_io_jp_month").count("te_io_jp_welcome = yes"), 2)

    def test_only_the_seated_owner_asks_for_other_terms(self):
        rule = flat(block(SGUIS, "te_io_rule_sgui"))
        self.assertRegex(rule, r"scope:op >= 171 .{0,120}te_io_jp_hosted = yes \} \} custom_tooltip = \{ text = te_io_jp_need_owner te_io_jp_holds = yes")

    def test_the_toll_article_is_scripts_own_and_carries_the_base_games_flag(self):
        articles = code("common/treaty_articles/137_canal_tolls.txt")
        body = block(articles, "te_io_canal_passage")
        self.assertIn("is_toll_exemption", body)
        self.assertEqual(body.count("has_variable = te_io_jptc"), 2)
        tolls = block(EFFECTS, "te_io_jp_tolls")
        self.assertLess(tolls.index("te_io_jp_tolls_end"), tolls.index("te_io_jp_toll_sign"))
        self.assertIn("te_io_jp_tolls = yes", block(IO_EFFECTS, "te_io_month"))
        self.assertIn("te_io_jp_tolls = yes", block(EFFECTS, "te_io_jp_teardown"))

    def test_a_canal_nobody_pays_for_has_no_fortifications(self):
        self.assertIn("state_building_naval_fortification_max_level_add = -1000", block(MODIFIERS, "te_io_mod_canal_open"))
        forts = flat(block(EFFECTS, "te_io_jp_forts"))
        for step in ("add_modifier = { name = te_io_mod_canal_open }", "remove_building = building_naval_fortification",
                     "post_notification = te_io_msg_forts", "else_if = { limit = { has_modifier = te_io_mod_canal_open } remove_modifier"):
            self.assertIn(step, forts)
        self.assertIn("var:te_io_u_18 ?= 3", block(TRIGGERS, "te_io_jp_state_open"))
        tolls = block(EFFECTS, "te_io_jp_tolls")
        for p, region in ((1, "STATE_SINAI"), (2, "STATE_PANAMA")):
            self.assertIn(f"te_io_jp_forts = {{ P = {p} R = {region} }}", tolls)


class WordsTest(unittest.TestCase):
    def test_the_texts_give_the_figures(self):
        for p, (field, scale) in {1: ("state_trade_capacity_mult", 100), 2: ("state_trade_capacity_mult", 100), 3: ("state_trade_advantage_mult", 100),
                                  4: ("country_space_race_progress_add", 1), 5: ("country_weekly_innovation_mult", 100),
                                  6: ("country_weekly_innovation_mult", 100)}.items():
            value = figure(f"te_io_mod_jp{p}", field) * scale
            self.assertIn(f"+{value:g}", LOC[f"te_io_jp_gift_{p}"])
            self.assertEqual(figure(f"te_io_mod_jp{p}", "country_prestige_mult"), 0.02)
        self.assertIn("+2%", LOC["te_io_gives_8"])
        line = LOC["te_io_jp_line_tt"]
        self.assertEqual(number("te_io_jp_years"), 4)
        self.assertIn("four years", line)
        self.assertIn(f"{-number('te_io_jp_breach_relations'):g}#! relations", line)
        self.assertIn(f"{number('te_io_jp_breach_infamy'):g}#! [concept_infamy]", line)
        self.assertEqual(number("te_io_jp_patience"), 120)
        self.assertIn("ten years", LOC["te_io_jp_line_no_host"])

    def test_every_state_of_the_work_has_a_line(self):
        for name in ("te_io_jp_line_t", "te_io_jp_ours_t", "te_io_jp_gift_t", "te_io_jp_work_t"):
            for key in re.findall(r"localization_key = (\w+)", block(CUSTOM, name)):
                self.assertIn(key, LOC)

    def test_the_window_offers_every_work_and_every_payment(self):
        for p in WORKS:
            self.assertIn(f'text = "te_io_jp_c_{p}"', GUI)
        for name in ("none", "share", "double"):
            self.assertIn(f'text = "te_io_jp_btn_{name}"', GUI)

    def test_the_self_check_reads_the_building(self):
        self.assertIn("TE_SELF_CHECK", EVENTS)
        self.assertIn("te_io_joint_built", EVENTS)
        self.assertIn("id = te_io_events.12", block(EFFECTS, "te_io_jp_finish"))


class PageScopeTest(unittest.TestCase):
    """The page has no scope:te_io_o. A value that read it there, for each member and each frame, wrote 12,000 lines a second to
    error.log (the second laptop game, 2026-12-31)."""

    def test_no_value_a_page_asks_for_needs_a_saved_scope(self):
        defs = {}
        for folder in ("script_values", "scripted_triggers"):
            for path in sorted(ROOT.glob(f"common/{folder}/te_io*.txt")):
                text = code(str(path.relative_to(ROOT)))
                for m in re.finditer(r"^(\w+) = (\{.*?^\}|\{[^\n]*\}|[^\n{]+)$", text, re.M | re.S):
                    defs[m.group(1)] = m.group(2)
        texts = [p.read_text(encoding="utf-8-sig") for p in (*ROOT.glob("gui/**/*.gui"), *ROOT.glob("localization/english/*.yml"))]
        # SCOPE is a tooltip of script, which has what the script saved.
        asked = {m for t in texts for m in re.findall(r"\bMakeScope\.ScriptValue\( ?'(te_io_\w+)'", t)}
        self.assertIn("te_io_jp_show_done", asked)

        def unsaved(name, saved, seen):
            body = defs.get(name, "")
            saved = saved | set(re.findall(r"save_(?:temporary_)?scope_as = (\w+)", body))
            found = {f"{name} reads scope:{s}" for s in re.findall(r"scope:(te_io_\w+)", body) if s not in saved}
            for word in set(re.findall(r"\bte_io_\w+", body)) & defs.keys() - seen:
                seen.add(word)
                found |= unsaved(word, saved, seen)
            return found

        self.assertTrue(unsaved("te_io_jp_left", set(), {"te_io_jp_left"}), "the check finds nothing where it should")
        for name in sorted(asked):
            with self.subTest(value=name):
                self.assertEqual(set(), unsaved(name, set(), {name}))

    def test_the_months_to_go_are_kept_where_they_can_change(self):
        self.assertIn("GetVariableValue('te_io_jpm')", LOC["te_io_jp_line_pace"])
        month = flat(block(EFFECTS, "te_io_jp_month"))
        self.assertIn("name = te_io_jpr value = te_io_jp_rate } te_io_jp_time = yes", month)
        self.assertIn("scope:te_io_o = { te_io_jp_time = yes }", flat(code("common/scripted_guis/te_io_joint_sguis.txt")))


if __name__ == "__main__":
    unittest.main()
