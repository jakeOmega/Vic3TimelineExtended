"""Private Actors, Phase 0: Actionable Secrecy (docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md
§ 2.1, and Appendix A.2 for the owner's answers).

An organization's network and armed wing are no longer secret: the state sees their strength, ceiling and upkeep, as it
has seen a firm's cartel since pa7. What it can lack is where they are. A holding is Unlocated until an exposure finds it,
and Located for three years after. Pinned here:

- the strength module's secrecy is off for an organization's holdings, and Unlocated is its own trigger, the open body
  and the press never, the wing only where it hides (not a paramilitary's marching militia, not a deputized auxiliary);
- an act goes unattributed while its holding is Unlocated (the network's only at Underground or Armed), and every
  site that writes an author-unknown line or posts an author-unknown notice also stages the sole suspect, so a notice
  never reads a stale one;
- the sole suspect: no other organization of the country holds the same kind of holding Unlocated with any strength;
- the row copies the network's and wing's figures and marks each Unlocated, or Located for so many months; the page
  line, the roster's chip and the ledger row read them; the notices splice the suspect sentence.

The exposure roll keeps its gate (the owner's answer 2); Prosecute and Sweep need the organization Located, a marching
militia counting (test_pa_osa.py holds the rest of those). The follow-up: an act's money is secret spending exactly while
its line hides its author, and the page's Acts line shows the open part.

Run: .venv/bin/python -m pytest test_pa_secrecy.py -q
"""

import re
import unittest
from pathlib import Path

from test_pa_org import block

ROOT = Path(__file__).resolve().parent

ORG_TRIGGERS = "common/scripted_triggers/te_pa_org_triggers.txt"
OSA_TRIGGERS = "common/scripted_triggers/te_pa_osa_triggers.txt"
ORG_EFFECTS = "common/scripted_effects/te_pa_org_effects.txt"
ORGV_EFFECTS = "common/scripted_effects/te_pa_orgv_effects.txt"
B_EFFECTS = "common/scripted_effects/te_pa_orgv_b_effects.txt"
C_EFFECTS = "common/scripted_effects/te_pa_orgv_c_effects.txt"
ORG_VALUES = "common/script_values/te_pa_org_values.txt"
OSA_VALUES = "common/script_values/te_pa_osa_values.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
WINDOW_VALUES = "common/script_values/te_pa_window_values.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
MOVEMENT_GUI = "gui/te_pa_movement.gui"
LOC_DIR = ROOT / "localization" / "english"

# The ten notices an act posts when its holding is Unlocated (common/messages/te_pa_messages.txt).
UNKNOWN_NOTICES = ("assn_lead", "assn", "assn_voice", "attack", "csab", "disobey", "expr", "infra", "parallel",
                   "sabotage")
SUSPECT_SPLICE = "[GetPlayer.GetCustom('te_pa_org_suspect_cn')]"


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def flat(rel: str, name: str) -> str:
    return re.sub(r"\s+", " ", block(rel, name)).strip()


def loc() -> dict:
    out = {}
    for path in LOC_DIR.glob("*_l_english.yml"):
        for key, value in re.findall(r'(?m)^ ([\w.]+):\d* "(.*)"', path.read_text(encoding="utf-8-sig")):
            out[key] = value
    return out


