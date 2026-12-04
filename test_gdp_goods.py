"""The Nation tab's GDP by Good (docs/systems/mod_systems/state_and_nation_panels.md § GDP by Good).

The engine works out a state's GDP by good only for the state panel's hover, so the mod sums each good's
output over a player's states once a month (common/scripted_effects/te_gdpg_effects.txt) into script
containers the tab lists. Nothing in the engine checks that the script, the GUI and the loc agree on the
names they share, so this does: the generated per-good calls are current and cover every good, the pass is
wired to players' monthly pulse and to the first days of a game, both layouts of the tab mount the section,
and every list, variable and loc key the tab reads is one the script writes or the loc defines.

Run: python3 -m pytest test_gdp_goods.py
"""

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_gdp_goods as gen  # noqa: E402

EFFECTS = ROOT / "common/scripted_effects/te_gdpg_effects.txt"
GENERATED = ROOT / gen.EFFECTS
VALUES = ROOT / "common/script_values/te_gdpg_values.txt"
ON_ACTIONS = ROOT / "common/on_actions/te_gdpg_on_actions.txt"
SEED_EVENT = ROOT / "events/te_nation_events.txt"
GUI = ROOT / "gui/te_nation_tab.gui"
LOC_DIR = ROOT / "localization/english"


def read(path):
	return path.read_text(encoding="utf-8-sig")


def strip_comments(text):
	return "\n".join(line.split("#", 1)[0] for line in text.splitlines())


def block(text, name):
	"""The body of the top-level or nested block `name = { ... }`, braces matched."""
	match = re.search(rf"(?m)^\s*{re.escape(name)}\s*=\s*(?:\w+\s*)?{{", text)
	if not match:
		raise AssertionError(f"no block {name}")
	depth, i = 1, match.end()
	while depth:
		if text[i] == "{":
			depth += 1
		elif text[i] == "}":
			depth -= 1
		i += 1
	return text[match.end():i - 1]


def loc_keys():
	keys = set()
	for path in LOC_DIR.glob("*.yml"):
		for line in read(path).splitlines():
			match = re.match(r"\s+([A-Za-z0-9_.]+):\d*\s+\"", line)
			if match:
				keys.add(match.group(1))
	return keys


class GeneratedCallsTest(unittest.TestCase):
	def test_the_generated_file_is_current(self):
		self.assertEqual(gen.regenerate(dry_run=True), [], "run scripts/generators/gen_gdp_goods.py")

	def test_every_vanilla_good_has_a_call(self):
		vanilla = json.loads((ROOT / "vanilla_parsed/common/goods.json").read_text(encoding="utf-8"))
		called = set(re.findall(r"te_gdpg_good = \{ GOOD = (\w+) \}", read(GENERATED)))
		self.assertTrue(set(vanilla) <= called, sorted(set(vanilla) - called))

	def test_every_mod_good_has_a_call(self):
		called = set(re.findall(r"te_gdpg_good = \{ GOOD = (\w+) \}", read(GENERATED)))
		mod = set()
		for path in (ROOT / "common/goods").glob("*.txt"):
			mod |= {name for _, name in re.findall(r"(?m)^((?:[A-Z_]+:)?)([a-z_]+) = \{", read(path))}
		self.assertTrue(mod <= called, sorted(mod - called))

	def test_the_helper_takes_the_one_argument_the_calls_pass(self):
		body = block(strip_comments(read(EFFECTS)), "te_gdpg_good")
		self.assertEqual(set(re.findall(r"\$([A-Z_]+)\$", body)), {"GOOD"})


class WiringTest(unittest.TestCase):
	def test_the_monthly_pulse_runs_it_for_players_and_clears_the_rest(self):
		text = strip_comments(read(ON_ACTIONS))
		self.assertIn("te_gdpg_monthly_on_action", block(text, "on_monthly_pulse_country"))
		body = block(text, "te_gdpg_monthly_on_action")
		self.assertRegex(body, r"(?s)limit = \{ is_player = yes \}\s*te_gdpg_refresh = yes")
		self.assertIn("te_gdpg_clear = yes", body)

	def test_the_first_count_comes_a_week_into_a_game(self):
		text = strip_comments(read(ON_ACTIONS))
		self.assertIn("te_gdpg_seed_on_action", block(text, "on_game_started_after_lobby"))
		self.assertRegex(
			block(text, "te_gdpg_seed_on_action"),
			r"(?s)limit = \{ is_player = yes \}\s*trigger_event = \{ id = te_nation\.2 days = 7 \}",
		)
		self.assertIn("te_gdpg_refresh = yes", block(strip_comments(read(SEED_EVENT)), "te_nation.2"))

	def test_the_refresh_clears_before_it_counts(self):
		body = block(strip_comments(read(EFFECTS)), "te_gdpg_refresh")
		self.assertLess(body.index("te_gdpg_clear = yes"), body.index("te_gdpg_gen_all_goods = yes"))

	def test_a_container_leaves_its_list_before_it_is_destroyed(self):
		body = block(strip_comments(read(EFFECTS)), "te_gdpg_clear")
		self.assertLess(body.index("clear_variable_list = te_gdpg_all"), body.index("destroy_container = yes"))
		for view in ("te_gdpg_top", "te_gdpg_rest"):
			self.assertLess(body.index(f"clear_variable_list = {view}"), body.index("destroy_container = yes"))

	def test_both_layouts_mount_the_section(self):
		text = strip_comments(read(GUI))
		self.assertIn("te_nation_section_gdp = {}", block(text, "type te_nation_tab_sections"))
		self.assertIn("te_nation_section_gdp = {", block(text, "type te_nation_wide_sections"))

	def test_the_help_page_explains_it(self):
		body = block(strip_comments(read(GUI)), "type te_nation_help_body")
		self.assertIn('"te_nation_how_gdp"', body)


