"""The History charts' war pip marks a year of real war dead, not any devastation.

Owner's play-test note (2026-12-04): "The Demographic maps count any year with
devastation in any state as having 'war dead' which makes it less useful. In a
large country, that can be most years, even if you are at peace." The pip read
the census's War and Devastation slice (te_dg_dc_war >= 1), which takes the
deaths devastation adds in any state, whatever caused the devastation. Now it
marks a calendar year whose war dead (the rise in the dead of all the country's
wars, and the Spacers the Space Forces book as war dead) pass a named share of
the people. docs/systems/mod_systems/demographics.md § History.

Run: python3 -m pytest test_demographics_war_pip.py -q
"""
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
HISTORY = os.path.join(REPO, "common", "scripted_effects", "te_demog_history_effects.txt")
EFFECTS = os.path.join(REPO, "common", "scripted_effects", "te_demog_effects.txt")
VALUES = os.path.join(REPO, "common", "script_values", "te_demog_values.txt")
LOC = os.path.join(REPO, "localization", "english", "te_miscellaneous_l_english.yml")
GUIDE = os.path.join(REPO, "docs", "player_guide", "08-states.md")


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def _block(text, name):
    """The body of a top-level `name = { ... }` block, comments stripped."""
    text = _strip_comments(text)
    start = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert start, f"no top-level {name}"
    depth = 0
    for i in range(start.end() - 1, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start.end():i]
    raise AssertionError(f"{name} never closes")


def _share():
    m = re.search(r"(?m)^te_demog_hist_war_mark_share = \{ value = ([\d.]+) \}", _read(VALUES))
    assert m, "te_demog_hist_war_mark_share is not a bare named value"
    return float(m.group(1))


class WarPipTests(unittest.TestCase):
    def test_the_pip_no_longer_reads_the_devastation_slice(self):
        markers = _block(_read(HISTORY), "te_demog_history_record")
        self.assertNotIn("te_dg_dc_war", markers)
        self.assertIn("var:te_dg_war_mk_year = te_demog_year", markers)
        self.assertIn("set_variable = { name = te_dg_h_mk_war value = 1 }", markers)

    def test_the_floor_is_a_named_share_of_the_people(self):
        self.assertGreater(_share(), 0)
        self.assertLess(_share(), 0.001)
        floor = _block(_read(VALUES), "te_demog_hist_war_mark_floor")
        self.assertIn("value = te_demog_hist_war_mark_share", floor)
        # the bareword form: total_population is a trigger, which a nested block may read as nothing
        self.assertIn("multiply = total_population", floor)
        note = _block(_read(HISTORY), "te_demog_history_note_war")
        self.assertIn("var:te_dg_war_cal > te_demog_hist_war_mark_floor", note)

    def test_the_count_is_by_calendar_year_and_marks_a_stored_sample(self):
        note = _block(_read(HISTORY), "te_demog_history_note_war")
        self.assertIn("te_history_country_is_tracked = yes", note)
        self.assertIn("var:te_dg_war_cal_y = te_demog_year", note)
        self.assertIn("set_variable = { name = te_dg_war_cal value = $VALUE$ }", note)
        self.assertIn("change_variable = { name = te_dg_war_cal add = $VALUE$ }", note)
        self.assertIn("set_variable = { name = te_dg_war_mk_year value = te_demog_year }", note)
        self.assertIn("variable = te_dg_hist", note)
        self.assertIn("limit = { var:te_hist_i = te_demog_year }", note)

    def test_the_war_dead_feed_the_count(self):
        effects = _read(EFFECTS)
        monthly = _block(effects, "te_demog_country_monthly")
        self.assertIn("te_demog_history_note_war = { VALUE = local_var:te_dg_rise }", monthly)
        # after the rise is computed
        self.assertLess(monthly.index("name = te_dg_rise"), monthly.index("te_demog_history_note_war"))
        spacers = _block(_read(os.path.join(REPO, "common", "scripted_effects", "sr_space_forces_effects.txt")), "sr_pers_kill_step")
        self.assertIn("owner = { te_demog_history_note_war = { VALUE = local_var:sr_pk_people } }", spacers)

    def test_a_year_is_marked_once_its_war_dead_pass_the_floor(self):
        """Run in the census's interpreter: the monthly pulse's rise in war dead goes to the calendar year's count, the
        year is marked past the floor, and a new year counts from 0 (the mark stays on its own year)."""
        from test_demographics_registry import _CountryEngine

        people = 50_000_000.0
        floor = people * _share()   # 500 at 1 in 100,000
        eng = _CountryEngine(wars=[0], fixtures={"year": 1850.0, "total_population": people},
                             triggers={"te_demog_cohorts_run": False, "te_history_country_is_tracked": True})
        for dead, want_count in ((0, None), (300, 300.0), (480, 480.0)):   # the first run starts from the count
            eng.wars = [dead]
            eng.call("te_demog_country_monthly")
            self.assertEqual(eng.vars.get("te_dg_war_cal"), want_count, dead)
        self.assertLess(eng.vars["te_dg_war_cal"], floor)
        self.assertNotIn("te_dg_war_mk_year", eng.vars, "under the floor: no mark")
        eng.wars = [560]
        eng.call("te_demog_country_monthly")
        self.assertEqual(eng.vars["te_dg_war_cal"], 560.0)
        self.assertEqual(eng.vars["te_dg_war_mk_year"], 1850.0)
        # a new calendar year counts its own dead from 0; the mark stays on 1850
        eng.fixtures["year"] = 1851.0
        eng.wars = [660]
        eng.call("te_demog_country_monthly")
        self.assertEqual((eng.vars["te_dg_war_cal"], eng.vars["te_dg_war_cal_y"]), (100.0, 1851.0))
        self.assertEqual(eng.vars["te_dg_war_mk_year"], 1850.0)

    def test_an_untracked_country_or_peace_counts_nothing(self):
        from test_demographics_registry import _CountryEngine

        for tracked, wars in ((False, [0, 5000]), (True, [])):
            eng = _CountryEngine(wars=[0], fixtures={"year": 1850.0, "total_population": 1_000_000.0},
                                 triggers={"te_demog_cohorts_run": False, "te_history_country_is_tracked": tracked})
            for dead in wars:
                eng.wars = [dead]
                eng.call("te_demog_country_monthly")
            eng.wars = []
            eng.call("te_demog_country_monthly")
            self.assertNotIn("te_dg_war_cal", eng.vars, (tracked, wars))
            self.assertNotIn("te_dg_war_mk_year", eng.vars, (tracked, wars))

    def test_the_tooltip_and_guide_give_the_floor(self):
        # 1 in N, N from the named share: change one, change the other.
        n = round(1 / _share())
        figure = f"1 in {n:,}"
        loc = re.search(r'(?m)^ te_demog_hist_pip_war_tt:0 "(.*)"$', _read(LOC)).group(1)
        self.assertIn(figure, loc)
        self.assertIn("devastation", loc)
        self.assertIn(figure, _read(GUIDE))


if __name__ == "__main__":
    unittest.main()
