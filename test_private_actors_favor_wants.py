"""Private Actors, Favor's three more routes and What Our Firms Want (P2 of the 2026-12-03 play-test notes, "Favor is
hard to earn"; docs/systems/mod_systems/private_actors.md § Favor; te_pa_favor_effects.txt § P2).

What is pinned here:

- the three routes, each at the legal basis's 12 and each paid only for what the firm wants at that moment: an export
  market (a country's trade privileges or treaty port while its market imports the firm's output, or its promise of no
  tariffs on that good), a technology it named while it seeks A Technical Lead, researched, and a legal basis that
  licenses investment where it holds a concession on a weaker one; each both ways (what pays and what does not);
- the memory that keeps each from being farmed: a country once a firm for good and a span for the market, a
  technology researched once for the technology, a host once for good for the rights; nothing cleared but with the
  firm, and no reward for signing, cancelling and signing again;
- the generated readers, each good and technology by the number the rest of the system gives it;
- the block: on our own tab, collapsed, a firm while it wants something, a line a want read live, a slot at the
  firm's right for a request; the Favors card's lines; the words of each;
- shared mechanics: no is_ai anywhere in the routes, so an AI government earns by them as a player does.

Run: .venv/bin/python -m pytest test_private_actors_favor_wants.py -q
"""

import re
import unittest
from pathlib import Path

from gui_test_helpers import pa_gui
from test_private_actors_favor import FX, TR, VA, block, blocks, code, flat, loc, numbers, read

ROOT = Path(__file__).resolve().parent
ABROAD_FX = "common/scripted_effects/te_pa_abroad_effects.txt"
CORE_FX = "common/scripted_effects/te_pa_core_effects.txt"
ON_ACTIONS = "common/on_actions/te_pa_on_actions.txt"
GEN_TR = "common/scripted_triggers/te_pa_gen_triggers.txt"
GEN_CUSTOM = "common/customizable_localization/te_pa_gen_custom_loc.txt"
CUSTOM = "common/customizable_localization/te_pa_custom_loc.txt"
CONFIG = "scripts/generators/private_actors_config.py"
WANTS = ("law", "ask", "held", "mk", "tech")


def p2(rel: str) -> str:
    """The P2 section of a Favor file, from its banner on (each file appends it at its end)."""
    text = read(rel)
    return code(text[text.index("=\n# P2 of the 2026-12-03 play-test notes"):])


def gui_type(name: str) -> str:
    text = pa_gui(ROOT)
    m = re.search(rf"^\ttype {name} = \w+ \{{", text, re.M)
    assert m, f"no type {name}"
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return code(text[m.start():i + 1])
        i += 1


def custom_index(key: str) -> dict:
    """A generated name's table: the number a variable holds -> the loc key it names (te_pa_gen_custom_loc.txt)."""
    body = block(GEN_CUSTOM, key)
    return {int(n): k for n, k in re.findall(r"\?= (\d+) \}\s*localization_key = (\w+)", body)}


class RouteSizeTest(unittest.TestCase):
    """Each route at the legal basis's 12, a named first guess; the scale untouched."""

    def test_the_bases(self):
        n = numbers()
        for name in ("te_pa_favor_market", "te_pa_favor_tech", "te_pa_favor_rights"):
            with self.subTest(name=name):
                self.assertEqual(n[name], n["te_pa_favor_basis"])
                self.assertEqual(n[name], 12)
        self.assertEqual(n["te_pa_fv_market_years"], 5)
        self.assertEqual(n["te_pa_fv_tech_years"], 3)
        # the switch that named a technology whatever the firm sought is gone (the review: its hover said otherwise)
        self.assertNotIn("te_pa_fv_tech_any_goal", n)
        self.assertEqual(n["te_pa_favor_max"], 100)

    def test_each_route_pays_its_base_through_the_one_writer_as_earned(self):
        for effect, base in (("te_pa_fv_mk_meet", "te_pa_favor_market"), ("te_pa_fv_tech_settle", "te_pa_favor_tech"),
                             ("te_pa_fv_wants_turn", "te_pa_favor_tech"), ("te_pa_fv_rights_read", "te_pa_favor_rights")):
            with self.subTest(effect=effect):
                self.assertIn(f"te_pa_favor_set = {{ BY = {base} WHY = earned }}", flat(block(FX, effect)))


