"""Step 2 of the holding requests (docs/superpowers/specs/2026-12-04-pa-holding-requests-design.md § 8): a firm's
town, foundation and laboratory as records (common/scripted_effects/te_pa_hh_effects.txt), with the count still 1.

The script is run, not read: a small interpreter executes the mod's own scripted effects, triggers and script values in
file order on a model firm, its country and four states. Engine effects it does not model (modifiers, the ledger, the
generated effects) are logged, not run, and a script value or trigger it cannot evaluate is a stub, a fixed function of
its name and of the firm's figures at the time. Two firms start from the same figures: one steps through quarters as
main did (each kind's quarter called directly: OLD_CALLS, the lines main's te_pa_trust_quarter, te_pa_tech_firm_quarter
and te_pa_workforce_firm_quarter held), the other through the records' walk the callers hold now. Every figure of the
firm, its country, its states and the world, and every logged engine call, must match after each quarter, with the
same outside changes made to both between quarters (an exposure's taint, Stage A's move of the town, the laboratory's
state lost, the town turned mild). The records' own bookkeeping (BOOKKEEPING) is left out of the comparison and held
to its rules instead: one live record a kind held, on the firm's list, its country's rows and the global index, its
fields the firm's.

TE_HH_ROOT points the test at another copy of the tree: the mutation checks in the PR's scratch run it on mutated
copies (a field not saved back, the migration dropping the harsh flag, the clear leaving a record) and need it to fail.
"""

import copy
import hashlib
import os
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from test_batch_investment import parse_block, substitute, tokenize  # noqa: E402

ROOT = Path(os.environ.get("TE_HH_ROOT", HERE))
HH = "common/scripted_effects/te_pa_hh_effects.txt"
KINDS = ("found", "lab", "town")          # the quarter's order: te_pa_trust_quarter, te_pa_tech_, te_pa_workforce_
CALLERS = {"found": ("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_trust_quarter"),
           "lab": ("common/scripted_effects/te_pa_tech_effects.txt", "te_pa_tech_firm_quarter"),
           "town": ("common/scripted_effects/te_pa_workforce_effects.txt", "te_pa_workforce_firm_quarter")}
# The frozen fixture: what each caller held on main before step 2, in place of its te_pa_hh_quarter line.
OLD_CALLS = {"found": "te_pa_found_quarter = yes", "lab": "te_pa_lab_quarter = yes", "town": "te_pa_town_quarter = yes"}
NEW_CALLS = {h: f"te_pa_hh_quarter = {{ H = {h} }}" for h in KINDS}
# Run as logged calls, not executed: the generated effects, the ledger and the debug lines.
OPAQUE = ("te_pa_gen_", "te_pa_ledger_", "te_pa_debug_")
BOOKKEEPING = re.compile(r"^te_pa_hh_|^te_pa_(found|town|lab)_(rec|n)$")
FIELDS = {"found": {"te_pa_found": "te_pa_hh_s", "te_pa_found_state": "te_pa_hh_state"},
          "town": {"te_pa_town": "te_pa_hh_s", "te_pa_town_state": "te_pa_hh_state",
                   "te_pa_town_harsh": "te_pa_hh_harsh", "te_pa_town_harsh_q": "te_pa_hh_harsh_q",
                   "te_pa_town_welfare_n": "te_pa_hh_welfare_n", "te_pa_town_emp": "te_pa_hh_emp"},
          "lab": {"te_pa_lab": "te_pa_hh_s", "te_pa_lab_state": "te_pa_hh_state", "te_pa_lab_mark": "te_pa_hh_mark"}}
for _h in KINDS:
    FIELDS[_h].update({f"te_pa_{_h}_{f}": f"te_pa_hh_{f}" for f in ("ceil", "price", "upk", "st", "q0", "dy")})
TERMS = {"found": ("base", "posture", "patern", "literacy", "held"),
         "town": ("base", "posture", "employ", "law", "held", "rivals"),
         "lab": ("base", "posture", "mos", "strict", "noedge", "held", "rivals")}
for _h, _ts in TERMS.items():
    FIELDS[_h].update({f"te_pa_ct_{_h}_{t}": f"te_pa_hh_ct_{t}" for t in _ts})


