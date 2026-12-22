"""Issue #2202: a law that forbids monopolies ends the monopoly charters, or grandfathers them for ten years.

Antitrust Enforcement and Laissez-Faire carry country_forbid_monopoly_bool (private_actors_config.MONOPOLY_FORBIDDING).
Read in game on 2026-12-01: the engine strips every company monopoly once, within days of such a law coming into force,
and leaves the mod's te_pa_charter alone; add_company_monopoly works under the law and holds. The owner's design: when
such a law comes into force in a country whose firms hold charters, one decision covers them all, by default "The law
applies to all" (every charter ends), or "Existing charters stand" (each ten more years, for Favor, at the Petty
Bourgeoisie's approval and five years of -5 legitimacy). A player decides in te_pa.5, an AI government by the same two
effects (it keeps them when a chartered firm is Favored). No new charter is granted under such a law.

What is pinned here (docs/systems/mod_systems/private_actors.md § The State's Actions, "A law that forbids
monopolies"):

- the generated reads of MONOPOLY_FORBIDDING: the trigger, the law's number, its name, and the monopoly's removal (a
  branch a firm type, the charter grant's building type);
- the detection: a charter standing undecided under such a law asks for the decision, a player's event marked out
  before it fires (and the mark dropped by its answer, by no such law, and by a revolution's win);
- both options' effects, the sunset and its drop, the monthly grant again, and the legitimacy cost's one refresh site;
- no new charter under such a law (the petition, its grant, Grant a Charter and its greyed reason);
- the AI's choice, the event's weights and default;
- the rule off and the clear, and the self-check's pairs;
- the ledger codes, the probe's tiers, the loc and the numbers the owner gave.

Run: .venv/bin/python -m pytest test_pa_charter_law.py -q
"""

import re
import sys
import unittest
from pathlib import Path
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_ai_probe  # noqa: E402
import gen_private_actors as gen  # noqa: E402
import private_actors_config as cfg  # noqa: E402

TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"
TRUST_TRIGGERS = "common/scripted_triggers/te_pa_trust_triggers.txt"
TRUST_VALUES = "common/script_values/te_pa_trust_values.txt"
ACTIONS_EFFECTS = "common/scripted_effects/te_pa_actions_effects.txt"
ACTIONS_TRIGGERS = "common/scripted_triggers/te_pa_actions_triggers.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
DEBUG_EFFECTS = "common/scripted_effects/te_pa_debug_effects.txt"
GEN_EFFECTS = "common/scripted_effects/te_pa_gen_effects.txt"
GEN_TRIGGERS = "common/scripted_triggers/te_pa_gen_triggers.txt"
GEN_VALUES = "common/script_values/te_pa_gen_values.txt"
GEN_CUSTOM = "common/customizable_localization/te_pa_gen_custom_loc.txt"
CUSTOM = "common/customizable_localization/te_pa_custom_loc.txt"
MODIFIERS = "common/static_modifiers/te_pa_modifiers.txt"
EVENTS = "events/te_pa_trust_events.txt"
LOC_DIR = ROOT / "localization" / "english"


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def no_comments(body: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in body.splitlines())


def block(rel: str, name: str) -> str:
    """A top-level block's body, comments dropped."""
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return no_comments(body[start:end])


def flat(body: str) -> str:
    return " ".join(body.split())


def loc() -> dict[str, str]:
    out = {}
    for path in LOC_DIR.glob("*.yml"):
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r'^ ([\w.]+):\d* "(.*)"\s*(#.*)?$', line)
            if m:
                out[m.group(1)] = m.group(2)
    return out


_PLAN = None


def plan():
    global _PLAN
    if _PLAN is None:
        _PLAN = gen.build_plan(gen.load_state())
    return _PLAN


def values(rel: str) -> dict[str, str]:
    return dict(re.findall(r"(?m)^(te_pa_\w+) = (-?[\d.]+)\s*$", text(rel)))


class GeneratedTest(unittest.TestCase):
    """The table is read in one place: the generator writes every read of it."""

    def test_the_trigger_is_the_table(self):
        body = block(GEN_TRIGGERS, "te_pa_gen_forbids_monopoly")
        self.assertEqual(re.findall(r"has_law = law_type:(\w+)", body), list(cfg.MONOPOLY_FORBIDDING))
        self.assertIn("OR = {", body)

    def test_the_law_number_is_the_tables_first_in_force(self):
        laws = {law.key: law.index for law in plan().laws}
        body = block(GEN_VALUES, "te_pa_gen_forbidding_law_index")
        self.assertIn("value = 0", body)
        rungs = re.findall(r"limit = \{ has_law = law_type:(\w+) \} value = (\d+)", body)
        self.assertEqual(rungs, [(key, str(laws[key])) for key in cfg.MONOPOLY_FORBIDDING])

    def test_the_name_is_the_laws_own(self):
        body = block(GEN_CUSTOM, "te_pa_gen_forbidding_law_name")
        self.assertIn("type = country", body)
        pairs = re.findall(r"trigger = \{ has_law = law_type:(\w+) \}\s*localization_key = (\w+)", body)
        self.assertEqual(pairs, [(key, key) for key in cfg.MONOPOLY_FORBIDDING])
        self.assertIn(f"localization_key = {gen.LAW_UNKNOWN_KEY}", body)

    def test_the_removal_takes_the_granted_type_where_it_is_held(self):
        # Issue #2490: both are ladders on te_pa_ch_bt, the building type the charter was granted on, for a type with
        # more than one candidate main type
        def by_type(name):
            parts = re.split(r"(?=limit = \{ is_company_type = company_type:)", block(GEN_EFFECTS, name))[1:]
            return {re.match(r"limit = \{ is_company_type = company_type:([\w-]+) \}", part).group(1): part
                    for part in parts}

        grant = by_type("te_pa_gen_charter_grant")
        remove = by_type("te_pa_gen_charter_remove")
        self.assertEqual(len(remove), len(plan().sectors))
        self.assertEqual(set(remove), set(grant))
        for company, part in remove.items():
            with self.subTest(company=company):
                pairs = re.findall(r"limit = \{ company_has_building_type_monopoly = bt:(\w+) \}\s*"
                                   r"owner = \{ remove_monopoly = bt:(\w+) \}", part)
                self.assertTrue(pairs)
                for held, removed in pairs:
                    self.assertEqual(held, removed)
                self.assertEqual(sorted(r for _h, r in pairs),
                                 sorted(re.findall(r"add_company_monopoly = bt:(\w+)", grant[company])))
                # each building type its index in both ladders
                self.assertEqual(re.findall(r"var:te_pa_ch_bt \?= (\d+) \}", part),
                                 re.findall(r"var:te_pa_ch_bt \?= (\d+) \}", grant[company]))

    def test_the_generator_writes_them(self):
        outputs = gen.plan_outputs(gen.load_state())
        for rel, name in ((GEN_TRIGGERS, "te_pa_gen_forbids_monopoly"), (GEN_VALUES, "te_pa_gen_forbidding_law_index"),
                          (GEN_CUSTOM, "te_pa_gen_forbidding_law_name"), (GEN_EFFECTS, "te_pa_gen_charter_remove")):
            with self.subTest(name=name):
                self.assertIn(f"\n{name} = {{", outputs[Path(rel)])