class MarketTest(unittest.TestCase):
    """An export market opened for the firm's output (ledger 460)."""

    def test_what_counts_as_a_market_opened_to_us(self):
        article = flat(block(TR, "te_pa_fv_mk_article"))
        self.assertIn("target_country = scope:te_pa_home", article)
        self.assertIn("NOT = { source_country = scope:te_pa_home }", article)
        # the first either Trade Privileges or a fellow member's version of them
        for kind in ("te_md_is_trade_privilege = yes", "has_type = treaty_port"):
            self.assertIn(kind, article)
        # a promise of no tariffs counts only on the firm's own output
        self.assertIn("AND = { has_type = no_tariffs te_pa_gen_fv_mk_good = yes }", article)
        self.assertNotIn("customs_union", article)

    def test_an_articles_type_is_read_before_its_countries(self):
        """A mutual article (an alliance, a defensive pact) has no source or target country, so every article walk
        in Favor reads has_type first, as vanilla's and the rest of the mod's do (the review of P2)."""
        found = 0
        for rel in (FX, TR):
            text = code(read(rel))
            for m in re.finditer(r"(?:any|every)_scope_article = \{", text):
                depth, i = 0, m.end() - 1
                while True:
                    depth += {"{": 1, "}": -1}.get(text[i], 0)
                    if depth == 0:
                        break
                    i += 1
                body = text[m.end():i]
                body = body.replace("te_pa_fv_mk_article = yes", block(TR, "te_pa_fv_mk_article"))
                found += 1
                with self.subTest(file=rel, at=m.start()):
                    first_country = min(body.index(c) for c in ("source_country", "target_country") if c in body)
                    self.assertLess(body.index("has_type"), first_country)
        self.assertGreaterEqual(found, 4)
        article = block(TR, "te_pa_fv_mk_article")
        self.assertLess(article.index("has_type"), article.index("target_country"))

    def test_it_pays_only_what_the_firm_wants_now(self):
        wants = flat(block(TR, "te_pa_fv_mk_wants"))
        self.assertIn("var:te_pa_g_out_exported ?= 1", wants)
        self.assertIn("NOT = { var:te_pa_g_out_local ?= 1 }", wants)
        meet = flat(block(FX, "te_pa_fv_mk_meet"))
        pay = meet[meet.index("always = $PAY$"):]
        for test in ("te_pa_fv_mk_wants = yes", "te_pa_fv_mk_free = yes", "te_pa_gen_fv_mk_buys = yes",
                     "scope:te_pa_fv_mk_art = { has_type = no_tariffs }"):
            self.assertIn(test, pay[:pay.index("te_pa_favor_set")])

    def test_a_country_once_for_good_and_a_span(self):
        meet = flat(block(FX, "te_pa_fv_mk_meet"))
        # a country met never pays again: a treaty signed, cancelled and signed again pays nothing more
        self.assertIn("NOT = { is_target_in_variable_list = { name = te_pa_fv_mk_seen target = scope:te_pa_fv_mk_p } }",
                      meet)
        add = "add_to_variable_list = { name = te_pa_fv_mk_seen target = scope:te_pa_fv_mk_p }"
        self.assertEqual(meet.count(add), 2)
        # met where it pays, before the pay ...
        paid = meet[meet.index("always = $PAY$"):meet.index("else_if")]
        self.assertLess(paid.index(add), paid.index("te_pa_favor_set"))
        # ... and unpaid only at the first look or where the firm does not export the good
        unpaid = meet[meet.index("else_if"):]
        self.assertIn("OR = { NOT = { always = $PAY$ } te_pa_fv_mk_wants = no }", unpaid)
        self.assertIn(add, unpaid)
        # a country held back by the span or by its market not buying now is not met: it pays when the block lifts
        self.assertNotIn("else = {", unpaid)
        self.assertIn("set_variable = { name = te_pa_fv_mk_month value = te_history_month_index }", meet)
        free = flat(block(TR, "te_pa_fv_mk_free"))
        self.assertIn("var:te_pa_fv_mk_month <= te_pa_fv_market_cut", free)
        cut = flat(block(VA, "te_pa_fv_market_cut"))
        self.assertIn("subtract = { value = te_pa_fv_market_years multiply = 12 }", cut)
        # the list goes only with the firm
        fx = code(read(FX))
        self.assertEqual(fx.count("clear_variable_list = te_pa_fv_mk_seen"), 1)
        self.assertIn("clear_variable_list = te_pa_fv_mk_seen", block(FX, "te_pa_favor_clear"))

    def test_a_treaty_that_stood_before_the_firm_never_pays(self):
        monthly = flat(block(FX, "te_pa_fv_mk_monthly"))
        seeded = monthly[monthly.index("limit = { has_variable = te_pa_fv_mk_seeded }"):]
        self.assertLess(seeded.index("te_pa_fv_mk_walk = { PAY = yes }"), seeded.index("te_pa_fv_mk_walk = { PAY = no }"))
        self.assertLess(seeded.index("te_pa_fv_mk_walk = { PAY = no }"),
                        seeded.index("set_variable = { name = te_pa_fv_mk_seeded value = 1 }"))
        # with no such treaty, every firm's first look is made at nothing
        other = monthly[monthly.rindex("else = {"):]
        self.assertIn("set_variable = { name = te_pa_fv_mk_seeded value = 1 }", other)

    def test_one_line_a_month_from_the_largest_earner(self):
        monthly = flat(block(FX, "te_pa_fv_mk_monthly"))
        self.assertEqual(monthly.count("te_pa_ledger_add = { VERB = 460 KNOWN = 1 }"), 1)
        self.assertIn("order_by = te_pa_v_power", monthly)
        self.assertIn("save_scope_value_as = { name = te_pa_l_size value = var:te_pa_fv_mk_n }", monthly)
        self.assertIn("name = te_pa_l_host value = scope:te_pa_fv_mk_top.var:te_pa_fv_mk_paid_p", monthly)
        self.assertIn("name = te_pa_l_good value = scope:te_pa_fv_mk_top.var:te_pa_g_out_good", monthly)
        self.assertIn("te_pa_fv_mk_monthly = yes", flat(block(CORE_FX, "te_pa_monthly")))

    def test_the_market_is_the_granting_countrys(self):
        walk = flat(block(FX, "te_pa_fv_mk_walk"))
        self.assertIn("limit = { te_pa_fv_mk_article = yes }", walk)
        # the partner is the article's source (it grants us), never its target (us)
        self.assertIn("source_country = { save_scope_as = te_pa_fv_mk_p }", walk)
        self.assertNotIn("target_country", walk)

    def test_the_generated_readers_name_each_good_by_its_number(self):
        goods = custom_index("te_pa_ledger_good")
        buys = block(GEN_TR, "te_pa_gen_fv_mk_buys")
        rows = re.findall(r"var:te_pa_g_out_good \?= (\d+) scope:te_pa_fv_mk_p = \{ market \?= \{ mg:(\w+) \?= "
                          r"\{ market_goods_imports > 0 \} \} \}", buys)
        self.assertGreater(len(rows), 20)
        for n, good in rows:
            self.assertEqual(goods[int(n)], good)
        same = block(GEN_TR, "te_pa_gen_fv_mk_good")
        named = re.findall(r"scope:te_pa_fv_mk_firm = \{ var:te_pa_g_out_good \?= (\d+) \} input_goods = g:(\w+)", same)
        self.assertEqual(named, rows)
        count = block("common/script_values/te_pa_gen_values.txt", "te_pa_gen_fv_mk_goods_n")
        tried = re.findall(r"if = \{ limit = \{ input_goods = g:(\w+) \} add = 1 \}", count)
        self.assertGreaterEqual(len(tried), len(rows))
        self.assertTrue({g for _, g in rows} <= set(tried))

    def test_the_self_check_reads_the_goods_of_a_promise(self):
        check = flat(block(FX, "te_pa_fv_mk_selfcheck"))
        # OK only where each promise reads exactly one good, so an input_goods that read true for every good fails
        self.assertIn("limit = { te_pa_gen_fv_mk_goods_n = 1 }", check)
        ok = check[:check.index("TE_SELF_CHECK OK favor_market_goods")]
        self.assertIn("global_var:te_pa_sc_fvmk_one >= global_var:te_pa_sc_fvmk_n", ok)
        self.assertIn("global_var:te_pa_sc_fvmk_n > 0", ok)
        for counted in ("none", "many"):
            self.assertIn(f"change_global_variable = {{ name = te_pa_sc_fvmk_{counted} add = 1 }}", check)
            self.assertIn(f"{counted}=[GetGlobalVariable('te_pa_sc_fvmk_{counted}')", check)
        self.assertIn("TE_SELF_CHECK OK favor_market_goods", check)
        self.assertIn("TE_SELF_CHECK BROKEN favor_market_goods", check)
        self.assertIn("set_global_variable = { name = te_pa_sc_fvmk_done value = 1 }", check)
        self.assertIn("te_pa_fv_mk_selfcheck = yes", block(FX, "te_pa_fv_mk_monthly"))
        playtest = read("docs/testing/private-actors-playtest.md")
        self.assertIn("| `favor_market_goods`", playtest)


