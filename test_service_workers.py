"""Service Workers, the ninth interest group (docs/systems/mod_systems/service_workers.md): off by default, and kept out of
a game whose rule is off by both of its locks."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GROUP = "ig_te_service_workers"


def read(path):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    return "\n".join(line.split("#", 1)[0] for line in text.splitlines())


def block(text, key):
    """The body of the first `key = { }` in text."""
    start = re.search(rf"(?<!\w){re.escape(key)}\s*=\s*{{", text).end()
    depth, at = 1, start
    while depth:
        depth += {"{": 1, "}": -1}.get(text[at], 0)
        at += 1
    return text[start:at - 1]


class ServiceWorkersTest(unittest.TestCase):
    group = block(read("common/interest_groups/zz_te_service_workers.txt"), GROUP)

    def test_the_rule_is_off_and_one_trigger_reads_it(self):
        rule = block(read("common/game_rules/extra_game_rules.txt"), "te_service_workers_rule")
        self.assertIn("default = te_service_workers_disabled", rule)
        switch = block(read("common/scripted_triggers/te_service_workers_triggers.txt"), "te_service_workers_on")
        self.assertEqual(switch.split(), "has_game_rule = te_service_workers_enabled".split())

    def test_both_locks_read_the_switch(self):
        self.assertEqual(block(self.group, "enable").split(), "te_service_workers_on = yes".split())
        self.assertTrue(" ".join(block(self.group, "pop_potential").split()).startswith("owner = { te_service_workers_on = yes }"))

    def test_a_group_without_a_party_joins_one_as_the_engine_would_allow(self):
        join = " ".join(block(read("common/scripted_effects/te_service_workers_effects.txt"), "te_service_workers_join_party").split())
        self.assertIn("te_service_workers_can_have_party = yes ig:ig_te_service_workers ?= { has_party = no }", join)
        self.assertIn("add_ig_to_party = scope:te_sw_joiner", join)
        pulse = " ".join(block(read("common/on_actions/te_service_workers_on_actions.txt"), "te_service_workers_check").split())
        on = pulse[pulse.index("limit = { te_service_workers_on = yes }"):]
        self.assertIn("te_service_workers_join_party = yes", on)
        self.assertEqual(pulse.count("te_service_workers_join_party"), 1)
        # Asked once, then left alone for three months; and no government before the party is really its own
        self.assertIn("limit = { has_variable = te_sw_party_wait }", join)
        self.assertLess(join.index("has_variable = te_sw_party_wait"), join.index("add_ig_to_party"))
        self.assertNotIn("add_ruling_interest_group", join)
        follow = " ".join(block(read("common/scripted_effects/te_service_workers_effects.txt"), "te_service_workers_follow_party").split())
        self.assertLess(follow.index("party ?= { any_member = { is_in_government = yes"), follow.index("add_ruling_interest_group"))
        values = read("common/script_values/te_service_workers_values.txt")
        self.assertIn("multiply = 0.03", block(values, "te_sw_party_people"))

    def test_the_index_follows_vanillas(self):
        import vanilla_parsed
        groups = vanilla_parsed.load_tables({"Interest Groups": "interest_groups"}, str(ROOT / "vanilla_parsed"))["Interest Groups"]
        taken = {int(re.search(r"\d+", str(body[1]["index"] if isinstance(body, (list, tuple)) else body["index"])).group()) for body in groups.values()}
        self.assertEqual(taken, set(range(8)))
        self.assertEqual(re.search(r"\bindex = (\d+)", self.group).group(1), "8")

    def test_what_the_engine_looks_up_by_name_is_there(self):
        loc = "".join(path.read_text(encoding="utf-8-sig") for path in (ROOT / "localization" / "english").glob("*.yml"))
        types = read("common/modifier_type_definitions/te_service_workers_modifier_types.txt")
        for suffix in ("approval_add", "pol_str_mult", "pop_attraction_mult"):
            self.assertIn(f"interest_group_{GROUP}_{suffix} = {{", types)
            self.assertIn(f" interest_group_{GROUP}_{suffix}:", loc)
        for key in (GROUP, f"{GROUP}_desc", f"{GROUP}_only_icon", *set(re.findall(r'desc = "(te_sw_\w+)"', self.group))):
            self.assertIn(f" {key}:", loc)


if __name__ == "__main__":
    unittest.main()
