"""Private Actors, the trust and the foundation (docs/systems/mod_systems/private_actors.md § The Trust; plan Task 4).

What is pinned here:

- every firm type with a sector has its three generated modifiers (te_pa_cartel_<type>, te_pa_cartel_rents_<type>,
  te_pa_found_<type>), the cut carrying exactly the type's building types' throughput at a point a unit and the rents
  the Wealth Concentration, and every throughput type they name is registered (vanilla's, the mod's, or the
  generated definitions);
- pa7: the cut is the company bonus at most the cap, scaled by strength (a model here); a cartel is always known, and
  proof is what a suit, a levy, pressing and the Bring Suits order need;
- the teardown removes the cartel and foundation families (generated remove-all effects it reaches), and every
  generated add_modifier names a modifier those remove;
- te_pa_spend_funds is the only effect that lowers te_pa_funds, and te_pa_income the only one that raises it
  (plan Review Focus 4; second pass § 6.1);
- te_pa_act's lists name only verbs that have both a te_pa_can_ trigger and a te_pa_do_ effect;
- each modifier has one refresh site: the cartel's in the quarter, the foundation's in the state pulse;
- the row copies the cartel's strength, its proof, its cut and the bonus behind it;
- the trust's ledger verbs sit in Task 4a's block, 20-29, and the self-check has its play-test row.

Run: .venv/bin/python -m pytest test_private_actors_trust.py -q
"""

import json
import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_private_actors as gen  # noqa: E402

TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
ON_ACTIONS = "common/on_actions/te_pa_on_actions.txt"
GOAL_CODES = {"inputs": 1, "market": 2, "abroad": 3, "law": 4, "dominance": 5, "labor": 6, "tech": 7, "survival": 8}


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


_DATA = None


def gen_data():
    global _DATA
    if _DATA is None:
        _DATA = gen.Data.from_state(gen.load_state())
    return _DATA


def registered() -> set:
    names = set(json.loads((ROOT / gen.VANILLA_MODIFIER_TYPES).read_text(encoding="utf-8")))
    for path in (ROOT / gen.MODIFIER_TYPES_DIR).glob("*.txt"):
        names.update(re.findall(r"^(?:[A-Z_]+:)?(\w+)\s*=\s*\{", path.read_text(encoding="utf-8-sig"), re.M))
    return names


class GeneratedModifiersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modifiers = parse(gen.STATIC_MODIFIERS_OUT)
        cls.sectors = plan().sectors

    def fields(self, name) -> dict:
        return {k: v for k, v in items(self.modifiers[name][1]) if k != "icon"}

    def test_every_type_with_a_sector_has_its_two_and_every_building_type_its_cut(self):
        self.assertGreater(len(self.sectors), 300)
        for s in self.sectors:
            for prefix in (gen.CARTEL_RENTS_PREFIX, gen.FOUNDATION_PREFIX):
                with self.subTest(modifier=prefix + s.company):
                    self.assertIn(prefix + s.company, self.modifiers)
        expected = {p + s.company for s in self.sectors for p in (gen.CARTEL_RENTS_PREFIX, gen.FOUNDATION_PREFIX)}
        # #2288: the cartels' cut, one a building type some firm type lists
        expected |= {gen.CUT_PREFIX + b for b in plan().cut_types()}
        # Task 5a's patronage modifiers, one an interest group type (test_private_actors_politics.py holds them)
        expected |= {gen.PATRONAGE_PREFIX + ig for ig in plan().igs}
        # Task 7's laboratories, one a firm type (test_private_actors_tech.py holds them)
        expected |= {gen.LAB_PREFIX + s.company for s in self.sectors}
        # Task 6's company towns, two a firm type (test_private_actors_workforce.py holds them)
        expected |= {p + s.company for s in self.sectors for p in (gen.TOWN_MILD_PREFIX, gen.TOWN_HARSH_PREFIX)}
        # Task 8's relief lines and their lifts at the seat, a pair a firm type (test_private_actors_relief.py)
        expected |= {p + s.company for s in self.sectors for p in (gen.RELIEF_PREFIX, gen.RELIEF_LIFT_PREFIX)}
        # Task 9's concessions and trading posts, a pair a firm type (test_private_actors_abroad.py)
        expected |= {p + s.company for s in self.sectors for p in (gen.CONCESSION_PREFIX, gen.POST_PREFIX)}
        # the third pass's laws track: the movement money, one a movement type its money can move
        # (test_private_actors_campaign.py holds them)
        expected |= {gen.MOVEMENT_MONEY_PREFIX + m for m in plan().fundable_movements()}
        # holding requests step 4: organizations' locals, one a movement type that holds them (test_pa_locals.py)
        expected |= {gen.LC_PREFIX + m for m in gen.lc_keys(plan())}
        self.assertEqual(set(self.modifiers), expected, "a generated modifier for no sector")

    def test_the_cut_is_a_building_types_and_the_rents_a_firm_types(self):
        # #2288: one cut a building type, every type some firm type lists (a flagship's too: a cartel is always
        # known), at one point of that type's throughput, applied at the cut in points (te_pa_cc_<type>); the per-firm
        # cut family is gone. Each firm type's rents' Wealth Concentration in a modifier of its own, at the strength
        # over 100 times its ratio (a multiplier scales every field).
        unit = -gen.cfg.NUMBERS["cartel_cut_unit"]
        self.assertAlmostEqual(gen.cfg.NUMBERS["cartel_cut_unit"], 0.01)
        types = plan().cut_types()
        self.assertEqual(set(types), {b for s in self.sectors for b in s.buildings})
        self.assertGreater(len(types), 300)
        for b in types:
            with self.subTest(modifier=gen.CUT_PREFIX + b):
                fields = self.fields(gen.CUT_PREFIX + b)
                self.assertEqual(set(fields), {f"{b}_throughput_add"})
                self.assertAlmostEqual(float(fields[f"{b}_throughput_add"]), unit)
        self.assertFalse([m for m in self.modifiers if m.startswith("te_pa_cartel_company_")])
        self.assertFalse(hasattr(gen, "CARTEL_PREFIX") or hasattr(gen, "CARTEL_CUT_PREFIX"))
        for s in self.sectors:
            rents = self.fields(gen.CARTEL_RENTS_PREFIX + s.company)
            self.assertEqual(rents, {"country_wealth_concentration_economy_add": str(gen.cfg.NUMBERS["cartel_wealth"])})

    def test_no_secret_cartel_modifier_is_left(self):
        # pa7: the anonymous family (te_pa_cartel_secret_<type>, "Restricted Supply (author unknown)") is gone, with its
        # apply branch and the flagship exclusion; Sector.plain stays for the readers that still want it.
        self.assertFalse(hasattr(gen, "CARTEL_SECRET_PREFIX"))
        self.assertFalse([m for m in self.modifiers if m.startswith("te_pa_cartel_secret_")])
        for path in (gen.EFFECTS_OUT, gen.LOC_OUT, "common/static_modifiers/te_pa_gen_modifiers.txt"):
            self.assertNotIn("te_pa_cartel_secret", (ROOT / path).read_text(encoding="utf-8-sig"), path)

    def test_foundations_carry_education_and_mortality(self):
        for s in self.sectors:
            fields = self.fields(gen.FOUNDATION_PREFIX + s.company)
            self.assertEqual(float(fields["state_education_access_add"]), gen.cfg.NUMBERS["found_education"])
            self.assertEqual(float(fields["state_mortality_mult"]), -gen.cfg.NUMBERS["found_mortality"])
            # the census's cause tag beside the mortality line, at its value (test_demographics_cause_tags.py)
            self.assertEqual(float(fields[gen.FOUNDATION_DEATH_TAG]), -gen.cfg.NUMBERS["found_mortality"])
            self.assertEqual(set(fields), {"state_education_access_add", "state_mortality_mult", gen.FOUNDATION_DEATH_TAG})

    def test_every_type_they_name_is_registered(self):
        names = registered()
        used = {k for name in self.modifiers for k in self.fields(name)}
        self.assertEqual(used - names, set(), "an unregistered type is dropped at load")

    def test_the_generated_definitions_are_only_the_missing_ones(self):
        generated = set(parse(gen.MODIFIER_TYPES_OUT))
        self.assertTrue(generated)
        elsewhere = gen.registered_types(ROOT)
        self.assertEqual(generated & elsewhere, set(), "registered twice")
        for name in generated:
            self.assertRegex(name, r"^building_\w+_throughput_add$")

    def test_names_name_the_firm_and_the_cut_its_building(self):
        # The rents under the company's name; the cut under the building's, spliced from its key (#2288).
        loc = (ROOT / gen.LOC_OUT).read_text(encoding="utf-8-sig")
        for s in self.sectors[:40]:
            with self.subTest(company=s.company):
                self.assertIn(f' {gen.CARTEL_RENTS_PREFIX}{s.company}:0 "${s.company}$ $te_pa_holding_cartel_rents$"', loc)
                self.assertIn(f' {gen.FOUNDATION_PREFIX}{s.company}:0 "${s.company}$ $te_pa_holding_found$"', loc)
        for b in ("building_motor_industry", "building_shipyard", "building_arms_industry"):
            self.assertIn(f' {gen.CUT_PREFIX}{b}:0 "$te_pa_cut_word$ ${b}$"', loc)
            self.assertIn(f' {gen.CUT_PREFIX}{b}_desc:0 "$te_pa_cut_desc$"', loc)

    def test_organize_loc_files_them_in_the_generated_file(self):
        import organize_loc
        for key in (gen.CUT_PREFIX + "building_motor_industry", gen.CUT_PREFIX + "building_motor_industry_desc",
                    gen.CARTEL_RENTS_PREFIX + "company_basf_desc", gen.FOUNDATION_PREFIX + "company_basf"):
            self.assertEqual(organize_loc.categorize_key(key, set()), "PA_GENERATED")
        for name in sorted(parse(gen.MODIFIER_TYPES_OUT))[:5]:
            self.assertEqual(organize_loc.categorize_key(name, set()), "PA_GENERATED")
            self.assertEqual(organize_loc.categorize_key(name + "_desc", set()), "PA_GENERATED")
        for key in ("te_pa_cartel_rents_desc", "te_pa_cut_desc", "te_pa_cut_word"):
            self.assertEqual(organize_loc.categorize_key(key, set()), "MISCELLANEOUS")
        self.assertEqual(organize_loc.categorize_key("building_textile_mills_throughput_add", set()), "BUILDINGS")


