"""Unit tests for delayed_event_trigger_audit (#1596).

It classes each delayed event with a top-level trigger by whether that
trigger can hold on the day it is queued. The crux: a modifier added before
the call in what runs on the way to it is caught, one added in another option
or an exclusive branch is not; a `modifier:` read is a lag only where a law
has just changed.
"""
from __future__ import annotations

import os
import tempfile
import unittest

from delayed_event_trigger_audit import audit, render_report

BOM = "﻿"


def _mod(files: dict[str, str]) -> str:
    root = tempfile.mkdtemp()
    for rel, text in files.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(BOM + text)
    return root


EVENTS = """namespace = t
t.1 = {
	type = country_event
	hidden = yes
	trigger = { has_modifier = m_packed }
	immediate = { }
}
t.2 = {
	type = country_event
	trigger = { has_variable = v_set }
	option = { name = a }
}
t.3 = {
	type = country_event
	hidden = yes
	trigger = { my_lagging_trigger = yes }
	immediate = { }
}
t.4 = {
	type = country_event
	hidden = yes
	trigger = { is_at_war = yes } # REVIEWED 2026-11-12 (delayed_trigger): checked by hand
	immediate = { }
}
t.5 = {
	type = country_event
	hidden = yes
	immediate = { }
}
t.6 = {
	type = country_event
	hidden = yes
	trigger = { is_at_war = yes }
	immediate = { }
}
"""


class ClassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = _mod({
            "events/t_events.txt": EVENTS,
            "common/scripted_triggers/t.txt": "my_lagging_trigger = { modifier:country_x_bool = yes }\n",
            "common/scripted_effects/t.txt": """pack = {
	add_modifier = { name = m_packed years = 10 }
	hidden_effect = { trigger_event = { id = t.1 days = 365 } }
}
set_then_queue = {
	set_variable = { name = v_set days = 30 }
	trigger_event = { id = t.2 days = 10 }
}
queue_plain = {
	trigger_event = { id = t.4 days = 3 }
	trigger_event = { id = t.5 days = 3 }
	trigger_event = { id = t.6 months = 1 }
	trigger_event = { id = t.6 }
}
""",
            "common/on_actions/t.txt": """on_law_activated = { on_actions = { t_law_hook } }
t_law_hook = { effect = { owner = { trigger_event = { id = t.3 days = 7 } } } }
""",
        })
        cls.result = audit(mod_path=root)
        cls.by_event = {t.event: t for t in cls.result.targets}

    def test_counts(self):
        self.assertEqual(self.result.calls, 6, "the undelayed call is not counted")
        self.assertEqual(self.result.delayed_targets, 6)
        self.assertNotIn("t.5", self.by_event, "an event with no trigger is not listed")

    def test_a_modifier_added_before_the_call(self):
        t = self.by_event["t.1"]
        self.assertEqual(t.cls, "likely_false")
        self.assertIn("modifier_same_block", t.calls[0].reason)

    def test_a_variable_set_before_the_call(self):
        self.assertEqual(self.by_event["t.2"].cls, "set_before")

    def test_a_modifier_read_after_a_law_change(self):
        t = self.by_event["t.3"]
        self.assertEqual(t.cls, "likely_false")
        self.assertIn("law_lag", t.calls[0].reason)

    def test_reviewed(self):
        t = self.by_event["t.4"]
        self.assertEqual(t.cls, "reviewed")
        self.assertEqual(t.exemption["date"], "2026-11-12")

    def test_the_rest_is_for_review(self):
        self.assertEqual(self.by_event["t.6"].cls, "review")

    def test_report_lists_each_class(self):
        report = render_report(self.result)
        for event in ("t.1", "t.2", "t.3", "t.4", "t.6"):
            self.assertIn(f"`{event}`", report)
        self.assertIn("- with a non-empty top-level trigger: 5", report)


    def test_strict_fails_on_the_unreviewed(self):
        self.assertEqual(sorted(t.event for t in self.result.unreviewed), ["t.1", "t.3", "t.6"],
                         "likely_false and review fail; set_before and reviewed do not")
        self.assertTrue(self.result.failed)


