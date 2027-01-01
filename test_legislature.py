"""The Legislature (docs/superpowers/specs/2026-12-24-legislature-design.md).

Static checks on the script: the switch ships off and every entry point reads
it, the division has one writer called once an entry point, every mark a move
leaves is cleared when the bill ends, early elections go through the guarded
helper, the pass hook settles a stake before the end hook can call it lost,
the values match the design, and each name the script uses exists. The
arithmetic of the count and the division is worked through in Python on the
script's own constants.

Run: python3 test_legislature.py
"""
import glob
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def _path(*parts):
    return os.path.join(REPO, *parts)


TRIGGERS = _path("common", "scripted_triggers", "te_legislature_triggers.txt")
EFFECTS = _path("common", "scripted_effects", "te_legislature_effects.txt")
VALUES = _path("common", "script_values", "te_legislature_values.txt")
MODIFIERS = _path("common", "static_modifiers", "te_legislature_modifiers.txt")
ON_ACTIONS = _path("common", "on_actions", "te_legislature_on_actions.txt")
EVENTS = _path("events", "te_legislature_events.txt")
UI_VALUES = _path("common", "script_values", "te_legislature_ui_values.txt")
SGUIS = _path("common", "scripted_guis", "te_legislature_sguis.txt")
CARD = _path("gui", "te_legislature.gui")
TAB = _path("gui", "te_national_politics_tab.gui")
SPEC = _path("docs", "superpowers", "specs", "2026-12-24-legislature-design.md")
PLAYTEST = _path("docs", "testing", "legislature-playtest.md")
LOC_DIR = _path("localization", "english")

# Marks of one bill, on the country and on an interest group.
BILL_MARKS = {"te_leg_bill", "te_leg_debated", "te_leg_whip", "te_leg_stake", "te_leg_deals", "te_leg_reward", "te_leg_loss",
              "te_leg_st", "te_leg_sd", "te_leg_ap", "te_leg_base", "te_leg_raw", "te_leg_deal", "te_leg_in_line", "te_leg_best"}
CHAMBER_MARKS = {"te_leg_size", "te_leg_count_month", "te_leg_called", "te_leg_seats", "te_leg_clout"}
# The last reward and penalties, kept for as long as they fade.
REWARD_MARKS = {f"te_leg_{name}_{part}" for name in ("won", "dissolved", "lost", "defied") for part in ("amount", "month")}
# Scratch the count writes and removes itself.
COUNT_MARKS = {"te_leg_root", "te_leg_target", "te_leg_weight", "te_leg_winner"}
TIMED = {"te_leg_confidence_won", "te_leg_confidence_lost", "te_leg_dissolved", "te_leg_whipped", "te_leg_favor",
         "te_leg_motion_defied", "te_leg_threatened", "te_leg_debate_cut", "te_leg_amended_against"}


def _read(path):
    with open(path, encoding="utf-8-sig") as handle:
        return re.sub(r"#[^\n\"]*(?=\n|$)", "", handle.read())


def _blocks(text):
    """Top-level `name = { ... }` blocks and `name = value` lines."""
    found = {}
    for match in re.finditer(r"^([\w.]+) = (\{)?", text, re.M):
        if not match.group(2):
            found[match.group(1)] = text[match.end():].split("\n", 1)[0].strip()
            continue
        depth, index = 1, match.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(text[index], 0)
            index += 1
        found[match.group(1)] = text[match.end():index - 1]
    return found


def _number(value):
    return float(value)


class SwitchTest(unittest.TestCase):
    def setUp(self):
        self.triggers = _blocks(_read(TRIGGERS))
        self.on_actions = _blocks(_read(ON_ACTIONS))

    def test_ships_off(self):
        self.assertEqual(self.triggers["te_leg_on"].split(), ["always", "=", "no"])

    def test_both_gates_read_the_switch(self):
        for name in ("te_leg_should_sit", "te_leg_sits"):
            self.assertIn("te_leg_on = yes", self.triggers[name], name)

    def test_every_hook_is_gated(self):
        own = {name: body for name, body in self.on_actions.items() if name.startswith("te_leg_")}
        self.assertEqual(len(own), 6)
        for name, body in own.items():
            self.assertRegex(body, r"trigger = \{\s*(OR = \{\s*te_leg_on|te_leg_should_sit|te_leg_sits) = yes", name)

    def test_vanilla_hooks_only_append(self):
        for name, body in self.on_actions.items():
            if not name.startswith("te_leg_"):
                self.assertRegex(body.strip(), r"^on_actions = \{ te_leg_\w+ \}$", name)

    def test_switching_off_clears_everything(self):
        effects = _blocks(_read(EFFECTS))
        for call in ("te_leg_clear_bill", "te_leg_clear_chamber", "te_leg_clear_timed"):
            self.assertIn(f"{call} = yes", effects["te_leg_monthly"])
        for name in TIMED:
            self.assertIn(f"MODIFIER = {name} }}", effects["te_leg_clear_timed"], name)


