"""The fine-art import correction never reads `root`.

A script value's `root` is the root of the effect that reads it, not the scope
it is read in. The census (ch_yearly_global_update) reads cultural_pull_raw,
and through it country_fine_art_production, inside every_country and
ordered_country, where root is the one country whose pulse ran the census. The
correction once matched a market's members against `root.market`, so every
other country's imports were divided by the GDP of the caller's market.

Static checks on the script; the in-game read is the ch_art_market self-check
(docs/testing/cultural-hegemony-playtest.md).
"""
from pathlib import Path
import re
import unittest

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).parent
VALUES = "common/script_values/cultural_hegemony_script_values.txt"
EFFECTS = "common/scripted_effects/cultural_hegemony_effects.txt"
ON_ACTIONS = "common/on_actions/cultural_hegemony_on_actions.txt"
PLAYTEST = "docs/testing/cultural-hegemony-playtest.md"

ROOT_TOKEN = re.compile(r"^root(?:$|[.:])|[.:]root(?:$|[.:])", re.IGNORECASE)


def read(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")


def tokens(node):
    """Every key and scalar of a parsed block, in order."""
    if isinstance(node, list):
        for part in node:
            yield from tokens(part)
    elif isinstance(node, dict):
        for key, (_, value) in node.items():
            yield key
            yield from tokens(value)
    else:
        yield str(node)


def parsed_values():
    parser = ParadoxFileParser()
    tree = parser.parse_object(parser.tokenize("{" + read(VALUES) + "}"))[0]
    values = {}
    for part in tree if isinstance(tree, list) else [tree]:
        for key, (_, value) in part.items():
            values[key] = value
    return values


def closure(values, name):
    """`name` and every value of this file it reads, directly or not."""
    seen, queue = set(), [name]
    while queue:
        current = queue.pop()
        if current in seen:
            continue
        seen.add(current)
        queue.extend(t for t in tokens(values[current]) if t in values)
    return seen


class ArtScopeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parsed_values()

    def test_the_root_pattern_finds_what_it_should(self):
        for text in ("root", "ROOT", "root.market", "scope:x.relations:root", "prev.root.market"):
            self.assertRegex(text, ROOT_TOKEN)
        for text in ("ch_root_cause", "grassroots", "prev.market"):
            self.assertNotRegex(text, ROOT_TOKEN)

    def test_raw_pull_and_what_it_reads_never_read_root(self):
        # everything the census reads per country, the fine-art walk included
        names = closure(self.values, "cultural_pull_raw")
        self.assertIn("country_fine_art_production", names)
        self.assertIn("ch_art_market_gdp", names)
        for name in sorted(names):
            bad = [t for t in tokens(self.values[name]) if ROOT_TOKEN.search(t)]
            self.assertEqual(bad, [], f"{name} reads root: at the census that is the caller, not this country")

    def test_market_members_are_matched_against_the_reading_country(self):
        body = self.values["ch_art_market_gdp"]
        self.assertIn("prev.market", list(tokens(body)))
        # the comparison sits directly in the iterator's limit: one scope change
        # from the country the value is read in, so prev is that country
        text = read(VALUES)
        block = text[text.index("\nch_art_market_gdp = {"):]
        block = block[:block.index("\n}\n")]
        self.assertRegex(block, r"every_country = \{[^{}]*limit = \{\s*exists = market\s*market = prev\.market\s*\}")

    def test_a_marketless_country_gets_no_import_correction(self):
        text = read(VALUES)
        block = text[text.index("\ncountry_fine_art_production = {"):]
        block = block[:block.index("\n}\n")]
        self.assertRegex(block, r"if = \{\s*limit = \{ exists = market \}\s*subtract = \{")

    def test_the_census_is_run_from_a_country_pulse_and_reads_the_value_in_other_countries(self):
        # what makes `root` wrong: the caller is one country's pulse, and the
        # value is read inside iterators over all of them
        on_actions = read(ON_ACTIONS)
        self.assertRegex(on_actions, r"on_monthly_pulse_country = \{\s*on_actions = \{\s*ch_monthly_pulse_on_action")
        self.assertRegex(on_actions, r"on_yearly_pulse_country = \{\s*on_actions = \{\s*ch_yearly_pulse_on_action")
        self.assertEqual(on_actions.count("ch_yearly_global_update = yes"), 2)
        effects = read(EFFECTS)
        census = effects[effects.index("\nch_yearly_global_update = {"):]
        # the sweep counts each country's audience first, then stores its pull
        self.assertRegex(census, r"(?s)every_country = \{.*?remove_local_variable = ch_aud_sum\s*"
                                 r"set_variable = \{ name = ch_raw_at_census value = cultural_pull_raw \}")
        self.assertIn("order_by = cultural_pull_raw", census)
        self.assertIn("country_fine_art_production", closure(self.values, "cultural_pull_raw"))

    def test_the_self_check_runs_at_the_census_and_cannot_pass_on_equal_markets(self):
        effects = read(EFFECTS)
        census = effects[effects.index("\nch_yearly_global_update = {"):]
        check = census[:census.index("\n}\n")]
        # read in a country of another market than the caller's
        self.assertIn("NOT = { market = scope:ch_sc_caller.market }", check)
        self.assertIn("set_global_variable = { name = ch_sc_art_got value = ch_art_market_gdp }", check)
        # no verdict unless the two markets' sums differ
        gate = check.index("global_var:ch_sc_art_gap > 1")
        done = check.index("set_global_variable = { name = te_selfcheck_ch_art_market_done value = yes }")
        self.assertLess(gate, done)
        ok = check.index('debug_log = "TE_SELF_CHECK OK ch_art_market')
        self.assertLess(done, ok)
        self.assertLess(ok, check.index('debug_log = "TE_SELF_CHECK BROKEN ch_art_market'))
        playtest = read(PLAYTEST)
        self.assertIn("TE_SELF_CHECK OK ch_art_market", playtest)
        self.assertIn("TE_SELF_CHECK BROKEN ch_art_market", playtest)


if __name__ == "__main__":
    unittest.main()
