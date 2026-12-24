"""Private Actors, the rule back on resumes every section's waits (issue #2168; docs/systems/mod_systems/
private_actors.md § The Rule).

The owner's rule for game rules is that off pauses and on resumes. The teardown records the month the rule went off
(te_pa_off_month on each country; te_pa_off_month_world once for the world), and the first pulse back moves every kept
month stamp on by the months off: a firm's and a country's in te_pa_resume (te_pa_month_shift, the country's gap), a
state's and a concession slot's in te_pa_resume_world (te_pa_month_shift_state and te_pa_month_shift_slot, the world's
gap), which runs at the first pulse of either kind, country or state, before anything reads a stamp.

What is pinned here:

- the sweep: every variable a te_pa_ file sets from the month index (directly, through a script value that starts from
  it or sets it in an if branch, through a helper's parameter, or copied from another stamp; in a scripted effect, an
  event, a scripted GUI or an on_action), and every one it compares with the month index, is either moved by a resume
  or on NOT_MOVED, a short list with each one's reason; a stamp added later with neither fails;
- NOT_MOVED holds no stale name, and each name it gives as dropped by the teardown is dropped by it;
- each section's resume moves exactly its list (in the manner of test_private_actors_petition.PledgeKeptTest), is
  called from te_pa_resume or te_pa_resume_world, and the teardown drops none of what it moves;
- the world's resume: recorded once by the teardown, run first in the country pulse and the state pulse, the gap
  never below 0, the two globals gone after, the helpers' state and slot forms.

Run: .venv/bin/python -m pytest test_private_actors_resume.py -q
"""

import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
MI = "te_history_month_index"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"

