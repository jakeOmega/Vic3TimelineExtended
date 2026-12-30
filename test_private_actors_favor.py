"""Private Actors, the third pass's Favor (docs/superpowers/specs/2026-11-30-pa-third-pass-favor-design.md, F1-F9).

What is pinned here:

- F1: Favor on the firm (te_pa_fv), 0 to 100, written only by te_pa_favor_set, every change joining one of the year's
  five tallies (earned, petition, spent, lost, fade), which move at the turn and reach the row;
- F2: each earn's base, a petition's double paid only when its pledge is kept (never at the answer), the spans that
  keep a toggle from earning twice, the losses and where each hooks in;
- F3 and F8: each request's price worked from the parsed numbers under each law that bears on it (the antitrust law
  for Ease the Cartel; the Electoral Finance law for the money of Back This Law and Back the Groups in Government;
  Stand Down reads none), the hovers naming the law, the money through the one campaign-money path, the cautious
  firm's rule, and nothing paid to the treasury;
- F8: the solicited mark set only for the secret part, fading and cleared with it, read by the exposure; the
  government's scandal one copy at a time, refreshed and never stacked, and a law changed afterwards neither dodges
  nor doubles it;
- F9: where private ownership has ended the money requests are greyed with the law named, Back This Law drops only
  its money, an eased cartel ends early without a refund, and an AI government never picks a greyed request;
- F4: an AI government asks through the same effects and triggers, with no is_ai in a rule;
- F6: the rule off and on, the firm's clear, and the hooks, one line each, in the other tracks' files.

Run: .venv/bin/python -m pytest test_private_actors_favor.py -q
"""

import json
import re
import sys
import unittest
from pathlib import Path
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import private_actors_config as cfg  # noqa: E402
DESIGN = "docs/superpowers/specs/2026-11-30-pa-third-pass-favor-design.md"
FX = "common/scripted_effects/te_pa_favor_effects.txt"
TR = "common/scripted_triggers/te_pa_favor_triggers.txt"
VA = "common/script_values/te_pa_favor_values.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
POLITICS_EFFECTS = "common/scripted_effects/te_pa_politics_effects.txt"
POLITICS_TRIGGERS = "common/scripted_triggers/te_pa_politics_triggers.txt"
POLITICS_VALUES = "common/script_values/te_pa_politics_values.txt"
TRUST_VALUES = "common/script_values/te_pa_trust_values.txt"
TRUST_TRIGGERS = "common/scripted_triggers/te_pa_trust_triggers.txt"
MODIFIERS = "common/static_modifiers/te_pa_modifiers.txt"
MESSAGES = "common/messages/te_pa_messages.txt"
WHYS = ("earned", "petition", "spent", "lost", "fade")
REQUESTS = ("ease", "down", "back", "gov")


