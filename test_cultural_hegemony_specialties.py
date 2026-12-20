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
POPUP = ROOT / "gui/te_popups.gui"
ICONS_DOC = ROOT / "docs/systems/cultural_hegemony_gui_icons.md"

# In code order: the scripted GUI's op is the position (from 1) times ten, plus the action,
# and a picker row's container holds the position as `ch_spr_code`.
KEYS = ("art", "language", "cuisine", "tourism", "faith", "science", "finance", "commerce", "fashion", "industry",
        "martial", "ideology", "prosperity", "sport", "cinema", "music", "digital", "space")


def read(path):
    return path.read_text(encoding="utf-8-sig")


def block(text, name):
    return re.search(rf"(?ms)^{re.escape(name)} = \{{.*?^\}}", text).group(0)


def gui_type(text, name):
    return re.search(rf"(?ms)^\ttype {re.escape(name)} = .*?^\t\}}", text).group(0)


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
            for key in (f"ch_sp_{k}", f"ch_sp_{k}_tt", f"ch_sp_{k}_tile_fig", f"ch_sp_{k}_pick_tt", f"ch_sp_{k}_sig_tt",
                        f"ch_sp_{k}_sig_line", f"ch_sp_{k}_first_line", f"ch_sp_{k}_modifier",
                        f"ch_sp_picker_replacing_{k}", *(f"ch_sp_{k}_world_{n}_tt" for n in range(4)),
                        *(f"ch_sp_{k}_lead_{n}" for n in ("1", "2", "3", "more"))):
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
        # one for every country, no Ministry needed (Jake, 2026-12-19)
        self.assertIn("value = 1", slots)
        self.assertNotIn("law_ministry_of_culture", slots)
        self.assertEqual(slots.count("add = 1"), 5)
        for tech in ("film", "mass_media", "television", "wireless_internet", "social_media"):
            self.assertIn(f"has_technology_researched = {tech}", slots)


