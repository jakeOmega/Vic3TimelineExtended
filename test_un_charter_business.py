# -*- coding: utf-8 -*-
"""The charter's new business (redesign phase 7): every hook the shared UN
machinery calls for the nine phase 7 decisions, requests and institutions
exists, and every topic is wired the way docs/systems/un_redesign_design.md
§0.12 says. The petition to lift sanctions (§0.12a) uses the same hooks and is
checked with them.

The two phase 7 conventions (cultural_diversity, nuclear_ban) are in
test_un_convention_registry.py's CONVENTIONS with the other conventions.

Each topic's own logic lives in its owner's files
(common/scripted_effects/un_charter_effects.txt names the owners); the shared
files reach it only through the names below. A name nothing defines is
engine-silent (an effect that does nothing, a value that reads 0), so this test
is what catches a half-wired topic.

Run: python3 -m unittest test_un_charter_business -v
"""

import os
import re
import unittest
from collections import namedtuple

REPO = os.path.dirname(os.path.abspath(__file__))


def _path(*parts):
    return os.path.join(REPO, *parts)


PROPOSE_TRIGGERS = _path("common", "scripted_triggers", "un_propose_triggers.txt")
PROPOSE_EFFECTS = _path("common", "scripted_effects", "un_propose_effects.txt")
RESOLUTION_TRIGGERS = _path("common", "scripted_triggers", "un_resolution_triggers.txt")
CHARTER_EFFECTS = _path("common", "scripted_effects", "un_charter_effects.txt")
CHARTER_VALUES = _path("common", "script_values", "un_charter_values.txt")
DOSSIER = _path("common", "script_values", "un_dossier_values.txt")
BUTTONS = _path("common", "scripted_buttons", "un_buttons.txt")
JOURNAL = _path("common", "journal_entries", "je_united_nations.txt")
VOTE_EVENTS = _path("events", "un_vote_events.txt")
WIDGET = _path("gui", "journal_entry_widgets", "un_chamber_widget.gui")
ON_ACTIONS = _path("common", "on_actions", "un_on_actions.txt")
LADDER = _path("common", "scripted_effects", "un_ladder_effects.txt")
LOC_DIR = _path("localization", "english")
ECONOMY_VALUES = _path("common", "script_values", "un_economy_values.txt")
ECONOMY_EFFECTS = _path("common", "scripted_effects", "un_economy_effects.txt")
ECONOMY_TRIGGERS = _path("common", "scripted_triggers", "un_economy_triggers.txt")

# key        the topic: un_topic_<key> and un_propose_<key>_*
# reform     the charter level it needs (0: none)
# binding    vetoable
# blocks     a veto blocks it outright (no graduated form)
# two_thirds decided by two thirds of the members with a vote
# punitive   needs grounds (a case threshold)
# accuses    names a target it accuses
# names      names a country (selects a target)
# beneficiary  its target is the requester it helps
# tabled     writes its own fields on the resolution (un_<key>_on_tabled)
# Hooks that were inlined into their one caller (the cap on scripted effects):
# their bodies now sit in the dispatcher or pulse that called them, so there is
# no name left to define or to call.
INLINED = {
    "un_justice_monthly_update", "un_order_monthly_update", "un_economy_monthly_update",
    "un_order_on_dissolve", "un_force_on_dissolve",
    "un_court_referral_on_carried", "un_court_referral_on_tabled", "un_arms_embargo_chamber_preview",
    "un_credentials_chamber_preview", "un_standing_force_on_carried", "un_standing_force_chamber_preview",
    "un_observer_request_chamber_preview", "un_food_reserve_on_carried", "un_food_reserve_chamber_preview",
    "un_ceasefire_chamber_preview", "un_ceasefire_on_tabled", "un_development_fund_on_carried",
    "un_development_fund_chamber_preview", "un_referendum_chamber_preview", "un_referendum_on_tabled",
    "un_lift_sanctions_on_carried", "un_lift_sanctions_chamber_preview",
}
Topic = namedtuple("Topic", "key reform binding blocks two_thirds punitive accuses names beneficiary tabled")

