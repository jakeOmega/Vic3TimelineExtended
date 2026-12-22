"""Automation Policy law group (era 13 spec § 7.1).

Static checks on the script: the default law comes first and has no gate, the
group is set for every 1836 country, the automated share reads the methods'
robotic or AI-managed marker and nothing else carries it, Human Labor Quotas
withdraws exactly the marked methods and leaves every group a method, the
share's base is exactly the buildings those methods can run in, the three scaled
modifiers have one writer that removes them before re-adding them, the preview
lines quote the modifiers' figures, Human Labor Quotas carries its political
lines and ends Displaced Workers, Displaced Workers' pool, the Quotas' AI
guard, and every ideology stance names all four laws.

Run: python3 test_automation_policy.py
"""
import glob
import os
import re
import sys
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO)

LAWS = os.path.join(REPO, "common", "laws", "te_automation_policy_laws.txt")
LAW_GROUPS = os.path.join(REPO, "common", "law_groups", "extra_law_groups.txt")
HISTORY = os.path.join(REPO, "common", "history", "extra_history.txt")
TRIGGERS = os.path.join(REPO, "common", "scripted_triggers", "te_automation_policy_triggers.txt")
EFFECTS = os.path.join(REPO, "common", "scripted_effects", "te_automation_policy_effects.txt")
VALUES = os.path.join(REPO, "common", "script_values", "te_automation_policy_values.txt")
MODIFIERS = os.path.join(REPO, "common", "static_modifiers", "te_automation_policy_modifiers.txt")
MODIFIER_TYPES = os.path.join(REPO, "common", "modifier_type_definitions", "te_automation_policy_modifier_types.txt")
ON_ACTIONS = os.path.join(REPO, "common", "on_actions", "te_automation_policy_on_actions.txt")
POST_SCARCITY_EVENTS = os.path.join(REPO, "events", "post_scarcity_events.txt")
HAND_IDEOLOGIES = os.path.join(REPO, "common", "ideologies", "extra_ideologies.txt")
GENERATED_IDEOLOGIES = os.path.join(REPO, "common", "ideologies", "modified.txt")
LAW_CONSISTENCY = os.path.join(REPO, "gen_law_consistency.py")
LOC_DIR = os.path.join(REPO, "localization", "english")

GROUP = "lawgroup_automation_policy"
LAW_ORDER = ["law_unrestricted_automation", "law_robot_tax", "law_human_labor_quotas", "law_automation_dividend"]
QUOTAS = "law_human_labor_quotas"
# Industrial Robotics (era 8), which opens Robotic Assembly Lines, the first
# marked methods. Humanoid Robotics (era 11) until 2026-11-20, when a country
# could run three eras of robotic methods before any law could answer them.
TECH = "robotics"
SCALED = ("te_automation_robot_tax", "te_automation_dividend", "te_automation_displacement")
# The robotic or AI-managed marker: a method carries it in its
# building_modifiers' unscaled block, and te_ap_runs_automated_method reads it.
MARKER = "building_robotic_or_ai_managed_bool"
# Groups whose methods form more than one ladder: the Deep-Sea Mine's capped
# methods and the uncapped ones a game rule picks between.
FAMILIES = {
    "pmg_base_building_ocean_mine": lambda pm: pm.endswith("_uncapped"),
}
# Methods allowed under the quotas although they come after a withdrawn one in
# their group, each with the reason. Empty: every later tier is withdrawn.
ALLOWED_LATER = {}


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def _code(text):
    return "\n".join(line.split("#", 1)[0] for line in text.splitlines())


