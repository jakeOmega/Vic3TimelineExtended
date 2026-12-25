"""The Middle East and Africa from 1946 to 1962 in the 1946 start (companions/late_start_1946, te_meaf46): every event can
be sent and answered, has its text, and names what exists."""
import re
import unittest
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"
NEW_COUNTRY = "GHA"


def read(path: Path) -> str:
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def blocks(text: str) -> dict[str, str]:
    return {m[1]: m[0] for m in re.finditer(r"^([\w.]+) = \{\n.*?^\}", text, re.M | re.S)}


def options(event: str) -> list[str]:
    return re.findall(r"\n\toption = \{\n(.*?)\n\t\}", event, re.S)


class MiddleEastAfricaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {p.parent.name: read(p) for p in (MOD / "common").rglob("*te_meaf46*.txt")}
        cls.events = blocks("\n".join(read(p) for p in sorted((MOD / "events").glob("te_meaf46_*.txt"))))
        cls.visible = {name: event for name, event in cls.events.items() if "hidden = yes" not in event}
        cls.effects = blocks(cls.files["scripted_effects"])
        cls.triggers = blocks(cls.files["scripted_triggers"])
        cls.modifiers = blocks(cls.files["static_modifiers"])
        cls.script = "\n".join([*cls.files.values(), *cls.events.values()])
        loc = (MOD / "localization" / "english" / "te_meaf46_l_english.yml").read_text(encoding="utf-8-sig")
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"(?: # REVIEWED .*)?$', loc, re.M))
        cls.loc_lines = sum(1 for line in loc.split("\n")[1:] if line.strip() and not line.startswith(" #"))

    def test_every_event_is_sent(self):
        sent = set(re.findall(r"\b(?:id|EVENT) = (te_meaf46\.\d+)", self.script))
        self.assertEqual(set(self.events), sent)

    def test_every_timed_event_goes_out_once(self):
        """`te_meaf46_send` marks event N as sent, and the monthly pulse looks for that mark before it calls it."""
        for number, event in re.findall(r"te_meaf46_send = \{\s*N = (\d+)\s+EVENT = te_meaf46\.(\d+)", self.script):
            self.assertEqual(number, event)
            if number not in ("84", "127"):  # sent as Kenya's emergency or Algeria's war ends, which happens once
                self.assertIn(f"NOT = {{ has_global_variable = te_meaf46_sent_{number} }}", self.script, number)

    def test_every_effect_and_trigger_called_exists_and_gets_its_arguments(self):
        known = self.effects | self.triggers
        everywhere = self.script + read(MOD / "common/scripted_triggers/te_start_date_triggers.txt")
        for name, block in known.items():
            wanted = set(re.findall(r"\$(\w+)\$", block))
            for given in re.findall(rf"[ \t]{name} = (yes|no|\{{[^{{}}]*\}})", self.script):
                self.assertEqual(wanted, set(re.findall(r"(\w+) = ", given)), f"{name}: {given}")
            self.assertRegex(everywhere, rf"\s{name} = (?:yes|no|\{{\s+[A-Z])", f"nothing calls {name}")
        called = set(re.findall(r"\b(te_meaf46_\w+) = (?:yes|no\b|\{\s+[A-Z][A-Z_]* = )", self.script))
        self.assertEqual(set(), called - set(known))

    def test_every_text_exists_and_is_used(self):
        self.assertEqual(self.loc_lines, len(self.loc), "a line of the file is no entry, or a key is there twice")
        wanted = set(re.findall(r"\b(?:title|desc|flavor|custom_tooltip|text|header|conclusion_desc|first_name|last_name"
                                r'|adjective|name) = "?((?:je_)?te_meaf46[\w.]*)', self.script))
        wanted -= set(re.findall(r"variable = \{\s*name = (te_meaf46_\w+)", self.script))
        wanted -= set(self.effects)
        for tag in ("GBR", "USA"):
            wanted.add(f"te_meaf46_treaty_libya_{tag}")
        for goal in blocks(self.files["war_goal_types"]):
            wanted |= {f"war_goal_{goal}{end}" for end in ("", "_desc", "_sway_desc", "_type_name", "_type_desc")}
        for play in blocks(self.files["diplomatic_plays"]):
            wanted |= {play, f"{play}_desc"}
        for entry in blocks(self.files["journal_entries"]):
            wanted |= {entry, f"{entry}_reason"}
        for modifier in self.modifiers:
            wanted |= {modifier, f"{modifier}_desc"}
        wanted |= {NEW_COUNTRY, f"{NEW_COUNTRY}_ADJ", "te_meaf46_name_gold_coast", "te_meaf46_name_gold_coast_adj"}
        wanted = {key for key in wanted if not key.endswith("$") and key != "te_meaf46_treaty_libya_"}
        self.assertEqual(set(), wanted - set(self.loc))
        self.assertEqual(set(), set(self.loc) - wanted)

    def test_every_modifier_is_given_and_exists(self):
        named = set(re.findall(r"add_modifier = \{\s*name = (te_meaf46_\w+)", self.script))
        self.assertEqual(set(self.modifiers), named)
        in_text = set(re.findall(r"GetStaticModifier\('(\w+)'\)", " ".join(self.loc.values())))
        self.assertEqual(set(), in_text - set(self.modifiers))

    def test_every_question_can_be_answered_at_any_time(self):
        """One choice at least is there however the campaign went, and an event has more than one."""
        for name, event in self.visible.items():
            choices = options(event)
            free = [o for o in choices if not re.search(r"^\t\ttrigger = ", o, re.M)]
            self.assertGreaterEqual(len(choices), 2, name)
            self.assertGreaterEqual(len(free), 1, name)
            self.assertEqual(len(choices), event.count("ai_chance = {"), name)
            default = [o for o in choices if "default_option = yes" in o]
            self.assertEqual(1, len(default), name)
            self.assertIn(default[0], free, name)

    def test_history_is_the_likeliest_answer_and_not_the_only_one(self):
        """The AI's bases, without what the game's state adds. In .6, .11, .51, .85, .95 and .127 no answer has half of them."""
        for name, event in self.visible.items():
            bases = [int(re.search(r"ai_chance = \{\s*base = (\d+)", o)[1]) for o in options(event)]
            self.assertTrue(all(base >= 1 for base in bases), name)
            self.assertLessEqual(max(bases) / sum(bases), 0.9, name)

    def test_the_ai_waits_for_the_sudan_the_gold_coast_and_the_protectorates(self):
        waits = blocks(read(MOD / "common/scripted_triggers/te_start_date_triggers.txt"))["te_awaits_scripted_settlement"]
        self.assertIn("te_meaf46_waits = yes", waits)
        for tag in ("SUD", "GHA", "MOR", "TUN"):
            self.assertIn(f"c:{tag}", self.triggers["te_meaf46_waits"])

    def test_the_main_mods_wars_of_independence_wait(self):
        """Without the hook Algeria could rise a second time, under the main mod's rules, beside the war told here."""
        hook = "te_state_awaits_scripted_settlement"
        ours = blocks(read(MOD / "common/scripted_triggers/te_start_date_triggers.txt"))[hook]
        self.assertIn("te_meaf46_state_waits = yes", ours)
        self.assertIn("te_meaf46_is_algeria = yes", self.triggers["te_meaf46_state_waits"])
        self.assertIn("always = no", blocks(read(REPO / "common/scripted_triggers/te_start_date_triggers.txt"))[hook])
        wars = blocks(read(REPO / "common/scripted_triggers/decolonization_war_triggers.txt"))
        for name in ("decol_iw_can_declare", "decol_wave_candidate"):
            self.assertIn(f"{hook} = no", wars[name])
        events = blocks(read(REPO / "events/decolonization_events.txt"))
        for name in ("decolonization_events.9", "decolonization_events.13"):
            self.assertEqual(2, events[name].count(f"{hook} = no"), f"{name}: its trigger and its pick")

    def test_algerias_war_ends_before_the_land_changes_hands(self):
        """The states' modifier is taken off, and a divided Algeria is told apart by the result, so the result comes first."""
        for name in ("te_meaf46_algeria_leaves", "te_meaf46_algeria_divided", "te_meaf46_algeria_home_rule"):
            effect = self.effects[name]
            self.assertLess(effect.index("te_meaf46_end_algeria"), effect.index("te_meaf46_found_algeria"), name)
        for modifier in ("te_meaf46_war_without_a_name", "te_meaf46_called_up"):
            self.assertIn(f"NAME = {modifier}", self.effects["te_meaf46_end_algeria"])

    def test_the_war_is_made_a_war_the_next_day(self):
        """A play that script opens in a running game stays a play: te_late_start.32 has the same remedy."""
        opened = self.effects["te_meaf46_open_play"]
        self.assertIn("create_diplomatic_play", opened)
        self.assertRegex(opened, r"id = te_meaf46\.100\s+days = 1\b")
        self.assertIn("set_war", self.events["te_meaf46.100"])

    def test_what_the_war_gave_goes_when_it_is_settled(self):
        for modifier in ("te_meaf46_no_single_command", "te_meaf46_war_of_survival"):
            self.assertIn(f"NAME = {modifier}", self.effects["te_meaf46_do_settle"])
        self.assertIn("NAME = te_meaf46_emergency", self.effects["te_meaf46_end_emergency"])

    def test_britain_promises_the_grant_before_it_founds_libya(self):
        """te_meaf46_found_libya pays the first grant only if the promise is there when it runs."""
        event = self.events["te_meaf46.52"]
        self.assertLess(event.index("name = te_meaf46_libya_grant"), event.index("te_meaf46_found_libya = yes"))

    def test_states_and_characters_exist(self):
        states = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/states").glob("*.txt"))
        for name in set(re.findall(r"\bs:(STATE_[A-Z_]+)|\bSTATE = (STATE_[A-Z_]+)", self.script)):
            self.assertIn(f"s:{''.join(name)} = {{", states)
        templates = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/character_templates").glob("*.txt"))
        for name in set(re.findall(r"te_(?:late_start|meaf46)_[A-Z]{3}_\w+", self.script)):
            self.assertRegex(templates, rf"(?m)^{name} = {{")

    def test_palestine_is_divided_whole(self):
        """The three ways to share out Israel name each province of the state once at most, and only its own."""
        states = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "map_data/state_regions").glob("*.txt")) \
            if (MOD / "map_data/state_regions").is_dir() else ""
        for effect in ("te_meaf46_draw_line", "te_meaf46_divide_palestine", "te_meaf46_small_israel"):
            provinces = re.findall(r"\bx([0-9A-F]{6})\b", self.effects[effect])
            self.assertTrue(provinces, effect)
            self.assertEqual(len(provinces), len(set(provinces)), effect)
            if "STATE_PALESTINE" in states:
                block = re.search(r"^STATE_PALESTINE = \{.*?^\}", states, re.M | re.S)[0].upper()
                self.assertEqual([], [p for p in provinces if p not in block], effect)

    def test_flavor_varies(self):
        """The style guide: no form of flavor text for more than a third of a chain."""
        from scripts.analysis.flavor_forms import classify

        forms = Counter(classify(text) for key, text in self.loc.items() if re.fullmatch(r"te_meaf46\.\d+\.f", key))
        self.assertEqual(len(self.visible), sum(forms.values()))
        self.assertLessEqual(max(forms.values()), len(self.visible) / 3, forms)

    def test_braces_match(self):
        for name, text in [*self.files.items(), *self.events.items()]:
            self.assertEqual(text.count("{"), text.count("}"), name)


if __name__ == "__main__":
    unittest.main()
