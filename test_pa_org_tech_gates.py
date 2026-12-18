"""Private Actors organizations: technology gates for the bombings and their counters (P5 of the play-test notes of
2026-12-03, docs/superpowers/plans/2026-12-03-playtest-notes.md; the owner: "Need to gate some actions with tech (e.g.
Terrorism and Antiterrorism)", and on the plan's table, P-e: "As the table"; private_actors.md § Organizations,
"Technology gates").

Pinned:

- the bombings (Attack, the Sabotage of a firm's works, of infrastructure, of a concession) are the verbs that read
  te_pa_orgv_explosives, Dynamite on the organization's own country; each is shut without it and open with it, and
  every other verb (the assassinations, the attack on civilians, Street Fight, Expropriate ...) is open either way;
- the turn: a Python model of te_pa_orgv_act's lists and te_pa_orgv_fallback over every set of open verbs, by kind at
  Armed: no bombing without Dynamite; with it the turn is the list's alone; without it an aim whose list held a
  bombing finds Street Fight or terms where either is open; the fallback's aims are the lists' that hold a bombing and
  lack the two;
- a Sweep: te_pa_osa_can_sweep is its moment's test and Identification Documents, both ways; the button's line and the
  five events' options show the technology on its own line, then the rest;
- Protect the State: no gate; its authority 50, or 25 with Terrorism and Antiterrorism, read by its tests, its hover
  and the hold; the hover's line either way;
- exposure: Mass Surveillance and Automated Surveillance add 5 each through country_org_exposure_add, both ways
  (test_pa_secrets_laws.py pins the carriers);
- an action under way: only the starts read a gate (the verbs' tests, the fallback, the Sweep's tests, the button, the
  AI, the events), never a running action's clock;
- the text: the Bombing concept, linked from the aims and kinds that list a bombing, each technology spliced by its key.

Run: .venv/bin/python -m pytest test_pa_org_tech_gates.py -q
"""

import itertools
import re
import unittest
from pathlib import Path

import test_pa_osa as osa
import test_pa_orgv as orgv
from test_pa_org import Eval, block, items, parse
from test_private_actors_window import CONCEPT_MAX_WORDS, OrgConceptTest, _all_loc

ROOT = Path(__file__).resolve().parent

ORGV_TRIGGERS = "common/scripted_triggers/te_pa_orgv_triggers.txt"
ORGV_B_TRIGGERS = "common/scripted_triggers/te_pa_orgv_b_triggers.txt"
ORGV_C_TRIGGERS = "common/scripted_triggers/te_pa_orgv_c_triggers.txt"
ORGV_B2_TRIGGERS = "common/scripted_triggers/te_pa_orgv_b2_triggers.txt"
PT_TRIGGERS = "common/scripted_triggers/te_pa_org_pt_triggers.txt"
OSA_TRIGGERS = "common/scripted_triggers/te_pa_osa_triggers.txt"
ORGV_EFFECTS = "common/scripted_effects/te_pa_orgv_effects.txt"
B2_EFFECTS = "common/scripted_effects/te_pa_orgv_b2_effects.txt"
B2_VALUES = "common/script_values/te_pa_orgv_b2_values.txt"
EVENTS = "events/te_pa_org_events.txt"
CONCEPTS = "common/game_concepts/extra_concepts.txt"

# The plan's table as built: each gate's technology.
EXPLOSIVES, SWEEP_TECH, PROTECT_TECH = "dynamite", "identification_documents", "terrorism_and_anti_terrorism"
BOMBINGS = {"attack", "sabotage", "sabotage_infra", "sabotage_cn"}
SURVEILLANCE = ("mass_surveillance", "automated_surveillance")


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def flat(rel: str, name: str) -> str:
    return re.sub(r"\s+", " ", block(rel, name))


def ser(key, op, v) -> str:
    if isinstance(v, (dict, list)):
        return f"{key} {op} {{ {' '.join(ser(k, o, x) for k, o, x in items(v))} }}"
    return f"{key} {op} {v}"


def triggers() -> dict:
    out = {}
    for rel in (ORGV_TRIGGERS, ORGV_B_TRIGGERS, ORGV_C_TRIGGERS, ORGV_B2_TRIGGERS, PT_TRIGGERS, OSA_TRIGGERS):
        out.update(parse(rel))
    return out


