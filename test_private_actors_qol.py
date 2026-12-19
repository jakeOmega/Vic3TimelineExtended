"""Private Actors, the QoL pass: the Watch line, standing orders and cross-links (docs/systems/mod_systems/
private_actors.md § The Window's "The Watch line" and "Cross-links", § The State's Actions' "Standing orders").
The holding deltas (each card's "+3/yr") are test_private_actors_strength.py's TrendTest.

What is pinned here:

- the Watch line's readings are written by one effect from the row sync, each from what the state knows (a known
  cartel's floor, a concession its home sees and that is in the open, a petition's own terms), and the page reads
  only the row's copy;
- a goal is watched while next turn's margin, the held goal's pressure times weight plus the held bonus less the
  best other's, is within what next turn's chance alone can swing;
- the standing orders run monthly, after the moves and before the pressure's month, each through the button's own
  test, effect and price, and mark their ledger lines; the suit order passes over Favored firms and reads the
  chance the state can know; oversight is for Restrained firms and closes the manual Inquiry on them;
- the order buttons' literals are the named lines, and they sit on the tab under te_own_country_only;
- each firm's and organization's page can exempt it from both orders (playtest notes P6, the second step): the flag
  is read by te_pa_ord_oversees and te_pa_ord_sues, set and lifted by the page's two buttons, mirrored for an
  organization, read live on the page and counted live on the tab;
- the cross-links open a state through vanilla's own calls, the laws through the Politics panel (our own country
  only), and another country's firm read-only, passing where the firm is named, never the company's own scope; the
  view's slot table in script is the one the GUI passes, and the view is let go at the teardown and the firm's clear.

Run: .venv/bin/python -m pytest test_private_actors_qol.py -q
"""

import re
import unittest
from pathlib import Path
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
CARD_GUI = "gui/te_state_panel_widgets.gui"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
CORE_TRIGGERS = "common/scripted_triggers/te_pa_core_triggers.txt"
WINDOW_VALUES = "common/script_values/te_pa_window_values.txt"
ACTIONS_EFFECTS = "common/scripted_effects/te_pa_actions_effects.txt"
ACTIONS_TRIGGERS = "common/scripted_triggers/te_pa_actions_triggers.txt"
ACTIONS_VALUES = "common/script_values/te_pa_actions_values.txt"
RELIEF_TRIGGERS = "common/scripted_triggers/te_pa_relief_triggers.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
CUSTOM = "common/customizable_localization/te_pa_custom_loc.txt"
LOC = "localization/english/te_miscellaneous_l_english.yml"

GOALS = ("inputs", "market", "abroad", "law", "dominance", "labor", "tech", "survival")
WATCH = ("goal", "goal_gap", "cartel", "cartel_floor", "relief", "cn")


