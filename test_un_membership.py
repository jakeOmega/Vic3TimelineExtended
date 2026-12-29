# -*- coding: utf-8 -*-
"""UN membership for subjects (docs/systems/un_redesign_design.md §0.8).

Diplomatic autonomy decides who may join and whose seat is active; a member
that loses it keeps its membership with its representation suspended. The
rule is carried by a few scripted triggers asked at many gates, and nothing in
the engine checks that a gate asks them. These tests do.
"""

import os
import re
import unittest

from test_un_convention_registry import AGENCIES

REPO = os.path.dirname(os.path.abspath(__file__))


def _path(*parts):
    return os.path.join(REPO, *parts)


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return re.sub(r"#[^\n]*", "", f.read())


def _block(text, name):
    """The body of the top-level ``name = { ... }`` block."""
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


TRIGGERS = _path("common", "scripted_triggers", "un_membership_triggers.txt")


class EligibilityTests(unittest.TestCase):
    def test_eligible_types_are_the_autonomous_ones(self):
        body = _block(_read(TRIGGERS), "un_membership_eligible")
        types = set(re.findall(r"is_subject_type\s*=\s*(\w+)", body))
        self.assertEqual(types, {
            "subject_type_dominion",
            "subject_type_protectorate",
            "subject_type_tributary",
        })
        self.assertIn("is_subject = no", body)
        self.assertIn("is_country_type = decentralized", body)

    def test_a_marked_government_is_not_eligible(self):
        # The mark is a companion mod's (a 2026 start's Taiwan). Nothing here
        # may set it, or ordinary games would change; and a member keeps its
        # seat, or it would read as suspended for want of an overlord.
        text = _read(TRIGGERS)
        self.assertIn("NOT = { un_government_unrecognized = yes }", _block(text, "un_membership_eligible"))
        mark = _block(text, "un_government_unrecognized")
        self.assertIn("has_variable = un_unrecognized_government", mark)
        self.assertIn("NOT = { has_variable = un_member_modifier_on }", mark)
        setters = [p for p in _script_files()
                   if re.search(r"set_variable\s*=\s*(\{\s*name\s*=\s*)?un_unrecognized_government\b", _read(p))]
        self.assertEqual(setters, [])

    def test_a_marked_government_neither_founds_nor_is_seated_by_a_conference(self):
        for path, name in (("common/scripted_buttons/un_buttons.txt", "un_found_button"),
                           ("common/scripted_guis/un_action_sguis.txt", "un_act_found_sgui")):
            self.assertIn("un_government_unrecognized = no", _block(_read(os.path.join(REPO, path)), name))
        pick = _block(_read(os.path.join(REPO, "common/scripted_effects/un_ladder_effects.txt")), "un_conference_open")
        self.assertIn("un_membership_eligible = yes", pick)
        self.assertRegex(_read(os.path.join(REPO, "common/on_actions/un_on_actions.txt")),
                         r"global_var:un_conference_top_power = \{\s*un_membership_eligible = yes\s*is_revolutionary = no")

    def test_billing_needs_a_represented_overlord(self):
        body = _block(_read(TRIGGERS), "un_dues_billed_to_overlord")
        self.assertIn("un_representation_suspended = yes", body)
        self.assertRegex(body, r"overlord\s*\?=\s*\{\s*un_member_represented = yes")
        # Only a member suspended for want of diplomatic autonomy is billed to
        # its overlord: one whose credentials are suspended pays its own.
        self.assertIn("NOT = { un_membership_eligible = yes }", body)

    def test_credentials_suspend_representation(self):
        # Phase 7 (§0.12): a suspension of credentials is a second cause of a
        # suspended representation, and represented and suspended stay
        # complements among the members.
        text = _read(TRIGGERS)
        self.assertIn("un_credentials_suspended = yes", _block(text, "un_representation_suspended"))
        self.assertIn("NOT = { un_credentials_suspended = yes }", _block(text, "un_member_represented"))

    def test_every_way_in_asks_eligibility(self):
        cases = [
            (("common", "scripted_buttons", "un_buttons.txt"), "un_join_button"),
            (("common", "scripted_effects", "un_ladder_effects.txt"), "un_charter_invitations"),
            (("events", "un_events.txt"), "un_events.1"),
            (("events", "un_events.txt"), "un_events.10"),
            (("common", "scripted_triggers", "un_teeth_triggers.txt"), "un_case_standing_applies"),
        ]
        for parts, name in cases:
            with self.subTest(block=name):
                body = _block(_read(_path(*parts)), name)
                self.assertIn("un_membership_eligible = yes", body)
                self.assertNotIn("is_subject = no", body)

    def test_pariah_and_enrolment_ask_eligibility(self):
        je = _read(_path("common", "journal_entries", "je_united_nations.txt"))
        start = je.index("modifier:country_un_membership_obligation_bool")
        self.assertIn("un_membership_eligible = yes", je[start:start + 400])
        for mod in ("un_nonmember_pariah_modifier", "un_nonmember_pariah_strong_modifier"):
            with self.subTest(modifier=mod):
                add = je.index("add_modifier = { name = " + mod + " }")
                limit = je.rindex("un_tier_at_least", 0, add)
                self.assertIn("un_membership_eligible = yes", je[limit - 200:limit])


