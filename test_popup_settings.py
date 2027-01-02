"""Popup settings (docs/systems/mod_systems/popup_settings.md): every kind an effect tells of has its row, its three
choices, its message and its words."""
import re
import unittest
from pathlib import Path

from test_proxy_war import _block, _read

ROOT = Path(__file__).resolve().parent
SCRIPT = "\n".join(p.read_text(encoding="utf-8-sig") for folder in ("common/scripted_effects", "events")
                   for p in sorted((ROOT / folder).glob("*.txt")))
CALLS = re.findall(r"te_pop_tell = \{ KEY = (\w+) EVENT = ([\w.]+) NOTICE = (\w+) \}", SCRIPT)
TRIGGERS = _read("common/scripted_triggers/te_popup_setting_triggers.txt")
VALUES = _read("common/script_values/te_popup_setting_values.txt")
SGUIS = _read("common/scripted_guis/te_popup_setting_sguis.txt")
WINDOW = _read("gui/te_popup_settings.gui")
MESSAGES = _read("common/messages/extra_messages.txt") + _read("common/messages/te_io_messages.txt")
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))


class PopupSettingTests(unittest.TestCase):
    # Notifications: one in the feed unless changed (te_satellite_effects.txt, te_io_effects.txt).
    NO_POPUP = {"debris": (1, 2), "io_votes": (0, 1, 2)}

    # Standing answers in place of an event (te_nz_answers_alone): one button a code.
    ANSWERS = {"nz_notice": (0, 1, 2, 3), "nz_claim": (0, 1, 2), "nz_large": (0, 1)}

    def test_every_call_names_its_kind(self):
        self.assertEqual(len(CALLS), SCRIPT.count("te_pop_tell = { KEY"))
        self.assertTrue(CALLS)

    def test_each_kind_is_whole(self):
        for key, event, notice in CALLS:
            with self.subTest(kind=key):
                self.assertIn(f"te_pop_shows_{key} = yes", _block(TRIGGERS, "te_pop_any"))
                self.assertIn(f"add = var:te_pop_{key}", _block(VALUES, f"te_pop_now_{key}"))
                self.assertIn(f"te_pop_shows_{key} = yes", _block(SGUIS, f"te_pop_row_{key}_sgui"))
                self.assertIn(f"'te_pop_row_{key}_sgui'", WINDOW)
                self.assertRegex(MESSAGES, rf"(?m)^{notice} = \{{")
                for name in (f"te_pop_name_{key}", f"te_pop_name_{key}_tt", f"notification_{notice}_name",
                             f"notification_{notice}_desc", f"notification_{notice}_tooltip"):
                    self.assertRegex(LOC, rf"(?m)^ {name}:0 ")
                self.assertRegex(SCRIPT, rf"(?m)^{re.escape(event)} = \{{")

    def test_each_button_writes_the_choice_it_shows(self):
        writes = {}
        for op, name, value in re.findall(
                r"scope:op = (\d+) \}\s*(?:remove_variable = te_pop_(?=\w)|set_variable = \{ name = te_pop_)(\w+)"
                r"(?: value = (\d) \})?", SGUIS):
            writes[op] = (name, int(value or (name in self.NO_POPUP)))
        shows = {op: (name, int(value)) for op, name, value in re.findall(
            r"'\(CFixedPoint\)(\d+)' \) \)\.End \)\]\"\s*down = \"\[EqualTo_CFixedPoint\( "
            r"GetPlayer\.MakeScope\.ScriptValue\('te_pop_now_(\w+)'\), '\(CFixedPoint\)(\d)'", WINDOW)}
        self.assertEqual(writes, shows)
        self.assertEqual(sorted(writes.values()), sorted([(key, n) for key in {call[0] for call in CALLS} for n in range(3)]
                                                         + [(key, n) for key, codes in (self.NO_POPUP | self.ANSWERS).items() for n in codes]))

    def test_the_end_of_a_vote_comes_as_chosen(self):
        tell = _block(_read("common/scripted_effects/te_io_effects.txt"), "te_io_tell_vote")
        self.assertRegex(tell, r"te_pop_now_io_votes = 0 \}\s*te_io_tell = \{ MSG = te_io_msg_\$HOW\$_toast \}")
        self.assertRegex(tell, r"te_pop_now_io_votes = 1 \}\s*te_io_tell = \{ MSG = te_io_msg_\$HOW\$ \}")
        messages = _read("common/messages/te_io_messages.txt")
        for how in ("carried", "failed"):
            self.assertIn("notification_type = feed", _block(messages, f"te_io_msg_{how}"))
            self.assertIn("notification_type = toast", _block(messages, f"te_io_msg_{how}_toast"))


if __name__ == "__main__":
    unittest.main()
