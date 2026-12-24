"""Demographics phase 3: the event wave (docs/superpowers/specs/2026-10-08-demographics-design.md §9).

Static checks on the ten events (art, loc, AI weights, no trigger of their own, the harm menus' shape), the dispatcher's
wiring, the thresholds pinned to scripts/analysis/demographics_wave.py, the share past the old-age threshold run through
test_demographics_registry's _Engine against its Python twin, the self-check's measure lines, and the fit's bands on the
model (demographics_wave.report without saves).
"""

import contextlib
import io
import json
import random
import re
import sys
import unittest

from test_demographics_registry import ROOT, _Engine, _parse_script, _raw_blocks, _text

sys.path.insert(0, str(ROOT / "scripts" / "analysis"))
import demographics_params as P  # noqa: E402
import demographics_wave as DW  # noqa: E402

EVENTS = ROOT / "events" / "te_demog_wave_events.txt"
CONSOLE = ROOT / "events" / "te_debug_demog_events.txt"
VALUES = ROOT / "common" / "script_values" / "te_demog_wave_values.txt"
TRIGGERS = ROOT / "common" / "scripted_triggers" / "te_demog_wave_triggers.txt"
EFFECTS = ROOT / "common" / "scripted_effects" / "te_demog_wave_effects.txt"
MODIFIERS = ROOT / "common" / "static_modifiers" / "te_demog_wave_modifiers.txt"
MEASURE_MODIFIERS = ROOT / "common" / "static_modifiers" / "te_demog_measure_modifiers.txt"
ON_ACTIONS = ROOT / "common" / "on_actions" / "te_demog_on_actions.txt"
TYPES_FILE = ROOT / "common" / "modifier_type_definitions" / "demographics_modifier_types.txt"
LOC_EVENTS = ROOT / "localization" / "english" / "te_events_l_english.yml"
LOC_MISC = ROOT / "localization" / "english" / "te_miscellaneous_l_english.yml"
ENGINE_MODIFIERS = ROOT / "docs" / "engine" / "modifiers_summary.txt"

# The thresholds: te_demog_wave_values.txt's constant -> demographics_wave's.
THRESHOLDS = {
    "te_demog_wave_k_dividend_ref": DW.DIVIDEND_REF, "te_demog_wave_k_dividend_bar": DW.DIVIDEND_BAR,
    "te_demog_wave_k_greying_pensioners": DW.GREYING_PENSIONERS, "te_demog_wave_k_greying_old": DW.GREYING_OLD,
    "te_demog_wave_k_youth_share": DW.YOUTH_SHARE, "te_demog_wave_k_youth_unemployment": DW.YOUTH_UNEMPLOYMENT,
    "te_demog_wave_k_girls_srb": DW.GIRLS_SRB, "te_demog_wave_k_branches": DW.BRANCHES,
    "te_demog_wave_k_villages_farm": DW.VILLAGES_FARM, "te_demog_wave_k_villages_median": DW.VILLAGES_MEDIAN,
    "te_demog_wave_k_villages_shrink": DW.VILLAGES_SHRINK, "te_demog_wave_k_crowding": DW.CROWDING,
    "te_demog_wave_k_lost_share": DW.LOST_SHARE, "te_demog_wave_k_war_men": DW.WAR_MEN,
    "te_demog_wave_k_boom_years": DW.BOOM_YEARS, "te_demog_wave_k_boom_dead": DW.BOOM_DEAD,
}
# The dispatcher's yearly events, in its order, and the war tracker's two.
YEARLY = [("immortal", 10), ("greying", 4), ("youth", 5), ("girls", 6), ("branches", 7), ("villages", 8),
          ("overspill", 9), ("dividend", 1)]
MONTHLY = [("lost", 3), ("boom", 2)]
HARM_MENUS = (3, 8)
# The options that put a census type on a timed country modifier, with the self-check's code and the line it expects.
CENSUS_LINE_OPTIONS = {("6", "a"): ("te_demog_wave_srb_ban", 1, "state_sex_ratio_at_birth_add"),
                       ("6", "b"): ("te_demog_wave_srb_daughters", 1, "state_sex_ratio_at_birth_add"),
                       ("10", "a"): ("te_demog_wave_immortal_licences", 2, "state_desired_fertility_mult"),
                       ("10", "c"): ("te_demog_wave_immortal_heirs", 2, "state_desired_fertility_mult")}


