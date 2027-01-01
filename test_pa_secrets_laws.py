"""Private Actors: how laws and institutions bear on firms' secrets and cartels (the owner, 2026-12-04: "Are secrets
more likely to come out with good intelligence ministries and/or good freedom of speech laws? We should make both yes.
Open government or freedom of information should increase it for regulators while state secrets should reduce it.
Privacy rights should reduce it somewhat. Less strict IP laws should weaken cartels."; private_actors.md § The Trust,
"Laws and institutions on secrets and cartels"); and of the terms that already moved the two exposure chances by a
ladder in script, the owner, 2026-12-04: "ideally these should be shown (e.g. by new script only modifier types)", with
an organization's speech law turned to run as a firm's ("Is a free society, in this sense, harder to watch? That seems
like a privacy law thing").

Pinned:

- the four script-only types (te_pa_secrets_modifier_types.txt) and their carriers, each figure on its law or
  institution alone (the court's pattern, pa5: "so you can see the effect from the institution"), a vanilla one by
  INJECT on an entity the mod neither defines nor REPLACEs, each type with a name and a description;
- before and after: every carrier's figure is the ladder's it replaced (the firms' speech law, police and Home
  Affairs; an organization's police, internal security and privacy laws, Home Affairs and the ministry), but an
  organization's speech law, which is the firms';
- the weak-IP carriers are the laboratory's set (te_pa_ip_no_edge);
- the reads: the firms' state term reads country_firm_secret_exposure_add and the courts, and no law or institution
  level; an organization's reads country_org_exposure_add alone; the captured regulator's roll alone reads
  country_captured_regulator_exposure_add, held to 0 to te_pa_expose_max; the cartel's ceiling reads
  country_cartel_ceiling_add as a term of its breakdown (te_pa_ct_cartel_ip_value, U3's scheme) outside Regulated
  Utilities' cap, held to 0 to 100, the breakdown's terms adding up to it; evaluated from the script against a Python
  model written from the old ladders, law by law and level by level;
- what the player reads: the cartel's ceiling breakdown lists the term, the Help page names the ministry, the privacy laws
  and the Right to Information laws, the organization's hover gives the laws' sum and names the type and the
  institutions, and the guide's figures are the carriers'.

Run: .venv/bin/python -m pytest test_pa_secrets_laws.py -q
"""

import functools
import itertools
import re
import unittest
from pathlib import Path

import test_pa_osa as osa
from test_pa_org import block, items, parse
from test_pa_osa import OsaEval, paradox_round

ROOT = Path(__file__).resolve().parent
TYPES = "common/modifier_type_definitions/te_pa_secrets_modifier_types.txt"
TRUST = "common/script_values/te_pa_trust_values.txt"
TECH_TRIGGERS = "common/scripted_triggers/te_pa_tech_triggers.txt"
LOC = "localization/english/te_miscellaneous_l_english.yml"
MOD_LOC = "localization/english/te_modifiers_l_english.yml"
GUIDE = "docs/player_guide/03-economy.md"
OSA = "common/script_values/te_pa_osa_values.txt"

SECRETS, REGULATOR, CEILING, ORG = ("country_firm_secret_exposure_add", "country_captured_regulator_exposure_add",
                                    "country_cartel_ceiling_add", "country_org_exposure_add")
POLICE, HOME_AFFAIRS, INTEL = ("institution_police", "institution_home_affairs",
                               "institution_ministry_of_intelligence_and_security")