_TOP = re.compile(r"^([A-Za-z_][A-Za-z0-9_.]*)\s*=\s*\{", re.M)

# Blocks that name Article 19 for a reason other than taking a voice away.
_ARTICLE_19_ONLY = {
    "un_dues_vote_suspended",   # the definition
    "un_chamber_dues_sgui",     # the dues display
    "un_disp_dues_code",        # the overview's dues cell, in the same order
    "un_ai_dues_will",          # an AI weight: settle once the vote is gone
}


def _script_files():
    for root in ("common", "events"):
        for dirpath, _dirs, files in os.walk(_path(root)):
            for f in files:
                if f.endswith(".txt"):
                    yield os.path.join(dirpath, f)


class RepresentationGateTests(unittest.TestCase):
    def test_every_article_19_gate_also_asks_suspension(self):
        missing = []
        for path in _script_files():
            text = _read(path)
            if "un_dues_vote_suspended" not in text:
                continue
            for m in _TOP.finditer(text):
                name = m.group(1)
                body = _block(text, name)
                if ("un_dues_vote_suspended" in body
                        and "un_representation_suspended" not in body
                        and name not in _ARTICLE_19_ONLY):
                    missing.append(f"{os.path.relpath(path, REPO)}: {name}")
        self.assertEqual(missing, [])

    def test_gates_without_article_19(self):
        cases = [
            (("common", "diplomatic_actions", "un_lobbying.txt"), "un_secure_commitment_action"),
            (("common", "diplomatic_actions", "un_lobbying.txt"), "un_secure_commitment_against_action"),
            (("common", "scripted_triggers", "un_docket_triggers.txt"), "un_docket_loan_candidate"),
            (("common", "scripted_triggers", "un_docket_triggers.txt"), "un_docket_peacekeeping_power"),
            (("common", "scripted_triggers", "un_docket_triggers.txt"), "un_docket_aid_power"),
            (("common", "scripted_triggers", "un_mission_triggers.txt"), "un_mission_volunteer_eligible"),
            (("common", "scripted_triggers", "un_mission_triggers.txt"), "un_mission_slot_can_volunteer"),
            (("events", "un_vote_events.txt"), "un_vote.2"),
            (("events", "un_vote_events.txt"), "un_vote.3"),
        ]
        for parts, name in cases:
            with self.subTest(block=name):
                self.assertIn("un_representation_suspended", _block(_read(_path(*parts)), name))

    def test_lobbying_target_needs_a_vote(self):
        text = _read(_path("common", "diplomatic_actions", "un_lobbying.txt"))
        for action in ("un_secure_commitment_action", "un_secure_commitment_against_action"):
            body = _block(text, action)
            start = re.search(r"^\tpotential\s*=\s*\{", body, re.M).end()
            end = re.search(r"^\tpossible\s*=\s*\{", body, re.M).start()
            potential = body[start:end]
            with self.subTest(action=action):
                self.assertIn("un_representation_suspended", potential)
                self.assertIn("un_dues_vote_suspended", potential)

    def test_headquarters_goes_only_to_represented_members(self):
        text = _read(_path("common", "scripted_effects", "un_hq_effects.txt"))
        pulse = _block(_read(_path("common", "on_actions", "un_on_actions.txt")), "un_global_authority_on_action")
        # The headquarters section of the global monthly pulse.
        hq_start = pulse.index("un_hq_adopt_as_successor = yes")
        hq_month = pulse[hq_start:pulse.index("un_hq_enforce_single_building = yes", hq_start)]
        for name, body in (("un_hq_assign_host", _block(text, "un_hq_assign_host")),
                           ("the headquarters section of the monthly pulse", hq_month)):
            with self.subTest(block=name):
                # The monthly update reads membership by the record, so a
                # revolution's winner keeps the headquarters until its entry
                # is rebuilt (§0.9); the record trigger asks the same rule.
                self.assertRegex(body, r"un_member_represented(_by_record)? = yes")
                self.assertNotIn("has_modifier = un_member_modifier", body)
        record = _block(_read(_path("common", "scripted_triggers", "un_state_triggers.txt")),
                        "un_member_represented_by_record")
        self.assertIn("un_membership_eligible = yes", record)


