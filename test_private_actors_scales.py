"""Private Actors, second pass: scales, the ledger and the remaining row fields (spec
docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.7; plan
docs/superpowers/plans/2026-11-28-private-actors-second-pass.md Task R4).

What is pinned here:

- Boldness for the ladder is nine named terms in points (te_pa_bd_<term>_value), signed, summed and then held to
  0-100; each is written to the firm as te_pa_bd_<term> and copied to its row; the share term is Market Power × 20;
- Standing's neutral value is 50 plus six named terms, each held to its size and reading only what the state knows:
  a fifth of the cartel as the state knows it off (a secret cartel moves nothing), 10 off for a harsh company town
  and 5 on for a mild one, and the owner's four of 2026-11-29 (the political climate ±10, employment 0 to +10, the
  wage share ±5, the price of its good -10 to +5); the terms and the anchor in force are written each quarter;
- Connections and Standing change only through two effects (te_pa_conn_set, te_pa_stand_set) outside the quarter's
  drift and the record's start, and their year's tallies move at the turn and reach the row;
- a firm's new campaign or patronage line rewrites its newest line of that verb, known flag and group;
- every row name in the plan's seam table is written by te_pa_row_sync (or the Abroad row's copy).

Run: .venv/bin/python -m pytest test_private_actors_scales.py -q
"""

import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
PLAN = "docs/superpowers/plans/2026-11-28-private-actors-second-pass.md"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
PROTECT_VALUES = "common/script_values/te_pa_protect_values.txt"
RELIEF_VALUES = "common/script_values/te_pa_relief_values.txt"
LEDGER_EFFECTS = "common/scripted_effects/te_pa_ledger_effects.txt"
POLITICS_EFFECTS = "common/scripted_effects/te_pa_politics_effects.txt"
ABROAD_EFFECTS = "common/scripted_effects/te_pa_abroad_effects.txt"

# the privileges spec (§ 5.2) adds Entrenchment, which raises it, and Favor, which lowers it
TERMS = ("base", "temper", "swing", "griev", "power", "funds", "attach", "cn", "reach", "entr", "favor", "gold", "pv")


def read(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse(rel) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + read(rel) + "}"))[0]


def number(values: dict, name: str) -> float:
    return float(values[name][1])


def blocks(text: str):
    """Each top-level `name = { … }` block of a file: (name, start, end, body)."""
    for m in re.finditer(r"^(\w+) = \{", text, re.M):
        depth, i = 0, m.end() - 1
        while True:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            if depth == 0:
                break
            i += 1
        yield m.group(1), m.start(), i, text[m.end():i]


def block(rel: str, name: str) -> str:
    for got, _s, _e, body in blocks(read(rel)):
        if got == name:
            return body
    raise AssertionError(f"no {name} block in {rel}")


def all_values() -> dict:
    out = {}
    for path in (ROOT / "common/script_values").glob("te_pa_*.txt"):
        for name, _s, _e, body in blocks(path.read_text(encoding="utf-8-sig")):
            out[name] = body
    return out


