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
