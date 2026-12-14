"""Private Actors, second pass: Funds are the firm's own money (spec
docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.1; plan
docs/superpowers/plans/2026-11-28-private-actors-second-pass.md Task R3).

What is pinned here:

- a firm keeps back part of its dividends each quarter, and that sum leaves the home investment pool then: floored
  at 0, capped at what the pool holds and at the room under the cap, 0 once private ownership has ended, and nothing
  debited at the cap (Review Focus 4);
- spending lowers Funds and touches nothing else; every pound a firm gains goes through te_pa_income, which names its
  source, and only it, the spend and the record's start write te_pa_funds;
- the retained sum is credited in two parts (retained earnings, the cartel's rents) that add up to it, and the
  half-income limit on buying reads what was credited; a concession's privilege is the host's, paid at its quarter
  (the Concessions track, C3: test_private_actors_privilege.py);
- the relief line and a compensation pay the firm from the treasury, with no leg through the pool;
- the Levy on Rents moves half the rents the cartel added from the firm to the treasury;
- the year's tallies move to their _y copies at the firm's turn and onto the row;
- no text calls Funds a claim; the self-check funds_retained has its play-test row.

Run: .venv/bin/python -m pytest test_private_actors_funds.py -q
"""

import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"
ACTIONS_EFFECTS = "common/scripted_effects/te_pa_actions_effects.txt"
ACTIONS_VALUES = "common/script_values/te_pa_actions_values.txt"
RELIEF_EFFECTS = "common/scripted_effects/te_pa_relief_effects.txt"
PROTECT_EFFECTS = "common/scripted_effects/te_pa_protect_effects.txt"
STRENGTH_VALUES = "common/script_values/te_pa_strength_values.txt"
DEBUG_EFFECTS = "common/scripted_effects/te_pa_debug_effects.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"

# "dues": a movement actor's, new money (the chassis S2, te_pa_ma_quarter_one; tallied on its record alone). "ca": a
# container actor's own income by its type, new money too (Phase 1's container host, te_pa_ca_quarter_one).
SOURCES = ("ret", "rent", "conc", "relief", "other", "trade", "dues", "ca")
# "rival": what a firm spends pressing its rivals openly (issue #2160, test_private_actors_rivals.py).
USES = ("points", "upkeep", "found", "camp", "tech", "labor", "abroad", "other", "rival")