class WriterTest(unittest.TestCase):
    def setUp(self):
        self.effects = _blocks(_read(EFFECTS))
        self.values = _blocks(_read(VALUES))

    def test_one_writer_of_the_division(self):
        writers = [n for n, body in self.effects.items() if "name = te_leg_division" in body]
        self.assertEqual(writers, ["te_leg_refresh"])
        for path in glob.glob(_path("common", "**", "*.txt"), recursive=True) + glob.glob(_path("events", "*.txt")):
            if path != EFFECTS:
                self.assertNotIn("name = te_leg_division", _read(path), path)

    def test_the_moves_leave_the_refresh_to_their_caller(self):
        callers = [n for n, body in self.effects.items() if "te_leg_refresh = yes" in body]
        self.assertEqual(callers, ["te_leg_monthly", "te_leg_cross_the_floor"])
        self.assertEqual(self.effects["te_leg_monthly"].count("te_leg_refresh = yes"), 1)

    def test_every_modifier_is_removed_before_it_is_added(self):
        # te_leg_whip_cost is added once a bill and te_leg_favor where none is held.
        for name, body in self.effects.items():
            for modifier in re.findall(r"name = (te_leg_\w+)", body):
                if modifier in _blocks(_read(MODIFIERS)) and modifier not in ("te_leg_whip_cost", "te_leg_favor"):
                    removal = body.find(f"MODIFIER = {modifier} }}")
                    self.assertGreaterEqual(removal, 0, (name, modifier))
                    self.assertLess(removal, body.find(f"name = {modifier}"), (name, modifier))

    def test_every_mark_is_cleared(self):
        written = set()
        for body in self.effects.values():
            written |= set(re.findall(r"set_variable = (te_leg_\w+)", body))
            written |= set(re.findall(r"set_variable = \{ name = (te_leg_\w+)", body))
        self.assertEqual(written, BILL_MARKS | CHAMBER_MARKS | COUNT_MARKS | REWARD_MARKS)

        def cleared(name):
            return set(re.findall(r"remove_variable = (te_leg_\w+)", self.effects[name]))

        self.assertEqual(cleared("te_leg_clear_marks"), BILL_MARKS)
        self.assertEqual(cleared("te_leg_clear_chamber"), CHAMBER_MARKS)
        self.assertEqual(cleared("te_leg_count"), COUNT_MARKS)
        self.assertEqual(cleared("te_leg_clear_records"), REWARD_MARKS)
        for name in ("te_leg_clear_timed", "te_leg_repair_after_civil_war"):
            self.assertIn("te_leg_clear_records = yes", self.effects[name])

    def test_a_stake_is_settled_once(self):
        self.assertIn("remove_variable = te_leg_stake", self.effects["te_leg_bill_passed"])
        self.assertIn("has_variable = te_leg_stake", self.effects["te_leg_bill_ended"])
        self.assertTrue(self.effects["te_leg_bill_ended"].strip().endswith("te_leg_clear_bill = yes"))

    def test_a_small_reward_never_replaces_a_larger(self):
        passed = self.effects["te_leg_bill_passed"]
        self.assertLess(passed.index("var:te_leg_reward > te_leg_won_left"), passed.index("MODIFIER = te_leg_confidence_won"))
        self.assertIn("has_modifier = te_leg_confidence_won", self.values["te_leg_won_left"])

    def test_an_event_that_enacts_the_bill_settles_the_stake(self):
        for path in glob.glob(_path("events", "*.txt")):
            text = _read(path)
            for law in re.findall(r"cancel_enactment = yes\s*\}\s*te_enact_law_checked = \{ LAW = law_type:(\w+)", text):
                self.assertRegex(text, rf"te_leg_settle_by_event = \{{ LAW = {law} \}} \}}\s*cancel_enactment = yes", path)

    def test_penalties_add_up(self):
        # The modifier's total reads the old record, so the record is written after it.
        for name, modifier, record in (("te_leg_charge_election", "te_leg_dissolved", "dissolved"),
                                       ("te_leg_defy_motion", "te_leg_motion_defied", "defied"),
                                       ("te_leg_bill_ended", "te_leg_confidence_lost", "lost")):
            body = self.effects[name]
            self.assertLess(body.index(f"name = {modifier}\n"), body.index(f"name = te_leg_{record}_amount"), name)
            self.assertLess(body.index(f"te_leg_{record}_amount"), body.index(f"te_leg_{record}_month"), name)
        for name, record in (("dissolve_total", "dissolved"), ("motion_election_total", "dissolved"),
                             ("lost_total", "lost"), ("defied_total", "defied")):
            self.assertIn(f"add = te_leg_{record}_left", self.values[f"te_leg_{name}"])

    def test_the_reward_follows_the_best_chance(self):
        self.assertIn("subtract = te_leg_best_chance", self.values["te_leg_stake_reward"])
        self.assertIn("name = te_leg_best value = te_leg_best_chance", self.effects["te_leg_refresh"])

    def test_only_whipped_groups_lean(self):
        self.assertIn("has_variable = te_leg_in_line", self.values["te_leg_worked"])
        self.assertRegex(self.effects["te_leg_whip_the_vote"],
                         r"limit = \{ is_in_government = yes \}\s*set_variable = te_leg_in_line")

    def test_a_rebel_winner_starts_afresh(self):
        self.assertIn("te_leg_clear_marks = yes", self.effects["te_leg_repair_after_civil_war"])
        self.assertIn("te_leg_repair_after_civil_war = yes", _read(_path("common", "on_actions", "te_civil_war_on_actions.txt")))

    def test_the_successor_has_the_numbers(self):
        triggers = _blocks(_read(TRIGGERS))
        self.assertIn("te_leg_party_seats > root.te_leg_gov_seats", triggers["te_leg_can_succeed"])
        self.assertIn("is_insurrectionary = yes", triggers["te_leg_can_succeed"])
        self.assertIn("colonial_in_own_civil_war = no", triggers["te_leg_motion_due"])

    def test_elections_are_called_in_one_guarded_place(self):
        callers = [n for n, body in self.effects.items() if re.search(r"\bcall_election = ", body)]
        self.assertEqual(callers, ["te_leg_call_election"])
        self.assertNotRegex(_read(EVENTS), r"\bcall_election = ")
        self.assertIn("limit = { te_leg_can_call_election = yes }", self.effects["te_leg_call_election"])
        guard = _blocks(_read(TRIGGERS))["te_leg_can_call_election"]
        for line in ("te_holds_elections = yes", "country_has_voting_franchise = yes", "in_election_campaign = no"):
            self.assertIn(line, guard)

    def test_the_delayed_events_have_no_trigger(self):
        # A delayed event whose trigger is false is dropped without a word.
        for name, body in _blocks(_read(EVENTS)).items():
            if name in ("te_legislature_events.1", "te_legislature_events.5"):
                self.assertNotRegex(body, r"(?m)^\ttrigger = ", name)