# Month stamps no resume moves, each with its reason. A name here must be one the sweep finds.
DROPPED_BY_TEARDOWN = {
    # retrenchment ends with the rule (te_pa_relief_teardown)
    "te_pa_retrench_month",
    # an election awaiting its settlement is let go (te_pa_politics_teardown)
    "te_pa_elect_end",
    # the petition's record closes (te_pa_pt_close)
    "te_pa_pt_end",
    # the state card's lines go, once for the world (te_pa_cards_teardown)
    "te_pa_st_cards_q",
}
NOT_MOVED = {
    # foreign backing: the month the operation abroad last wrote its backing, rewritten each month while the operation
    # runs; the rule off ends the operation (its pact needs te_pa_on), so the backing lapses rather than waits
    "te_pa_fb_month": "rewritten each month by the operation abroad, which the rule off ends",
    "te_pa_ub_month": "rewritten each month by the operation abroad, which the rule off ends",
    # the operation's month write, shared by funding (K fb) and undermining (K ub): te_pa_fb_op_month
    "te_pa_<P>_month": "te_pa_fb_month and te_pa_ub_month, written by one effect for both operations (above)",
    # a ledger entry's month, and the month a firm began to keep a concession quietly, which its exposure's ledger
    # line carries: dates in the record, not waits
    "te_pa_l_month": "a date in the record",
    # the self-check rb_ig_share's last low read: only told apart from the present month, so a pause changes nothing
    "te_rb_sc_ig_month": "a self-check's last read, compared for sameness and not for time passed",
    # Build Works: the yearly roll of the pool's spending through works (a roll due while the rule was off comes at the
    # first quarter back), and a works' end month (the teardown stops every works, te_pa_wk_end_now)
    "te_pa_wk_roll_at": "the yearly roll of a tally, taken at the first quarter back",
    "te_pa_wk_end": "a works under way, which the teardown stops (te_pa_wk_end_now)",
    # the Year in Brief's calendar (te_pa_brief_effects.txt): its period's first month, the span the brief on show
    # covers, and the next roll. A brief due while the rule was off is drawn up at the first pulse after it, over the
    # whole span, months off and all, and the next falls in January again: no wait to keep
    "te_pa_br_from": "a date in the record", "te_pa_br_months": "a span, not a stamp",
    "te_pa_br_next": "a calendar date, January",
    "te_pa_pr_quiet_since": "a date in the record",
    # the rule's own marks: the month it went off, for the gap
    "te_pa_off_month": "the rule's mark",
    "te_pa_off_month_world": "the rule's mark",
    # the month a slot's Involvement tally was last faded (issue #2171): the engine's decay of Involvement runs while
    # the rule is off, so the fade counts the months off too
    "te_pa_c<N>_inv_m": "the engine's decay runs on",
    # a slot's work copies, loaded from the slot and dropped within one effect (te_pa_cn_load, te_pa_cn_unload)
    "te_pa_cn_w_bribe": "a work copy", "te_pa_cn_w_force": "a work copy", "te_pa_cn_w_nat": "a work copy",
    "te_pa_cn_w_pledge": "a work copy", "te_pa_cn_w_cm_x": "a work copy",
    # the month of a state's last Invest Here pulse: written beside the count of firms leaning there and dropped with
    # the mark, and read by nothing, so no wait hangs on it
    "te_pa_st_ih_q": "a pulse's own date, read by nothing",
    # the actor chassis S4 (§ 7.4): the month a movement actor's record was made, a date in the record, never shifted;
    # the ma_revolution self-check's mark, a record's te_pa_ma_born
    "te_pa_ma_born": "a date in the record",
    "te_pa_ma_rev_<P>": "a self-check's mark: a record's date",
    "te_pa_ma_rev_want": "a self-check's mark: a record's date",
    # Organizations C (§ 14): the ranking's copy of the challenged slot's month taken, set and dropped within
    # te_pa_org_slots_rank
    "te_pa_slot_tgt_since": "a work copy",
    # F3 of the 2026-12-07 play-test feedback: a row's copy of the record's te_pa_fv_touch (which te_pa_favor_resume
    # and te_pa_gen_ma_stamps_shift move), written afresh from the record at every sync of the row (te_pa_row_sync)
    "te_pa_r_fv_touch": "the row's copy, written from the record at each sync",
    # F6 of the 2026-12-07 play-test feedback: the month of a firm's last research grant, which its row copies for the
    # card and the country's total reads: a date in the record
    "te_pa_rs_last_month": "a date in the record",
    # a Criminal Network's rare events (step 3b): the month each last fired, on the country, a once-in-ten-years guard
    # against repeats; counting the months the rule was off toward it only lets an event come back sooner after them
    **{f"te_crim_ev{n}_at": "a rare event's guard against repeats" for n in (1, 2, 3)},
    **{name: "dropped by the teardown" for name in DROPPED_BY_TEARDOWN},
}
# A self-check's arming month (te_pa_sc_*): a once-a-game reading, not a wait. The movement host's mirror
# (te_pa_mam_*, the actor chassis S4): a stamp copied there moves at the attach that gives the record back, by the
# months since the mirror's own month (te_pa_mam_month_<type>), which is the wait's start and never moves, so the
# resume must not move either.
NOT_MOVED_PREFIX = ("te_pa_sc_", "te_pa_mam_")
# The actor chassis S4: the movement actors' stamps (private_actors_config.MA_MONTH_STAMPS), which te_pa_resume's
# walk over the movement actors moves through the generated te_pa_gen_ma_stamps_shift.
MA_STAMPS_SHIFT = "te_pa_gen_ma_stamps_shift"
# The container host: a container type's own stamps (private_actors_config.CA_MONTH_STAMPS), which te_pa_ca_resume
# moves through the generated te_pa_gen_ca_stamps_shift after the shared ones.
CA_STAMPS_SHIFT = "te_pa_gen_ca_stamps_shift"