class GraphTests(unittest.TestCase):
    """Sites through helpers, empty triggers, stale tags, the cancels class."""

    @classmethod
    def setUpClass(cls):
        root = _mod({
            "events/t_events.txt": """namespace = t
t.1 = {
	type = country_event
	hidden = yes
	trigger = { is_at_war = yes } # REVIEWED 2026-11-13 (delayed_trigger): cancels: the war ends
	immediate = { }
}
t.2 = {
	type = country_event
	hidden = yes
	trigger = {
		# fired by the pulse
	}
	immediate = { }
}
t.3 = {
	type = country_event
	hidden = yes
	trigger = { is_at_war = yes } # REVIEWED 2026-11-13 (delayed_trigger): nothing queues this any more
	immediate = { }
}
t.4 = {
	type = country_event
	hidden = yes
	trigger = { is_at_war = yes }
	immediate = { }
}
""",
            "common/scripted_effects/t.txt": """send_later = {
	trigger_event = { id = $EVENT$ days = 5 }
}
caller = {
	send_later = { EVENT = t.4 }
	trigger_event = { id = t.1 days = 2 }
	trigger_event = { id = t.2 days = 2 }
}
""",
        })
        cls.result = audit(mod_path=root)
        cls.by_event = {t.event: t for t in cls.result.targets}

    def test_an_id_passed_to_a_helper_counts_at_its_caller(self):
        t = self.by_event["t.4"]
        self.assertEqual(t.cls, "review")
        self.assertEqual(t.calls[0].entity, "caller")
        self.assertIn("through `send_later`", t.calls[0].delay)
        self.assertNotIn("$EVENT$", self.result.unresolved)

    def test_an_empty_trigger_is_not_listed(self):
        self.assertNotIn("t.2", self.by_event)

    def test_a_tag_on_an_event_nothing_delays_is_stale(self):
        self.assertEqual([s.event for s in self.result.stale], ["t.3"])

    def test_cancels(self):
        t = self.by_event["t.1"]
        self.assertEqual(t.cls, "reviewed")
        self.assertTrue(t.cancels)
        self.assertIn("also cancels the event: 1", render_report(self.result))


class BranchTests(unittest.TestCase):
    def _cls(self, effects: str) -> str:
        root = _mod({"events/t_events.txt": EVENTS, "common/scripted_effects/t.txt": effects})
        return {t.event: t for t in audit(mod_path=root).targets}["t.1"].cls

    def test_another_option_does_not_count(self):
        root = _mod({"events/t_events.txt": EVENTS + """t.9 = {
	type = country_event
	option = { name = a add_modifier = { name = m_packed } }
	option = { name = b trigger_event = { id = t.1 days = 5 } }
}
"""})
        self.assertEqual({t.event: t for t in audit(mod_path=root).targets}["t.1"].cls, "review")

    def test_an_if_before_the_else_does_not_count(self):
        self.assertEqual(self._cls("""e = {
	if = { limit = { always = yes } add_modifier = { name = m_packed } }
	else = { trigger_event = { id = t.1 days = 5 } }
}
"""), "review")

    def test_another_random_list_branch_does_not_count(self):
        self.assertEqual(self._cls("""e = {
	random_list = {
		10 = { add_modifier = { name = m_packed } }
		10 = { trigger_event = { id = t.1 days = 5 } }
	}
}
"""), "review")

    def test_an_earlier_if_in_the_same_block_counts(self):
        self.assertEqual(self._cls("""e = {
	if = { limit = { always = yes } add_modifier = m_packed }
	trigger_event = { id = t.1 days = 5 }
}
"""), "likely_false")


SET_BEFORE_EVENTS = """namespace = s
s.1 = {
	type = country_event
	hidden = yes
	trigger = { is_at_war = yes }
	immediate = { }
}
s.2 = {
	type = country_event
	hidden = yes
	trigger = { has_variable = v_x }
	immediate = { }
}
"""


