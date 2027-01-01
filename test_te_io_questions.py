"""The questions of the age that the Church's councils settle (docs/systems/mod_systems/catholic_church.md)."""
import random
import re
import unittest

from test_te_io_pope import EVENTS, GUI, LOC, block, code

EFFECTS = code("common/scripted_effects/te_io_question_effects.txt")
VALUES = code("common/script_values/te_io_question_values.txt")
TRIGGERS = code("common/scripted_triggers/te_io_question_triggers.txt")
CUSTOM = code("common/customizable_localization/te_io_question_custom_loc.txt")
IDEOLOGIES = code("common/ideologies/te_io_question_ideologies.txt")
MODIFIERS = code("common/static_modifiers/te_io_question_modifiers.txt")
CHURCH = code("common/scripted_effects/te_io_church_effects.txt")
QUESTIONS = re.findall(r"te_io_qu_watch = \{ Q = (\d+) \}", block(EFFECTS, "te_io_qu_month"))
ANSWERS = (("yes", 1), ("no", 2))


class TestEveryQuestionIsWhole(unittest.TestCase):
    """What a new question needs. te_io_qu_month's list is the roster: add a line there, and this names the rest."""

    def test_script(self):
        self.assertEqual(QUESTIONS, [str(n) for n in range(1, len(QUESTIONS) + 1)])
        for q in QUESTIONS:
            with self.subTest(question=q):
                block(TRIGGERS, f"te_io_qu_opens_{q}")
                self.assertIn(f"var:te_io_qu_id = {q}\n", block(TRIGGERS, "te_io_qu_row_dear"))
                block(VALUES, f"te_io_qu_home_{q}")
                block(VALUES, f"te_io_qu_st_{q}")
                self.assertIn(f"value = te_io_qu_home_{q}\n", block(VALUES, "te_io_qu_home"))
                self.assertIn(f"add = te_io_qu_st_{q}\n", block(VALUES, "te_io_why_chcouncil"))
                self.assertIn(f"te_io_qu_write = {{ Q = {q} }}", block(EFFECTS, "te_io_qu_close"))
                self.assertIn(f"te_io_qu_unsay = {{ Q = {q} }}", block(EFFECTS, "te_io_qu_teardown"))
                strip = code("common/scripted_effects/extra_effects.txt")
                for answer, number in ANSWERS:
                    self.assertIn(f"te_io_qu_hold = {{ Q = {q} A = {answer} V = {number} }}", block(EFFECTS, "te_io_qu_feel"))
                    self.assertIn("priority = ", block(IDEOLOGIES, f"ideology_te_qu_{q}_{answer}"))
                    block(MODIFIERS, f"te_io_mod_qu_{q}_{answer}")
                    self.assertIn(f"remove_ideology = ideology_te_qu_{q}_{answer}\n", strip)

    def test_words(self):
        for q in QUESTIONS:
            with self.subTest(question=q):
                for suffix in ("", "_tt", "_f", "_yes", "_no"):
                    self.assertIn(f"te_io_qu_{q}{suffix}", LOC)
                    self.assertIn(f"localization_key = te_io_qu_{q}{suffix}\n", CUSTOM)
                for answer, _ in ANSWERS:
                    for key in (f"ideology_te_qu_{q}_{answer}", f"ideology_te_qu_{q}_{answer}_desc", f"te_io_mod_qu_{q}_{answer}"):
                        self.assertIn(key, LOC)