class RuleTests(unittest.TestCase):
    def test_no_ministry_needed_and_the_ministry_speeds_establishment(self):
        for name in ("ch_sp_possible_slot", "ch_sp_possible_declare"):
            self.assertNotIn("law_ministry_of_culture", block(read(TRIGGERS), name))
        step = block(read(VALUES), "ch_sp_est_step")
        self.assertIn("NOT = { has_law = law_type:law_ministry_of_culture }", step)
        self.assertIn("multiply = ch_sp_est_no_ministry_mult", step)
        self.assertRegex(read(VALUES), r"(?m)^ch_sp_est_no_ministry_mult = 0\.5$")

    def test_a_signature_and_protectionism_exclude_each_other(self):
        self.assertIn("NOT = { has_variable = ch_signature }", block(read(MAIN_TRIGGERS), "ch_possible_cultural_protectionism"))
        self.assertIn("NOT = { ch_active_cultural_protectionism = yes }", block(read(TRIGGERS), "ch_sp_possible_declare"))

    def test_entry_end_empties_every_slot_and_keeps_establishment(self):
        # Specialties need no Ministry (Jake, 2026-12-19): its repeal keeps the
        # slots, and the entry's invalid outcome empties them.
        self.assertNotIn("ch_sp_clear", block(read(MAIN_EFFECTS), "ch_shut_down_programmes"))
        self.assertIn("ch_sp_clear = { ALL = yes }", read(JE))
        clear = block(read(EFFECTS), "ch_sp_clear")
        for k in KEYS:
            self.assertIn(f"remove_variable = ch_sp_{k}_on", clear)
        self.assertNotIn("_est", clear)

    def test_martial_no_longer_doubles_the_infamy_term(self):
        """Dropped in the 2026-12-20 rebalance: Martial got war support lines instead."""
        self.assertNotIn("ch_sp_martial_on", block(read(MAIN_VALUES), "cultural_pull_from_infamy"))

    def test_the_sgui_ops_are_code_times_ten_plus_action(self):
        """1 empties the slot, 2 declares it the Signature, 3 marks it as the one the picker replaces."""
        sgui = block(read(SGUIS), "ch_specialty_sgui")
        widget = read(WIDGET)
        for i, k in enumerate(KEYS, 1):
            for action, call in ((1, f"ch_sp_unslot = {{ K = {k} }}"), (2, f"ch_sp_declare_signature = {{ K = {k} }}"),
                                 (3, f"set_variable = {{ name = ch_sp_replacing value = {i} }}")):
                op = i * 10 + action
                self.assertRegex(sgui, rf"scope:op = {op} \}}\n\t\t\t{re.escape(call)}", (k, action))
                self.assertIn(f"'(CFixedPoint){op}'", widget, (k, action))
        self.assertNotIn("ch_sp_slot = {", sgui, "choosing is the picker's, by its row (ch_sp_pick_sgui)")
        self.assertRegex(sgui, r"scope:op = 998 \}\n\t\t\tremove_variable = ch_sp_replacing")
        self.assertRegex(sgui, r"scope:op = 999 \}\n\t\t\tch_sp_clear = \{ ALL = no \}")

    def test_the_picker_chooses_by_its_rows_code(self):
        sgui = block(read(SGUIS), "ch_sp_pick_sgui")
        self.assertIn("saved_scopes = { ch_sp_row }", sgui)
        for i, k in enumerate(KEYS, 1):
            gate = rf"limit = \{{ scope:ch_sp_row \?= \{{ var:ch_spr_code \?= {i} \}} \}}\n\t\t\t"
            self.assertRegex(sgui, gate + re.escape(f"ch_sp_possible_slot = {{ K = {k} }}"), k)
            self.assertRegex(sgui, gate + re.escape(f"ch_sp_slot = {{ K = {k} }}"), k)
        row = gui_type(read(WIDGET), "ch_sp_pick_row")
        self.assertIn("AddScope( 'ch_sp_row', ScriptContainer.MakeScope )", row)

    def test_both_sguis_refresh_the_picker_on_the_click_only(self):
        """A tooltip walk writes nothing, so the marker is set only when the click runs."""
        for name in ("ch_specialty_sgui", "ch_sp_pick_sgui"):
            with self.subTest(sgui=name):
                self.assertRegex(block(read(SGUIS), name),
                                 r"set_variable = ch_sp_click\n\t\tif = \{\n\t\t\tlimit = \{ has_variable = ch_sp_click \}"
                                 r"\n\t\t\tremove_variable = ch_sp_click\n\t\t\tch_sp_picker_write = yes")

    def test_a_replace_empties_the_marked_slot_first(self):
        slot = block(read(EFFECTS), "ch_sp_slot")
        head = slot[:slot.index("remove_variable = ch_sp_replacing")]
        for i, k in enumerate(KEYS, 1):
            self.assertRegex(head, rf"limit = \{{ var:ch_sp_replacing \?= {i} \}}\n\t+ch_sp_unslot = \{{ K = {k} \}}", k)
        both = block(read(TRIGGERS), "ch_sp_replacing_slotted")
        for i, k in enumerate(KEYS, 1):
            self.assertIn(f"var:ch_sp_replacing ?= {i}", both)
            self.assertIn(f"has_variable = ch_sp_{k}_on", both)
        self.assertIn("ch_sp_replacing_slotted = yes", block(read(TRIGGERS), "ch_sp_possible_slot"))