class TechTest(unittest.TestCase):
    """A technology the firm wanted, researched (ledger 461)."""

    def test_named_only_while_it_seeks_a_technical_lead(self):
        turn = flat(block(FX, "te_pa_fv_wants_turn"))
        tech = turn[turn.index("te_pa_drop = { VAR = te_pa_fv_tw }"):]
        self.assertIn("limit = { var:te_pa_goal ?= 7 te_pa_fv_tw_free = yes te_pa_fv_tw_pick > 0 }", tech)
        self.assertIn("set_variable = { name = te_pa_fv_tw value = te_pa_fv_tw_pick }", tech)
        # never what its home is researching now (the review: research done anyway must not pay at every turn)
        self.assertNotIn("te_pa_g_tech_cur", tech)
        pick = flat(block(VA, "te_pa_fv_tw_pick"))
        for c in ("te_pa_v_tech_c1", "te_pa_fv_v_tc2", "te_pa_fv_v_tc3"):
            self.assertIn(f"limit = {{ {c} > 0 {c} != te_pa_v_tech_cur }} value = {c}", pick)
        self.assertLess(pick.index("te_pa_v_tech_c1 > 0"), pick.index("te_pa_fv_v_tc2 > 0"))
        self.assertIn("te_pa_fv_wants_turn = yes", flat(block(FX, "te_pa_fv_turn")))
        # a firm's technologies are its building types' production methods' (te_pa_gen_tech_check's candidates)
        self.assertIn("te_pa_gen_tech_check", read("common/scripted_effects/te_pa_gen_effects.txt"))

    def test_paid_once_when_researched_and_never_unasked(self):
        settle = flat(block(FX, "te_pa_fv_tech_settle"))
        limit = settle[settle.index("every_company = {"):settle.index("te_pa_favor_set")]
        for test in ("has_variable = te_pa_init", "has_variable = te_pa_fv_tw", "te_pa_gen_fv_tech_held = yes"):
            self.assertIn(test, limit)
        self.assertLess(settle.index("te_pa_favor_set"), settle.index("remove_variable = te_pa_fv_tw"))
        # each payment starts the span in which it names none
        for effect in ("te_pa_fv_tech_settle", "te_pa_fv_wants_turn"):
            self.assertIn("set_variable = { name = te_pa_fv_tw_month value = te_history_month_index }",
                          flat(block(FX, effect)))
        self.assertIn("var:te_pa_fv_tw_month <= te_pa_fv_tech_cut", flat(block(TR, "te_pa_fv_tw_free")))
        self.assertIn("subtract = { value = te_pa_fv_tech_years multiply = 12 }", flat(block(VA, "te_pa_fv_tech_cut")))
        self.assertEqual(settle.count("te_pa_ledger_add = { VERB = 461 KNOWN = 1 }"), 1)
        self.assertIn("order_by = te_pa_v_power", settle)

    def test_the_on_action_and_its_fallbacks(self):
        on = code(read(ON_ACTIONS))
        self.assertRegex(on, r"on_acquired_technology = \{\s*on_actions = \{\s*te_pa_fv_tech_on_action\s*\}\s*\}")
        hook = flat(block(ON_ACTIONS, "te_pa_fv_tech_on_action"))
        self.assertEqual(hook, "trigger = { te_pa_on = yes } effect = { te_pa_fv_tech_settle = yes }")
        self.assertIn("te_pa_fv_tech_settle = yes", flat(block(CORE_FX, "te_pa_monthly")))
        # the turn pays one researched already before it names the next
        turn = flat(block(FX, "te_pa_fv_wants_turn"))
        self.assertLess(turn.index("te_pa_gen_fv_tech_held = yes"), turn.index("te_pa_drop = { VAR = te_pa_fv_tw }"))

    def test_the_generated_reader_names_each_technology_by_its_number(self):
        techs = custom_index("te_pa_ledger_tech")
        held = block(GEN_TR, "te_pa_gen_fv_tech_held")
        rows = re.findall(r"var:te_pa_fv_tw \?= (\d+) owner = \{ has_technology_researched = (\w+) \}", held)
        self.assertGreater(len(rows), 20)
        for n, tech in rows:
            self.assertEqual(techs[int(n)], tech)


