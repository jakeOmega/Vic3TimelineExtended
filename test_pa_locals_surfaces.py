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
- Open a Local Here (ButtonTest): a line for each movement actor's row whose organization the request keys (a type of
  private_actors_config.LC_REQUEST_ARCHETYPES), so the player chooses which organization opens it; each gate of its
  is_valid with its reason line, read through the row; the button's hover and the click read the same organization;
- the Map Room (MapTest): a state with a local of the viewer's organization is marked at home, a local of another
  country's organization is not, and the hover tells a local from a firm's holdings.

Run: .venv/bin/python -m pytest test_pa_locals_surfaces.py -q
"""

import re
import sys
import unittest
from pathlib import Path
from gui_test_helpers import pa_gui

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
    return block_in(read(rel), name)


def block_in(source, name):
    text = code(source)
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


def sgui_effect():
    items = hr.parse_block(hr.tokenize(block(SGUIS, "te_pa_lc_rq_sgui")))[0][0][2]
    return next(v for k, _o, v in items if k == "effect")


def gui_eval(expr, values):
    """A GUI visibility expression of the card's figure cells, read with values {te_pa_k_kind, te_pa_k_shows_v2}."""
    e = expr.strip().strip('"').strip("[]")
    e = re.sub(r"GreaterThan_CFixedPoint\( ScriptContainer\.MakeScope\.ScriptValue\('(\w+)'\), '\(CFixedPoint\)0' \)",
               lambda m: str(values[m.group(1)] > 0), e)
    e = re.sub(r"EqualTo_CFixedPoint\( ScriptContainer\.GetVariableValue\('(\w+)'\), '\(CFixedPoint\)(\d+)' \)",
               lambda m: str(values[m.group(1)] == int(m.group(2))), e)
    e = e.replace("And(", "all_(").replace("Or(", "any_(").replace("Not(", "not_(")
    assert re.fullmatch(r"[\w(), ]*", e), e
    return eval(e, {"all_": lambda *a: all(a), "any_": lambda *a: any(a), "not_": lambda a: not a,
                    "True": True, "False": False})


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
        w.mv.mvtype = "movement_communist"       # a Vanguard type: its locals come by its own verb, later work
        self.assertNotIn(cfg.ORG_ARCHETYPE[w.mv.mvtype][0], cfg.LC_ARCHETYPES)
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

    def test_one_second_figure_for_a_local(self):
        # the interface review's E (M11): a local's support is drawn once, in the row's #v cell, not also in the green
        # cell of the other kinds; a kind with a second figure keeps its green cell
        gui = read(STATE_GUI)
        figures = gui[gui.index("### FIGURES"):gui.index("### A concession's Trouble")]
        cells = []
        for m in re.finditer(r"te_pa_page_kv = \{", figures):
            depth = 0
            for j in range(m.end() - 1, len(figures)):
                depth += {"{": 1, "}": -1}.get(figures[j], 0)
                if depth == 0:
                    break
            cell = figures[m.start():j + 1]
            shown = re.search(r'visible = "(\[.*?\])"', cell)
            value = re.search(r"kv_value\" \{\s*raw_text = \"(#\w)[^\"]*GetVariableValue\('(te_pa_k_v\d)'\)", cell)
            cells.append((shown.group(1) if shown else None, value.group(1), value.group(2)))
        for kind, want in ((9, ["#v"]), (2, ["#G"]), (3, ["#G"]), (5, ["#G"]), (1, [])):
            with self.subTest(kind=kind):
                values = {"te_pa_k_kind": kind, "te_pa_k_shows_v2": 1 if kind in (2, 3, 5, 9) else 0}
                drawn = [colour for vis, colour, var in cells
                         if var == "te_pa_k_v2" and (vis is None or gui_eval(vis, values))]
                self.assertEqual(drawn, want)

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
        card = block_in(pa_gui(ROOT), "type te_pa_ma_page_locals")
        self.assertIn("te_pa_ma_page_locals = {}", flat(block_in(pa_gui(ROOT), "type te_pa_ma_page")))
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


