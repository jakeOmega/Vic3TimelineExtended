"""Private Actors organizations, slice C: the identity slots (docs/superpowers/specs/2026-12-01-pa-organizations-design.md
§ 14; te_pa_org_slot_effects.txt).

Pinned:

- the ranking (§ 14, the owner's "as long as it is the 4 largest"): a Python model of the quarter's ranking, on the
  constants the script reads (te_pa_org_slot_values.txt, te_pa_org_found_support), over sequences of readings: the free
  slots go to the largest movements above the founding floor; with none free the largest without a slot challenges a
  waiting record first, else the smallest; it displaces only past both margins (1.25 times and 1 point more), at two
  readings running, once the slot has been held four quarters, a waiting record at the first reading; a reading that
  fails resets the count. Then the script's own steps in that shape;
- the generated dispatch: the slot types are the hostable types whose definition picks a culture or a religion
  (Plan.ma_keyed), all hosted (MA_HOSTED), each reached through a slot alone; te_pa_gen_ma_each_slot, each_type,
  type_do, slot_find (its comparison only with the movement's own link, its people by te_pa_gen_org_people), listed,
  of and won, for every slot 1 to ORG_SLOT_N;
- the wiring: the attach finds its slot first and founds only with one; the quarter ranks behind the slot host and
  never on an uprising; the month lets an unhosted slot go; a revolution's mark is slot-aware; a seceded country starts
  with none; ledger 369's text, loc and probe row; the three self-checks.

Run: .venv/bin/python -m pytest test_pa_org_slot.py -q
"""

import re
import sys
import unittest
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_ai_probe as probe  # noqa: E402
import gen_private_actors as gen  # noqa: E402
import private_actors_config as cfg  # noqa: E402

SLOT_EFFECTS = "common/scripted_effects/te_pa_org_slot_effects.txt"
SLOT_TRIGGERS = "common/scripted_triggers/te_pa_org_slot_triggers.txt"
SLOT_VALUES = "common/script_values/te_pa_org_slot_values.txt"
ORG_VALUES = "common/script_values/te_pa_org_values.txt"
GEN_EFFECTS = "common/scripted_effects/te_pa_gen_effects.txt"
GEN_TRIGGERS = "common/scripted_triggers/te_pa_gen_triggers.txt"
MA_EFFECTS = "common/scripted_effects/te_pa_ma_effects.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
ORG_EFFECTS = "common/scripted_effects/te_pa_org_effects.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
MESSAGES = "common/messages/te_pa_org_slot_messages.txt"
LOC_MISC = "localization/english/te_miscellaneous_l_english.yml"
LOC_NOTES = "localization/english/te_notifications_l_english.yml"

# The types whose definition picks a culture or a religion for each movement (§ 14), and whose people each speaks for.
SLOT_PEOPLE = {
    "movement_cultural_minority": "culture", "movement_slave_revolt": "culture",
    "movement_religious_minority": "religion", "movement_muslim_nationalist": "religion",
    "movement_hindu_nationalist": "religion",
    # slice E (§ 7.5): the pan-religious type the mod adds, one a faith
    "movement_pan_religious": "religion",
}

_PLAN = None


def plan():
    global _PLAN
    if _PLAN is None:
        _PLAN = gen.build_plan(gen.load_state(ROOT))
    return _PLAN


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def block(rel: str, name: str) -> str:
    """A top-level definition's body, comments stripped."""
    source = text(rel)
    m = re.search(rf"^{re.escape(name)} = \{{", source, re.M)
    assert m, f"no {name} in {rel}"
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(source[i], 0)
        if depth == 0:
            return "\n".join(line.split("#", 1)[0] for line in source[m.end():i].splitlines())
        i += 1


def flat(body: str) -> str:
    return " ".join(body.split())


def value(rel: str, name: str) -> float:
    m = re.search(rf"^{re.escape(name)} = (-?[0-9.]+)\s*$", text(rel), re.M)
    assert m, f"no literal {name} in {rel}"
    return float(m.group(1))


