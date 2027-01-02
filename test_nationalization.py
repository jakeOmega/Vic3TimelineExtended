"""Nationalization of foreign property (docs/systems/mod_systems/nationalization.md): the switch is one trigger on a rule
that is off by default, property moves only by vanilla's own play, every way in goes through te_nz_order, the mod's other
answers to a nationalization stand back for the claim, and the teardown clears what the system leaves on a country."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EFFECTS = "common/scripted_effects/te_nz_effects.txt"
TRIGGERS = "common/scripted_triggers/te_nz_triggers.txt"
EVENTS = "events/te_nationalization_events.txt"
DECOL = "events/decolonization_events.txt"
PROTECT = "common/scripted_effects/te_pa_protect_effects.txt"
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


class FractionTriggerTest(unittest.TestCase):
	def test_radical_and_loyalist_fraction_take_a_block(self):
		"""The game rejects `radical_fraction >= x` at load and wants `radical_fraction = { value >= x }` (2027-01-02)."""
		for folder in ("common", "events"):
			for path in (ROOT / folder).rglob("*.txt"):
				bare = re.search(rb"(?<!\w)(?:radical|loyalist)_fraction\s*[<>]", path.read_bytes())
				self.assertIsNone(bare, path)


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
		question = body(code(DECOL), "decolonization_events.15")
		for call, more in (("te_nz_question_seize", r"\s*te_nz_may_seize = yes"), ("te_nz_question_notice", "")):
			self.assertRegex(question, r"limit = \{\s*te_nz_on = yes\s*te_nz_question_open = yes" + more
				+ r"\s*\}\s*custom_tooltip = \{[^{}]*hidden_effect = \{ te_nz_from_question = \{ DO = " + call)
		# The owner's firms look for the quarrel (te_nz_quarrel_with), so it has to be there first.
		for call, how in (("te_nz_question_seize", "close"), ("te_nz_question_notice", "trouble")):
			self.assertLess(question.index(call), question.index("te_pa_cn_nationalize = { HOW = " + how))


class OrderTest(unittest.TestCase):
	def test_only_vanillas_play_moves_property(self):
		"""The review of 2026-12-25: no second way of moving levels beside the engine's own."""
		effects = code(EFFECTS)
		for effect in ("remove_building", "create_building", "add_ownership", "te_pa_gen_pz_gov_write"):
			self.assertNotIn(effect, effects)
		self.assertIn("dp_force_nationalization", body(effects, "te_nz_run_play"))

	def test_every_order_asks_the_law(self):
		order = body(code(EFFECTS), "te_nz_order")
		self.assertIn("te_nz_may_take = yes", order)
		self.assertEqual(code(EFFECTS).count("name = te_nz_terms value = $TERMS$"), 1)

	def test_a_law_against_seizure_is_a_price_not_a_ban(self):
		self.assertIn("te_nz_may_seize = no", body(code("common/script_values/te_nz_values.txt"), "te_nz_inf_none"))
		self.assertIn("te_nz_law_broken", body(code(EFFECTS), "te_nz_consequences"))
		event = body(code(EVENTS), "te_nationalization.3")
		self.assertEqual(event.count("trigger = { te_nz_may_take = yes }"), 3)  # all three ways to take it
		self.assertEqual(event.count("te_nz_law_broken_tt"), 2)

	def test_notice_asks_every_gate_itself(self):
		"""Two copies of the owner's list can be open at once, and a second takeover would overwrite the first one's bill."""
		self.assertIn("te_nz_can_give_notice = yes", body(code(EFFECTS), "te_nz_give_notice"))
		self.assertEqual(body(code(EVENTS), "te_nationalization.1").count("te_nz_can_give_notice = yes"), 3)
		self.assertIn("te_nz_owes = no", body(code(EFFECTS), "te_nz_watch"))

	def test_only_the_plays_own_infamy_is_given_back(self):
		"""The review of 2026-12-25: a target figure read days later also refunded whatever else had been charged."""
		play = body(code(EFFECTS), "te_nz_run_play")
		self.assertLess(play.index("resolve_play_for"), play.index("te_nz_inf1"))
		fix = body(code("common/script_values/te_nz_values.txt"), "te_nz_infamy_fix")
		self.assertNotRegex(fix, r"\binfamy\b")

	def test_delayed_events_have_no_trigger(self):
		"""The engine drops a delayed event whose trigger is false on the day it is queued."""
		effects, events = code(EFFECTS), code(EVENTS)
		delayed = set(re.findall(r"trigger_event = \{ id = (te_nationalization\.\d+) days", effects))
		self.assertEqual(delayed, {f"te_nationalization.{n}" for n in (3, 4, 5, 11, 12, 90, 91, 92, 93)})
		for event in delayed:
			self.assertNotRegex(body(events, event), r"(?m)^\ttrigger = \{")

	def test_a_decree_is_queued_once_a_day(self):
		"""A pulse on the day of signing queued a second .90, which opened the play on the day the treaty ended."""
		effects = code(EFFECTS)
		self.assertIn("name = te_nz_queued value = 1 days = 3", body(effects, "te_nz_order"))
		month = body(effects, "te_nz_matter_month")
		self.assertLess(month.index("has_variable = te_nz_queued"), month.index("te_nationalization.90"))

	def test_no_price_without_a_matter(self):
		price = body(code(EFFECTS), "te_nz_price_up")
		self.assertLess(price.index("has_variable = te_nz_who"), price.index("name = te_nz_rate"))

	def test_an_answer_gives_the_host_its_own_time(self):
		"""The notice outlives the owner's three months, and has to outlive the host's three after them."""
		reply = body(code(EFFECTS), "te_nz_reply_with")
		self.assertIn("set_variable = { name = te_nz_notice value = 1 days = 100 }", reply)

	def test_a_country_not_yet_surveyed_has_a_pressure_to_weigh(self):
		"""The Question comes on independence day: te_nationalization.3 read te_nz_pressure unset (2026-12-25)."""
		price = body(code(EFFECTS), "te_nz_price_up")
		# A survey from before the country lost its independence is no better than none.
		self.assertNotIn("has_variable = te_nz_share", price)
		self.assertLess(price.index("te_nz_survey = yes"), price.index("name = te_nz_pressure value = te_nz_pressure_value"))
		for event in ("te_nationalization.2", "te_nationalization.3"):
			self.assertRegex(body(code(EVENTS), event), r"immediate = \{[^=]*(?:save_scope_as = te_nz_who\s*scope:te_nz_host = \{ )?te_nz_price_up = yes")

	def test_a_choice_cancels_by_default(self):
		"""An event a player lets lapse takes nothing."""
		events = code(EVENTS)
		for event, option in (("1", "e"), ("3", "g")):
			text = body(events, f"te_nationalization.{event}")
			default = [part for part in text.split("\n\toption = {")[1:] if "default_option = yes" in part]
			self.assertEqual(len(default), 1)
			self.assertIn(f"name = te_nationalization.{event}.{option}", default[0])
			self.assertNotIn("te_nz_order", default[0])