class DetectionTest(unittest.TestCase):
    """te_pa_ch_monthly asks for the decision while a charter stands undecided under a law that forbids monopolies,
    however the law or the charter arrived, and once: both answers leave none undecided."""

    @classmethod
    def setUpClass(cls):
        cls.body = block(TRUST_EFFECTS, "te_pa_ch_monthly")

    def test_the_monthly_pulse_runs_it(self):
        monthly = block(CORE_EFFECTS, "te_pa_monthly")
        rule_on = monthly[monthly.index("else_if"):]
        self.assertIn("te_pa_ch_monthly = yes", rule_on)

    def test_an_undecided_charter_under_such_a_law_asks_unless_the_event_is_out(self):
        body = flat(self.body)
        self.assertIn("if = { limit = { te_pa_gen_forbids_monopoly = yes } if = { limit = { NOT = { has_variable = "
                      "te_pa_ch_asked } any_company = { te_pa_ch_undecided = yes } }", body)

    def test_undecided_is_chartered_and_not_grandfathered(self):
        # a review of 2026-12-01: a latch on the law's arrival never asked about a charter that came later (a rebel
        # winner that had latched with none of its own, a firm passing to the country), so the charter is what asks
        self.assertEqual(flat(block(TRUST_TRIGGERS, "te_pa_ch_undecided")),
                         "te_pa_ch_undecided = { has_variable = te_pa_charter NOT = { has_variable = te_pa_ch_until }")

    def test_the_mark_is_set_before_the_event_fires(self):
        body = self.body
        self.assertLess(body.index("set_variable = { name = te_pa_ch_asked value = 1 }"),
                        body.index("trigger_event = { id = te_pa.5 popup = yes }"))

    def test_the_mark_goes_with_the_last_such_law_and_with_the_answer(self):
        body = flat(self.body)
        self.assertIn("else = { te_pa_drop = { VAR = te_pa_ch_asked } te_pa_drop = { VAR = te_pa_ch_laws } }", body)
        for name in ("te_pa_ch_end_all", "te_pa_ch_keep_all"):
            with self.subTest(name=name):
                self.assertIn("te_pa_drop = { VAR = te_pa_ch_asked }", block(TRUST_EFFECTS, name))

    def test_a_revolutions_winner_drops_the_mark(self):
        # the loser's te_pa.5 died with it; the winner inherits the mark (variables merge) and would never be asked
        body = flat(block(CORE_EFFECTS, "te_pa_repair_after_civil_war"))
        self.assertIn("if = { limit = { var:te_cw_rebels_won ?= 1 } te_pa_drop = { VAR = te_pa_ch_asked } }", body)

    def test_a_player_gets_the_event_an_ai_decides_at_once(self):
        body = flat(self.body)
        self.assertIn("if = { limit = { is_ai = no } set_variable = { name = te_pa_ch_asked value = 1 } "
                      "trigger_event = { id = te_pa.5 popup = yes } } "
                      "else_if = { limit = { te_pa_ch_ai_keeps = yes } te_pa_ch_keep_all = yes } "
                      "else = { te_pa_ch_end_all = yes }", body)

    def test_the_ai_keeps_them_for_a_favored_chartered_firm(self):
        body = flat(block(TRUST_TRIGGERS, "te_pa_ch_ai_keeps"))
        self.assertEqual(body, "te_pa_ch_ai_keeps = { any_company = { te_pa_ch_undecided = yes "
                               "var:te_pa_posture ?= 1 }")


