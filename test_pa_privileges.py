"""Private Actors, privileges and liabilities: the chassis, the four grants folded into it and National Champion
(docs/superpowers/specs/2026-12-07-pa-privileges-design.md, package 1 of § 14), and package 2's Council Seat, Patronage
Appointments and Guaranteed Procurement, and package 3's Special Oversight and Golden Share
(docs/systems/mod_systems/private_actors.md § Privileges and Liabilities).

What is pinned here:

- the table (private_actors_config.PV_GRANTS): every grant's variable, side and weight, and the tenure cap's rule (§ 5.2:
  no one privilege reaches the overmighty line alone, however old, nor do two of the lightest);
- the generated figures: each grant's has, age, tenure factors, part, upkeep and revocation cost, from the table, and
  the actor's Entrenchment, Burden and counts summing each grant of its kind;
- storage: each grant's variable holds the month it began, written where it is granted, and shifted on a resume
  (a firm's by te_pa_pv_resume, an organization's by the chassis' MA_MONTH_STAMPS); the save's migration stamps the old
  1s and names the champions the Favored posture made;
- the readers: Dirigiste Policy's lawful cartel and the exemption's immunity read the champion, not the posture; Ease
  the Cartel prices the cartel by the same test; an AI government lets one actor's privileges weigh at most 3, under
  the Entitled line (reason 23);
- the upkeep: four country modifiers with one refresh site (ROOT-guarded, removed before added, deferred inside the
  pulse to its end), a resentful group's ladder of literals, the teardown and the law's price on a champion;
- Entrenchment's and Favor's readers: the resting level, Boldness's two terms and the price term, by a model;
- the surfaces: the grants card's buttons under the own-country guard, the ledger's verbs, the concepts;
- package 2: each new grant's gate, laws, effects on the actor's figures, the procurement contract's payments, the
  patron and calm modifiers, the resentment by trigger and by Demand, and the AI's rules;
- package 3: Special Oversight's and Golden Share's two modes (the yearly Favor charge, the event that asks when it runs
  short), the covert tier and its scandal, what oversight does to exposure, ceilings and campaign money, the share's
  quarterly take and Boldness term, the laws that price them and the AI's rule.

Run: .venv/bin/python -m pytest test_pa_privileges.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser
from gui_test_helpers import PA_GUI_FILES, pa_gui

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
GUIDE = "docs/player_guide/03-economy.md"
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
    src = "\n" + no_comments(text(rel))
    head = f"\n{name} = {{"      # str.find: a multi-line pattern takes 100 times as long
    at = src.find(head)
    assert at != -1, f"{name} not in {rel}"
    start, depth = at + len(head), 1
    for m in re.compile(r"[{}]").finditer(src, start):
        depth += 1 if m.group() == "{" else -1
        if depth == 0:
            return src[start:m.start()]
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
        self.assertEqual(list(grants), ["charter", "champ", "seat", "proc", "rsg", "ext", "tax", "llc", "ovs", "gold",
                                        "ip", "levy", "scr", "util", "lcd", "pol", "recog", "pat", "media", "excl",
                                        "fund", "dep", "adm", "rsv", "ovo", "thr", "pob", "asm", "frz", "inj", "neu",
                                        "ban", "fis", "blk", "rco", "veto", "lpc",
                                        "icp", "rcl", "cgr", "rcv", "hrc", "sez", "min", "rap", "apg", "gfd",
                                        "ufm", "trc", "cor", "inf", "mch", "vic", "len", "mus", "dna",
                                        "stf", "afo", "wit", "mcr", "aml", "cus", "csp", "acc"])
        self.assertEqual({g.id: (g.kind, g.side, g.var) for g in cfg.PV_GRANTS}, {
            "charter": ("firm", "privilege", "te_pa_charter"),
            "champ": ("firm", "privilege", "te_pa_pv_champ"),
            "seat": ("firm", "privilege", "te_pa_pv_seat"),
            "proc": ("firm", "privilege", "te_pa_pv_proc"),
            "rsg": ("firm", "privilege", "te_pa_pv_rsg"),
            "ext": ("firm", "privilege", "te_pa_pv_ext"),
            "tax": ("firm", "privilege", "te_pa_pv_tax"),
            "llc": ("firm", "privilege", "te_pa_pv_llc"),
            "ovs": ("firm", "liability", "te_pa_pv_ovs"),
            "gold": ("firm", "liability", "te_pa_pv_gold"),
            "ip": ("firm", "liability", "te_pa_pv_ip"),
            "levy": ("firm", "liability", "te_pa_levy"),
            "scr": ("firm", "liability", "te_pa_pv_scr"),
            "util": ("firm", "liability", "te_pa_pv_util"),
            "lcd": ("firm", "liability", "te_pa_pv_lcd"),
            "pol": ("firm", "liability", "te_pa_pv_pol"),
            "recog": ("org", "privilege", "te_pa_org_recog"),
            "pat": ("org", "privilege", "te_pa_pv_pat"),
            "media": ("org", "privilege", "te_pa_pv_media"),
            "excl": ("org", "privilege", "te_pa_pv_excl"),
            "fund": ("org", "privilege", "te_pa_pv_fund"),
            "dep": ("org", "privilege", "te_pa_pv_dep"),
            "adm": ("org", "privilege", "te_pa_pv_adm"),
            "rsv": ("org", "privilege", "te_pa_pv_rsv"),
            "ovo": ("org", "liability", "te_pa_pv_ovo"),
            "thr": ("org", "liability", "te_pa_pv_thr"),
            "pob": ("org", "liability", "te_pa_pv_pob"),
            "asm": ("org", "liability", "te_pa_pv_asm"),
            "frz": ("org", "liability", "te_pa_pv_frz"),
            "inj": ("org", "liability", "te_pa_pv_inj"),
            "neu": ("org", "liability", "te_pa_pv_neu"),
            "ban": ("org", "liability", "te_pa_org_banned"),
            # a Regional Bloc's (Phase 2, slice c3a)
            "fis": ("bloc", "privilege", "te_pa_pv_fis"),
            "blk": ("bloc", "privilege", "te_pa_pv_blk"),
            "rco": ("bloc", "privilege", "te_pa_pv_rco"),
            "veto": ("bloc", "privilege", "te_pa_pv_veto"),
            "lpc": ("bloc", "privilege", "te_pa_pv_lpc"),
            # its liabilities (slice c3b), imposed only
            "icp": ("bloc", "liability", "te_pa_pv_icp"),
            "rcl": ("bloc", "liability", "te_pa_pv_rcl"),
            "cgr": ("bloc", "liability", "te_pa_pv_cgr"),
            "rcv": ("bloc", "liability", "te_pa_pv_rcv"),
            # eight a side (2026-12-11)
            "hrc": ("bloc", "privilege", "te_pa_pv_hrc"),
            "sez": ("bloc", "privilege", "te_pa_pv_sez"),
            "min": ("bloc", "privilege", "te_pa_pv_min"),
            "rap": ("bloc", "liability", "te_pa_pv_rap"),
            "apg": ("bloc", "liability", "te_pa_pv_apg"),
            "gfd": ("bloc", "liability", "te_pa_pv_gfd"),
            "ufm": ("bloc", "liability", "te_pa_pv_ufm"),
            # a Criminal Network's privileges (Phase 3, step 4a), each covert
            **{g: ("crim", "privilege", f"te_pa_pv_{g}") for g in ("trc", "cor", "inf", "mch", "vic", "len", "mus", "dna")},
            # its liabilities (step 4b), imposed only
            **{g: ("crim", "liability", f"te_pa_pv_{g}") for g in ("stf", "afo", "wit", "mcr", "aml", "cus", "csp", "acc")},
        })
        pv_values = values(PV_VALUES)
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
                    if isinstance(base, str):
                        self.assertIn(base, pv_values, "a named base is a script value of the frame")
                    elif base < 0:
                        # a give-back (Regulatory Self-Governance, 2026-12-08): only bureaucracy, netted at the country
                        self.assertEqual(axis, "bur")
                    else:
                        self.assertGreater(base, 0)
                for axis in g.law_axes:
                    self.assertIn(axis, dict(g.upkeep), "the law prices an axis the grant pays")
                if g.law_legit:
                    self.assertTrue(g.law_priced)
        self.assertEqual(cfg.PV_AXES, tuple(AXES))

    def test_no_one_privilege_and_no_two_of_the_lightest_reach_the_line(self):
        n = numbers(PV_VALUES)
        top = 1 + n["te_pa_pv_tf_entr_rise"]
        weights = [g.weight for g in cfg.PV_GRANTS if g.side == "privilege"]
        line = n["te_pa_pv_line"] * n["te_pa_pv_ent_full"]
        self.assertLess(max(weights) * top, line)
        self.assertLess(2 * min(weights) * top, line)
        # but two of the heaviest, old enough, do: the overmighty line is reachable
        self.assertGreaterEqual(2 * max(weights) * top, line)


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
                    # the Favor shortfall (the owner, 2026-12-17): each point of the Favor cost the actor can't pay,
                    # Favor stopping at 0, is te_pa_pv_rv_short_griev more Grievance, inside the revocation's own figure
                    self.assertEqual(flat(block(GEN_VALUES, f"te_pa_gen_pv_rvs_{g.id}")),
                                     f"value = te_pa_gen_pv_rvf_{g.id} multiply = -1 subtract = te_pa_v_fv min = 0 "
                                     "multiply = te_pa_pv_rv_short_griev")
                    self.assertEqual(flat(block(GEN_VALUES, f"te_pa_gen_pv_rvg_{g.id}")),
                                     f"value = te_pa_gen_pv_{g.id}_rv_griev multiply = te_pa_gen_pv_rv_mult_{g.id} "
                                     f"add = te_pa_gen_pv_rvs_{g.id}")
                for axis, base in g.upkeep:
                    if axis == "bur":
                        # a share of one institution level, times the level here and the actor's size (2026-12-08)
                        self.assertIn(f"te_pa_gen_pv_{g.id}_bur_share = {base}", gen)
                        want = f"{{ value = te_pa_gen_pv_{g.id}_bur_share multiply = te_pa_pv_bur_scale_value }}"
                    else:
                        want = f"{{ value = {base} }}" if isinstance(base, str) else str(base)
                    self.assertIn(f"te_pa_gen_pv_{g.id}_up_{axis} = {want}", gen)
                    upk = flat(block(GEN_VALUES, f"te_pa_gen_pv_upk_{g.id}_{axis}"))
                    priced = g.law_priced and (not g.law_axes or axis in g.law_axes)
                    if axis in g.coerced_axes:
                        # charged only while coerced (§ 5.6): a negotiated one costs Favor instead
                        law = f" multiply = te_pa_gen_pv_law_{g.id}" if priced else ""
                        self.assertEqual(upk, f"value = 0 if = {{ limit = {{ NOT = {{ has_variable = te_pa_pv_{g.id}_neg }} "
                                              f"}} add = {{ value = te_pa_gen_pv_{g.id}_up_{axis}{law} }} }} min = 0")
                    elif priced:
                        self.assertEqual(upk, f"value = te_pa_gen_pv_{g.id}_up_{axis} multiply = "
                                              f"te_pa_gen_pv_law_{g.id} min = 0")
                    else:
                        # a give-back is held at or below 0, every other upkeep at or above
                        clamp = "max = 0" if not isinstance(base, str) and base < 0 else "min = 0"
                        self.assertEqual(upk, f"value = te_pa_gen_pv_{g.id}_up_{axis} {clamp}")
                    self.assertIn(f"if = {{ limit = {{ has_variable = {g.var} }} add = te_pa_gen_pv_upk_{g.id}_{axis} }}",
                                  flat(block(GEN_VALUES, f"te_pa_gen_pv_up_{axis}_value")))
                if g.law_legit:
                    self.assertEqual(flat(block(GEN_VALUES, f"te_pa_gen_pv_upk_{g.id}_legit")),
                                     f"value = 0 owner ?= {{ add = modifier:country_pv_{g.id}_legit_add }} min = 0")
                    self.assertIn(f"if = {{ limit = {{ has_variable = {g.var} }} add = te_pa_gen_pv_upk_{g.id}_legit }}",
                                  flat(block(GEN_VALUES, "te_pa_gen_pv_up_legit_value")))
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
                elif "negotiated" in g.modes:
                    # a negotiated liability adds nothing to Burden (§ 5.6)
                    self.assertIn(f"has_variable = {g.var} NOT = {{ has_variable = te_pa_pv_{g.id}_neg }} }} "
                                  f"add = {g.weight}", burden)
                    self.assertNotIn(g.var, priv)
                else:
                    self.assertIn(f"has_variable = {g.var} }} add = {g.weight}", burden)
                    self.assertNotIn(g.var, priv)
        # each kind's grants in its own branch: a firm's under te_pa_is_ma = no, an organization's under yes, a
        # Regional Bloc's under te_rb_is_bloc (Phase 2), in PV_KINDS' order
        branches = dict(zip(("firm", "org", "bloc", "crim"), entr.split("else_if")))
        self.assertIn("te_rb_is_bloc = yes", branches["bloc"])
        self.assertIn("te_crim_is_net = yes", branches["crim"])
        for g in cfg.PV_GRANTS:
            if g.side == "privilege":
                self.assertIn(f"te_pa_gen_pv_part_{g.id}", branches[g.kind])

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

    def test_the_row_copy_reads_a_grant_only_on_an_actor_of_its_kind(self):
        """#2499: every firm's sync read every grant's values on the company, Public Funding's upkeep among them, a
        movement's value (te_pa_ma_dues_year: political_movement_support, is_being_suppressed). Each kind's grants are
        read under its kind's gate (a firm's names the container actor too) and set to 0 unread in its else."""
        copy = flat(block(GEN_EFFECTS, "te_pa_gen_pv_row_copy"))
        save = r"save_scope_value_as = \{{ name = (te_pa_r_pv_\w+)_now value = {} \}}"
        reads, zeros = save.format(r"[\w.:]+"), save.format("0")
        ids = "|".join(sorted((re.escape(g.id) for g in cfg.PV_GRANTS), key=len, reverse=True))
        grant_of = {g.id: g for g in cfg.PV_GRANTS}

        def grants(fields):
            return {grant_of[re.match(rf"te_pa_r_pv_({ids})(?:_|$)", f).group(1)].id for f in fields}

        gates = {"firm": "te_pa_is_ma = no te_pa_is_ca = no", "org": "te_pa_is_ma = yes", "bloc": "te_rb_is_bloc = yes",
                 "crim": "te_crim_is_net = yes"}
        rest = copy
        for kind, gate in gates.items():
            with self.subTest(kind=kind):
                m = re.search(rf"if = \{{ limit = \{{ {re.escape(gate)} \}} ((?:{reads} )+)\}} "
                              rf"else = \{{ ((?:{zeros} )+)\}}", copy)
                self.assertTrue(m, f"no {kind} branch")
                read, zero = re.findall(reads, m.group(1)), re.findall(zeros, m.group(3))  # 2: the inner field
                own = {g.id for g in cfg.PV_GRANTS if g.kind == kind}
                self.assertEqual(grants(read), own, "the branch reads its own kind's grants and no other's")
                self.assertEqual(read, zero, "its else sets the same fields to 0")
                rest = rest.replace(m.group(0), "")
        self.assertNotRegex(rest, rf"name = te_pa_r_pv_(?:{ids})(?:_\w+)?_now value",
                            "no grant's field is read outside its kind's branch")


class FavorShortfallTest(unittest.TestCase):
    """A revocation's Favor shortfall becomes Grievance (the owner, 2026-12-17), at 0.05 a point."""

    def test_rate(self):
        self.assertIn("te_pa_pv_rv_short_griev = 0.05", text(ROOT / "common/script_values/te_pa_pv_values.txt"))

    def test_every_revoke_reads_the_figure_with_the_shortfall(self):
        # Grievance is read before the Favor is taken, so the shortfall is the one the button showed.
        for path, name in (("te_pa_pv_effects.txt", "te_pa_pv_revoke_cost"),
                           ("te_crim_effects.txt", "te_crim_pv_cmd_revoke"),
                           ("te_rb_effects.txt", "te_rb_pv_cmd_revoke")):
            with self.subTest(effect=name):
                body = flat(block(ROOT / "common/scripted_effects" / path, name))
                g = body.index("te_pa_pv_griev_add = { BY = te_pa_gen_pv_rvg_$ID$ }")
                self.assertLess(g, body.index("te_pa_favor_set = { BY = te_pa_gen_pv_rvf_$ID$ WHY = lost }"))

    def test_recognition(self):
        osa = ROOT / "common/script_values/te_pa_osa_values.txt"
        self.assertEqual(flat(block(osa, "te_pa_osa_revoke_short")),
                         "value = te_pa_fv_by_orevoke multiply = -1 subtract = te_pa_v_fv min = 0 "
                         "multiply = te_pa_pv_rv_short_griev")
        self.assertIn("add = te_pa_osa_revoke_short", flat(block(osa, "te_pa_osa_revoke_griev_now")))
        body = flat(block(ROOT / "common/scripted_effects/te_pa_osa_effects.txt", "te_pa_osa_revoke"))
        self.assertLess(body.index("add = te_pa_osa_revoke_griev_now"),
                        body.index("te_pa_favor_set = { BY = te_pa_fv_by_orevoke WHY = lost }"))


