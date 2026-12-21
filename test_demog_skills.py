"""Demographics skills, step 1 (pop qualifications as a per-state stock in the census).

Holds common/script_values/te_demog_skills_values.txt and common/scripted_effects/te_demog_skills_effects.txt to the
design in Jake's thread "Make pop qualifications matter longer" (2026-12-21) and to vanilla:

- each profession's potential is vanilla's own qualifications formula (vanilla_parsed pop_types), whole, with only the
  two recorded changes (clergymen's religion test reads the pop through PREV; aristocrats' wealth gate 10, not 15);
- every technology and law the bars, multipliers and school factor name exists, so none silently reads as unresearched;
- every profession with a qualifications formula has its constant, bar, multiplier, potential and the four calls;
- step 2's eleven pop type overrides (common/pop_types/) are vanilla's files with only the qualifications formula
  wrapped: 0 under Full once the state has had its first hand-out, vanilla's formula otherwise;
- the hand-out sets qualifications only from the census's stock, and the quarterly pulse calls it;
- a Python model of the yearly update (seed, turnover, adults' training, the floors) on a few hand cases.

Run: python3 -m pytest test_demog_skills.py -q
"""
import json
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
VALUES = ROOT / "common" / "script_values" / "te_demog_skills_values.txt"
EFFECTS = ROOT / "common" / "scripted_effects" / "te_demog_skills_effects.txt"
DEMOG_EFFECTS = ROOT / "common" / "scripted_effects" / "te_demog_effects.txt"
VANILLA = ROOT / "vanilla_parsed" / "common"

POP_TYPES = json.loads((VANILLA / "pop_types.json").read_text(encoding="utf-8"))
PROFESSIONS = sorted(k for k, v in POP_TYPES.items() if "qualifications" in v[1])


def _values():
    parser = ParadoxFileParser(script_values=True)
    parser.parse_file(str(VALUES), apply_directives=False)
    return parser.data


def _mod_names(folder, pattern):
    names = set()
    for path in (ROOT / "common" / folder).rglob("*.txt"):
        names.update(re.findall(pattern, path.read_text(encoding="utf-8-sig"), re.M))
    return names


class TestPotentials(unittest.TestCase):
    def test_every_profession_is_covered(self):
        self.assertEqual(len(PROFESSIONS), 11)
        values = _values()
        for p in PROFESSIONS:
            for name in (f"te_demog_k_sk_c_{p}", f"te_demog_sk_bar_{p}", f"te_demog_sk_mult_{p}", f"te_demog_sk_pot_{p}"):
                self.assertIn(name, values, name)
        text = EFFECTS.read_text(encoding="utf-8-sig")
        for call in ("te_demog_sk_init_prof", "te_demog_sk_pop_prof", "te_demog_sk_target_prof", "te_demog_sk_out_init",
                     "te_demog_sk_out_prof", "te_demog_sk_country_prof"):
            self.assertEqual(sorted(re.findall(rf"{call} = \{{ P = (\w+) \}}", text)), PROFESSIONS, call)

    def test_potentials_are_vanillas_formulas(self):
        values = _values()
        for p in PROFESSIONS:
            vanilla = json.dumps(POP_TYPES[p][1]["qualifications"])
            if p == "clergymen":
                self.assertEqual(vanilla.count("ROOT.religion"), 1)
                vanilla = vanilla.replace("ROOT.religion", "PREV.religion")
            if p == "aristocrats":
                for old, new in (('">=", "15"', '">=", "10"'), ('"subtract": ["=", "14"]', '"subtract": ["=", "9"]')):
                    self.assertEqual(vanilla.count(old), 1, old)
                    vanilla = vanilla.replace(old, new)
            self.assertEqual(json.dumps(values[f"te_demog_sk_pot_{p}"]), vanilla, p)


