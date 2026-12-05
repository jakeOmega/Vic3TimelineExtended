"""Organizations' locals, their surfaces (holding requests step 5, stage e; docs/superpowers/specs/2026-12-04-pa-holding-
requests-design.md § 4.6; common/scripted_effects/te_pa_lc_effects.txt, "The surfaces").

The script is run where it can be, on test_pa_locals.py's model (an organization of the labor type, its country HOM with
states A, B, C, a foreign country FOR with state D), with what the model lacks for these readings added below
(any_/every_political_movement, a scope saved inside a trigger, a scope value saved by an effect):

- the organization row's copies (RowCopyTest): the count and the strongest local are its own locals', read from its
  country's index (a local abroad, or another country's organization's, is not counted), each figure the local's own;
- the state card's line, kind 9 (CardLineTest): one a local, carrying the local's own strength, ceiling, price, upkeep,
  its state, its organization and the span; its figures the modifier's lines at the multiplier applied; the page's rows
  are the same lines, cleared with them;
- Open a Local Here (ButtonTest): offered only for the archetypes of private_actors_config.LC_REQUEST_ARCHETYPES, at
  both levels (the GUI's lines and the trigger that finds the organization), each gate of its is_valid with its reason
  line, the organization saved bare before them; the button's hover and the click read the same organization;
- the Map Room (MapTest): a state with a local of the viewer's organization is marked at home, a local of another
  country's organization is not, and the hover tells a local from a firm's holdings.

Run: .venv/bin/python -m pytest test_pa_locals_surfaces.py -q
"""

import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "scripts" / "generators"))
import private_actors_config as cfg  # noqa: E402
import test_pa_locals as lc  # noqa: E402
import test_private_actors_holding_records as hr  # noqa: E402
from test_private_actors_holding_records import Obj  # noqa: E402

ROOT = lc.ROOT
st = lc.st


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def code(text):
    return re.sub(r"#[^\n]*", "", text)


