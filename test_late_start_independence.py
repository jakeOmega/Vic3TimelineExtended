"""The independence dates of the 1946 start (companions/late_start_1946, te_ls_indep): every question can be asked, has its
text, and holds the AI back until it is answered."""
import re
import unittest
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"
OVERLORD = {"PHI": "USA", "EOT": "GBR", "BUR": "GBR", "CEY": "GBR"}


def read(path: Path) -> str:
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def blocks(text: str) -> dict[str, str]:
    return {m[1]: m[0] for m in re.finditer(r"^([\w.]+) = \{\n.*?^\}", text, re.M | re.S)}


class IndependenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {p.parent.name: read(p) for p in (MOD / "common").glob("*/*te_ls_indep*.txt")}
        cls.events = blocks(read(MOD / "events" / "te_ls_indep_events.txt"))
        cls.effects = blocks(cls.files["scripted_effects"])
        cls.triggers = blocks(cls.files["scripted_triggers"])
        cls.script = "\n".join([*cls.files.values(), *cls.events.values()])
        loc = (MOD / "localization" / "english" / "te_ls_indep_l_english.yml").read_text(encoding="utf-8-sig")
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"(?: # REVIEWED .*)?$', loc, re.M))
        cls.loc_lines = len(loc.strip().split("\n")) - 1

    def test_every_event_is_sent(self):
        sent = set(re.findall(r"\b(?:id|EVENT) = (te_ls_indep\.\d+)", self.script))
        self.assertEqual(set(self.events), sent)

    def test_every_effect_and_trigger_called_exists_and_gets_its_arguments(self):
        known = self.effects | self.triggers
        for name, block in known.items():
            wanted = set(re.findall(r"\$(\w+)\$", block))
            for given in re.findall(rf"\b{name} = (yes|no|\{{[^{{}}]*\}})", self.script):
                self.assertEqual(wanted, set(re.findall(r"(\w+) = ", given)), f"{name}: {given}")
        called = set(re.findall(r"\b(te_ls_indep_\w+) = (?:yes|no\b|\{ (?:TAG|WHO|FROM) )", self.script))
        self.assertEqual(set(), called - set(known))
        for name in known:
            self.assertRegex(self.script + read(MOD / "common/scripted_triggers/te_start_date_triggers.txt"),
                             rf"\s{name} = (?:yes|no|\{{\s+[A-Z])", f"nothing calls {name}")

    def test_every_text_exists_and_is_used(self):
        self.assertEqual(self.loc_lines, len(self.loc), "a line of the file is no entry, or a key is there twice")
        wanted = set(re.findall(r"\b(?:title|desc|flavor|custom_tooltip|text|localization_key|conclusion_desc|first_name"
                                r"|last_name) = ((?:je_)?te_ls_indep[\w.]*)", self.script))
        wanted |= set(re.findall(r"\bname = (te_ls_indep\.\d+\.\w+|te_ls_indep_(?:forward|press_overlord)\w*)\b", self.script))
        wanted -= {"te_ls_indep_pressed"}
        for tag in ("EOT", "CEY", "manila"):
            wanted.add(f"te_ls_indep_treaty_{tag}")
        for entry in blocks(self.files["journal_entries"]):
            wanted |= {entry, f"{entry}_reason"}
        for modifier in blocks(self.files["static_modifiers"]):
            wanted |= {modifier, f"{modifier}_desc"}
        self.assertEqual(wanted, set(self.loc))
        custom = set(re.findall(r"GetCustom\('(\w+)'\)", " ".join(self.loc.values())))
        self.assertEqual(set(blocks(self.files["customizable_localization"])), custom)

    def test_the_ai_waits_for_all_four(self):
        for tag, overlord in OVERLORD.items():
            call = f"te_ls_indep_open = {{ TAG = {tag} FROM = {overlord} }}"
            self.assertIn(call, self.triggers["te_ls_indep_waits"])
            self.assertIn(call, self.triggers["te_ls_indep_owes_a_date"])
            self.assertRegex(self.effects["te_ls_indep_month"], rf"te_ls_indep_due = {{ TAG = {tag} FROM = {overlord} ")
        waits = blocks(read(MOD / "common/scripted_triggers/te_start_date_triggers.txt"))["te_awaits_scripted_settlement"]
        self.assertIn("te_ls_indep_waits = yes", waits)

    def test_no_event_of_the_main_mod_frees_a_country_that_waits(self):
        """decolonization_events.1 and .3 choose a restless subject, and their options can free it."""
        events = blocks(read(REPO / "events" / "decolonization_events.txt"))
        for name in ("decolonization_events.1", "decolonization_events.3"):
            picks = re.findall(r"is_qualifying_colonial_subject = yes\s+liberty_desire >= \d+[^{}]*", events[name])
            self.assertEqual(2, len(picks), name)
            for pick in picks:
                self.assertIn("te_awaits_scripted_settlement = no", pick, name)

    def test_every_question_can_be_answered_at_any_time(self):
        """One choice at least is there however the campaign went, and an event has more than one."""
        for name, event in self.events.items():
            options = re.findall(r"\n\toption = \{\n(.*?)\n\t\}", event, re.S)
            if name == "te_ls_indep.20":
                self.assertEqual([], options)
                continue
            free = [o for o in options if not re.search(r"^\t\ttrigger = ", o, re.M)]
            self.assertGreaterEqual(len(free), 1, name)
            self.assertGreaterEqual(len(options), 2, name)
            self.assertEqual(len(options), event.count("ai_chance = {"), name)
            self.assertEqual(1, event.count("default_option = yes"), name)

    def test_each_question_is_answered_for_good_or_put_off(self):
        for name, tag in {"1": "PHI", "4": "EOT", "6": "BUR", "10": "BUR", "12": "CEY"}.items():
            options = re.findall(r"\n\toption = \{\n(.*?)\n\t\}", self.events[f"te_ls_indep.{name}"], re.S)
            for option in options:
                self.assertRegex(option, rf"te_ls_indep_(?:free|settle|put_off|keep) = {{ TAG = {tag}\b|te_ls_indep_date_{tag}")
        for effect in ("te_ls_indep_free", "te_ls_indep_keep"):
            self.assertIn("te_ls_indep_settle = { TAG = $TAG$ }", self.effects[effect])

    def test_states_and_characters_are_the_starts(self):
        states = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/states").glob("*.txt"))
        for name, tag in re.findall(r"s:(STATE_\w+)\.region_state:(\w+)", self.script):
            block = re.search(rf"s:{name} = \{{(.*?)\n\t\}}", states, re.S)[1]
            self.assertIn(f"country = c:{tag}", block)
        templates = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/character_templates").glob("*.txt"))
        for name in set(re.findall(r"te_late_start_(?:BUR|CEY)_\w+", self.script)):
            self.assertRegex(templates, rf"(?m)^{name} = {{")

    def test_flavor_varies(self):
        """A heading, a letter, a list, a voice, a scene: no opening shape for more than half of the events."""
        shapes = Counter()
        for key, text in self.loc.items():
            if re.fullmatch(r"te_ls_indep\.\d+\.f", key):
                shapes["remarks" if re.match(r"(?:Remarks|Voices)", text) else "speech" if text.count('\\"') == 2 else "prose"] += 1
        self.assertEqual(18, sum(shapes.values()))
        self.assertLessEqual(shapes["remarks"], 6)
        self.assertLessEqual(shapes["speech"], 6)

    def test_braces_match(self):
        for name, text in self.files.items():
            self.assertEqual(text.count("{"), text.count("}"), name)


if __name__ == "__main__":
    unittest.main()