# Each section's resume and what it moves (a slot's field as te_pa_c<N>_<field>).
SECTIONS = {
    "te_pa_trust_resume": {"te_pa_stall_month", "te_pa_stall_law_month"},
    "te_pa_trust_state_resume": {"te_pa_st_found_q"},
    # the privileges spec (§ 4.3): a firm's grants, each its month, and the AI's wait before it names a firm again;
    # its package 3: the oversight and the golden share, each its month, and the end of a covert warrant's scandal;
    # and, since #2455, the month each of the three grants that pay Favor last paid it
    "te_pa_pv_resume": {"te_pa_charter", "te_pa_levy", "te_pa_pv_champ", "te_pa_pv_seat", "te_pa_pv_proc",
                        "te_pa_pv_champ_fv_month", "te_pa_pv_seat_fv_month", "te_pa_pv_proc_fv_month",
                        "te_pa_pv_proc_paid", "te_pa_pv_rsg", "te_pa_pv_ext", "te_pa_pv_tax", "te_pa_pv_llc",
                        "te_pa_pv_rsg_fv_month", "te_pa_pv_ext_fv_month", "te_pa_pv_tax_fv_month",
                        "te_pa_pv_llc_fv_month", "te_pa_pv_tax_paid", "te_pa_pv_ai_again", "te_pa_pv_ovs",
                        "te_pa_pv_gold", "te_pa_pv_ip", "te_pa_pv_scandal_until",
                        # the firm liabilities of 2026-12-08
                        "te_pa_pv_scr", "te_pa_pv_util", "te_pa_pv_lcd", "te_pa_pv_pol"},
    "te_pa_workforce_resume": {"te_pa_arb_until", "te_pa_sb_barred_until", "te_pa_sb_secret_until"},
    "te_pa_workforce_state_resume": {"te_pa_st_sb_until", "te_pa_st_town_q"},
    "te_pa_tech_resume": {"te_pa_lab_again"},
    "te_pa_relief_resume": {"te_pa_bold_swing_until", "te_pa_rl_until", "te_pa_rl_pay_from", "te_pa_rl_paid_month",
                            "te_pa_relief_again"},
    "te_pa_relief_state_resume": {"te_pa_st_lift_q"},
    "te_pa_abroad_resume": {"te_pa_ex_again", "te_pa_cn_again"},
    # Build Works (te_pa_wk_effects.txt): the wait before a firm looks for another site
    "te_pa_wk_resume": {"te_pa_wk_again"},
    "te_pa_abroad_state_resume": {"te_pa_c<N>_q", "te_pa_c<N>_bribe", "te_pa_c<N>_force", "te_pa_c<N>_nat",
                                  "te_pa_st_post_q", "te_pa_st_post_back"},
    "te_pa_protect_resume": {"te_pa_pr_pb_until", "te_pa_pr_rv_until", "te_pa_pr_play_until", "te_pa_pr_again",
                             "te_pa_gp_until", "te_pa_gp_pressed"},
    "te_pa_protect_state_resume": {"te_pa_c<N>_back", "te_pa_c<N>_pledge", "te_pa_c<N>_cm", "te_pa_c<N>_cm_x",
                                   "te_pa_c<N>_inq"},
    "te_pa_politics_resume": {"te_pa_speed_law_month", "te_pa_speed_month", "te_pa_press_again",
                                    "te_pa_bet_until"},
    "te_pa_rights_resume": {"te_pa_rp_until", "te_pa_rights_again"},
    # Organizations A1b: Emergency Measures' month, the clock of their lapse, and the underground alert's month
    # B2 (§ 21.19): an attack on civilians' window, its end and its month (te_pa_org_deed_resume)
    # B1 (§ 10.9): the country's last March, whichever organization marched
    "te_pa_osa_resume": {"te_pa_c_emergency", "te_pa_c_em_none_since", "te_pa_c_under_month", "te_pa_c_deed_until",
                         "te_pa_c_deed_month", "te_pa_org_march_cn_next"},
    # Organizations C (§ 14): each identity slot's month taken, through te_pa_gen_ma_each_slot
    "te_pa_org_slots_resume": {"te_pa_mai<P>_since"},
}
COUNTRY_RESUMES = {"te_pa_trust_resume", "te_pa_pv_resume", "te_pa_workforce_resume", "te_pa_tech_resume",
                   "te_pa_relief_resume", "te_pa_abroad_resume", "te_pa_protect_resume", "te_pa_wk_resume"}
STATE_RESUMES = {"te_pa_trust_state_resume", "te_pa_workforce_state_resume", "te_pa_relief_state_resume",
                 "te_pa_abroad_state_resume", "te_pa_protect_state_resume"}
