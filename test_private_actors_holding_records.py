"""Step 2 of the holding requests (docs/superpowers/specs/2026-12-04-pa-holding-requests-design.md § 8): a firm's
town, foundation and laboratory as records (common/scripted_effects/te_pa_rec_effects.txt), with the count still 1.

The script is run, not read: a small interpreter executes the mod's own scripted effects, triggers and script values in
file order on a model firm, its country and four states. Engine effects it does not model (modifiers, the ledger, the
generated effects) are logged, not run, and a script value or trigger it cannot evaluate is a stub, a fixed function of
its name and of the firm's figures at the time. Two firms start from the same figures: one steps through quarters as
main did (each kind's quarter called directly: OLD_CALLS, the lines main's te_pa_trust_quarter, te_pa_tech_firm_quarter
and te_pa_workforce_firm_quarter held), the other through the records' walk the callers hold now. Every figure of the
firm, its country, its states and the world, and every logged engine call, must match after each quarter, with the
same outside changes made to both between quarters (an exposure's taint, bloodshed halving the town, the laboratory's
state lost, the town turned mild). The records' own bookkeeping (BOOKKEEPING) is left out of the comparison and held
to its rules instead: one live record a kind held, on the firm's list, its country's rows and the global index, its
fields the firm's, and its card's copy (te_pa_rec_show) what te_pa_row_sync's own lines write on the firm's row. A GUI
check (RecordRowsReadTest) holds every figure the three cards' record rows read, through their loc, script values and
scripted GUI, to a write of te_pa_rec_show.

Step 3a (SeveralRecordsTest): a firm with two records of a kind. Each outside writer walks them (buying weakest first,
the trend, the taint, relief's scaling, bloodshed, retrenchment one a step) or takes the one its caller names (Break the
Town); the firm-level work of a kind's quarter (the laboratory's modifier, the town's Connection) runs once; the
laboratories' multiplier is the strongest's and half of the rest's, held to its cap; a lost list comes back whole.

TE_HH_ROOT points the test at another copy of the tree: the mutation checks in the PR's scratch run it on mutated
copies (a field not saved back, the migration dropping the harsh flag, the clear leaving a record, a figure of the
card's copy not written) and need it to fail.
"""

import collections
import copy
import hashlib
import math
import os
import re
import sys
import unittest
from pathlib import Path
from gui_test_helpers import pa_gui

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from test_batch_investment import parse_block, substitute, tokenize  # noqa: E402

ROOT = Path(os.environ.get("TE_HH_ROOT", HERE))
HH = "common/scripted_effects/te_pa_rec_effects.txt"
KINDS = ("found", "lab", "town")          # the quarter's order: te_pa_trust_quarter, te_pa_tech_, te_pa_workforce_
CALLERS = {"found": ("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter"),
           "lab": ("common/scripted_effects/te_pa_tech_effects.txt", "te_pa_tech_firm_quarter"),
           "town": ("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter")}
# The frozen fixture: what each caller held on main before step 2, in place of its te_pa_rec_quarter line.
OLD_CALLS = {"found": "te_pa_rec_q_found = yes", "lab": "te_pa_lab_quarter = yes", "town": "te_pa_town_quarter = yes"}
NEW_CALLS = {h: f"te_pa_rec_quarter = {{ H = {h} }}" for h in KINDS}
# Run as logged calls, not executed: the generated effects, the ledger and the debug lines.
OPAQUE = ("te_pa_gen_", "te_pa_ledger_", "te_pa_debug_")
# The records' own names, left out of the comparison with main (te_pa_rec_ is theirs alone, so Hold by type's counts,
# te_pa_hh_<building type>, are compared with the rest).
BOOKKEEPING = re.compile(r"^te_pa_rec_|^te_pa_(found|town|lab)_(rec|n)$")
FIELDS = {"found": {"te_pa_found": "te_pa_rec_s", "te_pa_found_state": "te_pa_rec_state"},
          "town": {"te_pa_town": "te_pa_rec_s", "te_pa_town_state": "te_pa_rec_state",
                   "te_pa_town_harsh": "te_pa_rec_harsh", "te_pa_town_harsh_q": "te_pa_rec_harsh_q",
                   "te_pa_town_welfare_n": "te_pa_rec_welfare_n", "te_pa_town_emp": "te_pa_rec_emp"},
          "lab": {"te_pa_lab": "te_pa_rec_s", "te_pa_lab_state": "te_pa_rec_state", "te_pa_lab_mark": "te_pa_rec_mark"}}
# step 3: retrenchment's mark on one of several records it cuts one a step (te_pa_retrench_cut_rec)
FIELDS["found"]["te_pa_found_cut"] = "te_pa_rec_cut"
FIELDS["lab"]["te_pa_lab_cut"] = "te_pa_rec_cut"
for _h in KINDS:
    FIELDS[_h].update({f"te_pa_{_h}_{f}": f"te_pa_rec_{f}" for f in ("ceil", "price", "upk", "st", "q0", "dy")})
TERMS = {"found": ("base", "posture", "patern", "literacy", "held"),
         "town": ("base", "posture", "employ", "law", "held", "rivals"),
         "lab": ("base", "posture", "mos", "strict", "noedge", "held", "rivals")}
for _h, _ts in TERMS.items():
    FIELDS[_h].update({f"te_pa_ct_{_h}_{t}": f"te_pa_rec_ct_{t}" for t in _ts})
# The card's copy on a record (te_pa_rec_show), under the firm row's names: each must equal what te_pa_row_sync writes
# on the firm's row, read by running the row sync's own lines for these names (firm_row_copy).
CARD = {h: [f"te_pa_r_{h}"] + [f"te_pa_r_{h}_{f}" for f in ("state", "ceil", "price", "upk", "st", "dy")]
        + [f"te_pa_r_ct_{h}_{t}" for t in TERMS[h]] + ["te_pa_r_firm"] for h in KINDS}
CARD["town"].append("te_pa_r_town_harsh")
CARD["lab"].append("te_pa_r_lab_tp")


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
            elif folder.endswith("script_values") and re.fullmatch(r"-?\d+(\.\d+)?", value):
                out[key] = [("value", "=", value)]          # a constant: te_pa_rec_lab_more = 0.5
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
        self.calls = collections.Counter()      # each scripted effect run, by name
        # How the engine treats the entry a list still holds for a record it removed (World.cull) is unread: skipped
        # by every iteration (False), or visited as a scope with no tag and no variable (True). Either way no effect
        # can name it (resolve gives None), and destroying it again is an error.
        self.visit_dead, self.errors = False, []
        self.on_call = None                     # a test's hook, run before each scripted effect: (name, params, scope)
        self.on_opaque = None                   # and before each logged one (a generated effect): (name, value, scope)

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
            elif key == "ceiling" and val == "yes":
                acc = float(math.ceil(round(acc, 9)))
            elif key == "floor" and val == "yes":
                acc = float(math.floor(round(acc, 9)))
            elif key in ("desc", "format"):
                continue
            elif key.startswith(("var:", "scope:")) and isinstance(val, list):
                # a scope change inside a value (var:te_pa_rec_firm ?= { add = ... }): its ops run on the same sum
                target = self.resolve(key, scope)
                if isinstance(target, Obj):
                    acc = self.apply_ops(acc, val, target)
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
            return any(self.cond(rest, o) for o in got if isinstance(o, Obj) and (o.alive or self.visit_dead))
        if key in self.triggers and op == "=":
            if isinstance(val, list):
                body = substitute(self.triggers[key], {k: v for k, _o, v in val})
                return self.cond(body, scope)
            return self.cond(self.triggers[key], scope) == (val == "yes")
        if op in ("<", ">", "<=", ">=") and isinstance(val, list):        # a comparison with an inline value
            lhs, rhs = self.value(key, scope), self.inline(val, scope)
            if not isinstance(lhs, (int, float)):
                return False
            return {"<": lhs < rhs, ">": lhs > rhs, "<=": lhs <= rhs, ">=": lhs >= rhs}[op]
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
        """A top-level effect: its temporary lists live until it ends, as the engine's do."""
        self.temp = {}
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
        if key in ("clear_variable_list", "clear_global_variable_list"):
            (self.w.glob if "global" in key else scope).lists.pop(val, None)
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
            if not scope.alive:
                self.errors.append(("destroy_container on a removed record", scope.name))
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
            got = [o for o in got if isinstance(o, Obj) and (o.alive or self.visit_dead) and self.cond(lim, o)]
            if key == "ordered_in_list":
                # highest first, stable on ties as the list stands; position, or min to max (check_range_bounds = no:
                # a range past the list's end walks what there is)
                got = sorted(got, key=lambda o: -self.num(fl["order_by"], o))
                if "position" in fl or "max" not in fl:
                    pos = int(self.num(fl.get("position", "0"), scope))
                    got = got[pos:pos + 1]
                else:
                    lo, hi = int(self.num(fl.get("min", "0"), scope)), int(self.num(fl["max"], scope))
                    got = got[lo:hi + 1]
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
            if self.on_opaque:
                self.on_opaque(key, val, scope)
            self.log.append((key, repr(val), getattr(scope, "name", None)))
            return
        params = {k: v for k, _o, v in val} if isinstance(val, list) else {}
        self.calls[key] += 1
        if self.on_call:
            self.on_call(key, params, scope)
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
        # its row, as te_pa_row_make leaves it: the record copies the row's te_pa_r_firm (Break the Town)
        self.row = Obj("container", "row", tags=("te_pa_row",))
        self.row.vars["te_pa_r_firm"] = self.firm
        f["te_pa_row"] = self.row
        return self

    def objects(self):
        return [self.glob, self.home, self.abroad, self.firm, *self.states.values()]

    @staticmethod
    def cull(obj):
        """The engine removes a record by itself (its state object gone: a split state merged after a conquest, rebels
        winning): it reads no tag and no variable, and the lists that held it keep a dead entry."""
        obj.alive, obj.tags, obj.vars = False, set(), {}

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


def row_lines():
    """te_pa_row_sync's own lines that write a name of CARD on the firm's row (its te_pa_r_firm, the copies of the
    three holdings' figures and their ceiling terms), in its order."""
    if "row_lines" not in SCRIPT:
        names = {n for ns in CARD.values() for n in ns}
        (_name, _op, body), = parse_block(tokenize(block_text("common/scripted_effects/te_pa_core_effects.txt",
                                                              "te_pa_row_sync")))[0]
        out = []

        def walk(items):
            for key, op, val in items:
                if not isinstance(val, list):
                    continue
                f = {k: v for k, _o, v in val}
                if key in ("te_pa_copy_from", "te_pa_copy_scope") and f.get("TO") in names:
                    out.append((key, op, val))
                elif key == "set_variable" and f.get("name") in names:
                    out.append((key, op, val))
                elif key == "te_pa_ct_row" and f.get("H") in KINDS:
                    out.append((key, op, val))
                else:
                    walk(val)
        walk(body)
        SCRIPT["row_lines"] = out
    return SCRIPT["row_lines"]


def firm_row_copy(world):
    """What te_pa_row_sync would write now on the firm's row for the names of CARD: its own lines run on a scratch row,
    with a run of their own, so the quarters' logs are untouched."""
    row = Obj("container", "row copy", tags=("te_pa_row",))
    run = Run(world, *script())
    run.saved["te_pa_sync_firm"] = world.firm
    run.effect(row_lines(), row)
    return row


def outside_change(world, quarter):
    """The same change from outside the quarter, made to both firms between quarters."""
    f = world.firm.vars
    if quarter == 2 and f.get("te_pa_found", 0) > 0:                      # an exposure's taint halves the foundation
        f["te_pa_found"] = round(f["te_pa_found"] / 2, 6)
    # Step 3 retired Stage A's move (the town to state C at quarter 3), the one outside change that wrote a held kind's
    # state; a loaded record in another state is now a founding that skipped its detach, kept rather than ended (the
    # review of PR #2385, D4; FoundingKeepsTest). Bloodshed's halving of the harsh town stands in its place.
    if quarter == 3 and f.get("te_pa_town", 0) > 0:                       # bloodshed halves the harsh town
        f["te_pa_town"] = round(f["te_pa_town"] / 2, 6)
    if quarter == 4:                                                      # the town turned mild
        f.pop("te_pa_town_harsh", None)
    if quarter == 5 and "te_pa_lab_state" in f:                           # the laboratory's state lost abroad
        # the state the laboratory stands in is now another country's: on the records' side its record stands there
        # too (a record's parent is its state), so the record's state and the firm's stay one
        f["te_pa_lab_state"] = world.states["D"]
        rec = f.get("te_pa_lab_rec")
        if rec is not None:
            rec.vars["te_pa_rec_state"] = rec.parent = world.states["D"]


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
            run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)


