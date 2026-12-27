"""The Vietnam chain of the 1946 start (companions/late_start_1946/docs/vietnam_method.md): wiring, text and the map cut."""
from __future__ import annotations

import csv
import re
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parent / "companions" / "late_start_1946"
SCRIPT = (
    "events/te_vietnam_events.txt",
    "common/scripted_effects/te_vietnam_effects.txt",
    "common/scripted_triggers/te_vietnam_triggers.txt",
    "common/script_values/te_vietnam_values.txt",
    "common/scripted_buttons/te_vietnam_buttons.txt",
    "common/journal_entries/te_vietnam_entries.txt",
    "common/diplomatic_plays/te_vietnam_war_play.txt",
    "common/war_goal_types/te_vietnam_war_goals.txt",
    "common/static_modifiers/te_vietnam_modifiers.txt",
    "common/dynamic_country_names/te_vietnam_country_names.txt",
    "common/character_templates/te_vietnam_characters.txt",
    "common/on_actions/zz_te_vietnam_on_actions.txt",
)
REASONS = {1, 2, 3, 4, 5, 6, 7}


def block(text: str, name: str) -> str:
    """The top-level entry NAME, braces included."""
    start = re.search(rf"^{re.escape(name)} = {{", text, re.M).start()
    return text[start:text.index("\n}", start)]


class VietnamTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {p: re.sub(r"#.*", "", (MOD / p).read_text(encoding="utf-8-sig")) for p in SCRIPT}
        cls.all = "\n".join(cls.files.values())
        cls.events = cls.files["events/te_vietnam_events.txt"]
        cls.effects = cls.files["common/scripted_effects/te_vietnam_effects.txt"]
        cls.entries = cls.files["common/journal_entries/te_vietnam_entries.txt"]
        loc = (MOD / "localization/english/te_late_start_vietnam_l_english.yml").read_text(encoding="utf-8-sig")
        cls.keys = set(re.findall(r"^ ([\w.]+):\d", loc, re.M))

    def test_braces_and_marks(self):
        for path, text in self.files.items():
            self.assertEqual(text.count("{"), text.count("}"), path)
            raw = (MOD / path).read_bytes()
            self.assertEqual(1, raw.count(b"\xef\xbb\xbf"), path)

    def test_every_event_is_sent_and_every_sent_event_exists(self):
        events = set(re.findall(r"^(te_vietnam\.\d+) = {", self.events, re.M))
        self.assertEqual(events, set(re.findall(r"\bid = (te_vietnam\.\d+)", self.all)))

    def test_every_event_leaves_a_choice(self):
        for name in re.findall(r"^(te_vietnam\.\d+) = {", self.events, re.M):
            body = block(self.events, name)
            options = body.split("\toption = {")[1:]
            always = [o for o in options if "\n\t\ttrigger = {" not in o]
            # Two options with opposite triggers are one that is always there
            tests = re.findall(r"\n\t\ttrigger = { (.+) }\n", body)
            pairs = sum(f"NOT = {{ {test} }}" in tests for test in tests)
            self.assertGreaterEqual(len(always) + pairs, 2, name)
            self.assertEqual(1, body.count("default_option = yes"), name)
            for option in options:
                self.assertGreater(int(re.search(r"base = (\d+)", option)[1]), 0, name)

    def test_every_text_exists(self):
        wanted = set(re.findall(r"\b(?:title|desc|flavor|name|adjective|custom_tooltip|text|conclusion_desc|first_name|last_name)"
                                r" = ((?:je_)?te_vietnam[\w.]*)(?![\w.$])", self.all))
        variables = set(re.findall(r"variable = {\s*name = (\w+)", self.all))
        wanted = {key for key in wanted if key not in variables and not key.endswith("_")}
        for path, suffixes in (("common/static_modifiers/te_vietnam_modifiers.txt", ("", "_desc")),
                               ("common/journal_entries/te_vietnam_entries.txt", ("", "_reason"))):
            for name in re.findall(r"^(\w+) = {", self.files[path], re.M):
                wanted |= {name + suffix for suffix in suffixes}
        for goal in re.findall(r"^(\w+) = {", self.files["common/war_goal_types/te_vietnam_war_goals.txt"], re.M):
            wanted |= {f"war_goal_{goal}{suffix}" for suffix in ("", "_desc", "_sway_desc", "_type_desc", "_type_name")}
        wanted |= {f"te_vietnam_tt_{way}_{by}" for way, by in re.findall(r"te_vietnam_talks_(up|down) = { BY = (\d+)", self.all)}
        wanted |= {"dp_te_vietnam_war", "dp_te_vietnam_war_desc", "te_vietnam_war_name"}
        self.assertEqual(set(), wanted - self.keys)

    def test_no_text_is_unused(self):
        used = set(re.findall(r"(?:je_)?te_vietnam[\w.]*", self.all))
        plain = {k for k in self.keys if k.startswith("te_vietnam_") and not re.search(r"_(up|down)_\d+$|_desc$", k)}
        self.assertEqual(set(), plain - used)

    def test_every_effect_trigger_and_value_called_exists(self):
        names = set()
        for path in SCRIPT[1:4]:
            names |= set(re.findall(r"^(te_vietnam_\w+) = {", self.files[path], re.M))
        called = set(re.findall(r"\b(te_vietnam_\w+) = (?:yes|no|{ [A-Z]+ =)", self.all))
        self.assertEqual(set(), called - names)
        agreed = set(re.findall(r"te_vietnam_agree = { REASON = (\d)", self.events))
        self.assertEqual({f"te_vietnam_carry_out_{n}" for n in agreed}, {n for n in names if re.search(r"carry_out_\d", n)})

    def test_every_global_read_is_written(self):
        written = set(re.findall(r"set_global_variable = (?:{ name = )?(te_vietnam_\w+)", self.all))
        read = set(re.findall(r"(?:global_var:|has_global_variable = )(te_vietnam_\w+)", self.all))
        self.assertEqual(set(), read - written)

    def test_every_news_and_ending_is_known_to_the_entries(self):
        news = set(re.findall(r"te_vietnam_tell = { NEWS = (\d+)", self.all))
        shown = set(re.findall(r"te_vietnam_news \?= (\d+)", self.entries)) | {"20"}  # 20, the outbreak, is the plain text
        self.assertEqual(set(), news - shown)
        closed = {int(n) for n in re.findall(r"REASON = (\d)", self.effects + self.events)}
        self.assertEqual(REASONS, closed)
        for name in ("je_te_vietnam_talks", "je_te_vietnam_war"):
            entry = block(self.entries, name)
            shown_ends = set(re.findall(r"te_vietnam_end \?= (\d)", entry))
            hidden = set(re.findall(r"te_vietnam_end = (\d)", entry))
            self.assertEqual(shown_ends, hidden, name)

    def test_the_line_is_the_17th_parallel(self):
        with (MOD / "data" / "province_centers.csv").open(encoding="utf-8") as f:
            latitude = {row["province"]: float(row["lat"]) for row in csv.DictReader(f)}
        with (MOD / "common/scripted_effects/te_vietnam_effects.txt").open(encoding="utf-8-sig") as f:
            south = set(re.search(r"s:STATE_ANNAM = {\s*set_owner_of_provinces = {[^}]*provinces = { ([^}]*) }", f.read())[1].split())
        annam = set("x7A5ACC xE63DDE xEEB5DD x307020 x9E5CF8 x0BE805 xF22C8B x2A870A x3070A0 x5109BC xB070A0 xC08B17 xC46194 "
                    "xEDBFB1 xFAB663 xA01EF1 xEF3060".split())
        self.assertEqual({p for p in annam if latitude[p] < 17}, south)

    def test_neither_side_can_back_down_of_the_war(self):
        """In the twenty-fourth test game Hanoi's AI did while the play ran, and French terms were enforced without a war."""
        self.assertRegex(block(self.effects, "te_vietnam_open_play"),
                         r"type = dp_te_vietnam_war[\s\S]*trigger_event = { id = te_late_start\.32 days = 1 }")

    def test_an_armistice_stops_the_war(self):
        self.assertIn("te_vietnam_stop_war = yes", block(self.effects, "te_vietnam_agree"))
        self.assertIn("end_play = yes", block(self.effects, "te_vietnam_stop_war"))
        self.assertIn("te_vietnam_drop_goals = yes", block(self.effects, "te_vietnam_wind_down"))

    def test_france_keeps_indochina_until_the_question_is_closed(self):
        text = (MOD / "common/scripted_triggers/te_start_date_triggers.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(block(text, "te_awaits_scripted_settlement"), r"c:INC \?= this[\s\S]*te_vietnam_end")


if __name__ == "__main__":
    unittest.main()