class TeardownTest(unittest.TestCase):
    """The rule switched off: the trust's families go (plan § Rules; test_private_actors.TeardownTest holds the
    hand-written add_modifiers, this the generated ones)."""

    @classmethod
    def setUpClass(cls):
        cls.effects = {**te_pa("common/scripted_effects"), **parse(gen.EFFECTS_OUT)}
        cls.modifiers = set(parse(gen.STATIC_MODIFIERS_OUT))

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

    def test_the_teardown_removes_both_families(self):
        removed, seen = self.reached("te_pa_teardown")
        self.assertIn("te_pa_gen_cartel_remove_all", seen)
        self.assertIn("te_pa_gen_cut_clear", seen)
        self.assertIn("te_pa_gen_found_remove_all", seen)
        self.assertEqual(self.modifiers - removed, set(), "a trust modifier the teardown leaves")

    def test_every_generated_add_is_a_removed_modifier(self):
        added = {dict(items(v))["name"] for k, v in walk(parse(gen.EFFECTS_OUT)) if k == "add_modifier"}
        self.assertTrue(added)
        self.assertLessEqual(added, self.modifiers)

    def test_the_foundations_teardown_walks_the_index_not_every_state(self):
        # te_pa_trust_teardown's body, written into te_pa_teardown
        body = self.effects["te_pa_teardown"][1]
        lists = [dict(items(v)).get("variable") for k, v in walk(body) if k == "every_in_global_list"]
        self.assertIn("te_pa_found_states", lists)
        self.assertFalse(any(k in ("every_state", "every_scope_state") for k, _ in walk(body)))

    def test_the_clear_takes_the_cartel_off(self):
        _removed, seen = self.reached("te_pa_clear_firm")
        self.assertIn("te_pa_trust_clear", seen)
        self.assertIn("te_pa_gen_cartel_remove", seen)
        # its part of the cut at the country's next refresh (#2288)
        body = (ROOT / "common/scripted_effects/te_pa_trust_effects.txt").read_text(encoding="utf-8-sig")
        self.assertIn("name = te_pa_cut_dirty value = 1", body.split("\nte_pa_trust_clear = {")[1].split("\n}\n")[0])


class SpendTest(unittest.TestCase):
    """Money from nowhere or money twice (plan Review Focus 4; second pass § 6.1): te_pa_funds rises in one place and
    goes down in one place."""

    ALLOWED = {
        # (effect, value written): the record's start (0, then its starting capital through te_pa_income), the one
        # income effect (retained earnings out of the pool, a relief line's and a compensation's payments from the
        # treasury: test_private_actors_funds.py holds each to its source), and the spend. No clamp: a balance above
        # the cap stays the firm's, and the cap only stops what it keeps back.
        ("te_pa_make_record", "0"),
        ("te_pa_income", "te_pa_funds_after_income"),
        ("te_pa_spend_funds", "te_pa_funds_after_spend"),
        # The actor chassis S4: a movement actor's record's start, and its restore from the mirror.
        ("te_pa_ma_attach", "0"),
        ("te_pa_gen_ma_mirror_read", "scope:te_pa_home.var:te_pa_mam_funds_$MV$"),
        # Phase 1's container host: a container actor's record's start (te_pa_ca_effects.txt).
        ("te_pa_ca_make", "0"),
    }

    def test_te_pa_spend_funds_is_the_only_spender(self):
        found = set()
        for path in sorted((ROOT / "common").rglob("*.txt")):
            text = path.read_text(encoding="utf-8-sig", errors="replace")
            if "te_pa_funds" not in text:
                continue
            for top, (_op, body) in parse(path.relative_to(ROOT)).items():
                for key, value in walk(body):
                    if key in ("set_variable", "change_variable") and isinstance(value, (dict, list)):
                        fields = dict(items(value))
                        if fields.get("name") == "te_pa_funds":
                            found.add((top, fields.get("value", "change_variable")))
        self.assertEqual(found, self.ALLOWED)

    def test_income_never_subtracts(self):
        values = parse("common/script_values/te_pa_core_values.txt")
        keys = {k for k, _ in walk(values["te_pa_funds_after_income"][1])}
        self.assertNotIn("subtract", keys)

    def test_the_spend_takes_nothing_from_the_pool(self):
        body = te_pa("common/scripted_effects")["te_pa_spend_funds"][1]
        self.assertNotIn("add_investment_pool", {k for k, _ in walk(body)})

    def test_every_spend_passes_a_named_value(self):
        for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
            for m in re.finditer(r"te_pa_spend_funds = \{ AMOUNT = (\S+) USE = \w+ \}", path.read_text(encoding="utf-8-sig")):
                # a holding's value by its token, or the strength step's staged sum (te_pa_strength_effects.txt)
                self.assertRegex(m.group(1), r"^te_pa_(\w|\$H\$)+_value$|^te_pa_v_st_(amt|pay)$", path.name)


class DispatchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = te_pa("common/scripted_effects")
        cls.triggers = {**te_pa("common/scripted_triggers")}

    def test_te_pa_act_dispatches_on_the_goal(self):
        body = self.effects["te_pa_act"][1]
        calls = [k for k, _ in walk(body) if k.startswith("te_pa_act_")]
        self.assertTrue(calls)
        for call in calls:
            self.assertIn(call, self.effects)
            self.assertIn(call.removeprefix("te_pa_act_"), GOAL_CODES)

    def test_every_listed_verb_has_a_trigger_and_an_effect(self):
        # the goals' lists are written into te_pa_act; the abroad list is its own
        lists = [name for name in self.effects if name.startswith("te_pa_act_")]
        called = set()
        verbs = set()
        for name in lists + ["te_pa_act"]:
            for key, value in walk(self.effects[name][1]):
                if key.startswith("te_pa_can_"):
                    verbs.add(key.removeprefix("te_pa_can_"))
                elif key.startswith("te_pa_do_"):
                    verbs.add(key.removeprefix("te_pa_do_"))
                    called.add(key)
        self.assertGreaterEqual(verbs, {"stall", "form_cartel", "capture_reg", "expand", "press_cartel", "endow",
                                        "speed", "campaign", "back_side", "found_press", "research", "steal",
                                        "found_lab", "welfare", "strikebreak"})
        for verb in sorted(verbs):
            with self.subTest(verb=verb):
                self.assertIn(f"te_pa_can_{verb}", self.triggers)
                # a verb's effect is called and defined, or its body is written into its branch
                if f"te_pa_do_{verb}" in called:
                    self.assertIn(f"te_pa_do_{verb}", self.effects)

    def test_each_branch_pairs_its_trigger_with_its_effect(self):
        # the goals' lists, the abroad list among them, are written into te_pa_act: each branch a verb's trigger
        # opens runs that verb's effect, or, where the effect's body is written into it, runs no other verb's
        paired = 0
        for name in ("te_pa_act",):
            for key, value in walk(self.effects[name][1]):
                if key not in ("if", "else_if"):
                    continue
                branch = dict(items(value))
                limit = [k for k, _ in items(branch.get("limit", {}))] if isinstance(branch.get("limit"), dict) else []
                if len(limit) != 1 or not limit[0].startswith("te_pa_can_"):
                    continue
                do = limit[0].replace("te_pa_can_", "te_pa_do_")
                done = [k for k in branch if k != "limit"]
                with self.subTest(list=name, verb=do):
                    if do in self.effects:
                        self.assertEqual(done, [do], name)
                    else:
                        self.assertTrue(done)
                        self.assertFalse([k for k in done if k.startswith("te_pa_do_")], name)
                paired += 1
        self.assertGreater(paired, 30)

    def test_the_turn_acts_after_choosing(self):
        turn = [k for k, _ in items(te_pa("common/scripted_effects")["te_pa_turn"][1])]
        self.assertLess(turn.index("te_pa_choose_goal"), turn.index("te_pa_act"))
        # the exposure rolls (te_pa_expose_rolls's body, written into the turn) after the act
        text = (ROOT / CORE_EFFECTS).read_text(encoding="utf-8-sig")
        body = text.split("\nte_pa_turn = {")[1].split("\n}\n")[0]
        self.assertLess(body.index("te_pa_act = yes"), body.index("save_scope_as = te_pa_expose_firm"))