# ---------------------------------------------------------------------------
# The ranking's model (§ 14)
# ---------------------------------------------------------------------------

MULT = value(SLOT_VALUES, "te_pa_org_slot_margin_mult")
ADD = value(SLOT_VALUES, "te_pa_org_slot_margin_add")
READINGS = int(value(SLOT_VALUES, "te_pa_org_slot_readings"))
HOLD = int(value(SLOT_VALUES, "te_pa_org_slot_hold_months"))
FLOOR = value(ORG_VALUES, "te_pa_org_found_support")


@dataclass
class Slot:
    who: str
    since: int


@dataclass
class Country:
    """The slots (None free) and each movement's challenge count, as te_pa_org_slots_rank keeps them."""
    slots: list = field(default_factory=lambda: [None] * cfg.ORG_SLOT_N)
    chal: dict = field(default_factory=dict)
    closed: list = field(default_factory=list)

    def rank(self, month: int, support: dict) -> None:
        """One quarter's ranking. `support` is every movement of a slot type that exists, by name; a slotted one
        absent from it waits (its record in the mirror, reading 0)."""
        held = {s.who for s in self.slots if s}
        candidates = sorted((m for m, v in support.items() if m not in held and v >= FLOOR),
                            key=lambda m: -support[m])
        # a free slot to the largest without one, lowest slot first
        for n, s in enumerate(self.slots):
            if s is None and candidates:
                self.slots[n] = Slot(candidates.pop(0), month)
                self.chal.pop(self.slots[n].who, None)
        challenger = candidates[0] if candidates and None not in self.slots else None
        if challenger is not None:
            waiting = [n for n, s in enumerate(self.slots) if s.who not in support]
            if waiting:
                tgt, tgt_sup, wait = waiting[0], 0.0, True
            else:
                tgt = min(range(len(self.slots)), key=lambda n: (support[self.slots[n].who], n))
                tgt_sup, wait = support[self.slots[tgt].who], False
            sup = support[challenger]
            if sup >= tgt_sup * MULT and sup >= tgt_sup + ADD:
                self.chal[challenger] = min(self.chal.get(challenger, 0) + 1, READINGS)
                if self.slots[tgt].since <= month - HOLD and (wait or self.chal[challenger] >= READINGS):
                    self.closed.append(self.slots[tgt].who)
                    self.slots[tgt] = Slot(challenger, month)
                    self.chal.pop(challenger, None)
            else:
                self.chal.pop(challenger, None)
        for m in list(self.chal):
            if m != challenger:
                del self.chal[m]

    def holders(self) -> set:
        return {s.who for s in self.slots if s}


