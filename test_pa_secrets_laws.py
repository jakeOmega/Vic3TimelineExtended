"""Private Actors: how laws and institutions bear on firms' secrets and cartels (the owner, 2026-12-04: "Are secrets
more likely to come out with good intelligence ministries and/or good freedom of speech laws? We should make both yes.
Open government or freedom of information should increase it for regulators while state secrets should reduce it.
Privacy rights should reduce it somewhat. Less strict IP laws should weaken cartels."; private_actors.md § The Trust,
"Laws and institutions on secrets and cartels").

Pinned:

- the three script-only types (te_pa_secrets_modifier_types.txt) and their carriers, each figure on its law or
  institution alone (the court's pattern, pa5: "so you can see the effect from the institution"), each with a name and
  a description;
- the weak-IP carriers are the laboratory's set (te_pa_ip_no_edge);
- the reads: the firms' state term reads country_firm_secret_exposure_add; the captured regulator's roll alone reads
  country_captured_regulator_exposure_add, held to 0 to te_pa_expose_max; the cartel's ceiling reads
  country_cartel_ceiling_add after Regulated Utilities' cap, held to 0 to 100; evaluated from the script against a
  Python model, law by law;
- what the player reads: the cartel's ceiling hover names the term, the Help page names the ministry, the privacy laws
  and the Right to Information laws, and the guide's figures are the carriers'.

Run: .venv/bin/python -m pytest test_pa_secrets_laws.py -q
"""

import re
import unittest
from pathlib import Path

from test_pa_org import block, items, parse
from test_pa_osa import OsaEval, paradox_round

ROOT = Path(__file__).resolve().parent
TYPES = "common/modifier_type_definitions/te_pa_secrets_modifier_types.txt"
TRUST = "common/script_values/te_pa_trust_values.txt"
TECH_TRIGGERS = "common/scripted_triggers/te_pa_tech_triggers.txt"
LOC = "localization/english/te_miscellaneous_l_english.yml"
MOD_LOC = "localization/english/te_modifiers_l_english.yml"
GUIDE = "docs/player_guide/03-economy.md"

SECRETS, REGULATOR, CEILING = ("country_firm_secret_exposure_add", "country_captured_regulator_exposure_add",
                               "country_cartel_ceiling_add")
# Every carrier and its figure, first guesses (the owner's note; the institution's a level of investment).
CARRIERS = {
    SECRETS: {"institution_ministry_of_intelligence_and_security": 2, "law_moderate_data_privacy": -2,
              "law_strong_privacy_rights": -5},
    REGULATOR: {"law_freedom_of_information": 5, "law_open_government": 10, "law_state_secrets": -10},
    CEILING: {"law_no_ip_protection": -20, "law_creative_commons": -20, "law_open_source_innovation": -20},
}
EXPOSE_MAX = 50
SPEECH = {"law_outlawed_dissent": -6, "law_censorship": -3, "law_right_of_assembly": 0, "law_protected_speech": 5}
RIGHT_TO_INFORMATION = ("law_state_secrets", "law_informal_government_secrecy", "law_freedom_of_information",
                        "law_open_government")
INTELLECTUAL_PROPERTY = ("law_no_ip_protection", "law_creative_commons", "law_traditional_ip_protection",
                         "law_strict_ip_protection", "law_open_source_innovation", "law_state_intellectual_property")
PRIVACY = ("law_intrusive_surveillance", "law_minimal_privacy_protection", "law_moderate_data_privacy",
           "law_strong_privacy_rights")


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def code(source: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in source.splitlines())


def carriers(field: str) -> dict:
    """Each top-level entity in common/ whose body names the field, with its figure."""
    found = {}
    for path in sorted((ROOT / "common").rglob("*.txt")):
        if "modifier_type_definitions" in path.parts:
            continue
        source = code(path.read_text(encoding="utf-8-sig"))
        if field not in source:
            continue
        heads = [(m.start(), m.group(1)) for m in re.finditer(r"^([A-Za-z0-9_:]+) = \{", source, re.M)]
        for m in re.finditer(rf"\b{field} = (-?\d+(?:\.\d+)?)", source):
            owner = [name for at, name in heads if at < m.start()][-1]
            found[owner] = float(m.group(1))
    return found


def loc(rel: str) -> dict:
    return dict(re.findall(r'^ ([\w.]+):\d* "(.*)"', text(rel), re.M))


def law_sum(field: str, laws) -> float:
    return sum(v for k, v in CARRIERS[field].items() if k in laws)