def live(world, kind=None):
    return [c for c in world.containers if c.alive and (kind is None or f"te_pa_rec_{kind}" in c.tags)]


def hand_record(world, h, state, strength, unset=()):
    """A record of kind h built by hand, as step 3 will hold beside the loaded one: in state, of strength, every other
    field of its own (the firm's figures plus 1, so none matches the firm's), the fields named in unset left unset; on
    the firm's list, its country's rows and the global index, after the firm's own records."""
    rec = Obj("container", f"hand{Obj._n + 1}", tags=("te_pa_rec", f"te_pa_rec_{h}"))
    rec.parent = state
    rec.vars["te_pa_rec_firm"] = world.firm
    for f_name, r_name in FIELDS[h].items():
        mine = world.firm.vars.get(f_name)
        rec.vars[r_name] = mine + 1 if isinstance(mine, float) else (mine if mine is not None else 1.0)
    rec.vars.update({"te_pa_rec_s": strength, "te_pa_rec_state": state})
    for r_name in unset:
        rec.vars.pop(r_name)
    world.containers.append(rec)
    for o, name in ((world.firm, "te_pa_rec_list"), (world.home, "te_pa_rec_rows"), (world.glob, "te_pa_rec_all")):
        o.lists.setdefault(name, []).append(rec)
    return rec


class RecordsTest(unittest.TestCase):
    QUARTERS = 7

    def check_records(self, world):
        firm = world.firm
        listed = firm.lists.get("te_pa_rec_list", [])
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
                self.assertIs(rec.vars["te_pa_rec_firm"], firm)
                self.assertIn(rec, listed)
                self.assertIn(rec, world.home.lists.get("te_pa_rec_rows", []))
                self.assertIn(rec, world.glob.lists.get("te_pa_rec_all", []))
                for f_name, r_name in FIELDS[h].items():
                    self.assertEqual(Run.show(rec.vars.get(r_name)), Run.show(firm.vars.get(f_name)), r_name)
                self.assertEqual(rec.vars["te_pa_r_" + h], firm.vars[f"te_pa_{h}"])
                # the card's copy (te_pa_rec_show) is what the row sync writes on the firm's row, name by name, set or
                # unset alike: the record row's strength, state, ceiling and its terms, price, upkeep, status, trend,
                # the firm (Break the Town), a town's harshness and a laboratory's throughput
                row = firm_row_copy(world)
                for name in CARD[h]:
                    self.assertEqual(Run.show(rec.vars.get(name)), Run.show(row.vars.get(name)), name)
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
        # the scenario reached what it means to test: the town, halved and turned mild, stood on its one record to the
        # end, the laboratory ended abroad, and something stayed held to the end
        (town,) = [c for c in new.containers if "te_pa_rec_town" in c.tags]
        self.assertTrue(town.alive and "te_pa_rec_harsh" not in town.vars)
        self.assertEqual(live(new, "lab"), [])
        self.assertTrue(live(new), "no record outlived the quarters: the scenario tests nothing at the end")

    def test_at_count_one_the_walk_steps_each_holding_once(self):
        # The walk follows the firm's list, not its pointer, so a second live record of a kind on the list would be
        # stepped as a second holding. At a count of 1 no path makes one: after each outside change the equivalence
        # test applies, each kind's list entries are its loaded record alone, and its quarter runs once.
        world = World().old_figures()
        run = runner(world)
        for q in range(1, self.QUARTERS + 1):
            outside_change(world, q)
            before = {h: run.calls[f"te_pa_rec_q_{h}"] for h in KINDS}
            quarter(world, run, records=True)
            for h in KINDS:
                with self.subTest(quarter=q, kind=h):
                    self.assertEqual(run.calls[f"te_pa_rec_q_{h}"] - before[h], 1)
                    on_list = [x for x in world.firm.lists.get("te_pa_rec_list", []) if f"te_pa_rec_{h}" in x.tags]
                    rec = world.firm.vars.get(f"te_pa_{h}_rec")
                    self.assertEqual(on_list, [rec] if rec is not None else [])

    def test_the_callers_hold_the_walk_where_main_held_the_quarter(self):
        for h, (path, name) in CALLERS.items():
            with self.subTest(kind=h):
                body = block_text(path, name)
                self.assertIn(NEW_CALLS[h], body)
                self.assertNotIn(OLD_CALLS[h], body)
                if h != "found":  # the foundation's quarter is te_pa_rec_q_found's own body (below)
                    self.assertIn(OLD_CALLS[h], block_text(HH, f"te_pa_rec_q_{h}"))
        self.assertIn("te_pa_strength_step = { H = found }", block_text("common/scripted_effects/te_pa_rec_effects.txt", "te_pa_rec_q_found"))

    def test_the_migration_keeps_every_figure_and_runs_once(self):
        world = World().old_figures()
        before = copy.deepcopy(world.snapshot())
        figures = {k: Run.show(v) for k, v in world.firm.vars.items()}
        run = runner(world)
        for h in ("found", "town", "lab"):
            run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
        self.assertEqual(world.snapshot(), before, "the migration changed a figure")
        for h in ("found", "town", "lab"):
            (rec,) = live(world, h)
            for f_name, r_name in FIELDS[h].items():
                with self.subTest(field=f_name):
                    self.assertEqual(Run.show(rec.vars.get(r_name)), figures.get(f_name))
        self.assertEqual(live(world, "town")[0].vars["te_pa_rec_harsh"], 1.0)
        self.check_records(world)

        def everything():
            recs = {c.name: (c.alive, sorted(c.tags), {k: Run.show(v) for k, v in c.vars.items()})
                    for c in world.containers}
            lists = {o.name: {k: [Run.show(x) for x in v] for k, v in o.lists.items()} for o in world.objects()}
            return world.snapshot(), recs, lists, {k: Run.show(v) for k, v in world.firm.vars.items()}
        once = copy.deepcopy(everything())
        for h in ("found", "town", "lab"):
            run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
        self.assertEqual(everything(), once, "a second run changed something")

    def test_the_card_copy_is_the_firm_rows_name_by_name(self):
        world = World().old_figures()
        row = firm_row_copy(world)
        for h in KINDS:
            for name in CARD[h]:
                with self.subTest(name=name):
                    # the row sync writes each name the record copies (so check_records compares something)
                    self.assertIn(name, row.vars)
        run = runner(world)
        for h in ("found", "town", "lab"):
            run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
        self.check_records(world)

    def test_the_monthly_pulse_migrates_every_firm_once_a_country(self):
        world = World().old_figures()
        run = runner(world)
        # the monthly rows check, its rows already built (the firm's row and the movements' are not this test's)
        world.home.lists["te_pa_rows"] = [Obj("container", "row")]
        before = copy.deepcopy(world.snapshot())
        run.run("te_pa_rows_check = yes", world.home)
        self.assertEqual(len(live(world)), 3)
        self.check_records(world)
        self.assertEqual(world.snapshot(), before)
        made = list(world.containers)
        self.assertEqual(run.calls["te_pa_rec_sync"], 3)
        # the next month's pulse runs no pass again: te_pa_rec_v marks the country
        world.month += 1
        run.run("te_pa_rows_check = yes", world.home)
        self.assertEqual(world.containers, made, "a second pulse made records again")
        self.assertEqual(run.calls["te_pa_rec_sync"], 3, "a second pulse synced every firm again")

    def test_the_clear_ends_every_record(self):
        world = World().old_figures()
        run = runner(world)
        quarter(world, run, records=True)
        self.assertTrue(live(world))
        run.run("te_pa_clear_firm = yes", world.firm)
        self.assertEqual(live(world), [])
        for o in (world.firm, world.home, world.glob):
            self.assertFalse(any(o.lists.get(n) for n in ("te_pa_rec_list", "te_pa_rec_rows", "te_pa_rec_all",
                                                         "te_pa_rec_walk")), o.name)
        self.assertFalse([k for k in world.firm.vars if re.match(r"te_pa_(found|town|lab)_(rec|n)$", k)])

    def test_the_teardown_keeps_the_records_and_a_lost_list_is_rebuilt(self):
        world = World().old_figures()
        run = runner(world)
        quarter(world, run, records=True)
        recs = live(world)
        run.run("te_pa_teardown = yes", world.home)
        self.assertEqual(live(world), recs, "the teardown ended a record")
        self.assertFalse(world.home.lists.get("te_pa_rec_rows"))
        # a revolution's winner inherits no lists: the firm's and the country's come back at the next sync
        world.firm.lists.pop("te_pa_rec_list", None)
        for h in ("found", "town", "lab"):
            run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
        self.assertEqual(live(world), recs)
        self.check_records(world)

    @staticmethod
    def migrated():
        world = World().old_figures()
        run = runner(world)
        for h in ("found", "town", "lab"):
            run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
        return world, run

    def assert_loaded(self, world, h, rec):
        firm = world.firm.vars
        self.assertIs(firm[f"te_pa_{h}_rec"], rec)
        for f_name, r_name in FIELDS[h].items():
            with self.subTest(field=f_name):
                self.assertEqual(Run.show(firm.get(f_name)), Run.show(rec.vars.get(r_name)))

    def test_a_load_puts_the_record_in_the_firms_variables(self):
        # a record whose every figure differs from the firm's: each comes into the firm's variables, set where the
        # record's is (its _q0, which the firm lacks) and unset where the record's is though the firm's is set (the
        # trend, the mark, a ceiling term); the record is named as the loaded one; the firm-level figures stay
        world, run = self.migrated()
        firm = world.firm.vars
        gone = ("te_pa_lab_dy", "te_pa_lab_mark", "te_pa_ct_lab_posture")
        self.assertTrue(all(f in firm for f in gone) and "te_pa_lab_q0" not in firm)
        rec = hand_record(world, "lab", world.states["C"], 77.0,
                          unset=("te_pa_rec_dy", "te_pa_rec_mark", "te_pa_rec_ct_posture"))
        run.saved["te_pa_rec_cur"] = rec
        run.run("te_pa_rec_load = { H = lab }", world.firm)
        self.assert_loaded(world, "lab", rec)
        self.assertEqual(firm["te_pa_lab"], 77.0)
        self.assertIs(firm["te_pa_lab_state"], world.states["C"])
        self.assertIn("te_pa_lab_q0", firm)
        for f_name in gone:
            self.assertNotIn(f_name, firm)
        self.assertEqual((firm["te_pa_lab_tp"], firm["te_pa_lab_mult"]), (0.1, 1.2))

    def test_load_top_loads_the_strongest_record(self):
        for strengths in ((20.0, 80.0), (80.0, 20.0)):
            with self.subTest(order=strengths):
                world, run = self.migrated()          # the firm's own foundation, 42, first on its list
                made = [hand_record(world, "found", world.states[s], v) for s, v in zip("BC", strengths)]
                top = max(made, key=lambda r: r.vars["te_pa_rec_s"])
                run.run("te_pa_rec_load_top = { H = found }", world.firm)
                self.assert_loaded(world, "found", top)
                self.assertEqual(world.firm.vars["te_pa_found"], 80.0)

    def test_after_the_walk_the_strongest_record_is_loaded(self):
        # the walk steps the firm's laboratories in founding order and ends on the last; the quarter then loads the
        # strongest, so every reader after it (buying, the trend, the state card) reads the strongest
        world, run = self.migrated()
        own = world.firm.vars["te_pa_lab_rec"]
        weak = hand_record(world, "lab", world.states["B"], 15.0)
        self.quarter_of(world, run, "lab")
        recs = live(world, "lab")
        self.assertEqual(len(recs), 2, "a laboratory ended in the quarter: the scenario tests nothing")
        top = max(recs, key=lambda r: r.vars["te_pa_rec_s"])
        self.assertIsNot(top, weak, "the last record walked is the strongest: the scenario tests nothing")
        self.assertEqual(world.firm.lists["te_pa_rec_list"][-1], weak)
        self.assert_loaded(world, "lab", top)
        self.assertEqual(world.firm.vars["te_pa_lab_n"], 2.0)
        # each took its own step, from its own strength (the step's te_pa_<h>_q0, saved on the record)
        self.assertEqual((own.vars["te_pa_rec_q0"], weak.vars["te_pa_rec_q0"]), (58.0, 15.0))

    @staticmethod
    def quarter_of(world, run, h):
        world.month += 3
        run.run("te_pa_strength_quarter_start = yes", world.firm)
        world.firm.vars["te_pa_st_budget"] = 90000.0
        run.run(f"te_pa_rec_quarter = {{ H = {h} }}", world.firm)

    def test_the_quarter_saves_the_loaded_record_before_the_walk_loads_another(self):
        # The loaded laboratory is the second in founding order, and an outside change (an exposure's taint) halved
        # it on the firm's variables since its last sync. The quarter's first sync saves it before the walk loads the
        # first, so its step starts from the halved strength. (At a count of 1 the walk starts on the loaded record
        # and skips its load, so only this case needs that sync.)
        world, run = self.migrated()
        own = world.firm.vars["te_pa_lab_rec"]
        second = hand_record(world, "lab", world.states["B"], 30.0)
        run.saved["te_pa_rec_cur"] = second
        run.run("te_pa_rec_load = { H = lab }", world.firm)
        world.firm.vars["te_pa_lab"] = 15.0
        self.quarter_of(world, run, "lab")
        self.assertEqual(live(world, "lab"), [own, second], "a laboratory ended: the scenario tests nothing")
        self.assertEqual((own.vars["te_pa_rec_q0"], second.vars["te_pa_rec_q0"]), (58.0, 15.0))

    def assert_no_dead_entry(self, *objs):
        for o in objs:
            for name, lst in o.lists.items():
                self.assertTrue(all(isinstance(x, Obj) and x.alive for x in lst), f"a dead entry on {o.name}.{name}")

    def test_a_record_the_engine_removed_leaves_no_entry_behind(self):
        # The engine removes the town's record by itself, both ways it may treat the entry its lists keep (World.cull)
        for visit_dead in (False, True):
            with self.subTest(visit_dead=visit_dead):
                world, run = self.migrated()
                run.visit_dead = visit_dead
                town = world.firm.vars["te_pa_town_rec"]
                World.cull(town)
                # the firm's next sync lets the pointer go, and the dead entry leaves the firm's list and its
                # country's rows; the town, still the firm's, gets a new record
                for h in ("found", "town", "lab"):
                    run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
                self.assert_no_dead_entry(world.firm, world.home)
                self.assertNotIn(town, world.firm.lists["te_pa_rec_list"])
                self.assertEqual(len(live(world, "town")), 1)
                # the global index keeps it until the year's sweep, which drops it and destroys nothing twice
                run.run("te_pa_rec_sweep = yes", world.glob)
                self.check_records(world)
                self.assertEqual(run.errors, [])

    def test_a_removed_record_of_a_firm_gone_leaves_no_entry_behind(self):
        # no sync sees it: its firm is gone without the clear (a company removed with no on_company_disbanded), and the
        # engine has removed one of its records; the quarter's rows sweep and the year's sweep clear every list
        for visit_dead in (False, True):
            with self.subTest(visit_dead=visit_dead):
                world, run = self.migrated()
                run.visit_dead = visit_dead
                World.cull(world.firm.vars["te_pa_lab_rec"])
                del world.firm.vars["te_pa_init"]
                run.run("te_pa_rec_rows_sweep = yes", world.home)
                self.assertFalse(world.home.lists.get("te_pa_rec_rows"))
                run.run("te_pa_rec_sweep = yes", world.glob)
                self.assertEqual(live(world), [], "the year's sweep left a record no firm holds")
                self.assert_no_dead_entry(world.home, world.glob)
                self.assertFalse(world.glob.lists.get("te_pa_rec_all"))
                self.assertEqual(run.errors, [])

    def test_the_clear_drops_a_removed_records_entry(self):
        for visit_dead in (False, True):
            with self.subTest(visit_dead=visit_dead):
                world, run = self.migrated()
                run.visit_dead = visit_dead
                World.cull(world.firm.vars["te_pa_found_rec"])
                run.run("te_pa_clear_firm = yes", world.firm)
                self.assertFalse(world.firm.lists.get("te_pa_rec_list"))
                self.assertEqual(live(world), [])
                self.assertEqual(run.errors, [])

    def test_the_yearly_sweep_ends_a_record_no_firm_holds(self):
        # Step 3: the sweep reads the firm's list, since a firm with several records of a kind points to one. A record
        # its firm neither lists nor points to ends; one it lists stays without the pointer.
        world = World().old_figures()
        run = runner(world)
        quarter(world, run, records=True)
        (town,) = live(world, "town")
        world.firm.vars.pop("te_pa_town_rec")
        run.run("te_pa_rec_sweep = yes", world.glob)
        self.assertTrue(town.alive, "the sweep ended a record its firm lists")
        world.firm.lists["te_pa_rec_list"].remove(town)
        run.run("te_pa_rec_sweep = yes", world.glob)
        self.assertFalse(town.alive)
        self.assertNotIn(town, world.firm.lists.get("te_pa_rec_list", []))
        self.assertEqual(len(live(world)), 2)

    def test_a_sync_scans_the_lists_only_where_a_record_may_be_missing(self):
        # The review of PR #2385, C1: a sync scanned its country's rows for its record every time (some 300 entries a
        # scan at every cap, about 150 syncs a quarter for the largest firm). Now only where the record may be
        # missing: made by the sync, or not on the rows of the country its firm is now in, as it last saw them.
        world, run = self.migrated()
        home = world.home
        recs = live(world)
        run.calls.clear()
        for h in KINDS:
            run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
        self.assertEqual(run.calls["te_pa_rec_list_in"], 0, "a sync of a listed record scanned the lists")
        # the rule switched off and on: the rows went, so each sync lists its record again
        run.run("te_pa_teardown = yes", home)
        self.assertFalse(home.lists.get("te_pa_rec_rows"))
        for h in KINDS:
            run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
        self.assertEqual(sorted(r.uid for r in home.lists["te_pa_rec_rows"]), sorted(r.uid for r in recs))
        # the firm now another country's (a revolution's winner, which inherits no lists): its records go on the new
        # country's rows at their next sync, and the old country's quarter sweep drops them and their note
        winner = Obj("country", "WIN")
        world.firm.owner = winner
        for h in KINDS:
            run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
        self.assertEqual(sorted(r.uid for r in winner.lists["te_pa_rec_rows"]), sorted(r.uid for r in recs))
        world.firm.owner = home
        run.run("te_pa_rec_rows_sweep = yes", winner)
        self.assertFalse(winner.lists.get("te_pa_rec_rows"))
        self.assertTrue(all("te_pa_rec_rows_of" not in r.vars for r in recs), "a record dropped from rows kept its note")
        run.calls.clear()
        for h in KINDS:
            run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
        self.assertEqual(run.calls["te_pa_rec_list_in"], 3)
        self.assertEqual(sorted(r.uid for r in home.lists["te_pa_rec_rows"]), sorted(r.uid for r in recs))