class RankingModelTest(unittest.TestCase):
    def test_constants(self):
        # § 14: "the four largest"; the margins of § 8.4's pattern; two readings; four quarters
        self.assertEqual(cfg.ORG_SLOT_N, 4)
        self.assertEqual((MULT, ADD, READINGS, HOLD), (1.25, 0.01, 2, 12))
        self.assertEqual(FLOOR, 0.03)

    def test_free_slots_go_to_the_largest_above_the_floor(self):
        c = Country()
        c.rank(0, {"a": 0.05, "b": 0.20, "c": 0.10, "d": 0.04, "e": 0.08, "f": 0.02})
        self.assertEqual(c.holders(), {"b", "c", "e", "a"})
        c = Country()
        c.rank(0, {"a": 0.05, "f": 0.02, "g": 0.029})
        self.assertEqual(c.holders(), {"a"})

    def test_like_sizes_never_swap(self):
        c = Country()
        c.rank(0, {"a": 0.10, "b": 0.10, "c": 0.10, "d": 0.10})
        for month in range(3, 120, 3):
            c.rank(month, {"a": 0.10, "b": 0.10, "c": 0.10, "d": 0.10, "e": 0.12})
        self.assertNotIn("e", c.holders())
        self.assertEqual(c.closed, [])

    def test_two_readings_running_displace_the_smallest(self):
        c = Country()
        c.rank(0, {"a": 0.10, "b": 0.20, "c": 0.30, "d": 0.40})
        big = {"a": 0.10, "b": 0.20, "c": 0.30, "d": 0.40, "e": 0.25}
        c.rank(12, big)
        self.assertNotIn("e", c.holders())
        c.rank(15, big)
        self.assertIn("e", c.holders())
        self.assertEqual(c.closed, ["a"])

    def test_a_failed_reading_resets_the_count(self):
        c = Country()
        c.rank(0, {"a": 0.10, "b": 0.20, "c": 0.30, "d": 0.40})
        c.rank(12, {"a": 0.10, "b": 0.20, "c": 0.30, "d": 0.40, "e": 0.25})
        c.rank(15, {"a": 0.10, "b": 0.20, "c": 0.30, "d": 0.40, "e": 0.11})
        c.rank(18, {"a": 0.10, "b": 0.20, "c": 0.30, "d": 0.40, "e": 0.25})
        self.assertNotIn("e", c.holders())
        c.rank(21, {"a": 0.10, "b": 0.20, "c": 0.30, "d": 0.40, "e": 0.25})
        self.assertIn("e", c.holders())

    def test_both_margins(self):
        # twice the size but less than a point more: no swap; a point more but under 1.25 times: no swap
        for small, large in ((0.004, 0.008), (0.30, 0.36)):
            c = Country()
            c.rank(0, {"a": small, "b": 0.50, "c": 0.50, "d": 0.50})
            for month in range(12, 60, 3):
                c.rank(month, {"a": small, "b": 0.50, "c": 0.50, "d": 0.50, "e": large})
            self.assertNotIn("e", c.holders(), (small, large))

    def test_a_new_holder_is_safe_for_four_quarters(self):
        c = Country()
        c.rank(0, {"a": 0.10, "b": 0.20, "c": 0.30, "d": 0.40})
        for month in (3, 6, 9):
            c.rank(month, {"a": 0.10, "b": 0.20, "c": 0.30, "d": 0.40, "e": 0.25})
        self.assertNotIn("e", c.holders())
        c.rank(12, {"a": 0.10, "b": 0.20, "c": 0.30, "d": 0.40, "e": 0.25})
        self.assertIn("e", c.holders())

    def test_a_waiting_record_goes_first_and_at_the_first_reading(self):
        c = Country()
        c.rank(0, {"a": 0.10, "b": 0.20, "c": 0.30, "d": 0.40})
        # b's movement is gone: its record waits; e beats the waiting slot at once, though a is smaller
        c.rank(12, {"a": 0.10, "c": 0.30, "d": 0.40, "e": 0.04})
        self.assertEqual(c.holders(), {"a", "c", "d", "e"})
        self.assertEqual(c.closed, ["b"])

    def test_the_slots_end_with_the_largest(self):
        # org_slots_largest's claim, on a long run of shifting readings: once settled, no movement without a slot beats
        # the smallest slotted one by both margins
        import random
        rng = random.Random(14)
        names = [f"m{i}" for i in range(9)]
        support = {m: rng.uniform(0.0, 0.3) for m in names}
        c = Country()
        for month in range(0, 600, 3):
            c.rank(month, support)
            if month % 120 == 0:
                support = {m: rng.uniform(0.0, 0.3) for m in names}
        smallest = min(support[m] for m in c.holders())
        largest = max((support[m] for m in names if m not in c.holders() and support[m] >= FLOOR), default=0.0)
        self.assertFalse(largest >= smallest * MULT and largest >= smallest + ADD)


