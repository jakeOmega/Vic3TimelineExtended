"""Private Actors, privileges and liabilities: the chassis, the four grants folded into it and National Champion
(docs/superpowers/specs/2026-12-07-pa-privileges-design.md, package 1 of § 14; docs/systems/mod_systems/private_actors.md
§ Privileges and Liabilities).

What is pinned here:

- the table (private_actors_config.PV_GRANTS): every grant's variable, side and weight, and the tenure cap's rule (§ 5.2:
  no one privilege reaches the overmighty line alone, however old, nor do two of the lightest);
- the generated figures: each grant's has, age, tenure factors, part, upkeep and revocation cost, from the table, and
  the actor's Entrenchment, Burden and counts summing each grant of its kind;
- storage: each grant's variable holds the month it began, written where it is granted, and shifted on a resume
  (a firm's by te_pa_pv_resume, an organization's by the chassis' MA_MONTH_STAMPS); the save's migration stamps the old
  1s and names the champions the Favored posture made;
- the readers: Dirigiste Policy's lawful cartel and the exemption's immunity read the champion, not the posture; Ease
  the Cartel prices the cartel by the same test; an AI government gives one actor one privilege at most (reason 23);
- the upkeep: four country modifiers with one refresh site (ROOT-guarded, removed before added, deferred inside the
  pulse to its end), a resentful group's ladder of literals, the teardown and the law's price on a champion;
- Entrenchment's and Favor's readers: the resting level, Boldness's two terms and the price term, by a model;
- the surfaces: the grants card's buttons under the own-country guard, the ledger's verbs, the concepts.

Run: .venv/bin/python -m pytest test_pa_privileges.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import private_actors_config as cfg  # noqa: E402
import test_pa_org  # noqa: E402

PV_EFFECTS = "common/scripted_effects/te_pa_pv_effects.txt"
PV_TRIGGERS = "common/scripted_triggers/te_pa_pv_triggers.txt"
PV_VALUES = "common/script_values/te_pa_pv_values.txt"
GEN_VALUES = "common/script_values/te_pa_gen_values.txt"
GEN_EFFECTS = "common/scripted_effects/te_pa_gen_effects.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
TRUST_TRIGGERS = "common/scripted_triggers/te_pa_trust_triggers.txt"
FAVOR_VALUES = "common/script_values/te_pa_favor_values.txt"
FAVOR_EFFECTS = "common/scripted_effects/te_pa_favor_effects.txt"
MOVES_VALUES = "common/script_values/te_pa_moves_values.txt"
MODIFIERS = "common/static_modifiers/te_pa_modifiers.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
GUI = "gui/te_pa_widgets.gui"
AXES = {"auth": "country_authority_cost_add", "bur": "country_bureaucracy_cost_add", "exp": "country_expenses_add",
        "legit": "country_legitimacy_base_add"}


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def no_comments(src: str) -> str:
    return re.sub(r"#[^\n]*", "", src)


def flat(src: str) -> str:
    return re.sub(r"\s+", " ", no_comments(src)).strip()


def block(rel: str, name: str) -> str:
    """The body of a top-level `name = { ... }` in a file, braces balanced."""
    src = no_comments(text(rel))
    m = re.search(rf"(?m)^{re.escape(name)} = \{{", src)
    assert m, f"{name} not in {rel}"
    depth, i = 0, m.end() - 1
    for j in range(i, len(src)):
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                return src[i + 1:j]
    raise AssertionError(f"{name}: unbalanced")


def numbers(rel: str) -> dict:
    return {k: float(v) for k, v in re.findall(r"(?m)^(\w+) = (-?[\d.]+)\s*$", no_comments(text(rel)))}


def values(*rels: str) -> dict:
    merged = {}
    for rel in rels:
        p = ParadoxFileParser()
        merged.update(p.parse_object(p.tokenize("{" + text(rel) + "}"))[0])
    return merged


class TableTest(unittest.TestCase):
    def test_the_four_folded_and_the_champion(self):
        grants = {g.id: g for g in cfg.PV_GRANTS}
        self.assertEqual(list(grants), ["charter", "champ", "levy", "recog", "ban"])
        self.assertEqual({g.id: (g.kind, g.side, g.var) for g in cfg.PV_GRANTS}, {
            "charter": ("firm", "privilege", "te_pa_charter"),
            "champ": ("firm", "privilege", "te_pa_pv_champ"),
            "levy": ("firm", "liability", "te_pa_levy"),
            "recog": ("org", "privilege", "te_pa_org_recog"),
            "ban": ("org", "liability", "te_pa_org_banned"),
        })
        for g in cfg.PV_GRANTS:
            with self.subTest(grant=g.id):
                self.assertIn(g.weight, (1, 2))
                self.assertIn(g.side, ("privilege", "liability"))
                self.assertEqual(len(g.names), 3)
                self.assertTrue(g.why)
                if g.side == "liability":
                    self.assertEqual(g.revoke, (0, 0, 0), "lifting a liability costs nothing")
                    self.assertTrue(g.modes)
                else:
                    self.assertEqual(g.modes, ())
                    griev, favor, appr = g.revoke
                    self.assertGreater(griev, 0)
                    self.assertLess(favor, 0)
                    self.assertLessEqual(appr, 0)
                for axis, base in g.upkeep:
                    self.assertIn(axis, cfg.PV_AXES)
                    self.assertGreater(base, 0)
        self.assertEqual(cfg.PV_AXES, tuple(AXES))

    def test_no_one_privilege_and_no_two_of_the_lightest_reach_the_line(self):
        n = numbers(PV_VALUES)
        top = 1 + n["te_pa_pv_tf_entr_rise"]
        weights = [g.weight for g in cfg.PV_GRANTS if g.side == "privilege"]
        self.assertLess(max(weights) * top, n["te_pa_pv_line"])
        self.assertLess(2 * min(weights) * top, n["te_pa_pv_line"])
        # but two of the heaviest, old enough, do: the overmighty line is reachable
        self.assertGreaterEqual(2 * max(weights) * top, n["te_pa_pv_line"])


class GeneratedTest(unittest.TestCase):
    def test_each_grant_has_its_figures(self):
        gen = flat(text(GEN_VALUES))
        for g in cfg.PV_GRANTS:
            with self.subTest(grant=g.id):
                self.assertIn(f"te_pa_gen_pv_{g.id}_weight = {g.weight}", gen)
                self.assertIn(f"te_pa_gen_pv_has_{g.id} = {{ value = 0 if = {{ limit = {{ has_variable = {g.var} }} "
                              "value = 1 } }", gen)
                self.assertIn(f"if = {{ limit = {{ has_variable = {g.var} }} value = te_history_month_index subtract = "
                              f"var:{g.var} min = 0 }}", flat(block(GEN_VALUES, f"te_pa_gen_pv_age_{g.id}")))
                self.assertEqual(flat(block(GEN_VALUES, f"te_pa_gen_pv_tf_{g.id}")),
                                 f"value = te_pa_gen_pv_age_{g.id} divide = te_pa_pv_tenure_months max = 1 "
                                 "multiply = te_pa_pv_tf_entr_rise add = 1")
                if g.side == "privilege":
                    self.assertIn(f"value = te_pa_gen_pv_tf_{g.id} multiply = {g.weight}",
                                  flat(block(GEN_VALUES, f"te_pa_gen_pv_part_{g.id}")))
                    mult = flat(block(GEN_VALUES, f"te_pa_gen_pv_rv_mult_{g.id}"))
                    self.assertEqual(mult, f"value = te_pa_gen_pv_entr_value subtract = te_pa_gen_pv_part_{g.id} "
                                           "min = 0 divide = te_pa_pv_fallout_div add = 1 "
                                           f"multiply = te_pa_gen_pv_tfr_{g.id}")
                    griev, favor, appr = g.revoke
                    self.assertIn(f"te_pa_gen_pv_{g.id}_rv_griev = {griev}", gen)
                    self.assertIn(f"te_pa_gen_pv_{g.id}_rv_favor = {favor}", gen)
                    self.assertIn(f"te_pa_gen_pv_{g.id}_rv_appr = {appr}", gen)
                    self.assertIn("round = yes min = te_pa_pv_appr_most_neg",
                                  flat(block(GEN_VALUES, f"te_pa_gen_pv_rva_{g.id}")))
                for axis, base in g.upkeep:
                    self.assertIn(f"te_pa_gen_pv_{g.id}_up_{axis} = {base}", gen)
                    self.assertIn(f"if = {{ limit = {{ has_variable = {g.var} }} add = {{ value = "
                                  f"te_pa_gen_pv_{g.id}_up_{axis} multiply = te_pa_gen_pv_law_{g.id} }} }}",
                                  flat(block(GEN_VALUES, f"te_pa_gen_pv_up_{axis}_value")))
                law = flat(block(GEN_VALUES, f"te_pa_gen_pv_law_{g.id}"))
                if g.law_priced:
                    self.assertIn(f"add = modifier:country_pv_{g.id}_cost_mult", law)
                self.assertIn("min = te_pa_pv_law_floor", law)

    def test_the_actors_sums_count_each_grant_of_its_kind(self):
        entr = flat(block(GEN_VALUES, "te_pa_gen_pv_entr_value"))
        burden = flat(block(GEN_VALUES, "te_pa_gen_pv_burden_value"))
        held = flat(block(GEN_VALUES, "te_pa_gen_pv_held_n"))
        priv = flat(block(GEN_VALUES, "te_pa_gen_pv_priv_n"))
        for g in cfg.PV_GRANTS:
            with self.subTest(grant=g.id):
                self.assertIn(f"has_variable = {g.var} }} add = 1", held)
                if g.side == "privilege":
                    self.assertIn(f"add = te_pa_gen_pv_part_{g.id}", entr)
                    self.assertIn(f"has_variable = {g.var} }} add = 1", priv)
                    self.assertNotIn(g.var, burden)
                else:
                    self.assertIn(f"has_variable = {g.var} }} add = {g.weight}", burden)
                    self.assertNotIn(g.var, priv)
        # each kind's grants in its own branch: a firm's under te_pa_is_ma = no, an organization's under yes
        firm, org = entr.split("else_if")
        for g in cfg.PV_GRANTS:
            if g.side == "privilege":
                self.assertIn(f"te_pa_gen_pv_part_{g.id}", firm if g.kind == "firm" else org)

    def test_the_rows_copy_every_grant(self):
        copy = flat(block(GEN_EFFECTS, "te_pa_gen_pv_row_copy"))
        for g in cfg.PV_GRANTS:
            with self.subTest(grant=g.id):
                self.assertIn(f"set_variable = {{ name = te_pa_r_pv_{g.id} value = scope:te_pa_r_pv_{g.id}_now }}",
                              copy)
        for field in ("te_pa_r_pv_e", "te_pa_r_pv_b", "te_pa_r_pv_n", "te_pa_r_pv_priv_n", "te_pa_r_fv_rest"):
            self.assertIn(f"name = {field} value = scope:{field}_now", copy)
        sync = flat(block(CORE_EFFECTS, "te_pa_row_sync"))
        self.assertEqual(sync.count("te_pa_gen_pv_row_copy = yes"), 2, "a firm's row and a movement actor's")


class StorageTest(unittest.TestCase):
    def test_each_grant_is_stamped_with_its_month(self):
        stamped = set()
        for path in (ROOT / "common/scripted_effects").glob("te_pa_*.txt"):
            stamped |= set(re.findall(r"name = (\w+) value = te_history_month_index", no_comments(
                path.read_text(encoding="utf-8-sig"))))
        for g in cfg.PV_GRANTS:
            with self.subTest(grant=g.id):
                self.assertIn(g.var, stamped)
        # no grant is written as a flag of 1 any more (the readers compare months)
        for path in (ROOT / "common").rglob("te_pa_*.txt"):
            src = no_comments(path.read_text(encoding="utf-8-sig"))
            for g in cfg.PV_GRANTS:
                self.assertNotIn(f"name = {g.var} value = 1 ", src, path.name)

    def test_a_firms_grants_shift_on_a_resume(self):
        resume = flat(block(PV_EFFECTS, "te_pa_pv_resume"))
        for g in cfg.PV_GRANTS:
            if g.kind == "firm":
                self.assertIn(f"te_pa_month_shift = {{ VAR = {g.var} }}", resume)
        self.assertIn("te_pa_month_shift = { VAR = te_pa_pv_ai_again }", resume)
        self.assertIn("te_pa_pv_resume = yes", flat(block(CORE_EFFECTS, "te_pa_resume")))
        for g in cfg.PV_GRANTS:
            if g.kind == "org":
                self.assertIn(g.var, cfg.MA_MONTH_STAMPS)

    def test_the_migration_runs_once_and_stamps_the_old_flags(self):
        mig = flat(block(PV_EFFECTS, "te_pa_pv_migrate_if"))
        self.assertIn("NOT = { has_variable = te_pa_pv_v1 }", mig)
        self.assertIn("set_variable = { name = te_pa_pv_v1 value = 1 }", mig)
        for var in ("te_pa_charter", "te_pa_levy"):
            self.assertIn(f"var:{var} ?= 1", mig)
            self.assertIn(f"set_variable = {{ name = {var} value = te_history_month_index }}", mig)
        # a player's Favored firm whose cartel the posture made lawful becomes a champion, ledger line 484
        self.assertIn("var:te_pa_posture ?= 1", mig)
        self.assertIn("te_pa_pv_champ_set = { VERB = 484 }", mig)
        self.assertIn("te_pa_pv_migrate_if = yes", flat(block(CORE_EFFECTS, "te_pa_monthly")))


class ReadersTest(unittest.TestCase):
    def test_the_champion_not_the_posture_makes_the_cartel_lawful(self):
        lawful = flat(block(TRUST_TRIGGERS, "te_pa_cartel_lawful"))
        self.assertIn("AND = { owner = { has_law = law_type:law_dirigisme } has_variable = te_pa_pv_champ }", lawful)
        immune = flat(block(TRUST_TRIGGERS, "te_pa_cartel_immune"))
        self.assertIn("has_variable = te_pa_pv_champ", immune)
        for name, body in (("te_pa_cartel_lawful", lawful), ("te_pa_cartel_immune", immune)):
            self.assertNotIn("te_pa_posture", body, name)
        self.assertEqual(flat(block(TRUST_TRIGGERS, "te_pa_cartel_proven_by_grant")), "te_pa_cartel_lawful = yes")
        self.assertIn("limit = { te_pa_cartel_lawful = yes } add = te_pa_fv_ease_lawful",
                      flat(block(FAVOR_VALUES, "te_pa_fv_ease_against")))

    def test_the_champions_law(self):
        law = flat(block(PV_TRIGGERS, "te_pa_pv_champ_law"))
        self.assertIn("te_pa_dominance_illegal = no", law)
        self.assertIn("has_law = law_type:law_dirigisme", law)
        self.assertIn("has_amendment = amendment_type:amendment_national_champion_exemption", law)
        month = flat(block(PV_EFFECTS, "te_pa_pv_month"))
        self.assertIn("te_pa_pv_champ_law = no any_company = { has_variable = te_pa_pv_champ }", month)
        self.assertIn("te_pa_pv_champ_end = { VERB = 483 }", month)
        self.assertTrue(month.endswith("te_pa_pv_refresh_now = yes"))
        laws = flat(text("common/laws/extra_laws.txt"))
        self.assertIn("country_pv_champ_cost_mult = -0.25", laws)

    def test_an_ai_government_gives_one_actor_one_privilege(self):
        withhold = flat(block(MOVES_VALUES, "te_pa_ai_withhold_charter"))
        self.assertEqual(withhold, "value = 0 if = { limit = { te_pa_gen_pv_priv_n > 0 } value = 23 }")
        fit = flat(block(PV_TRIGGERS, "te_pa_pv_ai_champ_fit"))
        for needed in ("var:te_pa_posture ?= 1", "te_pa_gen_pv_priv_n <= 0", "te_pa_wait_over = { VAR = te_pa_pv_ai_again }"):
            self.assertIn(needed, fit)
        quarter = flat(block(PV_EFFECTS, "te_pa_pv_ai_quarter"))
        self.assertIn("is_ai = yes", quarter)
        self.assertIn("te_pa_pv_champ_n < te_pa_pv_ai_champ_most", quarter)
        self.assertIn("order_by = te_pa_v_power", quarter)
        self.assertEqual(numbers(PV_VALUES)["te_pa_pv_ai_champ_most"], 2)
        # an AI government levies no Favored firm
        self.assertIn("NOT = { var:te_pa_posture ?= 1 }",
                      flat(block("common/scripted_triggers/te_pa_actions_triggers.txt", "te_pa_sa_ai_target")))


class UpkeepTest(unittest.TestCase):
    def test_the_four_modifiers_carry_unit_values(self):
        mods = values(MODIFIERS)
        for axis, field in AXES.items():
            with self.subTest(axis=axis):
                body = mods[f"te_pa_pv_{axis}"][1]
                want = "-1" if axis == "legit" else "1"
                self.assertEqual(body[field][1], want)
        self.assertEqual(mods["te_pa_pv_exp"][1]["country_te_budget_expense_privileges_add"][1], "1")
        self.assertEqual(mods["te_pa_pv_resented"][1]["interest_group_approval_add"][1], "-1")

    def test_one_refresh_site_guarded_and_ordered(self):
        now = flat(block(PV_EFFECTS, "te_pa_pv_refresh_now"))
        self.assertTrue(now.startswith("if = { limit = { this = root }"))
        for axis in AXES:
            removed = now.index(f"remove_modifier_if_exists_effect = {{ MODIFIER = te_pa_pv_{axis} }}")
            added = now.index(f"add_modifier = {{ name = te_pa_pv_{axis} multiplier = var:te_pa_pv_s_{axis} }}")
            self.assertLess(removed, added)
            self.assertLess(now.index(f"name = te_pa_pv_s_{axis} value = te_pa_pv_sum_{axis}"), removed)
        self.assertLess(now.index("limit = { te_pa_on = yes }"), now.index("add_modifier"))
        # every add of the four is in this one effect
        for path in (ROOT / "common").rglob("*.txt"):
            if path.name == "te_pa_pv_effects.txt":
                continue
            src = no_comments(path.read_text(encoding="utf-8-sig"))
            for axis in AXES:
                self.assertNotIn(f"name = te_pa_pv_{axis} ", src, path.name)
        refresh = flat(block(PV_EFFECTS, "te_pa_pv_refresh"))
        self.assertIn("this = root NOT = { has_variable = te_pa_press_in_pulse }", refresh)
        monthly = flat(block(CORE_EFFECTS, "te_pa_monthly"))
        self.assertLess(monthly.index("remove_variable = te_pa_press_in_pulse"), monthly.index("te_pa_pv_month = yes"))

    def test_the_resentment_ladder(self):
        ladder = flat(block(PV_EFFECTS, "te_pa_pv_resent_ladder"))
        most = int(numbers(PV_VALUES)["te_pa_pv_resent_max"])
        self.assertTrue(ladder.startswith("remove_modifier_if_exists_effect = { MODIFIER = te_pa_pv_resented }"))
        rungs = re.findall(r"var:te_pa_pv_res_n >= (\d+) \} \} add_modifier = \{ name = te_pa_pv_resented "
                           r"multiplier = (\d+) \}", ladder)
        self.assertEqual([(int(a), int(b)) for a, b in rungs], [(k, k) for k in range(most, 0, -1)])
        resented = {g.resented_by for g in cfg.PV_GRANTS if g.resented_by}
        for ig in resented:
            self.assertIn(f"te_pa_gen_pv_resent_{ig}", text(GEN_VALUES))

    def test_the_teardown_takes_everything_off(self):
        down = flat(block(PV_EFFECTS, "te_pa_pv_teardown"))
        for axis in AXES:
            self.assertIn(f"MODIFIER = te_pa_pv_{axis}", down)
        self.assertIn("MODIFIER = te_pa_pv_resented", down)
        self.assertIn("te_pa_pv_teardown = yes", flat(block(CORE_EFFECTS, "te_pa_teardown")))


class ReadingsTest(unittest.TestCase):
    """Entrenchment's and Favor's readers, evaluated from the script (test_pa_org's evaluator)."""

    @classmethod
    def setUpClass(cls):
        cls.values = values(PV_VALUES, FAVOR_VALUES)

    def num(self, name: str, **env) -> float:
        return test_pa_org.Eval(self.values, env).num(name)

    def test_the_resting_level(self):
        for e, rest in ((0, 20), (0.5, 27.5), (1, 35), (1.5, 38.5), (2, 42), (2.5, 43), (3, 44), (5, 44)):
            with self.subTest(entr=e):
                self.assertAlmostEqual(self.num("te_pa_fv_rest_value", te_pa_gen_pv_entr_value=e), rest, places=6)

    def test_boldness_terms(self):
        for e, pts in ((0, 0), (1, 5), (2, 15), (3, 35), (4, 65), (9, 65)):
            with self.subTest(entr=e):
                self.assertAlmostEqual(self.num("te_pa_bd_entr_value", te_pa_gen_pv_entr_value=e), pts, places=6)
        for fv, pts in ((0, 0), (30, -3), (100, -10)):
            with self.subTest(favor=fv):
                self.assertAlmostEqual(self.num("te_pa_bd_favor_value", te_pa_v_fv=fv), pts, places=6)

    def test_the_price_term_and_burdens_grievance(self):
        self.assertAlmostEqual(self.num("te_pa_pv_entr_against", te_pa_gen_pv_entr_value=2.5), 0.25, places=6)
        for b, griev in ((0, 0), (1, 0.2), (2, 0.6), (3, 1.4), (4, 2.5), (6, 2.5)):
            with self.subTest(burden=b):
                self.assertAlmostEqual(self.num("te_pa_pv_burden_griev_value", te_pa_gen_pv_burden_value=b), griev,
                                       places=6)

    def test_the_drift_and_the_fade_read_the_actors_own_level(self):
        turn = flat(block(FAVOR_EFFECTS, "te_pa_fv_turn"))
        self.assertIn("te_pa_gen_pv_priv_n > 0 te_pa_v_fv < te_pa_fv_rest_value } set_variable = { name = "
                      "te_pa_fv_quiet value = 1 } te_pa_favor_set = { BY = te_pa_pv_fv_drift WHY = earned }", turn)
        self.assertIn("te_pa_v_fv > te_pa_fv_rest_value", turn)
        self.assertIn("subtract = te_pa_fv_rest_value", flat(block(FAVOR_VALUES, "te_pa_fv_by_fade")))


class SurfacesTest(unittest.TestCase):
    def test_the_buttons_are_the_players_own(self):
        gui = text(GUI)
        card = gui[gui.index("type te_pa_page_grants = "):gui.index("type te_pa_ma_page_grants = ")]
        sguis = re.findall(r"(?m)^(te_pa_pv_\w+_sgui) = \{", text(SGUIS))
        self.assertEqual(set(sguis), {"te_pa_pv_champ_grant_sgui", "te_pa_pv_champ_revoke_sgui",
                                      "te_pa_pv_charter_revoke_sgui"})
        for sgui in sguis:
            with self.subTest(sgui=sgui):
                at = card.index(f"GetScriptedGui('{sgui}')")
                self.assertIn("using = te_own_country_only", card[:at])
                body = flat(block(SGUIS, sgui))
                self.assertIn(f"custom_tooltip = {sgui.replace('_sgui', '_does_tt')}", body)

    def test_every_verb_has_its_line(self):
        custom = text(CUSTOM_LOC)
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        for verb in range(480, 485):
            with self.subTest(verb=verb):
                self.assertRegex(custom, rf"var:te_pa_lg_verb_\$N\$ ?\?= {verb}\b|te_pa_ledger_verb_{verb}\b")
                self.assertRegex(loc, rf"(?m)^ te_pa_ledger_verb_{verb}:0 ")
        effects = flat(text(PV_EFFECTS))
        for verb in (480, 481, 482, 483, 484):
            self.assertIn(f"VERB = {verb}", effects)

    def test_the_concepts_and_names_exist(self):
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        for c in ("privilege", "liability", "entr", "burden"):
            self.assertRegex(loc, rf"(?m)^ concept_te_pa_pv_{c}:0 ")
            self.assertRegex(loc, rf"(?m)^ concept_te_pa_pv_{c}_desc:0 ")
        for g in cfg.PV_GRANTS:
            for key in set(g.names):
                self.assertRegex(loc, rf"(?m)^ {key}:0 ", g.id)


if __name__ == "__main__":
    unittest.main()