def items_of(path):
    tokens = tokenize((ROOT / path).read_text(encoding="utf-8-sig"))
    items, _pos = parse_block(tokens)
    return items


def defs(folder):
    out = {}
    for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
        for key, _op, value in items_of(path.relative_to(ROOT)):
            if isinstance(value, list):
                out[key] = value
    return out


def block_text(path, name):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    start = text.index(f"\n{name} = {{") + 1
    return text[start:text.index("\n}\n", start) + 2]


class Obj:
    """A scope: a company, country, state, container or the world (global variables)."""
    _n = 0

    def __init__(self, kind, name, owner=None, tags=()):
        Obj._n += 1
        self.kind, self.name, self.owner, self.tags = kind, name, owner, set(tags)
        self.vars, self.lists, self.alive, self.uid = {}, {}, True, Obj._n

    def __repr__(self):
        return f"<{self.kind} {self.name}>"


class Unsupported(Exception):
    pass


class Run:
    def __init__(self, world, effects, triggers, values):
        self.w, self.effects, self.triggers, self.values = world, effects, triggers, values
        self.saved, self.temp, self.log, self.depth = {}, {}, [], 0

    # -- scopes and values ------------------------------------------------------------------------------------------
    def resolve(self, ref, scope):
        cur = scope
        for seg in ref.split("."):
            if cur is None:
                return None
            if seg.startswith("scope:"):
                cur = self.saved.get(seg[6:])
            elif seg.startswith("var:"):
                cur = cur.vars.get(seg[4:]) if isinstance(cur, Obj) else None
            elif seg.startswith("global_var:"):
                cur = self.w.glob.vars.get(seg[11:])
            elif seg == "owner":
                cur = cur.owner if isinstance(cur, Obj) else None
            elif seg == "this":
                pass
            else:
                return None
        if isinstance(cur, Obj) and not cur.alive:
            return None
        return cur

    def stub(self, name, scope):
        firm = self.w.firm
        figures = sorted((k, self.show(v)) for k, v in firm.vars.items() if not BOOKKEEPING.match(k))
        own = sorted((k, self.show(v)) for k, v in scope.vars.items()) if isinstance(scope, Obj) and scope is not firm \
            and scope.kind != "container" else []
        digest = hashlib.sha1(repr((name, getattr(scope, "name", None), figures, own)).encode()).hexdigest()
        return round(int(digest[:8], 16) % 10000 / 100, 2)

    @staticmethod
    def show(v):
        return v.name if isinstance(v, Obj) else v

    def value(self, raw, scope):
        if isinstance(raw, list):
            return self.inline(raw, scope)
        if re.fullmatch(r"-?\d+(\.\d+)?", raw):
            return float(raw)
        if raw in ("yes", "no"):
            return raw
        if raw == "te_history_month_index":
            return float(self.w.month)
        if raw.startswith(("scope:", "var:", "global_var:", "owner", "this")):
            return self.resolve(raw, scope)
        if raw in self.values:
            try:
                return self.inline(self.values[raw], scope)
            except Unsupported:
                return self.stub(raw, scope)
        return self.stub(raw, scope)

    def num(self, raw, scope):
        v = self.value(raw, scope)
        if not isinstance(v, (int, float)):
            raise Unsupported(raw)
        return v

    def inline(self, items, scope):
        acc, chain = 0.0, None
        for key, _op, val in items:
            if key in ("if", "else_if", "else"):
                if key == "if":
                    chain = False
                if key != "if" and chain:
                    continue
                lim = next((v for k, _o, v in val if k == "limit"), [])
                if key == "else" or self.cond(lim, scope):
                    chain = True
                    acc = self.apply_ops(acc, [x for x in val if x[0] != "limit"], scope)
                continue
            acc = self.apply_ops(acc, [(key, _op, val)], scope)
        return round(acc, 6)

    def apply_ops(self, acc, ops, scope):
        for key, _op, val in ops:
            if key in ("if", "else_if", "else"):
                return self.inline_with(acc, ops, scope)
            if key == "value":
                acc = self.num(val, scope)
            elif key == "add":
                acc += self.num(val, scope)
            elif key == "subtract":
                acc -= self.num(val, scope)
            elif key == "multiply":
                acc *= self.num(val, scope)
            elif key == "divide":
                d = self.num(val, scope)
                acc = acc / d if d else 0.0
            elif key == "min":
                acc = max(acc, self.num(val, scope))
            elif key == "max":
                acc = min(acc, self.num(val, scope))
            elif key in ("desc", "format"):
                continue
            else:
                raise Unsupported(key)
        return acc

    def inline_with(self, acc, ops, scope):
        chain = None
        for key, op, val in ops:
            if key in ("if", "else_if", "else"):
                if key == "if":
                    chain = False
                if key != "if" and chain:
                    continue
                lim = next((v for k, _o, v in val if k == "limit"), [])
                if key == "else" or self.cond(lim, scope):
                    chain = True
                    acc = self.apply_ops(acc, [x for x in val if x[0] != "limit"], scope)
            else:
                acc = self.apply_ops(acc, [(key, op, val)], scope)
        return acc

    # -- triggers ---------------------------------------------------------------------------------------------------
    def cond(self, items, scope):
        return all(self.one(k, op, v, scope) for k, op, v in items)

    def list_of(self, block, scope, global_=False):
        fields = {k: v for k, _o, v in block if not isinstance(v, list)}
        if "variable" in fields:
            src = self.w.glob if global_ else scope
            return list(src.lists.get(fields["variable"], [])), fields
        if "list" in fields:
            return list(self.temp.get(fields["list"], [])), fields
        raise Unsupported("list")

    def one(self, key, op, val, scope):
        if key in ("AND",):
            return self.cond(val, scope)
        if key == "OR":
            return any(self.one(k, o, v, scope) for k, o, v in val)
        if key == "NOT":
            return not self.cond(val, scope)
        if key == "NOR":
            return not any(self.one(k, o, v, scope) for k, o, v in val)
        if key == "always":
            return val == "yes"
        if key == "custom_tooltip":
            return self.cond([x for x in val if x[0] != "text"], scope) if isinstance(val, list) else True
        if key == "has_variable":
            return val in scope.vars
        if key == "has_variable_list":
            return bool(scope.lists.get(val))
        if key == "has_global_variable":
            return val in self.w.glob.vars
        if key == "has_global_variable_list":
            return bool(self.w.glob.lists.get(val))
        if key == "has_tag":
            return val in scope.tags
        if key == "exists":
            return self.resolve(val, scope) is not None
        if key in ("is_target_in_variable_list", "is_target_in_global_variable_list"):
            f = {k: v for k, _o, v in val}
            src = self.w.glob if "global" in key else scope
            return self.resolve(f["target"], scope) in src.lists.get(f["name"], [])
        if key in ("any_in_list", "any_in_global_list"):
            got, _f = self.list_of(val, scope, "global" in key)
            rest = [x for x in val if x[0] not in ("variable", "list")]
            return any(self.cond(rest, o) for o in got if o.alive)
        if key in self.triggers and op == "=":
            if isinstance(val, list):
                body = substitute(self.triggers[key], {k: v for k, _o, v in val})
                return self.cond(body, scope)
            return self.cond(self.triggers[key], scope) == (val == "yes")
        if isinstance(val, list) and (key.startswith(("scope:", "var:", "owner")) or key == "this"):
            target = self.resolve(key, scope)
            return target is not None and self.cond(val, target)
        if op in ("<", ">", "<=", ">=", "!=", "?=", "=") and not isinstance(val, list):
            lhs = self.value(key, scope)
            rhs = self.value(val, scope)
            if op == "?=":
                return lhs is not None and lhs == rhs
            if isinstance(lhs, Obj) or isinstance(rhs, Obj):
                return (lhs is rhs) if op == "=" else (lhs is not rhs)
            if lhs is None or rhs is None or isinstance(lhs, str) or isinstance(rhs, str):
                return False
            return {"<": lhs < rhs, ">": lhs > rhs, "<=": lhs <= rhs, ">=": lhs >= rhs, "!=": lhs != rhs,
                    "=": lhs == rhs}[op]
        return self.stub(f"trigger:{key}:{val!r}", scope) >= 50

    # -- effects ----------------------------------------------------------------------------------------------------
    def run(self, text_or_items, scope):
        items = text_or_items if isinstance(text_or_items, list) else parse_block(tokenize(text_or_items))[0]
        self.effect(items, scope)

    def effect(self, items, scope):
        chain = None
        for key, op, val in items:
            if key == "if":
                chain = self.branch(val, scope)
            elif key == "else_if":
                if not chain:
                    chain = self.branch(val, scope)
            elif key == "else":
                if not chain:
                    self.effect(val, scope)
                chain = True
            else:
                chain = None
                self.do(key, op, val, scope)

    def branch(self, val, scope):
        lim = next((v for k, _o, v in val if k == "limit"), [])
        if self.cond(lim, scope):
            self.effect([x for x in val if x[0] != "limit"], scope)
            return True
        return False

    def fields(self, val):
        return {k: v for k, _o, v in val} if isinstance(val, list) else {}

    def do(self, key, op, val, scope):
        f = self.fields(val)
        if key in ("limit", "text"):
            return
        if key == "hidden_effect":
            return self.effect(val, scope)
        if key == "custom_tooltip":
            if isinstance(val, list):
                self.effect([x for x in val if x[0] != "text"], scope)
            return
        if key == "set_variable":
            if isinstance(val, list):
                v = self.value(f["value"], scope) if "value" in f else 1.0
                if isinstance(v, float):
                    v = round(v, 6)
                scope.vars[f["name"]] = v
            else:
                scope.vars[val] = 1.0
            return
        if key == "change_variable":
            cur = scope.vars.get(f["name"], 0.0)
            for k, _o, v in val:
                if k != "name":
                    cur = self.apply_ops(cur, [(k, "=", v)], scope)
            scope.vars[f["name"]] = round(cur, 6)
            return
        if key == "remove_variable":
            scope.vars.pop(val, None)
            return
        if key == "set_global_variable":
            self.w.glob.vars[f["name"]] = self.value(f["value"], scope)
            return
        if key == "clear_variable_list":
            scope.lists.pop(val, None)
            return
        if key in ("add_to_variable_list", "add_to_global_variable_list"):
            src = self.w.glob if "global" in key else scope
            src.lists.setdefault(f["name"], []).append(self.resolve(f["target"], scope))
            return
        if key in ("remove_list_variable", "remove_list_global_variable"):
            src = self.w.glob if "global" in key else scope
            target = self.resolve(f["target"], scope)
            src.lists[f["name"]] = [o for o in src.lists.get(f["name"], []) if o is not target]
            return
        if key == "add_to_temporary_list":
            self.temp.setdefault(val, []).append(scope)
            return
        if key == "save_scope_as":
            self.saved[val] = scope
            return
        if key == "clear_saved_scope":
            self.saved.pop(val, None)
            return
        if key == "create_container":
            parent = self.resolve(f["parent"], scope)
            tags = [k for k, _o, _v in f["tags"]]
            made = Obj("container", f"rec{Obj._n + 1}", owner=None, tags=tags)
            made.parent = parent
            self.w.containers.append(made)
            if "save_scope_as" in f:
                self.saved[f["save_scope_as"]] = made
            return
        if key == "destroy_container":
            scope.alive = False
            return
        if key == "every_company":
            lim = next((v for k, _o, v in val if k == "limit"), [])
            for o in [self.w.firm]:
                if self.cond(lim, o):
                    self.effect([x for x in val if x[0] != "limit"], o)
            return
        if key == "while":
            body = [x for x in val if x[0] not in ("limit", "count")]
            lim = next((v for k, _o, v in val if k == "limit"), None)
            n = int(self.num(f["count"], scope)) if "count" in f else 1000
            for _ in range(min(n, 200)):
                if lim is not None and not self.cond(lim, scope):
                    break
                self.effect(body, scope)
            return
        if key in ("every_in_list", "every_in_global_list", "ordered_in_list"):
            got, fl = self.list_of(val, scope, "global" in key)
            lim = next((v for k, _o, v in val if k == "limit"), [])
            body = [x for x in val if x[0] not in ("variable", "list", "limit", "order_by", "position", "max",
                                                  "min", "check_range_bounds")]
            got = [o for o in got if isinstance(o, Obj) and o.alive and self.cond(lim, o)]
            if key == "ordered_in_list":
                got = sorted(got, key=lambda o: -self.num(fl["order_by"], o))
                pos = int(fl.get("position", "0"))
                got = got[pos:pos + 1]
            for o in got:
                self.effect(body, o)
            return
        if isinstance(val, list) and (key.startswith(("scope:", "var:", "owner")) or key == "this"):
            target = self.resolve(key, scope)
            if target is not None:
                self.effect(val, target)
            elif op == "=":
                self.log.append(("unresolved", key, scope.name))
            return
        if key.startswith(OPAQUE) or key not in self.effects:
            self.log.append((key, repr(val), getattr(scope, "name", None)))
            return
        params = {k: v for k, _o, v in val} if isinstance(val, list) else {}
        self.depth += 1
        if self.depth > 60:
            raise RecursionError(key)
        try:
            self.effect(substitute(self.effects[key], params), scope)
        finally:
            self.depth -= 1


