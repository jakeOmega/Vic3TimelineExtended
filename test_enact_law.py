# -*- coding: utf-8 -*-
"""enact_law on eight event options, with a one-day fallback (#1443).

Vanilla 1.15's enact_law passes a law as a successful enactment (on_enact, movement loyalists, interest group
approval), where activate_law only switches it. Whether it respects can_enact, passes the law at once and copes with
an enactment already running is unverified (vanilla_1_15_prep.md C20), so each of the eight options calls
te_enact_law_checked (common/scripted_effects/te_enact_law_effects.txt), which queues te_enact_law.1 (or .2 when an
enactment was already running) a day on: its te_enact_law_check activates the law as before if enact_law did not pass it, and logs TE_SELF_CHECK OK|BROKEN enact_law.
A country in a civil war, at the call or a day on, gets the repair and no verdict (#2301): vanilla refuses it an
enactment, and the first verdict, BROKEN started=no, came from an uprising a day old. The same issue keeps
extra_law_events.36, the backlash whose option .b was that call, off uprisings, which inherit their laws.
Play-test row: docs/testing/vanilla-1-15-playtest.md, "Panels and systems".
"""

import re
import unittest

from test_decolonization_wars import _block, _close, _def, _raw, _read

EFFECTS = _read("common", "scripted_effects", "te_enact_law_effects.txt")
EVENTS = _read("events", "te_enact_law_events.txt")
VALUES = _read("common", "script_values", "te_enact_law_values.txt")
TRIGGERS = _read("common", "scripted_triggers", "te_enact_law_triggers.txt")
PLAYTEST = _raw("docs", "testing", "vanilla-1-15-playtest.md")

# option -> the laws it passes, in file order
SITES = {
    ("cultural_hegemony_events.txt", "cultural_hegemony.16", "cultural_hegemony.16.a"):
        ["scope:ch_pressure_law_type"],
    ("extra_law_events.txt", "extra_law_events.36", "extra_law_events.36.b"):
        ["law_type:law_traditional_family_structure", "law_type:law_freedom_of_conscience",
         "law_type:law_interventionism", "law_type:law_interventionism", "law_type:law_homesteading"],
    ("decolonization_events.txt", "decolonization_events.75", "decolonization_events.75.a"):
        ["law_type:law_universal_suffrage", "law_type:law_parliamentary_republic"],
    ("decolonization_events.txt", "decolonization_events.75", "decolonization_events.75.c"):
        ["law_type:law_presidential_republic"],
    ("te_judiciary_events.txt", "te_judiciary_events.5", "te_judiciary_events.5.a"):
        ["law_type:law_statutory_courts"],
    ("te_peg_events.txt", "te_peg.3", "te_peg.3.b"):
        ["law_type:law_fiat_currency"],
    # #2234: A Report on Social Insurance passes a health law by event
    ("te_demog_wave_events.txt", "te_demog_wave.11", "te_demog_wave.11.a"):
        ["law_type:law_public_health_insurance"],
    ("te_demog_wave_events.txt", "te_demog_wave.11", "te_demog_wave.11.b"):
        ["law_type:law_private_health_insurance"],
}


def _options(event):
    """Each `option = { ... }` of an event's body, by its name."""
    out = {}
    for m in re.finditer(r"(?<![\w.])option\s*=\s*\{", event):
        body = event[m.end():_close(event, m.end() - 1)]
        out[re.search(r"name\s*=\s*(\S+)", body).group(1)] = body
    return out


