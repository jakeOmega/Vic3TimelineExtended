"""What no single test of the 1946 start's event sets looks at: names that the engine takes for something else, a modifier that two
events of one country both give, and texts and questions that the review of December 25, 2026 found wrong."""
import re
import unittest
from collections import defaultdict
from pathlib import Path

MOD = Path(__file__).resolve().parent / "companions" / "late_start_1946"
DROP = "te_ecw_drop_modifier = {{ NAME = {} }}"
# Given to two countries, or the two answers exclude each other
APART = {
    "te_amer46_hollow_army": "the revolution in Bolivia, or the army that held; Costa Rica",
    "te_meaf46_no_single_command": "a country joins the war once",
    "te_meaf46_volunteers": "Egypt, and the Arab state that is asked after it",
}


def read(path: Path) -> str:
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def events() -> dict[str, str]:
    text = "\n".join(read(path) for path in sorted((MOD / "events").glob("*.txt")))
    return {m[1]: m[0] for m in re.finditer(r"^(\w+\.\d+) = \{\n.*?^\}", text, re.M | re.S)}


def options(event: str) -> list[str]:
    return re.findall(r"\n\toption = \{\n(.*?)\n\t\}", event, re.S)


class EventSetsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = events()
        cls.sent = "\n".join(read(p) for kind in ("on_actions", "scripted_effects") for p in (MOD / "common" / kind).glob("*.txt"))

    def test_no_option_is_named_like_a_part_of_the_event(self):
        """`.t`, `.d` and `.f` are the title, the description and the flavor: an option of that name shows the wrong text."""
        for name, event in self.events.items():
            for option in options(event):
                self.assertNotRegex(option, rf"name = {re.escape(name)}\.[tdf]\b")

    def test_a_modifier_from_two_events_of_one_country_never_stacks(self):
        """A second add_modifier of the same name counts double. Each site drops the old copy first."""
        sites = defaultdict(lambda: defaultdict(list))
        for name, event in self.events.items():
            if not re.match(r"te_(asia|meaf|amer)46", name):
                continue
            trigger = re.search(r"\n\ttrigger = \{ *\n(.*?)\n\t\}", event, re.S)
            countries = re.findall(r"^\t\tc:(\w+) \?= this", trigger[1] if trigger else "", re.M)
            for option in options(event):
                for modifier in re.findall(r"add_modifier = \{ name = (\w+)", option):
                    for country in countries:
                        sites[modifier][country].append((name, DROP.format(modifier) in option))
        checked = 0
        for modifier, countries in sites.items():
            for country, found in countries.items():
                if modifier in APART or len({name for name, _ in found}) < 2:
                    continue
                checked += 1
                self.assertEqual([], sorted({name for name, drops in found if not drops}), f"{modifier} of {country} isn't dropped first")
        self.assertGreater(checked, 15)

    def test_nothing_begins_after_1955(self):
        """No story of the American set opens later. The others may end one that began earlier."""
        text = read(MOD / "common/on_actions/zz_te_amer46_on_actions.txt")
        ends = {}
        for block in text.split("limit = {")[1:]:
            event = re.search(r"NOT = \{ has_global_variable = te_amer46_sent_(\d+) \}", block)
            end = re.search(r"game_date < (\d{4})", block)
            if event and end:
                ends.setdefault(int(event[1]), int(end[1]))
        self.assertGreater(len(ends), 40)
        late = {event for event, year in ends.items() if year > 1956}
        # Peron's quarrel with the Church began in 1954
        self.assertLessEqual(late, {10})

    def test_macarthur_is_dismissed_over_china(self):
        self.assertIn("c:PCN ?= { var:te_ecw_korea_side ?= 1 }", self.events["te_amer46.52"])

    def test_a_fallen_mendes_france_is_not_named(self):
        self.assertIn("trigger = { global_var:te_amer46_mendes ?= 1 }", self.events["te_meaf46.95"])
        self.assertRegex(self.sent, r"te_amer46_new_cabinet = \{\s+te_amer46_mendes_falls = yes")


if __name__ == "__main__":
    unittest.main()
