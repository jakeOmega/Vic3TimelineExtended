# -*- coding: utf-8 -*-
"""The intervention budget follows a press while the game is paused (2026-12-11).

The engine works ``modifier:country_banking_intervention_max_add`` out again only once a day has passed, so a
paused player who switched tools on and off saw the same points free, and the same buttons open, until they
unpaused (read in game, build 5d5748a40: three tools on, 5 points held, the budget still "2 used, 6 free").
``has_modifier`` sees a switch as soon as its effect ends. So a player's gates and the Budget cell read
``banking_points_free``, which counts the grants less the tools ``has_modifier`` finds (``banking_points_held``).

The count restates what the modifiers say, and the engine would report nothing if the two parted. So:

* every line of the budget under ``common/`` is in ``banking_points_held`` (a cost) or in the total's list (a
  grant, ``test_banking_layout.BudgetPointsTest``), and each cost is counted at its figure, in the scope it is put on;
* a modifier that holds points is put on once and unscaled, because ``has_modifier`` can't tell one copy from two;
* over many sets of laws and tools it comes to the sum the engine reaches a day later;
* every tool's gate asks it for that tool's own cost, and nothing in the gates reads the sum;
* with the sum frozen, as it is on a paused game, a press closes the gates it no longer leaves room for, and a
  lift opens them again;
* the overdraft chain goes by the same figure, so it never lifts a tool the gates let a player buy;
* the free figure's tooltip owns up to the engine's total under it while the two differ.
"""

import itertools
import random
import re
import unittest
from pathlib import Path

from test_banking_overdraft_shed import POINTS, Bank, Index, Pulse, field, parsed, point_holders, tool_triggers
from test_monetary_union_leader import substitute
from test_banking_tool_roster import _switch_on_tools

ROOT = Path(__file__).resolve().parent
VALUES = "common/script_values/extra_script_values.txt"
GATES = "common/scripted_triggers/banking_policy_triggers.txt"
CYCLE = "common/scripted_effects/banking_cycle_effects.txt"
CRASH_RESPONSE = "apply_banking_crash_softening_option_effect"     # INTERVENTION = the modifier it puts on
LAWS = ("law_unregulated_banking", "law_free_mutual_banking", "law_universal_banking_light_prudence",
        "law_prudential_narrow_banking", "law_directed_credit_development_banks", "law_state_owned_banking",
        "law_central_bank_independence")


def cost_lines():
    """{owner: cost} for every negative line of the budget under common/, whatever kind of thing carries it."""
    out = {}
    for path in sorted((ROOT / "common").rglob("*.txt")):
        text = path.read_text(encoding="utf-8-sig")
        if POINTS not in text:
            continue
        text = re.sub(r"#.*", "", text)
        for m in re.finditer(rf"(?<![:\w]){POINTS}\s*=\s*(-[\d.]+)", text):
            owner = re.findall(r"(?m)^([\w:.]+)\s*=\s*\{", text[:m.start()])[-1]
            out[owner] = out.get(owner, 0) - float(m.group(1))
    return out


def adds():
    """(modifier, the blocks around it, the add's other fields, the statements before it) for every place common/
    or events/ puts on a modifier that holds points, CRASH_RESPONSE's followed from each call."""
    holders, out = set(point_holders()), []

    def walk(body, trail):
        for i, (key, _, val) in enumerate(body):
            if key == "add_modifier":
                fields = {k: v for k, _, v in val} if isinstance(val, list) else {"name": val}
                name = fields.pop("name")
                if name in holders:
                    out.append((name, trail, fields, body[:i]))
            elif key == CRASH_RESPONSE and isinstance(val, list):
                walk(substitute(parsed(CYCLE)[key], {k: v for k, _, v in val}), trail + (key,))
            elif isinstance(val, list):
                walk(val, trail + (key,))

    names = re.compile(r"\b(?:" + "|".join(sorted(holders)) + r")\b")
    for folder in ("common", "events"):
        for path in sorted((ROOT / folder).rglob("*.txt")):
            text = re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
            if names.search(text) and ("add_modifier" in text or CRASH_RESPONSE in text):
                for top, body in parsed(str(path.relative_to(ROOT))).items():
                    if isinstance(body, list):
                        walk(body, (top,))
    return out


