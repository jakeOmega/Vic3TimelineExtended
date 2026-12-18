"""Cultural Hegemony's specialties (docs/systems/mod_systems/cultural_hegemony.md § Specialties): every file holds
the same eighteen keys, the census runs where its inputs are ready, and the score reads the cuts where the design
puts them."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VALUES = ROOT / "common/script_values/ch_specialty_values.txt"
MAIN_VALUES = ROOT / "common/script_values/cultural_hegemony_script_values.txt"
EFFECTS = ROOT / "common/scripted_effects/ch_specialty_effects.txt"
MAIN_EFFECTS = ROOT / "common/scripted_effects/cultural_hegemony_effects.txt"
TRIGGERS = ROOT / "common/scripted_triggers/ch_specialty_triggers.txt"
MAIN_TRIGGERS = ROOT / "common/scripted_triggers/cultural_hegemony_triggers.txt"
MODIFIERS = ROOT / "common/static_modifiers/ch_specialty_modifiers.txt"
SGUIS = ROOT / "common/scripted_guis/cultural_hegemony_sguis.txt"
JE = ROOT / "common/journal_entries/je_cultural_hegemony.txt"
WIDGET = ROOT / "gui/journal_entry_widgets/cultural_hegemony_widget.gui"
LOC_DIR = ROOT / "localization/english"

# In code order: the scripted GUI's op is the position (from 1) times ten, plus the action.
KEYS = ("art", "language", "cuisine", "tourism", "faith", "science", "finance", "commerce", "fashion", "industry",
        "martial", "ideology", "prosperity", "sport", "cinema", "music", "digital", "space")


def read(path):
    return path.read_text(encoding="utf-8-sig")


def block(text, name):
    return re.search(rf"(?ms)^{re.escape(name)} = \{{.*?^\}}", text).group(0)


class CatalogTests(unittest.TestCase):
    def test_every_file_has_exactly_the_eighteen(self):
        values, triggers, modifiers = read(VALUES), read(TRIGGERS), read(MODIFIERS)
        for pattern, text in ((r"^ch_sp_(\w+)_field = \{", values), (r"^ch_sp_(\w+)_fit_value = \{", values),
                              (r"^ch_sp_([a-z]+)_state = \{", values), (r"^ch_sp_([a-z]+)_first_state = \{", values),
                              (r"^ch_sp_(\w+)_open = \{", triggers), (r"^ch_sp_(\w+)_modifier = \{", modifiers),
                              (r"modifier = ch_sp_(\w+)_modifier", read(JE))):
            with self.subTest(pattern=pattern):
                self.assertEqual(tuple(re.findall(pattern, text, re.M)), KEYS)

    def test_each_modifier_is_declared_at_its_own_fit(self):
        je = read(JE)
        for k in KEYS:
            self.assertRegex(je, rf"modifier = ch_sp_{k}_modifier\n\t\tvalue = \{{\n\t\t\tvalue = ch_sp_{k}_fit_value\n")
            fit = block(read(VALUES), f"ch_sp_{k}_fit_value")
            self.assertIn(f"has_variable = ch_sp_{k}_on", fit)
            self.assertIn(f"add = var:ch_sp_{k}_fit", fit)

    def test_no_field_figure_reads_root(self):
        """A script value's root is the event's, not the country the census reads it in."""
        values = read(VALUES)
        for k in KEYS:
            self.assertNotRegex(block(values, f"ch_sp_{k}_field"), r"\broot\b", k)

    def test_every_name_and_hover_has_text(self):
        loc = "\n".join(p.read_text(encoding="utf-8-sig") for p in LOC_DIR.glob("*.yml"))
        for k in KEYS:
            for key in (f"ch_sp_{k}", f"ch_sp_{k}_tt", f"ch_sp_{k}_fig_on", f"ch_sp_{k}_fig_off", f"ch_sp_{k}_sig_tt",
                        f"ch_sp_{k}_first_line", f"ch_sp_{k}_modifier"):
                self.assertRegex(loc, rf"(?m)^ {key}:", key)


class ScoreTests(unittest.TestCase):
    def test_cuts_join_the_raw_score_after_the_multiplier(self):
        raw = block(read(MAIN_VALUES), "cultural_pull_raw")
        self.assertLess(raw.index("add = ch_audience_mult"), raw.index("add = cultural_pull_from_specialties"))
        self.assertNotIn("multiply", raw[raw.index("add = cultural_pull_from_specialties"):])

    def test_only_slotted_cuts_count(self):
        total = block(read(VALUES), "cultural_pull_from_specialties")
        for k in KEYS:
            self.assertRegex(total, rf"has_variable = ch_sp_{k}_on\n\t\t\thas_variable = ch_sp_{k}_cut\n\t\t\}}\n\t\tadd = var:ch_sp_{k}_cut")

    def test_the_census_sets_the_prize_before_the_eighteen_and_the_ai_after(self):
        census = block(read(MAIN_EFFECTS), "ch_yearly_global_update")
        calls = re.findall(r"ch_sp_census_one = \{ K = (\w+) \}", census)
        self.assertEqual(tuple(calls), KEYS)
        order = [census.index(s) for s in ("change_global_variable = { name = ch_world_gdp add = gdp }",
                                           "name = ch_sp_prize", "ch_sp_census_one = { K = art }",
                                           "ch_sp_census_one = { K = space }", "ch_sp_ai_choose = yes",
                                           "set_global_variable = { name = ch_cached_global_raw")]
        self.assertEqual(order, sorted(order))
        self.assertRegex(census, r"value = global_var:ch_census_base_sum\n\t\t\t\tmultiply = ch_sp_prize_share\n\t\t\t\tmin = ch_sp_prize_min")

    def test_the_weight_is_scale_by_specialization_by_establishment(self):
        census = block(read(EFFECTS), "ch_sp_census_one")
        self.assertRegex(census, r"name = ch_sp_\$K\$_wfull\n\t\t\tvalue = \{\n\t\t\t\tvalue = var:ch_sp_\$K\$_spec\n\t\t\t\tadd = 0\.5\n\t\t\t\tmultiply = var:ch_sp_\$K\$_scale")
        self.assertIn("change_variable = { name = ch_sp_$K$_w multiply = var:ch_sp_$K$_est }", census)
        self.assertRegex(census, r"divide = ch_gdp_share\n\t\t\t\tdivide = 2\n\t\t\t\tmin = 0\n\t\t\t\tmax = 1")
        self.assertRegex(census, r"min = ch_sp_total_floor\n\t\t\t\t\t\}\n\t\t\t\t\tmultiply = global_var:ch_sp_prize")

    def test_constants(self):
        values = read(VALUES)
        for name, figure in (("ch_sp_prize_share", "0.03"), ("ch_sp_fit_full_weight", "0.1"), ("ch_sp_est_step_up", "0.1"),
                             ("ch_sp_est_step_down", "-0.033"), ("ch_sp_sig_scale", "0.05"),
                             ("ch_sp_sig_benchmark_mult", "1.25")):
            self.assertRegex(values, rf"(?m)^{name} = {re.escape(figure)}$")

    def test_six_slots_at_most(self):
        slots = block(read(VALUES), "ch_slots_open")
        self.assertEqual(slots.count("add = 1"), 6)
        for tech in ("film", "mass_media", "television", "wireless_internet", "social_media"):
            self.assertIn(f"has_technology_researched = {tech}", slots)


class RuleTests(unittest.TestCase):
    def test_a_signature_and_protectionism_exclude_each_other(self):
        self.assertIn("NOT = { has_variable = ch_signature }", block(read(MAIN_TRIGGERS), "ch_possible_cultural_protectionism"))
        self.assertIn("NOT = { ch_active_cultural_protectionism = yes }", block(read(TRIGGERS), "ch_sp_possible_declare"))

    def test_repeal_empties_every_slot_and_keeps_establishment(self):
        self.assertIn("ch_sp_clear = { ALL = yes }", block(read(MAIN_EFFECTS), "ch_shut_down_programmes"))
        clear = block(read(EFFECTS), "ch_sp_clear")
        for k in KEYS:
            self.assertIn(f"remove_variable = ch_sp_{k}_on", clear)
        self.assertNotIn("_est", clear)

    def test_martial_doubles_the_infamy_term(self):
        self.assertRegex(block(read(MAIN_VALUES), "cultural_pull_from_infamy"),
                         r"limit = \{ has_variable = ch_sp_martial_on \}\n\t\tmultiply = 2")

    def test_the_sgui_ops_are_code_times_ten_plus_action(self):
        sgui = block(read(SGUIS), "ch_specialty_sgui")
        widget = read(WIDGET)
        for i, k in enumerate(KEYS, 1):
            for action, call in enumerate((f"ch_sp_slot = {{ K = {k} }}", f"ch_sp_unslot = {{ K = {k} }}",
                                           f"ch_sp_declare_signature = {{ K = {k} }}")):
                op = i * 10 + action
                self.assertRegex(sgui, rf"scope:op = {op} \}}\n\t\t\t{re.escape(call)}", (k, action))
                self.assertIn(f"'(CFixedPoint){op}'", widget, (k, action))
        self.assertRegex(sgui, r"scope:op = 999 \}\n\t\t\tch_sp_clear = \{ ALL = no \}")

    def test_each_row_shows_by_its_specialtys_state(self):
        section = re.search(r"(?ms)^\ttype te_ch_sec_specialties = .*?^\t\}", read(WIDGET)).group(0)
        for k in KEYS:
            self.assertIn(f"GreaterThanOrEqualTo_CFixedPoint( Country.MakeScope.ScriptValue('ch_sp_{k}_state'), '(CFixedPoint)2' )", section)
            self.assertIn(f"EqualTo_CFixedPoint( Country.MakeScope.ScriptValue('ch_sp_{k}_state'), '(CFixedPoint)1' )", section)


if __name__ == "__main__":
    unittest.main()