TOPICS = (
    Topic("court_referral", 1, True, False, False, False, True, True, False, True),
    Topic("arms_embargo", 1, True, False, False, True, True, True, False, False),
    Topic("credentials", 1, False, False, True, True, True, True, False, False),
    Topic("standing_force", 1, True, True, False, False, False, False, False, False),
    Topic("observer_request", 1, False, False, False, False, False, False, True, False),
    Topic("food_reserve", 0, False, False, False, False, False, False, False, False),
    Topic("ceasefire", 2, True, False, False, True, True, True, False, True),
    # No reform since 2026-10-02: a reform strengthens a standing Fund instead.
    Topic("development_fund", 0, False, False, False, False, False, False, False, False),
    Topic("referendum", 2, True, True, False, False, True, True, False, True),
    # §0.12a (2026-10-16): the sanctioned country's petition. Its proposer is
    # its target, so it names no one and helps its target.
    Topic("lift_sanctions", 0, True, True, False, False, False, False, True, False),
)
KEYS = tuple(t.key for t in TOPICS)

# Every owner provides these, once (un_charter_effects.txt).
OWNER_HOOKS = (
    "un_justice_monthly_update", "un_order_monthly_update", "un_economy_monthly_update",
    "un_justice_on_dissolve", "un_order_on_dissolve", "un_economy_on_dissolve", "un_force_on_dissolve",
    "un_food_reserve_on_aid_mission_opened",
)


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return re.sub(r"#[^\n]*", "", f.read())


def _flat(text):
    return re.sub(r"\s+", " ", text)