class CallSiteTests(unittest.TestCase):
    def test_each_option_passes_its_laws_through_the_check(self):
        for (file, event, option), laws in SITES.items():
            with self.subTest(option=option):
                body = _options(_def(_read("events", file), event))[option]
                self.assertNotIn("activate_law", body)
                self.assertNotIn("enact_law =", body)
                calls = re.findall(r"te_enact_law_checked\s*=\s*\{\s*LAW\s*=\s*(\S+)\s+AS\s*=\s*(\S+)\s*\}", body)
                self.assertEqual([law for law, _name in calls], laws)
                # #2317: laws one pick can pass together are saved under names of their own
                names = ["te_enact_law_2" if law.endswith("law_parliamentary_republic") else "te_enact_law"
                         for law in laws]
                self.assertEqual([name for _law, name in calls], names)

    def test_no_other_site_calls_the_check(self):
        """The check's fallback is activate_law, which is what the first six did before: a new caller is a decision of
        its own, so it is added here on purpose."""
        import os
        root = os.path.dirname(os.path.abspath(__file__))
        callers = set()
        for folder in ("events", os.path.join("common", "scripted_effects"), os.path.join("common", "decisions"),
                       os.path.join("common", "scripted_buttons"), os.path.join("common", "journal_entries")):
            for name in os.listdir(os.path.join(root, folder)):
                if name.endswith(".txt") and re.search(r"te_enact_law_checked\s*=\s*\{\s*LAW\b", _read(*folder.split(os.sep), name)):
                    callers.add(name)
        self.assertEqual(callers, {file for file, _event, _option in SITES})