# The sections written into te_pa_resume and te_pa_resume_world's bodies, and what those two move of their own (the
# rivals', the politics waits' and the organizations' strike and sabotage stamps, sections the list above never named)
INLINED_INTO = {
    "te_pa_trust_resume": "te_pa_resume", "te_pa_workforce_resume": "te_pa_resume", "te_pa_tech_resume": "te_pa_resume",
    "te_pa_relief_resume": "te_pa_resume", "te_pa_protect_resume": "te_pa_resume",
    "te_pa_politics_resume": "te_pa_resume", "te_pa_rights_resume": "te_pa_resume", "te_pa_osa_resume": "te_pa_resume",
    "te_pa_workforce_state_resume": "te_pa_resume_world", "te_pa_protect_state_resume": "te_pa_resume_world",
}
HOST_OWN = {
    "te_pa_resume": {"te_pa_pl_back_until", "te_pa_pl_set_month", "te_pa_pl_speed_month", "te_pa_pl_until",
                     "te_pa_press_disc_month", "te_pa_rv_again",
                     # the late-era holdings' waits (te_pa_late_effects.txt)
                     "te_pa_lch_again", "te_pa_sec_again", "te_pa_lob_again",
                     "te_pa_dat_again", "te_pa_off_again"},
    "te_pa_resume_world": {"te_pa_st_cboy_until", "te_pa_st_csab_until", "te_pa_st_strike_until"},
}


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse_path(path: Path) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + path.read_text(encoding="utf-8-sig") + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (op, value) in part.items():
                if isinstance(op, list):
                    yield from zip([key] * len(op), op, value)
                else:
                    yield key, op, value


def walk(node):
    for key, op, value in items(node):
        yield key, op, value
        if isinstance(value, (dict, list)):
            yield from walk(value)


def load(folder: str) -> dict:
    # te_rb_: Phase 2's Regional Blocs, a container type whose stamps (private_actors_config.CA_MONTH_STAMPS) its own
    # files write; te_crim_: Phase 3's Criminal Networks, whose privileges' stamps (step 4a) its own files write too
    out = {}
    for path in sorted([*(ROOT / folder).glob("te_pa_*.txt"), *(ROOT / folder).glob("te_rb_*.txt"),
                        *(ROOT / folder).glob("te_crim_*.txt")]):
        for key, (_op, value) in parse_path(path).items():
            out[key] = value
    return out


def block(rel: str, name: str) -> str:
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return body[start:end]


def norm(name: str) -> str:
    """A slot's field (te_pa_c1_x, te_pa_c2_x, te_pa_c$N$_x) as te_pa_c<N>_x; any other parameter as <P>."""
    name = re.sub(r"^te_pa_c(?:1|2|\$N\$)_", "te_pa_c<N>_", name)
    return re.sub(r"\$[A-Z_0-9]+\$", "<P>", name)