class PriceTest(unittest.TestCase):
	"""The owner's ruling of 2026-12-28: the construction price, without Development Cost Scaling."""

	def test_development_cost_scaling_is_left_out(self):
		values = code("common/script_values/te_nz_values.txt")
		self.assertEqual(body(values, "te_nz_point_price").split(), "value = te_pa_pz_point_price divide = te_cc_scale_now".split())
		rate = body(values, "te_nz_price_rate")
		self.assertRegex(rate, r"divide = define:NEconomy\|NATIONALIZATION_PER_LEVEL_COST\s*min = 1\s*$")

	def test_every_price_is_at_that_rate(self):
		effects = code(EFFECTS)
		priced = re.findall(r"name = te_nz_cost\s*value = \{(.*?)\}", effects, re.S)
		self.assertEqual(len(priced), 3)
		self.assertIn("multiply = var:te_nz_rate", priced[0])
		self.assertIn("multiply = te_nz_moved_part", priced[1])  # of the sum already priced
		self.assertIn("multiply = te_nz_price_rate", priced[2])

	def test_the_price_stands_from_the_notice(self):
		effects = code(EFFECTS)
		self.assertRegex(body(effects, "te_nz_price_up"),
			r"limit = \{ NOT = \{ has_variable = te_nz_rate \} \}\s*set_variable = \{ name = te_nz_rate value = te_nz_price_rate \}")
		self.assertIn("te_pa_drop = { VAR = te_nz_rate }", body(effects, "te_nz_clear_matter"))


	def test_the_buttons_price_is_never_counted_twice(self):
		"""nationalization_cost reads te_nz_button_price: every price of ours divides it out first."""
		self.assertNotIn("nationalization_cost(", code(EFFECTS))
		values = code("common/script_values/te_nz_values.txt")
		self.assertIn("divide = te_nz_button_in_force", body(values, "te_nz_vanilla_cost"))
		self.assertIn("is_in_same_power_bloc", body(values, "te_nz_button_in_force"))

	def test_the_buttons_price_goes_with_the_rule(self):
		pulses = code("common/on_actions/te_nz_on_actions.txt")
		off = body(pulses, "te_nz_monthly_rule_off")
		self.assertIn("te_nz_on = no", off)
		self.assertIn("te_nz_button_end = yes", off)
		self.assertIn("te_nz_on = yes", body(code(EVENTS), "te_nationalization.92"))