def _block(text, name):
    m = re.search(r"^" + re.escape(name) + r"\s*=\s*\{", text, re.M)
    if m is None:
        raise AssertionError(f"{name} not found")
    depth = 0
    for i in range(m.end() - 1, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[m.end():i]
    raise AssertionError(f"{name} is not closed")


def _defined(*dirs):
    names = set()
    for d in dirs:
        root = _path(*d.split("/"))
        for dirpath, _dirs, files in os.walk(root):
            for name in files:
                if name.endswith(".txt"):
                    names |= set(re.findall(r"^([A-Za-z_][\w.]*)\s*=\s*\{",
                                            _read(os.path.join(dirpath, name)), re.M))
    return names


def _loc():
    keys = set()
    for name in sorted(os.listdir(LOC_DIR)):
        if not name.endswith(".yml") or name.startswith("te_unused"):
            continue
        with open(os.path.join(LOC_DIR, name), encoding="utf-8-sig") as f:
            for line in f:
                m = re.match(r"^ ([A-Za-z0-9_.\-]+):\d* ", line)
                if m:
                    keys.add(m.group(1))
    return keys


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.triggers = _read(PROPOSE_TRIGGERS)
        cls.effects = _read(PROPOSE_EFFECTS)

    def test_available_asks_the_owners_case(self):
        for t in TOPICS:
            with self.subTest(key=t.key):
                body = _flat(_block(self.triggers, f"un_propose_{t.key}_available"))
                self.assertIn("je:je_united_nations ?= { has_modifier = un_member_modifier }", body)
                self.assertIn(f"un_{t.key}_case_exists = yes", body)
                # The reform is never an availability gate: the row stays listed.
                self.assertNotIn("un_charter_has_reform", body)

    def test_possible_asks_the_reform_the_cooldown_and_the_owners_gates(self):
        for t in TOPICS:
            with self.subTest(key=t.key):
                body = _flat(_block(self.triggers, f"un_propose_{t.key}_possible"))
                reforms = re.findall(r"un_charter_has_reform_tt = \{ LEVEL = (\d) TT = un_charter_needs_reform_(\d)_tt \}", body)
                if t.reform:
                    self.assertEqual(reforms, [(str(t.reform), str(t.reform))])
                else:
                    self.assertEqual(reforms, [])
                self.assertIn(f"un_resolution_topic_on_cooldown = {{ TOPIC = {t.key} }}", body)
                self.assertIn(f"un_{t.key}_can_table = yes", body)

    def test_effect_opens_its_own_topic_and_names_its_pick(self):
        for t in TOPICS:
            with self.subTest(key=t.key):
                body = _flat(_block(self.effects, f"un_propose_{t.key}_effect"))
                self.assertIn(f"un_resolution_open = {{ TOPIC = {t.key} }}", body)
                self.assertEqual(f"un_{t.key}_select_target = yes" in body, t.names)
                if f"un_{t.key}_on_tabled" not in INLINED:
                    self.assertEqual(f"un_{t.key}_on_tabled = yes" in body, t.tabled)
                if t.names:
                    self.assertIn(f"scope:un_{t.key}_pick ?= {{ save_scope_as = un_vote_target }}", body)
                    # The pick is named before the vote opens.
                    self.assertLess(body.index(f"un_{t.key}_select_target"), body.index("un_resolution_open"))


class ClassificationTests(unittest.TestCase):
    """The resolution triggers sort each topic as the design table says."""

    @classmethod
    def setUpClass(cls):
        text = _read(RESOLUTION_TRIGGERS)
        cls.lists = {
            name: set(re.findall(r"has_tag\s*=\s*un_topic_(\w+)", _block(text, name)))
            for name in ("un_resolution_is_binding", "un_resolution_veto_blocks",
                         "un_resolution_needs_supermajority", "un_resolution_is_punitive",
                         "un_resolution_accuses_target", "un_resolution_target_is_beneficiary")
        }
        thresholds = _block(_read(DOSSIER), "un_res_case_threshold")
        cls.thresholds = set(re.findall(r"has_tag\s*=\s*un_topic_(\w+)", thresholds))

    def test_each_list(self):
        for name, field in (("un_resolution_is_binding", "binding"),
                            ("un_resolution_veto_blocks", "blocks"),
                            ("un_resolution_needs_supermajority", "two_thirds"),
                            ("un_resolution_is_punitive", "punitive"),
                            ("un_resolution_target_is_beneficiary", "beneficiary")):
            with self.subTest(trigger=name):
                listed = self.lists[name] & set(KEYS)
                self.assertEqual(listed, {t.key for t in TOPICS if getattr(t, field)})

    def test_accusing_topics(self):
        # un_resolution_accuses_target lists the non-punitive accusers; the
        # punitive ones come through un_resolution_is_punitive.
        listed = (self.lists["un_resolution_accuses_target"] | self.lists["un_resolution_is_punitive"]) & set(KEYS)
        self.assertEqual(listed, {t.key for t in TOPICS if t.accuses})

    def test_a_blocked_topic_is_binding(self):
        for t in TOPICS:
            if t.blocks:
                with self.subTest(key=t.key):
                    self.assertTrue(t.binding)

    def test_each_punitive_topic_has_its_threshold(self):
        self.assertEqual(self.thresholds & set(KEYS), {t.key for t in TOPICS if t.punitive})


class HookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = _defined("common/scripted_effects")
        cls.triggers = _defined("common/scripted_triggers")
        cls.values = _defined("common/script_values")
        cls.charter = _read(CHARTER_EFFECTS)
        cls.values_text = _read(CHARTER_VALUES)

    def test_every_owner_name_is_defined(self):
        for t in TOPICS:
            names = [
                (f"un_{t.key}_case_exists", self.triggers),
                (f"un_{t.key}_can_table", self.triggers),
                (f"un_{t.key}_on_carried", self.effects),
                (f"un_{t.key}_chamber_preview", self.effects),
                (f"un_lean_interests_{t.key}", self.values),
                (f"un_{t.key}_ai_chance", self.values),
            ]
            if t.names:
                names.append((f"un_{t.key}_select_target", self.effects))
            if t.tabled:
                names.append((f"un_{t.key}_on_tabled", self.effects))
            for name, pool in names:
                if name in INLINED:
                    continue
                with self.subTest(key=t.key, name=name):
                    self.assertIn(name, pool)

    def test_every_owner_hook_is_defined(self):
        for name in OWNER_HOOKS:
            if name in INLINED:
                continue
            with self.subTest(name=name):
                self.assertIn(name, self.effects)

    def test_the_dispatchers_cover_every_topic(self):
        carried = _flat(_block(self.charter, "un_charter_on_carried"))
        lean = _flat(_block(self.values_text, "un_lean_charter_interests"))
        for t in TOPICS:
            with self.subTest(key=t.key):
                if f"un_{t.key}_on_carried" in INLINED:
                    self.assertIn(f"has_tag = un_topic_{t.key} }} }}", carried)
                else:
                    self.assertIn(f"has_tag = un_topic_{t.key} }} }} un_{t.key}_on_carried = yes", carried)
                self.assertIn(f"has_tag = un_topic_{t.key} }} }} add = un_lean_interests_{t.key}", lean)

    def test_the_shared_machinery_calls_the_dispatchers(self):
        self.assertIn("un_charter_on_carried = yes", _read(VOTE_EVENTS))
        self.assertIn("add = un_lean_charter_interests", _block(_read(DOSSIER), "un_lean_interests"))
        # The monthly pulse lapses every orphaned sanctions regime.
        self.assertIn("limit = { un_sanctions_regime_orphaned = yes }", _read(ON_ACTIONS))
        # In the dissolution's quiet half, which the rule switched off mid-game runs too (2026-11-08).
        self.assertIn("un_dissolve_quiet = yes", _block(_read(LADDER), "un_dissolve"))
        self.assertIn("un_justice_on_dissolve = yes", _block(_read(LADDER), "un_dissolve_quiet"))


def _inner(text, name):
    """The body of the first `name = { ... }` anywhere in text, not only at a line's start."""
    m = re.search(r"\b" + re.escape(name) + r"\s*=\s*\{", text)
    if m is None:
        raise AssertionError(f"{name} not found")
    depth = 0
    for i in range(m.end() - 1, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[m.end():i]
    raise AssertionError(f"{name} is not closed")


class ButtonTests(unittest.TestCase):
    def test_every_topic_has_an_ai_button_on_the_journal_entry(self):
        buttons = _read(BUTTONS)
        journal = _read(JOURNAL)
        for t in TOPICS:
            with self.subTest(key=t.key):
                body = _flat(_block(buttons, f"un_propose_{t.key}_button"))
                # The AI's alone (is_ai, the 2026-10-27 audit's UN-9): a human
                # tables from the chamber's Propose row.
                visible = _flat(_inner(body, "visible")).strip()
                if t.reform == 2:
                    # Out of view until Reform I carries, like its chamber row.
                    self.assertTrue(visible.startswith("is_ai = yes un_charter_reform_ii_in_view = yes "), visible)
                else:
                    self.assertTrue(visible.startswith("is_ai = yes "), visible)
                # possible's cheap gates come before the case scan
                # (test_un_propose_ai_gates.py checks each is possible's).
                self.assertIn("un_propose_ai_floor_open = yes", visible)
                self.assertTrue(visible.endswith(f"un_propose_{t.key}_available = yes"), visible)
                self.assertIn(f"possible = {{ un_propose_{t.key}_possible = yes }}", body)
                self.assertIn(f"value = un_{t.key}_ai_chance", body)
                self.assertIn(f"effect = {{ un_propose_{t.key}_effect = yes }}", body)
                self.assertRegex(journal, rf"scripted_button\s*=\s*un_propose_{t.key}_button\b")


class ReformInViewTests(unittest.TestCase):
    """Only the next reform's business shows: a Reform II row is hidden until
    Reform I carries, a Reform I row never is (owner's ruling, §0.12)."""

    # Chamber op of each phase 7 topic, conventions included, and its reform;
    # and the petition to lift sanctions (§0.12a).
    OPS = {18: ("cultural_diversity", 1), 19: ("nuclear_ban", 2), 20: ("court_referral", 1),
           21: ("arms_embargo", 1), 22: ("credentials", 1), 23: ("standing_force", 1),
           24: ("observer_request", 1), 25: ("food_reserve", 0), 26: ("ceasefire", 2),
           27: ("development_fund", 0), 28: ("referendum", 2), 30: ("lift_sanctions", 0)}

    def _rows(self):
        """{op: the row's own `visible` line, or ""} for the proposal rows."""
        with open(WIDGET, encoding="utf-8-sig") as f:
            text = f.read()
        rows = {}
        for m in re.finditer(r"un_chamber_propose_row = \{\n(\t+visible = [^\n]*\n)?\t+blockoverride \"row_text\" \{\n"
                             r"[^\n]*un_chamber_propose_row_sgui[^\n]*CFixedPoint\)(\d+)", text):
            rows[int(m.group(2))] = m.group(1) or ""
        return rows

    def test_the_ops_agree_with_the_topic_table(self):
        for t in TOPICS:
            with self.subTest(key=t.key):
                self.assertIn((t.key, t.reform), self.OPS.values())

    def test_only_reform_ii_rows_wait_for_reform_i(self):
        rows = self._rows()
        for op, (key, reform) in self.OPS.items():
            with self.subTest(op=op, key=key):
                self.assertIn(op, rows)
                self.assertEqual("un_chamber_reform_ii_in_view_sgui" in rows[op], reform == 2)

    def test_the_gui_asks_the_one_trigger(self):
        with open(_path("common", "scripted_guis", "un_chamber_sguis.txt"), encoding="utf-8-sig") as f:
            sguis = re.sub(r"#[^\n]*", "", f.read())
        body = _flat(_block(sguis, "un_chamber_reform_ii_in_view_sgui"))
        self.assertIn("is_shown = { un_charter_reform_ii_in_view = yes }", body)


class DevelopmentFundTierTests(unittest.TestCase):
    """The World Development Fund needs no reform; once it stands its form
    follows the charter level (owner, 2026-10-02): the Development Programs
    contributions only, below a tenth of the members' average; then 5% of the
    budget as well, below a quarter; then a quarter of the budget, below half.
    The contributions are the programme's own expense, counted into the pot at
    every level."""

    FIGURES = (
        (CHARTER_VALUES, "un_dev_fund_budget_share_reform_1", "0.05"),
        (CHARTER_VALUES, "un_dev_fund_budget_share_reform_2", "0.25"),
        (ECONOMY_VALUES, "un_dev_fund_line_share_founding", "0.1"),
        (ECONOMY_VALUES, "un_dev_fund_line_share_reform_1", "0.25"),
        (ECONOMY_VALUES, "un_dev_fund_line_share_reform_2", "0.5"),
    )

    def test_the_tier_figures(self):
        for path, name, value in self.FIGURES:
            with self.subTest(name=name):
                self.assertRegex(_read(path), rf"(?m)^{name} = \{{ value = {re.escape(value)} \}}")

    def test_the_shares_follow_the_charter_level(self):
        charter = _read(CHARTER_VALUES)
        at_level = _flat(_block(charter, "un_dev_fund_budget_share_at_level"))
        for name in ("un_dev_fund_budget_share_reform_1", "un_dev_fund_budget_share_reform_2"):
            self.assertIn(f"add = {name}", at_level)
        self.assertIn("add = un_dev_fund_budget_share_at_level", _flat(_block(charter, "un_dev_fund_budget_share")))
        line = _flat(_block(_read(ECONOMY_VALUES), "un_dev_fund_line_share"))
        for level in ("founding", "reform_1", "reform_2"):
            self.assertIn(f"add = un_dev_fund_line_share_{level}", line)

    def test_the_contributions_fill_the_pot(self):
        values = _read(ECONOMY_VALUES)
        donations = _flat(_block(values, "un_dev_fund_donations_value"))
        self.assertIn("un_dev_fund_contributor = yes", donations)
        self.assertIn("add = var:un_development_expense_cached", donations)
        self.assertIn("add = global_var:un_dev_fund_donations", _flat(_block(values, "un_dev_fund_pot_weekly_value")))
        self.assertIn("add = global_var:un_dev_fund_donations", _flat(_block(values, "un_dev_fund_pot_preview_value")))
        update = _flat(_block(_read(ECONOMY_EFFECTS), "un_dev_fund_monthly_update"))
        snapshot = "set_global_variable = { name = un_dev_fund_donations value = un_dev_fund_donations_value }"
        self.assertIn(snapshot, update)
        # Summed before the grants that pay it out are worked out.
        self.assertLess(update.index(snapshot), update.index("un_dev_fund_grant_value"))
        contributor = _flat(_block(_read(ECONOMY_TRIGGERS), "un_dev_fund_contributor"))
        for test in ("un_member_represented = yes", "NOT = { un_dues_is_withholding = yes }",
                     "un_standing_program_active_development = yes"):
            self.assertIn(test, contributor)


class DevelopmentFundFloorTests(unittest.TestCase):
    """The line never falls below the poorest member in good standing's GDP per
    head (owner, 2026-10-03), so at least one member always qualifies. The
    floor is that member's own figure, so the test against the line must be
    "at or below", and the floor must be taken over the same members the
    eligibility test accepts."""

    def test_the_line_is_floored_at_the_poorest_member_in_good_standing(self):
        values = _read(ECONOMY_VALUES)
        line = _flat(_block(values, "un_dev_fund_line_value"))
        self.assertIn("value = un_dev_fund_line_base_value", line)
        self.assertIn("min = global_var:un_dev_fund_line_floor", line)
        # ordered_* sorts descending: the poorest comes first only on a negated key.
        self.assertIn("subtract = var:un_dev_fund_gdp_ph", _flat(_block(values, "un_dev_fund_poverty_order")))
        update = _flat(_block(_read(ECONOMY_EFFECTS), "un_dev_fund_monthly_update"))
        gdp_ph = "set_variable = { name = un_dev_fund_gdp_ph value = un_dev_fund_gdp_per_head }"
        floor = "set_global_variable = { name = un_dev_fund_line_floor value = var:un_dev_fund_gdp_ph }"
        line_set = "set_global_variable = { name = un_dev_fund_line value = un_dev_fund_line_value }"
        eligible = "set_global_variable = { name = un_dev_fund_recipients value = un_dev_fund_recipients_value }"
        for snippet in (gdp_ph, floor, line_set, eligible):
            self.assertIn(snippet, update)
        # Each month's GDP per head, then the floor, then the line, then who is under it.
        self.assertLess(update.index(gdp_ph), update.index(floor))
        self.assertLess(update.index(floor), update.index(line_set))
        self.assertLess(update.index(line_set), update.index(eligible))
        self.assertIn("order_by = un_dev_fund_poverty_order", update)

    def test_the_floor_and_eligibility_read_the_same_members(self):
        triggers = _read(ECONOMY_TRIGGERS)
        self.assertIn("var:un_dev_fund_gdp_ph <= global_var:un_dev_fund_line",
                      _flat(_block(triggers, "un_dev_fund_below_line")))
        self.assertIn("un_dev_fund_good_standing = yes", _flat(_block(triggers, "un_dev_fund_eligible")))
        update = _flat(_block(_read(ECONOMY_EFFECTS), "un_dev_fund_monthly_update"))
        self.assertIn("ordered_country = { limit = { un_dev_fund_good_standing = yes", update)

    def test_the_section_lists_the_recipients_while_the_fund_stands(self):
        widget = _read(WIDGET)
        start = widget.index("type te_un_sec_dev_fund = flowcontainer {")
        section = _flat(_block(widget[start:].replace("type te_un_sec_dev_fund = flowcontainer", "te_un_sec_dev_fund =", 1),
                               "te_un_sec_dev_fund"))
        self.assertIn("GetScriptedGui('un_chamber_dev_fund_sgui').IsShown", section.split("un_chamber_section_header")[0])
        self.assertIn("GetScriptedGui('un_chamber_dev_fund_sgui').ExecuteTooltip", section)
        self.assertIn("GetScriptedGui('un_chamber_dev_fund_line_sgui').ExecuteTooltip", section)
        lines = _flat(_block(_read(ECONOMY_EFFECTS), "un_dev_fund_recipient_lines"))
        self.assertIn("limit = { un_dev_fund_receiving = yes } order_by = un_dev_fund_grant_order", lines)
        loc = _loc()
        # The budget's sentence about the Fund (je_un_chamber_budget_dev_fund*)
        # went with the budget table (the 2026-10-27 audit, UN-13): the
        # section itself states the line and who it pays.
        for key in ("je_un_dev_fund_header", "je_un_dev_fund_recipient", "je_un_dev_fund_recipient_us",
                    "je_un_dev_fund_line_floored_tt", "je_un_dev_fund_line_share_tt",
                    "je_un_chamber_preview_development_fund_floored",
                    "je_un_chamber_preview_development_fund_voluntary_floored"):
            self.assertIn(key, loc)


class DevelopmentProgramsGateTests(unittest.TestCase):
    """Fund Development Programs opens only while the World Development Fund
    stands (owner, 2026-10-03): before the Assembly founds it the programme's
    money would reach nobody. A contribution running with no Fund (an old save)
    lapses at the monthly update, through the same mirror helper leaving the UN
    uses, so the civil-war state reconciler cannot bring it back."""

    def test_the_button_needs_the_fund(self):
        button = _flat(_block(_read(BUTTONS), "un_fund_development_button"))
        possible = button[button.index("possible ="):button.index("ai_chance")]
        self.assertIn("custom_tooltip = { text = un_fund_development_needs_fund_tt "
                      "has_global_variable = un_inst_development_fund }", possible)
        self.assertIn("un_fund_development_needs_fund_tt", _loc())

    def test_a_contribution_without_a_fund_lapses(self):
        effects = _read(ECONOMY_EFFECTS)
        lapse = _flat(_block(effects, "un_dev_fund_monthly_update"))
        self.assertIn("limit = { NOT = { has_global_variable = un_inst_development_fund } }", lapse)
        for modifier in ("un_development_contributor_modifier", "un_development_contributor_cost"):
            # The entry declares both while their mirrors are set (#1404).
            self.assertIn(f"un_mirror_clear = {{ MIRROR = {modifier}_on }}", lapse)
        self.assertIn("post_notification = un_dev_fund_contribution_lapsed_notice", lapse)
        # It runs first, so the month's contributions never count a lapsed one.
        update = _flat(_block(effects, "un_dev_fund_monthly_update"))
        self.assertLess(update.index("has_variable = un_development_contributor_modifier_on"),
                        update.index("un_dev_fund_donations_value"))
        loc = _loc()
        for suffix in ("name", "desc", "tooltip"):
            self.assertIn(f"notification_un_dev_fund_contribution_lapsed_notice_{suffix}", loc)


class LocTests(unittest.TestCase):
    def test_every_key_the_framework_names_exists(self):
        loc = _loc()
        for t in TOPICS:
            up = t.key.upper()
            keys = [
                f"UN_PROPOSE_{up}", f"UN_PROPOSE_{up}_DESC", f"UN_PROPOSE_{up}_TT",
                f"je_un_chamber_propose_need_{t.key}", f"je_un_chamber_propose_topic_{t.key}",
                f"je_un_chamber_propose_no_case_{t.key}", f"je_un_chamber_topic_{t.key}",
                f"je_un_chamber_conseq_{t.key}", f"je_un_led_topic_{t.key}",
                f"un_vote.1.t_{t.key}", f"un_vote.1.d_{t.key}",
                f"un_vote.2.d_{t.key}_passed", f"un_vote.2.d_{t.key}_failed",
            ]
            if t.binding:
                keys += [f"je_un_chamber_conseq_{t.key}_vetoed", f"un_vote.2.d_{t.key}_passed_vetoed"]
            if t.accuses:
                keys.append(f"un_vote.1.d_{t.key}_target")
            for key in keys:
                with self.subTest(key=key):
                    self.assertIn(key, loc)

    def test_the_shared_keys_exist(self):
        loc = _loc()
        for key in ("un_charter_needs_reform_1_tt", "un_charter_needs_reform_2_tt",
                    "je_un_chamber_propose_needs_reform_1", "je_un_chamber_propose_needs_reform_2",
                    "je_un_chamber_sub_propose_ready", "je_un_chamber_sub_propose_shelved",
                    "je_un_chamber_outcome_passed_vetoed_blocked"):
            with self.subTest(key=key):
                self.assertIn(key, loc)


if __name__ == "__main__":
    unittest.main()
