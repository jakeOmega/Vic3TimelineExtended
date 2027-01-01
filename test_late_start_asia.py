"""Asia in the 1946 start (companions/late_start_1946, te_asia46): Japan's occupation, Kashmir and Hyderabad, and Malaya. Every
event is sent and has its text, every figure in a tooltip is the script's, and the contests end about where they did."""
import importlib.util
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"
KEY = r"(?:je_|dp_|war_goal_)?te_asia46_\w+"
HIDDEN = {"te_asia46.16", "te_asia46.34", "te_asia46.61"}


def read(path: Path) -> str:
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def blocks(text: str) -> dict[str, str]:
    return {m[1]: m[0] for m in re.finditer(r"^([\w.]+) = \{\n.*?^\}", text, re.M | re.S)}


def options(event: str) -> list[str]:
    return re.findall(r"\n\toption = \{\n(.*?)\n\t\}", event, re.S)


def load_map() -> dict:
    spec = importlib.util.spec_from_file_location("late_start_asia_map", MOD / "tools" / "build_map.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module      # dataclasses look their module up
    spec.loader.exec_module(module)
    return module.load_vanilla()


class AsiaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {p.relative_to(MOD).as_posix(): read(p) for p in (MOD / "common").glob("*/*te_asia46*.txt")}
        cls.event_text = "\n".join(read(p) for p in sorted((MOD / "events").glob("te_asia46*.txt")))
        cls.events = blocks(cls.event_text)
        cls.effects = blocks(cls.of("scripted_effects"))
        cls.triggers = blocks(cls.of("scripted_triggers"))
        cls.script = "\n".join([*cls.files.values(), cls.event_text])
        loc = (MOD / "localization/english/te_asia46_l_english.yml").read_text(encoding="utf-8-sig")
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"(?: # REVIEWED .*)?$', loc, re.M))
        cls.loc_lines = len(loc.strip().split("\n")) - 1

    @classmethod
    def of(cls, kind: str) -> str:
        return "\n".join(t for name, t in cls.files.items() if name.startswith(f"common/{kind}/"))

    def test_every_event_is_sent(self):
        sent = set(re.findall(r"\b(?:id|EVENT) = (te_asia46\.\d+)", self.script))
        self.assertEqual(set(self.events), sent)

    def test_every_effect_and_trigger_called_exists_and_gets_its_arguments(self):
        known = self.effects | self.triggers
        for name, block in known.items():
            wanted = set(re.findall(r"\$(\w+)\$", block))
            calls = re.findall(rf"[\t ]{name} = (yes|no|\{{[^{{}}]*\}})", self.script)
            self.assertTrue(calls, f"nothing calls {name}")
            for given in calls:
                self.assertEqual(wanted, set(re.findall(r"(\w+) = ", given)), f"{name}: {given}")
        called = set(re.findall(r"\b(te_asia46_\w+) = (?:yes|no\b|\{ [A-Z]+ = )", self.script))
        self.assertEqual(set(), called - set(known))

    def test_every_text_exists_and_is_used(self):
        self.assertEqual(self.loc_lines, len(self.loc), "a line of the file is no entry, or a key is there twice")
        wanted = set(re.findall(rf"\b(?:title|desc|flavor|custom_tooltip|text|conclusion_desc|first_name|last_name)"
                                rf" = \"?(te_asia46\.[\w.]+|{KEY})\"?(?![\w.])", self.script))
        wanted |= set(re.findall(r"\bname = \"?(te_asia46\.\d+\.\w+|te_asia46_\w+_(?:button|bar)|te_asia46_kashmir_war_name"
                                 r"|te_asia46_treaty_\w+|te_asia46_(?:malay_regiment|nizams_army))\b", self.script))
        wanted |= {name for entry in blocks(self.of("journal_entries")) for name in (entry, f"{entry}_reason")}
        wanted |= {name for modifier in blocks(self.of("static_modifiers")) for name in (modifier, f"{modifier}_desc")}
        play, goal = "dp_te_asia46_kashmir_war", "war_goal_te_asia46_all_kashmir"
        wanted |= {play, f"{play}_desc", goal, *(f"{goal}_{end}" for end in ("desc", "sway_desc", "type_name", "type_desc"))}
        wanted |= {"MLY", "MLY_ADJ"}
        self.assertEqual(wanted, set(self.loc))

    def test_modifiers_and_variables_are_used(self):
        added = set(re.findall(r"add_modifier = \{ name = (te_asia46_\w+) months = \d+ \}", self.script))
        self.assertEqual(set(blocks(self.of("static_modifiers"))), added)
        put = set(re.findall(r"set_global_variable = (?:\{ name = )?(te_asia46_\w+)", self.script))
        got = set(re.findall(r"(?:global_var:|has_global_variable = |NAME = |VALUE = )(te_asia46_\w+)", self.script))
        got |= set(re.findall(r"GetGlobalVariable\('(te_asia46_\w+)'\)", self.script))
        got -= set(blocks(self.of("static_modifiers")))
        sent = {name for name in put | got if name.startswith("te_asia46_sent_")}
        self.assertEqual(set(), got - put - sent - {"te_asia46_kashmir_"})
        # Kept for a later chain, or for the log
        self.assertLessEqual(put - got - sent, {"te_asia46_constitution", "te_asia46_malaya_form"})

    def test_an_event_leaves_a_choice(self):
        for name, event in self.events.items():
            found = options(event)
            if name in HIDDEN:
                self.assertEqual([], found)
                continue
            # A country that has signed Renunciation of War gave the choice of war away itself
            free = [o for o in found if not re.search(r"^\t\ttrigger = (?!\{ te_has_renounced_plays = no \})", o, re.M)]
            self.assertGreaterEqual(len(free), 2, name)
            self.assertEqual(len(found), event.count("ai_chance = {"), name)
            self.assertEqual(1, event.count("default_option = yes"), name)
            self.assertIn("event_image = {", event, name)
            for option in found:
                body = re.sub(r"\t\t(?:name = .*|default_option = yes|trigger = .*|ai_chance = .*)", "", option)
                self.assertTrue(body.strip(), f"{name}: an option does nothing")

    def test_the_first_answer_is_history_and_the_ai_prefers_it(self):
        """Where a government had one clear answer. The others weigh their choices about evenly."""
        open_ones = {f"te_asia46.{n}" for n in (6, 14, 15, 18, 22, 28, 31, 32, 33, 42, 43, 44, 45, 52, 55, 58, 59, 60)}
        for name, event in self.events.items():
            if name in HIDDEN | open_ones:
                continue
            weights = [int(re.search(r"base = (-?\d+)", o)[1]) for o in options(event)]
            self.assertEqual(20, weights[0], name)
            self.assertGreaterEqual(weights[0], 1.5 * max(weights[1:]), name)

    def test_kashmir_is_cut_into_provinces_of_kashmir(self):
        lines = [set(m.split()) for m in re.findall(r"provinces = \{ ([^}]+) \}", self.effects["te_asia46_kashmir_draw_line"])]
        self.assertEqual(3, len(lines))
        badly, well, usual = lines
        self.assertTrue(well < usual < badly)
        kashmir = load_map()["KASHMIR"]
        whole = {p.upper() for part in kashmir["parts"] for p in part["provinces"]}
        self.assertLess({p.upper() for p in badly}, whole)

    def test_tooltips_give_the_scripts_figures(self):
        month = self.effects["te_asia46_kashmir_contest_month"]
        self.assertEqual(["-0.0003", "-0.0006"], re.findall(r"multiply = (-0\.\d+)", month))
        self.assertIn("0.03%", self.loc["te_asia46_tt_india_effort_up"])
        self.assertIn("0.06%", self.loc["te_asia46_tt_pakistan_effort_up"])
        self.assertEqual(["-0.0001", "-0.0005"], re.findall(r"multiply = (-0\.\d+)", self.effects["te_asia46_emergency_month"]))
        self.assertIn("0.01%", self.loc["te_asia46_tt_malaya_effort_up"])
        self.assertIn("0.05%", self.loc["te_asia46_tt_malaya_effort_up"])
        self.assertIn("60 = { te_asia46_kashmir_close = { RESULT = 5 } }", self.effects["te_asia46_kashmir_votes"])
        self.assertIn("Pakistan's chance is 60%", self.loc["te_asia46_tt_vote_in_a_year"])
        for shot in (70, 20, 40):
            self.assertRegex(self.events["te_asia46.26"], rf"{shot} = \{{ trigger_event = \{{ id = te_asia46\.27 ")
            self.assertIn(f"{shot}%", self.loc[f"te_asia46_tt_garden_{shot}"])

    def test_the_contests_end_about_where_they_did(self):
        """The real answers, month by month, by the same sums as the script values."""
        values = blocks(self.of("script_values"))
        self.assertIn("multiply = 2", values["te_asia46_kashmir_change"])
        hold, month = 45.0, 10          # October 1947: India 3, Pakistan 2, and Pakistan's own battalions from May 1948
        for n in range(15):
            hold += (3 - (2 if n < 7 else 3)) * 2 * (0.5 if month in (11, 12, 1, 2) else 1)
            month = month % 12 + 1
        self.assertTrue(35 <= hold < 75, hold)
        self.assertEqual(["1", "0.5", "0.5", "0.5", "1"], re.findall(r"add = ([\d.]+)", values["te_asia46_malaya_change"]))
        hold, low = 40.0, 40.0          # June 1948, two steps of effort throughout
        for n in range(12 * 13):
            year = 1948.5 + n / 12
            hold += -2 + 2 - (year >= 1949.8) - 0.5 * (year >= 1949) + (year >= 1950.4) + 0.5 * (year >= 1951.8) \
                + 0.5 * (year >= 1952.4) + 0.5 * (year >= 1955.6) + (year >= 1960)
            low = min(low, hold)
            if hold >= 95:
                break
        self.assertGreater(low, 15)
        self.assertTrue(1955 <= year <= 1961, (year, low))

    def test_japan_keeps_to_its_own_trade_centers(self):
        """The main mod's rule for new countries looks a week after independence (te_new_trade.1)."""
        free = self.effects["te_asia46_free_japan"]
        skip = re.search(r"set_variable = \{ name = te_nct_skip value = yes days = (\d+) \}", free)
        self.assertIsNotNone(skip)
        self.assertGreater(int(skip[1]), 8)
        self.assertLess(skip.start(), free.index("make_independent = yes"))
        self.assertIn("NOT = { has_variable = te_nct_skip }", read(REPO / "common/scripted_triggers/te_new_trade_triggers.txt"))

    def test_templates_and_states_exist(self):
        templates = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/character_templates").glob("*.txt"))
        for name in set(re.findall(r"\bte_late_start_(?:JAP|HND|PAK)_\w+|te_asia46_(?:HYD|MLY)_\w+", self.script)):
            self.assertRegex(templates, rf"(?m)^{name} = {{")
        states = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/states").glob("*.txt"))
        for name, tag in {("STATE_KASHMIR", "HND"), ("STATE_HYDERABAD", "HND"), ("STATE_MALAYA", "GBR")}:
            self.assertRegex(states, rf"s:{name} = \{{\s+create_state = \{{\s+country = c:{tag}\b")

    def test_braces_match(self):
        for name, text in self.files.items():
            self.assertEqual(text.count("{"), text.count("}"), name)
        self.assertEqual(self.event_text.count("{"), self.event_text.count("}"))


if __name__ == "__main__":
    unittest.main()