class RefreshSiteTest(unittest.TestCase):
    """One refresh site a modifier (the dynamic-modifier pattern): the cartel's from the quarter, the foundation's
    from the state pulse, where ROOT is the state its multiplier resolves against."""

    def callers(self, callee: str) -> set:
        out = set()
        for folder in ("common/scripted_effects", "common/on_actions", "common/scripted_guis"):
            for path in sorted((ROOT / folder).glob("*.txt")):
                text = path.read_text(encoding="utf-8-sig", errors="replace")
                if callee not in text:
                    continue
                for top, (_op, body) in parse(path.relative_to(ROOT)).items():
                    if any(k == callee for k, _ in walk(body)):
                        out.add(top)
        return out

    def test_the_cartel_is_applied_from_the_quarter(self):
        self.assertEqual(self.callers("te_pa_gen_cartel_apply"), {"te_pa_cartel_quarter"})
        self.assertEqual(self.callers("te_pa_cartel_quarter"), {"te_pa_quarter"})     # te_pa_trust_quarter's body

    def test_the_cut_is_applied_from_the_countrys_refresh(self):
        # #2288: the cut a building type's, applied once a pulse by the country, after every cartel has added its part
        self.assertEqual(self.callers("te_pa_gen_cut_apply"), {"te_pa_cut_refresh"})
        # te_pa_cut_rebuild's body, written into te_pa_monthly
        self.assertEqual(self.callers("te_pa_cut_refresh"), {"te_pa_quarter", "te_pa_monthly"})
        self.assertEqual(self.callers("te_pa_gen_cut_add"), {"te_pa_cartel_quarter", "te_pa_monthly"})
        core = (ROOT / "common/scripted_effects/te_pa_core_effects.txt").read_text(encoding="utf-8-sig")
        quarter = core.split("\nte_pa_quarter = {")[1].split("\n}\n")[0]
        self.assertLess(quarter.index("te_pa_cartel_quarter = yes"), quarter.index("te_pa_cut_refresh = yes"))
        self.assertLess(quarter.index("te_pa_row_sync = yes"), quarter.index("te_pa_cut_refresh = yes"))
        # the rebuild only in a month without the quarter, so one pulse never refreshes the cut twice
        monthly = core.split("\nte_pa_monthly = {")[1].split("\n}\n")[0]
        self.assertRegex(monthly, r"te_pa_quarter = yes\n\t\t\}\n(\t\t#[^\n]*\n)*\t\telse_if = \{\n\t\t\tlimit = "
                                  r"\{ has_variable = te_pa_cut_dirty \}\n")
        # the rebuild (te_pa_cut_rebuild's body, written into that branch): the parts summed again, the cut refreshed
        rebuild = monthly[monthly.index("limit = { has_variable = te_pa_cut_dirty }"):]
        rebuild = rebuild[:rebuild.index("\n\t\t}\n")]
        self.assertLess(rebuild.index("te_pa_gen_cut_add"), rebuild.index("te_pa_cut_refresh = yes"))

    def test_the_foundation_is_applied_from_the_state_pulse(self):
        self.assertEqual(self.callers("te_pa_gen_found_apply"), {"te_pa_state_monthly"})
        self.assertEqual(self.callers("te_pa_state_monthly"), {"te_pa_state_monthly_on_action"})
        text = (ROOT / ON_ACTIONS).read_text(encoding="utf-8-sig")
        hook = text[text.index("on_monthly_pulse_state = {"):]
        self.assertIn("te_pa_state_monthly_on_action", hook[:hook.index("}")])

    def test_the_state_pulse_waits_for_the_rule(self):
        body = te_pa("common/scripted_effects")["te_pa_state_monthly"][1]
        first = dict(items(body))["if"]
        self.assertIn(("te_pa_on", "yes"), list(items(dict(items(first))["limit"])))


class SecrecyTest(unittest.TestCase):
    """§ 4.6: secrecy is against the state, and the player is the state."""

    def test_the_row_copies_what_the_state_knows(self):
        # pa7: a cartel is always known, so the row copies its own strength, with whether it is proven, its cut now
        # and the bonus that sized it; the regulator's stays as the state knows it.
        sync = te_pa("common/scripted_effects")["te_pa_row_sync"][1]
        copies = {dict(items(v))["TO"]: dict(items(v))["FROM"] for k, v in walk(sync) if k == "te_pa_copy_from"}
        self.assertEqual(copies["te_pa_r_cartel"], "te_pa_cartel")
        self.assertEqual(copies["te_pa_r_cartel_proven"], "te_pa_cartel_proven")
        self.assertEqual(copies["te_pa_r_cartel_cut"], "te_pa_cartel_cut")
        self.assertEqual(copies["te_pa_r_co_bonus"], "te_pa_co_bonus")
        for h in ("ceil", "price", "upk", "st"):
            self.assertEqual(copies[f"te_pa_r_cartel_{h}"], f"te_pa_cartel_{h}")
        self.assertEqual(copies["te_pa_r_reg"], "te_pa_reg_shown")
        values = parse("common/script_values/te_pa_trust_values.txt")
        self.assertNotIn("te_pa_cartel_shown_value", values)
        self.assertIn("_known ?= 1", (ROOT / "common/script_values/te_pa_trust_values.txt").read_text(
            encoding="utf-8-sig").split("te_pa_reg_shown_value = {")[1].split("\n}")[0])

    def test_a_cartels_lines_always_name_it(self):
        text = (ROOT / TRUST_EFFECTS).read_text(encoding="utf-8-sig")
        cartel = text.split("\nte_pa_ledger_cartel = {")[1].split("\n}")[0]
        self.assertIn("KNOWN = 1", cartel)
        self.assertNotIn("KNOWN = 0", cartel)
        self.assertNotIn("WHICH = cartel", text)
        self.assertIn("VERB = 25 KNOWN = 0", text)  # the regulator stays secret

    def test_the_ai_restrains_a_firm_with_any_cartel(self):
        # pa7: the state sees every cartel, so the posture reads the cartel itself, proven or not.
        posture = (ROOT / CORE_EFFECTS).read_text(encoding="utf-8-sig").split("te_pa_ai_posture = {")[1]
        posture = posture.split("\n}")[0]
        self.assertIn("te_pa_holds_cartel = yes", posture)
        self.assertNotIn("te_pa_holds_proven_cartel", posture)


class LedgerAndChecksTest(unittest.TestCase):
    def test_the_trust_codes_sit_in_task_4as_block(self):
        text = (ROOT / TRUST_EFFECTS).read_text(encoding="utf-8-sig")
        # te_pa_act holds the goals' lists, the modules' verbs written into them, and none of the trust's lines
        act = text.split("\nte_pa_act = {")[1].split("\n}\n")[0]
        text = text.replace(act, "")
        verbs = {int(v) for v in re.findall(r"\bVERB = (\d+)", text)}
        # and the trust's own lines among the verbs written into te_pa_act
        verbs |= {int(v) for v in re.findall(r"\bVERB = (\d+)", act) if 20 <= int(v) < 30}
        # the exposure's line (te_pa_expose_cartel's body, written into te_pa_turn)
        core = (ROOT / CORE_EFFECTS).read_text(encoding="utf-8-sig")
        if "VERB = 23 " in core.split("\nte_pa_turn = {")[1].split("\n}\n")[0]:
            verbs.add(23)
        # and issue #2202's 255-257, a law that forbids monopolies (its section of the same file)
        self.assertEqual(verbs, set(range(20, 30)) | {255, 256, 257})

    def test_the_self_check_has_its_row(self):
        playtest = (ROOT / "docs/testing/private-actors-playtest.md").read_text(encoding="utf-8")
        self.assertIn("| `cartel_rents` (probe 2)", playtest)
        debug = (ROOT / "common/scripted_effects/te_pa_debug_effects.txt").read_text(encoding="utf-8-sig")
        self.assertIn("TE_SELF_CHECK OK cartel_rents", debug)
        self.assertIn("TE_SELF_CHECK BROKEN cartel_rents", debug)


