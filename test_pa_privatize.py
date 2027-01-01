"""Private Actors' Directed Privatization (private_actors.md § Directed Privatization; the owner's brief of 2026-12-14,
Feature 1): the generated dispatch is current and covers every firm type's eligible building types, the ladders write
every count they can be asked for, the two-call read-and-set gives the counts it should under the engine's per-owner
rule (read in game, PR #2634 and the probe in docs/testing/probes/pa_two_call/), and the money and Favor go where the
brief says, behind the rule and the law."""
from __future__ import annotations

import re
import sys
import unittest

from test_private_actors_basis import ROOT, block, parse, text

sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_pa_privatize as gen  # noqa: E402
import gen_private_actors as pa  # noqa: E402

EFFECTS = "common/scripted_effects/te_pa_pz_effects.txt"
GEN_EFFECTS = str(gen.EFFECTS_OUT)
TRIGGERS = "common/scripted_triggers/te_pa_pz_triggers.txt"
VALUES = "common/script_values/te_pa_pz_values.txt"
SGUIS = "common/scripted_guis/te_pa_pz_sguis.txt"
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


class GeneratedTest(unittest.TestCase):
    def test_generated_files_are_current(self):
        result = gen.regenerate(state(), dry_run=True)
        self.assertFalse(result["changed"], f"stale: {result['changed_files']}; rerun "
                         "python3 scripts/generators/gen_pa_privatize.py")

    def test_the_facility_is_handed_over_but_never_built(self):
        """The Antimatter Containment Facility (Yoyodyne's, 2026-12-17): a firm may be handed its government levels,
        but Build Works never places one (its levels come only from its construction site), and it is numbered
        after every older type, so a works under way keeps its number."""
        firms, buildings, _rural = gen.sectors_and_buildings(state())
        self.assertEqual(buildings[-3:], ["building_antimatter_facility", "building_space_mine", "building_space_resort"])
        src = text(GEN_EFFECTS)
        self.assertIn("B = building_antimatter_facility", block(src, "te_pa_gen_pz_scan"))
        for name in gen.WORKS_EXCLUDED:
            self.assertNotIn(f"B = {name} ", block(src, "te_pa_gen_wk_pick"))

    def test_room_capped_types_are_handed_over_but_never_built(self):
        """Axiom Space could not be handed an Extraplanetary Mine (the owner, 2026-12-20): the room-capped types were
        left out of the whole dispatch for Batched Private Investment's reason, which is about new levels only. A
        hand-over moves levels that stand, so they are offered, and Build Works, which would place one past the
        room, still never builds one."""
        src = text(GEN_EFFECTS)
        scan, pick = block(src, "te_pa_gen_pz_scan"), block(src, "te_pa_gen_wk_pick")
        for b in ("building_space_mine", "building_space_resort"):
            self.assertNotIn(b, gen.EXCLUDED)
            self.assertIn(b, gen.WORKS_EXCLUDED)
            self.assertIn(f"B = {b} ", scan)
            self.assertNotIn(f"B = {b} ", pick)
        firms, _buildings, _rural = gen.sectors_and_buildings(state())
        self.assertIn("building_space_mine", dict(firms)["company_axiom_space"])

    def test_every_eligible_type_is_scanned_and_given(self):
        firms, buildings, _rural = gen.sectors_and_buildings(state())
        index = {b: n for n, b in enumerate(buildings, start=1)}
        pair = gen.pair_numbers(firms)
        src = text(GEN_EFFECTS)
        scan, give = block(src, "te_pa_gen_pz_scan"), block(src, "te_pa_gen_pz_give")
        firm_write, gov_write = block(src, "te_pa_gen_pz_firm_write"), block(src, "te_pa_gen_pz_gov_write")
        for company, types in firms:
            for b in types:
                self.assertIn(f"te_pa_pz_line_new = {{ B = {b} N = {index[b]} }}", scan)
                self.assertIn(f"var:te_pa_pz_bt_n ?= {index[b]} }} scope:te_pa_pz_st = {{ te_pa_pz_move = "
                              f"{{ B = {b} P = {pair[company, b]} N = {index[b]} }}", give)
                self.assertIn(f"root.var:te_pa_pz_fp ?= {pair[company, b]} }} te_pa_pz_firm_to = "
                              f"{{ TYPE = {company} B = {b} }}", firm_write)
                self.assertIn(f"root.var:te_pa_pz_gb ?= {index[b]} }} te_pa_pz_gov_to = {{ B = {b} }}", gov_write)
        for b in gen.EXCLUDED:
            self.assertNotIn(f"B = {b} ", src, f"{b} is excluded ({gen.EXCLUDED[b]})")

    def test_ladders_write_every_count(self):
        src = text(GEN_EFFECTS)
        firm = [int(n) for n in re.findall(r"root\.var:te_pa_pz_fc \?= (\d+) \}", block(src, "te_pa_pz_firm_to"))]
        gov = [int(n) for n in re.findall(r"root\.var:te_pa_pz_gc \?= (\d+) \}", block(src, "te_pa_pz_gov_to"))]
        self.assertEqual(firm, list(range(0, gen.F_MAX + 1)))
        self.assertEqual(gov, list(range(0, gen.G_MAX + 1)))
        for n in firm:
            self.assertIn(f"type = $TYPE$ country = scope:te_pa_home levels = {n} }}", src)
        for n in gov:
            self.assertIn(f"country = {{ country = scope:te_pa_home levels = {n} }}", src)

    def test_each_ladder_has_one_call_site_a_pair_or_type(self):
        # The load cost (gen_pa_privatize.F_MAX's comment): a parameterized effect is expanded at every call site, so
        # the 10,001-branch ladders are called only from the two generated writes, once a pair and once a type.
        firms, buildings, _rural = gen.sectors_and_buildings(state())
        src = text(GEN_EFFECTS)
        firm_calls = src.count("te_pa_pz_firm_to = { TYPE")
        gov_calls = src.count("te_pa_pz_gov_to = { B")
        self.assertEqual(firm_calls, len(gen.pair_numbers(firms)))
        self.assertEqual(firm_calls, block(src, "te_pa_gen_pz_firm_write").count("te_pa_pz_firm_to"))
        self.assertEqual(gov_calls, len(buildings))
        self.assertEqual(gov_calls, block(src, "te_pa_gen_pz_gov_write").count("te_pa_pz_gov_to"))
        for path in (ROOT / "common").rglob("*.txt"):
            if path.name == gen.EFFECTS_OUT.name:
                continue
            body = path.read_text(encoding="utf-8-sig")
            self.assertNotIn("te_pa_pz_firm_to = {", body, path.name)
            self.assertNotIn("te_pa_pz_gov_to = {", body, path.name)
        # what the game expands at load, in ladder branches; 2026-12-15's hang was about 40 million
        self.assertLess(firm_calls * (gen.F_MAX + 1) + gov_calls * (gen.G_MAX + 1), 8_000_000)

    def test_ladder_groups_cover_each_number_once(self):
        body = "\n".join(gen.ladder("v", [(n, f"x = {n}") for n in range(0, 251)], group=100))
        self.assertEqual(re.findall(r"root\.var:v <= (\d+) \}", body), ["99", "199", "250"])
        self.assertEqual([int(n) for n in re.findall(r"\?= (\d+) \}", body)], list(range(0, 251)))
        self.assertTrue(body.startswith("\tif = {\n\t\tlimit = { root = { has_variable = v } }"))

    def test_bounds_agree(self):
        values = parse(str(gen.VALUES_OUT))
        self.assertEqual(values["te_pa_pz_f_max"][1], str(gen.F_MAX))
        self.assertEqual(values["te_pa_pz_g_max"][1], str(gen.G_MAX))

    def test_no_cap_a_transfer_but_the_firms_block(self):
        # the owner, 2026-12-17: more than 50 levels a building; te_pa_pz_fit keeps the preview to what the block writes
        values = text(VALUES)
        self.assertNotIn("te_pa_pz_k_max", values)
        grant = block(values, "te_pa_pz_k_grant")
        self.assertIn("value = var:te_pa_pz_g", grant)
        self.assertIn("max = var:te_pa_pz_fit", grant)
        self.assertIn("name = te_pa_pz_fit value = { value = te_pa_pz_f_max subtract = "
                      "scope:te_pa_pz_b.te_pa_pz_dom_private_value min = 0 }", block(text(EFFECTS), "te_pa_pz_line_new"))
        big = int(parse(VALUES)["te_pa_pz_pl_big"][1])
        self.assertGreater(big, gen.G_MAX * 1000)  # a thousand full sites in one list

    def test_amount_steps(self):
        step = block(text(EFFECTS), "te_pa_pz_step")
        for pick, add in ((1, -1), (2, -10), (4, 1), (5, 10), (7, -100), (8, 100)):
            self.assertRegex(step, rf"scope:pick = {pick} \}}\s*set_variable = \{{ name = te_pa_pz_amt value = "
                                   rf"\{{ value = te_pa_pz_pv_k add = {add} max = te_pa_pz_pv_max min = 1")
        gui = text("gui/te_pa_window.gui")
        gui = gui[gui.index("type te_pa_pz_amount = "):gui.index("te_pa_pz_amt_of")]
        self.assertEqual([int(n) for n in re.findall(r"onalt = .*?CFixedPoint\)(\d+)'", gui)], [7, 8])


