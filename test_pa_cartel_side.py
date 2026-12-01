"""Issue #2188: a firm's side on a law that would outlaw its cartel is against it, whatever its stance.

A small firm reads +1 on Antitrust Enforcement (the law table: small firms gain from it), but one holding a cartel
under a monopoly charter (never ended by its Market Power, so it can be small) is threatened by the law (§ 6.4), and
used to campaign for it: te_pa_do_back_side took its sign from the stance. The side is generated from one table
(private_actors_config.CARTEL_OUTLAWING) as te_pa_gen_side_<law>, and every reader that counts a firm for or against a
law reads it. The tests pin the chain for that firm, and that no hand-written reader goes back to the raw stance.
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_private_actors as gen  # noqa: E402
import private_actors_config as cfg  # noqa: E402

GEN_VALUES = "common/script_values/te_pa_gen_values.txt"
GEN_TRIGGERS = "common/scripted_triggers/te_pa_gen_triggers.txt"
GEN_EFFECTS = "common/scripted_effects/te_pa_gen_effects.txt"
TRUST_TRIGGERS = "common/scripted_triggers/te_pa_trust_triggers.txt"
POLITICS_TRIGGERS = "common/scripted_triggers/te_pa_politics_triggers.txt"
POLITICS_EFFECTS = "common/scripted_effects/te_pa_politics_effects.txt"
POLITICS_VALUES = "common/script_values/te_pa_politics_values.txt"
FAVOR_TRIGGERS = "common/scripted_triggers/te_pa_favor_triggers.txt"
FAVOR_VALUES = "common/script_values/te_pa_favor_values.txt"
FAVOR_EFFECTS = "common/scripted_effects/te_pa_favor_effects.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def block(rel: str, name: str) -> str:
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return body[start:end]


def flat(body: str) -> str:
    return " ".join(body.split())


def strip_comments(body: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in body.splitlines())


_PLAN = None


def plan():
    global _PLAN
    if _PLAN is None:
        _PLAN = gen.build_plan(gen.load_state())
    return _PLAN


def law(key: str):
    return next(entry for entry in plan().laws if entry.key == key)


def stance_of(key: str, record: set) -> float:
    """The law table's stance for a firm whose record meets the named conditions (when-terms only), clamped."""
    total = 0.0
    for term in cfg.LAW_TABLE[law(key).group][key].terms:
        if term.kind == "when" and set(term.arg) <= record:
            total += term.weight
    return max(-2, min(2, total))