# The firms' ladder before the carriers (te_pa_trust_values.txt as of fe65174ea): the speech law, the police and Home
# Affairs a level of investment each.
SPEECH = {"law_outlawed_dissent": -6, "law_censorship": -3, "law_right_of_assembly": 0, "law_protected_speech": 5}
FIRM_PER_LEVEL = {POLICE: 1, HOME_AFFAIRS: 2}
# Every carrier and its figure, first guesses (the owner's notes; an institution's a level of investment). A law at 0
# carries no line.
CARRIERS = {
    SECRETS: {INTEL: 2, "law_moderate_data_privacy": -2, "law_strong_privacy_rights": -5,
              **{law: v for law, v in SPEECH.items() if v}, **FIRM_PER_LEVEL},
    REGULATOR: {"law_freedom_of_information": 5, "law_open_government": 10, "law_state_secrets": -10,
                # Rule of Experts III-V, the bloc leader's (te_regime_principles.txt, owner 2026-12-19)
                "principle_regime_technocratic_3": 2, "principle_regime_technocratic_4": 3,
                "principle_regime_technocratic_5": 5},
    CEILING: {"law_no_ip_protection": -20, "law_creative_commons": -20, "law_open_source_innovation": -20},
    ORG: {law: v for table in (osa.POLICE, osa.SECURITY, osa.SPEECH, osa.PRIVACY) for law, v in table.items()
          if law and v} | osa.ORG_PER_LEVEL | {
        # P5 of the play-test notes of 2026-12-03 (the owner's P-e, "As the table": surveillance finds networks): two
        # technologies, a first guess each; a technology counts as a law in force in the sums below
        "mass_surveillance": 5, "automated_surveillance": 5},
}
ORG_TECHS = ("mass_surveillance", "automated_surveillance")
INSTITUTIONS = (POLICE, HOME_AFFAIRS, INTEL)
EXPOSE_MAX = 50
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


@functools.lru_cache(maxsize=None)
def common_sources() -> tuple:
    """Every .txt under common/ but the type definitions, comments cut: (path, code)."""
    return tuple((path, code(path.read_text(encoding="utf-8-sig"))) for path in sorted((ROOT / "common").rglob("*.txt"))
                 if "modifier_type_definitions" not in path.parts)


@functools.lru_cache(maxsize=None)
def _carriers(field: str, injected: bool) -> tuple:
    found, by_inject = {}, {}
    for path, source in common_sources():
        if field not in source:
            continue
        heads = [(m.start(), m.group(1)) for m in re.finditer(r"^([A-Za-z0-9_:]+) = \{", source, re.M)]
        for m in re.finditer(rf"\b{field} = (-?\d+(?:\.\d+)?)", source):
            owner = [name for at, name in heads if at < m.start()][-1]
            name = owner.split(":", 1)[-1]
            found[name] = found.get(name, 0.0) + float(m.group(1))
            if owner.startswith("INJECT:"):
                by_inject.setdefault(name, []).append(str(path.relative_to(ROOT)))
    return tuple((by_inject if injected else found).items())


def carriers(field: str, injected: bool = False) -> dict:
    """Each top-level entity in common/ whose body names the field, with its figure (an INJECT under its target's
    name). With injected, the names carried by INJECT instead, each with its files."""
    return dict(_carriers(field, injected))


def loc(rel: str) -> dict:
    return dict(re.findall(r'^ ([\w.]+):\d* "(.*)"', text(rel), re.M))


def law_sum(field: str, laws, levels=None) -> float:
    """The country's sum of the field from CARRIERS: each law in force, each institution's figure a level."""
    levels = levels or {}
    return sum(v * levels.get(k, 0) if k in INSTITUTIONS else v * (k in laws) for k, v in CARRIERS[field].items())


