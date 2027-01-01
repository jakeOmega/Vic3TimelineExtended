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
EVENTS = ROOT / "events/te_fai_events.txt"
EFFECTS = ROOT / "common/scripted_effects/te_fai_effects.txt"
ENTRY = ROOT / "common/journal_entries/je_frontier_ai.txt"
MODIFIERS = ROOT / "common/static_modifiers/te_fai_modifiers.txt"
BUTTONS_FILE = ROOT / "common/scripted_buttons/te_fai_buttons.txt"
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
    def test_it_is_off_and_so_is_its_rule(self):
        """Off since 2026-12-25. On again, the switch reads the rule against its disabled setting, for older saves."""
        self.assertRegex(block(code(TRIGGERS), "te_fai_on"), r"^\s*always = no\s*$")
        self.assertNotIn("te_frontier_ai", code(ROOT / "common/game_rules/extra_game_rules.txt"))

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
        self.assertEqual(written - cleared - {"te_fai_cap_new", "te_fai_ctl_new", "te_fai_roll"}, set())

    def test_the_entry_declares_every_modifier(self):
        """All but the one an incident's option adds for two years."""
        declared = set(re.findall(r"modifier = (te_fai_\w+)", code(ENTRY)))
        self.assertEqual(declared | {"te_fai_release_halted"},
                         set(re.findall(r"^(te_fai_\w+) = \{", code(MODIFIERS), re.M)))

    def test_nobody_loses_control_unwarned(self):
        """The critical warning comes first, then six months, and the month's roll precedes the warnings."""
        may_lose = block(code(TRIGGERS), "te_fai_can_lose_control")
        self.assertIn("var:te_fai_warned ?= 2", may_lose)
        self.assertIn("NOT = { has_variable = te_fai_grace }", may_lose)
        effects = code(EFFECTS)
        month = block(effects, "te_fai_risk_month")
        self.assertLess(month.index("te_fai_lose_control = yes"), month.index("te_fai_warnings = yes"))
        self.assertRegex(block(effects, "te_fai_warnings"), r"te_fai_grace value = 6 ")
        # The warning's own month counts one off, so the entry adds it back: six months, then five.
        self.assertRegex(block(code(VALUES), "te_fai_grace_left"), r"value = var:te_fai_grace\s+add = 1")

    def test_events_go_to_players_only(self):
        """Every send outside the button and the cover-up's follow-up sits behind is_player."""
        text = code(EFFECTS)
        sent = set(re.findall(r"id = (te_fai_events\.\d+)", text + code(BUTTONS_FILE)))
        self.assertEqual(sent, set(re.findall(r"^(te_fai_events\.\d+) = \{", code(EVENTS), re.M)))
        for match in re.finditer(r"trigger_event = \{ id = (te_fai_events\.\d+)", text):
            if match.group(1) == "te_fai_events.5":
                continue
            with self.subTest(event=match.group(1)):
                self.assertIn("is_player = yes", text[:match.start()][-420:])

    def test_waits_are_counted_in_months(self):
        """A revolution's winner inherits the variable; whether its `days` still run out there is unread."""
        effects = code(EFFECTS)
        timed = set(re.findall(r"set_variable = \{ name = (te_fai_\w+) value = yes days", effects))
        self.assertEqual(timed, {"te_fai_was_administered"})
        month = block(effects, "te_fai_monthly")
        for name in ("te_fai_ai_wait", "te_fai_grace", "te_fai_help_asked"):
            with self.subTest(name=name):
                self.assertGreater(month.index("te_fai_tick = { V = %s }" % name),
                                   month.index("te_fai_risk_month = yes"))

    def test_the_spillover_waits_for_the_software_maximum(self):
        """Compute read in the loop that builds te_fai_w_software makes a small country look like the largest."""
        world = block(code(EFFECTS), "te_fai_world_update")
        first, second = world.split("every_country = {")[1:]
        self.assertIn("name = te_fai_w_software value = var:te_fai_software", first)
        self.assertNotIn("te_fai_compute", first)
        self.assertIn("name = te_fai_w_spill value = te_fai_compute", second)

    def test_ready_means_able_to_activate(self):
        """A country in a crisis, or done, keeps capability 100 and is no rival at the switch."""
        world = block(code(EFFECTS), "te_fai_world_update")
        self.assertRegex(world, r"te_fai_can_activate = yes \}\s*change_global_variable = \{ name = te_fai_w_ready")

    def test_an_advantage_ends_with_its_holder(self):
        world = block(code(EFFECTS), "te_fai_world_update")
        self.assertRegex(world, r"any_country = \{\s*is_country_alive = yes\s*var:te_fai_use \?= 2")

    def test_a_halted_release_never_stacks(self):
        effects = code(EFFECTS)
        for name in ("te_fai_incident_study", "te_fai_clear"):
            self.assertIn("remove_modifier = te_fai_release_halted", block(effects, name))
        self.assertIn("add_modifier = { name = te_fai_release_halted", block(effects, "te_fai_incident"))

    def test_an_event_closes_when_its_question_is_gone(self):
        events = code(EVENTS)
        for number, gone in ((1, "te_fai_can_set_posture"), (2, "te_fai_can_set_posture"),
                             (3, "te_fai_can_set_posture"), (4, "te_fai_can_set_posture"),
                             (6, "te_fai_can_set_posture"), (7, "te_fai_can_set_posture"),
                             (10, "te_fai_can_activate"), (31, "te_fai_spread")):
            with self.subTest(event=number):
                body = block(events, "te_fai_events.%d" % number)
                self.assertIn(gone, body.split("cancellation_trigger = {")[1].split("option = {")[0])