DUES = _path("common", "script_values", "un_dues_values.txt")
DUES_TRIGGERS = _path("common", "scripted_triggers", "un_dues_triggers.txt")


class DuesTests(unittest.TestCase):
    def test_assessment_reads_the_carried_gdp(self):
        text = _read(DUES)
        self.assertIn("un_dues_billed_to_overlord = yes", _block(text, "un_dues_assessed_gdp"))
        for name in ("un_dues_weekly_value", "un_dues_monthly_value"):
            with self.subTest(value=name):
                self.assertRegex(_block(text, name), r"value\s*=\s*un_dues_assessed_gdp")

    def test_pillar_and_budget_count_paying_members_once(self):
        # Every member assessed its own dues: the represented members and
        # (phase 7) a member whose credentials are suspended, which still pays.
        text = _read(DUES)
        for name in ("un_members_gdp_value", "un_withholders_gdp_value", "un_budget_weekly_value"):
            with self.subTest(value=name):
                body = _block(text, name)
                self.assertIn("un_dues_self_assessed = yes", body)
                self.assertNotIn("has_modifier = un_member_modifier", body)

    def test_self_assessment_is_diplomatic_autonomy(self):
        # Assessed itself: a member that conducts its own foreign policy,
        # whatever the Assembly has done to its credentials.
        body = _block(_read(DUES_TRIGGERS), "un_dues_self_assessed")
        self.assertIn("un_membership_eligible = yes", body)
        self.assertNotIn("un_credentials_suspended", body)
        self.assertNotIn("un_representation_suspended", body)

    def test_suspended_member_is_not_assessed(self):
        je = _read(_path("common", "journal_entries", "je_united_nations.txt"))
        call = je.index("un_dues_country_monthly_update = yes")
        self.assertIn("NOT = { un_dues_self_assessed = yes }", je[call - 500:call])
        buttons = _read(_path("common", "scripted_buttons", "un_buttons.txt"))
        for name in ("un_withhold_dues_button", "un_pay_dues_button"):
            with self.subTest(button=name):
                # Diplomatic autonomy, not representation: a member whose
                # credentials are suspended (phase 7) still pays its dues.
                self.assertIn("un_dues_self_assessed = yes", _block(buttons, name))


MODIFIERS = _path("common", "static_modifiers", "extra_modifiers.txt")
_FIELDS = {
    "country_improve_relations_speed_mult",
    "country_leverage_generation_add",
    "country_prestige_mult",
    "country_influence_mult",
    "country_defender_diplomatic_play_escalation_weekly_mult",
}


class PrivilegesTests(unittest.TestCase):
    def _fields(self, name):
        body = _block(_read(MODIFIERS), name)
        return {k for k in re.findall(r"^\s*(\w+)\s*=", body, re.M) if k != "icon"}

    def test_marker_has_no_effects(self):
        self.assertEqual(self._fields("un_member_modifier"), set())

    def test_privileges_carry_the_old_bonuses(self):
        self.assertEqual(self._fields("un_member_privileges_modifier"), _FIELDS)

    def test_every_join_path_grants_privileges_at_once(self):
        missing = []
        for path in _script_files():
            text = _read(path)
            if "un_member_modifier" not in text:
                continue  # nothing to find, and _block rescans the file per block (75 to 110 s in CI over them all)
            for m in _TOP.finditer(text):
                body = _block(text, m.group(1))
                if re.search(r"add_modifier\s*=\s*\{\s*name\s*=\s*un_member_modifier\b", body) \
                        and "un_member_privileges_modifier" not in body:
                    missing.append(m.group(1))
        self.assertEqual(missing, [])

    def test_leaving_and_the_pulse(self):
        end = _block(_read(_path("common", "scripted_effects", "un_ladder_effects.txt")),
                     "un_membership_end_effect")
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = un_member_privileges_modifier }", end)
        je = _read(_path("common", "journal_entries", "je_united_nations.txt"))
        # Declared on the entry (test_un_scaling_modifiers.py pins the value).
        benefits = je.index("modifier = un_membership_benefits_modifier")
        self.assertIn("un_member_draws_benefits = yes", je[benefits:benefits + 400])
        self.assertGreaterEqual(je.count("un_member_privileges_modifier"), 3)

    def test_no_removal_is_bare(self):
        # A shown effect is walked without running, for every country, each
        # frame: a bare remove_modifier logs a line for each country without it.
        text = _read(_path("common", "scripted_effects", "un_ladder_effects.txt"))
        for name in ("un_dissolve_quiet", "un_membership_end_effect"):
            body = _block(text, name)
            for m in re.finditer(r"\bremove_modifier\s*=\s*(\w+)", body):
                before = body[max(0, m.start() - 200):m.start()]
                self.assertIn("has_modifier = " + m.group(1), before, f"{name}: bare {m.group(0)}")