class EndTest(unittest.TestCase):
    """"The law applies to all": every charter ends at once, with its monopoly; nothing else is charged to the firm."""

    def test_every_charter_ends(self):
        body = flat(block(TRUST_EFFECTS, "te_pa_ch_end_all"))
        self.assertIn("save_scope_as = te_pa_home", body)
        self.assertIn("custom_tooltip = te_pa_ch_end_tt", body)
        self.assertIn("every_company = { limit = { te_pa_ch_undecided = yes } "
                      "te_pa_pv_lapse_claw = { STAMP = te_pa_fv_charter_month DUE = te_pa_fv_charter_due } "
                      "te_pa_charter_end = { VERB = 255 } }", body)
        # the law's number staged for the lines, and dropped in the same effect
        self.assertLess(body.index("set_variable = { name = te_pa_ch_law value = te_pa_gen_forbidding_law_index }"),
                        body.index("every_company"))
        self.assertIn("remove_variable = te_pa_ch_law", body[body.index("every_company"):])

    def test_the_end_removes_the_monopoly_and_the_record(self):
        body = block(TRUST_EFFECTS, "te_pa_charter_end")
        for line in ("te_pa_gen_charter_remove = yes", "te_pa_drop = { VAR = te_pa_charter }",
                     "te_pa_drop = { VAR = te_pa_ch_until }", "te_pa_ledger_firm = { VERB = $VERB$ }",
                     "te_pa_row_sync = yes"):
            with self.subTest(line=line):
                self.assertIn(line, body)
        # the line names the law, read only where it is staged (a hover writes nothing)
        guarded = flat(body[body.index("if = {"):])
        self.assertIn("scope:te_pa_home = { has_variable = te_pa_ch_law }", guarded)
        self.assertIn("set_variable = { name = te_pa_l_law value = scope:te_pa_home.var:te_pa_ch_law }", guarded)

    def test_no_favor_lost_and_no_grievance(self):
        # nothing is charged beyond the claw (the owner's no-loop rule of 2026-12-20): the share of the charter's
        # Favor for the years not served goes back (te_pa_pv_lapse_claw), and the end drops its record
        for name in ("te_pa_ch_end_all", "te_pa_charter_end"):
            body = block(TRUST_EFFECTS, name)
            for allowed in ("te_pa_pv_lapse_claw = { STAMP = te_pa_fv_charter_month DUE = te_pa_fv_charter_due }",
                            "te_pa_drop = { VAR = te_pa_fv_charter_due }"):
                body = body.replace(allowed, "")
            body = re.sub(r"#[^\n]*", "", body)
            with self.subTest(name=name):
                self.assertNotIn("te_pa_favor_set", body)
                self.assertNotIn("te_pa_griev", body)
                self.assertNotIn("te_pa_fv_", body)

    def test_the_cartel_is_then_an_unchartered_one(self):
        # the cartel's lawfulness and the quarter read the charter alone: with it gone, the antitrust law decides
        lawful = block(TRUST_TRIGGERS, "te_pa_cartel_lawful")
        self.assertIn("has_variable = te_pa_charter", lawful)
        quarter = flat(block(TRUST_EFFECTS, "te_pa_cartel_quarter"))
        self.assertIn("AND = { NOT = { has_variable = te_pa_charter } OR = { te_pa_v_power < te_pa_cartel_end_value ", quarter)


class KeepTest(unittest.TestCase):
    """"Existing charters stand": ten more years each, the monopoly granted again, Favor for each, and the price."""

    @classmethod
    def setUpClass(cls):
        cls.body = block(TRUST_EFFECTS, "te_pa_ch_keep_all")
        cls.loop = flat(cls.body[cls.body.index("every_company"):cls.body.index("remove_variable = te_pa_ch_law")])

    def test_each_firm(self):
        for line in ("limit = { te_pa_ch_undecided = yes }",
                     "set_variable = { name = te_pa_ch_until value = te_pa_ch_until_value }",
                     "te_pa_gen_charter_grant = yes",
                     "te_pa_ledger_firm = { VERB = 256 }",
                     "te_pa_row_sync = yes"):
            with self.subTest(line=line):
                self.assertIn(line, self.loop)
        # the Favor, its stamp and the line's size only where it is due (FavorOnceTest)
        self.assertIn("clear_saved_scope = te_pa_l_size if = { limit = { te_pa_ch_fv_due = yes } "
                      "set_variable = { name = te_pa_ch_fv_month value = te_history_month_index } "
                      "te_pa_favor_set = { BY = te_pa_favor_charter WHY = earned } "
                      "save_scope_value_as = { name = te_pa_l_size value = te_pa_favor_charter } } "
                      "te_pa_ledger_firm = { VERB = 256 }", self.loop)

    def test_not_a_new_grant(self):
        # the record of a charter is kept, not granted again: no Connections, no new charter mark, no charter Favor wait
        self.assertNotIn("te_pa_charter_grant = yes", self.body)
        self.assertNotIn("set_variable = { name = te_pa_charter ", self.body)
        self.assertNotIn("te_pa_fv_charter", self.body)

    def test_the_petty_bourgeoisie_once_for_all(self):
        outside = flat(self.body[self.body.index("remove_variable = te_pa_ch_law"):])
        self.assertIn("ig:ig_petty_bourgeoisie ?= { remove_modifier_if_exists_effect = { MODIFIER = te_pa_charter_resented }"
                      " add_modifier = { name = te_pa_charter_resented days = normal_modifier_time is_decaying = yes } }",
                      outside)
        self.assertNotIn("te_pa_charter_resented", self.loop)
        # the same modifier, the same term, as a charter granted (te_pa_charter_cost)
        cost = flat(block(TRUST_EFFECTS, "te_pa_charter_cost"))
        self.assertIn("add_modifier = { name = te_pa_charter_resented days = normal_modifier_time is_decaying = yes }",
                      cost)

    def test_the_legitimacy_cost_is_said_and_stamped(self):
        outside = flat(self.body[self.body.index("remove_variable = te_pa_ch_law"):])
        self.assertIn("custom_tooltip = { text = te_pa_ch_legit_tt set_variable = { name = te_pa_ch_legit_until "
                      "value = te_pa_ch_legit_until_value } }", outside)

    def test_the_tooltips_say_it(self):
        for key in ("te_pa_ch_keep_tt", "te_pa_ch_keep_favor_tt", "te_pa_ch_keep_favor_some_tt",
                    "te_pa_ch_keep_favor_none_tt"):
            with self.subTest(key=key):
                self.assertIn(f"custom_tooltip = {key}", self.body)

    def test_the_country_stamps_the_laws_it_grandfathers_under(self):
        self.assertIn("set_variable = { name = te_pa_ch_laws value = te_pa_gen_forbidding_law_set }", self.body)

    def test_no_price_with_nothing_to_keep(self):
        # a second te_pa.5 answered after the first finds every charter decided: no legitimacy, no approval
        body = flat(self.body)
        self.assertTrue(body.startswith("te_pa_ch_keep_all = { if = { limit = { any_company = { "
                                        "te_pa_ch_undecided = yes } }"), body[:120])