class TestTheWordsSayWhatTheScriptDoes(unittest.TestCase):
    def test_standing(self):
        """Each figure of te_io_qu_st_<q> is in that question's texts."""
        for q in QUESTIONS:
            figures = {abs(int(n)) for n in re.findall(r"value = (-?\d+)", block(VALUES, f"te_io_qu_st_{q}"))} - {0}
            words = LOC[f"te_io_qu_{q}_yes"] + LOC[f"te_io_qu_{q}_no"]
            if q == "2":
                figures.remove(15)  # said as "no longer costs Standing": it undoes te_io_why_chstate's -15
                church = block(code("common/script_values/te_io_church_values.txt"), "te_io_why_chstate")
                self.assertRegex(church, r"law_total_separation \}\s*value = -15")
            for figure in figures:
                self.assertRegex(words, rf"_value {figure}#!", f"question {q}")

    def test_modifiers(self):
        for q in QUESTIONS:
            for answer, _ in ANSWERS:
                words = LOC[f"te_io_qu_{q}_{answer}"]
                for name, figure in re.findall(r"(\w+) = (-?[\d.]+)", block(MODIFIERS, f"te_io_mod_qu_{q}_{answer}")):
                    shown = f"{abs(float(figure)):.0%}" if name.endswith("_mult") or "means" in name else str(abs(int(figure)))
                    self.assertIn(shown + "#!", words, f"{q} {answer} {name}")

    def test_councils(self):
        self.assertIn("value = 12", block(EFFECTS, "te_io_qu_open"))
        self.assertIn("name = te_io_qu_z value = 96", block(EFFECTS, "te_io_qu_close"))
        self.assertIn("eight years", LOC["te_io_qu_btn_call_tt"])
        self.assertIn("chance = 15", block(EFFECTS, "te_io_qu_court"))
        self.assertIn("15%#!", LOC["te_io_qu_btn_court_tt"])
        self.assertIn("chance = 75", block(EFFECTS, "te_io_qu_back"))

    def test_the_taboo_hears_it(self):
        taboo = code("common/script_values/nuclear_taboo_values.txt")
        self.assertIn("nd_taboo_church_cap = 5", taboo)
        self.assertIn("global_var:nd_tb_church", block(taboo, "nd_taboo_target_sum"))
        self.assertIn("up to #v 5#!", LOC["te_io_qu_5_no"])
        self.assertIn("up to #v 2.5#!", LOC["te_io_qu_5_yes"])


class TestCouncils(unittest.TestCase):
    def test_an_answer_outlives_no_rule(self):
        """The answers go before the members are put right, or the modifiers would stay."""
        whole = block(code("common/scripted_effects/te_io_effects.txt"), "te_io_teardown")
        self.assertLess(whole.index("te_io_qu_teardown = yes"), whole.index("te_io_po_teardown = yes"))
        self.assertLess(whole.index("te_io_qu_teardown = yes"), whole.index("te_io_ch_teardown = yes"))
        self.assertIn("te_io_qu_feel = yes", block(CHURCH, "te_io_ch_forget"))
        self.assertIn("te_io_qu_feel = yes", block(CHURCH, "te_io_ch_refresh"))

    def test_an_ai_popes_country_says_what_he_does(self):
        meets = block(EFFECTS, "te_io_qu_open")
        self.assertLess(meets.index("te_io_ch_leads = yes"), meets.index("te_io_qu_home > 0"))
        self.assertIn("scope:te_io_o.var:te_io_qu_pv ?= 1", meets)

    def test_a_new_pope_may_reopen_it_in_the_same_year(self):
        self.assertIn("name = te_io_qu_rp value = scope:te_io_o.var:te_io_po_id", block(EFFECTS, "te_io_qu_write"))
        free = block(TRIGGERS, "te_io_qu_row_free")
        self.assertLess(free.index("te_io_qu_rp = scope:te_io_o.var:te_io_po_id"), free.index("te_io_qu_ry <"))

    def test_late_answers_count_for_nothing(self):
        for name in ("te_io_qu_back", "te_io_qu_court"):
            self.assertIn("has_variable = te_io_qu_c", block(EFFECTS, name))

    def test_a_state_apart_goes_with_its_answer(self):
        close = block(EFFECTS, "te_io_qu_close")
        self.assertIn("te_io_ch_hold_council = yes", close)
        self.assertLess(close.index("remove_global_variable = te_io_ch_council"), close.index("te_io_ch_unsign = yes"))
        self.assertIn("name = te_io_qu_a_2 value = 1", block(CHURCH, "te_io_ch_hold_council"))

    def test_events_and_buttons(self):
        for number in (11, 12):
            self.assertIn(f"te_io_pope_events.{number} = {{", EVENTS)
        for number in range(1, 5):
            self.assertGreaterEqual(GUI.count(f"'te_io_quo', MakeScopeValue( '(CFixedPoint){number}' )"), 3)

    def test_both_answers_happen(self):
        """The rules in small: no temper of a College makes an answer certain, and none is a coin toss every time."""
        dice = random.Random(1836)
        for camps, low, high in (((8, 6, 6), 0.02, 0.6), ((3, 6, 11), 0.5, 0.995)):
            yes = 0
            for _ in range(2000):
                pope = dice.choice((15, -15))
                lean = [25] * camps[0] + [50] * camps[1] + [75] * camps[2]
                votes = sum(dice.random() * 100 < min(95, max(5, base + pope + dice.choice((-20, 0, 15)))) for base in lean)
                yes += votes > 10 or (votes == 10 and pope > 0)
            self.assertTrue(low < yes / 2000 < high, (camps, yes / 2000))


if __name__ == "__main__":
    unittest.main()
