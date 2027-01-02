"""The mod's one-off treaty articles carry vanilla 1.15's `is_one_time` and not `can_be_renegotiated` (#1407).

An article that does its work once, at entry into force, and reverts nothing at the end takes `is_one_time`, as every
vanilla one-time article does (transfer state, ship, subject and debt, recognize independence, join a power bloc): the
AI then withdraws once the binding period ends from a treaty that mostly gave it one-offs, and stops paying upkeep for
nothing. None of vanilla's also carries `can_be_renegotiated`, which would re-run the hook on a renegotiation
(scripting_best_practices.md § "1.15: renegotiation re-runs on_entry_into_force").

An ongoing article takes `can_be_renegotiated`. The engine counts every article without it as one-time when a treaty
is renegotiated: the AI then refuses with "-1000 from refusing to renegotiate a Treaty with one-time Articles", as a
lone Reduce Subject Liberty did until 2026-12-12. Only an article whose `on_entry_into_force` must not run twice may
stay locked (LOCKED_ONGOING), as vanilla's law commitment does.

    python3 test_treaty_one_time_articles.py
"""
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent

ONE_OFFS = {
    "disband_company", "seize_company", "return_cultural_property", "surrender_monument", "te_cede_colony",
    "population_transfer", "te_reparations", "te_government_loan",
}

# Ongoing articles kept out of renegotiation on purpose: each has an on_entry_into_force that a renegotiation would
# re-run (scripting_best_practices.md § "1.15: renegotiation re-runs on_entry_into_force").
# The two canal articles are te_io_jp_tolls' own (joint_projects.md).
# te_war_aid_payment (war_aid.md) and te_arms_shipment: the latter marks a treaty script makes, resizes and ends (lend_lease.md): anything a player added to one would go with it.
LOCKED_ONGOING = {"nuclear_disarmament", "nuclear_program_pause", "forced_disarmament", "te_arms_shipment", "te_war_aid_payment",
                  "te_io_canal_passage", "te_io_canal_free"}


def unwrap(value):
    while isinstance(value, tuple) and len(value) == 2 and value[0] in ("=", "?="):
        value = value[1]
    return value


def articles():
    out = {}
    for path in sorted((ROOT / "common" / "treaty_articles").glob("*.txt")):
        parser = ParadoxFileParser()
        parser.parse_file(str(path), apply_directives=False)
        for name, body in parser.data.items():
            body = unwrap(body)
            if isinstance(body, dict) and not name.startswith("INJECT:"):
                out[name] = [str(f) for f in unwrap(body.get("flags")) or []]
    return out


def entry_hooks():
    out = set()
    for path in sorted((ROOT / "common" / "treaty_articles").glob("*.txt")):
        parser = ParadoxFileParser()
        parser.parse_file(str(path), apply_directives=False)
        for name, body in parser.data.items():
            body = unwrap(body)
            if isinstance(body, dict) and "on_entry_into_force" in body:
                out.add(name)
    return out


class OneTimeArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.flags = articles()

    def test_the_one_offs_are_one_time(self):
        self.assertEqual(sorted(ONE_OFFS - set(self.flags)), [], "a one-off article no longer exists: update ONE_OFFS")
        for name in sorted(ONE_OFFS):
            with self.subTest(article=name):
                self.assertIn("is_one_time", self.flags[name])

    def test_no_one_time_article_is_renegotiable(self):
        both = sorted(n for n, f in self.flags.items() if "is_one_time" in f and "can_be_renegotiated" in f)
        self.assertEqual(both, [])

    def test_one_time_articles_are_the_listed_ones(self):
        """A new one-off joins ONE_OFFS; an article that takes the flag without being one is a mistake."""
        self.assertEqual(sorted(n for n, f in self.flags.items() if "is_one_time" in f
                                and n != "REPLACE:join_power_bloc"),  # vanilla's own, copied
                         sorted(ONE_OFFS))

    def test_ongoing_articles_are_renegotiable(self):
        """An article that is not one-time is renegotiable, or listed in LOCKED_ONGOING with an entry hook."""
        locked = sorted(n for n, f in self.flags.items() if "is_one_time" not in f and "can_be_renegotiated" not in f)
        self.assertEqual(locked, sorted(LOCKED_ONGOING))
        hooks = entry_hooks()
        for name in sorted(LOCKED_ONGOING):
            with self.subTest(article=name):
                self.assertIn(name, hooks, "no entry hook left to protect: give it can_be_renegotiated")


if __name__ == "__main__":
    unittest.main()