class BoldnessTermsTest(unittest.TestCase):
    """§ 6.7: Boldness stops saturating, and the row shows what it is made of."""

    def test_boldness_terms_sum_to_the_total(self):
        bold = block(PROTECT_VALUES, "te_pa_ladder_bold_value")
        self.assertEqual(re.findall(r"(?:value|add) = (te_pa_bd_\w+_value)", bold),
                         [f"te_pa_bd_{t}_value" for t in TERMS])
        self.assertNotIn("subtract", bold, "every term carries its own sign")
        self.assertLess(bold.index("te_pa_bd_favor_value"), bold.index("min = 0"))
        self.assertIn("max = 100", bold)
        values = all_values()
        for t in TERMS:
            self.assertIn(f"te_pa_bd_{t}_value", values, t)
        # The terms that pull Boldness down are negative points.
        for t in ("attach", "cn", "reach"):
            with self.subTest(term=t):
                self.assertIn("multiply = -1", values[f"te_pa_bd_{t}_value"])
        self.assertRegex(values["te_pa_bd_favor_value"], r"value = 0\s+subtract = \{")
        # One writer puts each term and the total on the firm, and the row copies each.
        write = block(CORE_EFFECTS, "te_pa_bd_write")
        for t in TERMS:
            self.assertIn(f"set_variable = {{ name = te_pa_bd_{t} value = te_pa_bd_{t}_value }}", write)
        self.assertIn("set_variable = { name = te_pa_ladder_bold value = te_pa_ladder_bold_value }", write)
        sync = block(CORE_EFFECTS, "te_pa_row_sync")
        self.assertIn("te_pa_bd_write = yes", sync)
        self.assertNotIn("name = te_pa_ladder_bold value", sync)
        for t in TERMS:
            # The row's cn term is the one its home sees (test_row_tallies_keep_secrets).
            frm = "te_pa_bd_cn_shown" if t == "cn" else f"te_pa_bd_{t}"
            self.assertIn(f"FROM = {frm} TO = te_pa_r_bd_{t} }}", sync)
        # Every reader of the ladder's Boldness reads the one total: the rescue's terms through
        # te_pa_boldness_value, the ladder and campaign money abroad directly.
        self.assertIn("value = te_pa_ladder_bold_value", block(RELIEF_VALUES, "te_pa_boldness_value"))
        for name in ("te_pa_ld_base_value", "te_pa_ld_strength_value", "te_pa_ld_attach_value",
                     "te_pa_ld_reach_value", "te_pa_ld_funds_value"):
            self.assertNotIn(name, values, f"{name} is folded into the terms")
        # The weights, secret money, espionage and pressing a rival read temperament with the swing, as before
        # (Dominance's weight under a law against cartels also reads the ladder's figure: te_pa_w_dom_timid_value).
        self.assertIn("add = te_pa_bold_swing_term", values["te_pa_v_bold"])

    def test_the_scales_are_the_specs(self):
        v = parse(PROTECT_VALUES)
        self.assertEqual(number(v, "te_pa_bd_base_points"), 40)
        self.assertEqual(number(v, "te_pa_bd_temper_points"), 25)
        self.assertEqual(number(v, "te_pa_bd_griev_points"), 8)
        self.assertEqual(number(v, "te_pa_bd_power_points"), 20)
        self.assertEqual(number(v, "te_pa_ld_funds_points"), 10)
        self.assertEqual(number(v, "te_pa_ld_funds_max"), 10)
        self.assertEqual(number(v, "te_pa_bd_attach_points"), 15)
        # The ladder's lines stay.
        self.assertEqual([number(v, n) for n in ("te_pa_ld_quiet_line", "te_pa_ld_defy_line",
                                                 "te_pa_ld_protector_line")], [30, 55, 75])
        values = all_values()
        self.assertIn("te_pa_bd_temper_points", values["te_pa_bd_temper_value"])
        self.assertIn("te_pa_v_bold_t", values["te_pa_bd_temper_value"])
        self.assertNotIn("te_pa_v_bold ", values["te_pa_bd_temper_value"] + " ")
        self.assertIn("te_pa_v_bold_swing", values["te_pa_bd_swing_value"])
        self.assertIn("te_pa_v_griev", values["te_pa_bd_griev_value"])
        self.assertIn("te_pa_ld_forbid_griev", values["te_pa_bd_griev_value"])
        self.assertIn("gold_reserves", values["te_pa_bd_funds_value"])
        self.assertIn("te_pa_v_attach", values["te_pa_bd_attach_value"])
        self.assertIn("te_pa_v_cn_yield", values["te_pa_bd_cn_value"])
        self.assertIn("navy_size", values["te_pa_bd_reach_value"])

    def test_boldness_reads_power_not_share(self):
        values = all_values()
        power = values["te_pa_bd_power_value"]
        self.assertIn("value = te_pa_v_power", power)
        self.assertIn("multiply = te_pa_bd_power_points", power)
        self.assertNotIn("te_pa_ld_share_points", read(PROTECT_VALUES))
        for t in TERMS:
            self.assertNotIn("te_pa_v_share", values[f"te_pa_bd_{t}_value"], t)


SN_TERMS = ("cartel", "town", "climate", "employ", "wage", "price")