def _events(path=EVENTS):
    """{number: parsed body} of the wave's events."""
    blocks = _raw_blocks([path])
    return {k.split(".")[1]: _parse_script(v) for k, v in blocks.items() if k.startswith("te_demog_wave.")}


def _loc(path):
    out = {}
    for line in _text(path).split("\n"):
        m = re.match(r'^ ([\w.]+):0 "(.*)"\s*(#.*)?$', line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def _walk(items):
    """Every (key, value) in a parsed block, depth first."""
    for key, _op, value in items:
        yield key, value
        if isinstance(value, list):
            yield from _walk(value)


def _option_names(opt):
    """An option's loc keys: its name, or each text of a name chosen by trigger (`name = { trigger text }`)."""
    names = [v for k, _, v in opt if k == "name"]
    return [n if isinstance(n, str) else dict((a, b) for a, _, b in n)["text"] for n in names]


def _option_letter(opt):
    return _option_names(opt)[0].split(".")[2].replace("_opt", "")


def _modifiers():
    return {k: _parse_script(v) for k, v in _raw_blocks([MODIFIERS]).items()}


def _census_types():
    return set(re.findall(r"^(\w+) = \{", re.sub(r"#[^\n]*", "", _text(TYPES_FILE)), re.M))


class TestThresholds(unittest.TestCase):
    def test_each_threshold_is_pinned_to_the_harness(self):
        values = _raw_blocks([VALUES])
        for name, want in THRESHOLDS.items():
            with self.subTest(name=name):
                got = float(re.search(r"value = (\S+)", values[name]).group(1))
                self.assertAlmostEqual(got, want, places=6)

    def test_the_dividends_bar_is_its_reference_raised_by_a_tenth(self):
        self.assertAlmostEqual(DW.DIVIDEND_BAR, round(DW.DIVIDEND_REF * DW.DIVIDEND_RISE, 3), places=6)

    def test_the_youth_unemployment_is_half_the_youth_bulges_full(self):
        self.assertAlmostEqual(DW.YOUTH_UNEMPLOYMENT, P.YOUTH_UNEMPLOYMENT_FULL / 2, places=6)


class TestOldPastShare(unittest.TestCase):
    """te_demog_wave_old_past_share (the script) against demographics_wave.old_past_share (its twin)."""

    def engine(self, women, men, old_age):
        eng = _Engine({})
        eng.values.update(_raw_blocks([VALUES]))
        for b in range(P.BANDS):
            eng.vars[f"te_dg_cbf{b}"], eng.vars[f"te_dg_cbm{b}"] = women[b], men[b]
        eng.vars["te_dg_old_age"] = old_age
        return eng

    def test_the_script_matches_its_twin(self):
        rng = random.Random(9)
        for _ in range(40):
            women = [rng.uniform(1e3, 1e6) for _ in range(P.BANDS)]
            men = [rng.uniform(1e3, 1e6) for _ in range(P.BANDS)]
            old_age = rng.uniform(40, 90)
            eng = self.engine(women, men, old_age)
            got = eng.value(eng._tree(eng.values, "te_demog_wave_old_past_share"))
            self.assertAlmostEqual(got, DW.old_past_share(women, men, old_age), places=9)

    def test_a_threshold_on_a_band_edge_counts_whole_bands(self):
        women = [100.0] * P.BANDS
        men = [100.0] * P.BANDS
        # old age from 65: bands 13 (65-69) to 17 (85+), five of eighteen
        self.assertAlmostEqual(DW.old_past_share(women, men, 65.0), 5 / 18, places=9)
        # from 67.5: half of 65-69 and the four above
        self.assertAlmostEqual(DW.old_past_share(women, men, 67.5), 4.5 / 18, places=9)

    def test_the_greying_reads_pensioners_under_old_age_pension(self):
        women, men = [100.0] * P.BANDS, [100.0] * P.BANDS
        eng = self.engine(women, men, 65.0)
        eng.vars["te_dg_pensioners"] = 0.31
        eng.trigger_fixtures["te_demog_has_pension_law"] = True
        self.assertAlmostEqual(eng.value(eng._tree(eng.values, "te_demog_wave_greying_share")), 0.31)
        self.assertAlmostEqual(eng.value(eng._tree(eng.values, "te_demog_wave_greying_bar")), DW.GREYING_PENSIONERS)
        eng.trigger_fixtures["te_demog_has_pension_law"] = False
        self.assertAlmostEqual(eng.value(eng._tree(eng.values, "te_demog_wave_greying_share")), 5 / 18)
        self.assertAlmostEqual(eng.value(eng._tree(eng.values, "te_demog_wave_greying_bar")), DW.GREYING_OLD)


class TestEvents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = _events()
        cls.loc = _loc(LOC_EVENTS)
        cls.misc = _loc(LOC_MISC)
        cls.mods = _modifiers()

    def test_eleven_events(self):
        self.assertEqual(sorted(self.events, key=int), [str(n) for n in range(1, 12)])

    def test_each_has_art_and_no_trigger_of_its_own(self):
        for n, body in self.events.items():
            with self.subTest(event=n):
                keys = [k for k, _, _ in body]
                self.assertIn("event_image", keys)
                # a trigger would be evaluated on trigger_event and block the console's test firing
                self.assertNotIn("trigger", keys)
                self.assertNotIn("hidden", keys)

    def test_titles_descriptions_flavor_and_options_have_loc(self):
        for n, body in self.events.items():
            with self.subTest(event=n):
                for key in ("title", "flavor"):
                    self.assertIn(dict((k, v) for k, _, v in body)[key], self.loc)
                descs = [v for k, v in _walk(body) if k == "desc" and isinstance(v, str)]
                self.assertTrue(descs)
                for d in descs:
                    self.assertIn(d, self.loc)
                for k, _, opt in body:
                    if k == "option":
                        for name in _option_names(opt):
                            self.assertIn(name, self.loc)

    def test_each_option_has_an_ai_weight_and_one_default(self):
        for n, body in self.events.items():
            options = [opt for k, _, opt in body if k == "option"]
            with self.subTest(event=n):
                self.assertGreaterEqual(len(options), 2)
                for opt in options:
                    self.assertIn("ai_chance", [k for k, _, _ in opt])
                defaults = [opt for opt in options if ("default_option", "=", "yes") in opt]
                self.assertEqual(len(defaults), 1)
                # the default never hides: auto-resolving at the event's duration needs it offered
                self.assertNotIn("trigger", [k for k, _, _ in defaults[0]])

    def test_every_modifier_is_granted_in_an_option_and_exists(self):
        granted = set()
        for body in self.events.values():
            for k, _, opt in body:
                if k != "option":
                    continue
                for key, value in _walk(opt):
                    if key == "add_modifier" and isinstance(value, list):
                        granted.add(dict((a, b) for a, _, b in value)["name"])
        ours = {g for g in granted if g.startswith("te_demog_wave_")}
        self.assertEqual(ours, set(self.mods), "a wave modifier no option grants, or one granted but not defined")

    def test_every_modifier_field_is_an_engine_or_mod_type_and_has_loc(self):
        engine = {line.split("|")[1] for line in _text(ENGINE_MODIFIERS).split("\n") if line.count("|") >= 2}
        mod_types = set()
        for path in (ROOT / "common" / "modifier_type_definitions").glob("*.txt"):
            mod_types |= set(re.findall(r"^(\w+) = \{", re.sub(r"#[^\n]*", "", _text(path)), re.M))
        for name, fields in self.mods.items():
            with self.subTest(modifier=name):
                self.assertIn(name, self.misc)
                self.assertIn(name + "_desc", self.misc)
                for key, _, _ in fields:
                    if key == "icon":
                        continue
                    self.assertTrue(key in engine or key in mod_types, key)

    def test_a_census_line_never_stands_alone(self):
        # a release comments the census's types out (comment_out_census_inputs.py rule 1): each such modifier keeps a line
        census = _census_types()
        for name, fields in self.mods.items():
            lines = [k for k, _, _ in fields if k != "icon"]
            if any(k in census for k in lines):
                with self.subTest(modifier=name):
                    self.assertTrue([k for k in lines if k not in census])

    def test_the_harm_menus_have_no_upside(self):
        # the catastrophe events' shape: every option delivers harms, none a positive field
        vanilla = json.loads((ROOT / "vanilla_parsed" / "common" / "modifier_types.json").read_text())

        def color(field):
            if re.match(r"interest_group_ig_\w+_approval_add$", field):
                return "good"
            entry = vanilla.get(field)
            return entry[1].get("color", ["=", "neutral"])[1] if entry else "neutral"

        for n in HARM_MENUS:
            for k, _, opt in self.events[str(n)]:
                if k != "option":
                    continue
                for key, value in _walk(opt):
                    if key != "add_modifier" or not isinstance(value, list):
                        continue
                    name = dict((a, b) for a, _, b in value)["name"]
                    if name == "te_demog_wave_villages_revival":
                        continue  # the Village Revival's visitors: the one gain, paid for in money
                    for field, _, v in self.mods[name]:
                        if field == "icon":
                            continue
                        c = color(field)
                        sign = float(v)
                        with self.subTest(event=n, modifier=name, field=field):
                            self.assertFalse((c == "good" and sign > 0) or (c == "bad" and sign < 0))

    def test_each_harm_menu_option_spares_a_different_harm(self):
        harms = {"3": {"te_demog_wave_lost_mourning", "te_demog_wave_lost_workbenches", "te_demog_wave_lost_widows"},
                 "8": {"te_demog_wave_villages_fields", "te_demog_wave_villages_services", "te_demog_wave_villages_alone"}}
        for n, menu in harms.items():
            spared = []
            for k, _, opt in self.events[n]:
                if k != "option":
                    continue
                got = {dict((a, b) for a, _, b in v)["name"] for key, v in _walk(opt)
                       if key == "add_modifier" and isinstance(v, list)} & menu
                self.assertEqual(len(got), 2, (n, got))
                spared.append(menu - got)
            with self.subTest(event=n):
                self.assertEqual(len({frozenset(s) for s in spared}), 3)

    def test_the_census_line_options_arm_the_self_check_with_their_line(self):
        for (n, letter), (mod, code, field) in CENSUS_LINE_OPTIONS.items():
            opt = next(o for k, _, o in self.events[n] if k == "option" and _option_letter(o) == letter)
            calls = [v for k, v in _walk(opt) if k == "te_debug_demog_wave_selfcheck_start"]
            self.assertEqual(len(calls), 1, (n, letter))
            args = dict((a, b) for a, _, b in calls[0])
            line = float(dict((a, b) for a, _, b in self.mods[mod])[field])
            with self.subTest(event=n, option=letter):
                self.assertEqual(int(args["CODE"]), code)
                self.assertAlmostEqual(float(args["EXPECTED"]), line)

    def test_the_self_checks_measure_lines_are_the_measures(self):
        block = _raw_blocks([VALUES])["te_demog_wave_chk_measure_lines_srb"]
        measures = {k: _parse_script(v) for k, v in _raw_blocks([MEASURE_MODIFIERS]).items()}
        for mod in ("te_demog_ms_birth_limit", "te_demog_ms_birth_limit_one"):
            want = float(dict((a, b) for a, _, b in measures[mod])["state_sex_ratio_at_birth_add"])
            with self.subTest(modifier=mod):
                m = re.search(rf"has_modifier = {mod} \}}\s*add = (\S+)", block)
                self.assertIsNotNone(m, mod)
                self.assertAlmostEqual(float(m.group(1)), want)


class TestWiring(unittest.TestCase):
    def test_the_yearly_dispatcher_names_each_event_whole(self):
        block = _raw_blocks([ON_ACTIONS])["te_demog_country_yearly_on_action"]
        # each event's try, or (the first, at most once a game) its try written out: its condition, then its event
        tries = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(
            r"te_demog_wave_try = \{ EV = (\w+) EVENT = te_demog_wave\.(\d+) \}", block)]
        once = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(
            r"te_demog_wave_cond_(\w+) = yes\s*\}\s*set_local_variable = \{ name = te_dg_wv_fired value = 1 \}"
            r"[^}]*\}\s*trigger_event = \{ id = te_demog_wave\.(\d+) \}", block)]
        self.assertEqual([(ev, int(n)) for _, ev, n in sorted(tries + once)], YEARLY)

    def test_the_war_tracker_fires_its_two(self):
        block = _raw_blocks([EFFECTS])["te_demog_wave_war_monthly"]
        for ev, n in MONTHLY:
            with self.subTest(event=ev):
                self.assertIn(f"te_demog_wave_cond_{ev} = yes", block)
                self.assertIn(f"trigger_event = {{ id = te_demog_wave.{n} }}", block)

    def test_each_event_has_its_condition(self):
        triggers = _raw_blocks([TRIGGERS])
        for ev, _n in YEARLY + MONTHLY:
            with self.subTest(event=ev):
                self.assertIn(f"te_demog_wave_cond_{ev}", triggers)

    def test_the_wave_runs_under_full_only(self):
        self.assertIn("te_demog_effects_run = yes", _raw_blocks([TRIGGERS])["te_demog_wave_runs"])
        blocks = {**_raw_blocks([EFFECTS]), **_raw_blocks([ON_ACTIONS])}
        for name in ("te_demog_country_yearly_on_action", "te_demog_wave_war_monthly",
                     "te_demog_wave_technology_on_action"):
            with self.subTest(effect=name):
                self.assertIn("te_demog_wave_runs = yes", blocks[name])

    def test_the_hooks(self):
        blocks = _raw_blocks([ON_ACTIONS])
        yearly = blocks["te_demog_country_yearly_on_action"]
        self.assertLess(yearly.index("name = te_dg_lx_w"), yearly.index("set_local_variable = { name = te_dg_wv_fired value = 0 }"))
        self.assertIn("te_demog_wave_war_monthly = yes", blocks["te_demog_country_monthly_on_action"])
        self.assertIn("te_demog_wave_technology_on_action", blocks["on_acquired_technology"])
        self.assertIn("te_demog_wave_runs = yes", blocks["te_demog_wave_technology_on_action"])

    def test_the_console_fires_each_event(self):
        chooser = _raw_blocks([CONSOLE])["te_debug_demog.80"]
        fired = sorted(int(n) for n in re.findall(r"trigger_event = \{ id = te_demog_wave\.(\d+) \}", chooser))
        self.assertEqual(fired, list(range(1, 12)))
        self.assertIn("trigger_event = { id = te_debug_demog.80 }", _raw_blocks([CONSOLE])["te_debug_demog.1"])


