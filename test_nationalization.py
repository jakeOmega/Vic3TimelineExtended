"""Nationalization of foreign property (docs/systems/mod_systems/nationalization.md): the switch is one trigger on a rule
that is off by default, the generated industry lists are current and disjoint, every way in goes through te_nz_order,
and the teardown clears what the system leaves on a country."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
sys.path.insert(0, str(ROOT))

import gen_nationalization as gen  # noqa: E402

EFFECTS = "common/scripted_effects/te_nz_effects.txt"
TRIGGERS = "common/scripted_triggers/te_nz_triggers.txt"
EVENTS = "events/te_nationalization_events.txt"
GEN_EFFECTS = "common/scripted_effects/te_nz_generated_effects.txt"
RULE = "te_nationalization_rule"


def code(rel):
	"""A script file without its comments."""
	text = (ROOT / rel).read_text(encoding="utf-8-sig")
	return re.sub(r"#[^\n\"]*(?=\n)", "", text)


def body(text, name):
	"""The body of the top-level `name = { ... }`."""
	match = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
	if match is None:
		raise AssertionError(f"{name} not found")
	depth, index = 1, match.end()
	while depth:
		depth += {"{": 1, "}": -1}.get(text[index], 0)
		index += 1
	return text[match.end():index - 1]


class SwitchTest(unittest.TestCase):
	def test_the_rule_is_off_by_default(self):
		rule = body(code("common/game_rules/extra_game_rules.txt"), RULE)
		self.assertIn("default = te_nationalization_basic", rule)
		self.assertIn("te_nationalization_enabled = {", rule)

	def test_one_trigger_reads_the_rule(self):
		self.assertEqual(body(code(TRIGGERS), "te_nz_on").split(), "has_game_rule = te_nationalization_enabled".split())
		readers = [
			path.relative_to(ROOT).as_posix()
			for folder in ("common", "events", "gui")
			for path in (ROOT / folder).rglob("*.*")
			if path.suffix in (".txt", ".gui") and b"te_nationalization_enabled" in path.read_bytes()
		]
		self.assertEqual(sorted(readers), ["common/game_rules/extra_game_rules.txt", TRIGGERS])

	def test_both_pulses_ask_the_switch(self):
		pulses = code("common/on_actions/te_nz_on_actions.txt")
		self.assertIn("te_nz_on = yes", body(pulses, "te_nz_monthly_country"))
		self.assertIn("te_nz_is_host = yes", body(pulses, "te_nz_yearly_country"))
		self.assertIn("te_nz_on = yes", body(code(TRIGGERS), "te_nz_is_host"))

	def test_the_nationalization_question_asks_the_switch(self):
		question = body(code("events/decolonization_events.txt"), "decolonization_events.15")
		for call in ("te_nz_from_question_all", "te_nz_from_question_some"):
			self.assertRegex(question, r"limit = \{ te_nz_on = yes \}\s*custom_tooltip = \{[^{}]*hidden_effect = \{ " + call)


class GeneratedTest(unittest.TestCase):
	def test_the_committed_files_are_current(self):
		self.assertEqual(gen.regenerate(root=ROOT, dry_run=True), [],
			"run .venv/bin/python scripts/generators/gen_nationalization.py")

	def test_a_building_belongs_to_one_industry(self):
		text = code(GEN_EFFECTS)
		seen = {}
		for number in range(1, len(gen.INDUSTRIES) + 1):
			found = set(re.findall(r"\bB = (building_\w+)", body(text, f"te_nz_take_ind_{number}")))
			self.assertTrue(found, f"industry {number} takes nothing")
			for building in found:
				self.assertNotIn(building, seen)
				seen[building] = number
		self.assertEqual(seen["building_oil_rig"], 1)
		self.assertEqual(seen["building_coal_mine"], 2)
		self.assertEqual(seen["building_railway"], 4)
		self.assertNotIn("building_construction_sector", seen)


class OrderTest(unittest.TestCase):
	def test_only_an_order_starts_a_takeover(self):
		callers = [
			path.relative_to(ROOT).as_posix()
			for folder in ("common", "events")
			for path in (ROOT / folder).rglob("*.txt")
			if b"te_nationalization.90 days" in path.read_bytes()
		]
		self.assertEqual(callers, [EFFECTS])
		self.assertIn("te_nationalization.90", body(code(EFFECTS), "te_nz_order"))

	def test_delayed_events_have_no_trigger(self):
		"""The engine drops a delayed event whose trigger is false on the day it is queued."""
		effects, events = code(EFFECTS), code(EVENTS)
		delayed = set(re.findall(r"trigger_event = \{ id = (te_nationalization\.\d+) days", effects))
		self.assertEqual(delayed, {f"te_nationalization.{n}" for n in (10, 11, 12, 90, 91)})
		for event in delayed:
			self.assertNotRegex(body(events, event), r"(?m)^\ttrigger = \{")

	def test_a_choice_cancels_by_default(self):
		"""An event a player lets lapse takes nothing."""
		events = code(EVENTS)
		for event, option in (("1", "h"), ("2", "e"), ("3", "e")):
			text = body(events, f"te_nationalization.{event}")
			default = [part for part in text.split("\n\toption = {")[1:] if "default_option = yes" in part]
			self.assertEqual(len(default), 1)
			self.assertIn(f"name = te_nationalization.{event}.{option}", default[0])
			self.assertNotIn("te_nz_order", default[0])


class TeardownTest(unittest.TestCase):
	# Timers that run out by themselves, and what the next survey or order writes before anything reads it.
	KEPT = {"te_nz_rest", "te_nz_hold", "te_nz_demanded", "te_nz_top"}

	def test_the_entry_ends_with_its_debts_and_claims(self):
		effects = code(EFFECTS)
		cleared = set()
		for name in ("te_nz_close", "te_nz_clear_order", "te_nz_end_claim"):
			cleared |= set(re.findall(r"te_pa_drop = \{ VAR = (te_nz_\w+) \}", body(effects, name)))
		removed = set(re.findall(r"remove_variable = (te_nz_\w+)", effects))
		state_scoped = {"te_nz_lv", "te_nz_hit"}
		written = {
			name for name in re.findall(r"set_variable = \{\s*name = (te_nz_\w+)(?![\w$])", effects)
			if not re.search(r"_$", name)
		}
		# The numbered ones: cleared at each survey or order (te_nz_clear_owner, _ind, _payee).
		left = {name for name in written - cleared - removed - state_scoped - self.KEPT if not re.search(r"_[glocsy]\d?$", name)}
		self.assertEqual(left, set())


if __name__ == "__main__":
	unittest.main()