class SecrecyTest(unittest.TestCase):
    def test_no_organization_holding_is_secret_to_the_strength_module(self):
        for h in ("org", "cell", "arm"):
            with self.subTest(holding=h):
                self.assertEqual(flat(ORG_TRIGGERS, f"te_pa_st_hidden_{h}"), "always = no")

    def test_nothing_reads_the_old_per_holding_secrecy_directly(self):
        # each is always no now, so a direct reader would attribute every act; the generic te_pa_st_hidden is the
        # strength module's, and stays
        for folder in ("common", "events", "gui"):
            for path in (ROOT / folder).rglob("*"):
                if path.suffix not in (".txt", ".gui"):
                    continue
                for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
                    code = line.split("#", 1)[0]
                    if re.search(r"\bte_pa_st_hidden_(org|cell|arm)\b", code) and not re.match(
                            r"^te_pa_st_hidden_(org|cell|arm) = \{ always = no \}$", code.strip()):
                        self.fail(f"{path.relative_to(ROOT)}:{n} reads {code.strip()}")

    def test_unlocated_by_holding(self):
        self.assertEqual(flat(ORG_TRIGGERS, "te_pa_org_unloc"), "te_pa_org_unloc_$H$ = yes")
        self.assertEqual(flat(ORG_TRIGGERS, "te_pa_org_unloc_org"), "always = no")
        self.assertEqual(flat(ORG_TRIGGERS, "te_pa_org_unloc_press"), "always = no")
        self.assertEqual(flat(ORG_TRIGGERS, "te_pa_org_unloc_cell"), "te_pa_org_located_cell = no")
        self.assertEqual(flat(ORG_TRIGGERS, "te_pa_org_unloc_arm"),
                         "te_pa_org_hides_arm = yes te_pa_org_located_arm = no")
        self.assertEqual(flat(ORG_TRIGGERS, "te_pa_org_hides_cell"), "always = yes")
        hides = flat(ORG_TRIGGERS, "te_pa_org_hides_arm")
        self.assertIn("OR = { te_pa_gen_org_arm_open = no has_variable = te_pa_pv_asm }", hides)
        self.assertIn("NOT = { has_variable = te_pa_pv_dep }", hides)
        # one comparison through the guarded reader (-1000 when never exposed): te_pa_org_unloc_<h> calls it with
        # "= no", and a has_variable guard beside its read under a negation reads the variable bare
        # (scripting_best_practices.md, "Write NOR or NAND, Never a Multi-Child NOT"; the review of #2495)
        for h in ("cell", "arm"):
            with self.subTest(holding=h):
                self.assertEqual(flat(ORG_TRIGGERS, f"te_pa_org_located_{h}"),
                                 f"te_pa_osa_v_{h}_known > te_pa_org_known_since")
                self.assertRegex(flat("common/script_values/te_pa_osa_values.txt", f"te_pa_osa_v_{h}_known"),
                                 rf"^value = -1000 if = {{ limit = {{ has_variable = te_pa_org_{h}_known }} "
                                 rf"value = var:te_pa_org_{h}_known }}$")

    def test_a_marching_militia_counts_as_located_for_the_gates(self):
        # the owner, 2026-12-09, asked whether a militia that marches in the open should count for Prosecute and Sweep:
        # "yes it should I think"
        self.assertEqual(flat(OSA_TRIGGERS, "te_pa_osa_located"),
                         "OR = { te_pa_osa_v_cell_known > te_pa_org_known_since te_pa_osa_v_arm_known > "
                         "te_pa_org_known_since te_pa_org_marches_arm = yes te_reb_fights_now = yes }",
                         "and an organization whose movement has a rebellion (rebellions.md)")
        self.assertEqual(flat(ORG_TRIGGERS, "te_pa_org_marches_arm"),
                         "te_pa_org_open_arm = yes te_pa_v_arm > 0 te_pa_org_hides_arm = no")
        # one AND, so "= no" negates the whole under either reading of a multi-child negation
        self.assertRegex(flat(ORG_TRIGGERS, "te_pa_org_hides_arm"), r"^AND = \{ .* \}$")
        for gate in ("te_pa_osa_leaders_known", "te_pa_osa_sweep_ready"):
            with self.subTest(gate=gate):
                self.assertIn("te_pa_osa_located = yes", flat(OSA_TRIGGERS, gate))
        self.assertNotIn("te_pa_osa_exposed_recently", text(OSA_TRIGGERS))

    def test_only_an_unlocated_holding_rolls_exposure(self):
        self.assertEqual(flat(OSA_TRIGGERS, "te_pa_osa_secret_held"), "te_pa_org_unloc_$H$ = yes te_pa_v_$H$ > 0")

    def test_the_network_acts_covertly_only_underground_or_armed(self):
        self.assertEqual(flat(ORG_TRIGGERS, "te_pa_org_covert_cell"),
                         "te_pa_osa_hidden_stage = yes te_pa_org_unloc_cell = yes")
        # every armed act is Armed-only and needs neither strength nor an open wing
        self.assertEqual(flat(ORG_TRIGGERS, "te_pa_org_covert_arm"), "te_pa_osa_armed = yes te_pa_org_unloc_arm = yes")
        # the sole suspect is expanded for every HIDDEN a notice passes, the Reform league's open org included
        for h in ("org", "press"):
            with self.subTest(holding=h):
                self.assertEqual(flat(ORG_TRIGGERS, f"te_pa_org_covert_{h}"), "always = no")