def _health_laws():
    """The laws of lawgroup_health_system: vanilla's (vanilla_parsed) and any the mod defines."""
    laws = {k for k, v in json.loads(_text(ROOT / "vanilla_parsed" / "common" / "laws.json")).items()
            if v[1].get("group") == ["=", "lawgroup_health_system"]}
    for path in (ROOT / "common" / "laws").glob("*.txt"):
        for name, body in _raw_blocks([path]).items():
            if ":" not in name and re.search(r"\bgroup\s*=\s*lawgroup_health_system\b", body):
                laws.add(name)
    return laws


def _ai_weight(opt, affordable):
    """An option's ai_chance: its base plus each add whose trigger is te_demog_health_report_affordable, or its
    negation, as `affordable` holds."""
    chance = dict((k, v) for k, _, v in opt)["ai_chance"]
    weight = sum(float(v) for k, _, v in chance if k == "base")
    for k, _, mod in chance:
        if k != "modifier":
            continue
        fields = dict((a, b) for a, _, b in mod)
        trig = fields["trigger"]
        if ("te_demog_health_report_affordable", "=", "yes") in trig:
            holds = affordable
        elif ("NOT", "=", [("te_demog_health_report_affordable", "=", "yes")]) in trig:
            holds = not affordable
        else:
            raise AssertionError(f"an ai_chance modifier this test can't read: {trig}")
        if holds:
            weight += float(fields["add"])
    return weight