class SeveralRecordsTest(unittest.TestCase):
    """Step 3a: a firm holding two records of a kind. Each outside writer walks them or takes the one its caller names;
    the firm-level work of a kind's quarter runs once; the strongest is loaded after each walk."""

    OTHER = {"found": "C", "town": "C", "lab": "B"}      # the second record's state, apart from the firm's own

    @staticmethod
    def two(h, own_s, other_s, **fields):
        """The migrated firm with a second record of kind h, of strength other_s, its own set to own_s; fields set on
        the second record by its record names. Synced, so the kind's count is 2 and the strongest loaded."""
        world, run = RecordsTest.migrated()
        own = world.firm.vars[f"te_pa_{h}_rec"]
        world.firm.vars[f"te_pa_{h}"] = own_s
        # uncut and mild unless fields say so (hand_record gives every field a value of its own)
        unset = [r for r in ("te_pa_rec_cut", "te_pa_rec_harsh") if r in FIELDS[h].values()]
        other = hand_record(world, h, world.states[SeveralRecordsTest.OTHER[h]], other_s, unset=unset)
        other.vars.update(fields)
        run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
        return world, run, own, other

    def strength(self, rec, world, h):
        """A record's strength: the firm's own figure while it is loaded, else the record's."""
        return world.firm.vars[f"te_pa_{h}"] if world.firm.vars.get(f"te_pa_{h}_rec") is rec else rec.vars["te_pa_rec_s"]

    def test_the_count_is_two_and_the_strongest_is_loaded(self):
        for h in ("found", "town", "lab"):
            with self.subTest(kind=h):
                world, run, own, other = self.two(h, 20.0, 70.0)
                self.assertEqual(world.firm.vars[f"te_pa_{h}_n"], 2.0)
                run.run(f"te_pa_rec_load_top = {{ H = {h} }}", world.firm)
                self.assertIs(world.firm.vars[f"te_pa_{h}_rec"], other)
                self.assertEqual(own.vars["te_pa_rec_s"], 20.0)

    def test_each_record_steps_once_and_the_firm_level_work_runs_once(self):
        # the laboratory's modifier (te_pa_gen_lab_apply) and the town's Connection are the firm's: once a quarter, at
        # the walk's end, however many records the kind has
        counts = {}
        for n in (1, 2):
            for h in ("lab", "town"):
                if n == 1:
                    world, run = RecordsTest.migrated()
                else:
                    world, run, _own, _other = self.two(h, 60.0, 30.0)
                before = (len([x for x in run.log if x[0] == "te_pa_gen_lab_apply"]), run.calls["te_pa_conn_set"],
                          run.calls[f"te_pa_rec_q_{h}"])
                RecordsTest.quarter_of(world, run, h)
                after = (len([x for x in run.log if x[0] == "te_pa_gen_lab_apply"]), run.calls["te_pa_conn_set"],
                         run.calls[f"te_pa_rec_q_{h}"])
                counts[n, h] = tuple(b - a for a, b in zip(before, after))
        self.assertEqual(counts[1, "lab"][0], 1)
        self.assertEqual(counts[2, "lab"][0], 1, "the laboratory's modifier was applied once a record")
        self.assertEqual(counts[2, "town"][1], counts[1, "town"][1], "the town's Connection was set once a record")
        self.assertGreater(counts[1, "town"][1], 0)
        self.assertEqual((counts[2, "lab"][2], counts[2, "town"][2]), (2, 2), "each record steps once")

    def test_the_laboratories_multiplier_is_the_strongest_and_half_of_the_rest(self):
        world, run, own, other = self.two("lab", 60.0, 10.0)
        firm = world.firm
        run.run("te_pa_rec_load_top = { H = lab }", firm)
        firm.vars.update({"te_pa_lab_n": 1.0})
        firm.vars.pop("te_pa_rec_lab_sum", None)
        one = run.value("te_pa_lab_mult_value", firm)
        self.assertGreater(one, 0, "the laboratory's multiplier is 0: the test reads nothing")
        ip = one / 0.6
        # The owner, 2026-12-04 (O1): no ceiling on the sum ("maybe we just leave this off"), so seven at 60, a sum of
        # 420, give 60 + 0.5 × 360 = 240 over 100, past the first build's 1.5
        for total, want in ((100.0, (60 + 0.5 * 40) / 100), (60.0, 0.6), (400.0, (60 + 0.5 * 340) / 100),
                            (420.0, 2.4)):
            with self.subTest(sum=total):
                firm.vars.update({"te_pa_lab_n": 2.0, "te_pa_rec_lab_sum": total})
                self.assertAlmostEqual(run.value("te_pa_lab_mult_value", firm), round(want * ip, 6), places=5)
        values = defs("common/script_values")
        self.assertEqual(values["te_pa_rec_lab_more"], [("value", "=", "0.5")])
        self.assertNotIn("te_pa_rec_lab_max", values, "the laboratories' ceiling is back")
        self.assertNotIn("max", [k for k, _o, _v in values["te_pa_lab_mult_value"]])
        # the walk's tally writes the sum of every record's strength
        RecordsTest.quarter_of(world, run, "lab")
        recs = live(world, "lab")
        self.assertEqual(len(recs), 2, "a laboratory ended: the scenario tests nothing")
        self.assertAlmostEqual(firm.vars["te_pa_rec_lab_sum"], sum(self.strength(r, world, "lab") for r in recs),
                               places=5)

    def test_the_yearly_sweep_keeps_every_listed_record(self):
        world, run, own, other = self.two("town", 35.0, 20.0)
        run.run("te_pa_rec_sweep = yes", world.glob)
        self.assertTrue(own.alive and other.alive)
        self.assertEqual(len(live(world, "town")), 2)

    def test_the_taint_hits_each_foundation(self):
        world, run, own, other = self.two("found", 42.0, 30.0)
        before = run.calls["te_pa_rec_do_taint"]
        run.run("te_pa_taint_found = yes", world.firm)
        self.assertEqual(run.calls["te_pa_rec_do_taint"] - before, 2)
        for rec, was in ((own, 42.0), (other, 30.0)):
            self.assertLess(self.strength(rec, world, "found") if rec.alive else 0.0, was)

    def test_buying_walks_each_kinds_weakest_record_first(self):
        world, run, own, other = self.two("found", 42.0, 10.0)
        seen = []
        run.on_call = lambda key, params, scope: seen.append(world.firm.vars.get("te_pa_found_rec")) \
            if key == "te_pa_strength_buy" and params.get("H") == "found" else None
        run.run("te_pa_rec_buy = { H = found N = te_pa_buy_points_quarter }", world.firm)
        self.assertEqual(seen, [other, own])
        self.assertIs(world.firm.vars["te_pa_found_rec"], max(live(world, "found"),
                                                                key=lambda r: self.strength(r, world, "found")))

    def test_the_trend_is_each_records_own(self):
        world, run, own, other = self.two("found", 42.0, 10.0)
        RecordsTest.quarter_of(world, run, "found")
        q0 = {r.name: r.vars.get("te_pa_rec_q0") for r in (own, other)}
        self.assertEqual(q0, {own.name: 42.0, other.name: 10.0})
        before = run.calls["te_pa_rec_do_trend_found"]
        run.run("te_pa_rec_trend = { H = found }", world.firm)
        self.assertEqual(run.calls["te_pa_rec_do_trend_found"] - before, 2)
        for rec in (own, other):
            self.assertNotIn("te_pa_rec_q0", rec.vars)
        self.assertNotIn("te_pa_found_q0", world.firm.vars)

    def test_retrenchment_cuts_the_weakest_first_and_reaches_the_stage_with_the_last(self):
        for h, stage in (("found", 2.0), ("lab", 3.0)):
            with self.subTest(kind=h):
                world, run, own, other = self.two(h, 40.0, 12.0)
                firm = world.firm.vars
                firm["te_pa_retrench"] = stage - 1
                verb = {"found": 101, "lab": 102}[h]
                call = f"te_pa_retrench_cut_rec = {{ H = {h} STAGE = te_pa_retrench_{h} VERB = {verb} }}"
                run.run(call, world.firm)
                self.assertEqual(other.vars.get("te_pa_rec_cut"), 1.0)
                self.assertNotIn("te_pa_rec_cut", own.vars)
                self.assertEqual(firm["te_pa_retrench"], stage - 1, "the stage came before its last record was cut")
                upkeep = f"te_pa_{h}_upkeep_value"
                run.saved["te_pa_rec_cur"] = other
                run.run(f"te_pa_rec_load = {{ H = {h} }}", world.firm)
                self.assertEqual(run.value(upkeep, world.firm), 0.0)
                run.saved["te_pa_rec_cur"] = own
                run.run(f"te_pa_rec_load = {{ H = {h} }}", world.firm)
                self.assertNotEqual(run.value(upkeep, world.firm), 0.0, "an uncut record pays no upkeep")
                run.run(call, world.firm)
                self.assertEqual(firm["te_pa_retrench"], stage)
                self.assertEqual(firm.get(f"te_pa_{h}_cut"), 1.0)
                # the next retrenchment starts with every record paid for again, and its first step cuts the weakest
                # foundation (the firm holds no press): of two, the stage waits for the second; of one, it is reached
                # the relief turn of a firm whose goal is survival, neither retrenching nor on a relief line
                firm["te_pa_goal"] = 8.0
                firm.pop("te_pa_retrench", None)
                run.run("te_pa_relief_turn = yes", world.firm)
                self.assertEqual(firm["te_pa_retrench"], 0.0 if h == "found" else 2.0)
                self.assertNotIn(f"te_pa_{h}_cut", firm)
                self.assertNotIn("te_pa_rec_cut", own.vars)
                self.assertEqual(other.vars.get("te_pa_rec_cut"), 1.0 if h == "found" else None)

    def test_relief_scales_each_record(self):
        for h in ("found", "town", "lab"):
            with self.subTest(kind=h):
                world, run, own, other = self.two(h, 40.0, 12.0)
                run.run("te_pa_holdings_scale = { KEEP = 0.5 }", world.firm)
                self.assertEqual(sorted(self.strength(r, world, h) for r in (own, other)), [6.0, 20.0])
                self.assertNotIn("te_pa_rec_keep_by", world.firm.vars)

    def test_bloodshed_and_the_verdict_reach_each_harsh_town(self):
        world, run, own, other = self.two("town", 35.0, 20.0, te_pa_rec_harsh=1.0)
        before = run.calls["te_pa_rec_do_bloodshed"]
        run.run("te_pa_rec_walk = { H = town DO = bloodshed ORDER = made }", world.firm)
        self.assertEqual(run.calls["te_pa_rec_do_bloodshed"] - before, 2)
        factor = run.value("te_pa_town_bloodshed_factor", world.firm)
        for rec, was in ((own, 35.0), (other, 20.0)):
            self.assertAlmostEqual(self.strength(rec, world, "town"), round(was * factor, 6), places=5)

    def test_labor_peace_reads_a_harsh_town_though_the_loaded_one_is_mild(self):
        world, run, own, other = self.two("town", 35.0, 20.0, te_pa_rec_harsh=1.0, te_pa_rec_harsh_q=9.0)
        world.firm.vars.pop("te_pa_town_harsh", None)        # the loaded (the firm's own, strongest) turned mild
        run.run("te_pa_rec_sync = { H = town }", world.firm)
        run.run("te_pa_rec_tally = { H = town }", world.firm)
        self.assertIs(world.firm.vars["te_pa_town_rec"], own)
        self.assertTrue(run.cond([("te_pa_holds_harsh_town", "=", "yes")], world.firm))
        self.assertEqual(run.value("te_pa_rec_harsh_q_value", world.firm), 9.0)

    def test_break_the_town_ends_the_town_its_row_names(self):
        world, run, own, other = self.two("town", 35.0, 20.0, te_pa_rec_harsh=1.0)
        run.saved.update({"te_pa_row": other, "te_pa_act_firm": world.firm})
        run.run("te_pa_sa_break_town = yes", world.home)
        self.assertFalse(other.alive, "the town the row names stands")
        self.assertTrue(own.alive)
        self.assertIs(world.firm.vars["te_pa_town_rec"], own)
        self.assertEqual(world.firm.vars["te_pa_town_n"], 1.0)

    def test_break_the_town_from_the_firms_row_ends_a_harsh_town(self):
        # an AI government's action names the firm, not a town: its strongest harsh town ends, the mild one stands
        world, run, own, other = self.two("town", 35.0, 20.0, te_pa_rec_harsh=1.0)
        world.firm.vars.pop("te_pa_town_harsh", None)
        run.run("te_pa_rec_sync = { H = town }", world.firm)
        run.saved.update({"te_pa_row": world.row, "te_pa_act_firm": world.firm})
        run.run("te_pa_sa_break_town = yes", world.home)
        self.assertFalse(other.alive)
        self.assertTrue(own.alive)

    def test_ending_one_town_keeps_the_rivals_pressure_on_the_others(self):
        # The review of PR #2385, B1: a rival's pressure is one number a kind on the firm. Break the Town on one of two
        # towns leaves it on the other; breaking the last town takes it off.
        world, run, own, other = self.two("town", 35.0, 20.0, te_pa_rec_harsh=1.0)
        press = {"te_pa_rv_town": 30.0, "te_pa_rv_town_by": world.abroad, "te_pa_rv_town_known": 0.0}
        world.firm.vars.update(press)
        run.saved.update({"te_pa_row": other, "te_pa_act_firm": world.firm})
        run.run("te_pa_sa_break_town = yes", world.home)
        self.assertFalse(other.alive, "the town the row names stands: the scenario tests nothing")
        self.assertTrue(own.alive)
        for name, value in press.items():
            self.assertEqual(world.firm.vars.get(name), value, f"one town broken of two took {name}")
        self.assertEqual(world.firm.vars.get("te_pa_town_harsh"), 1.0, "the last town is not harsh: no second break")
        run.saved.update({"te_pa_row": world.row})
        run.run("te_pa_sa_break_town = yes", world.home)
        self.assertEqual(live(world, "town"), [])
        for name in press:
            self.assertNotIn(name, world.firm.vars, f"the last town broken left {name}")

    def test_ending_one_laboratory_keeps_the_rivals_pressure_on_the_others(self):
        # B1: the weaker laboratory's state leaves the country, so its quarter ends it inside the walk; the pressure
        # stays on the other. The last one lost takes it off.
        world, run, own, other = self.two("lab", 60.0, 20.0)
        world.firm.vars.update({"te_pa_rv_lab": 30.0, "te_pa_rv_lab_by": world.abroad})
        other.vars["te_pa_rec_state"] = world.states["D"]
        other.parent = world.states["D"]
        RecordsTest.quarter_of(world, run, "lab")
        self.assertFalse(other.alive, "the laboratory abroad stands: the scenario tests nothing")
        self.assertEqual(live(world, "lab"), [own])
        self.assertEqual((world.firm.vars.get("te_pa_rv_lab"), world.firm.vars.get("te_pa_rv_lab_by")),
                         (30.0, world.abroad), "one laboratory lost of two took the pressure off the other")
        own.vars["te_pa_rec_state"] = own.parent = world.firm.vars["te_pa_lab_state"] = world.states["D"]
        RecordsTest.quarter_of(world, run, "lab")
        self.assertEqual(live(world, "lab"), [])
        self.assertNotIn("te_pa_rv_lab", world.firm.vars, "the last laboratory lost left its pressure")
        self.assertNotIn("te_pa_rv_lab_by", world.firm.vars)

    def test_a_lost_list_is_rebuilt_with_every_record(self):
        world, run, own, other = self.two("found", 42.0, 30.0)
        world.firm.lists.pop("te_pa_rec_list")
        for h in ("found", "town", "lab"):
            run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
        self.assertIn(other, world.firm.lists["te_pa_rec_list"])
        self.assertIn(own, world.firm.lists["te_pa_rec_list"])
        self.assertEqual(len(world.firm.lists["te_pa_rec_list"]), 4)
        self.assertEqual(world.firm.vars["te_pa_found_n"], 2.0)

    def test_the_state_card_draws_a_line_for_each_record(self):
        lines = block_text("common/scripted_effects/te_pa_card_effects.txt", "te_pa_k_firm_lines")
        for h in ("found", "town", "lab"):
            self.assertIn(f"has_tag = te_pa_rec_{h}", lines)
            self.assertIn(f"var:te_pa_rec_state ?= {{ te_pa_k_{h}_line = yes }}", lines)