class Building:
    """The engine's rule read in game (PR #2634): each ownership block sets its owner's count, and the level is the
    sum of the counts."""

    def __init__(self, **owners):
        self.owners = dict(owners)

    @property
    def level(self):
        return sum(self.owners.values())

    def block(self, owner, n):
        self.owners[owner] = n


def move(b: Building, k_want: int, f_max=gen.F_MAX):
    """te_pa_pz_move's arithmetic, step for step: the government read first, and nothing more where it reads 0."""
    l0 = b.level
    b.block("gov", 1)
    l1 = b.level
    g0 = l0 - l1 + 1
    if g0 < 1:
        return 0, 0, 0
    b.block("firm", 1)
    l2 = b.level
    c = l1 - l2 + 1
    k = max(0, min(k_want, g0, f_max - c))
    b.block("firm", c + k)
    b.block("gov", g0 - k)
    return c, g0, k


class ReadAndSetTest(unittest.TestCase):
    def test_counts_read_and_written(self):
        for firm in (0, 1, 2, 7):
            for gov in (1, 3, 12):
                for other in (0, 4):
                    for want in (1, 2, 50):
                        b = Building(firm=firm, gov=gov, other=other)
                        level = b.level
                        c, g, k = move(b, want)
                        self.assertEqual((c, g), (firm, gov))
                        self.assertEqual(k, min(want, gov))
                        self.assertEqual(b.level, level)
                        self.assertEqual(b.owners, {"firm": firm + k, "gov": gov - k, "other": other})

    def test_no_block_of_ours_moves_nothing_and_zeroes_nothing(self):
        """The owner's 1978 game (2026-12-15): another government's levels, none of ours. The read makes a block of a
        level for us; it is left, the firm's block is never made, and no block made by the read is written to 0."""
        for firm in (0, 2):
            b = Building(other_gov=2, other=3, **({"firm": firm} if firm else {}))
            had = set(b.owners)
            self.assertEqual(move(b, 2), (0, 0, 0))
            self.assertEqual(b.owners.get("firm", 0), firm)
            for owner, n in b.owners.items():
                if owner not in had:
                    self.assertGreater(n, 0, owner)

    def test_a_block_the_read_makes_never_ends_at_zero(self):
        for firm in (0, 1, 3):
            for gov in (1, 2, 5):
                for want in (1, 3, 50):
                    b = Building(gov=gov, other=2, **({"firm": firm} if firm else {}))
                    had = set(b.owners)
                    move(b, want)
                    for owner, n in b.owners.items():
                        if owner not in had:
                            self.assertGreater(n, 0, (owner, firm, gov, want))

    def test_the_firms_block_is_never_overrun(self):
        b = Building(firm=gen.F_MAX - 2, gov=10)
        c, g, k = move(b, 10)
        self.assertEqual(k, 2)
        self.assertEqual(b.owners["firm"], gen.F_MAX)

    def test_the_script_follows_the_model(self):
        src = block(text(EFFECTS), "te_pa_pz_move")
        for needle in ("name = te_pa_pz_fc value = 1 }",
                       "name = te_pa_pz_c value = { value = var:te_pa_pz_l1 subtract = var:te_pa_pz_l2 add = 1 }",
                       "name = te_pa_pz_gc value = 1 }",
                       "name = te_pa_pz_g0 value = { value = var:te_pa_pz_l0 subtract = var:te_pa_pz_l1 add = 1 }",
                       "value = var:te_pa_pz_k_want max = var:te_pa_pz_g0 max = var:te_pa_pz_k min = 0",
                       "name = te_pa_pz_fc value = { value = var:te_pa_pz_c add = var:te_pa_pz_k }",
                       "name = te_pa_pz_gc value = { value = var:te_pa_pz_g0 subtract = var:te_pa_pz_k }"):
            self.assertIn(needle, src)
        # the reads come after the calls they read, in order
        order = [src.index(s) for s in ("te_pa_pz_l0 value", "te_pa_gen_pz_gov_write = yes", "te_pa_pz_l1 value",
                                          "root.var:te_pa_pz_g0 >= 1", "te_pa_gen_pz_firm_write = yes", "te_pa_pz_l2 value")]
        self.assertEqual(order, sorted(order))
        # where the government reads no block of ours, the firm's block is never touched and nothing is written back
        rest = src[src.index("\t\telse = {", src.index("root.var:te_pa_pz_g0 >= 1")):src.index("TE_PA_PZ_NO_BLOCK")]
        self.assertNotIn("_write = yes", rest)
        self.assertIn("te_pa_pz_site_ok = { B = $B$ }", src)