class GrandfatheredMonthTest(unittest.TestCase):
    """The walk of the grandfathered charters: the sunset dropped, the end at ten years, the monopoly granted again."""

    @classmethod
    def setUpClass(cls):
        body = block(TRUST_EFFECTS, "te_pa_ch_monthly")
        start = body.index("every_company = {\n\t\t\tlimit = { te_pa_ch_grandfathered = yes }")
        cls.walk = body[start:body.index("remove_variable = te_pa_ch_law", start)]
        cls.body = body

    def test_the_law_staged_for_the_walk(self):
        self.assertLess(self.body.index("set_variable = { name = te_pa_ch_law value = te_pa_gen_forbidding_law_index }"),
                        self.body.index("every_company = {\n\t\t\tlimit = { te_pa_ch_grandfathered = yes }"))

    def test_the_order(self):
        walk = flat(self.walk)
        dropped = walk.index("if = { limit = { owner = { te_pa_gen_forbids_monopoly = no } } "
                             "remove_variable = te_pa_ch_until te_pa_row_sync = yes }")
        ended = walk.index("else_if = { limit = { te_pa_wait_over = { VAR = te_pa_ch_until } } "
                           "te_pa_charter_end = { VERB = 257 } }")
        later = walk.index("else_if = { limit = { var:te_pa_ch_until < te_pa_ch_until_value }")
        self.assertLess(dropped, ended)
        self.assertLess(ended, later)

    def test_granted_again_only_where_gone_and_not_in_the_month_of_the_choice(self):
        walk = flat(self.walk)
        later = walk[walk.index("var:te_pa_ch_until < te_pa_ch_until_value"):]
        self.assertIn("if = { limit = { te_pa_gen_charter_held = no } te_pa_gen_charter_grant = yes }", later)

    def test_the_sunset_is_ten_years(self):
        self.assertEqual(values(TRUST_VALUES)["te_pa_ch_years"], "10")
        until = flat(block(TRUST_VALUES, "te_pa_ch_until_value"))
        self.assertIn("value = te_pa_ch_years multiply = 12 add = te_history_month_index", until)

    def test_the_grandfathered_trigger(self):
        self.assertEqual(flat(block(TRUST_TRIGGERS, "te_pa_ch_grandfathered")),
                         "te_pa_ch_grandfathered = { has_variable = te_pa_ch_until")