# The gates' own triggers, followed by the evaluator below; every other condition is taken as holding, so the gate
# alone is under test.
GATES = ("te_pa_orgv_explosives", "te_pa_osa_sweep_tech", "te_pa_osa_protect_tech")


class Gate:
    """A trigger at a reading: the country's technologies, and the lines named in `off` failing. Every other line is
    read as the trigger would have it pass: holding, or under a NOT not holding."""

    def __init__(self, techs=(), off=()):
        self.techs, self.off = set(techs), set(off)

    def holds(self, body, other=True) -> bool:
        for key, op, v in items(body):
            if ser(key, op, v) in self.off:
                ok = False
            elif key == "has_technology_researched":
                ok = v in self.techs
            elif key in ("owner", "AND"):
                ok = self.holds(v, other)
            elif key == "NOT":
                ok = not self.holds(v, not other)
            elif key == "OR":
                ok = any(self.holds({k: (o, x)}, other) for k, o, x in items(v))
            elif key in GATES:
                ok = self.holds(triggers()[key][1]) == (v == "yes")
            else:
                ok = other
            if not ok:
                return False
        return True


def can(verb: str) -> str:
    return f"te_pa_orgv_can_{verb}"


def verbs_with_a_test() -> set:
    return {name[len("te_pa_orgv_can_"):] for name in triggers() if name.startswith("te_pa_orgv_can_")}


def gated_verbs() -> set:
    trig = triggers()
    return {v for v in verbs_with_a_test()
            if any((k, o, x) == ("te_pa_orgv_explosives", "=", "yes") for k, o, x in items(trig[can(v)][1]))}


class BombingGateTest(unittest.TestCase):
    def test_the_explosives_are_the_countrys_dynamite(self):
        self.assertEqual(flat(ORGV_TRIGGERS, "te_pa_orgv_explosives").strip(),
                         f"owner ?= {{ has_technology_researched = {EXPLOSIVES} }}")

    def test_the_bombings_are_the_gated_verbs(self):
        self.assertEqual(gated_verbs(), BOMBINGS)
        # the table's ungated acts: the assassinations, the attack on civilians, the street and the treasury
        for verb in ("assassinate", "assn_leader", "deed", "street_fight", "expropriate", "parallel", "disobey",
                     "terms"):
            with self.subTest(verb=verb):
                self.assertIn(verb, verbs_with_a_test())
                self.assertNotIn("te_pa_orgv_explosives", flat(*self.where(verb)))

    @staticmethod
    def where(verb):
        for rel in (ORGV_TRIGGERS, ORGV_B_TRIGGERS, ORGV_C_TRIGGERS, ORGV_B2_TRIGGERS, PT_TRIGGERS):
            if re.search(rf"(?m)^{can(verb)} = \{{", text(rel)):
                return rel, can(verb)
        raise AssertionError(verb)

    def test_each_bombing_both_ways(self):
        trig = triggers()
        for verb in sorted(BOMBINGS):
            with self.subTest(verb=verb):
                body = trig[can(verb)][1]
                self.assertFalse(Gate().holds(body), "shut without Dynamite")
                self.assertTrue(Gate({EXPLOSIVES}).holds(body), "open with it")
                # the gate is one more condition: the verb's own still bind
                kit = f"te_pa_orgv_kit_{verb} = yes"
                self.assertFalse(Gate({EXPLOSIVES}, off={kit}).holds(body))

    def test_the_other_verbs_either_way(self):
        trig = triggers()
        for verb in sorted(verbs_with_a_test() - BOMBINGS):
            with self.subTest(verb=verb):
                body = trig[can(verb)][1]
                self.assertTrue(Gate().holds(body))
                self.assertTrue(Gate({EXPLOSIVES}).holds(body))


# ---------------------------------------------------------------------------
# The turn: te_pa_orgv_act's lists, then te_pa_orgv_fallback
# ---------------------------------------------------------------------------

def fallback() -> tuple:
    act = flat(ORGV_EFFECTS, "te_pa_orgv_act")
    # the turn's last step, written at the end of te_pa_orgv_act
    body = act[act.rindex("if = { limit = { NOT = { local_var:te_pa_orgv_done ?= 1 } te_pa_osa_armed = yes "
                          "te_pa_orgv_explosives = no"):]
    aims = {int(c) for c in re.findall(r"var:te_pa_goal \?= (\d+)", body)}
    verbs = re.findall(r"te_pa_orgv_try = \{ V = (\w+) \}", body)
    return aims, verbs, body


