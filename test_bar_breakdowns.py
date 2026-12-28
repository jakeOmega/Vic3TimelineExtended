"""A script-set bar's hover lists why it moves, through monthly_progress lines the engine also adds to the bar.

So each such bar needs every line's text, lines that add up to the change script makes, and a weekly pulse that sets
the bar back (docs/guides/gui_modding_guide.md, gotcha 21). Resistance's two are held in test_resistance.py.
"""
import re
import unittest
from pathlib import Path

from test_proxy_war import _block, _read

ROOT = Path(__file__).resolve().parent
LOC = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))
RELIGION = _read("common/script_values/te_custom_religion_values.txt")
PROPERTY = _read("common/script_values/te_nz_values.txt")
HEIR = _read("common/script_values/heir_education_values.txt")
BARS = {
    "te_cr_readiness_bar": ("te_custom_religion_progress_bars.txt", "timeline_extended_journal_entries.txt",
                            "je_create_new_religion"),
    "te_nz_pressure_bar": ("te_nz_progress_bars.txt", "je_te_foreign_property.txt", "je_te_foreign_property"),
    "heir_education_progress_bar": ("heir_education_progress_bars.txt", "je_heir_education.txt", "je_heir_education"),
}


def _lines(bar):
    body = _block(_read(f"common/scripted_progress_bars/{BARS[bar][0]}"), bar)
    return re.findall(r'desc = "(\w+)"\s+value = owner\.(\w+)', body)


def _terms(text, name):
    return set(re.findall(r"(?:value|add) = ([a-z]\w+)$", _block(text, name), re.M))


class BreakdownTests(unittest.TestCase):
    def test_every_line_has_its_text(self):
        for bar in BARS:
            self.assertTrue(_lines(bar), bar)
            for desc, value in _lines(bar):
                with self.subTest(bar=bar, line=desc):
                    self.assertEqual(desc, f"{value}_tt")
                    self.assertRegex(LOC, rf"(?m)^ {desc}:")

    def test_the_bar_is_put_back_each_week(self):
        for bar, (_, entries, entry) in BARS.items():
            with self.subTest(bar=bar):
                weekly = _block(_read(f"common/journal_entries/{entries}"), entry).split("on_weekly_pulse = {")[1]
                self.assertIn(f"name = {bar}", weekly.split("on_monthly_pulse")[0])

    def test_readiness_lines_are_the_rate_s_terms(self):
        shown = {v for _, v in _lines("te_cr_readiness_bar")} - {"te_cr_b_limit"}
        read = {re.search(r"value = (te_cr_\w+)$", _block(RELIGION, v), re.M)[1] for v in shown}
        self.assertEqual(read, _terms(RELIGION, "te_cr_preach_rate"))

    def test_property_lines_are_the_demand_s_terms(self):
        shown = {v for _, v in _lines("te_nz_pressure_bar")} - {"te_nz_t_now", "te_nz_t_limit"}
        self.assertEqual(shown, _terms(PROPERTY, "te_nz_pressure_value"))

    def test_the_lesson_s_chance_is_the_pulse_s(self):
        chance = float(re.search(r"heir_ed_month_lesson = ([\d.]+)", HEIR)[1])
        entry = _block(_read("common/journal_entries/je_heir_education.txt"), "je_heir_education")
        focuses = re.findall(r"has_variable = (heir_ed_focus_\w+) \}\s+random_list = \{\s+(\d+) =", entry)
        self.assertEqual({f"heir_ed_b_{f[len('heir_ed_focus_'):]}" for f, _ in focuses},
                         {v for _, v in _lines("heir_education_progress_bar")})
        self.assertEqual({float(n) / 100 for _, n in focuses}, {chance})


if __name__ == "__main__":
    unittest.main()