class LegitimacyTest(unittest.TestCase):
    """The owner's -5 for five years, built as Favor's scandal: untimed, one refresh site, kept across a rule-off."""

    def test_the_numbers(self):
        numbers = values(TRUST_VALUES)
        self.assertEqual(numbers["te_pa_ch_legit_pts"], "5")
        self.assertEqual(numbers["te_pa_ch_legit_years"], "5")
        modifier = flat(block(MODIFIERS, "te_pa_ch_grandfathered"))
        self.assertIn(f"country_legitimacy_base_add = -{numbers['te_pa_ch_legit_pts']}", modifier)
        until = flat(block(TRUST_VALUES, "te_pa_ch_legit_until_value"))
        self.assertIn("value = te_pa_ch_legit_years multiply = 12 add = te_history_month_index", until)

    def test_one_refresh_site(self):
        adds = []
        for path in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")):
            for m in re.finditer(r"add_modifier = \{ name = te_pa_ch_grandfathered", no_comments(path.read_text(
                    encoding="utf-8-sig"))):
                adds.append(path.name)
        self.assertEqual(adds, ["te_pa_trust_effects.txt"])
        body = block(TRUST_EFFECTS, "te_pa_ch_monthly")
        refresh = flat(body[body.index("limit = { has_variable = te_pa_ch_legit_until }"):])
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_ch_grandfathered } if = { limit = { "
                      "te_pa_cn_w_open = { VAR = te_pa_ch_legit_until } } add_modifier = { name = "
                      "te_pa_ch_grandfathered } } else = { remove_variable = te_pa_ch_legit_until }", refresh)
        # last in the month: an AI government's choice, made above, lands this pulse
        self.assertGreater(body.index("has_variable = te_pa_ch_legit_until"), body.index("te_pa_ch_keep_all = yes"))

    def test_the_nation_tab_keeps_it_in_the_list(self):
        import gen_nation_tab
        self.assertIn("te_pa_ch_grandfathered", gen_nation_tab.KEEP_IN_LIST)


class NoNewCharterTest(unittest.TestCase):
    """No new charter while a law that forbids monopolies is in force: not petitioned, not granted, not by the state."""

    def test_the_petition_is_not_declared(self):
        self.assertIn("owner = { te_pa_gen_forbids_monopoly = no }", block(TRUST_TRIGGERS, "te_pa_can_declare_charter"))

    def test_a_grant_is_moot(self):
        self.assertIn("owner = { te_pa_gen_forbids_monopoly = no }", block(TRUST_TRIGGERS, "te_pa_charter_grantable"))
        grant = flat(block(TRUST_EFFECTS, "te_pa_answer_charter_grant"))
        self.assertTrue(grant.startswith("te_pa_answer_charter_grant = { if = { limit = { te_pa_charter_grantable = yes "
                                         "} te_pa_charter_grant = yes"), grant[:160])
        self.assertIn("forbids monopolies", loc()["te_pa_answer_charter_moot_tt"])

    def test_grant_a_charter_is_greyed_with_the_laws_named(self):
        self.assertIn("owner = { te_pa_gen_forbids_monopoly = no }", block(ACTIONS_TRIGGERS, "te_pa_sa_can_charter"))
        row = flat(block(ACTIONS_TRIGGERS, "te_pa_sa_can_charter_row"))
        self.assertIn("custom_tooltip = { text = te_pa_sa_charter_forbid_tt te_pa_gen_forbids_monopoly = no }", row)
        reason = loc()["te_pa_sa_charter_forbid_tt"]
        self.assertEqual(re.findall(r"\$(law_\w+)\$", reason), list(cfg.MONOPOLY_FORBIDDING))

    def test_the_only_grants_pass_the_tests(self):
        # te_pa_charter_grant is reached only from the petition's answer (behind te_pa_charter_grantable) and Grant a
        # Charter (behind its row trigger): no AI path grants one unasked
        callers = []
        for folder in ("common/scripted_effects", "common/scripted_guis", "events", "common/on_actions"):
            for path in sorted((ROOT / folder).glob("*.txt")):
                body = no_comments(path.read_text(encoding="utf-8-sig"))
                for m in re.finditer(r"\bte_pa_charter_grant = yes|\bte_pa_sa_charter = yes", body):
                    callers.append(path.name)
        self.assertEqual(sorted(callers), ["te_pa_sguis.txt", "te_pa_trust_effects.txt"])
        sgui = text("common/scripted_guis/te_pa_sguis.txt")
        self.assertIn("is_valid = { te_pa_sa_can_charter_row = yes }",
                      sgui[sgui.index("te_pa_sa_charter_sgui = {"):])


class EventTest(unittest.TestCase):
    """te_pa.5: one decision for every charter, the default ending them."""

    @classmethod
    def setUpClass(cls):
        events = text(EVENTS)
        start = events.index("\nte_pa.5 = {")
        cls.event = no_comments(events[start:])
        options = cls.event.split("option = {")[1:]
        cls.end, cls.keep = (flat(o) for o in options)

    def test_its_rule_and_picture(self):
        self.assertIn("te_pa_on = yes", self.event)
        self.assertIn('event_image = { texture = "gfx/event_pictures/industrial_monopoly.dds" }', self.event)
        sys.path.insert(0, str(ROOT / "scripts" / "image_pipeline"))
        import event_image_prompts  # noqa: PLC0415
        self.assertIn("te_pa.5", event_image_prompts.IMAGES["industrial_monopoly"]["events"])

    def test_the_end_is_the_default(self):
        self.assertIn("default_option = yes", self.end)
        self.assertNotIn("default_option", self.keep)
        self.assertIn("te_pa_ch_end_all = yes", self.end)
        self.assertNotIn("te_pa_ch_keep_all", self.end)
        self.assertIn("te_pa_ch_keep_all = yes", self.keep)
        self.assertNotIn("te_pa_ch_end_all", self.keep)

    def test_each_option_names_the_firms(self):
        for option, head in ((self.end, "te_pa_ch_end_list_tt"), (self.keep, "te_pa_ch_keep_list_tt")):
            with self.subTest(head=head):
                self.assertIn(f"custom_tooltip = {head}", option)
                for n in range(1, 5):
                    self.assertIn(f"if = {{ limit = {{ exists = scope:te_pa_ch_f{n} }} custom_tooltip = te_pa_ch_f{n}_tt }}",
                                  option)
                self.assertIn("if = { limit = { te_pa_ch_more_value > 0 } custom_tooltip = te_pa_ch_more_tt }", option)
                # the names before the effect that acts on them
                self.assertLess(option.index("te_pa_ch_f4_tt"), option.index("te_pa_ch_"
                                                                          + ("end_all" if head.startswith("te_pa_ch_end")
                                                                             else "keep_all")))

    def test_the_four_largest_are_saved(self):
        body = flat(self.event)
        for n in range(4):
            with self.subTest(position=n):
                self.assertIn(f"ordered_company = {{ limit = {{ te_pa_ch_undecided = yes }} order_by = te_pa_v_power "
                              f"position = {n} check_range_bounds = no save_scope_as = te_pa_ch_f{n + 1} }}", body)

    def test_the_ai_weights_follow_the_ai_rule(self):
        # one option at weight 0 whichever way te_pa_ch_ai_keeps reads, so a country whose player leaves before
        # answering gets the AI's answer, not a 2-to-1 draw
        self.assertIn("ai_chance = { base = 1 modifier = { trigger = { te_pa_ch_ai_keeps = yes } factor = 0 } }",
                      self.end)
        self.assertIn("ai_chance = { base = 0 modifier = { trigger = { te_pa_ch_ai_keeps = yes } add = 2 } }", self.keep)

    def test_the_text(self):
        strings = loc()
        for key in ("te_pa.5.t", "te_pa.5.d", "te_pa.5.d_one", "te_pa.5.f", "te_pa.5.a", "te_pa.5.b",
                    "te_pa_ch_end_list_tt", "te_pa_ch_keep_list_tt", "te_pa_ch_end_tt", "te_pa_ch_keep_tt",
                    "te_pa_ch_keep_favor_tt", "te_pa_ch_legit_tt", "te_pa_ch_more_tt", "te_pa_ch_grandfathered",
                    "te_pa_ch_grandfathered_desc", "te_pa_cartel_status_grandfathered"):
            with self.subTest(key=key):
                self.assertIn(key, strings)
        for key in ("te_pa.5.d", "te_pa.5.d_one"):
            with self.subTest(key=key):
                self.assertIn("[ROOT.GetCountry.GetCustom('te_pa_gen_forbidding_law_name')]", strings[key])
        self.assertIn("te_pa_ch_count_value", strings["te_pa.5.d"])
        for n in range(1, 5):
            self.assertEqual(strings[f"te_pa_ch_f{n}_tt"], f"[SCOPE.sCompany('te_pa_ch_f{n}').GetName]")


class RuleAndClearTest(unittest.TestCase):
    """Off pauses, on resumes; a firm cleared takes its sunset with it."""

    def test_the_teardown_removes_the_modifier_and_keeps_the_month(self):
        teardown = block(CORE_EFFECTS, "te_pa_teardown")
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_ch_grandfathered }", teardown)
        self.assertNotIn("te_pa_ch_legit_until", teardown)
        self.assertNotIn("te_pa_ch_until", teardown)

    def test_the_resume_moves_both_stamps(self):
        resume = block(ACTIONS_EFFECTS, "te_pa_actions_resume")
        country, firms = resume[:resume.index("every_company")], resume[resume.index("every_company"):]
        self.assertIn("te_pa_month_shift = { VAR = te_pa_ch_legit_until }", country)
        self.assertIn("te_pa_month_shift = { VAR = te_pa_ch_until }", firms)

    def test_the_clear_drops_the_sunset(self):
        self.assertIn("te_pa_drop = { VAR = te_pa_ch_until }", block(TRUST_EFFECTS, "te_pa_trust_clear"))

    def test_the_row_shows_the_years_left(self):
        sync = block(CORE_EFFECTS, "te_pa_row_sync")
        self.assertIn("set_variable = { name = te_pa_ch_left value = te_pa_ch_left_value }", sync)
        self.assertIn("te_pa_copy_from = { FIRM = te_pa_sync_firm FROM = te_pa_ch_left TO = te_pa_r_ch_left }", sync)
        status = flat(block(CUSTOM, "te_pa_cartel_status"))
        grandfathered = status.index("localization_key = te_pa_cartel_status_grandfathered")
        self.assertLess(grandfathered, status.index("localization_key = te_pa_cartel_status_charter"))
        self.assertIn("te_pa_r_ch_left", loc()["te_pa_cartel_status_grandfathered"])
        left = flat(block(TRUST_VALUES, "te_pa_ch_left_value"))
        self.assertIn("value = var:te_pa_ch_until subtract = te_history_month_index divide = 12 ceiling = yes min = 0",
                      left)
        # the cartel card on the firm's page says it in a line of its own
        gui = pa_gui(ROOT)
        line = gui[gui.index('tooltip = "te_pa_det_charter_left_tt"') - 200:]
        self.assertIn("ScriptContainer.GetVariableValue('te_pa_r_ch_left'), '(CFixedPoint)0'", line[:400])
        self.assertIn("te_pa_r_ch_left", loc()["te_pa_det_charter_left"])