class Sweep:
    """The month-stamped variables of the te_pa_ files, written or compared."""

    def __init__(self):
        self.values = load("common/script_values")
        self.effects = load("common/scripted_effects")
        self.triggers = load("common/scripted_triggers")
        # where a variable can be set: the scripted effects, and (the second review of #2168) the events, the scripted
        # GUIs and the on_actions, none of which sets a month stamp today but any of which could
        self.writers = {**self.effects, **load("events"), **load("common/scripted_guis"), **load("common/on_actions")}
        bodies = {**self.writers, **self.triggers, **self.values}
        self.stamps = self._stamp_values()
        # every call of a scripted effect or trigger with its single-token arguments
        self.calls = {}
        # and the effect each call sits in, so an argument that is itself a parameter ($VAR$ passed on) is followed up
        # one more level (te_pa_pv_impose_neg passes its VAR to te_pa_pv_liab_set, which stamps it)
        self.call_sites = {}
        for name, body in bodies.items():
            if isinstance(body, str):
                continue
            for key, _op, value in walk(body):
                if (key in self.effects or key in self.triggers) and isinstance(value, (dict, list)):
                    args = {k: v for k, _o, v in items(value) if isinstance(v, str)}
                    self.calls.setdefault(key, []).append(args)
                    self.call_sites.setdefault(key, []).append((args, name))
        self.written = self._written()
        self.read = self._read(bodies)

    def _relative(self, body) -> bool:
        return any(k == "subtract" and isinstance(v, str)
                   and (v == MI or v in self.stamps or v.startswith(("var:", "global_var:")))
                   for k, _o, v in items(body))

    def _is_stamp(self, body) -> bool:
        if isinstance(body, str):
            return body == MI or body in self.stamps
        first = next((v for k, _o, v in items(body) if k == "value"), None)
        if isinstance(first, str) and (first == MI or first in self.stamps):
            return not self._relative(body)
        if isinstance(first, (dict, list)) and self._is_stamp(first):
            return True
        adds = [v for k, _o, v in items(body) if k == "add" and isinstance(v, str)]
        if any(a == MI or a in self.stamps for a in adds) and not self._relative(body):
            return True
        # the month index set in a branch (value = 0 if = { limit = { ... } value = te_history_month_index add = N }):
        # a stamp where the branch is one (the second review of #2168)
        return any(isinstance(v, (dict, list)) and self._is_stamp(v)
                   for k, _o, v in items(body) if k in ("if", "else_if", "else"))

    def _stamp_values(self) -> set:
        self.stamps = set()
        grown = True
        while grown:
            grown = False
            for name, body in self.values.items():
                if name not in self.stamps and self._is_stamp(body):
                    self.stamps.add(name)
                    grown = True
        return self.stamps

    def _expand(self, name: str, caller: str, depth: int = 0) -> set:
        params = re.findall(r"\$([A-Z_0-9]+)\$", name)
        if not params or name.startswith("te_pa_c$N$_"):
            return {norm(name)}
        out = set()
        for args, site in self.call_sites.get(caller, []):
            expanded = name
            for param in params:
                if param in args:
                    expanded = expanded.replace(f"${param}$", args[param])
            if "$" in expanded and depth < 3 and not expanded.startswith("te_pa_c$N$_"):
                out |= self._expand(expanded, site, depth + 1)
            else:
                out.add(norm(expanded))
        return out or {norm(name)}

    def _value_is_stamp(self, value, written: set) -> bool:
        if isinstance(value, str):
            if value == MI or value in self.stamps:
                return True
            copy = re.match(r"(?:scope:[a-z_0-9]+\.)?var:(.+)$", value)
            return bool(copy and norm(copy.group(1)) in written)
        return self._is_stamp(value)

    def _written(self) -> set:
        written = set()
        for _round in range(4):
            for caller, body in self.writers.items():
                if isinstance(body, str):
                    continue
                for key, _op, value in walk(body):
                    if key not in ("set_variable", "change_variable", "set_global_variable") \
                            or not isinstance(value, (dict, list)):
                        continue
                    fields = {k: v for k, _o, v in items(value)}
                    name = fields.get("name")
                    if not isinstance(name, str):
                        continue
                    new = fields.get("value", fields.get("add"))
                    stamp = self._value_is_stamp(new, written)
                    if not stamp and isinstance(new, str) and "$" in new:
                        param = re.findall(r"\$([A-Z_0-9]+)\$", new)
                        stamp = any(param and args.get(param[0]) and self._value_is_stamp(args[param[0]], written)
                                    for args in self.calls.get(caller, []))
                    if stamp:
                        written |= self._expand(name, caller)
        return written

    def _read(self, bodies: dict) -> set:
        readers = {}
        for name, body in self.values.items():
            first = body if isinstance(body, str) else next(
                (v for k, _o, v in walk(body) if k == "value" and isinstance(v, str) and v.startswith("var:")), None)
            if isinstance(first, str) and first.startswith("var:"):
                readers[name] = first[4:]
        read = set()
        for caller, body in bodies.items():
            if isinstance(body, str):
                continue
            for key, op, value in walk(body):
                if op not in ("<", ">", "<=", ">=") or not isinstance(value, str):
                    continue
                sides = (key, value)
                if not any(side == MI or side in self.stamps for side in sides):
                    continue
                for side in sides:
                    if side.startswith("var:"):
                        read |= self._expand(side[4:], caller)
                    elif side in readers:
                        read.add(norm(readers[side]))
        return {name for name in read if "<P>" not in name}

    def all(self) -> set:
        return self.written | self.read