class StandingAnchorTest(unittest.TestCase):
    """§ 6.7, and the owner's four sources of 2026-11-29 (the political climate, employment, wages, the price of its
    good): the neutral value is 50 plus six named terms, each held to its size, each reading only what the state
    knows, each written to the firm before the anchor and copied to its row."""

    def test_the_sizes(self):
        v = parse(CORE_VALUES)
        expect = {
            "te_pa_stand_neutral": 50, "te_pa_stand_cartel_part": 0.2, "te_pa_stand_town_harsh": -10,
            "te_pa_stand_town_mild": 5,
            "te_pa_sn_climate_per": 20, "te_pa_sn_climate_max": 10,
            "te_pa_sn_employ_full": 0.25, "te_pa_sn_employ_max": 10,
            "te_pa_sn_wage_mid": 0.45, "te_pa_sn_wage_span": 0.4, "te_pa_sn_wage_max": 5,
            "te_pa_sn_price_dear": 0.4, "te_pa_sn_price_dear_pts": 10,
            "te_pa_sn_price_cheap": 0.2, "te_pa_sn_price_cheap_pts": 5,
        }
        for name, want in expect.items():
            with self.subTest(value=name):
                self.assertEqual(number(v, name), want)

    def test_the_neutral_value_is_the_sum_of_its_terms(self):
        values = all_values()
        neutral = values["te_pa_stand_neutral_now"]
        # organizations A1b (§ 21.14): a movement actor's own neutral value in place of the firm's six terms
        # Phase 1's container host: a container actor's by its type (te_pa_ca_stand_neutral), before the firm's terms
        self.assertEqual(re.findall(r"(?:value|add) = (te_pa_\w+)", neutral),
                         ["te_pa_stand_neutral", "te_pa_ma_stand_neutral", "te_pa_ca_stand_neutral"]
                         + [f"te_pa_v_sn_{t}" for t in SN_TERMS])
        self.assertRegex(neutral, r"limit = \{ te_pa_is_ma = yes \}\s*value = te_pa_ma_stand_neutral\s*\}\s*"
                                  r"(?:#[^\n]*\n\s*)*else_if = \{\s*limit = \{ te_pa_is_ca = yes \}\s*value = te_pa_ca_stand_neutral\s*\}"
                                  r"\s*else = \{")
        self.assertNotIn("subtract", neutral, "every term carries its own sign")
        self.assertLess(neutral.index("te_pa_v_sn_price"), neutral.index("min = 0"))
        self.assertIn("max = 100", neutral)
        for t in SN_TERMS:
            with self.subTest(term=t):
                self.assertIn(f"has_variable = te_pa_sn_{t} }} value = var:te_pa_sn_{t}", values[f"te_pa_v_sn_{t}"])
        # One writer puts each term (and the foundation's floor beside them) on the firm, at the quarter, before the
        # anchor; the row copies each, and the wage share.
        write = block(CORE_EFFECTS, "te_pa_accrue")
        sync = block(CORE_EFFECTS, "te_pa_row_sync")
        for t in (*SN_TERMS, "found"):
            with self.subTest(term=t):
                self.assertIn(f"set_variable = {{ name = te_pa_sn_{t} value = te_pa_sn_{t}_value }}", write)
                self.assertIn(f"FROM = te_pa_sn_{t} TO = te_pa_r_sn_{t} }}", sync)
        self.assertIn("FROM = te_pa_wage_share TO = te_pa_r_wage_share }", sync)
        accrue = block(CORE_EFFECTS, "te_pa_accrue")
        self.assertLess(accrue.index("set_variable = { name = te_pa_sn_cartel value = te_pa_sn_cartel_value }"),
                        accrue.index("name = te_pa_stand_anchor_now value = te_pa_stand_anchor"))
        self.assertLess(accrue.index("name = te_pa_stand_anchor_now value = te_pa_stand_anchor"),
                        accrue.index("te_pa_stand_after_quarter"))
        self.assertIn("FROM = te_pa_stand_anchor_now TO = te_pa_r_stand_anchor }", sync)
        # The foundation's term is unchanged: its strength where that is higher; the row's floor is that strength.
        self.assertIn("value = te_pa_v_found", values["te_pa_stand_ceiling"])
        self.assertIn("min = te_pa_stand_neutral_now", values["te_pa_stand_ceiling"])
        self.assertIn("min = te_pa_stand_neutral_now", values["te_pa_stand_anchor"])
        self.assertIn("max = te_pa_stand_ceiling", values["te_pa_stand_anchor"])
        self.assertIn("value = te_pa_v_found", values["te_pa_sn_found_value"])

    def test_each_term_is_held_to_its_size(self):
        values = all_values()

        def ordered(body, *parts):
            at = [body.index(p) for p in parts]
            self.assertEqual(at, sorted(at), parts)

        cartel = values["te_pa_sn_cartel_value"]
        ordered(cartel, "value = te_pa_v_cartel", "multiply = te_pa_stand_cartel_part", "multiply = -1")
        town = values["te_pa_sn_town_value"]
        # step 3 of the holding requests: harsh if any of its towns is (te_pa_holds_harsh_town)
        for needed in ("te_pa_v_town > 0", "te_pa_holds_harsh_town = yes", "value = te_pa_stand_town_harsh",
                       "value = te_pa_stand_town_mild"):
            self.assertIn(needed, town)
        climate = values["te_pa_sn_climate_value"]
        ordered(climate, "te_pa_gen_ig_business_friendly = yes", "add = ig_clout",
                "te_pa_gen_ig_business_hostile = yes", "subtract = ig_clout", "multiply = te_pa_sn_climate_per",
                "min = { value = te_pa_sn_climate_max multiply = -1 }", "max = te_pa_sn_climate_max")
        self.assertEqual(climate.count("is_marginal = no"), 2, "a marginalized group counts nothing")
        self.assertIn("owner = {", climate)
        employ = values["te_pa_sn_employ_value"]
        ordered(employ, "value = te_pa_gen_seat_own_levels", "divide = { value = te_pa_sn_seat_levels min = 1 }",
                "divide = te_pa_sn_employ_full", "min = 0", "max = 1", "multiply = te_pa_sn_employ_max")
        seat = values["te_pa_sn_seat_levels"]
        for needed in ("var:te_pa_seat ?= {", "every_scope_building = {", "is_subsistence_building = no",
                       "NOT = { is_building_group = bg_company_headquarter }", "add = level"):
            self.assertIn(needed, seat)
        wage = values["te_pa_sn_wage_value"]
        ordered(wage, "limit = { has_variable = te_pa_wage_share }", "value = var:te_pa_wage_share",
                "subtract = te_pa_sn_wage_mid", "divide = te_pa_sn_wage_span", "min = -1", "max = 1",
                "multiply = te_pa_sn_wage_max")
        price = values["te_pa_sn_price_value"]
        dear, cheap = price.split("else_if")
        ordered(dear, "te_pa_gen_out_price_now > 0", "divide = te_pa_sn_price_dear", "max = 1",
                "multiply = te_pa_sn_price_dear_pts", "multiply = -1")
        ordered(cheap, "te_pa_gen_out_price_now < 0", "divide = te_pa_sn_price_cheap", "min = -1",
                "multiply = te_pa_sn_price_cheap_pts", "multiply = -1")

    def test_each_term_reads_only_what_the_state_knows(self):
        values = all_values()
        # pa7: a cartel is always known (only its proof can be missing), so only the regulator is a secret here.
        secret = re.compile(r"te_pa_v_reg\b|var:te_pa_reg\b|secret|te_pa_cartel_proven")
        for t in (*SN_TERMS, "found"):
            with self.subTest(term=t):
                self.assertNotRegex(values[f"te_pa_sn_{t}_value"], secret)
        for name in ("te_pa_stand_neutral_now", "te_pa_stand_ceiling", "te_pa_stand_anchor", "te_pa_sn_seat_levels",
                     "te_pa_wage_share_value"):
            self.assertNotRegex(values[name], secret, name)
        # pa7: a cartel is always known, proven or not, so the term reads its strength itself.
        self.assertIn("te_pa_v_cartel", values["te_pa_sn_cartel_value"])
        self.assertNotIn("te_pa_cartel_shown_value", values)

    def test_the_wage_share_is_the_owners_formula(self):
        values = all_values()
        share = values["te_pa_wage_share_value"]
        for needed in ("var:te_pa_wg_va > 0", "value = 1",
                       "subtract = { value = var:te_pa_wg_pr divide = var:te_pa_wg_va }", "min = 0", "max = 1"):
            self.assertIn(needed, share)
        # each building's figures reach the firm through a saved scope and a firm variable, never a saved scope value
        # re-saved under one name across the walk
        va = values["te_pa_wg_b_va_value"]
        for needed in ("scope:te_pa_wg_b = { add = te_pa_wg_b_va_here }", "multiply = var:te_pa_wg_jobs"):
            self.assertIn(needed, va)
        self.assertIn("scope:te_pa_wg_b = { add = te_pa_wg_b_pr_here }", values["te_pa_wg_b_pr_value"])
        for needed in ("value = earnings", "multiply = level", "multiply = occupancy"):
            self.assertIn(needed, values["te_pa_wg_b_va_here"])
        self.assertIn("value = weekly_profit", values["te_pa_wg_b_pr_here"])
        self.assertIn("multiply = te_pa_weeks_a_year", values["te_pa_wg_b_pr_here"])
        read_ = block(CORE_EFFECTS, "te_pa_turn")
        self.assertLess(read_.index("name = te_pa_wg_va value = 0"), read_.index("te_pa_gen_wage_walk = yes"))
        self.assertLess(read_.index("te_pa_gen_wage_walk = yes"),
                        read_.index("set_variable = { name = te_pa_wage_share value = te_pa_wage_share_value }"))
        self.assertIn("te_pa_drop = { VAR = te_pa_wage_share }", read_)
        building = block(CORE_EFFECTS, "te_pa_wage_building")
        for needed in ("occupancy > 0", "save_scope_as = te_pa_wg_b",
                       "set_variable = { name = te_pa_wg_jobs value = $JOBS$ }",
                       "change_variable = { name = te_pa_wg_va add = te_pa_wg_b_va_value }",
                       "change_variable = { name = te_pa_wg_pr add = te_pa_wg_b_pr_value }",
                       "te_pa_debug_wage_share = yes"):
            self.assertIn(needed, building)
        self.assertLess(building.index("save_scope_as = te_pa_wg_b"), building.index("name = te_pa_wg_va add"))
        self.assertLess(building.index("name = te_pa_wg_jobs value"), building.index("name = te_pa_wg_va add"))
        self.assertNotIn("save_scope_value_as", building)
        self.assertIn("te_pa_drop = { VAR = te_pa_wg_jobs }", read_)
        turn = block(CORE_EFFECTS, "te_pa_turn")
        self.assertLess(turn.index("te_pa_read_seat = yes"), turn.index("save_scope_as = te_pa_wg_firm"))
        # The self-check: both lines, its degenerate inputs left out, its row.
        debug = block("common/scripted_effects/te_pa_debug_effects.txt", "te_pa_debug_wage_share")
        for needed in ("TE_SELF_CHECK OK wage_share", "TE_SELF_CHECK BROKEN wage_share", "level >= 5", "occupancy >= 0.8",
                       "has_global_variable = te_pa_sc_wage2_done",
                       "weekly_profit > 0", "earnings > 0", "is_subsidized = no",
                       "global_var:te_pa_sc_wg_share > 0", "global_var:te_pa_sc_wg_share < 1"):
            self.assertIn(needed, debug)
        self.assertIn("| `wage_share`", read("docs/testing/private-actors-playtest.md"))