class RightsTest(unittest.TestCase):
    """A legal basis that licenses investment where the firm holds a concession on a weaker one (ledger 462)."""

    def test_the_hook_reads_the_basis_before_it_is_saved(self):
        read_ = flat(block(ABROAD_FX, "te_pa_cn_slot_quarter"))
        self.assertEqual(read_.count("te_pa_fv_rights_read = { N = $N$ }"), 1)
        # after the new basis is written (te_pa_cn_basis_now), before it replaces the old (te_pa_cn_w_basis)
        self.assertLess(read_.index("te_pa_cn_basis_write = yes"), read_.index("te_pa_fv_rights_read"))
        self.assertLess(read_.index("te_pa_fv_rights_read"),
                        read_.index("set_variable = { name = te_pa_cn_w_basis value = var:te_pa_cn_basis_now }"))

    def test_it_pays_a_weaker_basis_become_a_licensing_one(self):
        rights = flat(block(FX, "te_pa_fv_rights_read"))
        pay = rights[:rights.index("te_pa_favor_set")]
        for test in ("NOT = { te_pa_cn_is_quiet = { N = $N$ } }",
                     "te_pa_fv_rt_open = { HOST = te_pa_cn_host STATE = te_pa_fv_rt_state }",
                     "has_variable = te_pa_cn_w_basis", "NOT = { var:te_pa_cn_w_basis ?= 1 }",
                     "NOT = { var:te_pa_cn_w_basis ?= 2 }", "NOT = { var:te_pa_cn_w_basis ?= 3 }",
                     "var:te_pa_cn_basis_now >= 1", "var:te_pa_cn_basis_now <= 3"):
            self.assertIn(test, pay)
        self.assertIn("add_to_variable_list = { name = te_pa_fv_hosts target = scope:te_pa_cn_host }", rights)
        # one line a month for all of them, not a line a concession (the review: a host joining our bloc could push
        # the rest out of the ledger's twenty)
        self.assertNotIn("te_pa_ledger_add", rights)
        self.assertIn("set_variable = { name = te_pa_fv_rt_paid value = scope:te_pa_fv_rt_state }", rights)
        # set before it is changed: a change_variable on an unset variable does nothing, and no line would come
        count = rights[rights.index("scope:te_pa_home = {"):]
        self.assertLess(count.index("set_variable = { name = te_pa_fv_rt_n value = 0 }"),
                        count.index("change_variable = { name = te_pa_fv_rt_n add = 1 }"))
        line = flat(block(FX, "te_pa_fv_rights_line"))
        self.assertEqual(line.count("te_pa_ledger_add = { VERB = 462 KNOWN = 1 }"), 1)
        self.assertIn("order_by = te_pa_v_power", line)
        self.assertIn("save_scope_value_as = { name = te_pa_l_size value = var:te_pa_fv_rt_n }", line)
        self.assertIn("te_pa_drop = { VAR = te_pa_fv_rt_n }", line)
        self.assertIn("te_pa_fv_rights_line = yes", flat(block(CORE_FX, "te_pa_monthly")))
        # no line where the earners have gone, so another line's actor is never reused
        guard = line[line.index("exists = scope:te_pa_fv_rt_top"):line.index("te_pa_ledger_add")]
        self.assertIn("save_scope_as = te_pa_l_actor", guard)

    def test_a_host_once_never_the_ask_never_a_pledge(self):
        open_ = flat(block(TR, "te_pa_fv_rt_open"))
        # the legal basis's own list (te_pa_fv_basis_check, te_pa_fv_rights_kept), so one host pays 12 once whichever
        # route reads it first, and a petition kept later pays only the rest of its 24 (te_pa_fv_pts_basis_due)
        self.assertIn("NOT = { is_target_in_variable_list = { name = te_pa_fv_hosts target = scope:$HOST$ } }", open_)
        self.assertIn("add_to_variable_list = { name = te_pa_fv_hosts target = scope:te_pa_fv_ask_host }",
                      flat(block(FX, "te_pa_fv_basis_check")))
        self.assertIn("is_target_in_variable_list = { name = te_pa_fv_hosts target = scope:te_pa_rp_host_now }",
                      flat(block(VA, "te_pa_fv_pts_basis_due")))
        # a pledge of rights pays for itself (te_pa_fv_rights_kept), the ask is the legal basis's route
        self.assertIn("var:te_pa_rp_host = scope:$HOST$", open_)
        self.assertIn("var:te_pa_cn_ask = scope:$STATE$", open_)
        self.assertIn("NOT = { is_country_type = decentralized }", open_)
        self.assertNotIn("te_pa_fv_rt_hosts", code(read(FX)) + code(read(TR)))