class StorageTest(unittest.TestCase):
    def test_each_grant_is_stamped_with_its_month(self):
        stamped = set()
        for path in [*(ROOT / "common/scripted_effects").glob("te_pa_*.txt"),
                     *(ROOT / "common/scripted_guis").glob("te_pa_*.txt"),
                     *(ROOT / "common/scripted_effects").glob("te_rb_*.txt"),
                     *(ROOT / "common/scripted_guis").glob("te_rb_*.txt"),
                     *(ROOT / "common/scripted_effects").glob("te_crim_*.txt"),
                     *(ROOT / "common/scripted_guis").glob("te_crim_*.txt")]:
            src = no_comments(path.read_text(encoding="utf-8-sig"))
            stamped |= set(re.findall(r"name = (\w+) value = te_history_month_index", src))
            # package 2's grants are stamped by the shared te_pa_pv_grant_set = { VAR VERB }
            stamped |= set(re.findall(r"te_pa_pv_grant_set = \{ VAR = (\w+) ", src))
            # package 3's liabilities by te_pa_pv_impose_neg or _coerced = { ID VAR VERB } (te_pa_pv_liab_set)
            stamped |= set(re.findall(r"te_pa_pv_impose_(?:neg|coerced) = \{ ID = \w+ VAR = (\w+) ", src))
            # a Regional Bloc's (Phase 2) by te_rb_pv_cmd_grant or te_rb_pv_grant_set = { ID VAR VERB }
            stamped |= set(re.findall(r"te_rb_pv_(?:cmd_grant|grant_set) = \{ ID = \w+ VAR = (\w+) ", src))
            # and its liabilities (slice c3b) by te_rb_lb_cmd_impose = { ID VAR VERB }
            stamped |= set(re.findall(r"te_rb_lb_cmd_impose = \{ ID = \w+ VAR = (\w+) ", src))
            # a Criminal Network's (Phase 3, step 4a) by te_crim_pv_cmd_grant or te_crim_pv_ai_grant = { ID VAR VERB }
            stamped |= set(re.findall(r"te_crim_pv_(?:cmd_grant|ai_grant) = \{ ID = \w+ VAR = (\w+) ", src))
            # and its liabilities (step 4b) by te_crim_lb_cmd_impose = { ID VAR VERB }
            stamped |= set(re.findall(r"te_crim_lb_cmd_impose = \{ ID = \w+ VAR = (\w+) ", src))
        self.assertIn("set_variable = { name = $VAR$ value = te_history_month_index }",
                      flat(block(PV_EFFECTS, "te_pa_pv_grant_set")))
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
        self.assertIn("te_pa_pv_champ_set = { VERB = 484 PAY = no }", mig)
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
        # the champion's end (te_pa_pv_champ_end's body)
        self.assertIn("te_pa_drop = { VAR = te_pa_pv_champ } te_pa_drop = { VAR = te_pa_pv_champ_fv_due } "
                      "te_pa_ledger_firm = { VERB = 483 }", month)
        self.assertTrue(month.endswith("te_pa_pv_refresh_now = yes"))
        laws = flat(text("common/laws/extra_laws.txt"))
        self.assertIn("country_pv_champ_cost_mult = -0.25", laws)

    def test_an_ai_government_never_makes_an_actor_entitled(self):
        # the owner, 2026-12-08: an AI government grants a privilege only while the actor's privileges' weights, with
        # the new one's, stay at or under te_pa_pv_ai_most_w; at tenure's most that stays under the Entitled line
        nums = numbers(PV_VALUES)
        most = nums["te_pa_pv_ai_most_w"]
        self.assertEqual(most, 3)
        tf_most = 1 + float(re.search(r"te_pa_pv_tf_entr_rise = ([\d.]+)", no_comments(text(PV_VALUES))).group(1))
        self.assertEqual(tf_most, 1.25)
        line = nums["te_pa_pv_line"] * nums["te_pa_pv_ent_full"]
        self.assertLess(most * tf_most, line)
        # and over the actor's size, so Entitlement (Entrenchment x size) stays under the line too, never above 3
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_ai_most_w_here")),
                         "value = te_pa_pv_ai_most_w divide = te_pa_pv_size_factor_value max = te_pa_pv_ai_most_w")
        for size in (nums["te_pa_pv_size_min"], 1, 1.5, nums["te_pa_pv_size_max"]):
            self.assertLess(min(most, most / size) * tf_most * size, line, size)
        for w in (1, 2):
            self.assertEqual(flat(block(PV_VALUES, f"te_pa_pv_ai_room_{w}")),
                             f"value = te_pa_pv_ai_most_w_here subtract = {w}")
        self.assertEqual(flat(block(PV_TRIGGERS, "te_pa_pv_ai_room")), "te_pa_gen_pv_priv_w <= te_pa_pv_ai_room_$W$")
        # the summed weight is each held privilege's table weight, by kind
        gen = text(GEN_VALUES)
        priv_w = gen[gen.index("te_pa_gen_pv_priv_w = {"):gen.index("te_pa_gen_pv_held_n = {")]
        for g in cfg.PV_GRANTS:
            if g.side == "privilege":
                self.assertIn(f"if = {{ limit = {{ has_variable = {g.var} }} add = {g.weight} }}", priv_w, g.id)
        withhold = flat(block(MOVES_VALUES, "te_pa_ai_withhold_charter"))
        self.assertEqual(withhold, "value = 0 if = { limit = { te_pa_gen_pv_priv_w > te_pa_pv_ai_room_2 } value = 23 }")
        fit = flat(block(PV_TRIGGERS, "te_pa_pv_ai_champ_fit"))
        for needed in ("var:te_pa_posture ?= 1", "NOT = { has_variable = te_pa_pv_champ }", "te_pa_pv_ai_room = { W = 2 }",
                       "te_pa_wait_over = { VAR = te_pa_pv_ai_again }"):
            self.assertIn(needed, fit)
        self.assertNotIn("te_pa_gen_pv_priv_n", fit)
        # every AI grant of a privilege reads the room at the grant's own weight, recognition among them
        weight = {g.id: g.weight for g in cfg.PV_GRANTS}
        for g in ("champ", "seat", "proc", "pat"):
            self.assertIn(f"te_pa_pv_ai_room = {{ W = {weight[g]} }}", flat(block(PV_TRIGGERS, f"te_pa_pv_ai_{g}_fit")), g)
        ai_open = flat(block("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_org_ai_open"))
        self.assertIn(f"te_pa_osa_can_recognize = yes var:te_pa_ig_gov ?= 1 te_pa_pv_ai_room = {{ W = {weight['recog']} }}",
                      ai_open)
        quarter = flat(block(PV_EFFECTS, "te_pa_pv_ai_quarter"))
        self.assertIn("is_ai = yes", quarter)
        self.assertIn("te_pa_pv_champ_n < te_pa_pv_ai_champ_most", quarter)
        self.assertIn("order_by = te_pa_v_power", quarter)
        self.assertEqual(numbers(PV_VALUES)["te_pa_pv_ai_champ_most"], 2)
        # an AI government levies no Favored firm
        self.assertIn("NOT = { var:te_pa_posture ?= 1 }",
                      flat(block("common/scripted_triggers/te_pa_actions_triggers.txt", "te_pa_sa_ai_target")))

    def test_an_ai_government_grants_only_what_its_authority_covers(self):
        # Modern Day, run 37: the United States granted 350 authority of privileges in a year and stood at -89
        quarter = flat(block(PV_EFFECTS, "te_pa_pv_ai_quarter"))
        for g in ("champ", "seat", "proc", "pat", "ovs"):
            self.assertIn(f"te_pa_pv_ai_{g}_fit = yes }} te_pa_pv_ai_can_pay = {{ ID = {g} }}", quarter, g)
        blocs = flat(block("common/scripted_effects/te_rb_effects.txt", "te_rb_pv_ai"))
        for g in ("veto", "fis", "rco"):
            self.assertIn(f"scope:te_pa_home = {{ te_pa_pv_ai_can_pay = {{ ID = {g} }} }}", blocs, g)
        for g, name in (("trc", "truce"), ("inf", "inf")):
            fits = flat(block("common/scripted_triggers/te_crim_triggers.txt", f"te_crim_pv_ai_{name}_fits"))
            self.assertIn(f"te_pa_pv_ai_can_pay = {{ ID = {g} }}", fits, g)
        # the need is the upkeep by the country's laws and the reserve; a truce keeps none back
        for g in ("champ", "seat", "proc", "pat"):
            self.assertEqual(flat(block(PV_VALUES, f"te_pa_pv_ai_need_{g}")),
                             f"value = 1 add = modifier:country_pv_{g}_cost_mult min = te_pa_pv_law_floor "
                             f"multiply = te_pa_gen_pv_{g}_up_auth add = te_pa_pv_ai_auth_reserve", g)
        for g in ("ovs", "veto", "fis", "rco", "inf"):
            self.assertEqual(flat(block(PV_VALUES, f"te_pa_pv_ai_need_{g}")),
                             f"value = te_pa_gen_pv_{g}_up_auth add = te_pa_pv_ai_auth_reserve", g)
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_ai_need_trc")), "value = te_pa_gen_pv_trc_up_auth")

    def test_an_ai_government_long_short_of_authority_gives_up_its_newest(self):
        self.assertIn("is_ai = yes } te_pa_pv_ai_shed = yes if =", flat(block(PV_EFFECTS, "te_pa_pv_ai_quarter")))
        shed = flat(block(PV_EFFECTS, "te_pa_pv_ai_shed"))
        self.assertIn("var:te_pa_pv_ai_short >= te_pa_pv_ai_short_quarters", shed)
        self.assertIn("else = { te_pa_drop = { VAR = te_pa_pv_ai_short } }", shed)
        # each ends by the verb the player's own button ends it by
        sguis = flat(text("common/scripted_guis/te_pa_sguis.txt"))
        for call, button in (("te_pa_pv_revoke = { ID = pat VAR = te_pa_pv_pat VERB = 492 }",) * 2,
                             ("te_pa_pv_revoke = { ID = seat VAR = te_pa_pv_seat VERB = 486 }",) * 2,
                             ("te_pa_pv_lift = { ID = ovs VAR = te_pa_pv_ovs VERB = 502 }",) * 2,
                             ("te_pa_pv_proc_end = { VERB = 488 }",) * 2,
                             ("te_pa_pv_revoke = { ID = champ VAR = te_pa_pv_champ VERB = 481 }",
                              "te_pa_drop = { VAR = te_pa_pv_champ } te_pa_ledger_firm = { VERB = 481 }")):
            self.assertIn(call, shed)
            self.assertTrue(button in sguis, button)
        # the walk, the newest and the branches cover the same five
        held = ("champ", "seat", "proc", "ovs", "pat")
        fit = flat(block(PV_TRIGGERS, "te_pa_pv_ai_shed_fit"))
        newest = flat(block(PV_VALUES, "te_pa_pv_ai_newest"))
        for g in held:
            self.assertIn(f"has_variable = te_pa_pv_{g}", fit)
            self.assertIn(f"min = var:te_pa_pv_{g}", newest)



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
        rungs = re.findall(r"var:te_pa_pv_res_ig >= (\d+) \} add_modifier = \{ name = te_pa_pv_resented "
                           r"multiplier = (\d+) \}", ladder)
        self.assertEqual([(int(a), int(b)) for a, b in rungs], [(k, k) for k in range(most, 0, -1)])
        # each group's resented weight is staged on it by the generated refresh, then laddered and dropped
        refresh = flat(block(GEN_EFFECTS, "te_pa_gen_pv_resent_refresh"))
        self.assertTrue(refresh.startswith("every_interest_group = { set_variable = { name = te_pa_pv_res_ig value = 0 } }"))
        self.assertTrue(refresh.endswith("every_interest_group = { te_pa_pv_resent_ladder = yes "
                                         "remove_variable = te_pa_pv_res_ig }"))
        tests = {"demand_hostile": "is_in_government = yes te_pa_gen_od_ig_hostile = { MV = te_pa_osa_dmv }"}
        for g in cfg.PV_GRANTS:
            if not g.resented_by:
                self.assertNotIn(f"has_variable = {g.var} }}", refresh, g.id)
                continue
            with self.subTest(grant=g.id):
                by = g.resented_by
                test = tests.get(by) or (f"is_interest_group_type = {by}" if by.startswith("ig_") else f"{by} = yes")
                walk = "every_company" if g.kind == "firm" else "every_political_movement"
                # resent_coerced: not while it holds by agreement (Compulsory IP Licensing)
                neg = f" NOT = \\{{ has_variable = te_pa_pv_{g.id}_neg \\}}" if g.resent_coerced else ""
                self.assertRegex(refresh, rf"{walk} = \{{ limit = \{{ has_variable = te_pa_init has_variable = {g.var}{neg} \}} "
                                          rf"(save_scope_as = te_pa_osa_dmv )?root = \{{ every_interest_group = \{{ "
                                          rf"limit = \{{ {re.escape(test)} \}} change_variable = \{{ name = te_pa_pv_res_ig "
                                          rf"add = {g.weight} \}}")

    def test_bureaucracy_is_a_share_of_an_institution_level(self):
        # the owner, 2026-12-08: bureaucracy "is a capacity that scales with population". A grant's bureaucracy is a
        # share of what one new institution takes here (vanilla's 1 a STATE_BUREAUCRACY_POP_MULTIPLE incorporated
        # people, at least the floor te_ai_new_institution_bureaucracy keeps), times the actor's size, half to double
        import json
        nums = numbers(PV_VALUES)
        pop = json.loads((ROOT / "vanilla_parsed/defines.json").read_text(encoding="utf-8"))
        self.assertEqual(nums["te_pa_pv_bur_pop_per"], float(pop["NPolitics"]["STATE_BUREAUCRACY_POP_MULTIPLE"]))
        ai = flat(block("common/script_values/te_ai_coverage_values.txt", "te_ai_new_institution_bureaucracy"))
        self.assertIn(f"min = {nums['te_pa_pv_bur_unit_min']:g}", ai)
        self.assertEqual((nums["te_pa_pv_size_min"], nums["te_pa_pv_size_max"]), (0.5, 2.0))
        now = flat(block(PV_VALUES, "te_pa_pv_bur_unit_now"))
        self.assertEqual(now, "value = 0 every_scope_state = { limit = { is_incorporated = yes } add = state_population } "
                              "divide = te_pa_pv_bur_pop_per min = te_pa_pv_bur_unit_min")
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_bur_scale_value")),
                         "value = te_pa_pv_bur_unit_value multiply = te_pa_pv_size_factor_value")
        size = flat(block(PV_VALUES, "te_pa_pv_size_factor_value"))
        self.assertTrue(size.endswith("min = te_pa_pv_size_min max = te_pa_pv_size_max }"))
        # a concept or a does line reads it from the country, where it is 1: they print a middling actor's figure; so
        # does a container actor (the container host), whose type brings no measure of size yet and which the firm's
        # branch (a company's levels) would misread
        self.assertTrue(size.startswith("value = 1 if = { limit = { has_variable = te_pa_init te_pa_is_ca = no } "
                                        "value = 0 "))
        # a container actor reads its country's level through its parent, having no owner
        unit = flat(block(PV_VALUES, "te_pa_pv_bur_unit_value"))
        self.assertRegex(unit, r"^value = 0 if = \{ limit = \{ te_pa_is_ca = yes \} parent \?= \{")
        self.assertIn("else = { owner ?= {", unit)
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        for read in re.findall(r"GetPlayer\.MakeScope\.ScriptValue\('te_pa_gen_pv_\w+_up_bur'\)\|0\]#!([^.,]*)", loc):
            self.assertRegex(read, r"^ bureaucracy for an? \w+ of middling size")
        # the state walk runs in the click-only part of the one refresh (monthly, and at each grant), never in a frame
        refresh = flat(block(PV_EFFECTS, "te_pa_pv_refresh_now"))
        click = refresh[refresh.index("remove_variable = te_pa_pv_click"):]
        self.assertIn("set_variable = { name = te_pa_pv_bur_unit value = te_pa_pv_bur_unit_now }", click)
        self.assertEqual(no_comments(text(PV_EFFECTS)).count("te_pa_pv_bur_unit_now"), 1)
        for path in (ROOT / "common").rglob("*.txt"):
            if path.name not in ("te_pa_pv_values.txt", "te_pa_pv_effects.txt"):
                body = no_comments(path.read_text(encoding="utf-8-sig"))
                if path.name in ("je_covert_warfare.txt", "je_te_political_violence.txt"):
                    # these two store it for their own bureaucracy, from the entry's start and its monthly pulse
                    body = body.replace("set_variable = { name = te_institution_level_bur value = te_pa_pv_bur_unit_now }", "")
                self.assertNotIn("te_pa_pv_bur_unit_now", body, path.name)
        # every bureaucracy base is scaled, and no other axis is
        gen = flat(text(GEN_VALUES))
        for g in cfg.PV_GRANTS:
            for axis, base in g.upkeep:
                if axis == "bur":
                    with self.subTest(grant=g.id):
                        self.assertLessEqual(base, 1)
                        self.assertIn(f"te_pa_gen_pv_{g.id}_up_bur = {{ value = te_pa_gen_pv_{g.id}_bur_share "
                                      "multiply = te_pa_pv_bur_scale_value }", gen)
        self.assertEqual(gen.count("multiply = te_pa_pv_bur_scale_value"),
                         sum(axis == "bur" for g in cfg.PV_GRANTS for axis, _ in g.upkeep))

    def test_the_approval_figure_is_the_ladders(self):
        # the owner, 2026-12-08: "some approval" names its group and points. The picker prints te_pa_sa_backers_pts,
        # which must give the rung te_pa_sa_backers_apply's ladder of literals picks at the full size
        acts = "common/script_values/te_pa_actions_values.txt"
        most = int(numbers(acts)["te_pa_sa_backers_max"])
        self.assertEqual(flat(block(acts, "te_pa_sa_backers_pts")),
                         "value = te_pa_sa_cost_share multiply = te_pa_sa_backers_max add = 0.5 floor = yes "
                         "max = te_pa_sa_backers_max")
        full = flat(block(acts, "te_pa_sa_backers_full"))
        self.assertIn("scope:te_pa_act_firm = { add = te_pa_sa_cost_share }", full)
        self.assertTrue(full.endswith("multiply = te_pa_sa_backers_max"))
        ladder = flat(block("common/scripted_effects/te_pa_actions_effects.txt", "te_pa_sa_backers_apply"))
        rungs = re.findall(r"te_pa_sa_backers_\$SIZE\$ >= ([\d.]+) \} add_modifier = \{ name = te_pa_sa_backers "
                           r"days = normal_modifier_time multiplier = (\d+)", ladder)
        self.assertEqual([(float(a), int(b)) for a, b in rungs], [(k - 0.5, k) for k in range(most, 0, -1)])
        # both impositions charge the full size, which the picker's line names
        for cost in ("te_pa_pv_coerce_cost_firm", "te_pa_pv_coerce_cost_org"):
            body = flat(block(PV_EFFECTS, cost))
            self.assertTrue("te_pa_sa_backers_apply = { SIZE = full }" in body
                            or "te_pa_sa_cost = { SIZE = full }" in body, cost)
        self.assertIn("te_pa_gen_pvr_imp_appr = { value = 0 var:te_pa_r_firm ?= { add = te_pa_sa_backers_pts } }",
                      flat(text(GEN_VALUES)))

    def test_the_teardown_takes_everything_off(self):
        down = flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown"))
        for axis in AXES:
            self.assertIn(f"MODIFIER = te_pa_pv_{axis}", down)
        self.assertIn("MODIFIER = te_pa_pv_resented", down)
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_pv_auth }", flat(block(CORE_EFFECTS, "te_pa_teardown")))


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
                      "te_pa_fv_quiet value = 1 } te_pa_favor_set = { BY = te_pa_pv_fv_drift_value WHY = earned }", turn)
        self.assertIn("te_pa_v_fv > te_pa_fv_rest_value", turn)
        self.assertIn("subtract = te_pa_fv_rest_value", flat(block(FAVOR_VALUES, "te_pa_fv_by_fade")))

    def test_the_drift_is_a_share_of_the_gap(self):
        """Issue #2455 (the owner, 2026-12-08: about 5%): a higher level, which more Entrenchment gives, is a bigger gap
        and a faster climb, with no rule of its own; a share of a gap never carries Favor past the level."""
        self.assertEqual(numbers(PV_VALUES)["te_pa_pv_fv_drift"], 0.05)
        for entr, favor, gain in ((0, 0, 1.0), (1, 0, 1.75), (2, 0, 2.1), (3, 0, 2.2), (1, 20, 0.75), (1, 34, 0.05),
                                  (1, 35, 0), (1, 60, 0)):
            with self.subTest(entrenchment=entr, favor=favor):
                self.assertAlmostEqual(self.num("te_pa_pv_fv_drift_value", te_pa_gen_pv_entr_value=entr,
                                                te_pa_v_fv=favor), gain, places=6)
        # the Favored posture earns no Favor (the owner, 2026-12-19: a posture is no way to bank Favor)
        turn = flat(block(FAVOR_EFFECTS, "te_pa_fv_turn"))
        self.assertNotIn("te_pa_favor_posture", turn)
        self.assertNotIn("te_pa_favor_posture", numbers(FAVOR_VALUES))
        # the drift stays quiet: it never restarts the fade's grace
        self.assertIn("te_pa_fv_quiet value = 1 } te_pa_favor_set = { BY = te_pa_pv_fv_drift_value", turn)


