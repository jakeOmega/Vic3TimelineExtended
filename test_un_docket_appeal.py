"""An Appeal to the Assembly (un_events.2) only reaches a country that can act on it.

In 1.9.0 a weak case against a country outside the UN (a revolt at 7 out of 100) was
offered to a member whose only option was "It is not our quarrel".
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CAN_ACT = "un_docket_appeal_can_act = yes"
PASSES = {"un_events.2.e", "un_events.2.g"}


def _script(rel):
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    return re.sub(r"#[^\n]*", "", text)


def _blocks(text, name):
    """The body of every `name = { ... }` in text."""
    out = []
    for m in re.finditer(r"(?<![\w.:])" + re.escape(name) + r"\s*\??=\s*\{", text):
        depth, i = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        out.append(text[m.end():i - 1])
    return out


class AppealReachesOnlyThoseWhoCanAct(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.triggers = _script("common/scripted_triggers/un_docket_triggers.txt")
        cls.effects = _script("common/scripted_effects/un_docket_effects.txt")
        cls.event = _blocks(_script("events/un_events.txt"), "un_events.2")[0]

    def test_can_act_is_exactly_the_acting_options(self):
        gates = set()
        for option in _blocks(self.event, "option"):
            name = re.search(r"\bname\s*=\s*(\S+)", option).group(1)
            if name in PASSES:
                continue
            trigger = _blocks(option, "trigger")[0].strip()
            self.assertRegex(trigger, r"^un_docket_appeal_may_\w+ = yes$", name)
            gates.add(trigger)
        self.assertEqual(len(gates), 4)
        either = _blocks(_blocks(self.triggers, "un_docket_appeal_can_act")[0], "OR")[0]
        self.assertEqual({line.strip() for line in either.splitlines() if line.strip()}, gates)

    def test_both_offers_and_the_event_ask_it(self):
        self.assertIn(CAN_ACT, _blocks(self.triggers, "un_docket_appeal_second")[0])
        self.assertIn(CAN_ACT, _blocks(_blocks(self.effects, "un_docket_raise_appeal")[0], "limit")[0])
        before_options = self.event[:self.event.index("immediate = {")]
        self.assertIn(CAN_ACT, before_options)


if __name__ == "__main__":
    unittest.main()