def self_strength(world, rec, h):
    """A record's strength: the firm's own figure while it is loaded, else the record's."""
    return world.firm.vars[f"te_pa_{h}"] if world.firm.vars.get(f"te_pa_{h}_rec") is rec else rec.vars["te_pa_rec_s"]


class CapsAndSpanTest(unittest.TestCase):
    """Step 3b: how many of a kind a firm founds by its own rule (the caps by size), what each costs (the span), and
    where its own verb founds the next one."""

    WORLD_GDP = 404100000.0          # gm_world_gdp_1836 (gm_values.txt, not a te_pa_ file the interpreter reads)

    def run_for(self, world):
        run = runner(world)
        run.values = dict(run.values)
        run.values["gm_world_gdp_1836"] = [("value", "=", str(self.WORLD_GDP))]
        return run

    def sized(self, share):
        world, _run = RecordsTest.migrated()
        run = self.run_for(world)
        world.firm.vars["te_pa_size"] = share * self.WORLD_GDP
        return world, run

    def test_the_caps_are_the_owners_by_size(self):
        # SAP in the owner's 2020 save: a share just over 6%, 61 concessions at 1000 (31 at #2369's 500); the East
        # India Company in 1836, a profit of about £900,000 against a world of £404 million; any other firm of 1836.
        # The concession cap's floor is 2 since the owner's answers of 2026-12-05; the home kinds' stays 1.
        for share, want in ((0.0605, (61, 7, 19, 19)), (900000 / 404100000, (3, 1, 1, 1)), (0.0001, (2, 1, 1, 1)),
                            (0.0, (2, 1, 1, 1))):
            with self.subTest(share=share):
                world, run = self.sized(share)
                got = tuple(int(run.value(n, world.firm)) for n in
                            ("te_pa_cn_max_firm", "te_pa_rec_max_lab", "te_pa_rec_max_town", "te_pa_rec_max_found"))
                self.assertEqual(got, want)
        values = defs("common/script_values")
        self.assertEqual({k: values[k] for k in ("te_pa_rec_max_lab_factor", "te_pa_rec_max_town_factor",
                                                 "te_pa_rec_max_found_factor", "te_pa_rec_span")},
                         {"te_pa_rec_max_lab_factor": [("value", "=", "100")],
                          "te_pa_rec_max_town_factor": [("value", "=", "300")],
                          "te_pa_rec_max_found_factor": [("value", "=", "300")],
                          "te_pa_rec_span": [("value", "=", "0.5")]})

    def test_under_the_cap_it_founds_and_over_it_it_keeps(self):
        world, run = self.sized(0.0)                   # a cap of 1 of each
        firm = world.firm
        under = [("te_pa_rec_under_cap", "=", [("H", "=", "found")])]
        self.assertFalse(run.cond(under, firm), "a firm with one foundation and a cap of 1 founds another")
        firm.vars["te_pa_size"] = 0.0605 * self.WORLD_GDP
        self.assertTrue(run.cond(under, firm))
        firm.vars["te_pa_found_n"] = 19.0
        self.assertFalse(run.cond(under, firm), "a firm at its cap of 19 founds another")
        firm.vars["te_pa_found_n"] = 18.0
        self.assertTrue(run.cond(under, firm))
        # one that holds none may always found one
        firm.vars["te_pa_size"] = 0.0
        firm.vars.pop("te_pa_found")
        self.assertTrue(run.cond(under, firm))
        # over a cap that fell, it keeps both and founds no more
        world, run, own, other = SeveralRecordsTest.two("found", 42.0, 30.0)
        run = self.run_for(world)
        world.firm.vars["te_pa_size"] = 0.0
        self.assertFalse(run.cond(under, world.firm))
        self.assertFalse(run.cond([("te_pa_can_endow_but_money", "=", "yes")], world.firm))
        RecordsTest.quarter_of(world, run, "found")
        self.assertEqual(len(live(world, "found")), 2)

    def test_the_span_multiplies_each_records_price_and_upkeep(self):
        for h in ("found", "town", "lab"):
            for name in (f"te_pa_{h}_price_value", f"te_pa_{h}_upkeep_value"):
                with self.subTest(value=name):
                    world, run = RecordsTest.migrated()
                    firm = world.firm.vars
                    firm.pop("te_pa_retrench", None)
                    at = {}
                    for n in (1.0, 2.0, 4.0, 19.0):
                        firm[f"te_pa_{h}_n"] = n
                        at[n] = run.value(name, world.firm)
                    self.assertGreater(at[1.0], 0, "the value is 0: the test reads nothing")
                    for n, factor in ((2.0, 1.5), (4.0, 2.5), (19.0, 10.0)):
                        self.assertAlmostEqual(at[n] / at[1.0], factor, places=4)
                    firm.pop(f"te_pa_{h}_n")
                    self.assertAlmostEqual(run.value(name, world.firm), at[1.0], places=4)

    def pick_first(self, world, run, seen):
        """The generated te_pa_gen_next_pick, modelled: the firm's home's states in order, the first its limit
        (te_pa_rec_pick_ok) allows; the states marked while it runs are noted in seen."""
        def hook(key, _val, scope):
            if key != "te_pa_gen_next_pick":
                return
            seen.append(sorted(s.name for s in world.states.values() if "te_pa_rec_mine" in s.vars))
            for s in world.states.values():
                if s.owner is world.home and run.cond([("te_pa_rec_pick_ok", "=", "yes")], s):
                    run.saved["te_pa_rec_pick"] = s
                    return
        run.on_opaque = hook

    def test_a_further_laboratory_goes_where_it_holds_none(self):
        world, run = self.sized(0.0605)
        firm = world.firm.vars
        firm.update({"te_pa_seat": world.states["A"], "te_pa_goal": 7.0})
        # its own laboratory stands at its seat, A; another firm's at B does not keep it out
        seen = []
        self.pick_first(world, run, seen)
        run.saved["te_pa_firm"] = world.firm
        run.run("te_pa_do_found_lab = yes", world.firm)
        self.assertEqual(seen, [["A"]], "its laboratory's state was not marked for the pick, or not alone")
        self.assertIs(run.saved.get("te_pa_lab_pick"), world.states["B"])
        self.assertFalse([s.name for s in world.states.values() if "te_pa_rec_mine" in s.vars], "a mark was left")
        # with the seat free of its own, the seat
        world2, run2 = self.sized(0.0605)
        world2.firm.vars.update({"te_pa_seat": world2.states["C"]})
        self.pick_first(world2, run2, [])
        run2.run("te_pa_do_found_lab = yes", world2.firm)
        self.assertIs(run2.saved.get("te_pa_lab_pick"), world2.states["C"])

    def test_the_laboratory_founds_its_record_where_the_pick_names(self):
        world, run = self.sized(0.0605)
        world.firm.vars.update({"te_pa_seat": world.states["A"]})
        self.pick_first(world, run, [])
        run.run("te_pa_do_found_lab = yes", world.firm)
        if world.firm.vars.get("te_pa_spent") != 1.0:
            self.skipTest("te_pa_spend_funds did not spend in the model firm")
        labs = live(world, "lab")
        self.assertEqual(sorted(r.vars["te_pa_rec_state"].name for r in labs), ["A", "B"])
        self.assertEqual(world.firm.vars["te_pa_lab_n"], 2.0)

    # The review of PR #2385, D2 and O2: welfare's year goes to a town the firm holds first, as it did for its one town
    # before step 3; it founds a further town only when every town it holds is mild and full, at its seat where no
    # town stands, else in its next state; arbitration's year never founds a further one.
    def welfare_firm(self, share, mild=True, full=True):
        """The migrated firm sized to share, its town at its seat B; mild and at its ceiling unless told. Another firm's
        town stands at A, the first home state the pick would reach (T4: the pick's town clause is what keeps it out),
        so a further town goes to C."""
        world, run = self.sized(share)
        firm = world.firm.vars
        firm.update({"te_pa_seat": world.states["B"], "te_pa_g_type": 1.0, "te_pa_funds": 1e12})
        world.states["B"].vars["te_pa_st_town_str"] = 35.0       # its own town, at its seat
        world.states["A"].vars["te_pa_st_town_str"] = 20.0       # another firm's
        if mild:
            for k in ("te_pa_town_harsh", "te_pa_town_harsh_q", "te_pa_town_welfare_n"):
                firm.pop(k, None)
        firm["te_pa_town_ceil"] = firm["te_pa_town"] if full else firm["te_pa_town"] + 20.0
        run.saved["te_pa_home"] = world.home
        run.run("te_pa_rec_sync = { H = town }", world.firm)
        self.pick_first(world, run, [])
        return world, run

    def test_welfare_founds_a_further_town_only_when_every_town_is_mild_and_full(self):
        for share, founds in ((0.0605, True), (0.0, False)):
            with self.subTest(share=share):
                world, run = self.welfare_firm(share)
                firm = world.firm.vars
                (seat_town,) = live(world, "town")
                run.run("te_pa_welfare_paid = yes", world.firm)
                towns = live(world, "town")
                if founds:
                    self.assertEqual(sorted(r.vars["te_pa_rec_state"].name for r in towns), ["B", "C"])
                    new = next(r for r in towns if r is not seat_town)
                    self.assertNotIn("te_pa_rec_harsh", new.vars)
                else:
                    self.assertEqual(towns, [seat_town], "a firm at its cap of 1 founded a second town")
                self.assertEqual(firm["te_pa_town_n"], 2.0 if founds else 1.0)

    def test_welfare_grows_a_town_with_room_before_it_founds_another(self):
        world, run = self.welfare_firm(0.0605, full=False)
        firm = world.firm.vars
        (seat_town,) = live(world, "town")
        was = firm["te_pa_town"]
        run.run("te_pa_welfare_paid = yes", world.firm)
        self.assertEqual(live(world, "town"), [seat_town], "welfare founded a town while its town had room")
        self.assertEqual(firm["te_pa_town"], was + 5.0)

    def test_welfare_softens_a_harsh_town_before_it_founds_another(self):
        # the seat's harsh town, full: the old path's year (a year nearer mild, grown to its ceiling), no founding
        world, run = self.welfare_firm(0.0605, mild=False)
        firm = world.firm.vars
        (seat_town,) = live(world, "town")
        self.assertEqual(firm["te_pa_town_harsh"], 1.0)
        n = firm["te_pa_town_welfare_n"]
        run.run("te_pa_welfare_paid = yes", world.firm)
        self.assertEqual(live(world, "town"), [seat_town], "welfare founded a town while its town was harsh")
        self.assertEqual(firm["te_pa_town_welfare_n"], n + 1)

    def test_welfare_goes_to_the_harsh_town_nearest_mild_then_the_weakest_with_room(self):
        # three towns: the loaded one at B (mild, 60, room), C harsh (30, two years toward mild), D's place taken by a
        # weaker harsh one at A (20, one year). The year goes to C; with no harsh town, to the weakest with room.
        world, run, own, other = SeveralRecordsTest.two("town", 60.0, 30.0, te_pa_rec_harsh=1.0, te_pa_rec_harsh_q=4.0,
                                                        te_pa_rec_welfare_n=2.0, te_pa_rec_ceil=30.0)
        run = self.run_for(world)
        firm = world.firm.vars
        for k in ("te_pa_town_harsh", "te_pa_town_harsh_q", "te_pa_town_welfare_n"):
            firm.pop(k, None)
        firm.update({"te_pa_town_ceil": 80.0, "te_pa_seat": world.states["B"], "te_pa_size": 0.0})
        third = hand_record(world, "town", world.states["A"], 20.0)
        third.vars.update({"te_pa_rec_harsh": 1.0, "te_pa_rec_welfare_n": 1.0, "te_pa_rec_ceil": 40.0})
        run.saved["te_pa_home"] = world.home
        run.run("te_pa_rec_settle = { H = town }", world.firm)
        self.assertEqual(firm["te_pa_town_n"], 3.0)
        run.run("te_pa_welfare_paid = yes", world.firm)
        run.run("te_pa_rec_sync = { H = town }", world.firm)
        self.assertEqual(other.vars.get("te_pa_rec_welfare_n"), 3.0, "the harsh town nearest mild did not take the year")
        self.assertEqual(third.vars.get("te_pa_rec_welfare_n"), 1.0)
        self.assertEqual(self_strength(world, own, "town"), 60.0)
        # no harsh town: the weakest with room (A's, 20 under 40), not the loaded one with room (60 under 80)
        for rec in (other, third):
            for k in ("te_pa_rec_harsh", "te_pa_rec_harsh_q", "te_pa_rec_welfare_n"):
                rec.vars.pop(k, None)
        run.run("te_pa_rec_settle = { H = town }", world.firm)
        run.run("te_pa_welfare_paid = yes", world.firm)
        run.run("te_pa_rec_sync = { H = town }", world.firm)
        self.assertEqual(self_strength(world, third, "town"), 25.0)
        self.assertEqual(self_strength(world, own, "town"), 60.0)
        self.assertEqual(len(live(world, "town")), 3)

    def test_arbitration_founds_no_further_town(self):
        world, run = self.welfare_firm(0.0605)
        (seat_town,) = live(world, "town")
        world.firm.vars["te_pa_arb_paying"] = 1.0
        run.run("te_pa_welfare_paid = yes", world.firm)
        self.assertEqual(live(world, "town"), [seat_town], "arbitration founded a further town")
        # a firm with no town: the first at its seat where no town stands, as before step 3; with the seat taken, none
        for seat_free in (True, False):
            with self.subTest(seat_free=seat_free):
                world, run = self.welfare_firm(0.0605)
                firm = world.firm.vars
                run.run("te_pa_town_end = yes", world.firm)
                run.run("te_pa_rec_sync = { H = town }", world.firm)
                self.assertEqual(live(world, "town"), [])
                world.states["B"].vars.pop("te_pa_st_town_str", None)
                if not seat_free:
                    world.states["B"].vars["te_pa_st_town_str"] = 50.0
                firm["te_pa_arb_paying"] = 1.0
                run.run("te_pa_welfare_paid = yes", world.firm)
                self.assertEqual([r.vars["te_pa_rec_state"].name for r in live(world, "town")],
                                 ["B"] if seat_free else [])

    @staticmethod
    def at_once(run, n):
        """te_pa_rec_build_at_once read as n, the one value the rule reads (1: PR #2385's rule, every one full)."""
        run.values = dict(run.values)
        run.values["te_pa_rec_build_at_once"] = [("value", "=", str(n))]

    @staticmethod
    def gate(run, name):
        """The trigger name with the lines the interpreter cannot read (the wait, the country's states) held true."""
        run.triggers = dict(run.triggers)
        run.triggers[name] = [("always", "=", "yes") if k in ("owner", "te_pa_wait_over") else (k, o, v)
                              for k, o, v in run.triggers[name]]
        return [(name, "=", "yes")]

    def test_its_own_verb_builds_one_up_before_it_founds_the_next(self):
        # D1: a firm's own founding verbs (Found a Laboratory, Endow a Foundation) found the next of the kind only
        # when every one it holds is full, as diversifying does; at a count of 1 and of 2. Run with
        # te_pa_rec_build_at_once at 1, so 1 gives back this rule (the owner's two at once: TwoAtOnceTest).
        gate = self.gate
        for h, name in (("lab", "te_pa_can_found_lab_but_money"), ("found", "te_pa_can_endow_but_money")):
            with self.subTest(kind=h, count=1):
                world, run = self.sized(0.0605)
                firm = world.firm.vars
                firm.update({"te_pa_goal": 7.0, "te_pa_seat": world.states["A"]})
                run.saved["te_pa_home"] = world.home
                g = gate(run, name)
                self.at_once(run, 1)
                firm[f"te_pa_{h}_ceil"] = firm[f"te_pa_{h}"] + 10.0
                self.assertFalse(run.cond(g, world.firm), "its one had room, and it founded the next")
                firm[f"te_pa_{h}_ceil"] = firm[f"te_pa_{h}"]
                self.assertTrue(run.cond(g, world.firm), "its one full, it founded none: the scenario tests nothing")
            with self.subTest(kind=h, count=2):
                world, run, own, other = SeveralRecordsTest.two(h, 60.0, 20.0, te_pa_rec_ceil=50.0)
                run = self.run_for(world)
                firm = world.firm.vars
                firm.update({"te_pa_goal": 7.0, "te_pa_seat": world.states["A"], "te_pa_size": 0.0605 * self.WORLD_GDP,
                             f"te_pa_{h}_ceil": 60.0})
                run.saved["te_pa_home"] = world.home
                g = gate(run, name)
                self.at_once(run, 1)
                run.run(f"te_pa_rec_settle = {{ H = {h} }}", world.firm)
                self.assertIs(firm[f"te_pa_{h}_rec"], own)
                self.assertFalse(run.cond(g, world.firm), "its other had room, and it founded the next")
                other.vars["te_pa_rec_s"] = 49.5
                run.run(f"te_pa_rec_tally = {{ H = {h} }}", world.firm)
                self.assertTrue(run.cond(g, world.firm), "both full, it founded none: the scenario tests nothing")

    def test_diversifying_waits_until_every_record_of_a_kind_is_full(self):
        world, run, own, other = SeveralRecordsTest.two("lab", 60.0, 20.0)
        firm = world.firm.vars
        full = [("te_pa_dv_full_h", "=", [("H", "=", "lab")])]
        firm["te_pa_lab_ceil"] = 60.5
        other.vars["te_pa_rec_ceil"] = 50.0
        run.run("te_pa_rec_sync = { H = lab }", world.firm)
        run.run("te_pa_rec_tally = { H = lab }", world.firm)
        self.assertEqual(firm["te_pa_rec_lab_open"], 1.0)
        self.assertFalse(run.cond(full, world.firm), "a weaker laboratory with room left the kind full")
        other.vars["te_pa_rec_s"] = 49.5
        run.run("te_pa_rec_tally = { H = lab }", world.firm)
        self.assertTrue(run.cond(full, world.firm))

    def test_a_record_with_no_ceiling_yet_has_room_at_every_count(self):
        # The review of PR #2385, B2: a holding founded since its kind's last quarter has no ceiling yet. At a count of
        # 1 te_pa_dv_full_h reads it as not full; at 2 and 3 the tally counts it open, so a large firm neither
        # diversifies nor (D1) founds the next of the kind in the turn it founded one.
        full = [("te_pa_dv_full_h", "=", [("H", "=", "lab")])]
        none_open = [("te_pa_rec_none_open", "=", [("H", "=", "lab")])]
        world, run = RecordsTest.migrated()
        world.firm.vars.pop("te_pa_lab_ceil")
        self.assertFalse(run.cond(full, world.firm), "count 1: a laboratory with no ceiling yet reads full")
        for n in (2, 3):
            with self.subTest(count=n):
                world, run, own, other = SeveralRecordsTest.two("lab", 60.0, 5.0)
                firm = world.firm.vars
                firm["te_pa_lab_ceil"] = 60.0
                if n == 3:
                    hand_record(world, "lab", world.states["C"], 40.0).vars["te_pa_rec_ceil"] = 40.0
                other.vars.pop("te_pa_rec_ceil", None)
                run.run("te_pa_rec_settle = { H = lab }", world.firm)
                self.assertEqual(firm["te_pa_lab_n"], float(n))
                self.assertIs(firm["te_pa_lab_rec"], own, "the full one is not loaded: the scenario tests nothing")
                self.assertEqual(firm["te_pa_rec_lab_open"], 1.0)
                self.assertFalse(run.cond(full, world.firm), f"count {n}: a new laboratory reads full")
                self.assertFalse(run.cond(none_open, world.firm))
                # its first quarter writes its ceiling: at it, the kind is full
                other.vars.update({"te_pa_rec_ceil": 5.0})
                run.run("te_pa_rec_tally = { H = lab }", world.firm)
                self.assertTrue(run.cond(full, world.firm))

    def test_a_founding_leaves_the_kind_open_for_the_turns_diversifying(self):
        # B2 through the turn's own order: a large firm whose one laboratory is full founds a second; the kind no
        # longer reads full, so te_pa_can_diversify, later in the same turn, cannot found another holding off it.
        world, run = self.sized(0.0605)
        firm = world.firm.vars
        firm.update({"te_pa_seat": world.states["A"], "te_pa_lab_ceil": firm["te_pa_lab"]})
        full = [("te_pa_dv_full_h", "=", [("H", "=", "lab")])]
        self.assertTrue(run.cond(full, world.firm), "the laboratory is not full: the scenario tests nothing")
        self.pick_first(world, run, [])
        run.run("te_pa_do_found_lab = yes", world.firm)
        if firm.get("te_pa_spent") != 1.0:
            self.skipTest("te_pa_spend_funds did not spend in the model firm")
        self.assertEqual(firm["te_pa_lab_n"], 2.0)
        self.assertFalse(run.cond(full, world.firm), "the laboratory founded this turn left the kind full")
        # the owner's two at once (2026-12-04): one of two open is built up, but not one founded this turn
        built = [("te_pa_rec_built_up", "=", [("H", "=", "lab")])]
        self.assertFalse(run.cond(built, world.firm), "the laboratory founded this turn let a second be founded")
        self.assertFalse(run.cond([("te_pa_dv_built", "=", "yes")], world.firm))


