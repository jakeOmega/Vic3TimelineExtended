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
MESSAGES = _read("common/messages/extra_messages.txt")
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))


class PopupSettingTests(unittest.TestCase):
    NO_POPUP = {"debris"}  # a notification unless switched off (te_satellite_effects.txt)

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
                                                         + [(key, n) for key in self.NO_POPUP for n in (1, 2)]))


if __name__ == "__main__":
    unittest.main()
