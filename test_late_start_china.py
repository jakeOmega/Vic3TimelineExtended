"""China's truce of January 1946 in the 1946 start (companions/late_start_1946, docs/china_method.md)."""
import importlib.util
import re
import subprocess
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"
NAME = "te_late_start_china"
FILES = {
    "triggers": f"common/scripted_triggers/{NAME}.txt",
    "effects": f"common/scripted_effects/{NAME}.txt",
    "values": f"common/script_values/{NAME}.txt",
    "pulse": f"common/on_actions/zz_{NAME}_on_actions.txt",
    "entries": f"common/journal_entries/{NAME}_entries.txt",
    "buttons": f"common/scripted_buttons/{NAME}.txt",
    "bars": f"common/scripted_progress_bars/{NAME}.txt",
    "plays": f"common/diplomatic_plays/{NAME}.txt",
    "goals": f"common/war_goal_types/{NAME}.txt",
    "modifiers": f"common/static_modifiers/{NAME}.txt",
    "names": f"common/dynamic_country_names/{NAME}.txt",
    "events": f"events/{NAME}_events.txt",
}


def block(text, start):
    """The braces that open at or after `start`, with what is in them."""
    first = text.index("{", start)
    depth = 0
    for i in range(first, len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if not depth:
            return text[first:i + 1]
    raise ValueError("unbalanced braces")


def estimate_china():
    spec = importlib.util.spec_from_file_location("estimate_china", MOD / "tools" / "estimate_china.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ChinaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = {k: re.sub(r"#.*", "", (MOD / p).read_text(encoding="utf-8-sig")) for k, p in FILES.items()}
        cls.all = "\n".join(cls.script.values())
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"$',
                                  (MOD / f"localization/english/{NAME}_l_english.yml").read_text(encoding="utf-8-sig"), re.M))
        cls.events = {n: block(cls.script["events"], m.start())
                      for m in re.finditer(r"^te_china_1946\.(\d+) = {", cls.script["events"], re.M) for n in [int(m[1])]}

    def defined(self, *kinds):
        return {n for k in kinds for n in re.findall(r"^(?:INJECT:)?(\w+) = {", self.script[k], re.M)}

    def test_files_have_one_bom_and_balanced_braces(self):
        for path in [*FILES.values(), f"localization/english/{NAME}_l_english.yml"]:
            raw = (MOD / path).read_bytes()
            self.assertTrue(raw.startswith(b"\xef\xbb\xbf"), path)
            self.assertEqual(1, raw.count(b"\xef\xbb\xbf"), path)
        for kind, text in self.script.items():
            self.assertEqual(text.count("{"), text.count("}"), kind)

    def test_every_event_is_sent_and_every_event_sent_exists(self):
        sent = {int(n) for n in re.findall(r"\bid = te_china_1946\.(\d+)", self.all)}
        sent |= {int(n) for n in re.findall(r"te_china_1946_(?:send|ask_other) = { ID = (\d+)", self.all)}
        self.assertEqual(set(self.events), sent)

    def test_every_effect_trigger_and_value_called_exists(self):
        called = set(re.findall(r"\b(te_china_1946_\w+) = (?:yes|no\b|{ (?:[A-Z]+ = ))", self.all))
        self.assertEqual(set(), called - self.defined("effects", "triggers"))
        # A value named without var: or a quoted text
        used = set(re.findall(r"(?:value|add|multiplier) = (te_china_1946_\w+)", self.all))
        used |= set(re.findall(r"\b(te_china_1946_\w+) (?:>=|<=|<|>) ", re.sub(r"global_var:\w+", "", self.all)))
        self.assertEqual(set(), used - self.defined("values"))

    def test_parameters_match_what_each_effect_uses(self):
        for kind in ("effects", "triggers"):
            for m in re.finditer(r"^(te_china_1946_\w+) = {", self.script[kind], re.M):
                wanted = set(re.findall(r"\$(\w+)\$", block(self.script[kind], m.start())))
                for call in re.findall(rf"(?<!\w){m[1]} = {{([^{{}}]*)}}", self.all):
                    if "=" in call and re.match(r"\s*[A-Z]+ = ", call):
                        self.assertEqual(wanted, set(re.findall(r"(\w+) = ", call)), f"{m[1]} {{{call}}}")

    def test_variables_read_are_set(self):
        text = self.all.replace("$ID$", "0")
        found = set(re.findall(r"(?:has_(?:global_)?variable = |global_var:)(te_china_1946_\w+)", text))
        made = set(re.findall(r"set_(?:global_)?variable = (?:{ name = )?(te_china_1946_\w+)", text))
        self.assertEqual(set(), {v for v in found if not re.search(r"_sent_\d+$", v)} - made)
        sent = set(re.findall(r"has_global_variable = te_china_1946_sent_(\d+)", text))
        self.assertLessEqual(sent, set(re.findall(r"te_china_1946_send = { ID = (\d+)", text)))

    def test_every_modifier_exists_and_is_used(self):
        used = set(re.findall(r"add_modifier = {\s*name = (te_china_1946_\w+)", self.all))
        self.assertEqual(used, self.defined("modifiers"))
        for name in used:
            self.assertIn(name, self.loc)
            self.assertIn(name + "_desc", self.loc)

    def test_every_text_exists(self):
        script = re.sub(r"\$WAY\$|\$N\$", "X", self.all)
        script = re.sub(r"(?:variable|modifier) = {\s*name = \w+", "", script)
        keys = set(re.findall(r'\b(?:title|desc|flavor|name|text|custom_tooltip|adjective|header|effect_header|conclusion_desc)'
                              r' = "?((?:je_)?te_china_1946[\w.]+)', script))
        keys = {k for k in keys if not k.endswith("_X_X")}
        for way, amount in re.findall(r"te_china_1946_strain = { WAY = (\w+) N = (\d+)", self.all):
            keys.add(f"te_china_1946_strain_{way}_{amount}")
        for way, amount in re.findall(r"te_china_1946_stretch = { WAY = (\w+) N = (\d+)", self.all):
            keys.add(f"te_china_1946_stretch_{way}_{amount}")
        for entry in self.defined("entries"):
            keys |= {entry, entry + "_reason"}
        for play in self.defined("plays"):
            keys |= {play, play + "_desc"}
        for goal in self.defined("goals"):
            keys |= {f"war_goal_{goal}{tail}" for tail in ("", "_desc", "_sway_desc", "_type_name", "_type_desc")}
        self.assertEqual(set(), keys - set(self.loc))

    def test_every_visible_event_offers_a_choice_and_has_a_picture(self):
        # Git, not the disk: CI's test jobs have no gfx/
        pictures = set(subprocess.run(["git", "ls-files", "gfx/event_pictures"], cwd=REPO, capture_output=True, text=True,
                                      check=True).stdout.splitlines())
        for number, event in self.events.items():
            if "hidden = yes" in event:
                continue
            self.assertGreaterEqual(event.count("option = {"), 2, number)
            self.assertEqual(1, event.count("default_option = yes"), number)
            self.assertIn("trigger = {", event)
            for picture in re.findall(r'texture = "(gfx/[^"]+)"', event):
                self.assertIn(picture, pictures)

    def test_the_ai_can_take_every_choice(self):
        """Not railroaded: in each event the first option has at most six sevenths of the AI's base weight."""
        for number, event in self.events.items():
            weights = [int(n) for n in re.findall(r"ai_chance = {\s*base = (\d+)", event)]
            if weights:
                self.assertLessEqual(weights[0], 0.86 * sum(weights), number)

    def test_buttons_and_bars_named_by_the_entries_exist(self):
        self.assertEqual(self.defined("buttons"), set(re.findall(r"scripted_button = (\w+)", self.script["entries"])))
        self.assertEqual(self.defined("bars"), set(re.findall(r"scripted_progress_bar = (\w+)", self.script["entries"])))

    def test_most_games_go_to_war_and_some_do_not(self):
        """By tools/estimate_china.py: the sixteenth test game's truce could not break after the spring of 1946."""
        tool = estimate_china()
        files = tool.Files()
        for strong in ("CHI", "PCN"):
            for press in (0.05, 0.3):
                share, war = tool.sample(files, 1000, press=press, strong=strong)
                self.assertTrue(0.7 < share["war"] < 0.95, (strong, press, share))
                self.assertGreater(share["one government"], 0.02)
                self.assertGreater(share["truce lasts"], 0.005)
                self.assertGreater(sum(month <= 36 for month in war), 0.85 * len(war))

    def test_the_ai_leaves_a_calm_truce_alone(self):
        tool = estimate_china()
        files = tool.Files()
        for me in ("CHI", "PCN"):
            game = tool.Game(files, None)
            for strain, wanted in ((39, False), (40, True), (100, True)):
                game.vars["te_china_1946_strain"] = strain
                for button in ("pull_back", "move_forward"):
                    chance = tool.get(files.buttons[f"te_china_1946_{button}_button"], "ai_chance")
                    self.assertEqual(wanted, game.value(chance, me) > 0, (me, strain, button))

    def test_every_modifier_of_the_war_goes_with_it(self):
        on = block(self.script["effects"], self.script["effects"].index("\nte_china_1946_war_modifiers = {"))
        off = block(self.script["effects"], self.script["effects"].index("\nte_china_1946_end = {"))
        for name in re.findall(r"add_modifier = {\s*name = (\w+)", on):
            self.assertIn(f"remove_modifier = {name}", off)

    def test_the_railway_joins_the_nationalist_cities_of_manchuria(self):
        text = (MOD / "common/history/states/te_late_start_east_asia.txt").read_text(encoding="utf-8-sig")
        for state, province in (("SHENGJING", "x7E008D"), ("SOUTHERN_MANCHURIA", "xEB92A2"), ("NORTHERN_MANCHURIA", "x21D001")):
            region = block(text, text.index(f"s:STATE_{state} = {{"))
            owners = [c[1] for c in re.finditer(r"country = c:(\w+)\s+owned_provinces = {([^}]*)}", region) if province in c[2]]
            self.assertEqual(owners, ["CHI"], f"{state}: without {province} a Nationalist city has no market")

    def test_both_sides_exist_when_the_game_starts(self):
        owners = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common" / "history" / "states").glob("*east_asia*"))
        for tag in ("CHI", "PCN"):
            self.assertIn(f"country = c:{tag}", owners)
        formosa = block(owners, owners.index("s:STATE_FORMOSA"))
        self.assertIn("c:CHI", formosa)
        relations = (MOD / "common/history/diplomacy/te_late_start_relations.txt").read_text(encoding="utf-8-sig")
        self.assertIn("create_bidirectional_truce = { country = c:PCN months = 6 }", relations)
        self.assertIn("te_china_1946_truce_months value = 6", self.script["effects"])


if __name__ == "__main__":
    unittest.main()