class SurfacesTest(unittest.TestCase):
    def test_the_buttons_are_the_players_own(self):
        # The grant picker: each button sits in the popup's generated sections, in a block of a shape that guards it
        # (te_pa_pv_buttons' "buttons", te_pa_pv_slot's "slot_button": a liability's modes' buttons stand in a row
        # of slots under their columns since 2026-12-08), and each kind's in its own popup.
        gui = pa_gui(ROOT)
        picker = text(PICKER_GUI)
        card = picker[picker.index("type te_pa_pv_popup_firm = "):picker.index("type te_pa_pv_grid_org = ")]
        sguis = re.findall(r"(?m)^(te_pa_pv_\w+_sgui) = \{", text(SGUIS))
        org_card = picker[picker.index("type te_pa_pv_popup_org = "):]
        for shape, slot in (("te_pa_pv_buttons", "buttons"), ("te_pa_pv_slot", "slot_button")):
            body = gui[gui.index(f"type {shape} = "):]
            body = body[:body.index("\n\ttype ")]
            guard = body.rindex("using = te_own_country_only", 0, body.index(f'block "{slot}"'))
            self.assertNotIn("}", body[guard:body.index(f'block "{slot}"')], f"{shape}: the guard holds its block")
        self.assertEqual(set(sguis), {"te_pa_pv_champ_grant_sgui", "te_pa_pv_champ_revoke_sgui",
                                      "te_pa_pv_charter_revoke_sgui", "te_pa_pv_seat_grant_sgui",
                                      "te_pa_pv_seat_revoke_sgui", "te_pa_pv_proc_grant_sgui",
                                      "te_pa_pv_proc_revoke_sgui", "te_pa_pv_pat_grant_sgui",
                                      "te_pa_pv_pat_revoke_sgui", "te_pa_pv_media_grant_sgui",
                                      "te_pa_pv_media_revoke_sgui", "te_pa_pv_thr_imp_sgui", "te_pa_pv_thr_lift_sgui",
                                      *(f"te_pa_pv_{g}_{a}_sgui" for g in ("rsg", "ext", "tax", "llc", "excl", "fund",
                                                                            "dep", "adm", "rsv")
                                        for a in ("grant", "revoke")),
                                      *(f"te_pa_pv_{g}_{a}_sgui" for g in ("ovs", "gold", "ovo", "ip", "scr", "util",
                                                                            "lcd", "inj", "neu")
                                        for a in ("neg", "imp", "lift")),
                                      *(f"te_pa_pv_{g}_{a}_sgui" for g in ("pol", "pob", "asm", "frz")
                                        for a in ("imp", "lift"))})
        for sgui in sguis:
            with self.subTest(sgui=sgui):
                home = org_card if sgui.startswith(("te_pa_pv_pat_", "te_pa_pv_ovo_", "te_pa_pv_media_",
                                                    "te_pa_pv_thr_", "te_pa_pv_excl_", "te_pa_pv_fund_",
                                                    "te_pa_pv_dep_", "te_pa_pv_adm_", "te_pa_pv_rsv_",
                                                    "te_pa_pv_pob_", "te_pa_pv_asm_", "te_pa_pv_frz_",
                                                    "te_pa_pv_inj_", "te_pa_pv_neu_")) else card
                at = home.index(f"GetScriptedGui('{sgui}')")
                slot = home[:at][home[:at].rindex("blockoverride "):]
                self.assertTrue(slot.startswith(('blockoverride "buttons"', 'blockoverride "slot_button"')), sgui)
                body = flat(block(SGUIS, sgui))
                self.assertIn(f"custom_tooltip = {sgui.replace('_sgui', '_does_tt')}", body)

    def test_every_verb_has_its_line(self):
        custom = text(CUSTOM_LOC)
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        verbs = [*range(480, 494), *range(500, 518), *range(520, 533), *range(563, 583), *range(583, 598)]
        for verb in verbs:
            with self.subTest(verb=verb):
                self.assertRegex(custom, rf"var:te_pa_lg_verb_\$N\$ ?\?= {verb}\b|te_pa_ledger_verb_{verb}\b")
                self.assertRegex(loc, rf"(?m)^ te_pa_ledger_verb_{verb}:0 ")
        # the buttons', the quarter's and the company town's lines are written into the sguis, the chassis and Labor
        effects = flat(text(PV_EFFECTS) + text(SGUIS) + text("common/scripted_effects/te_pa_osa_effects.txt")
                       + text(CORE_EFFECTS) + text("common/scripted_effects/te_pa_workforce_effects.txt"))
        for verb in verbs:
            self.assertIn(f"VERB = {verb}", effects)

    def test_the_concepts_and_names_exist(self):
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        for c in ("privilege", "liability", "entr", "burden"):
            self.assertRegex(loc, rf"(?m)^ concept_te_pa_pv_{c}:0 ")
            self.assertRegex(loc, rf"(?m)^ concept_te_pa_pv_{c}_desc:0 ")
        for g in cfg.PV_GRANTS:
            for key in set(g.names):
                self.assertRegex(loc, rf"(?m)^ {key}:0 ", g.id)

    # The owner, 2026-12-08: "In 'Firm gains a procurement contract' - procurement contract should be a concept. Same
    # for others. Nothing shows what many privileges do before you enact them now." Each grant has a concept (a firm's
    # and an organization's Special Oversight share one), whose description states the grant's side and weight from the
    # table, and every line that grants one links it.
    CONCEPT = {"ovs": "oversight", "ovo": "oversight"}
    GRANT_LINES = {
        "charter": ("te_pa_charter_grant_tt", "te_pa_sa_charter_does_tt"),
        "champ": ("te_pa_pv_champ_set_tt",), "seat": ("te_pa_pv_seat_set_tt",), "proc": ("te_pa_pv_proc_set_tt",),
        "rsg": ("te_pa_pv_rsg_set_tt",), "ext": ("te_pa_pv_ext_set_tt",), "tax": ("te_pa_pv_tax_set_tt",),
        "llc": ("te_pa_pv_llc_set_tt",),
        "ovs": ("te_pa_pv_ovs_neg_set_tt", "te_pa_pv_ovs_imp_set_tt"),
        "gold": ("te_pa_pv_gold_neg_set_tt", "te_pa_pv_gold_imp_set_tt"),
        "ip": ("te_pa_pv_ip_neg_set_tt", "te_pa_pv_ip_imp_set_tt"), "levy": ("te_pa_sa_levy_does_tt",),
        "scr": ("te_pa_pv_scr_neg_set_tt", "te_pa_pv_scr_imp_set_tt"),
        "util": ("te_pa_pv_util_neg_set_tt", "te_pa_pv_util_imp_set_tt"),
        "lcd": ("te_pa_pv_lcd_neg_set_tt", "te_pa_pv_lcd_imp_set_tt"), "pol": ("te_pa_pv_pol_imp_set_tt",),
        "recog": ("te_pa_osa_recognize_does_tt",), "pat": ("te_pa_pv_pat_set_tt",),
        "media": ("te_pa_pv_media_set_tt",), "excl": ("te_pa_pv_excl_set_tt",), "fund": ("te_pa_pv_fund_set_tt",),
        "dep": ("te_pa_pv_dep_set_tt",), "adm": ("te_pa_pv_adm_set_tt",), "rsv": ("te_pa_pv_rsv_set_tt",),
        "ovo": ("te_pa_pv_ovo_neg_set_tt", "te_pa_pv_ovo_imp_set_tt"),
        "thr": ("te_pa_pv_thr_imp_set_tt",), "pob": ("te_pa_pv_pob_imp_set_tt",),
        "asm": ("te_pa_pv_asm_imp_set_tt",), "frz": ("te_pa_pv_frz_imp_set_tt",),
        "inj": ("te_pa_pv_inj_neg_set_tt", "te_pa_pv_inj_imp_set_tt"),
        "neu": ("te_pa_pv_neu_neg_set_tt", "te_pa_pv_neu_imp_set_tt"), "ban": ("te_pa_osa_ban_does_tt",),
        # a Regional Bloc's (Phase 2, slice c3a)
        **{g: (f"te_rb_pv_{g}_set_tt", f"te_rb_pv_{g}_grant_does_tt") for g in ("fis", "blk", "rco", "veto", "lpc", "hrc",
                                                                                      "sez", "min")},
        **{g: (f"te_rb_lb_{g}_set_tt", f"te_rb_lb_{g}_imp_does_tt") for g in ("icp", "rcl", "cgr", "rcv", "rap", "apg",
                                                                              "gfd", "ufm")},
        # a Criminal Network's (Phase 3, step 4a)
        **{g: (f"te_crim_pv_{g}_set_tt", f"te_crim_pv_{g}_grant_does_tt") for g in ("trc", "cor", "inf", "mch", "vic",
                                                                                      "len", "mus", "dna")},
        # and its liabilities (step 4b)
        **{g: (f"te_crim_lb_{g}_set_tt", f"te_crim_lb_{g}_imp_does_tt") for g in ("stf", "afo", "wit", "mcr", "aml", "cus", "csp", "acc")},
    }

    def test_every_grant_button_says_what_it_grants(self):
        """The owner, 2026-12-08, on "We give the firm a standing procurement contract": "A standing procurement
        contract is purely a mod concept. So without explaining it, it is about as helpful as saying 'we give the firm
        a sproink'". Every privilege button's does line links its grant's concept in its first sentence."""
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        sguis = re.findall(r"(?m)^(te_pa_pv_\w+)_sgui = \{", text(SGUIS))
        self.assertGreater(len(sguis), 20)
        for sgui in sguis:
            grant = sgui.split("_")[3]
            concept = f"concept_te_pa_pv_{self.CONCEPT.get(grant, grant)}"
            with self.subTest(sgui=sgui):
                line = re.search(rf"(?m)^ {sgui}_does_tt:0 \"(.*)\"", loc).group(1)
                self.assertIn(f"[{concept}]", line.split(". ")[0])

    def test_every_grant_has_its_concept(self):
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        concepts = no_comments(text("common/game_concepts/extra_concepts.txt"))
        self.assertEqual(set(self.GRANT_LINES), {g.id for g in cfg.PV_GRANTS})
        for g in cfg.PV_GRANTS:
            concept = f"concept_te_pa_pv_{self.CONCEPT.get(g.id, g.id)}"
            with self.subTest(grant=g.id):
                self.assertRegex(concepts, rf"(?m)^{concept} = \{{\}}")
                self.assertRegex(loc, rf"(?m)^ {concept}:0 \"[A-Z]")
                desc = re.search(rf"(?m)^ {concept}_desc:0 \"(.*)\"", loc)
                self.assertIsNotNone(desc)
                if g.kind in ("bloc", "crim"):
                    # a bloc's states the side unlinked: the frame's concept of a privilege names firms, which a
                    # container actor's text may not reach (test_pa_actor_reach.py, TextTest)
                    self.assertIn(f"A {g.side} of weight {g.weight}", desc.group(1))
                else:
                    self.assertIn(f"[concept_te_pa_pv_{g.side}] of weight {g.weight}", desc.group(1))
                for key in self.GRANT_LINES[g.id]:
                    line = re.search(rf"(?m)^ {key}:0 \"(.*)\"", loc)
                    self.assertIsNotNone(line, key)
                    self.assertIn(f"[{concept}]", line.group(1), key)

    # Issue #2453: the terms the grants' lines and concepts name, each a concept of its own (test_private_actors_window
    # TERMS), and the words that name each. "press" is the holding only after "its", "a" or "the": a goal that presses
    # a firm is a verb.
    TERM_WORDS = {
        "militancy": r"militancy", "open_body": r"open body", "cells": r"cells|network", "armed_wing": r"armed wing",
        "regulator": r"captured regulator", "press": r"(?:its|a|the) press", "foundation": r"foundation",
        "laboratory": r"laboratory",
    }

    def test_every_grant_line_links_the_terms_it_names(self):
        """A grant's concept, its line on the grants card, its buttons' lines and the Recognize, Ban and Lift lines
        link each of these terms where they name it, as the first mention, so no player meets one unexplained."""
        loc = {}
        for p in (ROOT / "localization/english").glob("*.yml"):
            for m in re.finditer(r'(?m)^ (\w+):\d* "(.*)"', p.read_text(encoding="utf-8-sig")):
                loc[m.group(1)] = m.group(2)
        keys = [k for k in loc if re.match(r"concept_te_pa_pv_\w+_desc$|te_pa_pv_(line_\w+_tt|\w+_does_tt|card_eb_tt)$"
                                           r"|te_pa_osa_(recognize|ban|lift)_does_tt$", k)]
        self.assertGreater(len(keys), 50)
        crim = [g.id for g in cfg.PV_GRANTS if g.kind == "crim"]
        crim_keys = {*(f"concept_te_pa_pv_{g}_desc" for g in crim), *(f"te_pa_pv_line_{g}_tt" for g in crim)}
        linked = 0
        for key in keys:
            value = loc[key]
            prose = re.sub(r"\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\]|\$[\w|.]+\$", "\x00", value)
            for term, words in self.TERM_WORDS.items():
                if term == "cells" and key in crim_keys:
                    # a Criminal Network's grant names the network itself, not an organization's cells (step 4a)
                    continue
                first = re.search(rf"(?i)\b(?:{words})\b", prose)
                link = re.search(rf"\[Concept\('concept_te_pa_{term}',|\[concept_te_pa_{term}\]", value)
                if not first and not link:
                    continue
                with self.subTest(key=key, term=term):
                    self.assertIsNotNone(link, f"{key} names {term} without its concept")
                    # the link comes before any plain mention
                    before = re.sub(r"\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\]|\$[\w|.]+\$", "\x00",
                                    value[:link.start()])
                    self.assertIsNone(re.search(rf"(?i)\b(?:{words})\b", before), key)
                    linked += 1
        self.assertGreater(linked, 30)


def law_bodies(law: str) -> str:
    """Every block that names a law (its definition or an INJECT: of it) in common/laws/, flattened together."""
    out = []
    for path in sorted((ROOT / "common/laws").glob("*.txt")):
        src = no_comments(path.read_text(encoding="utf-8-sig"))
        for m in re.finditer(rf"(?m)^(?:INJECT:)?{re.escape(law)} = \{{", src):
            depth = 0
            for j in range(m.end() - 1, len(src)):
                if src[j] == "{":
                    depth += 1
                elif src[j] == "}":
                    depth -= 1
                    if depth == 0:
                        out.append(src[m.end():j])
                        break
    return flat(" ".join(out))


class PackageTwoTest(unittest.TestCase):
    """Council Seat (firms), Patronage Appointments (organizations) and Guaranteed Procurement (spec § 7.2, grants 1
    and 3)."""

    def test_the_gates_and_what_ends_a_grant(self):
        self.assertEqual(flat(block(PV_TRIGGERS, "te_pa_pv_seat_law")), "NOT = { has_law = law_type:law_anarchy }")
        self.assertEqual(flat(block(PV_TRIGGERS, "te_pa_pv_proc_law")),
                         "NOT = { has_law = law_type:law_command_economy } "
                         "NOT = { has_law = law_type:law_cooperative_ownership }")
        month = flat(block(PV_EFFECTS, "te_pa_pv_month"))
        self.assertIn("te_pa_pv_seat_law = no } every_company = { limit = { has_variable = te_pa_pv_seat } "
                      "te_pa_pv_grant_lapse = { VAR = te_pa_pv_seat VERB = 489 } }", month)
        self.assertIn("te_pa_pv_proc_end = { VERB = 490 }", month)
        self.assertIn("VAR = te_pa_pv_pat VERB = 493", month)
        self.assertIn("te_pa_pv_grant_end = { VAR = te_pa_pv_pat VERB = 493 }", flat(block("common/scripted_effects/te_pa_osa_effects.txt",
                                                             "te_pa_osa_ban")))
        # a banned organization can't be given patronage
        self.assertIn("te_pa_osa_row_isnt", flat(block(PV_TRIGGERS, "te_pa_pv_can_pat_row")))

    def test_the_laws_price_each_grant(self):
        want = {
            "country_pv_seat_cost_mult": {
                -0.25: ("law_corporate_state", "law_dirigisme", "law_technocracy", "law_single_party_state",
                        "law_neocameralism"),
                0.25: ("law_laissez_faire", "law_liquid_democracy")},
            "country_pv_pat_cost_mult": {
                -0.25: ("law_hereditary_bureaucrats", "law_appointed_bureaucrats", "law_oligarchy", "law_autocracy",
                        "law_single_party_state", "law_corporate_state")},
            "country_pv_pat_legit_add": {
                3: ("law_elected_bureaucrats", "law_open_government", "law_judicial_supremacy",
                    "law_liquid_democracy", "law_automated_bureaucracy")},
            "country_pv_proc_cost_mult": {
                -0.25: ("law_interventionism", "law_dirigisme", "law_guilds_chartered_monopolies",
                        "law_ministry_of_war", "law_ministry_of_commerce"),
                0.25: ("law_laissez_faire", "law_freedom_of_contract", "law_open_government")},
        }
        for mod, by in want.items():
            for value, laws in by.items():
                for law in laws:
                    with self.subTest(modifier=mod, law=law):
                        self.assertIn(f"{mod} = {value}", law_bodies(law))
        # Supply Chain Management is a technology, and carries its price in its own block
        tech = flat(block("common/technology/technologies/era_9.txt", "supply_chain_management"))
        self.assertIn("country_pv_proc_cost_mult = -0.1", tech)
        types = flat(text("common/modifier_type_definitions/te_pa_pv_modifier_types.txt"))
        for mod in want:
            self.assertIn(f"{mod} = {{", types)

    def test_what_a_seat_and_patronage_do(self):
        n = numbers(PV_VALUES)
        self.assertEqual(n["te_pa_pv_seat_law_mult"], 0.75)
        self.assertEqual(n["te_pa_pv_seat_ceiling"], 10)
        self.assertEqual(n["te_pa_pv_seat_conn_year"], 5)
        self.assertEqual(n["te_pa_pv_pat_mil"], 15)
        # (package 5 multiplies it by 1.5 past the overmighty line: PackageFiveTest)
        self.assertTrue(flat(block(PV_VALUES, "te_pa_pv_law_press_mult")).startswith(
            "value = 1 if = { limit = { has_variable = te_pa_pv_seat } value = te_pa_pv_seat_law_mult }"))
        goals = "common/script_values/te_pa_goals_values.txt"
        self.assertIn("multiply = te_pa_pv_law_press_mult", flat(block(goals, "te_pa_p_law_value")))
        for h, var, sign in (("press", "te_pa_pv_seat", "value ="), ("found", "te_pa_pv_seat", "value ="),
                             ("org", "te_pa_pv_pat", "value ="), ("cell", "te_pa_pv_pat", "subtract ="),
                             ("arm", "te_pa_pv_pat", "subtract =")):
            with self.subTest(holding=h):
                self.assertTrue(flat(block(PV_VALUES, f"te_pa_ct_{h}_pv_value")).startswith(
                                 f"value = 0 if = {{ limit = {{ has_variable = {var} }} {sign} te_pa_pv_seat_ceiling }}"))
        for h in ("org", "cell", "arm"):
            self.assertIn("pv", cfg.ORG_CEILING_TERMS[h])
        self.assertTrue(flat(block("common/script_values/te_pa_core_values.txt", "te_pa_conn_inflow_year"))
                        .endswith("add = te_pa_pv_conn_year_value if = { limit = { has_variable = te_pa_pv_pob } "
                                  "multiply = te_pa_pv_pob_conn_mult }"))
        conn = flat(block(PV_VALUES, "te_pa_pv_conn_year_value"))
        self.assertIn("has_variable = te_pa_pv_seat has_variable = te_pa_pv_pat", conn)
        self.assertIn("grant", cfg.ORG_MIL_TERMS)
        org_values = "common/script_values/te_pa_org_values.txt"
        self.assertIn("if = { limit = { has_variable = te_pa_pv_pat } subtract = te_pa_pv_pat_mil }",
                      flat(block(org_values, "te_pa_ml_grant_value")))
        self.assertIn("has_variable = te_pa_ml_grant } add = var:te_pa_ml_grant", flat(block(org_values, "te_pa_org_mil_raw")))
        # revoking patronage costs the organization's own group, a firm's grant its executive's
        cost = flat(block(PV_EFFECTS, "te_pa_pv_revoke_cost"))
        self.assertIn("limit = { te_pa_is_ma = yes } var:te_pa_ma_ig ?= {", cost)
        self.assertIn("executive ?= { interest_group ?= {", cost)

    def test_the_patron_and_the_calm(self):
        mods = values(MODIFIERS)
        self.assertEqual(mods["te_pa_pv_patron"][1]["interest_group_approval_add"][1], "1")
        self.assertEqual(mods["te_pa_pv_seat_calm"][1]["political_movement_radicalism_add"][1], "-0.1")
        ladder = flat(block(PV_EFFECTS, "te_pa_pv_refresh_now"))
        # the ladder (te_pa_pv_patron_ladder's body): the old rung off before a new one goes on
        self.assertLess(ladder.index("remove_modifier_if_exists_effect = { MODIFIER = te_pa_pv_patron }"),
                        ladder.index("add_modifier = { name = te_pa_pv_patron"))
        rungs = re.findall(r"var:te_pa_pv_pat_ig >= (\d+) \} add_modifier = \{ name = te_pa_pv_patron "
                           r"multiplier = (\d+) \}", ladder)
        self.assertEqual([(int(a), int(b)) for a, b in rungs], [(3, 3), (2, 2), (1, 1)])
        self.assertIn("set_variable = { name = te_pa_pv_pat_ig value = 0 }", flat(block(PV_EFFECTS, "te_pa_pv_refresh_now")))
        quarter = flat(block(PV_EFFECTS, "te_pa_pv_org_quarter"))
        self.assertIn("NOT = { has_modifier = te_pa_pv_seat_calm } } add_modifier = { name = te_pa_pv_seat_calm }",
                      quarter)
        self.assertIn("else = { remove_modifier_if_exists_effect = { MODIFIER = te_pa_pv_seat_calm } }", quarter)
        self.assertIn("te_pa_pv_org_quarter = yes",
                      flat(block("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_osa_quarter")))
        down = flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown"))
        for mod in ("te_pa_pv_patron", "te_pa_pv_seat_calm"):
            self.assertIn(f"MODIFIER = {mod}", down)

    def test_the_procurement_contract(self):
        n = numbers(PV_VALUES)
        relief = numbers("common/script_values/te_pa_relief_values.txt")
        self.assertEqual(n["te_pa_pv_proc_press_mult"], 0.5)
        self.assertAlmostEqual(n["te_pa_pv_proc_gdp_per_share"], relief["te_pa_relief_gdp_per_share"] / 2)
        self.assertAlmostEqual(n["te_pa_pv_proc_gdp_cap"], relief["te_pa_relief_gdp_cap"] / 2)
        # GDP over the country's levels first, then the firm's levels and a tenth, then the cap: the engine stores
        # units of 1e-5, so a small firm's share times a tenth (0.00004 x 0.1) was 0 and its contract read 0 a week
        year = flat(block(PV_VALUES, "te_pa_pv_proc_year_value"))
        self.assertEqual(year, "value = 0 owner ?= { add = gdp } divide = te_pa_home_levels_floor "
                               "multiply = te_pa_v_levels multiply = te_pa_pv_proc_gdp_per_share min = 0 "
                               "max = te_pa_pv_proc_cap_value")
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_proc_cap_value")),
                         "value = 0 owner ?= { add = gdp } multiply = te_pa_pv_proc_gdp_cap min = 0")
        goals = "common/script_values/te_pa_goals_values.txt"
        for goal in ("te_pa_p_market_value", "te_pa_p_survival_value"):
            self.assertIn("multiply = te_pa_pv_proc_press_value", flat(block(goals, goal)), goal)
        # and the text names those two, Survival (goal 8) and A Protected Market (goal 2): it named Cheaper Inputs
        # (goal 1) until 2026-12-08
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        line = re.search(r"(?m)^ te_pa_pv_line_proc_tt:0 \"(.*)\"", loc).group(1)
        self.assertIn("$te_pa_goal_8$ and $te_pa_goal_2$", line)
        self.assertNotIn("$te_pa_goal_1$", line)
        for key in ("te_pa_pv_proc_grant_does_tt", "concept_te_pa_pv_proc_desc"):
            line = re.search(rf"(?m)^ {key}:0 \"(.*)\"", loc).group(1)
            self.assertIn("[concept_te_pa_goal_survival] and [concept_te_pa_goal_market]", line, key)
            self.assertNotIn("goal_inputs", line, key)
            self.assertNotIn("$te_pa_goal_1$", line, key)
        # the treasury's weekly sum is the contract's upkeep; the law moves its authority, not the sum
        g = {g.id: g for g in cfg.PV_GRANTS}["proc"]
        self.assertEqual(dict(g.upkeep)["exp"], "te_pa_pv_proc_week_value")
        self.assertEqual(g.law_axes, ("auth",))
        # its Funds are credited at the quarter as a relief line's are, and the Funds cap's room grows by as much
        # (one settle for each grant the treasury pays weekly, the contract's and the Tax Exemption's, since 2026-12-08)
        self.assertEqual(flat(block(PV_EFFECTS, "te_pa_pv_proc_settle")), "te_pa_pv_pay_settle = { ID = proc }")
        settle = flat(block(PV_EFFECTS, "te_pa_pv_pay_settle"))
        self.assertIn("te_pa_income = { AMOUNT = var:te_pa_pv_$ID$_credit SRC = relief }", settle)
        self.assertIn("change_variable = { name = te_pa_rl_cap_due add = var:te_pa_pv_$ID$_credit }", settle)
        self.assertTrue(settle.endswith("remove_variable = te_pa_pv_$ID$_credit }"))
        quarter = flat(text(CORE_EFFECTS))
        self.assertLess(quarter.index("te_pa_pv_proc_settle = yes"), quarter.index("te_pa_drop = { VAR = te_pa_rl_cap_raise }"))
        end = flat(block(PV_EFFECTS, "te_pa_pv_proc_end"))
        self.assertLess(end.index("te_pa_pv_proc_settle = yes"), end.index("te_pa_drop = { VAR = te_pa_pv_proc_paid }"))
        resume = flat(block(PV_EFFECTS, "te_pa_pv_resume"))
        for var in ("te_pa_pv_seat", "te_pa_pv_proc", "te_pa_pv_proc_paid"):
            self.assertIn(f"te_pa_month_shift = {{ VAR = {var} }}", resume)

    def test_a_small_firms_contract_survives_the_engines_units(self):
        """The engine stores values in units of 1e-5 (scripting_best_practices.md), truncating each step. The old
        order, GDP x (levels / home levels x a tenth), cut a small firm's share to 0 and its contract read 0 a week
        (the Megaproject Anchor Tenant tooltip, 2026-12-08); the new order is run here in those units."""
        unit = 100000

        def fx(x):
            return int(x * unit)

        def mul(a, b):
            return a * b // unit

        def div(a, b):
            return a * unit // b

        gdp, home, per_share, cap, weeks = fx(2.4e12), fx(60000), fx(0.1), fx(0.0025), fx(52)

        def old_week(levels):
            share = min(div(fx(levels), home), fx(1))
            share = min(mul(share, per_share), cap)
            return div(mul(gdp, share), weeks)

        def new_week(levels):
            year = mul(mul(div(gdp, home), fx(levels)), per_share)
            return div(min(year, mul(gdp, cap)), weeks)

        for levels in (1, 2, 3):
            self.assertEqual(old_week(levels), 0, "the old order's weekly sum for a firm of %d levels" % levels)
            # a tenth of the firm's levels' share of GDP, a week: 2.4e12 / 60000 x levels x 0.1 / 52
            self.assertAlmostEqual(new_week(levels) / unit, 2.4e12 / 60000 * levels * 0.1 / 52, delta=1)
        # a large firm still meets the cap: a quarter of a percent of GDP a year, a week
        self.assertAlmostEqual(new_week(5000) / unit, 2.4e12 * 0.0025 / 52, delta=1)
        # and the order in the files is the new one: nothing under 1 is multiplied in before GDP
        year = flat(block(PV_VALUES, "te_pa_pv_proc_year_value"))
        self.assertLess(year.index("add = gdp"), year.index("divide = te_pa_home_levels_floor"))
        self.assertLess(year.index("divide = te_pa_home_levels_floor"), year.index("multiply = te_pa_pv_proc_gdp_per_share"))

    def test_an_ai_governments_rules(self):
        quarter = flat(block(PV_EFFECTS, "te_pa_pv_ai_quarter"))
        order = [quarter.index(f"te_pa_pv_ai_{g}_fit = yes") for g in ("champ", "seat", "proc", "pat")]
        self.assertEqual(order, sorted(order), "one grant a quarter, in the order champion, seat, contract, patronage")
        for g in ("seat", "proc", "pat"):
            fit = flat(block(PV_TRIGGERS, f"te_pa_pv_ai_{g}_fit"))
            with self.subTest(grant=g):
                for needed in ("var:te_pa_posture ?= 1", f"NOT = {{ has_variable = te_pa_pv_{g} }}",
                               "te_pa_wait_over = { VAR = te_pa_pv_ai_again }"):
                    self.assertIn(needed, fit)
        self.assertIn("te_pa_gen_is_military = yes", flat(block(PV_TRIGGERS, "te_pa_pv_ai_proc_fit")))
        pat = flat(block(PV_TRIGGERS, "te_pa_pv_ai_pat_fit"))
        for needed in ("te_pa_v_stage = 2", "var:te_pa_ig_gov ?= 1", "NOT = { has_variable = te_pa_org_banned }"):
            self.assertIn(needed, pat)
        self.assertIn("var:te_pa_ig_gov ?= 1", flat(block(PV_TRIGGERS, "te_pa_pv_ai_seat_fit")))
        self.assertEqual(cfg.FEATURES["military"].groups, ("bg_military_industry", "bg_ship_construction"))
        self.assertIn("te_pa_pv_ai_again", cfg.MA_MONTH_STAMPS)