class SharedMechanicsTest(unittest.TestCase):
    """The AI earns by the same routes: no rule reads who governs."""

    def test_no_is_ai_in_the_routes(self):
        for rel in (FX, TR, VA):
            with self.subTest(file=rel):
                self.assertNotIn("is_ai", p2(rel))
        self.assertNotIn("is_ai", flat(block(ON_ACTIONS, "te_pa_fv_tech_on_action")))

    def test_the_records_go_with_the_firm_and_the_span_waits_out_the_rule(self):
        self.assertIn("te_pa_drop = { VAR = te_pa_fv_wl_law }", flat(block(FX, "te_pa_favor_clear")))
        clear = flat(block(FX, "te_pa_favor_clear"))
        for var in ("te_pa_fv_wl_law", "te_pa_fv_wl_pts", "te_pa_fv_wl_g", "te_pa_fv_tw", "te_pa_fv_tw_month",
                    "te_pa_fv_mk_seeded", "te_pa_fv_mk_month", "te_pa_fv_rw_state", "te_pa_fv_rw_host",
                    "te_pa_fv_rt_paid", "te_pa_fv_rt_paid_h"):
            self.assertIn(f"VAR = {var} ", clear + " ")
        for var in ("te_pa_fv_mk_month", "te_pa_fv_tw_month"):
            self.assertIn(f"te_pa_month_shift = {{ VAR = {var} }}", flat(block(FX, "te_pa_favor_resume")))

    def test_each_marker_a_want_reads_is_written(self):
        written = set(re.findall(r"set_variable = \{ name = (te_pa_fv_\w+)", code(read(FX))))
        for name in ("te_pa_fw_law_open", "te_pa_fw_held_open", "te_pa_fw_mk_open", "te_pa_fw_tech_open"):
            with self.subTest(trigger=name):
                for var in re.findall(r"has_variable = (te_pa_fv_\w+)", block(TR, name)):
                    self.assertIn(var, written)

    def test_the_wants_read_live_and_cheaply(self):
        # each want's trigger holds the tests the route pays by, so the line goes when the route would not pay
        self.assertIn("te_pa_fv_mk_free = yes", flat(block(TR, "te_pa_fw_mk_open")))
        self.assertIn("te_pa_fv_mk_wants = yes", flat(block(TR, "te_pa_fw_mk_open")))
        self.assertIn("te_pa_fv_rt_open = { HOST = te_pa_fw_rw_host STATE = te_pa_fw_rw_state }",
                      flat(block(TR, "te_pa_fw_held_open")))
        # no read of every technology a frame: research removes the want (te_pa_fv_tech_settle)
        self.assertEqual(flat(block(TR, "te_pa_fw_tech_open")), "has_variable = te_pa_fv_tw")

    def test_a_law_passed_is_no_longer_wanted(self):
        self.assertIn("te_pa_fv_wants_law_passed = yes", flat(block(FX, "te_pa_fv_law_settled")))
        passed = flat(block(FX, "te_pa_fv_wants_law_passed"))
        self.assertIn("remove_variable = te_pa_fv_wl_law", passed)
        turn = flat(block(FX, "te_pa_fv_wants_turn"))
        self.assertIn("te_pa_gen_fv_lg_recent = no", turn)
        self.assertIn("remove_variable = te_pa_fv_g", turn)
        self.assertIn("set_variable = { name = te_pa_fv_wl_g value = var:te_pa_fv_g }", turn)
        # a law of its group paid it (the group's ten years begin), so the law it named would pay nothing: the line goes
        settled = flat(block(FX, "te_pa_fv_law_settled"))
        paid = settled[settled.index("te_pa_gen_fv_lg_stamp = yes"):]
        self.assertIn("var:te_pa_fv_wl_g >= var:te_pa_fv_g var:te_pa_fv_wl_g <= var:te_pa_fv_g", paid)
        self.assertLess(paid.index("te_pa_drop = { VAR = te_pa_fv_wl_law }"), paid.index("add_to_temporary_list"))