class WatchTest(unittest.TestCase):
	"""te_nz_watch: what relations say of vanilla's Nationalize button (NEconomy defines), which caps nothing."""

	@staticmethod
	def claims(levels, fall, before=0):
		after = max(before - fall, -100)
		return after <= before - 2.5 * levels or (after <= -99 and after <= before - 2 * levels - 5)

	def test_the_script_is_the_rule_modeled_here(self):
		values = code("common/script_values/te_nz_values.txt")
		self.assertEqual(body(values, "te_nz_seen_unpaid").split(), "value = te_nz_seen_lost multiply = 2.5".split())
		self.assertEqual(body(values, "te_nz_seen_floor").split(), "value = te_nz_seen_lost multiply = 2 add = 5".split())
		watch = body(code(EFFECTS), "te_nz_watch")
		self.assertRegex(watch, r"<= -99\s*\"relations\(scope:te_nz_who\)\" <= \{[^}]*te_nz_seen_floor")

	def test_a_notice_hides_nothing(self):
		"""Give notice, take it all unpaid by the button, withdraw: until 2026-12-25 that brought no claim."""
		watched = body(code(TRIGGERS), "te_nz_watched")
		self.assertNotIn("te_nz_who", watched)
		effects = code(EFFECTS)
		for name in ("te_nz_give_notice", "te_nz_make_deal", "te_nz_withdraw_notice"):
			self.assertTrue(body(effects, name).strip().startswith("te_nz_look = yes"), name)
		decree = body(code(EVENTS), "te_nationalization.90")
		self.assertLess(decree.index("te_nz_look = yes"), decree.index("te_nz_execute = yes"))
		step = body(effects, "te_nz_step")
		self.assertLess(step.index("te_nz_watch_all = yes"), step.index("te_nz_claim_month = yes"))

	def test_an_open_quarrel_hides_no_seizure(self):
		"""One small claim or an unpaid bill hid everything taken after it (2027-01-01)."""
		self.assertNotIn("te_nz_disputed", body(code(TRIGGERS), "te_nz_watched"))
		claimed, more = body(code(EFFECTS), "te_nz_watch").split("te_nz_consequences = yes")
		self.assertRegex(claimed, r"te_nz_disputed = no\s*te_nz_owes = no\s*\}\s*set_variable = \{ name = te_nz_who")
		self.assertIn("te_nz_seized_more = yes", more)
		costs = body(code(EFFECTS), "te_nz_seized_more")
		self.assertIn("change_infamy = te_nz_inf_none", costs)
		self.assertIn("te_nz_distrust_at_least = { AMOUNT = 1 }", costs)
		# a claimant's own answers move relations while the watch runs
		claimant = body(code(EVENTS), "te_nationalization.10") + body(code(EVENTS), "te_nationalization.12")
		for fall in re.findall(r"change_relations = \{ country = scope:te_nz_host value = -\d+ \}\s*(\S+ = \{[^\n]*)", claimant):
			self.assertIn("te_nz_forget_watch = yes", fall)

	def test_what_else_moves_relations_is_not_the_button(self):
		effects = code(EFFECTS)
		self.assertIn("change_relations = { country = scope:te_nz_host value = -10 }", body(effects, "te_nz_give_notice"))
		self.assertIn("name = te_nz_wr$N$ subtract = 10", body(effects, "te_nz_watch_allow"))
		self.assertTrue(body(effects, "te_nz_question_seize").strip().startswith("te_nz_forget_watch = yes"))
		self.assertEqual(body(effects, "te_nz_question_notice").count("te_nz_forget_watch = yes"), 2)

	def test_a_refusal_is_not_the_button_either(self):
		"""Refused, and five levels paid for in the same month: relations fell by 15, and that looked unpaid (2027-01-01)."""
		self.assertTrue(self.claims(5, 5 + 10))  # why it has to be taken out
		refusal = body(code(EVENTS), "te_nationalization.2").split("name = te_nationalization.2.c")[1]
		self.assertIn("change_relations = { country = scope:te_nz_host value = -10 }", refusal)
		self.assertIn("te_nz_refuse = yes", refusal)
		for n in (1, 2, 3):
			self.assertIn(f"te_nz_watch_allow = {{ N = {n} }}", body(code(EFFECTS), "te_nz_refuse"))

	def test_property_paid_for_never_brings_a_claim(self):
		for levels in range(5, 200):
			for each in (1, 2):  # the owner's investors, its government
				for before in range(-100, 101, 5):
					self.assertFalse(self.claims(levels, levels * each, before), (levels, each, before))

	def test_property_taken_unpaid_brings_one(self):
		for levels in range(5, 33):
			self.assertTrue(self.claims(levels, levels * 3), levels)