class TalliesTest(unittest.TestCase):
    """The seam's Connections and Standing rows: the year's movements, by kind."""

    ALLOWED = {
        # The two writers every change goes through.
        ("te_pa_core_effects.txt", "te_pa_conn_set"), ("te_pa_core_effects.txt", "te_pa_stand_set"),
        # The record's start, and the quarter's inflow, fading and drift.
        ("te_pa_core_effects.txt", "te_pa_make_record"), ("te_pa_core_effects.txt", "te_pa_accrue"),
        # The chassis S2: a movement actor's quarter, te_pa_accrue's counterpart (its inflow, fading and drift).
        ("te_pa_ma_effects.txt", "te_pa_ma_quarter_one"),
        # The chassis S4: a movement actor's record's start, as te_pa_make_record's, and its restore from the mirror
        # (the values it had when its movement went, not a change).
        ("te_pa_ma_effects.txt", "te_pa_ma_attach"), ("te_pa_gen_effects.txt", "te_pa_gen_ma_mirror_read"),
        # Phase 1's container host: a container actor's record's start and its quarter, the movement actor's counterparts.
        ("te_pa_ca_effects.txt", "te_pa_ca_make"), ("te_pa_ca_effects.txt", "te_pa_ca_quarter_one"),
    }

    def test_only_the_two_effects_change_connections_and_standing(self):
        found = set()
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("*.txt"):
                text = path.read_text(encoding="utf-8-sig")
                if "te_pa_conn" not in text and "te_pa_stand" not in text:
                    continue
                for name, _s, _e, body in blocks(text):
                    if re.search(r"name = (te_pa_conn|te_pa_stand)\s", body):
                        found.add((path.name, name))
        self.assertEqual(found - self.ALLOWED, set())
        self.assertIn(("te_pa_core_effects.txt", "te_pa_conn_set"), found)
        self.assertIn(("te_pa_core_effects.txt", "te_pa_stand_set"), found)

    def test_every_change_names_its_kind(self):
        calls = []
        for path in (ROOT / "common").rglob("*.txt"):
            calls += re.findall(r"te_pa_conn_set = \{ TO = \w+ WHY = (\w+) \}", path.read_text(encoding="utf-8-sig"))
        self.assertGreaterEqual(len(calls), 20)
        self.assertEqual(set(calls), {"in", "spent", "ev", "secret"})
        conn_set = block(CORE_EFFECTS, "te_pa_conn_set")
        self.assertIn("change_variable = { name = te_pa_conn_$WHY$_acc add = te_pa_conn_d_$WHY$ }", conn_set)
        stand_set = block(CORE_EFFECTS, "te_pa_stand_set")
        self.assertIn("change_variable = { name = te_pa_stand_ev_acc add = te_pa_stand_d_ev }", stand_set)
        values = all_values()
        for kind in ("in", "spent", "ev", "secret"):
            self.assertIn(f"te_pa_conn_d_{kind}", values)

    def test_the_quarter_tallies_inflow_and_fading(self):
        accrue = block(CORE_EFFECTS, "te_pa_accrue")
        self.assertIn("change_variable = { name = te_pa_conn_in_acc add = te_pa_conn_in_quarter }", accrue)
        self.assertIn("change_variable = { name = te_pa_conn_out_acc add = te_pa_conn_out_quarter }", accrue)
        # Fading is what makes the quarter add up: before, plus inflow, less after.
        out_q = all_values()["te_pa_conn_out_quarter"]
        self.assertIn("value = te_pa_v_conn", out_q)
        self.assertIn("add = te_pa_conn_in_quarter", out_q)
        self.assertIn("subtract = var:te_pa_conn_new", out_q)

    def test_the_year_moves_at_the_turn_and_reaches_the_row(self):
        tally = block(CORE_EFFECTS, "te_pa_tally_year")
        sync = block(CORE_EFFECTS, "te_pa_row_sync")
        for k in ("conn_in", "conn_out", "conn_spent", "conn_ev", "stand_ev"):
            with self.subTest(tally=k):
                self.assertIn(f"te_pa_tally_move = {{ K = {k} }}", tally)
                self.assertIn(f"FROM = te_pa_{k}_y TO = te_pa_r_{k} }}", sync)


