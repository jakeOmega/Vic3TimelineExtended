"""Law variants the game attaches as amendments, and Heir Education's special courses (2026-12-24).

Crown and Algorithm (Algorithmic Governance in a monarchy) and the Code of the Warrior by
culture (Traditional Rules of War). docs/systems/mod_systems/governance_laws.md and war.md,
heir_education.md § Special courses. No game install needed.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CODES = ["bushido", "kshatriya", "furusiyya", "pashtunwali", "adyghe"]
COURSES = {"tour": "diplo", "cadet": "military", "examiners": "admin"}


def read(rel):
    return re.sub(r"#[^\n]*", "", (ROOT / rel).read_text(encoding="utf-8-sig"))


def entry(text, name):
    start = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert start, name
    depth, i = 1, start.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[start.end():i - 1]


def modifiers(body):
    block = re.search(r"\bmodifier = \{([^}]*)\}", body).group(1)
    return {k: float(v) for k, v in re.findall(r"(\w+) = (-?[\d.]+)", block)}


class LawVariantAmendmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.amendments = read("common/amendments/extra_amendments.txt")
        cls.triggers = read("common/scripted_triggers/te_law_variant_amendment_triggers.txt")
        cls.effects = read("common/scripted_effects/te_law_variant_amendment_effects.txt")

    def pairs(self):
        yield "amendment_crown_and_algorithm", "te_law_variant_crown_and_algorithm", "law_algorithmic_governance"
        for code in CODES:
            yield f"amendment_warrior_code_{code}", f"te_warrior_code_{code}", "law_traditional_rules_of_war"

    def test_each_amendment_follows_its_trigger_and_is_synced(self):
        for amendment, trigger, law in self.pairs():
            with self.subTest(amendment=amendment):
                body = entry(self.amendments, amendment)
                self.assertIn(f"allowed_laws = {{ {law} }}", body)
                self.assertIn(f"possible = {{ {trigger} = yes }}", body)
                self.assertIn(f"NOT = {{ {trigger} = yes }}", body)
                self.assertIn("would_sponsor = { always = no }", body)
                self.assertIn(f"te_cg_sync_amendment = {{ AMENDMENT = {amendment} TRIGGER = {trigger} }}", self.effects)

    def test_one_code_at_a_time(self):
        for i, code in enumerate(CODES):
            body = entry(self.triggers, f"te_warrior_code_{code}")
            self.assertIn("te_warrior_code_holds = yes", body)
            self.assertEqual(re.findall(r"te_warrior_code_(\w+) = no", body), CODES[:i])
            self.assertRegex(entry(self.triggers, "te_warrior_code_attached"),
                             rf"amendment_type:amendment_warrior_code_{code}\b")

    def test_a_code_trades_experience_for_morale(self):
        law = modifiers(entry(read("common/laws/extra_laws.txt"), "law_traditional_rules_of_war"))
        for code in CODES:
            code_mods = modifiers(entry(self.amendments, f"amendment_warrior_code_{code}"))
            self.assertAlmostEqual(law["unit_morale_loss_mult"] + code_mods["unit_morale_loss_mult"], -0.10)
            self.assertAlmostEqual(law["unit_experience_gain_mult"] + code_mods["unit_experience_gain_mult"], 0.10)
            self.assertEqual(code_mods["country_radicals_from_conquest_mult"], -0.05)

    def test_the_crown_halves_the_mandate(self):
        body = " ".join(entry(read("common/script_values/extra_script_values.txt"), "algorithmic_mandate_value").split())
        self.assertTrue(body.endswith("if = { limit = { te_law_variant_crown_and_algorithm = yes } multiply = 0.5 }"))

    def test_the_refresh_runs_monthly_and_on_law_changes(self):
        text = read("common/on_actions/te_law_variant_amendment_on_actions.txt")
        self.assertIn("te_law_variant_amendments_monthly", entry(text, "on_monthly_pulse_country"))
        self.assertIn("te_law_variant_amendments_from_law_scope", entry(text, "on_law_activated"))


class SpecialCourseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.buttons = read("common/scripted_buttons/heir_education_buttons.txt")
        cls.effects = read("common/scripted_effects/heir_education_effects.txt")
        cls.je = read("common/journal_entries/je_heir_education.txt")

    def test_each_course_sets_its_focus_and_method(self):
        for course, focus in COURSES.items():
            with self.subTest(course=course):
                body = entry(self.buttons, f"he_enable_{course}_focus")
                self.assertIn(f"set_variable = heir_ed_focus_{focus}", body)
                self.assertIn(f"set_variable = {{ name = heir_ed_method value = flag:{course} }}", body)
                self.assertLess(body.index("heir_ed_clear_method"), body.index("name = heir_ed_method"))
                for verb in ("enable", "disable"):
                    self.assertIn(f"scripted_button = he_{verb}_{course}_focus", self.je)
                self.assertRegex(self.je, rf"var:heir_ed_method \?= flag:{course} \}}\s*heir_ed_gain_{course} = yes")

    def test_every_way_out_of_a_trait_focus_drops_the_course(self):
        for focus in COURSES.values():
            self.assertIn("heir_ed_clear_method = yes", entry(self.buttons, f"he_enable_{focus}_focus"))
            self.assertIn("NOT = { has_variable = heir_ed_method }", entry(self.buttons, f"he_disable_{focus}_focus"))
        for course in COURSES:
            self.assertIn("heir_ed_clear_method = yes", entry(self.buttons, f"he_disable_{course}_focus"))
        self.assertIn("heir_ed_clear_method = yes", entry(self.effects, "heir_education_cleanup_effect"))
        self.assertIn("heir_ed_clear_method = yes", self.je)


if __name__ == "__main__":
    unittest.main()
