"""The owned-build probe (`event te_debug_pa_build.1`): its generated dispatchers and its hand-written steps.

The probe asks whether create_building can give a firm's own headquarters the level it creates. The engine half
can only be read in the game (docs/testing/private-actors-playtest.md, "The owned-build probe"); this holds the
script's shape: a branch a sector, the step names and arguments the dispatcher calls, literal regions drawn from
each type's preferred headquarters, and an event chain nothing but the console starts.
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_private_actors as gen  # noqa: E402

EFFECTS = Path("common/scripted_effects/te_debug_pa_build_effects.txt")
TRIGGERS = Path("common/scripted_triggers/te_debug_pa_build_triggers.txt")
VALUES = Path("common/script_values/te_debug_pa_build_values.txt")
EVENTS = Path("events/te_debug_pa_build_events.txt")
HAND = (EFFECTS, TRIGGERS, VALUES, EVENTS)

# The steps te_pa_gen_ob_types dispatches to, and the arguments its every branch passes.
STEPS = ("pick", "before", "build1", "after")
ARGS = {"HQ", "BUILD"}

_PLAN = None


def plan():
    global _PLAN
    if _PLAN is None:
        _PLAN = gen.build_plan(gen.load_state(ROOT))
    return _PLAN


def read(rel: Path) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def block(text: str, name: str) -> str:
    """The body of the top-level `name = { … }` block."""
    m = re.search(rf"^{re.escape(name)} = \{{", text, re.M)
    if not m:
        raise AssertionError(f"no {name} block")
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[m.end():i]
        i += 1


def uncommented(text: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in text.splitlines())


class DispatcherTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = read(gen.EFFECTS_OUT)
        cls.triggers = read(gen.TRIGGERS_OUT)

    @classmethod
    def tearDownClass(cls):
        global _PLAN
        _PLAN = None

    def test_a_branch_a_sector(self):
        body = block(self.effects, "te_pa_gen_ob_types")
        found = re.findall(r"is_company_type = company_type:([\w-]+) \} te_dbg_ob_\$DO\$ = \{ HQ = ([\w-]+) BUILD = (\w+) \}",
                           body)
        sectors = plan().sectors
        self.assertEqual(len(found), len(sectors))
        for (company, hq, build), s in zip(found, sectors):
            with self.subTest(company=s.company):
                self.assertEqual(company, s.company)
                self.assertEqual(hq, f"building_{s.company}")
                self.assertEqual(build, s.expand[0])

    def test_known_names_every_sector(self):
        body = block(self.triggers, "te_pa_gen_ob_known")
        self.assertEqual(re.findall(r"company_type:([\w-]+)", body), [s.company for s in plan().sectors])

    def test_regions_are_preferred_land_literals(self):
        p = plan()
        land = gen.land_state_regions(ROOT)
        self.assertIn("STATE_BANGKOK", land)
        self.assertNotIn("STATE_NORTHERN_BALTIC_SEA", land)
        self.assertTrue(p.hq_regions, "no type names a land region as a preferred headquarters")
        body = block(self.effects, "te_pa_gen_ob_build_region")
        branches = re.split(r"\n\t(?:if|else_if) = \{\n\t\tlimit = \{ is_company_type = company_type:", body)[1:]
        self.assertEqual([b.split(" ", 1)[0] for b in branches], [s.company for s in p.sectors if s.company in p.hq_regions])
        for b in branches:
            company = b.split(" ", 1)[0]
            with self.subTest(company=company):
                tested = re.findall(r"state_region = s:(\w+) \}", b)
                named = re.findall(r"levels = 1 region = (\w+) \}", b)
                self.assertEqual(tested, list(p.hq_regions[company]))
                self.assertEqual(named, tested)
                self.assertTrue(set(named) <= land)
                self.assertIn(f"type = building_{company} country = scope:te_dbg_ob_home_s", b)

    def test_region_ready_matches_the_region_branches(self):
        p = plan()
        body = block(self.triggers, "te_pa_gen_ob_region_ready")
        for line in body.strip().splitlines()[1:-1]:
            company = re.search(r"company_type:([\w-]+)", line).group(1)
            with self.subTest(company=company):
                self.assertIn(f"has_building = building_{company}", line)
                self.assertEqual(re.findall(r"s:(\w+)", line), list(p.hq_regions[company]))

    def test_regions_ignore_sea_and_unknown_names(self):
        class S:
            def __init__(self, company):
                self.company = company

        class D:
            company_types = {
                "company_x": {"preferred_headquarters": ["STATE_A", "STATE_SEA", "STATE_A"]},
                "company_y": {"preferred_headquarters": ["STATE_SEA"]},
            }

        out = gen.probe_hq_regions(D(), [S("company_x"), S("company_y")], frozenset({"STATE_A"}))
        self.assertEqual(out, {"company_x": ("STATE_A",)})


class StepsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = read(EFFECTS)

    def test_each_step_takes_exactly_the_dispatchers_arguments(self):
        # A dispatcher passes the same arguments to every kind, so each step names both (script_argument_audit).
        for step in STEPS:
            with self.subTest(step=step):
                body = uncommented(block(self.effects, f"te_dbg_ob_{step}"))
                self.assertEqual(set(re.findall(r"\$(\w+)\$", body)), ARGS)

    def test_only_known_steps_are_dispatched(self):
        used = set(re.findall(r"te_pa_gen_ob_types = \{ DO = (\w+) \}", uncommented(self.effects)))
        self.assertEqual(used, set(STEPS))

    def test_form_one_names_no_region(self):
        body = uncommented(block(self.effects, "te_dbg_ob_build1"))
        self.assertIn("type = $HQ$", body)
        self.assertNotIn("region", body)

    def test_a_skip_or_a_try_is_always_read(self):
        # Every way te_dbg_ob_start ends queues the read, so a run never stalls between cases.
        body = uncommented(block(self.effects, "te_dbg_ob_start"))
        self.assertEqual(body.count("trigger_event = { id = te_debug_pa_build.2 days ="), 3)
        self.assertNotIn("te_dbg_ob_read", body)

    def test_clear_removes_every_global_set(self):
        text = uncommented(self.effects + read(gen.EFFECTS_OUT))
        names = set()
        for name in re.findall(r"set_global_variable = \{ name = (te_dbg_ob_[\w$]+)", text):
            if "$WHEN$" in name:
                names |= {name.replace("$WHEN$", w) for w in ("b", "a")}
            elif "$WHERE$" not in name:
                names.add(name)
        names |= set(re.findall(r"WHERE = (te_dbg_ob_\w+)", text))
        names |= set(re.findall(r"name = (te_dbg_ob_\w+)\n", text))
        cleared = set(re.findall(r"remove_global_variable = (te_dbg_ob_\w+)", block(self.effects, "te_dbg_ob_clear")))
        self.assertEqual(names - cleared, set())


class EventTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = read(EVENTS)

    def test_start_is_console_only(self):
        self.assertRegex(self.events, r"(?m)^te_debug_pa_build\.1 = \{ # REVIEWED \d{4}-\d\d-\d\d: console-only ")
        firing = [p for top in ("common", "events", "gui") for p in (ROOT / top).rglob("*.txt")
                  if re.search(r"(?<!^)te_debug_pa_build\.1\b(?! = \{)", uncommented(p.read_text(
                      encoding="utf-8-sig", errors="replace")), re.M)]
        self.assertEqual(firing, [])

    def test_both_hidden_and_the_read_takes_no_trigger(self):
        for n in (1, 2):
            with self.subTest(event=n):
                body = block(self.events, f"te_debug_pa_build.{n}")
                self.assertIn("hidden = yes", body)
                self.assertIn("type = country_event", body)
        self.assertNotRegex(uncommented(block(self.events, "te_debug_pa_build.2")), r"\btrigger = \{")

    def test_the_read_is_only_queued_with_a_delay(self):
        text = uncommented(read(EFFECTS) + self.events)
        calls = re.findall(r"trigger_event = \{ id = te_debug_pa_build\.2([^}]*)\}", text)
        self.assertTrue(calls)
        for rest in calls:
            self.assertRegex(rest, r"days = [1-9]")


class FilesTest(unittest.TestCase):
    def test_one_bom_and_tabs(self):
        for rel in HAND:
            with self.subTest(file=str(rel)):
                raw = (ROOT / rel).read_bytes()
                self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
                self.assertFalse(raw[3:].startswith(b"\xef\xbb\xbf"))
                for n, line in enumerate(read(rel).splitlines(), 1):
                    self.assertFalse(line.startswith(" "), f"{rel}:{n}")


if __name__ == "__main__":
    unittest.main()