def file_sum(field: str, laws, levels=None) -> float:
    """The same sum from the carriers as the files hold them, not from CARRIERS."""
    levels = levels or {}
    return sum(v * levels.get(k, 0) if k in INSTITUTIONS else v * (k in laws) for k, v in carriers(field).items())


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
        # Creative Commons opens copyright and leaves patents alone (the owner, 2026-12-16): a laboratory keeps its
        # edge there, but the law still weakens cartels ("Less strict IP laws should weaken cartels", 2026-12-04).
        self.assertEqual(no_edge, set(CARRIERS[CEILING]) - {"law_creative_commons"})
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
        # P5: vanilla's Mass Surveillance and the mod's Automated Surveillance
        import json
        vanilla = json.loads((ROOT / "vanilla_parsed" / "common" / "technologies.json").read_text(encoding="utf-8"))
        self.assertIn("mass_surveillance", vanilla)
        self.assertRegex(text("common/technology/technologies/era_9.txt"), r"(?m)^automated_surveillance = \{")

    def test_an_injected_carrier_is_vanillas_alone(self):
        # INJECT reaches only a vanilla entity the mod neither defines nor REPLACEs (scripting_best_practices.md,
        # "INJECT: silently fails on mod-only or REPLACEd entities"); one INJECT a field
        import json
        snap = ROOT / "vanilla_parsed" / "common"
        vanilla = set(json.loads((snap / "laws.json").read_text(encoding="utf-8"))) | set(
            json.loads((snap / "institutions.json").read_text(encoding="utf-8"))) | set(
            json.loads((snap / "technologies.json").read_text(encoding="utf-8")))
        mod = "\n".join(source for _path, source in common_sources())
        injected = {}
        for field in CARRIERS:
            for name, files in carriers(field, injected=True).items():
                injected[name] = files
                with self.subTest(field=field, entity=name):
                    self.assertEqual(len(files), 1, files)
        self.assertEqual(set(injected), {"law_outlawed_dissent", "law_censorship", "law_protected_speech",
                                         "law_no_police", "law_dedicated_police", "law_militarized_police",
                                         "law_secret_police", "law_shinsengumi", "law_third_section", "law_okhrana",
                                         "law_extraordinary_commission", "law_national_guard",
                                         "law_guaranteed_liberties", POLICE, HOME_AFFAIRS, "mass_surveillance"})
        for name in injected:
            with self.subTest(entity=name):
                self.assertIn(name, vanilla)
                self.assertNotRegex(mod, rf"(?m)^(?:REPLACE:|REPLACE_OR_CREATE:|TRY_REPLACE:)?{name} = \{{")

    def test_each_type_has_a_name_and_a_description(self):
        keys = loc(MOD_LOC)
        for field in CARRIERS:
            with self.subTest(field=field):
                self.assertIn(field, keys)
                self.assertIn(f"{field}_desc", keys)
        self.assertIn(f"{EXPOSE_MAX}%", keys[f"{REGULATOR}_desc"])
        self.assertIn(f"{EXPOSE_MAX}%", keys[f"{SECRETS}_desc"])
        self.assertIn("60%", keys[f"{ORG}_desc"])
        self.assertIn("plus 40", keys[f"{ORG}_desc"])


