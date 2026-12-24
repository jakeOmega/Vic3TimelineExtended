"""Private Actors, technology: research, the laboratory, espionage (docs/systems/mod_systems/private_actors.md
§ Technology; plan Task 7; spec §§ 10, 4.7, 13).

What is pinned here:

- the research ladders: every researchable technology (every sector's among them) reaches its era's ladder, and no
  rung gives more than research_share of the era's cost times the laboratory's lift (double) and the open laws'
  (a quarter more); the base rung is the share exactly, the top rung the cap; the step is rounded down;
- a theft gives less than a research grant, and each sector technology has its lookup and its literal theft;
- the laboratory: one modifier for every firm type, carrying exactly its building types' throughput; applied from the
  quarter only; removed by the teardown (every type's) and the clear (its own);
- espionage, research and the laboratory spend only through te_pa_spend_funds (Review Focus 4);
- the gate (§ 13): every per-technology rule is reached only from A Technical Lead's branch or the laboratory's quarter
  grant, behind te_pa_tech_worth;
- F6 of the 2026-12-07 play-test feedback: a firm with a laboratory funds a quarter grant at every turn whose goal is not
  A Technical Lead, paid by a year of its upkeep with Funds making up the rest, with no theft; what a firm last funded
  is recorded, cleared, copied to the row and shown on the laboratory's card, the page's research hover and the
  overview's total;
- secrecy (§ 4.6): an unexposed theft's lines carry KNOWN 0 and nothing of a theft is copied to the row;
- § 10.3: A Technical Lead's weight halves under Minimal IP Protection and State Intellectual Property, still clamped;
  Task 4a's patent pool reads the laboratory this task writes;
- the ledger codes sit in Task 7's block, 80-99; the self-check has its play-test row; the generator's --check passes.

Run: .venv/bin/python -m pytest test_private_actors_tech.py -q
"""

import re
import sys
import unittest
from decimal import ROUND_FLOOR, Decimal
from pathlib import Path

from paradox_file_parser import ParadoxFileParser
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_private_actors as gen  # noqa: E402
import private_actors_config as cfg  # noqa: E402

TECH_EFFECTS = "common/scripted_effects/te_pa_tech_effects.txt"
TECH_TRIGGERS = "common/scripted_triggers/te_pa_tech_triggers.txt"
TECH_VALUES = "common/script_values/te_pa_tech_values.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"


