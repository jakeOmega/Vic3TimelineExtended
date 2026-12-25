"""companions/modern_start_2026: the opening briefings (te_briefing) reach one player each and say what the start sets up."""
import csv
import re
import subprocess
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"
MONTHS = "January February March April May June July August September October November December".split()


def script(path):
    return re.sub(r"#.*", "", (MOD / path).read_text(encoding="utf-8-sig"))


class ModernStartBriefingsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = script("events/te_modern_start_briefing_events.txt")
        cls.events = dict(re.findall(r"^te_briefing\.(\d+) = \{(.*?)^\}", text, re.M | re.S))
        cls.effect = script("common/scripted_effects/te_modern_start_briefings.txt")
        loc = (MOD / "localization/english/te_modern_start_briefings_l_english.yml").read_text(encoding="utf-8-sig")
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"$', loc, re.M))
        cls.tags = {n: re.search(r"c:(\w+) \?= this", body)[1] for n, body in cls.events.items() if n != "100"}
        cls.nations = {row["tag"]: row for path in (MOD / "data/nations").glob("*.csv")
                       for row in csv.DictReader(path.open(encoding="utf-8-sig"))}
        cls.treaties = set()
        for path in (MOD / "common/history/treaties").glob("*.txt"):
            for block in script(path.relative_to(MOD)).split("create_treaty")[1:]:
                if "article = defensive_pact" in block:
                    cls.treaties.add(frozenset(re.findall(r"(?:first|second)_country = c:(\w+)", block)))

    def whole(self, number):
        return " ".join(text for key, text in self.loc.items() if key.startswith(f"te_briefing.{number}."))

    def number(self, tag):
        return next(n for n, t in self.tags.items() if t == tag)

    def test_each_country_is_sent_its_own(self):
        sent = dict(re.findall(r"limit = \{ c:(\w+) \?= this \}\s+trigger_event = \{ id = te_briefing\.(\d+)", self.effect))
        self.assertEqual(sent, {tag: n for n, tag in self.tags.items()})
        self.assertRegex(self.effect, r"else = \{\s+trigger_event = \{ id = te_briefing\.100 ")
        self.assertIn("limit = { is_player = yes }", self.effect)
        self.assertIn("te_modern_start_briefings_opening = yes",
                      script("common/on_actions/zz_te_modern_start_briefings_on_actions.txt"))

    def test_players_only_and_no_effect(self):
        for n, body in self.events.items():
            with self.subTest(event=n):
                self.assertIn("is_player = yes", body)
                options = re.findall(r"^\toption = \{(.*?)^\t\}", body, re.M | re.S)
                self.assertEqual([o.split() for o in options],
                                 [["name", "=", f"te_briefing.{n}.a", "default_option", "=", "yes"]])

    def test_every_text_exists_and_is_used(self):
        used = set(re.findall(r"\b(?:title|desc|name) = (te_briefing[\w.]+)", " ".join(self.events.values())))
        self.assertEqual(used, set(self.loc))

    def test_no_dollar_signs(self):
        """The game reads $...$ as a key to splice in, so an amount in dollars spells the word."""
        for key, text in self.loc.items():
            self.assertNotIn("$", re.sub(r"\$[A-Za-z_]+\$", "", text), key)

    def test_every_picture_exists(self):
        # git's list, because CI's checkout leaves gfx/ out
        kept = set(subprocess.run(["git", "ls-files", "gfx/event_pictures"], cwd=REPO, capture_output=True, text=True,
                                  check=True).stdout.split("\n"))
        pictures = set(re.findall(r'texture = "(gfx/[^"]+)"', " ".join(self.events.values())))
        self.assertTrue(pictures)
        self.assertLessEqual(pictures, kept)

    def test_warheads(self):
        arsenals = dict(re.findall(r"te_modern_start_arsenal = \{ TAG = (\w+) WARHEADS = (\d+)",
                                   script("common/scripted_effects/te_modern_start_forces.txt")))
        for n, tag in self.tags.items():
            held = re.search(r"\bwe hold ([\d,]+) warheads", self.whole(n))
            with self.subTest(tag=tag):
                self.assertEqual(held[1].replace(",", "") if held else None, arsenals.get(tag))
        for name, tag in {"Russia": "RUS", "China": "CHI", "Pakistan": "PAK", "North Korea": "NKO", "Israel": "ISR"}.items():
            for count in re.findall(rf"\b{name} holds ([\d,]+)(?= warheads|\.| and China)", " ".join(self.loc.values())):
                self.assertEqual(count.replace(",", ""), arsenals[tag], name)

    def test_election_dates(self):
        dated = 0
        for n, tag in self.tags.items():
            found = re.search(r"the next one is set for (\w+) (\d+), (\d+)", self.whole(n))
            if found:
                dated += 1
                self.assertEqual(f"{found[3]}.{MONTHS.index(found[1]) + 1}.{found[2]}", self.nations[tag]["election"], tag)
        self.assertEqual(dated, 4)

    def test_opening_interest_rates(self):
        rates = {row["tag"]: row["rate"] for row in csv.DictReader((MOD / "data/money.csv").open(encoding="utf-8-sig"))}
        for n, tag in self.tags.items():
            for rate in re.findall(r"it opens at ([\d.]+)%", self.whole(n)):
                self.assertEqual(rate, rates[tag], tag)

    def test_defense_treaties(self):
        partners = {tag: {t for pair in self.treaties if tag in pair for t in pair - {tag}} for tag in self.tags.values()}
        for tag in ("GER", "FRA", "GBR", "JAP", "SKO"):
            self.assertEqual(partners[tag], {"USA"}, tag)
        self.assertEqual(partners["CHI"], {"NKO"})
        self.assertLessEqual({"BYE", "KAZ", "NKO"}, partners["RUS"])  # the texts name examples, not every ally
        self.assertLessEqual({"JAP", "SKO", "AST", "PHI"}, partners["USA"])
        for tag, n in ((t, n) for n, t in self.tags.items()):
            if re.search(r"[Nn]o country is bound by treaty to defend us", self.whole(n)):
                self.assertEqual(partners[tag], set(), tag)

    def test_embargoes(self):
        names = {"USA": "United States", "GER": "European Union", "GBR": "Britain", "CAN": "Canada", "JAP": "Japan",
                 "AST": "Australia", "NOR": "Norway", "RUS": "Russia", "PER": "Iran", "NKO": "North Korea", "CUB": "Cuba"}
        pairs = [(row["maker"], row["target"]) for row in csv.DictReader((MOD / "data/ties/embargoes.csv").open(encoding="utf-8-sig"))]

        def told(tag, pattern):
            return {t for t, name in names.items() if name in re.search(pattern, self.whole(self.number(tag)))[1]}
        for tag in ("RUS", "PER"):
            self.assertEqual(told(tag, r"Trade:#! (.*?) keep embargoes on us"), {m for m, t in pairs if t == tag}, tag)
        self.assertEqual(told("USA", r"we keep embargoes on (.*?)\."), {t for m, t in pairs if m == "USA"})

    def test_claims(self):
        def claims(state):
            for path in (MOD / "common/history/states").glob("*.txt"):
                found = re.search(rf"s:STATE_{state} = \{{(.*?)^\t\}}", script(path.relative_to(MOD)), re.M | re.S)
                if found:
                    return set(re.findall(r"add_claim = c:(\w+)", found[1]))
        for state, tags in {"FORMOSA": {"CHI"}, "EASTERN_HIMALAYAS": {"CHI"}, "KASHMIR": {"BHT", "PAK"}, "SAKHALIN": {"JAP"},
                            "PYONGYANG": {"SKO"}, "CRIMEA": {"UKR"}, "PALESTINE": {"PAL", "ISR"},
                            "SOUTH_ATLANTIC_ISLANDS": {"ARG"}}.items():
            self.assertLessEqual(tags, claims(state), state)


if __name__ == "__main__":
    unittest.main()