class ChamberEventsTest(unittest.TestCase):
    """The motion, the crossing and the long debate."""

    def setUp(self):
        self.events = {n: b for n, b in _blocks(_read(EVENTS)).items() if n[-1] in "234"}

    def test_the_default_answer_is_always_there(self):
        self.assertEqual(len(self.events), 3)
        for name, body in self.events.items():
            options = body.split("\n\toption = {")[1:]
            self.assertEqual(len(options), 3, name)
            defaults = [o for o in options if "default_option = yes" in o]
            self.assertEqual(len(defaults), 1, name)
            self.assertNotIn("\n\t\ttrigger = {", defaults[0], name)

    def test_seats_move_and_are_never_made(self):
        body = _blocks(_read(EFFECTS))["te_leg_cross_the_floor"]
        self.assertEqual(re.findall(r"name = te_leg_seats (\w+) = scope:te_leg_moved", body), ["subtract", "add"])

    def test_the_debate_comes_up_once_a_bill(self):
        self.assertIn("NOT = { has_variable = te_leg_debated }", _blocks(_read(TRIGGERS))["te_leg_debate_due"])
        self.assertIn("set_variable = te_leg_debated", _blocks(_read(EFFECTS))["te_leg_roll_debate"])


class ReferenceTest(unittest.TestCase):
    """The engine reads an unknown name as nothing, without a word."""

    def setUp(self):
        self.files = (TRIGGERS, EFFECTS, VALUES, UI_VALUES, SGUIS, ON_ACTIONS, EVENTS)
        self.text = "\n".join(_read(path) for path in self.files)
        self.defined = set()
        for path in self.files + (MODIFIERS,):
            self.defined |= set(_blocks(_read(path)))
        self.loc = "\n".join(_read(path) for path in glob.glob(os.path.join(LOC_DIR, "*.yml")))

    def test_every_name_is_defined(self):
        globals_ = {"te_leg_check_seats", "te_leg_check_call"}
        tooltips = set(re.findall(r"text = (te_leg_\w+)", self.text))
        known = self.defined | REWARD_MARKS | BILL_MARKS | CHAMBER_MARKS | COUNT_MARKS | globals_ | tooltips | set(re.findall(r"save_scope_as = (te_leg_\w+)", self.text)) | {"te_leg_ig", "te_leg_moved"}
        self.assertEqual(set(re.findall(r"\bte_leg_\w+", self.text)) - known, set())

    def test_every_tooltip_and_modifier_has_text(self):
        keys = set(re.findall(r"text = (te_leg_\w+)", self.text))
        for name in _blocks(_read(MODIFIERS)):
            keys |= {name, name + "_desc"}
        for key in sorted(keys):
            self.assertRegex(self.loc, rf"(?m)^ {key}:0 \"", key)

    def test_text_quotes_the_values(self):
        values = _blocks(_read(VALUES))
        for key, name in (("te_leg_whip_effect_tt", "te_leg_whip_lean"), ("te_leg_deal_effect_tt", "te_leg_deal_lean")):
            self.assertRegex(self.loc, rf"{key}:0 \"[^\n]*#v {values[name]}#!", key)
        concept = re.search(r"concept_te_legislature_desc:0 \"([^\n]*)", self.loc).group(1)
        self.assertIn(f"adds {values['te_leg_points_per_edge']} percentage points", concept)
        self.assertIn(f"up to {values['te_leg_effect_cap']}.", concept)

    def test_the_self_checks_are_on_the_list(self):
        with open(PLAYTEST, encoding="utf-8") as handle:
            listed = handle.read()
        names = set(re.findall(r"TE_SELF_CHECK (?:OK|BROKEN) (\w+)", self.text))
        self.assertEqual(names, {"legislature_seats", "legislature_early_election"})
        for name in names:
            self.assertIn(name, listed)