def in_kit(verb: str, kind: tuple, deed_type: bool, stage: int = 4) -> bool:
    """§ 10.7's kits (test_pa_orgv.KIT, held to the script there), with the petitions' by stage and the deed's by
    type (the Paramilitary flavor's civilian-violence types, te_pa_gen_org_civilian)."""
    if verb == "terms":
        return stage >= 3
    if verb in ("demand", "recog", "rally"):
        return stage <= 2
    if verb == "deed":
        return deed_type and kind == (2, 2) and stage == 4
    return stage in orgv.KIT.get(verb, {}).get(kind, set())


def turn(kind, aim, tech: bool, opens: set, deed_type=False):
    """The verb an Armed organization's turn takes: the first of its aim's list in its kit whose own conditions pass
    (`opens`) and, for a bombing, its country's Dynamite; then the fallback's."""
    def takes(v):
        return in_kit(v, kind, deed_type) and v in opens and (tech or v not in BOMBINGS)
    for v in orgv.VERB_LISTS[aim]:
        if takes(v):
            return v
    aims, verbs, _ = fallback()
    if not tech and aim in aims:
        for v in verbs:
            if takes(v):
                return v
    return None


def armed_verbs(kind, deed_type) -> list:
    every = {v for vs in orgv.VERB_LISTS.values() for v in vs} | set(fallback()[1])
    return sorted(v for v in every if in_kit(v, kind, deed_type))


def readings():
    for kind in orgv.KINDS:
        for deed_type in ((False, True) if kind == (2, 2) else (False,)):
            verbs = armed_verbs(kind, deed_type)
            for n in range(len(verbs) + 1):
                for opens in itertools.combinations(verbs, n):
                    yield kind, deed_type, set(opens)


class FallbackTest(unittest.TestCase):
    def test_the_fallback_is_the_turns_last_step(self):
        act = flat(ORGV_EFFECTS, "te_pa_orgv_act")
        self.assertTrue(act.rstrip(" }").endswith("te_pa_orgv_try = { V = terms"))
        aims, verbs, body = fallback()
        self.assertEqual(verbs, ["street_fight", "terms"])
        for line in ("NOT = { local_var:te_pa_orgv_done ?= 1 }", "te_pa_osa_armed = yes", "te_pa_orgv_explosives = no"):
            self.assertIn(line, body)

    def test_its_aims_are_the_lists_that_hold_a_bombing_and_lack_its_verbs(self):
        aims, verbs, _ = fallback()
        with_bombing = {a for a, vs in orgv.VERB_LISTS.items() if BOMBINGS & set(vs)}
        self.assertEqual(with_bombing, {304, 305, 306, 307})
        self.assertEqual(aims, {a for a in with_bombing if not set(verbs) <= set(orgv.VERB_LISTS[a])})
        # every bombing is Armed's alone, so the fallback's stage is Armed
        for verb in BOMBINGS:
            self.assertEqual({s for stages in orgv.KIT[verb].values() for s in stages}, {4}, verb)

    def test_no_bombing_without_dynamite(self):
        for kind, deed_type, opens in readings():
            for aim in orgv.VERB_LISTS:
                with self.subTest(kind=kind, aim=aim, opens=sorted(opens)):
                    self.assertNotIn(turn(kind, aim, False, opens, deed_type), BOMBINGS)

    def test_with_dynamite_the_turn_is_the_lists_alone(self):
        for kind, deed_type, opens in readings():
            for aim, verbs in orgv.VERB_LISTS.items():
                want = next((v for v in verbs if in_kit(v, kind, deed_type) and v in opens), None)
                with self.subTest(kind=kind, aim=aim, opens=sorted(opens)):
                    self.assertEqual(turn(kind, aim, True, opens, deed_type), want)

    def test_without_dynamite_a_verb_where_street_fight_or_terms_is_open(self):
        for kind, deed_type, opens in readings():
            for aim, verbs in orgv.VERB_LISTS.items():
                if not any(in_kit(v, kind, deed_type) for v in BOMBINGS & set(verbs)):
                    continue        # no bombing on this kind's list: the gate takes nothing from it
                fall = [v for v in ("street_fight", "terms") if in_kit(v, kind, deed_type) and v in opens]
                with self.subTest(kind=kind, aim=aim, opens=sorted(opens)):
                    got = turn(kind, aim, False, opens, deed_type)
                    if fall:
                        self.assertIsNotNone(got)
                    # where the list's ungated verbs are all shut, the fallback's first open one is taken
                    if not any(v in opens and in_kit(v, kind, deed_type) for v in set(verbs) - BOMBINGS):
                        self.assertEqual(got, fall[0] if fall else None)

    def test_the_legitimists_power_without_dynamite(self):
        # the case that had nothing but Attack behind its rare Assassinate: terms, where its roll misses
        self.assertEqual(turn((2, 3), 305, True, {"attack", "terms"}), "attack")
        self.assertEqual(turn((2, 3), 305, False, {"attack", "terms"}), "terms")
        self.assertEqual(turn((2, 3), 305, False, {"assn_leader", "attack", "terms"}), "assn_leader")
        # the Union's Labor's Share: Street Fight against a paramilitary, then terms
        self.assertEqual(turn((1, 0), 306, False, {"sabotage", "street_fight", "terms"}), "street_fight")
        self.assertEqual(turn((1, 0), 306, True, {"sabotage", "street_fight", "terms"}), "sabotage")