class RankingScriptTest(unittest.TestCase):
    """The script's steps in the model's shape."""

    def test_rank_steps_in_order(self):
        body = flat(block(SLOT_EFFECTS, "te_pa_org_slots_rank"))
        steps = ["te_pa_gen_ma_slot_find = yes", "DO = te_pa_org_slot_read_start", "DO = te_pa_org_slot_read_live",
                 "set_variable = { name = te_pa_slot_collide_n value = 0 }", "DO = te_pa_org_slot_free_stuck",
                 "DO = te_pa_org_slot_fill", "DO = te_pa_org_slot_count_free", "te_pa_org_slot_challenge = yes",
                 "DO = te_pa_org_slot_displace", "remove_variable = te_pa_mv_slot_chal_n",
                 "DO = te_pa_org_slot_read_end"]
        at = [body.find(s) for s in steps]
        self.assertTrue(all(i >= 0 for i in at), dict(zip(steps, at)))
        self.assertEqual(at, sorted(at))

    def test_fill_and_challenge_take_the_largest_candidate(self):
        for name in ("te_pa_org_slot_fill", "te_pa_org_slots_rank"):
            body = flat(block(SLOT_EFFECTS, name))
            self.assertIn("ordered_political_movement = { limit = { te_pa_org_slot_candidate = yes } order_by = "
                          "te_pa_ma_support_value max = 1 check_range_bounds = no", body, name)
        cand = flat(block(SLOT_TRIGGERS, "te_pa_org_slot_candidate"))
        for part in ("NOT = { has_variable = te_pa_init }", "NOT = { has_variable = te_pa_org_slot }",
                     "te_pa_gen_ma_slot_type = yes", "te_pa_gen_ma_hosted = yes", "te_pa_org_may_found = yes"):
            self.assertIn(part, cand)

    def test_margins_and_hold(self):
        beats = flat(block(SLOT_TRIGGERS, "te_pa_org_slot_beats"))
        self.assertIn("te_pa_ma_support_value >= te_pa_org_slot_need_mult", beats)
        self.assertIn("te_pa_ma_support_value >= te_pa_org_slot_need_add", beats)
        self.assertIn("multiply = te_pa_org_slot_margin_mult", flat(block(SLOT_VALUES, "te_pa_org_slot_need_mult")))
        self.assertIn("add = te_pa_org_slot_margin_add", flat(block(SLOT_VALUES, "te_pa_org_slot_need_add")))
        self.assertIn("var:te_pa_slot_tgt_since <= te_pa_org_slot_held_by",
                      flat(block(SLOT_TRIGGERS, "te_pa_org_slot_tgt_held")))
        self.assertIn("subtract = te_pa_org_slot_hold_months", flat(block(SLOT_VALUES, "te_pa_org_slot_held_by")))

    def test_challenge(self):
        body = flat(block(SLOT_EFFECTS, "te_pa_org_slot_challenge"))
        # a waiting record first, else the smallest
        self.assertLess(body.find("DO = te_pa_org_slot_pick_waiting"), body.find("DO = te_pa_org_slot_pick_least"))
        # the count, capped at the readings needed; a failed reading drops it
        self.assertIn("limit = { var:te_pa_mv_slot_chal_n < te_pa_org_slot_readings } change_variable = { name = "
                      "te_pa_mv_slot_chal_n add = 1 }", body)
        self.assertIn("else = { te_pa_drop = { VAR = te_pa_mv_slot_chal_n } }", body)
        # held four quarters, and a waiting record at the first reading or the readings needed
        self.assertIn("scope:te_pa_home = { te_pa_org_slot_tgt_held = yes } OR = { scope:te_pa_home = { "
                      "var:te_pa_slot_tgt_wait ?= 1 } var:te_pa_mv_slot_chal_n >= te_pa_org_slot_readings }", body)
        self.assertIn("set_variable = { name = te_pa_slot_due value = 1 }", body)
        # the displacement is the country's: the old record closed, the slot filled as a free one is
        disp = flat(block(SLOT_EFFECTS, "te_pa_org_slot_displace"))
        self.assertLess(disp.find("te_pa_org_slot_evict = { N = $N$ }"), disp.find("te_pa_org_slot_fill = { N = $N$ }"))
        self.assertIn("post_notification = te_pa_org_slot_lost", disp)
        self.assertIn("is_ai = no", disp)

    def test_eviction_closes_the_record_with_no_mirror(self):
        body = flat(block(SLOT_EFFECTS, "te_pa_org_slot_displace"))
        at = [body.find(s) for s in ("te_pa_ledger_firm = { VERB = 369 }", "te_pa_ma_suspend = { MIRROR = no }",
                                     "remove_variable = te_pa_org_slot", "te_pa_org_slot_free = { N = $N$ }")]
        self.assertTrue(all(i >= 0 for i in at), at)
        self.assertEqual(at, sorted(at))
        free = flat(block(SLOT_EFFECTS, "te_pa_org_slot_free"))
        self.assertIn("te_pa_gen_ma_mirror_drop = { MV = i$N$ }", free)
        for key in ("te_pa_mai$N$_type", "te_pa_mai$N$_who", "te_pa_mai$N$_since", "te_pa_mam_sup_i$N$"):
            self.assertIn(f"te_pa_drop = {{ VAR = {key} }}", free)

    def test_take_stores_the_people_from_the_movements_own_link(self):
        body = flat(block(SLOT_EFFECTS, "te_pa_org_slot_take"))
        self.assertIn("save_scope_as = te_pa_slot_taker", body)
        self.assertIn("if = { limit = { te_pa_gen_org_people = 2 } scope:te_pa_home = { set_variable = { name = "
                      "te_pa_mai$N$_who value = scope:te_pa_slot_taker.religion } } } else = { scope:te_pa_home = { "
                      "set_variable = { name = te_pa_mai$N$_who value = scope:te_pa_slot_taker.culture } } }", body)
        self.assertLess(body.find("te_pa_mai$N$_who"), body.find("te_pa_ma_attach = yes"))
        # te_pa_gen_org_people: 1 a culture, 2 a religion, for each slot type
        p = plan()
        for m, people in SLOT_PEOPLE.items():
            self.assertEqual(gen.ma_slot_people(p, m), people, m)