def _close(text, start):
    """Index of the brace that closes the first ``{`` at or after ``start``."""
    depth = 0
    for i in range(text.index("{", start), len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise AssertionError("unclosed block")


_NPT = "un_npt_disarmament_modifier"
_NPT_GUARDED_REMOVE = re.compile(
    r"if\s*=\s*\{\s*limit\s*=\s*\{\s*(?P<limit>[^{}]*(?:\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}[^{}]*)*)\}\s*"
    r"je:je_united_nations\s*\?=\s*\{\s*remove_modifier\s*=\s*" + _NPT + r"\s*\}\s*\}")


class NptDisarmamentTests(unittest.TestCase):
    """NPT enforcement binds members only (je_un_preview_npt_tt), and leaving
    "ends every UN commitment and benefit" (UN_LEAVE_DESC). An ex-member that
    kept un_npt_disarmament_modifier had its programme and stockpile zeroed
    every week (je_nuclear_program) until it rejoined or the UN dissolved."""

    @classmethod
    def setUpClass(cls):
        cls.ladder = _read(_path("common", "scripted_effects", "un_ladder_effects.txt"))
        cls.je = _read(_path("common", "journal_entries", "je_united_nations.txt"))

    def test_membership_end_lifts_disarmament(self):
        end = _block(self.ladder, "un_membership_end_effect")
        m = _NPT_GUARDED_REMOVE.search(end)
        self.assertIsNotNone(m, "un_membership_end_effect must remove " + _NPT)
        self.assertIn("has_modifier = " + _NPT, m.group("limit"))

    def test_every_departure_runs_the_end_effect(self):
        # Leaving (the button and un_events.34 both call un_leave_organisation)
        # and dissolution. An expulsion vote takes only the permanent seat, and
        # a revolution's winner inherits the entry without its modifiers.
        for name in ("un_leave_organisation", "un_dissolve_quiet"):
            with self.subTest(effect=name):
                self.assertIn("un_membership_end_effect = yes", _block(self.ladder, name))

    def test_pulse_frees_a_non_member(self):
        # The net for any other way out, and for a save in which a country
        # left before un_membership_end_effect lifted it: outside the
        # member-only block, which a non-member never enters.
        member = re.search(r"if\s*=\s*\{\s*limit\s*=\s*\{\s*je:je_united_nations\s*\?=\s*"
                           r"\{\s*has_modifier\s*=\s*un_member_modifier\s*\}\s*\}", self.je)
        self.assertIsNotNone(member, "member-only block not found")
        lo, hi = member.start(), _close(self.je, member.start())
        nets = [m for m in _NPT_GUARDED_REMOVE.finditer(self.je)
                if not lo <= m.start() <= hi
                and re.search(r"NOT\s*=\s*\{\s*je:je_united_nations\s*\?=\s*\{\s*"
                              r"has_modifier\s*=\s*un_member_modifier\s*\}\s*\}", m.group("limit"))]
        self.assertEqual(len(nets), 1, "expected one non-member removal of " + _NPT)
        # And the only place it is added is inside the member block (the
        # activation preview aside, which the engine only tooltips).
        pulse = self.je[:self.je.index("event_outcome_activated_effect_desc")]
        adds = [m.start() for m in re.finditer(r"name\s*=\s*" + _NPT, pulse)]
        self.assertTrue(adds)
        for pos in adds:
            with self.subTest(pos=pos):
                self.assertTrue(lo <= pos <= hi)


class TransitionTests(unittest.TestCase):
    def test_pulse_announces_and_strips(self):
        body = _block(_read(_path("common", "scripted_effects", "un_membership_effects.txt")),
                      "un_representation_monthly_update")
        for needle in ("un_representation_suspended_notice", "un_representation_restored_notice",
                       "un_state_off = { MODIFIER = un_permanent_member_modifier }",
                       "un_rep_suspended"):
            with self.subTest(needle=needle):
                self.assertIn(needle, body)
        je = _read(_path("common", "journal_entries", "je_united_nations.txt"))
        self.assertLess(je.index("un_representation_monthly_update = yes"),
                        je.index("un_dues_country_monthly_update = yes"))

    def test_messages_exist(self):
        msgs = _read(_path("common", "messages", "extra_messages.txt"))
        for name in ("un_representation_suspended_notice", "un_representation_restored_notice"):
            with self.subTest(message=name):
                _block(msgs, name)


LOC_JE = _path("localization", "english", "te_journal_entries_l_english.yml")


class DisplayTests(unittest.TestCase):
    def test_counts_share_one_rule(self):
        text = _read(_path("common", "script_values", "un_script_values.txt"))
        self.assertIn("un_member_represented = yes", _block(text, "un_member_count"))
        self.assertIn("un_representation_suspended = yes", _block(text, "un_suspended_member_count"))
        self.assertIn("un_membership_eligible = yes", _block(text, "un_eligible_country_count"))
        for gone in ("un_subject_member_count", "un_independent_country_count"):
            with self.subTest(gone=gone):
                self.assertNotRegex(text, re.compile(r"^" + gone + r"\s*=", re.M))

    def test_journal_lines(self):
        # The Assembly's statistics are the overview's line under the pies
        # since the 2026-10-27 audit (UN-20), read from the monthly snapshot
        # of the same counts.
        je = _read(_path("common", "journal_entries", "je_united_nations.txt"))
        with open(LOC_JE, encoding="utf-8-sig") as f:
            loc = f.read()
        self.assertNotIn("je_un_statistics", je)
        line = re.search(r"\n je_un_ov_stats:0 \"(.*)\"", loc).group(1)
        for value in ("un_disp_stat_members", "un_disp_stat_eligible"):
            self.assertIn(value, line)
        self.assertIn("un_disp_stat_suspended", re.search(r"\n je_un_ov_stats_tt:0 \"(.*)\"", loc).group(1))
        snapshot = _block(_read(_path("common", "scripted_effects", "un_authority_effects.txt")),
                          "un_authority_monthly_update")
        for name, value in (("un_stat_members", "un_member_count"), ("un_stat_eligible", "un_eligible_country_count"),
                            ("un_stat_suspended", "un_suspended_member_count")):
            self.assertIn(f"name = {name} value = {value}", snapshot)
        self.assertNotIn("je_un_statistics_subject_seats", loc + je)

    def test_concept_defined(self):
        concepts = _read(_path("common", "game_concepts", "extra_concepts.txt"))
        self.assertRegex(concepts, re.compile(r"^concept_un_suspended_representation\s*=\s*\{", re.M))


class DebugTests(unittest.TestCase):
    def test_option_cycles_a_member_through_the_cases(self):
        event = _block(_read(_path("events", "te_debug_un_events.txt")), "te_debug_un.1")
        self.assertIn("name = te_debug_un.1.v", event)
        option = event[event.index("name = te_debug_un.1.v"):]
        option = option[:option.index("\n\t}\n")]
        for needle in ("type = puppet", "change_subject_type = subject_type_protectorate",
                       "make_independent = yes"):
            with self.subTest(needle=needle):
                self.assertIn(needle, option)


class StatusLineTests(unittest.TestCase):
    """The membership line says what our membership amounts to. Since the UN
    overview (2026-09-28) it is the membership icon's tooltip,
    un_chamber_status_sgui, and no longer the journal entry's status_desc."""

    def test_suspended_and_ineligible_are_told_before_the_general_lines(self):
        sguis = _read(_path("common", "scripted_guis", "un_chamber_sguis.txt"))
        start = sguis.index("un_chamber_status_sgui = {")
        status = sguis[start:sguis.index("\n}\n", start)]
        order = [status.index("= " + k + "\n") for k in (
            "je_un_chamber_status_suspended_carried", "je_un_chamber_status_suspended",
            "je_un_chamber_status_permanent", "je_un_chamber_status_member")]
        self.assertEqual(order, sorted(order))
        self.assertLess(status.index("= je_un_status_not_eligible\n"),
                        status.index("= je_un_status_not_member\n"))
        suspended = status[:status.index("= je_un_chamber_status_permanent\n")]
        self.assertIn("un_seat_carried = yes", suspended)
        self.assertIn("un_representation_suspended = yes", suspended)
        self.assertIn("un_membership_eligible = yes", status)
        with open(LOC_JE, encoding="utf-8-sig") as f:
            loc = f.read()
        for key in ("je_un_status_not_eligible", "je_un_status_not_member",
                    "je_un_chamber_status_suspended", "je_un_chamber_status_suspended_carried"):
            with self.subTest(key=key):
                self.assertIn("\n " + key + ":0 ", loc)

_PROGRAMME_BUTTONS = (
    "un_peacekeeping_mission_button", "un_fund_development_button",
    "un_human_rights_resolution_button", "un_arms_control_button",
    "un_champion_order_button", "un_undermine_order_button",
)
_PROGRAMME_MODIFIERS = (
    "un_peacekeeping_contributor_modifier", "un_peacekeeping_contributor_cost",
    "un_development_contributor_modifier", "un_development_contributor_cost",
    "un_human_rights_champion_modifier", "un_arms_control_participant_modifier",
    "un_champion_order_cost", "un_undermine_order_cost",
)


def _agencies(body):
    return set(re.findall(r"un_agency_(\w+)", body)) | set(re.findall(r"AGENCY\s*=\s*(\w+)", body))


class ProgrammeTests(unittest.TestCase):
    """§0.8: a suspended member runs no UN programme and takes no stance."""

    def test_start_buttons_refuse_a_suspended_member(self):
        buttons = _read(_path("common", "scripted_buttons", "un_buttons.txt"))
        for name in _PROGRAMME_BUTTONS:
            with self.subTest(button=name):
                body = _block(buttons, name)
                possible = body[body.index("possible"):body.index("ai_chance")]
                self.assertIn("un_representation_suspended", possible)

    def test_suspension_ends_running_programmes(self):
        body = _block(_read(_path("common", "scripted_effects", "un_membership_effects.txt")),
                      "un_representation_monthly_update")
        # The entry declares every programme while its mirror is set (#1404),
        # and un_programmes_end clears them all (test_un_state_mirror.py).
        self.assertIn("un_programmes_end = yes", body)
        ends = _block(_read(_path("common", "scripted_effects", "un_state_effects.txt")), "un_programmes_end")
        for mod in _PROGRAMME_MODIFIERS:
            with self.subTest(modifier=mod):
                self.assertIn("un_mirror_clear = { MIRROR = " + mod + "_on }", ends)


class ConventionCatchUpTests(unittest.TestCase):
    """§0.8: one chance, on restoration, at the conventions passed in our absence."""

    def _in_force(self):
        joiner = _block(_read(_path("common", "scripted_effects", "un_vote_effects.txt")),
                        "un_apply_ratified_conventions")
        return _agencies(joiner)

    def test_snapshot_and_missed_cover_every_convention(self):
        effects = _read(_path("common", "scripted_effects", "un_membership_effects.txt"))
        triggers = _read(TRIGGERS)
        expected = self._in_force()
        self.assertEqual(expected, set(AGENCIES.values()))
        self.assertEqual(_agencies(_block(effects, "un_representation_monthly_update")), expected)
        self.assertEqual(_agencies(_block(effects, "un_rep_convention_forget")), expected)
        self.assertEqual(_agencies(_block(triggers, "un_rep_any_convention_missed")), expected)

    def test_restoration_offers_the_event_once(self):
        body = _block(_read(_path("common", "scripted_effects", "un_membership_effects.txt")),
                      "un_representation_monthly_update")
        self.assertIn("un_rep_convention_mark = { AGENCY = unhrc }", body)
        self.assertIn("trigger_event = { id = un_events.36 }", body)
        event = _block(_read(_path("events", "un_events.txt")), "un_events.36")
        options = re.split(r"\n\toption\s*=\s*\{", event)[1:]
        self.assertEqual(len(options), 2)
        for opt in options:
            self.assertIn("un_rep_convention_forget = yes", opt)
        self.assertEqual(_agencies(options[0]), self._in_force())


if __name__ == "__main__":
    unittest.main()