class AttributionTest(unittest.TestCase):
    # each site that writes a secret line: its gate and the suspect line after it
    SECRET_LINES = (
        (ORGV_EFFECTS, "te_pa_orgv_line", "te_pa_org_covert_cell = yes", "cell"),
        (ORGV_EFFECTS, "te_pa_orgv_arm_line", "te_pa_org_unloc_arm = yes", "arm"),
        (B_EFFECTS, "te_pa_orgv_hit_state", "te_pa_org_unloc_arm = yes", "arm"),
        (C_EFFECTS, "te_pa_orgv_c_line", "te_pa_org_unloc_$HIDDEN$ = yes", "$HIDDEN$"),
    )

    def test_each_secret_line_marks_its_sole_suspect(self):
        for rel, name, gate, h in self.SECRET_LINES:
            with self.subTest(effect=name):
                body = flat(rel, name)
                self.assertIn(gate, body)
                after_gate = body[body.index(gate):]
                self.assertIn("KNOWN = 0", after_gate)
                self.assertIn(f"te_pa_org_suspect_line = {{ H = {h} }}", after_gate)

    def test_street_fight_and_expropriation_mark_theirs(self):
        body = re.sub(r"\s+", " ", text(B_EFFECTS))
        for verb in ("417", "418"):
            with self.subTest(verb=verb):
                self.assertRegex(body, r"VERB = " + verb + r" KNOWN = 0 \} \} te_pa_org_suspect_line = \{ H = cell \}")

    def test_every_unknown_notice_stages_its_suspect_first(self):
        # te_pa_org_note_suspect lives on the country between notices: a post that skipped the staging would read the
        # last one's
        posts = 0
        for rel in (ORGV_EFFECTS, B_EFFECTS, C_EFFECTS):
            body = re.sub(r"\s+", " ", text(rel))
            posts += body.count("post_notification = $UNKNOWN$")
            for m in re.finditer(r"post_notification = \$UNKNOWN\$", body):
                with self.subTest(file=rel, at=m.start()):
                    self.assertRegex(body[max(0, m.start() - 200):m.start()],
                                     r"te_pa_org_suspect_stage = \{ MV = te_pa_note_mv H = (arm|\$HIDDEN\$) \} $")
        self.assertEqual(posts, 2, "te_pa_orgv_arm_notice's and te_pa_orgv_b_notice's")
        # no notice names its author anywhere else
        for rel in (ORGV_EFFECTS, B_EFFECTS, C_EFFECTS, "common/scripted_effects/te_pa_orgv_b2_effects.txt"):
            body = text(rel)
            for key in UNKNOWN_NOTICES:
                for m in re.finditer(rf"post_notification = te_pa_org_{key}_unknown\b", body):
                    self.fail(f"{rel} posts te_pa_org_{key}_unknown outside the two notice helpers")

    def test_the_staging_drops_the_last_suspect(self):
        stage = flat(ORGV_EFFECTS, "te_pa_org_suspect_stage")
        self.assertTrue(stage.startswith("te_pa_drop = { VAR = te_pa_org_note_suspect }"), stage)
        self.assertIn("limit = { scope:$MV$ = { te_pa_org_sole_suspect = { H = $H$ } } }", stage)
        line = flat(ORGV_EFFECTS, "te_pa_org_suspect_line")
        self.assertEqual(line, "if = { limit = { te_pa_org_sole_suspect = { H = $H$ } } scope:te_pa_l_new ?= { "
                               "set_variable = { name = te_pa_l_suspect value = 1 } } }")