class World:
    def __init__(self):
        self.glob = Obj("world", "world")
        self.home = Obj("country", "HOM")
        self.abroad = Obj("country", "FOR")
        self.states = {n: Obj("state", n, owner=self.home) for n in ("A", "B", "C")}
        self.states["D"] = Obj("state", "D", owner=self.abroad)
        self.firm = Obj("company", "F", owner=self.home)
        self.containers = []
        self.month = 2400

    def old_figures(self):
        """A firm on a save from before step 2: one of each holding on its own variables, every figure set."""
        f = self.firm.vars
        f.update({"te_pa_init": 1.0, "te_pa_funds": 900000.0, "te_pa_conn": 60.0, "te_pa_goal": 4.0, "te_pa_stand": 55.0,
                  "te_pa_found": 42.0, "te_pa_found_state": self.states["A"], "te_pa_town": 35.0,
                  "te_pa_town_state": self.states["B"], "te_pa_town_harsh": 1.0, "te_pa_town_harsh_q": 3.0,
                  "te_pa_town_welfare_n": 1.0, "te_pa_town_emp": 0.4, "te_pa_lab": 58.0,
                  "te_pa_lab_state": self.states["A"], "te_pa_lab_mark": 1.0, "te_pa_lab_tp": 0.1,
                  "te_pa_lab_mult": 1.2})
        for h, s in (("found", 42.0), ("town", 35.0), ("lab", 58.0)):
            f.update({f"te_pa_{h}_ceil": s + 10, f"te_pa_{h}_price": 7.0, f"te_pa_{h}_upk": 2.5,
                      f"te_pa_{h}_st": 0.0, f"te_pa_{h}_dy": 1.5})
            for t in TERMS[h]:
                f[f"te_pa_ct_{h}_{t}"] = 3.0
        self.firm.lists["te_pa_found_states"] = [self.states["A"]]
        return self

    def objects(self):
        return [self.glob, self.home, self.abroad, self.firm, *self.states.values()]

    def snapshot(self):
        """Every figure outside the records' bookkeeping, objects by name."""
        def clean(o):
            vs = {k: Run.show(v) for k, v in o.vars.items() if not BOOKKEEPING.match(k)}
            ls = {k: [Run.show(x) for x in v] for k, v in o.lists.items() if not BOOKKEEPING.match(k) and v}
            return vs, ls
        return {o.name: clean(o) for o in self.objects()}