class LedgerReplaceTest(unittest.TestCase):
    """§ 6.7: the ledger stops filling with routine money."""

    def test_patronage_and_campaign_lines_replace(self):
        line = block(POLITICS_EFFECTS, "te_pa_cm_line")
        self.assertIn("te_pa_ledger_add_replacing = { VERB = $VERB$ KNOWN = $KNOWN$ }", line)
        # pa7, the split: a new line (the plain writer, its replace cleared first) only where the line the writer
        # would rewrite names another second group (te_pa_cm_l_two_gap), so no line sums money two pairs were given.
        plain = line.index("te_pa_ledger_add = {")
        self.assertLess(line.index("te_pa_cm_l_two_gap > 0.5"), plain)
        self.assertLess(line.index("clear_saved_scope = te_pa_l_replace"), plain)
        self.assertEqual(line.count("te_pa_ledger_add = {"), 1)
        # The group is the line's target, so a firm that patronizes two groups keeps a line for each.
        self.assertIn("save_scope_as = te_pa_l_target", line)
        lines = block(POLITICS_EFFECTS, "te_pa_cm_lines")
        self.assertIn("te_pa_cm_line = { VERB = $OPEN$ KNOWN = 1", lines)
        self.assertIn("te_pa_cm_line = { VERB = $OPEN$ KNOWN = 0", lines)
        # The finder: the firm's newest entry of that verb, known flag and target.
        rep = block(LEDGER_EFFECTS, "te_pa_ledger_add_replacing")
        for needed in ("var:te_pa_l_verb ?= $VERB$", "var:te_pa_l_known ?= $KNOWN$",
                       "var:te_pa_l_actor ?= scope:te_pa_l_actor", "var:te_pa_l_target ?= scope:te_pa_l_target",
                       "order_by = te_pa_ledger_recency_order", "position = 0",
                       "save_scope_as = te_pa_l_replace", "te_pa_ledger_add = { VERB = $VERB$ KNOWN = $KNOWN$ }"):
            self.assertIn(needed, rep)
        self.assertLess(rep.index("clear_saved_scope = te_pa_l_replace"), rep.index("ordered_in_list"))
        # The one writer rewrites the found entry in place of a new one: the month to now, the size added, a new
        # sequence number; the probe counts it (a move the firm made), the view is rebuilt, scope:te_pa_l_new is left.
        add = block(LEDGER_EFFECTS, "te_pa_ledger_add")
        self.assertLess(add.index("te_aip_pa_ledger"), add.index("te_pa_ledger_write = yes"))
        add = block(LEDGER_EFFECTS, "te_pa_ledger_write")
        self.assertIn("\tif = {\n\t\tlimit = { NOT = { exists = scope:te_pa_l_replace } }\n\t\tcreate_container", add)
        m = re.search(r"\n\telse = \{\n(.*?)\n\t\}\n\tclear_saved_scope = te_pa_l_replace", add, re.S)
        self.assertIsNotNone(m, "the rewrite is its own branch beside the new entry's")
        rewrite = m.group(1)
        for needed in ("save_scope_as = te_pa_l_new", "name = te_pa_l_seq value = scope:te_pa_l_home.var:te_pa_ledger_seq",
                       "name = te_pa_l_month value = te_history_month_index",
                       "change_variable = { name = te_pa_l_size add = scope:te_pa_l_size }",
                       "te_pa_ledger_view_rebuild = yes"):
            self.assertIn(needed, rewrite)
        self.assertNotIn("create_container", rewrite)
        self.assertLess(add.index("change_variable = { name = te_pa_ledger_seq add = 1 }"),
                        add.index("exists = scope:te_pa_l_replace"))
        # Every other caller adds a line as before.
        others = []
        for path in (ROOT / "common").rglob("*.txt"):
            if "te_pa_ledger_add_replacing = {" in path.read_text(encoding="utf-8-sig"):
                others.append(path.name)
        # Issue #2160: an attack on a rival rewrites its newest line of the same verb and target.
        self.assertEqual(sorted(others), ["te_pa_ledger_effects.txt", "te_pa_politics_effects.txt",
                                          "te_pa_rivals_effects.txt"])