def held_rows():
    """({modifier: cost} on the journal entry, {modifier: cost} on the country) from banking_points_held."""
    entry, own = {}, {}

    def rows(body, into):
        for key, _, val in body:
            assert key == "if", key
            (limit, _, test), (sub, _, cost) = val
            assert (limit, sub) == ("limit", "add"), val
            (has, _, modifier), = test
            assert has == "has_modifier" and modifier not in into, test
            into[modifier] = float(cost)

    body = parsed(VALUES)["banking_points_held"]
    assert body[0] == ("value", "=", "0"), body[0]
    guard = body[1]
    assert guard[0] == "if" and field(guard[2], "limit") == [("has_journal_entry", "=", "je_banking_cycle")], guard
    rows(field(guard[2], "je:je_banking_cycle"), entry)
    rows(body[2:], own)
    return entry, own


class Paused(Pulse):
    """A country whose game is paused: every ``modifier:`` sum stays as it was, ``has_modifier`` is live."""

    def __init__(self):
        super().__init__(stale_has_modifier=False)

    def pause(self, bank):
        self.opening = (bank.entry.copy(), bank.own.copy())

    def free(self, bank):
        return self.number("banking_points_free", bank, bank)

    def opens(self, bank, cost):
        """Does a gate that asks for `cost` points pass?"""
        return self.check([("banking_points_free", ">=", str(cost))], bank, bank)


class HeldTest(unittest.TestCase):
    def test_every_modifier_that_holds_points_is_counted_at_its_cost(self):
        entry, own = held_rows()
        self.assertEqual({**entry, **own}, cost_lines())
        self.assertEqual(cost_lines(), point_holders())     # ...and every one of them is a static modifier
        self.assertEqual(set(entry) & set(own), set())

    def test_each_is_looked_for_where_it_is_put(self):
        # A tool sits on the banking entry, a crash intervention on the country; has_modifier sees only its scope.
        entry, own = held_rows()
        self.assertEqual(set(entry), set(tool_triggers().values()) & set(point_holders()))
        self.assertEqual(set(_switch_on_tools().values()) - set(entry), set())
        found = {False: set(), True: set()}
        for name, trail, _, _ in adds():
            found["je:je_banking_cycle" in trail].add(name)
        self.assertEqual((found[True], found[False]), (set(entry), set(own)))

    def test_each_is_put_on_once_and_unscaled(self):
        # has_modifier sees one copy where the engine's sum has two, and a multiplier not at all.
        entry, own = held_rows()
        places = adds()
        switch_on = {"banking_effect_" + tool: modifier for tool, modifier in _switch_on_tools().items()}
        self.assertGreaterEqual(len(places), len(entry) + len(own))
        for name, trail, fields, before in places:
            with self.subTest(modifier=name, where=trail[0]):
                self.assertLessEqual(set(fields), {"days"})
                if name in own:
                    self.assertEqual(before[-1], ("hidden_effect", "=", [
                        ("remove_modifier_if_exists_effect", "=", [("MODIFIER", "=", name)])]))
                else:               # a tool goes on only by its own switch-on, which OneCopyTests holds to one copy
                    self.assertEqual(switch_on.get(trail[0]), name)

    def test_no_other_helper_is_handed_a_modifier_that_holds_points(self):
        # adds() sees an add that names the modifier; one behind a helper's $NAME$ would pass it by.
        names = "|".join(sorted(point_holders()))
        held = re.compile(rf"[A-Z_]\s*=\s*(?:{names})\b")
        call = re.compile(rf"(\w+)\s*=\s*\{{[^{{}}]*\b[A-Z_]+\s*=\s*(?:{names})\b")
        handed = set()
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                text = re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
                if held.search(text):      # the next search is slow, and finds nothing in a file that names none
                    handed |= set(call.findall(text))
        effects = Index("common/scripted_effects")

        def can_add(name, seen):
            """Does the helper, or one it calls, hold an add_modifier at all?"""
            found, queue = False, [effects[name]]
            seen.add(name)
            while queue:
                for key, _, val in queue.pop():
                    found |= key == "add_modifier" or (key in effects and key not in seen and can_add(key, seen))
                    if isinstance(val, list):
                        queue.append(val)
            return found

        self.assertIn("banking_strip_tool", handed)
        # banking_tool_restore puts a revolution's winner's tools back, only where the entry lacks the
        # modifier (test_banking_revolution_tools.py), so it never makes a second copy.
        self.assertEqual({name for name in handed if name in effects and can_add(name, set())},
                         {"banking_tool_restore"})

    def test_the_count_comes_to_the_engines_sum(self):
        s, rng = Paused(), random.Random(20261211)
        entry, own = held_rows()
        grants = ("te_mon_union_banking_union", "te_mon_union_issuer_bank")
        for law, _ in itertools.product(LAWS, range(40)):
            bank = Bank({law}, rng.sample(sorted(entry), rng.randint(0, 6)))
            bank.own.update(rng.sample(sorted(own), rng.randint(0, min(2, len(own)))))
            bank.entry.update(rng.sample(grants, rng.randint(0, 2)))
            bank.vars["te_mon_union_issuer_bank_applied"] = 1     # one point a copy, as the modifier's own line
            s.pause(bank)
            with self.subTest(law=law, entry=dict(bank.entry), own=dict(bank.own)):
                self.assertEqual(s.free(bank), s.budget(bank))

    def test_the_ai_reads_the_engines_sum(self):
        # It presses on a running game's tick, never on a paused one.
        s, bank = Paused(), Bank({"law_prudential_narrow_banking"}, [], ai=True)
        s.pause(bank)
        bank.entry["banking_moral_suasion"] = 1
        self.assertEqual(s.free(bank), 8)
        bank.ai = False
        self.assertEqual(s.free(bank), 7)