# ---------------------------------------------------------------------------
# The generated dispatch
# ---------------------------------------------------------------------------

class DispatchTest(unittest.TestCase):
    def test_slot_types(self):
        p = plan()
        self.assertEqual(set(gen.ma_slot_types(p)), set(SLOT_PEOPLE))
        self.assertEqual(set(gen.ma_slot_types(p)), set(p.ma_keyed) - set(cfg.MA_NEVER_HOSTED)
                         - set(cfg.MA_HOST_WAITS))
        for m in SLOT_PEOPLE:
            self.assertIn(m, cfg.MA_HOSTED)
            self.assertIn(m, cfg.ORG_BUILT)
        self.assertEqual(gen.ma_slot_keys(), [f"i{n}" for n in range(1, cfg.ORG_SLOT_N + 1)])
        # the slot type's own name is never a key
        self.assertFalse(set(gen.ma_type_keys(p)) & set(SLOT_PEOPLE))

    def test_each_slot_and_each_type(self):
        p = plan()
        each_slot = flat(block(GEN_EFFECTS, "te_pa_gen_ma_each_slot"))
        self.assertEqual(re.findall(r"\$DO\$ = \{ N = (\d+) \}", each_slot),
                         [str(n) for n in range(1, cfg.ORG_SLOT_N + 1)])
        each_type = flat(block(GEN_EFFECTS, "te_pa_gen_ma_each_type"))
        self.assertEqual(re.findall(r"\$DO\$ = \{ MV = (\w+) \}", each_type), gen.ma_keys(p))

    def test_type_do(self):
        p = plan()
        body = flat(block(GEN_EFFECTS, "te_pa_gen_ma_type_do"))
        named = re.findall(r"is_political_movement_type = (\w+)", body)
        self.assertEqual(named, gen.ma_type_keys(p))
        tail = body[body.find("te_pa_gen_ma_slot_type = yes"):]
        self.assertEqual(re.findall(r"var:te_pa_org_slot \?= (\d+) \} \$DO\$ = \{ MV = i(\d+) \}", tail),
                         [(str(n), str(n)) for n in range(1, cfg.ORG_SLOT_N + 1)])

    def test_slot_find_compares_only_the_movements_own_link(self):
        p = plan()
        body = flat(block(GEN_EFFECTS, "te_pa_gen_ma_slot_find"))
        self.assertTrue(body.startswith("if = { limit = { has_variable = te_pa_org_slot } remove_variable = "
                                        "te_pa_org_slot }"))
        for m, people in SLOT_PEOPLE.items():
            num = p.movement_index(m)
            for n in range(1, cfg.ORG_SLOT_N + 1):
                self.assertIn(f"owner ?= {{ var:te_pa_mai{n}_type ?= {num} }} {people} ?= {{ this = "
                              f"prev.owner.var:te_pa_mai{n}_who }} }} set_variable = {{ name = te_pa_org_slot value = "
                              f"{n} }}", body, (m, n))
        # the slot key is read nowhere else as a value
        for rel in (GEN_EFFECTS, GEN_TRIGGERS, SLOT_EFFECTS, SLOT_TRIGGERS, MA_EFFECTS, CORE_EFFECTS):
            for line in text(rel).splitlines():
                code = line.split("#", 1)[0]
                if re.search(r"te_pa_mai(\d+|\$N\$)_who", code):
                    self.assertTrue(
                        "prev.owner.var:te_pa_mai" in code or "te_pa_drop = { VAR = te_pa_mai$N$_who }" in code
                        or "name = te_pa_mai$N$_who value = scope:te_pa_slot_taker." in code, f"{rel}: {code}")

    def test_listed_of_won(self):
        p = plan()
        listed_slot = [m for m in gen.ma_slot_types(p) if m in cfg.MA_HOSTED]
        for n in range(1, cfg.ORG_SLOT_N + 1):
            listed = flat(block(GEN_TRIGGERS, f"te_pa_gen_ma_listed_i{n}"))
            self.assertEqual(sorted(int(x) for x in re.findall(rf"var:te_pa_mai{n}_type \?= (\d+)", listed)),
                             sorted(p.movement_index(m) for m in listed_slot))
            self.assertEqual(flat(block(GEN_TRIGGERS, f"te_pa_gen_ma_of_i{n}")), f"var:te_pa_org_slot ?= {n}")
            won = flat(block(GEN_TRIGGERS, f"te_pa_gen_ma_won_i{n}"))
            for m in gen.ma_slot_types(p):
                num = p.movement_index(m)
                others = " ".join(f"NOT = {{ var:te_pa_mai{k}_type ?= {num} }}"
                                  for k in range(1, cfg.ORG_SLOT_N + 1) if k != n)
                self.assertIn(f"AND = {{ var:te_pa_mai{n}_type ?= {num} var:te_cw_type ?= movement_type:{m} "
                              f"{others} }}", won, (m, n))
        for m in gen.ma_type_keys(p):
            self.assertEqual(flat(block(GEN_TRIGGERS, f"te_pa_gen_ma_won_{m}")),
                             f"var:te_cw_type ?= movement_type:{m}")
        self.assertEqual(flat(block(GEN_TRIGGERS, "te_pa_gen_ma_any_slot_hosted")), "always = yes")