class AccountingTest(unittest.TestCase):
    def test_money_and_favor(self):
        src = block(text(EFFECTS), "te_pa_pz_do")
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_pz_pay_value USE = works }", src)
        # the treasury takes only what was spent
        spent = src.index("var:te_pa_spent ?= 1")
        self.assertGreater(src.index("root = { te_pa_pz_pay_in = yes }"), spent)
        pay_in = block(text(EFFECTS), "te_pa_pz_pay_in")
        self.assertIn("add_treasury = var:te_pa_pz_to_t", pay_in)
        self.assertIn("add_investment_pool = var:te_pa_pz_to_p", pay_in)
        self.assertIn("te_pa_favor_set = { BY = root.var:te_pa_pz_fv WHY = earned }", src)
        self.assertIn("te_pa_ledger_add = { VERB = $VERB$ KNOWN = 1 }", src)
        # the move behind a click-only marker
        self.assertLess(src.index("has_variable = te_pa_pz_click2"), src.index("te_pa_gen_pz_give = yes"))

    def test_tiers(self):
        values = parse(VALUES)
        tiers = {"market": 260, "disc": 261, "grant": 262}
        confirm = block(text(EFFECTS), "te_pa_pz_confirm")
        for tier, verb in tiers.items():
            self.assertIn(f"te_pa_pz_do = {{ TIER = {tier} VERB = {verb} }}", confirm)
            for v in (f"te_pa_pz_k_{tier}", f"te_pa_pz_pay_{tier}", f"te_pa_pz_fv_{tier}_gift"):
                self.assertIn(v, values)
        self.assertEqual(values["te_pa_pz_pay_grant"][1], "0")
        self.assertEqual(values["te_pa_pz_fv_market_gift"][1], "0")
        self.assertEqual(values["te_pa_pz_fv_grant_gift"][1], "1")
        loc = text(LOC)
        custom = text("common/customizable_localization/te_pa_custom_loc.txt")
        for verb in tiers.values():
            self.assertIn(f" te_pa_ledger_verb_{verb}:0 ", loc)
            self.assertIn(f"var:te_pa_l_verb ?= {verb} }}", custom)

    def test_the_popup_previews_what_confirm_does(self):
        """The preview and the transfer read the same figures: the levels chosen cap the transfer, and the Favor
        is the moved levels' construction points at the tier's rate and cap, in both."""
        do = block(text(EFFECTS), "te_pa_pz_do")
        self.assertIn("var:te_pa_pz_k_want > var:te_pa_pz_k_cap", do)
        self.assertIn("multiply = scope:te_pa_pz_line.var:te_pa_pz_cost multiply = te_pa_pz_fv_$TIER$_gift "
                      "divide = scope:te_pa_act_firm.te_pa_pz_fv_base multiply = te_pa_pz_fv_per_cap", do)
        line_fv = parse(VALUES)["te_pa_pz_pl_line_fv"]
        for v in ("var:te_pa_pz_cost", "te_pa_pz_fv_base", "te_pa_pz_fv_per_cap"):
            self.assertIn(v, str(line_fv))
        # each picked line's transfer is capped at its planned levels
        self.assertIn("set_variable = { name = te_pa_pz_k_cap value = scope:te_pa_pz_line.var:te_pa_pz_pl_k }",
                      block(text(EFFECTS), "te_pa_pz_confirm"))
        values = parse(VALUES)
        for v in ("te_pa_pz_pv_max", "te_pa_pz_pv_k", "te_pa_pz_pv_pay", "te_pa_pz_pv_fv", "te_pa_pz_pv_to_t",
                  "te_pa_pz_pv_to_p", "te_pa_pz_treasury_room"):
            self.assertIn(v, values)
        sguis = text(SGUIS)
        for g in ("te_pa_pz_pick_sgui", "te_pa_pz_all_sgui", "te_pa_pz_tier_sgui", "te_pa_pz_step_sgui",
                  "te_pa_pz_confirm_sgui"):
            self.assertIn(f"{g} = {{", sguis)
            self.assertIn("ai_is_valid = { always = no }", block(sguis, g))
        self.assertIn("te_pa_pz_law_open = yes", block(sguis, "te_pa_pz_confirm_sgui"))
        gui = text("gui/te_pa_window.gui")
        popup = gui[gui.index("type te_pa_pz_popup"):gui.index("type te_pa_pz_site")]
        # Confirm runs the transfer and closes the popup
        self.assertIn("GetScriptedGui('te_pa_pz_confirm_sgui')", popup)
        self.assertIn("onclick = \"[GetVariableSystem.Clear('te_pa_pv_pick')]\"", popup)
        self.assertIn("te_pa_pz_popup = {}", text("gui/te_popups.gui"))
        # the grant picker's shell stays shut while the key holds the privatize popup
        self.assertIn("Not( GetVariableSystem.HasValue('te_pa_pv_pick', 'privatize') )", text("gui/te_pa_grants.gui"))

    def test_the_term_in_force_is_pressed(self):
        gui = text("gui/te_pa_window.gui")
        popup = gui[gui.index("type te_pa_pz_popup"):gui.index("type te_pa_pz_site")]
        for n in (1, 2, 3):
            self.assertIn("down = \"[EqualTo_CFixedPoint( GetPlayer.MakeScope.ScriptValue('te_pa_pz_tier_now'), "
                          f"'(CFixedPoint){n}' )]\"", popup)

    def test_gated(self):
        trig = block(text(TRIGGERS), "te_pa_pz_law_open")
        self.assertIn("te_pa_on = yes", trig)
        self.assertIn("law_cooperative_ownership", trig)
        self.assertNotIn("law_command_economy", trig)
        self.assertIn("te_pa_pz_law_open = yes", block(text(SGUIS), "te_pa_pz_list_sgui"))
        gui = text("gui/te_pa_window.gui")
        section = gui[gui.index("type te_pa_page_privatize"):gui.index("type te_pa_pz_popup")]
        self.assertIn("using = te_own_country_only", section)
        self.assertIn("te_pa_page_privatize = {}", gui)
        self.assertIn("te_pa_pz_list_clear = yes", block(text("common/scripted_effects/te_pa_core_effects.txt"),
                                                          "te_pa_teardown"))

    def test_site_needs_no_queue_and_fits_the_blocks(self):
        trig = block(text(TRIGGERS), "te_pa_pz_site_ok")
        for needle in ("te_pa_pz_no_queue = yes", "te_pa_pz_g_value >= 1", "te_pa_pz_g_value <= te_pa_pz_g_max",
                       "te_pa_pz_dom_private_value < te_pa_pz_f_max"):
            self.assertIn(needle, trig)

    def test_a_line_binds_its_container(self):
        # A list row's datacontext is the scope, not the container: without the binding no line drew in game
        # (the privatization probe, 2026-12-14).
        gui = text("gui/te_pa_window.gui")
        line = gui[gui.index("type te_pa_pz_site"):]
        line = line[:line.index("\n\t}\n")]
        self.assertIn('datacontext = "[Scope.GetScriptContainer]"', line)

