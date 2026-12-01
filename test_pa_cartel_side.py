"""Issue #2188: a firm's side on a law that would outlaw its cartel or take its monopoly charter is against it,
whatever its stance.

A small firm reads +1 on Antitrust Enforcement (the law table: small firms gain from it), but one holding a monopoly
charter (its cartel never ended by its Market Power, so the firm can be small) would lose the charter to it, since the
law forbids monopolies (§ 6.4), and used to campaign for it: te_pa_do_back_side took its sign from the stance. A charter
keeps a cartel lawful under every law but the outright bans, so the laws that end a lawful cartel (Antitrust
Enforcement, Regulated Utilities, Dirigiste Policy) never end a chartered one (the second review); what threatens a
chartered firm is a law that forbids monopolies (the config's MONOPOLY_FORBIDDING, the laws that carry
country_forbid_monopoly_bool). The side is generated from those tables as te_pa_gen_side_<law>, and every reader that
counts a firm for or against a law reads it, the goal's pressure from the law being enacted and its reason too. The tests
pin the chain for that firm, the kinds for each kind of cartel, the monopoly table against the laws, and that no
hand-written reader goes back to the raw stance.
"""

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_private_actors as gen  # noqa: E402
import private_actors_config as cfg  # noqa: E402
from paradox_file_parser import ParadoxFileParser  # noqa: E402