def crisis_months(gap: float, ctl: float, automation: float, answer: str) -> int | None:
    """Months until spread is 0, or None if it reaches 100 or lasts twenty years."""
    text = code(VALUES)
    pressure = 2 + 3 * automation
    change = -float(re.search(r"subtract = ([\d.]+)", block(text, "te_fai_spread_change_%s" % answer)).group(1))
    spread, cap = min(60.0, 30 + gap / 2), ctl + gap
    for month in range(1, 241):
        spread += pressure - ctl / 50 + change
        if spread <= 0:
            return month
        if spread >= 100:
            return None
        ctl = min(100.0, cap + 5, ctl + 0.6 * (0.5 + cap / 100))
    return None


class AbroadTest(unittest.TestCase):
    ARTICLE = ROOT / "common/treaty_articles/127_ai_safety_accord.txt"

    def test_the_accord_quotes_the_script(self):
        text, line = code(VALUES), loc_line("te_fai_safety_accord_effects_desc")
        for name, quoted in (("te_fai_accord_cap", "10% slower"), ("te_fai_accord_ctl", "25% faster")):
            factor = float(re.findall(r"value = ([\d.]+)", block(text, name))[-1])
            self.assertEqual(round(abs(factor - 1) * 100), int(quoted.split("%")[0]))
            self.assertIn(quoted, line)

    def test_an_accord_is_safer_and_slower(self):
        text = code(VALUES)
        for name in ("te_fai_cap_gain", "te_fai_ctl_gain"):
            self.assertIn("multiply = te_fai_accord_" + name[7:10], block(text, name))

    def test_the_accord_closes_race(self):
        self.assertIn("NOT = { te_fai_race_is_closed = yes }", block(code(BUTTONS_FILE), "te_fai_race_button"))
        self.assertIn("NOT = { te_fai_race_is_closed = yes }", block(code(TRIGGERS), "te_fai_ai_wants_race"))
        self.assertRegex(block(code(EFFECTS), "te_fai_accord_month"), r"te_fai_accord_months value = 6")

    def test_an_accord_counts_only_with_a_partner_half_as_capable(self):
        triggers = code(TRIGGERS)
        self.assertEqual(block(triggers, "te_fai_has_accord").count("te_fai_accord_counts_for = { SELF = scope:te_fai_accord_self }"), 2)
        self.assertIn("multiply = te_fai_accord_min_share", block(triggers, "te_fai_accord_counts_for"))
        self.assertIn("te_fai_accord_min_share = 0.5", code(VALUES))
        self.assertIn("at least half as much", loc_line("te_fai_safety_accord_effects_desc"))

    def test_the_entry_says_whether_an_accord_counts(self):
        for status in ("danger", "grace", "follower", "leader", "ready"):
            self.assertIn("GetCustom('te_fai_accord_line')", loc_line("je_frontier_ai_status_" + status))
        line = block(code(ROOT / "common/customizable_localization/te_fai_custom_loc.txt"), "te_fai_accord_line")
        self.assertLess(line.index("te_fai_has_accord"), line.index("te_fai_holds_accord"))
        self.assertRegex(block(code(EFFECTS), "te_fai_monthly"),
                         r"te_fai_posture value = 1 \}\s*if = \{\s*limit = \{ is_player = yes \}\s*"
                         r"post_notification = te_fai_race_closed_notice")

    def test_the_article_is_behind_the_switch(self):
        article = block(code(self.ARTICLE), "te_fai_safety_accord")
        self.assertRegex(article, r"visible = \{\s*te_fai_on = yes")
        self.assertRegex(article, r"requirement_to_maintain = \{\s*trigger = \{[^}]*te_fai_on = yes")

    def test_help_figures(self):
        effect = block(code(EFFECTS), "te_fai_send_help")
        self.assertIn("var:te_fai_helpers < 6", effect)
        self.assertIn("te_fai_grant_control = { A = 3 }", effect)
        self.assertIn("rises by #v 3#!", loc_line("te_fai_send_help_tt"))


