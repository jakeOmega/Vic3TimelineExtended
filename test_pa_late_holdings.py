"""Private Actors, the late-era holdings (the "Private Actors: late-era holdings" design, approved 2026-12-19;
docs/systems/mod_systems/private_actors.md § Late-era holdings): the shared plumbing, the Launch Provider and the
Security Contractor.

What is pinned here: each late holding has the strength module's pieces (its values, its trend, its place in the buy
order and the reserve, its step from the firm's quarter, its row copy); retrenchment cuts it before the press, at a
stage below the press's; its founding and its end write ledger lines that have text; the Launch Provider's modifier is
written from one site and removed by the teardown; its Funds factor and its ceiling read the country's Space Program
mark, which the quarter writes before the walk of the firms; the Security Contractor cuts its concessions' Trouble as
the last factor of the Trouble value, and is first bought under Security of Its Assets Abroad; the Offshore Subsidiary
stays secret until exposed (its row 0, its lines KNOWN 0) and its shelter debits the home treasury.

Run: .venv/bin/python -m pytest test_pa_late_holdings.py -q
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LATE = ("lch", "sec", "lob", "dat", "off")
VALUES = "common/script_values/te_pa_late_values.txt"
EFFECTS = "common/scripted_effects/te_pa_late_effects.txt"
TRIGGERS = "common/scripted_triggers/te_pa_late_triggers.txt"
STRENGTH = "common/scripted_effects/te_pa_strength_effects.txt"
STRENGTH_VALUES = "common/script_values/te_pa_strength_values.txt"
CORE = "common/scripted_effects/te_pa_core_effects.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
RELIEF = "common/scripted_effects/te_pa_relief_effects.txt"
RELIEF_VALUES = "common/script_values/te_pa_relief_values.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"


def read(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def block(text: str, name: str) -> str:
    m = re.search(rf"^{re.escape(name)} = \{{", text, re.M)
    if not m:
        raise AssertionError(f"no {name} block")
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[m.end():i]
        i += 1


def number(text: str, name: str) -> float:
    m = re.search(rf"^{re.escape(name)} = ([\d.]+)\s*$", text, re.M)
    if not m:
        raise AssertionError(f"no {name}")
    return float(m.group(1))


class PiecesTest(unittest.TestCase):
    def test_each_has_the_strength_modules_values(self):
        values = read(VALUES)
        for h in LATE:
            for name in (f"te_pa_v_{h}", f"te_pa_v_{h}_upk", f"te_pa_{h}_ceiling_value", f"te_pa_{h}_price_value",
                         f"te_pa_{h}_upkeep_value", f"te_pa_{h}_unpaid_quarter", f"te_pa_ct_{h}_raw"):
                with self.subTest(holding=h, value=name):
                    block(values, name)
            self.assertIn("te_pa_price_factor_value", block(values, f"te_pa_{h}_price_value"))
            # the Offshore Subsidiary is Survival's: retrenchment never cuts it
            self.assertEqual(f"STAGE = te_pa_retrench_{h}" in block(values, f"te_pa_{h}_upkeep_value"), h != "off")
            self.assertRegex(values, rf"(?m)^te_pa_{h}_in_conn = 0$")
            self.assertIn(f"te_pa_ct_terms_{h} = {{", read(STRENGTH))

    def test_each_is_bought_kept_and_shown(self):
        strength = read(STRENGTH)
        order = block(strength, "te_pa_strength_buy_order")
        trend = block(strength, "te_pa_strength_buy_quarter")
        reserve = block(read(STRENGTH_VALUES), "te_pa_st_reserve_value")
        effects = read(EFFECTS)
        for h in LATE:
            with self.subTest(holding=h):
                # bought in every firm branch of the order, its trend measured, its upkeep in the reserve
                self.assertEqual(order.count(f"te_pa_strength_buy = {{ H = {h} N = $N$ }}"), 7)
                self.assertIn(f"te_pa_strength_trend = {{ H = {h} }}", trend)
                self.assertIn(f"add = te_pa_v_{h}_upk", reserve)
                if h == "off":
                    # secret until exposed: its own quarter and row (te_pa_off_quarter, te_pa_off_row)
                    self.assertIn("te_pa_off_quarter = yes", block(effects, "te_pa_late_firm_quarter"))
                    self.assertIn("te_pa_off_row = yes", block(effects, "te_pa_late_row"))
                else:
                    self.assertRegex(block(effects, "te_pa_late_firm_quarter"), rf"te_pa_late_quarter = \{{ H = {h} END = \d+ \}}")
                    self.assertIn(f"te_pa_late_row_one = {{ H = {h} }}", block(effects, "te_pa_late_row"))
                self.assertIn(f"te_pa_holding_scale_one = {{ H = {h} KEEP = $KEEP$ }}", block(effects, "te_pa_late_scale"))
                self.assertIn(f"te_pa_drop = {{ VAR = te_pa_{h} }}", block(effects, "te_pa_late_clear"))
                self.assertIn(f"has_variable = te_pa_r_{h} var:te_pa_r_{h} > 0",
                              block(read(CORE_VALUES), "te_pa_row_holdings_count"))
        # A Technical Lead's holding first under that goal
        seven = order[order.index("var:te_pa_goal ?= 7"):]
        self.assertTrue(seven.split("\n")[1].strip().startswith("te_pa_strength_buy = { H = lch"))
        # Security of Its Assets Abroad's first under that goal
        three = order[order.index("var:te_pa_goal ?= 3"):]
        self.assertTrue(three.split("\n")[1].strip().startswith("te_pa_strength_buy = { H = sec"))
        # A Friendly Law's first under that goal, before the press
        four = order[order.index("var:te_pa_goal ?= 4"):]
        self.assertTrue(four.split("\n")[1].strip().startswith("te_pa_strength_buy = { H = lob"))

    def test_the_quarter_runs_them_in_order(self):
        quarter = block(read(CORE), "te_pa_quarter")
        at = [quarter.index(s) for s in ("te_pa_late_country_start = yes", "te_pa_politics_firm_quarter = yes",
                                         "te_pa_late_firm_quarter = yes", "te_pa_strength_buy_quarter = yes",
                                         "te_pa_late_country_end = yes")]
        self.assertEqual(at, sorted(at))
        self.assertIn("te_pa_late_row = yes", block(read(CORE), "te_pa_row_sync"))
        self.assertIn("te_pa_late_clear = yes", block(read(CORE), "te_pa_clear_firm"))
        self.assertIn("te_pa_late_teardown = yes", block(read(CORE), "te_pa_teardown"))

    def test_the_turn_founds_them(self):
        trust = read("common/scripted_effects/te_pa_trust_effects.txt")
        act = block(trust, "te_pa_act")
        self.assertLess(act.index("te_pa_do_found_lab = yes"), act.index("te_pa_late_act = yes"))
        self.assertIn("te_pa_late_diversify = yes", act)
        triggers = read("common/scripted_triggers/te_pa_trust_triggers.txt")
        self.assertIn("te_pa_late_can_diversify = yes", block(triggers, "te_pa_can_diversify"))
        for h in LATE:
            self.assertIn(f"te_pa_dv_full_one = {{ H = {h} }}", block(triggers, "te_pa_dv_full"))
            self.assertIn(f"te_pa_dv_full_one = {{ H = {h} }}", block(triggers, "te_pa_dv_built"))
            late = read(TRIGGERS)
            self.assertIn(f"te_pa_can_found_{h}_but_money = {{", late)
            self.assertIn(f"te_pa_late_open_{h} = {{", late)


class RetrenchmentTest(unittest.TestCase):
    def test_cut_first_below_the_press(self):
        press = number(read(RELIEF_VALUES), "te_pa_retrench_press")
        step = block(read(RELIEF), "te_pa_retrench_step")
        for h in LATE:
            if h == "off":
                continue
            stage = number(read(VALUES), f"te_pa_retrench_{h}")
            with self.subTest(holding=h):
                self.assertGreater(stage, 0)
                self.assertLess(stage, press)
                self.assertLess(step.index(f"te_pa_retrench_{h}"), step.index("te_pa_retrench_press"))
        # the Offshore Subsidiary, Survival's holding, is founded, kept and strengthened while the firm retrenches
        self.assertNotIn("te_pa_v_off", step)
        self.assertNotIn("te_pa_retrenching", block(read(TRIGGERS), "te_pa_can_found_off_but_money"))
        buy = block(read(STRENGTH), "te_pa_strength_buy_quarter")
        retrenching = buy[buy.index("te_pa_retrenching = yes"):buy.index("te_pa_strength_trend = { H = cartel }")]
        self.assertIn("te_pa_st_reserve value = te_pa_st_reserve_value", retrenching)
        self.assertEqual(retrenching.count("te_pa_strength_buy = {"), 1)
        self.assertIn("te_pa_strength_buy = { H = off N = te_pa_buy_points_quarter }", retrenching)
        # the row's line for a late stage, shown between 1 and 2
        custom = block(read(CUSTOM_LOC), "te_pa_row_retrench")
        self.assertLess(custom.index("te_pa_retrench_line_late"), custom.index("te_pa_retrench_line_2"))


class LedgerTest(unittest.TestCase):
    def test_every_verb_has_a_line(self):
        effects, relief, custom = read(EFFECTS), read(RELIEF), read(CUSTOM_LOC)
        verbs = {int(v) for v in re.findall(r"VERB = (\d+)", effects + block(relief, "te_pa_retrench_step"))
                 if 280 <= int(v) <= 296}
        verbs |= {int(v) for v in re.findall(r"END = (\d+)", effects)}
        # 294, the Offshore Subsidiary's retrenchment, is only in old saves' ledgers since 2027-01-01
        self.assertEqual(verbs, set(range(280, 297)) - {294})
        verbs.add(294)
        for v in verbs:
            self.assertIn(f"trigger = {{ var:te_pa_l_verb ?= {v} }}", custom)


class LaunchProviderTest(unittest.TestCase):
    def test_its_modifier_has_one_refresh_site_and_comes_off(self):
        uses = []
        for path in (ROOT / "common").rglob("*.txt"):
            text = path.read_text(encoding="utf-8-sig")
            uses += [path.name for _ in re.finditer(r"add_modifier = \{ name = te_pa_lch_home\b", text)]
        self.assertEqual(uses, ["te_pa_late_effects.txt"])
        end = block(read(EFFECTS), "te_pa_late_country_end")
        self.assertLess(end.index("remove_modifier_if_exists_effect = { MODIFIER = te_pa_lch_home }"),
                        end.index("add_modifier = { name = te_pa_lch_home"))
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_lch_home }",
                      block(read(EFFECTS), "te_pa_late_teardown"))
        mod = block(read("common/static_modifiers/te_pa_modifiers.txt"), "te_pa_lch_home")
        self.assertIn("goods_output_launch_capacity_mult = 1", mod)

    def test_the_program_mark_drives_its_ceiling_and_funds(self):
        triggers = read(TRIGGERS)
        self.assertIn("var:te_pa_sp_on ?= 1", block(triggers, "te_pa_lch_has_program"))
        start = block(read(EFFECTS), "te_pa_late_country_start")
        self.assertIn("sr_has_space_program = yes", start)
        self.assertIn("name = te_pa_sp_on", start)
        values = read(VALUES)
        self.assertIn("te_pa_lch_has_program = yes", block(values, "te_pa_lch_funds_factor"))
        self.assertIn("te_pa_lch_has_program = no", block(values, "te_pa_ct_lch_noprog_value"))
        self.assertIn("multiply = te_pa_lch_funds_factor", block(read(CORE_VALUES), "te_pa_funds_year_firm"))
        self.assertIn("te_pa_lch_has_program = yes", block(triggers, "te_pa_late_open_lch"))
        self.assertIn("has_technology_researched = space_exploration", block(triggers, "te_pa_late_open_lch"))


class SecurityContractorTest(unittest.TestCase):
    def test_it_cuts_its_concessions_trouble_last(self):
        trouble = block(read("common/script_values/te_pa_abroad_values.txt"), "te_pa_cn_trouble_value")
        self.assertIn("scope:te_pa_cn_firm ?= { te_pa_v_sec > 0 }", trouble)
        self.assertIn("value = scope:te_pa_cn_firm.var:te_pa_sec", trouble)
        # after every term that adds Trouble, so the organizations' boycott and sabotage are cut by the same share
        self.assertGreater(trouble.index("te_pa_v_sec > 0"), trouble.index("te_pa_cn_t_org_sabotage"))
        self.assertLess(trouble.index("te_pa_v_sec > 0"), trouble.index("min = 0"))
        self.assertEqual(number(read(VALUES), "te_pa_sec_trouble_most"), 0.5)

    def test_it_is_open_to_concession_holders_and_arms_makers(self):
        triggers = read(TRIGGERS)
        self.assertIn("has_technology_researched = rapid_deployment_forces", block(triggers, "te_pa_late_open_sec"))
        sector = block(triggers, "te_pa_sec_sector")
        self.assertIn("te_pa_v_cn_n > 0", sector)
        self.assertIn("te_pa_gen_is_military = yes", sector)
        act = block(read(EFFECTS), "te_pa_late_act")
        self.assertIn("var:te_pa_goal ?= 3", act)
        self.assertIn("te_pa_late_found = { H = sec VERB = 283 }", act)


class LobbyingOfficeTest(unittest.TestCase):
    def test_its_lift_is_on_money_for_a_law_alone(self):
        politics = read("common/script_values/te_pa_politics_values.txt")
        for name in ("te_pa_cm_open_units_value", "te_pa_cm_secret_units_value"):
            self.assertIn("multiply = te_pa_lob_cm_factor", block(politics, name))
        self.assertIn("var:te_pa_cm_on_law ?= 1", block(read(VALUES), "te_pa_lob_cm_factor"))
        effects = read("common/scripted_effects/te_pa_politics_effects.txt")
        for name in ("te_pa_do_campaign", "te_pa_do_back_side"):
            body = block(effects, name)
            with self.subTest(verb=name):
                set_at = body.index("set_variable = { name = te_pa_cm_on_law value = 1 }")
                self.assertLess(set_at, body.index("te_pa_campaign_spend = {"))
                self.assertGreater(body.index("remove_variable = te_pa_cm_on_law"), body.rindex("te_pa_campaign_spend = {"))
        # set nowhere else, so the government backing and the organizations' spends are untouched
        sets = sum(read(f"common/scripted_effects/{p.name}").count("name = te_pa_cm_on_law value = 1")
                   for p in (ROOT / "common/scripted_effects").glob("te_pa_*.txt"))
        self.assertEqual(sets, 2)
        self.assertEqual(number(read(VALUES), "te_pa_lob_cm_extra"), 1)

    def test_its_ceiling_reads_the_electoral_finance_law(self):
        law = block(read(VALUES), "te_pa_ct_lob_law_value")
        for t in ("te_pa_ef_none", "te_pa_ef_open", "te_pa_ef_limits", "te_pa_ef_public"):
            self.assertIn(f"{t} = yes", law)
        self.assertIn("has_technology_researched = mass_media", block(read(TRIGGERS), "te_pa_late_open_lob"))


class DataPlatformTest(unittest.TestCase):
    def test_it_adds_to_market_power_before_the_cap(self):
        power = block(read(CORE_VALUES), "te_pa_power_value")
        self.assertLess(power.index("add = te_pa_dat_power_add"), power.index("max = 1"))
        self.assertGreater(power.index("add = te_pa_dat_power_add"), power.index("multiply = te_pa_v_reach"))
        self.assertEqual(number(read(VALUES), "te_pa_dat_power_most"), 0.15)

    def test_its_intelligence_is_one_modifier_from_one_site_under_intrusive_surveillance(self):
        end = block(read(EFFECTS), "te_pa_late_country_end")
        dat = end[end.index("te_pa_dat_best"):]
        self.assertIn("has_law = law_type:law_intrusive_surveillance", dat)
        self.assertLess(dat.index("remove_modifier_if_exists_effect = { MODIFIER = te_pa_dat_home }"),
                        dat.index("add_modifier = { name = te_pa_dat_home"))
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_dat_home }",
                      block(read(EFFECTS), "te_pa_late_teardown"))
        uses = sum(read(f"common/scripted_effects/{p.name}").count("add_modifier = { name = te_pa_dat_home")
                   for p in (ROOT / "common/scripted_effects").glob("*.txt"))
        self.assertEqual(uses, 1)
        mod = block(read("common/static_modifiers/te_pa_modifiers.txt"), "te_pa_dat_home")
        self.assertIn("country_intelligence_capacity_mult = 1", mod)



class OffshoreSubsidiaryTest(unittest.TestCase):
    def test_it_is_secret_until_exposed(self):
        trust = read("common/scripted_triggers/te_pa_trust_triggers.txt")
        self.assertIn("te_pa_st_hidden_off = { NOT = { var:te_pa_off_known ?= 1 } }", trust)
        effects = read(EFFECTS)
        found = block(effects, "te_pa_off_found")
        self.assertIn("USE = secret", found)
        self.assertIn("set_variable = { name = te_pa_off_known value = 0 }", found)
        self.assertIn("te_pa_off_ledger = { VERB = 292 }", found)
        ledger = block(effects, "te_pa_off_ledger")
        self.assertIn("KNOWN = 0", ledger)
        # the row reads nothing of it while it is secret
        row = block(effects, "te_pa_off_row")
        hidden = row[row.index("else = {"):]
        for f in ("te_pa_r_off", "te_pa_r_off_ceil", "te_pa_r_off_price", "te_pa_r_off_upk", "te_pa_r_off_q"):
            self.assertIn(f"set_variable = {{ name = {f} value = 0 }}", hidden)
        self.assertIn("te_pa_ct_terms_off = { DO = zero }", hidden)
        # exposure reveals its lines and costs the firm
        expose = block(effects, "te_pa_expose_off")
        self.assertIn("te_pa_ledger_reveal = { WHICH = off }", expose)
        self.assertIn("te_pa_exposure_costs = yes", expose)
        reveal = block(read(TRIGGERS), "te_pa_ledger_verb_of_off")
        self.assertEqual(sorted(re.findall(r"\?= (\d+)", reveal)), ["292", "293", "294"])
        self.assertIn("chance = te_pa_expose_off_value", block(read(CORE), "te_pa_turn"))

    def test_its_shelter_debits_the_home_treasury_under_a_cap(self):
        effects = read(EFFECTS)
        shelter = block(effects, "te_pa_off_shelter")
        self.assertIn("te_pa_income = { AMOUNT = var:te_pa_off_q SRC = ret }", shelter)
        self.assertIn("add_treasury = te_pa_off_treasury_hit", shelter)
        self.assertIn("te_pa_bs_note = { K = off AMOUNT = var:te_pa_off_q }", shelter)
        self.assertLess(shelter.index("var:te_pa_off_known ?= 1"), shelter.index("te_pa_bs_note"))
        values = read(VALUES)
        self.assertIn("max = te_pa_off_room_value", block(values, "te_pa_off_shelter_value"))
        self.assertEqual(number(values, "te_pa_off_shelter_most"), 0.25)
        self.assertEqual(number(values, "te_pa_off_gdp_most"), 0.005)
        self.assertIn("te_pa_off_shelter = yes", block(read(CORE), "te_pa_retain_quarter"))
        self.assertIn("set_variable = { name = te_pa_off_sum_q value = 0 }", block(read(CORE), "te_pa_quarter"))

    def test_the_government_can_order_it_closed_once_known(self):
        sgui = block(read("common/scripted_guis/te_pa_sguis.txt"), "te_pa_sa_close_off_sgui")
        self.assertIn("te_pa_sa_can_close_off_row = yes", sgui)
        self.assertIn("te_pa_sa_cost = { SIZE = full }", sgui)
        self.assertIn("var:te_pa_off_known ?= 1", block(read(TRIGGERS), "te_pa_sa_can_close_off_row"))
        close = block(read(EFFECTS), "te_pa_sa_close_off")
        self.assertIn("te_pa_off_end = { VERB = 296 }", close)
        self.assertIn("te_pa_fv_hostile = yes", close)


class FadeTest(unittest.TestCase):
    """Company towns and trading posts lose 10 ceiling a late technology held, up to 30."""

    def test_the_fade_value(self):
        values = read(VALUES)
        self.assertEqual(number(values, "te_pa_ceiling_fade_step"), 10)
        self.assertEqual(number(values, "te_pa_ceiling_fade_most"), 30)
        techs = re.findall(r"has_technology_researched = (\w+)", block(values, "te_pa_late_tech_count"))
        self.assertEqual(
            sorted(techs),
            sorted(["mass_media", "computer_networks", "globalization", "rapid_deployment_forces", "space_exploration"]),
        )
        fade = block(values, "te_pa_ceiling_fade_value")
        self.assertIn("max = te_pa_ceiling_fade_most", fade)
        self.assertLess(fade.index("max ="), fade.index("multiply = -1"))

    def test_the_town_and_the_trading_post_carry_the_term(self):
        town = read("common/script_values/te_pa_workforce_values.txt")
        self.assertIn("add = te_pa_ct_town_fade_value", block(town, "te_pa_ct_town_raw"))
        abroad = read("common/script_values/te_pa_abroad_values.txt")
        self.assertIn("add = te_pa_ct_cn_fade_value", block(abroad, "te_pa_ct_cn_raw"))
        # a trading post only, not a concession
        self.assertIn("var:te_pa_cn_w_kind ?= 2", block(abroad, "te_pa_ct_cn_fade_value"))
        strength = read(STRENGTH)
        self.assertIn("H = town T = fade", block(strength, "te_pa_ct_terms_town"))
        self.assertIn("T = fade", block(strength, "te_pa_ct_cn_terms"))


if __name__ == "__main__":
    unittest.main()