class BlockTest(unittest.TestCase):
    """What Our Firms Want: the tab's block and the Favors card's lines."""

    @classmethod
    def setUpClass(cls):
        cls.loc = loc()

    def test_the_panel(self):
        panel = gui_type("te_pa_wants_panel")
        self.assertIn("using = te_own_country_only", panel)
        self.assertIn("GetVariableSystem.Toggle('te_pa_fw_open')", panel)
        self.assertIn("size = { 520 38 }", panel)
        inner = panel[panel.index("te_pa_panel = {"):]
        # the polish brief of 2026-12-12: What Our Actors Want, gated on the firms, organizations and blocs together
        self.assertIn("visible = \"[And( GetVariableSystem.Exists('te_pa_fw_open'), "
                      "GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue('te_pa_ov_aw_n'), '(CFixedPoint)0' ) )]\"",
                      inner[:300])
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_ma_rows')]\"", inner)
        self.assertIn("ScriptValue('te_pa_ov_row_aw_org'), '(CFixedPoint)0'", inner)
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_ca_rows')]\"", inner)
        self.assertIn("ScriptValue('te_pa_ov_row_aw_bloc'), '(CFixedPoint)0'", inner)
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_rows')]\"", inner)
        self.assertIn("ScriptValue('te_pa_fw_n'), '(CFixedPoint)0'", inner)
        # the header's count: the firms' stored once a month rather than walked every frame, with the organizations'
        # and the blocs' read from their rows (te_pa_ov_aw_n)
        self.assertIn("ScriptValue('te_pa_ov_aw_n')", self.loc["te_pa_fw_count"])
        self.assertEqual(self.loc["te_pa_fw_header"], "What Our Actors Want")
        self.assertNotIn("te_pa_fw_firms_n", pa_gui(ROOT))
        self.assertIn("set_variable = { name = te_pa_fw_firms value = te_pa_fw_firms_n }",
                      flat(block(CORE_FX, "te_pa_monthly")))
        # the whole section hides while no firm wants anything (the owner's brief of 2026-12-12: a section at 0
        # fragments the column), so it has no note that there is none
        header = panel[panel.index("section_header_button = {"):panel.index("te_pa_panel = {")]
        self.assertIn("visible = \"[GreaterThan_CFixedPoint( Country.MakeScope.ScriptValue('te_pa_ov_aw_n'), "
                      "'(CFixedPoint)0' )]\"", header)
        self.assertNotIn("te_pa_fw_none", panel)

    def test_each_actors_line_has_its_icon_and_arrow_alone(self):
        # the owner's final polish of 2026-12-13: no Ask button (it opened the works' state, not an ask), and each
        # actor's small icon beside its name, so the kinds tell apart in the one list
        line = gui_type("te_pa_fw_firm_line")
        self.assertIn("size = { 480 26 }", line)
        self.assertIn("maximumsize = { 352 26 }", line)
        self.assertIn('texture = "[Company.GetCompanyType.GetIcon]"', line)
        slot = line[line.index('block "fw_actions"'):]
        self.assertIn("te_pa_firm_link = {", slot)
        self.assertNotIn("te_pa_fw_ask_works", line)
        self.assertNotIn("OpenStatePanel", line)
        self.assertIn("raw_text = \"[Company.GetNameNoFormatting]\"", line)
        self.assertIn('block "aw_icon"', gui_type("te_pa_aw_name_line"))
        panel = gui_type("te_pa_wants_panel")
        self.assertIn('texture = "[PoliticalMovement.GetTexture]"', panel)
        self.assertEqual(panel.count('blockoverride "aw_icon"'), 2)

    def test_a_line_a_want_each_read_live(self):
        lines = gui_type("te_pa_fw_lines")
        self.assertEqual(lines.count("te_pa_line = {"), len(WANTS))
        values = {name: flat(body) for name, body in blocks(code(read(VA)))}
        for want in WANTS:
            with self.subTest(want=want):
                self.assertIn(f"ScriptValue('te_pa_fw_{want}_on'), '(CFixedPoint)0'", lines)
                self.assertIn(f'tooltip = "te_pa_fw_{want}_tt"', lines)
                self.assertIn(f'text = "te_pa_fw_{want}"', lines)
                self.assertEqual(values[f"te_pa_fw_{want}_on"],
                                 f"value = 0 var:te_pa_r_firm ?= {{ if = {{ limit = {{ te_pa_fw_{want}_open = yes }} "
                                 f"add = 1 }} }}")
                self.assertIn(f"te_pa_fw_{want}_open = yes", values["te_pa_fw_firm_n"])
                self.assertIn(f"te_pa_fw_{want}", self.loc)
                self.assertIn(f"te_pa_fw_{want}_tt", self.loc)
        self.assertEqual(values["te_pa_fw_n"], "value = 0 var:te_pa_r_firm ?= { add = te_pa_fw_firm_n }")

    def test_the_layouts_place_it_last_in_column_1(self):
        # the owner's final polish of 2026-12-13: after the Year in Brief and Standing Orders, so expanding a long
        # list never pushes them off the bottom of the screen
        for name in ("te_pa_tab_body", "te_pa_wide_sections"):
            body = gui_type(name)
            with self.subTest(layout=name):
                self.assertLess(body.index("te_pa_petition_panel = {}"), body.index("te_pa_wants_panel = {}"))
                self.assertLess(body.index("te_pa_brief_panel = {}"), body.index("te_pa_wants_panel = {}"))
                self.assertLess(body.index("te_pa_orders_panel = {}"), body.index("te_pa_wants_panel = {}"))

    def test_the_favors_card_shows_its_own_firms_wants(self):
        card = gui_type("te_pa_page_favors")
        part = card[card.index("te_pa_fw_card_head") - 600:card.index("te_pa_fw_lines = {}")]
        self.assertIn("using = te_own_country_only", part)
        self.assertIn("ScriptValue('te_pa_fw_n'), '(CFixedPoint)0'", part)
        # before the requests' buttons, where the Request of a later track can join them
        self.assertLess(card.index("te_pa_fw_lines = {}"), card.index("te_pa_fv_ease_sgui"))

    def test_the_names_are_the_rows_copies(self):
        self.assertIn("te_pa_copy_from = { FIRM = te_pa_sync_firm FROM = te_pa_fv_wl_law TO = te_pa_r_fw_law }", flat(block(CORE_FX, "te_pa_row_sync")))
        sync = flat(block(CORE_FX, "te_pa_row_sync"))
        for src, dst in (("te_pa_fv_wl_law", "te_pa_r_fw_law"), ("te_pa_fv_tw", "te_pa_r_fw_tech"),
                         ("te_pa_g_out_good", "te_pa_r_fw_good")):
            self.assertIn(f"FROM = {src} TO = {dst}", sync)
        for src, dst in (("te_pa_cn_ask", "te_pa_r_fw_ask"), ("te_pa_cn_ask_host", "te_pa_r_fw_ask_host"),
                         ("te_pa_fv_rw_state", "te_pa_r_fw_rw_state"), ("te_pa_fv_rw_host", "te_pa_r_fw_rw_host")):
            self.assertIn(f"te_pa_copy_scope = {{ FIRM = te_pa_sync_firm FROM = {src} TO = {dst} }}", sync)
        config = read(CONFIG)
        for key, kind, var in (("te_pa_fw_law_name", "law", "te_pa_r_fw_law"),
                               ("te_pa_fw_tech_name", "tech", "te_pa_r_fw_tech"),
                               ("te_pa_fw_good_name", "good", "te_pa_r_fw_good")):
            with self.subTest(name=key):
                self.assertIn(f'NameLoc("{key}", "{kind}", "{var}")', config)
                self.assertIn(f"{key} = {{", read(GEN_CUSTOM))
                self.assertTrue(any(f"GetCustom('{key}')" in text for text in self.loc.values()))

    def test_the_words(self):
        for want in WANTS:
            with self.subTest(want=want):
                label = self.loc[f"te_pa_fw_{want}"]
                self.assertRegex(label, r"^[A-Z][a-z]+( [A-Z][a-z]+)?: \[")
                tip = self.loc[f"te_pa_fw_{want}_tt"]
                self.assertTrue(tip.startswith(f"#b {label.split(':')[0]}#!\\n"))
                # each names the action and what it pays, never "half again" and no semicolon
                self.assertIn("If ", tip)
                self.assertIn("rises by #v", tip)
                self.assertNotIn(";", tip)
                rendered = re.sub(r"\[[^\]]*\]", "Somewhere Long", tip)
                self.assertLess(len(rendered), 500)
        for code_ in (460, 461, 462):
            with self.subTest(verb=code_):
                self.assertIn(f"var:te_pa_l_verb ?= {code_} }}", read(CUSTOM))
                self.assertIn(f"te_pa_ledger_verb_{code_}", self.loc)
        for key in ("te_pa_fw_header", "te_pa_fw_header_tt", "te_pa_fw_card_head",
                    "te_pa_fw_card_head_tt"):
            self.assertIn(key, self.loc)


if __name__ == "__main__":
    unittest.main()
