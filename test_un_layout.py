"""The UN's section order and collapse defaults (spec 2026-09-28-un-gui-pass-design.md §1)."""
import glob
import os
import re
import unittest

from gui_test_helpers import _block_at, _strip_comments, assert_wide_matches_narrow
from scripts.generators import gen_te_systems_window as gen

REPO = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(REPO, "gui", "journal_entry_widgets")
LAYOUT = os.path.join(W, "un_layout_widget.gui")
UN_GUI = [os.path.join(W, f) for f in ("un_chamber_widget.gui", "un_authority_widget.gui",
                                        "un_layout_widget.gui")]
UN_GUI.append(os.path.join(REPO, "gui", "diplomatic_overview.gui"))

STATUS = ["te_un_sec_assembly", "te_un_sec_why", "te_un_sec_missions", "te_un_sec_programmes",
          "te_un_sec_mandates", "te_un_sec_obligations", "te_un_sec_dev_fund", "te_un_sec_exposure"]
REFERENCE = ["te_un_sec_auth_history", "te_un_sec_archive"]
# The full-screen columns (spec 2026-11-02-te-window-wide-mode § 7). The
# Assembly is by far the largest section, so column 1 holds it under only the
# overview and the Status line (shown at a founding or a dissolution).
WIDE_COLUMNS = [["te_un_overview_panel", "te_un_sec_status", "te_un_sec_assembly"],
                ["te_un_sec_why", "te_un_sec_missions", "te_un_sec_programmes", "te_un_sec_mandates"],
                ["te_un_sec_obligations", "te_un_sec_dev_fund", "te_un_sec_exposure",
                 "te_un_sec_auth_history", "te_un_sec_archive"]]
OLD_FLAGS = ["un_chamber_delegations", "un_chamber_standing", "un_chamber_exposure",
             "un_chamber_missions", "un_chamber_obligations", "un_chamber_votes",
             "un_chamber_propose", "un_chamber_mandates", "un_chamber_history", "un_auth_hist_open"]