class NamesTest(unittest.TestCase):
	"""What the tab reads is what the script writes."""

	def setUp(self):
		self.script = strip_comments(read(EFFECTS))
		self.gui = strip_comments(read(GUI))
		self.section = block(self.gui, "type te_nation_section_gdp") + block(self.gui, "type te_nation_gdpg_row")

	def test_every_list_the_tab_reads_is_one_the_script_fills(self):
		read_lists = set(re.findall(r"GetList\('(\w+)'\)", self.section))
		self.assertEqual(read_lists, {"te_gdpg_top", "te_gdpg_rest"})
		for name in read_lists:
			self.assertIn(f"add_to_variable_list = {{ name = {name} ", self.script)

	def test_every_container_variable_read_is_one_the_script_sets(self):
		section_loc = "\n".join(
			line for path in LOC_DIR.glob("*.yml") for line in read(path).splitlines() if "te_nation_gdpg_" in line
		)
		read_vars = set(re.findall(r"(?:Var|GetVariableValue)\('(\w+)'\)", self.section + section_loc))
		self.assertTrue(read_vars, "the tab reads no container variable")
		written = set(re.findall(r"set_variable = \{\s*name = (\w+)", self.script))
		self.assertEqual(sorted(read_vars - written), [])

	def test_every_script_value_read_exists(self):
		values = read(VALUES)
		section_loc = "\n".join(
			line for path in LOC_DIR.glob("*.yml") for line in read(path).splitlines() if "te_nation_gdpg_" in line
		)
		names = set(re.findall(r"ScriptValue\('(te_gdpg_\w+)'\)", self.section + read(EFFECTS) + section_loc))
		self.assertIn("te_gdpg_gdp_w_disp", names)
		for name in names:
			self.assertRegex(values, rf"(?m)^{name} = ", name)


	def test_every_loc_key_the_section_names_exists(self):
		keys = loc_keys()
		named = set(re.findall(r'text = "(te_nation_\w+)"', self.section))
		named |= set(re.findall(r'tooltip = "(te_nation_\w+)"', self.section))
		named |= set(re.findall(r"SelectLocalization\(.*?'(te_nation_gdpg_\w+)', '(te_nation_gdpg_\w+)'", self.section)[0])
		named |= {"te_nation_how_gdp", "te_nation_how_sub_gdp"}
		self.assertTrue(named)
		self.assertEqual(sorted(named - keys), [])


class GrossOutputTest(unittest.TestCase):
	"""The goods' total is gross output, about three times a week of GDP late in a game (the owner asked why,
	2026-12-04): the section says so and shows a week of the engine's GDP beside it, read at the same count."""

	def test_the_count_keeps_a_week_of_gdp_and_the_clear_drops_it(self):
		script = strip_comments(read(EFFECTS))
		self.assertRegex(
			block(script, "te_gdpg_refresh"),
			r"(?s)name = te_gdpg_gdp_w\s*value = \{\s*value = gdp\s*divide = 52\s*\}",
		)
		self.assertIn("remove_variable = te_gdpg_gdp_w", block(script, "te_gdpg_clear"))

	def test_the_gdp_line_follows_the_total(self):
		section = block(strip_comments(read(GUI)), "type te_nation_section_gdp")
		total, gdp = section.index('"te_nation_gdpg_total_row"'), section.index('"te_nation_gdpg_gdp_row"')
		self.assertLess(total, gdp)
		self.assertLess(gdp, section.index("datamodel = \"[Country.MakeScope.GetList('te_gdpg_top')]\""))
		self.assertIn('tooltip = "te_nation_gdpg_gdp_row_tt"', section)

	def test_the_total_is_named_gross_output_and_its_hover_says_why_it_exceeds_gdp(self):
		lines = {
			key: text for path in LOC_DIR.glob("*.yml")
			for key, text in re.findall(r'(?m)^\s+(te_nation_gdpg_\w+):\d*\s+"(.*)"\s*$', read(path))
		}
		self.assertTrue(lines["te_nation_gdpg_total_row"].startswith("Gross Output:"))
		self.assertIn("te_gdpg_gross_ratio_disp", lines["te_nation_gdpg_total_row_tt"])
		self.assertIn("the value that each building adds", lines["te_nation_gdpg_total_row_tt"])
		self.assertIn("inputs", lines["te_nation_gdpg_gdp_row_tt"])


if __name__ == "__main__":
	unittest.main()
