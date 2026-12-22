"""Private Actors: a holding's ceiling and its terms (the play-test notes of 2026-12-03, U3; the owner: "Reason for
holding ceiling is not shown - should have a breakdown"; docs/systems/mod_systems/private_actors.md § Strength).

What is pinned here:

- the arithmetic: for every holding, the terms its list names add up to its ceiling (the strength values worked in
  Python over a seeded sample of laws, postures, pressures and readings), and the ceiling is the one the system had
  before U3 (each holding's own formula, written out here from § Strength's table);
- the four pieces a term needs, so a new term is caught missing one: its value, its line in the holding's list
  (te_pa_ct_terms_<h>), its `add` in the holding's sum (te_pa_ct_<h>_raw), and its line in the ceiling's hover;
- the storage: the strength step writes the terms beside the ceiling, the row copies them (0 while the holding is
  secret), a holding's end drops them, and a concession's reach its Abroad row (0 on a row kept quietly).

Run: .venv/bin/python -m pytest test_private_actors_ceiling_terms.py -q
"""

import random
import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import private_actors_config as cfg  # noqa: E402
STRENGTH_EFFECTS = "common/scripted_effects/te_pa_strength_effects.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
ORG_EFFECTS = "common/scripted_effects/te_pa_org_effects.txt"
ABROAD_EFFECTS = "common/scripted_effects/te_pa_abroad_effects.txt"
LOC = "localization/english/te_miscellaneous_l_english.yml"

FIRM = ("cartel", "reg", "press", "found", "town", "lab")
# The late-era holdings (te_pa_late_values.txt): kept as the press is, their terms listed with the others.
LATE = ("lch", "sec", "lob", "dat", "off")
ORG = ("org", "cell", "arm")
# The terms that are not inputs to the sum: what the bounds do to it, its stage, its rivals' pressure.
DERIVED = ("held", "stage", "rivals")


