"""The 1946 start's five scripted wars end by their own script, beside the main mod's cease-fire lines: one of the two
countries is marked as each war opens, and land that changes hands at an ending changes hands once."""
import re
import unittest
from pathlib import Path

EFFECTS = Path(__file__).resolve().parent / "companions" / "late_start_1946" / "common" / "scripted_effects"
TEXT = "\n".join(re.sub(r"#.*", "", p.read_text(encoding="utf-8-sig")) for p in sorted(EFFECTS.glob("*.txt")))


def block(name: str) -> str:
    return re.search(rf"(?ms)^{name} = \{{\n(.*?)^\}}", TEXT)[1]


class OwnLinesTest(unittest.TestCase):
    def test_each_scripted_war_marks_a_side(self):
        opened = ("te_vietnam_open_play", "te_meaf46_open_play", "te_asia46_kashmir_open_war", "te_china_1946_open_play",
                  "te_ecw_korea_open_play")
        wars = {war for name in opened for war in re.findall(r"type = (dp_te_\w+_war)\b", block(name))}
        self.assertEqual(wars, set(re.findall(r"type = (dp_te_\w+_war)\b", TEXT)))
        for name in opened:
            self.assertIn("name = te_cfl_own_script value = 1 days = ", block(name), name)

    def test_land_changes_hands_once(self):
        for name in ("te_china_1946_take_held", "te_ecw_korea_take_held"):
            body = block(name)
            self.assertLess(body.index("remove_variable = "), body.index("set_state_owner"), name)


if __name__ == "__main__":
    unittest.main()