# ---------------------------------------------------------------------------
# The counters
# ---------------------------------------------------------------------------

def event_options_taking(effect: str) -> list:
    """Each option of the organizations' events whose body takes the effect, flattened."""
    out = []
    for name, (_op, body) in parse(EVENTS).items():
        for key, _o, opt in items(body):
            if key == "option" and f"{effect} = yes" in ser("option", "=", opt):
                out.append((name, ser("option", "=", opt)))
    return out


class SweepTest(unittest.TestCase):
    def test_the_technology(self):
        self.assertEqual(flat(OSA_TRIGGERS, "te_pa_osa_sweep_tech").strip(),
                         f"has_technology_researched = {SWEEP_TECH}")

    def test_both_ways(self):
        body = triggers()["te_pa_osa_can_sweep"][1]
        self.assertFalse(Gate().holds(body))
        self.assertTrue(Gate({SWEEP_TECH}).holds(body))
        self.assertFalse(Gate({SWEEP_TECH}, off={"te_pa_osa_sweep_ready = yes"}).holds(body))
        # the moment's test holds the old conditions, without the technology
        ready = flat(OSA_TRIGGERS, "te_pa_osa_sweep_ready")
        self.assertNotIn("te_pa_osa_sweep_tech", ready)
        self.assertIn("te_pa_free_authority >= te_pa_osa_sweep_authority", ready)

    def test_the_button_names_it_on_its_own_line(self):
        row = flat(OSA_TRIGGERS, "te_pa_osa_sweep_row")
        line = "custom_tooltip = { text = te_pa_osa_sweep_tech_tt te_pa_osa_sweep_tech = yes }"
        self.assertIn(line, row)
        self.assertLess(row.index("te_pa_osa_row_ours = yes"), row.index(line))

    def test_each_events_sweep_shows_it(self):
        options = event_options_taking("te_pa_osa_sweep")
        self.assertEqual(sorted(n for n, _ in options),
                         ["te_pa_org.2", "te_pa_org.3", "te_pa_org.30", "te_pa_org.31", "te_pa_org.32"])
        for name, opt in options:
            with self.subTest(event=name):
                trigger = opt[opt.index("trigger = {"):opt.index("show_as_unavailable")]
                tech = trigger.index("custom_tooltip = { text = te_pa_osa_sweep_tech_tt te_pa_osa_sweep_tech = yes }")
                rest = trigger.index("custom_tooltip = { text = te_pa_org_ev_sweep_tt scope:te_pa_org_ev_mv ?= { "
                                     "te_pa_osa_sweep_ready = yes } }")
                self.assertLess(tech, rest)
                # taken behind the whole test
                self.assertIn("limit = { te_pa_osa_can_sweep = yes } te_pa_osa_sweep = yes", opt)

    def test_the_ai_reads_the_whole_test(self):
        for rel, name in (("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_org_ai_armed"),
                          ("common/scripted_effects/te_pa_orgv_b_effects.txt", "te_pa_org_regicide_answer")):
            with self.subTest(name=name):
                self.assertIn("te_pa_osa_can_sweep = yes", flat(rel, name))