class SoleSuspectTest(unittest.TestCase):
    def test_no_other_organization_holds_the_same_kind_unlocated(self):
        body = flat(ORG_TRIGGERS, "te_pa_org_sole_suspect")
        self.assertTrue(body.startswith("save_temporary_scope_as = te_pa_sus_mv owner ?= { NOT = { "
                                        "any_political_movement = {"), body)
        walk = body[body.index("any_political_movement"):]
        # who could have done it in secret through H, not who holds strength in it (the review of #2495: a convicted
        # wing at 0 still attacks; a Moderate organization's leftover network cannot act in secret)
        for part in ("NOT = { this = scope:te_pa_sus_mv }", "te_pa_is_ma = yes", "te_pa_gen_org_built = yes",
                     "te_pa_org_frozen = no", "te_pa_org_covert_$H$ = yes"):
            with self.subTest(part=part):
                self.assertIn(part, walk)
        self.assertNotIn("te_pa_v_$H$", walk)

    def test_the_owner_is_quoted(self):
        src = text(ORG_TRIGGERS)
        head = src[:src.index("te_pa_org_sole_suspect = {")]
        self.assertIn("if there is only one possibility", head[-600:])


class RowTest(unittest.TestCase):
    def test_the_row_copies_the_network_and_wing_as_known(self):
        hold = flat(ORG_EFFECTS, "te_pa_org_row_hold")
        for field in ("", "_ceil", "_upk", "_dy"):
            with self.subTest(field=field):
                self.assertIn(f"FROM = te_pa_$H${field} TO = te_pa_r_$H${field} }}", hold)
        self.assertIn("te_pa_ct_terms_$H$ = { DO = copy }", hold)
        self.assertIn("set_variable = { name = te_pa_r_$H$_unloc value = 0 } if = { limit = { scope:te_pa_sync_firm = "
                      "{ te_pa_v_$H$ > 0 te_pa_org_unloc_$H$ = yes } } set_variable = { name = te_pa_r_$H$_unloc "
                      "value = 1 } }", hold)
        # a wing in the open has no months Located to show
        self.assertIn("set_variable = { name = te_pa_r_$H$_loc_left value = 0 } if = { limit = { scope:te_pa_sync_firm "
                      "= { te_pa_org_hides_$H$ = yes } }", hold)
        copy = flat(ORG_EFFECTS, "te_pa_org_row_copy")
        self.assertIn("te_pa_org_row_hold = { H = cell } te_pa_org_row_hold = { H = arm }", copy)
        self.assertIn("if = { limit = { OR = { var:te_pa_r_cell_unloc ?= 1 var:te_pa_r_arm_unloc ?= 1 } } "
                      "set_variable = { name = te_pa_r_ounloc value = 1 } }", copy)
        self.assertNotIn("te_pa_org_row_secret", text(ORG_EFFECTS))

    def test_the_months_located(self):
        for h in ("cell", "arm"):
            with self.subTest(holding=h):
                self.assertEqual(flat(ORG_VALUES, f"te_pa_org_loc_left_{h}"),
                                 f"value = 0 if = {{ limit = {{ te_pa_org_located_{h} = yes }} value = "
                                 f"var:te_pa_org_{h}_known subtract = te_pa_org_known_since }} min = 0")

    def test_the_page_line_reads_unlocated_then_located_then_open(self):
        for h in ("cell", "arm"):
            with self.subTest(holding=h):
                self.assertEqual(
                    flat(CUSTOM_LOC, f"te_pa_org_loc_{h}_c"),
                    f"type = container random_valid = no text = {{ trigger = {{ var:te_pa_r_{h}_unloc ?= 1 }} "
                    f"localization_key = te_pa_org_page_unloc }} text = {{ trigger = {{ has_variable = "
                    f"te_pa_r_{h}_loc_left var:te_pa_r_{h}_loc_left > 0 }} localization_key = te_pa_org_page_loc_{h} }} "
                    f"text = {{ localization_key = te_pa_org_page_loc }}")

    def test_the_holding_lines_show_strength_whatever_the_secrecy(self):
        gui = text(MOVEMENT_GUI)
        for h in ("cell", "arm"):
            with self.subTest(holding=h):
                self.assertNotIn(f"te_pa_org_page_h_{h}_hid", gui)
                self.assertIn(f"'te_pa_org_page_h_{h}', 'te_pa_org_page_h_{h}_none'", gui)
        strings = loc()
        for h in ("cell", "arm"):
            with self.subTest(holding=h):
                self.assertNotIn(f"te_pa_org_page_h_{h}_hid", strings)
                self.assertTrue(strings[f"te_pa_org_page_h_{h}"].endswith(
                    f"[ScriptContainer.GetCustom('te_pa_org_loc_{h}_c')]"))

    def test_the_roster_chip(self):
        chips = flat(CUSTOM_LOC, "te_pa_org_chips_c")
        for key, trigger in (("te_pa_org_chips_banned_unloc", "var:te_pa_r_obanned ?= 1 var:te_pa_r_ounloc ?= 1"),
                             ("te_pa_org_chips_recog_unloc", "var:te_pa_r_orecog ?= 1 var:te_pa_r_ounloc ?= 1"),
                             ("te_pa_org_chips_pledge_unloc", "var:te_pa_r_opledge ?= 1 var:te_pa_r_ounloc ?= 1"),
                             ("te_pa_org_chips_unloc", "var:te_pa_r_ounloc ?= 1")):
            with self.subTest(key=key):
                self.assertIn(f"text = {{ trigger = {{ {trigger} }} localization_key = {key} }}", chips)
        # the pairs come before their singles, and the plain Unlocated last before the empty text
        order = [m.group(1) for m in re.finditer(r"localization_key = (\w+)", chips)]
        self.assertLess(order.index("te_pa_org_chips_banned_unloc"), order.index("te_pa_org_chips_banned"))
        self.assertLess(order.index("te_pa_org_chips_recog_unloc"), order.index("te_pa_org_chips_recog"))
        self.assertLess(order.index("te_pa_org_chips_pledge_unloc"), order.index("te_pa_org_chips_pledge"))
        self.assertEqual(order[-2:], ["te_pa_org_chips_unloc", "te_pa_empty"])
        self.assertIn("var:te_pa_r_ounloc ?= 1", flat(OSA_VALUES, "te_pa_osa_chips_value"))


