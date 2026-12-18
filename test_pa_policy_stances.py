"""Private Actors: the policy-stance table (private_actors_config.POLICY_STANCES; docs/systems/mod_systems/
private_actors.md § The policy-stance table; the systems-integration scoping's shared piece 1, the owner, 2026-12-11).

Each row is a government policy outside the laws (the climate policies first) and a stance of -2 to +2 for each kind
of actor it touches. gen_private_actors writes the stance values, the in-force triggers, the row's fields, the page
hover's lines and the system side's line. What is pinned here:

- every row names a scripted trigger that exists, a loc key that exists, and has its system-side line spliced into
  every hover it lists (the rule for every hook: the link shows from both ends);
- the generated script holds one stance, one in-force trigger and one row field a row, every kind gate tested first;
- the yearly step sits in te_pa_fv_turn (every kind's turn) and the row copy beside te_pa_gen_pv_row_copy at every
  site, so firms, organizations and container actors all read and show it;
- each of the three actor pages draws the Policies line, and the numbers it states come from the config;
- the AI's sums: every kind adds its weighted stance each quarter, and each climate will reads its row's sum.

Run: .venv/bin/python -m pytest test_pa_policy_stances.py -q
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import private_actors_config as cfg  # noqa: E402

# The rows of policies in force; a UN vote's row (topic) is never in force, so it has no trigger, splices or row field
STANDING = tuple(r for r in cfg.POLICY_STANCES if r.active)
VOTES = tuple(r for r in cfg.POLICY_STANCES if r.topic)

LOC_DIR = ROOT / "localization" / "english"
LOC_LINE = re.compile(r'^ ([\w.]+):\d* "(.*)"', re.M)


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8-sig")


def loc() -> dict:
    out = {}
    for path in LOC_DIR.glob("*.yml"):
        for key, value in LOC_LINE.findall(path.read_text(encoding="utf-8-sig")):
            out[key] = value
    return out


def scripted_triggers() -> set:
    names = set()
    for path in (ROOT / "common" / "scripted_triggers").glob("*.txt"):
        names.update(re.findall(r"^(\w+)\s*=\s*\{", path.read_text(encoding="utf-8-sig"), re.M))
    return names


class TableTest(unittest.TestCase):
    def test_rows_are_well_formed(self):
        import gen_private_actors as gen
        rows = gen.ps_rows()
        self.assertTrue(rows)
        self.assertEqual(len({r.id for r in rows}), len(rows))

    def test_active_triggers_exist(self):
        names = scripted_triggers()
        for row in STANDING:
            trigger = row.active.split("=")[0].strip()
            self.assertIn(trigger, names, f"{row.id}: {trigger} is no scripted trigger")

    def test_names_and_splices(self):
        keys = loc()
        for row in VOTES:
            self.assertIn(row.name, keys, f"{row.id}: no loc key {row.name}")
            self.assertIn(f"te_pa_gen_ps_un_tt_{row.id}", keys)
        for row in STANDING:
            self.assertIn(row.name, keys, f"{row.id}: no loc key {row.name}")
            self.assertTrue(row.splices, f"{row.id}: no system-side hover lists its line")
            for key in row.splices:
                self.assertIn(key, keys, f"{row.id}: no loc key {key}")
                self.assertIn(f"$te_pa_gen_ps_sys_{row.id}$", keys[key],
                              f"{key} does not splice the actors' line for {row.id}")
            self.assertIn(f"te_pa_gen_ps_sys_{row.id}", keys)
            self.assertIn(f"te_pa_gen_ps_line_{row.id}", keys)
            self.assertIn(f"'te_pa_gen_ps_line_{row.id}'", keys["te_pa_gen_ps_lines"])


class GeneratedTest(unittest.TestCase):
    def test_one_of_each_a_row(self):
        values = read("common/script_values/te_pa_gen_values.txt")
        triggers = read("common/scripted_triggers/te_pa_gen_triggers.txt")
        effects = read("common/scripted_effects/te_pa_gen_effects.txt")
        for row in VOTES:
            self.assertEqual(values.count(f"\nte_pa_gen_ps_s_{row.id} = {{"), 1, row.id)
            self.assertNotIn(f"\nte_pa_gen_ps_{row.id} = {{", values)
            self.assertIn(f"has_tag = {row.topic} }} }} add = te_pa_gen_ps_s_{row.id}", values)
            self.assertIn(f"custom_tooltip = te_pa_gen_ps_un_tt_{row.id}", effects)
        for row in STANDING:
            self.assertEqual(values.count(f"\nte_pa_gen_ps_s_{row.id} = {{"), 1, row.id)
            self.assertEqual(values.count(f"\nte_pa_gen_ps_{row.id} = {{"), 1, row.id)
            self.assertEqual(triggers.count(f"\nte_pa_gen_ps_on_{row.id} = {{"), 1, row.id)
            self.assertIn(f"name = te_pa_r_ps_{row.id} value = scope:te_pa_r_ps_{row.id}_now", effects)

    def test_in_force_reads_the_home_country_by_kind(self):
        triggers = read("common/scripted_triggers/te_pa_gen_triggers.txt")
        for row in STANDING:
            body = triggers.split(f"\nte_pa_gen_ps_on_{row.id} = {{", 1)[1].split("\n}", 1)[0]
            # a container actor has no owner link: its parent is its country
            self.assertIn(f"limit = {{ te_pa_is_ca = yes }} parent ?= {{ {row.active} }}", body)
            self.assertIn(f"trigger_else = {{ owner ?= {{ {row.active} }} }}", body)

    def test_totals_are_capped(self):
        values = read("common/script_values/te_pa_gen_values.txt")
        cap = cfg.NUMBERS["ps_points_cap"]
        for name in ("te_pa_gen_ps_for", "te_pa_gen_ps_against"):
            body = values.split(f"\n{name} = {{", 1)[1].split("\n}", 1)[0]
            self.assertIn(f"max = {cap}", body)


class WiringTest(unittest.TestCase):
    def test_yearly_step_in_the_shared_favor_turn(self):
        text = read("common/scripted_effects/te_pa_favor_effects.txt")
        body = text.split("\nte_pa_fv_turn = {", 1)[1].split("\n}", 1)[0]
        self.assertIn("te_pa_pv_griev_add = { BY = te_pa_gen_ps_griev_value }", body)
        self.assertIn("te_pa_favor_set = { BY = te_pa_ps_fv_by WHY = earned }", body)
        # the support's Favor is quiet, like Favored's point: it does not restart the fade's grace
        step = body.split("te_pa_gen_ps_fv_value > 0", 1)[1].split("remove_variable = te_pa_fv_quiet", 1)[0]
        self.assertIn("set_variable = { name = te_pa_fv_quiet value = 1 }", step)

    def test_row_copy_beside_every_grants_copy(self):
        for relative in ("common/scripted_effects/te_pa_core_effects.txt",
                         "common/scripted_effects/te_pa_ca_effects.txt"):
            text = read(relative)
            self.assertEqual(text.count("te_pa_gen_pv_row_copy = yes"), text.count("te_pa_gen_ps_row_copy = yes"),
                             relative)
        total = sum(read(r).count("te_pa_gen_ps_row_copy = yes")
                    for r in ("common/scripted_effects/te_pa_core_effects.txt",
                              "common/scripted_effects/te_pa_ca_effects.txt"))
        self.assertEqual(total, 3, "the firm's, the organization's and the container actor's rows")

    def test_each_actor_page_draws_the_line(self):
        for relative in ("gui/te_pa_window.gui", "gui/te_pa_movement.gui", "gui/te_pa_ca.gui"):
            text = read(relative)
            self.assertIn('text = "te_pa_ps_line"', text, relative)
            self.assertIn('tooltip = "te_pa_ps_line_tt"', text, relative)

    def test_hover_reads_the_numbers(self):
        keys = loc()
        tt = keys["te_pa_ps_line_tt"]
        for name in ("te_pa_gen_ps_griev_per_point", "te_pa_gen_ps_fv_per_point", "te_pa_gen_ps_points_cap"):
            self.assertIn(f"ScriptValue('{name}')", tt)
        self.assertIn("$te_pa_gen_ps_lines$", tt)


def effect_body(relative: str, name: str) -> str:
    text = read(relative)
    return text.split(f"\n{name} = {{", 1)[1].split("\n}", 1)[0]


class AiSumTest(unittest.TestCase):
    """The global warming hooks' point 3: each quarter the country sums its actors' weighted stances per row
    (te_pa_ps_ai_<id>), and each climate will reads it as a signal."""

    CORE = "common/scripted_effects/te_pa_core_effects.txt"

    def test_quarter_order(self):
        body = effect_body(self.CORE, "te_pa_quarter")
        start = body.index("te_pa_gen_ps_ai_start = yes")
        add = body.index("te_pa_gen_ps_ai_add = yes")
        ca = body.index("te_pa_ca_quarter = yes")
        end = body.index("te_pa_gen_ps_ai_end = yes")
        self.assertLess(start, add)
        self.assertLess(ca, end, "the sum is written after the container actors have added theirs")
        self.assertEqual(body.count("te_pa_gen_ps_ai_add = yes"), 1, "the firm walk alone, in te_pa_quarter")

    def test_every_kind_adds(self):
        ma = effect_body("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_quarter_one")
        self.assertIn("te_pa_gen_ps_ai_add = yes", ma)
        self.assertLess(ma.index("te_pa_gen_ps_ai_add = yes"), ma.rindex("te_pa_row_sync = yes"))
        ca = effect_body("common/scripted_effects/te_pa_ca_effects.txt", "te_pa_ca_quarter")
        self.assertIn("te_pa_gen_ps_ai_add = yes", ca)

    def test_teardown_clears(self):
        self.assertIn("te_pa_gen_ps_ai_clear = yes", effect_body(self.CORE, "te_pa_teardown"))

    def test_generated_per_row(self):
        gen = read("common/scripted_effects/te_pa_gen_effects.txt")
        for row in cfg.POLICY_STANCES:
            self.assertIn(f"te_pa_ps_ai_acc_{row.id}", gen, row.id)
            self.assertIn(f"name = te_pa_ps_ai_{row.id}", gen, row.id)

    def test_each_will_reads_its_sum(self):
        text = read("common/script_values/global_warming_ai_values.txt")
        for row in cfg.POLICY_STANCES:
            if row.system != "global_warming":
                continue
            sig = f"gw_ai_sig_actors_{row.id}"
            self.assertIn(f"{sig} = {{", text, row.id)
            self.assertIn(f"var:te_pa_ps_ai_{row.id}", text.split(f"{sig} = {{", 1)[1].split("\n}", 1)[0])
            will = text.split(f"\ngw_ai_will_{row.id} = {{", 1)[1].split("\n}", 1)[0]
            self.assertIn(f"value = {sig}", will, row.id)

    def test_weight_by_kind(self):
        body = read("common/script_values/te_pa_favor_values.txt").split("\nte_pa_ps_weight = {", 1)[1].split("\n}", 1)[0]
        for reading in ("te_pa_v_stand", "te_pa_v_org", "te_pa_v_power", "te_pa_is_ca = yes", "te_pa_is_ma = yes"):
            self.assertIn(reading, body)


if __name__ == "__main__":
    unittest.main()