class SetBeforeTests(unittest.TestCase):
    """`set_before` is the one class that passes with no review, so it must only hold what is certain: a
    condition a `limit` around the call tests, or a variable written on the calling scope whenever the call
    is reached. Until 2026-11-13 a condition that merely appeared in an earlier block's `limit` counted, and
    so did a write on another scope (a reviewer's fixture: all three shapes passed `--strict`)."""

    def _cls(self, effects: str, event: str) -> str:
        root = _mod({"events/s_events.txt": SET_BEFORE_EVENTS, "common/scripted_effects/s.txt": effects})
        return {t.event: t for t in audit(mod_path=root).targets}[event].cls

    def test_a_condition_only_in_an_earlier_limit_proves_nothing(self):
        self.assertEqual(self._cls("""e = {
	if = { limit = { is_at_war = yes } add_loyalists = { value = 0.1 } }
	trigger_event = { id = s.1 days = 5 }
}
""", "s.1"), "review")

    def test_has_variable_only_in_an_earlier_limit_proves_nothing(self):
        self.assertEqual(self._cls("""e = {
	if = { limit = { has_variable = v_x } add_loyalists = { value = 0.1 } }
	trigger_event = { id = s.2 days = 5 }
}
""", "s.2"), "review")

    def test_a_write_on_another_scope_does_not_count(self):
        self.assertEqual(self._cls("""e = {
	scope:other = { set_variable = v_x }
	trigger_event = { id = s.2 days = 5 }
}
""", "s.2"), "review")
        # Nor one made before a block that changes scope on the way to the call.
        self.assertEqual(self._cls("""e = {
	set_variable = v_x
	scope:other = { trigger_event = { id = s.2 days = 5 } }
}
""", "s.2"), "review")

    def test_a_write_only_an_earlier_if_makes_does_not_count(self):
        self.assertEqual(self._cls("""e = {
	if = { limit = { is_ai = yes } set_variable = v_x }
	trigger_event = { id = s.2 days = 5 }
}
""", "s.2"), "review")

    def test_a_write_the_call_always_follows_counts(self):
        self.assertEqual(self._cls("""e = {
	set_variable = { name = v_x value = 1 }
	if = { limit = { is_ai = yes } trigger_event = { id = s.2 days = 5 } }
}
""", "s.2"), "set_before")
        self.assertEqual(self._cls("""e = {
	hidden_effect = { set_variable = v_x }
	trigger_event = { id = s.2 days = 5 }
}
""", "s.2"), "set_before")

    def test_a_limit_around_the_call_counts(self):
        self.assertEqual(self._cls("""e = {
	if = { limit = { is_at_war = yes } trigger_event = { id = s.1 days = 5 } }
}
""", "s.1"), "set_before")
        # An iterator's limit is about the country the event is sent to.
        self.assertEqual(self._cls("""e = {
	every_country = { limit = { is_at_war = yes } trigger_event = { id = s.1 days = 5 } }
}
""", "s.1"), "set_before")
        # A limit tested before the scope changes is about another country.
        self.assertEqual(self._cls("""e = {
	if = { limit = { is_at_war = yes } scope:other = { trigger_event = { id = s.1 days = 5 } } }
}
""", "s.1"), "review")
        # The if's limit does not hold in its else.
        self.assertEqual(self._cls("""e = {
	if = { limit = { is_at_war = yes } add_loyalists = { value = 0.1 } }
	else = { trigger_event = { id = s.1 days = 5 } }
}
""", "s.1"), "review")

    def test_the_calling_events_own_trigger_counts_in_its_immediate_only(self):
        caller = """s.3 = {
	type = country_event
	hidden = yes
	trigger = { is_at_war = yes }
	immediate = { %s }
	option = { name = a %s }
}
"""
        for where, expected in ((("trigger_event = { id = s.1 days = 5 }", ""), "set_before"),
                                (("", "trigger_event = { id = s.1 days = 5 }"), "review")):
            root = _mod({"events/s_events.txt": SET_BEFORE_EVENTS + caller % where})
            with self.subTest(where=where):
                self.assertEqual({t.event: t for t in audit(mod_path=root).targets}["s.1"].cls, expected)


class ModTests(unittest.TestCase):
    def test_the_court_events_are_queued_without_a_trigger(self):
        result = audit()
        by_event = {t.event: t for t in result.targets}
        for event in ("te_judiciary_events.1", "te_judiciary_events.5", "te_judiciary_events.34"):
            self.assertNotIn(event, by_event, f"{event} is queued with a delay again, with its trigger")
        self.assertEqual(by_event["te_judiciary_events.9"].cls, "reviewed", "the self-check's probe")

    def test_the_mod_is_clean(self):
        result = audit()
        self.assertEqual([t.event for t in result.unreviewed], [])
        self.assertEqual([s.event for s in result.stale], [])

    def test_the_report_is_committed(self):
        from path_constants import mod_path
        with open(os.path.join(mod_path, "docs", "engine", "delayed_event_trigger_report.md"),
                  encoding="utf-8") as fh:
            report = fh.read()
        self.assertIn("# Delayed events with a trigger", report)


def _one(calls: str, trigger: str, comment: str = "", extra: dict | None = None):
    """The one target of a small mod: `t.1` with `trigger`, queued by `calls`."""
    files = {
        "events/t_events.txt": "namespace = t\nt.1 = {\n\ttype = country_event\n\thidden = yes\n"
                               f"\ttrigger = {{ {trigger} }}{comment}\n\timmediate = {{ }}\n}}\n",
        "common/scripted_effects/t.txt": calls,
    }
    files.update(extra or {})
    result = audit(mod_path=_mod(files))
    return next(t for t in result.targets if t.event == "t.1")


QUEUE = "trigger_event = { id = t.1 days = 3 }"


class ReviewedCallsTests(unittest.TestCase):
    """#1772: a review speaks for the calls it read, and says how many."""

    TAG = " # REVIEWED 2026-12-22 (delayed_trigger): set by its callers"

    def test_a_second_call_makes_a_plain_review_stale(self):
        one, two = f"a = {{ {QUEUE} }}\n", f"a = {{ {QUEUE} }}\nb = {{\n\t{QUEUE}\n}}\n"
        self.assertEqual(_one(one, "is_at_war = yes", self.TAG).cls, "reviewed")
        self.assertEqual(_one(two, "is_at_war = yes", self.TAG).cls, "recount")
        self.assertEqual(_one(two, "is_at_war = yes", self.TAG + " [2 calls]").cls, "reviewed")

    def test_a_call_gone_does_too(self):
        t = _one(f"a = {{ {QUEUE} }}\n", "is_at_war = yes", self.TAG + " [2 calls]")
        self.assertEqual((t.cls, t.reviewed_calls), ("recount", 2))