class BeforeAfterTest(unittest.TestCase):
    """The ladders' figures moved to their carriers unchanged, but an organization's speech law (the owner,
    2026-12-04), which is now the firms'."""

    def test_the_firms_carriers_are_the_old_ladder(self):
        got = carriers(SECRETS)
        for law, v in SPEECH.items():
            with self.subTest(law=law):
                self.assertEqual(got.get(law, 0.0), v)
        for inst, v in FIRM_PER_LEVEL.items():
            self.assertEqual(got[inst], v)
        self.assertEqual(SPEECH["law_right_of_assembly"], 0)     # the baseline: no line

    def test_an_organizations_carriers_are_the_design_but_speech(self):
        got = carriers(ORG)
        for table in (osa.POLICE, osa.SECURITY, osa.PRIVACY):
            for law, v in table.items():
                if law:
                    with self.subTest(law=law):
                        self.assertEqual(got.get(law, 0.0), v)
        self.assertEqual(got[HOME_AFFAIRS], 3)
        self.assertEqual(got[INTEL], 3)
        # the speech law: the firms' sizes, every step; the design's ran the other way
        for law in osa.DESIGN_SPEECH:
            with self.subTest(law=law):
                self.assertEqual(got.get(law, 0.0), carriers(SECRETS).get(law, 0.0))
                self.assertEqual(got.get(law, 0.0), osa.SPEECH[law])
                if law != "law_right_of_assembly":
                    self.assertEqual(osa.SPEECH[law] > 0, osa.DESIGN_SPEECH[law] < 0)

    def test_an_organizations_chance_before_and_after(self):
        # the script against the old ladder (the design's speech figures) moved by the speech law's change alone,
        # every law and level read from the files' carriers
        reads = (dict(), dict(ha=3, intel=2), dict(ha=5, intel=5, inquiry=True), dict(support=0.5, decree=True))
        for police, security, speech, privacy in itertools.product(osa.POLICE, osa.SECURITY, osa.SPEECH, osa.PRIVACY):
            laws = {x for x in (police, security, speech, privacy) if x}
            for r in reads:
                env = osa.expose_env(laws, **r)
                env[f"modifier:{ORG}"] = file_sum(ORG, laws, {HOME_AFFAIRS: r.get("ha", 0),
                                                             INTEL: r.get("intel", 0)})
                got = OsaEval(env, laws).value("te_pa_org_expose_value")
                old = (10 + osa.POLICE[police] + osa.SECURITY[security] + osa.DESIGN_SPEECH[speech]
                       + osa.PRIVACY[privacy] + 3 * r.get("ha", 0) + 3 * r.get("intel", 0) + 30 * r.get("inquiry", 0)
                       + 10 * r.get("decree", 0) - 30 * r.get("support", 0))
                new = old - osa.DESIGN_SPEECH[speech] + SPEECH[speech]
                with self.subTest(laws=sorted(laws), reading=r):
                    self.assertEqual(got, paradox_round(min(60, max(0, new))))


class ReadTest(unittest.TestCase):
    def test_the_reads(self):
        state = code(block(TRUST, "te_pa_expose_state_value"))
        self.assertIn(f"add = modifier:{SECRETS}", state)
        self.assertIn("te_pa_v_judicial_independence", state)       # the courts: a variable, still a term
        for gone in ("has_law", "institution_investment_level"):
            self.assertNotIn(gone, state)
        self.assertEqual(" ".join(code(block(OSA, "te_pa_osa_expose_laws")).split()), f"value = modifier:{ORG}")
        self.assertIn("add = te_pa_osa_expose_laws", code(block(OSA, "te_pa_org_expose_value")))
        self.assertEqual(" ".join(code(block(TRUST, "te_pa_expose_reg_law_term")).split()),
                         f"value = 0 owner = {{ add = modifier:{REGULATOR} }}")
        self.assertEqual(" ".join(code(block(TRUST, "te_pa_ct_cartel_ip_value")).split()),
                         f"value = 0 owner = {{ add = modifier:{CEILING} }}")
        # the regulator's term is its roll's alone: the cartel's and the shared chance never read it
        for name in ("te_pa_expose_chance_value", "te_pa_expose_cartel_value", "te_pa_expose_state_value",
                     "te_pa_expose_hook_value"):
            with self.subTest(value=name):
                self.assertNotIn("te_pa_expose_reg_law_term", block(TRUST, name))
                self.assertNotIn(REGULATOR, block(TRUST, name))
        self.assertEqual(int(re.search(r"^te_pa_expose_max = (\d+)", text(TRUST), re.M).group(1)), EXPOSE_MAX)

    def test_the_ip_term_is_a_ceiling_term(self):
        # U3's four pieces (test_private_actors_ceiling_terms.py): the value, its add in the raw sum, its list line,
        # its hover line. Regulated Utilities' cap and its term went on 2026-12-16 (every cartel illegal under it).
        raw = code(block(TRUST, "te_pa_ct_cartel_raw"))
        self.assertIn("add = te_pa_ct_cartel_ip_value", raw)
        self.assertNotIn("te_pa_ct_cartel_ru_value", raw)
        terms = block("common/scripted_effects/te_pa_strength_effects.txt", "te_pa_ct_terms_cartel")
        self.assertNotIn("T = ru }", terms)
        self.assertLess(terms.index("T = power }"), terms.index("T = ip }"))
        self.assertLess(terms.index("T = ip }"), terms.index("T = held }"))