NOT_SECTIONS = {"un_chamber_veto_armed", "un_chamber_history_details", "un_leave_armed"}


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _type_body(text, name):
    m = re.search(rf"type {name} = \w+ \{{", text)
    assert m, f"no type {name}"
    depth = 0
    for j in range(m.end() - 1, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[m.end():j]


class OrderTest(unittest.TestCase):
    def test_status_and_reference_order(self):
        layout = _read(LAYOUT)
        for composer, expected in (("te_un_status_sections", STATUS),
                                   ("te_un_reference_sections", REFERENCE)):
            found = re.findall(r"^\t\t(te_un_sec_\w+) = \{", _type_body(layout, composer), re.M)
            self.assertEqual(found, expected, composer)

    def test_session_subsections_follow_the_session(self):
        body = _type_body(_read(LAYOUT), "te_un_sec_assembly")
        gate = "GetScriptedGui('un_session_open_sgui').IsShown"
        for sec, negated in (("te_un_sec_delegations", False), ("te_un_sec_ballot", False),
                             ("te_un_sec_propose", True)):
            m = re.search(rf"{sec} = \{{\s*visible = \"\[(.*?)\]\"", body, re.S)
            self.assertTrue(m, f"{sec} has no visible gate")
            self.assertIn(gate, m.group(1))
            self.assertEqual(m.group(1).startswith("Not("), negated, sec)


class FlagTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = "\n".join(_read(p) for p in UN_GUI)

    def test_section_flags_say_their_default(self):
        flags = {f for f in re.findall(r"GetVariableSystem\.Toggle\('(\w+)'\)", self.text)
                 if f.startswith(("un_", "te_un_"))} - NOT_SECTIONS
        self.assertTrue(flags)
        for f in flags:
            self.assertRegex(f, r"_(open|closed)$", f"section flag {f} does not say its default")
            negated = len(re.findall(rf"Not\(\s*GetVariableSystem\.Exists\('{f}'\)\s*\)", self.text))
            total = len(re.findall(rf"GetVariableSystem\.Exists\('{f}'\)", self.text))
            bare = total - negated
            if f.endswith("_closed"):   # shown unless closed: one bare (show-more), the rest negated
                self.assertEqual(bare, 1, f)
                self.assertGreaterEqual(negated, 2, f)
            else:                        # shown only when opened: one negated (show-more)
                self.assertEqual(negated, 1, f)
                self.assertGreaterEqual(bare, 2, f)

    def test_no_old_flag_survives(self):
        for f in OLD_FLAGS:
            self.assertNotRegex(self.text, rf"'{f}'", f)


class SessionStripTest(unittest.TestCase):
    def test_strip_is_gated_and_the_two_thirds_mark_only_on_supermajority(self):
        body = _type_body(_read(LAYOUT), "te_un_sec_assembly")
        self.assertIn("ScriptValue('un_disp_res_yes_frac')", body)
        self.assertIn("ScriptValue('un_disp_res_not_no_frac')", body)
        self.assertIn("ScriptValue('un_disp_res_months_frac')", body)
        mark = re.search(r"# two-thirds mark.*?visible = \"\[(.*?)\]\"", body, re.S)
        self.assertTrue(mark)
        self.assertIn("un_disp_res_supermajority", mark.group(1))

    def test_every_topic_has_an_icon(self):
        codes = {int(n) for n in re.findall(
            r"ScriptValue\('un_disp_res_topic_code'\), '\(CFixedPoint\)(\d+)'", _read(LAYOUT))}
        self.assertEqual(codes, set(range(35)))

AUTHORITY = os.path.join(W, "un_authority_widget.gui")
PILLARS = ("participation", "commitment", "credibility", "funding", "order", "delivery")


class PillarBarTest(unittest.TestCase):
    def test_each_pillar_is_a_bar_with_a_trend(self):
        body = _type_body(_read(AUTHORITY), "te_un_sec_why")
        for p in PILLARS:
            for v in ("pos", "neg", "trend"):
                self.assertIn(f"ScriptValue('un_disp_pillar_{p}_{v}')", body, f"{p} {v}")
            self.assertNotRegex(body, rf'blockoverride "pillar_value" \{{ text = "je_un_auth_tbl_{p}_value" \}}',
                                f"{p} still has its old table row")

class TabStatusTest(unittest.TestCase):
    def test_the_tab_keeps_the_entrys_status_text_open(self):
        """Open by default (owner, 2026-09-28): the flag is the CLOSED flag. In
        te_un_sec_status, the section the tab's body places after the
        overview, which the Diplomacy panel, the Timeline Extended window and
        its full-screen columns all mount."""
        status = _type_body(_read(LAYOUT), "te_un_sec_status")
        m = re.search(r"flowcontainer = \{\s*visible = \"\[Not\(GetVariableSystem\.Exists\('te_un_tab_status_closed'\)\)\]\"(.*?)\}", status, re.S)
        self.assertTrue(m, "no Status section gated on te_un_tab_status_closed")
        self.assertIn("te_je_status_desc", m.group(1))

    def test_the_tab_places_the_status_section_bare_after_the_overview(self):
        """The section's gate is its type's root visible, so the instance
        carries none (gotcha #17), and the layout draws nothing inline."""
        tab = _type_body(_read(LAYOUT), "te_un_tab_body")
        self.assertRegex(tab, r"te_un_overview_panel = \{\}\s*(?:#[^\n]*\n\s*)*te_un_sec_status = \{\}")
        self.assertNotIn("un_chamber_section_header", tab)
        self.assertNotIn("te_je_status_desc", tab)

CHAMBER = os.path.join(W, "un_chamber_widget.gui")
# Explanations that live in "How the UN works", and the live sections they left.
# The log's and the reasons' intros joined them in the 2026-10-27 audit (UN-24).
HOW_KEYS = ["je_un_chamber_missions_intro", "je_un_chamber_missions_help",
            "je_un_chamber_deleg_intro", "je_un_chamber_obligations_help", "je_un_chamber_exposure_help",
            "je_un_chamber_reasons_intro", "je_un_auth_log_intro"]
LIVE_SECTIONS = [(AUTHORITY, "te_un_sec_why"), (CHAMBER, "te_un_sec_missions"),
                 (CHAMBER, "te_un_sec_delegations"), (CHAMBER, "te_un_sec_obligations"),
                 (CHAMBER, "te_un_sec_exposure"), (AUTHORITY, "te_un_sec_auth_history")]


class HowItWorksTest(unittest.TestCase):
    def test_explanations_live_in_how_the_un_works(self):
        """On the Help page (te_united_nations_help_body), the UN's two help
        types with it, which the "?" at the top of the entry and in the tab's
        header opens; the link section is gone (test_te_help_pages.py)."""
        how = _type_body(_read(LAYOUT), "te_united_nations_help_body")
        for key in HOW_KEYS:
            self.assertIn(f'"{key}"', how, key)
        for sub in ("te_un_help_authority", "te_un_help_standing"):
            self.assertIn(f"{sub} = {{", how, sub)
        self.assertNotIn("te_un_sec_how", "\n".join(_read(p) for p in UN_GUI))
        self.assertNotIn("un_how_open", _read(LAYOUT))

    def test_live_sections_carry_no_explanations(self):
        for path, sec in LIVE_SECTIONS:
            body = _type_body(_read(path), sec)
            for key in HOW_KEYS:
                self.assertNotIn(f'"{key}"', body, f"{sec} still explains ({key})")

    def test_recent_entries_and_ended_missions_start_collapsed(self):
        why = _type_body(_read(AUTHORITY), "te_un_sec_why")
        self.assertIn("GetVariableSystem.Toggle('un_auth_log_open')", why)
        missions = _type_body(_read(CHAMBER), "te_un_sec_missions")
        self.assertIn("GetVariableSystem.Toggle('un_chamber_missions_ended_open')", missions)

    def test_the_probe_is_gone(self):
        self.assertNotIn("GetGlobalList", _read(os.path.join(REPO, "gui", "diplomatic_overview.gui")))


class PowersTest(unittest.TestCase):
    def test_champions_underminers_outsiders_are_groups(self):
        why = _type_body(_read(AUTHORITY), "te_un_sec_why")
        for group in ("champions", "underminers", "outsiders"):
            self.assertIn(f"GetScriptedGui('un_authority_{group}_sgui').IsShown", why, group)
            self.assertIn(f"GetScriptedGui('un_authority_{group}_sgui').ExecuteTooltip", why, group)


class ProposeRowTest(unittest.TestCase):
    def test_the_propose_button_sits_beside_its_topic(self):
        self.assertRegex(_read(CHAMBER), r"type un_chamber_propose_row = flowcontainer \{\s*direction = horizontal")

PROGRAMME_TALLIES = ("un_peacekeeping_count", "un_development_count", "un_human_rights_champion_count",
                     "un_human_rights_signatories", "un_arms_control_count",
                     "un_nonproliferation_signatories", "un_climate_signatories",
                     "un_heritage_participants", "un_sanctions_target_count")


class ProgrammesTest(unittest.TestCase):
    def test_programmes_are_an_open_table_with_our_controls(self):
        """Open by default since the owner's decision of 2026-10-27, which
        gave the table an Ours column with the programme controls (UN-9)."""
        body = _type_body(_read(CHAMBER), "te_un_sec_programmes")
        self.assertIn("GetVariableSystem.Toggle('un_chamber_programmes_closed')", body)
        for sv in PROGRAMME_TALLIES:
            self.assertIn(f"ScriptValue('{sv}')", body, sv)
        for sgui in ("un_act_peacekeeping_mission_sgui", "un_act_end_peacekeeping_sgui",
                     "un_act_human_rights_resolution_sgui", "un_act_withdraw_human_rights_sgui",
                     "un_act_arms_control_sgui", "un_act_withdraw_arms_control_sgui",
                     "un_act_lift_sanctions_sgui"):
            self.assertIn(f"GetScriptedGui('{sgui}')", body, sgui)

CONCEPTS = os.path.join(REPO, "common", "game_concepts", "extra_concepts.txt")
LOC_DIR = os.path.join(REPO, "localization", "english")
DISPLAY_EFFECTS = os.path.join(REPO, "common", "scripted_effects", "un_authority_display_effects.txt")


def _loc(key):
    for path in glob.glob(os.path.join(LOC_DIR, "**", "*.yml"), recursive=True):
        m = re.search(rf'^ {key}:\d* "(.*)"\s*$', _read(path), re.M)
        if m:
            return m.group(1)
    raise AssertionError(f"no loc {key}")


class AuthorityTextTest(unittest.TestCase):
    """Why authority is moving, shortened (owner, 2026-09-28)."""

    def test_commitment_is_one_word(self):
        self.assertEqual(_loc("je_un_auth_tbl_commitment_label"), "Commitment")

    def test_weight_is_a_concept_with_a_breakdown(self):
        why = _type_body(_read(AUTHORITY), "te_un_sec_why")
        self.assertNotIn('"je_un_auth_tbl_weight"', why)
        self.assertIn('"je_un_auth_weight_label"', why)
        self.assertIn('tooltip = "je_un_auth_weight_tt"', why)
        self.assertIn("concept_un_weight", _loc("je_un_auth_weight_label"))

    def test_power_headings_are_centred(self):
        why = _type_body(_read(AUTHORITY), "te_un_sec_why")
        for head in ("je_un_auth_powers_champions", "je_un_auth_powers_underminers",
                     "je_un_auth_powers_outsiders"):
            m = re.search(rf'align = hcenter\|nobaseline\s*text = "{head}"', why)
            self.assertTrue(m, head)

    def test_tier_and_cap_are_concepts(self):
        concepts = _read(CONCEPTS)
        for c in ("concept_un_tier_moribund", "concept_un_tier_contested", "concept_un_tier_established",
                  "concept_un_tier_strong", "concept_un_tier_supranational", "concept_un_authority_cap",
                  "concept_un_weight"):
            self.assertRegex(concepts, rf"(?m)^{c} = \{{\}}", c)
        for tier in ("moribund", "contested", "established", "strong", "supranational"):
            self.assertIn(f"concept_un_tier_{tier}", _loc(f"je_un_auth_tier_{tier}"))
        for level in ("0", "1"):
            self.assertIn("concept_un_authority_cap", _loc(f"je_un_auth_charter_{level}"))

    def test_no_cap_line_once_both_reforms_pass(self):
        effects = _read(DISPLAY_EFFECTS)
        start = effects.index("un_authority_ladder_block = {")
        self.assertNotIn("je_un_auth_charter_2", effects[start:effects.index("\n}\n", start)])


CHAMBER_EFFECTS = os.path.join(REPO, "common", "scripted_effects", "un_chamber_display_effects.txt")
CHAMBER_SGUIS = os.path.join(REPO, "common", "scripted_guis", "un_chamber_sguis.txt")
NAMED_TARGETS = ("condemn", "sanctions", "expulsion", "mandate", "refugee")
UNNAMED_CASES = ("peacekeepers", "aid", "decolonization")
CONVENTIONS = ("human_rights", "icc", "npt", "climate", "pandemic", "refugee", "heritage",
               "decolonization", "space", "law_of_sea", "physical_protection", "narcotics",
               "antarctic", "asat")


def _block(text, name):
    start = text.index(f"\n{name} = {{") + 1
    return text[start:text.index("\n}\n", start) + 2]


def _loc_or_none(key):
    try:
        return _loc(key)
    except AssertionError:
        return None


def _expanded(value, depth=4):
    """`value` with each `$key$` that names a loc key replaced by that key's
    text, as the engine substitutes it (a convention's hover reads its terms
    through `$je_un_terms_<topic>$`)."""
    for _ in range(depth):
        value = re.sub(r"\$(\w+)\$", lambda m: _loc_or_none(m.group(1)) or m.group(0), value)
    return value


def _tooltip_key(value):
    """The key a hoverable word opens: the plain form, or the tagged form a
    tooltip that reads data takes (gui_modding_guide.md gotcha #32)."""
    m = re.search(r"#tooltippable;tooltip:(?:\[GetPlayer\.GetTooltipTag\],)?(\w+) ", value)
    return m and m.group(1)


class ProposeTextTest(unittest.TestCase):
    """Table a Resolution, shortened (owner, 2026-09-28): the type, the passage
    rule and the target on a line each; the explanations on hover."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _read(CHAMBER_EFFECTS)
        cls.rows = "\n".join(_block(cls.effects, n) for n in
                               re.findall(r"(?m)^(un_chamber_propose_\w+) = \{", cls.effects))

    def assertScopeFreeTooltip(self, value, where):
        key = _tooltip_key(value)
        self.assertTrue(key, f"{where} is not hoverable: {value}")
        body = _loc(key)
        for token in ("THIS.", "SCOPE.", "ROOT", "#Y"):
            self.assertNotIn(token, body, f"{key}: a static tooltip has no scope")
        return body

    def test_passage_rules_are_concepts(self):
        concepts = _read(CONCEPTS)
        for c in ("concept_un_passage_majority", "concept_un_passage_two_thirds"):
            self.assertRegex(concepts, rf"(?m)^{c} = \{{\}}", c)
            self.assertTrue(_loc(c) and _loc(f"{c}_desc"), c)
        self.assertEqual(_loc("je_un_chamber_rule_majority"),
                         "#bold Passage Rule:#! [concept_un_passage_majority]")
        two_thirds = _loc("je_un_chamber_rule_supermajority")
        self.assertTrue(two_thirds.startswith("#bold Passage Rule:#! [concept_un_passage_two_thirds]"))
        self.assertIn("ScriptValue('un_vote_eligible_member_count')", two_thirds)

    def test_type_lines_are_brief(self):
        self.assertEqual(_loc("je_un_chamber_binding_not_vetoed"),
                         "[concept_un_resolution_binding] — [Concept('concept_un_veto','Vetoable')]")
        self.assertEqual(_loc("je_un_chamber_recommendatory"), "[concept_un_resolution_recommendatory]")
        self.assertNotIn("je_un_chamber_binding_flat_block", self.effects)
        self.assertIsNone(_loc_or_none("je_un_chamber_binding_flat_block"))

    def test_a_named_target_reads_target_x_or_none(self):
        for t in NAMED_TARGETS:
            with self.subTest(topic=t):
                self.assertTrue(_loc(f"je_un_chamber_propose_target_{t}").startswith("#bold Target:#! "))
                none = _loc(f"je_un_chamber_propose_no_case_{t}")
                self.assertTrue(none.startswith("#bold Target:#! #tooltippable;tooltip:"), none)
                self.assertTrue(none.endswith(" None#!"), none)
                self.assertScopeFreeTooltip(none, t)

    def test_a_topic_without_a_target_says_no_case(self):
        for t in UNNAMED_CASES:
            with self.subTest(topic=t):
                line = _loc(f"je_un_chamber_propose_no_case_{t}")
                self.assertIn("No Case", line)
                self.assertScopeFreeTooltip(line, t)
        self.assertIn("Both reforms", _loc("je_un_chamber_propose_no_case_reform"))

    def test_the_button_carries_the_gate_the_row_does_not(self):
        for key in ("je_un_chamber_propose_ready", "je_un_chamber_propose_blocked_gates",
                    "je_un_chamber_propose_reform_clock"):
            self.assertNotIn(key, self.effects, key)
            self.assertIsNone(_loc_or_none(key), key)
        self.assertNotIn("POSSIBLE", self.rows)
        self.assertIn("je_un_auth_reform_clock", _block(_read(CHAMBER_SGUIS), "un_chamber_propose_row_sgui"))

    def test_a_held_floor_is_said_once_above_the_rows(self):
        self.assertNotIn("je_un_chamber_propose_blocked_", self.rows)
        intro = _block(_read(CHAMBER_SGUIS), "un_chamber_propose_intro_sgui")
        for key in ("je_un_chamber_propose_blocked_reserved", "je_un_chamber_propose_blocked_in_session"):
            self.assertIn(key, intro)

    def test_in_force_and_cooldown_are_one_hoverable_word(self):
        for key, word in (("je_un_chamber_topic_in_force", "In Force"),
                          ("je_un_chamber_propose_topic_cooldown", "On Cooldown")):
            with self.subTest(key=key):
                line = _loc(key)
                self.assertIn(word, line)
                self.assertScopeFreeTooltip(line, key)

    def test_conventions_and_reforms_explain_on_hover(self):
        self.assertNotIn("je_un_chamber_raised_", self.rows)
        for t in CONVENTIONS:
            with self.subTest(topic=t):
                body = self.assertScopeFreeTooltip(_loc(f"je_un_chamber_propose_topic_{t}"), t)
                raised = re.findall(r"\$(je_un_chamber_raised_\w+)\$", body)
                self.assertEqual(len(raised), 1, body)
                self.assertFalse(_loc(raised[0]).startswith(" "), raised[0])
        for stage in ("1", "2"):
            self.assertScopeFreeTooltip(_loc(f"je_un_chamber_propose_topic_reform_{stage}"), stage)

    def test_no_row_line_is_indented(self):
        keys = set(re.findall(r"custom_tooltip_no_bullet = (je_\w+)", self.rows))
        keys |= set(re.findall(r"= (je_un_chamber_\w+)", self.rows))
        self.assertTrue(keys)
        for key in sorted(keys):
            with self.subTest(key=key):
                self.assertFalse(_loc(key).startswith(" "), key)


# convention -> (member modifier, where a save from before 1.15 holds its copy);
# test_un_convention_registry's table. The entry declares each one from its
# mirror (#1404), and the chamber's line takes its stem.
MEMBER_MODIFIERS = {
    "human_rights": ("un_human_rights_declaration_modifier", "je"),
    "icc": ("un_icc_member_modifier", "country"),
    "npt": ("un_nonproliferation_modifier", "je"),
    "climate": ("un_climate_binding_modifier", "je"),
    "pandemic": ("un_pandemic_cooperation_modifier", "je"),
    "refugee": ("un_refugee_program_modifier", "je"),
    "heritage": ("un_heritage_program_modifier", "je"),
    "space": ("un_space_partnership_modifier", "je"),
    "law_of_sea": ("un_law_of_sea_modifier", "country"),
    "physical_protection": ("un_physical_protection_modifier", "country"),
    "narcotics": ("un_narcotics_control_modifier", "country"),
    "antarctic": ("un_antarctic_treaty_modifier", "country"),
    "asat": ("un_asat_moratorium_modifier", "country"),
}


def _stem(mod):
    return mod[len("un_"):-len("_modifier")]


def _term(mod):
    """A regime term's name in un_chamber_regime_line: un_regime_<term>_modifier."""
    return mod[len("un_regime_"):-len("_modifier")]


TERMS = {   # convention -> its regime terms, in display order
    "human_rights": ("un_regime_rights_violator_modifier",),
    "npt": ("un_regime_npt_inspection_modifier", "un_regime_npt_guarantee_modifier"),
    "climate": ("un_regime_climate_emitter_modifier", "un_regime_climate_adaptation_modifier"),
    "refugee": ("un_regime_refugee_host_modifier", "un_regime_refugee_source_modifier"),
    "heritage": ("un_regime_heritage_site_modifier",),
    "space": ("un_regime_space_leader_modifier", "un_regime_space_laggard_modifier",
              "un_regime_space_weapon_modifier"),
    "law_of_sea": ("un_regime_naval_curb_modifier",),
    "antarctic": ("un_regime_antarctic_station_modifier",),
}
OTHER_TERMS = ("un_regime_colonial_pressure_modifier", "un_regime_shared_intelligence_modifier")


def _modifier_name(mod):
    return _loc_or_none(mod)


class MissionButtonsTest(unittest.TestCase):
    def test_send_and_bring_home_are_centred(self):
        row = _type_body(_read(CHAMBER), "un_chamber_mission_row")
        buttons = re.findall(r"button = \{\s*using = default_button_action\s*size = \{ 236 30 \}\s*(parentanchor = \w+)?", row)
        self.assertEqual(buttons, ["parentanchor = hcenter"] * 2)


class ObligationsTest(unittest.TestCase):
    """Our Obligations, shortened (owner, 2026-09-28): our dues beside the whole
    budget, then one line per convention with its modifiers on hover."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _type_body(_read(CHAMBER), "te_un_sec_obligations")
        cls.regimes = _block(_read(CHAMBER_EFFECTS), "un_chamber_regime_lines")

    def assertModifierHover(self, line_key, modifier):
        line = _loc(line_key)
        m = re.search(r"#tooltippable;tooltip:\[GetPlayer\.GetTooltipTag\],(\w+) ", line)
        self.assertTrue(m, f"{line_key} does not hover its modifier: {line}")
        self.assertIn(f"GetStaticModifier('{modifier}').GetDesc", _expanded(_loc(m.group(1))))
        self.assertTrue(_modifier_name(modifier), f"{modifier} has no name")

    def test_our_dues_sit_beside_the_budget(self):
        # The budget is a table since the 2026-10-27 audit (UN-13); its first
        # row is all the members' dues.
        dues = self.gui.index("un_chamber_dues_sgui")
        budget = self.gui.index("je_un_budget_dues_label")
        conventions = self.gui.index("je_un_chamber_sub_regimes")
        self.assertLess(dues, budget)
        self.assertLess(budget, conventions)
        self.assertNotIn("je_un_chamber_sub_budget", self.gui)
        self.assertIsNone(_loc_or_none("je_un_chamber_sub_budget"))

    def test_every_convention_we_carry_has_a_line_with_its_modifier(self):
        for key, (mod, _scope) in MEMBER_MODIFIERS.items():
            with self.subTest(convention=key):
                m = re.search(rf"un_chamber_convention_line = \{{ CONVENTION = {_stem(mod)} LINE = (\w+) \}}",
                              self.regimes)
                self.assertTrue(m, key)
                self.assertModifierHover(m.group(1), mod)

    def test_every_term_sits_under_its_convention_with_its_modifier(self):
        for key, terms in TERMS.items():
            head = self.regimes.index(f"CONVENTION = {_stem(MEMBER_MODIFIERS[key][0])} ")
            later = [self.regimes.index(f"CONVENTION = {_stem(m[0])} ") for k, m in MEMBER_MODIFIERS.items()]
            nxt = min([i for i in later if i > head] + [len(self.regimes)])
            for mod in terms:
                with self.subTest(term=mod):
                    m = re.search(rf"un_chamber_regime_line = \{{ TERM = {_term(mod)} LINE = (\w+) \}}", self.regimes)
                    self.assertTrue(m, mod)
                    self.assertTrue(head < m.start() < nxt, f"{mod} is not under {key}")
                    self.assertModifierHover(m.group(1), mod)
        # Decolonization's term stands alone among the conventions; intelligence
        # sharing is the reach group's (un_chamber_reach_sgui).
        reach = _block(_read(CHAMBER_SGUIS), "un_chamber_reach_sgui")
        for mod, block in zip(OTHER_TERMS, (self.regimes, reach)):
            with self.subTest(term=mod):
                m = re.search(rf"un_chamber_regime_line = \{{ TERM = {_term(mod)} LINE = (\w+) \}}", block)
                self.assertTrue(m, mod)
                self.assertModifierHover(m.group(1), mod)
        self.assertModifierHover("je_un_chamber_regime_colony", "un_regime_colony_liberty_modifier")

    def test_less_explaining(self):
        for key in ("je_un_chamber_regimes_header", "je_un_chamber_regimes_none"):
            self.assertNotIn(key, self.regimes)
            self.assertIsNone(_loc_or_none(key), key)
        scale = _loc("je_un_chamber_regimes_scale")
        self.assertIn("un_enforcement_now", scale)
        self.assertNotIn("re-assessed", scale)
        self.assertIn("re-assessed", _loc("je_un_chamber_obligations_help"))
        self.assertNotIn("Until we pay", _loc("je_un_chamber_dues_article_19"))


ECONOMY_EFFECTS = os.path.join(REPO, "common", "scripted_effects", "un_economy_effects.txt")


def _row_values(gui):
    """Every script value a row of `gui` reads, directly or through its loc."""
    found = set(re.findall(r"ScriptValue\('(\w+)'\)", gui))
    for key in re.findall(r'"(je_un_\w+)"|\'(je_un_\w+)\'', gui):
        value = _loc_or_none(key[0] or key[1])
        if value:
            found |= set(re.findall(r"ScriptValue\('(\w+)'\)", value))
    return found


class RowsNotParagraphsTest(unittest.TestCase):
    """Our Obligations' dues and grain pledge, and the World Development Fund's
    own position, are rows of their tables, not sentences (gui_style_guide.md
    rules 3 and 5; GUI polish of 2026-11-24). Every figure the sentences gave
    is a row's, and every sentence is a hover, so nothing is lost (rule 2)."""

    @classmethod
    def setUpClass(cls):
        chamber = _read(CHAMBER)
        cls.obligations = _type_body(chamber, "te_un_sec_obligations")
        cls.fund = _type_body(chamber, "te_un_sec_dev_fund")

    def test_our_dues_are_rows_with_their_sentence_on_hover(self):
        gui = self.obligations
        dues = gui[:gui.index("GetScriptedGui('un_act_withhold_dues_sgui')")]
        self.assertNotIn("text = \"[GetScriptedGui('un_chamber_dues_sgui').ExecuteTooltip", gui)
        self.assertIn("tooltip = \"[GetScriptedGui('un_chamber_dues_sgui').ExecuteTooltip", dues)
        for sv in ("un_disp_dues_code", "un_disp_dues_rate_pct", "un_dues_weekly_value",
                   "un_disp_arrears_months", "un_disp_arrears_owed", "un_disp_article_19_months_left",
                   "un_carried_seat_count"):
            self.assertIn(sv, _row_values(dues), sv)
        for code in "12345":
            self.assertIn(f"'je_un_ov_dues_{code}'", dues, code)
        # One subject, or several: the count's own word.
        self.assertIn("'je_un_dues_carried_one', 'je_un_dues_carried_many'", dues)
        self.assertNotIn("subjects", _loc("je_un_dues_carried_one"))
        lines = _block(_read(CHAMBER_SGUIS), "un_chamber_dues_sgui")
        self.assertIn("je_un_chamber_dues_carried_one", lines)
        self.assertIn("subject with", _loc("je_un_chamber_dues_carried_one"))
        # Withhold / Pay sit under the rows they act on, over the budget.
        self.assertLess(gui.index("GetScriptedGui('un_act_withhold_dues_sgui')"), gui.index("je_un_budget_dues_label"))

    def test_the_grain_pledge_is_a_subheaded_group_of_rows(self):
        gui = self.obligations
        head = gui.index('text = "je_un_chamber_sub_food_reserve"')
        buttons = gui.index("GetScriptedGui('un_act_food_reserve_pledge_sgui')")
        group = gui[head:buttons]
        self.assertIn("concept_un_food_reserve", _loc("je_un_chamber_sub_food_reserve"))
        self.assertNotIn("text = \"[GetScriptedGui('un_chamber_food_reserve_sgui').ExecuteTooltip", gui)
        self.assertIn("tooltip = \"[GetScriptedGui('un_chamber_food_reserve_sgui').ExecuteTooltip", group)
        for sv in ("un_disp_food_pledge_pct", "un_disp_food_our_grain", "un_disp_food_our_offer",
                   "un_disp_food_drawn_total"):
            self.assertIn(sv, _row_values(group), sv)
        self.assertIn("GetScriptedGui('un_act_food_reserve_withdraw_sgui')", gui[buttons:])
        # The ceasefire order stays in the dues' group, not under the Reserve.
        self.assertLess(gui.index("un_chamber_orders_sgui"), head)

    def test_the_funds_position_is_rows_with_the_buttons_under_them(self):
        gui = self.fund
        self.assertNotIn("un_chamber_dev_fund_position_sgui", gui)
        self.assertNotIn("un_chamber_dev_fund_position_sgui", _read(CHAMBER_SGUIS))
        controls = gui.index("GetScriptedGui('un_act_fund_development_sgui')")
        position, table = gui[:controls], gui[controls:]
        for sv in ("un_disp_dev_fund_our_grant", "un_dev_fund_size_value", "un_disp_dev_fund_our_contribution",
                   "un_disp_dev_fund_patron_pct"):
            self.assertIn(sv, _row_values(position), sv)
        for sgui in ("un_chamber_dev_fund_receipt_sgui", "un_chamber_dev_fund_contribution_sgui"):
            self.assertIn(f"tooltip = \"[GetScriptedGui('{sgui}').ExecuteTooltip", position, sgui)
        for sgui in ("un_act_reduce_development_sgui", "un_act_raise_development_sgui", "un_act_defund_development_sgui"):
            self.assertIn(f"GetScriptedGui('{sgui}')", table[:table.index("je_un_dev_fund_line_label")], sgui)
        # Our GDP per head sits over the cutoff it is held against.
        self.assertIn("un_disp_dev_fund_our_gdp_ph", _row_values(table[:table.index("je_un_dev_fund_line_label")]))
        receipt = _block(_read(CHAMBER_SGUIS), "un_chamber_dev_fund_receipt_sgui")
        for reason in ("moribund", "pool", "treasury", "no_contributors", "next_month", "withholding",
                       "above_line", "none"):
            self.assertIn(f"je_un_chamber_dev_fund_{reason}\n", receipt, reason)
        contribution = _block(_read(CHAMBER_SGUIS), "un_chamber_dev_fund_contribution_sgui")
        for line in ("contributor_not_counted", "could_contribute", "no_contribution"):
            self.assertIn(f"je_un_chamber_dev_fund_{line}", contribution)

    def test_the_recipients_start_with_the_ten_largest(self):
        gui = self.fund
        recipients = gui[gui.index("je_un_dev_fund_sub_recipients"):]
        self.assertIn("GetScriptedGui('un_chamber_dev_fund_top_sgui').ExecuteTooltip", recipients)
        self.assertIn("GetScriptedGui('un_chamber_dev_fund_sgui').ExecuteTooltip", recipients)
        self.assertIn("GetVariableSystem.Toggle('un_chamber_dev_fund_all_open')", recipients)
        sguis = _read(CHAMBER_SGUIS)
        self.assertIn("un_dev_fund_recipient_lines = { MAX = 9 }", sguis)
        self.assertIn("un_dev_fund_recipient_lines = { MAX = 999 }", sguis)
        self.assertIn("max = $MAX$", _block(_read(ECONOMY_EFFECTS), "un_dev_fund_recipient_lines"))

    def test_a_term_that_states_a_figure_reads_label_value(self):
        royalty = _loc("je_un_chamber_seabed_royalty")
        self.assertIn("te_seabed_royalty_cached').GetValue|D]", royalty)
        for key in ("je_un_chamber_seabed_royalty", "je_un_chamber_seabed_cooling",
                    "je_un_chamber_regime_nuclear_ban_ceiling"):
            with self.subTest(key=key):
                value = _loc(key)
                self.assertTrue(_tooltip_key(value), key)
                self.assertTrue(_loc_or_none(_tooltip_key(value)), key)
                self.assertFalse(value.rstrip().endswith("."), key)
        regimes = _block(_read(CHAMBER_EFFECTS), "un_chamber_regime_lines")
        self.assertIn("custom_tooltip_no_bullet = je_un_chamber_regime_nuclear_ban_ceiling\n"
                      "\t\t\tcustom_tooltip_no_bullet = je_un_chamber_regime_nuclear_ban_step", regimes)


RECORD_TERMS = ("un_case_infamy_term", "un_disp_dos_aggression", "un_disp_dos_defiance",
                "un_disp_dos_violation", "un_disp_dos_covert", "un_disp_dos_nuclear",
                "un_disp_dos_asat")


class RecordTest(unittest.TestCase):
    """Our Record: one name, and its terms a table (owner, 2026-09-28)."""

    @classmethod
    def setUpClass(cls):
        cls.gui = _type_body(_read(CHAMBER), "te_un_sec_exposure")

    def test_one_name(self):
        self.assertEqual(_loc("je_un_chamber_exposure_header"), "Our Record")
        self.assertNotIn("je_un_chamber_sub_record", self.gui)
        self.assertIsNone(_loc_or_none("je_un_chamber_sub_record"))

    def test_the_terms_are_a_table(self):
        rows = self.gui.count("un_chamber_value_row = {")
        self.assertGreaterEqual(rows, 1 + len(RECORD_TERMS) + 1 + 3)
        for sv in ("un_case_strength",) + RECORD_TERMS:
            self.assertIn(f"ScriptValue('{sv}')", self.gui, sv)
        self.assertRegex(self.gui, r"visible = \"\[GreaterThan_CFixedPoint\( JournalEntry\.GetCountry\.MakeScope\.ScriptValue\('un_case_standing_term'\)")
        for topic in ("condemn", "sanctions", "mandate"):
            self.assertIn(f"GreaterThanOrEqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('un_case_strength'), "
                          f"JournalEntry.GetCountry.MakeScope.ScriptValue('un_case_threshold_{topic}') )", self.gui, topic)

    def test_no_text_builder_left(self):
        self.assertNotIn("un_chamber_exposure_sgui", self.gui)
        self.assertNotIn("un_chamber_exposure_sgui", _read(CHAMBER_SGUIS))
        self.assertNotIn("un_chamber_exposure_block", _read(CHAMBER_EFFECTS))


class HowStyleTest(unittest.TestCase):
    """How the UN Works in one style: the smaller #lore notes under ruled
    subheadings (owner, 2026-09-28)."""

    def test_every_text_is_a_note(self):
        how = _type_body(_read(LAYOUT), "te_united_nations_help_body")
        helps = _type_body(_read(AUTHORITY), "te_un_help_authority") + _type_body(_read(CHAMBER), "te_un_help_standing")
        for body in (how, helps):
            self.assertNotIn("ExecuteTooltip", body)
            self.assertNotRegex(body, r"\b(un_chamber_text|un_auth_text) = \{")
        for n in range(1, 9):
            self.assertIn(f'"je_un_auth_help_{n}"', helps)
        for part in ("intro", "sources", "losses", "limits"):
            self.assertIn(f'"je_un_standing_help_{part}"', helps)

    def test_the_text_builders_are_gone(self):
        for path, name in ((os.path.join(REPO, "common", "scripted_guis", "un_authority_sguis.txt"), "un_authority_help_sgui"),
                           (CHAMBER_SGUIS, "un_chamber_standing_help_sgui"),
                           (DISPLAY_EFFECTS, "un_authority_help_block"),
                           (CHAMBER_EFFECTS, "un_standing_help_block")):
            self.assertNotIn(f"\n{name} = {{", _read(path), name)

    def test_one_authority_explanation(self):
        self.assertIsNone(_loc_or_none("je_un_auth_tbl_explain"))
        self.assertIn("48th", _loc("je_un_auth_help_1"))
        self.assertIn("Hover a pillar", _loc("je_un_auth_help_3"))


TAB_WIDGETS = os.path.join(REPO, "gui", "te_system_tab_widgets.gui")


def _outside_brackets(value):
    out, depth = [], 0
    for ch in value:
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth = max(0, depth - 1)
        elif depth == 0:
            out.append(ch)
    return "".join(out).strip()


class DebugLogHygieneTest(unittest.TestCase):
    """What the owner's debug.log flagged from these panels (2026-09-29)."""

    def test_no_text_mixes_words_and_data(self):
        # `text = "[X] / 100"` logs "Unlocalized text ... use the raw_text
        # property instead": a text is either a loc key or one data binding.
        files = UN_GUI + [os.path.join(W, "un_overview_widget.gui"), TAB_WIDGETS]
        for path in files:
            for n, line in enumerate(_read(path).splitlines(), 1):
                for m in re.finditer(r'(?<![\w])text\s*=\s*"([^"]*)"', line):
                    if "[" in m.group(1):
                        with self.subTest(file=os.path.basename(path), line=n):
                            self.assertEqual(_outside_brackets(m.group(1)), "", m.group(1))

    def test_the_sixth_tab_has_vanillas_placeholder_key(self):
        # Vanilla's tab_buttons defaults each slot's tooltip to TAB_1..TAB_5,
        # which its loc defines; the sixth slot's default needs its own.
        self.assertIn('tooltip = "TAB_6"', _read(TAB_WIDGETS))
        self.assertEqual(_loc("TAB_6"), "#header Tab 6#!")


UNLOCK_TRIGGERS = {   # the tab gates' is_valid (te_system_tab_sguis.txt), and the file each lives in
    "te_banking_cycle_unlocked": "banking_policy_triggers.txt",
    "ch_entry_unlocked": "cultural_hegemony_triggers.txt",
    "un_entry_unlocked": "un_membership_triggers.txt",
    "nuclear_program_entry_unlocked": "nuke_triggers.txt",
    "covert_warfare_entry_unlocked": "covert_warfare_triggers.txt",
    "gw_entry_unlocked": "global_warming_triggers.txt",
    "st_res_entry_unlocked": "st_res_triggers.txt",
    "sr_entry_unlocked": "space_race_triggers.txt",
    "ce_entry_unlocked": "colonial_empire_triggers.txt",
    "gm_entry_unlocked": "monument_triggers.txt",
    "te_tax_entry_unlocked": "te_tax_triggers.txt",
}


class TabUnlockTooltipTest(unittest.TestCase):
    """A greyed tab's tooltip lists its unlock conditions. An OR printed
    bare there shows as an empty "All of these:" (owner, 2026-09-29, the UN
    tab), so any OR sits inside a custom_tooltip that says it in one line."""

    def _body(self, name):
        text = _read(os.path.join(REPO, "common", "scripted_triggers", UNLOCK_TRIGGERS[name]))
        return _block(text, name)

    def test_a_greyed_tab_says_when_its_conditions_are_met(self):
        # IsValidTooltip renders nothing when is_valid passes, so a greyed tab
        # whose unlock conditions are all met (an entry that has run its
        # course) read "It opens once:" over nothing (play-test 2026-09-30).
        # Every tab tooltip built on IsValidTooltip first asks IsValid and
        # then says te_system_tab_met_tt.
        pat = re.compile(r"GetScriptedGui\('([a-z_]+_tab_unlock_sgui)'\)\.IsValidTooltip\(")
        found = 0
        # the hosts, and the Banking tab's body, which holds the readout note
        for name in ("budget_panel.gui", "culture_panel.gui", "diplomatic_overview.gui", "panel_military.gui",
                     "pops_overview.gui", os.path.join("journal_entry_widgets", "banking_layout_widget.gui")):
            text = _read(os.path.join(REPO, "gui", name))
            for line in text.splitlines():
                for sgui in pat.findall(line):
                    found += 1
                    with self.subTest(gui=name, sgui=sgui):
                        self.assertIn("GetScriptedGui('%s').IsValid(" % sgui, line)
                        # the Air War tab stands on no entry, so its line says when it opens
                        met = "'te_aw_tab_met_tt'" if "air_war" in sgui else "'te_system_tab_met_tt'"
                        self.assertIn(met, line)
                        self.assertLess(line.index(met), line.index(".IsValidTooltip("))
        # Tax Code, Hegemony, UN, Nuclear, Covert, Air War, Demographics, and the
        # Banking tab's monetary readout note (#805). The Banking tab itself
        # opens with its entry, which every country holds, so its tooltip
        # lists no conditions (the banking always-on spec, 2026-10-17).
        self.assertEqual(found, 8)

    def test_no_bare_or(self):
        for name in UNLOCK_TRIGGERS:
            with self.subTest(trigger=name):
                body = self._body(name)
                stack = []   # the kind of each open block
                for m in re.finditer(r"custom_tooltip = \{|\bOR = \{|\{|\}", body):
                    tok = m.group(0)
                    if tok == "}":
                        stack.pop()
                        continue
                    kind = "tooltip" if tok.startswith("custom_tooltip") else "or" if tok.startswith("OR") else "block"
                    if kind == "or":
                        self.assertIn("tooltip", stack, f"{name}: an OR outside a custom_tooltip")
                    stack.append(kind)

    def test_the_un_line_names_both_ways_in(self):
        body = self._body("un_entry_unlocked")
        m = re.search(r"custom_tooltip = \{\s*text = (\w+)", body)
        self.assertTrue(m, body)
        line = _loc(m.group(1))
        self.assertIn("$intergovernmental_organizations$", line)
        self.assertIn("$je_united_nations$", line)


CONV_KEYS = ("human_rights", "icc", "npt", "climate", "pandemic", "refugee", "heritage", "decolonization",
             "space", "law_of_sea", "physical_protection", "narcotics", "antarctic", "asat")
REGIME_TRIGGERS = os.path.join(REPO, "common", "scripted_triggers", "un_regime_triggers.txt")


class ReviewRound2Test(unittest.TestCase):
    """The fresh review of the owner's second round (2026-09-29)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = _read(CHAMBER_EFFECTS)
        cls.regimes = _block(cls.effects, "un_chamber_regime_lines")

    def test_a_hover_says_the_multiplier_its_modifier_is_applied_with(self):
        intel = _loc("je_un_chamber_regime_shared_intelligence_tt")
        self.assertNotIn("concept_un_enforcement", intel)          # applied with un_regime_strong_steps
        self.assertIn("concept_un_tier_supranational", intel)
        self.assertIn("warming", _loc("je_un_chamber_regime_climate_adaptation_tt"))

    def test_the_reach_of_a_strong_un_is_its_own_group(self):
        reach = _block(_read(CHAMBER_SGUIS), "un_chamber_reach_sgui")
        for key in ("je_un_chamber_regime_shared_intelligence", "je_un_chamber_sovereignty_resent",
                    "je_un_chamber_sovereignty_welcome"):
            self.assertIn(key, reach, key)
            self.assertNotIn(key, self.regimes, key)
        gui = _type_body(_read(CHAMBER), "te_un_sec_obligations")
        self.assertIn("je_un_chamber_sub_reach", gui)
        self.assertIn("GetScriptedGui('un_chamber_reach_sgui').IsShown", gui)

    def test_the_footnote_needs_a_convention_above_it(self):
        m = re.search(r"if = \{\s*limit = \{ un_chamber_party_to_a_convention = yes \}\s*"
                      r"custom_tooltip_no_bullet = je_un_chamber_regimes_scale", self.regimes)
        self.assertTrue(m, "the footnote is not gated on being party to a convention")
        self.assertIn("je_un_chamber_regimes_not_party", self.regimes)
        party = _block(_read(REGIME_TRIGGERS), "un_chamber_party_to_a_convention")
        for key, (mod, _scope) in MEMBER_MODIFIERS.items():
            with self.subTest(convention=key):
                self.assertRegex(party, rf"(?m)^\t+has_variable = {mod}_on$")
                self.assertNotIn(f"has_modifier = {mod}", party)

    def test_icc_jurisdiction_over_a_non_party_is_its_own_line(self):
        self.assertIn("je_un_chamber_regime_icc_outside", self.regimes)
        outside = _loc("je_un_chamber_regime_icc_outside")
        self.assertFalse(outside.startswith(" "))
        self.assertIn("$je_un_conv_name_icc$", outside)

    def test_a_member_colony_sees_its_decolonization_term(self):
        self.assertIn("TERM = colony_liberty LINE = je_un_chamber_regime_colony", self.regimes)

    def test_one_name_per_convention(self):
        for k in CONV_KEYS:
            with self.subTest(convention=k):
                name = _loc(f"je_un_conv_name_{k}")
                self.assertNotIn("$", name)
                self.assertIn(f"$je_un_conv_name_{k}$", _loc(f"je_un_chamber_propose_topic_{k}"))
                if k in MEMBER_MODIFIERS:
                    self.assertIn(f"$je_un_conv_name_{k}$", _loc(f"je_un_chamber_conv_{k}"))
        self.assertIn("$je_un_conv_name_decolonization$", _loc("je_un_chamber_regime_colonial_pressure"))

    def test_the_tab_status_hides_with_nothing_to_say(self):
        status = _type_body(_read(LAYOUT), "te_un_sec_status")
        root = status.split("un_chamber_section_header")[0]
        self.assertIn("visible = \"[GetScriptedGui('un_status_text_sgui').IsShown", root)
        for key in ("je_un_status_conference", "je_un_status_dissolved"):
            self.assertFalse(_loc(key).endswith("\\n"), key)

    def test_the_record_rounds_like_the_verdict_reads(self):
        record = _type_body(_read(CHAMBER), "te_un_sec_exposure")
        values = re.findall(r"ScriptValue\('(un_case_[a-z_]+|un_disp_dos_[a-z]+)'\)\|(\d)\]", record)
        self.assertTrue(values)
        for sv, digits in values:
            with self.subTest(value=sv):
                self.assertEqual(digits, "1", sv)

    def test_the_refugee_target_line_ends_its_sentence(self):
        self.assertTrue(_loc("je_un_chamber_propose_target_refugee").endswith("nobody."))


class WideTest(unittest.TestCase):
    """The full-screen columns (spec 2026-11-02-te-window-wide-mode §§ 7, 9.4,
    9.5): te_un_wide_sections places the tab's sections, under the same
    gates, in fixed 520 columns read down each and then across, and the
    window's wide mount holds it in place of te_un_tab_layout."""

    def test_the_wide_layout_is_the_tabs_in_three_columns(self):
        columns = assert_wide_matches_narrow(self, "te_un_wide_sections",
                                             layout=("te_un_tab_body", "te_un_tab_layout"))
        self.assertEqual(columns, WIDE_COLUMNS)

    def test_the_window_registers_it(self):
        tab = {t.key: t for t in gen.TABS}["united_nations"]
        self.assertEqual((tab.body, tab.layout, tab.wide), ("te_un_tab_body", "te_un_tab_layout", "te_un_wide_sections"))

    def test_the_header_is_centered_over_the_columns(self):
        """In full screen the frame is as wide as its column row, so a header with no anchor sits at the row's left
        edge (#1335's review). default_list_position centers it; where the header is the widest child (the host
        panels, the side panel) nothing moves."""
        body = _type_body(_strip_comments(_read(LAYOUT)), "te_un_tab_body")
        header = _block_at(body, body.index('blockoverride "tab_header"'))
        self.assertGreater(header.count("default_header = {"), 0)
        self.assertEqual(header.count("using = default_list_position"), header.count("default_header = {"))


if __name__ == "__main__":
    unittest.main()
