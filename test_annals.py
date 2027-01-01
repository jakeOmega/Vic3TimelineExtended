"""Events from little-known laws and acts, in every start and in the 1946 one (docs/systems/mod_systems/annals.md)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
START = ROOT / "companions" / "late_start_1946"
PARTS = ("events", "common/on_actions", "common/scripted_effects", "common/scripted_triggers", "common/script_values", "common/static_modifiers")
# The harvest comes of an answer, and the other two of what another country or the vote of 1946 began
ANSWERS = {"te_annals.5", "te_annals.6", "te_annals46.2", "te_annals46.6", "te_annals46.7", "te_annals46.12"}


def read(path: Path) -> str:
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def files(mod: Path) -> dict[str, str]:
    return {part: "\n".join(read(p) for p in sorted((mod / part).glob("*te_annals*.txt"))) for part in PARTS}


def top(text: str) -> dict[str, str]:
    return {m[1]: m[2] for m in re.finditer(r"^([\w.]+) = \{\n(.*?)^\}", text, re.M | re.S)}


def options(event: str) -> list[str]:
    return re.findall(r"^\toption = \{\n(.*?)^\t\}", event, re.M | re.S)


def english(mod: Path) -> dict[str, str]:
    loc = {}
    for path in (mod / "localization/english").rglob("*.yml"):
        loc |= dict(re.findall(r'^ ([\w.]+):\d* "(.*)"', path.read_text(encoding="utf-8-sig"), re.M))
    return loc


class AnnalsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mods = [(ROOT, files(ROOT)), (START, files(START))]
        cls.events = {name: body for _, text in cls.mods for name, body in top(text["events"]).items()}
        cls.all = "\n".join(part for _, text in cls.mods for part in text.values())

    def test_each_is_sent(self):
        sent = set(re.findall(r"\bid = (te_annals\w*\.\d+)", self.all)) | set(re.findall(r"EVENT = (te_annals\w*\.\d+)", self.all))
        self.assertEqual(set(self.events), sent)

    def test_what_is_sent_by_a_pulse_is_counted_and_only_for_players(self):
        """Two a campaign: every event that a pulse sends takes its place first, in the same block, under a test for room."""
        seen = set()
        for _, text in self.mods:
            pulse = text["common/on_actions"]
            for found in re.finditer(r"id = (te_annals\w*\.\d+)", pulse):
                if found[1] in ANSWERS:
                    continue
                seen.add(found[1])
                before = pulse[:found.start()].rstrip()
                self.assertRegex(before[-160:], r"te_annals_take = \{ IDEA = \w+ \}\s*trigger_event = \{$", found[1])
        self.assertEqual(set(self.events) - ANSWERS, seen)
        triggers = top(self.mods[0][1]["common/scripted_triggers"])
        self.assertIn("is_player = yes", triggers["te_annals_has_room"])
        self.assertIn("NOT = { var:te_annals_count ?= 2 }", triggers["te_annals_has_room"])
        self.assertIn("te_annals_has_room = yes", triggers["te_annals_ready"])
        taken = re.findall(r"te_annals_take = \{ IDEA = (\w+) \}", self.all)
        asked = set(re.findall(r"has_variable = te_annals_had_(\w+)", self.all))
        self.assertEqual(asked - {"rolls"}, set(taken) - {"rolls"}, "each idea is asked about before it is taken")

    def test_the_same_idea_has_one_name_in_both(self):
        """So that Britain, asked about peanuts in 1947, isn't asked again by the general event."""
        general = set(re.findall(r"IDEA = (\w+)", self.mods[0][1]["common/on_actions"]))
        dated = set(re.findall(r"IDEA = (\w+)", self.mods[1][1]["common/on_actions"]))
        self.assertLess({"childless", "burden", "clergy", "groundnuts"}, general)
        self.assertEqual({"childless", "burden", "clergy", "groundnuts"}, general & dated)

    def test_every_event_has_a_picture_a_default_and_real_choices(self):
        for name, body in self.events.items():
            with self.subTest(name):
                found = options(body)
                self.assertEqual(1, body.count("event_image = {"))
                self.assertEqual(1, sum("default_option = yes" in o for o in found))
                self.assertNotIn("\n\t\ttrigger = {", found[0])
                if name == "te_annals46.7":     # it only tells
                    self.assertEqual(1, len(found))
                    continue
                self.assertGreaterEqual(len(found), 2)
                for option in found:            # somebody is always cross, or somebody pays
                    self.assertRegex(option, r"negative_modifier|multiply = -|value = -|add_radicals", name)

    def test_an_event_waits_for_what_its_text_says(self):
        ours = top(self.mods[1][1]["common/scripted_triggers"])
        # The first Republic of Indonesia was in Java: the Dutch held Ambon
        self.assertRegex(ours["te_annals46_can_moluccans"], r"c:IDN \?= \{[^}]*any_scope_state = \{ state_region = s:STATE_MOLUCCAS")
        self.assertIn("te_late_start_NEP_king_tribhuvan_shah", ours["te_annals46_can_embassy"])
        self.assertIn("law_universal_suffrage", ours["te_annals46_can_men_vote"])
        # Aachen, across the road from Moresnet, is in North Rhine
        self.assertIn("s:STATE_NORTH_RHINE", top(self.mods[0][1]["common/scripted_triggers"])["te_annals_can_moresnet"])
        promise = "te_annals46_home_rule_promised"
        self.assertIn(f"set_variable = {promise}", self.events["te_annals46.4"])
        self.assertIn(f"remove_variable = {promise}", self.mods[1][1]["common/on_actions"])

    def test_texts_and_modifiers(self):
        for mod, text in self.mods:
            loc = english(mod)
            ours = top(text["common/static_modifiers"])
            self.assertEqual(set(ours), set(re.findall(r"add_modifier = \{ name = (te_annals\w+)", "\n".join(text.values()))))
            used = {k for m in ours for k in (m, f"{m}_desc")}
            script = re.sub(r"variable = \{ name = \w+", "", text["events"] + text["common/scripted_effects"])
            used |= set(re.findall(r"\b(?:title|desc|flavor|name|text|custom_tooltip) = (te_annals[\w.]+)", script))
            self.assertEqual(set(), {k for k in used if k not in loc})
            self.assertEqual(set(), {k for k in loc if k.startswith("te_annals") and k not in used and "." not in k})
            self.assertEqual(set(), {k for k in loc if re.match(r"te_annals\w*\.\d+\.", k) and k not in used})

    def test_greenland_changes_hands_only_if_it_was_to_be_bought(self):
        sale = next(o for o in options(self.events["te_annals46.6"]) if "set_state_owner" in o)
        self.assertIn("trigger = { global_var:te_annals46_greenland ?= 1 }", sale)
        for option in options(self.events["te_annals46.6"]):
            self.assertIn("te_ls_tell = { TAG = USA EVENT = te_annals46.7", option)


if __name__ == "__main__":
    unittest.main()