def chance_env(laws, police=0, ha=0, intel=0, ji=None, push=0.0, hook=0.0) -> dict:
    # the country's sum from the files' carriers; the script reads no law and no level itself (an unmodeled reading
    # fails the evaluator)
    env = {f"modifier:{SECRETS}": file_sum(SECRETS, laws, {POLICE: police, HOME_AFFAIRS: ha, INTEL: intel}),
           f"modifier:{REGULATOR}": law_sum(REGULATOR, laws),
           f"modifier:{CEILING}": law_sum(CEILING, laws),
           "te_pa_v_expose_push": push, "te_pa_expose_hook_value": hook}
    if ji is not None:
        env["var:te_judicial_independence"] = ji
    return env


def chance_model(laws, police=0, ha=0, intel=0, ji=None, push=0.0, hook=0.0) -> float:
    # the old ladder (speech, 1 a level of police, 2 of Home Affairs, the courts) and the first commit's carriers (the
    # ministry's 2 a level, the privacy laws)
    speech = next((v for k, v in SPEECH.items() if k in laws), 0)
    out = 10 + speech + police + 2 * ha + ((50 if ji is None else ji) - 50) * 0.1 + 2 * intel
    out += -2 * ("law_moderate_data_privacy" in laws) - 5 * ("law_strong_privacy_rights" in laws) + push + hook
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
        self.assertGreater(chance({"law_protected_speech"}), chance({"law_right_of_assembly"}))
        self.assertGreater(chance({"law_right_of_assembly"}), chance({"law_censorship"}))
        self.assertGreater(chance({"law_censorship"}), chance({"law_outlawed_dissent"}))
        # privacy rights: lower, somewhat
        self.assertLess(chance({"law_strong_privacy_rights"}), chance({"law_moderate_data_privacy"}))
        self.assertLess(chance({"law_moderate_data_privacy"}), chance({"law_minimal_privacy_protection"}))
        self.assertEqual(chance({"law_intrusive_surveillance"}), chance({"law_minimal_privacy_protection"}))
        # the regulator: Open Government > Freedom of Information > informal secrecy > State Secrets
        order = [reg({law}) for law in ("law_open_government", "law_freedom_of_information",
                                        "law_informal_government_secrecy", "law_state_secrets")]
        self.assertEqual(order, sorted(order, reverse=True))
        self.assertEqual(len(set(order)), 4)

    def test_an_organizations_directions(self):
        def chance(laws, **kw):
            laws = set(laws) | {"law_local_police", "law_no_home_affairs"}
            return OsaEval(osa.expose_env(laws, **kw), laws).value("te_pa_org_expose_value")

        # freer speech: higher, as for a firm (the owner, 2026-12-04)
        ladder = [chance({law}) for law in ("law_outlawed_dissent", "law_censorship", "law_right_of_assembly",
                                            "law_protected_speech")]
        self.assertEqual(ladder, sorted(ladder))
        self.assertEqual(len(set(ladder)), 4)
        # how hard a society is to watch: the privacy law's
        self.assertLess(chance({"law_strong_privacy_rights"}), chance({"law_moderate_data_privacy"}))
        self.assertGreater(chance({"law_intrusive_surveillance"}), chance({"law_moderate_data_privacy"}))
        self.assertGreater(chance(set(), intel=3), chance(set(), intel=0))

    def test_the_cartels_ceiling(self):
        for ip in INTELLECTUAL_PROPERTY:
            # the posture's term: 0 Tolerated, +20 Favored (a cartel takes none of it), -20 Restrained (the owner,
            # 2026-12-19)
            for power, post in [(x, 0) for x in (0.0, 0.3, 0.5, 0.8, 1.0)] + [(0.8, 20), (0.8, -20), (0.1, -20)]:
                laws = {ip}
                env = {**chance_env(laws), "te_pa_v_power": power, "te_pa_ceiling_posture_term": post}
                ev = OsaEval(env, laws)
                want = max(0, min(100, power * 100 + law_sum(CEILING, laws) + min(post, 0)))
                with self.subTest(law=ip, power=power, posture=post):
                    self.assertAlmostEqual(ev.value("te_pa_cartel_ceiling_bare"), want)
                    # the breakdown's terms add up to it: Market Power, the IP law's, the posture's, the bounds'
                    terms = [ev.value(f"te_pa_ct_cartel_{t}_value") for t in ("power", "ip", "posture", "held")]
                    self.assertAlmostEqual(sum(terms), want)
                    self.assertEqual(terms[1], law_sum(CEILING, laws))


