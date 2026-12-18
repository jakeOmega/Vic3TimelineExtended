"""The Pan-Asian capstone (cross-family spec section 8): a threshold merge whose two pillars are the peer merges East
Asian and Southeast Asian, each met at half its homeland population, that waits until one of the two is complete. Its
chains reach depth four (Javan, Indonesian, Pan-Malay, Southeast Asian, Pan-Asian), so the code that follows a chain
(fervor copy order, the switched-result resolver, homeland removal, formable injection) is pinned at that depth here."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import culture_merges_config as cfg  # noqa: E402
import gen_culture_merges as gen  # noqa: E402

GEN_EFFECTS = ROOT / "common/scripted_effects/te_culture_merges_generated_effects.txt"
GEN_TRIGGERS = ROOT / "common/scripted_triggers/te_culture_merges_generated_triggers.txt"
DEFINITIONS = ROOT / "common/country_definitions/zz_te_culture_merge_definitions.txt"
VALUES = ROOT / "common/script_values/te_culture_merge_values.txt"
GATES = ROOT / "common/scripted_triggers/te_culture_merge_gate_triggers.txt"

PAN_ASIAN = cfg.merge_by_key("pan_asian")
# The longest chain: each culture switches into the next.
CHAIN = ["javan", "cm_indonesian", "cm_pan_malay", "cm_southeast_asian", "cm_pan_asian"]


def text_of(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def block(text: str, name: str) -> str:
    """The body of the top-level ``name = { ... }`` in text, braces matched."""
    match = re.search(r"^%s = \{" % re.escape(name), text, re.M)
    if match is None:
        raise AssertionError("no %s" % name)
    depth = 0
    for j in range(match.end() - 1, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[match.end():j]
    raise AssertionError("unbalanced %s" % name)


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


class RosterTest(unittest.TestCase):
    def test_the_capstone_sits_last_over_its_two_peers(self):
        self.assertIs(cfg.MERGES[-1], PAN_ASIAN)
        self.assertEqual(PAN_ASIAN.threshold.pillars, ("merge:east_asian", "merge:southeast_asian"))
        self.assertEqual(PAN_ASIAN.threshold.tier, 4)
        self.assertIsNone(PAN_ASIAN.tech_tier)
        self.assertTrue(PAN_ASIAN.cross_family)
        self.assertEqual(PAN_ASIAN.threshold.lead, "han")
        self.assertEqual(PAN_ASIAN.gate.trigger, "te_cm_gate_asian_peer_complete")
        self.assertTrue(PAN_ASIAN.gate.milestone)
        self.assertIn("east_asian", cfg.merge_by_key("southeast_asian").peers)

    def test_its_roster_is_both_peers_rosters_and_their_results(self):
        mine = {p.cultures[0] for p in PAN_ASIAN.optional}
        for key in ("east_asian", "southeast_asian"):
            peer = cfg.merge_by_key(key)
            self.assertLessEqual({p.cultures[0] for p in peer.optional}, mine, key)
            self.assertIn(peer.result, mine, key)

    def test_a_pillar_is_a_peer_merges_roster_and_result(self):
        vanilla = gen.load_vanilla()
        east, south = gen.pillar_cultures(PAN_ASIAN, vanilla, cfg.MERGES)
        self.assertIn("han", east)
        self.assertIn("cm_east_asian", east)
        self.assertNotIn("javan", east)
        self.assertIn("javan", south)
        self.assertIn("cm_southeast_asian", south)
        self.assertIn("cm_pan_malay", south)
        # Vietnamese and Zhuang are in both peers' rosters, so in both pillars.
        self.assertIn("vietnamese", east)
        self.assertIn("vietnamese", south)

    def test_the_pillar_share_is_half(self):
        self.assertEqual(PAN_ASIAN.threshold.pillar_share, "te_cm_th_capstone_pillar_share")
        self.assertRegex(text_of(VALUES), r"(?m)^te_cm_th_capstone_pillar_share = 0\.50\s*$")
        # Every other threshold merge keeps the quarter.
        for merge in cfg.MERGES:
            if merge.threshold is not None and merge is not PAN_ASIAN:
                self.assertEqual(merge.threshold.pillar_share, "te_cm_th_pillar_share", merge.key)

    def test_validate_refuses_a_pillar_no_part_belongs_to(self):
        import dataclasses
        vanilla = gen.load_vanilla()
        broken = dataclasses.replace(
            PAN_ASIAN, threshold=dataclasses.replace(PAN_ASIAN.threshold, pillars=("merge:east_asian", "merge:european")))
        errors = cfg.validate(vanilla, cfg.MERGES[:-1] + (broken,))
        self.assertTrue(any("no part belongs to pillar merge:european" in e for e in errors), errors)


class ScriptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.triggers = text_of(GEN_TRIGGERS)
        cls.effects = text_of(GEN_EFFECTS)

    def test_can_start_reads_the_gate_and_half_of_each_peer(self):
        body = squash(block(self.triggers, "te_cmg_pan_asian_can_start"))
        self.assertIn("te_cmg_pan_asian_gate_ok = yes", body)
        self.assertIn("var:te_cm_th_p1_pan_asian >= te_cm_th_capstone_pillar_share", body)
        self.assertIn("var:te_cm_th_p2_pan_asian >= te_cm_th_capstone_pillar_share", body)
        self.assertIn("te_cm_tier_tech = { TIER = 4 }", body)
        self.assertNotIn("te_cm_th_pillar_share ", body + " ")

    def test_the_gate_is_one_peer_complete(self):
        body = squash(block(text_of(GATES), "te_cm_gate_asian_peer_complete"))
        self.assertEqual(body, "OR = { global_var:te_cm_state_east_asian ?= 2 global_var:te_cm_state_southeast_asian ?= 2 }")

    def test_the_peer_results_switch_into_the_capstone(self):
        for key in ("east_asian", "southeast_asian"):
            self.assertTrue(gen.result_can_switch(cfg.merge_by_key(key), cfg.MERGES), key)
        self.assertFalse(gen.result_can_switch(PAN_ASIAN, cfg.MERGES))


class ChainDepthTest(unittest.TestCase):
    """Cross-family spec section 8: chains reach depth four."""

    def test_successors_follow_the_whole_chain(self):
        for i, culture in enumerate(CHAIN[:-1]):
            self.assertLessEqual(set(CHAIN[i + 1:]), cfg.successors_of(culture), culture)

    def test_fervor_copy_runs_from_the_top_of_the_chain_down(self):
        order = gen.fervor_copy_order(cfg.MERGES)
        # A culture copies from the one it switched into, so that one comes first.
        positions = [order.index(c) for c in CHAIN[:-1]]
        self.assertEqual(positions, sorted(positions, reverse=True))

    def test_the_resolver_takes_the_lowest_result_first(self):
        body = block(self.effects_text(), "te_cmg_resolve_switched_result")
        found = [c for c in re.findall(r"has_global_variable = te_cm_switched_(\w+)", body) if c in CHAIN]
        self.assertEqual(found, ["cm_indonesian", "cm_pan_malay", "cm_southeast_asian"])

    def test_a_chain_settles_in_one_pass_of_the_resolver(self):
        """Every culture in the chain switched: the resolver, run once from cm_indonesian, ends at cm_pan_asian."""
        body = block(self.effects_text(), "te_cmg_resolve_switched_result")
        steps = re.findall(r"has_global_variable = te_cm_switched_(\w+)\s+scope:te_cm_switched_result \?= cu:(\w+)", body)
        switched_into = {"cm_indonesian": "cm_pan_malay", "cm_pan_malay": "cm_southeast_asian",
                         "cm_southeast_asian": "cm_pan_asian"}
        scope = "cm_indonesian"
        for culture, _ in steps:
            if culture == scope and culture in switched_into:
                scope = switched_into[culture]
        self.assertEqual(scope, "cm_pan_asian")

    def test_homeland_removal_knows_every_switched_culture_of_the_chain(self):
        triggers = text_of(GEN_TRIGGERS)
        switched = block(triggers, "te_cmg_is_switched_part")
        kept = block(triggers, "te_cmg_switched_part_kept")
        for culture in CHAIN[:-1]:
            self.assertIn("this = cu:%s" % culture, switched, culture)
            self.assertIn("this = cu:%s" % culture, kept, culture)

    def test_a_formable_of_the_chains_bottom_lists_every_result_above_it(self):
        idn = squash(block(text_of(DEFINITIONS), "INJECT:IDN"))
        for culture in CHAIN[1:]:
            self.assertIn(culture, idn, culture)

    @staticmethod
    def effects_text() -> str:
        return text_of(GEN_EFFECTS)


if __name__ == "__main__":
    unittest.main()
