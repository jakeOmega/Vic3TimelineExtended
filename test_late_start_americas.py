"""The 1946 companion's events in the Americas, Britain and France (companions/late_start_1946/docs/americas_home_method.md)."""

import re
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parent / "companions" / "late_start_1946"
PARTS = {
    "events": "events",
    "pulse": "common/on_actions",
    "effects": "common/scripted_effects",
    "values": "common/script_values",
    "modifiers": "common/static_modifiers",
    "entries": "common/journal_entries",
    "buttons": "common/scripted_buttons",
    "bars": "common/scripted_progress_bars",
    "people": "common/character_templates",
    "roles": "common/character_roles",
}


def read(folder: str) -> str:
    """Every te_amer46 file of a folder, without its comments."""
    files = sorted((MOD / folder).glob("*te_amer46_*.txt"))
    return "\n".join(re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig")) for path in files)


def names(text: str) -> set[str]:
    """What a file defines at its top level."""
    return set(re.findall(r"^([\w.]+) = \{", text, re.M))


def block(text: str, start: str) -> str:
    """What stands between the braces that open at `start`."""
    at = text.index("{", text.index(start))
    depth = 0
    for i in range(at, len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[at + 1:i]
    raise ValueError(start)


def flat(text: str) -> str:
    return " ".join(text.split())


class AmericasTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = {part: read(path) for part, path in PARTS.items()}
        cls.all = "\n".join(cls.text.values())
        loc = (MOD / "localization/english/te_amer46_l_english.yml").read_text(encoding="utf-8-sig")
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"(?: #.*)?$', loc, re.M))
        cls.events = dict(re.findall(r"^(te_amer46\.\d+) = \{(.*?)^\}", cls.text["events"], re.M | re.S))
        cls.others = {
            part: set().union(*(names(re.sub(r"#.*", "", p.read_text(encoding="utf-8-sig"))) for p in (MOD / PARTS[part]).glob("te_*.txt")))
            for part in ("effects",)
        }

    def test_every_event_is_sent(self):
        self.assertEqual(set(self.events), set(re.findall(r"\bid = (te_amer46\.\d+)", self.all)))

    def test_every_event_has_a_default_and_two_open_options(self):
        for name, body in self.events.items():
            options = re.findall(r"^\toption = \{(.*?)^\t\}", body, re.M | re.S)
            self.assertEqual(1, sum("default_option = yes" in o for o in options), name)
            self.assertGreaterEqual(sum("\n\t\ttrigger = {" not in o for o in options), 2, name)

    def test_history_is_likelier_than_not_and_never_sure(self):
        """No event leaves the AI a single choice, and the likeliest option takes between 25 and 92 in 100 of its weight."""
        for name, body in self.events.items():
            weights = [int(n) for n in re.findall(r"ai_chance = \{\s*base = (\d+)", body)]
            self.assertGreaterEqual(min(weights), 1, name)
            share = max(weights) / sum(weights)
            self.assertTrue(0.25 <= share <= 0.92, f"{name}: {share:.2f}")

    def test_every_text_exists_and_is_used(self):
        used = set(re.findall(r"\b(?:title|desc|flavor|name|text|header|conclusion_desc|custom_tooltip|first_name|last_name) = \"?"
                              r"((?:te_amer46|je_te_amer46)[\w.]+)", re.sub(r"variable = {\s*name = \w+", "", self.all)))
        used = {key for key in used if not key.endswith("_")}
        for kind, way, by in re.findall(r"te_amer46_(fear|majority)_(rises|falls) = \{ BY = (\d+)", self.all):
            used.add(f"te_amer46_tt_{kind}_{'up' if way == 'rises' else 'down'}_{by}")
        for entry in names(self.text["entries"]):
            used |= {entry, f"{entry}_reason"}
        for modifier in names(self.text["modifiers"]):
            used |= {modifier, f"{modifier}_desc"}
        for role in names(self.text["roles"]):
            used |= {role, f"{role}_title"}
        self.assertEqual(set(), used - set(self.loc))
        self.assertEqual(set(), set(self.loc) - used)

    def test_everything_called_is_defined(self):
        defined = {part: names(text) for part, text in self.text.items()}
        calls = set(re.findall(r"\b(te_(?:amer46|ecw)_\w+) = (?:yes|\{ [A-Z]+ =)", self.all))
        triggers = names(re.sub(r"#.*", "", "\n".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/scripted_triggers").glob("te_ecw_*.txt"))))
        self.assertEqual(set(), calls - self.others["effects"] - triggers)
        self.assertEqual(set(), {e for e in defined["effects"] if not re.search(rf"\b{e} = (?:yes|\{{)", self.all.replace(f"\n{e} = {{", ""))})
        self.assertEqual(defined["modifiers"], set(re.findall(r"add_modifier = \{ name = (te_amer46_\w+)", self.all)))
        self.assertEqual(set(), set(re.findall(r"(?:has_modifier|NAME) = (te_amer46_\w+)", self.all)) - defined["modifiers"] - {"te_amer46_fear", "te_amer46_majority"})
        self.assertEqual(defined["entries"], set(re.findall(r"JE = (je_te_amer46_\w+)", self.all)))
        self.assertEqual(defined["buttons"], set(re.findall(r"scripted_button = (\w+)", self.text["entries"])))
        self.assertEqual(defined["roles"], set(re.findall(r"add_character_role = (\w+)", self.all)))
        self.assertEqual(defined["bars"], set(re.findall(r"scripted_progress_bar = (\w+)", self.text["entries"])))

    def test_every_person_named_is_defined(self):
        people = set().union(*(names(p.read_text(encoding="utf-8-sig")) for p in (MOD / "common/character_templates").glob("*.txt")))
        named = set(re.findall(r"(?:has_template|WHO) = (te_\w+)", self.all))
        self.assertEqual(set(), named - people)
        self.assertEqual(set(), names(self.text["people"]) - named)

    def test_every_variable_tested_is_set(self):
        sets = r"set_(?:global_)?variable = (?:\{ name = )?(te_(?:amer46|ecw)_\w+)"
        chains = self.all + "\n".join(p.read_text(encoding="utf-8-sig") for f in ("events", "common/scripted_effects", "common/on_actions")
                                      for p in (MOD / f).glob("*te_ecw_*.txt"))
        tested = set(re.findall(r"has_(?:global_)?variable = (te_\w+)|(?:global_)?var:(te_\w+)", self.all))
        self.assertEqual(set(), {a or b for a, b in tested} - set(re.findall(sets, chains)))

    def test_an_event_cancels_on_what_its_sender_tested(self):
        """The pulse tests an event's own trigger in its country's scope, so nothing is queued that would cancel at once."""
        pulse = self.text["pulse"]
        for name, body in self.events.items():
            sent = re.search(rf"c:(\w\w\w) = \{{ trigger_event = \{{ id = {re.escape(name)} ", pulse)
            if not sent:
                continue
            before = pulse[:sent.start()]
            gate = before[before.rindex("limit = {\n" + "\t\t\t\t") if name != "te_amer46.12" else before.rindex("te_amer46_sent_12 }"):]
            own = re.sub(r"^c:\w+ \?= this ", "", flat(block(body, "\n\ttrigger = {")))
            self.assertIn(own, flat(gate), name)

    def test_nobody_dies_who_isnt_there(self):
        """An option or an opening that kills or exiles somebody belongs to an event that needs them alive, or to a fall that follows one."""
        for name, body in self.events.items():
            for who in re.findall(r"te_amer46_(?:dies|goes_abroad) = \{ WHO = (\w+)", body):
                self.assertIn(f"has_template = {who}", block(body, "\n\ttrigger = {"), name)

    def test_mccarthy_comes_and_goes(self):
        """An agitator after Wheeling unless the president answers, who leaves with the Senate's vote or with the scare."""
        him = "has_template = te_amer46_USA_joseph_mccarthy"
        options = re.findall(r"^\toption = \{(.*?)^\t\}", self.events["te_amer46.47"], re.M | re.S)
        self.assertEqual([True, False, True], ["te_amer46_mccarthy_rises = yes" in o for o in options])
        for name in ("te_amer46.50", "te_amer46.51"):
            self.assertIn(him, block(self.events[name], "\n\ttrigger = {"), "he may be dead or abroad")
        self.assertEqual(2, self.events["te_amer46.51"].count("te_amer46_mccarthy_leaves = yes"))
        month = block(self.text["effects"], "\nte_amer46_fear_month = {")
        self.assertIn("te_amer46_mccarthy_leaves = yes", month[month.index("te_ecw_forget"):], "nobody is left behind when the entry ends")
        self.assertIn("is_agitator = yes", block(self.text["people"], "te_amer46_USA_joseph_mccarthy = {"))

    def test_mccarthy_leads_no_interest_group(self):
        """The engine picks leaders among those in the country, real people first."""
        role = "character_role_te_amer46_senator"
        self.assertIn("can_be_interest_group_leader = no", block(self.text["roles"], f"{role} = {{"))
        self.assertIn(f"add_character_role = {role}", block(self.text["effects"], "te_amer46_mccarthy_rises = {"))
        hook = "te_may_be_given_leadership"
        path = "common/scripted_triggers/te_start_date_triggers.txt"
        self.assertIn(f"NOT = {{ has_role = {role} }}", block((MOD / path).read_text(encoding="utf-8-sig"), f"\n{hook} = {{"))
        self.assertIn("always = yes", block((MOD.parent.parent / path).read_text(encoding="utf-8-sig"), f"\n{hook} = {{"))

    # ---- The two figures that run by the month ----

    def rate(self, value: str, condition: str) -> float:
        body = block(self.text["values"], f"{value} = {{")
        branch = next(b for b in re.findall(r"\tif = \{(.*?)^\t\}|else_if = \{(.*?)^\t\}", body, re.M | re.S) if condition in "".join(b))
        way, amount = re.findall(r"\b(add|subtract) = ([\d.]+)", "".join(branch))[-1]
        return float(amount) if way == "add" else -float(amount)

    def test_the_red_scare_rises_with_the_news_of_1950(self):
        base = 5.0
        news = [self.rate("te_amer46_fear_heads_for", c) for c in ("te_ecw_sent_64", "c:PCN", "te_ecw_korea_fights")]
        cold = base + 0.5 * 50 + sum(news)
        self.assertGreaterEqual(cold, 60, "with the bomb, China and Korea the fear should reach the point where it does harm")
        self.assertLess(base + 0.5 * 30, 40, "without them it should not")
        after = base + 0.5 * 40 + news[0] + news[1] + self.rate("te_amer46_fear_heads_for", "te_amer46_mccarthy ?= 4")
        self.assertLessEqual(after, 25, "once the Senate has condemned him it should fade")

    def test_governments_fall_about_as_often_as_they_did(self):
        """Twenty-one governments in twelve years is one in seven months. The game's fall less often: one in 10 to 24 months."""
        starts = [int(n) for n in re.findall(r"te_amer46_new_cabinet = \{ START = (\d+)", self.all)]
        self.assertEqual({50, 55, 60, 75}, set(starts))
        for loss in (2, 3, 4):
            months = [(s - 20) / loss for s in starts if s < 75]
            self.assertTrue(7 <= min(months) and max(months) <= 24, (loss, months))


if __name__ == "__main__":
    unittest.main()