class PanelTests(unittest.TestCase):
    """Spec § 11.4: six slot tiles, the picker popup and the World Specialties grid."""

    @classmethod
    def setUpClass(cls):
        cls.widget = read(WIDGET)
        cls.section = gui_type(cls.widget, "te_ch_sec_specialties")

    def test_a_tile_shows_for_each_chosen_specialty(self):
        for k in KEYS:
            gate = f"GreaterThanOrEqualTo_CFixedPoint( Country.MakeScope.ScriptValue('ch_sp_{k}_state'), '(CFixedPoint)2' )"
            self.assertIn(gate, self.section, k)
            self.assertIn(f"using = ch_sp_tex_{k}", self.section, k)

    def test_the_empty_and_locked_tiles_add_up_to_six(self):
        for n in range(1, 7):
            self.assertIn(f"GreaterThanOrEqualTo_CFixedPoint( Country.MakeScope.ScriptValue('ch_slots_free'), "
                          f"'(CFixedPoint){n}' )", self.section, n)
        for lock in ("film", "media", "media_early", "television", "wireless", "social"):
            self.assertIn(f"ScriptValue('ch_sp_lock_{lock}'), '(CFixedPoint)1'", self.section, lock)
            self.assertRegex(read(VALUES), rf"(?m)^ch_sp_lock_{lock} = \{{", lock)

    def test_a_picker_row_and_a_world_cell_show_each_specialty_by_its_code(self):
        for name in ("ch_sp_pick_row", "ch_sp_world_cell"):
            body = gui_type(self.widget, name)
            for i, k in enumerate(KEYS, 1):
                with self.subTest(type=name, key=k):
                    self.assertIn(f"EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('ch_spr_code'), "
                                  f"'(CFixedPoint){i}' )", body)

    def test_the_picker_and_the_grid_read_the_players_lists(self):
        self.assertIn("GetPlayer.MakeScope.GetList('ch_sp_rows')", self.section)
        popup = gui_type(self.widget, "te_ch_sp_picker_popup")
        self.assertIn("Country.MakeScope.GetList('ch_sp_picker')", popup)
        self.assertIn("HasValue('te_popup', 'ch_sp_picker')", popup)
        self.assertIn("te_ch_sp_picker_popup = {}", read(POPUP))

    def test_every_row_figure_the_panel_reads_is_written(self):
        written = set(re.findall(r"name = (ch_spr_\w+)", block(read(EFFECTS), "ch_sp_row_write")))
        texts = self.widget + "\n".join(p.read_text(encoding="utf-8-sig") for p in LOC_DIR.glob("*.yml"))
        read_ = set(re.findall(r"\b(ch_spr_\w+)", texts)) - {f"ch_spr_{k}" for k in KEYS}
        self.assertTrue(read_)
        self.assertEqual(read_ - written, set())

    def test_the_picker_sorts_every_row_by_what_it_would_win(self):
        write = block(read(EFFECTS), "ch_sp_picker_write")
        self.assertEqual(re.findall(r"ch_sp_row_write = \{ K = (\w+) CODE = (\d+) \}", write),
                         [(k, str(i)) for i, k in enumerate(KEYS, 1)])
        self.assertRegex(write, r"variable = ch_sp_rows\s+order_by = var:ch_spr_sort\s+min = 0\s+max = 17\s+"
                                r"check_range_bounds = no")
        for where in (MAIN_EFFECTS,):
            self.assertGreaterEqual(read(where).count("ch_sp_picker_write = yes"), 2)

    def test_the_census_keeps_the_rivals_the_picker_shows(self):
        census = block(read(EFFECTS), "ch_sp_census_one")
        for var in ("n", "claimed", "now", "more", "r1", "r2", "r3", "r1c", "r2c", "r3c"):
            self.assertRegex(census, rf"name = ch_sp_\$K\$_{var}\b", var)
        for i in range(3):
            self.assertRegex(census, rf"order_by = var:ch_sp_\$K\$_cut\s+position = {i}\s+check_range_bounds = no")


class SpecialtyIconsTest(unittest.TestCase):
    """Each specialty's icon is one template, and the icons doc names what it draws (placeholders until rendered)."""

    def test_each_template_matches_the_doc(self):
        widget, doc = read(WIDGET), read(ICONS_DOC)
        for k in (*KEYS, "foremost"):
            with self.subTest(key=k):
                texture = re.search(rf"(?m)^template ch_sp_tex_{k} \{{\n\ttexture = \"([^\"]+)\"", widget).group(1)
                row = re.search(rf"(?m)^\| [^|]+ \| `ch_sp_tex_{k}` \|.*$", doc).group(0)
                self.assertIn(f"`{texture}`", row)
                final = "foremost" if k == "foremost" else f"specialty_{k}"
                self.assertTrue(row.endswith(f"`{final}.dds` |"), row)

    def test_the_pipeline_holds_a_subject_for_each(self):
        prompts = (ROOT / "scripts/image_pipeline/icon_prompts.py").read_text(encoding="utf-8")
        ch = prompts[prompts.index('    "ch": {'):prompts.index("    # Covert Warfare")]
        for k in KEYS:
            self.assertIn(f'"specialty_{k}": {{"subject": ', ch, k)
        self.assertIn('"foremost": {"subject": ', ch)


class RivalsTests(unittest.TestCase):
    def test_each_rival_place_waits_for_that_many_countries(self):
        """`position = N` with `check_range_bounds = no` clamps to the last country past the end, so a specialty two
        countries chose showed the second one again in third place (Jake's log, 2009-08-22)."""
        census = block(read(EFFECTS), "ch_sp_census_one")
        for pos in range(3):
            with self.subTest(place=pos + 1):
                self.assertRegex(
                    census,
                    rf"limit = \{{ global_var:ch_sp_\$K\$_n >= {pos + 1} \}}\n\t\tordered_country = \{{"
                    rf"[^}}]*\}}[^}}]*position = {pos}\n")
            self.assertIn(f"remove_global_variable = ch_sp_$K$_r{pos + 1}c", census)


if __name__ == "__main__":
    unittest.main()