GEN_VALUES = "common/script_values/te_pa_gen_values.txt"
GOALS_VALUES = "common/script_values/te_pa_goals_values.txt"
GOALS_EFFECTS = "common/scripted_effects/te_pa_goals_effects.txt"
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

    def test_the_law_takes_its_charter(self):
        # the second review: a charter keeps the cartel lawful under Antitrust Enforcement, so the law does not end it;
        # it takes the charter, the engine's own monopoly, since the law forbids monopolies
        self.assertEqual(cfg.cartel_threat_kinds(self.LAW), ("lawful", "monopoly"))
        self.assertIn(self.LAW, cfg.MONOPOLY_FORBIDDING)
        outlaws = flat(block(GEN_TRIGGERS, f"te_pa_gen_outlaws_cartel_{self.LAW}"))
        self.assertEqual(outlaws, f"te_pa_gen_outlaws_cartel_{self.LAW} = {{ has_variable = te_pa_cartel var:te_pa_cartel > 0 "
                                  "OR = { AND = { te_pa_cartel_lawful = yes NOT = { has_variable = te_pa_charter } } "
                                  "has_variable = te_pa_charter }")
        # a charter makes its cartel lawful under any law that does not ban every cartel
        lawful = flat(strip_comments(block(TRUST_TRIGGERS, "te_pa_cartel_lawful")))
        self.assertIn("te_pa_cartel_banned = no OR = { has_variable = te_pa_charter", lawful)
        # and the stall's test is the same tables'
        self.assertEqual(flat(strip_comments(block(TRUST_TRIGGERS, "te_pa_law_threatens_cartel"))),
                         "te_pa_law_threatens_cartel = { te_pa_gen_enacting_outlaws_cartel = yes")
        enacting = flat(block(GEN_TRIGGERS, "te_pa_gen_enacting_outlaws_cartel"))
        for key in set(cfg.CARTEL_OUTLAWING) | set(cfg.MONOPOLY_FORBIDDING):
            with self.subTest(law=key):
                self.assertIn(f"AND = {{ owner = {{ is_enacting_law = law_type:{key} }} "
                              f"te_pa_gen_outlaws_cartel_{key} = yes }}", enacting)

    def test_its_side_is_against(self):
        side = flat(block(GEN_VALUES, f"te_pa_gen_side_{self.LAW}"))
        self.assertEqual(side, f"te_pa_gen_side_{self.LAW} = {{ value = te_pa_gen_stance_{self.LAW} "
                               f"if = {{ limit = {{ te_pa_gen_outlaws_cartel_{self.LAW} = yes }} "
                               f"max = {cfg.CARTEL_SIDE_SECRET} "
                               f"if = {{ limit = {{ var:te_pa_cartel_known ?= 1 }} max = {cfg.CARTEL_SIDE} }} }}")
        # its side, worked: the stance +1 held to at most -2 where the state knows of the cartel (a chartered one always
        # is: te_pa_charter_grant sets te_pa_cartel_known)
        self.assertEqual(min(stance_of(self.LAW, {"small"}), cfg.CARTEL_SIDE), -2)
        self.assertIn("set_variable = { name = te_pa_cartel_known value = 1 }",
                      flat(block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_charter_grant")))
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
        # it may stall, may not speed, and backs its side (in full: its charter is at stake)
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


FACTS = {
    # each test line of CARTEL_OUTLAWING_TESTS, read against a firm's facts
    "te_pa_cartel_lawful = yes": lambda f: f["lawful"],
    "NOT = { has_variable = te_pa_charter }": lambda f: not f["charter"],
    "has_variable = te_pa_charter": lambda f: f["charter"],
    "te_pa_cartel_utility = yes": lambda f: f["utility"],
    "NOT = { var:te_pa_posture ?= 1 }": lambda f: not f["favored"],
}


def threatened(key: str, charter: bool, lawful: bool, utility: bool = False, favored: bool = False) -> bool:
    """Whether the law, enacted, would outlaw the cartel or take the charter of a firm with these facts (one holding a
    cartel), by the config's kinds and tests."""
    facts = {"charter": charter, "lawful": lawful or charter, "utility": utility, "favored": favored}
    return any(all(FACTS[test](facts) for test in cfg.CARTEL_OUTLAWING_TESTS[kind])
               for kind in cfg.cartel_threat_kinds(key))


class ChartedCartelTest(unittest.TestCase):
    """The second review: a charter keeps a cartel lawful under every law but the outright bans (te_pa_cartel_lawful's
    charter clause; te_pa_cartel_quarter ends a chartered cartel only under a ban), so only a ban or a law that forbids
    monopolies threatens a chartered firm."""

    def test_every_test_line_is_read(self):
        lines = {test for tests in cfg.CARTEL_OUTLAWING_TESTS.values() for test in tests}
        self.assertEqual(lines, set(FACTS))

    def test_a_chartered_cartel_is_never_ended_but_by_a_ban(self):
        quarter = flat(block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_cartel_quarter"))
        self.assertIn("OR = { te_pa_cartel_banned = yes AND = { NOT = { has_variable = te_pa_charter } "
                      "te_pa_v_power < te_pa_cartel_end_value } }", quarter)

    def test_what_threatens_a_chartered_firm(self):
        for key, expected in (("law_regulated_utilities", False), ("law_dirigisme", False),
                              ("law_trust_busting", True), ("law_laissez_faire", True),
                              ("law_command_economy", True), ("law_cooperative_ownership", True),
                              ("law_command_cooperative_economy", True)):
            with self.subTest(law=key):
                # a chartered utility firm not Favored: the most any of the cartel kinds could ask of it
                self.assertEqual(threatened(key, charter=True, lawful=True, utility=True), expected)

    def test_what_threatens_an_unchartered_lawful_cartel(self):
        self.assertTrue(threatened("law_trust_busting", charter=False, lawful=True))
        self.assertTrue(threatened("law_regulated_utilities", charter=False, lawful=True, utility=True))
        self.assertFalse(threatened("law_regulated_utilities", charter=False, lawful=True, utility=False))
        self.assertTrue(threatened("law_dirigisme", charter=False, lawful=True))
        self.assertFalse(threatened("law_dirigisme", charter=False, lawful=True, favored=True))
        self.assertFalse(threatened("law_laissez_faire", charter=False, lawful=True))
        # an unlawful (secret) cartel is no lawful kind's: the law in force has outlawed it already
        self.assertFalse(threatened("law_trust_busting", charter=False, lawful=False))

    def test_the_generated_triggers_carry_the_tests(self):
        for key in set(cfg.CARTEL_OUTLAWING) | set(cfg.MONOPOLY_FORBIDDING):
            body = flat(block(GEN_TRIGGERS, f"te_pa_gen_outlaws_cartel_{key}"))
            for kind in cfg.cartel_threat_kinds(key):
                for test in cfg.CARTEL_OUTLAWING_TESTS[kind]:
                    with self.subTest(law=key, test=test):
                        self.assertIn(test, body)


def _modifier_forbids(entry) -> bool:
    """A parsed law (ParadoxFileParser's shape) whose modifier block carries country_forbid_monopoly_bool = yes."""
    for part in entry if isinstance(entry, list) else [entry]:
        if not isinstance(part, dict):
            continue
        modifier = part.get("modifier")
        if not modifier:
            continue
        blocks = modifier[1] if isinstance(modifier[0], list) else [modifier[1]]
        for block_ in blocks:
            if isinstance(block_, dict) and "country_forbid_monopoly_bool" in block_:
                op, value = block_["country_forbid_monopoly_bool"]
                if value == "yes":
                    return True
    return False


def monopoly_forbidding_laws() -> set:
    """The laws that carry country_forbid_monopoly_bool: vanilla's (vanilla_parsed/common/laws.json), with the mod's
    laws over them (common/laws: a plain or REPLACE: entry replaces vanilla's, an INJECT: one adds to it)."""
    vanilla = json.loads((ROOT / "vanilla_parsed/common/laws.json").read_text(encoding="utf-8"))
    forbids = {name for name, (_op, body) in vanilla.items()
               if "country_forbid_monopoly_bool" in body.get("modifier", ["=", {}])[1]
               and body["modifier"][1]["country_forbid_monopoly_bool"][1] == "yes"}
    parser = ParadoxFileParser()
    for path in sorted((ROOT / "common/laws").glob("*.txt")):
        tree = parser.parse_object(parser.tokenize("{" + path.read_text(encoding="utf-8-sig") + "}"))[0]
        for key, (_op, value) in tree.items():
            mode, _, name = key.rpartition(":")
            if not name.startswith("law_"):
                continue
            if _modifier_forbids(value):
                forbids.add(name)
            elif mode != "INJECT":
                forbids.discard(name)
    return forbids


class MonopolyTableTest(unittest.TestCase):

    def test_the_table_is_the_laws_that_forbid_monopolies(self):
        self.assertEqual(set(cfg.MONOPOLY_FORBIDDING), monopoly_forbidding_laws())
        self.assertIn("law_trust_busting", cfg.MONOPOLY_FORBIDDING)

    def test_each_is_a_covered_signed_law(self):
        keys = {entry.key for entry in plan().laws if entry.row.terms}
        self.assertLessEqual(set(cfg.MONOPOLY_FORBIDDING), keys)

    def test_the_charter_is_the_engines_monopoly(self):
        self.assertIn("add_company_monopoly", text(GEN_EFFECTS))
        self.assertIn("te_pa_gen_charter_grant = yes",
                      flat(block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_charter_grant")))


class PressureReadsTheSideTest(unittest.TestCase):
    """The second review: the goal's pressure from the law being enacted and its reason read the side, so a row never
    says a law the firm is against would favor it."""

    def test_the_pressure(self):
        self.assertIn("subtract = te_pa_v_side_enacting", flat(block(GOALS_VALUES, "te_pa_p_law_enacting_against")))
        self.assertIn("value = te_pa_v_side_enacting", flat(block(GOALS_VALUES, "te_pa_p_law_enacting_for")))
        self.assertIn("min = te_pa_v_side_enacting", flat(block(POLITICS_VALUES, "te_pa_press_stake_weight")))

    def test_the_reasons(self):
        reasons = flat(block(GOALS_EFFECTS, "te_pa_reason_law_write"))
        self.assertIn("limit = { te_pa_v_side_enacting < 0 } set_variable = { name = te_pa_reason value = 42 } "
                      "set_variable = { name = te_pa_reason_val value = te_pa_v_side_enacting }", reasons)
        self.assertIn("set_variable = { name = te_pa_reason value = 43 } "
                      "set_variable = { name = te_pa_reason_val value = te_pa_v_side_enacting }", reasons)
        self.assertNotIn("te_pa_v_law_enacting", reasons)

    def test_the_stance_is_read_only_for_a_labor_law(self):
        # te_pa_v_law_enacting (the stance) is left to the labor law's pressure and reason (no labor law is in the
        # cartel tables, so there stance and side agree)
        labor = {law for law in cfg.LAW_TABLE.get("lawgroup_labor_rights", {})}
        self.assertFalse(labor & (set(cfg.CARTEL_OUTLAWING) | set(cfg.MONOPOLY_FORBIDDING)))
        for group in cfg.LABOR_LAW_GROUPS:
            with self.subTest(group=group):
                self.assertFalse(set(cfg.LAW_TABLE.get(group, {})) & (set(cfg.CARTEL_OUTLAWING)
                                                                         | set(cfg.MONOPOLY_FORBIDDING)))
        readers = set()
        for rel in (GOALS_VALUES, GOALS_EFFECTS, POLITICS_VALUES):
            body = strip_comments(text(rel))
            starts = [(m.start(), m.group(1)) for m in re.finditer(r"^(\w+) = ", body, re.M)]
            for (start, name), (end, _next) in zip(starts, starts[1:] + [(len(body), "")]):
                if name != "te_pa_v_law_enacting" and "te_pa_v_law_enacting" in body[start:end]:
                    readers.add(name)
        self.assertEqual(sorted(readers), ["te_pa_p_labor_law", "te_pa_reason_write"])


class OneTableTest(unittest.TestCase):

    def test_every_cartel_law_is_a_covered_signed_law(self):
        keys = {entry.key for entry in plan().laws if entry.row.terms}
        self.assertLessEqual(set(cfg.CARTEL_OUTLAWING), keys)
        self.assertEqual(set(cfg.CARTEL_OUTLAWING.values()) | {"monopoly"}, set(cfg.CARTEL_OUTLAWING_TESTS))

    def test_the_banning_laws_are_the_trusts_own(self):
        # te_pa_cartel_banned (a cartel unlawful under any of them) and the table's "any" kind agree
        self.assertIn("te_pa_dominance_illegal = yes", block(TRUST_TRIGGERS, "te_pa_cartel_banned"))
        core = "common/scripted_triggers/te_pa_core_triggers.txt"
        banned = set(re.findall(r"law_type:(\w+)", block(core, "te_pa_dominance_illegal")
                                + block(core, "te_pa_private_ownership_ended")))
        self.assertEqual(banned, {key for key, kind in cfg.CARTEL_OUTLAWING.items() if kind == "any"})

    def test_no_hand_written_reader_counts_the_raw_stance(self):
        # every reader that counts a firm for or against the law being enacted reads its side, the goal's pressure from
        # it too; the raw stance (te_pa_g_law_enacting, from the pick) is a labor law's pressure only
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