class DisplayTest(unittest.TestCase):
    def test_the_ceiling_breakdown_lists_the_term(self):
        keys = loc(LOC)
        hover = keys["te_pa_aw_ceil_cartel_tt"]
        self.assertIn("'te_pa_ct_cartel_ip'", hover)
        self.assertNotIn("'te_pa_ct_cartel_ru'", hover)
        self.assertLess(hover.index("'te_pa_ct_cartel_power'"), hover.index("'te_pa_ct_cartel_ip'"))
        self.assertLess(hover.index("'te_pa_ct_cartel_ip'"), hover.index("'te_pa_ct_cartel_held'"))
        self.assertIn("te_pa_r_ct_cartel_ip", keys["te_pa_ct_cartel_ip"])
        self.assertIn("$lawgroup_intellectual_property$", keys["te_pa_ct_cartel_ip"])
        self.assertNotIn("te_pa_ceil_cartel_ip_tt", keys)

    def test_the_help_page_names_the_laws_and_the_ministry(self):
        holdings = loc(LOC)["te_pa_how_holdings"]
        for name in ("$institution_ministry_of_intelligence_and_security$", "$law_moderate_data_privacy$",
                     "$law_strong_privacy_rights$", "$law_freedom_of_information$", "$law_open_government$",
                     "$law_state_secrets$"):
            with self.subTest(name=name):
                self.assertIn(name, holdings)

    def test_the_organizations_hover_gives_the_laws_sum(self):
        hover = loc(LOC)["te_pa_osa_expose_tt"]
        self.assertIn("ScriptValue('te_pa_osa_expose_laws')|+0]", hover)
        for name in (f"${ORG}$", "$institution_home_affairs$",
                     "GetCustom('te_institution_name_ministry_of_intelligence_and_security')",
                     *(f"${tech}$" for tech in ORG_TECHS)):
            self.assertIn(name, hover)
        # each value it reads exists
        osa_values = set(parse(OSA))
        for name in re.findall(r"ScriptValue\('(\w+)'\)", hover):
            with self.subTest(value=name):
                self.assertIn(name, osa_values)

    def test_the_guides_figures_are_the_carriers(self):
        guide = " ".join(text(GUIDE).split())
        self.assertIn("20 lower under Minimal IP Protection, Creative Commons or Open Source Innovation", guide)
        self.assertEqual(set(CARRIERS[CEILING].values()), {-20})
        self.assertIn("more often under Freedom of Information (5 points) and Open Government (10), and for the leader "
                      "of a bloc with Rule of Experts III to V (2 to 5), less often under State Secrets (10)", guide)
        self.assertEqual({k: v for k, v in CARRIERS[REGULATOR].items() if k.startswith("law_")},
                         {"law_freedom_of_information": 5, "law_open_government": 10, "law_state_secrets": -10})
        self.assertEqual({v for k, v in CARRIERS[REGULATOR].items() if k.startswith("principle_")}, {2, 3, 5})
        self.assertIn("Moderate Data Privacy and Strong Privacy Rights lower", guide)
        self.assertIn("Ministry of Intelligence and Security funding", guide)


if __name__ == "__main__":
    unittest.main()