class GovernmentCountTest(unittest.TestCase):
    def test_another_governments_levels_are_not_offered(self):
        """country_ownership_fraction counts every government's levels; the list holds it to the levels our
        government must own (the owner's 1978 game, 2026-12-15)."""
        values = parse(VALUES)
        g = block(text(VALUES), "te_pa_pz_g_value")
        self.assertIn("max = te_pa_pz_g_ours_floor", g)
        floor = block(text(VALUES), "te_pa_pz_g_ours_floor")
        self.assertIn('value = "levels_owned_by_country(scope:te_pa_home)"', floor)
        self.assertIn("value = private_ownership_fraction", floor)
        self.assertIn("add = self_ownership_fraction", floor)
        self.assertIn("subtract = country_ownership_fraction", floor)
        self.assertIn("te_pa_pz_g_ours_floor", values)

    def test_the_listed_count_never_passes_ours(self):
        """The owner's game (2026-12-19): four buildings listed where the read found no block of ours, and each kept the
        level the read made. The listed count must never pass our government's levels, whoever holds the rest:
        levels_owned_by_country counts our government, our investors and our self-owned levels; the three fractions
        split every level between governments (any country's), private owners and the building itself."""
        def listed(ours=0, other_gov=0, priv_home=0, priv_abroad=0, self_home=0, self_old_floor=False):
            level = ours + other_gov + priv_home + priv_abroad + self_home
            c = (ours + other_gov) / level
            p = (priv_home + priv_abroad) / level
            s = self_home / level
            own = ours + priv_home + self_home
            taken = round(p * level) if self_old_floor else round(max(p + s, 1 - c) * level)
            return min(round(c * level), max(own - taken, 0))

        cases = [dict(ours=o, other_gov=g, priv_home=ph, priv_abroad=pa_, self_home=sh)
                 for o in (0, 1, 4) for g in (0, 2, 7) for ph in (0, 3) for pa_ in (0, 2) for sh in (0, 1, 5)
                 if o + g + ph + pa_ + sh]
        for case in cases:
            self.assertLessEqual(listed(**case), case["ours"], case)
            # exact where every level is our country's (foreign owners make it read low, never high)
            if case["other_gov"] == 0 and case["priv_abroad"] == 0:
                self.assertEqual(listed(**case), case["ours"], case)
        # the old floor, private levels only, listed a building with no block of ours
        self.assertGreater(listed(other_gov=2, self_home=3, self_old_floor=True), 0)

    def test_a_slip_through_is_logged_by_name(self):
        src = block(text(EFFECTS), "te_pa_pz_move")
        log = src[src.index('"TE_PA_PZ_NO_BLOCK'):]
        log = log[:log.index('"', 1) + 1]
        for needle in ("building=[THIS.Var('te_pa_pz_lg_bt').GetBuildingType.GetNameNoFormatting]",
                       "state=[THIS.Var('te_pa_pz_lg_st').GetState.GetNameNoFormatting]"):
            self.assertIn(needle, log)
        # set before the read, removed after
        self.assertLess(src.index("name = te_pa_pz_lg_bt value = bt:$B$"), src.index("te_pa_gen_pz_gov_write = yes"))
        self.assertIn("remove_variable = te_pa_pz_lg_bt", src)


