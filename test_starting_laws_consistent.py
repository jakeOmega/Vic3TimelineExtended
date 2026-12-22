"""No country starts with a law its other laws forbid.

A starting law whose `unlocking_laws` / `disallowing_laws` don't hold stays only
until the first monthly pulse: te_fix_inconsistent_laws swaps it about a month
in, and the player sees a law change by itself. The Papal States started on
Freedom of Contract, which Traditionalism bars, and moved to Guilds and Chartered
Monopolies a month in.

This replays vanilla's country history (the committed `vanilla_parsed/`
snapshot) and the mod's GLOBAL history over it, then asks the sweep's own
question of every law held. No game install needed.
"""

import collections
import json
import os
import re
import unittest

import gen_law_consistency as gen
import vanilla_parsed

REPO = os.path.dirname(os.path.abspath(__file__))
HISTORY = os.path.join(REPO, "common", "history", "extra_history.txt")

# Assumed to be Japan's alone, not read from a save: its first law bars
# Professional Army and National Militia, so as everyone's default it would have
# the sweep replace nearly every army model.
NO_DEFAULT_GROUPS = {"lawgroup_edo_social_system"}


def _load_json(*parts):
    with open(os.path.join(REPO, "vanilla_parsed", *parts), encoding="utf-8") as f:
        return json.load(f)


def _ordered(text):
    """Paradox script as nested, ordered (key, value) pairs."""
    text = re.sub(r"#[^\n]*", "", text)
    tokens = re.findall(r'"[^"]*"|[{}]|[<>!?=]+|[^\s{}<>!?=]+', text)
    pos = 0

    def block():
        nonlocal pos
        pairs = []
        while pos < len(tokens) and tokens[pos] != "}":
            key = tokens[pos]
            pos += 1
            if pos < len(tokens) and re.fullmatch(r"[<>!?=]+", tokens[pos]):
                pos += 1
                if tokens[pos] == "{":
                    pos += 1
                    pairs.append((key, block()))
                else:
                    pairs.append((key, tokens[pos]))
                pos += 1
        return pairs

    return block()


def _from_snapshot(body):
    """A snapshot effect body as pairs, with each `else` after its `if`."""
    pairs = []
    for key, value in body.items():
        entries = value if isinstance(value[0], list) else [value]
        for _op, item in entries:
            pairs.append((key, _from_snapshot(item) if isinstance(item, dict) else item))
    return sorted(pairs, key=lambda p: ("if", "else").index(p[0]) if p[0] in ("if", "else") else 2)


class StartingLaws:
    def __init__(self, laws):
        self.laws = laws
        self.held = {}
        for law_id, law in sorted(laws.items(), key=lambda kv: kv[1]["file_order"]):
            if law["parent"] is None and law_id not in gen.CARRIER_LAW_DENYLIST \
                    and law["group"] not in NO_DEFAULT_GROUPS:
                self.held.setdefault(law["group"], law_id)

    def activate(self, law_id):
        self.held[self.laws[law_id]["group"]] = law_id

    def true(self, pairs):
        return all(self._test(key, value) for key, value in pairs)

    def _test(self, key, value):
        if key == "has_law":
            return value.split(":")[1] in self.held.values()
        if key == "has_law_or_variant":
            law_id = value.split(":")[1]
            return any(law_id in (h, self.laws[h]["parent"]) for h in self.held.values())
        if key == "AND":
            return self.true(value)
        if key == "OR":
            return any(self._test(k, v) for k, v in value)
        if key in ("NOT", "NOR"):
            return not any(self._test(k, v) for k, v in value)
        return False  # religion, culture, country type: none is needed by a law's gates

    def run(self, pairs):
        taken = False
        for key, value in pairs:
            if key == "activate_law":
                self.activate(value.split(":")[1])
            elif key in ("if", "else_if", "else"):
                if key == "if":
                    taken = False
                limit = [p for k, v in value if k == "limit" for p in v]
                if not taken and self.true(limit):
                    taken = True
                    self.run(value)

    def violations(self):
        held = set(self.held.values())
        for law_id in sorted(held):
            needs = gen.held_unlocking_laws(self.laws[law_id], self.laws)
            if needs and not held & set(needs):
                yield f"{law_id} needs one of {', '.join(needs)}"
            for barred in held & set(self.laws[law_id]["disallowing_laws"]):
                yield f"{law_id} is barred by {barred}"


class StartingLawsConsistentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        laws = gen.parse_laws(vanilla_parsed.parsed_entities(("Laws",))["Laws"])
        effects = _load_json("lookup", "scripted_effects.json")
        with open(HISTORY, encoding="utf-8-sig") as f:
            mod_history = dict(_ordered(f.read()))["GLOBAL"]
        cls.countries = {}
        for records in _load_json("history", "countries.json").values():
            for tag, record in records.items():
                called = record.get("scripted_effects", [])
                # Decentralized nations: no monthly pulse, and a baseline of their own.
                if any("native_conscription" in e for e in called):
                    continue
                country = StartingLaws(laws)
                for name in called:
                    if name in effects:
                        country.run(_from_snapshot(effects[name]["body"][1]))
                for law_id in record.get("laws", []):
                    country.activate(law_id)
                for key, value in mod_history:
                    first_pass = key == "every_country" and not any(k == "limit" for k, _ in value)
                    if first_pass or key == f"c:{tag}":
                        country.run(value)
                cls.countries[tag] = country

    def test_no_starting_law_is_forbidden_by_another(self):
        self.assertGreater(len(self.countries), 250)
        broken = collections.defaultdict(list)
        for tag, country in self.countries.items():
            for violation in country.violations():
                broken[violation].append(tag)
        self.assertEqual(dict(broken), {}, "the law sweep would swap these a month in")

    def test_the_papal_states_start_on_guilds(self):
        held = self.countries["PAP"].held
        self.assertEqual(held["lawgroup_economic_system"], "law_traditionalism")
        self.assertEqual(held["lawgroup_antitrust"], "law_guilds_chartered_monopolies")

    def test_the_replay_reads_vanilla_and_the_mod(self):
        self.assertEqual(self.countries["GBR"].held["lawgroup_antitrust"], "law_freedom_of_contract")
        self.assertIn("law_gold_standard", self.countries["GBR"].held.values())
        self.assertEqual(self.countries["SPA"].held["lawgroup_bureaucracy"], "law_appointed_bureaucrats")


if __name__ == "__main__":
    unittest.main()