class PackageThreeTest(unittest.TestCase):
    """Special Oversight (a firm's and an organization's) and Golden Share (spec § 7.2, grants 2 and 5): the two modes
    of § 5.6, the covert tier of § 6.2, and what each does to the actor."""

    OSA_EFFECTS = "common/scripted_effects/te_pa_osa_effects.txt"
    EVENTS = "events/te_pa_pv_events.txt"

    def test_the_two_modes(self):
        neg = flat(block(PV_EFFECTS, "te_pa_pv_impose_neg"))
        self.assertIn("set_variable = { name = te_pa_pv_$ID$_neg value = 1 }", neg)
        self.assertNotIn("te_pa_pv_coerce_cost", neg)
        coerced = flat(block(PV_EFFECTS, "te_pa_pv_impose_coerced"))
        self.assertIn("te_pa_drop = { VAR = te_pa_pv_$ID$_neg }", coerced)
        self.assertIn("te_pa_pv_coerce_cost_$KIND$ = yes", coerced)
        # a firm's cost and an organization's apart: a firm's Favor and approval lines name a firm, and an
        # organization's card asks its buttons' tooltips (test_pa_actor_reach's TextTest)
        firm = flat(block(PV_EFFECTS, "te_pa_pv_coerce_cost_firm"))
        org = flat(block(PV_EFFECTS, "te_pa_pv_coerce_cost_org"))
        for cost in (firm, org):
            self.assertIn("te_pa_pv_griev_add = { BY = 1 }", cost)
        self.assertIn("te_pa_fv_hostile = yes", firm)
        self.assertIn("te_pa_sa_cost = { SIZE = full }", firm)
        self.assertNotIn("te_pa_fv_hostile", org)
        self.assertNotIn("te_pa_sa_cost", org)
        self.assertIn("var:te_pa_ma_ig ?= { te_pa_sa_backers_apply = { SIZE = full } }", org)
        for g, verb, kind in (("ovs", 501, "firm"), ("gold", 506, "firm"), ("ovo", 511, "org")):
            with self.subTest(grant=g):
                self.assertIn(f"te_pa_pv_impose_coerced = {{ ID = {g} VAR = te_pa_pv_{g} VERB = {verb} KIND = {kind} }}",
                              flat(block(SGUIS, f"te_pa_pv_{g}_imp_sgui")))
        enforce = flat(block(PV_EFFECTS, "te_pa_pv_enforce"))
        # an organization's asked liability (3 Special Oversight; 8 and 9 the organization liabilities of 2026-12-09)
        self.assertIn("limit = { OR = { var:te_pa_pv_ask_id ?= 3 var:te_pa_pv_ask_id ?= 8 var:te_pa_pv_ask_id ?= 9 } } "
                      "te_pa_pv_coerce_cost_org = yes } else = { te_pa_pv_coerce_cost_firm = yes }", enforce)
        # the yearly charge: quiet, so the fade's grace doesn't restart; short of Favor, the player is asked
        charge = flat(block(PV_EFFECTS, "te_pa_pv_neg_charge"))
        self.assertIn("set_variable = { name = te_pa_fv_quiet value = 1 } te_pa_favor_set = { BY = "
                      "te_pa_fv_by_pv_$ID$_neg WHY = spent } remove_variable = te_pa_fv_quiet",
                      flat(block(PV_EFFECTS, "te_pa_pv_neg_charge")))
        self.assertIn("set_variable = { name = te_pa_pv_$ID$_ask value = 1 }", charge)
        # every agreed liability is charged at its actor's turn and has the Favor read the charge names: the
        # read is undefined if missed, and three of the 2026-12-08 liabilities first shipped without it
        turns = {"firm": flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_turn")),
                 "org": flat(block(self.OSA_EFFECTS, "te_pa_org_turn"))}
        agreed = [g for g in cfg.PV_GRANTS if g.side == "liability" and "negotiated" in g.modes]
        self.assertTrue({"ovs", "gold", "ovo", "scr", "util", "lcd"} <= {g.id for g in agreed})
        for grant in agreed:
            g = grant.id
            with self.subTest(grant=g):
                self.assertIn(f"te_pa_pv_neg_charge = {{ ID = {g} VAR = te_pa_pv_{g} }}", turns[grant.kind])
                self.assertEqual(flat(block(PV_VALUES, f"te_pa_fv_by_pv_{g}_neg")),
                                 f"value = te_pa_gen_pv_{g}_neg_favor multiply = -1")
        self.assertIn("te_pa_pv_neg_charge = { ID = ovs VAR = te_pa_pv_ovs }", flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_turn")))
        org_turn = flat(block(self.OSA_EFFECTS, "te_pa_org_turn"))
        self.assertIn("te_pa_pv_neg_charge = { ID = ovo VAR = te_pa_pv_ovo }", org_turn)
        self.assertIn("te_pa_pv_cov_roll = { ID = ovo VERB = 515 }", org_turn)
        grants = {g.id: g for g in cfg.PV_GRANTS}
        for g in ("ovs", "ovo"):
            self.assertEqual(grants[g].coerced_axes, ("auth",))
            self.assertEqual(grants[g].law_axes, ("bur",))
        self.assertEqual(grants["gold"].coerced_axes, ())
        for g in ("ovs", "gold", "ovo"):
            self.assertEqual(grants[g].modes, ("negotiated", "coerced"))
            self.assertEqual(grants[g].neg_favor, 8)
        self.assertEqual(cfg.ORG_RECORD_PV_FLAGS[:3], ("te_pa_pv_ovo_neg", "te_pa_pv_ovo_ask", "te_pa_pv_ovo_out"))
        for flag in cfg.ORG_RECORD_PV_FLAGS:
            self.assertIn(flag, cfg.MA_MIRROR_FIELDS)
            self.assertNotIn(flag, cfg.MA_MONTH_STAMPS)

    def test_the_event_asks_and_lapse_is_the_default(self):
        ev = flat(block(self.EVENTS, "te_pa.480"))
        a = ev.index("name = te_pa.480.a")
        b = ev.index("name = te_pa.480.b")
        self.assertIn("default_option = yes te_pa_pv_lapse = yes", ev[a:b])
        self.assertIn("te_pa_pv_enforce = yes", ev[b:])
        self.assertIn("after = { te_pa_drop = { VAR = te_pa_pv_ask_actor } te_pa_drop = { VAR = te_pa_pv_ask_id } }",
                      ev)
        self.assertIn("event_image", ev)
        # the month's asks (te_pa_pv_ask_month's body, written into te_pa_pv_month before the scandal's refresh)
        ask = flat(block(PV_EFFECTS, "te_pa_pv_month"))
        ask = ask[ask.index("if = { limit = { has_variable = te_pa_pv_ask_actor NOT"):
                  ask.index("remove_modifier_if_exists_effect = { MODIFIER = te_pa_pv_scandal }")]
        self.assertIn("limit = { NOT = { has_variable = te_pa_pv_ask_actor } }", ask)
        # an AI country left holding an agreement gets the event too, and lets it lapse
        self.assertNotIn("is_ai", ask)
        self.assertIn("ai_chance = { base = 1 }", ev[a:b])
        self.assertIn("ai_chance = { base = 0 }", ev[b:])
        self.assertTrue(ask.startswith("if = { limit = { has_variable = te_pa_pv_ask_actor NOT = { "
                                       "var:te_pa_pv_ask_actor ?= { te_pa_pv_asks = yes } } }"),
                        "a staged ask whose event never fired is cleared first")
        self.assertIn("trigger_event = { id = te_pa.480 popup = yes }", flat(block(PV_EFFECTS, "te_pa_pv_ask_stage")))
        month = flat(block(PV_EFFECTS, "te_pa_pv_month"))
        # the asks, then the scandal's refresh, then the refresh (their bodies written into the month)
        asks = month.index("if = { limit = { has_variable = te_pa_pv_ask_actor NOT")
        scandal = month.index("remove_modifier_if_exists_effect = { MODIFIER = te_pa_pv_scandal }", asks)
        self.assertLess(scandal, month.index("te_pa_pv_refresh_now = yes", scandal))
        self.assertTrue(month.endswith("te_pa_pv_refresh_now = yes"))

    def test_the_gates_and_what_ends_a_liability(self):
        for g in ("ovs", "gold"):
            for act in ("neg", "imp"):
                self.assertIn("te_pa_sa_row_ours = yes", flat(block(PV_TRIGGERS, f"te_pa_pv_can_{g}_{act}_row")))
        for act in ("neg", "imp"):
            self.assertIn("te_pa_pv_proc_law = yes", flat(block(PV_TRIGGERS, f"te_pa_pv_can_gold_{act}_row")))
            self.assertIn("IS = te_pa_osa_banned_now", flat(block(PV_TRIGGERS, f"te_pa_pv_can_ovo_{act}_row")))
        for g in ("ovs", "gold", "ovo"):
            self.assertIn(f"te_pa_pv_row_favor_covers = {{ ID = {g} }}",
                          flat(block(PV_TRIGGERS, f"te_pa_pv_can_{g}_neg_row")))
        month = flat(block(PV_EFFECTS, "te_pa_pv_month"))
        self.assertIn("te_pa_pv_proc_law = no } every_company = { limit = { has_variable = te_pa_pv_gold } "
                      "te_pa_pv_liab_end = { ID = gold VAR = te_pa_pv_gold VERB = 516 } }", month)
        self.assertIn("has_variable = te_pa_pv_ovo has_variable = te_pa_org_banned } te_pa_pv_ovo_lapse = yes", month)
        self.assertIn("te_pa_pv_ovo_lapse = yes", flat(block(self.OSA_EFFECTS, "te_pa_osa_ban")))
        self.assertIn("VERB = 517", flat(block(PV_EFFECTS, "te_pa_pv_ovo_lapse")))
        end = flat(block(PV_EFFECTS, "te_pa_pv_liab_end"))
        for flag in ("neg", "ask", "out"):
            self.assertIn(f"te_pa_drop = {{ VAR = te_pa_pv_$ID$_{flag} }}", end)

    def test_the_laws_price_each_liability(self):
        want = {
            "country_pv_ovs_cost_mult": {
                -0.25: ("law_secret_police", "law_shinsengumi", "law_third_section", "law_okhrana",
                        "law_extraordinary_commission", "law_ministry_of_intelligence_and_security",
                        "law_intrusive_surveillance", "law_trust_busting", "law_ministry_of_consumer_protection")},
            "country_pv_ovo_cost_mult": {
                -0.25: ("law_secret_police", "law_shinsengumi", "law_third_section", "law_okhrana",
                        "law_extraordinary_commission", "law_ministry_of_intelligence_and_security",
                        "law_intrusive_surveillance")},
            "country_pv_gold_cost_mult": {
                -0.25: ("law_interventionism", "law_dirigisme", "law_directed_credit_development_banks"),
                0.5: ("law_laissez_faire", "law_freedom_of_contract")},
        }
        for mod, by in want.items():
            for value, laws in by.items():
                for law in laws:
                    with self.subTest(modifier=mod, law=law):
                        self.assertIn(f"{mod} = {value}", law_bodies(law))
        for law in ("law_trust_busting", "law_ministry_of_consumer_protection"):
            self.assertNotIn("country_pv_ovo_cost_mult", law_bodies(law), "a firm's oversight only")
        techs = flat(text("common/technology/technologies/modified.txt"))
        for tech in ("mass_surveillance", "central_archives"):
            body = techs[techs.index(f"INJECT:{tech} = {{"):]
            body = body[:body.index("INJECT:", 1)] if "INJECT:" in body[1:] else body
            for g in ("ovs", "ovo"):
                self.assertIn(f"country_pv_{g}_cost_mult = -0.1", body, tech)
        auto = flat(block("common/technology/technologies/era_9.txt", "automated_surveillance"))
        for g in ("ovs", "ovo"):
            self.assertIn(f"country_pv_{g}_cost_mult = -0.1", auto)
        types = flat(text("common/modifier_type_definitions/te_pa_pv_modifier_types.txt"))
        for mod in want:
            self.assertIn(f"{mod} = {{", types)
        self.assertIn("has_law = law_type:law_guaranteed_liberties has_law = law_type:law_strong_privacy_rights",
                      flat(block(PV_TRIGGERS, "te_pa_pv_ovo_covert_law")))

    def test_what_oversight_does(self):
        n = numbers(PV_VALUES)
        self.assertEqual((n["te_pa_pv_ovs_expose"], n["te_pa_pv_ovs_ramp_months"]), (20, 12))
        self.assertEqual((n["te_pa_pv_ovs_reg_ceiling"], n["te_pa_pv_ovo_cell_ceiling"]), (15, 10))
        self.assertEqual(n["te_pa_pv_ovs_cm_mult"], 0.5)
        for g, age in (("ovs", "te_pa_gen_pv_age_ovs"), ("ovo", "te_pa_gen_pv_age_ovo")):
            ramp = flat(block(PV_VALUES, f"te_pa_pv_{g}_expose_value"))
            self.assertIn(f"value = {age} divide = te_pa_pv_ovs_ramp_months max = 1 multiply = te_pa_pv_ovs_expose",
                          ramp)
        # the larger of the oversight's term and an inquiry's counts: the hook adds the inquiry's, and the
        # oversight's excess over it
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_ovs_over_inq_value")),
                         "value = te_pa_pv_ovs_expose_value subtract = te_pa_inquiry_term min = 0")
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_ovo_over_inq_value")),
                         "value = te_pa_pv_ovo_expose_value subtract = te_pa_osa_expose_inquiry_term min = 0")
        hook = flat(block("common/script_values/te_pa_trust_values.txt", "te_pa_expose_hook_value"))
        self.assertIn("add = te_pa_inquiry_term add = te_pa_pv_ovs_over_inq_value", hook)
        org = flat(block("common/script_values/te_pa_osa_values.txt", "te_pa_org_expose_value"))
        self.assertIn("add = te_pa_osa_expose_inquiry_term add = te_pa_pv_ovo_over_inq_value", org)
        # the regulator's ceiling and the cells'
        self.assertIn("add = te_pa_ct_reg_pv_value",
                      flat(block("common/script_values/te_pa_trust_values.txt", "te_pa_ct_reg_raw")))
        self.assertIn("te_pa_ct_do_$DO$ = { H = reg T = pv }",
                      flat(block("common/scripted_effects/te_pa_strength_effects.txt", "te_pa_ct_terms_reg")))
        self.assertIn("if = { limit = { has_variable = te_pa_pv_ovo } subtract = te_pa_pv_ovo_cell_ceiling }",
                      flat(block(PV_VALUES, "te_pa_ct_cell_pv_value")))
        # the open campaign money's cap
        self.assertIn("multiply = te_pa_pv_ovs_cm_value",
                      flat(block("common/script_values/te_pa_politics_values.txt", "te_pa_cm_cap_room")))

    def test_covert_oversight_and_its_scandal(self):
        roll = flat(block(PV_EFFECTS, "te_pa_pv_cov_roll"))
        self.assertTrue(roll.startswith("if = { limit = { te_pa_gen_pv_cov_$ID$ > 0 } random = { "
                                        "chance = te_pa_org_expose_value"))
        self.assertIn("set_variable = { name = te_pa_pv_$ID$_out value = 1 }", roll)
        self.assertIn("te_pa_ledger_firm = { VERB = $VERB$ }", roll)
        self.assertIn("set_variable = { name = te_pa_pv_scandal_until value = te_pa_pv_scandal_until_value }", roll)
        gen = flat(text(GEN_VALUES))
        self.assertIn("te_pa_gen_pv_cov_ovo = { value = 0 if = { limit = { has_variable = te_pa_pv_ovo NOT = { "
                      "has_variable = te_pa_pv_ovo_out } owner ?= { te_pa_pv_ovo_covert_law = yes } } value = 1 } }", gen)
        # the scandal: one refresh site, untimed with its end month, kept and shifted while the rule is off
        sites = [p.name for p in (ROOT / "common").rglob("*.txt")
                 if "name = te_pa_pv_scandal }" in flat(p.read_text(encoding="utf-8-sig"))]
        self.assertEqual(sites, ["te_pa_pv_effects.txt"])
        self.assertEqual(flat(block(PV_EFFECTS, "te_pa_pv_month")).count("add_modifier"), 1)
        self.assertEqual(values(MODIFIERS)["te_pa_pv_scandal"][1]["country_legitimacy_base_add"][1], "-5")
        self.assertEqual(numbers(PV_VALUES)["te_pa_pv_scandal_months"], 60)
        self.assertIn("te_pa_month_shift = { VAR = te_pa_pv_scandal_until }", flat(block(PV_EFFECTS, "te_pa_pv_resume")))
        self.assertIn("MODIFIER = te_pa_pv_scandal", flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown")))
        # a covert one shows on its own government's page only
        tile = picker_tile("ovo")
        self.assertIn("Country.IsLocalPlayer", tile)
        self.assertIn("te_pa_r_pv_ovo_cov", tile)

    def test_the_golden_share(self):
        n = numbers(PV_VALUES)
        self.assertEqual((n["te_pa_pv_gold_share"], n["te_pa_bd_gold_points"]), (0.2, 5))
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_gold_quarter_value")),
                         "value = te_pa_funds_quarter divide = te_pa_cartel_funds_factor multiply = "
                         "te_pa_pv_gold_share max = te_pa_v_funds min = 0")
        quarter = flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter"))
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_pv_gold_quarter_value USE = other }", quarter)
        self.assertIn("add_treasury = var:te_pa_pv_gold_take", quarter)
        trust = flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter"))
        self.assertLess(trust.index("te_pa_holds_proven_cartel = no"), trust.index("save_scope_as = te_pa_gold_firm"))
        bold = flat(block("common/script_values/te_pa_protect_values.txt", "te_pa_ladder_bold_value"))
        self.assertIn("add = te_pa_bd_gold_value", bold)
        self.assertIn("subtract = te_pa_bd_gold_points", flat(block(PV_VALUES, "te_pa_bd_gold_value")))
        self.assertIn("name = te_pa_bd_gold value = te_pa_bd_gold_value",
                      flat(block(CORE_EFFECTS, "te_pa_bd_write")))

    def test_an_ai_government_coerces_oversight_last(self):
        quarter = flat(block(PV_EFFECTS, "te_pa_pv_ai_quarter"))
        order = [quarter.index(f"te_pa_pv_ai_{g}_fit = yes") for g in ("champ", "seat", "proc", "pat", "ovs")]
        self.assertEqual(order, sorted(order))
        self.assertIn("te_pa_pv_impose_coerced = { ID = ovs VAR = te_pa_pv_ovs VERB = 501 KIND = firm }", quarter)
        self.assertNotIn("te_pa_pv_impose_neg", quarter, "an AI government negotiates no liability")
        fit = flat(block(PV_TRIGGERS, "te_pa_pv_ai_ovs_fit"))
        for needed in ("var:te_pa_posture ?= -1", "te_pa_v_power >= te_pa_gen_big_share",
                       "te_pa_wait_over = { VAR = te_pa_pv_ai_again }"):
            self.assertIn(needed, fit)