class ClaimTest(unittest.TestCase):
	def test_a_settled_claim_brings_no_boycott_and_no_war(self):
		effects, events = code(EFFECTS), body(code(EVENTS), "te_nationalization.10")
		for effect in ("te_nz_threaten", "te_nz_call_boycott"):
			self.assertIn("te_nz_claim_stands = yes", body(effects, effect))
		self.assertIn("te_nz_claim_stands = yes", body(code(TRIGGERS), "te_nz_can_threaten"))
		self.assertEqual(events.count("te_nz_claim_stands = yes"), 4)  # its picture of the boycott, three options
		self.assertEqual(events.count("te_nz_claim_stands = no"), 1)
		half = body(code(EVENTS), "te_nationalization.12")
		self.assertRegex(half, r"var:te_nz_claimant \?= root\s*te_nz_at_blows = no\s*\}\s*te_nz_settle")
		self.assertEqual(body(code(EVENTS), "te_nationalization.11").count("te_nz_at_blows = no"), 2)

	def test_taking_the_last_foreign_property_keeps_the_distrust(self):
		"""The entry carries the distrust, and closes on te_nz_stands: without it a full seizure cleared it at once."""
		self.assertIn("has_variable = te_nz_distrust", body(code(TRIGGERS), "te_nz_stands"))

	def test_a_boycott_without_its_claim_costs_nobody_influence(self):
		"""The claim can pass to the caller's overlord, or go with the country it was against."""
		month = body(code(EFFECTS), "te_nz_month")
		self.assertRegex(month, r"var:te_nz_claimant \?= scope:te_nz_caller\s*has_variable = te_nz_boycott_str")
		self.assertIn("remove_modifier = te_nz_boycott_kept", month)

	def test_a_claim_pressed_again_is_still_a_boycott(self):
		effects = code(EFFECTS)
		self.assertRegex(body(effects, "te_nz_note_answer"), r"has_variable = te_nz_boycott_str\s*\}\s*set_variable = \{ name = te_nz_answer value = 3 \}")
		for name in ("te_nz_answer_with", "te_nz_threat_month"):
			self.assertIn("te_nz_note_answer", body(effects, name))

	def test_a_boycott_never_turns_into_a_bonus(self):
		now = body(code("common/script_values/te_nz_values.txt"), "te_nz_boycott_now")
		self.assertRegex(now, r"\n\tmin = 0\n")

	def test_a_revolutions_winner_takes_over_claims_and_debts(self):
		repair = body(code(EFFECTS), "te_nz_repair_after_civil_war")
		for name in ("te_nz_who", "te_nz_payee", "te_nz_claimant"):
			self.assertIn(f"te_nz_repoint = {{ VAR = {name} }}", repair)
		won = code("common/on_actions/te_civil_war_on_actions.txt")
		self.assertLess(won.index("te_civil_war_resolve_sides = yes"), won.index("te_nz_repair_after_civil_war = yes"))
		self.assertLess(won.index("te_nz_repair_after_civil_war = yes"), won.index("te_civil_war_clear = yes"))


class OneQuarrelTest(unittest.TestCase):
	def test_a_decrees_play_is_no_attack_to_an_organization(self):
		"""It opens dp_force_nationalization and wins it at once: the owner's fellow members have nothing to answer."""
		decree = body(code(TRIGGERS), "te_nz_is_decree_play")
		self.assertIn("var:te_nz_who ?= scope:target", decree)
		run = body(code(EFFECTS), "te_nz_run_play")
		self.assertLess(run.index("name = te_nz_got value = 0"), run.index("create_diplomatic_play"))
		self.assertIn("te_nz_is_decree_play = yes", body(code("common/scripted_triggers/te_io_triggers.txt"), "te_io_play_no_attack"))

	def test_the_crisis_leaves_the_owner_to_its_claim(self):
		crisis = body(code(DECOL), "decolonization_events.19")
		self.assertEqual(crisis.count("NOT = { te_nz_quarrel_with = { OWNER = root } }"), 2)
		self.assertIn("NOT = { te_nz_quarrel_with = { OWNER = root } }", code("common/on_actions/extra_on_actions.txt"))

	def test_private_actors_leave_the_owner_to_its_claim(self):
		effects = code(PROTECT)
		self.assertIn("te_nz_quarrel_with", body(effects, "te_pa_pr_nat_petition"))
		month = body(effects, "te_pa_gp_avenge_month")
		self.assertLess(month.index("te_nz_squared"), month.index("te_pa_gp_break"))
		self.assertLess(month.index("te_nz_claimant"), month.index("te_pa_gp_break"))  # the clock waits too