class GateTest(unittest.TestCase):
    def test_each_gate_asks_for_its_own_tools_cost(self):
        costs, gates = point_holders(), parsed(GATES)
        tools = _switch_on_tools()
        self.assertEqual(len(tools), 38)
        for tool, modifier in tools.items():
            asks = [(op, val) for key, _, body in gates["banking_possible_" + tool] if key == "custom_tooltip"
                    for name, op, val in body if name == "banking_points_free"]
            with self.subTest(tool=tool):
                self.assertEqual(asks, [(">=", f"{costs[modifier]:g}")])

    def test_no_gate_reads_the_sum(self):
        text = re.sub(r"#.*", "", (ROOT / GATES).read_text(encoding="utf-8-sig"))
        self.assertNotIn("modifier:" + POINTS, text)

    def test_the_budget_cell_shows_the_gates_figure(self):
        self.assertEqual(parsed(VALUES)["banking_display_points_free"], [("value", "=", "banking_points_free")])
        note = parsed("common/scripted_guis/banking_dashboard_scripted_gui.txt")["banking_dash_no_points_free"]
        self.assertIn(("banking_display_points_free", "<=", "0"), field(note, "is_shown"))

    def test_the_tooltip_owns_up_to_a_total_that_trails(self):
        # GetValueWithBreakdownFor prints the engine's sum, so the note over it shows while the two differ.
        entry = parsed("common/customizable_localization/banking_dash_custom_loc.txt")["banking_dash_budget_total_note"]
        trails, agrees = [body for key, _, body in entry if key == "text"]
        self.assertEqual(field(trails, "trigger"), [("OR", "=", [("banking_points_free", "<", "modifier:" + POINTS),
                                                                ("banking_points_free", ">", "modifier:" + POINTS)])])
        self.assertEqual(field(trails, "localization_key"), "banking_dash_budget_total_behind")
        self.assertEqual(agrees, [("localization_key", "=", "banking_dash_empty")])
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in sorted((ROOT / "localization/english").rglob("*.yml")))
        self.assertRegex(loc, r"(?m)^ banking_dash_budget_total_behind:")
        tip = re.search(r'(?m)^ banking_dash_budget_free_tt:\d* "(.*)"', loc).group(1)
        self.assertIn("[Country.GetCustom('banking_dash_budget_total_note')]"
                      f"[Country.GetModifier.GetValueWithBreakdownFor('{POINTS}')]", tip)