ROW_ARGS = ("GuiScope.SetRoot( GetPlayer.MakeScope ).AddScope( 'te_pa_lc_rq_st', State.MakeScope )"
            ".AddScope( 'te_pa_row', ScriptContainer.MakeScope ).End")
ANY_ARGS = "GuiScope.SetRoot( GetPlayer.MakeScope ).AddScope( 'te_pa_lc_rq_st', State.MakeScope ).End"


def row_of(m):
    """A movement actor's row (te_pa_row_make): a container whose te_pa_r_firm is the organization's movement."""
    row = Obj("container", f"ROW_{m.name}" if hasattr(m, "name") else "ROW")
    row.vars["te_pa_r_firm"] = m
    return row


def league(w, mvtype="movement_feminist", **vars_):
    """A Reform league of the country's, of a type the request keys, open and rich in Favor."""
    m = Obj("movement", "LEAGUE", owner=w.home)
    m.mvtype = mvtype
    m.vars.update({"te_pa_init": 1.0, "te_pa_stage": 1.0, "te_pa_funds": 10000.0, "te_pa_org": 40.0,
                   "te_pa_org_name": 4.0, "te_pa_mil": 20.0, "te_pa_fv": 100.0, **vars_})
    w.movements.append(m)
    return m


def asked(run, w, state, mv):
    run.saved.update({"te_pa_lc_rq_st": w.states[state], "te_pa_row": row_of(mv)})