class CardTest(unittest.TestCase):
    """gui/te_legislature.gui: every key, value and button it names exists, it
    shows only where a chamber sits, and each button moves and refreshes once."""

    def setUp(self):
        with open(CARD, encoding="utf-8-sig") as handle:
            self.card = "\n".join(line for line in handle.read().splitlines() if not line.lstrip().startswith("#"))
        self.sguis = _blocks(_read(SGUIS))
        loc = "\n".join(_read(path) for path in glob.glob(os.path.join(LOC_DIR, "*.yml")))
        self.loc = dict(re.findall(r'(?m)^ (te_leg_ui_\w+):0 "(.*)"', loc))

    def test_every_name_exists(self):
        keys = set(re.findall(r'(?:text|tooltip) = "(te_leg_ui_\w+)"', self.card))
        keys |= set(re.findall(r"Localize\( '(te_leg_ui_\w+)' \)", self.card))
        self.assertEqual(keys, set(self.loc))
        values = set(_blocks(_read(VALUES))) | set(_blocks(_read(UI_VALUES)))
        used = set(re.findall(r"ScriptValue\('(\w+)'\)", self.card + "".join(self.loc.values())))
        self.assertEqual(used - values, set())
        self.assertEqual({v for v in _blocks(_read(UI_VALUES))} - used, set(), "a display value nothing shows")
        self.assertEqual(set(re.findall(r"GetScriptedGui\('(\w+)'\)", self.card)), set(self.sguis))

    def test_it_shows_only_where_a_chamber_sits(self):
        body = self.card[self.card.index("type te_np_card_legislature"):]
        self.assertRegex(body, r"^type te_np_card_legislature = flowcontainer \{\n\t\tvisible = \"\[GreaterThan_CFixedPoint"
                               r"\( Country\.MakeScope\.ScriptValue\('te_leg_ui_state'\), '\(CFixedPoint\)0' \)\]")
        self.assertIn("te_leg_sits = yes", _blocks(_read(UI_VALUES))["te_leg_ui_state"])
        for name, body in self.sguis.items():
            self.assertRegex(body, r"is_shown = \{\s*te_leg_sits = yes\s*\}", name)

    def test_the_tab_places_it_in_both_layouts(self):
        with open(TAB, encoding="utf-8-sig") as handle:
            self.assertEqual(handle.read().count("te_np_card_legislature = {"), 2)

    def test_a_button_moves_once_and_refreshes_once(self):
        moves = {"te_leg_whip_sgui": "te_leg_whip_the_vote", "te_leg_deal_sgui": "te_leg_strike_deal",
                 "te_leg_stake_sgui": "te_leg_stake_confidence", "te_leg_dissolve_sgui": "te_leg_dissolve"}
        self.assertEqual(set(self.sguis), set(moves))
        for name, move in moves.items():
            body = self.sguis[name][self.sguis[name].index("effect = {"):]
            self.assertEqual(body.count(f"{move} = yes"), 1, name)
            # The dissolution moves no lean.
            self.assertEqual(body.count("te_leg_refresh = yes"), int(name != "te_leg_dissolve_sgui"), name)

    def test_the_hovers_quote_the_values(self):
        values = _blocks(_read(VALUES))
        self.assertIn(f"#v {values['te_leg_points_per_edge']}#!", self.loc["te_leg_ui_effect_tt"])
        self.assertIn(f"up to #v {values['te_leg_effect_cap']}#!", self.loc["te_leg_ui_effect_tt"])


