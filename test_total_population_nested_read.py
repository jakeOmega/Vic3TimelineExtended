"""total_population is read as a bareword, never as `value = total_population` in a nested block.

total_population is a trigger. A script value's own top-level field takes it as a bareword
(`multiply = total_population`, vanilla's country_urbanization_rate), but a nested block,
`{ value = total_population ... }`, may read it as nothing with no log line
(docs/guides/scripting_best_practices.md, "state_population / total_population Are Triggers").
Issue #2362: the Dynastic Wealth war shock built its floor that way in the yearly pulse
(`value = { value = total_population multiply = 0.002 }`), so a floor of 0 would let any war
dead at all count as a year of mass mobilisation; two unemployment averages divided by it too.
Vanilla does nest the read in a treaty article's maneuvers block, so the form is not known to fail
everywhere; the census keeps to the forms known to work.

Run: python3 -m pytest test_total_population_nested_read.py -q
"""
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
VALUES = os.path.join(REPO, "common", "script_values", "te_demog_values.txt")
WAVE = os.path.join(REPO, "common", "script_values", "te_demog_wave_values.txt")
WORK = os.path.join(REPO, "common", "script_values", "te_demog_work_values.txt")
ON_ACTIONS = os.path.join(REPO, "common", "on_actions", "te_demog_on_actions.txt")
READ = re.compile(r"(?<![\w.:])value\s*=\s*total_population\b")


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


def nested_reads(text, top_level_ok):
    """Line numbers of `value = total_population` deeper than a script value's own top level.

    top_level_ok: the file is a script_values file, where depth 1 is the value's own field
    (`x = { value = total_population }`), which works. Anywhere else every such read sits in
    an inline block.
    """
    text = _strip_comments(text)
    found = []
    for m in READ.finditer(text):
        before = text[:m.start()]
        depth = before.count("{") - before.count("}")
        if depth >= 2 or not top_level_ok:
            found.append(before.count("\n") + 1)
    return found


class TheScan(unittest.TestCase):
    def test_it_flags_a_nested_read_and_spares_the_working_forms(self):
        self.assertEqual(nested_reads("a = {\n\tvalue = 1\n\tdivide = { value = total_population min = 1 }\n}\n", True), [3])
        self.assertEqual(nested_reads("a = { value = total_population }\n", True), [])
        self.assertEqual(nested_reads("a = {\n\tvalue = 2\n\tmultiply = total_population\n}\n", True), [])
        self.assertEqual(nested_reads("a = { add = { value = owner.total_population } }\n", True), [])
        self.assertEqual(nested_reads("a = { # value = { value = total_population }\n}\n", True), [])
        # an effect or trigger file has no value of its own: every such read is an inline block
        self.assertEqual(nested_reads("e = { set_variable = { name = x value = total_population } }\n", False), [1])


class NoNestedRead(unittest.TestCase):
    def test_no_demographics_script_reads_total_population_in_a_nested_block(self):
        """The census's files only. Elsewhere the mod has such reads, most of them vanilla's own form in a treaty
        article's maneuvers block (`multiply = { value = total_population divide = define:... }`)."""
        bad = []
        for top in ("common", "events"):
            for folder, _dirs, files in os.walk(os.path.join(REPO, top)):
                for name in sorted(files):
                    if not (name.endswith(".txt") and name.startswith(("te_demog", "te_debug_demog"))):
                        continue
                    path = os.path.join(folder, name)
                    rel = os.path.relpath(path, REPO).replace(os.sep, "/")
                    for line in nested_reads(_read(path), rel.startswith("common/script_values/")):
                        bad.append(f"{rel}:{line}")
        self.assertEqual(bad, [], "read te_demog_total_population in the block, or write `multiply = total_population` "
                                  "at a named script value's top level (te_demog_wc_war_shock_floor)")

    def test_the_unemployment_averages_divide_by_the_named_figure(self):
        self.assertEqual(" ".join(_block(_read(VALUES), "te_demog_total_population").split()), "value = total_population")
        for path, name in ((WAVE, "te_demog_wave_unemployment"), (WORK, "te_demog_country_unemployment")):
            with self.subTest(name=name):
                self.assertIn("divide = { value = te_demog_total_population min = 1 }", _block(_read(path), name))


class TheWarShockFloor(unittest.TestCase):
    def test_the_floor_is_a_named_share_of_the_people(self):
        values = _read(VALUES)
        m = re.search(r"(?m)^te_demog_wc_war_shock_share = \{ value = ([\d.]+) \}", values)
        self.assertTrue(m, "te_demog_wc_war_shock_share is not a bare named value")
        self.assertEqual(float(m.group(1)), 0.002)
        floor = " ".join(_block(values, "te_demog_wc_war_shock_floor").split())
        self.assertEqual(floor, "value = te_demog_wc_war_shock_share multiply = total_population")

    def test_the_yearly_pulse_compares_the_dead_with_it(self):
        pulse = _strip_comments(_read(ON_ACTIONS))
        self.assertIn("var:te_dg_war_year > te_demog_wc_war_shock_floor", pulse)
        self.assertNotIn("te_dg_wc_war_floor", pulse)


if __name__ == "__main__":
    unittest.main()