class PackageFourTest(unittest.TestCase):
    """Compulsory IP Licensing (spec § 7.2, grant 4) and the media pair, State Media Access and Targeted Throttling
    (grant 6): the laboratory's research hooks, the movement modifiers, U1's play-test item and U2's self-check."""

    OSA_EFFECTS = "common/scripted_effects/te_pa_osa_effects.txt"
    TECH_VALUES = "common/script_values/te_pa_tech_values.txt"

    def test_the_rows(self):
        grants = {g.id: g for g in cfg.PV_GRANTS}
        ip, media, thr = grants["ip"], grants["media"], grants["thr"]
        self.assertEqual((ip.kind, ip.side, ip.weight, ip.modes, ip.neg_favor), ("firm", "liability", 1,
                                                                                   ("negotiated", "coerced"), 8))
        self.assertEqual(ip.upkeep, (("auth", "te_pa_pv_ip_auth_value"),))
        self.assertEqual((ip.resented_by, ip.resent_coerced), ("ig_industrialists", True))
        self.assertEqual((media.kind, media.side, media.upkeep, media.law_legit), ("org", "privilege",
                                                                                    (("auth", 50),), True))
        self.assertEqual((thr.kind, thr.side, thr.modes, thr.covert_law), ("org", "liability", ("coerced",),
                                                                            "te_pa_pv_thr_covert_law"))
        for g in ("te_pa_pv_media", "te_pa_pv_thr"):
            self.assertIn(g, cfg.ORG_RECORD_PV)
        self.assertIn("te_pa_pv_thr_out", cfg.ORG_RECORD_PV_FLAGS)
        # the Industrialists resent licensing forced on a firm, not one agreed
        self.assertIn("NOT = { has_variable = te_pa_pv_ip_neg }", flat(text(GEN_EFFECTS)))
        # the rungs the card and the self-check read are derived, not mirrored
        for field in ("te_pa_pv_media_m", "te_pa_org_rally_m"):
            self.assertIn(field, cfg.MA_DERIVED_FIELDS)

    def test_the_gates_and_what_ends_licensing(self):
        self.assertEqual(flat(block(PV_TRIGGERS, "te_pa_pv_ip_law")),
                         "OR = { has_law = law_type:law_traditional_ip_protection "
                         "has_law = law_type:law_strict_ip_protection }")
        self.assertEqual(flat(block(PV_TRIGGERS, "te_pa_pv_ip_fits")),
                         "te_pa_v_lab > 0 owner ?= { te_pa_pv_ip_law = yes }")
        for act in ("neg", "imp"):
            row = flat(block(PV_TRIGGERS, f"te_pa_pv_can_ip_{act}_row"))
            self.assertIn("te_pa_sa_row_ours = yes", row)
            self.assertIn("te_pa_pv_row_ip_fits = yes", row)
        self.assertIn("te_pa_pv_row_favor_covers = { ID = ip }", flat(block(PV_TRIGGERS, "te_pa_pv_can_ip_neg_row")))
        month = flat(block(PV_EFFECTS, "te_pa_pv_month"))
        self.assertIn("every_company = { limit = { has_variable = te_pa_pv_ip te_pa_pv_ip_fits = no } "
                      "te_pa_pv_liab_end = { ID = ip VAR = te_pa_pv_ip VERB = 525 } }", month)
        for verb, sgui in ((520, "te_pa_pv_impose_neg = { ID = ip VAR = te_pa_pv_ip VERB = 520 }"),
                           (521, "te_pa_pv_impose_coerced = { ID = ip VAR = te_pa_pv_ip VERB = 521 KIND = firm }")):
            with self.subTest(verb=verb):
                self.assertIn(sgui, flat(block(SGUIS, "te_pa_pv_ip_neg_sgui" if verb == 520 else
                                               "te_pa_pv_ip_imp_sgui")))
        self.assertIn("te_pa_pv_neg_charge = { ID = ip VAR = te_pa_pv_ip }", flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_turn")))
        self.assertEqual(flat(block(PV_VALUES, "te_pa_fv_by_pv_ip_neg")),
                         "value = te_pa_gen_pv_ip_neg_favor multiply = -1")
        # the event asks about an agreement no longer paid for, as for the other three
        self.assertIn("has_variable = te_pa_pv_ip_ask } } set_variable = { name = te_pa_pv_ask_id value = 4 }",
                      flat(block(PV_EFFECTS, "te_pa_pv_ask_stage")))
        self.assertIn("var:te_pa_pv_ask_id ?= 4 } } te_pa_drop = { VAR = te_pa_pv_ip_neg } te_pa_drop = { VAR = "
                      "te_pa_pv_ip_ask } te_pa_ledger_firm = { VERB = 523 }", flat(block(PV_EFFECTS, "te_pa_pv_enforce")))
        self.assertIn("var:te_pa_pv_ask_id ?= 4 } } te_pa_pv_liab_end = { ID = ip VAR = te_pa_pv_ip VERB = 524 }",
                      flat(block(PV_EFFECTS, "te_pa_pv_lapse")))
        self.assertIn("te_pa_month_shift = { VAR = te_pa_pv_ip }", flat(block(PV_EFFECTS, "te_pa_pv_resume")))
        clear = flat(block(PV_EFFECTS, "te_pa_pv_clear"))
        for var in ("te_pa_pv_ip", "te_pa_pv_ip_neg", "te_pa_pv_ip_ask"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", clear)

    def test_what_licensing_does(self):
        n = numbers(PV_VALUES)
        self.assertEqual((n["te_pa_pv_ip_auth"], n["te_pa_pv_ip_war_mult"], n["te_pa_pv_ip_lf_mult"]), (75, 0.75, 1.25))
        self.assertEqual((n["te_pa_pv_ip_research_mult"], n["te_pa_pv_ip_edge_mult"], n["te_pa_pv_ip_ceiling"],
                          n["te_pa_pv_ip_tech_weight"]), (1.25, 0.5, 10, 0.75))
        auth = flat(block(PV_VALUES, "te_pa_pv_ip_auth_value"))
        self.assertIn("is_at_war = yes } } multiply = te_pa_pv_ip_war_mult", auth)
        self.assertIn("has_law = law_type:law_strict_ip_protection has_law = law_type:law_laissez_faire } } multiply = "
                      "te_pa_pv_ip_lf_mult", auth)
        # research first on the country's technology, at x1.25, unless an open law already sets the factor
        self.assertIn("has_variable = te_pa_pv_ip", flat(block("common/scripted_triggers/te_pa_tech_triggers.txt",
                                                                "te_pa_rs_state_first")))
        self.assertIn("multiply = te_pa_rs_open_factor } else_if = { limit = { has_variable = te_pa_pv_ip } "
                      "multiply = te_pa_pv_ip_research_mult }", flat(block(self.TECH_VALUES, "te_pa_rs_steps_value")))
        self.assertTrue(flat(block(self.TECH_VALUES, "te_pa_lab_ip_factor")).endswith(
            "if = { limit = { has_variable = te_pa_pv_ip } multiply = te_pa_pv_ip_edge_mult }"))
        # the two ceilings, each a term of its own on the hover
        # (the cartel's term also holds a Public Utility's cap, the firm liabilities of 2026-12-08)
        util = " if = { limit = { has_variable = te_pa_pv_util } add = te_pa_pv_util_cartel_cut_value }"
        for h, raw in (("lab", self.TECH_VALUES), ("cartel", "common/script_values/te_pa_trust_values.txt")):
            with self.subTest(ceiling=h):
                self.assertEqual(flat(block(PV_VALUES, f"te_pa_ct_{h}_pv_value")),
                                 "value = 0 if = { limit = { has_variable = te_pa_pv_ip } subtract = te_pa_pv_ip_ceiling }"
                                 + (util if h == "cartel" else ""))
                self.assertIn(f"add = te_pa_ct_{h}_pv_value", flat(block(raw, f"te_pa_ct_{h}_raw")))
                self.assertIn(f"te_pa_ct_do_$DO$ = {{ H = {h} T = pv }}",
                              flat(block("common/scripted_effects/te_pa_strength_effects.txt", f"te_pa_ct_terms_{h}")))
        self.assertIn("multiply = te_pa_pv_ip_tech_weight } min = te_pa_weight_min",
                      flat(block("common/script_values/te_pa_goals_values.txt", "te_pa_w_tech_value")))

    def test_the_media_pair_on_the_movement(self):
        mods = values(MODIFIERS)
        self.assertEqual(mods["te_pa_pv_media"][1]["political_movement_pop_attraction_mult"][1], "0.10")
        self.assertEqual(mods["te_pa_pv_throttle"][1]["political_movement_pop_attraction_mult"][1], "-0.10")
        quarter = flat(block(PV_EFFECTS, "te_pa_pv_org_quarter"))
        self.assertIn("limit = { has_variable = te_pa_pv_media } remove_modifier_if_exists_effect = { MODIFIER = "
                      "te_pa_pv_throttle } te_pa_pv_media_apply = { MOD = te_pa_pv_media } } else_if = { limit = { "
                      "has_variable = te_pa_pv_thr } remove_modifier_if_exists_effect = { MODIFIER = te_pa_pv_media } "
                      "te_pa_pv_media_apply = { MOD = te_pa_pv_throttle } } else = { te_pa_pv_media_clear = yes }",
                      quarter)
        apply = flat(block(PV_EFFECTS, "te_pa_pv_media_apply"))
        self.assertTrue(apply.startswith("remove_modifier_if_exists_effect = { MODIFIER = $MOD$ }"))
        rungs = re.findall(r"add_modifier = \{ name = \$MOD\$ multiplier = ([\d.]+) \} set_variable = \{ name = "
                           r"te_pa_pv_media_m value = ([\d.]+) \}", apply)
        self.assertEqual(rungs, [("2", "2"), ("1.5", "1.5"), ("1", "1")])
        self.assertLess(apply.index("social_media"), apply.index("mass_media"))
        # the one refresh site of each: the quarter, through te_pa_pv_media_apply
        for mod in ("te_pa_pv_media", "te_pa_pv_throttle"):
            sites = [p.name for p in (ROOT / "common").rglob("*.txt")
                     if f"add_modifier = {{ name = {mod}" in flat(p.read_text(encoding="utf-8-sig"))]
            self.assertEqual(sites, [], mod)
        self.assertEqual([p.name for p in (ROOT / "common").rglob("*.txt")
                          if "te_pa_pv_media_apply = {" in flat(p.read_text(encoding="utf-8-sig"))],
                         ["te_pa_pv_effects.txt"])
        # a click shows at once; a ban, a suspension or the teardown take both off
        # the clicks' effects are written into their buttons
        for eff in ("te_pa_pv_media_grant_sgui", "te_pa_pv_media_revoke_sgui", "te_pa_pv_thr_imp_sgui",
                    "te_pa_pv_thr_lift_sgui"):
            self.assertIn("hidden_effect = { te_pa_pv_org_quarter = yes }", flat(block(SGUIS, eff)), eff)
        self.assertIn("te_pa_pv_media_lapse = yes", flat(block(self.OSA_EFFECTS, "te_pa_osa_ban")))
        self.assertIn("te_pa_pv_media_clear = yes", flat(block(self.OSA_EFFECTS, "te_pa_org_suspend")))
        self.assertIn("te_pa_pv_media_clear = yes", flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown")))
        lapse = flat(block(PV_EFFECTS, "te_pa_pv_media_lapse"))
        for verb in (528, 532):
            self.assertIn(f"VERB = {verb}", lapse)
        # Standing's anchor and the open body's ceiling
        n = numbers(PV_VALUES)
        self.assertEqual((n["te_pa_pv_media_stand"], n["te_pa_pv_thr_ceiling"]), (10, 10))
        self.assertIn("if = { limit = { has_variable = te_pa_pv_media } add = te_pa_pv_media_stand }",
                      flat(block("common/script_values/te_pa_osa_values.txt", "te_pa_org_stand_neutral")))
        self.assertIn("if = { limit = { has_variable = te_pa_pv_thr } subtract = te_pa_pv_thr_ceiling }",
                      flat(block(PV_VALUES, "te_pa_ct_org_pv_value")))

    def test_the_gates_of_the_pair(self):
        self.assertEqual(flat(block(PV_TRIGGERS, "te_pa_pv_media_law")), "has_technology_researched = mass_communication")
        self.assertEqual(flat(block(PV_TRIGGERS, "te_pa_pv_thr_covert_law")),
                         "OR = { has_law = law_type:law_protected_speech has_law = law_type:law_right_of_assembly "
                         "has_law = law_type:law_open_government has_law = law_type:law_net_neutrality }")
        for row, other in (("te_pa_pv_can_media_row", "te_pa_pv_thr"), ("te_pa_pv_can_thr_row", "te_pa_pv_media")):
            body = flat(block(PV_TRIGGERS, row))
            self.assertIn("te_pa_pv_media_law = yes", body)
            self.assertIn("IS = te_pa_osa_banned_now", body)
            self.assertIn(f"te_pa_pv_row_lacks = {{ VAR = {other} ", body, "the pair is exclusive")
        self.assertIn("te_pa_pv_cov_roll = { ID = thr VERB = 531 }", flat(block(self.OSA_EFFECTS, "te_pa_org_turn")))
        tile = picker_tile("thr")
        self.assertIn("Country.IsLocalPlayer", tile)
        self.assertIn("te_pa_r_pv_thr_cov", tile)

    def test_the_laws_price_the_three(self):
        want = {
            "country_pv_ip_cost_mult = -0.25": ("law_trust_busting", "law_ministry_of_science",
                                                "law_national_ai_licensing"),
            "country_pv_media_cost_mult = -0.25": ("law_censorship", "law_outlawed_dissent",
                                                   "law_ministry_of_propaganda", "law_ministry_of_thought_control",
                                                   "law_state_controlled_internet"),
            "country_pv_thr_cost_mult = -0.25": ("law_censorship", "law_outlawed_dissent", "law_ministry_of_propaganda",
                                                 "law_ministry_of_thought_control", "law_state_controlled_internet"),
            "country_pv_media_cost_mult = 0.25": ("law_protected_speech", "law_right_of_assembly",
                                                  "law_open_government", "law_net_neutrality"),
            "country_pv_media_legit_add = 2": ("law_protected_speech", "law_right_of_assembly",
                                               "law_open_government", "law_net_neutrality"),
        }
        for line, laws in want.items():
            for law in laws:
                with self.subTest(line=line, law=law):
                    self.assertIn(line, law_bodies(law))
        types = flat(text("common/modifier_type_definitions/te_pa_pv_modifier_types.txt"))
        for mod in ("country_pv_ip_cost_mult", "country_pv_media_cost_mult", "country_pv_media_legit_add",
                    "country_pv_thr_cost_mult"):
            self.assertIn(f"{mod} = {{", types)

    def test_rally_keeps_its_rung(self):
        # every rung of Rally keeps its multiplier, for a save's reading by hand (the self-check pv_movement_sum, which
        # read it, could not read a movement's attraction and was retired, owner 2026-12-13)
        rally = flat(block("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_orgv_rally_apply"))
        self.assertEqual(rally.count("add_modifier = { name = te_pa_org_rally"),
                         rally.count("name = te_pa_org_rally_m value ="))
        self.assertIn("pv_movement_sum", text("docs/testing/private-actors-playtest.md"))


class PackageFiveTest(unittest.TestCase):
    """The overmighty line (spec § 8): a firm's petitions and its refusals past it, an organization's clout at any
    Entrenchment, its Demand's far end and its talks past it, and counter-polarization with its ledger line, its notice
    and its one refresh site."""

    ORGV_EFFECTS = "common/scripted_effects/te_pa_orgv_effects.txt"
    GEN_TRIGGERS = "common/scripted_triggers/te_pa_gen_triggers.txt"
    MISC_LOC = "localization/english/te_miscellaneous_l_english.yml"

    # Entitlement as the script reads it, at Entrenchment e, liabilities of weight liab and a size
    @staticmethod
    def entitlement(e, liab=0, size=1):
        n = numbers(PV_VALUES)
        return min(max(e - liab * n["te_pa_pv_ent_liab"], 0) * size / n["te_pa_pv_ent_full"], 1)

    def test_entitlement_is_a_share(self):
        """The owner, 2026-12-27: gradual, in place of one line at Entrenchment 4, with a liability counting half."""
        self.assertEqual(flat(block(PV_TRIGGERS, "te_pa_pv_overmighty")), "te_pa_pv_entitle_value >= te_pa_pv_line")
        self.assertEqual(flat(block(PV_TRIGGERS, "te_pa_pv_om_firm")), "te_pa_is_ma = no te_pa_pv_entitle_value > 0")
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_entitle_value")),
                         "value = te_pa_gen_pv_liab_w multiply = te_pa_pv_ent_liab multiply = -1 "
                         "add = te_pa_gen_pv_entr_value min = 0 multiply = te_pa_pv_size_factor_value "
                         "divide = te_pa_pv_ent_full max = 1")
        self.assertEqual([self.entitlement(e) for e in (0, 1, 2, 4, 6, 8, 11)], [0, .125, .25, .5, .75, 1, 1])
        self.assertEqual(self.entitlement(2, size=2), .5)
        self.assertEqual(self.entitlement(4, liab=2), self.entitlement(3))
        self.assertEqual(self.entitlement(1, liab=4), 0)
        # every liability of the kind counts, imposed or agreed
        weights = block(GEN_VALUES, "te_pa_gen_pv_liab_w")
        for g in cfg.PV_GRANTS:
            with self.subTest(grant=g.id):
                test = f"if = {{ limit = {{ has_variable = {g.var} }} add = {g.weight} }}"
                self.assertEqual(test in weights, g.side == "liability")

    def test_the_cards_show_it(self):
        self.assertIn("save_scope_value_as = { name = te_pa_r_pv_ent_now value = te_pa_pv_entitle_value }",
                      text("common/scripted_effects/te_pa_gen_effects.txt"))
        gui = pa_gui(ROOT)
        shown = "GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_pv_ent'), '(CFixedPoint)0' )"
        self.assertEqual(gui.count(shown), 4)       # a firm's, an organization's, a bloc's and a network's card
        for tt in ("te_pa_pv_card_om_tt", "te_pa_pv_card_om_org_tt", "te_rb_pv_card_om_tt", "te_crim_pv_card_om_tt"):
            self.assertEqual(gui.count(f'tooltip = "{tt}"'), 1)
        # the picker gives it with a privilege and with a liability
        picker = text("gui/te_pa_grants_generated.gui")
        for side, stem in (("privilege", "ent"), ("liability", "entl")):
            rows = sum(picker.count(f'text = "te_pa_pvgen_w{w}_{stem}_v"') for w in (1, 2))
            self.assertEqual(rows, sum(g.side == side for g in cfg.PV_GRANTS))
        loc = text(self.MISC_LOC)
        for key in ("te_pa_pv_card_om", "te_pa_pv_card_om_tt", "te_pa_pv_card_om_org_tt", "te_pa_pv_om_griev_tt",
                    "te_pa_pv_om_talks_tt", "te_pa_pv_counter", "te_pa_pv_counter_desc"):
            self.assertIn(f" {key}:0 ", loc)

    def test_the_line_lives_in_one_place(self):
        """te_pa_pv_line, the share the steps begin at, is stated once: the text reads it, and the player guide, which
        has to give a number, is held to it and to the figure Entitlement is full at."""
        nums = numbers(PV_VALUES)
        concepts = text("localization/english/te_concepts_l_english.yml")
        misc = text(self.MISC_LOC)
        reads = "[GetPlayer.MakeScope.ScriptValue('te_pa_pv_line')|%0]"
        for src, key in ((concepts, "concept_te_pa_pv_entitled_desc"), (misc, "te_pa_pv_card_om_org_tt"),
                         (misc, "te_rb_pv_card_om_tt"), (misc, "te_crim_pv_card_om_tt")):
            with self.subTest(key=key):
                body = re.search(rf"(?m)^ {key}:0 \"(.*)\"$", src).group(1)
                self.assertIn(reads, body)
        guide = " ".join(text(GUIDE).split())
        self.assertIn(f"reaches 100% at {nums['te_pa_pv_ent_full']:g}", guide)
        self.assertIn(f"From {nums['te_pa_pv_line']:.0%} Entitlement", guide)

    def test_the_text_figures_are_the_script_figures(self):
        """The Entrenchment and Entitled concepts print these as shares, so each follows the factor it restates."""
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_fallout_per_point")), "value = 1 divide = te_pa_pv_fallout_div")
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_om_law_extra")), "value = te_pa_pv_om_law_mult subtract = 1")
        nums = numbers(PV_VALUES)
        self.assertEqual(1 / nums["te_pa_pv_fallout_div"], 0.25)
        self.assertEqual(nums["te_pa_pv_om_law_mult"] - 1, 0.5)

    def test_an_entitled_firm(self):
        campaign = "common/scripted_triggers/te_pa_campaign_triggers.txt"
        ripe = flat(block(campaign, "te_pa_want_ripe"))
        self.assertIn("trigger_if = { limit = { te_pa_pv_entitle_value < 1 } save_temporary_scope_value_as = { "
                      "name = te_pa_want_brave value = te_pa_pv_om_brave_value } NOT = { te_pa_gen_want_against = "
                      "{ TEST = te_pa_mv_stops_want } } }", ripe)
        # the same test as te_pa_mv_backfires but for the support, which is that one's at no Entitlement
        self.assertEqual(flat(block(campaign, "te_pa_mv_stops_want")).replace("scope:te_pa_want_brave",
                                                                              "te_pa_pt_mv_support"),
                         flat(block(campaign, "te_pa_mv_backfires")))
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_om_brave_value")),
                         "value = te_pa_pv_om_brave multiply = te_pa_pv_entitle_value add = te_pa_pt_mv_support")
        self.assertEqual(numbers(PV_VALUES)["te_pa_pv_om_law_mult"], 1.5)
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_om_law_now")),
                         "value = te_pa_pv_om_law_extra multiply = te_pa_pv_entitle_value add = 1")
        self.assertIn("multiply = te_pa_pv_om_law_now", flat(block(PV_VALUES, "te_pa_pv_law_press_mult")))
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_om_griev_value")),
                         "value = te_pa_gen_pv_entr_value divide = 2 multiply = te_pa_pv_entitle_value")
        self.assertEqual(flat(block(PV_EFFECTS, "te_pa_pv_om_refused")),
                         "if = { limit = { te_pa_pv_om_firm = yes } custom_tooltip = { text = te_pa_pv_om_griev_tt "
                         "te_pa_pv_griev_add = { BY = te_pa_pv_om_griev_value } } }")
        # a refused petition and a revocation, each once
        self.assertEqual(flat(block("common/scripted_effects/te_pa_moves_effects.txt", "te_pa_move_refuse"))
                         .count("te_pa_pv_om_refused = yes"), 1)
        self.assertEqual(flat(block(PV_EFFECTS, "te_pa_pv_revoke_cost")).count("te_pa_pv_om_refused = yes"), 1)

    def test_an_organizations_clout(self):
        nums = numbers(PV_VALUES)
        self.assertEqual((nums["te_pa_pv_clout_ceiling"], nums["te_pa_pv_clout_conn"]), (3, 2))
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_clout_ceiling_value")),
                         "value = te_pa_gen_pv_entr_value multiply = te_pa_pv_clout_ceiling")
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_clout_conn_value")),
                         "value = te_pa_gen_pv_entr_value multiply = te_pa_pv_clout_conn")
        self.assertIn("add = te_pa_pv_clout_ceiling_value", flat(block(PV_VALUES, "te_pa_ct_org_pv_value")))
        self.assertIn("if = { limit = { te_pa_is_ma = yes } add = te_pa_pv_clout_conn_value }",
                      flat(block(PV_VALUES, "te_pa_pv_conn_year_value")))

    def test_the_demands_far_end(self):
        turn = flat(block(self.ORGV_EFFECTS, "te_pa_orgv_turn"))
        # slice D: a far end its type's running journal entry settles leaves the Demand at the rung it had
        far = ("if = { limit = { has_variable = te_pa_org_demand te_pa_pv_overmighty = yes te_pa_gen_od_far > 0 } "
               "set_local_variable = { name = te_pa_orgv_od_near value = var:te_pa_org_demand } "
               "set_variable = { name = te_pa_org_demand value = te_pa_gen_od_far } "
               "if = { limit = { OR = { te_pa_gen_od_entry_barred = { VAR = te_pa_org_demand } "
               "te_pa_gen_od_said_no = { VAR = te_pa_org_demand } } } "
               "set_variable = { name = te_pa_org_demand value = local_var:te_pa_orgv_od_near } } }")
        self.assertIn(far, turn)
        self.assertLess(turn.index(far), turn.index("NOT = { has_global_variable = te_pa_sc_od_ideology }"))
        gen = no_comments(text(GEN_VALUES))
        odf = dict(re.findall(r"(?m)^(te_pa_gen_odf_\w+) = \{(.*?)^\}", gen, re.S))
        self.assertTrue(odf)
        # te_pa_gen_od_far reads only values that exist
        for name in set(re.findall(r"\bte_pa_gen_odf_\w+", block(GEN_VALUES, "te_pa_gen_od_far"))):
            self.assertIn(name, odf)
        rung = {law: (group, r) for group, ladder in cfg.ORG_DEMAND_LADDERS.items()
                for r, keys in enumerate(ladder) for law in keys}
        for name, body in odf.items():
            with self.subTest(value=name):
                way = name.rsplit("_", 1)[1]
                self.assertIn(way, ("widen", "narrow"))
                laws = re.findall(r"owner = \{ NOT = \{ has_law = law_type:(\w+) \}", body)
                self.assertTrue(laws)
                self.assertEqual(len({rung[law][0] for law in laws}), 1)
                rungs = [rung[law][1] for law in laws]
                # farthest first in the type's way
                self.assertEqual(rungs, sorted(rungs, reverse=(way == "widen")))
                # never a law ruled out by one as far or farther in force
                for law, branch in zip(laws, re.split(r"\belse_if\b", body)):
                    ruled = re.search(r"NOT = \{ OR = \{ (.*?) \} \}", branch).group(1)
                    self.assertIn(f"law_type:{law}", ruled)

    def test_the_talks(self):
        answer = flat(block("common/script_values/te_pa_org_pt_values.txt", "te_pa_org_talks_answer_value"))
        self.assertTrue(answer.endswith("if = { limit = { OR = { var:te_pa_org_talks_d1 ?= 1 "
                                        "var:te_pa_org_talks_d2 ?= 1 } } min = 0 multiply = { value = 1 "
                                        "subtract = te_pa_pv_entitle_value } }"))
        events = flat(text("events/te_pa_org_events.txt"))
        self.assertEqual(events.count("te_pa_org_talks_counter = { A = 1 } if = { limit = { te_pa_pv_entitle_value > 0 } "
                                      "custom_tooltip = te_pa_pv_om_talks_tt }"), 2)

    def test_counter_polarization(self):
        mods = flat(block(MODIFIERS, "te_pa_pv_counter"))
        self.assertIn("political_movement_radicalism_add = 0.05", mods)
        nums = numbers(PV_VALUES)
        self.assertEqual(nums["te_pa_pv_counter_most"], 3)
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_counter_part_value")),
                         "value = te_pa_pv_entitle_value multiply = te_pa_pv_counter_most")
        self.assertEqual(flat(block(PV_VALUES, "te_pa_pv_counter_note_at")),
                         "value = te_pa_pv_line multiply = te_pa_pv_counter_most")
        # the ladder: removed first, then literal quarter steps from the most down to 0.25, each at its own reading
        ladder = flat(block(PV_EFFECTS, "te_pa_pv_counter_ladder"))
        self.assertTrue(ladder.startswith("remove_modifier_if_exists_effect = { MODIFIER = te_pa_pv_counter }"))
        rungs = re.findall(r"var:te_pa_pv_counter_w >= ([\d.]+) \} add_modifier = \{ name = te_pa_pv_counter "
                           r"multiplier = ([\d.]+) \}", ladder)
        self.assertEqual([float(a) for a, _b in rungs], [3 - 0.25 * i for i in range(12)])
        self.assertTrue(all(a == b for a, b in rungs))
        self.assertEqual(float(rungs[0][0]), nums["te_pa_pv_counter_most"])
        # its one refresh site: the quarter, after the movement actors' turns
        quarter = flat(block(CORE_EFFECTS, "te_pa_quarter"))
        self.assertEqual(quarter.count("te_pa_pv_counter_quarter = yes"), 1)
        self.assertLess(quarter.index("te_pa_ma_quarter_one = yes"), quarter.index("te_pa_pv_counter_quarter = yes"))
        for rel in ("common/scripted_effects", "events"):
            for path in (ROOT / rel).glob("*.txt"):
                if path.name != "te_pa_pv_effects.txt":
                    self.assertNotIn("te_pa_pv_counter_ladder", path.read_text(encoding="utf-8-sig"), path.name)
        cq = flat(block(PV_EFFECTS, "te_pa_pv_counter_quarter"))
        for needed in ("remove_variable = te_pa_pv_counter_w", "te_pa_pv_entitle_value > 0",
                       "var:te_pa_pv_counter_w >= te_pa_pv_counter_note_at",
                       "save_scope_value_as = { name = te_pa_pv_cr_part value = te_pa_pv_counter_part_value }",
                       "te_pa_gen_od_mv_against = { MV = te_pa_pv_cr_org }",
                       "change_variable = { name = te_pa_pv_counter_w add = scope:te_pa_pv_cr_part }",
                       "te_pa_pv_counter_note = yes", "te_pa_pv_counter_ladder = yes"):
            self.assertIn(needed, cq)
        self.assertLess(cq.index("te_pa_pv_counter_note = yes"), cq.index("te_pa_pv_counter_ladder = yes"))
        # a movement stands against the Demand when its stance on enacting the law is below neutral
        against = flat(block(self.GEN_TRIGGERS, "te_pa_gen_od_mv_against"))
        self.assertIn("AND = { scope:$MV$ = { var:te_pa_org_demand ?= 1 } law_enactment_stance = { law = "
                      "law_type:law_worker_protections value < neutral } }", against)
        self.assertEqual(against.count("AND = {"), len(cfg.ORG_DEMAND_LAWS))
        # the teardown takes it off
        teardown = flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown"))
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_pv_counter }", teardown)

    def test_the_ledger_line_and_the_notice(self):
        note = flat(block(PV_EFFECTS, "te_pa_pv_counter_note"))
        self.assertIn("te_pa_ledger_firm = { VERB = 540 } scope:te_pa_l_new ?= { set_variable = { name = te_pa_l_rival "
                      "value = scope:te_pa_pv_cr_org } }", note)
        self.assertIn("scope:te_pa_pv_cr_org = { te_pa_ledger_firm = { VERB = 541 } } scope:te_pa_l_new ?= { "
                      "set_variable = { name = te_pa_l_rival value = scope:te_pa_pv_cr_mv } }", note)
        self.assertIn("NOT = { has_variable = te_pa_pv_counter_told }", note)
        self.assertIn("owner = { post_notification = te_pa_pv_counter_note }", note)
        self.assertIn("te_pa_pv_counter_note = {", text("common/messages/te_pa_messages.txt"))
        loc = text(self.MISC_LOC)
        custom = flat(text(CUSTOM_LOC))
        for verb in (540, 541):
            self.assertIn(f"var:te_pa_l_verb ?= {verb} }} localization_key = te_pa_ledger_verb_{verb}", custom)
            line = re.search(rf"(?m)^ te_pa_ledger_verb_{verb}:0 \"(.*)\"$", loc).group(1)
            self.assertIn("Var('te_pa_l_rival').GetPoliticalMovement", line)
        notes = text("localization/english/te_notifications_l_english.yml")
        for part in ("name", "desc", "tooltip"):
            self.assertIn(f" notification_te_pa_pv_counter_note_{part}:0 ", notes)
        self.assertIn("te_pa_note_by", notes)

    def test_the_playtest_and_the_docs(self):
        self.assertIn("**The overmighty line**", text("docs/systems/mod_systems/private_actors.md"))