def ma_month_stamps(shift: str = MA_STAMPS_SHIFT) -> set:
    """The movement actors' month stamps (private_actors_config.MA_MONTH_STAMPS), as the generator writes them into
    te_pa_gen_ma_stamps_shift, or a container type's (CA_MONTH_STAMPS, te_pa_gen_ca_stamps_shift): the variables its
    change_variable lines move."""
    body = block("common/scripted_effects/te_pa_gen_effects.txt", shift)
    return set(re.findall(r"change_variable = \{ name = (\w+) add = scope:te_pa_home\.var:te_pa_ma_gap \}", body))


def shifted(effects: dict, start: str) -> set:
    """What an effect and the effects it reaches move: te_pa_month_shift's and its state form's VAR, the slot form's
    FIELD as te_pa_c<N>_<field>."""
    seen, todo, out = set(), [start], set()
    helpers = {"te_pa_month_shift", "te_pa_month_shift_state", "te_pa_month_shift_slot"}
    while todo:
        name = todo.pop()
        if name in seen or name not in effects or name in helpers:
            continue
        seen.add(name)
        for key, _op, value in walk(effects[name]):
            if key in (MA_STAMPS_SHIFT, CA_STAMPS_SHIFT):
                out |= ma_month_stamps(key)
            if key in ("te_pa_month_shift", "te_pa_month_shift_state") and isinstance(value, (dict, list)):
                out.add(norm(dict((k, v) for k, _o, v in items(value))["VAR"]))
            elif key == "te_pa_month_shift_slot" and isinstance(value, (dict, list)):
                out.add("te_pa_c<N>_" + dict((k, v) for k, _o, v in items(value))["FIELD"])
            elif key in effects:
                todo.append(key)
            elif key == "DO" and isinstance(value, str) and value in effects:
                # an effect handed to a dispatcher (te_pa_gen_ma_each_slot = { DO = <effect> }), which calls it as $DO$
                todo.append(value)
    return out


def dropped(effects: dict, start: str) -> set:
    """Every variable an effect and those it reaches remove: te_pa_drop's VAR and remove_variable."""
    seen, todo, out = set(), [start], set()
    while todo:
        name = todo.pop()
        if name in seen or name not in effects:
            continue
        seen.add(name)
        for key, _op, value in walk(effects[name]):
            if key == "te_pa_drop" and isinstance(value, (dict, list)):
                out.add(norm(dict((k, v) for k, _o, v in items(value))["VAR"]))
            elif key == "remove_variable" and isinstance(value, str):
                out.add(norm(value))
            elif key in effects:
                todo.append(key)
    return out


class ResumeSweepTest(unittest.TestCase):
    """Every month stamp is moved by a resume or named, with its reason, as one that must not move."""

    @classmethod
    def setUpClass(cls):
        cls.sweep = Sweep()
        cls.effects = cls.sweep.effects
        cls.moved = shifted(cls.effects, "te_pa_resume") | shifted(cls.effects, "te_pa_resume_world")

    def test_the_sweep_finds_the_known_stamps(self):
        # the sweep's own reach: one stamp of each kind it must find (direct, through a value, a slot's field, a
        # helper's parameter, a copy, a comparison only)
        found = self.sweep.all()
        for name in ("te_pa_stall_month", "te_pa_rl_until", "te_pa_c<N>_q", "te_pa_c<N>_back", "te_pa_fv_ts_out",
                     "te_pa_st_post_back", "te_pa_fv_lg_1", "te_pa_suit_immune_until"):
            with self.subTest(name=name):
                self.assertIn(name, found)

    def test_the_sweep_reads_branches_and_every_writer(self):
        # the second review of #2168: a month index set in an if branch is a stamp, one read against a stamp in a
        # branch is not; and the writers walked are the events, the scripted GUIs and the on_actions too
        p = ParadoxFileParser()

        def body(src):
            return p.parse_object(p.tokenize(src))[0]

        self.assertTrue(self.sweep._is_stamp(body(
            "{ value = 0 if = { limit = { always = yes } value = te_history_month_index add = 12 } }")))
        self.assertFalse(self.sweep._is_stamp(body(
            "{ value = 0 if = { limit = { always = yes } value = te_history_month_index subtract = var:te_pa_x } }")))
        self.assertTrue(any(name.startswith("te_pa.") for name in self.sweep.writers))
        for folder in ("events", "common/scripted_guis"):
            with self.subTest(folder=folder):
                self.assertTrue(set(load(folder)) <= set(self.sweep.writers))

    def test_every_stamp_is_moved_or_named_as_kept_still(self):
        missing = sorted(name for name in self.sweep.all()
                         if name not in self.moved and name not in NOT_MOVED
                         and not name.startswith(NOT_MOVED_PREFIX))
        self.assertEqual(missing, [], "a month-stamped variable no resume moves: add it to its section's "
                                      "te_pa_<section>_resume (or _state_resume), or to NOT_MOVED with its reason")

    def test_the_lists_hold_no_stale_name(self):
        found = self.sweep.all()
        self.assertEqual(sorted(set(NOT_MOVED) - found), [], "NOT_MOVED names a variable no te_pa_ file stamps")
        self.assertEqual(sorted(self.moved - found), [], "a resume moves a variable no te_pa_ file stamps")
        self.assertFalse(self.moved & set(NOT_MOVED))

    def test_the_teardown_drops_what_the_list_says_it_drops(self):
        gone = dropped(self.effects, "te_pa_teardown")
        self.assertEqual(sorted(DROPPED_BY_TEARDOWN - gone), [])