class SelfCheckTest(unittest.TestCase):
    """charter_grandfathered: armed after a month's grant on a firm whose window is clean; read at every monthly walk
    of it after, before the grant, a miss counted where the monopoly is gone; the verdict after te_pa_ch_sc_months
    readings, OK only with none missed; disarmed where the window is spoilt or the charter stops being grandfathered."""

    @classmethod
    def setUpClass(cls):
        body = block(TRUST_EFFECTS, "te_pa_ch_monthly")
        start = body.index("else_if = {\n\t\t\t\tlimit = { var:te_pa_ch_until < te_pa_ch_until_value }")
        cls.later = body[start:body.index("remove_variable = te_pa_ch_law", start)]
        cls.body = body

    def test_read_before_the_grant_armed_after(self):
        read = self.later.index("change_global_variable = { name = te_pa_sc_chg_reads add = 1 }")
        grant = self.later.index("te_pa_gen_charter_grant = yes")
        arm = self.later.index("set_global_variable = { name = te_pa_sc_chg_firm value = this }")
        self.assertLess(read, grant)
        self.assertLess(grant, arm)

    def test_a_miss_is_counted_and_the_verdict_waits_for_the_window(self):
        later = flat(self.later)
        self.assertIn("if = { limit = { te_pa_gen_charter_held = no } change_global_variable = { name = "
                      "te_pa_sc_chg_miss add = 1 } }", later)
        self.assertIn("limit = { global_var:te_pa_sc_chg_reads >= te_pa_ch_sc_months }", later)
        self.assertIn("limit = { global_var:te_pa_sc_chg_miss ?= 0 }", later)
        # a year and a month, so a yearly strip falls inside it
        self.assertEqual(values(TRUST_VALUES)["te_pa_ch_sc_months"], "13")

    def test_both_verdicts_say_what_was_read(self):
        later = self.later
        for verdict in ("OK", "BROKEN"):
            with self.subTest(verdict=verdict):
                line = later[later.index(f'debug_log = "TE_SELF_CHECK {verdict} charter_grandfathered'):]
                line = line[:line.index("\n")]
                self.assertIn("readings=[GetGlobalVariable('te_pa_sc_chg_reads').GetValue|0]", line)
                self.assertIn("missed=[GetGlobalVariable('te_pa_sc_chg_miss').GetValue|0]", line)
        ok = later[later.index("TE_SELF_CHECK OK charter_grandfathered"):]
        self.assertIn("held at every monthly reading for that many months", ok[:ok.index("\n")])
        self.assertIn("Fallback:", later[later.index("BROKEN charter_grandfathered"):])

    def test_every_global_goes(self):
        sets = set(re.findall(r"set_global_variable = \{ name = (te_pa_sc_chg_\w+)", self.body))
        removed = set(re.findall(r"remove_global_variable = (te_pa_sc_chg_\w+)", self.body))
        self.assertEqual(sets - {"te_pa_sc_chg_done"}, removed)
        self.assertEqual(removed, {"te_pa_sc_chg_firm", "te_pa_sc_chg_reads", "te_pa_sc_chg_miss"})
        # every disarm takes all three
        body = flat(self.body)
        self.assertEqual(body.count("remove_global_variable = te_pa_sc_chg_firm remove_global_variable = "
                                    "te_pa_sc_chg_reads remove_global_variable = te_pa_sc_chg_miss"),
                         body.count("remove_global_variable = te_pa_sc_chg_firm"))

    def test_disarmed_when_the_firm_is_no_longer_grandfathered(self):
        body = flat(self.body)
        self.assertIn("if = { limit = { has_global_variable = te_pa_sc_chg_firm NOT = { global_var:te_pa_sc_chg_firm ?= "
                      "{ te_pa_ch_grandfathered = yes } } } remove_global_variable = te_pa_sc_chg_firm", body)
        # and at once, in the walk, where its sunset is dropped or its ten years are out: a law back in a later
        # pulse would grandfather it again with its readings still counting
        self.assertIn("if = { limit = { has_global_variable = te_pa_sc_chg_firm this = global_var:te_pa_sc_chg_firm "
                      "OR = { owner = { te_pa_gen_forbids_monopoly = no } te_pa_wait_over = { VAR = te_pa_ch_until } } "
                      "} remove_global_variable = te_pa_sc_chg_firm", body)

    def test_a_spoilt_window_disarms_and_never_arms(self):
        later = flat(self.later)
        self.assertIn("if = { limit = { te_pa_ch_sc_clean = no } remove_global_variable = te_pa_sc_chg_firm", later)
        arm = later[later.index("te_pa_gen_charter_grant = yes"):]
        self.assertIn("te_pa_ch_sc_clean = yes", arm[:arm.index("set_global_variable = { name = te_pa_sc_chg_firm")])
        self.assertLess(later.index("save_scope_as = te_pa_ch_sc_firm"), later.index("te_pa_ch_sc_clean"))

    def test_a_new_stamp_never_hides_a_change_in_the_laws(self):
        # te_pa_ch_keep_all restamps te_pa_ch_laws: where the laws changed since, it disarms an armed firm of its
        # country first, or that firm's next reading would count the new law's strip as a miss
        keep = flat(block(TRUST_EFFECTS, "te_pa_ch_keep_all"))
        disarm = keep.index("if = { limit = { has_variable = te_pa_ch_laws NOT = { var:te_pa_ch_laws = "
                            "te_pa_gen_forbidding_law_set } has_global_variable = te_pa_sc_chg_firm "
                            "global_var:te_pa_sc_chg_firm ?= { owner = scope:te_pa_home } } "
                            "remove_global_variable = te_pa_sc_chg_firm remove_global_variable = te_pa_sc_chg_reads "
                            "remove_global_variable = te_pa_sc_chg_miss }")
        self.assertLess(disarm, keep.index("set_variable = { name = te_pa_ch_laws"))

    def test_the_clean_window(self):
        clean = flat(block(TRUST_TRIGGERS, "te_pa_ch_sc_clean"))
        # the building type its charter is on known (te_pa_ch_bt, issue #2490), the country's laws that forbid
        # monopolies as it grandfathered under, and no other grandfathered firm there with its charter on that type
        self.assertIn("has_variable = te_pa_ch_bt var:te_pa_ch_bt > 0", clean)
        self.assertIn("owner = { has_variable = te_pa_ch_laws var:te_pa_ch_laws = te_pa_gen_forbidding_law_set", clean)
        self.assertIn("NOT = { any_company = { te_pa_ch_grandfathered = yes NOT = { this = scope:te_pa_ch_sc_firm } "
                      "var:te_pa_ch_bt ?= scope:te_pa_ch_sc_firm.var:te_pa_ch_bt } }", clean)

    def test_the_law_set_is_a_bit_a_law(self):
        laws = gen.monopoly_forbidding_laws(plan())
        rendered = gen.render_monopoly_law_set(plan())
        for position, law in enumerate(laws):
            with self.subTest(law=law.key):
                self.assertIn(f"if = {{ limit = {{ has_law = law_type:{law.key} }} add = {2 ** position} }}", rendered)
        self.assertIn(rendered.strip().splitlines()[-1], text(GEN_VALUES))
        self.assertIn("te_pa_gen_forbidding_law_set = {", text(GEN_VALUES))

    def test_once_a_game(self):
        flat_later = flat(self.later)
        self.assertEqual(flat_later.count("NOT = { has_global_variable = te_pa_sc_chg_done }"), 2)
        self.assertIn("set_global_variable = { name = te_pa_sc_chg_done value = 1 }", flat_later)

    def test_its_row_in_the_playtest_list(self):
        playtest = (ROOT / "docs/testing/private-actors-playtest.md").read_text(encoding="utf-8")
        row = playtest[playtest.index("| `charter_grandfathered`"):]
        row = row[:row.index("\n")]
        self.assertIn("13", row)
        self.assertIn("missed=0", row)

    def test_charter_monopoly_disarms_under_such_a_law(self):
        read = flat(block(DEBUG_EFFECTS, "te_pa_debug_charter_read"))
        self.assertIn("global_var:te_pa_sc_charter_firm ?= { owner = { te_pa_gen_forbids_monopoly = yes } }", read)