class PausedTest(unittest.TestCase):
    """Prudential Banking with a National Bank: 8 points."""

    def setUp(self):
        self.s = Paused()
        self.bank = Bank({"law_prudential_narrow_banking"}, [])
        self.s.pause(self.bank)

    def used(self):
        return self.s.number("banking_display_points_used", self.bank, self.bank)

    def test_a_press_closes_what_it_leaves_no_room_for(self):
        self.assertEqual((self.s.free(self.bank), self.used()), (8, 0))
        self.bank.entry["banking_expand_deposit_guarantee"] = 1     # 4
        self.assertTrue(self.s.opens(self.bank, 4))
        self.bank.entry["banking_raise_margin_requirements"] = 1    # 2
        self.assertFalse(self.s.opens(self.bank, 4))
        self.assertTrue(self.s.opens(self.bank, 2))
        self.bank.entry["banking_reserve_requirements"] = 1         # 2
        self.assertEqual((self.s.free(self.bank), self.used()), (0, 8))
        self.assertFalse(self.s.opens(self.bank, 1))

    def test_a_lift_opens_them_again(self):
        self.bank.entry.update(["banking_expand_deposit_guarantee", "banking_bank_holiday", "banking_reserve_requirements"])
        self.s.pause(self.bank)
        self.assertFalse(self.s.opens(self.bank, 1))
        del self.bank.entry["banking_bank_holiday"]
        self.assertTrue(self.s.opens(self.bank, 2))
        self.assertFalse(self.s.opens(self.bank, 3))


class OverdraftTest(unittest.TestCase):
    """The monthly overdraft check and the gates must not go by different figures (review of PR #2557)."""

    def swapped(self, ai):
        """Universal Banking with a National Bank, 5 points, holding 7. The Guarantee (4) is lifted and Reserve
        Requirements (2) bought the day before the pulse: balanced, on a sum that still reads the overdraft."""
        bank = Bank({"law_universal_banking_light_prudence"},
                    ["banking_expand_deposit_guarantee", "banking_bail_in_regime"], ai=ai)
        before = (bank.entry.copy(), bank.own.copy())
        del bank.entry["banking_expand_deposit_guarantee"]
        bank.entry["banking_reserve_requirements"] = 1
        s = Pulse(stale_has_modifier=False)
        self.assertEqual(s.budget(bank), 0)
        s.pulse(bank, trailing=before)
        return bank

    def test_a_player_keeps_what_the_gates_let_them_buy(self):
        bank = self.swapped(ai=False)
        self.assertEqual(sorted(bank.entry), ["banking_bail_in_regime", "banking_reserve_requirements"])
        self.assertEqual(bank.notices, [])

    def test_the_model_can_show_the_fault(self):
        # The same swap read off the sum, as the AI's chain does and a player's did: the new tool goes.
        self.assertEqual(sorted(self.swapped(ai=True).entry), ["banking_bail_in_regime"])

    def test_a_players_overdraft_is_still_worked_off(self):
        bank = Bank({"law_unregulated_banking"}, ["banking_moral_suasion", "banking_reserve_requirements"])
        s = Pulse(stale_has_modifier=False)
        self.assertEqual(s.budget(bank), -1)
        s.pulse(bank)
        self.assertEqual((sorted(bank.entry), s.budget(bank)), (["banking_reserve_requirements"], 0))
        s.pulse(bank)
        self.assertEqual(sorted(bank.entry), ["banking_reserve_requirements"])


if __name__ == "__main__":
    unittest.main()