class FoundingKeepsTest(unittest.TestCase):
    """The review of PR #2385, D4. With Stage A's move retired, only a founding writes a held kind's state, and each
    sets the loaded record aside first (te_pa_rec_detach). The sync no longer ends a loaded record whose state the
    firm's variables left: it lets it go as last saved and logs one line (TE_PA_REC_UNDETACHED), so a founding that
    skipped its detach costs nothing but that line. Each founding verb is run here on a firm that holds one of the
    kind: both records stand after, the first as it was, and no line was logged (so each verb does detach)."""

    def firm(self):
        c = CapsAndSpanTest()
        world, run = c.sized(0.0605)
        firm = world.firm.vars
        firm.update({"te_pa_seat": world.states["A"], "te_pa_funds": 1e12, "te_pa_g_type": 1.0, "te_pa_goal": 7.0})
        run.saved["te_pa_home"] = world.home
        run.triggers = dict(run.triggers)
        return c, world, run

    @staticmethod
    def hold(run, **truths):
        """Triggers the interpreter cannot read (laws, dates, the country's states), held to a value."""
        for name, yes in truths.items():
            run.triggers[name] = [("always", "=", "yes" if yes else "no")]

    def founds_beside(self, world, run, h, do, where):
        (first,) = live(world, h)
        was = (first.vars["te_pa_rec_state"], first.vars["te_pa_rec_s"])
        run.run(do, world.firm)
        recs = live(world, h)
        self.assertEqual(sorted(r.vars["te_pa_rec_state"].name for r in recs), sorted([was[0].name, where]),
                         f"{do}: the second founding did not leave both records")
        self.assertTrue(first.alive)
        self.assertEqual((first.vars["te_pa_rec_state"], first.vars["te_pa_rec_s"]), was)
        self.assertEqual(world.firm.vars[f"te_pa_{h}_n"], 2.0)
        self.assertEqual([e for e in run.log if e[0] == "debug_log"], [], f"{do} founded with its record loaded")

    def test_the_sync_lets_an_undetached_record_go_and_logs_it(self):
        for h, to in (("found", "C"), ("town", "C"), ("lab", "B")):
            with self.subTest(kind=h):
                world, run = RecordsTest.migrated()
                (first,) = live(world, h)
                was = dict(first.vars)
                world.firm.vars[f"te_pa_{h}_state"] = world.states[to]
                world.firm.vars[f"te_pa_{h}"] = 10.0
                run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
                recs = live(world, h)
                self.assertEqual(len(recs), 2, "the record the firm's state left was ended")
                self.assertTrue(first.alive)
                self.assertEqual(first.vars, was, "the record let go was written after it was let go")
                self.assertIsNot(world.firm.vars[f"te_pa_{h}_rec"], first)
                (line,) = [e for e in run.log if e[0] == "debug_log"]
                self.assertIn(f"TE_PA_REC_UNDETACHED kind={h} ", line[1])
                self.assertIn(first, world.firm.lists["te_pa_rec_list"])

    def test_a_laboratory(self):
        c, world, run = self.firm()
        world.firm.vars["te_pa_lab_ceil"] = world.firm.vars["te_pa_lab"]
        c.pick_first(world, run, [])
        self.hold(run, te_pa_wait_over=True)
        run.run("te_pa_do_found_lab = yes", world.firm)
        self.assertEqual(world.firm.vars.get("te_pa_spent"), 1.0)
        self.assertEqual(sorted(r.vars["te_pa_rec_state"].name for r in live(world, "lab")), ["A", "B"])
        self.assertEqual([e for e in run.log if e[0] == "debug_log"], [])

    def test_an_endowment(self):
        c, world, run = self.firm()
        world.states["C"].vars.pop("te_pa_st_found_str", None)

        def hook(key, _val, scope):
            if key == "te_pa_gen_found_pick":
                run.saved["te_pa_found_pick"] = world.states["C"]
        run.on_opaque = hook
        self.founds_beside(world, run, "found", "te_pa_do_endow = yes", "C")
        self.assertEqual(world.firm.vars.get("te_pa_spent"), 1.0)

    def test_a_town_founded_at_a_state(self):
        c, world, run = self.firm()
        run.saved["te_pa_town_pick"] = world.states["C"]
        self.founds_beside(world, run, "town", "te_pa_town_found_at = { VERB = 64 } te_pa_rec_settle = { H = town }",
                           "C")

    def test_welfare(self):
        c = CapsAndSpanTest()
        world, run = c.welfare_firm(0.0605)
        self.founds_beside(world, run, "town", "te_pa_welfare_paid = yes", "C")

    def test_strikebreaking(self):
        # its town at B, its seat A free: a harsh town founded at the seat (O2: strikebreaking's town stays there)
        c, world, run = self.firm()
        world.states["A"].vars.pop("te_pa_st_town_str", None)
        self.hold(run, te_pa_fv_peace_free=True, te_pa_no_harsh_town_law=False)
        self.founds_beside(world, run, "town", "te_pa_town_from_strikebreak = yes", "A")
        (new,) = [r for r in live(world, "town") if r.vars["te_pa_rec_state"] is world.states["A"]]
        self.assertEqual(new.vars.get("te_pa_rec_harsh", world.firm.vars.get("te_pa_town_harsh")), 1.0)

    def test_diversifying(self):
        c, world, run = self.firm()
        world.firm.vars["te_pa_lab_ceil"] = world.firm.vars["te_pa_lab"]
        c.pick_first(world, run, [])
        self.hold(run, te_pa_wait_over=True, te_pa_dv_can_concession=False, te_pa_can_diversify=True)
        # the turn's diversifying, written into te_pa_act: its branch run alone
        act = block_text("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act")
        at = act.rindex("if = {", 0, act.index("limit = { te_pa_can_diversify = yes }"))
        depth, end = 0, at
        while True:
            depth += {"{": 1, "}": -1}.get(act[end], 0)
            end += 1
            if depth == 0 and act[end - 1] == "}":
                break
        self.founds_beside(world, run, "lab", act[at:end], "B")

    def test_the_three_requests(self):
        for h, do, where in (("town", "te_pa_hr_do_htown = yes", "C"), ("found", "te_pa_hr_do_hfound = yes", "C"),
                             ("lab", "te_pa_hr_do_hlab = yes", "B")):
            with self.subTest(request=do):
                c, world, run = self.firm()
                world.states[where].vars.pop("te_pa_st_found_str", None)
                run.saved["te_pa_fv_inv_st"] = world.states[where]
                self.founds_beside(world, run, h, do, where)
                self.assertEqual(world.firm.vars.get("te_pa_spent"), 1.0)