class SectionResumeTest(unittest.TestCase):
    """Each section's resume moves exactly its list, is called, and moves nothing the teardown drops."""

    @classmethod
    def setUpClass(cls):
        cls.effects = load("common/scripted_effects")

    def test_each_section_moves_its_list(self):
        merged = {}
        for name, expected in SECTIONS.items():
            if name in INLINED_INTO:
                merged.setdefault(INLINED_INTO[name], set()).update(expected)
                continue
            with self.subTest(resume=name):
                self.assertEqual(shifted(self.effects, name), expected)
        # a section written into its resume's body moves its list there, beside the sections that resume still calls
        for host, expected in merged.items():
            calls = {k for k, _o, _v in walk(self.effects[host]) if k in self.effects}
            for name in calls:
                expected = expected | shifted(self.effects, name)
            with self.subTest(resume=host):
                self.assertEqual(shifted(self.effects, host), expected | HOST_OWN[host])

    def test_each_is_called_from_its_resume(self):
        country = {k for k, _o, _v in items(self.effects["te_pa_resume"])}
        self.assertLessEqual({n for n in COUNTRY_RESUMES | {"te_pa_actions_resume", "te_pa_favor_resume",
                                                            "te_pa_camp_resume"} if n not in INLINED_INTO},
                             country)
        world = {k for k, _o, _v in walk(self.effects["te_pa_resume_world"])}
        self.assertLessEqual(STATE_RESUMES - set(INLINED_INTO), world)

    def test_the_teardown_drops_nothing_a_resume_moves(self):
        gone = dropped(self.effects, "te_pa_teardown")
        for name, moved in SECTIONS.items():
            # a patronage wager is kept and moved; an election wager goes with its campaign
            kept_whole = moved - {"te_pa_bet_until"}
            with self.subTest(resume=name):
                self.assertFalse(kept_whole & gone)

    def test_a_firms_resume_walks_firms_and_a_states_resume_names_no_firm(self):
        for name in {INLINED_INTO.get(n, n) for n in COUNTRY_RESUMES}:
            with self.subTest(resume=name):
                self.assertIn("every_company", {k for k, _o, _v in walk(self.effects[name])})
                self.assertNotIn("te_pa_month_shift_state", {k for k, _o, _v in walk(self.effects[name])})
        for name in {INLINED_INTO.get(n, n) for n in STATE_RESUMES}:
            with self.subTest(resume=name):
                keys = {k for k, _o, _v in walk(self.effects[name])}
                self.assertNotIn("te_pa_month_shift", keys)
                self.assertNotIn("every_company", keys)

    def test_relief_leaves_the_cartel_bar_to_the_actions(self):
        # te_pa_cartel_barred_until has two writers (a lost suit, a rescue's term) and one resume, the actions'
        self.assertNotIn("te_pa_cartel_barred_until", shifted(self.effects, "te_pa_relief_resume"))
        self.assertIn("te_pa_cartel_barred_until", shifted(self.effects, "te_pa_actions_resume"))
        every = [shifted(self.effects, name) for name in SECTIONS] + [
            shifted(self.effects, name) for name in ("te_pa_politics_resume", "te_pa_actions_resume",
                                                     "te_pa_favor_resume", "te_pa_camp_resume")]
        counts = {}
        for moved in every:
            for var in moved:
                counts[var] = counts.get(var, 0) + 1
        # te_pa_politics_resume reaches te_pa_politics_waits_resume, so its waits count twice there
        twice = {var for var, n in counts.items() if n > 1} - SECTIONS["te_pa_politics_resume"]
        self.assertEqual(twice, set(), "a stamp moved by two resumes moves twice")