def parse(rel) -> dict:
    p = ParadoxFileParser()
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    return p.parse_object(p.tokenize("{" + text + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (_op, value) in part.items():
                yield key, value


def walk(node):
    for key, value in items(node):
        yield key, value
        if isinstance(value, (dict, list)):
            yield from walk(value)


def te_pa(folder: str) -> dict:
    out = {}
    for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
        out.update(parse(path.relative_to(ROOT)))
    return out


_PLAN = None


def plan():
    global _PLAN
    if _PLAN is None:
        _PLAN = gen.build_plan(gen.load_state())
    return _PLAN


def generated_text() -> str:
    return (ROOT / gen.EFFECTS_OUT).read_text(encoding="utf-8-sig")


def block(text: str, name: str) -> str:
    start = text.index(f"\n{name} = {{") + 1
    end = text.index("\n}\n", start)
    return text[start:end + 2]


def cap(era: int, *, lab: bool, open_ip: bool) -> Decimal:
    value = Decimal(plan().era_costs[era]) * Decimal(str(cfg.NUMBERS["research_share"]))
    if lab:
        value *= 1 + Decimal(str(cfg.NUMBERS["research_lab_extra"]))
    if open_ip:
        value *= 1 + Decimal(str(cfg.NUMBERS["research_open_ip_extra"]))
    return value


class ResearchLadderTest(unittest.TestCase):
    """add_technology_progress takes a literal: the generated ladders (§ 10.2: at most 5% of a technology's cost a year,
    double with a laboratory, a quarter more under Open-Source Innovation)."""

    @classmethod
    def setUpClass(cls):
        cls.text = generated_text()
        cls.plan = plan()

    def rungs(self, era: int) -> list[tuple[int, int]]:
        body = block(self.text, f"te_pa_gen_research_era_{era}")
        steps = [int(s) for s in re.findall(r"(?m)^\t\t\tlimit = \{ var:te_pa_rs_steps >= (\d+)", body)]
        amounts = [int(a) for a in re.findall(r"add_technology_progress = \{ technology = \$TECH\$ progress = (\d+) \}",
                                              body)]
        self.assertEqual(len(steps), len(amounts))
        return list(zip(steps, amounts))

    def test_the_numbers(self):
        self.assertEqual(cfg.NUMBERS["research_share"], 0.05)
        self.assertEqual(cfg.NUMBERS["research_lab_extra"], 1)
        self.assertEqual(cfg.NUMBERS["research_open_ip_extra"], 0.25)
        self.assertEqual(self.plan.research_max_steps(), 20)

    def test_every_technology_reaches_its_eras_ladder(self):
        grant = block(self.text, "te_pa_gen_research_grant")
        for tech in self.plan.research:
            with self.subTest(tech=tech.key):
                self.assertIn(f"limit = {{ var:te_pa_rs_tech ?= {tech.index} }}\n"
                              f"\t\tte_pa_gen_research_era_{tech.era} = {{ TECH = {tech.key} }}", grant)
        sector = {t for s in self.plan.sectors for t in s.techs}
        self.assertTrue(sector)
        self.assertLessEqual(sector, {t.key for t in self.plan.research})

    def test_no_rung_passes_the_cap(self):
        for era in sorted({t.era for t in self.plan.research}):
            with self.subTest(era=era):
                rungs = self.rungs(era)
                top = cap(era, lab=True, open_ip=True)
                self.assertEqual(rungs[0][0], self.plan.research_max_steps())
                self.assertEqual(rungs[0][1], int(top.to_integral_value(rounding=ROUND_FLOOR)))
                for steps, amount in rungs:
                    self.assertLessEqual(amount, top)
                    if steps <= cfg.NUMBERS["research_steps"]:
                        self.assertLessEqual(amount, cap(era, lab=False, open_ip=False))
                    if steps <= cfg.NUMBERS["research_steps"] * 2:
                        self.assertLessEqual(amount, cap(era, lab=True, open_ip=False))
                base = dict(rungs)[cfg.NUMBERS["research_steps"]]
                self.assertEqual(base, int(cap(era, lab=False, open_ip=False).to_integral_value(rounding=ROUND_FLOOR)))
                self.assertEqual([s for s, _ in rungs], sorted((s for s, _ in rungs), reverse=True))

    def test_the_step_rounds_down_and_reads_the_laboratory_and_the_law(self):
        values = parse(TECH_VALUES)
        ops = [k for k, _ in items(values["te_pa_rs_steps_value"][1])]
        self.assertIn("floor", ops)
        text = (ROOT / TECH_VALUES).read_text(encoding="utf-8-sig")
        body = text[text.index("te_pa_rs_steps_value = {"):]
        body = body[:body.index("\n}\n")]
        for name in ("te_pa_gen_research_steps", "te_pa_v_rs_size", "te_pa_rs_lab_factor", "te_pa_ip_open",
                     "te_pa_rs_open_factor"):
            self.assertIn(name, body)

    def test_a_theft_is_smaller_than_research(self):
        self.assertLess(cfg.NUMBERS["steal_share"], cfg.NUMBERS["research_share"])
        steal = block(self.text, "te_pa_gen_steal_grant")
        find = block(self.text, "te_pa_gen_steal_find")
        for key in self.plan.techs:
            tech = self.plan.research_tech(key)
            with self.subTest(tech=key):
                amount = self.plan.steal_amount(tech.era)
                self.assertIn(f"limit = {{ var:te_pa_sp_tech ?= {tech.index} }}\n\t\towner = {{ add_technology_progress = "
                              f"{{ technology = {key} progress = {amount} }} }}", steal)
                self.assertIn(f"limit = {{ var:te_pa_sp_cand ?= {tech.index} }}\n\t\tte_pa_steal_find = {{ TECH = {key} }}",
                              find)
                self.assertLess(amount, self.plan.research_amount(tech.era, cfg.NUMBERS["research_steps"]))

    def test_the_current_research_names_its_prerequisites(self):
        values = (ROOT / gen.VALUES_OUT).read_text(encoding="utf-8-sig")
        body = block(values, "te_pa_gen_research_now")
        for tech in self.plan.research:
            line = next(line for line in body.splitlines() if f"is_researching_technology = {tech.key} " in line)
            self.assertIn(f"value = {tech.index} }}", line)
            for prereq in tech.prereqs:
                self.assertIn(f"has_technology_researched = {prereq}", line)

    def test_the_assessment_takes_the_candidates_in_era_order(self):
        assess = block(self.text, "te_pa_gen_assess")
        for s in self.plan.sectors[:40]:
            body = assess[assess.index(f"company_type:{s.company} }}"):]
            body = body[:body.index("\n\t}")]
            called = re.findall(r"te_pa_gen_tech_check = \{ TECH = ([\w\-]+) N = \d+ R = (\d+) \}", body)
            self.assertEqual([k for k, _ in called], self.plan.research_order(s.techs))
            for key, r in called:
                self.assertEqual(int(r), self.plan.research_index(key))


class LaboratoryModifiersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modifiers = parse(gen.STATIC_MODIFIERS_OUT)
        cls.effects = {**te_pa("common/scripted_effects"), **parse(gen.EFFECTS_OUT)}

    def test_every_firm_type_has_its_laboratory(self):
        tp = gen._fmt(cfg.NUMBERS["lab_throughput"])
        for s in plan().sectors:
            with self.subTest(company=s.company):
                fields = {k: v for k, v in items(self.modifiers[f"te_pa_lab_{s.company}"][1]) if k != "icon"}
                self.assertEqual(fields, {f"{b}_throughput_add": tp for b in s.buildings})
        labs = {name for name in self.modifiers if name.startswith("te_pa_lab_")}
        self.assertEqual(labs, {f"te_pa_lab_{s.company}" for s in plan().sectors})

    def reached(self, start: str) -> tuple[set, set]:
        removed, seen = set(), set()

        def visit(name):
            if name in seen or name not in self.effects:
                return
            seen.add(name)
            for key, value in walk(self.effects[name][1]):
                if key == "remove_modifier":
                    removed.add(value)
                elif key in self.effects:
                    visit(key)

        visit(start)
        return removed, seen

    def test_the_teardown_removes_every_laboratory(self):
        removed, seen = self.reached("te_pa_teardown")
        self.assertIn("te_pa_tech_teardown", seen)
        self.assertIn("te_pa_gen_lab_remove_all", seen)
        labs = {name for name in self.modifiers if name.startswith("te_pa_lab_")}
        self.assertEqual(labs - removed, set())

    def test_the_clear_and_the_end_take_the_firms_off(self):
        for start in ("te_pa_clear_firm", "te_pa_lab_end"):
            with self.subTest(start=start):
                _removed, seen = self.reached(start)
                self.assertIn("te_pa_gen_lab_remove", seen)

    def test_a_laboratory_robbed_to_nothing_ends_and_the_clear_reads_the_record(self):
        # Review B2: the robbery's own 0 ends it at once (line 83, the wait, the modifier off), not only upkeep's
        source = (ROOT / TECH_EFFECTS).read_text(encoding="utf-8-sig")
        exposed = block((ROOT / "common/scripted_effects/te_pa_tech_effects.txt").read_text(encoding="utf-8-sig"), "te_pa_act_tech")
        robbed = exposed.index("value = te_pa_lab_after_robbery")
        self.assertLess(robbed, exposed.index("te_pa_v_lab <= 0", robbed))
        self.assertLess(exposed.index("te_pa_v_lab <= 0", robbed), exposed.index("te_pa_lab_end = yes", robbed))
        # the end writes its line in its owner's ledger, so it reads right where scope:te_pa_home is the thief's
        end = block(source, "te_pa_lab_end")
        self.assertIn("owner = { te_pa_ledger_add = { VERB = 83 KNOWN = 1 } }", end)
        self.assertIn("set_variable = { name = te_pa_lab_again value = te_pa_lab_again_value }", end)
        # a record left at 0 ends at its quarter; the clear removes the modifier whenever a record exists
        quarter = block(source, "te_pa_lab_quarter")
        self.assertIn("limit = { has_variable = te_pa_lab }\n\t\tte_pa_lab_end = yes", quarter)
        clear = block((ROOT / "common/scripted_effects/te_pa_core_effects.txt").read_text(encoding="utf-8-sig"), "te_pa_clear_firm")
        self.assertIn("limit = { has_variable = te_pa_lab }\n\t\tte_pa_gen_lab_remove = yes", clear)

    def test_a_retrenching_firm_founds_no_laboratory(self):
        # Review B7, § 11.1: as the press's and the foundation's founding triggers
        triggers = parse(TECH_TRIGGERS)
        self.assertIn(("te_pa_retrenching", "no"), list(items(triggers["te_pa_can_found_lab_but_money"][1])))

    def test_applied_from_the_quarter_only(self):
        callers = {name for name, (_op, body) in self.effects.items()
                   if any(k == "te_pa_gen_lab_apply" for k, _ in walk(body))}
        # step 3 of the holding requests: inside the records' walk the quarter leaves it to the walk's end, once a firm
        # (te_pa_rec_after_lab, from te_pa_rec_quarter's te_pa_rec_after_$H$ alone); te_pa_lab_quarter applies it only
        # off the walk (te_pa_rec_walking unset)
        self.assertEqual(callers, {"te_pa_lab_quarter", "te_pa_rec_after_lab"})
        tech = (ROOT / TECH_EFFECTS).read_text(encoding="utf-8-sig")
        self.assertIn("NOT = { has_variable = te_pa_rec_walking }", block(tech, "te_pa_lab_quarter"))
        rec = (ROOT / "common/scripted_effects/te_pa_rec_effects.txt").read_text(encoding="utf-8-sig")
        self.assertEqual(rec.count("te_pa_rec_after_lab = yes"), 0)
        self.assertEqual(rec.count("te_pa_rec_after_$H$ = yes"), 1)
        _removed, seen = self.reached("te_pa_quarter")
        # Step 2 of the holding requests: the quarter reaches it through the records' walk, which runs it once a record
        # (te_pa_rec_quarter = { H = lab } calls te_pa_rec_q_lab, which calls it)
        self.assertIn("te_pa_rec_quarter", seen)
        tech = (ROOT / TECH_EFFECTS).read_text(encoding="utf-8-sig")
        self.assertIn("te_pa_rec_quarter = { H = lab }", block(tech, "te_pa_tech_firm_quarter"))
        hh = (ROOT / "common/scripted_effects/te_pa_rec_effects.txt").read_text(encoding="utf-8-sig")
        self.assertEqual(block(hh, "te_pa_rec_quarter").count("te_pa_rec_q_$H$ = yes"), 2)
        self.assertIn("te_pa_lab_quarter = yes", block(hh, "te_pa_rec_q_lab"))
        added = {dict(items(v))["name"] for k, v in walk(self.effects["te_pa_gen_lab_apply"][1]) if k == "add_modifier"}
        self.assertEqual(added, {f"te_pa_lab_{s.company}" for s in plan().sectors})

    def test_the_nation_tab_places_the_family(self):
        import gen_nation_tab

        self.assertIn("te_pa_lab_*", gen_nation_tab.KEEP_IN_LIST)

    def test_the_patent_pool_reads_this_laboratory(self):
        trust = parse("common/script_values/te_pa_trust_values.txt")
        reader = dict(items(trust["te_pa_v_lab"][1]))
        self.assertIn("te_pa_lab", str(reader))
        text = (ROOT / "common/script_values/te_pa_trust_values.txt").read_text(encoding="utf-8-sig")
        self.assertIn("te_pa_v_lab >= te_pa_gen_patent_pool_lab", text)
        effects = (ROOT / TECH_EFFECTS).read_text(encoding="utf-8-sig")
        self.assertIn("set_variable = { name = te_pa_lab value = te_pa_lab_start }", effects)


class SpendAndGateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = te_pa("common/scripted_effects")
        cls.generated = parse(gen.EFFECTS_OUT)
        cls.triggers = te_pa("common/scripted_triggers")

    def test_every_spend_goes_through_the_helper(self):
        text = (ROOT / TECH_EFFECTS).read_text(encoding="utf-8-sig")
        spends = re.findall(r"te_pa_spend_funds = \{ AMOUNT = (\w+) USE = \w+ \}", text)
        # second pass § 6.3: the laboratory's upkeep is spent by its strength step (te_pa_strength_effects.txt)
        self.assertEqual(set(spends), {"te_pa_research_cost_value", "te_pa_research_half_value",
                                       "te_pa_research_lab_due_value", "te_pa_spy_cost_value", "te_pa_lab_cost_value"})
        for name, (_op, body) in parse(TECH_EFFECTS).items():
            for key, value in walk(body):
                if key in ("set_variable", "change_variable") and isinstance(value, (dict, list)):
                    self.assertNotEqual(dict(items(value)).get("name"), "te_pa_funds", name)
                if key in ("add_investment_pool", "add_treasury"):
                    self.fail(f"{name} moves money itself")

    def test_espionage_spends_before_it_steals(self):
        # te_pa_do_steal's body, written into the list's espionage branch
        steal = next(v for k, v in items(self.effects["te_pa_act_tech"][1])
                     if k in ("if", "else_if") and dict(items(dict(items(v))["limit"])).get("te_pa_can_steal") == "yes")
        body = [k for k, _ in items(steal) if k != "limit"]
        self.assertEqual(body[0], "te_pa_spend_funds")
        spent = next(v for k, v in items(steal) if k == "if")
        self.assertIn(("te_pa_gen_steal_grant", "yes"), list(walk(spent)))

    def test_a_technical_lead_dispatches_after_the_pick(self):
        act = self.effects["te_pa_act"][1]
        branch = next(v for k, v in items(act) if k == "else_if"
                      and dict(items(dict(items(v))["limit"])).get("var:te_pa_goal") == "7")
        # the pick (te_pa_tech_pick's body, written into the branch: the research pick, the theft's target) first
        keys = [k for k, _ in items(branch)]
        self.assertEqual((keys[0], keys[1], keys[-1]), ("limit", "te_pa_rs_pick", "te_pa_act_tech"))
        self.assertNotIn("te_pa_act_tech", keys[:-1])
        self.assertIn(("te_pa_can_found_lab", "yes"), list(walk(act)))
        lists = [k for k, _ in items(self.effects["te_pa_act_tech"][1])]
        # second pass § 6.3: its paid move notes a shortage of Funds first (te_pa_note_short)
        self.assertEqual(lists, ["te_pa_note_short", "if", "else_if"])

    def callers(self, callee: str) -> set:
        found = set()
        for table in (self.effects, self.generated):
            for name, (_op, body) in table.items():
                if any(k == callee for k, _ in walk(body)):
                    found.add(name)
        return found

    def test_the_per_technology_rules_sit_behind_the_gate(self):
        self.assertEqual(self.callers("te_pa_gen_research_grant"), {"te_pa_rs_grant"})
        self.assertEqual(self.callers("te_pa_rs_grant"), {"te_pa_act_tech", "te_pa_lab_research_turn"})
        self.assertEqual(self.callers("te_pa_gen_steal_grant"), {"te_pa_act_tech"})
        self.assertEqual(self.callers("te_pa_gen_steal_find"), {"te_pa_steal_try"})
        self.assertEqual(self.callers("te_pa_steal_try"), {"te_pa_act"})       # te_pa_tech_pick's body
        # F6: the research pick serves A Technical Lead's turn and the laboratory's quarter grant
        self.assertEqual(self.callers("te_pa_rs_pick"), {"te_pa_act", "te_pa_lab_research_turn"})
        self.assertEqual(self.callers("te_pa_lab_research_turn"), {"te_pa_act"})
        self.assertEqual(self.callers("te_pa_firm_research_now"), set())  # a value, read in the pick
        pick = self.effects["te_pa_rs_pick"][1]
        gated = next(v for k, v in items(pick) if k == "if")
        self.assertEqual(dict(items(dict(items(gated))["limit"])), {"te_pa_tech_worth": "yes"})
        act = self.effects["te_pa_act"][1]
        lead = next(v for k, v in items(act) if k == "else_if"
                    and dict(items(dict(items(v))["limit"])).get("var:te_pa_goal") == "7")
        theft = next(v for k, v in items(lead) if k == "if")
        self.assertEqual(dict(items(dict(items(theft))["limit"])), {"te_pa_tech_worth": "yes", "te_pa_spy_willing": "yes"})
        for trigger in ("te_pa_can_research_but_money", "te_pa_spy_willing"):
            self.assertIn(("te_pa_tech_worth", "yes"), list(items(self.triggers[trigger][1])))
        self.assertIn(("te_pa_spy_willing", "yes"), list(items(self.triggers["te_pa_can_steal"][1])))
        worth = (ROOT / TECH_TRIGGERS).read_text(encoding="utf-8-sig")
        self.assertIn("te_pa_v_lab > 0", worth)
        self.assertIn("te_pa_v_tech_gap > 0", worth)

    def test_the_rival_is_one_named_trigger(self):
        rival = dict(items(self.triggers["te_pa_rival_firm"][1]))
        self.assertIn("OR", rival)
        users = {name for name, (_op, body) in self.effects.items()
                 if any(k == "te_pa_rival_firm" for k, _ in walk(body))}
        self.assertEqual(users, {"te_pa_steal_find", "te_pa_act_tech"})    # te_pa_spy_exposed's body, in the list


class LabResearchTest(unittest.TestCase):
    """F6 of the 2026-12-07 play-test feedback (the owner: "any firm that has a laboratory contributes at least a small
    amount to research regardless of their goal. It should be significantly larger under the technical lead goal";
    "A quarter seems good"; paid "out of upkeep but maybe plus funds if it is insufficient"; the last funded on "both"
    the card and the page; "a total in the private actor page would be nice"; in raw points)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = te_pa("common/scripted_effects")
        cls.triggers = te_pa("common/scripted_triggers")
        cls.values = parse(TECH_VALUES)
        cls.text = (ROOT / TECH_EFFECTS).read_text(encoding="utf-8-sig")
        cls.values_text = (ROOT / TECH_VALUES).read_text(encoding="utf-8-sig")
        cls.loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization" / "english").glob("*.yml"))
        cls.gui = pa_gui(ROOT)

    def value_body(self, name: str) -> str:
        body = self.values_text[self.values_text.index(f"\n{name} = {{") + 1:]
        return body[:body.index("\n}\n")]

    def test_a_quarter_of_the_grant_at_a_quarter_of_the_price(self):
        self.assertEqual(self.values["te_pa_research_lab_share"][1], "0.25")
        cost = self.value_body("te_pa_research_lab_cost_value")
        self.assertIn("value = te_pa_research_cost_value", cost)
        self.assertIn("multiply = te_pa_research_lab_share", cost)
        # a year of the upkeep its strength step last wrote pays for it; Funds pay the rest, never below 0
        credit = self.value_body("te_pa_research_lab_credit_value")
        self.assertIn("value = var:te_pa_lab_upk", credit)
        self.assertIn("multiply = te_pa_quarters_a_year", credit)
        due = self.value_body("te_pa_research_lab_due_value")
        self.assertIn("subtract = te_pa_research_lab_credit_value", due)
        self.assertIn("min = 0", due)

    def test_a_new_laboratory_reaches_a_rung(self):
        # the step at strength 5 with no open law: floor(steps x share x (1 + 5/100 x the lab's extra))
        steps = int(Decimal(cfg.NUMBERS["research_steps"]) * Decimal("0.25")
                    * (1 + Decimal(5) / 100 * Decimal(str(cfg.NUMBERS["research_lab_extra"]))))
        self.assertGreaterEqual(steps, 1)
        text = generated_text()
        for era in sorted({t.era for t in plan().research}):
            with self.subTest(era=era):
                body = block(text, f"te_pa_gen_research_era_{era}")
                lowest = min(int(n) for n in re.findall(r"var:te_pa_rs_steps >= (\d+)", body))
                self.assertLessEqual(lowest, steps)

    def test_the_trigger(self):
        body = (ROOT / TECH_TRIGGERS).read_text(encoding="utf-8-sig")
        body = body[body.index("te_pa_can_lab_research_but_money = {"):]
        body = body[:body.index("\n}\n")]
        for line in ("NOT = { var:te_pa_goal ?= 7 }", "te_pa_v_lab > 0", "NOT = { var:te_pa_lab_st ?= 1 }",
                     "te_pa_retrenching = no", "owner = { te_pa_private_ownership_ended = no }",
                     "var:te_pa_rs_tech > 0"):
            self.assertIn(line, body)
        money = dict(items(self.triggers["te_pa_can_lab_research"][1]))
        self.assertEqual(money["te_pa_can_lab_research_but_money"], "yes")

    def test_a_laboratory_with_none_of_its_own_works_on_the_countrys(self):
        pick = self.text[self.text.index("te_pa_rs_pick = {"):]
        pick = pick[:pick.index("\n}\n")]
        last = pick[pick.rindex("if = {"):]
        self.assertIn("var:te_pa_rs_tech ?= 0", last)
        self.assertIn("te_pa_v_lab > 0", last)
        self.assertIn("set_variable = { name = te_pa_rs_tech value = te_pa_firm_research_now }", last)
        # after the firm's own candidates
        self.assertGreater(pick.rindex("te_pa_firm_research_now"), pick.index("te_pa_v_tech_c1"))

    def test_the_turn_picks_then_funds_with_no_theft(self):
        turn = self.text[self.text.index("te_pa_lab_research_turn = {"):]
        turn = turn[:turn.index("\n}\n")]
        self.assertIn("NOT = { var:te_pa_goal ?= 7 }", turn)
        self.assertLess(turn.index("te_pa_rs_pick = yes"), turn.index("te_pa_can_lab_research = yes"))
        self.assertIn("set_variable = { name = te_pa_rs_size value = te_pa_research_lab_share }", turn)
        for name in ("te_pa_lab_research_turn", "te_pa_lab_research_turn", "te_pa_rs_pick", "te_pa_rs_grant"):
            calls = {k for k, _ in walk(self.effects[name][1])}
            with self.subTest(effect=name):
                self.assertFalse(calls & {"te_pa_steal_try", "te_pa_act_tech", "te_pa_gen_steal_grant"})
        act = self.effects["te_pa_act"][1]
        keys = [k for k, _ in items(act)]
        self.assertIn("te_pa_lab_research_turn", keys)
        trust = (ROOT / "common/scripted_effects/te_pa_trust_effects.txt").read_text(encoding="utf-8-sig")
        self.assertLess(trust.index("te_pa_do_found_lab = yes"), trust.index("te_pa_lab_research_turn = yes"))

    def test_the_price_is_paid_before_the_grant(self):
        # te_pa_do_lab_research's body, written into the laboratory's turn
        body = self.text[self.text.index("te_pa_lab_research_turn = {"):]
        body = body[:body.index("\n}\n")]
        self.assertIn("set_variable = { name = te_pa_rs_size value = te_pa_research_lab_share }", body)
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_research_lab_due_value USE = tech }", body)
        self.assertLess(body.index("te_pa_spend_funds"), body.index("te_pa_rs_grant = yes"))
        self.assertIn("te_pa_research_lab_due_value <= 0", body)
        self.assertIn("var:te_pa_spent ?= 1", body)

    def test_the_record_is_written_cleared_and_copied(self):
        grant = self.text[self.text.index("te_pa_rs_grant = {"):]
        grant = grant[:grant.index("\n}\n")]
        core = (ROOT / "common/scripted_effects/te_pa_core_effects.txt").read_text(encoding="utf-8-sig")
        # te_pa_tech_clear's body, written into the chassis's te_pa_clear_firm
        clear = core[core.index("\nte_pa_clear_firm = {"):]
        clear = clear[:clear.index("\n}\n")]
        for var, source in (("te_pa_rs_last_tech", "var:te_pa_rs_tech"), ("te_pa_rs_last_amt", "var:te_pa_rs_amt"),
                            ("te_pa_rs_last_month", "te_history_month_index")):
            with self.subTest(var=var):
                self.assertIn(f"set_variable = {{ name = {var} value = {source} }}", grant)
                self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", clear)
                row = var.replace("te_pa_rs_", "te_pa_r_rs_")
                self.assertIn(f"te_pa_copy_from = {{ FIRM = te_pa_sync_firm FROM = {var} TO = {row} }}", core)
        # written only once a rung gave progress
        self.assertLess(grant.index("var:te_pa_rs_amt > 0"), grant.index("te_pa_rs_last_tech"))
        self.assertIn(gen.cfg.NameLoc("te_pa_rs_last_tech_name", "tech", "te_pa_r_rs_last_tech"), cfg.NAME_LOCS)

    def test_the_country_total_counts_one_turn(self):
        self.assertEqual(self.values["te_pa_rs_recent_months"][1], "12")
        core = parse("common/script_values/te_pa_core_values.txt")
        self.assertEqual(core["te_pa_turn_months"][1], "12")
        for name in ("te_pa_rs_country_year_value", "te_pa_rs_country_firms_value"):
            with self.subTest(value=name):
                self.assertIn("limit = { te_pa_rs_recent = yes }", self.value_body(name))
        recent = (ROOT / TECH_TRIGGERS).read_text(encoding="utf-8-sig")
        self.assertIn("var:te_pa_rs_last_month > te_pa_rs_recent_cut", recent)

    def test_the_surfaces(self):
        # the laboratory's card and the page's research hover name what it last funded; the firms' account's research
        # line (the Year in Brief) gives the year's total, its hover the last twelve months'
        self.assertIn('text = "te_pa_aw_rs_last"', self.gui)
        self.assertIn('tooltip = "te_pa_bs_rs_tt"', self.gui)
        self.assertRegex(self.loc, r"(?m)^ te_pa_bs_rs_tt:0 .*\$te_pa_ov_rs_tt\$.*\$te_pa_ov_rs\$")
        self.assertRegex(self.loc, r"(?m)^ te_pa_aw_out_tech_tt:0 .*\$te_pa_aw_rs_last\$")
        self.assertRegex(self.loc, r"(?m)^ te_pa_aw_rs_last_some:0 .*GetCustom\('te_pa_rs_last_tech_name'\)")
        self.assertRegex(self.loc, r"(?m)^ te_pa_ov_rs_some:0 .*\$te_pa_ov_rs_amt\$")
        self.assertRegex(self.loc, r"(?m)^ te_pa_ov_rs_amt_k:0 .*te_pa_rs_country_year_value'\)\|K\]")
        for key in ("te_pa_aw_lab_research_tt", "te_pa_chip_lab_tt", "te_pa_aw_out_tech_tt", "te_pa_ov_rs_some",
                    "concept_te_pa_goal_tech_desc"):
            with self.subTest(key=key):
                self.assertRegex(self.loc, rf"(?m)^ {key}:0 .*\[concept_te_pa_firm_research\]")


    def test_research_reads_against_a_year_of_innovation(self):
        """The play-test notes of 2026-12-08 (the owner: "Firm research - display relative to a year at current
        innovation, display with K/M when large enough"): the overview and the firm's page give the progress as a
        share of a year of the country's innovation now, and every progress figure past 999 prints with |K."""
        year = " ".join(self.value_body("te_pa_rs_year_innovation_value").split())
        self.assertIn("value = country_innovation multiply = te_pa_weeks_a_year min = 1", year)
        self.assertIn("divide = te_pa_rs_year_innovation_value", self.value_body("te_pa_rs_country_year_share"))
        self.assertIn("divide = owner.te_pa_rs_year_innovation_value",
                      self.value_body("te_pa_rs_last_share_value"))
        core = (ROOT / "common/scripted_effects/te_pa_core_effects.txt").read_text(encoding="utf-8-sig")
        self.assertIn("set_variable = { name = te_pa_r_rs_last_share value = "
                      "scope:te_pa_sync_firm.te_pa_rs_last_share_value }", core)
        self.assertRegex(self.loc, r"(?m)^ te_pa_ov_rs_some:0 .*te_pa_rs_country_year_share'\)\|%1\]")
        self.assertRegex(self.loc, r"(?m)^ te_pa_aw_rs_last_some:0 .*te_pa_r_rs_last_share'\)\|%1\]")
        # the switch: below 1,000 whole, from 1,000 with |K (gui_modding_guide.md § Format Specifiers)
        for fig, read in (("te_pa_ov_rs_amt", "te_pa_rs_country_year_value"),
                          ("te_pa_aw_rs_last_amt", "te_pa_r_rs_last_amt"),
                          ("te_pa_ledger_progress", "te_pa_l_size"),
                          ("te_pa_ov_rs_year", "te_pa_rs_year_innovation_value")):
            with self.subTest(fig=fig):
                self.assertRegex(self.loc, rf"(?m)^ {fig}:0 .*'\(CFixedPoint\)1000' \), '{fig}_n', '{fig}_k'")
                self.assertRegex(self.loc, rf"(?m)^ {fig}_k:0 .*{read}'\)\|K\]")
                self.assertRegex(self.loc, rf"(?m)^ {fig}_n:0 .*{read}'\)\|0\]")
        for verb in (80, 84, 85):
            with self.subTest(verb=verb):
                self.assertRegex(self.loc, rf"(?m)^ te_pa_ledger_verb_{verb}:0 .*\$te_pa_ledger_progress\$#! progress")


class SecrecyAndLedgerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (ROOT / TECH_EFFECTS).read_text(encoding="utf-8-sig")

    def test_an_unexposed_theft_names_no_author(self):
        self.assertIn("te_pa_spy_lines = { HOME_VERB = 84 TARGET_VERB = 86 KNOWN = 0 }", self.text)
        self.assertIn("te_pa_spy_lines = { HOME_VERB = 85 TARGET_VERB = 87 KNOWN = 1 }", self.text)

    def test_nothing_of_a_theft_reaches_the_row(self):
        core = (ROOT / "common/scripted_effects/te_pa_core_effects.txt").read_text(encoding="utf-8-sig")
        sync = core[core.index("te_pa_row_sync = {"):]
        sync = sync[:sync.index("\n}\n")]
        self.assertNotIn("te_pa_sp_", sync)
        self.assertIn("FROM = te_pa_lab_tp TO = te_pa_r_lab_tp", sync)

    def test_the_codes_sit_in_task_7s_block(self):
        verbs = {int(v) for v in re.findall(r"\b(?:VERB|HOME_VERB|TARGET_VERB) = (\d+)", self.text)}
        self.assertEqual(verbs, set(range(80, 89)))
        custom = (ROOT / "common/customizable_localization/te_pa_custom_loc.txt").read_text(encoding="utf-8-sig")
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization" / "english").glob("*.yml"))
        for verb in sorted(verbs):
            with self.subTest(verb=verb):
                self.assertIn(f"var:te_pa_l_verb ?= {verb} }}\n\t\tlocalization_key = te_pa_ledger_verb_{verb}", custom)
                self.assertRegex(loc, rf"(?m)^ te_pa_ledger_verb_{verb}:0 ")

    def test_the_lines_name_the_technology(self):
        self.assertIn(gen.cfg.NameLoc("te_pa_ledger_tech", "tech", "te_pa_l_tech"), cfg.NAME_LOCS)
        loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        for verb in (80, 84, 85, 86, 87):
            line = re.search(rf"(?m)^ te_pa_ledger_verb_{verb}:0 (.*)$", loc).group(1)
            self.assertIn("GetCustom('te_pa_ledger_tech')", line)


class WeightAndPostureTest(unittest.TestCase):
    def test_a_technical_lead_halves_under_two_laws_and_stays_clamped(self):
        text = (ROOT / "common/script_values/te_pa_goals_values.txt").read_text(encoding="utf-8-sig")
        body = text[text.index("te_pa_w_tech_value = {"):]
        body = body[:body.index("\n}\n")]
        half = body.index("te_pa_ip_tech_half = yes")
        self.assertLess(half, body.index("min = te_pa_weight_min"))
        self.assertIn("multiply = te_pa_w_tech_ip_half", body)
        triggers = (ROOT / TECH_TRIGGERS).read_text(encoding="utf-8-sig")
        trig = triggers[triggers.index("te_pa_ip_tech_half = {"):]
        trig = trig[:trig.index("\n}\n")]
        self.assertEqual(set(re.findall(r"has_law = law_type:(\w+)", trig)),
                         {"law_no_ip_protection", "law_state_intellectual_property"})

    def test_the_state_first_is_state_ip_not_posture(self):
        """The owner, 2026-12-19: posture stays one-dimensional, so a Favored firm's research no longer goes to the
        state's technology first."""
        text = (ROOT / TECH_TRIGGERS).read_text(encoding="utf-8-sig")
        body = text[text.index("te_pa_rs_state_first = {"):]
        body = body[:body.index("\n}\n")]
        self.assertNotIn("te_pa_posture", body)
        self.assertIn("law_state_intellectual_property", body)
        loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        favored = re.search(r"(?m)^ te_pa_posture_favored_does_tt:0 (.*)$", loc).group(1)
        self.assertNotIn("research", favored)


class ChecksTest(unittest.TestCase):
    def test_the_self_check_has_its_row(self):
        playtest = (ROOT / PLAYTEST).read_text(encoding="utf-8")
        self.assertIn("| `firm_research` (Task 7) |", playtest)
        debug = (ROOT / "common/scripted_effects/te_pa_debug_effects.txt").read_text(encoding="utf-8-sig")
        self.assertIn("TE_SELF_CHECK OK firm_research", debug)
        self.assertIn("TE_SELF_CHECK BROKEN firm_research", debug)

    def test_the_research_check_reads_a_ladder_with_a_comparison(self):
        """has_technology_progress compares its progress (traits <, <=, =, !=, >, >=), so `progress = Y` is an
        equality no grant meets: the first version's check logged BROKEN on that (smoke run, 2026-11-28). The check
        reads with >=, before and after the grant, thresholds a share of the cost can reach and thresholds only points
        can, so its one line says whether the grant landed and on which scale."""
        debug = (ROOT / "common/scripted_effects/te_pa_debug_effects.txt").read_text(encoding="utf-8-sig")
        reads = re.findall(r"has_technology_progress = \{ technology = \$TECH\$ progress (\S+) (\S+) \}", debug)
        self.assertTrue(reads)
        self.assertEqual({op for op, _ in reads}, {">="})
        thresholds = {value for _, value in reads}
        for value in ("0.001", "0.01", "0.1", "0.5", "1", "10", "100", "1000", "10000", "1000000",
                      "$LOW$", "$HIT$", "$AMT$"):
            self.assertIn(value, thresholds)
        for when in ("before", "after"):
            self.assertIn(f"te_pa_debug_research_ladder = {{ TECH = $TECH$ WHEN = {when} }}", debug)
        amount = "amount=[GetGlobalVariable('te_pa_sc_rs_given').GetValue|0]"
        for verdict in (f"OK firm_research tech=$TECH$ {amount} scale=points",
                        f"OK firm_research tech=$TECH$ {amount} scale=share",
                        f"BROKEN firm_research tech=$TECH$ {amount} landed=no",
                        f"BROKEN firm_research tech=$TECH$ {amount} threshold_ignored"):
            self.assertIn(f"TE_SELF_CHECK {verdict}", debug)

    def test_the_research_check_goes_once_around_the_rungs(self):
        """The ladders before and after the grant and the verdict stand outside the rungs, so the engine expands them
        once a technology at load; each rung reads its own literals just before and just after its grant."""
        body = block(generated_text(), "te_pa_gen_research_era_7")
        for name, n in (("arm", 1), ("read", 1), ("low", body.count("add_technology_progress")),
                        ("hit", body.count("add_technology_progress"))):
            self.assertEqual(body.count(f"te_pa_debug_research_{name} = {{"), n, name)
        steps = [int(s) for s in re.findall(r"var:te_pa_rs_steps >= (\d+)", body)]
        self.assertEqual(steps[0], min(steps[1:]), "the check covers every rung")
        order = [body.index(s) for s in ("research_arm", "research_low", "add_technology_progress", "research_hit")]
        self.assertEqual(order, sorted(order))
        self.assertLess(body.rindex("research_hit"), body.index("research_read"))

    def test_the_generator_is_current(self):
        self.assertEqual(gen.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