class CarrierTest(unittest.TestCase):
    def test_the_types_are_script_only(self):
        types = parse(TYPES)
        self.assertEqual(set(types), set(CARRIERS))
        for name, (_op, body) in types.items():
            with self.subTest(type=name):
                flat = {k: v for k, _o, v in items(body)}
                self.assertEqual(flat["script_only"], "yes")
                self.assertEqual(flat["decimals"], "0")
                self.assertEqual({k: v for k, _o, v in items(flat["game_data"])}, {"ai_value": "0"})
        # a higher cartel ceiling is the state's loss: red when it rises, green when a law lowers it
        self.assertEqual({k: v for k, _o, v in items(types[CEILING][1])}["color"], "bad")

    def test_each_figure_sits_on_its_carrier_alone(self):
        for field, want in CARRIERS.items():
            with self.subTest(field=field):
                self.assertEqual(carriers(field), {k: float(v) for k, v in want.items()})

    def test_the_weak_ip_laws_are_the_laboratorys_set(self):
        no_edge = set(re.findall(r"law_type:(\w+)", block(TECH_TRIGGERS, "te_pa_ip_no_edge")))
        self.assertEqual(no_edge, set(CARRIERS[CEILING]))
        # the size is the laboratory's under the same laws
        lab = float(re.search(r"^te_pa_ceiling_lab_ip = (\d+)", text("common/script_values/te_pa_tech_values.txt"),
                              re.M).group(1))
        self.assertEqual(set(CARRIERS[CEILING].values()), {-lab})

    def test_every_carrier_exists(self):
        laws = set()
        for path in (ROOT / "common" / "laws").glob("*.txt"):
            laws |= set(re.findall(r"^(law_\w+) = \{", text(str(path.relative_to(ROOT))), re.M))
        named = set(RIGHT_TO_INFORMATION) | set(INTELLECTUAL_PROPERTY) | set(PRIVACY)
        self.assertEqual(sorted(named - laws), [])
        self.assertIn("institution_ministry_of_intelligence_and_security = {",
                      text("common/institutions/extra_institutions.txt"))

    def test_each_type_has_a_name_and_a_description(self):
        keys = loc(MOD_LOC)
        for field in CARRIERS:
            with self.subTest(field=field):
                self.assertIn(field, keys)
                self.assertIn(f"{field}_desc", keys)
        self.assertIn(f"{EXPOSE_MAX}%", keys[f"{REGULATOR}_desc"])
        self.assertIn(f"{EXPOSE_MAX}%", keys[f"{SECRETS}_desc"])


class ReadTest(unittest.TestCase):
    def test_the_reads(self):
        self.assertIn(f"add = modifier:{SECRETS}", code(block(TRUST, "te_pa_expose_state_value")))
        self.assertEqual(" ".join(code(block(TRUST, "te_pa_expose_reg_law_term")).split()),
                         f"value = 0 owner = {{ add = modifier:{REGULATOR} }}")
        self.assertEqual(" ".join(code(block(TRUST, "te_pa_cartel_ip_country")).split()), f"value = modifier:{CEILING}")
        # the regulator's term is its roll's alone: the cartel's and the shared chance never read it
        for name in ("te_pa_expose_chance_value", "te_pa_expose_cartel_value", "te_pa_expose_state_value",
                     "te_pa_expose_hook_value"):
            with self.subTest(value=name):
                self.assertNotIn("te_pa_expose_reg_law_term", block(TRUST, name))
                self.assertNotIn(REGULATOR, block(TRUST, name))
        self.assertEqual(int(re.search(r"^te_pa_expose_max = (\d+)", text(TRUST), re.M).group(1)), EXPOSE_MAX)

    def test_the_ip_term_comes_after_the_utilities_cap(self):
        ceiling = code(block(TRUST, "te_pa_cartel_ceiling_bare"))
        self.assertLess(ceiling.index("te_pa_cartel_ru_cap_now"), ceiling.index("add = te_pa_cartel_ip_term"))
        self.assertLess(ceiling.index("add = te_pa_cartel_ip_term"), ceiling.index("max = 100"))


def chance_env(laws, police=0, ha=0, intel=0, ji=None, push=0.0, hook=0.0) -> dict:
    env = {'"institution_investment_level(institution_police)"': police,
           '"institution_investment_level(institution_home_affairs)"': ha,
           f"modifier:{SECRETS}": law_sum(SECRETS, laws) + intel * CARRIERS[SECRETS][
               "institution_ministry_of_intelligence_and_security"],
           f"modifier:{REGULATOR}": law_sum(REGULATOR, laws),
           f"modifier:{CEILING}": law_sum(CEILING, laws),
           "te_pa_v_expose_push": push, "te_pa_expose_hook_value": hook}
    if ji is not None:
        env["var:te_judicial_independence"] = ji
    return env


def chance_model(laws, police=0, ha=0, intel=0, ji=None, push=0.0, hook=0.0) -> float:
    speech = next((v for k, v in SPEECH.items() if k in laws), 0)
    out = 10 + speech + police + 2 * ha + ((50 if ji is None else ji) - 50) * 0.1 + 2 * intel
    out += law_sum(SECRETS, laws) + push + hook
    return min(EXPOSE_MAX, max(0, out))