class ReviewGapsTest(unittest.TestCase):
    """The review of PR #2385, T1, T2 and T5 to T7: what the reviewer's mutations got past (M1, M7, M4, M8, M10)."""

    def test_the_survivor_is_loaded_whole_when_the_loaded_laboratory_ends_outside_a_walk(self):
        # T1 (M1): a robbery takes the loaded laboratory to 0 between quarters; the next sync ends its record and
        # loads the other, every field of it
        world, run, own, other = SeveralRecordsTest.two("lab", 60.0, 20.0, te_pa_rec_ceil=50.0, te_pa_rec_mark=0.0)
        firm = world.firm.vars
        self.assertIs(firm["te_pa_lab_rec"], own)
        want = dict(other.vars)
        run.saved["te_pa_home"] = world.home
        run.run("te_pa_lab_end = yes", world.firm)
        run.run("te_pa_rec_sync = { H = lab }", world.firm)
        self.assertFalse(own.alive)
        self.assertIs(firm.get("te_pa_lab_rec"), other, "no survivor was loaded")
        self.assertEqual(firm["te_pa_lab_n"], 1.0)
        for firm_name, rec_name in FIELDS["lab"].items():
            with self.subTest(field=firm_name):
                self.assertEqual(firm.get(firm_name), want.get(rec_name))

    def test_the_laboratories_modifier_stays_until_the_last_ends(self):
        # T2 (M7): one of two ending leaves the country's modifier to the walk's end; the last takes it off
        world, run, own, other = SeveralRecordsTest.two("lab", 60.0, 20.0)
        run.saved["te_pa_home"] = world.home
        removed = lambda: [e for e in run.log if e[0] == "te_pa_gen_lab_remove"]
        run.run("te_pa_lab_end = yes", world.firm)
        self.assertEqual(removed(), [], "one laboratory of two ending took the firm's modifier off")
        run.run("te_pa_rec_sync = { H = lab }", world.firm)
        self.assertIs(world.firm.vars["te_pa_lab_rec"], other)
        run.run("te_pa_lab_end = yes", world.firm)
        self.assertEqual(len(removed()), 1, "the last laboratory ending left the firm's modifier on")

    def test_the_reserve_holds_every_records_upkeep(self):
        # T5 (M4): with several of a kind, the reserve reads the kind's sum, not the loaded record's
        for h in ("found", "town", "lab"):
            with self.subTest(kind=h):
                world, run, own, other = SeveralRecordsTest.two(h, 60.0, 20.0, te_pa_rec_upk=3.0)
                firm = world.firm.vars
                firm[f"te_pa_{h}_upk"] = 5.0
                run.run(f"te_pa_rec_settle = {{ H = {h} }}", world.firm)
                self.assertEqual(run.value(f"te_pa_rec_upk_{h}_value", world.firm), 8.0)
                one = run.value("te_pa_st_reserve_value", world.firm)
                other.vars["te_pa_rec_upk"] = 4.0
                run.run(f"te_pa_rec_tally = {{ H = {h} }}", world.firm)
                self.assertGreater(run.value("te_pa_st_reserve_value", world.firm), one,
                                   "the reserve did not move with a record that is not loaded")

    def test_the_quarter_drops_a_removed_records_entry_with_several(self):
        # T6 (M8): three towns, the engine removes one that is not loaded; the kind's quarter rebuilds the list
        for visit_dead in (False, True):
            with self.subTest(visit_dead=visit_dead):
                world, run, own, other = SeveralRecordsTest.two("town", 60.0, 20.0)
                run.visit_dead = visit_dead
                third = hand_record(world, "town", world.states["A"], 30.0)
                run.run("te_pa_rec_settle = { H = town }", world.firm)
                self.assertEqual(world.firm.vars["te_pa_town_n"], 3.0)
                World.cull(third)
                run.saved["te_pa_home"] = world.home
                run.run("te_pa_rec_quarter = { H = town }", world.firm)
                self.assertTrue(all(o.alive for o in world.firm.lists["te_pa_rec_list"]),
                                "the quarter left a removed record's entry on the firm's list")
                self.assertEqual(len(live(world, "town")), 2)

    def test_a_firm_not_counted_yet_founds_a_second_only_with_a_cap_above_one(self):
        # T7 (M10): a firm whose records are not counted yet (a save from before them, until its first month) holds
        # one of each; it may found another only where its cap by size is above 1
        c = CapsAndSpanTest()
        under = [("te_pa_rec_under_cap", "=", [("H", "=", "lab")])]
        for share, ok in ((0.0, False), (0.0605, True)):
            with self.subTest(share=share):
                world, run = c.sized(share)
                world.firm.vars.pop("te_pa_lab_n")
                self.assertEqual(run.cond(under, world.firm), ok)