def block(rel, name):
    text = code(read(rel))
    m = re.search(rf"(?m)^\t*{re.escape(name)} = (?:\w+ )?\{{", text)
    assert m, name
    depth, i = 0, m.end() - 1
    for j in range(i, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return text[m.start():j + 1]
    raise AssertionError(name)


def flat(text):
    return re.sub(r"\s+", " ", text)


def loc():
    out = {}
    for path in (ROOT / "localization" / "english").glob("*.yml"):
        for m in re.finditer(r'(?m)^ ([\w.]+):\d* "(.*)"\s*$', path.read_text(encoding="utf-8-sig")):
            out[m.group(1)] = m.group(2)
    return out


LC_FX = "common/scripted_effects/te_pa_lc_effects.txt"
LC_TR = "common/scripted_triggers/te_pa_lc_triggers.txt"
CARD_FX = "common/scripted_effects/te_pa_card_effects.txt"
ORG_FX = "common/scripted_effects/te_pa_org_effects.txt"
SGUIS = "common/scripted_guis/te_pa_osa_sguis.txt"
STATE_GUI = "gui/te_state_panel_widgets.gui"
PA_GUI = "gui/te_pa_widgets.gui"
JMAP_TR = "common/scripted_triggers/te_journal_map_triggers.txt"
JMAP = "common/journal_entries/te_journal_maps.txt"
GEN_TR = "common/scripted_triggers/te_pa_gen_triggers.txt"


class SRun(lc.LRun):
    """The locals' model with what the surfaces read: the country's movements, a scope saved in a trigger, a scope
    value saved by an effect, a global variable's target in a trigger, and the Map Room's triggers (the model loads
    only te_pa_* files)."""

    def __init__(self, world, pins=None):
        super().__init__(world, pins)
        jmap = {k: v for k, _o, v in hr.items_of(Path(JMAP_TR)) if isinstance(v, list)}
        self.triggers = dict(self.triggers, **jmap)

    def one(self, key, op, val, scope):
        if key == "hidden_trigger":
            return self.cond(val, scope)
        if key == "save_temporary_scope_as":
            self.saved[val] = scope
            return True
        if key == "any_political_movement":
            return any(self.cond(val, m) for m in self.w.movements if m.owner is scope)
        if key.startswith("global_var:") and isinstance(val, list):
            target = self.resolve(key, scope)
            return target is not None and self.cond(val, target)
        return super().one(key, op, val, scope)

    def apply_ops(self, acc, ops, scope):
        out = []
        for key, op, val in ops:
            if key == "every_political_movement" and isinstance(val, list):
                if out:
                    acc, out = super().apply_ops(acc, out, scope), []
                lim = next((v for k, _o, v in val if k == "limit"), [])
                for m in self.w.movements:
                    if m.owner is scope and self.cond(lim, m):
                        acc = self.apply_ops(acc, [x for x in val if x[0] != "limit"], m)
            else:
                out.append((key, op, val))
        return super().apply_ops(acc, out, scope) if out else acc

    def do(self, key, op, val, scope):
        if key == "save_scope_value_as":
            f = self.fields(val)
            self.saved[f["name"]] = self.value(f["value"], scope)
            return
        if key in ("every_political_movement", "random_political_movement"):
            lim = next((v for k, _o, v in val if k == "limit"), [])
            for m in list(self.w.movements):
                if m.owner is scope and self.cond(lim, m):
                    self.effect([x for x in val if x[0] != "limit"], m)
                    if key.startswith("random_"):
                        break
            return
        super().do(key, op, val, scope)


def world():
    w = lc.World()
    w.movements = [w.mv]
    w.mv.vars["te_pa_org_name"] = 3.0
    return w


def runner(w):
    run = SRun(w)
    run.saved["te_pa_home"] = w.home
    run.root = w.home                   # the button's scripted GUI is the country's
    return run


class RowCopyTest(unittest.TestCase):
    """The Locals card's head on the organization's row: te_pa_lc_row_copy writes its type's switches, country and
    cap at the row's sync; the count and the strongest are taken where the card refresh lists the rows, from the rows
    (te_pa_k_lc_mv; the interface review's F), so the head and the rows come from the same moment."""

    def copy(self, w):
        row = Obj("container", "ROW")
        run = runner(w)
        run.saved["te_pa_sync_firm"] = w.mv
        run.run("te_pa_lc_row_copy = yes", row)
        return row

    def head(self, w, row=None):
        row = row or Obj("container", "ROW")
        w.mv.vars["te_pa_row"] = row
        run = runner(w)
        run.saved["te_pa_k_c"] = w.home
        run.run("te_pa_k_lc_lines = yes", w.home)
        return row, [r for r in w.home.lists.get("te_pa_lc_rows", []) if r.vars.get("te_pa_k_mv") is w.mv]

    def test_the_row_carries_its_type_its_country_and_its_cap(self):
        w = world()
        w.local("A", 30)
        row = self.copy(w)
        self.assertEqual((row.vars["te_pa_r_lc_on"], row.vars["te_pa_r_lc_rq"]), (1.0, 1.0))
        # the cap is the organization's own (1 + support 20% / 5%), read now
        self.assertEqual(row.vars["te_pa_r_lc_cap"], 5.0)
        self.assertIs(row.vars["te_pa_r_lc_c"], w.home)
        # the head's count and strongest are not the sync's
        for field in ("te_pa_r_lc_n", "te_pa_r_lc_top", "te_pa_r_lc_top_st"):
            self.assertNotIn(field, row.vars)
        self.assertNotIn("te_pa_r_lc_n", block(LC_FX, "te_pa_lc_row_copy"))

    def test_the_head_counts_the_rows_listed(self):
        w = world()
        w.local("A", 30)
        w.local("B", 55)
        w.local("C", 20)
        row, rows = self.head(w)
        self.assertEqual(row.vars["te_pa_r_lc_n"], float(len(rows)))
        self.assertEqual(row.vars["te_pa_r_lc_n"], 3.0)
        self.assertEqual(row.vars["te_pa_r_lc_top"], 55.0)
        self.assertIs(row.vars["te_pa_r_lc_top_st"], w.states["B"])

    def test_a_local_not_its_own_is_not_counted(self):
        w = world()
        w.local("A", 30)
        w.local("C", 90, by=w.abroad)           # another country's organization's, in our state
        d = w.local("D", 80)                      # ours, in a state another country took
        self.assertIs(d.owner, w.abroad)
        row, rows = self.head(w)
        self.assertEqual((row.vars["te_pa_r_lc_n"], len(rows)), (1.0, 1))
        self.assertEqual(row.vars["te_pa_r_lc_top"], 30.0)
        self.assertIs(row.vars["te_pa_r_lc_top_st"], w.states["A"])

    def test_none_leaves_no_strongest(self):
        w = world()
        row = Obj("container", "ROW")
        row.vars.update({"te_pa_r_lc_n": 2.0, "te_pa_r_lc_top": 70.0, "te_pa_r_lc_top_st": w.states["A"]})
        row, rows = self.head(w, row)
        self.assertEqual((row.vars["te_pa_r_lc_n"], rows), (0.0, []))
        self.assertNotIn("te_pa_r_lc_top", row.vars)
        self.assertNotIn("te_pa_r_lc_top_st", row.vars)

    def test_a_type_without_locals_copies_off(self):
        w = world()
        w.mv.mvtype = "movement_radical"
        w.local("A", 30)
        row = self.copy(w)
        self.assertEqual((row.vars["te_pa_r_lc_on"], row.vars["te_pa_r_lc_rq"]), (0.0, 0.0))
        row, rows = self.head(w, row)
        self.assertEqual(rows, [])
        self.assertNotIn("te_pa_r_lc_n", row.vars)

    def test_an_opening_or_an_end_marks_the_country_for_the_next_pulse(self):
        # the turn's own opening: the country is marked, and the next monthly pulse makes the cards again
        w = world()
        w.mv.vars.update({"te_pa_mil": 20.0})
        run = runner(w)
        run.saved["te_pa_lc_mv"] = w.mv
        run.saved["te_pa_lc_pick"] = w.states["B"]
        run.run("te_pa_lc_open_at = { MV = %s }" % lc.MV, w.states["B"])
        self.assertIn("te_pa_lc_cards_due", w.home.vars)
        # the refresh's lines take the mark off, and the head counts the new local
        row, rows = self.head(w)
        self.assertNotIn("te_pa_lc_cards_due", w.home.vars)
        self.assertEqual((row.vars["te_pa_r_lc_n"], len(rows)), (1.0, 1))
        # an end marks its holder
        w = world()
        a = w.local("A", 30)
        run = runner(w)
        run.saved.update({"te_pa_lc_mv": w.mv, "te_pa_lc_st": a})
        run.run("te_pa_lc_end = { MV = %s }" % lc.MV, a)
        self.assertIn("te_pa_lc_cards_due", w.home.vars)
        # the monthly pulse refreshes a marked country after its quarter, whose own refresh took the mark off first
        monthly = code(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_monthly"))
        hook = flat(monthly).index("limit = { has_variable = te_pa_lc_cards_due } te_pa_cards_refresh = yes")
        self.assertLess(flat(monthly).index("te_pa_quarter = yes"), hook)
        self.assertIn("te_pa_drop = { VAR = te_pa_lc_cards_due }", block(LC_FX, "te_pa_lc_teardown"))

    def test_the_row_sync_calls_it(self):
        self.assertIn("te_pa_lc_row_copy = yes", block(ORG_FX, "te_pa_org_row_copy"))


class CardLineTest(unittest.TestCase):
    """te_pa_k_lc_lines: a state card line a local (kind 9), the organization page's row."""

    def lines(self, w):
        run = runner(w)
        run.saved["te_pa_k_c"] = w.home
        run.run("te_pa_k_lc_lines = yes", w.home)
        return w.home.lists.get("te_pa_lc_rows", [])

    def test_a_line_a_local_with_its_own_figures(self):
        w = world()
        w.local("A", 30, ceil=60, price=50, upk=10, mult=0.3)
        w.local("B", 55, ceil=70, price=65, upk=13, mult=0.55)
        w.mv.vars["te_pa_lc_n"] = 2.0
        rows = self.lines(w)
        self.assertEqual(len(rows), 2)
        by_state = {r.vars["te_pa_k_lc_st"].name: r for r in rows}
        for name in ("A", "B"):
            s, r = w.states[name], by_state[name]
            with self.subTest(state=name):
                self.assertEqual(r.vars["te_pa_k_kind"], 9.0)
                self.assertIn(r, s.lists["te_pa_st_cards"])
                for mine, its in (("te_pa_k_str", "str"), ("te_pa_k_ceil", "ceil"), ("te_pa_k_price", "price"),
                                  ("te_pa_k_upk", "upk")):
                    self.assertEqual(r.vars[mine], s.vars[st(its)], mine)
                self.assertIs(r.vars["te_pa_k_mv"], w.mv)
                self.assertIs(r.vars["te_pa_k_home"], w.home)
                self.assertEqual(r.vars["te_pa_l_oname"], 3.0)
                # the span of two: 1 + 0.5
                self.assertEqual(r.vars["te_pa_k_span"], 1.5)
                # the modifier's lines at the multiplier applied: radicals -0.1, support +0.2 at 1
                mult = s.vars[st("mult")]
                self.assertAlmostEqual(r.vars["te_pa_k_v1"], -0.1 * mult)
                # its hover reads a positive copy of the first figure, so the sentence says "reduced by 3%" once (the
                # second review's D)
                self.assertAlmostEqual(r.vars["te_pa_k_lc_rad"], 0.1 * mult)
                hover = loc()["te_pa_k_lc_radicals_tt"]
                self.assertIn("reduced by #v [ScriptContainer.GetVariableValue('te_pa_k_lc_rad')|%0]#!", hover)
                self.assertAlmostEqual(r.vars["te_pa_k_v2"], 0.2 * mult)
                self.assertNotIn("te_pa_k_firm", r.vars)

    def test_no_line_for_a_local_not_its_own(self):
        w = world()
        w.local("A", 30, mult=0.3)
        w.local("C", 90, by=w.abroad, mult=0.9)
        w.local("D", 80, mult=0.8)
        rows = self.lines(w)
        self.assertEqual([r.vars["te_pa_k_lc_st"].name for r in rows], ["A"])

    def test_a_closed_local_shows_no_effect(self):
        w = world()
        w.local("A", 30, mult=0.0)
        r, = self.lines(w)
        self.assertEqual((r.vars["te_pa_k_v1"], r.vars["te_pa_k_v2"]), (0.0, 0.0))

    def test_made_by_the_refresh_and_cleared_with_it(self):
        refresh = block(CARD_FX, "te_pa_cards_refresh")
        self.assertIn("te_pa_k_lc_lines = yes", refresh)
        self.assertLess(refresh.index("te_pa_cards_clear = yes"), refresh.index("te_pa_k_lc_lines = yes"))
        self.assertIn("clear_variable_list = te_pa_lc_rows", block(CARD_FX, "te_pa_cards_clear"))
        self.assertIn("clear_variable_list = te_pa_lc_rows", block(LC_FX, "te_pa_lc_teardown"))
        # the click's refresh after a request
        self.assertIn("te_pa_cards_refresh_click = yes", block(SGUIS, "te_pa_lc_rq_sgui"))
        self.assertIn("te_pa_row_sync = yes", block(SGUIS, "te_pa_lc_rq_sgui"))

    def test_the_page_reads_the_rows_of_its_own_organization(self):
        card = block(PA_GUI, "type te_pa_ma_page_locals")
        self.assertIn("te_pa_ma_page_locals = {}", flat(block(PA_GUI, "type te_pa_ma_page")))
        # the country's rows read as Recent reads its ledger (the second review's C: Var('x').GetCountry renders
        # blank), each row shown only for the page's own organization
        self.assertIn("datamodel = \"[Country.MakeScope.GetList('te_pa_lc_rows')]\"", card)
        self.assertNotIn(".GetCountry", card)
        self.assertIn("GetVariableSystem.HasValue( 'te_pa_actor_focus', ScriptContainer.MakeScope.Var('te_pa_k_mv')"
                      ".GetPoliticalMovement.GetNameNoFormatting )", card)
        self.assertNotIn("GetPlayer", card)
        strings = loc()
        shown = card + "".join(strings.get(k, "") for k in re.findall(r'"(te_pa_\w+)"', card))
        for field in ("te_pa_k_str", "te_pa_k_ceil", "te_pa_k_price", "te_pa_k_upk", "te_pa_k_lc_st",
                      "te_pa_r_lc_top", "te_pa_r_lc_top_st", "te_pa_r_lc_n", "te_pa_r_lc_cap"):
            self.assertIn(field, shown)
        # the span is the price's hover
        self.assertIn("te_pa_k_span", strings["te_pa_lc_row_price_tt"])


class ButtonTest(unittest.TestCase):
    """Open a Local Here on the state card."""

    def test_offered_only_for_the_listed_archetypes(self):
        want = {cfg.ORG_ARCHETYPE_N[a] for a in cfg.LC_REQUEST_ARCHETYPES}
        lc_gui = block(STATE_GUI, "type te_state_pa_lc")
        got = {int(n) for n in re.findall(r"'te_pa_lc_rq_arch', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \)", lc_gui)}
        self.assertEqual(got, want)
        # each line's shown, enabled, click and hover name the same archetype
        for n in want:
            with self.subTest(archetype=n):
                arg = f"MakeScopeValue( '(CFixedPoint){n}' )"
                # IsShown twice: the line's own, and the container's, which hides where no line shows (the second
                # review's I)
                for part, n_want in (("IsShown(", 2), ("IsValid(", 1), ("Execute(", 1)):
                    self.assertEqual(len(re.findall(re.escape(part) + r"[^\]]*?" + re.escape(arg), lc_gui)), n_want,
                                     part)
                self.assertIn(f'tooltip = "te_state_pa_lc_btn_{n}_tt"', lc_gui)
        # the trigger that finds the organization reads the request's generated key, written from the same list
        self.assertIn("te_pa_gen_lc_rq_keyed = yes", block(LC_TR, "te_pa_lc_rq_is"))
        for name in ("te_pa_lc_rq_has_org", "te_pa_lc_rq_find_can"):
            self.assertIn("te_pa_lc_rq_is = yes", block(LC_TR, name))
        self.assertIn("te_pa_lc_rq_is = yes", block(LC_FX, "te_pa_lc_rq_find"))
        keyed = block(GEN_TR, "te_pa_gen_lc_rq_keyed")
        types = set(re.findall(r"is_political_movement_type = (\w+)", keyed))
        self.assertTrue(types)
        for t in types:
            self.assertIn(cfg.ORG_ARCHETYPE[t][0], cfg.LC_REQUEST_ARCHETYPES)

    def test_shown_only_where_the_country_has_that_organization(self):
        w = world()
        run = runner(w)
        for arch, shown in ((1, True), (4, False), (2, False)):
            with self.subTest(archetype=arch):
                run.saved["te_pa_lc_rq_arch"] = float(arch)
                self.assertEqual(run.cond([("te_pa_lc_rq_has_org", "=", "yes")], w.home), shown)
        # not on a state we do not own (its is_shown; the GUI's line holds the same test)
        sgui = flat(block(SGUIS, "te_pa_lc_rq_sgui"))
        self.assertIn("is_shown = { te_pa_on = yes scope:te_pa_lc_rq_st ?= { owner ?= root } te_pa_lc_rq_has_org = yes }",
                      sgui)
        # a Union whose type the request does not key (a stand-in) is not offered
        w.mv.mvtype = "movement_radical"
        run.saved["te_pa_lc_rq_arch"] = 1.0
        self.assertFalse(run.cond([("te_pa_lc_rq_has_org", "=", "yes")], w.home))

    def test_every_gate_has_its_reason(self):
        can = flat(block(LC_TR, "te_pa_lc_rq_can"))
        find = flat(block(LC_TR, "te_pa_lc_rq_find_can"))
        reasons = re.findall(r"text = (\w+)", can)
        self.assertEqual(reasons, ["te_pa_lc_rq_open_tt", "te_pa_lc_rq_ours_tt", "te_pa_lc_rq_none_tt",
                                   "te_pa_lc_rq_afford_tt"])
        self.assertEqual(re.findall(r"text = (\w+)", find), reasons)
        for test in ("te_pa_lc_rq_open", "te_pa_lc_rq_ours", "te_pa_lc_rq_free", "te_pa_lc_rq_affords"):
            self.assertIn(f"{test} = yes", can)
        # each reason stands alone and finds the organization itself (the second review's A): a scope saved inside a
        # hidden_trigger is gone when the engine builds the hover, so no reason may read one
        for test in ("te_pa_lc_rq_open", "te_pa_lc_rq_free", "te_pa_lc_rq_affords"):
            self.assertIn(f"any_political_movement = {{ te_pa_lc_rq_is = yes {test} = yes }}", find)
        self.assertIn("text = te_pa_lc_rq_ours_tt scope:te_pa_lc_rq_st ?= { owner ?= root }", find)
        self.assertNotIn("hidden_trigger", find)
        from test_nuclear_back_tooltip_scopes import hidden_saved_scope_reads
        self.assertEqual(hidden_saved_scope_reads(block(LC_TR, "te_pa_lc_rq_find_can")), set())
        sgui = flat(block(SGUIS, "te_pa_lc_rq_sgui"))
        self.assertIn("is_valid = { te_pa_lc_rq_find_can = yes }", sgui)
        self.assertIn("ai_is_valid = { always = no }", sgui)
        strings = loc()
        for key in reasons:
            self.assertIn(key, strings)

    def test_each_reason_finds_the_organization_itself(self):
        cases = (("open", {}, "A", True), ("closed", {"te_pa_stage": 3.0}, "A", False),
                 ("short of Favor", {"te_pa_fv": 5.0}, "A", False), ("abroad", {}, "D", False))
        for name, mv, state, ok in cases:
            with self.subTest(case=name):
                w = world()
                for s, pop in (("A", 2000.0), ("B", 100.0), ("C", 1000.0)):
                    w.states[s].vars["_pop"] = pop
                w.mv.vars.update({"te_pa_mil": 20.0, "te_pa_fv": 60.0, **mv})
                run = runner(w)
                run.saved.update({"te_pa_lc_rq_arch": 1.0, "te_pa_lc_rq_st": w.states[state]})
                self.assertEqual(run.cond([("te_pa_lc_rq_find_can", "=", "yes")], w.home), ok)
                self.assertNotIn("te_pa_lc_rq_mv", run.saved)              # nothing saved for the reasons to read
                # the button and the organization's own test agree
                self.assertEqual(run.cond([("te_pa_lc_rq_can", "=", "yes")], w.mv), ok)
        w = world()
        w.local("B", 20)
        run = runner(w)
        w.mv.vars["te_pa_fv"] = 60.0
        run.saved.update({"te_pa_lc_rq_arch": 1.0, "te_pa_lc_rq_st": w.states["B"]})
        self.assertFalse(run.cond([("te_pa_lc_rq_find_can", "=", "yes")], w.home))

    def test_the_click_is_behind_its_marker_and_its_gates(self):
        # the second review's B: a hover walks the effect (hidden_effect included) every frame, so the click's work
        # sits under the click-only marker; and the request runs only while its gates hold, so a second click charges
        # and opens nothing
        sgui = flat(block(SGUIS, "te_pa_lc_rq_sgui"))
        self.assertIn("hidden_effect = { set_variable = te_pa_lc_rq_click if = { limit = { has_variable = "
                      "te_pa_lc_rq_click } remove_variable = te_pa_lc_rq_click te_pa_lc_rq_find = yes "
                      "scope:te_pa_lc_rq_mv ?= { if = { limit = { te_pa_lc_rq_can = yes } te_pa_lc_rq = yes "
                      "te_pa_row_sync = yes } } te_pa_cards_refresh_click = yes } }", sgui)
        effect = hr.parse_block(hr.tokenize(block(SGUIS, "te_pa_lc_rq_sgui")))[0][0][2]
        effect = next(v for k, _o, v in effect if k == "effect")
        w = world()
        for s, pop in (("A", 2000.0), ("B", 100.0), ("C", 1000.0)):
            w.states[s].vars["_pop"] = pop
        w.mv.vars.update({"te_pa_mil": 20.0, "te_pa_fv": 60.0})
        run = runner(w)
        run.saved.update({"te_pa_lc_rq_arch": 1.0, "te_pa_lc_rq_st": w.states["B"]})
        lines = lc.ledger(run)
        run.run(effect, w.home)
        self.assertEqual((w.mv.vars["te_pa_fv"], lines.count("472")), (32.0, 1))
        w.states["B"].vars[st("str")] = 25.0                 # it has grown since: a second click must not reset it
        run.run(effect, w.home)
        self.assertEqual((w.mv.vars["te_pa_fv"], lines.count("472"), w.states["B"].vars[st("str")]), (32.0, 1, 25.0))
        self.assertNotIn("te_pa_lc_rq_click", w.home.vars)

    def test_the_hover_prices_the_organization_found(self):
        w = world()
        for s, pop in (("A", 2000.0), ("B", 100.0), ("C", 1000.0)):
            w.states[s].vars["_pop"] = pop
        w.mv.vars.update({"te_pa_mil": 20.0, "te_pa_fv": 60.0})
        run = runner(w)
        run.saved.update({"te_pa_lc_rq_arch": 1.0, "te_pa_lc_rq_st": w.states["B"]})
        self.assertEqual(run.value("te_pa_lc_rq_price_c", w.home), 28.0)
        self.assertEqual(run.value("te_pa_lc_rq_fv_c", w.home), 60.0)
        run.saved["te_pa_lc_rq_arch"] = 4.0
        self.assertEqual(run.value("te_pa_lc_rq_price_c", w.home), 0.0)

    def test_the_line_and_its_hover(self):
        lc_gui = block(STATE_GUI, "type te_state_pa_lc")
        self.assertIn("ObjectsEqual( State.GetOwner, GetPlayer.Self )", lc_gui)
        self.assertIn("Not( GetMetaPlayer.IsObserver )", lc_gui)
        self.assertIn("max_update_rate = 10", lc_gui)
        self.assertIn("te_state_pa_lc = {}", flat(block(STATE_GUI, "type te_state_pa_card")))
        line = block(STATE_GUI, "type te_state_pa_lc_line")
        self.assertEqual([int(n) for n in re.findall(r"size = \{ (\d+) 28 \}", line)], [28, 6, 236, 4])
        self.assertEqual(28 + 6 + 236 + 4 + 236, 510)
        loc = read("localization/english/te_miscellaneous_l_english.yml")
        for n in (1, 4):
            tt = re.search(rf"(?m)^ te_state_pa_lc_btn_{n}_tt:0 \"(.*)\"$", loc).group(1)
            arg = f"MakeScopeValue( '(CFixedPoint){n}' )"
            self.assertIn("IsValidTooltip(", tt)
            self.assertIn("ExecuteTooltip(", tt)
            self.assertEqual(tt.count(arg), 2)
        sgui = flat(block(SGUIS, "te_pa_lc_rq_sgui"))
        self.assertIn("custom_tooltip = te_pa_lc_rq_pay_c_tt", sgui)
        pay = re.search(r"(?m)^ te_pa_lc_rq_pay_c_tt:0 \"(.*)\"$", loc).group(1)
        self.assertIn("te_pa_lc_rq_price_c", pay)


class MapTest(unittest.TestCase):
    """The Map Room's Concessions map marks a state of the viewer's with a local of its organization."""

    def home(self, w, state, viewer):
        run = runner(w)
        w.glob.vars["te_jmap_viewer"] = viewer
        return run.cond([("te_jmap_pa_local_here", "=", "yes")], w.states[state])

    def test_a_local_of_the_viewers_organization(self):
        w = world()
        w.local("A", 30)
        w.local("C", 40, by=w.abroad)
        self.assertTrue(self.home(w, "A", w.home))
        self.assertFalse(self.home(w, "B", w.home))
        self.assertFalse(self.home(w, "C", w.home))     # another country's organization's
        self.assertFalse(self.home(w, "A", w.abroad))

    def test_the_paint_and_the_hover(self):
        home = flat(block(JMAP_TR, "te_jmap_pa_home"))
        self.assertIn("te_jmap_owner_is_viewer = yes", home)
        self.assertIn("OR = { te_jmap_pa_firm_here = yes te_jmap_pa_local_here = yes }", home)
        self.assertIn("te_pa_gen_lc_held_by = yes", block(JMAP_TR, "te_jmap_pa_local_here"))
        maps = flat(code(read(JMAP)))
        local = maps.index("custom_tooltip_no_bullet = te_jmap_tt_pa_local ")
        both = maps.index("custom_tooltip_no_bullet = te_jmap_tt_pa_home_local ")
        firms = maps.index("custom_tooltip_no_bullet = te_jmap_tt_pa_home ")
        self.assertLess(local, both)
        self.assertLess(both, firms)
        # the generated trigger holds every key's local
        held = block(GEN_TR, "te_pa_gen_lc_held_by")
        self.assertIn(f"var:te_pa_st_lc_{lc.MV}_by ?= scope:te_pa_lc_by", held)


if __name__ == "__main__":
    unittest.main()