def loc_line(key: str) -> str:
    for path in LOC_DIR.glob("*_l_english.yml"):
        match = re.search(r'^ %s:\d* "(.*)"' % re.escape(key), path.read_text(encoding="utf-8-sig"), re.M)
        if match:
            return match.group(1)
    raise AssertionError("no text for %s" % key)


class CrisisTest(unittest.TestCase):
    def test_the_twin_reads_like_the_script(self):
        text = code(VALUES)
        self.assertRegex(block(text, "te_fai_spread_start"), r"te_fai_gap\s+divide = 2\s+add = 30\s+max = 60")
        self.assertRegex(block(text, "te_fai_spread_pressure"), r"value = 2\s[\s\S]*multiply = 3[\s\S]*divide = 50")

    def test_shutting_down_always_ends_it(self):
        self.assertLessEqual(crisis_months(72, 28, 1.0, "shut"), 24)
        self.assertLessEqual(crisis_months(72, 28, 0.0, "shut"), 12)

    def test_calling_for_help_beats_containing_quietly(self):
        quiet, helped = (crisis_months(50, 50, 0.1, answer) for answer in ("quiet", "help"))
        self.assertIsNotNone(helped)
        self.assertTrue(quiet is None or quiet > helped)

    def test_the_activation_chance(self):
        body = " ".join(block(code(VALUES), "te_fai_activation_chance").split())
        self.assertEqual(body, "value = te_fai_gap subtract = 10 multiply = -2.5 add = 100 min = 0 max = 100")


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

    def test_event_lines_quote_the_script(self):
        effects = code(EFFECTS)
        study = block(effects, "te_fai_incident_study")
        self.assertIn("subtract = 6", study)
        self.assertIn("te_fai_grant_control = { A = 2 }", study)
        self.assertIn("falls by #v 6#!", self.loc["te_fai_incident_study_tt"])
        self.assertIn("rises by #v 2#!", self.loc["te_fai_incident_study_tt"])
        self.assertIn("chance = 40", block(effects, "te_fai_incident_hush"))
        self.assertIn("#v 40%#!", self.loc["te_fai_incident_hush_tt"])
        for key, points in re.findall(r"text = (te_fai_\w+_tt)\s+te_fai_add_alarm = \{ A = (\d+) \}", code(EVENTS)):
            with self.subTest(key=key):
                self.assertIn("rises by #v %s#!" % points, self.loc[key])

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