class ButtonTest(unittest.TestCase):
    """Open a Local Here on the state card: a line an organization, so the player chooses which one opens the local
    (the interface review's I; the owner, 2026-12-11: a country with several Reform leagues could not choose)."""

    def test_a_line_for_each_movement_actor_row(self):
        lc_gui = block(STATE_GUI, "type te_state_pa_lc")
        self.assertIn("datamodel = \"[GetPlayer.MakeScope.GetList('te_pa_ma_rows')]\"", lc_gui)
        self.assertIn('te_state_pa_lc_line = { datacontext = "[Scope.GetScriptContainer]" }', flat(lc_gui))
        # nothing is keyed by archetype any more, in the GUI, the loc or the script
        for rel in (STATE_GUI, SGUIS, LC_TR, LC_FX, "common/script_values/te_pa_lc_values.txt"):
            self.assertNotIn("te_pa_lc_rq_arch", read(rel), rel)
        self.assertNotIn("random_political_movement", block(LC_FX, "te_pa_lc_rq_find"))
        # the trigger that finds the organization reads the request's generated key, written from the config's list
        self.assertIn("te_pa_gen_lc_rq_keyed = yes", block(LC_TR, "te_pa_lc_rq_is"))
        self.assertIn("te_pa_lc_rq_is = yes", block(LC_TR, "te_pa_lc_rq_row_is"))
        self.assertIn("te_pa_lc_rq_is = yes", block(LC_TR, "te_pa_lc_rq_has_org"))
        keyed = block(GEN_TR, "te_pa_gen_lc_rq_keyed")
        types = set(re.findall(r"is_political_movement_type = (\w+)", keyed))
        self.assertTrue(types)
        for t in types:
            self.assertIn(cfg.ORG_ARCHETYPE[t][0], cfg.LC_REQUEST_ARCHETYPES)

    def test_one_set_of_scopes_for_each_line(self):
        # the interface review's E (M2): the line's shown, enabled, click and the hover's reasons and effects name the
        # same state and row
        line = block(STATE_GUI, "type te_state_pa_lc_line")
        text = line + loc()["te_state_pa_lc_btn_tt"]
        calls = re.findall(r"GetScriptedGui\('te_pa_lc_rq_sgui'\)\.(\w+)\( (GuiScope.*?\.End) \)", text)
        self.assertEqual({m for m, _ in calls}, {"IsShown", "IsValid", "Execute", "IsValidTooltip", "ExecuteTooltip"})
        self.assertEqual({args for _, args in calls}, {ROW_ARGS})
        self.assertIn('tooltip = "te_state_pa_lc_btn_tt"', line)

    def test_shown_on_the_row_of_an_organization_that_may_be_asked(self):
        sgui = flat(block(SGUIS, "te_pa_lc_rq_sgui"))
        self.assertIn("is_shown = { te_pa_on = yes scope:te_pa_lc_rq_st ?= { owner ?= root } "
                      "scope:te_pa_row ?= { te_pa_lc_rq_row_is = yes } }", sgui)
        w = world()
        run = runner(w)
        lg = league(w)
        other = Obj("movement", "FOREIGN", owner=w.abroad)
        other.mvtype = "movement_feminist"
        other.vars.update({"te_pa_init": 1.0})
        for name, mv, shown in (("the Union", w.mv, True), ("a league", lg, True), ("another country's", other, False)):
            with self.subTest(row=name):
                self.assertEqual(run.cond([("te_pa_lc_rq_row_is", "=", "yes")], row_of(mv)), shown)
        lg.mvtype = "movement_minority_rights"            # a type that holds no locals is not offered
        self.assertFalse(run.cond([("te_pa_lc_rq_row_is", "=", "yes")], row_of(lg)))
        del w.mv.vars["te_pa_init"]                        # nor an organization not yet running
        self.assertFalse(run.cond([("te_pa_lc_rq_row_is", "=", "yes")], row_of(w.mv)))

    def test_the_container_shows_where_some_organization_may_be_asked(self):
        sgui = flat(block(SGUIS, "te_pa_lc_rq_any_sgui"))
        self.assertIn("is_shown = { te_pa_on = yes scope:te_pa_lc_rq_st ?= { owner ?= root } te_pa_lc_rq_has_org = yes }",
                      sgui)
        w = world()
        run = runner(w)
        self.assertTrue(run.cond([("te_pa_lc_rq_has_org", "=", "yes")], w.home))
        w.mv.mvtype = "movement_minority_rights"
        self.assertFalse(run.cond([("te_pa_lc_rq_has_org", "=", "yes")], w.home))
        league(w)
        self.assertTrue(run.cond([("te_pa_lc_rq_has_org", "=", "yes")], w.home))

    def test_every_gate_has_its_reason(self):
        can = flat(block(LC_TR, "te_pa_lc_rq_can"))
        find = flat(block(LC_TR, "te_pa_lc_rq_find_can"))
        reasons = re.findall(r"text = (\w+)", can)
        self.assertEqual(reasons, ["te_pa_lc_rq_open_tt", "te_pa_lc_rq_ours_tt", "te_pa_lc_rq_none_tt",
                                   "te_pa_lc_rq_afford_tt"])
        self.assertEqual(re.findall(r"text = (\w+)", find), reasons)
        for test in ("te_pa_lc_rq_open", "te_pa_lc_rq_ours", "te_pa_lc_rq_free", "te_pa_lc_rq_affords"):
            self.assertIn(f"{test} = yes", can)
        # each reason reads the organization through the row the GUI passed (the second review's A): a scope saved
        # inside a hidden_trigger is gone when the engine builds the hover, so no reason may read one
        for test in ("te_pa_lc_rq_open", "te_pa_lc_rq_free", "te_pa_lc_rq_affords"):
            self.assertIn(f"scope:te_pa_row ?= {{ var:te_pa_r_firm ?= {{ {test} = yes }} }}", find)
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

    def test_each_reason_reads_its_own_test(self):
        # the interface review's E (M7): each reason line is evaluated alone, and in each case only the reason the case
        # breaks is unmet
        items = hr.parse_block(hr.tokenize(block(LC_TR, "te_pa_lc_rq_find_can")))[0][0][2]
        reasons = [(next(v for k, _o, v in body if k == "text"), [x for x in body if x[0] != "text"])
                   for k, _o, body in items if k == "custom_tooltip"]
        self.assertEqual(len(reasons), 4)
        cases = (("all met", {}, "B", None, set()),
                 ("closed", {"te_pa_stage": 3.0}, "B", None, {"te_pa_lc_rq_open_tt"}),
                 ("abroad", {}, "D", None, {"te_pa_lc_rq_ours_tt"}),
                 ("a local here", {}, "B", "B", {"te_pa_lc_rq_none_tt"}),
                 ("short of Favor", {"te_pa_fv": 5.0}, "B", None, {"te_pa_lc_rq_afford_tt"}))
        for name, mv, state, local, unmet in cases:
            with self.subTest(case=name):
                w = world()
                for s, pop in (("A", 2000.0), ("B", 100.0), ("C", 1000.0)):
                    w.states[s].vars["_pop"] = pop
                w.mv.vars.update({"te_pa_mil": 20.0, "te_pa_fv": 100.0, **mv})
                # another organization, open and rich in Favor, never stands in for the one asked
                league(w)
                if local:
                    w.local(local, 20)
                run = runner(w)
                asked(run, w, state, w.mv)
                got = {text for text, conds in reasons if not run.cond(conds, w.home)}
                self.assertEqual(got, unmet)
                self.assertNotIn("te_pa_lc_rq_mv", run.saved)      # nothing saved for the reasons to read
                # the button and the organization's own test agree
                self.assertEqual(run.cond([("te_pa_lc_rq_can", "=", "yes")], w.mv), not unmet)

    def test_the_click_is_behind_its_marker_and_its_gates(self):
        # the second review's B: a hover walks the effect (hidden_effect included) every frame, so the click's work
        # sits under the click-only marker; and the request runs only while its gates hold, so a second click charges
        # and opens nothing
        sgui = flat(block(SGUIS, "te_pa_lc_rq_sgui"))
        self.assertIn("hidden_effect = { set_variable = te_pa_lc_rq_click if = { limit = { has_variable = "
                      "te_pa_lc_rq_click } remove_variable = te_pa_lc_rq_click te_pa_lc_rq_find = yes "
                      "scope:te_pa_lc_rq_mv ?= { if = { limit = { te_pa_lc_rq_can = yes } te_pa_lc_rq = yes "
                      "te_pa_row_sync = yes } } te_pa_cards_refresh_click = yes } }", sgui)
        w = world()
        for s, pop in (("A", 2000.0), ("B", 100.0), ("C", 1000.0)):
            w.states[s].vars["_pop"] = pop
        w.mv.vars.update({"te_pa_mil": 20.0, "te_pa_fv": 60.0})
        run = runner(w)
        asked(run, w, "B", w.mv)
        lines = lc.ledger(run)
        run.run(sgui_effect(), w.home)
        self.assertEqual((w.mv.vars["te_pa_fv"], lines.count("472")), (32.0, 1))
        w.states["B"].vars[st("str")] = 25.0                 # it has grown since: a second click must not reset it
        run.run(sgui_effect(), w.home)
        self.assertEqual((w.mv.vars["te_pa_fv"], lines.count("472"), w.states["B"].vars[st("str")]), (32.0, 1, 25.0))
        self.assertNotIn("te_pa_lc_rq_click", w.home.vars)

    def test_the_organization_clicked_is_the_one_asked(self):
        # the owner's report of 2026-12-11: with two organizations that may be asked, each line's click charges and
        # opens for its own organization, whichever the country's list holds first
        for pick in ("union", "league"):
            with self.subTest(clicked=pick):
                w = world()
                for s, pop in (("A", 2000.0), ("B", 100.0), ("C", 1000.0)):
                    w.states[s].vars["_pop"] = pop
                w.mv.vars.update({"te_pa_mil": 20.0, "te_pa_fv": 100.0})
                lg = league(w)
                chosen, other = (w.mv, lg) if pick == "union" else (lg, w.mv)
                run = runner(w)
                asked(run, w, "B", chosen)
                hovered = run.value("te_pa_lc_rq_price_c", w.home)
                self.assertEqual(hovered, run.value("te_pa_lc_rq_price", chosen))
                self.assertEqual(run.value("te_pa_lc_rq_fv_c", w.home), 100.0)
                run.run(sgui_effect(), w.home)
                self.assertIs(run.saved["te_pa_lc_rq_mv"], chosen)
                self.assertEqual(100.0 - chosen.vars["te_pa_fv"], hovered)
                self.assertEqual(other.vars["te_pa_fv"], 100.0)      # the other organization pays nothing

    def test_a_row_that_may_not_be_asked_opens_nothing(self):
        w = world()
        w.mv.vars.update({"te_pa_mil": 20.0, "te_pa_fv": 100.0})
        foreign = Obj("movement", "FOREIGN", owner=w.abroad)
        foreign.mvtype = "movement_feminist"
        foreign.vars.update({"te_pa_init": 1.0, "te_pa_stage": 1.0, "te_pa_fv": 100.0})
        run = runner(w)
        asked(run, w, "B", foreign)
        run.run(sgui_effect(), w.home)
        self.assertNotIn("te_pa_lc_rq_mv", run.saved)
        self.assertEqual((foreign.vars["te_pa_fv"], w.mv.vars["te_pa_fv"]), (100.0, 100.0))

    def test_the_price_paid_is_the_price_hovered(self):
        # the interface review's E (M1): at the most populous state, a small one and a harsh town's, the hover's price
        # (te_pa_lc_rq_price_c, the country's wrapper) is what the click takes, for the same scopes
        prices = {}
        for state in ("A", "B", "C"):
            with self.subTest(state=state):
                w = world()
                for s, pop in (("A", 2000.0), ("B", 100.0), ("C", 500.0)):
                    w.states[s].vars["_pop"] = pop
                w.states["C"].vars["te_pa_st_town_harsh"] = 1.0
                w.mv.vars.update({"te_pa_mil": 20.0, "te_pa_fv": 100.0})
                league(w, te_pa_mil=50.0)
                run = runner(w)
                asked(run, w, state, w.mv)
                hovered = run.value("te_pa_lc_rq_price_c", w.home)
                self.assertEqual(hovered, run.value("te_pa_lc_rq_price", w.mv))
                self.assertEqual(run.value("te_pa_lc_rq_fv_c", w.home), 100.0)
                run.run(sgui_effect(), w.home)
                self.assertEqual(100.0 - w.mv.vars["te_pa_fv"], hovered)
                self.assertEqual(run.saved["te_pa_lc_rq_paid"], hovered)
                self.assertEqual(w.states[state].vars[st("str")], 10.0)
                prices[state] = hovered
        # the three differ where the site differs: the harsh town's site is 0, as the most populous state's
        self.assertEqual(prices["A"], prices["C"])
        self.assertGreater(prices["B"], prices["A"])

    def test_the_lines_container_hides_with_no_line(self):
        # the second review's I: on our state with no organization to ask, the container draws nothing, not an empty
        # gap at the card's foot
        lc_gui = block(STATE_GUI, "type te_state_pa_lc")
        vis = re.search(r'visible = "(\[.*?\])"', lc_gui).group(1)

        def shown(any_org, observer=False, ours=True):
            e = vis.strip("[]").replace("GetMetaPlayer.IsObserver", str(observer))
            e = e.replace("ObjectsEqual( State.GetOwner, GetPlayer.Self )", str(ours))
            e = e.replace(f"GetScriptedGui('te_pa_lc_rq_any_sgui').IsShown( {ANY_ARGS} )", str(any_org))
            e = e.replace("And(", "all_(").replace("Or(", "any_(").replace("Not(", "not_(")
            self.assertRegex(e, r"^[\w(), ]*$")
            return eval(e, {"all_": lambda *a: all(a), "any_": lambda *a: any(a), "not_": lambda a: not a,
                            "True": True, "False": False})

        self.assertFalse(shown(False))
        self.assertTrue(shown(True))
        self.assertFalse(shown(True, observer=True))
        self.assertFalse(shown(True, ours=False))

    def test_the_card_is_shown_for_the_line_alone(self):
        # the interface review's E (M9): the state card shows on our state for the request's line even with no holding
        card = block(STATE_GUI, "type te_state_pa_card")
        vis = re.search(r'visible = "(\[.*?\])"', card).group(1)
        self.assertIn(f"GetScriptedGui('te_pa_lc_rq_any_sgui').IsShown( {ANY_ARGS} )", vis)

    def test_the_hover_prices_the_organization_of_the_row(self):
        w = world()
        for s, pop in (("A", 2000.0), ("B", 100.0), ("C", 1000.0)):
            w.states[s].vars["_pop"] = pop
        w.mv.vars.update({"te_pa_mil": 20.0, "te_pa_fv": 60.0})
        run = runner(w)
        asked(run, w, "B", w.mv)
        self.assertEqual(run.value("te_pa_lc_rq_price_c", w.home), 28.0)
        self.assertEqual(run.value("te_pa_lc_rq_fv_c", w.home), 60.0)
        del run.saved["te_pa_row"]
        self.assertEqual(run.value("te_pa_lc_rq_price_c", w.home), 0.0)

    def test_the_line_and_its_hover(self):
        lc_gui = block(STATE_GUI, "type te_state_pa_lc")
        self.assertIn("ObjectsEqual( State.GetOwner, GetPlayer.Self )", lc_gui)
        self.assertIn("Not( GetMetaPlayer.IsObserver )", lc_gui)
        self.assertIn("max_update_rate = 10", lc_gui)
        # folded under its own header near the card's head (owner's brief, 2026-12-13)
        self.assertIn("te_state_pa_lc_section = {}", flat(block(STATE_GUI, "type te_state_pa_card")))
        self.assertIn("te_state_pa_lc = {}", flat(block(STATE_GUI, "type te_state_pa_lc_section")))
        line = block(STATE_GUI, "type te_state_pa_lc_line")
        self.assertEqual([int(n) for n in re.findall(r"size = \{ (\d+) 28 \}", line)], [28, 6, 236, 4])
        self.assertEqual(28 + 6 + 236 + 4 + 236, 510)
        # the line names its organization, and its hover the movement, so two leagues can be told apart
        self.assertIn("PoliticalMovement.GetTexture", line)
        strings = loc()
        self.assertIn("te_pa_org_name_c", strings["te_state_pa_lc_who"])
        self.assertIn("GetPoliticalMovement.GetNameNoFormatting", strings["te_state_pa_lc_who_tt"])
        tt = strings["te_state_pa_lc_btn_tt"]
        self.assertIn("IsValidTooltip(", tt)
        self.assertIn("ExecuteTooltip(", tt)
        self.assertEqual(tt.count(ROW_ARGS), 2)
        sgui = flat(block(SGUIS, "te_pa_lc_rq_sgui"))
        self.assertIn("custom_tooltip = te_pa_lc_rq_pay_c_tt", sgui)
        self.assertIn("te_pa_lc_rq_price_c", strings["te_pa_lc_rq_pay_c_tt"])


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

    def test_the_hover_tells_a_local_from_a_firm(self):
        # the interface review's E (M8): the Concessions map's hover, run in the model on a state of the viewer's with
        # a local only, a firm's seat only, and both
        maps = flat(code(read(JMAP)))
        branches = re.findall(r"limit = \{ te_jmap_selector = 92 (te_jmap_pa_home = yes[^{}]*)\} "
                              r"custom_tooltip_no_bullet = (\w+) ", maps)
        self.assertEqual([k for _c, k in branches], ["te_jmap_tt_pa_local", "te_jmap_tt_pa_home_local",
                                                     "te_jmap_tt_pa_home"])
        for name, local, seat, want in (("a local only", True, False, "te_jmap_tt_pa_local"),
                                        ("a firm's seat only", False, True, "te_jmap_tt_pa_home"),
                                        ("both", True, True, "te_jmap_tt_pa_home_local")):
            with self.subTest(case=name):
                w = world()
                if local:
                    w.local("A", 30)
                if seat:
                    w.states["A"].vars["te_pa_st_seat"] = 1.0
                run = runner(w)
                w.glob.vars["te_jmap_viewer"] = w.home
                got = next(k for conds, k in branches
                           if run.cond(hr.parse_block(hr.tokenize(conds))[0], w.states["A"]))
                self.assertEqual(got, want)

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