def read(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse(rel) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + read(rel) + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (_op, value) in part.items():
                yield key, value


def walk(node):
    for key, value in items(node):
        yield key, value
        if isinstance(value, (dict, list)):
            yield from walk(value)


def block(rel: str, name: str) -> str:
    """The body of the top-level `name = { … }` block in the file `rel`."""
    text = read(rel)
    m = re.search(rf"^{re.escape(name)} = \{{", text, re.M)
    if not m:
        raise AssertionError(f"no {name} block in {rel}")
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[m.end():i]
        i += 1


def code(body: str) -> str:
    """The body without its comments."""
    return "\n".join(line.split("#", 1)[0] for line in body.splitlines())


def te_pa_effects() -> dict:
    out = {}
    for path in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")):
        out.update(parse(path.relative_to(ROOT)))
    return out


class SpendTest(unittest.TestCase):
    def test_spending_never_touches_the_pool(self):
        body = code(block(TRUST_EFFECTS, "te_pa_spend_funds"))
        self.assertNotIn("add_investment_pool", body)
        self.assertNotIn("investment_pool", body)
        self.assertIn("set_variable = { name = te_pa_funds value = te_pa_funds_after_spend }", body)
        self.assertIn("change_variable = { name = te_pa_out_$USE$_acc add = var:te_pa_spend_amt }", body)
        # the old debit's value goes with it
        self.assertNotIn("te_pa_spend_pool_hit", read("common/script_values/te_pa_trust_values.txt"))


class IncomeTest(unittest.TestCase):
    def test_funds_rise_only_through_income(self):
        # Every write of te_pa_funds, by the top-level effect that makes it and the value written: the record's start
        # (0, then its starting capital through te_pa_income), the one income effect and the one spend.
        found = set()
        for path in sorted((ROOT / "common").rglob("*.txt")):
            text = path.read_text(encoding="utf-8-sig", errors="replace")
            if "te_pa_funds" not in text:
                continue
            for top, (_op, body) in parse(path.relative_to(ROOT)).items():
                for key, value in walk(body):
                    if key in ("set_variable", "change_variable") and isinstance(value, (dict, list)):
                        fields = dict(items(value))
                        if fields.get("name") == "te_pa_funds":
                            found.add((top, key, fields.get("value", fields.get("add", fields.get("subtract")))))
        self.assertEqual(found, {
            ("te_pa_make_record", "set_variable", "0"),
            ("te_pa_income", "set_variable", "te_pa_funds_after_income"),
            ("te_pa_spend_funds", "set_variable", "te_pa_funds_after_spend"),
            # The actor chassis S4 (§ 7.4): a movement actor's record starts as a firm's does (0, then its starting
            # capital through te_pa_income), and a record given back from its country's mirror takes the Funds it had
            # when its movement went: a restore, not income.
            ("te_pa_ma_attach", "set_variable", "0"),
            ("te_pa_gen_ma_mirror_read", "set_variable", "scope:te_pa_home.var:te_pa_mam_funds_$MV$"),
            # Phase 1's container host: a container actor's record starts as a firm's does (te_pa_ca_effects.txt).
            ("te_pa_ca_make", "set_variable", "0"),
        })
        after = dict(items(parse(CORE_VALUES)["te_pa_funds_after_income"][1]))
        self.assertEqual((after["value"], after["add"]), ("te_pa_v_funds", "var:te_pa_inc_amt"))

    def test_income_names_its_source_and_tallies_it(self):
        body = code(block(TRUST_EFFECTS, "te_pa_income"))
        self.assertIn("set_variable = { name = te_pa_inc_amt value = $AMOUNT$ }", body)
        self.assertIn("change_variable = { name = te_pa_inc_$SRC$_acc add = var:te_pa_inc_amt }", body)
        self.assertIn("has_variable = te_pa_inc_amt", body)
        self.assertNotIn("investment_pool", body)
        calls = []
        for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
            calls += re.findall(r"te_pa_income = \{ AMOUNT = (\S+) SRC = (\w+) \}", code(read(path.relative_to(ROOT))))
        self.assertTrue(calls)
        self.assertLessEqual({src for _a, src in calls}, set(SOURCES))
        # nothing calls it with any other shape
        bare = sum(len(re.findall(r"te_pa_income = \{", code(read(p.relative_to(ROOT)))))
                   for p in sorted((ROOT / "common").rglob("te_pa_*.txt")))
        self.assertEqual(bare, len(calls) + 1)  # the calls, and the definition

    def test_the_record_starts_with_capital_and_no_pool_debit(self):
        record = code(block(CORE_EFFECTS, "te_pa_make_record"))
        self.assertIn("set_variable = { name = te_pa_funds value = 0 }", record)
        self.assertIn("te_pa_income = { AMOUNT = te_pa_funds_starting SRC = other }", record)
        self.assertLess(record.index("name = te_pa_levels value"), record.index("te_pa_income = {"))
        self.assertNotIn("investment_pool", record)


class RetainTest(unittest.TestCase):
    def test_retained_earnings_come_out_of_the_pool(self):
        # Review Focus 4: what the pool gave, floored at 0, capped at what it holds and at the room under the cap,
        # 0 under te_pa_private_ownership_ended, and nothing debited at the cap.
        self.assertIn("te_pa_retain_quarter = yes", block(CORE_EFFECTS, "te_pa_accrue"))
        self.assertNotIn("te_pa_funds_after_quarter", read(CORE_VALUES))
        value = code(block(CORE_VALUES, "te_pa_retain_value"))
        for part in ("value = te_pa_funds_quarter", "max = te_pa_funds_room", "max = te_pa_owner_pool_value",
                     "te_pa_private_ownership_ended = yes"):
            self.assertIn(part, value)
        self.assertLess(value.index("te_pa_private_ownership_ended"), value.rindex("min = 0"))
        self.assertTrue(value.rstrip().endswith("min = 0"))
        room = code(block(CORE_VALUES, "te_pa_funds_room"))
        self.assertIn("value = te_pa_funds_cap", room)
        self.assertIn("subtract = te_pa_v_funds", room)
        self.assertIn("min = 0", room)
        pool = code(block(CORE_VALUES, "te_pa_owner_pool_value"))
        self.assertIn("owner = { add = investment_pool }", pool)
        retain = code(block(CORE_EFFECTS, "te_pa_retain_quarter"))
        self.assertIn("set_variable = { name = te_pa_ret_q value = te_pa_retain_value }", retain)
        # the debit sits behind a sum above 0 (none at the cap), staged on the firm and copied to the owner through
        # a saved scope's variable, never a saved scope value
        guard = retain.index("var:te_pa_ret_q > 0")
        debit = retain.index("add_investment_pool = te_pa_retain_pool_hit")
        self.assertLess(guard, debit)
        self.assertIn("set_variable = { name = te_pa_ret_amt value = scope:te_pa_ret_firm.var:te_pa_ret_q }", retain)
        self.assertNotIn("save_scope_value_as", retain)
        hit = dict(items(parse(CORE_VALUES)["te_pa_retain_pool_hit"][1]))
        self.assertEqual(hit["value"], "var:te_pa_ret_amt")
        self.assertEqual(hit["multiply"], "-1")
        self.assertEqual(hit["max"], "0")
        self.assertIn("investment_pool", str(hit["min"]))
        # credited after the debit, the same sum in two parts (the concessions' multiplier went with C3)
        credits = re.findall(r"te_pa_income = \{ AMOUNT = (\S+) SRC = (\w+) \}", retain)
        self.assertEqual(credits, [("te_pa_ret_rent_value", "rent"), ("te_pa_ret_own_value", "ret")])
        self.assertLess(debit, retain.index("te_pa_income = {"))

    def test_the_two_parts_add_up_to_the_sum(self):
        own = code(block(CORE_VALUES, "te_pa_ret_own_value"))
        self.assertIn("value = te_pa_v_ret_q", own)
        self.assertIn("subtract = te_pa_ret_rent_value", own)
        self.assertNotIn("conc", own)
        rent = code(block(CORE_VALUES, "te_pa_ret_rent_value"))
        self.assertIn("te_pa_cartel_funds_factor", rent)
        self.assertNotIn("divide", rent.split("multiply", 1)[0])
        # the arithmetic: rent = q (c-1)/c, own = the rest = q / c
        for c in (1.0, 1.3, 2.0):
            q = 100.0
            rent = q * (c - 1) / c
            self.assertAlmostEqual(q - rent, q / c)

    def test_buying_reads_what_was_credited(self):
        income = code(block(STRENGTH_VALUES, "te_pa_st_income_quarter"))
        self.assertIn("value = te_pa_v_ret_q", income)
        self.assertNotIn("te_pa_funds_quarter", income)
        reader = code(block(CORE_VALUES, "te_pa_v_ret_q"))
        self.assertIn("has_variable = te_pa_ret_q", reader)


class OutsideMoneyTest(unittest.TestCase):
    def test_relief_and_compensation_skip_the_pool(self):
        for rel, name, src in ((RELIEF_EFFECTS, "te_pa_relief_credit", "relief"),
                               (PROTECT_EFFECTS, "te_pa_pp_compensated", "other")):
            body = code(block(rel, name))
            self.assertNotIn("add_investment_pool", body, name)
            self.assertRegex(body, r"te_pa_income = \{ AMOUNT = \S+ SRC = %s \}" % src, name)
        self.assertNotIn("add_investment_pool", code(read(RELIEF_EFFECTS)))
        self.assertNotIn("add_investment_pool", code(read(PROTECT_EFFECTS)))
        # the treasury still pays: a panic's two years at once, and a compensation
        self.assertIn("add_treasury = te_pa_rl_treasury_hit", block(RELIEF_EFFECTS, "te_pa_relief_line_grant"))
        self.assertIn("add_treasury = te_pa_pp_comp_treasury", block(PROTECT_EFFECTS, "te_pa_pp_compensated"))
        # and the relief line's payment still raises the cap for the quarter after (te_pa_rl_cap_due)
        credit = code(block(RELIEF_EFFECTS, "te_pa_relief_credit"))
        self.assertIn("change_variable = { name = te_pa_rl_cap_due add = var:te_pa_rl_credit }", credit)
        self.assertIn("add = te_pa_rl_cap_raise_value", block(CORE_VALUES, "te_pa_funds_cap"))

    def test_the_levy_goes_to_the_treasury(self):
        levy = code(block(CORE_EFFECTS, "te_pa_quarter"))
        spend = levy.index("te_pa_spend_funds = { AMOUNT = te_pa_levy_quarter_value USE = other }")
        stage = levy.index("set_variable = { name = te_pa_levy_take value = scope:te_pa_levy_firm.var:te_pa_spend_amt }")
        pay = levy.index("add_treasury = var:te_pa_levy_take")
        self.assertLess(spend, stage)
        self.assertLess(stage, pay)
        self.assertNotIn("investment_pool", levy)
        values = read(ACTIONS_VALUES)
        self.assertNotIn("te_pa_levy_take_value", values)
        quarter = code(block(ACTIONS_VALUES, "te_pa_levy_quarter_value"))
        # the privileges spec (§ 4.4, call 28): the share of a quarter's rents at the firm's rate, held to its Funds,
        # so a firm at its Funds capacity, which keeps nothing back, still pays
        self.assertIn("value = te_pa_funds_quarter multiply = { value = te_pa_cartel_funds_factor subtract = 1 "
                      "divide = te_pa_cartel_funds_factor }", re.sub(r"\s+", " ", quarter))
        self.assertIn("multiply = te_pa_levy_share", quarter)
        self.assertIn("max = te_pa_v_funds", quarter)
        self.assertIn("set_variable = { name = te_pa_rent_q value = te_pa_ret_rent_value }",
                      code(block(CORE_EFFECTS, "te_pa_retain_quarter")))


class TallyTest(unittest.TestCase):
    def test_the_year_moves_at_the_turn(self):
        turn = code(block(CORE_EFFECTS, "te_pa_turn"))
        self.assertIn("te_pa_tally_year = yes", turn)
        self.assertLess(turn.index("te_pa_strength_rollover = yes"), turn.index("te_pa_tally_year = yes"))
        self.assertLess(turn.index("te_pa_tally_year = yes"), turn.rindex("te_pa_row_sync = yes"))
        tally = code(block(CORE_EFFECTS, "te_pa_tally_year"))
        for src in SOURCES:
            self.assertIn(f"te_pa_tally_move = {{ K = inc_{src} }}", tally)
        for use in USES:
            self.assertIn(f"te_pa_tally_move = {{ K = out_{use} }}", tally)
        move = code(block(CORE_EFFECTS, "te_pa_tally_move"))
        self.assertIn("set_variable = { name = te_pa_$K$_y value = var:te_pa_$K$_acc }", move)
        self.assertIn("set_variable = { name = te_pa_$K$_acc value = 0 }", move)

    def test_the_row_carries_the_year(self):
        sync = code(block(CORE_EFFECTS, "te_pa_row_sync"))
        # Phase 1's container host: a container actor's own income is copied in its own branch (te_pa_ca_row_copy)
        ca_copy = code(block("common/scripted_effects/te_pa_ca_effects.txt", "te_pa_ca_row_copy"))
        for src in SOURCES:
            # A secret cartel's rents show as retained earnings (test_private_actors_scales.py, the row's secrecy).
            frm = f"te_pa_inc_{src}_shown" if src in ("ret", "rent", "conc") else f"te_pa_inc_{src}_y"
            self.assertIn(f"te_pa_copy_from = {{ FIRM = te_pa_sync_firm FROM = {frm} TO = te_pa_r_inc_{src} }}",
                          ca_copy if src == "ca" else sync)
        for use in USES:
            self.assertIn(f"te_pa_copy_from = {{ FIRM = te_pa_sync_firm FROM = te_pa_out_{use}_y TO = te_pa_r_out_{use} }}",
                          sync)


class TextTest(unittest.TestCase):
    def test_no_text_calls_funds_a_claim(self):
        for path in sorted((ROOT / "localization/english").glob("*.yml")):
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                m = re.match(r"^ (te_pa_\w+):\d* \"(.*)\"$", line)
                if m:
                    self.assertNotIn("claim on", m.group(2).lower(), m.group(1))

    def test_the_funds_texts_say_what_funds_are(self):
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        # the hover on the firm's Funds gives its own figures; the term's concept says what Funds are
        for key in ("te_pa_how_currencies", "concept_te_pa_funds_desc"):
            line = re.search(rf"^ {key}:\d* \"(.*)\"$", loc, re.M).group(1)
            self.assertIn("own money", line, key)
            self.assertIn("kept back", line, key)
            self.assertNotIn("—", line, key)
        # nothing tells the player that a spend, the levy or the relief line moves the pool
        for key in ("te_pa_det_levy_tt", "te_pa_sa_levy_does_tt", "te_pa_det_relief_tt", "te_pa_relief_line_tt",
                    "te_pa_det_money_tt"):
            line = re.search(rf"^ {key}:\d* \"(.*)\"$", loc, re.M).group(1)
            self.assertNotIn("concept_investment_pool", line, key)


class SelfCheckTest(unittest.TestCase):
    def test_funds_retained_reads_the_pool_around_the_debit(self):
        retain = code(block(CORE_EFFECTS, "te_pa_retain_quarter"))
        arm, debit, check = (retain.index("NOT = { has_global_variable = te_pa_sc_fr_done }"),
                             retain.index("add_investment_pool = te_pa_retain_pool_hit"),
                             retain.index("remove_variable = te_pa_sc_fr_armed"))
        self.assertLess(arm, debit)
        self.assertLess(debit, check)
        debug = read(DEBUG_EFFECTS) + read(CORE_EFFECTS)  # the read sits in the quarter, beside its debit
        self.assertIn("TE_SELF_CHECK OK funds_retained", debug)
        self.assertIn("TE_SELF_CHECK BROKEN funds_retained", debug)
        armed = code(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_retain_quarter"))
        self.assertIn("te_pa_sc_retain_min", armed)
        self.assertIn("NOT = { has_global_variable = te_pa_sc_fr_done }", armed)
        self.assertIn("funds_retained", read(PLAYTEST))


if __name__ == "__main__":
    unittest.main()