class SeamTest(unittest.TestCase):
    """The plan's seam table, read out of the plan itself: every row name it promises is written."""

    @staticmethod
    def seam_names():
        plan = read(PLAN)
        start = plan.index("### The seam: what Rules writes and Window reads")
        section = plan[start:plan.index("## Review Focus")]
        holdings = re.findall(r"`(\w+)`", re.search(r"Holdings `<h>`: (.*?)\.\n", section).group(1))
        rows, abroad = [], []
        for line in section.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 3 or not cells[0].startswith("`te_pa_"):
                continue
            firm = re.findall(r"`([\w<>]+)`", cells[0])
            copies = re.findall(r"`([\w<>]+)`", cells[1])
            lists = [t for t in re.findall(r"`(\w+)`", cells[2]) if not t.startswith("te_pa_")]
            firm_set = {f.removesuffix("_y") for f in firm}
            first = copies[0]
            names = [first]
            for short in copies[1:]:
                if not short.startswith("_"):
                    names.append(short)
                    continue
                # `_world` beside `te_pa_r_reach_tariff` is te_pa_r_reach_world; `_mkt_levels` beside
                # `te_pa_r_own_levels` is te_pa_r_mkt_levels: the one whose firm variable the row names.
                prefix = first.rsplit("_", 1)[0]
                for cand in (prefix + short, "te_pa_r" + short):
                    if "te_pa_" + cand.removeprefix("te_pa_r_") in firm_set:
                        names.append(cand)
                        break
                else:
                    raise AssertionError(f"cannot expand {short} beside {first}")
            for name in names:
                if "<h>" in name:
                    rows += [name.replace("<h>", h) for h in holdings]
                elif re.search(r"<(src|use|term|g)>", name):
                    rows += [re.sub(r"<\w+>", item, name) for item in lists]
                else:
                    rows.append(name)
        tail = section[section.index("copied to\nits Abroad row as") if "copied to\nits Abroad row as" in section
                       else section.index("Abroad row as"):]
        abroad = re.findall(r"`(te_pa_ab_\w+)`", tail.split("\n\n")[0])
        return rows, abroad

    def test_every_seam_field_is_written_by_row_sync(self):
        rows, abroad = self.seam_names()
        self.assertGreaterEqual(len(rows), 64)
        self.assertEqual(abroad, ["te_pa_ab_ceil", "te_pa_ab_price", "te_pa_ab_upk", "te_pa_ab_st"])
        for expect in ("te_pa_r_reach_world", "te_pa_r_mkt_levels", "te_pa_r_lab_st", "te_pa_r_inc_other",
                       "te_pa_r_out_abroad", "te_pa_r_conn_ev", "te_pa_r_bd_reach", "te_pa_r_hq_state",
                       "te_pa_r_n_inputs", "te_pa_r_n_survival"):
            self.assertIn(expect, rows)
        sync = block(CORE_EFFECTS, "te_pa_row_sync")
        for name in rows:
            with self.subTest(row=name):
                self.assertRegex(sync, rf"(TO|name) = {name} ")
        # an Abroad row's fields, and a concession's line on the state card, are filled by te_pa_ab_row_fill
        copy = block(ABROAD_EFFECTS, "te_pa_ab_row_fill")
        for name in abroad:
            with self.subTest(row=name):
                self.assertRegex(copy, rf"TO = {name} ")