def read(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def code(text: str) -> str:
    """The text without its comments (a quoted "#" kept)."""
    out = []
    for line in text.splitlines():
        if "#" not in line:
            out.append(line)
            continue
        quoted = False
        for i, ch in enumerate(line):
            if ch == '"':
                quoted = not quoted
            elif ch == "#" and not quoted:
                line = line[:i]
                break
        out.append(line)
    return "\n".join(out)


BRACE = re.compile(r"[{}]")


def blocks(text: str):
    """Each top-level `name = { ... }` block of a file: (name, body)."""
    for m in re.finditer(r"^(\w+) = \{", text, re.M):
        depth = 0
        for brace in BRACE.finditer(text, m.end() - 1):
            depth += 1 if brace.group() == "{" else -1
            if depth == 0:
                break
        yield m.group(1), text[m.end():brace.start()]


def block(rel: str, name: str) -> str:
    for got, body in blocks(code(read(rel))):
        if got == name:
            return body
    raise AssertionError(f"no {name} block in {rel}")


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def numbers(rel: str = VA) -> dict:
    return {m.group(1): float(m.group(2)) for m in re.finditer(r"(?m)^(\w+) = (-?[\d.]+)\s*$", code(read(rel)))}


def loc() -> dict:
    out = {}
    for path in sorted((ROOT / "localization" / "english").glob("*.yml")):
        for m in re.finditer(r'(?m)^ ([\w.]+):\d* "(.*)"\s*$', path.read_text(encoding="utf-8-sig")):
            out[m.group(1)] = m.group(2)
    return out


def te_files(*folders):
    for folder in folders:
        yield from sorted((ROOT / folder).rglob("*.txt"))


class WriterTest(unittest.TestCase):
    """F1: one writer, five tallies, the bounds."""

    def test_only_the_writer_sets_favor(self):
        found = set()
        for path in te_files("common", "events"):
            text = code(path.read_text(encoding="utf-8-sig"))
            if "te_pa_fv" not in text:
                continue
            for name, body in blocks(text):
                if re.search(r"(set|change)_variable = \{ name = te_pa_fv(_\w+_acc)? ", body):
                    found.add((path.name, name))
        # The actor chassis S4: a movement actor's record given back from its country's mirror takes the Favor and the
        # tallies it had when its movement went (a restore, not a change).
        self.assertEqual(found, {("te_pa_favor_effects.txt", "te_pa_favor_set"),
                                 ("te_pa_gen_effects.txt", "te_pa_gen_ma_mirror_read")})

    def test_the_writer_holds_favor_to_0_100_and_tallies_the_change(self):
        writer = flat(block(FX, "te_pa_favor_set"))
        self.assertEqual(numbers()["te_pa_favor_max"], 100)
        self.assertEqual(writer.count("add = $BY$ min = 0 max = te_pa_favor_max"), 2)
        self.assertIn("change_variable = { name = te_pa_fv_$WHY$_acc add = te_pa_fv_d_$WHY$ }", writer)
        # the change is staged before the write, so the tally is what moved after the bounds
        self.assertLess(writer.index("name = te_pa_fv_new"), writer.index("te_pa_fv_$WHY$_acc add"))
        self.assertLess(writer.index("te_pa_fv_$WHY$_acc add"), writer.index("name = te_pa_fv value"))
        values = code(read(VA))
        for why in WHYS:
            self.assertRegex(values, rf"(?m)^te_pa_fv_d_{why} = ")

    def test_every_call_names_one_of_the_five_tallies_with_its_sign(self):
        calls = []
        for path in te_files("common"):
            calls += re.findall(r"te_pa_favor_set = \{ BY = ([\w$]+) WHY = (\w+) \}",
                                code(path.read_text(encoding="utf-8-sig")))
        calls = [(by.replace("$REQ$", r), why) for by, why in calls for r in (REQUESTS if "$REQ$" in by else ("",))]
        # the privileges spec (§ 5.6): a negotiated liability's yearly charge, one a grant with that mode
        negotiated = tuple(g.id for g in cfg.PV_GRANTS if "negotiated" in g.modes)
        calls = [(by.replace("$ID$", g), why) for by, why in calls for g in (negotiated if "$ID$" in by else ("",))]
        self.assertGreaterEqual(len(calls), 10)
        self.assertEqual({why for _by, why in calls}, set(WHYS))
        values = {name: flat(body) for name, body in blocks(code(read(VA)))}
        # organizations A1b: an organization's losses (Revoke, Ban, a broken pledge, the requests' prices)
        values |= {name: flat(body) for name, body in blocks(code(read("common/script_values/te_pa_osa_values.txt")))}
        # organizations A2a: the Union's loss to a firm's Send Troops (te_pa_org_hit_troops)
        values |= {name: flat(body) for name, body in blocks(code(read("common/script_values/te_pa_orgv_values.txt")))}
        # organizations A2b: a pledge on a law broken, a counter in the talks, Call Off the Strike's price
        values |= {name: flat(body) for name, body in blocks(code(read("common/script_values/te_pa_org_pt_values.txt")))}
        # organizations B1: a Paramilitary's March forbidden (te_pa_org_march_forbid)
        values |= {name: flat(body) for name, body in blocks(code(read("common/script_values/te_pa_orgv_b_values.txt")))}
        # holding requests step 5: Open a Local Here's price (te_pa_lc_rq)
        values |= {name: flat(body) for name, body in blocks(code(read("common/script_values/te_pa_lc_values.txt")))}
        # the privileges spec: a negotiated liability's yearly charge (te_pa_fv_by_pv_<id>_neg)
        values |= {name: flat(body) for name, body in blocks(code(read("common/script_values/te_pa_pv_values.txt")))}
        for by, why in calls:
            with self.subTest(by=by, why=why):
                if by.startswith("te_pa_gen_pv_rvf_"):
                    # the privileges spec (§ 6.5): a revocation's Favor loss, generated from PV_GRANTS' revoke
                    # figures, which are signed (each below 0)
                    self.assertEqual(why, "lost")
                    for grant in cfg.PV_GRANTS:
                        if grant.side == "privilege":
                            self.assertLess(grant.revoke[1], 0, grant.id)
                elif why in ("spent", "lost", "fade"):
                    # a loss is a named value, signed: a price or a loss times -1, or the share that fades
                    self.assertTrue(by.startswith("te_pa_fv_by_"), by)
                    self.assertIn("multiply = -1", values[by])
                else:
                    # an earn: a base, or a petition's recorded points ($PTS$, te_pa_fv_petition_paid)
                    self.assertFalse(by.startswith("te_pa_fv_by_"), by)

    def test_the_tallies_move_at_the_turn_and_reach_the_row(self):
        tally = flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_tally_year"))
        sync = flat(block(CORE_EFFECTS, "te_pa_row_sync"))
        for why in WHYS:
            self.assertIn(f"te_pa_tally_move = {{ K = fv_{why} }}", tally)
            self.assertIn(f"FROM = te_pa_fv_{why}_y TO = te_pa_r_fv_{why} ", sync)
        self.assertIn("FROM = te_pa_fv TO = te_pa_r_fv ", sync)
        self.assertIn("te_pa_tally_move = { K = fv_earned }", flat(block(CORE_EFFECTS, "te_pa_tally_year")))

    def test_the_fade_at_the_turn_and_no_point_for_favored(self):
        n = numbers()
        self.assertEqual(n["te_pa_favor_fade"], 0.05)
        turn = flat(block(FX, "te_pa_fv_turn"))
        self.assertIn("te_pa_favor_set = { BY = te_pa_fv_by_fade WHY = fade }", turn)
        # the owner, 2026-12-19: the Favored posture earns no Favor, so no one favors an actor to bank it
        self.assertNotIn("te_pa_favor_posture", n)
        self.assertNotIn("var:te_pa_posture", turn)
        core_turn = flat(block(CORE_EFFECTS, "te_pa_turn"))
        self.assertLess(core_turn.index("te_pa_drop = { VAR = te_pa_cm_open_year }"), core_turn.index("te_pa_fv_turn = yes"))


class FadeGraceTest(unittest.TestCase):
    """F3 of the 2026-12-07 play-test feedback: the fade's resting level and grace period, the owner's figures."""

    def test_the_numbers(self):
        n = numbers()
        self.assertEqual((n["te_pa_favor_rest"], n["te_pa_favor_grace_years"]), (20, 10))
        # the resting level is the level the privileges' drift builds to; the privileges spec (§ 5.4) raises an actor's own by its Entrenchment, from F3's 20 with none
        own = flat(block("common/script_values/te_pa_pv_values.txt", "te_pa_fv_rest_value"))
        self.assertTrue(own.endswith("add = te_pa_favor_rest"), own)
        self.assertIn("limit = { te_pa_gen_pv_entr_value <= 1 } multiply = 15", own)

    def test_the_fade_takes_a_share_of_the_excess_outside_the_grace(self):
        fade = flat(block(VA, "te_pa_fv_by_fade"))
        self.assertIn("limit = { te_pa_fv_in_grace = no } value = te_pa_v_fv subtract = te_pa_fv_rest_value min = 0 "
                      "multiply = te_pa_favor_fade multiply = -1", fade)
        turn = flat(block(FX, "te_pa_fv_turn"))
        self.assertIn("limit = { te_pa_v_fv > te_pa_fv_rest_value te_pa_fv_in_grace = no } "
                      "te_pa_favor_set = { BY = te_pa_fv_by_fade WHY = fade }", turn)
        # unset reads 0, before every cut: a save from before the grace, or one a loss ended, has none
        self.assertIn("te_pa_fv_v_touch > te_pa_fv_grace_cut", flat(block(TR, "te_pa_fv_in_grace")))
        self.assertIn("has_variable = te_pa_fv_touch", flat(block(VA, "te_pa_fv_v_touch")))

    def test_an_earn_or_a_spend_restarts_the_grace_and_a_loss_ends_it(self):
        restarts = {"earned": "yes", "petition": "yes", "spent": "yes", "lost": "no", "fade": "no"}
        ends = {"earned": "no", "petition": "no", "spent": "no", "lost": "yes", "fade": "no"}
        for why in WHYS:
            with self.subTest(why=why):
                self.assertEqual(flat(block(TR, f"te_pa_fv_why_restarts_{why}")), f"always = {restarts[why]}")
                self.assertEqual(flat(block(TR, f"te_pa_fv_why_ends_{why}")), f"always = {ends[why]}")
        writer = flat(block(FX, "te_pa_favor_set"))
        self.assertIn("te_pa_fv_why_restarts_$WHY$ = yes OR = { $BY$ > 0 $BY$ < 0 } "
                      "NOT = { has_variable = te_pa_fv_quiet } } "
                      "set_variable = { name = te_pa_fv_touch value = te_history_month_index }", writer)
        self.assertIn("te_pa_fv_why_ends_$WHY$ = yes has_variable = te_pa_fv_touch } "
                      "remove_variable = te_pa_fv_touch", writer)
        # the stamp comes after Favor is written, so the grace never reads a half-made change
        self.assertLess(writer.index("name = te_pa_fv value ="), writer.index("name = te_pa_fv_touch"))

    def test_the_drift_does_not_restart_the_grace(self):
        turn = flat(block(FX, "te_pa_fv_turn"))
        self.assertIn("set_variable = { name = te_pa_fv_quiet value = 1 } "
                      "te_pa_favor_set = { BY = te_pa_pv_fv_drift_value", turn)
        # the flag is set nowhere else, so every other earn restarts the grace
        sets = [p.name for p in te_files("common", "events") if "name = te_pa_fv_quiet" in read(p.relative_to(ROOT))]
        self.assertEqual(sets, ["te_pa_favor_effects.txt", "te_pa_pv_effects.txt"])

    def test_the_rows_carry_the_stamp_and_the_hovers_name_the_rule(self):
        sync = flat(block(CORE_EFFECTS, "te_pa_row_sync"))
        self.assertEqual(sync.count("FROM = te_pa_fv_touch TO = te_pa_r_fv_touch "), 2)  # a firm's row and an actor's
        strings = loc()
        for key in ("concept_te_pa_favor_desc", "te_pa_aw_fv_fade_tt", "te_pa_ma_row_fv_tt", "te_pa_row_fv_tt"):
            with self.subTest(key=key):
                self.assertIn("'te_pa_favor_rest')", strings[key])
                self.assertIn("'te_pa_favor_grace_years')", strings[key])
        for key in ("te_pa_ma_row_fv_tt", "te_pa_row_fv_tt"):
            self.assertIn("$te_pa_row_fv_grace_line$", strings[key])
        self.assertIn("'te_pa_row_fv_grace_year'", strings["te_pa_row_fv_grace_line"])


class EarnTest(unittest.TestCase):
    """F2: the bases, the petition's double at the keep, the spans, the losses."""

    # The earn table as the owner raised it on 2026-12-01 (a law 5 a point, a basis 8, a charter 10, a rescue and Back
    # abroad 15, a broken pledge 20 until then): one major law a firm asked for pays about one major request.
    BASES = {"te_pa_favor_petition_mult": 2, "te_pa_favor_law_point": 15, "te_pa_favor_tariff": 5,
             "te_pa_favor_basis": 12, "te_pa_favor_charter": 15, "te_pa_favor_rescue": 20, "te_pa_favor_back": 20,
             "te_pa_favor_suit": 5, "te_pa_favor_again_years": 10, "te_pa_favor_broken": 30,
             "te_pa_favor_refused": 10, "te_pa_favor_hostile": 5}

    def test_the_numbers(self):
        n = numbers()
        for name, want in self.BASES.items():
            with self.subTest(name=name):
                self.assertEqual(n[name], want)

    def test_a_petition_pays_twice_the_unasked_base(self):
        values = {name: flat(body) for name, body in blocks(code(read(VA)))}
        for kind in ("tariff", "rescue", "back", "basis", "charter", "suit"):
            with self.subTest(kind=kind):
                self.assertEqual(values[f"te_pa_fv_pts_{kind}"],
                                 f"value = te_pa_favor_{kind} multiply = te_pa_favor_petition_mult")
        law = values["te_pa_fv_pts_law"]
        self.assertIn("value = te_pa_gen_stance_petition min = 1 multiply = te_pa_favor_law_point "
                      "multiply = te_pa_favor_petition_mult", law)
        # unasked, a law pays its stance (1 or 2) times 15: 15 or 30; asked and kept, 30 or 60
        n = numbers()
        self.assertEqual([s * n["te_pa_favor_law_point"] for s in (1, 2)], [15, 30])
        self.assertEqual([s * n["te_pa_favor_law_point"] * n["te_pa_favor_petition_mult"] for s in (1, 2)], [30, 60])
        # the largest single payment (a strong law asked for and kept) is below Favor's most; a payment onto a high
        # Favor is held there by the writer
        self.assertLess(2 * n["te_pa_favor_law_point"] * n["te_pa_favor_petition_mult"], n["te_pa_favor_max"])

    def test_the_double_is_recorded_at_the_answer_and_paid_only_at_the_keep(self):
        effects = {name: flat(body) for path in te_files("common") if "scripted_effects" in str(path)
                   for name, body in blocks(code(path.read_text(encoding="utf-8-sig")))}
        for name in ("te_pa_answer_law_grant", "te_pa_pt_take_tariff", "te_pa_fv_back_record"):
            with self.subTest(answer=name):
                self.assertNotIn("te_pa_favor_set", effects[name])
                self.assertNotIn("te_pa_fv_petition_paid", effects[name])
                self.assertRegex(effects[name], r"name = te_pa_fv_(pl|bk)_pts value")
        payers = {name for name, body in effects.items() if "te_pa_fv_petition_paid = {" in body}
        self.assertEqual(payers, {"te_pa_fv_pledge_kept", "te_pa_fv_relief_end_105", "te_pa_fv_back_kept",
                                  "te_pa_rights_keep", "te_pa_fv_charter_asked", "te_pa_answer_suit_grant"})
        # a law pledge pays only where the law pledge's rule keeps it (its law, or one the firm likes as well: the call
        # just below); the keep's hooks sit before the pledge is dropped
        self.assertIn("var:te_pa_pl_kind ?= 1", effects["te_pa_fv_pledge_kept"])
        law_monthly = flat(block(POLITICS_EFFECTS, "te_pa_pledge_law_monthly"))
        # kept once, through the law pledge's rule (in force); the journal entry's mark sits between
        self.assertEqual(law_monthly.count("te_pa_fv_pledge_kept = yes te_pa_pje_end = { KIND = 1 HOW = 1 } "
                                           "te_pa_pledge_drop = yes"), 1)
        tariff_monthly = flat(block(POLITICS_EFFECTS, "te_pa_pledge_monthly"))
        self.assertEqual(tariff_monthly.count("te_pa_fv_pledge_kept = yes"), 1)
        self.assertIn("te_pa_pledge_line = { VERB = 53 } te_pa_fv_pledge_kept = yes", tariff_monthly)
        # broken: -20 and the record goes
        self.assertIn("te_pa_fv_pledge_broken = yes", flat(block(POLITICS_EFFECTS, "te_pa_pledge_break")))
        self.assertIn("te_pa_drop = { VAR = te_pa_fv_pl_pts }", flat(block(POLITICS_EFFECTS, "te_pa_pledge_drop")))

    def test_the_spans_keep_a_toggle_from_earning_twice(self):
        n = numbers()
        cut = flat(block(VA, "te_pa_fv_again_cut"))
        self.assertEqual(cut, "value = te_history_month_index subtract = { value = te_pa_favor_again_years multiply = 12 }")
        self.assertEqual(n["te_pa_favor_again_years"] * 12, 120)
        settled = flat(block(FX, "te_pa_fv_law_settled"))
        self.assertIn("limit = { te_pa_gen_fv_lg_recent = no } te_pa_favor_set", settled)
        self.assertIn("te_pa_gen_fv_lg_stamp = yes", settled)
        # a firm whose own pledge names the law is paid by the pledge, not again by the settlement
        self.assertIn("var:te_pa_pl_kind ?= 1", settled)
        self.assertIn("var:te_pa_fv_charter_month <= te_pa_fv_again_cut", flat(block(FX, "te_pa_fv_charter")))
        self.assertIn("var:te_pa_fv_suit_month <= te_pa_fv_again_cut", flat(block(FX, "te_pa_fv_sued")))
        self.assertIn("var:te_pa_fv_ts_$S$ > te_pa_fv_again_cut", flat(block(TR, "te_pa_fv_tariff_free")))
        # a tariff pledge of its own on the good keeps the move from earning unasked
        self.assertIn("var:te_pa_pl_kind ?= 2", flat(block(TR, "te_pa_fv_tariff_free")))
        # a legal basis pays once a host, for good
        basis = flat(block(FX, "te_pa_fv_basis_check"))
        self.assertIn("is_target_in_variable_list = { name = te_pa_fv_hosts target = scope:te_pa_fv_ask_host }", basis)
        self.assertIn("add_to_variable_list = { name = te_pa_fv_hosts target = scope:te_pa_fv_ask_host }", basis)

    def test_one_basis_pays_24_never_12_and_then_24(self):
        # review, finding 2: while the firm's own petition for rights is before its government, the unasked earn waits
        # (a Grant whose basis already stands keeps at once and pays the double); a host that paid the 12 already pays
        # only the rest at the keep
        basis = flat(block(FX, "te_pa_fv_basis_check"))
        self.assertIn("NOT = { has_variable = te_pa_rp_state } NOT = { te_pa_fv_rights_asked = yes }", basis)
        asked = flat(block(TR, "te_pa_fv_rights_asked"))
        self.assertEqual(asked, "owner = { var:te_pa_move_kind ?= 6 has_variable = te_pa_move_firm "
                                "var:te_pa_move_firm = prev }")
        self.assertEqual(numbers("common/script_values/te_pa_moves_values.txt")["te_pa_move_code_rights"], 6)
        self.assertIn("te_pa_fv_petition_paid = { PTS = te_pa_fv_pts_basis_due }", flat(block("common/scripted_effects/te_pa_rights_effects.txt", "te_pa_rights_keep")))
        due = flat(block(VA, "te_pa_fv_pts_basis_due"))
        self.assertTrue(due.startswith("value = te_pa_fv_pts_basis if = {"))
        self.assertIn("is_target_in_variable_list = { name = te_pa_fv_hosts target = scope:te_pa_rp_host_now }", due)
        # then halved for a pledge kept after Announce Delay (the 2026-12-13 pledges design § 8, the final review)
        self.assertTrue(due.endswith("subtract = te_pa_favor_basis } if = { limit = { has_variable = te_pa_rp_ext } "
                                     "multiply = te_pa_pl_ext_fv_mult }"))
        n = numbers()
        self.assertEqual(n["te_pa_favor_basis"] + (n["te_pa_favor_basis"] * n["te_pa_favor_petition_mult"]
                                                   - n["te_pa_favor_basis"]), 24)

    def test_a_suits_line_names_one_of_its_own_buyers(self):
        # review, finding 9: a temporary list lives for the whole top-level effect, so two suits in one pulse (a
        # standing order) would rank the first suit's buyers on the second's line; the buyers go in a variable list
        # on the government, cleared after each suit's line
        sued = flat(block(FX, "te_pa_fv_sued"))
        self.assertNotIn("temporary_list", sued)
        self.assertIn("save_scope_as = te_pa_fv_buyer scope:te_pa_home = { add_to_variable_list = { name = "
                      "te_pa_fv_buyers target = scope:te_pa_fv_buyer }", sued)
        self.assertIn("ordered_in_list = { variable = te_pa_fv_buyers order_by = te_pa_v_power", sued)
        self.assertLess(sued.index("te_pa_ledger_add = { VERB = 204"), sued.index("clear_variable_list = te_pa_fv_buyers"))
        self.assertTrue(sued.rstrip("} ").endswith("if = { limit = { has_variable_list = te_pa_fv_buyers } "
                                                   "clear_variable_list = te_pa_fv_buyers"))

    def test_back_abroad_pays_only_a_pledge_kept(self):
        # review, finding 3: the record is written after the Back, only where it attached a pledge (or a loss before
        # the answer opened the redress); the ten years pay only with the concession still under its pledge and no
        # loss waiting on a redress; a lost pledge is settled by the redress alone, for every loss that joined it
        grant = flat(block("common/scripted_effects/te_pa_protect_effects.txt", "te_pa_answer_protection_grant"))
        self.assertIn("hidden_effect = { te_pa_pr_back_do = yes te_pa_fv_back_record = yes }", grant)
        self.assertIn("custom_tooltip = te_pa_fv_back_pledge_tt", grant)
        record = flat(block(FX, "te_pa_fv_back_record"))
        # a pledge in a country is the firm's (te_pa_gp_until: the 2026-12-13 pledges design), paid by its keeping;
        # the frontier's ten years as before
        self.assertTrue(record.startswith("te_pa_fv_back_drop = yes if = { limit = { has_variable = te_pa_gp_until } "
                                          "set_variable = { name = te_pa_fv_bk_pts value = te_pa_fv_pts_back } } "
                                          "else_if = { limit = { exists = scope:te_pa_cn_host "
                                          "scope:te_pa_cn_state = { te_pa_pr_holds_live = yes } }"))
        self.assertNotIn("te_pa_fv_bk_lost", record)
        self.assertEqual(record.count("set_variable = { name = te_pa_fv_bk_until"), 1)
        # a country's pledge settles its own Favor: kept pays (te_pa_gp_keep), broken costs (te_pa_fv_gp_broken),
        # honored or lapsed drops
        protect = "common/scripted_effects/te_pa_protect_effects.txt"
        self.assertIn("te_pa_fv_back_kept = yes", flat(block(protect, "te_pa_gp_monthly")))
        self.assertIn("te_pa_fv_back_drop = yes", flat(block(protect, "te_pa_gp_avenge_month")))
        self.assertIn("te_pa_fv_back_drop = yes", flat(block(protect, "te_pa_gp_monthly")))
        self.assertNotIn("te_pa_fv_", flat(block(protect, "te_pa_pr_lost")))
        quarter = flat(block(FX, "te_pa_fv_firm_quarter"))
        self.assertIn("has_variable = te_pa_fv_bk_until "
                      "te_history_month_index >= var:te_pa_fv_bk_until } if = { limit = { te_pa_fv_back_holds = yes } "
                      "te_pa_fv_back_kept = yes } else = { te_pa_fv_back_drop = yes }", quarter)
        holds = flat(block(TR, "te_pa_fv_back_holds"))
        for n in (1, 2):
            self.assertIn(f"var:te_pa_c{n}_firm ?= scope:te_pa_fv_firm OR = {{ has_variable = te_pa_c{n}_pledge "
                          f"has_variable = te_pa_c{n}_back }}", holds)
        broken = flat(block("common/scripted_effects/te_pa_protect_effects.txt", "te_pa_gp_break"))
        self.assertIn("te_pa_favor_set = { BY = te_pa_fv_by_broken WHY = lost } te_pa_fv_back_drop = yes", broken)

    def test_the_law_groups_are_numbered_from_the_law_table(self):
        gen = code(read("common/scripted_triggers/te_pa_gen_triggers.txt"))
        recent = flat(next(body for name, body in blocks(gen) if name == "te_pa_gen_fv_lg_recent"))
        groups = re.findall(r"var:te_pa_fv_g \?= (\d+)", recent)
        self.assertEqual([int(g) for g in groups], list(range(1, len(groups) + 1)))
        self.assertGreaterEqual(len(groups), 10)
        values = code(read("common/script_values/te_pa_gen_values.txt"))
        group = flat(next(body for name, body in blocks(values) if name == "te_pa_gen_fv_law_group"))
        self.assertEqual(len(re.findall(r"value = \d+ }", group)), len(groups))

    def test_a_law_earns_its_stance_stamped_while_enacted(self):
        # a trade policy's stance reads 0 once in force, so the stance is stamped at the sides' open and each quarter
        self.assertIn("te_pa_fv_sides_open = yes", flat(block(POLITICS_EFFECTS, "te_pa_sides_check")))
        settle = flat(block(POLITICS_EFFECTS, "te_pa_sides_settle"))
        self.assertLess(settle.index("remove_variable = te_pa_side_law"), settle.index("te_pa_fv_law_settled = yes"))
        self.assertIn("value = var:te_pa_fv_lst multiply = te_pa_favor_law_point", flat(block(VA, "te_pa_fv_law_earn")))
        self.assertIn("var:te_pa_side_passed ?= 1", flat(block(FX, "te_pa_fv_law_settled")))

    def test_a_request_on_an_enactment_ends_with_it(self):
        # the exploit review: Stand Down's and Back This Law's marks go at the settlement, passed or not, so they
        # cannot carry into a later enactment of the same law; the quarter drops a stale one too
        settled = flat(block(FX, "te_pa_fv_law_settled"))
        tail = settled[settled.rindex("every_company"):]
        for var in ("te_pa_fv_down_law", "te_pa_fv_back_law"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", tail)
        self.assertIn("te_pa_fv_stood_down = no } te_pa_drop = { VAR = te_pa_fv_down_law }",
                      flat(block(FX, "te_pa_fv_firm_quarter")))

    def test_the_losses_hook_where_the_state_acts(self):
        hooks = {
            ("common/scripted_effects/te_pa_moves_effects.txt", "te_pa_move_refuse"): "te_pa_fv_refused = yes",
            ("common/scripted_effects/te_pa_moves_effects.txt", "te_pa_move_stand"): "te_pa_fv_stand_tt = yes",
            ("common/scripted_effects/te_pa_rights_effects.txt", "te_pa_rights_pledge_monthly"): "te_pa_fv_pledge_broken = yes",
            ("common/scripted_effects/te_pa_protect_effects.txt", "te_pa_gp_break"): "te_pa_favor_set = { BY = te_pa_fv_by_broken WHY = lost }",
            ("common/scripted_effects/te_pa_relief_effects.txt", "te_pa_relief_end"): "te_pa_fv_relief_end_$VERB$ = yes",
            ("common/scripted_effects/te_pa_actions_effects.txt", "te_pa_case_begin"): "te_pa_fv_sued = yes",
            ("common/scripted_effects/te_pa_actions_effects.txt", "te_pa_sa_levy"): "te_pa_fv_hostile = yes",
            ("common/scripted_effects/te_pa_politics_effects.txt", "te_pa_sa_close_press"): "te_pa_fv_hostile = yes",
            ("common/scripted_effects/te_pa_late_effects.txt", "te_pa_sa_close_off"): "te_pa_fv_hostile = yes",
            ("common/scripted_effects/te_pa_workforce_effects.txt", "te_pa_sa_troops"): "te_pa_fv_hostile = yes",
            ("common/scripted_effects/te_pa_workforce_effects.txt", "te_pa_sa_break_town"): "te_pa_fv_hostile = yes",
        }
        for (rel, name), call in hooks.items():
            with self.subTest(effect=name):
                self.assertEqual(flat(block(rel, name)).count(call), 1)
        # each hostile action's button says so on its hover, outside its own hidden does-tooltip
        for sgui in ("te_pa_sa_suit_sgui", "te_pa_sa_levy_sgui", "te_pa_sa_close_press_sgui", "te_pa_sa_troops_sgui",
                     "te_pa_sa_break_town_sgui", "te_pa_sa_close_off_sgui"):
            with self.subTest(sgui=sgui):
                self.assertIn("te_pa_fv_hostile_act_tt = yes", flat(block(SGUIS, sgui)))
        self.assertIn("te_pa_fv_broken_act_tt = yes", flat(block(SGUIS, "te_pa_sa_end_relief_sgui")))


class PriceTest(unittest.TestCase):
    """F3 and F8: each request's price, term by term, under each law that bears on it."""

    @classmethod
    def setUpClass(cls):
        cls.n = numbers()
        cls.values = {name: flat(body) for name, body in blocks(code(read(VA)))}
        cls.loc = loc()

    def price(self, base, against):
        return min(round(max(1 + against, self.n["te_pa_fv_mult_floor"]) * base), self.n["te_pa_favor_max"])

    def test_each_price_is_its_base_times_one_plus_against_held_to_the_floor(self):
        for req, base in (("ease", "te_pa_fv_ease_base_value"), ("down", "te_pa_fv_down_base"),
                          ("back", "te_pa_fv_back_base"), ("gov", "te_pa_fv_gov_base")):
            with self.subTest(request=req):
                # pa5: times the laws' factor after the floor, before the rounding (test_private_actors_favor_price.py)
                self.assertEqual(self.values[f"te_pa_fv_price_{req}_full"],
                                 f"value = te_pa_fv_{req}_against add = 1 min = te_pa_fv_mult_floor "
                                 f"multiply = {base} multiply = te_pa_fv_law_factor round = yes")
                # review, finding 8: held to Favor's most, Grievance included, and the hover says so when it holds
                # pa5: and to at least 1, so the laws' discount never rounds a request to nothing
                self.assertEqual(self.values[f"te_pa_fv_price_{req}"],
                                 f"value = te_pa_fv_price_{req}_full min = te_pa_fv_price_least max = te_pa_favor_max")
                self.assertIn("add = te_pa_fv_griev_against", self.values[f"te_pa_fv_{req}_against"])
                self.assertEqual(self.values[f"te_pa_fv_by_{req}"], f"value = te_pa_fv_price_{req} multiply = -1")
        self.assertEqual(self.n["te_pa_fv_mult_floor"], 0.5)
        self.assertEqual(self.values["te_pa_fv_griev_against"], "value = te_pa_v_griev multiply = te_pa_fv_griev_step")
        self.assertEqual(self.n["te_pa_fv_griev_step"], 0.1)

    def test_ease_the_cartel_under_each_antitrust_law(self):
        n = self.n
        against = self.values["te_pa_fv_ease_against"]
        self.assertIn("var:te_pa_goal ?= 2 var:te_pa_goal ?= 5 } } add = te_pa_fv_ease_goal", against)
        self.assertIn("limit = { te_pa_cartel_lawful = yes } add = te_pa_fv_ease_lawful } else = { add = "
                      "te_pa_fv_ease_unlawful }", against)
        self.assertIn("limit = { has_variable = te_pa_charter } add = te_pa_fv_ease_charter", against)
        self.assertEqual(self.values["te_pa_fv_ease_base_value"],
                         "value = te_pa_v_cartel divide = te_pa_fv_ease_strength_div add = te_pa_fv_ease_base")
        # the antitrust laws under which the cartel is lawful (te_pa_cartel_lawful; a charter makes any cartel lawful)
        lawful = flat(block(TRUST_TRIGGERS, "te_pa_cartel_lawful"))
        for law in ("law_guilds_chartered_monopolies", "law_freedom_of_contract"):
            self.assertIn(f"has_law = law_type:{law}", lawful)
        # Regulated Utilities makes every cartel illegal since 2026-12-16
        self.assertNotIn("law_regulated_utilities", lawful)
        self.assertIn("has_variable = te_pa_charter", lawful)
        base = lambda strength: n["te_pa_fv_ease_base"] + strength / n["te_pa_fv_ease_strength_div"]
        self.assertEqual((base(0), base(100)), (20, 60))
        cases = {
            # (lawful, charter, goal against): the price at strength 50 (base 40), no Grievance
            "Trust Busting, no charter": ((False, False, False), 30),
            "Trust Busting, Dominance": ((False, False, True), 50),
            "Freedom of Contract": ((True, False, False), 60),
            "Freedom of Contract, A Protected Market": ((True, False, True), 80),
            "any law, a charter (lawful by it)": ((True, True, False), 100),
            "a charter, Dominance (120, held to 100)": ((True, True, True), 100),
        }
        for label, ((is_lawful, charter, goal), want) in cases.items():
            with self.subTest(case=label):
                a = (n["te_pa_fv_ease_lawful"] if is_lawful else n["te_pa_fv_ease_unlawful"]) \
                    + (n["te_pa_fv_ease_charter"] if charter else 0) + (n["te_pa_fv_ease_goal"] if goal else 0)
                self.assertEqual(self.price(base(50), a), want)
        # the floor holds whatever the terms (the lowest is the unlawful -0.25)
        self.assertGreater(1 + n["te_pa_fv_ease_unlawful"], n["te_pa_fv_mult_floor"])

    def test_stand_down_reads_no_law(self):
        n = self.n
        self.assertEqual(self.values["te_pa_fv_down_against"],
                         "value = te_pa_fv_stance_read multiply = -1 subtract = 1 min = 0 "
                         "add = te_pa_fv_griev_against add = te_pa_pv_entr_against")
        self.assertEqual([self.price(n["te_pa_fv_down_base"], -s - 1) for s in (-1, -2)], [10, 20])
        for term in ("lawgroup_", "te_pa_ef_", "te_pa_cartel_lawful", "te_pa_cm_"):
            self.assertNotIn(term, self.values["te_pa_fv_down_against"] + self.values["te_pa_fv_price_down"])

    def test_under_dirigiste_policy_the_posture_does_not_move_the_price(self):
        # review, finding 4, then the privileges spec (§ 4.5): under Dirigiste Policy the cartel is lawful for a
        # National Champion, a paid grant, not for a Favored firm, so the posture moves neither the law nor the price
        lawful = flat(block(TRUST_TRIGGERS, "te_pa_cartel_lawful"))
        self.assertIn("owner = { has_law = law_type:law_dirigisme } has_variable = te_pa_pv_champ", lawful)
        self.assertNotIn("te_pa_posture", lawful)
        self.assertIn("limit = { te_pa_cartel_lawful = yes } add = te_pa_fv_ease_lawful",
                      self.values["te_pa_fv_ease_against"])
        self.assertNotIn("te_pa_posture", self.values["te_pa_fv_ease_against"])
        laws = code(read("common/laws/extra_laws.txt"))
        self.assertIn("group = lawgroup_antitrust", flat(next(b for k, b in blocks(laws) if k == "law_dirigisme")))
        self.assertNotIn("te_pa_fv_ease_t_dirigiste_tt", self.loc)

    def test_stand_down_and_back_read_one_opposition_test(self):
        # review, finding 5: against the law, or its cartel threatened by it (te_pa_can_stall's own test)
        # issue #2188: both read the firm's side, against where the law would outlaw its cartel (te_pa_gen_side_<law>)
        opposes = flat(block(TR, "te_pa_fv_opposes"))
        self.assertEqual(opposes, "te_pa_gen_side_enacting < 0")
        # pa7: a cartel is always known, so the hovers' cartel line names any cartel the law would outlaw, and its side
        # is against whether it is proven or not (the second review of #2188 held an unknown one's to neutral)
        self.assertEqual(flat(block(TR, "te_pa_fv_cartel_at_stake")),
                         "te_pa_holds_cartel = yes te_pa_law_threatens_cartel = yes")
        self.assertIn("var:te_pa_cartel_proven ?= 1", flat(block(TRUST_TRIGGERS, "te_pa_holds_proven_cartel")))
        self.assertIn("te_pa_gen_side_enacting < 0", flat(block(POLITICS_TRIGGERS, "te_pa_can_stall")))
        self.assertIn("te_pa_gen_side_enacting < 0", flat(block(TR, "te_pa_fv_side_free")))
        self.assertIn("te_pa_fv_opposes = yes", flat(block(TR, "te_pa_fv_down_open")))
        self.assertNotIn("te_pa_gen_stance_enacting", flat(block(TR, "te_pa_fv_down_open")))
        self.assertIn("text = te_pa_fv_against_tt scope:te_pa_row ?= { var:te_pa_r_firm ?= { te_pa_fv_opposes = yes } }",
                      flat(block(TR, "te_pa_fv_can_down_row")))
        # both prices read the one side: a cartel defender is priced as the most opposed (-2, the config's CARTEL_SIDE)
        self.assertNotIn("te_pa_fv_cartel_stance", self.n)
        self.assertEqual(self.values["te_pa_fv_stance_read"], "value = te_pa_gen_side_enacting")
        self.assertIn("limit = { te_pa_fv_stance_read <= 0 } value = te_pa_fv_stance_read", self.values["te_pa_fv_back_against"])
        stance_read = lambda stance, cartel: min(stance, -2) if cartel else stance
        down = lambda s: self.price(self.n["te_pa_fv_down_base"], max(-s - 1, 0))
        back = lambda s: self.price(self.n["te_pa_fv_back_base"], (-s + self.n["te_pa_fv_back_neutral"]) if s <= 0 else 0)
        # a cartel defender at stance +1 on a law that threatens its cartel: Stand Down 20, Back This Law 60, the
        # cartel line's "two points" and "+300%" (it shows only where the side is the known cartel's -2)
        self.assertEqual((down(stance_read(1, True)), back(stance_read(1, True))), (20, 60))
        self.assertEqual(back(stance_read(1, True)), self.price(self.n["te_pa_fv_back_base"], 3))
        self.assertIn("+300%", self.loc["te_pa_fv_back_t_cartel_tt"])
        self.assertIn("two points", self.loc["te_pa_fv_down_t_cartel_tt"])
        self.assertEqual((down(stance_read(-1, False)), back(stance_read(1, False))), (10, 15))
        # the hovers say so, and the AI picks among the same firms
        self.assertIn("te_pa_fv_cartel_at_stake = yes } custom_tooltip = te_pa_fv_down_t_cartel_tt",
                      flat(block(FX, "te_pa_fv_req_down")))
        self.assertIn("custom_tooltip = te_pa_fv_back_t_base_tt if = { limit = { te_pa_fv_cartel_at_stake = yes } "
                      "custom_tooltip = te_pa_fv_back_t_cartel_tt }", flat(block(FX, "te_pa_fv_req_back")))
        quarter = flat(block(FX, "te_pa_fv_ai_quarter"))
        self.assertEqual(quarter.count("te_pa_fv_opposes = yes"), 2)
        self.assertNotIn("te_pa_gen_stance_enacting < 0", quarter)

    def test_back_this_law_is_never_bought_for_nothing(self):
        # review, finding 5: its money goes, or its speed, or the firm would oppose (Back stands it down)
        self.assertIn("te_pa_fv_back_does_some = yes", flat(block(TR, "te_pa_fv_back_open")))
        self.assertEqual(flat(block(TR, "te_pa_fv_back_does_some")),
                         "OR = { te_pa_fv_back_money_goes = yes te_pa_fv_back_speed_goes = yes te_pa_fv_opposes = yes }")
        self.assertIn("text = te_pa_fv_back_nothing_tt scope:te_pa_row ?= { var:te_pa_r_firm ?= { "
                      "te_pa_fv_back_does_some = yes } }", flat(block(TR, "te_pa_fv_can_back_row")))
        self.assertIn("te_pa_fv_back_open = yes", flat(block(TR, "te_pa_fv_ai_back_ok")))

    def test_the_cap_holds_each_price_to_favors_most(self):
        # review, finding 8: a chartered cartel at strength 100 (base 60, x2.5: 150), and Back This Law from a firm
        # strongly against the law, all of its money secret, with Grievance 20 (15 x 7: 105), would ask more than any
        # firm can hold
        n = self.n
        self.assertEqual(n["te_pa_favor_max"], 100)
        self.assertEqual(self.price(60, n["te_pa_fv_ease_lawful"] + n["te_pa_fv_ease_charter"]), 100)
        self.assertEqual(self.price(n["te_pa_fv_back_base"], 3 + 1 + 20 * n["te_pa_fv_griev_step"]), 100)
        cap = flat(block(FX, "te_pa_fv_cap_tt"))
        # pa5: the laws' line first (test_private_actors_favor_price.py), then the holds
        self.assertEqual(cap, "if = { limit = { te_pa_fv_law_part < 0 } custom_tooltip = te_pa_fv_t_law_less_tt } "
                              "else_if = { limit = { te_pa_fv_law_part > 0 } custom_tooltip = te_pa_fv_t_law_more_tt } "
                              "if = { limit = { te_pa_fv_price_$REQ$_full < te_pa_fv_price_least } "
                              "custom_tooltip = te_pa_fv_least_tt } "
                              "if = { limit = { te_pa_fv_price_$REQ$_full > te_pa_favor_max } "
                              "custom_tooltip = te_pa_fv_cap_tt }")
        for req, terms in (("ease", "te_pa_fv_req_ease"), ("down", "te_pa_fv_req_down"),
                           ("back", "te_pa_fv_req_back"), ("gov", "te_pa_fv_req_gov")):
            with self.subTest(request=req):
                body = flat(block(FX, terms))
                self.assertIn(f"te_pa_fv_griev_tt = yes te_pa_fv_cap_tt = {{ REQ = {req} }}", body)
        self.assertIn("ScriptValue('te_pa_favor_max')", self.loc["te_pa_fv_cap_tt"])

    def test_a_cautious_firm_with_no_room_left_is_told_so(self):
        # review, finding 7: under Donation Limits a cautious firm whose open room is used up gives nothing; its
        # reason is its own, not the Funds'
        back = flat(block(FX, "te_pa_fv_req_back"))
        order = [back.index(k) for k in ("te_pa_fv_back_no_money_owned_tt", "te_pa_fv_back_no_money_law_tt",
                                          "te_pa_fv_back_no_money_room_tt", "te_pa_fv_back_no_money_funds_tt")]
        self.assertEqual(order, sorted(order))
        self.assertIn("limit = { te_pa_fv_cm_total_now <= 0 } custom_tooltip = te_pa_fv_back_no_money_room_tt", back)
        gov = flat(block(TR, "te_pa_fv_can_gov_row"))
        self.assertIn("text = te_pa_fv_gov_money_tt scope:te_pa_row ?= { var:te_pa_r_firm ?= { te_pa_cm_allowed = yes } }",
                      gov)
        self.assertIn("text = te_pa_fv_gov_room_tt scope:te_pa_row ?= { var:te_pa_r_firm ?= { "
                      "te_pa_fv_gov_money_ok = yes } }", gov)
        for key in ("te_pa_fv_back_no_money_room_tt", "te_pa_fv_gov_room_tt"):
            self.assertIn("GetActiveLawFromGroup('lawgroup_electoral_finance')", self.loc[key])
        # the open room is the firm's under Donation Limits, and a cautious firm adds nothing secret
        self.assertEqual(self.secret_share("law_donation_limits", 1000, 0, -10), (0, 0))

    def test_the_hovers_say_what_the_code_does(self):
        # review, finding 10: Ease's term runs 60 months from the click (its end month), the cartel freed from the
        # next quarter's refresh; the secret term adds its share, not as much again
        self.assertEqual(flat(block(VA, "te_pa_fv_ease_until_value")),
                         "value = te_pa_fv_ease_years multiply = 12 add = te_history_month_index")
        does = self.loc["te_pa_fv_ease_does_tt"]
        self.assertTrue(does.startswith("Until #v [GetPlayer.MakeScope.ScriptValue('te_pa_fv_ease_years')|0]#! years "
                                        "from now"))
        self.assertIn("from the next quarter's refresh on", does)
        secret = self.loc["te_pa_fv_cm_t_secret_tt"]
        self.assertNotIn("as much again", secret)
        self.assertIn("ScriptValue('te_pa_fv_act_cm_secret')|+=%0", secret)
        self.assertEqual(self.values["te_pa_fv_act_cm_secret"],
                         "value = 0 scope:te_pa_act_firm ?= { add = te_pa_fv_cm_secret_share }")

    def secret_share(self, law, cost, room, bold):
        """The share of a full spend that goes in secret under an Electoral Finance law, as te_pa_campaign_spend
        splits it (a cautious executive, Boldness below te_pa_cm_secret_bold, gives nothing in secret)."""
        cautious = bold < 0
        if law in ("law_no_campaign_finance_laws", "law_unregulated_donations"):
            open_, hidden = cost, 0
        elif law == "law_donation_limits":
            open_, hidden = min(cost, room), 0 if cautious else max(cost - room, 0)
        else:
            open_, hidden = 0, 0 if cautious else cost
        total = open_ + hidden
        return (hidden / total if total else 0), total

    def test_the_money_requests_under_each_electoral_finance_law(self):
        n = self.n
        self.assertIn("limit = { te_pa_fv_back_money_goes = yes } add = te_pa_fv_cm_secret_share",
                      self.values["te_pa_fv_back_against"])
        self.assertIn("add = te_pa_fv_cm_secret_share", self.values["te_pa_fv_gov_against"])
        back, gov = n["te_pa_fv_back_base"], n["te_pa_fv_gov_base"]
        self.assertEqual((back, gov, n["te_pa_fv_back_neutral"], n["te_pa_fv_gov_hostile"]), (15, 15, 1, 1))
        # a firm for the law whose cost is 1000, with room for 400 open under Donation Limits
        cases = {
            ("law_no_campaign_finance_laws", 10): (0, 15),
            ("law_unregulated_donations", 10): (0, 15),
            ("law_donation_limits", 10): (0.6, 24),
            ("law_donation_limits", -10): (0, 15),       # cautious: the open part only
            ("law_publicly_funded_elections", 10): (1, 30),
        }
        for (law, bold), (share, price) in cases.items():
            with self.subTest(law=law, bold=bold):
                got, total = self.secret_share(law, 1000, 400, bold)
                self.assertAlmostEqual(got, share)
                self.assertEqual(self.price(gov, got), price)
                self.assertEqual(self.price(back, got), price)
        # under public funding a cautious firm gives nothing at all: the request is greyed (Back the Groups) or its
        # money part dropped (Back This Law), and the price leaves the money out
        self.assertEqual(self.secret_share("law_publicly_funded_elections", 1000, 0, -10), (0, 0))
        # Back This Law against the law it backs: +1 neutral, +2 and +3 at stance -1 and -2
        self.assertEqual([self.price(back, (-s + n["te_pa_fv_back_neutral"]) if s <= 0 else 0) for s in (1, 0, -1, -2)],
                         [15, 30, 45, 60])
        # Back the Groups with the largest governing group hostile to business, all in secret
        self.assertEqual(self.price(gov, n["te_pa_fv_gov_hostile"] + 1), 45)

    def test_the_split_mirrors_the_one_campaign_money_path(self):
        politics = {name: flat(body) for name, body in blocks(code(read(POLITICS_VALUES)))}
        for ours, theirs in (("te_pa_fv_cm_open_now", "te_pa_cm_open_value"),
                             ("te_pa_fv_cm_hidden_now", "te_pa_cm_hidden_value")):
            # organizations A2a: the campaign path's hidden part is a firm's alone (an organization's secret money is
            # A2b's), behind `te_pa_is_ma = no`, which a firm always passes: the firm's side is compared
            theirs_firm = re.sub(r"^value = 0 if = \{ limit = \{ te_pa_is_ma = no \} (.*) \} min = 0",
                                 r"value = 0 \1 min = 0", politics[theirs])
            with self.subTest(value=ours):
                self.assertEqual(self.values[ours],
                                 theirs_firm.replace("var:te_pa_cm_want", "te_pa_cm_cost_full_value"))
        for rel, name in ((FX, "te_pa_fv_back_spend_now"), (FX, "te_pa_fv_req_gov")):
            body = flat(block(rel, name))
            self.assertIn("te_pa_campaign_spend = { SIZE = full }", body)
            self.assertNotIn("te_pa_spend_funds", body)

    def test_a_cautious_firm_gives_only_the_open_part(self):
        self.assertIn("te_pa_v_bold >= te_pa_cm_secret_bold", self.values["te_pa_fv_cm_hidden_now"])
        allowed = flat(block(POLITICS_TRIGGERS, "te_pa_cm_allowed"))
        self.assertIn("te_pa_ef_public = yes } } te_pa_v_bold >= te_pa_cm_secret_bold", allowed)
        triggers = {name: flat(body) for name, body in blocks(code(read(TR)))}
        self.assertIn("te_pa_cm_allowed = yes", triggers["te_pa_fv_back_money_goes"])
        self.assertIn("te_pa_fv_cm_total_now > 0", triggers["te_pa_fv_back_money_goes"])
        self.assertEqual(triggers["te_pa_fv_gov_money_ok"], "te_pa_cm_allowed = yes te_pa_fv_cm_total_now > 0")
        back = flat(block(FX, "te_pa_fv_req_back"))
        self.assertIn("limit = { te_pa_cm_allowed = no } custom_tooltip = te_pa_fv_back_no_money_law_tt", back)
        # the money part alone is dropped: Stand Down and the speed go on
        self.assertLess(back.index("te_pa_fv_back_down_tt"), back.rindex("te_pa_fv_back_money_goes"))

    def test_nothing_goes_to_the_treasury(self):
        effects = code(read(FX))
        for word in ("add_treasury", "add_money", "change_treasury", "add_investment_pool"):
            self.assertNotIn(word, effects)
        self.assertIn("treasury", self.loc["te_pa_fv_gov_no_treasury_tt"].lower())
        self.assertIn("custom_tooltip = te_pa_fv_gov_no_treasury_tt", flat(block(FX, "te_pa_fv_req_gov")))
        self.assertIn("treasury", self.loc["te_pa_fv_back_money_tt"].lower())

    def test_the_hovers_name_the_law_live(self):
        groups = {"lawgroup_antitrust": ("te_pa_fv_ease_t_lawful_tt", "te_pa_fv_ease_t_unlawful_tt"),
                  "lawgroup_electoral_finance": ("te_pa_fv_cm_t_secret_tt", "te_pa_fv_back_no_money_law_tt",
                                                 "te_pa_fv_gov_money_tt", "te_pa_fv_back_no_money_room_tt",
                                                 "te_pa_fv_gov_room_tt"),
                  "lawgroup_economic_system": ("te_pa_fv_owned_tt", "te_pa_fv_back_no_money_owned_tt")}
        known = set(json.loads((ROOT / "vanilla_parsed/common/law_groups.json").read_text(encoding="utf-8")))
        known |= set(re.findall(r"(?m)^(lawgroup_\w+) = \{", read("common/law_groups/extra_law_groups.txt")))
        for group, keys in groups.items():
            self.assertIn(group, known)
            for key in keys:
                with self.subTest(key=key):
                    self.assertIn(f"[GetPlayer.GetActiveLawFromGroup('{group}').GetName]", self.loc[key])
        # each term's line in the price's words is shown where the term applies
        ease = flat(block(FX, "te_pa_fv_req_ease"))
        self.assertIn("limit = { te_pa_cartel_lawful = yes } custom_tooltip = te_pa_fv_ease_t_lawful_tt } "
                      "else = { custom_tooltip = te_pa_fv_ease_t_unlawful_tt }", ease)
        for name in ("te_pa_fv_req_back", "te_pa_fv_req_gov"):
            self.assertIn("te_pa_fv_cm_some_secret = yes", flat(block(FX, name)))

    def test_every_request_writes_its_price_and_line(self):
        for req, verb in (("ease", 210), ("down", 211), ("back", 212)):
            with self.subTest(request=req):
                body = flat(block(FX, f"te_pa_fv_req_{req}"))
                self.assertIn(f"te_pa_fv_pay = {{ REQ = {req} }}", body)
                self.assertRegex(body, rf"te_pa_fv_req_(law_)?line = {{ VERB = {verb} }}")
        gov = flat(block(FX, "te_pa_fv_req_gov"))
        self.assertIn("te_pa_fv_pay = { REQ = gov }", gov)
        self.assertIn("te_pa_fv_req_line = { VERB = 214 }", gov)
        self.assertIn("te_pa_fv_req_line = { VERB = 213 }", gov)
        # the line names the group or the party's largest member
        self.assertIn("set_variable = { name = te_pa_l_ig value = scope:te_pa_fv_ig_n }", gov)
        for verb in (213, 214):
            self.assertIn("te_pa_ledger_ig", self.loc[f"te_pa_ledger_verb_{verb}"])
        for key, scope in (("te_pa_fv_gov_does_ig_tt", "gsInterestGroup('te_pa_cm_ig')"),
                           ("te_pa_fv_gov_does_party_tt", "sParty('te_pa_cm_party')")):
            self.assertIn(scope, self.loc[key])
            self.assertIn("te_pa_fv_act_cm_amount", self.loc[key])
        # the hover's names are the click's: te_pa_cm_pick_gov saves scopes alone, and the spend picks the same side
        self.assertLess(gov.index("te_pa_cm_pick_gov = yes"), gov.index("te_pa_fv_gov_does_"))
        self.assertIn("set_variable = { name = te_pa_cm_gov value = 1 } te_pa_campaign_spend = { SIZE = full } "
                      "remove_variable = te_pa_cm_gov", gov)


class MarkAndScandalTest(unittest.TestCase):
    """F8: the solicited mark and the government's scandal."""

    def test_the_mark_takes_only_the_secret_part(self):
        mark = flat(block(FX, "te_pa_fv_cm_mark"))
        self.assertTrue(mark.startswith("if = { limit = { var:te_pa_cm_hidden > 0 }"), mark)
        self.assertIn("value = te_pa_fv_v_cm_asked add = var:te_pa_cm_hidden",
                      flat(block(VA, "te_pa_fv_cm_asked_after_spend")))
        for name in ("te_pa_fv_back_spend_now", "te_pa_fv_req_gov"):
            body = flat(block(FX, name))
            self.assertIn("limit = { var:te_pa_spent ?= 1 } te_pa_fv_cm_mark = yes", body)
        # a firm's own campaign money is never marked; an organization's is, where the government asked for it (A2b's
        # review, the coordinator's decision: Back This Law's and Back the Groups in Government's spends)
        org = "common/scripted_effects/te_pa_org_pt_effects.txt"
        for name in ("te_pa_ofv_back_spend", "te_pa_ofv_gov"):
            self.assertIn("limit = { var:te_pa_spent ?= 1 } te_pa_fv_cm_mark = yes", flat(block(org, name)))
        for path in te_files("common"):
            if path.name in ("te_pa_favor_effects.txt", "te_pa_org_pt_effects.txt", "te_pa_osa_effects.txt"):
                continue
            self.assertNotIn("te_pa_fv_cm_mark", path.read_text(encoding="utf-8-sig"), path.name)

    def test_the_mark_fades_and_goes_with_the_money(self):
        after = flat(block(VA, "te_pa_fv_cm_asked_after_quarter"))
        self.assertEqual(after, "value = te_pa_fv_v_cm_asked multiply = te_pa_pat_keep max = te_pa_v_cm_secret")
        quarter = flat(block(FX, "te_pa_fv_firm_quarter"))
        self.assertIn("limit = { te_pa_v_cm_secret <= 0 } te_pa_fv_cm_unmark = yes", quarter)
        self.assertIn("var:te_pa_fv_cm_asked < te_pa_cm_secret_floor } te_pa_fv_cm_unmark = yes", quarter)
        unmark = flat(block(FX, "te_pa_fv_cm_unmark"))
        self.assertEqual(unmark, "te_pa_drop = { VAR = te_pa_fv_cm_asked } te_pa_drop = { VAR = te_pa_fv_cm_asked_law }")

    def test_the_exposure_reads_the_mark_first(self):
        expose = flat(block(POLITICS_EFFECTS, "te_pa_expose_cm"))
        self.assertTrue(expose.startswith("te_pa_fv_cm_exposed = yes"), expose[:80])
        exposed = flat(block(FX, "te_pa_fv_cm_exposed"))
        self.assertTrue(exposed.startswith("if = { limit = { te_pa_fv_v_cm_asked > 0 }"))
        self.assertIn("te_pa_ledger_add = { VERB = 217 KNOWN = 1 }", exposed)
        # the firm's own costs and the take-back are te_pa_expose_cm's, unchanged: the hook adds nothing to the firm
        self.assertNotIn("te_pa_stand_set", exposed)
        self.assertNotIn("te_pa_conn_set", exposed)
        self.assertNotIn("te_pa_favor_set", exposed)
        self.assertTrue(exposed.rstrip("} ").endswith("te_pa_fv_cm_unmark = yes"))

    def test_the_scandal_is_one_copy_at_a_time(self):
        # review, finding 6: the dynamic-modifier pattern. The exposure writes the end month and the kind on the
        # country and applies nothing; one refresh site removes both copies and re-applies the one its kind names,
        # untimed, while the month is ahead, and drops the two variables once it has passed
        exposed = flat(block(FX, "te_pa_fv_cm_exposed"))
        self.assertNotIn("add_modifier", exposed)
        self.assertIn("set_variable = { name = te_pa_fv_scandal_until value = te_pa_fv_scandal_until_value }", exposed)
        self.assertIn("set_variable = { name = te_pa_fv_scandal_kind value = 1 }", exposed)
        writers = {name for path in te_files("common")
                   for name, body in blocks(code(path.read_text(encoding="utf-8-sig")))
                   if re.search(r"add_modifier = \{ name = te_pa_fv_scandal_", body)}
        self.assertEqual(writers, {"te_pa_monthly"})
        refresh = flat(block(CORE_EFFECTS, "te_pa_monthly"))
        end = "else = { remove_variable = te_pa_fv_scandal_until te_pa_drop = { VAR = te_pa_fv_scandal_kind } }"
        refresh = refresh[refresh.index("if = { limit = { has_variable = te_pa_fv_scandal_until } "):]
        refresh = refresh[:refresh.index(end) + len(end)]
        self.assertTrue(refresh.startswith("if = { limit = { has_variable = te_pa_fv_scandal_until } "
                                           "te_pa_fv_scandal_clear = yes if = { limit = { te_pa_cn_w_open = "
                                           "{ VAR = te_pa_fv_scandal_until } }"))
        self.assertEqual(sorted(re.findall(r"add_modifier = \{ name = (te_pa_fv_scandal_\w+) \}", refresh)),
                         ["te_pa_fv_scandal_limits", "te_pa_fv_scandal_public"])
        self.assertNotRegex(refresh, r"\b(days|months|years) = ")
        self.assertIn("else = { remove_variable = te_pa_fv_scandal_until te_pa_drop = { VAR = te_pa_fv_scandal_kind } }",
                      refresh)
        clear = flat(block(FX, "te_pa_fv_scandal_clear"))
        self.assertEqual(clear, "remove_modifier = te_pa_fv_scandal_limits remove_modifier = te_pa_fv_scandal_public")
        # the month's pulse, once, after the quarter (where the exposure happens) and the resume
        monthly = flat(block(CORE_EFFECTS, "te_pa_monthly"))
        self.assertEqual(monthly.count("te_pa_fv_scandal_clear = yes"), 1)
        self.assertLess(monthly.index("te_pa_resume = yes"), monthly.index("te_pa_fv_scandal_clear = yes"))
        self.assertLess(monthly.index("te_pa_quarter = yes"), monthly.index("te_pa_fv_scandal_clear = yes"))
        # five years, as vanilla's normal_modifier_time (1825 days) gave it
        self.assertEqual(numbers()["te_pa_fv_scandal_months"], 60)
        self.assertEqual(flat(block(VA, "te_pa_fv_scandal_until_value")),
                         "value = te_history_month_index add = te_pa_fv_scandal_months")
        vanilla = json.loads((ROOT / "vanilla_parsed/common/script_values.json").read_text(encoding="utf-8"))
        self.assertEqual(float(vanilla["normal_modifier_time"][1]) / 365 * 12, 60)

    def test_the_rule_off_pauses_the_scandal_and_on_resumes_it(self):
        # the teardown takes the modifier and keeps the variables; the resume moves the end month on by the months
        # off, and the pulse's refresh, later the same month, applies it again
        teardown = flat(block(FX, "te_pa_fv_teardown"))
        self.assertEqual(teardown, "te_pa_fv_scandal_clear = yes")
        resume = flat(block(FX, "te_pa_favor_resume"))
        self.assertTrue(resume.startswith("te_pa_month_shift = { VAR = te_pa_fv_scandal_until } every_company"))

    def test_the_scandal_is_sized_by_the_law_it_was_asked_under(self):
        mods = {name: flat(body) for name, body in blocks(code(read(MODIFIERS)))}
        self.assertIn("country_legitimacy_base_add = -5", mods["te_pa_fv_scandal_limits"])
        self.assertIn("country_legitimacy_base_add = -10", mods["te_pa_fv_scandal_public"])
        n = numbers()
        self.assertEqual((n["te_pa_fv_k_scandal_limits"], n["te_pa_fv_k_scandal_public"]), (5, 10))
        self.assertIn("var:te_pa_fv_cm_asked_law ?= 2 } scope:te_pa_home = { set_variable = { name = "
                      "te_pa_fv_scandal_kind value = 2 } }", flat(block(FX, "te_pa_fv_cm_exposed")))
        self.assertIn("var:te_pa_fv_scandal_kind ?= 2 } add_modifier = { name = te_pa_fv_scandal_public }",
                      flat(block(CORE_EFFECTS, "te_pa_monthly")))
        self.assertIn("limit = { te_pa_ef_public = yes } value = 2", flat(block(VA, "te_pa_fv_cm_law_now")))

    def test_a_law_changed_afterwards_neither_dodges_nor_doubles_it(self):
        # the law is stamped on the mark at the spend and read at the exposure; the graver kept on a later spend
        writers = set()
        for path in te_files("common"):
            for name, body in blocks(code(path.read_text(encoding="utf-8-sig"))):
                if "name = te_pa_fv_cm_asked_law" in body:
                    writers.add(name)
        # and the movement mirror's read, which copies an organization's mark back as data (A2b's review)
        self.assertEqual(writers, {"te_pa_fv_cm_mark", "te_pa_gen_ma_mirror_read"})
        self.assertIn("NOT = { var:te_pa_fv_cm_asked_law ?= 2 }", flat(block(FX, "te_pa_fv_cm_mark")))
        # under No Campaign Finance Laws or Unregulated Donations nothing is secret, so nothing is marked; one
        # exposure clears the mark, so it can't land twice
        hidden = flat(block(VA, "te_pa_fv_cm_hidden_now"))
        self.assertIn("te_pa_ef_limits", hidden)
        self.assertIn("te_pa_ef_public", hidden)
        self.assertNotIn("te_pa_ef_open", hidden)

    def test_a_player_is_told_and_the_risk_is_said_beforehand(self):
        exposed = flat(block(FX, "te_pa_fv_cm_exposed"))
        self.assertIn("limit = { is_ai = no } post_notification = te_pa_fv_scandal", exposed)
        self.assertIn("te_pa_fv_scandal = {", read(MESSAGES))
        lc = loc()
        for key in ("name", "desc", "tooltip"):
            self.assertIn(f"notification_te_pa_fv_scandal_{key}", lc)
        risk = flat(block(FX, "te_pa_fv_cm_risk_tt"))
        self.assertEqual(risk, "if = { limit = { te_pa_fv_cm_some_secret = yes } custom_tooltip = te_pa_fv_cm_risk_tt }")
        self.assertIn("te_pa_fv_cm_risk_tt = yes", flat(block(FX, "te_pa_fv_req_gov")))
        self.assertIn("te_pa_fv_cm_risk_tt = yes", flat(block(FX, "te_pa_fv_req_back")))
        self.assertIn("te_pa_fv_k_scandal_public", lc["te_pa_fv_cm_risk_tt"])

    def test_the_teardown_takes_the_scandal(self):
        self.assertIn("te_pa_fv_scandal_clear = yes", flat(block(FX, "te_pa_fv_teardown")))
        self.assertIn("te_pa_fv_teardown = yes", flat(block(CORE_EFFECTS, "te_pa_teardown")))


class OwnershipEndedTest(unittest.TestCase):
    """F9: under Command Economy or Cooperative Ownership firms keep no money of their own."""

    def test_the_money_requests_are_greyed_with_one_reason(self):
        triggers = {name: flat(body) for name, body in blocks(code(read(TR)))}
        for req in ("ease", "gov"):
            with self.subTest(request=req):
                body = triggers[f"te_pa_fv_can_{req}_row"]
                self.assertTrue(body.startswith("te_pa_sa_row_ours = yes te_pa_fv_owned_ok = yes trigger_if = { "
                                                "limit = { te_pa_private_ownership_ended = no }"), body)
        for req in ("down", "back"):
            self.assertNotIn("te_pa_fv_owned_ok", triggers[f"te_pa_fv_can_{req}_row"])
        self.assertIn("te_pa_private_ownership_ended = no", triggers["te_pa_fv_owned_ok"])
        ended = flat(block("common/scripted_triggers/te_pa_core_triggers.txt", "te_pa_private_ownership_ended"))
        self.assertIn("law_command_economy", ended)
        self.assertIn("law_cooperative_ownership", ended)

    def test_back_this_law_drops_only_its_money(self):
        allowed = flat(block(POLITICS_TRIGGERS, "te_pa_cm_allowed"))
        self.assertTrue(allowed.startswith("owner = { te_pa_private_ownership_ended = no }"))
        back = flat(block(FX, "te_pa_fv_req_back"))
        self.assertIn("limit = { owner = { te_pa_private_ownership_ended = yes } } custom_tooltip = "
                      "te_pa_fv_back_no_money_owned_tt", back)
        # the price leaves the money part out: the secret share counts only where the money goes
        self.assertIn("limit = { te_pa_fv_back_money_goes = yes } add = te_pa_fv_cm_secret_share",
                      flat(block(VA, "te_pa_fv_back_against")))

    def test_an_eased_cartel_ends_early_without_a_refund(self):
        quarter = flat(block(FX, "te_pa_fv_firm_quarter"))
        self.assertIn("limit = { owner = { te_pa_private_ownership_ended = yes } } te_pa_fv_ease_end = { VERB = 218 }",
                      quarter)
        self.assertIn("limit = { te_pa_v_cartel <= 0 } te_pa_fv_ease_end = { VERB = 216 }", quarter)
        self.assertNotIn("te_pa_favor_set", flat(block(FX, "te_pa_fv_ease_end")))

    def test_favor_is_still_earned_lost_and_faded(self):
        for name in ("te_pa_fv_turn", "te_pa_fv_law_settled", "te_pa_fv_refused", "te_pa_fv_hostile"):
            self.assertNotIn("te_pa_private_ownership_ended", flat(block(FX, name)))

    def test_an_ai_government_never_picks_a_greyed_request(self):
        triggers = {name: flat(body) for name, body in blocks(code(read(TR)))}
        self.assertIn("te_pa_private_ownership_ended = no", triggers["te_pa_fv_ai_ease_ok"])
        self.assertIn("te_pa_private_ownership_ended = no", triggers["te_pa_fv_ai_gov_ok"])


class AITest(unittest.TestCase):
    """F4: who decides is the AI's; the rules are the player's."""

    def test_the_ai_runs_the_buttons_effects(self):
        quarter = flat(block(FX, "te_pa_fv_ai_quarter"))
        self.assertTrue(quarter.startswith("if = { limit = { is_ai = yes }"))
        called = set(re.findall(r"(te_pa_fv_req_\w+) = yes", quarter))
        self.assertEqual(called, {f"te_pa_fv_req_{r}" for r in REQUESTS})
        for req in REQUESTS:
            with self.subTest(request=req):
                sgui = flat(block(SGUIS, f"te_pa_fv_{req}_sgui"))
                self.assertIn(f"te_pa_fv_req_{req} = yes", sgui)
                self.assertIn("ai_is_valid = { always = no }", sgui)
                self.assertIn(f"is_valid = {{ te_pa_fv_can_{req}_row = yes }}", sgui)
        self.assertIn("te_pa_fv_ai_quarter = yes", flat(block(CORE_EFFECTS, "te_pa_quarter")))

    def test_the_ai_asks_only_what_a_player_could(self):
        triggers = {name: flat(body) for name, body in blocks(code(read(TR)))}
        for ai, needs in (("back", ("te_pa_fv_back_open = yes", "PRICE = te_pa_fv_price_back")),
                          ("down", ("te_pa_fv_down_open = yes", "PRICE = te_pa_fv_price_down")),
                          ("ease", ("te_pa_fv_ease_open = yes", "PRICE = te_pa_fv_price_ease")),
                          ("gov", ("te_pa_fv_gov_open = yes", "PRICE = te_pa_fv_price_gov"))):
            for need in needs:
                with self.subTest(request=ai, need=need):
                    self.assertIn(need, triggers[f"te_pa_fv_ai_{ai}_ok"])
        # no secret money asked while its legitimacy is low
        self.assertEqual(numbers()["te_pa_fv_ai_legit_min"], 50)
        for ai in ("back", "gov"):
            self.assertIn("te_pa_fv_cm_some_secret = yes", triggers[f"te_pa_fv_ai_{ai}_ok"])
            self.assertIn("te_pa_fv_ai_secret_ok = yes", triggers[f"te_pa_fv_ai_{ai}_ok"])

    def test_the_ai_eases_on_the_same_price_scale_as_its_suits(self):
        # te_pa_v_out_pricier is a fraction (0.4 is 40% over the base price); the AI's suit lines read it at 0.15 and
        # 0.3, so Ease's line sits between them, never at a whole-percent 20 it could never reach (review, finding 1).
        actions = numbers("common/script_values/te_pa_actions_values.txt")
        line = numbers()["te_pa_fv_ai_ease_price"]
        self.assertEqual(line, 0.2)
        self.assertGreaterEqual(line, actions["te_pa_sa_ai_price_restrained"])
        self.assertLessEqual(line, actions["te_pa_sa_ai_price_tolerated"])
        self.assertIn("te_pa_v_out_pricier >= te_pa_fv_ai_ease_price",
                      flat(block(TR, "te_pa_fv_ai_ease_ok")))

    def test_no_is_ai_in_a_rule(self):
        self.assertNotIn("is_ai", code(read(TR)).replace("te_pa_fv_ai_", ""))
        self.assertNotIn("is_ai", code(read(VA)))
        effects = {name: body for name, body in blocks(code(read(FX)))}
        uses = {name for name, body in effects.items() if re.search(r"\bis_ai\b", body)}
        # who decides (the AI's quarter) and who is told (the scandal's notice)
        self.assertEqual(uses, {"te_pa_fv_ai_quarter", "te_pa_fv_cm_exposed"})


class RuleAndClearTest(unittest.TestCase):
    """F6: the rule off and on, and the firm's clear."""

    def test_the_hooks_into_the_chassis(self):
        self.assertIn("te_pa_favor_resume = yes", flat(block(CORE_EFFECTS, "te_pa_resume")))
        self.assertIn("te_pa_favor_clear = yes", flat(block(CORE_EFFECTS, "te_pa_clear_firm")))
        resume = flat(block(FX, "te_pa_favor_resume"))
        for var in ("te_pa_fv_ease_until", "te_pa_fv_gov_again", "te_pa_fv_bk_until", "te_pa_fv_charter_month",
                    "te_pa_fv_suit_month", "te_pa_fv_ts_out", "te_pa_fv_ts_in1", "te_pa_fv_ts_in2", "te_pa_fv_touch"):
            self.assertIn(f"te_pa_month_shift = {{ VAR = {var} }}", resume)
        self.assertIn("te_pa_gen_fv_lg_shift = yes", resume)

    def test_the_clear_drops_every_record_on_the_firm(self):
        fx = code(read(FX))
        written = set(re.findall(r"set_variable = \{ name = (te_pa_fv[\w$]*)", fx))
        written = {w.replace("$S$", "out") for w in written if "$WHY$" not in w}
        transient = {"te_pa_fv_new", "te_pa_fv_g", "te_pa_fv_law", "te_pa_fv_lg", "te_pa_fv_n", "te_pa_fv_line_law",
                     "te_pa_fv_paid"}
        # F3 of the 2026-12-07 play-test feedback: the quiet-earn flag, removed in the same effect (te_pa_fv_turn)
        transient |= {"te_pa_fv_quiet"}
        # the scandal's two are the country's, not the firm's: its refresh drops them once its month has passed
        # (MarkAndScandalTest), and a rule-off keeps them for the resume
        transient |= {"te_pa_fv_scandal_until", "te_pa_fv_scandal_kind"}
        # P2 of the 2026-12-03 play-test notes: a month's count of earners, the country's, gone in the same effect
        transient |= {"te_pa_fv_mk_n", "te_pa_fv_tw_n"}
        # and the month's count of firms paid for investment rights, the country's, dropped by the month's line
        # (te_pa_fv_rights_line)
        transient |= {"te_pa_fv_rt_n"}
        clear = flat(block(FX, "te_pa_favor_clear")) + " " + flat(block(FX, "te_pa_fv_tariff_clear")).replace(
            "$S$", "out") + " " + flat(block(FX, "te_pa_fv_cm_unmark")) + " " + flat(block(FX, "te_pa_fv_back_drop"))
        self.assertIn("te_pa_drop = { VAR = te_pa_fv_wl_law }", flat(block(FX, "te_pa_favor_clear")))
        clear += " " + flat(block(FX, "te_pa_favor_clear"))
        self.assertIn("te_pa_fv_back_drop = yes", flat(block(FX, "te_pa_favor_clear")))
        for var in sorted(written - transient):
            with self.subTest(var=var):
                if var.endswith("_acc"):
                    continue
                self.assertIn(f"VAR = {var} ", clear + " ")
        for why in WHYS:
            self.assertIn(f"VAR = te_pa_fv_{why}_acc ", clear)
            self.assertIn(f"VAR = te_pa_fv_{why}_y ", clear)
        self.assertIn("te_pa_gen_fv_lg_clear = yes", clear)


class SurfacesTest(unittest.TestCase):
    """F5: the row's fourth bar, the expanded card's cell, the meter and the Favors card."""

    @classmethod
    def setUpClass(cls):
        cls.gui = pa_gui(ROOT)
        cls.loc = loc()

    def test_the_favors_card_sits_with_the_states_actions(self):
        # the owner, 2026-12-08: the firm's requests and the state's actions in the page's middle column, the requests
        # first, as the movement's page has its requests above its actions
        page = re.search(r"type te_pa_actor_page = \w+ \{.*?\n\t\}\n", self.gui, re.S).group(0)
        self.assertLess(page.index("te_pa_page_favors = {}"), page.index("te_pa_page_firm = {}"))
        ma = re.search(r"type te_pa_ma_page = \w+ \{.*?\n\t\}\n", self.gui, re.S).group(0)
        self.assertLess(ma.index("te_pa_ma_page_requests = {}"), ma.index("te_pa_ma_page_actions = {}"))
        holdings = re.search(r"type te_pa_page_holdings = flowcontainer \{.*?\n\t\}\n", self.gui, re.S).group(0)
        self.assertNotIn("te_pa_page_favors = {}", holdings)
        card = re.search(r"type te_pa_page_favors = flowcontainer \{.*?\n\t\}\n", self.gui, re.S).group(0)
        self.assertIn("using = te_own_country_only", card)
        self.assertIn("[Not( GetMetaPlayer.IsObserver )]", card)
        for req in REQUESTS:
            with self.subTest(request=req):
                self.assertIn(f"datacontext = \"[GetScriptedGui('te_pa_fv_{req}_sgui')]\"", card)
                self.assertIn(f'tooltip = "te_pa_fv_{req}_btn_tt"', card)
                tt = self.loc[f"te_pa_fv_{req}_btn_tt"]
                self.assertIn(f"te_pa_fv_row_price_{req}", tt)
                self.assertIn("ScriptedGui.IsValidTooltip", tt)
                self.assertIn("ScriptedGui.ExecuteTooltip", tt)
        self.assertEqual(self.loc["te_pa_fv_gov_btn"], "Back the Groups in Government")

    def test_the_row_bar_and_the_meter(self):
        # the compact row's Favor since the owner's brief of 2026-12-12: its posture's cell, the figure, not a bar
        self.assertIn('tooltip = "te_pa_row_fv_tt"', self.gui)
        self.assertIn("ScriptContainer.GetVariableValue('te_pa_r_fv')", self.gui)
        self.assertIn('text = "te_pa_row_fv"', self.gui)
        self.assertIn('text = "te_pa_rx_fv_cell"', self.gui)

    def test_every_key_the_effects_and_triggers_show_exists(self):
        keys = set()
        for rel in (FX, TR):
            text = code(read(rel))
            keys |= set(re.findall(r"custom_tooltip = (te_[\w$]+)", text))
            keys |= set(re.findall(r"text = (te_[\w$]+)", text))
        keys = {k.replace("$REQ$", r) for k in keys for r in (REQUESTS if "$REQ$" in k else ("",))}
        keys = {k.replace("$HOW$", "") for k in keys}
        self.assertGreater(len(keys), 40)
        for key in sorted(keys):
            with self.subTest(key=key):
                self.assertIn(key, self.loc)

    def test_every_ledger_code_has_its_words(self):
        custom = read("common/customizable_localization/te_pa_custom_loc.txt")
        for verb in (200, 201, 202, 203, 204, 205, 210, 211, 212, 213, 214, 215, 216, 217, 218, 460, 461, 462):
            with self.subTest(verb=verb):
                self.assertIn(f"var:te_pa_l_verb ?= {verb} }}", custom)
                self.assertIn(f"te_pa_ledger_verb_{verb}", self.loc)
        for why in (200, 201, 202, 203):
            self.assertIn(f"te_pa_why_{why}", self.loc)


class RenameTest(unittest.TestCase):
    """The coordinator's rename: Fund the Government is Back the Groups in Government, a name no one can read as a
    payment to the state."""

    def test_no_text_or_script_keeps_the_old_name(self):
        for folder in ("common", "localization", "gui"):
            for path in (ROOT / folder).rglob("*"):
                if path.suffix not in (".txt", ".yml", ".gui"):
                    continue
                text = path.read_text(encoding="utf-8-sig")
                with self.subTest(file=path.name):
                    self.assertNotIn("Fund the Government", text)
                    self.assertNotIn("te_pa_fv_fund", text)

    def test_the_design_names_the_request_and_its_laws(self):
        design = read(DESIGN)
        self.assertIn("Back the Groups in Government", design)
        for section in ("F8", "F9"):
            self.assertRegex(design, rf"(?m)^#+ {section}\b")


if __name__ == "__main__":
    unittest.main()