def protect_values() -> dict:
    return parse(B2_VALUES)


class ProtectTest(unittest.TestCase):
    def test_no_gate_and_the_technology(self):
        self.assertEqual(flat(ORGV_B2_TRIGGERS, "te_pa_osa_protect_tech").strip(),
                         f"has_technology_researched = {PROTECT_TECH}")
        for name in ("te_pa_osa_can_protect", "te_pa_osa_protect_row"):
            with self.subTest(name=name):
                body = flat(ORGV_B2_TRIGGERS, name)
                self.assertNotIn("te_pa_osa_protect_tech", body)
                self.assertNotIn("has_technology_researched", body)

    def test_the_authority_both_ways(self):
        values = protect_values()
        self.assertEqual(float(values["te_pa_osa_protect_tech_mult"][1]), 0.5)
        self.assertEqual(Eval(values, {"te_pa_osa_protect_tech": False}).num("te_pa_osa_protect_authority_now"), 50)
        self.assertEqual(Eval(values, {"te_pa_osa_protect_tech": True}).num("te_pa_osa_protect_authority_now"), 25)

    def test_every_reader_takes_todays_figure(self):
        for name in ("te_pa_osa_can_protect", "te_pa_osa_protect_row"):
            with self.subTest(name=name):
                self.assertIn("te_pa_free_authority >= te_pa_osa_protect_authority_now", flat(ORGV_B2_TRIGGERS, name))
        total = flat(B2_VALUES, "te_pa_osa_protect_auth_total")
        self.assertIn("if = { limit = { te_pa_osa_protect_tech = yes } multiply = te_pa_osa_protect_tech_mult }", total)
        loc = _all_loc()
        for key in ("te_pa_osa_protect_authority_tt", "te_pa_osa_protect_cost_tt", "te_pa_org_ev_protect_tt"):
            with self.subTest(key=key):
                self.assertIn("ScriptValue('te_pa_osa_protect_authority_now')", loc[key])
                self.assertNotIn("ScriptValue('te_pa_osa_protect_authority')", loc[key])

    def test_the_hover_says_it_either_way(self):
        effect = flat(B2_EFFECTS, "te_pa_osa_protect")
        self.assertIn("if = { limit = { te_pa_osa_protect_tech = yes } custom_tooltip = te_pa_osa_protect_tech_has_tt } "
                      "else = { custom_tooltip = te_pa_osa_protect_tech_lacks_tt }", effect)


class ExposureTest(unittest.TestCase):
    def test_each_surveillance_technology_adds_five(self):
        laws = {"law_dedicated_police", "law_censorship"}
        env = osa.expose_env(laws)
        base = osa.OsaEval(env, laws).value("te_pa_org_expose_value")
        for n in range(len(SURVEILLANCE) + 1):
            env = dict(osa.expose_env(laws))
            env["modifier:country_org_exposure_add"] += 5 * n
            with self.subTest(technologies=n):
                self.assertEqual(osa.OsaEval(env, laws).value("te_pa_org_expose_value"), base + 5 * n)
        mod = text("common/technology/technologies/modified.txt")
        inject = mod[mod.index("INJECT:mass_surveillance = {"):]
        self.assertIn("country_org_exposure_add = 5", inject[:inject.index("\n}")])
        self.assertIn("country_org_exposure_add = 5", block("common/technology/technologies/era_9.txt",
                                                            "automated_surveillance"))


# ---------------------------------------------------------------------------
# An action under way: only the starts read a gate
# ---------------------------------------------------------------------------

def readers(name: str) -> set:
    """Each top-level definition (or event) in common/ and events/ whose body names `name`, comments cut."""
    out = set()
    for path in sorted(list((ROOT / "common").rglob("*.txt")) + list((ROOT / "events").rglob("*.txt"))):
        source = "\n".join(line.split("#", 1)[0] for line in path.read_text(encoding="utf-8-sig").splitlines())
        if not re.search(rf"\b{name}\b", source):
            continue
        heads = [(m.start(), m.group(1)) for m in re.finditer(r"^([A-Za-z0-9_.:]+) = \{", source, re.M)]
        for m in re.finditer(rf"\b{name}\b", source):
            owner = [h for at, h in heads if at <= m.start()][-1]
            if owner != name:
                out.add(owner)
    return out


