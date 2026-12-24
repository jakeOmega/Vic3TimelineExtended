"""Private Actors: the nuclear hooks (the systems-integration scoping's nukes points 1 and 2 and its UN point 2, the
owner's answers of 2026-12-11; docs/systems/mod_systems/private_actors.md § Nuclear Weapons and the UN).

Two halves. Standing policy: seven policy-stance rows (the programme, the arsenal, High Alert, No First Use, a frozen
programme, disarmament and the UN's ban) on the Anti-War Movement's organization, and arms firms for the programme's
money. One-off: a nuclear strike, or an ultimatum, moves the Anti-War organization once (Grievance, outrage, a ledger
line the Year in Brief counts). Pinned here:

- the rows' terms and in-force tests, each off with the nuclear rule;
- the shock's call sites: once a launch in nd_record_nuclear_use (half for an answer), once an ultimatum inside
  nd_crisis_open's click-only fence and in nd_crisis_act_go_public, never for a private warning;
- both ends: the act's hover names the reaction, the ledger has its three lines, the brief counts them.

Run: .venv/bin/python -m pytest test_pa_nuclear.py -q
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import private_actors_config as cfg  # noqa: E402


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8-sig")


def body(relative: str, name: str) -> str:
    return read(relative).split(f"\n{name} = {{", 1)[1].split("\n}", 1)[0]


def loc() -> dict:
    out = {}
    for path in (ROOT / "localization" / "english").glob("*.yml"):
        out.update(dict(re.findall(r'^ ([\w.]+):\d* "(.*)"', path.read_text(encoding="utf-8-sig"), re.M)))
    return out


NK_T = "common/scripted_triggers/te_pa_nk_triggers.txt"
NK_E = "common/scripted_effects/te_pa_nk_effects.txt"
ND_E = "common/scripted_effects/nuclear_deterrence_effects.txt"
NC_E = "common/scripted_effects/nuclear_crisis_effects.txt"
AW = "movement_anti_war"


class RowsTest(unittest.TestCase):
    ROWS = {r.id: r for r in cfg.POLICY_STANCES if r.system == "nuclear"}

    def test_the_rows(self):
        stances = {i: {(k, key): w for k, key, w in r.terms} for i, r in self.ROWS.items()}
        self.assertEqual(stances, {
            "nuclear_programme": {("org", AW): -1, ("firm", "military"): 1},
            "nuclear_arsenal": {("org", AW): -1},
            "nuclear_high_alert": {("org", AW): -2},
            "nuclear_no_first_use": {("org", AW): 1},
            "nuclear_freeze": {("org", AW): 2},
            "nuclear_disarmament": {("org", AW): 2},
            "nuclear_ban": {("org", AW): 2},
        })

    def test_anti_war_is_hosted(self):
        self.assertEqual(cfg.ORG_ARCHETYPE[AW][0], "reform")
        self.assertEqual(cfg.PS_FIRM_LABELS["military"], "arms firms")

    def test_each_test_asks_the_nuclear_rule(self):
        text = read(NK_T)
        for name in ("te_pa_nk_programme_on", "te_pa_nk_alert_on", "te_pa_nk_nfu_on", "te_pa_nk_freeze_on",
                     "te_pa_nk_disarm_on"):
            b = body(NK_T, name)
            self.assertTrue(any(k in b for k in ("nd_is_armed = yes", "nuclear_program_has_programme = yes",
                                                 "has_game_rule = nuclear_weapons_enabled")), name)
        self.assertIn("var:nuclear_weapons_program_funding > 0", body(NK_T, "te_pa_nk_programme_on"))
        self.assertIn("nd_taboo_is_former_nuclear_state = yes", text)
        # the ban's own test reads the UN's convention in force
        self.assertIn("has_global_variable = un_agency_tpnw",
                      body("common/scripted_triggers/nuclear_taboo_triggers.txt", "nd_taboo_is_ban_party"))


class ShockTest(unittest.TestCase):
    def test_the_shock(self):
        b = body(NK_E, "te_pa_nk_shock")
        self.assertIn("te_pa_on = yes", b)
        for k in ("te_pa_nk_reacts = yes", "te_pa_orgv_griev_violence = { BY = te_pa_nk_$K$_griev }",
                  "te_pa_orgv_outrage = { TO = te_pa_nk_$K$_outrage_after }", "te_pa_ledger_firm = { VERB = $VERB$ }",
                  "te_pa_row_sync = yes", "save_scope_as = te_pa_home"):
            self.assertIn(k, b)
        reacts = body(NK_T, "te_pa_nk_reacts")
        self.assertIn(f"is_political_movement_type = {AW}", reacts)
        self.assertIn("te_pa_org_frozen = no", reacts)

    def test_once_a_launch(self):
        b = body(ND_E, "nd_record_nuclear_use")
        self.assertIn("te_pa_nk_shock_tt = { K = use }", b)
        hidden = b.split("hidden_effect = {", 1)[1]
        retal = hidden.index("te_pa_nk_shock = { K = retal VERB = 455 }")
        use = hidden.index("te_pa_nk_shock = { K = use VERB = 454 }")
        self.assertLess(hidden.index("nd_was_struck_by = { ENEMY = $VICTIM$ }"), retal)
        self.assertLess(retal, use)

    def test_an_ultimatum_not_a_private_warning(self):
        opened = body(NC_E, "nd_crisis_open")
        fence = opened.split("limit = { has_variable = nd_crisis_open_click }", 1)[1]
        public = fence.split("nd_taboo_ledger_add_weighted = { POINTS = nd_taboo_ledger_ultimatum }", 1)[1]
        public = public.split("else", 1)[0]
        self.assertIn("te_pa_nk_shock = { K = threat VERB = 456 }", public)
        self.assertEqual(opened.count("te_pa_nk_shock ="), 1)
        preview = body(NC_E, "nd_crisis_preview")
        self.assertIn("te_pa_nk_shock_tt = { K = threat }", preview.split("else", 1)[0])
        go = body(NC_E, "nd_crisis_act_go_public")
        self.assertIn("te_pa_nk_shock_tt = { K = threat }", go)
        self.assertIn("te_pa_nk_shock = { K = threat VERB = 456 }", go.split("hidden_effect = {", 1)[1])

    def test_sizes(self):
        vals = read("common/script_values/te_pa_nk_values.txt")
        for k, g, o in (("use", 2, 10), ("retal", 1, 5), ("threat", 1, 5)):
            self.assertIn(f"te_pa_nk_{k}_griev = {g}\n", vals)
            self.assertIn(f"te_pa_nk_{k}_outrage = {o}\n", vals)
            self.assertIn(f"te_pa_nk_{k}_outrage_after = {{", vals)


class SurfacesTest(unittest.TestCase):
    def test_the_hovers_and_the_ledger(self):
        keys = loc()
        for k in ("te_pa_nk_use_tt", "te_pa_nk_threat_tt", "te_pa_ledger_verb_454", "te_pa_ledger_verb_455",
                  "te_pa_ledger_verb_456", "te_pa_brief_line_nuke"):
            self.assertIn(k, keys)
        custom = read("common/customizable_localization/te_pa_custom_loc.txt")
        for v in (454, 455, 456):
            self.assertIn(f"localization_key = te_pa_ledger_verb_{v}", custom)

    def test_the_brief_counts_them(self):
        note = body("common/scripted_effects/te_pa_brief_effects.txt", "te_pa_brief_note_count")
        self.assertIn("local_var:te_pa_br_v >= 454", note)
        self.assertIn("local_var:te_pa_br_v <= 456", note)
        self.assertIn("te_pa_brief_count = { K = nuke }", note)


class PlotTest(unittest.TestCase):
    """Step 4: loose-warhead plots come from actors (the scoping doc's nukes point 3)."""

    def test_gate(self):
        gate = body("common/scripted_triggers/nuclear_loose_triggers.txt", "nd_loose_plot_possible")
        self.assertIn("te_pa_nk_plot_allowed = yes", gate)
        allowed = body("common/scripted_triggers/te_pa_nk_triggers.txt", "te_pa_nk_plot_allowed")
        self.assertIn("NOT = { te_pa_on = yes }", allowed)
        self.assertIn("te_pa_nk_has_carrier = yes", allowed)
        org = body("common/scripted_triggers/te_pa_nk_triggers.txt", "te_pa_nk_carrier_org")
        self.assertIn("te_pa_osa_armed = yes", org)
        self.assertIn(f"te_pa_gen_org_arch = {cfg.ORG_ARCHETYPE_N['vanguard']}", org)
        net = body("common/scripted_triggers/te_pa_nk_triggers.txt", "te_pa_nk_carrier_net")
        self.assertIn("te_crim_v_stage >= 3", net)

    def test_pick_foil_and_log(self):
        surface = body("common/scripted_effects/nuclear_loose_effects.txt", "nd_loose_surface")
        pick, rest = surface.split("te_pa_on = yes", 1)
        roll, after = rest.split("chance = nd_loose_foil_chance", 1)
        self.assertIn("save_scope_as = te_pa_home", after.split("set_variable = { name = nd_loose_attribution value = 3 }", 1)[0])
        foil = body("common/script_values/nuclear_loose_values.txt", "nd_loose_foil_chance")
        self.assertLess(foil.index("add = te_pa_nk_foil_term"), foil.index("max = 75"))
        log = body("common/scripted_effects/nuclear_loose_effects.txt", "nd_loose_surface")
        self.assertIn("VERB = 475", log)
        self.assertIn("VERB = 476", log)

    def test_surfaces(self):
        keys = loc()
        for key in ("te_pa_ledger_verb_475", "te_pa_ledger_verb_476", "te_pa_brief_line_plot", "te_pa_nk_plot_line",
                    "te_pa_nk_plot_line_tt"):
            self.assertIn(key, keys)
        brief = read("common/scripted_effects/te_pa_brief_effects.txt")
        self.assertIn("te_pa_brief_roll_one = { K = plot CODE = 13 }", brief)
        for gui in ("gui/te_pa_movement.gui", "gui/te_pa_ca.gui"):
            self.assertIn("te_pa_r_nk_plot", read(gui))
        self.assertIn("te_pa_nk_carrier_org = yes }", read("common/scripted_effects/te_pa_core_effects.txt"))
        self.assertIn("te_pa_nk_carrier_net = yes }", read("common/scripted_effects/te_pa_ca_effects.txt"))


if __name__ == "__main__":
    unittest.main()