class PricingAndFavorTest(unittest.TestCase):
    def test_sell_uses_vanilla_privatization_price(self):
        """The owner, 2026-12-15: Sell matches what the investment pool pays to privatize in vanilla, a level's
        construction points (at least MIN_FAKE_CONSTRUCTION_COST) times PRIVATIZATION_PER_LEVEL_COST, read as defines."""
        line = block(text(EFFECTS), "te_pa_pz_line_new")
        self.assertIn("min = define:NEconomy|MIN_FAKE_CONSTRUCTION_COST "
                      "multiply = define:NEconomy|PRIVATIZATION_PER_LEVEL_COST", line)
        self.assertNotIn("te_pa_pz_point_price", line)

    def test_favor_is_the_gift_against_the_firms_funds_cap(self):
        """The owner, 2026-12-15: no cap (a cap a transfer was beaten by batches), and Favor scaled by what the gift
        means to the firm, the money forgone over its Funds cap, so it doesn't get cheaper as the economy grows."""
        do = block(text(EFFECTS), "te_pa_pz_do")
        self.assertNotIn("te_pa_pz_fv_win", do)
        values = parse(VALUES)
        self.assertIn("te_pa_funds_cap", str(values["te_pa_pz_fv_base"]))
        for v in ("te_pa_pz_fv_window_cap", "te_pa_pz_fv_grant_cap", "te_pa_pz_fv_grant_per"):
            self.assertNotIn(v, values)