class SameBlockTests(unittest.TestCase):
    """The blind spots of #1772's part 1."""

    def reason(self, calls, trigger, extra=None):
        return "; ".join(c.reason for c in _one(calls, trigger, extra=extra).calls)

    def test_a_modifier_test_inside_an_or_a_scope_or_a_scripted_trigger(self):
        calls = f"a = {{ add_modifier = {{ name = m }} {QUEUE} }}\n"
        for trigger in ("OR = { has_modifier = m is_at_war = yes }", "owner = { has_modifier = m }", "holds_m = yes",
                        "NOT = { lacks_m = yes }"):
            with self.subTest(trigger=trigger):
                self.assertIn("modifier_same_block", self.reason(calls, trigger, {
                    "common/scripted_triggers/t.txt": "holds_m = { has_modifier = m }\n"
                                                      "lacks_m = { NOT = { has_modifier = m } }\n"}))

    def test_the_polarity_counts(self):
        added = f"a = {{ add_modifier = {{ name = m }} {QUEUE} }}\n"
        removed = f"a = {{ remove_modifier = m {QUEUE} }}\n"
        self.assertEqual(self.reason(added, "NOT = { has_modifier = m }"), "")
        self.assertEqual(self.reason(removed, "has_modifier = m"), "")
        self.assertIn("is removed", self.reason(removed, "NOR = { is_at_war = yes has_modifier = m }"))

    def test_an_amendment_or_an_entry_added_before_the_call(self):
        self.assertIn("unmeasured_same_block", self.reason(
            f"a = {{ add_amendment = {{ type = am }} {QUEUE} }}\n", "has_amendment = am"))
        self.assertIn("unmeasured_same_block", self.reason(
            f"a = {{ add_journal_entry = {{ type = je_x }} {QUEUE} }}\n", "has_journal_entry = je_x"))

    def test_a_list_or_variable_written_after_the_call(self):
        late = f"a = {{ {QUEUE} add_to_variable_list = {{ name = l target = ROOT }} set_variable = v }}\n"
        early = f"a = {{ add_to_variable_list = {{ name = l target = ROOT }} {QUEUE} }}\n"
        self.assertIn("set_after_call", self.reason(late, "has_variable_list = l"))
        self.assertIn("set_after_call", self.reason(late, "any_in_list = { variable = l always = yes }"))
        self.assertIn("set_after_call", self.reason(late, "has_variable = v"))
        self.assertEqual(self.reason(late, "NOT = { has_variable = v }"), "")
        self.assertEqual(self.reason(early, "has_variable_list = l"), "")

    def test_another_option_after_the_call_is_no_later_write(self):
        t = _one("", "has_variable = v", extra={"events/u_events.txt": "namespace = u\nu.1 = {\n\ttype = country_event\n"
                 f"\toption = {{\n\t\t{QUEUE}\n\t}}\n\toption = {{\n\t\tset_variable = v\n\t}}\n}}\n"})
        self.assertEqual(t.calls[0].reason, "")

    def test_a_law_hook_through_a_scripted_effect(self):
        extra = {"common/on_actions/t.txt": "on_law_activated = { on_actions = { hook } }\nhook = { effect = { outer = yes } }\n",
                 "common/scripted_triggers/t.txt": "lags = { modifier:country_x_bool = yes }\n"}
        calls = f"outer = {{ inner = yes }}\ninner = {{ {QUEUE} }}\nother = {{ always = yes }}\n"
        self.assertIn("law_lag", self.reason(calls, "lags = yes", extra))
        extra["common/on_actions/t.txt"] = "on_monthly_pulse_country = { effect = { outer = yes } }\n"
        self.assertEqual(self.reason(calls, "lags = yes", extra), "")


class HelperDelayTests(unittest.TestCase):
    """A site whose delay is `$DAYS$` counts unless every caller passes 0."""

    HELPER = "send = { trigger_event = { id = t.1 days = $DAYS$ } }\n"

    def listed(self, callers):
        try:
            _one(self.HELPER + callers, "is_at_war = yes")
            return True
        except StopIteration:
            return False

    def test_one_caller_with_a_delay_keeps_the_site(self):
        self.assertTrue(self.listed("a = { send = { DAYS = 0 } }\nb = { send = { DAYS = 4 } }\n"))
        self.assertFalse(self.listed("a = { send = { DAYS = 0 } }\n"))


if __name__ == "__main__":
    unittest.main()