class OrganizationPrivilegesTest(unittest.TestCase):
    """The five organization privileges of 2026-12-09 (PR 4 of the owner's eight-a-side plan): an organization holds
    eight, four of weight 2, so two of them reach the line; their hooks, the group marks and where each lapses."""

    ORG_VALUES = "common/script_values/te_pa_org_values.txt"
    OSA_VALUES = "common/script_values/te_pa_osa_values.txt"
    OSA_EFFECTS = "common/scripted_effects/te_pa_osa_effects.txt"
    OSA_TRIGGERS = "common/scripted_triggers/te_pa_osa_triggers.txt"
    ORG_TRIGGERS = "common/scripted_triggers/te_pa_org_triggers.txt"
    NEW = ("excl", "fund", "dep", "adm", "rsv")

    def test_eight_privileges_and_two_of_them_reach_the_line(self):
        org = [g for g in cfg.PV_GRANTS if g.kind == "org" and g.side == "privilege"]
        self.assertEqual(len(org), 8)
        heavy = sorted(g.weight for g in org if g.id in self.NEW)
        line = numbers(PV_VALUES)["te_pa_pv_line"]
        self.assertGreaterEqual(heavy[-1] + heavy[-2], line)
        self.assertTrue(all(g.pays_favor and g.resented_by == "demand_hostile" for g in org if g.id in self.NEW))

    def test_the_clout_figure_is_the_modifiers(self):
        mod = re.search(r"te_pa_pv_rsv_clout = \{[^}]*interest_group_pol_str_mult = (-?[\d.]+)", text(MODIFIERS))
        self.assertIsNotNone(mod)
        self.assertEqual(float(mod.group(1)), numbers(PV_VALUES)["te_pa_pv_rsv_clout_share"])

    def test_guaranteed_representation_counts_as_in_government(self):
        voice = flat(block(self.ORG_TRIGGERS, "te_pa_org_has_voice"))
        self.assertIn("var:te_pa_ig_gov ?= 1", voice)
        self.assertIn("has_variable = te_pa_pv_rsv", voice)
        self.assertIn("te_pa_org_has_voice = no", flat(block(self.ORG_VALUES, "te_pa_ml_lockout_value")))
        self.assertIn("te_pa_org_has_voice = yes", flat(block(self.ORG_VALUES, "te_pa_ml_share_value")))
        self.assertIn("te_pa_org_has_voice = yes", flat(block(self.OSA_VALUES, "te_pa_org_stand_neutral")))
        self.assertIn("te_pa_org_has_voice = yes", flat(block(self.ORG_TRIGGERS, "te_pa_org_not_shut")))

    def test_the_group_marks_and_the_clout_from_the_refresh(self):
        now = flat(block(PV_EFFECTS, "te_pa_pv_refresh_now"))
        # the marks, then the clout's refresh (te_pa_pv_rsv_refresh's body)
        self.assertIn("te_pa_pv_ig_marks = yes every_interest_group = { set_variable = { name = te_pa_pv_rsv_ig value = 0 } }",
                      now)
        rsv = flat(block(PV_EFFECTS, "te_pa_pv_refresh_now"))
        self.assertIn("add_modifier = { name = te_pa_pv_rsv_clout }", rsv)
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_pv_rsv_clout }", rsv)
        # a recognition made or ended moves the marks at once, not only at the month
        for name in ("te_pa_osa_recog_core", "te_pa_osa_revoke", "te_pa_osa_recog_lapse"):
            self.assertIn("owner ?= { te_pa_pv_ig_marks = yes }", flat(block(self.OSA_EFFECTS, name)), name)

    def test_exclusive_representation_shuts_its_rivals_out(self):
        rival = flat(block(PV_TRIGGERS, "te_pa_pv_excl_rival"))
        self.assertIn("has_variable = te_pa_pv_excl_ig", rival)
        for name in ("te_pa_osa_terms_recognizes", "te_pa_osa_can_recognize"):
            self.assertIn("te_pa_pv_excl_rival = no", flat(block(self.OSA_TRIGGERS, name)), name)
        self.assertIn("te_pa_pv_excl_rival_tt", flat(block(self.OSA_TRIGGERS, "te_pa_osa_recognize_row")))
        self.assertIn("te_pa_pv_excl_dues_mult", flat(block("common/script_values/te_pa_ma_values.txt",
                                                            "te_pa_ma_dues_year")))

    def test_deputization_opens_the_wing_and_stops_a_case(self):
        self.assertIn("has_variable = te_pa_pv_dep", flat(block(self.ORG_TRIGGERS, "te_pa_org_open_arm")))
        self.assertIn("NOT = { has_variable = te_pa_pv_dep }", flat(block(self.OSA_TRIGGERS,
                                                                           "te_pa_osa_can_prosecute")))
        for name in ("te_pa_ct_cell_pv_value", "te_pa_ct_arm_pv_value"):
            self.assertIn("te_pa_pv_dep_other = yes", flat(block(PV_VALUES, name)), name)

    def test_each_lapses_where_it_no_longer_fits(self):
        ends = flat(block(PV_EFFECTS, "te_pa_pv_org_fit_ends"))
        for gid, verb in (("excl", 585), ("dep", 591), ("adm", 594), ("rsv", 597)):
            self.assertIn(f"te_pa_pv_{gid}_fits = no", ends)
            self.assertIn(f"te_pa_pv_grant_end = {{ VAR = te_pa_pv_{gid} VERB = {verb} }}", ends)
        # Public Funding settles what it owes before it ends
        self.assertIn("te_pa_pv_fund_end = { VERB = 588 }", ends)
        self.assertIn("te_pa_pv_fund_settle = yes", flat(block(PV_EFFECTS, "te_pa_pv_fund_end")))
        for name in ("te_pa_osa_revoke", "te_pa_osa_recog_lapse", "te_pa_osa_ban"):
            self.assertIn("te_pa_pv_org_fit_ends = yes", flat(block(self.OSA_EFFECTS, name)), name)
        # te_pa_osa_stage_after's body, written into the stage's setter
        self.assertIn("te_pa_pv_org_fit_ends = yes",
                      flat(block("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_stage_set")))
        self.assertIn("te_pa_pv_org_fit_ends = yes", flat(block(PV_EFFECTS, "te_pa_pv_month")))