class SmallChartedFirmTest(unittest.TestCase):
    """A small firm holding a chartered cartel, its country enacting Antitrust Enforcement."""

    LAW = "law_trust_busting"

    def test_the_table_reads_it_for_the_law(self):
        # the premise of the bug: its stance alone is for the law
        self.assertEqual(stance_of(self.LAW, {"small"}), 1)
        self.assertEqual(stance_of(self.LAW, {"big"}), -2)

    def test_the_law_outlaws_its_cartel(self):
        self.assertEqual(cfg.CARTEL_OUTLAWING[self.LAW], "lawful")
        outlaws = flat(block(GEN_TRIGGERS, f"te_pa_gen_outlaws_cartel_{self.LAW}"))
        self.assertEqual(outlaws, f"te_pa_gen_outlaws_cartel_{self.LAW} = {{ has_variable = te_pa_cartel var:te_pa_cartel > 0 "
                                  "te_pa_cartel_lawful = yes")
        # a charter makes its cartel lawful under any law that does not ban every cartel
        lawful = flat(strip_comments(block(TRUST_TRIGGERS, "te_pa_cartel_lawful")))
        self.assertIn("te_pa_cartel_banned = no OR = { has_variable = te_pa_charter", lawful)
        # and the stall's test is the same table's
        self.assertEqual(flat(strip_comments(block(TRUST_TRIGGERS, "te_pa_law_threatens_cartel"))),
                         "te_pa_law_threatens_cartel = { te_pa_gen_enacting_outlaws_cartel = yes")
        enacting = flat(block(GEN_TRIGGERS, "te_pa_gen_enacting_outlaws_cartel"))
        for key in cfg.CARTEL_OUTLAWING:
            with self.subTest(law=key):
                self.assertIn(f"AND = {{ owner = {{ is_enacting_law = law_type:{key} }} "
                              f"te_pa_gen_outlaws_cartel_{key} = yes }}", enacting)

    def test_its_side_is_against(self):
        side = flat(block(GEN_VALUES, f"te_pa_gen_side_{self.LAW}"))
        self.assertEqual(side, f"te_pa_gen_side_{self.LAW} = {{ value = te_pa_gen_stance_{self.LAW} "
                               f"if = {{ limit = {{ te_pa_gen_outlaws_cartel_{self.LAW} = yes }} "
                               f"max = {cfg.CARTEL_SIDE_SECRET} "
                               f"if = {{ limit = {{ var:te_pa_cartel_known ?= 1 }} max = {cfg.CARTEL_SIDE} }} }}")
        # its side, worked: the stance +1 held to at most -2 where the state knows of the cartel
        self.assertEqual(min(stance_of(self.LAW, {"small"}), cfg.CARTEL_SIDE), -2)
        self.assertLess(cfg.CARTEL_SIDE, 0)
        # and to neutral where it does not: the side is shown, and against would give a secret cartel away, while
        # for would have the firm back the law that ends it (a review's finding, 2026-11-30)
        self.assertEqual(min(stance_of(self.LAW, {"small"}), cfg.CARTEL_SIDE_SECRET), 0)
        self.assertEqual(cfg.CARTEL_SIDE_SECRET, 0)
        self.assertIn(f"is_enacting_law = law_type:{self.LAW} }} }} value = te_pa_gen_side_{self.LAW} }}",
                      flat(block(GEN_VALUES, "te_pa_gen_side_enacting")))

    def test_it_backs_the_side_against(self):
        # te_pa_do_back_side's sign: -1, so its money goes against the law
        back = flat(block(POLITICS_EFFECTS, "te_pa_do_back_side"))
        self.assertIn("set_variable = { name = te_pa_stake_sign value = 1 } if = { limit = { te_pa_gen_side_enacting < 0 } "
                      "set_variable = { name = te_pa_stake_sign value = -1 } }", back)
        # it may stall, may not speed, and backs its side (in full: its cartel is at stake)
        self.assertIn("te_pa_gen_side_enacting < 0", flat(block(POLITICS_TRIGGERS, "te_pa_can_stall")))
        self.assertIn("te_pa_gen_side_enacting > 0", flat(block(POLITICS_TRIGGERS, "te_pa_can_speed")))
        self.assertIn("OR = { te_pa_gen_side_enacting > 0 te_pa_gen_side_enacting < 0 }",
                      flat(block(POLITICS_TRIGGERS, "te_pa_can_back_side_but_money")))
        self.assertIn("te_pa_gen_side_enacting", flat(block(POLITICS_VALUES, "te_pa_side_stance_size")))
        self.assertIn("te_pa_v_side_enacting < 0", flat(block(POLITICS_EFFECTS, "te_pa_stake_pick")))

    def test_it_is_counted_against(self):
        for side, test in (("for", ">"), ("against", "<")):
            with self.subTest(side=side):
                self.assertIn(f"te_pa_gen_side_enacting {test} 0", flat(block(POLITICS_VALUES, f"te_pa_side_count_{side}")))
                self.assertIn(f"has_variable = te_pa_init te_pa_gen_side_{self.LAW} {test} 0",
                              flat(block(GEN_VALUES, f"te_pa_gen_tip_n_{side}")))
        # the petition's sides, and the law it would campaign or petition for
        index = law(self.LAW).index
        self.assertIn(f"var:te_pa_pt_law ?= {index} }} }} value = te_pa_gen_side_{self.LAW} }}",
                      flat(block(GEN_VALUES, "te_pa_gen_stance_petition")))
        self.assertIn(f"te_pa_gen_law_pick_open = {{ LAW = {self.LAW} N = {index} SIDE = te_pa_gen_side_{self.LAW} }}",
                      flat(block(GEN_EFFECTS, "te_pa_gen_law_pick")))
        self.assertIn(f"te_pa_gen_law_pick_enacting = {{ LAW = {self.LAW} N = {index} SIDE = te_pa_gen_side_{self.LAW} }}",
                      flat(block(GEN_EFFECTS, "te_pa_gen_law_pick")))
        # its row shows the side
        self.assertIn("FROM = te_pa_g_law_side_enacting TO = te_pa_r_stance_enacting", text(CORE_EFFECTS))

    def test_favor_reads_the_same_side(self):
        self.assertEqual(flat(strip_comments(block(FAVOR_TRIGGERS, "te_pa_fv_opposes"))),
                         "te_pa_fv_opposes = { te_pa_gen_side_enacting < 0")
        self.assertIn("te_pa_gen_side_enacting < 0", flat(block(FAVOR_TRIGGERS, "te_pa_fv_side_free")))
        self.assertEqual(flat(strip_comments(block(FAVOR_VALUES, "te_pa_fv_stance_read"))),
                         "te_pa_fv_stance_read = { value = te_pa_gen_side_enacting")
        self.assertIn("value = te_pa_gen_side_enacting", flat(block(FAVOR_EFFECTS, "te_pa_fv_stamp_stance")))


class OneTableTest(unittest.TestCase):

    def test_every_cartel_law_is_a_covered_signed_law(self):
        keys = {entry.key for entry in plan().laws if entry.row.terms}
        self.assertLessEqual(set(cfg.CARTEL_OUTLAWING), keys)
        self.assertEqual(set(cfg.CARTEL_OUTLAWING.values()), set(cfg.CARTEL_OUTLAWING_TESTS))

    def test_the_banning_laws_are_the_trusts_own(self):
        # te_pa_cartel_banned (a cartel unlawful under any of them) and the table's "any" kind agree
        self.assertIn("te_pa_dominance_illegal = yes", block(TRUST_TRIGGERS, "te_pa_cartel_banned"))
        core = "common/scripted_triggers/te_pa_core_triggers.txt"
        banned = set(re.findall(r"law_type:(\w+)", block(core, "te_pa_dominance_illegal")
                                + block(core, "te_pa_private_ownership_ended")))
        self.assertEqual(banned, {key for key, kind in cfg.CARTEL_OUTLAWING.items() if kind == "any"})

    def test_no_hand_written_reader_counts_the_raw_stance(self):
        # every reader that counts a firm for or against the law being enacted reads its side; the raw stance is the
        # goal's pressure only (te_pa_g_law_enacting, from the pick)
        for folder in ("common/scripted_effects", "common/scripted_triggers", "common/script_values", "gui"):
            for path in sorted((ROOT / folder).glob("te_pa_*")):
                if "_gen_" in path.name:
                    continue
                body = strip_comments(path.read_text(encoding="utf-8-sig"))
                with self.subTest(path=path.name):
                    self.assertNotIn("te_pa_gen_stance_enacting", body)
                    self.assertIsNone(re.search(r"te_pa_gen_stance_law_\w+", body))


if __name__ == "__main__":
    unittest.main()
