"""The Frontier AI Race (docs/systems/mod_systems/frontier_ai.md).

`Month` is a Python twin of the monthly count. It reads its figures from
common/script_values/te_fai_values.txt, so a retune moves it too, and the tests hold the pace and the
order the design states (docs/superpowers/specs/2026-12-24-frontier-ai-risk-design.md, section 2):
racing reaches an activation worth trying first and may lose control on the way, Balanced is close behind
and safe, Safety First is last with no gap at all.

Run: python3 -m pytest test_te_fai.py -q
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VALUES = ROOT / "common/script_values/te_fai_values.txt"
TRIGGERS = ROOT / "common/scripted_triggers/te_fai_triggers.txt"
EFFECTS = ROOT / "common/scripted_effects/te_fai_effects.txt"
ENTRY = ROOT / "common/journal_entries/je_frontier_ai.txt"
MODIFIERS = ROOT / "common/static_modifiers/te_fai_modifiers.txt"
LAWS = ROOT / "common/laws/te_frontier_ai_laws.txt"
LOC_DIR = ROOT / "localization/english"

RACE, BALANCED, SAFETY, PAUSE = range(4)
BUTTONS = ("race", "balanced", "safety", "pause")
LAW_LINES = {
    "law_private_ai_labs": "private",
    "law_national_ai_licensing": "licensing",
    "law_state_ai_monopoly": "monopoly",
    "law_international_ai_oversight": "oversight",
    "law_open_weights": "open",
}


def code(path: Path) -> str:
    text = path.read_text(encoding="utf-8-sig")
    return "\n".join(line.split("#", 1)[0] for line in text.splitlines())


def block(text: str, name: str) -> str:
    """The body of the top-level `name = { ... }`."""
    match = re.search(r"^%s = \{" % re.escape(name), text, re.M)
    if match is None:
        raise AssertionError("no block %s" % name)
    depth, start = 1, match.end()
    for at in range(start, len(text)):
        depth += {"{": 1, "}": -1}.get(text[at], 0)
        if depth == 0:
            return text[start:at]
    raise AssertionError("unclosed block %s" % name)


def bare(text: str, name: str) -> float:
    return float(re.search(r"^%s = ([-\d.]+)" % name, text, re.M).group(1))


def loc() -> dict[str, str]:
    out = {}
    for path in LOC_DIR.glob("*_l_english.yml"):
        for match in re.finditer(r'^ ([\w.]+):\d* "(.*)"', path.read_text(encoding="utf-8-sig"), re.M):
            if "te_fai" in match.group(1) or "frontier_ai" in match.group(1):
                out[match.group(1)] = match.group(2)
    return out


def posture_table(text: str, name: str) -> list[float]:
    body = block(text, name)
    default = float(re.search(r"value = ([\d.]+)", body).group(1))
    table = [default] * 4
    for posture, value in re.findall(r"te_fai_posture \?= (\d) \}\s*value = ([\d.]+)", body):
        table[int(posture)] = float(value)
    return table


def law_table(text: str, name: str) -> dict[str, float]:
    table = dict.fromkeys(LAW_LINES, 1.0)
    for law, value in re.findall(r"law_type:(\w+) \}\s*value = ([\d.]+)", block(text, name)):
        table[law] = float(value)
    return table


class Month:
    """One country with the most compute, alone in the world, after Artificial General Intelligence."""

    def __init__(self, law: str) -> None:
        text = code(VALUES)
        self.rate = bare(text, "te_fai_rate")
        self.effort_cap = posture_table(text, "te_fai_effort_cap")
        self.effort_ctl = posture_table(text, "te_fai_effort_ctl")
        self.law_cap = law_table(text, "te_fai_law_cap")[law]
        self.law_ctl = law_table(text, "te_fai_law_ctl")[law]
        self.cap = self.ctl = 0.0

    @property
    def gap(self) -> float:
        return max(0.0, self.cap - self.ctl)

    def step(self, posture: int) -> None:
        cap_gain = self.rate * self.effort_cap[posture] * self.law_cap
        ctl_gain = self.rate * self.effort_ctl[posture] * self.law_ctl * (0.5 + self.cap / 100)
        ceiling = min(100.0, self.cap + 5)
        if self.cap < 100:
            self.cap = min(100.0, self.cap + cap_gain)
        if self.ctl < ceiling:
            self.ctl = min(ceiling, self.ctl + ctl_gain)


def run(law: str, posture: int, gap_wanted: float) -> tuple[float, float, float]:
    """Years to capability 100, the gap then, and years until the gap is under `gap_wanted` (Pause from 100)."""
    month, count = Month(law), 0
    at_100 = gap_at_100 = None
    while count < 1200:
        month.step(posture if month.cap < 100 else PAUSE)
        count += 1
        if month.cap >= 100:
            if at_100 is None:
                at_100, gap_at_100 = count / 12, month.gap
            if month.gap <= gap_wanted:
                return at_100, gap_at_100, count / 12
    raise AssertionError("never got there")


class PaceTest(unittest.TestCase):
    LICENSING = "law_national_ai_licensing"

    def test_the_designs_table(self):
        for posture, years, gap in ((RACE, 13.9, 72), (BALANCED, 18.6, 26), (SAFETY, 25.3, 0)):
            with self.subTest(posture=BUTTONS[posture]):
                at_100, gap_at_100, _ = run(self.LICENSING, posture, 100)
                self.assertAlmostEqual(at_100, years, delta=0.3)
                self.assertAlmostEqual(gap_at_100, gap, delta=2)

    def test_racing_gets_there_first_and_safety_last(self):
        """An even chance is a gap of 30, a 90% chance one of 14."""
        for gap in (30, 14):
            years = [run(self.LICENSING, posture, gap)[2] for posture in (RACE, BALANCED, SAFETY)]
            self.assertEqual(years, sorted(years))
            self.assertLess(years[0] + 0.5, years[1])

    def test_balanced_gap_by_law(self):
        for law, gap in (("law_private_ai_labs", 58), ("law_state_ai_monopoly", 45), ("law_open_weights", 23),
                         ("law_international_ai_oversight", 0)):
            with self.subTest(law=law):
                self.assertAlmostEqual(run(law, BALANCED, 100)[1], gap, delta=2)

    def test_flicking_between_race_and_pause_gains_nothing(self):
        """Holding the gap under 10 by hand is no faster than Balanced to a safe activation."""
        month, count = Month(self.LICENSING), 0
        while month.cap < 100 or month.gap > 10:
            month.step(RACE if month.gap < 9 and month.cap < 100 else PAUSE)
            count += 1
        self.assertGreater(count / 12, run(self.LICENSING, BALANCED, 10)[2] - 0.5)


class ScriptTest(unittest.TestCase):
    def test_the_switch_is_one_trigger(self):
        self.assertRegex(block(code(TRIGGERS), "te_fai_on"), r"^\s*always = (no|yes)\s*$")

    def test_off_means_off(self):
        """The count, the entry and its end all read the switch, and cleaning up happens outside its gate."""
        triggers = code(TRIGGERS)
        self.assertIn("te_fai_on = yes", block(triggers, "te_fai_runs"))
        self.assertIn("te_fai_on = yes", block(triggers, "te_fai_has_program"))
        entry = code(ENTRY)
        self.assertEqual(entry.count("te_fai_has_program = yes") >= 3, True)
        self.assertRegex(entry, r"NOT = \{ te_fai_on = yes \}")
        self.assertNotIn("disable_evaluation", entry)
        monthly = block(code(EFFECTS), "te_fai_monthly")
        self.assertRegex(monthly, r"NOT = \{ te_fai_on = yes \}\s*\}\s*te_fai_clear = yes")

    def test_rebels_are_not_counted(self):
        self.assertIn("NOT = { is_revolutionary = yes }", block(code(TRIGGERS), "te_fai_runs"))

    def test_clearing_takes_every_country_variable(self):
        effects = code(EFFECTS)
        cleared = set(re.findall(r"remove_variable = (\w+)", block(effects, "te_fai_clear")))
        written = set(re.findall(r"set_variable = \{ name = (te_fai_\w+)", effects))
        self.assertEqual(written - cleared - {"te_fai_cap_new", "te_fai_ctl_new"}, set())

    def test_the_entry_declares_every_modifier(self):
        declared = set(re.findall(r"modifier = (te_fai_\w+)", code(ENTRY)))
        self.assertEqual(declared, set(re.findall(r"^(te_fai_\w+) = \{", code(MODIFIERS), re.M)))


class TextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loc = loc()
        cls.values = code(VALUES)

    def test_posture_lines_quote_the_script(self):
        cap = posture_table(self.values, "te_fai_effort_cap")
        ctl = posture_table(self.values, "te_fai_effort_ctl")
        for posture, name in enumerate(BUTTONS):
            line = self.loc["te_fai_set_%s_tt" % name]
            self.assertIn("Capability effort: #v %d%%#!" % round(cap[posture] * 100), line)
            self.assertIn("Control effort: #v %d%%#!" % round(ctl[posture] * 100), line)

    def test_law_lines_quote_the_script(self):
        cap, ctl = law_table(self.values, "te_fai_law_cap"), law_table(self.values, "te_fai_law_ctl")
        laws = code(LAWS)
        for law, key in LAW_LINES.items():
            with self.subTest(law=law):
                self.assertIn("custom_tooltip = te_fai_law_%s_tt" % key, block(laws, law))
                quoted = sorted(int(n) for n in re.findall(r"#v (\d+)%#!", self.loc["te_fai_law_%s_tt" % key]))
                self.assertEqual(quoted, sorted(round(abs(f - 1) * 100) for f in (cap[law], ctl[law]) if f != 1))


if __name__ == "__main__":
    unittest.main()