class ArithmeticTest(unittest.TestCase):
    """The script's values evaluated (test_pa_osa's evaluator) against the model, across the laws."""

    READINGS = (dict(), dict(police=3, ha=4, intel=3, ji=80), dict(intel=5, push=20, hook=30),
                dict(ji=10), dict(police=5, ha=5, intel=5, ji=100, push=20, hook=30))

    def test_the_shared_chance_and_the_regulators_roll(self):
        for speech in SPEECH:
            for privacy in PRIVACY:
                for rti in RIGHT_TO_INFORMATION:
                    laws = {speech, privacy, rti}
                    for r in self.READINGS:
                        ev = OsaEval(chance_env(laws, **r), laws)
                        with self.subTest(laws=sorted(laws), reading=r):
                            chance = chance_model(laws, **r)
                            self.assertAlmostEqual(ev.value("te_pa_expose_chance_value"), chance)
                            reg = max(0, paradox_round(min(EXPOSE_MAX, chance + law_sum(REGULATOR, laws))))
                            self.assertEqual(ev.value("te_pa_expose_reg_value"), reg)
                            self.assertEqual(ev.value("te_pa_audit_chance_value"), paradox_round(min(90, reg + 40)))

    def test_the_owners_directions(self):
        base = dict(police=2, ha=2, ji=50)

        def chance(laws, **kw):
            return OsaEval(chance_env(laws, **{**base, **kw}), laws).value("te_pa_expose_chance_value")

        def reg(laws):
            return OsaEval(chance_env(laws, **base), laws).value("te_pa_expose_reg_value")

        # a better intelligence ministry, freer speech: higher
        self.assertGreater(chance({"law_protected_speech"}, intel=3), chance({"law_protected_speech"}, intel=0))
        self.assertGreater(chance({"law_protected_speech"}), chance({"law_censorship"}))
        # privacy rights: lower, somewhat
        self.assertLess(chance({"law_strong_privacy_rights"}), chance({"law_moderate_data_privacy"}))
        self.assertLess(chance({"law_moderate_data_privacy"}), chance({"law_minimal_privacy_protection"}))
        self.assertEqual(chance({"law_intrusive_surveillance"}), chance({"law_minimal_privacy_protection"}))
        # the regulator: Open Government > Freedom of Information > informal secrecy > State Secrets
        order = [reg({law}) for law in ("law_open_government", "law_freedom_of_information",
                                        "law_informal_government_secrecy", "law_state_secrets")]
        self.assertEqual(order, sorted(order, reverse=True))
        self.assertEqual(len(set(order)), 4)

    def test_the_cartels_ceiling(self):
        for ip in INTELLECTUAL_PROPERTY:
            for power in (0.0, 0.3, 0.5, 0.8, 1.0):
                for capped, cap in ((False, 40), (True, 40), (True, 80)):
                    laws = {ip}
                    env = {**chance_env(laws), "te_pa_v_power": power, "te_pa_cartel_ru_capped": capped,
                           "te_pa_cartel_ru_cap_now": cap}
                    want = power * 100
                    if capped:
                        want = min(want, cap)
                    want = max(0, min(100, want + law_sum(CEILING, laws)))
                    with self.subTest(law=ip, power=power, capped=capped, cap=cap):
                        self.assertAlmostEqual(OsaEval(env, laws).value("te_pa_cartel_ceiling_bare"), want)


class DisplayTest(unittest.TestCase):
    def test_the_ceiling_hover_names_the_term(self):
        keys = loc(LOC)
        self.assertIn("'te_pa_ceil_cartel_ip_tt'", keys["te_pa_aw_ceil_cartel_tt"])
        self.assertIn("te_pa_cartel_ip_country", keys["te_pa_aw_ceil_cartel_tt"])
        self.assertIn("te_pa_cartel_ip_country", keys["te_pa_ceil_cartel_ip_tt"])

    def test_the_help_page_names_the_laws_and_the_ministry(self):
        holdings = loc(LOC)["te_pa_how_holdings"]
        for name in ("$institution_ministry_of_intelligence_and_security$", "$law_moderate_data_privacy$",
                     "$law_strong_privacy_rights$", "$law_freedom_of_information$", "$law_open_government$",
                     "$law_state_secrets$"):
            with self.subTest(name=name):
                self.assertIn(name, holdings)

    def test_the_organizations_hover_names_the_ministry(self):
        hover = loc(LOC)["te_pa_osa_expose_tt"]
        self.assertIn("te_pa_org_expose_intel", hover)
        self.assertIn("$institution_ministry_of_intelligence_and_security$", hover)

    def test_the_guides_figures_are_the_carriers(self):
        guide = " ".join(text(GUIDE).split())
        self.assertIn("20 lower under No IP Protection, Creative Commons or Open Source Innovation", guide)
        self.assertEqual(set(CARRIERS[CEILING].values()), {-20})
        self.assertIn("more often under Freedom of Information (5 points) and Open Government (10), less often under "
                      "State Secrets (10)", guide)
        self.assertEqual(CARRIERS[REGULATOR], {"law_freedom_of_information": 5, "law_open_government": 10,
                                               "law_state_secrets": -10})
        self.assertIn("Moderate Data Privacy and Strong Privacy Rights lower", guide)
        self.assertIn("Ministry of Intelligence and Security funding", guide)


if __name__ == "__main__":
    unittest.main()