class OrganizationLiabilitiesTest(unittest.TestCase):
    """The five organization liabilities of 2026-12-09 (PR 5 of the owner's eight-a-side plan): an organization holds
    eight, each restraining what no other grant did, each never beside the privilege it contradicts, and four of them
    ended by a ban."""

    ORG_TRIGGERS = "common/scripted_triggers/te_pa_org_triggers.txt"
    OSA_EFFECTS = "common/scripted_effects/te_pa_osa_effects.txt"
    OSA_VALUES = "common/script_values/te_pa_osa_values.txt"
    ORG_VALUES = "common/script_values/te_pa_org_values.txt"
    NEW = ("pob", "asm", "frz", "inj", "neu")
    BAN_ENDS = {"pob": 600, "asm": 603, "inj": 611, "neu": 617}

    def test_eight_liabilities_of_weight_one(self):
        org = [g for g in cfg.PV_GRANTS if g.kind == "org" and g.side == "liability"]
        self.assertEqual(len(org), 8)
        for g in org:
            if g.id in self.NEW:
                with self.subTest(grant=g.id):
                    self.assertEqual(g.weight, 1)
                    self.assertFalse(g.pays_favor)
                    self.assertEqual("negotiated" in g.modes, g.id in ("inj", "neu"))
                    self.assertIn("coerced", g.modes)

    def test_no_ai_government_imposes_one(self):
        for gid in self.NEW:
            for mode in ("neg", "imp", "lift") if gid in ("inj", "neu") else ("imp", "lift"):
                with self.subTest(sgui=f"{gid}_{mode}"):
                    body = flat(block(SGUIS, f"te_pa_pv_{gid}_{mode}_sgui"))
                    self.assertIn("ai_is_valid = { always = no }", body)
                    self.assertIn(f"is_valid = {{ te_pa_pv_can_{gid}_{mode}_row = yes }}", body)
            self.assertIn("KIND = org", flat(block(SGUIS, f"te_pa_pv_{gid}_imp_sgui")))

    def test_the_office_ban_shuts_it_out_and_starves_its_connections(self):
        self.assertIn("NOT = { has_variable = te_pa_pv_pob }", flat(block(self.ORG_TRIGGERS, "te_pa_org_has_voice")))
        inflow = flat(block("common/script_values/te_pa_core_values.txt", "te_pa_conn_inflow_year"))
        self.assertIn("if = { limit = { has_variable = te_pa_pv_pob } multiply = te_pa_pv_pob_conn_mult }", inflow)
        # the owner: "make Connections much lower, not just a little"
        self.assertLessEqual(numbers(PV_VALUES)["te_pa_pv_pob_conn_mult"], 0.25)

    def test_the_street_and_the_wing(self):
        for rel, name in (("common/scripted_triggers/te_pa_orgv_triggers.txt", "te_pa_orgv_can_rally"),
                          ("common/scripted_triggers/te_pa_orgv_b_triggers.txt", "te_pa_orgv_may_march"),
                          ("common/scripted_triggers/te_pa_orgv_b_triggers.txt", "te_pa_orgv_can_street_fight")):
            self.assertIn("NOT = { has_variable = te_pa_pv_asm }", flat(block(rel, name)), name)
        arm = flat(block(self.ORG_TRIGGERS, "te_pa_org_open_arm"))
        self.assertIn("trigger_if = { limit = { has_variable = te_pa_pv_asm } te_pa_v_stage >= 4 }", arm)
        hidden = flat(block(self.ORG_TRIGGERS, "te_pa_org_hides_arm"))
        self.assertIn("OR = { te_pa_gen_org_arm_open = no has_variable = te_pa_pv_asm }", hidden)
        self.assertIn("subtract = te_pa_pv_asm_ceiling", flat(block(PV_VALUES, "te_pa_ct_org_pv_value")))

    def test_the_freeze_withholds_dues_and_raises_the_holdings_price(self):
        self.assertIn("multiply = te_pa_pv_frz_dues_mult", flat(block("common/script_values/te_pa_ma_values.txt",
                                                                      "te_pa_ma_dues_year")))
        for h in ("org", "cell", "arm"):
            self.assertIn("if = { limit = { has_variable = te_pa_pv_frz } multiply = te_pa_pv_frz_price_mult }",
                          flat(block(self.ORG_VALUES, f"te_pa_{h}_price_value")), h)
        n = numbers(PV_VALUES)
        self.assertLess(n["te_pa_pv_frz_dues_mult"], 1)
        self.assertGreater(n["te_pa_pv_frz_price_mult"], 1)

    def test_the_injunction_stops_direct_action(self):
        for rel, name in (("common/scripted_triggers/te_pa_orgv_triggers.txt", "te_pa_orgv_can_strike"),
                          ("common/scripted_triggers/te_pa_orgv_triggers.txt", "te_pa_orgv_can_boycott"),
                          ("common/scripted_triggers/te_pa_orgv_c_triggers.txt", "te_pa_orgv_can_disobey"),
                          ("common/scripted_triggers/te_pa_orgv_c_triggers.txt", "te_pa_orgv_can_parallel"),
                          ("common/scripted_triggers/te_pa_orgv_c_triggers.txt", "te_pa_orgv_can_boycott_cn")):
            self.assertIn("NOT = { has_variable = te_pa_pv_inj }", flat(block(rel, name)), name)

    def test_the_covenant_stops_petitions_and_money(self):
        pt = "common/scripted_triggers/te_pa_org_pt_triggers.txt"
        for rel, name in ((pt, "te_pa_orgv_can_demand"), (pt, "te_pa_orgv_can_recog"),
                          ("common/scripted_triggers/te_pa_orgv_triggers.txt", "te_pa_orgv_can_campaign"),
                          (pt, "te_pa_ofv_can_back"), (pt, "te_pa_ofv_can_gov")):
            self.assertIn("NOT = { has_variable = te_pa_pv_neu }", flat(block(rel, name)), name)
        for name in ("te_pa_ofv_back_row", "te_pa_ofv_gov_row"):
            self.assertIn("te_pa_pv_row_lacks = { VAR = te_pa_pv_neu TT = te_pa_pv_lacks_neu_tt }",
                          flat(block(pt, name)), name)
        # imposed, its Standing rests lower; an agreement spares it
        stand = flat(block(self.OSA_VALUES, "te_pa_org_stand_neutral"))
        self.assertIn("limit = { has_variable = te_pa_pv_neu NOT = { has_variable = te_pa_pv_neu_neg } } "
                      "subtract = te_pa_pv_neu_stand", stand)

    def test_never_beside_the_privilege_it_contradicts(self):
        pairs = (("pob", "pat", "te_pa_pv_can_pat_row"), ("pob", "rsv", "te_pa_pv_can_rsv_row"),
                 ("asm", "dep", "te_pa_pv_can_dep_row"), ("frz", "fund", "te_pa_pv_can_fund_row"),
                 ("neu", "rsv", "te_pa_pv_can_rsv_row"))
        for liab, priv, priv_row in pairs:
            with self.subTest(pair=(liab, priv)):
                self.assertIn(f"te_pa_pv_row_lacks = {{ VAR = te_pa_pv_{liab} TT = te_pa_pv_lacks_{liab}_tt }}",
                              flat(block(PV_TRIGGERS, priv_row)))
                for mode in ("neg", "imp") if liab in ("inj", "neu") else ("imp",):
                    self.assertIn(f"te_pa_pv_row_lacks = {{ VAR = te_pa_pv_{priv} TT = te_pa_pv_lacks_{priv}_tt }}",
                                  flat(block(PV_TRIGGERS, f"te_pa_pv_can_{liab}_{mode}_row")))

    def test_a_ban_ends_all_but_the_freeze(self):
        ends = flat(block(PV_EFFECTS, "te_pa_pv_org_fit_ends"))
        for gid, verb in self.BAN_ENDS.items():
            self.assertIn(f"te_pa_pv_liab_end = {{ ID = {gid} VAR = te_pa_pv_{gid} VERB = {verb} }}", ends)
        self.assertNotIn("te_pa_pv_frz", ends)
        month = flat(block(PV_EFFECTS, "te_pa_pv_month"))
        for gid in self.BAN_ENDS:
            self.assertIn(f"has_variable = te_pa_pv_{gid}", month)
        # only the freeze may be imposed on a banned organization
        for gid in self.NEW:
            row = flat(block(PV_TRIGGERS, f"te_pa_pv_can_{gid}_imp_row"))
            self.assertEqual("te_pa_osa_banned_now" in row, gid != "frz", gid)

    def test_an_agreement_comes_due_for_the_two_that_can_be_agreed(self):
        self.assertIn("has_variable = te_pa_pv_inj_ask has_variable = te_pa_pv_neu_ask",
                      flat(block(PV_TRIGGERS, "te_pa_pv_asks")))
        stage = flat(block(PV_EFFECTS, "te_pa_pv_ask_stage"))
        self.assertIn("has_variable = te_pa_pv_inj_ask } } set_variable = { name = te_pa_pv_ask_id value = 8 }", stage)
        self.assertIn("has_variable = te_pa_pv_neu_ask } } set_variable = { name = te_pa_pv_ask_id value = 9 }", stage)
        enforce = flat(block(PV_EFFECTS, "te_pa_pv_enforce"))
        self.assertIn("OR = { var:te_pa_pv_ask_id ?= 3 var:te_pa_pv_ask_id ?= 8 var:te_pa_pv_ask_id ?= 9 } } "
                      "te_pa_pv_coerce_cost_org = yes", enforce)
        self.assertIn("te_pa_ledger_firm = { VERB = 609 }", enforce)
        self.assertIn("te_pa_ledger_firm = { VERB = 615 }", enforce)
        lapse = flat(block(PV_EFFECTS, "te_pa_pv_lapse"))
        self.assertIn("te_pa_pv_liab_end = { ID = inj VAR = te_pa_pv_inj VERB = 610 }", lapse)
        self.assertIn("te_pa_pv_liab_end = { ID = neu VAR = te_pa_pv_neu VERB = 616 }", lapse)
        turn = flat(block(self.OSA_EFFECTS, "te_pa_org_turn"))
        for gid in ("inj", "neu"):
            self.assertIn(f"te_pa_pv_neg_charge = {{ ID = {gid} VAR = te_pa_pv_{gid} }}", turn)
            self.assertIn(f"te_pa_pv_{gid}_neg", cfg.ORG_RECORD_PV_FLAGS)
            self.assertIn(f"te_pa_pv_{gid}_ask", cfg.ORG_RECORD_PV_FLAGS)
        event = flat(text("events/te_pa_pv_events.txt"))
        self.assertIn("desc = te_pa.480.d_inj trigger = { var:te_pa_pv_ask_id ?= 8 }", event)
        self.assertIn("desc = te_pa.480.d_neu trigger = { var:te_pa_pv_ask_id ?= 9 }", event)

    def test_right_of_assembly_prices_the_restrictions(self):
        law = flat(block("common/laws/te_pa_pv_law_injections.txt", "INJECT:law_right_of_assembly"))
        self.assertIn("country_pv_asm_cost_mult = 0.5", law)
        self.assertIn("country_pv_asm_cost_mult = {",
                      text("common/modifier_type_definitions/te_pa_pv_modifier_types.txt"))
        self.assertTrue(next(g for g in cfg.PV_GRANTS if g.id == "asm").law_priced)

    def test_each_is_in_the_record_and_has_its_ledger_lines(self):
        for gid in self.NEW:
            self.assertIn(f"te_pa_pv_{gid}", cfg.ORG_RECORD_PV)
        custom = text(CUSTOM_LOC)
        for verb in range(598, 618):
            self.assertIn(f"localization_key = te_pa_ledger_verb_{verb}", custom)

class IssueTwentyFourFiftyFiveTest(unittest.TestCase):
    """Issue #2455, the owner's play-test note of 2026-12-08: a grant pays Favor, the authority upkeep is five times the
    first draft's, a contract reads its firm's levels as it is awarded, and the page shows the resting level."""

    # a contract weighs 1 since the owner's ruling of 2026-12-08 (2 until then), so it pays 10
    PAYS = {"champ": 20, "seat": 10, "proc": 10, "rsg": 10, "ext": 20, "tax": 10, "llc": 10, "pat": 10, "media": 10,
            "excl": 20, "fund": 10, "dep": 20, "adm": 20, "rsv": 20,
            "fis": 20, "blk": 10, "rco": 10, "veto": 20, "lpc": 10, "hrc": 20, "sez": 10, "min": 10,
            "trc": 20, "cor": 10, "inf": 10, "mch": 20, "vic": 10, "len": 10, "mus": 10, "dna": 10}
    MISC_LOC = "localization/english/te_miscellaneous_l_english.yml"

    def test_the_paying_privileges_pay_weight_times_ten(self):
        n = numbers(PV_VALUES)
        self.assertEqual(n["te_pa_pv_grant_favor"], 10)
        paying = {g.id: g.weight * n["te_pa_pv_grant_favor"] for g in cfg.PV_GRANTS if g.pays_favor}
        self.assertEqual(paying, self.PAYS)
        gen = flat(text(GEN_VALUES))
        for g in cfg.PV_GRANTS:
            with self.subTest(grant=g.id):
                line = f"te_pa_gen_pv_gfv_{g.id} = {{ value = te_pa_gen_pv_{g.id}_weight multiply = te_pa_pv_grant_favor }}"
                if g.pays_favor:
                    self.assertEqual(g.side, "privilege")
                    self.assertIn(line, gen)
                else:
                    self.assertNotIn(f"te_pa_gen_pv_gfv_{g.id}", gen)
        # the charter and Recognize keep their own rules, once in ten years, 15 each
        favor = numbers(FAVOR_VALUES)
        self.assertEqual((favor["te_pa_favor_charter"], favor["te_pa_favor_again_years"]), (15, 10))
        self.assertEqual(numbers("common/script_values/te_pa_osa_values.txt")["te_pa_osa_recog_fv"], 15)

    def test_a_grant_pays_once_in_ten_years_and_earns_the_grace(self):
        pay = flat(block(PV_EFFECTS, "te_pa_pv_grant_pay"))
        self.assertIn("trigger_if = { limit = { has_variable = $VAR$_fv_month } var:$VAR$_fv_month <= "
                      "te_pa_fv_again_cut }", pay)
        self.assertIn("set_variable = { name = $VAR$_fv_month value = te_history_month_index }", pay)
        self.assertIn("te_pa_favor_set = { BY = te_pa_gen_pv_gfv_$ID$ WHY = earned }", pay)
        self.assertNotIn("te_pa_fv_quiet", pay)   # earned Favor restarts the fade's grace, as any earn does

    def test_every_grant_made_calls_it_and_the_migration_does_not(self):
        grant_set = flat(block(PV_EFFECTS, "te_pa_pv_grant_set"))
        self.assertIn("te_pa_pv_grant_pay = { VAR = $VAR$ ID = $ID$ }", grant_set)
        # before the row's copy, so the page reads the new Favor at once
        self.assertLess(grant_set.index("te_pa_pv_grant_pay"), grant_set.index("te_pa_row_sync"))
        champ = flat(block(PV_EFFECTS, "te_pa_pv_champ_set"))
        self.assertIn("limit = { always = $PAY$ } te_pa_pv_grant_pay = { VAR = te_pa_pv_champ ID = champ }", champ)
        self.assertLess(champ.index("te_pa_pv_grant_pay"), champ.index("te_pa_row_sync"))
        effects = flat(text(PV_EFFECTS) + text(SGUIS))      # the button's grant is written into its button
        self.assertEqual(effects.count("te_pa_pv_champ_set = { VERB = 484 PAY = no }"), 1)
        self.assertEqual(effects.count("te_pa_pv_champ_set = { VERB = 480 PAY = yes }"), 2)   # the button's, the AI's
        for gid, var, verb in (("seat", "te_pa_pv_seat", 485), ("pat", "te_pa_pv_pat", 491),
                               ("media", "te_pa_pv_media", 526), ("proc", "te_pa_pv_proc", 487),
                               ("rsg", "te_pa_pv_rsg", 550), ("ext", "te_pa_pv_ext", 553), ("tax", "te_pa_pv_tax", 557),
                               ("llc", "te_pa_pv_llc", 560), ("excl", "te_pa_pv_excl", 583),
                               ("fund", "te_pa_pv_fund", 586), ("dep", "te_pa_pv_dep", 589),
                               ("adm", "te_pa_pv_adm", 592), ("rsv", "te_pa_pv_rsv", 595)):
            with self.subTest(grant=gid):
                self.assertIn(f"te_pa_pv_grant_set = {{ VAR = {var} VERB = {verb} ID = {gid} }}", effects)
        # no other call reaches grant_set, so a liability's imposition pays nothing
        self.assertEqual(len(re.findall(r"te_pa_pv_grant_set = \{ VAR", effects)), 15)

    def test_the_stamps_wait_with_their_actor(self):
        resume = flat(block(PV_EFFECTS, "te_pa_pv_resume"))
        clear = flat(block(PV_EFFECTS, "te_pa_pv_clear"))
        for var in ("te_pa_pv_champ_fv_month", "te_pa_pv_seat_fv_month", "te_pa_pv_proc_fv_month"):
            with self.subTest(var=var):
                self.assertIn(f"te_pa_month_shift = {{ VAR = {var} }}", resume)
                self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", clear)
        for var in ("te_pa_pv_pat_fv_month", "te_pa_pv_media_fv_month"):
            with self.subTest(var=var):   # an organization's wait in its record and shift as its other stamps do
                self.assertIn(var, cfg.ORG_RECORD_PV)
                self.assertIn(var, cfg.MA_MONTH_STAMPS)
                self.assertIn(f"has_variable = {var}", flat(text(GEN_EFFECTS)))

    def test_each_button_says_what_its_grant_pays(self):
        loc = text(self.MISC_LOC)
        for gid in self.PAYS:
            with self.subTest(grant=gid):
                # a Regional Bloc's buttons are te_rb_pv_<id>_* (Phase 2)
                # and a Criminal Network's te_crim_pv_<id>_* (Phase 3)
                pre = ("te_rb_pv" if gid in ("fis", "blk", "rco", "veto", "lpc", "hrc", "sez", "min")
                       else "te_crim_pv" if gid in ("trc", "cor", "inf", "mch", "vic", "len", "mus", "dna") else "te_pa_pv")
                line = re.search(rf"(?m)^ {pre}_{gid}_grant_does_tt:0 \"(.*)\"$", loc).group(1)
                self.assertIn(f"ScriptValue('te_pa_gen_pv_gfv_{gid}')", line)
                self.assertIn("ScriptValue('te_pa_favor_again_years')", line)
                if gid in ("pat", "media"):
                    # a movement's page reaches this line, and the Favor concept says firm (test_pa_actor_reach)
                    self.assertNotIn("concept_te_pa_favor", line)
        concepts = text("localization/english/te_concepts_l_english.yml")
        self.assertNotIn("Granting one costs nothing at once", concepts)
        self.assertIn("ScriptValue('te_pa_pv_grant_favor')", concepts)

    def test_the_hovers_and_concepts_name_the_drift(self):
        loc = text(self.MISC_LOC)
        concepts = text("localization/english/te_concepts_l_english.yml")
        for key in ("te_pa_row_fv_tt", "te_pa_ma_row_fv_tt"):
            line = re.search(rf"(?m)^ {key}:0 \"(.*)\"$", loc).group(1)
            self.assertIn("ScriptValue('te_pa_pv_fv_drift')", line)
        self.assertIn("ScriptValue('te_pa_pv_fv_drift')",
                      re.search(r"(?m)^ concept_te_pa_favor_desc:0 \"(.*)\"$", concepts).group(1))

    def test_every_authority_upkeep_is_five_times_the_first_draft(self):
        # Contract 5, Champion and Seat 15, Patronage, Media Access, Oversight (a firm's coerced, an organization's) and
        # Throttling 10; Compulsory IP Licensing's 15 is a script value
        want = {"champ": 75, "seat": 75, "proc": 25, "ovs": 50, "pat": 50, "media": 50, "ovo": 50, "thr": 50}
        got = {g.id: dict(g.upkeep).get("auth") for g in cfg.PV_GRANTS if g.id in want}
        self.assertEqual(got, want)
        self.assertEqual(numbers(PV_VALUES)["te_pa_pv_ip_auth"], 75)
        gen = numbers(GEN_VALUES)
        for gid, auth in want.items():
            self.assertEqual(gen[f"te_pa_gen_pv_{gid}_up_auth"], auth)

    def test_a_contract_reads_its_levels_as_it_is_awarded(self):
        self.assertEqual(flat(block(CORE_EFFECTS, "te_pa_read_levels")),
                         "set_variable = { name = te_pa_levels value = te_pa_owned_levels_ladder } "
                         "set_variable = { name = te_pa_share value = te_pa_share_value }")
        # the turn reads them first, as it did, and the contract before it is stamped and its row copied
        turn = flat(block(CORE_EFFECTS, "te_pa_turn"))
        self.assertLess(turn.index("te_pa_read_levels = yes"), turn.index("name = te_pa_cond value = te_pa_cond_value"))
        proc = flat(block(PV_EFFECTS, "te_pa_pv_proc_set"))
        self.assertTrue(proc.startswith("te_pa_read_levels = yes te_pa_pv_grant_set"))

    def test_the_pages_show_the_resting_level(self):
        gui = pa_gui(ROOT)
        firm = gui[gui.index("type te_pa_page_currencies = "):]
        firm = firm[:firm.index("\n\ttype ")]
        org = gui[gui.index("type te_pa_ma_page_currencies = "):]
        org = org[:org.index("\n\ttype ")]
        for page in (firm, org):
            self.assertIn("te_pa_aw_l_fv_rest", page)
            self.assertIn("tooltip = \"te_pa_aw_fv_rest_tt\"", page)
            self.assertIn("GetVariableValue('te_pa_r_fv_rest')", page)
        loc = text(self.MISC_LOC)
        self.assertRegex(loc, r"(?m)^ te_pa_aw_l_fv_rest:0 \"Rests At\"$")
        tip = re.search(r"(?m)^ te_pa_aw_fv_rest_tt:0 \"(.*)\"$", loc).group(1)
        for part in ("concept_te_pa_pv_entr", "te_pa_pv_fv_drift", "te_pa_favor_fade", "te_pa_r_fv_rest"):
            self.assertIn(part, tip)