SCRIPT = {}


def script():
    if not SCRIPT:
        SCRIPT["effects"] = defs("common/scripted_effects")
        SCRIPT["triggers"] = defs("common/scripted_triggers")
        SCRIPT["values"] = defs("common/script_values")
    return SCRIPT["effects"], SCRIPT["triggers"], SCRIPT["values"]


def runner(world):
    run = Run(world, *script())
    run.saved["te_pa_home"] = world.home
    return run


def outside_change(world, quarter):
    """The same change from outside the quarter, made to both firms between quarters."""
    f = world.firm.vars
    if quarter == 2 and f.get("te_pa_found", 0) > 0:                      # an exposure's taint halves the foundation
        f["te_pa_found"] = round(f["te_pa_found"] / 2, 6)
    if quarter == 3 and "te_pa_town_state" in f:                           # Stage A's move: the town to state C
        f["te_pa_town_state"] = world.states["C"]
    if quarter == 4:                                                      # the town turned mild
        f.pop("te_pa_town_harsh", None)
    if quarter == 5 and "te_pa_lab_state" in f:                           # the laboratory's state lost abroad
        f["te_pa_lab_state"] = world.states["D"]


def quarter(world, run, *, records, after_walk=None):
    world.month += 3
    run.saved["te_pa_home"] = world.home
    run.run("te_pa_strength_quarter_start = yes", world.firm)
    world.firm.vars["te_pa_st_budget"] = 90000.0     # the model firm has no income, so the quarter's budget is given
    for h in KINDS:
        run.run(NEW_CALLS[h] if records else OLD_CALLS[h], world.firm)
    if after_walk:
        after_walk(world)           # mid-quarter, while the step's te_pa_<h>_q0 stands for the trend to read
    run.run("te_pa_strength_buy_quarter = yes", world.firm)
    if records:
        for h in ("found", "town", "lab"):          # te_pa_row_sync's three syncs at the quarter's end
            run.run(f"te_pa_hh_sync = {{ H = {h} }}", world.firm)


