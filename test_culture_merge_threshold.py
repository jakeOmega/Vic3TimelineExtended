"""The threshold merges (cross-family spec section 7): Latin American and Pan-Bantu have no core, start once the roster's
qualifying cultures hold half its homeland population with a quarter of each pillar, are founded by the cultures that
qualify at the start, and stall below 40%. These tests pin that shape in the roster and in the generated script."""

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
EFFECTS = ROOT / "common/scripted_effects/te_culture_merge_effects.txt"
VALUES = ROOT / "common/script_values/te_culture_merge_values.txt"

THRESHOLD = tuple(m for m in cfg.MERGES if m.threshold is not None)
TIER3 = tuple(m for m in THRESHOLD if m.threshold.tier == 3)
TIER4 = tuple(m for m in THRESHOLD if m.threshold.tier == 4)
INDIGENOUS = tuple(m for m in TIER4 if m.tech_tier is not None)


def text_of(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def block(text: str, name: str) -> str | None:
    """The body of the top-level ``name = { ... }`` in text, braces matched."""
    match = re.search(r"^%s = \{" % re.escape(name), text, re.M)
    if not match:
        return None
    depth, i = 0, match.end() - 1
    for j in range(i, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i + 1:j]
    raise AssertionError("unbalanced %s" % name)


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


class RosterTest(unittest.TestCase):
    def test_the_threshold_merges(self):
        self.assertEqual({m.key for m in TIER3}, {"latin_american", "pan_bantu"})
        self.assertEqual({m.key for m in TIER4}, {"european", "indian", "middle_eastern", "ethiopian", "pan_american",
                                                  "east_asian", "southeast_asian", "west_african", "native_american",
                                                  "mesoamerican", "native_south_american", "siberian", "pan_asian"})
        # Cross-family spec section 9.5: the indigenous merges take tier 2's technology and years.
        self.assertEqual({m.key: m.tech_tier for m in INDIGENOUS},
                         dict.fromkeys(("native_american", "mesoamerican", "native_south_american", "siberian"), 2))
        by_key = {m.key: m for m in THRESHOLD}
        self.assertEqual(by_key["latin_american"].threshold.lead, "mexican")
        self.assertEqual(by_key["latin_american"].threshold.pillars, ("language_hispanophone", "language_lusophone"))
        self.assertEqual(by_key["pan_bantu"].threshold.lead, "bakongo")
        self.assertEqual(len(by_key["pan_bantu"].threshold.pillars), 4)

    def test_no_core_and_one_culture_per_part_on_the_merge_tier(self):
        vanilla = gen.load_vanilla()
        for merge in THRESHOLD:
            tier = merge.threshold.tier
            self.assertEqual(merge.core, (), merge.key)
            self.assertEqual(merge.cross_family, tier == 4, merge.key)
            self.assertEqual(gen.start_tier(merge, vanilla, cfg.MERGES), tier, merge.key)
            self.assertIn(merge.threshold.lead, [p.cultures[0] for p in merge.optional], merge.key)
            for part in merge.optional:
                self.assertEqual(len(part.cultures), 1, merge.key)
                self.assertEqual(cfg.derive_tier(merge, part.cultures[0], vanilla, cfg.MERGES), tier, part.cultures)

    def test_every_pillar_has_members(self):
        vanilla = gen.load_vanilla()
        for merge in THRESHOLD:
            pillars = gen.pillar_cultures(merge, vanilla, cfg.MERGES)
            self.assertEqual(len(pillars), len(merge.threshold.pillars), merge.key)
            for members in pillars:
                self.assertTrue(members, merge.key)

    def test_latin_keeps_only_romanian(self):
        latin = next(m for m in cfg.MERGES if m.key == "latin")
        self.assertEqual([p.cultures for p in latin.optional], [("romanian",)])

    def test_new_merges_sit_at_the_end(self):
        # The 1-based roster position is the te_cm_in_<c> index a save holds.
        self.assertEqual([m.key for m in cfg.MERGES[-15:]], ["latin_american", "pan_bantu"] + [m.key for m in TIER4])

    def test_tier_4_pillars_are_language_families_and_hand_set_parts_are_outside_the_lead_group(self):
        vanilla = gen.load_vanilla()
        for merge in TIER4:
            # a capstone's pillars are its two peer merges (section 8)
            kind = "merge:" if merge.key == "pan_asian" else "language_group_"
            self.assertTrue(all(p.startswith(kind) for p in merge.threshold.pillars), merge.key)
            lead = cfg.culture_traits(merge.threshold.lead, vanilla, cfg.MERGES)[0]
            for part in merge.optional:
                culture = part.cultures[0]
                heritage = cfg.culture_traits(culture, vanilla, cfg.MERGES)[0]
                same = cfg.trait_group(heritage, vanilla) == cfg.trait_group(lead, vanilla)
                # set by hand exactly where the heritage group differs (spec section 6)
                self.assertEqual(part.tier == 4, not same, "%s/%s" % (merge.key, culture))

    def test_ethnicities_come_from_the_whole_roster(self):
        # The spec weighs by 1836 population, which the snapshot lacks: every roster culture weighs the same.
        plan = {built.merge.result: built for built in gen.build_plan(gen.load_vanilla())}
        for merge in THRESHOLD:
            ethnicities = plan[merge.result].fields["ethnicities"]
            self.assertTrue(1 <= len(ethnicities) <= gen.ROSTER_ETHNICITIES, merge.key)


class TriggersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.triggers = text_of(GEN_TRIGGERS)

    def test_candidate_is_may_reach_and_the_reach(self):
        for merge in THRESHOLD:
            self.assertEqual(squash(block(self.triggers, "te_cmg_%s_is_candidate" % merge.key)),
                             "te_cmg_%s_may_reach = yes var:te_cm_reach_%s ?= 1" % (merge.key, merge.key))
            self.assertIsNotNone(block(self.triggers, "te_cmg_%s_may_reach" % merge.key))

    def test_no_core_ok_and_a_qualifies_per_culture(self):
        for merge in THRESHOLD:
            self.assertIsNone(block(self.triggers, "te_cmg_%s_core_ok" % merge.key), merge.key)
            for culture in gen._joinable_slot_cultures(merge):
                self.assertIsNotNone(block(self.triggers, "te_cmg_%s_%s_qualifies" % (merge.key, culture)), culture)

    def test_can_start_reads_the_reach_the_share_and_each_pillar(self):
        for merge in THRESHOLD:
            body = squash(block(self.triggers, "te_cmg_%s_can_start" % merge.key))
            self.assertIn("text = te_cmg_%s_reach_tt" % merge.key, body)
            # Unset (no census yet) fails, and the comparison is guarded so an unset variable logs nothing.
            self.assertIn("text = te_cmg_%s_share_tt has_variable = te_cm_th_share_%s" % (merge.key, merge.key), body)
            self.assertIn("var:te_cm_th_share_%s >= te_cm_th_start_share" % merge.key, body)
            for index in range(1, len(merge.threshold.pillars) + 1):
                self.assertIn("text = te_cmg_%s_pillar_%d_tt has_variable = te_cm_th_p%d_%s"
                              % (merge.key, index, index, merge.key), body)
                self.assertIn("var:te_cm_th_p%d_%s >= %s" % (index, merge.key, merge.threshold.pillar_share), body)

    def test_complete_once_every_founder_switched(self):
        for merge in THRESHOLD:
            body = squash(block(self.triggers, "te_cmg_%s_core_switched" % merge.key))
            for culture in gen._joinable_slot_cultures(merge):
                self.assertIn("has_global_variable = te_cm_founder_%s_%s" % (merge.key, culture), body)


class EffectsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = text_of(GEN_EFFECTS)

    def test_the_start_marks_its_joins_as_founders(self):
        self.assertIn("set_local_variable = { name = te_cm_starting value = 1 }", squash(block(self.effects, "te_cmg_start")))
        for merge in THRESHOLD:
            body = squash(block(self.effects, "te_cmg_%s_join_ready" % merge.key))
            for culture in gen._joinable_slot_cultures(merge):
                self.assertIn("if = { limit = { has_local_variable = te_cm_starting } set_global_variable = "
                              "{ name = te_cm_founder_%s_%s value = 1 } }" % (merge.key, culture), body)

    def test_the_census_keeps_the_run_gate(self):
        flat = squash(self.effects)
        for merge in THRESHOLD:
            key = merge.key
            self.assertIn("limit = { var:te_cm_th_run_%s ?= 0 } if = { limit = { var:te_cm_th_rshare_%s >= te_cm_th_start_share"
                          % (key, key), flat)
            self.assertIn("OR = { var:te_cm_th_rshare_%s < te_cm_th_stall_share" % key, flat)
            self.assertIn("set_variable = { name = te_cm_th_run_%s value = 0 }" % key, flat)

    def test_conversion_stops_while_the_gate_is_shut(self):
        flat = squash(self.effects)
        for merge in THRESHOLD:
            self.assertIn("scope:te_cm_starter = { NOT = { var:te_cm_th_run_%s ?= 0 } }" % merge.key, flat)

    def test_an_idle_merge_measures_its_reach(self):
        flat = squash(block(self.effects, "te_cmg_census_all") or self.effects)
        for merge in THRESHOLD:
            self.assertIn("te_cm_th_reach = { MERGE = %s }" % merge.key, flat)
            self.assertIn("name = te_cm_roster_%s" % merge.key, flat)

    def test_the_reach_helper_and_its_figures(self):
        reach = squash(block(text_of(EFFECTS), "te_cm_th_reach"))
        self.assertIn("has_global_variable = te_cm_roster_$MERGE$", reach)
        self.assertIn("te_cm_th_reach_share", reach)
        values = squash(text_of(VALUES))
        for name, figure in (("te_cm_th_start_share", "0.50"), ("te_cm_th_stall_share", "0.40"),
                             ("te_cm_th_pillar_share", "0.25"), ("te_cm_th_reach_share", "0.30")):
            self.assertIn("%s = %s" % (name, figure), values)


if __name__ == "__main__":
    unittest.main()