class TestHealthReport(unittest.TestCase):
    """#2234 stage 4: A Report on Social Insurance (te_demog_wave.11) offers a health law by event, once anyone in the
    world has researched Antibiotics (owner, 2026-12-02), on its own ten-year hold."""

    @classmethod
    def setUpClass(cls):
        cls.event = _events()["11"]
        cls.raw = _raw_blocks([EVENTS])["te_demog_wave.11"]
        cls.options = {_option_letter(opt): opt for k, _, opt in cls.event if k == "option"}
        cls.effects = _raw_blocks([EFFECTS])
        cls.triggers = _raw_blocks([TRIGGERS])

    def test_health_report_waits_for_antibiotics_anywhere(self):
        yearly = _raw_blocks([ON_ACTIONS])["te_demog_country_yearly_on_action"]
        self.assertRegex(yearly, r"any_country = \{\s*has_technology_researched = antibiotics\s*\}")
        self.assertIn("set_global_variable = { name = te_dg_hr_open value = yes }", yearly)
        self.assertIn("has_global_variable = te_dg_hr_open", self.triggers["te_demog_health_report_eligible"])

    def test_health_report_asks_only_a_country_without_insurance_that_could_pass_it(self):
        eligible = self.triggers["te_demog_health_report_eligible"]
        for line in ("te_demog_wave_runs = yes", "has_law_or_variant = law_type:law_no_health_system",
                     "has_law_or_variant = law_type:law_charitable_health_system",
                     "has_technology_researched = pharmaceuticals", "NOT = { has_variable = te_dg_wv_health }"):
            with self.subTest(line=line):
                self.assertIn(line, eligible)

    def test_health_report_options_name_their_laws_and_stay_visible(self):
        for letter, law in (("a", "law_public_health_insurance"), ("b", "law_private_health_insurance")):
            with self.subTest(option=letter):
                opt = self.options[letter]
                keys = [k for k, _, _ in opt]
                self.assertIn("trigger", keys)
                self.assertIn(("show_as_unavailable", "=", [("always", "=", "yes")]), opt)
                self.assertIn(("te_enact_law_checked", "=", [("LAW", "=", f"law_type:{law}"), ("AS", "=", "te_enact_law")]), opt)
                self.assertIn(("has_technology_researched", "=", "pharmaceuticals"),
                              dict((k, v) for k, _, v in opt)["trigger"])
        self.assertIn(("default_option", "=", "yes"), self.options["c"])
        self.assertNotIn("te_enact_law_checked", [k for k, _v in _walk(self.options["c"])])

    def test_health_report_cancels_only_a_health_enactment(self):
        laws = _health_laws()
        self.assertEqual(len(laws), 4)
        cancels = [m.start() for m in re.finditer(r"cancel_enactment = yes", self.raw)]
        self.assertEqual(len(cancels), 2)  # options a and b
        for at in cancels:
            limit = self.raw[self.raw.rindex("limit = {", 0, at):at]
            with self.subTest(at=at):
                self.assertEqual(set(re.findall(r"is_enacting_law = law_type:(\w+)", limit)), laws)

    def test_health_report_ai_takes_a_law_two_times_in_three_when_affordable(self):
        for affordable, share in ((True, 2 / 3), (False, 1 / 4)):
            with self.subTest(affordable=affordable):
                w = {letter: _ai_weight(opt, affordable) for letter, opt in self.options.items()}
                self.assertEqual(sorted(w), ["a", "b", "c"])
                self.assertAlmostEqual((w["a"] + w["b"]) / sum(w.values()), share)

    def test_health_report_affordable_reads_the_treasury(self):
        affordable = self.triggers["te_demog_health_report_affordable"]
        for line in ("in_default = yes", "has_modifier = declared_bankruptcy", "scaled_debt < 0.5"):
            with self.subTest(line=line):
                self.assertIn(line, affordable)

    def test_health_report_hold_is_ten_years_and_its_own(self):
        fire = self.effects["te_demog_health_report_fire"]
        self.assertRegex(fire, r"set_variable = \{\s*name = te_dg_wv_health\s+value = te_demog_ms_now\s+years = 10\s*\}")
        self.assertIn("trigger_event = { id = te_demog_wave.11 }", fire)
        yearly = _raw_blocks([ON_ACTIONS])["te_demog_country_yearly_on_action"]
        wave = yearly[yearly.index("set_local_variable = { name = te_dg_wv_fired value = 0 }"):
                      yearly.index("has_global_variable = te_dg_hr_open")]
        self.assertNotIn("te_demog_health_report", wave)
        self.assertLess(yearly.index("set_local_variable = { name = te_dg_wv_fired value = 0 }"),
                        yearly.index("te_demog_health_report_eligible = yes"), "the wave first, then the report")

    def test_health_report_comes_on_its_own_clock_or_sooner_when_behind(self):
        yearly = _raw_blocks([ON_ACTIONS])["te_demog_country_yearly_on_action"]
        self.assertIn("te_demog_health_report_eligible = yes", yearly)
        self.assertIn("te_demog_health_report_behind = yes", yearly)
        self.assertRegex(yearly, r"random = \{\s*chance = 20\s+te_demog_health_report_fire = yes\s*\}")

    def test_a_war_that_cost_a_generation_brings_it_sooner(self):
        monthly = self.effects["te_demog_wave_war_monthly"]
        ended = monthly[monthly.index("else_if = {"):]
        at = ended.index("te_demog_wave_cond_lost = yes")
        branch = ended[ended.rindex("if = {", 0, at):ended.index("te_demog_wave_war_clear = yes")]
        self.assertIn("te_demog_health_report_eligible = yes", branch)
        self.assertIn("set_variable = { name = te_dg_hr_war value = yes days = 30 }", branch)
        self.assertIn("te_demog_health_report_fire = yes", branch)

    def test_a_war_end_that_brought_the_baby_boom_sends_the_report_a_fortnight_on(self):
        """The review of #2234 stage 4: a war past the Lost Generation's twentieth that ran two years also meets the
        Baby Boom's condition, so both would fire the month it ends. The wave's rule is no two popups on one day: the
        report then comes fourteen days on, inside te_dg_hr_war's month, so its war description still shows."""
        monthly = self.effects["te_demog_wave_war_monthly"]
        ended = monthly[monthly.index("else_if = {"):]
        boom = ended[ended.index("te_demog_wave_cond_boom = yes"):ended.index("te_demog_wave_cond_lost = yes")]
        self.assertIn("set_local_variable = { name = te_dg_wv_boom_now value = 1 }", boom)
        report = ended[ended.index("te_demog_wave_cond_lost = yes"):ended.index("te_demog_wave_war_clear = yes")]
        self.assertRegex(report, r"limit = \{ local_var:te_dg_wv_boom_now \?= 1 \}\s*set_variable = \{\s*name = te_dg_wv_health\s+"
                                 r"value = te_demog_ms_now\s+years = 10\s*\}\s*trigger_event = \{ id = te_demog_wave\.11 days = 14 \}")
        later = self.effects["te_demog_wave_war_monthly"]
        self.assertIn("trigger_event = { id = te_demog_wave.11 days = 14 }", later)
        self.assertRegex(later, r"set_variable = \{\s*name = te_dg_wv_health\s+value = te_demog_ms_now\s+years = 10\s*\}")
        self.assertIn("te_demog_history_note_event = yes", later)

    def test_the_behind_description_prints_infant_deaths_per_thousand(self):
        """The review of #2234 stage 4: as a whole percentage the two countries' figures could print alike (14 and 9
        per 1,000 both read 1%) or 0%; per 1,000 they differ whenever the trigger holds."""
        text = _loc(LOC_EVENTS)["te_demog_wave.11.d_behind"]
        self.assertNotIn("te_demog_imr_share", text)
        for who in ("te_dg_hr_self", "te_dg_hr_neighbour"):
            with self.subTest(country=who):
                self.assertIn(f"[SCOPE.sCountry('{who}').MakeScope.Var('te_dg_imr').GetValue|0]", text)

    def test_behind_needs_both_figures(self):
        behind = self.triggers["te_demog_health_report_behind"]
        self.assertIn("var:te_dg_imr > 0", behind)
        neighbour = self.triggers["te_demog_health_report_better_neighbour"]
        self.assertIn("var:te_dg_imr > 0", neighbour)
        self.assertIn("is_adjacent_to_country = scope:te_dg_hr_self", neighbour)
        self.assertIn("is_in_same_power_bloc = scope:te_dg_hr_self", neighbour)
        self.assertIn("te_demog_health_report_imr_bar <= scope:te_dg_hr_self.var:te_dg_imr", neighbour)
        values = _raw_blocks([VALUES])
        self.assertIn("multiply = te_demog_wave_k_health_behind", values["te_demog_health_report_imr_bar"])
        self.assertIn("value = 1.5", values["te_demog_wave_k_health_behind"])


class TestFit(unittest.TestCase):
    def test_the_bands_on_the_model(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rc = DW.report()
        self.assertEqual(rc, 0, out.getvalue())


if __name__ == "__main__":
    unittest.main()
