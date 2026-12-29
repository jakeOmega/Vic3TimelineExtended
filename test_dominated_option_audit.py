"""Unit tests for dominated_option_audit."""
import unittest

from dominated_option_audit import Numbers, scan_text


def _eq(value):
    return ("=", value)


class _State:
    DATA = {
        "Script Values": {"small": _eq("0.02"), "medium": _eq("0.05"), "long": _eq("3650"),
                          "short": _eq("365"), "income": _eq({"value": _eq("gdp")})},
        "Modifiers": {
            "good_2": _eq({"icon": _eq("x.dds"), "prestige": _eq("2")}),
            "good_1": _eq({"prestige": _eq("1")}),
            "bad_1": _eq({"expenses": _eq("1")}),
            "unranked": _eq({"weather": _eq("1")}),
            "tested": _eq({"expenses": _eq("1")}),
        },
        "Modifier Types": {"prestige": _eq({"color": _eq("good")}), "expenses": _eq({"color": _eq("bad")}),
                           "weather": _eq({"color": _eq("neutral")})},
    }

    def get_data(self, kind):
        return self.DATA[kind]


def scan(*options, head=""):
    body = "\n".join(f"\toption = {{\n\t\tname = t.1.{'abcd'[i]}\n{o}\n\t}}" for i, o in enumerate(options))
    return scan_text(f"t.1 = {{\n{head}\n{body}\n}}\n", "events/t.txt", Numbers(_State(), {"tested"}))


def worse(*options, **kw):
    """The letters of the options flagged."""
    return "".join(f.message.split("`")[1][-1] for f in scan(*options, **kw)[0] if not f.exemption)


LOYAL = "add_loyalists = {{ value = {} {} }}".format
RADICAL = "add_radicals = {{ value = {} {} }}".format
GAIN = "sr_gain_progress_months = {{ MILESTONE = mars MONTHS = {} }}".format
MOD = "add_modifier = {{ name = {} days = {} }}".format


class DominatedOptionTest(unittest.TestCase):
    def test_the_case_it_was_written_for(self):
        self.assertEqual(worse(GAIN(2) + LOYAL("small", "pop_type = academics"),
                               GAIN(1) + LOYAL("small", ""), GAIN(1) + LOYAL("medium", "")), "b")

    def test_equal_options_and_tradeoffs_pass(self):
        self.assertEqual(worse(GAIN(1), GAIN(1)), "")
        self.assertEqual(worse(GAIN(2), GAIN(1) + LOYAL("small", "")), "")
        self.assertEqual(worse(LOYAL("small", "pop_type = a"), LOYAL("small", "pop_type = b")), "")

    def test_a_wider_group_covers_a_narrower(self):
        self.assertEqual(worse(LOYAL("small", "pop_type = a"), LOYAL("small", "")), "a")
        self.assertEqual(worse(RADICAL("small", "pop_type = a"), RADICAL("small", "")), "b")

    def test_an_effect_it_cannot_rank_must_match(self):
        flag = "set_variable = { name = x value = 1 }"
        self.assertEqual(worse(GAIN(1), GAIN(2) + flag), "")
        self.assertEqual(worse(GAIN(1) + flag, GAIN(2) + flag), "a")
        self.assertEqual(worse("", "add_treasury = { value = income multiply = -1 }"), "")

    def test_operators_are_part_of_a_condition(self):
        gate = "if = {{ limit = {{ var:x {} 5 }} set_variable = y }}".format
        self.assertEqual(worse(gate("<") + GAIN(1), gate(">") + GAIN(2)), "")
        self.assertEqual(worse(gate("<") + GAIN(1), gate("<") + GAIN(2)), "a")

    def test_a_gamble(self):
        gamble = f"random_list = {{ 60 = {{ {GAIN(3)} }} 40 = {{ {GAIN(1)} }} }}"
        self.assertEqual(worse(gamble, GAIN(2)), "")
        self.assertEqual(worse(gamble, GAIN(3)), "a")
        self.assertEqual(worse(gamble, GAIN(1)), "b")
        half = f"random_list = {{ 50 = {{ {GAIN(3)} }} 50 = {{ custom_tooltip = nothing }} }}"
        self.assertEqual(worse(half, GAIN(1)), "")

    def test_modifiers(self):
        self.assertEqual(worse(MOD("good_1", "long"), MOD("good_2", "long")), "a")
        self.assertEqual(worse(MOD("good_2", "short"), MOD("good_1", "long")), "")
        self.assertEqual(worse(MOD("bad_1", "short"), MOD("bad_1", "long")), "b")
        self.assertEqual(worse(MOD("bad_1", "long"), ""), "a")
        self.assertEqual(worse(MOD("unranked", "long"), GAIN(1)), "")
        self.assertEqual(worse(MOD("tested", "long"), GAIN(1)), "")

    def test_only_an_option_offered_whenever_the_other_is(self):
        gate = "trigger = { has_law = law_type:x }"
        self.assertEqual(worse(GAIN(1), gate + GAIN(2)), "")
        self.assertEqual(worse(gate + GAIN(1), GAIN(2)), "a")
        self.assertEqual(worse(gate + GAIN(1), gate + GAIN(2)), "a")

    def test_scopes_are_kept_apart(self):
        here = "change_relations = {{ country = scope:{} value = {} }}".format
        self.assertEqual(worse(here("x", -20), ""), "a")
        self.assertEqual(worse(here("x", -20) + here("y", 20), ""), "")

    def test_hidden_events_are_skipped(self):
        self.assertEqual(worse(GAIN(1), GAIN(2), head="hidden = yes"), "")

    def test_tag_suppresses_and_goes_stale(self):
        tag = "\n# REVIEWED 2026-12-29 (dominated_option): a refusal\n"
        flags, stale = scan(GAIN(1) + tag, GAIN(2))
        self.assertEqual([f.exemption["rationale"] for f in flags], ["a refusal"])
        self.assertEqual(stale, [])
        flags, stale = scan(GAIN(2) + tag, GAIN(2))
        self.assertEqual((len(flags), len(stale)), (0, 1))


if __name__ == "__main__":
    unittest.main()