class BrokenWordTest(unittest.TestCase):
	def test_a_treaty_broken_early_costs_its_penalties_unless_agreed(self):
		execute = body(code(EFFECTS), "te_nz_execute")
		self.assertRegex(execute, r"has_variable = te_nz_broke \}\s*\}\s*withdraw = \{\s*country = scope:te_nz_host\s*apply_break_penalties = yes")
		self.assertEqual(execute.count("apply_break_penalties"), 1)

	def test_an_enemy_is_paid_nothing(self):
		step = body(code(EFFECTS), "te_nz_step")
		self.assertRegex(step, r"te_nz_payee_is_enemy = no\s*\}\s*te_nz_pay_month = yes")
		self.assertIn("has_war_with = prev", body(code(TRIGGERS), "te_nz_payee_is_enemy"))


class OccasionTest(unittest.TestCase):
	"""An AI takes property on an occasion, not year after year (owner, 2027-01-01)."""

	def test_an_ai_needs_an_occasion(self):
		chance = body(code("common/script_values/te_nz_values.txt"), "te_nz_ai_chance")
		self.assertTrue(chance.strip().startswith("value = 0"))
		for reason in ("has_variable = te_nz_why", "te_nz_owner_in_trouble = yes", "te_nz_public_angry = yes"):
			self.assertIn(reason, chance)
		self.assertRegex(chance, r"te_nz_public_angry = yes\s*NOT = \{ var:te_nz_inv_up \?= 1 \}")
		year = body(code(EFFECTS), "te_nz_year")
		self.assertLess(year.index("te_nz_measure = yes"), year.index("chance = te_nz_ai_chance"))

	def test_every_end_without_a_takeover_is_logged_while_the_owner_is_known(self):
		for name, how in (("te_nz_make_deal", "deal"), ("te_nz_withdraw_notice", "withdrawn"), ("te_nz_matter_month", "dropped")):
			text = body(code(EFFECTS), name)
			self.assertLess(text.index(f"TE_NZ_END how={how} "), text.index("te_nz_clear_matter = yes"), name)

	def test_every_road_to_independence_opens_it(self):
		pulses = code("common/on_actions/te_nz_on_actions.txt")
		for name in ("te_nz_on_independence", "te_nz_on_release", "te_nz_on_secession_end"):
			self.assertIn("te_nz_independent = yes", body(pulses, name))
		for rel in ("decolonization", "decolonization_war_effects"):
			text = code(f"common/scripted_effects/{rel}.txt")
			self.assertEqual(text.count("te_nz_independent = yes"), text.count("te_nct_begin = yes"))

	def test_a_revolution_opens_it(self):
		self.assertIn("te_nz_open_window = { WHY = 1 }", body(code(EFFECTS), "te_nz_repair_after_civil_war"))

	def test_the_first_reading_of_the_laws_is_no_change(self):
		watch = body(code(EFFECTS), "te_nz_law_watch")
		self.assertLess(watch.index("has_variable = te_nz_gov_was"), watch.index("te_nz_open_window"))
		self.assertIn("te_nz_forget_laws = yes", body(code("common/on_actions/te_nz_on_actions.txt"), "te_nz_monthly_rule_off"))

	def test_every_cause_has_its_words(self):
		loc = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("te_*.yml"))
		lines = code("common/customizable_localization/te_nz_custom_loc.txt")
		for key in re.findall(r"localization_key = (\w+)", lines):
			self.assertRegex(loc, rf"(?m)^ {key}:0 ")
		self.assertEqual(set(re.findall(r"te_nz_cause \?= (\d+)", lines)), {str(n) for n in range(1, 11)})
		written = set(re.findall(r"WHY = (\d+)|name = te_nz_cause value = (\d+)", code(EFFECTS)))
		self.assertEqual({a or b for a, b in written}, {str(n) for n in range(11)})
		for event in ("2", "10"):
			self.assertRegex(loc, rf"(?m)^ te_nationalization\.{event}\.d:0 [^\n]*te_nz_why_line")