class CheckTests(unittest.TestCase):
    def test_the_check_is_queued_before_enact_law_and_only_for_a_law_not_held(self):
        effect = _def(EFFECTS, "te_enact_law_checked")
        hidden = _block(effect, "hidden_effect")
        self.assertLess(effect.index("hidden_effect"), effect.index("enact_law = $LAW$"))
        guard = _block(hidden, "if")
        self.assertIn("NOT = { has_law = $LAW$ }", _block(guard, "limit"))
        self.assertIn("$LAW$ = { save_scope_as = $AS$ }", guard)
        self.assertIn("set_variable = { name = $AS$_due days = 3 }", guard)
        # which event records the country at the call: in a civil war first, then whether an enactment was running
        civil_war = _block(guard, "if")
        self.assertIn("te_enact_law_in_civil_war = yes", _block(civil_war, "limit"))
        self.assertIn("trigger_event = { id = te_enact_law.3 days = 1 }", civil_war)
        running = _block(guard, "else_if")
        self.assertIn("enacting_any_law = yes", _block(running, "limit"))
        self.assertIn("trigger_event = { id = te_enact_law.2 days = 1 }", running)
        self.assertIn("trigger_event = { id = te_enact_law.1 days = 1 }", _block(guard, "else"))
        # enact_law itself stays outside hidden_effect, so the option's tooltip shows it
        self.assertNotIn("enact_law =", hidden)

    def test_the_events_take_no_trigger_and_pass_what_ran_before(self):
        for event_id, immediate in (("te_enact_law.1", "te_enact_law_check = { AS = te_enact_law BEFORE = 0 } "
                                     "te_enact_law_check = { AS = te_enact_law_2 BEFORE = 0 }"),
                                    ("te_enact_law.2", "te_enact_law_check = { AS = te_enact_law BEFORE = 1 } "
                                     "te_enact_law_check = { AS = te_enact_law_2 BEFORE = 1 }"),
                                    ("te_enact_law.3", "te_enact_law_repair = { AS = te_enact_law } "
                                     "te_enact_law_repair = { AS = te_enact_law_2 }")):
            with self.subTest(event=event_id):
                event = _def(EVENTS, event_id)
                self.assertIn("hidden = yes", event)
                self.assertNotRegex(event, r"(?<![\w.])trigger\s*=\s*\{")
                self.assertEqual(_block(event, "immediate").split(), immediate.split())

    def test_a_law_saved_for_another_country_is_left_alone(self):
        """Saved scopes go along with an event sent to another country: East Germany's one law brought it the second law
        of West Germany, whose founding had sent the event (1946 start, 2026-12-31)."""
        for name in ("te_enact_law_check", "te_enact_law_repair"):
            with self.subTest(effect=name):
                self.assertIn("has_variable = $AS$_due", _block(_def(EFFECTS, name), "limit"))

    def test_the_check_falls_back_to_activate_law(self):
        repair = _def(EFFECTS, "te_enact_law_repair")
        guard = _block(repair, "limit")
        self.assertIn("exists = scope:$AS$", guard)
        self.assertIn("NOT = { has_law = scope:$AS$ }", guard)
        self.assertIn("activate_law = scope:$AS$", repair)
        cancel = repair.index("cancel_enactment = yes")
        self.assertLess(cancel, repair.index("activate_law = scope:$AS$"))
        self.assertIn("is_enacting_law = scope:$AS$", repair[:cancel])
        # the check repairs whatever its verdict, after judging (the BROKEN line reads the enactment first)
        check = _def(EFFECTS, "te_enact_law_check")
        self.assertTrue(check.rstrip().endswith("te_enact_law_repair = { AS = $AS$ }"))
        self.assertEqual(check.count("activate_law"), 0)

    def test_a_country_in_a_civil_war_gets_no_verdict(self):
        """#2301: the first verdict came from an uprising a day old, which vanilla refuses an enactment."""
        trigger = _def(TRIGGERS, "te_enact_law_in_civil_war")
        for part in ("is_revolutionary = yes", "is_secessionist = yes", "nd_in_civil_war = yes"):
            self.assertIn(part, _block(trigger, "OR"))
        # a day on as well: an undelayed option can run while an uprising's laws are still being built
        check = _def(EFFECTS, "te_enact_law_check")
        judged = _block(check, "limit")
        self.assertIn("exists = scope:$AS$", judged)
        self.assertIn("te_enact_law_in_civil_war = no", judged)
        self.assertNotIn("te_enact_law_repair", _block(check, "if"))

    def test_each_verdict_logs_once_a_game(self):
        check = _def(EFFECTS, "te_enact_law_check")
        # _v2 since #2301 re-armed the check: the save that read the uprising's BROKEN holds the old markers
        self.assertNotRegex(check, r"te_sc_enact_law_(ok|broken)\b")
        for flag, verdicts in (("te_sc_enact_law_ok_v2", ["TE_SELF_CHECK OK enact_law "]),
                               ("te_sc_enact_law_broken_v2", ["TE_SELF_CHECK BROKEN enact_law started=yes ",
                                                              "TE_SELF_CHECK BROKEN enact_law started=no "])):
            with self.subTest(flag=flag):
                self.assertIn(f"NOT = {{ has_global_variable = {flag} }}", check)
                self.assertIn(f"set_global_variable = {flag}", check)
                for verdict in verdicts:
                    self.assertEqual(check.count(verdict), 1, verdict)
        self.assertEqual(check.count("enacting_before=$BEFORE$"), 3)
        self.assertIn("te_enact_law_enacting_now = {", VALUES)
        self.assertIn("THIS.ScriptValue('te_enact_law_enacting_now')", check)

    def test_the_play_test_list_names_the_check_and_its_fallback(self):
        self.assertIn("TE_SELF_CHECK OK|BROKEN enact_law", PLAYTEST)
        self.assertIn("#1443", PLAYTEST)
        self.assertIn("#2301", PLAYTEST)


class BacklashTests(unittest.TestCase):
    def test_the_radical_law_backlash_skips_uprisings(self):
        """#2301: an uprising is given its origin's laws, each firing on_law_activated, so extra_law_events.36 read
        an inherited radical law as one the country chose, and its AI reversed it the next day."""
        event = _def(_read("events", "extra_law_events.txt"), "extra_law_events.36")
        # the event's own trigger, not a triggered_desc's
        top = re.search(r"(?m)^\ttrigger\s*=\s*\{", event)
        trigger = event[top.end():_close(event, top.end() - 1)]
        self.assertEqual(trigger.split(), ["is_revolutionary", "=", "no", "is_secessionist", "=", "no"])

if __name__ == "__main__":
    unittest.main()