def read(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def no_comments(text: str) -> str:
    return re.sub(r"#[^\n]*", "", text)


def block_at(text: str, i: int) -> str:
    """The body of the `{ … }` that opens at or after i."""
    i = text.index("{", i)
    depth, j = 0, i
    while True:
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return text[i + 1:j]
        j += 1


def block(text: str, name: str) -> str:
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    if not m:
        raise AssertionError(f"no {name}")
    return block_at(text, m.end() - 1)


def gui_type(text: str, name: str) -> str:
    m = re.search(rf"\btype {re.escape(name)} = \w+ \{{", text)
    if not m:
        raise AssertionError(f"no type {name}")
    return block_at(text, m.end() - 1)


def loc() -> dict:
    out = {}
    for path in (ROOT / "localization" / "english").glob("*.yml"):
        for m in re.finditer(r'(?m)^ (\w+):\d* "(.*)"\s*$', path.read_text(encoding="utf-8-sig")):
            out[m.group(1)] = m.group(2)
    return out


class WatchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = read(CORE_EFFECTS)
        cls.values = read(CORE_VALUES)
        cls.gui = pa_gui(ROOT)
        cls.loc = loc()

    def test_the_sync_writes_it_and_the_row_copies_it(self):
        sync = no_comments(block(self.core, "te_pa_row_sync"))
        self.assertIn("te_pa_watch_write = yes", sync)
        # before the copy onto the row
        self.assertLess(sync.index("te_pa_watch_write = yes"),
                        sync.index("set_variable = { name = te_pa_r_firm value = scope:te_pa_sync_firm }"))
        for name in WATCH:
            with self.subTest(field=name):
                self.assertIn(f"te_pa_copy_from = {{ FIRM = te_pa_sync_firm FROM = te_pa_watch_{name} "
                              f"TO = te_pa_r_watch_{name} }}", sync)
        write = no_comments(block(self.core, "te_pa_watch_write"))
        for name in ("goal", "goal_gap", "cartel", "cartel_floor", "relief", "cn"):
            with self.subTest(reset=name):
                # every reading starts at 0, so one that no longer applies is gone at the next sync
                self.assertIn(f"set_variable = {{ name = te_pa_watch_{name} value = 0 }}", write)

    def test_a_goal_is_watched_within_the_chance(self):
        write = no_comments(block(self.core, "te_pa_watch_write"))
        for code, goal in enumerate(GOALS, 1):
            with self.subTest(goal=goal):
                self.assertIn(f"te_pa_watch_goal_try = {{ G = {goal} CODE = {code} }}", write)
                self.assertRegex(self.values, rf"te_pa_watch_base_{goal} = \{{ value = 0 if = \{{ limit = \{{ "
                                              rf"has_variable = te_pa_p_{goal} has_variable = te_pa_w_{goal} \}} "
                                              rf"value = var:te_pa_p_{goal} multiply = var:te_pa_w_{goal} \}} \}}")
        self.assertIn("te_pa_watch_goal_margin_value <= te_pa_watch_goal_line", write)
        tried = no_comments(block(self.core, "te_pa_watch_goal_try"))
        # never the held goal, never one with no pressure (it stays out of the running, as te_pa_score_one has it)
        self.assertIn("NOT = { var:te_pa_goal ?= $CODE$ }", tried)
        self.assertIn("var:te_pa_p_$G$ > 0", tried)
        held = no_comments(block(self.values, "te_pa_watch_held_score"))
        self.assertIn("add = te_pa_goal_held_bonus", held)
        line = no_comments(block(self.values, "te_pa_watch_goal_line"))
        self.assertIn("value = te_pa_goal_chance", line)
        self.assertIn("multiply = 2", line)

    def test_nothing_secret_is_foretold(self):
        write = no_comments(block(self.core, "te_pa_watch_write"))
        cartel = write[write.index("name = te_pa_watch_cartel value = 0"):write.index("name = te_pa_watch_relief")]
        # any cartel (pa7: always known), and a charter keeps one whatever its Market Power
        self.assertIn("te_pa_holds_cartel = yes", cartel)
        self.assertIn("NOT = { has_variable = te_pa_charter }", cartel)
        self.assertIn("te_pa_v_power < te_pa_cartel_threshold_value", cartel)
        floor = no_comments(block(self.values, "te_pa_watch_cartel_floor_value"))
        self.assertIn("value = te_pa_cartel_end_value", floor)
        # the most troubled concession its home sees (te_pa_cn_worst_trouble counts no concession kept quietly), in
        # the open under its home's flag with no pledge, as the petition for protection asks
        cn = write[write.index("name = te_pa_watch_cn value = 0"):]
        self.assertIn("te_pa_v_cn_worst_trouble >= te_pa_page_trouble_line", cn)
        asks = no_comments(block(read(CORE_TRIGGERS), "te_pa_watch_cn_slot_asks"))
        for n in (1, 2):
            self.assertIn(f"te_pa_pr_slot_plain = {{ N = {n} }}", asks)
            self.assertIn(f"te_pa_pr_open_off = {{ VAR = te_pa_c{n}_pledge }}", asks)

    def test_relief_is_foretold_one_turn_out_or_waiting(self):
        near = no_comments(block(read(CORE_TRIGGERS), "te_pa_watch_relief_near"))
        wants = no_comments(block(read(RELIEF_TRIGGERS), "te_pa_relief_wants"))
        # the petition's own conditions but the turns it has run: at least one, fewer than it needs
        self.assertIn("var:te_pa_surv_turns >= 1", near)
        self.assertIn("var:te_pa_surv_turns < te_pa_relief_turns", near)
        for line in ("var:te_pa_goal ?= 8", "te_pa_relief_line_on = no", "te_pa_wait_over = { VAR = te_pa_relief_again }",
                     "owner = { te_pa_private_ownership_ended = no }", "te_pa_funds_level_share >= te_pa_relief_large_share"):
            with self.subTest(line=line):
                self.assertIn(line, wants)
                self.assertIn(line, near)
        write = no_comments(block(self.core, "te_pa_watch_write"))
        relief = write[write.index("name = te_pa_watch_relief value = 0"):write.index("name = te_pa_watch_cn value = 0")]
        self.assertIn("te_pa_relief_wants = yes", relief)
        # waiting: not the petition under way already (the petition box shows that one)
        self.assertIn("NOT = { owner = { var:te_pa_move_firm ?= scope:te_pa_watch_firm } }", relief)

    def test_the_page_reads_the_row(self):
        header = no_comments(gui_type(self.gui, "te_pa_page_header"))
        watch = header[header.index("te_pa_page_watch_n"):]
        for name in ("goal", "goal_gap", "cartel", "relief", "cn"):
            self.assertIn(f"'te_pa_r_watch_{name}'", watch)
        self.assertNotIn("Country.", watch)
        count = no_comments(block(read(WINDOW_VALUES), "te_pa_page_watch_n"))
        for name in ("goal", "cartel", "relief", "cn"):
            self.assertIn(f"te_pa_r_watch_{name}", count)
        for key in ("te_pa_watch_head", "te_pa_watch_tt", "te_pa_watch_goal", "te_pa_watch_goal_ahead",
                    "te_pa_watch_goal_tt", "te_pa_watch_cartel", "te_pa_watch_cartel_tt", "te_pa_watch_relief_near",
                    "te_pa_watch_relief_wait", "te_pa_watch_relief_tt", "te_pa_watch_cn", "te_pa_watch_cn_near",
                    "te_pa_watch_cn_past", "te_pa_watch_cn_tt"):
            with self.subTest(key=key):
                self.assertIn(key, self.loc)
        link = no_comments(block(read(CUSTOM), "te_pa_watch_goal_link"))
        for code, goal in enumerate(GOALS, 1):
            self.assertIn(f"trigger = {{ var:te_pa_r_watch_goal ?= {code} }}\n\t\tlocalization_key = "
                          f"te_pa_goal_link_short_{goal}", link)


class OrdersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = read(ACTIONS_EFFECTS)
        cls.triggers = read(ACTIONS_TRIGGERS)
        cls.sguis = read(SGUIS)
        cls.gui = pa_gui(ROOT)
        cls.loc = loc()

    def test_they_run_monthly_between_the_moves_and_the_pressure(self):
        monthly = no_comments(block(read(CORE_EFFECTS), "te_pa_monthly"))
        at = monthly.index("te_pa_orders_month = yes")
        self.assertLess(monthly.index("te_pa_move_settle = yes"), at)
        self.assertLess(monthly.index("te_pa_quarter = yes"), at)
        self.assertLess(at, monthly.index("te_pa_press_month = yes"))

    def test_each_order_is_its_buttons_test_effect_and_price(self):
        run = no_comments(block(self.effects, "te_pa_orders_month"))
        for test, action, size in (("te_pa_ord_sues", "te_pa_sa_suit", "full"),
                                   ("te_pa_ord_audits", "te_pa_sa_audit", "half"),
                                   ("te_pa_ord_inquires", "te_pa_sa_inquiry", "half")):
            with self.subTest(order=action):
                at = run.index(f"limit = {{ {test} = yes }}")
                body = run[at:at + 400]
                self.assertIn(f"{action} = yes", body)
                self.assertIn(f"te_pa_sa_cost = {{ SIZE = {size} }}", body)
                self.assertIn("te_pa_ord_mark = yes", body)
                self.assertLess(body.index("clear_saved_scope = te_pa_l_new"), body.index(f"{action} = yes"))
                # the button prices it the same
                sgui = no_comments(block(self.sguis, f"{action}_sgui"))
                self.assertIn(f"te_pa_sa_cost = {{ SIZE = {size} }}", sgui)
        mark = no_comments(block(self.effects, "te_pa_ord_mark"))
        self.assertIn("scope:te_pa_l_new ?= { set_variable = { name = te_pa_l_auto value = 1 } }", mark)
        named = self.loc["te_pa_ledger_row_named"]
        self.assertIn("SelectLocalization( ScriptContainer.HasVariable('te_pa_l_auto'), 'te_pa_ledger_auto', "
                      "'te_pa_empty' )", named)

    def test_the_suit_order(self):
        sues = no_comments(block(self.triggers, "te_pa_ord_sues"))
        self.assertIn("te_pa_sa_suable = yes", sues)
        self.assertIn("NOT = { var:te_pa_posture ?= 1 }", sues)
        # the chance the state can know (a secret regulator left out), at no pressure (no case is open)
        self.assertIn("te_pa_case_chance_shown_value >= te_pa_ord_suit_line", sues)
        self.assertNotIn("te_pa_case_chance_value", sues)

    def test_oversight_is_for_restrained_firms_and_closes_the_manual_inquiry(self):
        oversees = no_comments(block(self.triggers, "te_pa_ord_oversees"))
        self.assertIn("var:te_pa_posture ?= -1", oversees)
        self.assertIn("owner = { var:te_pa_ord_watch ?= 1 }", oversees)
        inquires = no_comments(block(self.triggers, "te_pa_ord_inquires"))
        self.assertIn("te_pa_sa_under_inquiry = no", inquires)
        audits = no_comments(block(self.triggers, "te_pa_ord_audits"))
        self.assertIn("te_pa_holds_cartel = yes", audits)
        self.assertIn("te_pa_sa_can_audit = yes", audits)
        manual = no_comments(block(self.triggers, "te_pa_sa_can_inquire_row"))
        self.assertIn("te_pa_ord_oversees = no", manual)
        self.assertIn("te_pa_sa_not_overseen_tt", manual)

    def test_oversight_covers_organizations(self):
        """Playtest notes P6 (2026-12-03): "I have Oversight on, and have the Socialist movement's organization under
        Restrained, but I can still run Inquiry - why?" The order opens a Restrained organization's own inquiry, at its
        own price, marked in the ledger, and closes its manual Inquiry; Bring Suits and the audit stay the firms'."""
        inquires = no_comments(block(self.triggers, "te_pa_ord_org_inquires"))
        self.assertIn("te_pa_ord_oversees = yes", inquires)
        self.assertIn("te_pa_osa_can_inquiry = yes", inquires)
        run = no_comments(block(self.effects, "te_pa_orders_month"))
        walk = block_at(run, run.index("every_political_movement = {"))
        self.assertIn("limit = { te_pa_ord_org_inquires = yes }", walk)
        self.assertLess(walk.index("clear_saved_scope = te_pa_l_new"), walk.index("te_pa_osa_inquiry = yes"))
        self.assertLess(walk.index("te_pa_osa_inquiry = yes"), walk.index("te_pa_ord_mark = yes"))
        for firms_only in ("te_pa_sa_", "te_pa_ord_sues", "te_pa_ord_audits"):
            self.assertNotIn(firms_only, walk)
        # the walk runs only while Oversight stands, after the firms' (scope:te_pa_home saved before both)
        self.assertLess(run.index("every_company"), run.index("every_political_movement"))
        self.assertIn("var:te_pa_ord_watch ?= 1", run[run.index("every_company"):run.index("every_political_movement")])
        # its own price is the organizations' button's: te_pa_osa_inquiry pays te_pa_ma_sa_cost's half itself
        osa = no_comments(block(read("common/scripted_effects/te_pa_osa_effects.txt"), "te_pa_osa_inquiry"))
        self.assertIn("te_pa_ma_sa_cost = { SIZE = half }", osa)
        self.assertIn("te_pa_ledger_firm = { VERB = 370 }", osa)
        # the manual Inquiry on an organization is closed while overseen, with the firms' tooltip
        manual = no_comments(block(read("common/scripted_triggers/te_pa_osa_triggers.txt"), "te_pa_osa_inquiry_row"))
        self.assertIn("te_pa_osa_row_isnt = { IS = te_pa_ord_oversees TT = te_pa_sa_not_overseen_tt }", manual)
        # its ledger line says so, as a firm's does
        for key in ("te_pa_ma_ledger_row_org", "te_pa_ma_ledger_row_named"):
            self.assertIn("SelectLocalization( ScriptContainer.HasVariable('te_pa_l_auto'), 'te_pa_ledger_auto', "
                          "'te_pa_empty' )", self.loc[key])
        # the order's hovers name both
        for key in ("te_pa_ord_watch_tt", "te_pa_ord_watch_on_does_tt"):
            self.assertIn("Restrained firm and organization", self.loc[key])
        self.assertIn("te_pa_org_expose_inquiry", self.loc["te_pa_ord_watch_tt"])
        self.assertIn("firms and organizations", self.loc["te_pa_ord_tt"])

    def test_the_buttons(self):
        values = read(ACTIONS_VALUES)
        low = re.search(r"(?m)^te_pa_ord_suit_low = (\d+)", values).group(1)
        high = re.search(r"(?m)^te_pa_ord_suit_high = (\d+)", values).group(1)
        for name, line in (("low", low), ("high", high)):
            sgui = no_comments(block(self.sguis, f"te_pa_ord_suit_{name}_sgui"))
            self.assertIn(f"NOT = {{ var:te_pa_ord_suit ?= {line} }}", sgui)
            self.assertIn(f"te_pa_ord_set_suit = {{ LINE = {line} }}", sgui)
        for name in ("suit_off", "suit_low", "suit_high", "watch_off", "watch_on"):
            with self.subTest(button=name):
                sgui = no_comments(block(self.sguis, f"te_pa_ord_{name}_sgui"))
                self.assertIn("ai_is_valid = { always = no }", sgui)
                self.assertIn("te_pa_ord_in_force_tt", sgui)
                self.assertRegex(sgui, rf"custom_tooltip = \{{\s*text = te_pa_ord_{name}_does_tt")
                self.assertIn(f"te_pa_ord_{name}_btn_tt", self.loc)
                self.assertIn(f"te_pa_ord_{name}_does_tt", self.loc)
        panel = no_comments(gui_type(self.gui, "te_pa_orders_panel"))
        # the two orders' rows and the posture doctrine's Settings
        self.assertEqual(panel.count("using = te_own_country_only"), 3)
        self.assertEqual(panel.count("Not( GetMetaPlayer.IsObserver )"), 3)
        for name in ("suit_off", "suit_low", "suit_high", "watch_off", "watch_on"):
            self.assertIn(f"GetScriptedGui('te_pa_ord_{name}_sgui')", panel)
        # another country's tab shows its orders in words, read from its Country
        self.assertIn("Country.MakeScope.ScriptValue('te_pa_ord_suit_now')", panel)
        self.assertIn("Country.MakeScope.ScriptValue('te_pa_ord_watch_now')", panel)

    # Playtest notes P6, the second step (the plan's decision P-f: Follow / Exempt, read by both orders).

    @staticmethod
    def model(watch, suit_line, posture, exempt, chance):
        """What the two orders do to one actor this month, as te_pa_ord_oversees and te_pa_ord_sues read it (the
        tests below hold the script to these conditions): Oversight acts on a Restrained one, Bring Suits on one not
        Favored whose chance meets the line; neither on an exempt one."""
        overseen = watch and posture == -1 and not exempt
        sued = suit_line > 0 and posture != 1 and not exempt and chance >= suit_line
        return overseen, sued

    def test_the_exemption_is_read_by_both_orders(self):
        exempt_now = no_comments(block(self.triggers, "te_pa_ord_exempt_now"))
        self.assertEqual(exempt_now.split(), ["var:te_pa_ord_exempt", "?=", "1"])
        oversees = no_comments(block(self.triggers, "te_pa_ord_oversees")).split()
        self.assertEqual(oversees, "owner = { var:te_pa_ord_watch ?= 1 } var:te_pa_posture ?= -1 "
                                   "te_pa_ord_exempt_now = no".split())
        sues = no_comments(block(self.triggers, "te_pa_ord_sues"))
        self.assertIn("te_pa_ord_exempt_now = no", sues)
        # every order's own trigger goes through te_pa_ord_oversees, so the exemption reaches the audit, the firms'
        # inquiry and the organizations' walk, and the manual Inquiry opens again on an exempt actor
        for name in ("te_pa_ord_inquires", "te_pa_ord_audits", "te_pa_ord_org_inquires"):
            self.assertIn("te_pa_ord_oversees = yes", no_comments(block(self.triggers, name)))
        self.assertIn("te_pa_ord_oversees = no", no_comments(block(self.triggers, "te_pa_sa_can_inquire_row")))
        org = read("common/scripted_triggers/te_pa_osa_triggers.txt")
        self.assertIn("IS = te_pa_ord_oversees", no_comments(block(org, "te_pa_osa_inquiry_row")))

    def test_the_orders_both_ways(self):
        # Follow (the default): each order acts where it did before the override
        self.assertEqual(self.model(True, 60, -1, False, 70), (True, True))
        self.assertEqual(self.model(True, 75, 0, False, 70), (False, False))
        self.assertEqual(self.model(False, 60, 1, False, 90), (False, False))
        # Exempt: neither acts, whatever the posture and the chance; back at Follow, each acts again
        for posture in (-1, 0):
            self.assertEqual(self.model(True, 60, posture, True, 99), (False, False))
            self.assertNotEqual(self.model(True, 60, posture, False, 99), (False, False))

    def test_the_override_buttons(self):
        org_sguis = read("common/scripted_guis/te_pa_osa_sguis.txt")
        org_triggers = read("common/scripted_triggers/te_pa_osa_triggers.txt")
        for kind, sguis, prefix, triggers in (("firm", self.sguis, "te_pa_ord", self.triggers),
                                              ("org", org_sguis, "te_pa_osa_ord", org_triggers)):
            for mode, cmd in (("follow", "te_pa_ord_cmd_follow"), ("exempt", "te_pa_ord_cmd_exempt")):
                with self.subTest(kind=kind, mode=mode):
                    sgui = no_comments(block(sguis, f"{prefix}_{mode}_sgui"))
                    self.assertIn("ai_is_valid = { always = no }", sgui)
                    self.assertIn("saved_scopes = { te_pa_row }", sgui)
                    self.assertIn(f"is_valid = {{ {prefix}_{mode}_row = yes }}", sgui)
                    self.assertRegex(sgui, rf"custom_tooltip = \{{\s*text = {prefix}_{mode}_does_tt\s*{cmd} = yes")
                    self.assertIn(f"{prefix}_{mode}_does_tt", self.loc)
                    self.assertIn(f"{prefix}_{mode}_btn_tt", self.loc)
            # the setting in force is grayed: Follow needs an exempt actor, Exempt one that follows
            follow = no_comments(block(triggers, f"{prefix}_follow_row"))
            exempt = no_comments(block(triggers, f"{prefix}_exempt_row"))
            self.assertRegex(follow, r"te_pa_ord_exempt_now = yes|IS = te_pa_ord_exempt_now")
            self.assertRegex(exempt, r"te_pa_ord_exempt_now = no|te_pa_osa_row_isnt = \{ IS = te_pa_ord_exempt_now")
        cmd_exempt = no_comments(block(self.effects, "te_pa_ord_cmd_exempt"))
        cmd_follow = no_comments(block(self.effects, "te_pa_ord_cmd_follow"))
        self.assertIn("set_variable = { name = te_pa_ord_exempt value = 1 }", cmd_exempt)
        self.assertIn("te_pa_drop = { VAR = te_pa_ord_exempt }", cmd_follow)
        for cmd in (cmd_exempt, cmd_follow):
            # the row again at once, which writes an organization's mirror too
            self.assertIn("te_pa_row_sync = yes", cmd)
            self.assertIn("scope:te_pa_row ?= {", cmd)

    def test_the_exemption_survives_what_a_revolution_keeps(self):
        """A variable on the record: a firm's moves with its company; an organization's rides its country's mirror,
        so a disbanded organization's waits and a revolution's winner keeps it (the lists and modifiers it would not)."""
        import sys
        sys.path.insert(0, str(ROOT / "scripts" / "generators"))
        import private_actors_config as cfg
        self.assertIn("te_pa_ord_exempt", cfg.MA_MIRROR_FIELDS)
        self.assertNotRegex(read(ACTIONS_EFFECTS) + read(ACTIONS_TRIGGERS),
                            r"(add_to_variable_list|add_modifier)[^\n]*te_pa_ord_exempt")

    def test_the_override_row_on_the_pages(self):
        row = no_comments(gui_type(self.gui, "te_pa_ord_row"))
        self.assertIn("using = te_own_country_only", row)
        self.assertIn("Not( GetMetaPlayer.IsObserver )", row)
        # each button, and the stand-in that shows in its place while its setting is in force (te_pa_current_mark)
        self.assertEqual(row.count("size = { 140 28 }"), 4)
        self.assertEqual(row.count("max_width = 132"), 4)
        self.assertEqual(row.count("te_pa_current_mark = {"), 2)
        self.assertIn("size = { 192 28 }", row)
        self.assertIn("size = { 284 28 }", row)
        self.assertEqual(140 + 4 + 140, 284)
        self.assertEqual(192 + 4 + 284, 480)
        # the setting in force, read live from the record through the row (te_pa_ord_row_exempt), not a copy
        self.assertIn("ScriptContainer.MakeScope.ScriptValue('te_pa_ord_row_exempt')", row)
        live = no_comments(block(read(ACTIONS_VALUES), "te_pa_ord_row_exempt"))
        self.assertIn("var:te_pa_r_firm ?= { te_pa_ord_exempt_now = yes }", live)
        head = gui_type(self.gui, "te_pa_page_header")
        org_head = gui_type(self.gui, "te_pa_ma_page_header")
        self.assertIn("GetScriptedGui('te_pa_ord_follow_sgui')", head)
        self.assertIn("GetScriptedGui('te_pa_ord_exempt_sgui')", head)
        self.assertIn("GetScriptedGui('te_pa_osa_ord_follow_sgui')", org_head)
        self.assertIn("GetScriptedGui('te_pa_osa_ord_exempt_sgui')", org_head)
        # under the posture on each page
        self.assertLess(head.index("te_pa_posture_restrained_sgui"), head.index("te_pa_ord_row = {"))
        self.assertLess(org_head.index("te_pa_org_posture_buttons"), org_head.index("te_pa_ord_row = {"))
        # the label's hover ends on the order's live reading for this actor
        self.assertIn("te_pa_ord_status_firm", self.loc["te_pa_page_ord_tt"])
        self.assertIn("te_pa_ord_status_org", self.loc["te_pa_org_page_ord_tt"])
        custom = read(CUSTOM)
        for kind in ("firm", "org"):
            status = no_comments(block(custom, f"te_pa_ord_status_{kind}"))
            self.assertLess(status.index("te_pa_ord_exempt_now = yes"), status.index("te_pa_ord_oversees = yes"))

    def test_the_tab_counts_the_exempt_live(self):
        panel = no_comments(gui_type(self.gui, "te_pa_orders_panel"))
        self.assertIn("Country.MakeScope.ScriptValue('te_pa_ord_exempt_n')", panel)
        n = no_comments(block(read(ACTIONS_VALUES), "te_pa_ord_exempt_n"))
        self.assertIn("every_company", n)
        self.assertIn("every_political_movement", n)
        self.assertEqual(n.count("te_pa_ord_exempt_now = yes"), 2)
        # the order's words name the exemption
        self.assertIn("exempt", self.loc["te_pa_ord_tt"])
        self.assertIn("not exempt", self.loc["te_pa_ord_watch_on_does_tt"])
        for name in ("low", "high"):
            self.assertIn("not Favored or exempt", self.loc[f"te_pa_ord_suit_{name}_does_tt"])


class CrossLinkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gui = pa_gui(ROOT)
        cls.card = read(CARD_GUI)
        cls.core = read(CORE_EFFECTS)
        cls.loc = loc()

    def test_a_state_opens_through_vanillas_calls(self):
        goto = gui_type(self.gui, "te_pa_state_goto")
        self.assertIn("onclick = \"[InformationPanelBar.OpenStatePanel( State.AccessSelf )]\"", goto)
        self.assertIn("onclick = \"[State.ZoomToCapital]\"", goto)
        self.assertIn("button_icon_goto", re.search(r"type te_pa_state_goto = (\w+)", self.gui).group(1))
        # each state the window and the tab name: the headquarters, the works, the seat, the three holdings' states,
        # a pledge of rights, a concession's state
        for var in ("te_pa_r_hq_state", "te_pa_r_seat", "te_pa_r_found_state", "te_pa_r_town_state",
                    "te_pa_r_lab_state", "te_pa_r_rp_state", "te_pa_ab_state"):
            with self.subTest(state=var):
                self.assertRegex(self.gui, r"te_pa_state_goto = \{\s*datacontext = \"\[ScriptContainer\.MakeScope\.Var\('"
                                 + var + r"'\)\.GetState\]\"")

    def test_the_laws_open_the_politics_panel_for_our_own_country(self):
        goto = gui_type(self.gui, "te_pa_law_goto")
        self.assertIn("using = te_own_country_only", goto)
        self.assertIn("InformationPanelBar.OpenPanelTab('politics', 'default')", goto)
        # the third pass's laws track: the page's campaign line names its law too
        self.assertEqual(self.gui.count("te_pa_law_goto = {}"), 3)

    def test_another_countrys_firm_is_named_by_where_it_is_held(self):
        self.assertNotIn("Company.MakeScope", self.gui + self.card)
        self.assertNotIn("Company.GetCountry.IsLocalPlayer", self.gui + self.card)
        pick = no_comments(block(self.core, "te_pa_view_pick_firm"))
        table = dict((int(code), var) for code, var in re.findall(
            r"scope:te_pa_view_slot = (\d+) \}\s*var:(\w+) \?= \{ save_scope_as = te_pa_view_pick \}", pick))
        self.assertEqual(len(table), 15)
        passed = re.findall(r"AddScope\( 'te_pa_view_src', (\w+)\.MakeScope \)\.AddScope\( 'te_pa_view_slot', "
                            r"MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)", self.gui + self.card)
        self.assertEqual(len(passed), 17)
        for m in re.finditer(r"datacontext = \"\[(Country|ScriptContainer)\.MakeScope\.Var\('(\w+)'\)\.GetCompany\]\""
                             r"((?:(?!datacontext = ).)*?)MakeScopeValue\( '\(CFixedPoint\)(\d+)' \)",
                             self.gui + self.card, re.S):
            source, var, slot = m.group(1), m.group(2), int(m.group(4))
            with self.subTest(var=var, slot=slot):
                self.assertEqual(table[slot], var)
                self.assertIn(f"AddScope( 'te_pa_view_src', {source}.MakeScope )", m.group(0))

    def test_a_firm_arrow_is_our_own_tabs(self):
        """The public tab's rule (test_te_system_tab_bodies.py's GuardTest): the arrow executes a scripted GUI and
        opens a window that holds controls, so it sits under te_own_country_only, on a widget of its own."""
        link = no_comments(gui_type(self.gui, "te_pa_firm_link"))
        guard = link.index("using = te_own_country_only")
        self.assertLess(guard, link.index("te_pa_firm_open_button"))
        self.assertLess(guard, link.index("te_pa_firm_view_button"))
        # the guard's widget carries no visible of its own (that would replace the guard's)
        guarded = block_at(link, link.rindex("widget = {", 0, guard) + len("widget = "))
        self.assertNotIn("visible =", guarded.split("widget = {")[0])

    def test_the_view_is_kept_and_let_go(self):
        keep = no_comments(block(self.core, "te_pa_view_keep"))
        self.assertIn("add_to_variable_list = { name = te_pa_view_rows target = scope:te_pa_view_row }", keep)
        self.assertIn("set_variable = { name = te_pa_view_cap value = scope:te_pa_view_cap_state }", keep)
        self.assertLess(keep.index("te_pa_view_clear = yes"), keep.index("add_to_variable_list"))
        self.assertIn("te_pa_view_drop_firm = yes", block(self.core, "te_pa_clear_firm"))
        clear = no_comments(block(self.core, "te_pa_clear_firm"))
        self.assertLess(clear.index("te_pa_view_drop_firm = yes"), clear.index("destroy_container = yes"))
        self.assertIn("te_pa_view_clear = yes", no_comments(block(self.core, "te_pa_teardown")))
        sgui = no_comments(block(read(SGUIS), "te_pa_view_firm_sgui"))
        self.assertIn("saved_scopes = { te_pa_view_src te_pa_view_slot }", sgui)
        self.assertIn("ai_is_valid = { always = no }", sgui)

    def test_the_foreign_page_hides_every_control(self):
        body = gui_type(self.gui, "te_pa_actor_popup_body")
        foreign = body[body.index("te_pa_actor_foreign"):body.index("te_pa_actor_page = {}")]
        # its country through the stored capital (gotcha #15's proven route), so te_own_country_only reads false
        self.assertIn("datacontext = \"[GetPlayer.MakeScope.Var('te_pa_view_cap').GetState.GetCountry]\"", foreign)
        self.assertIn("datamodel = \"[GetPlayer.MakeScope.GetList('te_pa_view_rows')]\"", foreign)
        own_country = gui_type(read("gui/te_system_tab_widgets.gui").replace("template te_own_country_only",
                                                                             "type te_own_country_only = x"),
                               "te_own_country_only")
        self.assertIn("Country.IsLocalPlayer", own_country)
        # every way back to our own firms clears the mark
        for name in ("te_pa_firm_open_button", "te_pa_actor_switch_row"):
            self.assertIn("GetVariableSystem.Clear( 'te_pa_actor_foreign' )", gui_type(self.gui, name))
        view = gui_type(self.gui, "te_pa_firm_view_button")
        self.assertIn("GetVariableSystem.Set( 'te_pa_actor_foreign', 'yes' )", view)
        for key in ("te_pa_state_goto_tt", "te_pa_firm_view_tt", "te_pa_law_goto_tt", "te_pa_aw_foreign",
                    "te_pa_aw_foreign_tt"):
            self.assertIn(key, self.loc)


if __name__ == "__main__":
    unittest.main()
