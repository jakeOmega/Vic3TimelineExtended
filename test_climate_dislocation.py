"""Climate Dislocation: the adapted-temperature model (plan 2026-12-09, D6; Task 7).

A country's T_adapted chases the felt anomaly at a yearly rate (0.05, doubled by Climate Adaptation); the gap between
them, capped at 2.0 °C, scales gw_climate_dislocation. scripts/analysis/climate_dislocation_model.py is the model and
prints the plan's § Evidence tables; test_climate_dislocation_script (Task 8) holds the script to it.

    python3 -m pytest test_climate_dislocation.py -q
"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


model = load("climate_dislocation_model", "scripts/analysis/climate_dislocation_model.py")
COLD_REGIONS = ("STATE_YUKON_TERRITORY", "STATE_OB", "STATE_NUNAVUT", "STATE_YAKUTSK", "STATE_UPPER_YENISEYSK")


class Model(unittest.TestCase):

    def test_constants(self):
        self.assertEqual((model.RATE_BASE, model.RATE_ADAPTATION, model.GAP_MAX, model.MIN_GAP),
                         (0.05, 0.05, 2.0, 0.01))
        self.assertEqual(model.EFFECTS, {"throughput": 4, "farms": 15, "construction": 5, "infrastructure": 5})

    def test_exponential_convergence(self):
        """At a constant felt anomaly the gap shrinks by the rate each year: 0.95 a year at the base rate."""
        t_adapted = 0.0
        for n in range(1, 31):
            t_adapted = model.step(t_adapted, 1.0, model.RATE_BASE)
            self.assertAlmostEqual(1.0 - t_adapted, 0.95 ** n, places=9)

    def test_adaptation_doubles_the_rate(self):
        rate = model.RATE_BASE + model.RATE_ADAPTATION
        self.assertAlmostEqual(rate, 0.1, places=12)
        base, adapted = 0.0, 0.0
        for n in range(1, 6):
            base = model.step(base, 1.0, model.RATE_BASE)
            adapted = model.step(adapted, 1.0, rate)
            self.assertAlmostEqual(1.0 - adapted, 0.9 ** n, places=9)
        self.assertAlmostEqual(1.0 - base, 0.774, places=3)
        self.assertAlmostEqual(1.0 - adapted, 0.590, places=3)

    def test_two_sided(self):
        """A fall in the felt anomaly dislocates too: the gap is absolute, and closes as the adapted figure falls."""
        t_adapted = 2.0
        self.assertAlmostEqual(model.scale(t_adapted, 1.0), 1.0, places=12)
        last = model.scale(t_adapted, 1.0)
        for _ in range(30):
            t_adapted = model.step(t_adapted, 1.0, model.RATE_BASE)
            now = model.scale(t_adapted, 1.0)
            self.assertLess(now, last)
            last = now

    def test_gap_cap(self):
        self.assertEqual(model.scale(0.0, 3.2), 2.0)

    def test_unset_or_rule_off_is_zero(self):
        self.assertEqual(model.scale(None, 2.5), 0)
        self.assertEqual(model.scale(0.0, 2.5, rule_on=False), 0)
        self.assertEqual(model.scale(1.0, 1.005), 0)  # under MIN_GAP

    def test_step_clamps_the_rate(self):
        self.assertEqual(model.step(0.0, 2.0, 1.7), 2.0)
        self.assertEqual(model.step(0.5, 2.0, -0.3), 0.5)

    def test_no_free_boom_in_a_rapid_ramp(self):
        """The brief's acceptance: a cold region's farms gain from warming only once it slows. Under the rapid path at
        the base rate the net farm effect stays at or below its 2015 level to 2035, and has gained 1.5 points by 2075."""
        for state in COLD_REGIONS:
            net = model.net_farm(state, model.PATHS["rapid"], model.RATE_BASE)
            with self.subTest(state=state):
                for year in range(2016, 2036):
                    self.assertLessEqual(net[year] - net[2015], 0.0, year)
                self.assertGreaterEqual(net[2075] - net[2015], 1.5)

    def test_shock_tail(self):
        """A termination shock dislocates for decades: the gap is still over 1.2 °C three years on and fades by 2100."""
        run = model.simulate(model.PATHS["shock"], model.RATE_BASE)
        self.assertGreaterEqual(run[2063][1], 1.2)
        self.assertLessEqual(run[2080][1], 0.65)
        self.assertLessEqual(run[2100][1], 0.25)

    def test_adaptation_is_visibly_faster(self):
        rate = model.RATE_BASE + model.RATE_ADAPTATION
        for path, year, share in (("steady", 2060, 0.6), ("shock", 2080, 0.5)):
            base = model.simulate(model.PATHS[path], model.RATE_BASE)[year][1]
            adapted = model.simulate(model.PATHS[path], rate)[year][1]
            with self.subTest(path=path):
                self.assertLess(adapted, share * base)

    def test_paths_match_the_evidence(self):
        """The plan's § Evidence figures, so a change to a path or a rate shows in the plan's numbers."""
        rate = model.RATE_BASE + model.RATE_ADAPTATION
        for path, year, base, adapted in (("steady", 2015, 0.32, 0.18), ("steady", 2060, 0.57, 0.30),
                                          ("steady", 2100, 0.19, 0.03), ("rapid", 2045, 0.85, 0.49),
                                          ("rapid", 2070, 0.38, 0.08), ("shock", 2063, 1.37, 1.20),
                                          ("shock", 2070, 1.01, 0.62), ("shock", 2080, 0.61, 0.22),
                                          ("shock", 2100, 0.22, 0.03)):
            with self.subTest(path=path, year=year):
                self.assertAlmostEqual(model.simulate(model.PATHS[path], model.RATE_BASE)[year][1], base, delta=0.006)
                self.assertAlmostEqual(model.simulate(model.PATHS[path], rate)[year][1], adapted, delta=0.006)


DISLOCATION_VALUES = ROOT / "common" / "script_values" / "climate_dislocation_values.txt"
DISLOCATION_EFFECTS = ROOT / "common" / "scripted_effects" / "climate_dislocation_effects.txt"
DISLOCATION_ON_ACTIONS = ROOT / "common" / "on_actions" / "climate_dislocation_on_actions.txt"
EXTRA_MODIFIERS = ROOT / "common" / "static_modifiers" / "extra_modifiers.txt"
RULE = "rule:global_warming_enabled"
FIELDS = {"building_throughput_add": "throughput", "building_group_bg_agriculture_throughput_add": "farms",
          "building_group_bg_plantations_throughput_add": "farms", "state_construction_mult": "construction",
          "state_infrastructure_mult": "infrastructure"}


def text(path):
    return path.read_text(encoding="utf-8-sig")


def block(path, name):
    from test_local_climate_comfort import squash, top_block
    return squash(top_block(text(path), name) or "")


def env(t_felt, t_adapted=None, adaptation=0.0, rule=True, dust=0.0):
    out = {"gw_felt_temperature_signed": t_felt, "gw_nuclear_dust": dust, "modifier:country_climate_adaptation_rate_add": adaptation}
    if t_adapted is not None:
        out["var:gw_t_adapted"] = t_adapted
    if rule:
        out[RULE] = 1
    return out


class Script(unittest.TestCase):
    """Task 8: Dislocation in script, held to the model (plan D6)."""

    @classmethod
    def setUpClass(cls):
        from test_local_climate_comfort import ScriptValues
        cls.sv = ScriptValues(DISLOCATION_VALUES)

    def test_scale_matches_the_model(self):
        grid = [x / 4 for x in range(-4, 17)]
        for t_felt in grid:
            for t_adapted in grid:
                with self.subTest(t_felt=t_felt, t_adapted=t_adapted):
                    self.assertAlmostEqual(self.sv.read("gw_dislocation_scale", env(t_felt, t_adapted)),
                                           model.scale(t_adapted, t_felt), places=9)
        self.assertEqual(self.sv.read("gw_dislocation_scale", env(1.005, 1.0)), 0)
        self.assertAlmostEqual(self.sv.read("gw_dislocation_scale", env(1.01, 1.0)), 0.01, places=9)
        self.assertEqual(self.sv.read("gw_dislocation_scale", env(2.5)), 0, "unset")

    def test_step_matches_the_model(self):
        for t_felt, t_adapted, adaptation in ((1.0, 0.0, 0.0), (2.4, 1.1, 0.05), (0.5, 2.0, 0.0), (3.0, 1.0, 2.0)):
            rate = min(1.0, max(0.0, model.RATE_BASE + adaptation))
            self.assertAlmostEqual(self.sv.read("gw_t_adapted_next", env(t_felt, t_adapted, adaptation)),
                                   model.step(t_adapted, t_felt, rate), places=9)
        # Unset, the step seeds at the felt anomaly: no gap, no shock.
        self.assertAlmostEqual(self.sv.read("gw_t_adapted_next", env(1.7)), 1.7, places=9)
        self.assertAlmostEqual(self.sv.read("gw_t_adapted_now", env(1.7)), 1.7, places=9)

    def test_no_country_adapts_to_nuclear_dust(self):
        """Owner, 2026-12-31: a nuclear winter costs in full until the sky clears, then leaves no warm gap. Dust raises
        the cap by its own depth on the cold side only."""
        winter = env(-4.0, 1.0, dust=5.0)   # 1.0 of warming the country is adapted to, under 5 degrees of dust
        self.assertAlmostEqual(self.sv.read("gw_dislocation_scale", winter), 5.0, places=9)
        self.assertAlmostEqual(self.sv.read("gw_t_adapted_next", winter), 1.0, places=9)
        self.assertAlmostEqual(self.sv.read("gw_t_adapted_now", env(-4.0, dust=5.0)), 1.0, places=9)
        self.assertAlmostEqual(self.sv.read("gw_dislocation_warm_gap", winter), 0.0, places=9)
        self.assertEqual(self.sv.read("gw_disp_dislocation_farms_pct", env(-7.0, 1.0, dust=8.0)), 100)
        # An aerosol cooling, and a warming under a little dust, keep the 2 degree cap.
        self.assertEqual(self.sv.read("gw_dislocation_scale", env(0.0, 3.0)), 2.0)
        self.assertEqual(self.sv.read("gw_dislocation_scale", env(4.0, 0.0, dust=0.5)), 2.0)

    def test_rate_reads_the_modifier(self):
        for adaptation, rate in ((0.0, 0.05), (0.05, 0.10), (2.0, 1.0), (-0.2, 0.0)):
            self.assertAlmostEqual(self.sv.read("gw_dislocation_rate", env(1.0, 1.0, adaptation)), rate, places=9)

    def test_rule_off_zeroes_dislocation(self):
        for t_adapted in (0.0, 1.0, 3.0):
            self.assertEqual(self.sv.read("gw_dislocation_scale", env(2.5, t_adapted, rule=False)), 0)
            self.assertEqual(self.sv.read("gw_dislocation_gap", env(2.5, t_adapted, rule=False)), 0)

    def test_constants_match_the_model(self):
        self.assertEqual(self.sv.read("gw_dislocation_rate_base", {}), model.RATE_BASE)
        self.assertEqual(self.sv.read("gw_dislocation_gap_max", {}), model.GAP_MAX)
        self.assertEqual(self.sv.read("gw_dislocation_min_gap", {}), model.MIN_GAP)
        body = block(EXTRA_MODIFIERS, "gw_climate_dislocation")
        import re
        fields = dict(re.findall(r"(\w+) = (-?[\d.]+)", body))
        self.assertEqual(set(fields), set(FIELDS))
        for field, effect in FIELDS.items():
            self.assertAlmostEqual(float(fields[field]), -model.EFFECTS[effect] / 100, places=12, msg=field)
        self.assertIn(f"country_climate_adaptation_rate_add = {model.RATE_ADAPTATION}",
                      block(EXTRA_MODIFIERS, "climate_adaptation_modifier"))

    def test_yearly_effect_snaps_when_rule_off(self):
        self.assertEqual(block(DISLOCATION_EFFECTS, "gw_dislocation_yearly_effect"),
                         "if = { limit = { NOT = { has_game_rule = global_warming_enabled } } "
                         "set_variable = { name = gw_t_adapted value = gw_felt_temperature_without_dust } "
                         "if = { limit = { has_variable = gw_t_warm_gap_last } remove_variable = gw_t_warm_gap_last } } "
                         "else = { if = { limit = { gw_dislocation_warm_gap >= gw_shock_min_gap "
                         "gw_dislocation_warm_gap_rise >= gw_shock_min_rise NOT = { has_variable = gw_shock_announced } "
                         "NOT = { is_country_type = decentralized } } "
                         "set_variable = { name = gw_shock_announced value = yes days = gw_shock_cooldown_days } "
                         "trigger_event = { id = environmentalism_events.24 } } "
                         "set_variable = { name = gw_t_warm_gap_last value = gw_dislocation_warm_gap } "
                         "set_variable = { name = gw_t_adapted value = gw_t_adapted_next } }")

    def test_rule_off_reset_snaps_every_country(self):
        """Review Focus 1, found writing Task 10's play-test row. With the rule off, the one global monthly pulse
        zeroes the emissions global, so the felt anomaly restarts at 0. A country whose yearly step hadn't come round
        kept its old adapted temperature, and with the rule back on took a cooling gap of the whole old anomaly (1.5 °C:
        -6% throughput, -22% farms). The reset snaps every country in the same block, after the mask is cleared, so
        no window remains."""
        from test_local_climate_comfort import squash
        body = squash(text(ROOT / "common" / "on_actions" / "extra_on_actions.txt"))
        pulse = body.index("global_warming_events_on_action = {")
        reset = body.index("set_global_variable = { name = greenhouse_gas_emissions value = 0 }", pulse)
        self.assertEqual(body[reset:reset + 200].split(" } } ")[0] + " } }",
                         "set_global_variable = { name = greenhouse_gas_emissions value = 0 } "
                         "gw_aerosol_clear_mask_effect = yes every_country = { gw_dislocation_seed_effect = yes } }")

    def test_monthly_seed_reads_the_felt_anomaly(self):
        from test_local_climate_comfort import squash
        self.assertEqual(block(DISLOCATION_EFFECTS, "gw_dislocation_seed_effect"),
                         "set_variable = { name = gw_t_adapted value = gw_felt_temperature_without_dust }")
        self.assertEqual(block(DISLOCATION_ON_ACTIONS, "gw_dislocation_seed_on_action"),
                         "trigger = { NOT = { has_variable = gw_t_adapted } } "
                         "effect = { gw_dislocation_seed_effect = yes }")
        self.assertEqual(block(DISLOCATION_ON_ACTIONS, "gw_dislocation_yearly_on_action"),
                         "effect = { gw_dislocation_yearly_effect = yes }")
        pulses = squash(text(DISLOCATION_ON_ACTIONS))
        self.assertIn("on_monthly_pulse_country = { on_actions = { gw_dislocation_seed_on_action } }", pulses)
        self.assertIn("on_yearly_pulse_country = { on_actions = { gw_dislocation_yearly_on_action } }", pulses)

    def test_uprising_copies_the_parent(self):
        on_start = block(ROOT / "common" / "on_actions" / "te_civil_war_on_actions.txt", "te_civil_war_on_start")
        self.assertIn("gw_dislocation_on_uprising = yes", on_start)
        self.assertEqual(block(DISLOCATION_EFFECTS, "gw_dislocation_on_uprising"),
                         "if = { limit = { exists = scope:target has_variable = gw_t_adapted } "
                         "scope:target = { set_variable = { name = gw_t_adapted value = ROOT.var:gw_t_adapted } } }")

    def test_entry_declares_dislocation(self):
        import re
        from test_local_climate_comfort import squash
        entry = squash(text(ROOT / "common" / "journal_entries" / "je_global_warming.txt"))
        self.assertIn("scaling_modifiers_while_active = { modifier = gw_climate_dislocation "
                      "value = { value = gw_dislocation_scale } }", entry)
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                self.assertIsNone(re.search(r"add_modifier\s*=\s*(\{\s*name\s*=\s*)?gw_climate_dislocation\b",
                                            text(path)), path.name)

    def test_adaptation_trades_flat_buffs(self):
        """Owner call 6: Climate Adaptation trades its flat mortality and standard of living for the faster
        adaptation and a quarter off the impact of droughts, heatwaves and floods."""
        body = block(EXTRA_MODIFIERS, "climate_adaptation_modifier")
        for gone in ("state_mortality_mult", "state_death_cause_chr_mult", "state_standard_of_living_add"):
            self.assertNotIn(gone, body)
        for harvest in ("drought", "heatwave", "flood"):
            self.assertIn(f"state_harvest_condition_{harvest}_impact_mult = -0.25", body)
        self.assertIn("country_authority_cost_add = 250", body)


WIDGET = ROOT / "gui" / "journal_entry_widgets" / "global_warming_widget.gui"
CELL_KEYS = ("gw_ov_dislocation_caption", "gw_ov_dislocation_word", "gw_ov_dislocation_adapted",
             "gw_ov_dislocation_third", "gw_cond_dislocation_tt", "gw_cond_dislocation_adapted_line")


def entry_value(name):
    return f"JournalEntry.GetCountry.MakeScope.ScriptValue('{name}')"


class Surface(unittest.TestCase):
    """Task 9: the Global Warming panel's Dislocation cell and Climate Adaptation's text (plan D6, D8)."""

    def cell(self):
        gui = text(WIDGET)
        i = gui.index('tooltip = "gw_cond_dislocation_tt"')
        start = gui.rindex("te_banking_ov_cell = {", 0, i)
        return gui[start:gui.index("### Row 2:", i)]

    def test_cell_reads_the_entry_country(self):
        """Every figure the cell and its hover read is the entry's own country's, so another market's Climate tab
        still shows the viewer's dislocation."""
        import re
        from test_local_climate_comfort import loc_value
        cell = self.cell()
        for key in ("gw_ov_dislocation_word", "gw_ov_dislocation_adapted", "gw_ov_dislocation_third"):
            self.assertIn(f'"{key}"', cell)
        reads = re.findall(r"([\w.]*)MakeScope\.ScriptValue", cell + "".join(loc_value(k) or "" for k in CELL_KEYS))
        self.assertTrue(reads)
        self.assertEqual(set(reads), {"JournalEntry.GetCountry."})
        self.assertIn(entry_value("gw_dislocation_gap"), loc_value("gw_ov_dislocation_word"))
        self.assertIn(f"GreaterThan_CFixedPoint({entry_value('gw_dislocation_scale')}, '(CFixedPoint)0')", cell)

    def test_tooltip_names_the_direction(self):
        """Warmer or cooler than the country is adapted to, by the sign of T_felt - T_adapted, so a cooling (a
        geoengineering ramp, a mask's first years) reads right; Adapted once the gap closes."""
        from test_local_climate_comfort import loc_value
        tooltip = loc_value("gw_cond_dislocation_tt")
        # Adapted first, as the cell says it, so a seeded country never reads "0.00 °C cooler" (review, 2026-12-09); the
        # direction nests in the false branch, the shape the tile's class chains use.
        self.assertIn(f"SelectLocalization(GreaterThan_CFixedPoint({entry_value('gw_dislocation_min_gap')}, "
                      f"{entry_value('gw_dislocation_gap')}), 'gw_cond_dislocation_adapted_line', "
                      f"SelectLocalization(GreaterThan_CFixedPoint({entry_value('gw_felt_temperature_signed')}, "
                      f"{entry_value('gw_t_adapted_now')}), 'gw_cond_dislocation_warmer', "
                      "'gw_cond_dislocation_cooler'))", tooltip)
        self.assertIn("adapted", loc_value("gw_cond_dislocation_adapted_line"))
        self.assertNotIn("°C", loc_value("gw_cond_dislocation_adapted_line"))
        self.assertIn("warmer", loc_value("gw_cond_dislocation_warmer"))
        self.assertIn("cooler", loc_value("gw_cond_dislocation_cooler"))
        for value in ("gw_t_adapted_now", "gw_felt_temperature_signed", "gw_dislocation_rate", "gw_dislocation_scale"):
            self.assertIn(entry_value(value), tooltip, value)
        self.assertIn("[GetStaticModifier('gw_climate_dislocation').GetDesc]", tooltip)
        # Without the policy, a line says it would double the rate.
        self.assertIn(f"SelectLocalization(GreaterThan_CFixedPoint({entry_value('gw_dislocation_rate')}, "
                      f"{entry_value('gw_dislocation_rate_base')}), 'gw_cond_dislocation_policy_on', "
                      "'gw_cond_dislocation_policy_off')", tooltip)
        self.assertIn("double", loc_value("gw_cond_dislocation_policy_off"))

    def test_third_line_is_the_farm_cost(self):
        from test_local_climate_comfort import ScriptValues
        sv = ScriptValues(DISLOCATION_VALUES)
        self.assertAlmostEqual(sv.read("gw_disp_dislocation_farms_pct", env(1.6, 1.0)), 0.6 * model.EFFECTS["farms"],
                               places=9)

    def test_adaptation_text_names_the_rate(self):
        """The policy's text splices the rate, base and with the policy, rather than typing a figure, and names the
        harvests, not the mortality or standard of living it gave before."""
        from test_local_climate_comfort import ScriptValues, loc_value
        desc = loc_value("GW_CLIMATE_ADAPTATION_DESC")
        for value in ("gw_dislocation_rate_base", "gw_dislocation_rate_with_adaptation"):
            self.assertIn(f"ScriptValue('{value}')", desc, value)
        for gone in ("mortality", "standard of living"):
            self.assertNotIn(gone, desc.lower())
        sv = ScriptValues(DISLOCATION_VALUES)
        self.assertEqual(sv.read("gw_dislocation_rate_adaptation", {}), model.RATE_ADAPTATION)
        self.assertAlmostEqual(sv.read("gw_dislocation_rate_with_adaptation", {}),
                               model.RATE_BASE + model.RATE_ADAPTATION, places=12)


if __name__ == "__main__":
    unittest.main()