class WorldResumeTest(unittest.TestCase):
    """The states' stamps move once for the world, at the first pulse of either kind with the rule on again."""

    def test_the_teardown_records_the_world_month_once(self):
        teardown = block(CORE_EFFECTS, "te_pa_teardown")
        self.assertRegex(teardown, r"limit = \{ NOT = \{ has_global_variable = te_pa_off_month_world \} \}\s*"
                                   r"set_global_variable = \{ name = te_pa_off_month_world value = te_history_month_index \}")

    def test_both_pulses_run_it_first(self):
        monthly = block(CORE_EFFECTS, "te_pa_monthly")
        rule_on = monthly[monthly.index("else_if"):]
        self.assertLess(rule_on.index("te_pa_resume_world = yes"), rule_on.index("te_pa_resume = yes"))
        self.assertLess(rule_on.index("te_pa_resume_world = yes"), rule_on.index("te_pa_quarter"))
        state = block(TRUST_EFFECTS, "te_pa_state_monthly")
        self.assertLess(state.index("te_pa_resume_world = yes"), state.index("te_pa_gen_ver_state"))
        self.assertRegex(state, r"te_pa_on = yes\s*has_global_variable = te_pa_off_month_world\s*\}\s*"
                                r"te_pa_resume_world = yes")

    def test_the_gap_and_the_globals(self):
        gap = block(CORE_VALUES, "te_pa_off_gap_world_value")
        self.assertIn("value = te_history_month_index", gap)
        self.assertIn("subtract = global_var:te_pa_off_month_world", gap)
        self.assertIn("min = 0", gap)
        world = block(CORE_EFFECTS, "te_pa_resume_world")
        self.assertLess(world.index("set_global_variable = { name = te_pa_off_gap_world value = te_pa_off_gap_world_value }"),
                        world.index("every_state"))
        self.assertLess(world.index("every_state"), world.index("remove_global_variable = te_pa_off_gap_world"))
        self.assertIn("remove_global_variable = te_pa_off_month_world", world)

    def test_the_state_and_slot_forms(self):
        state = block(CORE_EFFECTS, "te_pa_month_shift_state")
        self.assertIn("limit = { has_variable = $VAR$ }", state)
        self.assertIn("change_variable = { name = $VAR$ add = global_var:te_pa_off_gap_world }", state)
        slot = block(CORE_EFFECTS, "te_pa_month_shift_slot")
        self.assertIn("te_pa_month_shift_state = { VAR = te_pa_c1_$FIELD$ }", slot)
        self.assertIn("te_pa_month_shift_state = { VAR = te_pa_c2_$FIELD$ }", slot)

    def test_the_walk_reaches_every_state_a_section_moves(self):
        # the world walk's limit names a variable every state a state resume moves holds
        world = block(CORE_EFFECTS, "te_pa_resume_world")
        for holder in ("te_pa_c1_str", "te_pa_c2_str", "te_pa_st_post_str", "te_pa_st_found_str", "te_pa_st_town_str",
                       "te_pa_st_sb_until", "te_pa_st_lift_type"):
            with self.subTest(holder=holder):
                self.assertIn(f"has_variable = {holder}", world)


if __name__ == "__main__":
    unittest.main()