class TestNames(unittest.TestCase):
    def test_technologies_exist(self):
        techs = set(json.loads((VANILLA / "technologies.json").read_text(encoding="utf-8")))
        techs |= _mod_names("technology", r"^(\w+)\s*=\s*\{")
        named = set(re.findall(r"has_technology_researched = (\w+)", VALUES.read_text(encoding="utf-8-sig")))
        self.assertGreater(len(named), 50)
        self.assertEqual(sorted(named - techs), [])

    def test_laws_exist(self):
        laws = set(json.loads((VANILLA / "laws.json").read_text(encoding="utf-8")))
        laws |= _mod_names("laws", r"^(\w+)\s*=\s*\{")
        named = set(re.findall(r"law_type:(\w+)", VALUES.read_text(encoding="utf-8-sig")))
        for school in ("law_public_schools", "law_compulsory_primary_school", "law_religious_schools", "law_private_schools"):
            self.assertIn(school, named)
        self.assertEqual(sorted(named - laws), [])


class TestPopTypeOverrides(unittest.TestCase):
    def _mod(self, p):
        parser = ParadoxFileParser()
        parser.parse_file(str(ROOT / "common" / "pop_types" / f"{p}.txt"), apply_directives=False)
        return parser.data[p][1]

    def test_every_other_field_is_vanillas(self):
        for p in PROFESSIONS:
            mod = {k: v for k, v in self._mod(p).items() if k != "qualifications"}
            vanilla = {k: v for k, v in POP_TYPES[p][1].items() if k != "qualifications"}
            self.assertEqual(json.dumps(mod, sort_keys=True), json.dumps(vanilla, sort_keys=True), p)

    def test_the_formula_is_zero_where_the_census_hands_out_and_vanillas_elsewhere(self):
        for p in PROFESSIONS:
            q = self._mod(p)["qualifications"][1]
            self.assertEqual(sorted(q), ["else", "if"], p)
            limit = json.dumps(q["if"][1]["limit"])
            self.assertIn("te_demog_effects_run", limit, p)
            self.assertIn("te_dg_sk_live", limit, p)
            self.assertEqual(list(q["if"][1]["value"][1]["value"]), ["=", "0"], p)
            self.assertEqual(json.dumps(q["else"][1]), json.dumps(POP_TYPES[p][1]["qualifications"][1]), p)


