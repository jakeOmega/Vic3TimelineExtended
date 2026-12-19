"""A revolution's winner keeps its banking tools (Banking proposal item 3; civil-war audit F8).

The winner inherits the loser's variables but no modifiers, and every dashboard tool is a
modifier on je_banking_cycle. banking_revolution_effects.txt records each tool in force in a
country variable each month and, on the copy of the entry a winner inherits (its `immediate`
sets banking_tools_restore_pending), adds back each recorded tool the winner could hold.
These tests hold the lists to the tool roster, the gates to the law cleanups and the pulse to
its order.
"""

import re
import unittest
from pathlib import Path

from test_banking_overdraft_shed import field, parsed, tool_triggers

ROOT = Path(__file__).resolve().parent
EFFECTS = "common/scripted_effects/banking_revolution_effects.txt"
ENTRY = "common/journal_entries/je_banking.txt"
TIMED = {"banking_bank_holiday"}        # 90 days; the engine has no read of the time left


def calls(name, effect):
    """[(MODIFIER, GATE or None)] for each call of `effect` in the helper `name`."""
    out = []
    for key, _, val in parsed(EFFECTS)[name]:
        assert key == effect, key
        args = {k: v for k, _, v in val}
        out.append((args["MODIFIER"], args.get("GATE")))
    return out


def stripped_by(effect_name, path):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    body = re.search(rf"(?ms)^{effect_name} = \{{(.*?)^\}}", text).group(1)
    return set(re.findall(r"banking_strip_tool = \{ MODIFIER = (\w+)", body))


class RosterTest(unittest.TestCase):
    def test_every_tool_is_mirrored_but_the_timed_holiday(self):
        mirrored = [m for m, _ in calls("banking_tools_mirror_all", "banking_tool_mirror")]
        self.assertEqual(len(mirrored), len(set(mirrored)))
        self.assertEqual(set(mirrored), set(tool_triggers().values()) - TIMED)

    def test_every_mirrored_tool_can_be_restored(self):
        mirrored = {m for m, _ in calls("banking_tools_mirror_all", "banking_tool_mirror")}
        restored = [m for m, _ in calls("banking_tools_restore_all", "banking_tool_restore")]
        self.assertEqual(len(restored), len(set(restored)))
        self.assertEqual(set(restored), mirrored)

    def test_no_restored_tool_is_ever_put_on_for_a_time(self):
        restored = {m for m, _ in calls("banking_tools_restore_all", "banking_tool_restore")}
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("*.txt"):
                text = re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
                for m in re.finditer(r"name = (\w+)\s+(days|months|years) =", text):
                    self.assertNotIn(m.group(1), restored, f"{path.name}: a timed tool would come back in full")


class GateTest(unittest.TestCase):
    """A tool comes back only where a law change would have left it on."""

    def setUp(self):
        self.gates = dict(calls("banking_tools_restore_all", "banking_tool_restore"))

    def test_market_tools_need_a_market_economy(self):
        market = stripped_by("remove_banking_market_modifiers_effect", "common/scripted_effects/extra_effects.txt")
        for modifier in market - TIMED - {"banking_open_market_ops"}:
            with self.subTest(modifier=modifier):
                self.assertEqual(self.gates[modifier], "banking_is_market_economy")
        self.assertEqual(self.gates["banking_open_market_ops"], "banking_revolution_omo_allowed")

    def test_planning_and_cooperative_tools_need_their_economy(self):
        stripped = stripped_by("te_banking_economy_law_cleanup", "common/on_actions/extra_on_actions.txt")
        for modifier in stripped:
            with self.subTest(modifier=modifier):
                want = "banking_is_command_economy" if modifier.startswith("planning_") else "banking_is_cooperative_economy"
                self.assertEqual(self.gates[modifier], want)
        self.assertEqual({m for m, g in self.gates.items() if g != "banking_is_market_economy"
                          and g != "banking_revolution_omo_allowed"}, stripped)

    def test_omo_needs_the_money_the_law_cleanup_asks_for(self):
        text = (ROOT / "common/scripted_triggers/banking_policy_triggers.txt").read_text(encoding="utf-8-sig")
        body = re.search(r"(?ms)^banking_revolution_omo_allowed = \{(.*?)^\}", text).group(1)
        self.assertIn("banking_is_market_economy = yes", body)
        self.assertIn("modifier:country_can_create_unbacked_money_bool = yes", body)
        self.assertIn("te_mon_full_system = no", body)

    def test_a_restore_adds_only_a_tool_that_is_missing_and_charges_nothing(self):
        body = parsed(EFFECTS)["banking_tool_restore"]
        (key, _, val), = body
        self.assertEqual(key, "if")
        limit = re.sub(r"\s+", " ", str(field(val, "limit")))
        self.assertIn("banking_kept_$MODIFIER$", limit)
        self.assertIn("$GATE$", limit)
        self.assertIn("has_modifier", limit)
        effects = [k for k, _, _ in val if k != "limit"]
        self.assertEqual(effects, ["je:je_banking_cycle"])


class PulseTest(unittest.TestCase):
    def setUp(self):
        self.text = re.sub(r"#.*", "", (ROOT / ENTRY).read_text(encoding="utf-8-sig"))

    def test_immediate_marks_the_restore(self):
        immediate = re.search(r"(?ms)^\timmediate = \{(.*?)^\t\}", self.text).group(1)
        self.assertIn("set_variable = banking_tools_restore_pending", immediate)

    def test_the_pulse_restores_or_mirrors_before_anything_else(self):
        flat = re.sub(r"\s+", " ", self.text)
        self.assertIn("else = { banking_tools_revolution_monthly = yes banking_cycle_bank_holiday_reopen = yes", flat)
        monthly = re.sub(r"\s+", " ", str(parsed(EFFECTS)["banking_tools_revolution_monthly"]))
        # Restore or mirror, never both: an add is not visible to a has_modifier in the same block.
        self.assertRegex(monthly, r"\('if', '=', \[\('limit', '=', \[\('has_variable', '=', 'banking_tools_restore_pending'\)\]\), "
                                  r"\('banking_tools_restore_all', '=', 'yes'\), "
                                  r"\('remove_variable', '=', 'banking_tools_restore_pending'\)\]\), "
                                  r"\('else', '=', \[\('banking_tools_mirror_all', '=', 'yes'\)\]\)")

    def test_each_helper_has_one_caller(self):
        everything = "".join(re.sub(r"#.*", "", p.read_text(encoding="utf-8-sig"))
                             for p in sorted((ROOT / "common").rglob("*.txt")))
        for name in ("banking_tools_mirror_all", "banking_tools_restore_all"):
            with self.subTest(name=name):
                self.assertEqual(len(re.findall(rf"\b{name} = yes", everything)), 1)


if __name__ == "__main__":
    unittest.main()