# ---------------------------------------------------------------------------
# The wiring, the ledger and the self-checks
# ---------------------------------------------------------------------------

class WiringTest(unittest.TestCase):
    def test_attach(self):
        body = flat(block(MA_EFFECTS, "te_pa_ma_attach"))
        self.assertTrue(body.startswith("if = { limit = { te_pa_gen_ma_slot_type = yes } te_pa_gen_ma_slot_find = yes "
                                        "te_pa_org_slot_guard = yes } te_pa_gen_ma_type_do = { DO = "
                                        "te_pa_ma_mirror_read_held }"), body[:300])
        self.assertIn("limit = { te_pa_org_slot_ok = yes OR = { has_variable = te_pa_init te_pa_org_may_found = yes } }",
                      body)
        ok = flat(block(SLOT_TRIGGERS, "te_pa_org_slot_ok"))
        self.assertEqual(ok, "OR = { te_pa_gen_ma_slot_type = no has_variable = te_pa_org_slot }")

    def test_quarter_and_month(self):
        quarter = flat(block(CORE_EFFECTS, "te_pa_quarter"))
        self.assertIn("if = { limit = { te_pa_gen_ma_any_slot_hosted = yes NOT = { has_variable = te_cw_origin } } "
                      "te_pa_org_slots_rank = yes }", quarter)
        self.assertLess(quarter.find("te_pa_ma_quarter_one = yes"), quarter.find("te_pa_org_slots_rank = yes"))
        self.assertLess(quarter.find("te_pa_org_slots_rank = yes"), quarter.find("te_pa_rows_sweep = yes"))
        monthly = flat(block(CORE_EFFECTS, "te_pa_monthly"))
        self.assertLess(monthly.find("DO = te_pa_gen_ma_mirror_clear"), monthly.find("te_pa_org_slots_month = yes"))
        self.assertIn("te_pa_gen_ma_listed_i$N$ = no", flat(block(SLOT_EFFECTS, "te_pa_org_slot_unlisted")))

    def test_civil_war(self):
        mark = flat(block(ORG_EFFECTS, "te_pa_org_took_power_mark"))
        self.assertIn("te_pa_gen_ma_won_$MV$ = yes", mark)
        self.assertNotIn("var:te_cw_type", mark)
        repair = flat(block(CORE_EFFECTS, "te_pa_repair_after_civil_war"))
        self.assertIn("if = { limit = { var:te_cw_role ?= 2 NOT = { var:te_cw_rebels_won ?= 1 } } "
                      "te_pa_gen_ma_each_slot = { DO = te_pa_org_slot_free } }", repair)
        restore = flat(block(GEN_EFFECTS, "te_pa_gen_ma_cw_restore"))
        self.assertIn("te_pa_gen_ma_of_$MV$ = yes", restore)

    def test_ledger_369(self):
        self.assertIn("trigger = { var:te_pa_l_verb ?= 369 } localization_key = te_pa_ledger_verb_369",
                      flat(text(CUSTOM_LOC)))
        self.assertRegex(text(LOC_MISC), r'(?m)^ te_pa_ledger_verb_369:0 "[^"]+"$')
        self.assertEqual(probe.PA_LEDGER[369][0], "outcome")
        self.assertEqual(probe.PA_ORG_COUNTERS["slot_lost"], 369)
        self.assertIn("slot_lost", probe.PA_ORG_STAGE_COUNTERS)

    def test_notice(self):
        self.assertIn("te_pa_org_slot_lost = { type = country", flat(text(MESSAGES)))
        notes = text(LOC_NOTES)
        for part in ("name", "desc", "tooltip"):
            self.assertRegex(notes, rf"(?m)^ notification_te_pa_org_slot_lost_{part}:0 ")
        self.assertIn("te_pa_note_new", notes)

    def test_self_checks(self):
        source = text(SLOT_EFFECTS)
        for name in ("org_slot_key", "org_two_slots", "org_slots_largest"):
            self.assertIn(f"TE_SELF_CHECK OK {name} ", source)
            self.assertIn(f"TE_SELF_CHECK BROKEN {name} ", source)
        # each once a game, under its global done mark
        for done in ("te_pa_sc_org_slot_key_done", "te_pa_sc_org_two_done", "te_pa_sc_org_big_done"):
            self.assertIn(f"set_global_variable = {{ name = {done} value = 1 }}", source)


if __name__ == "__main__":
    unittest.main()