class TestHandout(unittest.TestCase):
    def test_only_the_handout_sets_qualifications(self):
        text = EFFECTS.read_text(encoding="utf-8-sig")
        self.assertEqual(text.count("set_pop_qualifications = {"), 1)
        give = text[text.index("\nte_demog_sk_give_prof = {"):]
        self.assertIn("set_pop_qualifications", give[:give.index("\n}\n")])
        self.assertNotIn("set_pop_qualifications = {", VALUES.read_text(encoding="utf-8-sig"))

    def test_the_handout_marks_the_state_and_is_gated_on_full(self):
        text = EFFECTS.read_text(encoding="utf-8-sig")
        body = text[text.index("te_demog_sk_handout = {"):]
        body = body[:body.index("\n}\n")]
        self.assertIn("te_demog_effects_run = yes", body)
        self.assertIn("name = te_dg_sk_live", body)
        self.assertEqual(sorted(re.findall(r"te_demog_sk_give_prof = \{ P = (\w+) \}", body)), PROFESSIONS)

    def test_the_quarterly_pulse_calls_it(self):
        text = (ROOT / "common" / "on_actions" / "te_demog_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertIn("te_demog_sk_quarterly_on_action", text)
        self.assertIn("te_demog_sk_quarterly = yes", text)


class TestStepOne(unittest.TestCase):

    def test_hooked_into_the_census_walk(self):
        text = DEMOG_EFFECTS.read_text(encoding="utf-8-sig")
        for call in ("te_demog_sk_walk_init", "te_demog_sk_walk_pop", "te_demog_sk_walk_store", "te_demog_sk_country"):
            self.assertEqual(text.count(f"{call} = yes"), 1, call)

    def test_the_start_year_seeds_at_the_base_games_start(self):
        text = EFFECTS.read_text(encoding="utf-8-sig")
        body = text[text.index("\nte_demog_sk_store_area = {"):]
        body = body[:body.index("\n}\n")]
        first = body.index("te_demog_year <= te_demog_k_sk_fade_start")
        self.assertLess(first, body.index("set_local_variable = { name = te_sk_h value = local_var:te_sk_tu_$A$ }"))
        self.assertIn("set_local_variable = { name = te_sk_h value = local_var:te_sk_su_$A$ }", body)
        target = text[text.index("\nte_demog_sk_target_prof = {"):]
        self.assertIn("value = local_var:te_sk_wf_$P$ add = local_var:te_sk_v_$P$", target[:target.index("\n}\n")])

    def test_the_log_line_names_every_profession(self):
        line = re.search(r'debug_log = "(TE_INFO demog_skills[^"]*)"', EFFECTS.read_text(encoding="utf-8-sig")).group(1)
        for p in PROFESSIONS:
            self.assertIn(f"te_dg_sk_{p}", line)
            self.assertIn(f"te_dg_skr_{p}", line)
        for a in AREAS:
            self.assertIn(f"te_dg_sk_{a}", line)
            self.assertIn(f"te_dg_skf_{a}", line)


AREAS = ["letters", "science", "mechanics", "crafts", "commerce", "command"]


def _mix():
    """{profession: (level, {area: weight})} from the constants."""
    k = _constants()
    mix = {}
    for p in PROFESSIONS:
        mix[p] = (k[f"te_demog_k_sk_l_{p}"],
                  {a: k[f"te_demog_k_sk_w_{p}_{a}"] for a in AREAS if f"te_demog_k_sk_w_{p}_{a}" in k})
    return mix


class TestAreas(unittest.TestCase):
    def test_every_profession_has_a_level_and_weights_that_add_up_to_one(self):
        for p, (level, w) in _mix().items():
            self.assertGreater(level, 0, p)
            self.assertAlmostEqual(sum(w.values()), 1, msg=p)
            self.assertTrue(all(v > 0 for v in w.values()), p)

    def test_every_area_is_used(self):
        used = {a for _, w in _mix().values() for a in w}
        self.assertEqual(sorted(used), sorted(AREAS))

    def test_the_pair_calls_match_the_weights(self):
        text = EFFECTS.read_text(encoding="utf-8-sig")
        pairs = sorted((p, a) for p, (_, w) in _mix().items() for a in w)
        for call in ("te_demog_sk_pair_units", "te_demog_sk_pair_share"):
            self.assertEqual(sorted(re.findall(rf"{call} = \{{ P = (\w+) A = (\w+) \}}", text)), pairs, call)
        for call in ("te_demog_sk_area_init", "te_demog_sk_store_area", "te_demog_sk_country_area"):
            self.assertEqual(sorted(re.findall(rf"{call} = \{{ A = (\w+) \}}", text)), sorted(AREAS), call)


def _constants():
    values = _values()
    return {k: float(v[1]) for k, v in values.items()
            if k.startswith("te_demog_k_sk_") and isinstance(v[1], str)}


def update(h, t, used, mig=0.0, country=None, k=None, seed=None):
    """One area's yearly stock update as te_demog_sk_store_area does it (units per worker); h None is a state new to
    the stock, which starts at seed (the start year's) or else at the target t."""
    k = k or _constants()
    if h is None:
        h = t if seed is None else seed
    else:
        rate = k["te_demog_k_sk_turnover"] + (k["te_demog_k_sk_adult"] if t > h else 0)
        h += (t - h) * rate
        if mig > 0 and country is not None:
            h += (country - h) * mig
    return max(h, used)


def outsiders(h, w, prof, mix=None, fade=0.0, seeded=None):
    """Each profession's qualified outsiders before the floors, from the area stocks h (units per worker), the
    workforce w and, per profession, (its workforce, its training share): free units shared by demand (the workforce
    plus the trained share's people, blended from vanilla's seeded outsiders by the early floor's fade), as
    te_demog_sk_store_area, te_demog_sk_pair_share and te_demog_sk_out_prof do it."""
    mix = mix or _mix()
    out = dict.fromkeys(prof, 0.0)
    for a in AREAS:
        lw = {p: mix[p][0] * mix[p][1].get(a, 0) for p in prof}
        used = sum(lw[p] * prof[p][0] / w for p in prof)
        free = max(h.get(a, 0) - used, 0) * w
        dem = {p: prof[p][1] * w * (1 - fade) + (seeded or {}).get(p, 0) * fade + prof[p][0] for p in prof}
        den = max(sum(lw[p] * dem[p] for p in prof), 0.001)
        for p in prof:
            out[p] += free / den * dem[p] * mix[p][1].get(a, 0)
    return out


def targets(prof, w, mix=None):
    """Each area's target, the level x weight units the professions' training shares add up to."""
    mix = mix or _mix()
    return {a: sum(mix[p][0] * mix[p][1].get(a, 0) * prof[p][1] for p in prof) for a in AREAS}


class TestModel(unittest.TestCase):
    def test_the_start_year_gives_each_profession_vanillas_seed(self):
        """In 1836 the free units come from each profession's vanilla seed and go back by it: with few in the
        professions, each gets its own seed, not the clerks the scarce professions' seeds (in-game check 2026-12-21)."""
        mix = _mix()
        w = 100000
        prof = {"clerks": (1.0, 0.8), "bureaucrats": (1.0, 0.01), "academics": (1.0, 0.001), "officers": (1.0, 0.005)}
        seeded = {"clerks": 4600.0, "bureaucrats": 3400.0, "academics": 2100.0, "officers": 660.0}
        h = {a: sum(mix[p][0] * mix[p][1].get(a, 0) * (prof[p][0] + seeded[p]) / w for p in prof) for a in AREAS}
        out = outsiders(h, w, prof, fade=1.0, seeded=seeded)
        for p, v in seeded.items():
            self.assertAlmostEqual(out[p], v, delta=v * 0.01, msg=p)

    def test_seed_and_steps(self):
        self.assertAlmostEqual(update(None, 0.1, 0.01), 0.1)
        # the start year seeds at the base game's start, not at the target (Jake, 2026-12-21)
        self.assertAlmostEqual(update(None, 0.8, 0.01, seed=0.05), 0.05)
        # below the target, turnover and adults' training: 4.5% of the gap a year
        self.assertAlmostEqual(update(0.1, 0.2, 0.01), 0.1045)
        # above it, turnover only
        self.assertAlmostEqual(update(0.2, 0.1, 0.01), 0.1975)
        # never below the units its professions' workers use; units can pass 1
        self.assertAlmostEqual(update(0.01, 0.0, 0.05), 0.05)
        self.assertAlmostEqual(update(2.0, 2.0, 0.0), 2.0)

    def test_half_life_is_a_working_generation(self):
        """With the target gone, the stock halves in about 27 years (turnover only)."""
        h, years = 1.0, 0
        while h > 0.5:
            h, years = update(h, 0.0, 0.0), years + 1
        self.assertIn(years, range(26, 30))

    def test_one_profession_alone_gets_its_own_stock_back(self):
        """Engineers alone, at their target: what step 1's own stock gave, h x W minus their workforce."""
        prof = {"engineers": (100.0, 0.3)}
        h = targets(prof, 10000)
        out = outsiders(h, 10000, prof)
        self.assertAlmostEqual(out["engineers"], 0.3 * 10000 - 100)

    def test_shared_areas_are_not_counted_twice(self):
        """Engineers and machinists share Science and Mechanics: the free units they get add up to what is free."""
        prof = {"engineers": (100.0, 0.3), "machinists": (2000.0, 0.6)}
        w = 10000
        h = targets(prof, w)
        out = outsiders(h, w, prof)
        mix = _mix()
        units = sum(mix[p][0] * out[p] for p in prof)
        used = sum(mix[p][0] * prof[p][0] for p in prof)
        free = sum(h[a] for a in AREAS) * w - used
        self.assertAlmostEqual(units, free, delta=free * 1e-9)

    def test_a_raised_level_takes_from_new_hires(self):
        """The obsolescence rule: more units per worker already in the job leaves fewer free for outsiders."""
        prof = {"engineers": (1000.0, 0.3)}
        h = targets(prof, 10000)
        mix = _mix()
        before = outsiders(h, 10000, prof, mix)["engineers"]
        raised = dict(mix)
        raised["engineers"] = (mix["engineers"][0] * 1.5, mix["engineers"][1])
        self.assertLess(outsiders(h, 10000, prof, raised)["engineers"], before)


if __name__ == "__main__":
    unittest.main()