class TwoAtOnceTest(unittest.TestCase):
    """The owner, 2026-12-04: a firm may have two holdings of a kind building at once, so a giant fills its caps in
    about half the time. te_pa_rec_built_up = { H } holds when the firm holds none of the kind; or holds one, and it is
    full; or holds several, with fewer open than te_pa_rec_build_at_once (2) and than its count, and none founded since
    the kind's last quarter. The own verbs' gates, welfare's further town and diversifying (te_pa_dv_built) read it;
    at 1 it is PR #2385's rule, every one full."""

    STRENGTHS = (60.0, 50.0, 40.0)               # the loaded record, the strongest, first
    OWN_GATE = {"lab": "te_pa_can_found_lab_but_money", "found": "te_pa_can_endow_but_money"}

    @staticmethod
    def built(h):
        return [("te_pa_rec_built_up", "=", [("H", "=", h)])]

    def held(self, h, n, k):
        """A firm of SAP's size holding n records of kind h, the first k of them (strongest first) open, and every
        other kind one, full. Settled, so the count and the tally are the kind's."""
        world, run = CapsAndSpanTest().sized(0.0605)
        firm = world.firm.vars
        for o in KINDS:
            firm[f"te_pa_{o}_ceil"] = firm[f"te_pa_{o}"]
        firm[f"te_pa_{h}"] = self.STRENGTHS[0]
        firm[f"te_pa_{h}_ceil"] = self.STRENGTHS[0] + (10.0 if k > 0 else 0.0)
        used = {firm[f"te_pa_{h}_state"]}
        unset = [r for r in ("te_pa_rec_cut", "te_pa_rec_harsh") if r in FIELDS[h].values()]
        for i in range(1, n):
            state = next(s for s in world.states.values() if s.owner is world.home and s not in used)
            used.add(state)
            rec = hand_record(world, h, state, self.STRENGTHS[i], unset=unset)
            rec.vars["te_pa_rec_ceil"] = self.STRENGTHS[i] + (10.0 if i < k else 0.0)
        run.saved["te_pa_home"] = world.home
        run.run(f"te_pa_rec_settle = {{ H = {h} }}", world.firm)
        firm.update({"te_pa_goal": 7.0, "te_pa_seat": world.states["A"]})
        return world, run

    def test_the_number_is_one_named_value_read_in_one_place(self):
        self.assertEqual(defs("common/script_values")["te_pa_rec_build_at_once"], [("value", "=", "2")])
        readers = set()
        for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                if "te_pa_rec_build_at_once" in line and not line.lstrip().startswith("#"):
                    readers.add((path.name, line.strip()))
        self.assertEqual(readers, {("te_pa_rec_values.txt", "te_pa_rec_build_at_once = 2"),
                                   ("te_pa_rec_triggers.txt", "var:te_pa_rec_$H$_open < te_pa_rec_build_at_once"),
                                   # an organization's locals take the same two at once (test_pa_locals.py)
                                   ("te_pa_lc_triggers.txt", "te_pa_v_lc_open_n < te_pa_rec_build_at_once")})
        # every path that founds a further one of a kind by the firm's own rule reads it through te_pa_rec_built_up
        for path, name, kinds in (("common/scripted_triggers/te_pa_tech_triggers.txt",
                                   "te_pa_can_found_lab_but_money", ["lab"]),
                                  ("common/scripted_triggers/te_pa_trust_triggers.txt",
                                   "te_pa_can_endow_but_money", ["found"]),
                                  ("common/scripted_effects/te_pa_workforce_effects.txt",
                                   "te_pa_welfare_paid", ["town"]),
                                  ("common/scripted_triggers/te_pa_trust_triggers.txt",
                                   "te_pa_dv_built", ["found", "lab", "town"])):
            with self.subTest(reader=name):
                body = block_text(path, name)
                self.assertEqual(re.findall(r"te_pa_rec_built_up = \{ H = (\w+) \}", body), kinds)
                self.assertFalse(re.findall(r"te_pa_dv_full_h = \{ H = (?:found|lab|town) \}", body))

    def test_at_counts_one_to_three_with_none_one_and_two_open(self):
        for h in KINDS:
            for n in (1, 2, 3):
                for k in range(min(n, 2) + 1):
                    with self.subTest(kind=h, count=n, open=k):
                        world, run = self.held(h, n, k)
                        firm = world.firm.vars
                        self.assertEqual(firm[f"te_pa_{h}_n"], float(n))
                        if n > 1:
                            self.assertEqual(firm[f"te_pa_rec_{h}_open"], float(k), "the scenario's open records")
                        want = k < min(2, n)
                        self.assertEqual(run.cond(self.built(h), world.firm), want)
                        # diversifying's readiness, every other kind full
                        self.assertEqual(run.cond([("te_pa_dv_built", "=", "yes")], world.firm), want)
                        if h in self.OWN_GATE:
                            gate = CapsAndSpanTest.gate(run, self.OWN_GATE[h])
                            self.assertEqual(run.cond(gate, world.firm), want)
                        # te_pa_rec_build_at_once at 1: every one full
                        CapsAndSpanTest.at_once(run, 1)
                        self.assertEqual(run.cond(self.built(h), world.firm), k == 0)

    def test_a_record_with_no_ceiling_yet_is_open_and_holds_the_kind_for_the_turn(self):
        # a third founded since the kind's last quarter beside two full: open in the tally, and while it stands so the
        # firm founds no other of the kind (one founding of a kind a turn), though one open of three is below two
        for h in KINDS:
            with self.subTest(kind=h):
                world, run = self.held(h, 3, 0)
                (third,) = [r for r in live(world, h) if r.vars.get("te_pa_rec_s") == self.STRENGTHS[2]]
                self.assertTrue(run.cond(self.built(h), world.firm), "two full of three: the scenario tests nothing")
                third.vars.pop("te_pa_rec_ceil")
                run.run(f"te_pa_rec_tally = {{ H = {h} }}", world.firm)
                self.assertEqual(world.firm.vars[f"te_pa_rec_{h}_open"], 1.0)
                self.assertFalse(run.cond(self.built(h), world.firm), "a record founded this turn let another be founded")
                third.vars["te_pa_rec_ceil"] = 50.0             # its first quarter: open, with a ceiling
                run.run(f"te_pa_rec_tally = {{ H = {h} }}", world.firm)
                self.assertTrue(run.cond(self.built(h), world.firm))

    def welfare_two(self, harsh=False):
        """welfare_firm's (its town at its seat B, mild and full) with a second town of its own at A in place of the
        other firm's: open at 20 under 50, or harsh and full. A further town goes to C, then E."""
        caps = CapsAndSpanTest()
        world, run = caps.welfare_firm(0.0605)
        world.states["E"] = Obj("state", "E", owner=world.home)      # a state free for a fourth town
        second = hand_record(world, "town", world.states["A"], 20.0,
                             unset=("te_pa_rec_harsh", "te_pa_rec_harsh_q", "te_pa_rec_welfare_n"))
        second.vars["te_pa_rec_ceil"] = 20.0 if harsh else 50.0
        if harsh:
            second.vars.update({"te_pa_rec_harsh": 1.0, "te_pa_rec_welfare_n": 2.0})
        run.run("te_pa_rec_settle = { H = town }", world.firm)
        return world, run, second

    def test_welfare_founds_beside_one_town_building_and_grows_one_while_two_do(self):
        world, run, second = self.welfare_two()
        firm = world.firm.vars
        self.assertEqual((firm["te_pa_town_n"], firm["te_pa_rec_town_open"]), (2.0, 1.0))
        run.run("te_pa_welfare_paid = yes", world.firm)
        towns = live(world, "town")
        self.assertEqual(sorted(r.vars["te_pa_rec_state"].name for r in towns), ["A", "B", "C"],
                         "welfare founded no further town beside one building")
        # the new town's first quarter writes its ceiling: two of three are open, so the year grows a town held
        (new,) = [r for r in towns if r.vars["te_pa_rec_state"] is world.states["C"]]
        new.vars["te_pa_rec_ceil"] = 50.0
        grown, founded = run.calls["te_pa_rec_load_welfare"], run.calls["te_pa_town_found_at"]
        run.run("te_pa_welfare_paid = yes", world.firm)
        self.assertEqual(firm["te_pa_rec_town_open"], 2.0)
        self.assertEqual(len(live(world, "town")), 3, "welfare founded a town while two were building")
        self.assertEqual((run.calls["te_pa_rec_load_welfare"] - grown, run.calls["te_pa_town_found_at"] - founded),
                         (1, 0))

    def test_welfares_year_still_goes_to_a_harsh_town_first(self):
        # two towns, both full, one harsh: none is open, but the year softens the harsh town and founds nothing
        world, run, second = self.welfare_two(harsh=True)
        self.assertEqual(world.firm.vars["te_pa_rec_town_open"], 0.0)
        run.run("te_pa_welfare_paid = yes", world.firm)
        run.run("te_pa_rec_sync = { H = town }", world.firm)
        self.assertEqual(len(live(world, "town")), 2, "welfare founded a town while one was harsh")
        self.assertEqual(second.vars.get("te_pa_rec_welfare_n"), 3.0, "the harsh town did not take the year")

    def test_diversifying_a_further_one_beside_one_building_and_a_first_only_with_every_one_full(self):
        world, run = self.held("lab", 2, 1)
        firm = world.firm.vars
        ready = CapsAndSpanTest.gate(run, "te_pa_dv_ready")
        first = lambda h: run.cond([("te_pa_dv_first", "=", [("H", "=", h)])], world.firm)
        self.assertTrue(run.cond(ready, world.firm), "a large firm with one of two laboratories building")
        self.assertTrue(first("lab"))
        # a kind it holds none of: only once every holding is full
        firm.pop("te_pa_found")
        run.run("te_pa_rec_sync = { H = found }", world.firm)
        self.assertEqual(live(world, "found"), [])
        self.assertTrue(run.cond(ready, world.firm))
        self.assertFalse(first("found"), "a first foundation while a laboratory had room")
        firm["te_pa_lab_ceil"] = firm["te_pa_lab"]          # the open one, the loaded, at its ceiling
        run.run("te_pa_rec_settle = { H = lab }", world.firm)
        self.assertEqual(firm["te_pa_rec_lab_open"], 0.0)
        self.assertTrue(first("found"))
        # two building: not ready
        world, run = self.held("lab", 3, 2)
        self.assertFalse(run.cond(CapsAndSpanTest.gate(run, "te_pa_dv_ready"), world.firm))