def live(world, kind=None):
    return [c for c in world.containers if c.alive and (kind is None or f"te_pa_hh_{kind}" in c.tags)]


class RecordsTest(unittest.TestCase):
    QUARTERS = 7

    def check_records(self, world):
        firm = world.firm
        listed = firm.lists.get("te_pa_hh_list", [])
        for o in (firm, world.home, world.glob):
            for name, lst in o.lists.items():
                self.assertTrue(all(isinstance(x, Obj) and x.alive for x in lst), f"a dead entry on {o.name}.{name}")
        for h in ("found", "town", "lab"):
            held = firm.vars.get(f"te_pa_{h}", 0) > 0 and f"te_pa_{h}_state" in firm.vars
            recs = live(world, h)
            with self.subTest(kind=h, month=world.month):
                self.assertEqual(len(recs), 1 if held else 0)
                self.assertEqual(firm.vars.get(f"te_pa_{h}_n"), float(len(recs)))
                if not held:
                    self.assertNotIn(f"te_pa_{h}_rec", firm.vars)
                    continue
                rec = recs[0]
                self.assertIs(firm.vars[f"te_pa_{h}_rec"], rec)
                self.assertIs(rec.parent, firm.vars[f"te_pa_{h}_state"])
                self.assertIs(rec.vars["te_pa_hh_firm"], firm)
                self.assertIn(rec, listed)
                self.assertIn(rec, world.home.lists.get("te_pa_hh_rows", []))
                self.assertIn(rec, world.glob.lists.get("te_pa_hh_all", []))
                for f_name, r_name in FIELDS[h].items():
                    self.assertEqual(Run.show(rec.vars.get(r_name)), Run.show(firm.vars.get(f_name)), r_name)
                self.assertEqual(rec.vars["te_pa_r_" + h], firm.vars[f"te_pa_{h}"])
        self.assertEqual(len(live(world)), len(listed))

    def test_a_record_steps_as_the_holding_did(self):
        old, new = World().old_figures(), World().old_figures()
        run_old, run_new = runner(old), runner(new)
        for q in range(1, self.QUARTERS + 1):
            outside_change(old, q)
            outside_change(new, q)
            quarter(old, run_old, records=False)
            quarter(new, run_new, records=True, after_walk=self.check_records)
            with self.subTest(quarter=q):
                self.assertEqual(new.snapshot(), old.snapshot())
                self.assertEqual(run_new.log, run_old.log)
                self.check_records(new)
        # the scenario reached what it means to test: the move made a second town record and ended the first, the
        # laboratory ended abroad, and something stayed held to the end
        self.assertGreaterEqual(len([c for c in new.containers if "te_pa_hh_town" in c.tags]), 2)
        self.assertEqual(live(new, "lab"), [])
        self.assertTrue(live(new), "no record outlived the quarters: the scenario tests nothing at the end")

    def test_the_callers_hold_the_walk_where_main_held_the_quarter(self):
        for h, (path, name) in CALLERS.items():
            with self.subTest(kind=h):
                body = block_text(path, name)
                self.assertIn(NEW_CALLS[h], body)
                self.assertNotIn(OLD_CALLS[h], body)
                self.assertIn(OLD_CALLS[h], block_text(HH, f"te_pa_hh_q_{h}"))
        self.assertIn("te_pa_strength_step = { H = found }", block_text(
            "common/scripted_effects/te_pa_trust_effects.txt", "te_pa_found_quarter"))

    def test_the_migration_keeps_every_figure_and_runs_once(self):
        world = World().old_figures()
        before = copy.deepcopy(world.snapshot())
        figures = {k: Run.show(v) for k, v in world.firm.vars.items()}
        run = runner(world)
        for h in ("found", "town", "lab"):
            run.run(f"te_pa_hh_sync = {{ H = {h} }}", world.firm)
        self.assertEqual(world.snapshot(), before, "the migration changed a figure")
        for h in ("found", "town", "lab"):
            (rec,) = live(world, h)
            for f_name, r_name in FIELDS[h].items():
                with self.subTest(field=f_name):
                    self.assertEqual(Run.show(rec.vars.get(r_name)), figures.get(f_name))
        self.assertEqual(live(world, "town")[0].vars["te_pa_hh_harsh"], 1.0)
        self.check_records(world)

        def everything():
            recs = {c.name: (c.alive, sorted(c.tags), {k: Run.show(v) for k, v in c.vars.items()})
                    for c in world.containers}
            lists = {o.name: {k: [Run.show(x) for x in v] for k, v in o.lists.items()} for o in world.objects()}
            return world.snapshot(), recs, lists, {k: Run.show(v) for k, v in world.firm.vars.items()}
        once = copy.deepcopy(everything())
        for h in ("found", "town", "lab"):
            run.run(f"te_pa_hh_sync = {{ H = {h} }}", world.firm)
        self.assertEqual(everything(), once, "a second run changed something")

    def test_the_monthly_pulse_migrates_every_firm_once_a_country(self):
        world = World().old_figures()
        run = runner(world)
        before = copy.deepcopy(world.snapshot())
        run.run("te_pa_hh_migrate = yes", world.home)
        self.assertEqual(len(live(world)), 3)
        self.check_records(world)
        self.assertEqual(world.snapshot(), before)
        made = list(world.containers)
        run.run("te_pa_hh_migrate = yes", world.home)
        self.assertEqual(world.containers, made, "a second pulse made records again")
        self.assertIn("te_pa_hh_migrate = yes",
                      block_text("common/scripted_effects/te_pa_core_effects.txt", "te_pa_rows_check"))

    def test_the_clear_ends_every_record(self):
        world = World().old_figures()
        run = runner(world)
        quarter(world, run, records=True)
        self.assertTrue(live(world))
        run.run("te_pa_hh_clear = yes", world.firm)
        self.assertEqual(live(world), [])
        for o in (world.firm, world.home, world.glob):
            self.assertFalse(any(o.lists.get(n) for n in ("te_pa_hh_list", "te_pa_hh_rows", "te_pa_hh_all",
                                                         "te_pa_hh_walk")), o.name)
        self.assertFalse([k for k in world.firm.vars if re.match(r"te_pa_(found|town|lab)_(rec|n)$", k)])
        self.assertIn("te_pa_hh_clear = yes",
                      block_text("common/scripted_effects/te_pa_core_effects.txt", "te_pa_clear_firm"))

    def test_the_teardown_keeps_the_records_and_a_lost_list_is_rebuilt(self):
        world = World().old_figures()
        run = runner(world)
        quarter(world, run, records=True)
        recs = live(world)
        run.run("te_pa_hh_teardown = yes", world.home)
        self.assertEqual(live(world), recs, "the teardown ended a record")
        self.assertFalse(world.home.lists.get("te_pa_hh_rows"))
        self.assertIn("te_pa_hh_teardown = yes",
                      block_text("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown"))
        # a revolution's winner inherits no lists: the firm's and the country's come back at the next sync
        world.firm.lists.pop("te_pa_hh_list", None)
        for h in ("found", "town", "lab"):
            run.run(f"te_pa_hh_sync = {{ H = {h} }}", world.firm)
        self.assertEqual(live(world), recs)
        self.check_records(world)

    def test_the_yearly_sweep_ends_a_record_no_firm_holds(self):
        world = World().old_figures()
        run = runner(world)
        quarter(world, run, records=True)
        (town,) = live(world, "town")
        world.firm.vars.pop("te_pa_town_rec")
        run.run("te_pa_hh_sweep = yes", world.glob)
        self.assertFalse(town.alive)
        self.assertNotIn(town, world.firm.lists.get("te_pa_hh_list", []))
        self.assertEqual(len(live(world)), 2)


if __name__ == "__main__":
    unittest.main()