class SelectionTest(unittest.TestCase):
    """The owner, 2026-12-15: pick several buildings (a click picks, a second drops), All, and the terms kept between
    openings; the preview and Confirm cover every picked line."""

    def test_a_click_toggles_and_all_picks_every_line(self):
        sguis = text(SGUIS)
        pick = block(sguis, "te_pa_pz_pick_sgui")
        self.assertIn("remove_variable = te_pa_pz_on", pick)
        self.assertIn("te_pa_pz_pick_settle = yes", pick)
        all_ = block(sguis, "te_pa_pz_all_sgui")
        self.assertIn("te_pa_pz_n_off > 0", all_)
        self.assertIn("te_pa_pz_pick_settle = yes", all_)
        self.assertIn("GetScriptedGui('te_pa_pz_all_sgui')", text("gui/te_pa_window.gui"))

    def test_every_change_replans(self):
        sguis = text(SGUIS)
        for g in ("te_pa_pz_tier_sgui", "te_pa_pz_step_sgui"):
            self.assertIn("te_pa_pz_plan = yes", block(sguis, g))
        self.assertIn("te_pa_pz_plan = yes", block(text(EFFECTS), "te_pa_pz_pick_settle"))

    def test_confirm_walks_the_plan_and_remakes_the_list_once(self):
        effects = text(EFFECTS)
        confirm = block(effects, "te_pa_pz_confirm")
        self.assertIn("add_to_temporary_list = te_pa_pz_go", confirm)
        self.assertIn("set_variable = te_pa_pz_batch", confirm)
        self.assertIn("NOT = { has_variable = te_pa_pz_batch }", block(effects, "te_pa_pz_do"))
        self.assertLess(confirm.index("remove_variable = te_pa_pz_batch"), confirm.index("te_pa_pz_list_open = yes"))

    def test_terms_are_kept_between_openings(self):
        effects = text(EFFECTS)
        self.assertNotIn("name = te_pa_pz_tier value = 1", block(effects, "te_pa_pz_list_open"))
        self.assertIn("name = te_pa_pz_tier_pref value = scope:pick", block(text(SGUIS), "te_pa_pz_tier_sgui"))
        self.assertIn("var:te_pa_pz_tier_pref ?= 1", block(effects, "te_pa_pz_pick_settle"))