class StandingAnswerTest(unittest.TestCase):
	def test_every_letter_asks_for_a_standing_answer_first(self):
		script = code(EFFECTS) + code(EVENTS)
		for letter, relay in (("2", "4"), ("10", "5")):
			self.assertEqual(len(re.findall(rf"id = te_nationalization\.{letter}\b", script)), 1)
			self.assertIn(f"id = te_nationalization.{letter} }}", body(code(EVENTS), f"te_nationalization.{relay}"))

	def test_only_a_player_has_one(self):
		self.assertIn("is_player = yes", body(code(TRIGGERS), "te_nz_answers_alone"))

	def test_it_costs_what_the_option_costs(self):
		events, effects = code(EVENTS), code(EFFECTS)
		for event, option, effect in (("2", "c", "te_nz_answer_notice"), ("10", "a", "te_nz_answer_claim")):
			choice = body(events, f"te_nationalization.{event}").split(f"name = te_nationalization.{event}.{option}\n")[1].split("\n\toption = {")[0]
			for cost in re.findall(r"(?:change_relations|ig_approval_effect) = \{[^}]*\}", choice):
				self.assertIn(cost, body(effects, effect))


class SeatsTest(unittest.TestCase):
	def test_an_ai_claimant_keeps_its_seats(self):
		"""Short of influence it would leave its organizations; attacking a fellow member, it would be expelled."""
		options = body(code(EVENTS), "te_nationalization.10").split("\n\toption = {")
		boycott, ultimatum = (next(o for o in options if f"name = te_nationalization.10.{x}\n" in o) for x in "ce")
		kept = body(code("common/static_modifiers/te_nz_modifiers.txt"), "te_nz_boycott_kept")
		cost = re.search(r"country_influence_add = -(\d+)", kept).group(1)
		self.assertRegex(boycott, rf"trigger = \{{ influence < {cost} \}}\s*factor = 0\s")
		self.assertRegex(ultimatum, r"trigger = \{ te_nz_shares_seat = yes \}\s*factor = 0\s")


class TeardownTest(unittest.TestCase):
	def test_what_outlasts_the_entry_asks_the_rule(self):
		self.assertIn("te_nz_on = yes", body(code(TRIGGERS), "te_nz_quarrel_with"))
		self.assertRegex(code("common/ai_strategies/edited_default_strategy.txt"), r"te_nz_on = yes\s*has_variable = te_nz_hold")
		self.assertIn("remove_modifier = te_nz_law_broken", body(code(EFFECTS), "te_nz_close"))

	def test_a_revolutions_winner_is_who_we_quarreled_with(self):
		repair = body(code(EFFECTS), "te_nz_repair_after_civil_war")
		for name in ("te_nz_last value = scope:te_nz_winner years = 5", "te_nz_squared value = scope:te_nz_winner days = 100"):
			self.assertIn(name, repair)

	# Timers that run out by themselves, and a figure on the owner.
	KEPT = {"te_nz_rest", "te_nz_hold", "te_nz_demanded", "te_nz_squared", "te_nz_promised",
		"te_nz_auto_sum"}  # read by the feed

	def test_the_entry_ends_with_its_debts_and_claims(self):
		effects = code(EFFECTS)
		cleared = set()
		for name in ("te_nz_close", "te_nz_clear_matter", "te_nz_end_claim", "te_nz_end_debt", "te_nz_button_end", "te_nz_button_check_after", "te_nz_forget_laws"):
			cleared |= set(re.findall(r"te_pa_drop = \{ VAR = (te_nz_\w+) \}", body(effects, name)))
		cleared |= set(re.findall(r"te_pa_drop = \{ VAR = (te_nz_\w+) \}", code("common/on_actions/te_nz_on_actions.txt")))
		removed = set(re.findall(r"remove_variable = (te_nz_\w+)", effects))
		written = set(re.findall(r"set_variable = \{\s*name = (te_nz_\w+)(?![\w$])", effects))
		numbered = {"te_nz_o", "te_nz_g", "te_nz_w", "te_nz_wr", "te_nz_wc"}  # te_nz_clear_owner, each survey
		self.assertEqual(written - cleared - removed - self.KEPT - numbered, set())


if __name__ == "__main__":
	unittest.main()