class RowSecrecyTest(unittest.TestCase):
    """§ 4.6 on the new row fields: the firm's own variables stay true; the row copies only what the state knows."""

    STRENGTH = "common/scripted_effects/te_pa_strength_effects.txt"
    TRIGGERS = "common/scripted_triggers/te_pa_trust_triggers.txt"

    def test_row_tallies_keep_secrets(self):
        sync = block(CORE_EFFECTS, "te_pa_row_sync")
        tally = block(CORE_EFFECTS, "te_pa_tally_year")
        # Secret spending and a secret regulator's Connections are the firm's own tallies, on no row field.
        for k in ("out_secret", "conn_secret"):
            self.assertIn(f"te_pa_tally_move = {{ K = {k} }}", tally)
            self.assertNotIn(f"te_pa_{k}", sync)
        for folder in ("common", "gui", "localization"):
            for path in (ROOT / folder).rglob("*"):
                if path.suffix in (".txt", ".gui", ".yml"):
                    body = path.read_text(encoding="utf-8-sig")
                    self.assertNotRegex(body, r"te_pa_r_(out|conn)_secret", path.name)
        # The spends the state doesn't know of are secret.
        effects = {}
        for path in (ROOT / "common/scripted_effects").glob("te_pa_*.txt"):
            for name, _s, _e, body in blocks(path.read_text(encoding="utf-8-sig")):
                effects[name] = body
        for name, amount in (("te_pa_do_bribe", "te_pa_cn_bribe_cost_value"),
                             ("te_pa_do_cm_abroad", "te_pa_pr_cm_cost_value"),
                             ("te_pa_act_tech", "te_pa_spy_cost_value")):
            with self.subTest(spend=name):
                self.assertIn(f"te_pa_spend_funds = {{ AMOUNT = {amount} USE = secret }}", effects[name])
        self.assertIn("te_pa_spend_reclass = { AMOUNT = var:te_pa_cm_hidden FROM = camp TO = secret }",
                      effects["te_pa_campaign_spend"])
        sb = effects["te_pa_do_strikebreak"]
        secret_branch = sb[sb.index("te_pa_sb_secret_law = yes"):sb.index("VERB = 61 KNOWN = 0")]
        self.assertIn("te_pa_spend_reclass = { AMOUNT = var:te_pa_spend_amt FROM = labor TO = secret }", secret_branch)
        for name in ("te_pa_strength_step", "te_pa_strength_buy"):
            with self.subTest(holding=name):
                self.assertRegex(effects[name], r"limit = \{ te_pa_st_hidden = \{ H = \$H\$ \} \}\n\t+te_pa_spend_funds"
                                                r" = \{ AMOUNT = \S+ USE = secret \}")
        for name in ("te_pa_cn_strength_step", "te_pa_cn_strength_buy"):
            with self.subTest(concession=name):
                self.assertRegex(effects[name], r"limit = \{ scope:te_pa_cn_state = \{ te_pa_cn_is_quiet = \{ N = \$N\$ \} "
                                                r"\} \}\n\t+te_pa_spend_funds = \{ AMOUNT = \S+ USE = secret \}")
        hidden = block(self.TRIGGERS, "te_pa_st_hidden")
        self.assertIn("te_pa_st_hidden_$H$ = yes", hidden)
        # The mark is read by name in the one trigger that can be secret: a shared read of te_pa_$H$_known made
        # the game note four marks nothing sets as "used but never set" at every launch (log triage, 2026-11-29).
        self.assertNotIn("_known", hidden)
        self.assertIn("NOT = { var:te_pa_reg_known ?= 1 }", block(self.TRIGGERS, "te_pa_st_hidden_reg"))
        # pa7: a cartel is always known (what it can lack is proof), so it is never a secret holding: its upkeep and
        # points are open spending.
        for h in ("cartel", "press", "found", "town", "lab"):
            self.assertIn("always = no", block(self.TRIGGERS, f"te_pa_st_hidden_{h}"))
        # pa7: a cartel's rents show as rents on the row (it is always known); only a concession kept quietly's
        # privilege still shows as retained earnings.
        values = all_values()
        self.assertIn("FROM = te_pa_inc_rent_shown TO = te_pa_r_inc_rent }", sync)
        self.assertIn("FROM = te_pa_inc_ret_shown TO = te_pa_r_inc_ret }", sync)
        self.assertNotIn("FROM = te_pa_inc_rent_y TO", sync)
        self.assertNotIn("_known", values["te_pa_inc_rent_shown_value"])
        self.assertIn("value = te_pa_v_inc_rent_y", values["te_pa_inc_rent_shown_value"])
        ret = values["te_pa_inc_ret_shown_value"]
        for needed in ("value = te_pa_v_inc_ret_y", "add = te_pa_v_inc_conc_y", "subtract = te_pa_inc_conc_shown_value"):
            self.assertIn(needed, ret)
        self.assertNotIn("rent", ret)
        # Likewise the concessions' share from a concession kept quietly (te_pa_inc_conc_hid, the firm's own).
        self.assertIn("FROM = te_pa_inc_conc_shown TO = te_pa_r_inc_conc }", sync)
        self.assertIn("te_pa_tally_move = { K = inc_conc_hid }", tally)
        self.assertNotIn("te_pa_inc_conc_hid", sync)
        # The Concessions track's C3: the concessions' share is the privilege its hosts pay, and a quiet slot's sum
        # joins the hidden tally where it is paid (te_pa_cn_strength_step, test_private_actors_privilege.py).
        pay = effects["te_pa_cn_strength_step"]  # where a slot pays its privilege
        self.assertLess(pay.index("te_pa_cn_is_quiet = { N = $N$ }"),
                        pay.index("change_variable = { name = te_pa_inc_conc_hid_acc add = te_pa_cn_priv_paid_value }"))
        # The regulator's Connections never reach the row's spent while it is unknown: its capture, upkeep and points
        # go to the secret tally, and only a known regulator's to spent.
        self.assertIn("te_pa_conn_set = { TO = te_pa_conn_after_capture WHY = secret }", effects["te_pa_do_capture_reg"])
        for name in ("te_pa_strength_step", "te_pa_strength_buy_conn"):
            with self.subTest(regulator=name):
                body = effects[name]
                m = re.search(r"limit = \{ te_pa_st_hidden = \{ H = \$H\$ \} \}\n\t+te_pa_conn_set = \{ TO = (\w+) WHY = secret \}"
                              r"\n\t+\}\n\t+else = \{\n\t+te_pa_conn_set = \{ TO = (\w+) WHY = spent \}", body)
                self.assertIsNotNone(m)
                self.assertEqual(m.group(1), m.group(2))
                self.assertEqual(body.count("WHY = spent"), 1)
        # Boldness on the row is Boldness as the state can know it: the cn term from the concessions its home sees,
        # and the row's total from the row's terms.
        cn = values["te_pa_bd_cn_shown_value"]
        self.assertIn("te_pa_v_cn_yield_shown", cn)
        self.assertNotIn("te_pa_v_cn_yield ", cn + " ")
        tally_cn = effects["te_pa_cn_tally"]
        quiet = tally_cn.index("NOT = { scope:te_pa_cn_tally_state = { te_pa_cn_is_quiet = { N = $N$ } } }")
        self.assertGreater(tally_cn.index("change_variable = { name = te_pa_cn_yield_shown"), quiet)
        self.assertIn("FROM = te_pa_bd_cn_shown TO = te_pa_r_bd_cn }", sync)
        self.assertIn("FROM = te_pa_ladder_bold_shown TO = te_pa_r_ladder_bold }", sync)
        shown = values["te_pa_ladder_bold_shown_value"]
        self.assertEqual(re.findall(r"add = var:(te_pa_bd_\w+) \}", shown),
                         [f"te_pa_bd_{t}" if t != "cn" else "te_pa_bd_cn_shown" for t in TERMS])
        self.assertIn("min = 0", shown)
        self.assertIn("max = 100", shown)
        write = block(CORE_EFFECTS, "te_pa_bd_write")
        self.assertLess(write.index("name = te_pa_bd_cn_shown value = te_pa_bd_cn_shown_value"),
                        write.index("name = te_pa_ladder_bold_shown value = te_pa_ladder_bold_shown_value"))
        self.assertLess(write.index("name = te_pa_bd_reach value"),
                        write.index("name = te_pa_ladder_bold_shown value"))


class DuplicateReaderTest(unittest.TestCase):
    def test_patern_reader_is_defined_once(self):
        count = sum(len(re.findall(r"^te_pa_v_patern = ", p.read_text(encoding="utf-8-sig"), re.M))
                    for p in (ROOT / "common/script_values").glob("*.txt"))
        self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