class BlockedSiteTest(unittest.TestCase):
    """The owner, 2026-12-15: a site the transfer can't take is listed grayed with its reason, not left out."""

    def test_the_scan_lists_every_site_and_marks_the_refused(self):
        gen = text("common/scripted_effects/te_pa_gen_pz_effects.txt")
        scan = block(gen, "te_pa_gen_pz_scan")
        self.assertIn("te_pa_pz_site_seen", scan)
        self.assertNotIn("te_pa_pz_site_ok", scan)
        line = block(text(EFFECTS), "te_pa_pz_line_new")
        for why in ("value = 1", "value = 2", "value = 3"):
            self.assertIn(f"name = te_pa_pz_why {why}", line)

    def test_a_refused_site_cant_be_picked_and_says_why(self):
        sguis = text(SGUIS)
        pick = block(sguis, "te_pa_pz_pick_sgui")
        for n in (1, 2, 3):
            self.assertIn(f"text = te_pa_pz_why_{n}_tt", pick)
        self.assertIn("NOT = { has_variable = te_pa_pz_why }", block(sguis, "te_pa_pz_all_sgui"))
        self.assertIn("GetScriptedGui('te_pa_pz_pick_sgui').IsValidTooltip", text(LOC))


if __name__ == "__main__":
    unittest.main()