# ---------------------------------------------------------------------------
# The grant picker (docs/superpowers/specs/2026-12-08-pa-grant-picker-design.md): the display table beside PV_GRANTS,
# the "with it" figures and their curve copies, the generated tiles and popup sections.
# ---------------------------------------------------------------------------
PICKER_GUI = "gui/te_pa_grants_generated.gui"
LOC_GENERATED = "localization/english/te_pa_generated_l_english.yml"
ORG_VALUES = "common/script_values/te_pa_org_values.txt"
# Each "with it" curve copy: (source file, source value, its input) -> the copies' names and inputs (§ 6).
CURVES = {
    "bd_entr": (PV_VALUES, "te_pa_bd_entr_value", "te_pa_gen_pv_entr_value", "te_pa_gen_pvp_e"),
    "rest": (PV_VALUES, "te_pa_fv_rest_value", "te_pa_gen_pv_entr_value", "te_pa_gen_pvp_e"),
    "bgriev": (PV_VALUES, "te_pa_pv_burden_griev_value", "te_pa_gen_pv_burden_value", "te_pa_gen_pvp_b"),
    "bmil": (ORG_VALUES, "te_pa_ml_burden_value", "te_pa_gen_pv_burden_value", "te_pa_gen_pvp_b"),
}


class PickerTableTest(unittest.TestCase):
    def test_every_grant_has_one_pick(self):
        self.assertEqual([p.id for p in cfg.PV_PICKER], [g.id for g in cfg.PV_GRANTS])

    def test_each_pick_acts_by_its_grants_modes(self):
        grants = {g.id: g for g in cfg.PV_GRANTS}
        for pick in cfg.PV_PICKER:
            g = grants[pick.id]
            roles = [a[0] for a in pick.actions]
            with self.subTest(grant=g.id):
                if g.side == "privilege":
                    self.assertEqual(roles, ["grant", "revoke"])
                elif "negotiated" in g.modes:
                    self.assertEqual(roles, ["neg", "imp", "lift"])
                else:
                    self.assertEqual(roles, ["imp", "lift"])

    def test_each_pick_names_existing_sguis_and_keys(self):
        sguis = set(re.findall(r"(?m)^(te_(?:pa|rb|crim)_\w+_sgui) = \{", text(SGUIS) + text("common/scripted_guis/te_pa_osa_sguis.txt")
                               + text("common/scripted_guis/te_rb_sguis.txt")
                               + text("common/scripted_guis/te_crim_sguis.txt")))
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        for pick in cfg.PV_PICKER:
            for role, sgui, label, tip in pick.actions:
                with self.subTest(grant=pick.id, role=role):
                    self.assertIn(sgui, sguis)
                    self.assertRegex(loc, rf"(?m)^ {label}:0 ")
                    self.assertRegex(loc, rf"(?m)^ {tip}:0 ")

    def test_effect_rows_unique(self):
        for pick in cfg.PV_PICKER:
            rows = [r for part in (pick.now_rows, pick.year_rows, pick.age_rows) for r, _ in part]
            self.assertEqual(len(rows), len(set(rows)), pick.id)


class CurveCopyTest(unittest.TestCase):
    """A grant's "with it" figures read copies of the hand-written curves at E + 1, E + 2, B + 1 and B + 2, written by
    the generator from each source's own body with its input renamed, so a retuned curve can't leave its copy behind."""

    def test_copies_follow_sources(self):
        for name, (src, value, given, shifted) in CURVES.items():
            body = flat(block(src, value))
            for n in (1, 2):
                with self.subTest(curve=name, plus=n):
                    copy = flat(block(GEN_VALUES, f"te_pa_gen_pvp_{name}_p{n}"))
                    self.assertEqual(copy, body.replace(given, f"{shifted}_p{n}"))

    def test_the_shifted_inputs(self):
        for n in (1, 2):
            self.assertEqual(flat(block(GEN_VALUES, f"te_pa_gen_pvp_e_p{n}")), f"value = te_pa_gen_pv_entr_value add = {n}")
            self.assertEqual(flat(block(GEN_VALUES, f"te_pa_gen_pvp_b_p{n}")), f"value = te_pa_gen_pv_burden_value add = {n}")

    def test_row_wrappers_read_the_rows_actor(self):
        gen = text(GEN_VALUES)
        names = ["e", "b", "bd_entr", "rest", "bgriev", "bmil"]
        names += [f"{c}_p{n}" for c in ("e", "b", "bd_entr", "rest", "bgriev", "bmil") for n in (1, 2)]
        for g in cfg.PV_GRANTS:
            names += [f"upk_{g.id}_{axis}" for axis in [a for a, _ in g.upkeep] + (["legit"] if g.law_legit else [])]
            if g.side == "privilege":
                names += [f"{k}_{g.id}" for k in ("rvg", "rvf", "rva", "rvg15", "rvf15", "rva15", "part")]
            if g.pays_favor:
                names.append(f"gfv_{g.id}")
        for name in dict.fromkeys(names):
            with self.subTest(value=name):
                self.assertRegex(gen, rf"(?m)^te_pa_gen_pvr_{name} = \{{ value = 0 var:te_pa_r_firm \?= \{{ add = \w+ \}} \}}$")

    def test_the_favor_a_grant_pays_now_reads_its_stamp(self):
        for g in cfg.PV_GRANTS:
            if not g.pays_favor:
                continue
            body = flat(block(GEN_VALUES, f"te_pa_gen_pvp_gfv_{g.id}"))
            self.assertIn(f"has_variable = {g.var}_fv_month", body)
            self.assertIn(f"var:{g.var}_fv_month <= te_pa_fv_again_cut", body)
            self.assertIn(f"value = te_pa_gen_pv_gfv_{g.id}", body)


def picker_tile(grant: str) -> str:
    """A grant's tile in the generated grid."""
    gui = text(PICKER_GUI)
    at = gui.index(f"Set( 'te_pa_pv_pick', '{grant}' )")
    end = gui.index("\n\t\t\t}", at)
    return gui[gui.rindex("te_pa_pv_tile = {", 0, at):end]


class PickerGuiTest(unittest.TestCase):
    """The grant picker's GUI (the picker spec §§ 4, 5): a tile a grant in its kind's grid, a section a grant in its
    kind's popup, each button acting and closing the pick, the window's close hidden under it, the key cleared by
    whatever opens the window."""

    def test_each_kind_has_a_tile_a_grant(self):
        gui = text(PICKER_GUI)
        for kind in ("firm", "org"):
            grid = gui[gui.index(f"type te_pa_pv_grid_{kind} = "):]
            grid = grid[:grid.index("\n\t}\n")]
            want = [g.id for g in cfg.PV_GRANTS if g.kind == kind]
            got = re.findall(r"Set\( 'te_pa_pv_pick', '(\w+)' \)", grid)
            self.assertEqual(sorted(got), sorted(want), kind)
            # privileges first, then liabilities
            self.assertEqual(got, [g.id for g in cfg.PV_GRANTS if g.kind == kind and g.side == "privilege"]
                             + [g.id for g in cfg.PV_GRANTS if g.kind == kind and g.side == "liability"])

    def test_each_section_shows_on_its_pick(self):
        gui = text(PICKER_GUI)
        for g in cfg.PV_GRANTS:
            with self.subTest(grant=g.id):
                popup = gui[gui.index(f"type te_pa_pv_popup_{g.kind} = "):]
                self.assertEqual(popup.count(f"HasValue( 'te_pa_pv_pick', '{g.id}' )"), 1)

    def test_a_held_upkeep_row_hides_at_nothing(self):
        # seen in game 2026-12-08: Special Oversight held by agreement drew "Upkeep 0 authority" beside its
        # bureaucracy, the authority being charged only while imposed. A held upkeep row shows only while its own
        # held figure is above 0 (the held figures are never negative: each upkeep value has min = 0), or a give-back's
        # below 0 (Regulatory Self-Governance's bureaucracy, held at max = 0).
        gui = text(PICKER_GUI)
        back = {(g.id, axis) for g in cfg.PV_GRANTS for axis, base in g.upkeep if not isinstance(base, str) and base < 0}
        self.assertEqual(back, {("rsg", "bur"), ("adm", "bur"), ("ufm", "bur")})
        held = list(re.finditer(r'text = "te_pa_pvgen_(\w+?)_upk_(\w+)_held_v"', gui))
        self.assertTrue(held)
        for m in held:
            grant, axis = m.groups()
            with self.subTest(grant=grant, axis=axis):
                row = gui[gui.rindex("te_pa_pv_", 0, m.start()):m.start()]
                side = "LessThan" if (grant, axis) in back else "GreaterThan"
                self.assertIn(f"{side}_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_pv_{grant}_up_{axis}'),"
                              " '(CFixedPoint)0' )", row)

    def test_each_button_acts_and_closes_the_pick(self):
        gui = text(PICKER_GUI)
        for p in cfg.PV_PICKER:
            for role, sgui, label, tip in p.actions:
                with self.subTest(grant=p.id, role=role):
                    at = gui.index(f"datacontext = \"[GetScriptedGui('{sgui}')]\"")
                    button = gui[at:gui.index("\n\t", gui.index('blockoverride "action_text"', at))]
                    self.assertIn("ScriptedGui.Execute(", button)
                    self.assertIn("GetVariableSystem.Clear('te_pa_pv_pick')", button)
                    self.assertIn(f'tooltip = "{tip}"', button)
                    self.assertIn(f'text = "{label}"', button)

    def test_a_tile_reads_its_era_name(self):
        # the owner, 2026-12-09: the tile names the grant in our era, as its buttons do, not by its concept
        loc = text(LOC_GENERATED)
        for g in cfg.PV_GRANTS:
            with self.subTest(grant=g.id):
                self.assertIn(f'blockoverride "tile_name" {{ text = "te_pa_pvgen_{g.id}_name" }}', picker_tile(g.id))
                self.assertIn(f"te_pa_pvgen_{g.id}_name:0 \"[GetPlayer.GetCustom('te_pa_gen_pv_name_{g.id}')]\"", loc)
        tile = text("gui/te_pa_grants.gui")
        tile = tile[tile.index("type te_pa_pv_tile = "):]
        name = tile[:tile.index('block "tile_name"')]
        name = name[name.rindex("textbox = {"):]
        self.assertIn("fontsize_min = 12", name)

    def test_a_give_back_reads_as_given(self):
        # the owner, 2026-12-09: "phrase it as giving bureaucracy rather than negative maintenance"
        gui, loc = text(PICKER_GUI), text(LOC_GENERATED)
        refunds = [(g, a) for g in cfg.PV_GRANTS for a, base in g.upkeep if isinstance(base, (int, float)) and base < 0]
        self.assertIn(("rsg", "bur"), [(g.id, a) for g, a in refunds])
        for g, axis in refunds:
            key = f"te_pa_pvgen_{g.id}_upk_{axis}"
            with self.subTest(grant=g.id):
                self.assertNotIn(f'"te_pa_pvg_l_upk_{axis}"', gui[gui.index(f"{key}_tt") - 400:gui.index(f"{key}_tt")])
                for suffix in ("v", "held_v"):
                    line = re.search(rf"^ {key}_{suffix}:0 \"(.*)\"$", loc, re.M).group(1)
                    self.assertTrue(line.startswith("#v [Abs_CFixedPoint( "), line)
                self.assertIn(f"{key}_tt:0 \"#b $te_pa_pvg_l_gives_{axis}$#!", loc)

    def test_the_tiles_are_ours_to_click(self):
        for g in cfg.PV_GRANTS:
            with self.subTest(grant=g.id):
                self.assertIn('enabled = "[And( Country.IsLocalPlayer, Not( GetMetaPlayer.IsObserver ) )]"',
                              picker_tile(g.id))

    def test_the_window_yields_to_the_pick(self):
        gui = pa_gui(ROOT)
        window = gui[gui.index("type te_pa_actor_popup = "):]
        close = window[window.index('blockoverride "popup_close"'):]
        close = close[:close.index("}")]
        self.assertIn("Not( GetVariableSystem.Exists('te_pa_pv_pick') )", close)
        popups = text("gui/te_popups.gui")
        self.assertLess(popups.index("te_pa_actor_popup = {}"), popups.index("te_pa_pv_popup = {}"))
        popup = gui[gui.index("type te_pa_pv_popup = "):]
        popup = popup[:popup.index("\n\ttype ")]
        self.assertIn("GetVariableSystem.Clear('te_pa_pv_pick')", popup[popup.index('blockoverride "popup_close"'):])
        self.assertIn("GetVariableSystem.HasValue('te_popup', 'pa_actor')", popup)

    def test_whatever_opens_the_window_clears_the_pick(self):
        for path in (*PA_GUI_FILES, "gui/00_te_alert_clicks.gui"):
            lines = text(path).splitlines()
            for n, line in enumerate(lines):
                if "GetVariableSystem.Set( 'te_pa_actor_focus'" in line:
                    with self.subTest(path=path, line=n + 1):
                        self.assertIn("GetVariableSystem.Clear( 'te_pa_pv_pick' )", lines[n + 1])

    def test_the_figures_are_generated(self):
        loc = text(LOC_GENERATED)
        for g in cfg.PV_GRANTS:
            with self.subTest(grant=g.id):
                for key in ("name", "side", "status", "word", "tile_tt"):
                    self.assertRegex(loc, rf"(?m)^ te_pa_pvgen_{g.id}_{key}:0 ")


    @staticmethod
    def _loc(loc: str, key: str) -> str:
        return re.search(rf'(?m)^ {key}:0 "(.*)"$', loc).group(1)

    def test_a_tile_hover_keeps_the_covert_test(self):
        # the tile draws a covert grant as held on its own government's page only (§ 6.2); its hover must choose
        # the held line by the same test, or another country's page shows the covert grant's line on hover
        loc = text(LOC_GENERATED)
        for g in cfg.PV_GRANTS:
            if g.covert_law:
                with self.subTest(grant=g.id):
                    tip = self._loc(loc, f"te_pa_pvgen_{g.id}_tile_tt")
                    self.assertIn(f"te_pa_r_pv_{g.id}_cov", tip)
                    self.assertIn("GetVariableSystem.Exists('te_pa_actor_foreign')", tip)

    def test_resentment_shows_where_the_script_charges_it(self):
        # the review of 2026-12-08: a grant some group resents says so in the popup, in the part where the script
        # charges it (te_pa_gen_pv_resent_refresh): a privilege on granting, a liability charged only while imposed
        # (resent_coerced) in the Imposed column and, held, only while it is not negotiated
        gui = text(PICKER_GUI)
        loc = text(LOC_GENERATED)
        for g in cfg.PV_GRANTS:
            if not g.resented_by:
                continue
            with self.subTest(grant=g.id):
                popup = gui[gui.index(f"HasValue( 'te_pa_pv_pick', '{g.id}' )"):]
                popup = popup[:popup.index("HasValue( 'te_pa_pv_pick'", 10) if "HasValue( 'te_pa_pv_pick'" in popup[10:]
                              else len(popup)]
                if not g.resented_by.startswith("ig_"):
                    # resenters found live: the row lists the groups (te_pa_pv_resent_row, 2026-12-17), its hover
                    # the rule
                    self.assertEqual(g.side, "privilege")
                    self.assertEqual(popup.count("te_pa_pv_resent_row = {"), 1)
                    self.assertIn(f'tooltip = "te_pa_pvgen_{g.id}_resent_tt"', popup)
                    self.assertRegex(loc, rf"(?m)^ te_pa_pvgen_{g.id}_resent_tt:0 \"\$te_pa_pvg_resent_")
                    continue
                rows = popup.count(f'text = "te_pa_pvgen_{g.id}_resent_v"')
                self.assertEqual(rows, 2 if g.side == "liability" else 1)
                self.assertRegex(loc, rf"(?m)^ te_pa_pvgen_{g.id}_resent_v:0 ")
                if g.resent_coerced:
                    imposed = popup[popup.index('text = "te_pa_pvg_mode_imp"'):]
                    self.assertIn(f'text = "te_pa_pvgen_{g.id}_resent_v"', imposed[:imposed.index('te_pa_pv_slots')])
                    held = popup[popup.rindex(f'te_pa_pvgen_{g.id}_resent_v', 0) - 400:]
                    self.assertIn(f"te_pa_r_pv_{g.id}_neg", held[:400])

    def test_the_charter_names_the_petty_bourgeoisie(self):
        # granting a charter puts te_pa_charter_resented on the Petty Bourgeoisie (te_pa_charter_cost); its On Granting
        # part says so, with the modifier's own figure
        charter = next(p for p in cfg.PV_PICKER if p.id == "charter")
        self.assertIn(("resent", True), charter.now_rows)
        mod = re.search(r"te_pa_charter_resented = \{[^}]*interest_group_approval_add = (-?\d+)",
                        text("common/static_modifiers/te_pa_modifiers.txt")).group(1)
        misc = text("localization/english/te_miscellaneous_l_english.yml")
        self.assertIn(f"#R {mod}#!", self._loc(misc, "te_pa_pvg_charter_resent_v"))

    def test_no_space_before_a_full_stop(self):
        # the upkeep hover read "our laws multiply it by 1.00 ." in game (2026-12-08): te_pa_pvg_upk_laws is the
        # sentence's full stop alone, spliced after a space
        misc = text("localization/english/te_miscellaneous_l_english.yml")
        stop = self._loc(misc, "te_pa_pvg_upk_laws")
        loc = text(LOC_GENERATED)
        for m in re.finditer(r'(?m)^ (te_pa_pvgen_\w+):0 "(.*)"$', loc):
            with self.subTest(key=m.group(1)):
                self.assertNotRegex(m.group(2).replace("$te_pa_pvg_upk_laws$", stop), r"(#!|\]) \.")

    def test_the_picker_text_reads_no_country(self):
        # a tooltip on a datamodel item's widget sees ScriptContainer and the globals, never Country (GUI guide
        # gotcha #24): the tile hovers' "Country.IsLocalPlayer" failed every frame in game on 2026-12-08 (481
        # "FetchData failed" lines in a few seconds of hover). "Our own page" is the foreign view's key instead.
        loc = text(LOC_GENERATED)
        for m in re.finditer(r'(?m)^ (te_pa_pvgen_\w+):0 "(.*)"$', loc):
            with self.subTest(key=m.group(1)):
                self.assertNotIn("Country.", m.group(2))

    def test_a_shut_tile_says_why(self):
        # the picker spec § 4: a tile not held gives "why it is unavailable where it is" (seen missing in game
        # 2026-12-08): on our own page, when no offer is valid, the hover lists each offer's reasons
        loc = text(LOC_GENERATED)
        for p in cfg.PV_PICKER:
            g = next(x for x in cfg.PV_GRANTS if x.id == p.id)
            offers = ["grant"] if g.side == "privilege" else ["neg", "imp"]
            with self.subTest(grant=p.id):
                self.assertIn(f"te_pa_pvgen_{p.id}_tile_mine_tt", self._loc(loc, f"te_pa_pvgen_{p.id}_tile_off_tt"))
                self.assertIn(f"te_pa_pvgen_{p.id}_tile_why", self._loc(loc, f"te_pa_pvgen_{p.id}_tile_mine_tt"))
                why = self._loc(loc, f"te_pa_pvgen_{p.id}_tile_why")
                for role, sgui, _, _ in p.actions:
                    if role in offers:
                        self.assertIn(f"GetScriptedGui('{sgui}').IsValidTooltip( GuiScope.SetRoot( GetPlayer.MakeScope )"
                                      ".AddScope( 'te_pa_row', ScriptContainer.MakeScope ).End )", why)

if __name__ == "__main__":
    unittest.main()