class ActsMoneyTest(unittest.TestCase):
    """The follow-up (the owner, 2026-12-09: "sure, as a followup pr"): an act's money is secret spending exactly while its
    line hides its author, so the page's Acts line shows what the state can attribute and no more."""

    SPEND = re.compile(r"if = \{ limit = \{ (?P<gate>[^{}]*?) \} te_pa_spend_funds = \{ AMOUNT = te_pa_orgv_price_value "
                       r"USE = secret \} \} else = \{ te_pa_spend_funds = \{ AMOUNT = te_pa_orgv_price_value "
                       r"USE = (?P<open>\w+) \} \}")
    # Each act: its spend's gate, the same as its line's, and the use its open money takes.
    ACTS = {
        (ORGV_EFFECTS, "te_pa_orgv_do_drive"): ("te_pa_org_covert_cell = yes", "rival"),
        (ORGV_EFFECTS, "te_pa_orgv_do_strike"): ("te_pa_org_covert_cell = yes", "labor"),
        (ORGV_EFFECTS, "te_pa_orgv_boycott_hit"): ("te_pa_org_covert_cell = yes", "other"),
        (ORGV_EFFECTS, "te_pa_orgv_do_sabotage"): ("te_pa_org_unloc_arm = yes", "rival"),
        (ORGV_EFFECTS, "te_pa_orgv_assn_attempt"): ("te_pa_org_unloc_arm = yes", "other"),
        (B_EFFECTS, "te_pa_orgv_do_street_fight"): ("te_pa_orgv_fight_hidden = yes", "rival"),
        (B_EFFECTS, "te_pa_orgv_hit_state"): ("te_pa_org_unloc_arm = yes", "other"),
        # an attempt on the head of state or the heir always exposes the wing, so it pays openly
        (B_EFFECTS, "te_pa_orgv_assn_leader_attempt"): ("local_var:te_pa_orgv_aim ?= 0 te_pa_org_unloc_arm = yes", "other"),
        (C_EFFECTS, "te_pa_orgv_do_disobey"): ("te_pa_osa_hidden_stage = yes te_pa_org_unloc_cell = yes", "other"),
        (C_EFFECTS, "te_pa_orgv_do_parallel"): ("te_pa_osa_hidden_stage = yes te_pa_org_unloc_cell = yes", "other"),
        (C_EFFECTS, "te_pa_orgv_do_sabotage_cn"): ("te_pa_osa_hidden_stage = yes te_pa_org_unloc_arm = yes", "rival"),
    }

    def test_each_act_books_secret_money_by_its_lines_gate(self):
        for (rel, name), (gate, use) in self.ACTS.items():
            with self.subTest(act=name):
                spends = [m.groupdict() for m in self.SPEND.finditer(flat(rel, name))]
                self.assertEqual(spends, [{"gate": gate, "open": use}])

    def test_the_lines_use_those_gates(self):
        self.assertIn("limit = { te_pa_org_covert_cell = yes }", flat(ORGV_EFFECTS, "te_pa_orgv_line"))
        self.assertIn("limit = { te_pa_org_unloc_arm = yes }", flat(ORGV_EFFECTS, "te_pa_orgv_arm_line"))
        self.assertIn("limit = { te_pa_osa_hidden_stage = yes te_pa_org_unloc_$HIDDEN$ = yes }",
                      flat(C_EFFECTS, "te_pa_orgv_c_line"))
        self.assertIn("limit = { te_pa_org_unloc_arm = yes } scope:te_pa_home = { te_pa_ledger_add = { VERB = $SECRET$ "
                      "KNOWN = 0 } }", flat(B_EFFECTS, "te_pa_orgv_hit_state"))
        self.assertIn("limit = { te_pa_orgv_fight_hidden = yes } scope:te_pa_home = { te_pa_ledger_add = { VERB = 417 "
                      "KNOWN = 0 } }", flat(B_EFFECTS, "te_pa_orgv_do_street_fight"))
        for name, held in (("te_pa_orgv_do_disobey", "cell"), ("te_pa_orgv_do_parallel", "cell")):
            with self.subTest(act=name):
                self.assertIn(f"HIDDEN = {held} }}", flat(C_EFFECTS, name))

    def test_no_act_books_secret_money_unconditionally(self):
        price = "te_pa_spend_funds = { AMOUNT = te_pa_orgv_price_value USE = secret }"
        found = sum(text(rel).count(price) for rel in (ORGV_EFFECTS, B_EFFECTS, C_EFFECTS))
        self.assertEqual(found, len(self.ACTS))

    def test_a_failed_attempt_moves_its_money_to_the_open(self):
        reclass = "te_pa_spend_reclass = { AMOUNT = var:te_pa_spend_amt FROM = secret TO = other }"
        # the Union's attempt on an executive: before the wing is marked exposed, so the test still finds it Unlocated
        self.assertIn("te_pa_ledger_add = { VERB = 411 KNOWN = 1 } } if = { limit = { te_pa_org_unloc_arm = yes } "
                      f"{reclass} set_variable = {{ name = te_pa_org_arm_known", flat(ORGV_EFFECTS, "te_pa_orgv_assn_attempt"))
        self.assertEqual(flat(B_EFFECTS, "te_pa_orgv_assn_money_open"),
                         f"if = {{ limit = {{ te_pa_org_unloc_arm = yes }} {reclass} }}")
        self.assertEqual(flat(B_EFFECTS, "te_pa_orgv_assn_leader_roll").count(
            "te_pa_orgv_assn_money_open = yes te_pa_orgv_expose_arm = yes"), 2)

    def test_the_acts_line(self):
        self.assertEqual(flat(ORG_VALUES, "te_pa_org_out_acts_value"),
                         "value = 0 " + " ".join(f"if = {{ limit = {{ has_variable = te_pa_out_{u}_y }} "
                                                 f"add = var:te_pa_out_{u}_y }}" for u in ("rival", "labor", "other")))
        self.assertIn("set_variable = { name = te_pa_r_out_acts value = scope:te_pa_sync_firm.te_pa_org_out_acts_value }",
                      text(CORE_EFFECTS))
        self.assertIn("AND = { has_variable = te_pa_r_out_acts var:te_pa_r_out_acts > 0 }",
                      flat(WINDOW_VALUES, "te_pa_page_ma_funds_read"))
        gui = re.sub(r"\s+", " ", text(MOVEMENT_GUI))
        upkeep = gui.index("GetVariableValue('te_pa_r_out_upkeep')")
        # Campaigns, then Acts, under Upkeep (the owner, 2026-12-09, on a Campaigns line: "sure, let's add this too")
        self.assertRegex(gui[upkeep:upkeep + 1200],
                         r"tooltip = \"te_pa_aw_out_camp_tt\" .* text = \"te_pa_aw_l_camp\" .*"
                         r"GetVariableValue\('te_pa_r_out_camp'\).* tooltip = \"te_pa_ma_out_acts_tt\" .* "
                         r"text = \"te_pa_ma_l_acts\" .*GetVariableValue\('te_pa_r_out_acts'\)")
        movement = text(CORE_EFFECTS)[text(CORE_EFFECTS).index("# A movement actor's row (the chassis S2"):]
        self.assertIn("te_pa_copy_from = { FIRM = te_pa_sync_firm FROM = te_pa_out_camp_y TO = te_pa_r_out_camp }",
                      movement)
        self.assertIn("AND = { has_variable = te_pa_r_out_camp var:te_pa_r_out_camp > 0 }",
                      flat(WINDOW_VALUES, "te_pa_page_ma_funds_read"))
        strings = loc()
        self.assertEqual(strings["te_pa_ma_l_acts"], "Acts")
        self.assertIn("an act whose author is unknown is not shown", strings["te_pa_ma_out_acts_tt"])


class TextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loc = loc()

    def test_the_concept(self):
        self.assertIn("concept_te_pa_unlocated = {}", text("common/game_concepts/extra_concepts.txt"))
        self.assertEqual(self.loc["concept_te_pa_unlocated"], "Unlocated")
        desc = self.loc["concept_te_pa_unlocated_desc"]
        self.assertIn("[GetPlayer.MakeScope.ScriptValue('te_pa_org_known_months')|0]", desc)
        self.assertIn("While the organization is Underground or Armed", desc)

    def test_each_unknown_notice_names_its_sole_suspect(self):
        for key in UNKNOWN_NOTICES:
            with self.subTest(notice=key):
                desc = self.loc[f"notification_te_pa_org_{key}_unknown_desc"]
                self.assertRegex(desc, r"we do not know [^.]*\." + re.escape(SUSPECT_SPLICE))
        self.assertEqual(flat(CUSTOM_LOC, "te_pa_org_suspect_cn"),
                         "type = country random_valid = no text = { trigger = { var:te_pa_org_note_suspect ?= 1 } "
                         "localization_key = te_pa_org_suspect_note } text = { localization_key = te_pa_empty }")
        note = self.loc["te_pa_org_suspect_note"]
        self.assertTrue(note.startswith(" "), "spliced after a full stop")
        self.assertIn("[GetPlayer.GetCustom('te_pa_org_name_cn')]", note)
        self.assertIn("intelligence officers", note)

    def test_the_ledger_row(self):
        gui = re.sub(r"\s+", " ", text(MOVEMENT_GUI))
        self.assertIn("SelectLocalization( EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_l_known'), "
                      "'(CFixedPoint)0' ), SelectLocalization( ScriptContainer.HasVariable('te_pa_l_suspect'), "
                      "'te_pa_ma_ledger_row_suspect', 'te_pa_ma_ledger_row_unknown' )", gui)
        row = self.loc["te_pa_ma_ledger_row_suspect"]
        self.assertTrue(row.startswith(self.loc["te_pa_ma_ledger_row_unknown"]), row)
        self.assertIn("[ScriptContainer.GetCustom('te_pa_org_name_c')]", row)
        # The tab is public, so the line is neutral (#2500), and it can't split on Country.IsLocalPlayer: the row is
        # an item of the country's list, where a key SelectLocalization picks sees no Country (GUI guide gotcha #53).
        self.assertNotIn("Country", row)
        self.assertNotRegex(row, r"\b(?:[Oo]ur|[Ww]e)\b")

    def test_no_text_calls_the_network_or_wing_secret_spending_or_of_unknown_strength(self):
        for key in ("concept_te_pa_cells_desc", "te_pa_org_h_cell_tt", "te_pa_org_h_arm_tt",
                    "te_pa_pvg_dep_arm_tt", "te_pa_osa_expose_tt", "te_pa_osa_sweep_does_tt"):
            with self.subTest(key=key):
                value = self.loc[key]
                self.assertNotIn("secret spending", value)
                self.assertNotIn("strength unknown", value)
                self.assertNotIn("keeps secret", value)


if __name__ == "__main__":
    unittest.main()