class CartelCutTest(unittest.TestCase):
    """pa7 and its follow-up, the owner's words of 2026-12-02: "the cartel impact should scale to the overall company
    throughput bonus - i.e. at maximum, it can cancel out the company bonus completely", and on sizing it by the share
    of the sector the firm owns: "I think this is good - it actually has a good side effect in my view: the company
    buildings then net get a bonus and non-company buildings net get a loss, which is an okay abstraction of monopoly
    power". The cut at strength 100 is the country's company throughput bonus (after the over-limit penalty, never
    below 0) times that share, with no cap; below 100 in proportion; none while eased. The rents follow the cut: the
    ratio is the full cut over the old full cut (0.2), held to at most 4 (the owner: "I might push that 3x up to 5x -
    half the estimated dividends withheld"). Run through the script values by the suit tests' small engine and held to
    a model written here."""

    REF = 0.2
    MOST = 4.0
    FLOOR = 0.33
    WEALTH = 5.0

    @classmethod
    def setUpClass(cls):
        from test_private_actors_suit import Engine, Scope

        class Exists(Engine):
            """The suit tests' engine, which also answers `exists = scope:x` (the share's read asks whether the
            quarter found the headquarters)."""

            def one(self, key, op, arg, s):
                if key == "exists" and isinstance(arg, str) and arg.startswith("scope:"):
                    return arg[6:] in self.saved
                return super().one(key, op, arg, s)

        cls.Engine, cls.Scope = Exists, Scope

    def given(self, bonus, n, most):
        """The bonus the companies give: the line times what the over-limit penalty leaves, never below 0."""
        share = max(0.0, (n - most) / most) if most > 0 else 0.0
        factor = max(0.0, min(1 - share, 1 - self.FLOOR)) if share > 0 else 1.0
        return max(bonus * factor, 0.0)

    def model(self, given, share, strength, eased):
        full = given * share
        mult = 0.0 if eased else min(max(strength / 100, 0.0), 1.0)
        ratio = min(full / self.REF, self.MOST)
        return {"full": full, "cut": full * mult, "ratio": ratio, "funds": 1 + mult * ratio,
                "wealth": self.WEALTH * mult * ratio}

    def firm(self, e, bonus, strength, own, home, eased=0, n=1, most=4, hq=True, ladder=0.0):
        """A firm at its cartel's quarter: the share read and written, then the bonus, then the ratio, as
        te_pa_cartel_quarter writes them; its values read after. own is its held levels (te_pa_gen_held_levels: each
        type's asset count held to the country's levels of the type, summed), home the country's levels of its
        types."""
        country = self.Scope("country")
        country.values.update({"modifier:country_company_throughput_bonus_add": bonus,
                               "num_companies": n, "max_num_companies": most})
        firm = self.Scope("company", owner=country, te_pa_cartel=strength)
        firm.values.update({"te_pa_gen_held_levels": own, "te_pa_gen_home_levels": home, "te_pa_v_levels": ladder,
                            "te_pa_fv_eased": eased})
        e.saved.pop("te_pa_hq", None)
        if hq:
            e.saved["te_pa_hq"] = firm
        firm.vars["te_pa_cartel_sector"] = e.ev("te_pa_cartel_sector_value", firm)
        firm.vars["te_pa_co_bonus"] = e.ev("te_pa_co_bonus_value", country)
        firm.vars["te_pa_cartel_ratio"] = e.ev("te_pa_cartel_ratio_value", firm)
        return firm, {"share": firm.vars["te_pa_cartel_sector"], "given": firm.vars["te_pa_co_bonus"],
                      "full": e.ev("te_pa_cartel_cut_full_value", firm), "cut": e.ev("te_pa_cartel_cut_value", firm),
                      "ratio": firm.vars["te_pa_cartel_ratio"],
                      "funds": e.ev("te_pa_cartel_funds_factor", firm),
                      "wealth": e.ev("te_pa_cartel_rents_mult_value", firm) * gen.cfg.NUMBERS["cartel_wealth"]}

    def test_the_numbers(self):
        self.assertNotIn("cartel_cut", gen.cfg.NUMBERS)
        self.assertAlmostEqual(gen.cfg.NUMBERS["cartel_rents_ref"], self.REF)
        self.assertAlmostEqual(gen.cfg.NUMBERS["cartel_rents_ratio_max"], self.MOST)
        self.assertAlmostEqual(gen.cfg.NUMBERS["cartel_cut_unit"], 0.01)
        self.assertAlmostEqual(gen.cfg.NUMBERS["cartel_wealth"], self.WEALTH)
        values = parse("common/script_values/te_pa_trust_values.txt")
        self.assertEqual(values["te_pa_co_over_limit_min"][1], str(self.FLOOR))
        self.assertNotIn("te_pa_cartel_cut_cap", values)
        defines = json.loads((ROOT / "vanilla_parsed/defines.json").read_text(encoding="utf-8"))
        self.assertEqual(float(defines["NEconomy"]["COMPANY_OVER_LIMIT_BONUS_PENALTY_MIN"]), self.FLOOR)
        self.assertAlmostEqual(self.Engine().ev("te_pa_cartel_funds_rise_max", self.Scope("company")), self.MOST)

    def test_the_share_is_the_held_levels_over_the_countrys(self):
        e = self.Engine()
        for own, home, hq, ladder, want in ((30, 100, True, 0, 0.3), (0, 100, True, 0, 0.0), (100, 100, True, 0, 1.0),
                                            # no levels of its types in the country: no share, no cut
                                            (40, 0, True, 0, 0.0),
                                            # #2288: no headquarters found, no read of its levels a type: no share,
                                            # as it adds nothing to the country's cut (the ladder is no longer read)
                                            (999, 200, False, 50, 0.0)):
            with self.subTest(own=own, home=home, hq=hq):
                self.assertAlmostEqual(self.firm(e, 0.3, 100.0, own, home, hq=hq, ladder=ladder)[1]["share"], want)

    def test_the_held_levels_hold_each_type_to_the_countrys(self):
        # #2288: te_pa_gen_held_levels sums, over the firm type's building types, the headquarters' asset count of the
        # type held to the country's levels of it; one type's levels never fill another. #2289: the count is worldwide,
        # so it is taken times the part at home its last turn kept (te_pa_hf_<type>), where it kept one.
        values = (ROOT / "common/script_values/te_pa_gen_values.txt").read_text(encoding="utf-8-sig")
        held = values.split("\nte_pa_gen_held_levels = {")[1].split("\n}\n")[0]
        self.assertIn("limit = { exists = scope:te_pa_hq }", held)
        for s in plan().sectors[:30]:
            branch = held.split(f"is_company_type = company_type:{s.company} }}")[1].split("\t\t}")[0]
            with self.subTest(company=s.company):
                for b in s.buildings:
                    self.assertIn(f'add = {{ value = 0 owner = {{ add = "country_has_building_type_levels(bt:{b})" }}'
                                  f' max = {{ value = 0 scope:te_pa_hq = {{ add = "num_building_assets_of_type({b})" }}'
                                  f' if = {{ limit = {{ has_variable = te_pa_hf_{b} }} multiply = var:te_pa_hf_{b} }} }} }}',
                                  branch)
                self.assertEqual(branch.count("add = { value = 0 owner"), len(s.buildings))
        trust = (ROOT / "common/script_values/te_pa_trust_values.txt").read_text(encoding="utf-8-sig")
        share = trust.split("\nte_pa_cartel_sector_value = {")[1].split("\n}\n")[0]
        self.assertIn("value = te_pa_gen_held_levels", share)
        self.assertNotIn("te_pa_gen_own_levels", share)
        self.assertNotIn("te_pa_v_levels", share)

    def test_the_cut_is_the_bonus_times_the_share_with_no_cap(self):
        e = self.Engine()
        for bonus in (-0.1, 0.0, 0.09, 0.19, 0.30, 0.45):
            for share in (0.0, 0.1, 0.3, 0.6, 1.0):
                for n, most in ((4, 4), (5, 4), (8, 4), (12, 4), (2, 0)):
                    for strength in (0.0, 50.0, 100.0):
                        for eased in (0, 1):
                            with self.subTest(bonus=bonus, share=share, companies=n, limit=most, strength=strength,
                                              eased=eased):
                                given = self.given(bonus, n, most)
                                want = self.model(given, share, strength, eased)
                                got = self.firm(e, bonus, strength, share * 100, 100, eased, n, most)[1]
                                self.assertAlmostEqual(got["given"], given, places=6)
                                for k in ("full", "cut", "ratio", "funds", "wealth"):
                                    self.assertAlmostEqual(got[k], want[k], places=6, msg=k)
                                # the owner's picture: never more than the bonus, and the company's own levels keep
                                # bonus x (1 - share) of it
                                self.assertLessEqual(got["full"], given + 1e-9)

    def test_the_cut_passes_the_old_cap_and_the_rents_stop_at_the_hold(self):
        e = self.Engine()
        # (bonus, share, ratio): 1.4; 3; past the hold, held to 4
        for bonus, share, ratio in ((0.35, 0.8, 1.4), (0.6, 1.0, 3.0), (1.0, 0.9, 4.0)):
            with self.subTest(bonus=bonus, share=share):
                got = self.firm(e, bonus, 100.0, share * 100, 100)[1]
                self.assertAlmostEqual(got["cut"], bonus * share, places=6)
                self.assertGreater(got["cut"], self.REF)
                self.assertAlmostEqual(got["ratio"], ratio, places=6)
                self.assertAlmostEqual(got["funds"], 1 + ratio, places=6)
                self.assertAlmostEqual(got["wealth"], self.WEALTH * ratio, places=6)
                self.assertLessEqual(got["funds"], 1 + self.MOST + 1e-9)
        # Wealth Concentration's economic term holds its sum to 15 whatever a cartel adds (up to 20 at the hold)
        econ = parse("common/script_values/te_demog_values.txt")["te_demog_wc_econ_term"][1]
        self.assertEqual(econ["max"], ("=", "15"))
        self.assertEqual(econ["min"], ("=", "-15"))

    # The 1900 soak's cartels (the PR's table): the bonus under the pa7 follow-up's Freedom of Contract, the share
    # read, and at strength 100 the cut, the ratio and the Funds factor.
    ROWS_1900 = (
        ("Meissen, Germany", 0.339, 0.932, 0.3159, 1.5797, 2.5797),
        ("Krupp, Germany", 0.339, 0.792, 0.2685, 1.3424, 2.3424),
        ("CGV, France", 0.278, 1.0, 0.278, 1.39, 2.39),
        ("Jiangnan Weaving Bureaus, China", 0.196, 1.0, 0.196, 0.98, 1.98),
        ("Danish agriculture, Freedom of Contract", 0.181, 0.292, 0.0529, 0.2643, 1.2643),
        ("Zanzibari wine and fruit, Guilds", 0.067, 0.889, 0.0596, 0.2978, 1.2978),
    )

    def test_the_1900_rows(self):
        e = self.Engine()
        for name, bonus, share, cut, ratio, funds in self.ROWS_1900:
            with self.subTest(row=name):
                got = self.firm(e, bonus, 100.0, share * 1000, 1000)[1]
                self.assertAlmostEqual(got["cut"], cut, places=3)
                self.assertAlmostEqual(got["ratio"], ratio, places=3)
                self.assertAlmostEqual(got["funds"], funds, places=3)
                half = self.firm(e, bonus, 50.0, share * 1000, 1000)[1]
                self.assertAlmostEqual(half["funds"], 1 + (funds - 1) / 2, places=3)
                eased = self.firm(e, bonus, 100.0, share * 1000, 1000, eased=1)[1]
                self.assertAlmostEqual(eased["cut"], 0.0, places=6)
                self.assertAlmostEqual(eased["funds"], 1.0, places=6)
                self.assertAlmostEqual(eased["wealth"], 0.0, places=6)

    def test_no_rents_before_the_first_quarter(self):
        country = self.Scope("country")
        firm = self.Scope("company", owner=country, te_pa_cartel=100.0)
        firm.values["te_pa_fv_eased"] = 0
        self.assertAlmostEqual(self.Engine().ev("te_pa_cartel_funds_factor", firm), 1.0, places=6)

    # The owner, 2026-12-02, on two cartels in one sector: "if that can happen, we may want to consider altering the
    # market power or cartel formulae, so the total cartel effect of multiple firms is always strictly less than (or
    # maybe less than or equal) to the effect of a single firm formed from them combined." The coordinator's rule of
    # 2026-12-02 (#2288): the cut is a building type's. Modelled: firms of one country, each with a set of building
    # types; per firm its levels of each type at home and abroad (the asset count is worldwide, #2289). Each firm's
    # figures are the script's (te_pa_cartel_sector_value over its held levels: each type's levels held to the
    # country's), its Market Power Hold x Reach (te_pa_hold_own_ratio: its worldwide levels over its market's, here the
    # country's, times a Reach and import part that do not read the share), its strength its ceiling (Market Power x
    # 100). The country's cut on each type is the generated add's and apply's (cut_on). The combined firm has every
    # type of the parts and all their levels.

    def cut_on(self, bonus, home, parts):
        """te_pa_gen_cut_add for each cartel firm, then te_pa_gen_cut_apply: on each type, the bonus times the sum of
        strength over 100 times the firm's levels of the type held to the country's, at most the country's levels,
        over them. parts is [(strength over 100, {type: levels it owns})]."""
        out = {}
        for t, levels in home.items():
            total = sum(s * min(own[t], levels) for s, own in parts if t in own)
            out[t] = bonus * min(total, levels) / levels if levels > 0 else 0.0
        return out

    def market(self, e, bonus, firms, home, strengths=None):
        """The country's cut on each type and the firms' rents (their Wealth Concentration summed, and their Funds'
        rise weighted by their levels), firms a list of {type: (home, abroad)}, each at its ceiling unless strengths
        gives it. A cartel needs Market Power 0.5 (te_pa_cartel_share): below it the firm forms none."""
        parts, wealth, funds = [], 0.0, 0.0
        for i, owned in enumerate(firms):
            own = {t: h + a for t, (h, a) in owned.items()}
            levels = sum(home[t] for t in owned)
            power = min(sum(own.values()) / levels, 1.0) if levels else 0.0
            strength = strengths[i] if strengths else (power if power >= 0.5 else 0.0)
            if strength <= 0:
                continue
            got = self.firm(e, bonus, strength * 100, sum(min(own[t], home[t]) for t in owned), levels)[1]
            parts.append((strength, own))
            wealth += got["wealth"]
            funds += sum(own.values()) * (got["funds"] - 1)
        return self.cut_on(bonus, home, parts), wealth, funds

    def combined(self, firms):
        out = {}
        for owned in firms:
            for t, (h, a) in owned.items():
                h0, a0 = out.get(t, (0, 0))
                out[t] = (h0 + h, a0 + a)
        return out

    def splits(self):
        """Splits of a sector of two building types (A and B, 100 levels each at home) into two and three firms with
        both types, at home only."""
        home = {"A": 100, "B": 100}
        for a in range(10, 100, 10):
            for b in range(0, 100 - a + 1, 10):
                yield "two", home, [{"A": (a, 0), "B": (a, 0)}, {"A": (b, 0), "B": (b, 0)}]
                for c in range(0, 100 - a - b + 1, 20):
                    yield "three", home, [{"A": (a, 0), "B": (a, 0)}, {"A": (b, 0), "B": (b, 0)},
                                          {"A": (c, 0), "B": (c, 0)}]

    def test_split_firms_with_the_same_types_never_pass_the_combined_firm(self):
        e = self.Engine()
        equal = []
        for bonus in (0.1, 0.3, 0.6):
            for kind, home, firms in self.splits():
                with self.subTest(bonus=bonus, kind=kind, firms=firms):
                    cuts, wealth, funds = self.market(e, bonus, firms, home)
                    whole, whole_wealth, whole_funds = self.market(e, bonus, [self.combined(firms)], home)
                    for t in home:
                        self.assertLessEqual(cuts[t], whole[t] + 1e-9)
                        self.assertLessEqual(cuts[t], bonus + 1e-9)
                    self.assertLessEqual(wealth, whole_wealth + 1e-6)
                    self.assertLessEqual(funds, whole_funds + 1e-6)
                    owners = sum(1 for f in firms if sum(h for h, _a in f.values()) > 0)
                    if whole_funds <= 0:
                        # equal at nothing: the combined firm's Market Power is under the line, so no cartel forms
                        self.assertEqual(funds, 0.0)
                    elif owners > 1 and funds >= whole_funds - 1e-9:
                        equal.append((bonus, kind, firms))
        # Equality only where one firm owns all of it (the others nothing) or nothing forms: two firms that each own
        # some always cut and earn strictly less, since each one's strength, its Market Power, falls with its share.
        self.assertEqual(equal, [])

    def test_the_two_former_failures_now_hold(self):
        """The two cases that passed the combined firm under one share a firm (#2288's report) now hold: levels
        abroad, which the worldwide asset count lets each firm read up to the whole country's, are held to the country's
        type by type and summed under its levels; and types that only partly overlap no longer let a firm cut a type
        by its share of another."""
        e = self.Engine()
        home = {"A": 100, "B": 100}
        # each owns half of the country's levels at home and as much again abroad: each reads the whole country
        abroad = [{"A": (50, 60), "B": (50, 60)}, {"A": (50, 60), "B": (50, 60)}]
        cuts, _w, _f = self.market(e, 0.3, abroad, home)
        whole, _w, _f = self.market(e, 0.3, [self.combined(abroad)], home)
        self.assertAlmostEqual(cuts["A"], 0.3, places=6)  # was 0.6
        self.assertAlmostEqual(whole["A"], 0.3, places=6)
        # one firm owns all of A and has A alone; the other owns all of B and has A and B: A is cut by the first alone
        partial = [{"A": (100, 0)}, {"A": (0, 0), "B": (100, 0)}]
        cuts, _w, _f = self.market(e, 0.3, partial, home)
        whole, _w, _f = self.market(e, 0.3, [self.combined(partial)], home)
        self.assertAlmostEqual(cuts["A"], 0.3, places=6)  # was 0.3 + 0.3 x 0.5 x 0.5
        self.assertAlmostEqual(cuts["B"], 0.3 * 0.5, places=6)
        self.assertAlmostEqual(whole["A"], 0.3, places=6)
        self.assertAlmostEqual(whole["B"], 0.3, places=6)

    def test_a_types_cut_passes_the_combined_firm_only_by_levels_abroad(self):
        """On a grid of two firms with whole and partial lists, levels at home and abroad and strengths: a type's cut
        is never more than the bonus; never more than the combined firm's at the parts' highest strength where the
        firms' levels of the type, each held to the country's, sum to no more than the country's (always so at home,
        where each level has one owner); and past that, which only levels abroad allow, by at most the bonus times
        one less the highest strength. That is the read of a firm before its first turn with the split at home
        (#2289: te_pa_hf_<type> unset, the worldwide count); with it, no cut passes
        (test_with_the_count_at_home_no_cut_passes_the_combined_firm)."""
        bonus, home = 0.3, {"A": 100, "B": 100}
        lists = (("A", "B"), ("A",), ("B",))
        worst = 0.0
        for l1 in lists:
            for l2 in lists:
                for h1 in range(0, 101, 20):
                    for h2 in range(0, 101 - h1, 20):
                        for a1 in (0, 40, 120):
                            for a2 in (0, 40, 120):
                                f1 = {t: h1 + a1 for t in l1}
                                f2 = {t: h2 + a2 for t in l2}
                                for s1 in (0.5, 0.75, 1.0):
                                    for s2 in (0.5, 0.75, 1.0):
                                        cuts = self.cut_on(bonus, home, [(s1, f1), (s2, f2)])
                                        both = {t: f1.get(t, 0) + f2.get(t, 0) for t in set(f1) | set(f2)}
                                        top = max(s1, s2)
                                        whole = self.cut_on(bonus, home, [(top, both)])
                                        for t in home:
                                            self.assertLessEqual(cuts[t], bonus + 1e-9)
                                            held = sum(min(f[t], home[t]) for f in (f1, f2) if t in f)
                                            if held <= home[t] or (a1 == 0 and a2 == 0):
                                                self.assertLessEqual(cuts[t], whole[t] + 1e-9)
                                            excess = cuts[t] - whole[t]
                                            self.assertLessEqual(excess, bonus * (1 - top) + 1e-9)
                                            worst = max(worst, excess)
        # the worst on the grid: two firms at strength 50 with no levels at home and 120 abroad each, both read the
        # whole country; the combined firm at 50 cuts half the bonus, the two together the whole of it
        self.assertAlmostEqual(worst, bonus * 0.5, places=6)

    def test_the_north_german_federation_1927(self):
        """The owner's Byzantium 1927 save (#2288's measurement): Schichau (cartel 90.444; motor industry 20 levels at
        home and 8 abroad, shipyards 40 and 11, its Elbing yard 1) and Renault (cartel 100; automotive industry 88 and
        79, motor industry 0 and 4, its Billancourt plant none) on the North German Federation's 21 levels of motor
        industry, 41 of shipyards, 1 Elbing yard and 88 of automotive industry. Under one share a firm the cut on motor
        industry was 0.904 + 1.0 = 1.90 times the bonus; a building type's is the bonus."""
        e = self.Engine()
        home = {"motor": 21, "shipyard": 41, "elbing": 1, "auto": 88, "billancourt": 0}
        schichau = {"motor": 28, "shipyard": 51, "elbing": 1}
        renault = {"auto": 167, "motor": 4, "billancourt": 0}
        cuts = self.cut_on(1.0, home, [(0.90444, schichau), (0.9999999, renault)])
        self.assertAlmostEqual(cuts["motor"], 1.0, places=6)  # min(0.90444 x 21 + 1 x 4, 21) / 21
        self.assertAlmostEqual(cuts["shipyard"], 0.90444, places=5)
        self.assertAlmostEqual(cuts["auto"], 0.9999999, places=6)
        self.assertEqual(cuts["billancourt"], 0.0)
        whole = self.cut_on(1.0, home, [(0.9999999, {t: schichau.get(t, 0) + renault.get(t, 0) for t in home})])
        self.assertAlmostEqual(cuts["motor"], whole["motor"], places=6)
        # each firm's own figures: Schichau holds 21 + 41 + 1 of its types' 63 levels, Renault 88 + 4 of its 109
        s = self.firm(e, 1.0, 90.444, 21 + 41 + 1, 63)[1]
        r = self.firm(e, 1.0, 99.99999, 88 + 4, 109)[1]
        self.assertAlmostEqual(s["share"], 1.0, places=6)
        self.assertAlmostEqual(r["share"], 92 / 109, places=6)
        self.assertAlmostEqual(s["cut"], 0.90444, places=5)
        # old: each firm's one share on each of its types, motor industry cut by both
        self.assertAlmostEqual(0.90444 * 1.0 + 0.9999999 * 1.0, 1.904, places=3)

    def test_a_firms_part_is_its_cut_on_each_type_averaged_by_levels(self):
        """The firm's one figure (te_pa_cartel_cut_value, the page, the card, the chip and its rents' ratio) is its own
        cut on each of its types, as the country's apply would make it with this firm alone, averaged over its types
        by the country's levels of them."""
        e = self.Engine()
        home = {"A": 30, "B": 70, "C": 0}
        for owned in ({"A": 30, "B": 0, "C": 5}, {"A": 10, "B": 90, "C": 0}, {"A": 45, "B": 35, "C": 0}):
            for strength in (0.5, 0.8, 1.0):
                with self.subTest(owned=owned, strength=strength):
                    alone = self.cut_on(0.3, home, [(strength, owned)])
                    levels = sum(home.values())
                    held = sum(min(owned[t], home[t]) for t in home)
                    got = self.firm(e, 0.3, strength * 100, held, levels)[1]
                    self.assertAlmostEqual(got["cut"], sum(alone[t] * home[t] for t in home) / levels, places=6)

    def test_the_rows_cartel_control_times_the_bonus_is_its_part(self):
        """The review of #2285 (the owner, 2026-12-02, on the Throughput hover: "I think people understand it better
        when we define intermediate concepts, usually"): the hover gives the bonus, the firm's Cartel Control of its
        types and its part, so the row's Cartel Control (te_pa_row_cartel_control) times the bonus the quarter read is
        its part exactly; where that bonus was 0, its share at its strength (0 while eased). And the card's Funds
        Accrue rise (te_pa_row_cartel_funds) is 0 while eased, as te_pa_cartel_funds_factor accrues it."""
        for bonus, share, strength in ((0.3, 0.8, 75.0), (0.196, 1.0, 100.0), (0.181, 0.292, 5.0), (0.45, 0.5, 50.0)):
            with self.subTest(bonus=bonus, share=share, strength=strength):
                e = self.Engine(te_history_month_index=10)
                firm, got = self.firm(e, bonus, strength, share * 1000, 1000)
                row = self.Scope("container", te_pa_r_cartel_cut=got["cut"], te_pa_r_co_bonus=got["given"],
                                 te_pa_r_cartel_sector=got["share"], te_pa_r_cartel=strength,
                                 te_pa_r_cartel_ratio=got["ratio"])
                control = e.ev("te_pa_row_cartel_control", row)
                self.assertAlmostEqual(control, share * strength / 100, places=6)
                self.assertAlmostEqual(control * got["given"], e.ev("te_pa_row_cartel_cut", row), places=6)
                self.assertAlmostEqual(e.ev("te_pa_row_cartel_funds", row), got["funds"] - 1, places=6)
                eased = self.Scope("container", te_pa_r_cartel_cut=got["cut"], te_pa_r_co_bonus=got["given"],
                                   te_pa_r_cartel_sector=got["share"], te_pa_r_cartel=strength,
                                   te_pa_r_cartel_ratio=got["ratio"], te_pa_r_fv_ease_until=20)
                self.assertEqual(e.ev("te_pa_row_cartel_funds", eased), 0.0)
        e = self.Engine(te_history_month_index=10)
        nothing = self.Scope("container", te_pa_r_cartel_cut=0.0, te_pa_r_co_bonus=0.0, te_pa_r_cartel_sector=0.6,
                             te_pa_r_cartel=50.0)
        self.assertAlmostEqual(e.ev("te_pa_row_cartel_control", nothing), 0.3, places=6)
        nothing.vars["te_pa_r_fv_ease_until"] = 20
        self.assertEqual(e.ev("te_pa_row_cartel_control", nothing), 0.0)
        self.assertEqual(e.ev("te_pa_row_cartel_control", self.Scope("container")), 0.0)
        # the texts: the concept is defined, the hovers name it and none states the old product in words
        misc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        concepts = (ROOT / "localization/english/te_concepts_l_english.yml").read_text(encoding="utf-8-sig")
        self.assertIn(' concept_te_pa_cartel_control:0 "Cartel Control"', misc)
        self.assertIn("concept_te_pa_cartel_control_desc:0 ", concepts)
        self.assertIn("concept_te_pa_cartel_control = {}", (ROOT / "common/game_concepts/extra_concepts.txt")
                      .read_text(encoding="utf-8-sig"))
        for key in ("te_pa_aw_cartel_cut_tt", "te_pa_cut_desc", "te_pa_how_holdings"):
            line = re.search(rf'(?m)^ {key}:0 "(.*)"$', misc).group(1)
            with self.subTest(text=key):
                self.assertIn("[concept_te_pa_cartel_control]", line)
                self.assertNotIn("each in proportion to its strength", line)
        cut_tt = re.search(r'(?m)^ te_pa_aw_cartel_cut_tt:0 "(.*)"$', misc).group(1)
        self.assertIn("te_pa_row_cartel_control", cut_tt)
        # the full-strength figure moved from the chip to the Throughput hover (the coordinator, 2026-12-02: the chip
        # under 500 rendered characters); the chip keeps the strength, the status, the part, the rise and the rents
        self.assertIn("te_pa_row_cartel_sector", cut_tt)
        chip = re.search(r'(?m)^ te_pa_chip_cartel_tt:0 "(.*)"$', misc).group(1)
        self.assertNotIn("te_pa_cartel_bonus_line", chip)
        self.assertNotIn("te_pa_cartel_bonus_", misc)

    def home_count(self, own, inv_home, inv_world):
        """Issue #2289: te_pa_gen_held_levels' and te_pa_gen_cut_add's count of a type at home, the worldwide asset
        count times te_pa_hf_<type> (te_pa_hold_type: the country's investors' levels of the type at home over their
        levels anywhere, 0 to 1); the worldwide count where the turn kept none (the investors read no levels)."""
        return own * min(max(inv_home / inv_world, 0.0), 1.0) if inv_world > 0 else own

    def test_the_count_at_home_is_the_asset_count_split_as_the_investors_levels(self):
        """Issue #2289's evidence, the 1900 soak save: Bolckow Vaughan's 1,097 levels, 380 at home and 715 abroad
        (the two sum to 1,095: the save's own difference). With its country's investors' levels split the same way
        the count at home is 1,097 x 380 / 1,095 = 381, not the country's levels the cap alone read."""
        self.assertAlmostEqual(self.home_count(1097, 380, 1095), 380.7, places=1)
        # other investors of the country (no firm's) move the split only as far as their own differs
        self.assertAlmostEqual(self.home_count(100, 60 + 30, 100 + 30), 100 * 90 / 130)
        # nothing abroad: all of it; nothing read: the worldwide count, as before the split
        self.assertEqual(self.home_count(50, 80, 80), 50)
        self.assertEqual(self.home_count(50, 0, 0), 50)
        self.assertEqual(self.home_count(50, 0, 40), 0)
        step = (ROOT / "common/scripted_effects/te_pa_core_effects.txt").read_text(encoding="utf-8-sig")
        step = step.split("\nte_pa_hold_type = {")[1].split("\n}\n")[0]
        self.assertIn("limit = { var:te_pa_hw > 0 }\n\t\tset_variable = { name = $HOME$ value = { value = var:te_pa_hc "
                      "divide = var:te_pa_hw min = 0 max = 1 } }\n\t}\n\telse = {\n\t\tte_pa_drop = { VAR = $HOME$ }", step)

    def test_with_the_count_at_home_no_cut_passes_the_combined_firm(self):
        """Issue #2289 closed for the cut: with each firm's levels of a type counted at home (the split exact, every
        level of the country's investors a firm's), the firms' counts of a type sum to no more than the country's, so
        on the grid of test_a_types_cut_passes_the_combined_firm_only_by_levels_abroad no type's cut passes the
        combined firm's at the highest strength, whatever the firms own abroad."""
        bonus, home = 0.3, {"A": 100, "B": 100}
        lists = (("A", "B"), ("A",), ("B",))
        for l1 in lists:
            for l2 in lists:
                for h1 in range(0, 101, 20):
                    for h2 in range(0, 101 - h1, 20):
                        for a1 in (0, 40, 120):
                            for a2 in (0, 40, 120):
                                if h1 + a1 == 0 or h2 + a2 == 0:
                                    continue
                                f1 = {t: self.home_count(h1 + a1, h1, h1 + a1) for t in l1}
                                f2 = {t: self.home_count(h2 + a2, h2, h2 + a2) for t in l2}
                                for s1 in (0.5, 0.75, 1.0):
                                    for s2 in (0.5, 0.75, 1.0):
                                        cuts = self.cut_on(bonus, home, [(s1, f1), (s2, f2)])
                                        both = {t: f1.get(t, 0) + f2.get(t, 0) for t in set(f1) | set(f2)}
                                        whole = self.cut_on(bonus, home, [(max(s1, s2), both)])
                                        for t in home:
                                            self.assertLessEqual(cuts[t], whole[t] + 1e-9)

    def test_where_the_rents_pass_the_combined_firm(self):
        """Accepted, the coordinator's call on #2285 (2026-12-02): the rents follow each firm's one share, its levels of
        its types over the country's levels of those types, so two cartels earn more than a combined firm would where
        their types differ (each share has its own denominator; the combined firm's covers both: two cartels are two
        cartels) or, before their first turn with the split at home (#2289), their levels abroad sum past the
        country's (each reads the whole country). With the same types at home they never do
        (test_split_firms_with_the_same_types_never_pass_the_combined_firm)."""
        e = self.Engine()
        home = {"A": 100, "B": 100}
        # two firms of different types, each owning all of its own at home: twice the combined firm's rents
        apart = [{"A": (100, 0)}, {"B": (100, 0)}]
        _c, wealth, _f = self.market(e, 0.3, apart, home)
        _c, whole, _f = self.market(e, 0.3, [self.combined(apart)], home)
        self.assertAlmostEqual(wealth, 2 * whole, places=6)
        # two firms of one type list, no levels at home, 120 abroad each
        abroad = [{"A": (0, 120), "B": (0, 120)}, {"A": (0, 120), "B": (0, 120)}]
        _c, wealth, _f = self.market(e, 0.3, abroad, home)
        _c, whole, _f = self.market(e, 0.3, [self.combined(abroad)], home)
        self.assertAlmostEqual(wealth, 2 * whole, places=6)

    # The floor (issue #2280) ------------------------------------------------
    def test_a_cartel_that_cuts_nothing_never_forms(self):
        e = self.Engine()
        # owning half of its sector: a bonus of 5% is a full cut of 2.5%, 6% the 3% a cartel needs, none is none
        for bonus, own, hq, forms in ((0.0, 50, True, False), (0.05, 50, True, False), (0.0601, 50, True, True),
                                      (0.2, 10, True, False), (0.2, 100, True, True), (0.2, 100, False, False)):
            with self.subTest(bonus=bonus, own=own, hq=hq):
                firm, _ = self.firm(e, bonus, 0, own, 100, hq=hq)
                firm.vars.pop("te_pa_cartel")
                firm.vars["te_pa_goal"] = 5
                firm.values.update({"te_pa_cartel_banned": 0, "te_pa_v_power": 0.9,
                                    "te_pa_cartel_form_line_value": 0.5, "te_pa_wait_over": 1})
                body = [t for t in e.TRIGGERS["te_pa_can_form_cartel"] if t[0] != "te_pa_wait_over"]
                self.assertEqual(e.trig(body, firm), forms)

    def test_a_thin_cartel_ends_after_a_year_and_never_flaps(self):
        e = self.Engine()
        floor, form = (e.ev(f"te_pa_cartel_{k}_ratio", self.Scope("company")) for k in ("end", "form"))
        self.assertGreater(form, floor)
        self.assertEqual(e.ev("te_pa_cartel_thin_quarters", self.Scope("company")), 4)
        # a quarter without its headquarters found says nothing
        for bonus, hq, thin in ((0.03, True, True), (0.05, True, False), (0.03, False, False)):
            with self.subTest(bonus=bonus, hq=hq):
                firm, _ = self.firm(e, bonus, 50, 50, 100, hq=hq)
                self.assertEqual(e.trig(e.TRIGGERS["te_pa_cartel_thin_now"], firm), thin)
        quarter = (ROOT / TRUST_EFFECTS).read_text(encoding="utf-8-sig").split(
            "\nte_pa_cartel_quarter = {")[1].split("\n}")[0]
        flat = " ".join(quarter.split())
        # a charter keeps it; the count is read before anything is applied, and starts again above the floor
        self.assertIn("NOT = { has_variable = te_pa_charter } OR = { te_pa_v_power < te_pa_cartel_end_value AND = { "
                      "has_variable = te_pa_cartel_thin var:te_pa_cartel_thin >= te_pa_cartel_thin_quarters } }", flat)
        self.assertLess(flat.index("te_pa_cartel_ratio value"), flat.index("te_pa_cartel_thin_now = yes"))
        self.assertIn("else_if = { limit = { te_pa_v_cartel_sector > 0 } te_pa_drop = { VAR = te_pa_cartel_thin } }", flat)

    def test_the_refresh_writes_the_cut_before_it_applies_it(self):
        text = (ROOT / TRUST_EFFECTS).read_text(encoding="utf-8-sig")
        quarter = text.split("\nte_pa_cartel_quarter = {")[1].split("\n}")[0]
        # one read of the share and of the bonus, the firm's part of the cut on each type added while its
        # headquarters is located, then the ratio, the rents and its own figure from them
        self.assertEqual(quarter.count("te_pa_co_bonus_value"), 1)
        self.assertEqual(quarter.count("te_pa_cartel_sector_value"), 1)
        self.assertNotIn("te_pa_cartel_cut_pts", quarter)
        order = ["te_pa_hq_locate = yes",
                 "name = te_pa_cartel_sector value = te_pa_cartel_sector_value",
                 "te_pa_debug_cartel_sector = yes",
                 "limit = { exists = scope:te_pa_hq }",
                 "name = te_pa_cut_s value = te_pa_cartel_mult_value",
                 "te_pa_gen_cut_add = yes",
                 "clear_saved_scope = te_pa_hq",
                 "name = te_pa_co_bonus value = scope:te_pa_co_bonus_now",
                 "name = te_pa_cartel_ratio value = te_pa_cartel_ratio_value",
                 "name = te_pa_cartel_mult value = te_pa_cartel_rents_mult_value",
                 "name = te_pa_cartel_cut value = te_pa_cartel_cut_value",
                 "te_pa_gen_cartel_apply = yes"]
        at = [quarter.index(x) for x in order]
        self.assertEqual(at, sorted(at))
        effects = (ROOT / gen.EFFECTS_OUT).read_text(encoding="utf-8-sig")
        apply = effects.split("\nte_pa_gen_cartel_apply = {")[1].split("\n}")[0]
        self.assertNotIn("_throughput", apply)
        for s in plan().sectors[:20]:
            with self.subTest(company=s.company):
                self.assertIn(f"add_modifier = {{ name = {gen.CARTEL_RENTS_PREFIX}{s.company} multiplier = "
                              f"var:te_pa_cm_{s.company} }}", apply)
        # the add: each type's sum started at 0 where unset, then strength x levels held to the country's
        add = effects.split("\nte_pa_gen_cut_add = {")[1].split("\n}")[0]
        for s in plan().sectors[:20]:
            for b in s.buildings:
                with self.subTest(company=s.company, building=b):
                    var = gen.CUT_SUM_PREFIX + b
                    self.assertIn(f"if = {{ limit = {{ NOT = {{ has_variable = {var} }} }} set_variable = "
                                  f"{{ name = {var} value = 0 }} }}", add)
                    self.assertIn(f'change_variable = {{ name = {var} add = {{ value = 0 add = '
                                  f'"country_has_building_type_levels(bt:{b})" max = {{ value = 0 scope:te_pa_hq = '
                                  f'{{ add = "num_building_assets_of_type({b})" }} if = {{ limit = {{ '
                                  f'scope:te_pa_cut_firm = {{ has_variable = te_pa_hf_{b} }} }} multiply = '
                                  f'scope:te_pa_cut_firm.var:te_pa_hf_{b} }} }} multiply = scope:te_pa_cut_s }} }}',
                                  add)
        self.assertIn("save_scope_as = te_pa_cut_firm", add.split("is_company_type")[0])
        # the apply: one remove and one add a type, the multiplier its own variable, the cut at most the bonus
        cut = effects.split("\nte_pa_gen_cut_apply = {")[1].split("\n}")[0]
        types = plan().cut_types()
        for b in types:
            mod = gen.CUT_PREFIX + b
            self.assertEqual(cut.count(f"remove_modifier = {mod}\n"), 1, b)
            self.assertEqual(cut.count(f"add_modifier = {{ name = {mod} multiplier = var:{gen.CUT_PTS_PREFIX}{b} }}"),
                             1, b)
        self.assertEqual(cut.count("value = { value = var:te_pa_cs_"), len(types))
        self.assertEqual(cut.count(" max = var:te_pa_cut_lv divide = var:te_pa_cut_lv multiply = scope:te_pa_cut_bonus "
                                   "divide = te_pa_gen_cartel_cut_unit } }"), len(types))
        # every type sits in one bucket the add marks
        buckets = {(i // gen.CUT_BUCKET) + 1 for i in range(len(types))}
        self.assertEqual(cut.count("\tif = {\n\t\tlimit = { has_variable = te_pa_cb_"), len(buckets))

    # cartel_co_bonus judges only where the answer is known in advance (review, 2026-12-02): every line that carries
    # the bonus is in the range it reads, ruled out by its limit, or one that can only push the read over the range.
    IN_RANGE = {"base_values", "prestige_ranking", "top_prestige_ranking", "law_guilds_chartered_monopolies",
                "law_trust_busting", "law_regulated_utilities"}
    RULED_OUT = {"mass_media", "biological_immortality", "experienced_entrepreneur", "expert_entrepreneur",
                 "law_unregulated_internet", "law_corporate_genetic_licensing", "law_neocameralism",
                 "amendment_national_champion_exemption", "modifier_russia_armaments_showcase",
                 "modifier_wealth_of_the_east", "modifier_peninsula_control_company_bonus",
                 "ste_designer_baby_corporate", "finreg_banking_stability", "antitrust_market_competition_boost"}
    OVER_ONLY = {"ig_trait_work_ethic", "company_infosys", "pm_infosys_mysore_campus"}

    @staticmethod
    def carriers() -> dict:
        """Every top-level entity, vanilla's and the mod's, whose block carries the bonus line: {name: [values]}."""
        line = "country_company_throughput_bonus_add"
        out = {}

        def walk_json(top, o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == line:
                        out.setdefault(top, []).append(float(v[1] if isinstance(v, list) else v))
                    else:
                        walk_json(top, v)
            elif isinstance(o, list):
                for x in o:
                    walk_json(top, x)

        for f in ("modifiers", "principles", "character_traits", "interest_group_traits", "laws", "technologies",
                  "company_types", "pms", "amendments"):
            path = ROOT / f"vanilla_parsed/common/{f}.json"
            if path.exists():
                for top, body in json.loads(path.read_text(encoding="utf-8")).items():
                    walk_json(top, body)
        for path in (ROOT / "common").rglob("*.txt"):
            if "modifier_type_definitions" in path.parts or "script_values" in path.parts \
                    or "scripted_effects" in path.parts:
                continue
            top = None
            for raw in path.read_text(encoding="utf-8-sig").splitlines():
                m = re.match(r"([A-Za-z_][\w.:-]*)\s*=\s*\{", raw)
                if m:
                    top = m.group(1).split(":")[-1]
                m = re.match(rf"\s+{line}\s*=\s*(-?[\d.]+)", raw.split("#")[0])
                if m and top:
                    out.setdefault(top, []).append(float(m.group(1)))
        return out

    def test_the_self_check_reads_where_the_answer_is_known(self):
        found = self.carriers()
        principles = {n for n in found if n.startswith(("principle_internal_trade_", "principle_companies_",
                                                              "principle_regime_corpocratic_"))}
        known = self.IN_RANGE | self.RULED_OUT | self.OVER_ONLY | principles
        self.assertEqual(set(found) - known, set(), "a new line carries the company bonus: rule it out in "
                         "te_pa_debug_co_bonus's limit, or list it here if it can only push the read over the range")
        for name in self.OVER_ONLY | self.RULED_OUT | principles:
            if name in found:
                self.assertTrue(all(v > 0 for v in found[name]), name)
        debug = (ROOT / "common/scripted_effects/te_pa_debug_effects.txt").read_text(encoding="utf-8-sig")
        check = debug[debug.index("\nte_pa_debug_co_bonus = {"):]
        check = check[:check.index("\n}\n")]
        limit = check[:check.index("set_global_variable")]
        for name in self.RULED_OUT:
            self.assertIn(name, limit)
        for group in ("principle_group_internal_trade", "principle_group_companies", "principle_group_regime_corpocratic"):
            self.assertIn(f"has_principle_group = principle_group:{group}", limit)
        self.assertIn("global_country_ranking > te_pa_sc_cob_top", limit)
        self.assertIn("global_var:te_pa_sc_cob_read >= global_var:te_pa_sc_cob_low", check)
        self.assertIn("global_var:te_pa_sc_cob_read < global_var:te_pa_sc_cob_high", check)
        for word in ("read=", "low=", "high="):
            self.assertIn(f"BROKEN cartel_co_bonus {word}" if word == "read=" else word, check)
        # the figures, held to vanilla's files, its define and the mod's laws
        values = parse("common/script_values/te_pa_debug_values.txt")
        self.assertAlmostEqual(found["base_values"][0], float(values["te_pa_sc_cob_base"][1]))
        self.assertAlmostEqual(found["prestige_ranking"][0], float(values["te_pa_sc_cob_rank_most"][1]))
        defines = json.loads((ROOT / "vanilla_parsed/defines.json").read_text(encoding="utf-8"))
        self.assertEqual(int(float(defines["NDiplomacy"]["TOP_PRESTIGE_RANK_BONUS_THRESHOLD"])),
                         int(values["te_pa_sc_cob_top"][1]))
        step = float(values["te_pa_sc_cob_law_step"][1])
        for law, sign in (("law_guilds_chartered_monopolies", -1), ("law_trust_busting", 1),
                          ("law_regulated_utilities", 1)):
            self.assertEqual(found[law], [sign * step], law)
        # pa7 follow-up (the owner, 2026-12-02: "We can probably remove or reduce the debuff for Freedom of Contract.
        # We can leave it for Guilds, though."): the cartel now stands for its rents, so the law carries no line, and
        # the self-check's law term gives it none.
        self.assertNotIn("law_freedom_of_contract", found)
        text = (ROOT / "common/script_values/te_pa_debug_values.txt").read_text(encoding="utf-8-sig")
        term = text[text.index("\nte_pa_sc_cob_law_value = {"):]
        self.assertNotIn("law_freedom_of_contract", term[:term.index("\n}\n")])
        # judged from the monthly pulse, every country, until one qualifies; no longer at a cartel's refresh
        monthly = debug[debug.index("\nte_pa_debug_monthly = {"):]
        self.assertIn("te_pa_debug_co_bonus = yes", monthly[:monthly.index("\n}\n")])
        self.assertNotIn("te_pa_debug_co_bonus", (ROOT / TRUST_EFFECTS).read_text(encoding="utf-8-sig"))

    def test_the_self_check_has_its_row(self):
        playtest = (ROOT / "docs/testing/private-actors-playtest.md").read_text(encoding="utf-8")
        self.assertIn("| `cartel_co_bonus`", playtest)
        debug = (ROOT / "common/scripted_effects/te_pa_debug_effects.txt").read_text(encoding="utf-8-sig")
        self.assertIn("TE_SELF_CHECK OK cartel_co_bonus", debug)
        self.assertIn("TE_SELF_CHECK BROKEN cartel_co_bonus", debug)


class ProofTest(unittest.TestCase):
    """pa7, the owner's words of 2026-12-02: a cartel is always known; what can be hidden is the proof. Proof
    (te_pa_cartel_proven) is what a suit, a levy, pressing a case and the Bring Suits order need; the rest read the
    cartel itself."""

    FOLDERS = ("common/scripted_effects", "common/scripted_triggers", "common/script_values",
               "common/scripted_guis", "common/on_actions", "common/customizable_localization")

    @classmethod
    def setUpClass(cls):
        # each top-level definition's leaves, "key value" (a comment never reaches them)
        cls.flat = {}
        for folder in cls.FOLDERS:
            for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
                if "proven" not in path.read_text(encoding="utf-8-sig", errors="replace") and \
                        "te_pa_holds_cartel" not in path.read_text(encoding="utf-8-sig", errors="replace"):
                    continue
                for top, (_op, body) in parse(path.relative_to(ROOT)).items():
                    cls.flat[top] = " ".join(f"{k} {v}" for k, v in walk(body) if not isinstance(v, (dict, list)))

    def tops_with(self, pattern: str) -> set:
        rx = re.compile(pattern)
        return {top for top, flat in self.flat.items() if rx.search(flat)}

    def test_the_old_mark_is_gone(self):
        for folder in (*self.FOLDERS, "events", "gui", "localization/english"):
            for path in sorted((ROOT / folder).glob("*")):
                if path.is_file():
                    text = path.read_text(encoding="utf-8-sig", errors="replace")
                    for gone in ("te_pa_cartel_known", "te_pa_holds_known_cartel", "te_pa_cartel_shown",
                                 "te_pa_cartel_secret"):
                        self.assertNotIn(gone, text, f"{path.name}: {gone}")

    def test_who_finds_proof(self):
        self.assertEqual(self.tops_with(r"name te_pa_cartel_proven value 1"),
                         {"te_pa_do_form_cartel", "te_pa_cartel_quarter", "te_pa_turn", "te_pa_charter_grant",
                          # the privileges spec (§ 4.5): naming a champion under Dirigiste Policy proves its cartel
                          "te_pa_pv_champ_set"})
        self.assertEqual(self.tops_with(r"name te_pa_cartel_proven value 0"), {"te_pa_do_form_cartel"})
        # the exposure roll is the way in for an unproven one: an inquiry raises its chance (te_pa_inquiry_term) and a
        # buyer's money pushes it (te_pa_expose_push)
        trust = te_pa("common/scripted_effects")
        # te_pa_expose_rolls's and te_pa_expose_cartel's bodies, written into te_pa_turn
        rolls = " ".join(f"{k} {v}" for k, v in walk(trust["te_pa_turn"][1]) if isinstance(v, str))
        self.assertIn("var:te_pa_cartel_proven ?", (ROOT / CORE_EFFECTS).read_text(encoding="utf-8-sig").split(
            "\nte_pa_turn = {")[1].split("\n}\n")[0])
        self.assertIn("chance te_pa_expose_cartel_value", rolls)
        self.assertIn("name te_pa_cartel_proven value 1", rolls)

    def test_unproven_is_not_proven(self):
        """A cartel with no mark (a save from before pa7) is unproven, not stranded: every reader of "unproven" takes
        "not 1", since `var:X ?= 0` is false on an unset X and would keep such a cartel from its quarter's proof, the
        exposure roll, a buyer's press and a charter's proof alike (the review of #2264)."""
        for folder in self.FOLDERS:
            for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
                text = path.read_text(encoding="utf-8-sig", errors="replace")
                self.assertNotIn("var:te_pa_cartel_proven ?= 0", text, path.name)
        # te_pa_expose_rolls's body is written into te_pa_turn
        for rel, top in ((TRUST_EFFECTS, "te_pa_cartel_quarter"), (CORE_EFFECTS, "te_pa_turn"),
                         (TRUST_EFFECTS, "te_pa_charter_grant")):
            effects = (ROOT / rel).read_text(encoding="utf-8-sig")
            with self.subTest(top=top):
                body = effects.split(f"\n{top} = {{")[1].split("\n}")[0]
                self.assertIn("NOT = { var:te_pa_cartel_proven ?= 1 }", body)

    def test_what_needs_proof(self):
        self.assertEqual(self.tops_with(r"te_pa_holds_proven_cartel yes|te_pa_holds_proven_cartel no"),
                         {"te_pa_case_verdict", "te_pa_quarter", "te_pa_sa_suable", "te_pa_case_pressable",
                          "te_pa_sa_can_levy", "te_pa_sa_can_sue_row", "te_pa_sa_can_levy_row"})
        triggers = te_pa("common/scripted_triggers")
        sues = [k for k, _ in walk(triggers["te_pa_ord_sues"][1])]
        self.assertIn("te_pa_sa_suable", sues)

    def test_what_reads_the_cartel_itself(self):
        found = self.tops_with(r"te_pa_holds_cartels? yes")
        proof = self.tops_with(r"te_pa_holds_proven_cartel")
        for name in ("te_pa_sa_can_charter", "te_pa_sa_can_charter_row", "te_pa_ai_posture", "te_pa_watch_write",
                     "te_pa_ord_audits", "te_pa_fv_ease_open", "te_pa_fv_cartel_at_stake", "te_pa_fv_can_ease_row",
                     "te_pa_pt_ask_antitrust", "te_pa_relief_term_cartel_open", "te_pa_charter_grantable"):
            with self.subTest(reader=name):
                self.assertIn(name, found)
                self.assertNotIn(name, proof)


if __name__ == "__main__":
    unittest.main()