class FiguresTest(unittest.TestCase):
    """The design's figures against the script, and the sums they lead to."""

    def setUp(self):
        self.values = _blocks(_read(VALUES))
        with open(SPEC, encoding="utf-8") as handle:
            self.spec = handle.read()

    def test_the_design_states_the_scripts_figures(self):
        lean = self.values["te_leg_whip_lean"], self.values["te_leg_deal_lean"]
        self.assertIn(f"| Whipped (government benches) | +{lean[0]} |", self.spec)
        self.assertIn(f"| A deal struck with it | +{lean[1]} |", self.spec)
        self.assertIn(f"is {self.values['te_leg_points_per_edge']} points for each point", self.spec)
        self.assertEqual(_number(self.values["te_leg_effect_floor"]), -_number(self.values["te_leg_effect_cap"]))
        self.assertIn("value = 30", self.values["te_leg_stake_lean"])

    def test_ten_steps_reach_any_cube_root(self):
        steps = _blocks(_read(EFFECTS))["te_leg_count"].count("value = te_leg_root_step")
        self.assertEqual(steps, 10)
        for population in (1_000, 50_000, 1_000_000, 25_000_000, 400_000_000, 3_000_000_000):
            root = 100.0
            for _ in range(steps):
                root = max(1.0, (population / 1000 / root / root + 2 * root) / 3)
            true = (population / 1000) ** (1 / 3)
            size = max(40, min(750, 10 * root))
            self.assertAlmostEqual(size, max(40, min(750, 10 * true)), delta=1, msg=population)

    def test_a_chamber_that_mirrors_the_country_adds_nothing(self):
        clout = [0.3, 0.25, 0.2, 0.15, 0.1]
        leans = [70, -40, 10, -90, 0]
        seats = [round(300 * share) for share in clout]
        self.assertAlmostEqual(self._effect(seats, leans, clout, leans), 0, delta=0.2)

    def test_a_whip_moves_a_divided_government(self):
        # Three government groups, one of them against: 45% of the seats.
        clout, base = [0.15, 0.15, 0.15, 0.3, 0.25], [60, 10, -40, -60, 0]
        seats = [45, 45, 45, 90, 75]
        whip = _number(self.values["te_leg_whip_lean"])
        whipped = [min(100, lean + whip) if index < 3 else lean for index, lean in enumerate(base)]
        self.assertAlmostEqual(self._effect(seats, whipped, clout, base), 7.2, delta=0.1)

    def _effect(self, seats, leans, clout, base):
        chamber = sum(s * lean for s, lean in zip(seats, leans)) / sum(seats)
        country = sum(c * lean for c, lean in zip(clout, base))
        points = _number(self.values["te_leg_points_per_edge"]) * (chamber - country)
        cap = _number(self.values["te_leg_effect_cap"])
        return max(-cap, min(cap, points))


if __name__ == "__main__":
    unittest.main()