class UnderWayTest(unittest.TestCase):
    def test_only_the_starts_read_a_gate(self):
        self.assertEqual(readers("te_pa_orgv_explosives"),
                         {can(v) for v in BOMBINGS} | {"te_pa_orgv_act"})
        self.assertEqual(readers("te_pa_osa_sweep_tech"),
                         {"te_pa_osa_can_sweep", "te_pa_osa_sweep_row", "te_pa_org.2", "te_pa_org.3", "te_pa_org.30",
                          "te_pa_org.31", "te_pa_org.32"})
        self.assertEqual(readers("te_pa_osa_can_sweep"),
                         {"te_pa_org_ai_armed", "te_pa_org_regicide_answer", "te_pa_org.2", "te_pa_org.3",
                          "te_pa_org.30", "te_pa_org.31", "te_pa_org.32"})
        # the technology is read only through the gates (and Protect's figure), never by a running clock; the firms'
        # research and espionage read every technology by key from generated lists (te_pa_gen_*, te_pa_ledger_tech),
        # as What Our Firms Want names one (te_pa_fw_tech_name, P2 of the play-test notes of 2026-12-03) and a firm's
        # last research grant does (te_pa_rs_last_tech_name, F6 of the 2026-12-07 play-test feedback)
        for tech in (EXPLOSIVES, SWEEP_TECH, PROTECT_TECH):
            with self.subTest(tech=tech):
                got = {r for r in readers(tech)
                       if r.startswith("te_pa_") and not r.startswith("te_pa_gen_")
                       and r not in ("te_pa_ledger_tech", "te_pa_fw_tech_name", "te_pa_rs_last_tech_name")}
                self.assertEqual(got, {{EXPLOSIVES: "te_pa_orgv_explosives", SWEEP_TECH: "te_pa_osa_sweep_tech",
                                        PROTECT_TECH: "te_pa_osa_protect_tech"}[tech]})


# ---------------------------------------------------------------------------
# The text
# ---------------------------------------------------------------------------

LINKED = ("goal_power", "goal_resist", "goal_share", "goal_auton", "kind_union", "kind_vanguard", "kind_national",
          "kind_reform")


class TextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loc = _all_loc()
        cls.render = OrgConceptTest("test_the_links")
        cls.render.loc = cls.loc

    def test_the_bombing_concept(self):
        self.assertRegex(text(CONCEPTS), r"(?m)^concept_te_pa_org_bombing = \{\}")
        self.assertEqual(self.loc["concept_te_pa_org_bombing"], "Bombing")
        desc = self.loc["concept_te_pa_org_bombing_desc"]
        self.assertIn(f"${EXPLOSIVES}$", desc)
        self.assertLessEqual(len(self.render.rendered(desc).split()), CONCEPT_MAX_WORDS)

    def test_the_aims_and_kinds_link_it(self):
        for name in LINKED:
            desc = self.loc[f"concept_te_pa_org_{name}_desc"]
            with self.subTest(concept=name):
                self.assertIn("[Concept('concept_te_pa_org_bombing','", desc)
                self.assertLessEqual(len(self.render.rendered(desc).split()), CONCEPT_MAX_WORDS)
                if name != "kind_vanguard":         # the link alone
                    self.assertIn(f"[concept_te_pa_org_bombing] needs ${EXPLOSIVES}$.", desc)

    def test_each_technology_spliced_by_its_key(self):
        keys = {"te_pa_osa_sweep_tech_tt": SWEEP_TECH, "te_pa_osa_protect_tech_has_tt": PROTECT_TECH,
                "te_pa_osa_protect_tech_lacks_tt": PROTECT_TECH, "concept_te_pa_org_bombing_desc": EXPLOSIVES}
        names = ("Dynamite", "Identification Documents", "Terrorism and Antiterrorism", "Mass Surveillance",
                 "Automated Surveillance")
        for key, tech in keys.items():
            with self.subTest(key=key):
                self.assertIn(f"${tech}$", self.loc[key])
                for spelled in names:
                    self.assertNotIn(spelled, self.loc[key])
        hover = self.loc["te_pa_osa_expose_tt"]
        for tech in SURVEILLANCE:
            self.assertIn(f"${tech}$", hover)


if __name__ == "__main__":
    unittest.main()