def read(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse_text(text: str) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + text + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (op, value) in part.items():
                yield key, op, value


def block(text: str, name: str) -> str:
    m = re.search(rf"^{re.escape(name)} = \{{", text, re.M)
    if not m:
        raise AssertionError(f"no {name} block")
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[m.end():i]
        i += 1


def all_values() -> dict:
    out = {}
    for path in sorted((ROOT / "common/script_values").glob("te_pa_*.txt")):
        if "_gen_" in path.name:
            continue
        out.update(parse_text(path.read_text(encoding="utf-8-sig")))
    return out


def term_lists() -> dict:
    """Each holding's terms in its list's order (te_pa_ct_terms_<h>; a concession's te_pa_ct_cn_terms)."""
    text = read(STRENGTH_EFFECTS)
    out = {}
    for h in FIRM + LATE + ORG:
        body = block(text, f"te_pa_ct_terms_{h}")
        out[h] = [t for hh, t in re.findall(r"te_pa_ct_do_\$DO\$ = \{ H = (\w+) T = (\w+) \}", body) if hh == h]
        assert len(out[h]) == body.count("te_pa_ct_do_$DO$"), h
    body = block(text, "te_pa_ct_cn_terms")
    out["cn"] = re.findall(r"te_pa_ct_cndo_\$DO\$ = \{ N = \$N\$ T = (\w+) \}", body)
    assert len(out["cn"]) == body.count("te_pa_ct_cndo_$DO$")
    return out


def load_loc() -> dict:
    out = {}
    for m in re.finditer(r'^ ([\w.]+):\d* "(.*)"\s*$', read(LOC), re.M):
        out[m.group(1)] = m.group(2)
    return out


# ---------------------------------------------------------------------------
# A script value's arithmetic, with its conditions read from a set of facts
# ---------------------------------------------------------------------------

class Facts:
    def __init__(self, laws=(), triggers=(), variables=(), open_=(), interest=False):
        self.laws = set(laws)
        self.triggers = set(triggers)
        self.vars = set(variables)
        self.open = set(open_)
        self.interest = interest


class Evaluator:
    """value, add, subtract, multiply, divide, min (a floor), max (a cap), if / else_if / else, and a scope block (owner,
    scope:x) read as the same value, since every reading here comes from `env`, keyed without `var:`."""

    def __init__(self, values: dict, env: dict, facts: Facts):
        self.values, self.env, self.facts = values, env, facts

    def num(self, name):
        if isinstance(name, (dict, list)):
            return self.run(name, 0.0)
        bare = name[4:] if name.startswith("var:") else name
        if bare in self.env:
            return self.env[bare]
        try:
            return float(name)
        except ValueError:
            pass
        if name not in self.values:
            raise KeyError(name)
        body = self.values[name][1]
        return self.num(body) if isinstance(body, (dict, list)) else float(body)

    def value(self, name):
        return self.num(name)

    def run(self, node, out=0.0):
        done = True
        for key, _op, v in items(node):
            if key == "value":
                out = self.num(v)
            elif key == "add":
                out += self.num(v)
            elif key == "subtract":
                out -= self.num(v)
            elif key == "multiply":
                out *= self.num(v)
            elif key == "divide":
                out /= self.num(v)
            elif key == "min":
                out = max(out, self.num(v))
            elif key == "max":
                out = min(out, self.num(v))
            elif key in ("if", "else_if", "else"):
                if key == "if":
                    done = False
                if done:
                    continue
                limit = dict((k, (o, vv)) for k, o, vv in items(v)).get("limit")
                if key == "else" or self.holds(limit[1]):
                    out = self.run([{k: (o, vv)} for k, o, vv in items(v) if k != "limit"], out)
                    done = True
            elif key == "limit":
                continue
            elif isinstance(v, (dict, list)):
                out = self.run(v, out)
            else:
                raise AssertionError(f"unread key {key}")
        return out

    def holds(self, node) -> bool:
        return all(self.holds1(k, o, v) for k, o, v in items(node))

    def holds1(self, key, op, v) -> bool:
        f = self.facts
        if key == "OR":
            return any(self.holds1(k, o, vv) for k, o, vv in items(v))
        if key == "NOT":
            return not self.holds(v)
        if key == "AND":
            return self.holds(v)
        if key == "has_law":
            return v.split(":", 1)[1] in f.laws
        if key == "has_variable":
            return v in f.vars
        if key == "has_technology_researched":
            return f"tech:{v}" in f.triggers
        if key == "te_pa_org_h_open":
            return dict((k, vv) for k, _o, vv in items(v))["H"] in f.open
        if key == "any_scope_held_interest_marker":
            return f.interest
        if isinstance(v, (dict, list)):
            return self.holds(v)
        if v in ("yes", "no"):
            return (key in f.triggers) == (v == "yes")
        bare = key[4:] if key.startswith("var:") else key
        if op == "?=" and bare not in self.env:
            return False
        lhs, rhs = self.num(key), self.num(v)
        return {"=": lhs == rhs, "?=": lhs == rhs, "<": lhs < rhs, ">": lhs > rhs, "<=": lhs <= rhs,
                ">=": lhs >= rhs}[op]


# ---------------------------------------------------------------------------
# Each holding's ceiling as § Strength's table gives it (the formulas before U3), and a sample of the world
# ---------------------------------------------------------------------------

def clamp(x, lo, hi):
    return max(lo, min(hi, x))


# The late-era holdings' technologies: each the home holds takes 10 off a company town's and a trading post's ceiling,
# up to 30 (te_pa_ceiling_fade_value, te_pa_late_values.txt).
LATE_TECHS = ("mass_media", "computer_networks", "globalization", "rapid_deployment_forces", "space_exploration")


def fade(f) -> float:
    return -min(10 * sum(f"tech:{t}" in f.triggers for t in LATE_TECHS), 30)


def cut(pressure, bare):
    """Rivals' pressure on a ceiling: the pressure, held to what the bare ceiling has above the floor (10), at most 30."""
    return clamp(pressure, 0, clamp(bare - 10, 0, 30))


SPEECH = ("law_protected_speech", "law_right_of_assembly", "law_censorship", "law_outlawed_dissent", "law_free_speech")
ASSOC = ("law_factory_councils", "law_right_to_associate", "law_sectoral_bargaining", "law_corporatized_unions",
         "law_anti_strike_laws", "law_combination_acts", "law_guild_system", "law_no_union_rights")
IP = ("law_strict_ip_protection", "law_no_ip_protection", "law_creative_commons", "law_open_source_innovation",
      "law_state_intellectual_property")


def sample(rng: random.Random):
    speech, assoc, ip = rng.choice(SPEECH), rng.choice(ASSOC), rng.choice(IP)
    laws = {speech, assoc, ip}
    if rng.random() < 0.5:
        laws.add("law_ministry_of_science")
    triggers = set()
    for name in ("te_pa_reg_fast", "te_pa_town_capped_law", "te_pa_lch_has_program", "te_pa_lch_reusable",
                 "is_at_war"):
        if rng.random() < 0.5:
            triggers.add(name)
    # the Electoral Finance law, one at most (the Lobbying Office's term)
    ef = rng.choice((None, "te_pa_ef_none", "te_pa_ef_open", "te_pa_ef_limits", "te_pa_ef_public"))
    if ef:
        triggers.add(ef)
    # the Privacy Rights law, one at most, and Net Neutrality (the Data Platform's terms)
    privacy = rng.choice((None, "law_intrusive_surveillance", "law_minimal_privacy_protection",
                          "law_strong_privacy_rights"))
    if privacy:
        laws.add(privacy)
    if rng.random() < 0.5:
        laws.add("law_net_neutrality")
    # the economic system, one at most (the Offshore Subsidiary's term)
    econ = rng.choice((None, "law_laissez_faire", "law_command_economy", "law_cooperative_ownership"))
    if econ:
        laws.add(econ)
    if econ in ("law_command_economy", "law_cooperative_ownership"):
        triggers.add("te_pa_private_ownership_ended")
    # the late-era holdings' five technologies, which fade towns and trading posts
    for tech in LATE_TECHS:
        if rng.random() < 0.4:
            triggers.add(f"tech:{tech}")
    if ip in ("law_no_ip_protection", "law_open_source_innovation"):
        triggers.add("te_pa_ip_no_edge")
    variables = {f"te_pa_rv_{h}" for h in ("cartel", "press", "town", "lab", "org", "cell") if rng.random() < 0.7}
    if rng.random() < 0.5:
        variables.add("te_pa_org_recog")
    if rng.random() < 0.8:
        variables.add("te_pa_cn_w_basis")
    # Investment Screening and Special Oversight (the Offshore Subsidiary's privileges term)
    for pv in ("te_pa_pv_scr", "te_pa_pv_ovs"):
        if rng.random() < 0.3:
            variables.add(pv)
    open_ = {h for h in ORG if rng.random() < 0.7}
    facts = Facts(laws, triggers, variables, open_, interest=rng.random() < 0.5)
    env = {
        "te_pa_posture": rng.choice((-1, 0, 1)),
        "te_pa_v_power": rng.choice((0.0, 0.12, 0.43, 0.5, 0.77, 1.0, rng.random())),
        "te_pa_v_reg": rng.choice((0, 30, 100, rng.uniform(0, 100))),
        "te_pa_v_conn": rng.uniform(0, 100),
        "te_pa_v_patern": rng.uniform(-1, 1),
        "literacy_rate": rng.random(),
        "te_pa_v_town_emp": rng.choice((0, 20, rng.uniform(0, 20))),
        "te_pa_town_harsh": rng.choice((0, 1)),
        "te_pa_press_stake_weight": rng.choice((0, 1, 2, rng.uniform(0, 2))),
        "te_pa_v_mil": rng.uniform(0, 100),
        "te_pa_org_police_above_local": rng.choice((0, 1, 2)),
        "te_pa_org_home_affairs_level": rng.choice((0, 1, 3, 5)),
        "te_pa_gen_org_arch": rng.choice((1, 2, 3)),
        "te_pa_cn_w_basis": rng.choice((0, 1, 2, 3, 4, 5, 6)),
        "te_pa_found_state": 1,
        # the Security Contractor's concessions held (te_pa_ct_sec_cn_value)
        "te_pa_v_cn_n": rng.choice((0, 1, 2, 3)),
        # a concession (1) or a trading post (2), the slot's kind
        "te_pa_cn_w_kind": rng.choice((1, 2)),
        # the actor's Entrenchment: an organization's clout raises its open body's ceiling 3 a point (the privileges
        # spec § 8.2, te_pa_pv_clout_ceiling_value)
        "te_pa_gen_pv_entr_value": rng.choice((0, 0, 1, 2, 2.5, 3.25)),
        # the weak IP laws' country_cartel_ceiling_add (te_pa_secrets_modifier_types.txt), the cartel's IP term
        "modifier:country_cartel_ceiling_add": -20 if "te_pa_ip_no_edge" in triggers else 0,
    }
    for h in ("cartel", "press", "town", "lab", "org", "cell"):
        env[f"te_pa_rv_{h}"] = rng.choice((0, 5, 10, 20, 30))
    if "te_pa_cn_w_basis" not in variables:
        del env["te_pa_cn_w_basis"]
    return facts, env


def old_ceiling(h, f: Facts, e: dict) -> float:
    post = 20 * e["te_pa_posture"]
    laws = f.laws
    rv = e.get(f"te_pa_rv_{h}", 0) if f"te_pa_rv_{h}" in f.vars else 0
    if h == "cartel":
        bare = e["te_pa_v_power"] * 100
        # the weak IP laws' 20 off (the owner, 2026-12-04: "Less strict IP laws should weaken cartels")
        bare = clamp(bare + e["modifier:country_cartel_ceiling_add"] + min(post, 0), 0, 100)
        return bare - cut(rv, bare)
    if h == "reg":
        return clamp(40 + post + 20 * ("te_pa_reg_fast" in f.triggers) + e["te_pa_v_conn"] / 5
                     - 15 * ("te_pa_pv_ovs" in f.vars), 0, 100)
    if h == "found":
        return clamp(40 + post + 20 * e["te_pa_v_patern"] + 20 * (e["literacy_rate"] < 0.5), 0, 100)
    if h == "press":
        speech = (20 if "law_protected_speech" in laws else 10 if "law_right_of_assembly" in laws
                  else -20 if "law_censorship" in laws else 0)
        bare = clamp(40 + post + speech + 10 * e["te_pa_press_stake_weight"], 0, 100)
        return bare - cut(rv, bare)
    if h == "town":
        bare = 40 + post + e["te_pa_v_town_emp"]
        if e["te_pa_town_harsh"] == 1 and "te_pa_town_capped_law" in f.triggers:
            bare = min(bare, 40)
        bare = clamp(bare + fade(f), 0, 100)
        return bare - cut(rv, bare)
    if h == "lab":
        ip = 20 if "law_strict_ip_protection" in laws else -20 if "te_pa_ip_no_edge" in f.triggers else 0
        bare = clamp(40 + post + 20 * ("law_ministry_of_science" in laws) + ip, 0, 100)
        return bare - cut(rv, bare)
    if h == "org":
        bare = 0
        if "org" in f.open:
            speech = (20 if "law_protected_speech" in laws else 10 if "law_right_of_assembly" in laws
                      else -10 if "law_censorship" in laws else -20 if "law_outlawed_dissent" in laws else 0)
            assoc = 0
            if e["te_pa_gen_org_arch"] == 1:
                assoc = (20 if laws & {"law_factory_councils", "law_right_to_associate", "law_sectoral_bargaining"}
                         else 10 if "law_corporatized_unions" in laws else -10 if "law_anti_strike_laws" in laws
                         else -20 if laws & {"law_combination_acts", "law_guild_system"} else 0)
            bare = clamp(40 + post + speech + assoc + 10 * ("te_pa_org_recog" in f.vars)
                         + 3 * e["te_pa_gen_pv_entr_value"], 0, 100)
        return bare - cut(rv, bare)
    if h == "cell":
        bare = 0
        if "cell" in f.open:
            bare = clamp(30 + post + e["te_pa_v_mil"] / 5 - 5 * e["te_pa_org_police_above_local"]
                         - 2 * e["te_pa_org_home_affairs_level"], 0, 100)
        return bare - cut(rv, bare)
    if h == "arm":
        if "arm" not in f.open:
            return 0
        return clamp(20 + post + e["te_pa_v_mil"] / 4 - 5 * e["te_pa_org_police_above_local"], 0, 100)
    if h == "lch":
        if "te_pa_lch_has_program" not in f.triggers:
            return 0
        return clamp(40 + post + 20 + 20 * ("te_pa_lch_reusable" in f.triggers), 0, 100)
    if h == "dat":
        privacy = (20 if "law_intrusive_surveillance" in laws else 10 if "law_minimal_privacy_protection" in laws
                   else -20 if "law_strong_privacy_rights" in laws else 0)
        return clamp(40 + post + privacy - 10 * ("law_net_neutrality" in laws), 0, 100)
    if h == "off":
        econ = (20 if "law_laissez_faire" in laws
                else -20 if "te_pa_private_ownership_ended" in f.triggers else 0)
        pv = -20 * ("te_pa_pv_scr" in f.vars) - 10 * ("te_pa_pv_ovs" in f.vars)
        return clamp(40 + post + econ + pv, 0, 100)
    if h == "lob":
        law = (20 if "te_pa_ef_none" in f.triggers else 10 if "te_pa_ef_open" in f.triggers
               else -10 if "te_pa_ef_limits" in f.triggers else -20 if "te_pa_ef_public" in f.triggers else 0)
        return clamp(40 + post + law, 0, 100)
    if h == "sec":
        return clamp(40 + post + min(10 * e["te_pa_v_cn_n"], 20) + 10 * ("is_at_war" in f.triggers), 0, 100)
    if h == "cn":
        basis = e.get("te_pa_cn_w_basis", 0) if "te_pa_cn_w_basis" in f.vars else 0
        legal = 20 if 1 <= basis <= 3 else 10 if basis == 4 else 0
        post_fade = fade(f) if e.get("te_pa_cn_w_kind") == 2 else 0
        return clamp(40 + post + legal + 4 * f.interest - 15 * ("te_pa_pv_scr" in f.vars) + post_fade, 0, 100)
    raise AssertionError(h)


class ArithmeticTest(unittest.TestCase):
    """The terms add up to the ceiling, and the ceiling is the one the system had."""

    @classmethod
    def setUpClass(cls):
        cls.values = all_values()
        cls.lists = term_lists()

    def ceiling_and_terms(self, h, facts, env):
        ev = Evaluator(self.values, env, facts)
        ceiling = ev.value(f"te_pa_{h}_ceiling_value")
        terms = {t: ev.value(f"te_pa_ct_{h}_{t}_value") for t in self.lists[h]}
        return ceiling, terms

    def test_the_terms_add_up_to_the_ceiling(self):
        rng = random.Random(20261204)
        for h in FIRM + LATE + ORG + ("cn",):
            seen_held = seen_rivals = 0
            for i in range(600):
                facts, env = sample(rng)
                ceiling, terms = self.ceiling_and_terms(h, facts, env)
                with self.subTest(holding=h, case=i):
                    self.assertAlmostEqual(sum(terms.values()), ceiling, places=6, msg=(terms, facts.laws, env))
                    self.assertAlmostEqual(ceiling, old_ceiling(h, facts, env), places=6, msg=(terms, env))
                    if abs(terms.get("stage", 0)) > 1e-9:
                        self.assertAlmostEqual(terms["held"], 0, places=6)
                seen_held += abs(terms.get("held", 0)) > 1e-9
                seen_rivals += abs(terms.get("rivals", 0)) > 1e-9
            # the sample reaches the bounds and the pressure where a holding has them (not a vacuous pass)
            if h in ("org", "cell", "arm"):
                self.assertGreater(seen_held, 0, h)
            if "rivals" in self.lists[h]:
                self.assertGreater(seen_rivals, 0, h)

    def test_the_owners_example(self):
        """The plan's example: a Favored firm's press under Protected Speech, pressed by a rival for 12."""
        facts = Facts(laws={"law_protected_speech"}, variables={"te_pa_rv_press"})
        env = {"te_pa_posture": 1, "te_pa_press_stake_weight": 0, "te_pa_rv_press": 12}
        ceiling, terms = self.ceiling_and_terms("press", facts, env)
        shown = {t: v for t, v in terms.items() if abs(v) > 1e-9}
        self.assertEqual(shown, {"base": 40, "posture": 20, "protected": 20, "rivals": -12})
        self.assertEqual(ceiling, 68)

    def test_an_organization_out_of_its_stage(self):
        """Outside its open stages a holding's ceiling is 0: the stage term takes the whole sum off, nothing else."""
        facts = Facts(laws={"law_protected_speech"}, open_=())
        env = {"te_pa_posture": -1, "te_pa_v_mil": 50, "te_pa_org_police_above_local": 1,
               "te_pa_org_home_affairs_level": 0, "te_pa_gen_org_arch": 1, "te_pa_gen_pv_entr_value": 2}
        for h in ORG:
            ceiling, terms = self.ceiling_and_terms(h, facts, env)
            with self.subTest(holding=h):
                self.assertEqual(ceiling, 0)
                self.assertEqual(terms["held"], 0)
                raw = sum(v for t, v in terms.items() if t not in DERIVED)
                self.assertAlmostEqual(terms["stage"], -raw)


class PiecesTest(unittest.TestCase):
    """A term is its value, its line in the list, its add in the sum, and its line in the hover."""

    @classmethod
    def setUpClass(cls):
        cls.values = all_values()
        cls.lists = term_lists()
        cls.loc = load_loc()

    def test_an_organizations_terms_are_classed_on_its_record(self):
        """An organization is a movement actor: every field its record holds is classed (test_pa_actor_reach.py), and
        its holdings' terms are derived, written with the ceiling at each quarter (ORG_CEILING_TERMS)."""
        self.assertEqual({h: list(t) for h, t in cfg.ORG_CEILING_TERMS.items()}, {h: self.lists[h] for h in ORG})
        for h in ORG:
            for t in self.lists[h]:
                self.assertIn(f"te_pa_ct_{h}_{t}", cfg.MA_DERIVED_FIELDS)

    def test_each_term_has_a_value_and_joins_the_sum(self):
        for h, terms in self.lists.items():
            with self.subTest(holding=h):
                self.assertEqual(len(terms), len(set(terms)))
                for t in terms:
                    self.assertIn(f"te_pa_ct_{h}_{t}_value", self.values, t)
                raw = [v for k, _o, v in items(self.values[f"te_pa_ct_{h}_raw"][1]) if k in ("value", "add")]
                self.assertEqual(raw, [f"te_pa_ct_{h}_{t}_value" for t in terms if t not in DERIVED])
                self.assertIn("held", terms)
                self.assertEqual("stage" in terms, h in ORG)
                # rivals' pressure is a term exactly where the ceiling subtracts it
                ceiling = str(self.values[f"te_pa_{h}_ceiling_value"][1])
                self.assertEqual("rivals" in terms, f"te_pa_rv_cut_{h}" in ceiling)
                # the bare ceiling, which rivals' reach reads, is the sum held to its bounds (no loop through held)
                bare = f"te_pa_{h}_ceiling_bare" if f"te_pa_{h}_ceiling_bare" in self.values else f"te_pa_{h}_ceiling_value"
                self.assertIn(f"te_pa_ct_{h}_raw", str(self.values[bare][1]))
                self.assertNotIn("_held_value", str(self.values[bare][1]))

    def test_each_term_has_its_line_in_the_hover(self):
        for h, terms in self.lists.items():
            hover = self.loc[f"te_pa_ct_{h}_list"] if h in ORG else self.loc[f"te_pa_aw_ceil_{h}_tt"]
            row = "te_pa_ab_ct_" if h == "cn" else f"te_pa_r_ct_{h}_"
            ceil = "te_pa_ab_ceil" if h == "cn" else f"te_pa_r_{h}_ceil"
            with self.subTest(holding=h):
                at = [hover.index(f"'te_pa_ct_{h}_{t}'") for t in terms]
                self.assertEqual(at, sorted(at), "the hover lists the terms in the list's order")
                # a line a term that isn't 0; the first is always there (or "not read yet" before its first quarter)
                first = terms[0]
                self.assertIn(f"GetVariableValue('{row}{first}'), '(CFixedPoint)0' ), 'te_pa_ct_{h}_{first}', "
                              f"'te_pa_ct_n_unread' )]", hover)
                for t in terms[1:]:
                    self.assertIn(f"NotEqualTo_CFixedPoint( ScriptContainer.GetVariableValue('{row}{t}'), "
                                  f"'(CFixedPoint)0' ), 'te_pa_ct_{h}_{t}', 'te_pa_empty' )]", hover)
                    self.assertTrue(self.loc[f"te_pa_ct_{h}_{t}"].startswith("\\n"), t)
                for t in terms:
                    self.assertIn(f"GetVariableValue('{row}{t}')", self.loc[f"te_pa_ct_{h}_{t}"])
                # it ends in the ceiling
                total = hover.index(f"GetVariableValue('{ceil}')")
                self.assertGreater(total, max(at))
        # an organization's three hang under their holding's hover, shown while it holds the holding (a secret one
        # reads 0 there)
        for h in ORG:
            self.assertIn(f"GetVariableValue('te_pa_r_{h}'), '(CFixedPoint)0' ), 'te_pa_ct_{h}_list', 'te_pa_empty' )]",
                          self.loc[f"te_pa_org_h_{h}_tt"])
        # the rivals' old line is gone: the term says it
        for h in ("cartel", "press", "town", "lab"):
            self.assertNotIn(f"te_pa_rv_ceil_{h}_tt", self.loc)
            self.assertNotIn("te_pa_r_rv_", self.loc[f"te_pa_aw_ceil_{h}_tt"])


class StorageTest(unittest.TestCase):
    """Written beside the ceiling, copied as the state knows it, dropped with the holding."""

    @classmethod
    def setUpClass(cls):
        cls.strength = read(STRENGTH_EFFECTS)

    def test_the_four_modes(self):
        for mode, body in (("write", "set_variable = { name = te_pa_ct_$H$_$T$ value = te_pa_ct_$H$_$T$_value }"),
                           ("copy", "te_pa_copy_from = { FIRM = te_pa_sync_firm FROM = te_pa_ct_$H$_$T$ "
                                    "TO = te_pa_r_ct_$H$_$T$ }"),
                           ("zero", "set_variable = { name = te_pa_r_ct_$H$_$T$ value = 0 }"),
                           ("drop", "te_pa_drop = { VAR = te_pa_ct_$H$_$T$ }"),
                           # a home holding's record (te_pa_rec_effects.txt): its terms onto the record and back
                           ("hh_save", "te_pa_rec_fld_save = { FROM = te_pa_ct_$H$_$T$ TO = te_pa_rec_ct_$T$ }"),
                           ("hh_load", "te_pa_rec_fld_load = { FROM = te_pa_ct_$H$_$T$ TO = te_pa_rec_ct_$T$ }"),
                           ("hh_copy", "te_pa_copy_from = { FIRM = te_pa_rec_firm FROM = te_pa_ct_$H$_$T$ "
                                       "TO = te_pa_r_ct_$H$_$T$ }")):
            self.assertIn(body, block(self.strength, f"te_pa_ct_do_{mode}"))
        # a dispatcher reaches only its own modes (script_argument_audit checks every callee its prefix names)
        names = set(re.findall(r"^(te_pa_ct_\w+) = \{", self.strength, re.M))
        self.assertEqual({n for n in names if n.startswith("te_pa_ct_do_")},
                         {f"te_pa_ct_do_{m}" for m in ("write", "copy", "zero", "drop", "hh_save", "hh_load", "hh_copy")})
        self.assertEqual({n for n in names if n.startswith("te_pa_ct_cndo_")},
                         {f"te_pa_ct_cndo_{m}" for m in ("write", "copy", "drop")})
        # holding requests step 4: an organization's local's (te_pa_lc_values.txt; test_pa_locals.py works its terms)
        self.assertEqual({n for n in names if n.startswith("te_pa_ct_terms_")},
                         {f"te_pa_ct_terms_{h}" for h in FIRM + LATE + ORG + ("lc",)})

    def test_the_step_writes_them_beside_the_ceiling(self):
        step = block(self.strength, "te_pa_strength_step")
        ceil = step.index("set_variable = { name = te_pa_$H$_ceil value = te_pa_$H$_ceiling_value }")
        write = step.index("te_pa_ct_terms_$H$ = { DO = write }")
        self.assertLess(ceil, write)
        # nothing between them changes what the terms read
        between = [ln for ln in step[ceil:write].split("\n")[1:] if not ln.strip().startswith("#")]
        self.assertEqual("".join(between).strip(), "")
        self.assertIn("te_pa_ct_terms_$H$ = { DO = drop }", block(self.strength, "te_pa_strength_drop_figures"))
        cn = block(self.strength, "te_pa_cn_strength_step")
        self.assertLess(cn.index("name = te_pa_c$N$_ceil value = te_pa_cn_ceiling_value"),
                        cn.index("te_pa_ct_cn_terms = { DO = write N = $N$ }"))

    def test_the_rows_copy_them_as_the_state_knows_them(self):
        row = block(self.strength, "te_pa_ct_row")
        self.assertIn("scope:te_pa_sync_firm = { te_pa_st_hidden = { H = $H$ } }", row)
        self.assertLess(row.index("DO = zero"), row.index("DO = copy"))
        sync = block(read(CORE_EFFECTS), "te_pa_row_sync")
        for h in FIRM:
            self.assertIn(f"te_pa_ct_row = {{ H = {h} }}", sync)
        # the late-era holdings' through te_pa_late_row (te_pa_late_effects.txt), each te_pa_late_row_one's
        self.assertIn("te_pa_late_row = yes", sync)
        late = read("common/scripted_effects/te_pa_late_effects.txt")
        self.assertIn("te_pa_ct_row = { H = $H$ }", block(late, "te_pa_late_row_one"))
        for h in LATE:
            if h == "off":
                # the Offshore Subsidiary's through te_pa_off_row: its terms copied once known, zero while secret
                self.assertIn("te_pa_off_row = yes", block(late, "te_pa_late_row"))
                self.assertIn("te_pa_late_row_one = { H = off }", block(late, "te_pa_off_row"))
                self.assertIn("te_pa_ct_terms_off = { DO = zero }", block(late, "te_pa_off_row"))
                continue
            self.assertIn(f"te_pa_late_row_one = {{ H = {h} }}", block(late, "te_pa_late_row"))
        org = read(ORG_EFFECTS)
        self.assertIn("te_pa_ct_terms_org = { DO = copy }", block(org, "te_pa_org_row_copy"))
        # Actionable Secrecy: an organization's network and wing are never secret, so their terms are always copied
        hold = block(org, "te_pa_org_row_hold")
        self.assertIn("te_pa_ct_terms_$H$ = { DO = copy }", hold)
        self.assertNotIn("DO = zero", hold)
        self.assertIn("te_pa_ct_terms_$H$ = { DO = drop }", block(org, "te_pa_org_h_zero"))
        abroad = read(ABROAD_EFFECTS)
        fill = block(abroad, "te_pa_ab_row_fill")
        self.assertLess(fill.index("name = te_pa_ab_quiet value = 1"), fill.index("te_pa_ct_cn_terms = { DO = copy N = $N$ }"))
        copy = block(self.strength, "te_pa_ct_cndo_copy")
        self.assertIn("NOT = { var:te_pa_ab_quiet ?= 1 }", copy)
        self.assertIn("te_pa_ct_cn_terms = { DO = drop N = $N$ }", block(abroad, "te_pa_cn_slot_drop"))


if __name__ == "__main__":
    unittest.main()