def _block_from(text, start):
    depth = 0
    for j in range(start - 1, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[start:j]
    raise AssertionError("unbalanced braces")


def _top_level(text, name):
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", text)
    assert m, f"no {name}"
    return _block_from(text, m.end())


def _sub(block, key):
    m = re.search(rf"(?m)^\s*{re.escape(key)} = \{{", block)
    assert m, f"no {key}"
    return _block_from(block, m.end())


def _loc_value(key):
    for path in glob.glob(os.path.join(LOC_DIR, "**", "*.yml"), recursive=True):
        m = re.search(rf'^ {re.escape(key)}:\d* "(.*)"\s*$', _read(path), re.M)
        if m:
            return m.group(1)
    raise AssertionError(f"no loc {key}")


def _number(block, field):
    m = re.search(rf"(?m)^\s*{re.escape(field)} = (-?[\d.]+)", block)
    assert m, field
    return float(m.group(1))


def _percent(fraction):
    return f"{round(abs(fraction) * 100)}%"


def _withdrawn_by_trigger():
    """The methods the automated share counts: those that carry the marker."""
    return sorted(_marked().keys())


def _marked():
    """{method: where in it the marker sits}, over vanilla and the mod merged."""
    out = {}
    for name, pm in _merged()["PMs"].items():
        if not isinstance(pm, dict):
            continue
        places = []
        for side, block in pm.items():
            block = _body(block)
            if not isinstance(block, dict):
                continue
            for scaling, inner in block.items():
                inner = _body(inner)
                if isinstance(inner, dict) and MARKER in inner:
                    places.append((side, scaling, _body(inner[MARKER])))
        if places:
            out[name] = places
    return out


def _automatable_by_trigger():
    return re.findall(r"is_building_type = (\w+)", _code(_top_level(_read(TRIGGERS), "te_ap_automatable_building")))


_STATE = None


def _merged():
    """Buildings, PM groups and PMs, vanilla (the committed snapshot) under the mod."""
    global _STATE
    if _STATE is None:
        import vanilla_parsed
        from mod_state import ModState

        types = {"Buildings": "buildings", "PM Groups": "production_method_groups", "PMs": "production_methods",
                 "Technologies": os.path.join("technology", "technologies")}
        snapshot = vanilla_parsed.load(os.path.join(REPO, "vanilla_parsed"))
        vanilla = {k: v for k, v in snapshot.data.items() if k in types}
        state = ModState({k: "" for k in types}, {k: os.path.join(REPO, "common", d) for k, d in types.items()},
                         vanilla_data=vanilla)
        _STATE = {k: {name: _body(v) for name, v in state.get_data(k).items()} for k in types}
    return _STATE


def _era(techs, tech):
    """A technology's era as a number (`era_8` -> 8)."""
    return int(_body(techs[tech]["era"]).split("_")[1])


def _body(value):
    while isinstance(value, (list, tuple)) and len(value) == 2 and value[0] in ("=", "?="):
        value = value[1]
    return value


def _names(value):
    value = _body(value)
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        out = []
        for item in value:
            item = _body(item)
            out += list(item) if isinstance(item, (list, tuple)) else [item]
        return out
    return [value]


class LawTest(unittest.TestCase):
    def test_group_is_economy(self):
        group = _top_level(_read(LAW_GROUPS), GROUP)
        self.assertIn("law_group_category = economy", group)

    def test_default_law_comes_first_with_no_gate(self):
        """The engine gives an unseeded country, and an old save, the group's
        first law in file order (scripting_best_practices.md). It is also the
        consistency walk's terminal fallback."""
        laws = _read(LAWS)
        self.assertEqual(re.findall(r"(?m)^(law_\w+) = \{", laws), LAW_ORDER)
        for law in LAW_ORDER:
            self.assertIn(f"group = {GROUP}", _top_level(laws, law))
        default = _code(_top_level(laws, LAW_ORDER[0]))
        for gate in ("unlocking_technologies", "unlocking_laws", "disallowing_laws", "can_enact"):
            self.assertNotIn(gate, default)
        others = [p for p in glob.glob(os.path.join(REPO, "common", "laws", "*.txt")) if p != LAWS]
        for p in others:
            self.assertNotIn(GROUP, _read(p), p)

    def test_industrial_robotics_opens_the_other_three(self):
        laws = _read(LAWS)
        for law in LAW_ORDER[1:]:
            body = _top_level(laws, law)
            self.assertEqual(_sub(body, "unlocking_technologies").split(), [TECH], law)
            self.assertNotIn("unlocking_laws", body, law)

    def test_no_marked_method_opens_before_the_laws(self):
        """The laws open with the first method they act on: a method that
        opened in an earlier era could run unanswered until they did."""
        techs = _merged()["Technologies"]
        law_era = _era(techs, TECH)
        unlocks = {pm: _names(_merged()["PMs"][pm].get("unlocking_technologies")) for pm in _marked()}
        self.assertIn(TECH, {t for ts in unlocks.values() for t in ts})
        for pm, ts in unlocks.items():
            self.assertTrue(ts, pm)
            self.assertGreaterEqual(min(_era(techs, t) for t in ts), law_era, pm)

    def test_the_share_is_counted_from_the_laws_technology(self):
        """The monthly count, and so Displaced Workers, starts where the laws
        do, so no country pays for automating before a law can answer it."""
        gate = _sub(_code(_top_level(_read(EFFECTS), "te_ap_monthly_update")), "limit")
        self.assertEqual(re.findall(r"has_technology_researched = (\w+)", gate), [TECH])

    def test_every_1836_country_starts_on_the_default(self):
        history = _read(HISTORY)
        first = _block_from(history, re.search(r"(?m)^\tevery_country = \{", history).end())
        self.assertIn(f"activate_law = law_type:{LAW_ORDER[0]}", first)

    def test_descriptions_are_flavor(self):
        """The rules are the preview's lines; a description has no figures
        (scripting_best_practices.md, "A Law's Description Is Flavor")."""
        for law in LAW_ORDER:
            desc = _loc_value(f"{law}_desc")
            self.assertNotRegex(desc, r"\d", law)
            self.assertLess(len(desc), 300, law)

    def test_the_group_is_in_the_consistency_walk(self):
        text = _read(LAW_CONSISTENCY)
        self.assertIn(f'"{GROUP}"', text[text.index("LAWGROUP_PRIORITY = ["):text.index("ATTITUDE_SCORES")])


class QuotasTest(unittest.TestCase):
    def test_the_quotas_withdraw_exactly_the_counted_methods(self):
        counted = _withdrawn_by_trigger()
        self.assertEqual(len(counted), len(set(counted)))
        gated = {name for name, pm in _merged()["PMs"].items()
                 if isinstance(pm, dict) and QUOTAS in _names(pm.get("disallowing_laws"))}
        self.assertEqual(sorted(gated), sorted(counted))

    def test_every_group_keeps_an_ungated_method(self):
        """No building is left without a method in any group."""
        state = _merged()
        withdrawn = set(_withdrawn_by_trigger())
        groups = {g for g, body in state["PM Groups"].items() if isinstance(body, dict)
                  and withdrawn & set(_names(body.get("production_methods")))}
        self.assertTrue(groups)
        for group in sorted(groups):
            methods = _names(state["PM Groups"][group].get("production_methods"))
            fallback = [m for m in methods if m not in withdrawn and isinstance(state["PMs"].get(m), dict)
                        and not any(_names(state["PMs"][m].get(k)) for k in
                                    ("unlocking_technologies", "unlocking_laws", "unlocking_production_methods"))]
            self.assertTrue(fallback, group)

    def test_the_quotas_never_move_a_building_to_a_later_method(self):
        """In each group the withdrawn methods are the top of the ladder, so a
        building leaves them for an earlier, more labor-heavy tier."""
        state = _merged()
        withdrawn = set(_withdrawn_by_trigger())
        for group, body in state["PM Groups"].items():
            if not isinstance(body, dict):
                continue
            methods = _names(body.get("production_methods"))
            if not withdrawn & set(methods):
                continue
            split = FAMILIES.get(group, lambda pm: False)
            for family in (False, True):
                ladder = [m for m in methods if split(m) == family]
                hits = [i for i, m in enumerate(ladder) if m in withdrawn]
                if hits:
                    later = [m for m in ladder[hits[0]:] if m not in withdrawn and m not in ALLOWED_LATER]
                    self.assertFalse(later, f"{group}: {later} come after a method Human Labor Quotas withdraws. "
                                            "Withdraw them too (disallowing_laws = { law_human_labor_quotas } and a "
                                            "line in te_ap_runs_automated_method), list them in ALLOWED_LATER with "
                                            "the reason, or, for a separate ladder in the same group, add the group "
                                            "to FAMILIES")

    def test_the_self_check_samples_are_marked_and_checked_where_they_run(self):
        """te_ap_marker_sample names three marked methods, each on the
        building types whose groups hold it, so the automation_marker
        self-check compares the marker's read with buildings that really run
        a marked method."""
        state = _merged()
        sample = _code(_top_level(_read(TRIGGERS), "te_ap_marker_sample"))
        blocks = [_block_from(sample, m.end()) for m in re.finditer(r"(?m)^\t\tAND = \{", sample)]
        self.assertEqual(len(blocks), 3)
        runs_in = {}
        for building, body in state["Buildings"].items():
            if not isinstance(body, dict):
                continue
            for group in _names(body.get("production_method_groups")):
                for pm in _names((state["PM Groups"].get(group) or {}).get("production_methods")):
                    runs_in.setdefault(pm, set()).add(building)
        marked = _marked()
        for block in blocks:
            types = set(re.findall(r"is_building_type = (\w+)", block))
            (pm,) = re.findall(r"has_active_production_method = (\w+)", block)
            self.assertIn(pm, marked)
            self.assertTrue(types)
            self.assertLessEqual(types, runs_in.get(pm, set()), pm)

    def test_the_share_counts_every_building_those_methods_run_in(self):
        state = _merged()
        withdrawn = set(_withdrawn_by_trigger())
        groups = {g for g, body in state["PM Groups"].items() if isinstance(body, dict)
                  and withdrawn & set(_names(body.get("production_methods")))}
        buildings = {b for b, body in state["Buildings"].items() if isinstance(body, dict)
                     and groups & set(_names(body.get("production_method_groups")))}
        listed = _automatable_by_trigger()
        self.assertEqual(len(listed), len(set(listed)))
        self.assertEqual(sorted(listed), sorted(buildings))


class MarkerTest(unittest.TestCase):
    """The automated share reads the methods' own marker, not a list of
    methods (owner, 2026-11-05)."""

    def test_the_trigger_reads_the_marker_alone(self):
        trigger = _code(_top_level(_read(TRIGGERS), "te_ap_runs_automated_method"))
        self.assertEqual(trigger.split(), [f"modifier:{MARKER}", "=", "yes"])

    def test_the_type_is_a_script_only_building_boolean(self):
        body = _code(_top_level(_read(MODIFIER_TYPES), MARKER))
        self.assertIn("boolean = yes", body)
        self.assertIn("script_only = yes", body)
        self.assertNotIn("game_data", body)
        self.assertTrue(_loc_value(MARKER))
        self.assertTrue(_loc_value(f"{MARKER}_desc"))
        for path in glob.glob(os.path.join(REPO, "common", "modifier_type_definitions", "*.txt")):
            if path != MODIFIER_TYPES:
                self.assertNotRegex(_code(_read(path)), rf"(?m)^{MARKER} = ", path)

    def test_every_marker_is_yes_in_a_building_unscaled_block(self):
        """unscaled holds at any staffing: in workforce_scaled an empty
        building would read no marker, and a boolean takes only yes."""
        marked = _marked()
        self.assertTrue(marked)
        for pm, places in sorted(marked.items()):
            self.assertEqual(places, [("building_modifiers", "unscaled", "yes")], pm)

    def test_only_production_methods_carry_the_marker(self):
        """A building's modifier: read also carries its country's lines, so a
        marker on a law, technology or static modifier would mark every
        building."""
        allowed = {MODIFIER_TYPES} | set(glob.glob(os.path.join(REPO, "common", "production_methods", "*.txt")))
        carried = re.compile(rf"(?<![:\w]){MARKER}\s*=")
        for path in glob.glob(os.path.join(REPO, "common", "**", "*.txt"), recursive=True) + \
                glob.glob(os.path.join(REPO, "events", "**", "*.txt"), recursive=True):
            if path not in allowed:
                self.assertIsNone(carried.search(_code(_read(path))), os.path.relpath(path, REPO))

    def test_the_header_counts_the_marked_methods(self):
        header = _read(TRIGGERS)
        m = re.search(r"The (\d+) methods:", header)
        self.assertTrue(m)
        self.assertEqual(int(m.group(1)), len(_marked()))

    def test_autonomous_logistics_is_marked_with_a_flat_crew(self):
        """Autonomous Logistics cancels International Trading's per-level
        staff (800 clerks and 200 shopkeepers on either base method) and
        hires a flat crew (owner, 2026-11-05)."""
        state = _merged()
        pm = state["PMs"]["pm_trade_center_trade_quantity_advanced_4"]
        self.assertIn("pm_trade_center_trade_quantity_advanced_4", _marked())
        modifiers = _body(pm["building_modifiers"])
        level = {k: float(_body(v)) for k, v in _body(modifiers["level_scaled"]).items()}
        for base in ("pm_trade_center", "pm_trade_center_principle_external_trade_2"):
            self.assertIn(base, _names(state["PM Groups"]["pmg_base_building_trade_center"]["production_methods"]))
            staff = {k: float(_body(v)) for k, v in
                     _body(_body(state["PMs"][base]["building_modifiers"])["level_scaled"]).items()
                     if k.startswith("building_employment_")}
            self.assertEqual({k: -v for k, v in staff.items()},
                             {k: v for k, v in level.items() if k.startswith("building_employment_")}, base)
        unscaled = _body(modifiers["unscaled"])
        # A crew of clerks, International Trading's own trade (owner, 2026-11-05).
        self.assertGreater(float(_body(unscaled["building_employment_clerks_add"])), 0)


class ScaledModifierTest(unittest.TestCase):
    def test_one_writer_removes_before_it_adds(self):
        """A same-name add_modifier stacks (CLAUDE.md, "Dynamic-modifier scaling
        pattern"): the monthly update removes each modifier first, and nothing
        else adds them."""
        update = _code(_top_level(_read(EFFECTS), "te_ap_monthly_update"))
        for name in SCALED:
            removal = update.index(f"remove_modifier_if_exists_effect = {{ MODIFIER = {name} }}")
            self.assertLess(removal, update.index(f"name = {name}"), name)
        writers = []
        for path in glob.glob(os.path.join(REPO, "common", "**", "*.txt"), recursive=True) + \
                glob.glob(os.path.join(REPO, "events", "**", "*.txt"), recursive=True):
            code = _code(_read(path))
            if any(re.search(rf"add_modifier = \{{\s*name = {name}\b", code) for name in SCALED):
                writers.append(os.path.relpath(path, REPO))
        self.assertEqual(writers, [os.path.relpath(EFFECTS, REPO)])

    def test_the_multipliers_are_persistent_variables(self):
        """The engine re-reads a multiplier later; a removed variable reads
        'none' (modifier_multiplier_var_audit)."""
        effects = _code(_read(EFFECTS))
        self.assertIn("multiplier = var:te_automation_share", effects)
        self.assertIn("multiplier = var:te_ap_dividend_scale", effects)
        self.assertIn("multiplier = var:te_ap_displacement_scale", effects)
        for var in ("te_automation_share", "te_ap_dividend_scale", "te_ap_displacement_scale"):
            self.assertNotIn(f"remove_variable = {var}", effects)

    def test_the_pulse_is_a_monthly_country_pulse(self):
        on_actions = _read(ON_ACTIONS)
        self.assertRegex(on_actions, r"on_monthly_pulse_country = \{\s*on_actions = \{\s*te_ap_country_monthly_on_action")
        self.assertIn("te_ap_monthly_update = yes", _top_level(on_actions, "te_ap_country_monthly_on_action"))

    def test_the_share_is_bounded(self):
        share = _code(_top_level(_read(VALUES), "te_ap_share_value"))
        self.assertIn("min = 0", share)
        self.assertIn("max = 1", share)
        self.assertIn("var:te_ap_automatable > 0", share)


class NumbersTest(unittest.TestCase):
    """The laws' preview lines quote the modifiers at full automation."""

    def test_robot_tax(self):
        block = _top_level(_read(MODIFIERS), "te_automation_robot_tax")
        text = _loc_value("te_ap_law_robot_tax_tt")
        self.assertIn(f"#G +{_percent(_number(block, 'state_tax_collection_mult'))}#!", text)
        self.assertIn(f"#R {_percent(_number(block, 'state_capitalists_investment_pool_contribution_add'))}#! less", text)

    def test_dividend(self):
        block = _top_level(_read(MODIFIERS), "te_automation_dividend")
        text = _loc_value("te_ap_law_dividend_tt")
        self.assertIn(f"#G +{_number(block, 'state_lower_strata_standard_of_living_add'):g}#!", text)
        self.assertIn(f"#G +{_number(block, 'state_middle_strata_standard_of_living_add'):g}#! for the", text)
        self.assertIn(f"#R {_percent(_number(block, 'state_capitalists_investment_pool_contribution_add'))}#! less", text)
        factor = re.search(r"(?m)^TE_AP_DIVIDEND_WELFARE_FACTOR = ([\d.]+)", _read(VALUES))
        self.assertEqual(float(factor.group(1)), 1.5)
        # The welfare laws' factor, as a plain figure ("50% larger"), not a relation ("half as much again").
        self.assertIn(f"Each effect is {float(factor.group(1)) - 1:.0%} larger under", text)
        self.assertIn(f"The payout is {float(factor.group(1)) - 1:.0%} larger under",
                      _loc_value("te_automation_dividend_desc"))
        welfare = _code(_top_level(_read(TRIGGERS), "te_ap_dividend_welfare_law"))
        for law in ("law_universal_basic_income", "law_post-scarcity"):
            self.assertIn(f"has_law = law_type:{law}", welfare)
            self.assertIn(_loc_value(law), text)



class QuotasPoliticsTest(unittest.TestCase):
    """The government picks a building's methods, so the withdrawal alone only
    takes options away: the law's own block carries what the guarantee buys
    (owner, 2026-11-04)."""

    def test_the_quotas_carry_the_unions_and_fewer_radicals(self):
        block = _sub(_top_level(_read(LAWS), QUOTAS), "modifier")
        self.assertEqual(_number(block, "interest_group_ig_trade_unions_pol_str_mult"), 0.1)
        self.assertEqual(_number(block, "state_radicals_from_political_movements_mult"), -0.1)

    def test_no_neo_luddite_terrorism_under_the_quotas(self):
        event = _code(_top_level(_read(POST_SCARCITY_EVENTS), "post_scarcity_events.4"))
        trigger = _sub(event, "trigger")
        self.assertIn(f"NOT = {{ has_law = law_type:{QUOTAS} }}", trigger)


def _const(name):
    return float(re.search(rf"(?m)^{name} = (-?[\d.]+)", _read(VALUES)).group(1))


class _Pool:
    """A Python twin of te_ap_monthly_update's pool step (te_ap_disp_*_value),
    for the scenarios below: levels in, the pool out."""

    def __init__(self, automated, automatable, unemp=0.1, law=1.0, drain=None):
        self.a, self.b = automated, automatable
        self.mark = automated
        self.pool = 0.0
        self.unemp, self.law = unemp, law
        self.drain = _const("TE_AP_DISP_DRAIN_BASE") if drain is None else drain

    def month(self, automated, automatable):
        a0, b0 = self.a, self.b
        self.a, self.b = automated, automatable
        if self.b > b0 and self.a > a0:
            self.mark += min(self.a - a0, self.b - b0)
        switched = max(0, self.a - self.mark)
        factor = min(1.0, self.unemp / _const("TE_AP_DISP_UNEMP_FULL"))
        new = switched / max(self.b, 1) * factor * self.law
        self.pool = max(0.0, (1 - self.drain) * self.pool + new)
        if new <= 0 and self.pool < _const("TE_AP_DISP_POOL_FLOOR"):
            self.pool = 0.0
        top = max(self.mark, self.a)
        self.mark = top - (top - self.a) * _const("TE_AP_DISP_MARK_RELAX")
        return new


class DisplacementTest(unittest.TestCase):
    """Displaced Workers: a pool the switches to robotic and AI-managed methods
    fill, scaled by unemployment and the law, that drains each month (owner,
    2026-11-04; the pool 2026-12-18)."""

    def test_the_first_count_only_sets_the_mark(self):
        update = _code(_top_level(_read(EFFECTS), "te_ap_monthly_update"))
        first = update.index("set_variable = { name = te_ap_disp_mark value = var:te_ap_automated }")
        self.assertLess(update.index("has_variable = te_ap_automatable_prev"), first)
        self.assertIn("set_variable = { name = te_ap_disp_new value = te_ap_disp_inflow_value }", update)
        # the steps in the values' order: grow the mark, switched, inflow, pool, relax the mark
        order = [update.index(f"value = te_ap_disp_{v}_value") for v in
                 ("mark_grown", "switched", "inflow", "pool_next", "mark_next")]
        self.assertEqual(order, sorted(order))
        # the count saves last month's automatable levels before recounting
        self.assertLess(update.index("name = te_ap_automatable_prev"), update.index("value = te_ap_automatable_levels"))

    def test_the_inflow_reads_unemployment_and_the_law(self):
        inflow = _code(_top_level(_read(VALUES), "te_ap_disp_inflow_value"))
        self.assertIn("multiply = te_ap_disp_unemp_factor_value", inflow)
        self.assertIn("multiply = te_ap_disp_law_factor_value", inflow)
        unemp = _code(_top_level(_read(VALUES), "te_ap_unemp_share_value"))
        self.assertIn("te_state_unemployment_share", unemp)
        law = _code(_top_level(_read(VALUES), "te_ap_disp_law_factor_value"))
        self.assertIn("has_law = law_type:law_unrestricted_automation", law)
        self.assertIn("value = TE_AP_DISPLACEMENT_ROBOT_TAX_FACTOR", law)
        for other in ("law_automation_dividend", QUOTAS):
            self.assertNotIn(other, law)

    def test_the_multiplier_is_the_pool(self):
        scale = _code(_top_level(_read(VALUES), "te_ap_displacement_scale_value"))
        self.assertIn("divide = TE_AP_DISPLACEMENT_FULL_POOL", scale)
        self.assertIn("max = 3", scale)
        self.assertNotIn("has_law", scale, "the law acts on the inflow, so a pool drains on after a change")

    def test_scenarios(self):
        # a switch of a tenth of the levels at 10% unemployment: a full pool
        p = _Pool(0, 1000)
        p.month(100, 1000)
        self.assertAlmostEqual(p.pool, _const("TE_AP_DISPLACEMENT_FULL_POOL"))
        # it halves in about eleven months
        for _ in range(11):
            p.month(100, 1000)
        self.assertAlmostEqual(p.pool, 0.05, delta=0.005)
        # new automated buildings and a conquered automated state displace nobody
        p = _Pool(100, 1000)
        p.month(200, 1100)
        p.month(260, 1200)
        self.assertEqual(p.pool, 0)
        # a country short of workers is barely charged
        p = _Pool(0, 1000, unemp=0.01)
        p.month(100, 1000)
        self.assertAlmostEqual(p.pool, 0.01)
        # Robot Tax halves the inflow, the Dividend and the quotas stop it
        p = _Pool(0, 1000, law=_const("TE_AP_DISPLACEMENT_ROBOT_TAX_FACTOR"))
        p.month(100, 1000)
        self.assertAlmostEqual(p.pool, 0.05)
        # a building that leaves its robotic method and comes back next month
        # displaces almost no one a second time
        p = _Pool(100, 1000)
        p.month(0, 1000)
        p.month(100, 1000)
        self.assertLess(p.pool, 0.01)

    def test_the_preview_lines_quote_the_modifier(self):
        full = _const("TE_AP_DISPLACEMENT_FULL_POOL")
        block = _top_level(_read(MODIFIERS), "te_automation_displacement")
        approval = _number(block, "interest_group_ig_trade_unions_approval_add")
        radicals = _number(block, "state_radicals_from_political_movements_mult")
        for key in ("te_ap_law_displacement_tt", "te_np_auto_pool_tt"):
            text = _loc_value(key)
            self.assertIn(f"#R −{abs(approval):g}#!", text, key)
            self.assertIn(f"#R +{_percent(radicals)}#!", text, key)
            self.assertIn("up to three times", text, key)
        self.assertIn(f"At {full * 100:g} points", _loc_value("te_ap_law_displacement_tt"))
        unemp = _const("TE_AP_DISP_UNEMP_FULL")
        for key in ("te_ap_law_displacement_tt", "te_np_auto_t_unemp_tt", "te_automation_displacement_desc"):
            self.assertIn(f"{_percent(unemp)} unemployment", _loc_value(key), key)
        drains = _loc_value("te_np_auto_drain_tt")
        self.assertIn(f"adds {_const('TE_AP_DISP_DRAIN_PUBLIC_SCHOOLS') * 100:g} points", drains)
        self.assertIn(f"add {_const('TE_AP_DISP_DRAIN_OTHER_SCHOOLS') * 100:g}.", drains)
        self.assertIn(f"adds {_const('TE_AP_DISP_DRAIN_RETRAINING') * 100:g} while", drains)
        self.assertIn(f"amendment adds {_const('TE_AP_DISP_DRAIN_ADULT_EDUCATION') * 100:g}.", drains)
        self.assertIn(f"another #v {_const('TE_AP_DISP_DRAIN_ADULT_EDUCATION') * 100:g}%#! of them each month",
                      _read("localization/english/te_concepts_l_english.yml"))
        self.assertEqual(_const("TE_AP_DISP_DRAIN_BOARD_SEATS"), _const("TE_AP_DISP_DRAIN_WAGE_PACT"))
        self.assertIn(f"$amendment_worker_board_seats$ adds {_const('TE_AP_DISP_DRAIN_BOARD_SEATS') * 100:g}, and so does",
                      drains)
        self.assertIn("half as many", _loc_value("te_ap_law_displacement_half_tt"))
        laws = _read(LAWS)
        self.assertIn("te_ap_law_displacement_tt", _top_level(laws, "law_unrestricted_automation"))
        self.assertIn("te_ap_law_displacement_half_tt", _top_level(laws, "law_robot_tax"))
        for law in ("law_automation_dividend", QUOTAS):
            self.assertIn("te_ap_law_displacement_none_tt", _top_level(laws, law))

    def test_the_card_bar_is_three_full_pools(self):
        gui = _read(os.path.join(REPO, "gui", "te_national_politics_tab.gui"))
        card = gui[gui.index("type te_np_card_automation"):gui.index("type te_national_politics_help_body")]
        full = _const("TE_AP_DISPLACEMENT_FULL_POOL") * 100
        self.assertIn(f"max = {full * 3:g}", card)
        self.assertIn(f"position = {{ {480 / 3:g} -2 }}", card)


class AiGuardTest(unittest.TestCase):
    """Human Labor Quotas weighs against itself in an AI country that runs
    robotic or AI-managed methods (2026-12-18)."""

    def test_the_quotas_carry_the_guard_before_the_group_factor(self):
        block = _code(_sub(_top_level(_read(LAWS), QUOTAS), "ai_enact_weight_modifier"))
        self.assertLess(block.index("add = te_ap_ai_quotas_weight"), block.index("multiply = te_ai_mod_law_group_factor"))
        for law in ("law_unrestricted_automation", "law_robot_tax", "law_automation_dividend"):
            self.assertNotIn("te_ap_ai_quotas_weight", _top_level(_read(LAWS), law))

    def test_the_weight_scales_with_the_share_to_a_floor(self):
        weight = _code(_top_level(_read(VALUES), "te_ap_ai_quotas_weight"))
        self.assertIn("value = var:te_automation_share", weight)
        self.assertIn("multiply = TE_AP_AI_QUOTAS_WEIGHT_PER_SHARE", weight)
        self.assertIn("min = TE_AP_AI_QUOTAS_WEIGHT_FLOOR", weight)
        self.assertLess(_const("TE_AP_AI_QUOTAS_WEIGHT_PER_SHARE"), 0)
        self.assertLess(_const("TE_AP_AI_QUOTAS_WEIGHT_FLOOR"), 0)


class StanceTest(unittest.TestCase):
    def test_every_list_names_the_four_laws_in_order(self):
        import ideology_modifications as im

        for name, stances in im.AUTOMATION_LISTS.items():
            self.assertEqual([law for law, _ in stances], LAW_ORDER, name)
        for ideology in im.AUTOMATION_STANCES:
            self.assertEqual([law for law, _ in im.modifications[ideology][GROUP]], LAW_ORDER, ideology)

    def test_the_trade_unions_and_the_industrialists(self):
        """The spec's poles: Trade Unions for Quotas, Industrialists for
        Unrestricted Automation."""
        import ideology_modifications as im

        def stance(ideology, law):
            return dict(im.modifications[ideology][GROUP])[law]

        for ideology in ("ideology_proletarian", "ideology_populist"):
            self.assertEqual(stance(ideology, QUOTAS), "strongly_approve", ideology)
        for ideology in ("ideology_plutocratic", "ideology_laissez_faire"):
            self.assertEqual(stance(ideology, LAW_ORDER[0]), "strongly_approve", ideology)
            self.assertEqual(stance(ideology, QUOTAS), "strongly_disapprove", ideology)

    def test_hand_written_blocks_name_every_law(self):
        text = _read(HAND_IDEOLOGIES)
        blocks = [_block_from(text, m.end()) for m in re.finditer(rf"(?m)^\t{GROUP} = \{{", text)]
        self.assertEqual(len(blocks), 2)
        for block in blocks:
            self.assertEqual(re.findall(r"(law_\w+) =", block), LAW_ORDER)

    def test_the_generated_file_is_current(self):
        import ideology_modifications as im

        generated = _read(GENERATED_IDEOLOGIES)
        self.assertEqual(generated.count(f"\t{GROUP} = {{"), len(im.AUTOMATION_STANCES))


if __name__ == "__main__":
    unittest.main()
