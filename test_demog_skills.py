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
        for call in ("te_demog_sk_init_prof", "te_demog_sk_pop_prof", "te_demog_sk_store_prof", "te_demog_sk_country_prof"):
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
        body = text[text.index("\nte_demog_sk_store_prof = {"):]
        body = body[:body.index("\n}\n")]
        first = body.index("te_demog_year <= te_demog_k_sk_fade_start")
        self.assertLess(first, body.index("set_local_variable = { name = te_sk_h value = local_var:te_sk_t }"))
        self.assertIn("value = local_var:te_sk_wf_$P$ add = local_var:te_sk_v_$P$", body)

    def test_the_log_line_names_every_profession(self):
        line = re.search(r'debug_log = "(TE_INFO demog_skills[^"]*)"', EFFECTS.read_text(encoding="utf-8-sig")).group(1)
        for p in PROFESSIONS:
            self.assertIn(f"te_dg_sk_{p}", line)
            self.assertIn(f"te_dg_skr_{p}", line)


def _constants():
    values = _values()
    return {k: float(v[1]) for k, v in values.items()
            if k.startswith("te_demog_k_sk_") and isinstance(v[1], str)}


def update(h, t, emp_share, mig=0.0, country=None, k=None, seed=None):
    """The yearly stock update as te_demog_sk_store_prof does it; h None is a state new to the stock, which starts at
    seed (the start year's: the profession's share plus vanilla's seeded outsiders) or else at t."""
    k = k or _constants()
    if h is None:
        h = t if seed is None else seed
    else:
        rate = k["te_demog_k_sk_turnover"] + (k["te_demog_k_sk_adult"] if t > h else 0)
        h += (t - h) * rate
        if mig > 0 and country is not None:
            h += (country - h) * mig
    return max(min(h, 1), emp_share)


def outsiders(h, w, wf, emp, v, year, k=None):
    k = k or _constants()
    fade = min(max((k["te_demog_k_sk_fade_end"] - year)
                   / (k["te_demog_k_sk_fade_end"] - k["te_demog_k_sk_fade_start"]), 0), 1)
    return max(h * w - wf, emp * k["te_demog_k_sk_floor"], v * fade)


class TestModel(unittest.TestCase):
    def test_seed_and_steps(self):
        self.assertAlmostEqual(update(None, 0.1, 0.01), 0.1)
        # the start year seeds at the base game's start, not at the training share (Jake, 2026-12-21)
        self.assertAlmostEqual(update(None, 0.8, 0.01, seed=0.05), 0.05)
        # below the training share, turnover and adults' training: 4.5% of the gap a year
        self.assertAlmostEqual(update(0.1, 0.2, 0.01), 0.1045)
        # above it, turnover only
        self.assertAlmostEqual(update(0.2, 0.1, 0.01), 0.1975)
        # never below the profession's own share, never above 1
        self.assertAlmostEqual(update(0.01, 0.0, 0.05), 0.05)
        self.assertAlmostEqual(update(1.0, 1.0, 0.0), 1.0)

    def test_half_life_is_a_working_generation(self):
        """With the training share gone, the stock halves in about 27 years (turnover only)."""
        h, years = 1.0, 0
        while h > 0.5:
            h, years = update(h, 0.0, 0.0), years + 1
        self.assertIn(years, range(26, 30))

    def test_outsider_floors(self):
        # 1836: vanilla's seed share of the outsiders holds the floor
        self.assertAlmostEqual(outsiders(0.001, 1000, 1, 1, 50, 1836), 50)
        self.assertAlmostEqual(outsiders(0.001, 1000, 1, 1, 50, 1868), 25)
        # from 1900 only the stock and a twentieth of the employed
        self.assertAlmostEqual(outsiders(0.001, 1000, 1, 100, 50, 1900), 5)
        self.assertAlmostEqual(outsiders(0.1, 1000, 10, 10, 50, 1950), 90)


if __name__ == "__main__":
    unittest.main()