class FavorOnceTest(unittest.TestCase):
    """Grandfathering earns its Favor once in te_pa_favor_again_years a firm; the rest of "stand" happens all the same,
    and nothing promises Favor to a firm that will get none."""

    def test_the_gate_is_the_systems_ten_years(self):
        due = flat(block(TRUST_TRIGGERS, "te_pa_ch_fv_due"))
        self.assertEqual(due, "te_pa_ch_fv_due = { OR = { NOT = { has_variable = te_pa_ch_fv_month } "
                              "var:te_pa_ch_fv_month <= te_pa_fv_again_cut }")
        cut = flat(block("common/script_values/te_pa_favor_values.txt", "te_pa_fv_again_cut"))
        self.assertIn("te_pa_favor_again_years", cut)
        # its own stamp, not the charter grant's
        self.assertNotIn("te_pa_fv_charter_month", block(TRUST_EFFECTS, "te_pa_ch_keep_all"))

    def test_everything_else_still_happens(self):
        keep = flat(block(TRUST_EFFECTS, "te_pa_ch_keep_all"))
        gate = keep.index("if = { limit = { te_pa_ch_fv_due = yes }")
        gated = keep[gate:keep.index("te_pa_ledger_firm = { VERB = 256 }")]
        for outside in ("set_variable = { name = te_pa_ch_until", "te_pa_gen_charter_grant = yes",
                        "te_pa_ledger_firm = { VERB = 256 }", "te_pa_charter_resented",
                        "name = te_pa_ch_legit_until"):
            with self.subTest(outside=outside):
                self.assertIn(outside, keep)
                self.assertNotIn(outside, gated)

    def test_the_hover_promises_favor_only_where_it_is_paid(self):
        keep = flat(block(TRUST_EFFECTS, "te_pa_ch_keep_all"))
        self.assertIn("if = { limit = { te_pa_ch_fv_unpaid_value <= 0 } custom_tooltip = te_pa_ch_keep_favor_tt } "
                      "else_if = { limit = { te_pa_ch_fv_paying_value > 0 } custom_tooltip = "
                      "te_pa_ch_keep_favor_some_tt } else = { custom_tooltip = te_pa_ch_keep_favor_none_tt }", keep)
        for name, due in (("te_pa_ch_fv_paying_value", "yes"), ("te_pa_ch_fv_unpaid_value", "no")):
            with self.subTest(name=name):
                self.assertIn(f"limit = {{ te_pa_ch_undecided = yes te_pa_ch_fv_due = {due} }}",
                              flat(block(TRUST_VALUES, name)))
        strings = loc()
        self.assertIn("te_pa_ch_fv_paying_value", strings["te_pa_ch_keep_favor_some_tt"])
        self.assertIn("te_pa_ch_fv_unpaid_value", strings["te_pa_ch_keep_favor_some_tt"])
        for key in ("te_pa_ch_keep_favor_some_tt", "te_pa_ch_keep_favor_none_tt"):
            with self.subTest(key=key):
                self.assertIn("te_pa_favor_again_years", strings[key])

    def test_the_line_says_none_was_earned(self):
        custom = text(CUSTOM)
        variant = custom.index("localization_key = te_pa_ledger_verb_256_none")
        self.assertIn("var:te_pa_l_size ?= 0", custom[variant - 120:variant])
        self.assertLess(variant, custom.index("localization_key = te_pa_ledger_verb_256\n"))
        self.assertIn("te_pa_ledger_verb_256_none", loc())

    def test_the_stamp_resumes_is_cleared_and_kept_across_a_rule_off(self):
        resume = block(ACTIONS_EFFECTS, "te_pa_actions_resume")
        self.assertIn("te_pa_month_shift = { VAR = te_pa_ch_fv_month }", resume[resume.index("every_company"):])
        self.assertIn("te_pa_drop = { VAR = te_pa_ch_fv_month }", block(TRUST_EFFECTS, "te_pa_trust_clear"))
        import test_rule_off_teardown  # noqa: PLC0415
        for name in ("te_pa_ch_fv_month", "te_pa_ch_until", "te_pa_ch_legit_until"):
            with self.subTest(name=name):
                self.assertIn(name, test_rule_off_teardown.KEPT_ACROSS_RULE_OFF)


class LedgerTest(unittest.TestCase):
    """Codes 255-257: a line each, and a tier each in the probe's table."""

    def test_each_code_has_a_line_and_a_tier(self):
        custom = text(CUSTOM)
        strings = loc()
        for code, tier in ((255, "state"), (256, "state"), (257, "outcome")):
            with self.subTest(code=code):
                self.assertIn(f"trigger = {{ var:te_pa_l_verb ?= {code} }}\n\t\tlocalization_key = "
                              f"te_pa_ledger_verb_{code}", custom)
                self.assertIn(f"te_pa_ledger_verb_{code}", strings)
                self.assertEqual(gen_ai_probe.PA_LEDGER[code][0], tier)
        for code in (255, 256, 257):
            self.assertIn("te_pa_ledger_law", strings[f"te_pa_ledger_verb_{code}"])
        self.assertIn("te_pa_l_size", strings["te_pa_ledger_verb_256"])


if __name__ == "__main__":
    unittest.main()