class SeveralShownTest(unittest.TestCase):
    """Step 3d: what the cards, the Map Room and the hovers read with several of a kind."""

    def test_the_tally_keeps_the_worst_status(self):
        for h in ("found", "town", "lab"):
            with self.subTest(kind=h):
                world, run, own, other = SeveralRecordsTest.two(h, 60.0, 20.0, te_pa_rec_st=1.0)
                firm = world.firm.vars
                firm[f"te_pa_{h}_st"] = 0.0
                run.run(f"te_pa_rec_sync = {{ H = {h} }}", world.firm)
                run.run(f"te_pa_rec_tally = {{ H = {h} }}", world.firm)
                self.assertEqual(firm[f"te_pa_rec_{h}_worst"], 1.0, "an unpaid weaker record shows on the head")
                other.vars["te_pa_rec_st"] = 2.0
                run.run(f"te_pa_rec_tally = {{ H = {h} }}", world.firm)
                self.assertEqual(firm[f"te_pa_rec_{h}_worst"], 2.0)
                run.run(f"te_pa_rec_untally = {{ H = {h} }}", world.firm)
                self.assertNotIn(f"te_pa_rec_{h}_worst", firm)

    def test_the_map_marks_every_laboratory(self):
        world, run, own, other = SeveralRecordsTest.two("lab", 60.0, 20.0)
        run.run("te_pa_abroad_firm_quarter = yes", world.firm)
        marked = [s for s in world.states.values() if "te_pa_st_lab" in s.vars]
        self.assertEqual(len(marked), 2, "both laboratories' states")
        self.assertIn(other.vars["te_pa_rec_state"], marked)

    def test_a_record_row_reads_its_firms_span_and_count(self):
        world, run, own, other = SeveralRecordsTest.two("lab", 60.0, 20.0)
        self.assertEqual(run.value("te_pa_page_rec_span", other), 1.5)
        self.assertEqual(run.value("te_pa_page_rec_n", other), 2.0)
        # the research figure on a weaker laboratory's row is the strongest's, as the firm's research reads it
        self.assertEqual(run.value("te_pa_row_lab_research", other), 0.6)


SC_READ = re.compile(r"ScriptContainer\.(?:GetVariableValue|HasVariable|MakeScope\.Var)\(\s*'(\w+)'\s*\)")
SC_VALUE = re.compile(r"ScriptContainer\.MakeScope\.ScriptValue\(\s*'(\w+)'\s*\)")
SGUI = re.compile(r"GetScriptedGui\(\s*'(\w+)'\s*\)")
ROW_SCOPE = "AddScope( 'te_pa_row', ScriptContainer.MakeScope )"
ROW_READ = re.compile(r"scope:te_pa_row(?:\s*\??=\s*\{\s*|\.)var:(\w+)")
# Read on a record row and not written by te_pa_rec_show, each with its writer.
NOT_SHOWN = {"te_pa_rec_firm": "te_pa_rec_make writes it; the rows' filter reads it to show the page's firm's records",
             **{f"te_pa_r_{h}_n": "the holding's hover names the firm row's count; on a record it reads 0 and its line "
                                  "stays hidden (te_pa_chip_<h>_many)" for h in ("found", "town", "lab")}}


def src(rel):
    """A file of the tree under test, else of this checkout (the mutation checks copy only common/)."""
    return ROOT / rel if (ROOT / rel).exists() else HERE / rel


def braced(text, start):
    """The block whose opening brace is the first at or after start, braces included."""
    i = text.index("{", start)
    depth = 0
    for j in range(i, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
    raise ValueError("unclosed block")


class RecordRowsReadTest(unittest.TestCase):
    """Every figure the town's, foundation's and laboratory's record rows read, in the GUI, in the loc of their texts
    and hovers, in the script values those call and in the scripted GUI they pass the record to, is one te_pa_rec_show
    writes on the record. The laboratory row's hover once read te_pa_r_lab_tp, which only the firm's row had, and showed
    +0%."""

    @classmethod
    def setUpClass(cls):
        cls.gui = pa_gui(src("gui").parent)
        cls.gui_all = "\n".join(p.read_text(encoding="utf-8-sig") for p in sorted(src("gui").glob("te_*.gui")))
        cls.loc = {}
        for path in sorted(src("localization/english").rglob("*_l_english.yml")):
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                m = re.match(r'\s+([\w.\-]+):\d*\s+"(.*)"\s*$', line)
                if m:
                    cls.loc[m.group(1)] = m.group(2)
        cls.texts = {}
        for folder in ("common/script_values", "common/scripted_triggers", "common/scripted_guis"):
            for path in sorted(src(folder).glob("te_pa_*.txt")):
                text = path.read_text(encoding="utf-8-sig")
                for m in re.finditer(r"^(\w+)\s*=\s*\{", text, re.M):
                    cls.texts.setdefault(folder, {})[m.group(1)] = braced(text, m.start())

    @classmethod
    def tearDownClass(cls):
        cls.gui = cls.gui_all = cls.loc = cls.texts = None

    def row_text(self, h):
        """A record row of kind h: the item under the card's list of the firm's records (te_pa_rec_list:
        issue #2383), with the bodies of the types and
        templates it uses."""
        card = braced(self.gui, self.gui.index(f"type te_pa_card_{h} = "))
        row = braced(card, card.index("item = {", card.index("GetList('te_pa_rec_list')")))
        out, seen, todo = [row], set(), [row]
        while todo:
            text = todo.pop()
            for name in set(re.findall(r"\b(\w+)\s*=\s*\{", text)) | set(re.findall(r"using\s*=\s*(\w+)", text)):
                m = re.search(rf"^\s*(?:type\s+{name}\s*=\s*\w+|template\s+{name})\s*\{{", self.gui_all, re.M)
                if m and name not in seen:
                    seen.add(name)
                    body = braced(self.gui_all, m.start())
                    out.append(body)
                    todo.append(body)
        return "\n".join(out)

    def value_reads(self, name, seen):
        """The variables a script value reads in its own scope, through the values it names."""
        body = self.texts["common/script_values"].get(name)
        if body is None or name in seen:
            return set()
        seen.add(name)
        # what a block in another scope reads (var:te_pa_rec_firm ?= { ... }, the firm's) is not the record's
        body = re.sub(r"var:\w+ \?= \{[^{}]*\}", "", " ".join(body.split()))
        reads = set(re.findall(r"(?<![\w.:])var:(\w+)", body)) | set(re.findall(r"has_variable\s*=\s*(\w+)", body))
        for other in set(re.findall(r"\b(te_\w+)\b", body)):
            reads |= self.value_reads(other, seen)
        return reads

    def sgui_row_reads(self, name):
        """What a scripted GUI reads from scope:te_pa_row, in its body and the scripted triggers it names."""
        texts = [self.texts["common/scripted_guis"][name]]
        seen, reads = set(), set()
        while texts:
            text = texts.pop()
            reads |= set(ROW_READ.findall(text))
            for other in set(re.findall(r"\b(te_\w+)\s*=", text)):
                if other in self.texts["common/scripted_triggers"] and other not in seen:
                    seen.add(other)
                    texts.append(self.texts["common/scripted_triggers"][other])
        return reads

    def reads(self, h):
        """Every name a record row of kind h reads on the record."""
        text = self.row_text(h)
        reads, values, done = set(SC_READ.findall(text)), set(SC_VALUE.findall(text)), set()
        if ROW_SCOPE in text:
            for name in SGUI.findall(text):
                reads |= self.sgui_row_reads(name)
        todo = [k for k in re.findall(r"""["']([A-Za-z_]\w*)["']""", text) if k in self.loc]
        while todo:
            key = todo.pop()
            if key in done or key.startswith("concept_"):
                continue
            done.add(key)
            body = self.loc[key]
            reads |= set(SC_READ.findall(body))
            values |= set(SC_VALUE.findall(body))
            todo +=[k for k in re.findall(r"""[$']([A-Za-z_]\w*)[$']""", body) if k in self.loc]
        seen = set()
        for value in values:
            reads |= self.value_reads(value, seen)
        return reads

    def shown(self, h):
        """What te_pa_rec_show writes on a record of kind h, run on a firm with every figure and a row."""
        world = World().old_figures()
        run = runner(world)
        rec = Obj("container", "probe", tags=("te_pa_rec", f"te_pa_rec_{h}"))
        run.saved["te_pa_rec_firm"] = world.firm
        run.run(f"te_pa_rec_show = {{ H = {h} }}", rec)
        return set(rec.vars)

    def test_every_figure_a_record_row_reads_is_on_the_record(self):
        for h in KINDS:
            with self.subTest(kind=h):
                reads = self.reads(h)
                # the walk found the row's figures, its hover's and the ceiling breakdown's (not vacuous)
                for name in (f"te_pa_r_{h}", f"te_pa_r_{h}_state", f"te_pa_r_{h}_ceil", f"te_pa_r_ct_{h}_base",
                             f"te_pa_r_{h}_dy", "te_pa_rec_firm"):
                    self.assertIn(name, reads)
                missing = reads - self.shown(h) - set(NOT_SHOWN)
                self.assertFalse(missing, f"a record row of kind {h} reads what te_pa_rec_show does not write on the "
                                          f"record: {sorted(missing)}")
        # Break the Town is given the record as te_pa_row, and its scripted GUI reads the firm from it
        self.assertIn("te_pa_r_firm", self.reads("town"))


if __name__ == "__main__":
    unittest.main()
