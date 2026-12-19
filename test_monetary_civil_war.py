# -*- coding: utf-8 -*-
"""What a revolution's winner takes over from the loser's central bank (#462).

``te_monetary_inherit_central_bank`` (common/scripted_effects/
te_monetary_civil_war_effects.txt) copies the loser's monetary state onto the
winner at ``on_civil_war_won``, through ``te_monetary_repair_after_civil_war``,
which the shared civil-war layer (#467) calls from ``te_civil_war_on_won``.
Its safety rests on a classification: state and
choices are copied, while bookkeeping that records which modifier is physically
on which object is not — copying an ``_applied`` tracker without its modifier
is audit F7's bug. The engine checks none of this, so these tests do:

* every variable the effect writes is one the monetary system itself writes;
* no tracker is copied;
* every monetary variable is classified — copied, or listed in NOT_COPIED
  below — so a new contract variable fails here until someone decides;
* the copy is reached only through the repair's rebel-win guard, which reads
  the shared layer's ``te_cw_rebels_won`` and ``scope:te_cw_loser``; the
  system keeps no which-side-won pointer of its own (no ``te_cw_parent``).
"""

import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def _path(*parts):
    return os.path.join(REPO, *parts)


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return re.sub(r"#[^\n]*", "", f.read())


def _block(text, name):
    """The body of the top-level ``name = { ... }`` block."""
    m = re.search(r"^" + re.escape(name) + r"\s*=\s*\{", text, re.M)
    if m is None:
        raise AssertionError(f"{name} not found")
    depth = 0
    for i in range(m.end() - 1, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[m.end():i]
    raise AssertionError(f"{name} is not closed")


EFFECTS = _path("common", "scripted_effects", "te_monetary_civil_war_effects.txt")
ON_ACTIONS = _path("common", "on_actions", "te_monetary_on_actions.txt")
SHARED_ON_ACTIONS = _path("common", "on_actions", "te_civil_war_on_actions.txt")

# The files whose variables make up the monetary contract.
MONETARY_FILES = [
    ("common", "scripted_effects", "te_monetary_effects.txt"),
    ("common", "scripted_effects", "te_monetary_fx_effects.txt"),
    ("common", "scripted_effects", "te_monetary_arrangement_effects.txt"),
    ("common", "scripted_effects", "te_monetary_union_effects.txt"),
    ("common", "scripted_effects", "te_monetary_credibility_effects.txt"),
    ("common", "scripted_guis", "te_monetary_sguis.txt"),
    ("common", "on_actions", "te_monetary_on_actions.txt"),
    ("events", "te_peg_events.txt"),
    ("events", "te_inflation_events.txt"),
    ("events", "te_monetary_arrangement_events.txt"),
    ("events", "te_monetary_union_events.txt"),
]

# Group (d) of the effect's header: deliberately NOT taken from the loser.
NOT_COPIED = {
    # Trackers: which modifier is physically on which object.
    "te_rate_paid_applied", "te_rate_paid_rooted", "te_mon_mod_home",
    "te_inflation_band_applied", "te_monetisation_minting_applied",
    "te_mon_stance_politics_applied", "te_mon_wage_dividend_applied",
    "te_fx_weak_applied", "te_fx_strong_applied",
    "te_capital_controls_fatigue_applied", "te_mon_arr_recipient_applied",
    "te_mon_arr_provider_applied", "te_mon_arr_standing_applied",
    "te_mon_board_lever_applied", "te_mon_board_seigniorage_applied",
    "te_mon_union_adopter_applied", "te_mon_union_banking_applied",
    "te_mon_union_reserve_applied", "te_mon_union_pressure_applied",
    "te_mon_union_seigniorage_applied", "te_mon_union_issuer_cut_applied",
    "te_mon_union_issuer_bank_applied", "te_mon_union_credit_applied",
    "te_mon_reserve_floor_applied",
    # Recomputed from scratch by the monthly update or the discovery.
    "te_mon_regime", "te_premium_structural", "te_premium_cyclical",
    "te_rate_paid_pts", "te_market_yield", "te_mon_deficit_pct",
    "te_neutral_rate", "te_mon_stance_gap", "te_mon_stance_band",
    "te_mon_stance_bar_pos", "te_cost_push", "te_basket_index",
    "te_basket_avg", "te_basket_market_owner", "te_gold_flow",
    "te_gold_flow_gap", "te_gold_flow_pct",
    "te_mon_overvaluation", "te_fx_imported", "te_mon_anchor_kind_new",
    "te_mon_anchor_rate", "te_mon_anchor_fx_index", "te_mon_anchor_c",
    "te_mon_anchor_target", "te_mon_anchor_core", "te_mon_arr_recipient_pts",
    "te_mon_arr_provider_pts", "te_mon_arr_standing_pts",
    "te_mon_union_holdouts", "te_mon_union_refusers",
    "te_mon_union_seigniorage_pts", "te_mon_commodity_centre",
    # The issuer's books (2026-11-14): its discovery's count of adopters and their
    # GDP, and this pulse's premium cut, extra interventions and capital-market credit.
    "te_mon_union_adopters", "te_mon_union_adopter_gdp_m",
    "te_mon_union_issuer_cut_pts", "te_mon_union_issuer_bank_pts",
    "te_mon_union_credit_pts",
    # What step 5's floor swallowed, and the part of a reserve currency's cut paid
    # as risk premium for it (#1812): both re-derived every pulse.
    "te_premium_floor_swallowed", "te_mon_reserve_floor_pts",
    # The Backstops rows' display figures (GUI audit BNK-13): te_mon_bs_cost_<kind>
    # (parsed as its prefix), the union's per-member share and its sum.
    "te_mon_bs_cost_", "te_mon_bs_cost_union", "te_mon_bs_union_pts",
    # The independence law's act, re-read from the winner's own law (#799).
    "te_mon_mandate_statute",
    # Per-pulse copies of world figures, and the global passes' shares.
    "te_mon_era_base_now", "te_mon_world_rate_now",
    "te_mon_world_inflation_now", "te_mon_world_own_num",
    "te_mon_world_own_den", "te_mon_world_infl_own_num",
    "te_mon_world_infl_own_den", "te_mon_anchored_gdp_m",
    # The safe-haven pass's share (Banking proposal item 4), rewritten every month.
    "te_mon_haven_inflow",
    # Scratch.
    "te_mon_work", "te_mon_work2", "te_mon_work_gdp", "te_mon_work_gdp_m",
    "te_mon_recap_work",
    # Event temporaries (120-day display flags on the ward).
    "te_lolr_answer", "te_lolr_paid",
    # te_peg.1's slump-road desc flag, and te_peg.3's asked flag: 120 days
    # each. The winner holds the suspension counter, not the loser's event, so
    # it must be asked afresh rather than inherit "already asked".
    "te_peg_crisis_slump", "te_peg_resume_asked",
    # te_mandate.1's asked flag (#799), 120 days, on te_peg.3's reasoning: the
    # winner is asked for its own act if its law needs one.
    "te_mon_mandate_asked",
    # What two reports print (#1556): te_union.2's leader, 30 days and removed
    # by the event, and the sum of the last swap-line settlement, read only by
    # the two notices posted in the same effect. Each describes something the
    # loser was told.
    "te_union_exit_from", "te_mon_swap_settled_amount",
    # TE_SELF_CHECK mon_union_issuer's one-pulse mark (2026-11-14): the winner's own
    # first qualifying pulse sets it again.
    "te_mon_union_issuer_check",
}

# Written by the effect other than through a copy, each for a stated reason:
# the seeded flag rides with the summed vault, the basket is re-seeded, the
# scan flag sends the arrangements through the discovery, and te_mon_work is
# the scratch the timed-modifier ladder reads. The repoint also carries the
# Creditors' Consortium's own records of a receiver (te_cred_receiver, the
# treaty-less receivership) and of the leader that may impose its laws
# (te_cred_adjustment_by), so a revolution in the leader wipes neither.
DIRECT_WRITES = {
    "te_bank_gold", "te_gold_hot_money", "te_bank_gold_seeded",
    "te_basket_seeded", "te_mon_arr_scan", "te_mon_work",
    "te_mon_anchor", "te_mon_swap_provider", "te_mon_lolr_guarantor",
    "te_mon_receiver", "te_cred_receiver", "te_cred_adjustment_by",
}

# `name =` anywhere inside the block, not only first, so a write spelled
# `set_variable = { value = ... name = X }` is not missed.
WRITE = re.compile(
    r"(?:set_variable|change_variable|clamp_variable)\s*=\s*\{[^{}]*?\bname\s*=\s*(te_\w+)"
)

# Civil-war bookkeeping, not a monetary contract variable: the copy's
# once-per-loser marker.
CIVIL_WAR_BOOKKEEPING = {"te_mon_cw_bank_taken"}


def _monetary_variables():
    names = set()
    for parts in MONETARY_FILES:
        names |= set(WRITE.findall(_read(_path(*parts))))
    return names - CIVIL_WAR_BOOKKEEPING


def _copied():
    body = _block(_read(EFFECTS), "te_monetary_inherit_central_bank")
    take = set(re.findall(r"te_mon_cw_take\s*=\s*\{\s*VAR\s*=\s*(\w+)", body))
    take_scope = set(re.findall(r"te_mon_cw_take_scope\s*=\s*\{\s*VAR\s*=\s*(\w+)", body))
    return take, take_scope, body


class ClassificationTests(unittest.TestCase):
    def test_every_copied_variable_is_a_monetary_one(self):
        take, take_scope, body = _copied()
        written = set(WRITE.findall(body))
        known = _monetary_variables()
        for name in sorted(take | take_scope | written):
            with self.subTest(variable=name):
                self.assertIn(name, known, "not written by the monetary system")

    def test_no_tracker_is_copied(self):
        take, take_scope, body = _copied()
        for name in sorted(take | take_scope | set(WRITE.findall(body))):
            with self.subTest(variable=name):
                self.assertFalse(name.endswith("_applied"), "an _applied tracker is written")
        self.assertEqual(sorted((take | take_scope) & NOT_COPIED), [])

    def test_every_monetary_variable_is_classified(self):
        take, take_scope, body = _copied()
        classified = take | take_scope | set(WRITE.findall(body)) | NOT_COPIED
        missing = sorted(
            name for name in _monetary_variables() - classified
            if not name.startswith("te_mon_debug_")
        )
        self.assertEqual(
            missing, [],
            "classify these in te_monetary_civil_war_effects.txt (copy them) or "
            "in NOT_COPIED here (and say why in the effect's header)",
        )

    def test_not_copied_names_still_exist(self):
        stale = sorted(NOT_COPIED - _monetary_variables())
        self.assertEqual(stale, [])

    def test_direct_writes_are_the_documented_ones(self):
        _take, _take_scope, body = _copied()
        effects = _read(EFFECTS)
        written = set(WRITE.findall(body))
        written |= set(WRITE.findall(_block(effects, "te_mon_cw_repoint_to_winner")))
        self.assertEqual(written, DIRECT_WRITES)

    def test_the_vault_is_added_not_replaced(self):
        body = _copied()[2]
        self.assertRegex(
            body, r"change_variable\s*=\s*\{\s*name\s*=\s*te_bank_gold\s+add\s*=\s*"
            r"scope:te_cw_loser\.var:te_bank_gold")
        self.assertRegex(
            body, r"change_variable\s*=\s*\{\s*name\s*=\s*te_gold_hot_money\s+add\s*=\s*"
            r"scope:te_cw_loser\.var:te_gold_hot_money")
        # The inheritance guard: an equal vault is the loser's own, inherited.
        self.assertIn("NOT = { var:te_bank_gold = scope:te_cw_loser.var:te_bank_gold }", body)

    def test_timed_modifier_durations_are_literals(self):
        ladder = _block(_read(EFFECTS), "te_mon_cw_add_timed")
        durations = re.findall(r"\b(?:days|months|years)\s*=\s*(\S+)", ladder)
        self.assertTrue(durations)
        for value in durations:
            with self.subTest(duration=value):
                self.assertRegex(value, r"^\d+$")

    def test_ladder_is_exact_when_short_and_never_more_than_three_months_off(self):
        """Walk the ladder the way the engine does, for every remainder a counter can hold."""
        ladder = _block(_read(EFFECTS), "te_mon_cw_add_timed")
        rungs = [
            (int(threshold), int(months))
            for threshold, months in re.findall(
                r"var:te_mon_work\s*>\s*(\d+)\s*\}\s*add_modifier\s*=\s*\{\s*name\s*=\s*\$NAME\$"
                r"\s+months\s*=\s*(\d+)", ladder)
        ]
        self.assertEqual(len(rungs), ladder.count("add_modifier"))

        def added(remaining):
            for threshold, months in rungs:  # if / else_if: the first that holds
                if remaining > threshold:
                    return months
            return 0

        self.assertEqual(added(0), 0)
        for remaining in range(1, 121):
            with self.subTest(remaining=remaining):
                if remaining < 6:
                    self.assertEqual(added(remaining), remaining)
                else:
                    self.assertLessEqual(abs(added(remaining) - remaining), 3)


# The five timed modifiers that had no clock until #470: modifier -> (counter,
# its term in months, decaying?).
CLOCKED = {
    "te_mon_peg_broken_premium": ("te_mon_peg_broken_months", 60, False),
    "te_mon_peg_devaluation_pressure": ("te_mon_peg_devaluation_months", 24, True),
    "te_mon_currency_reform_premium": ("te_mon_currency_reform_months", 120, False),
    "te_mon_union_exit_premium": ("te_mon_union_exit_months", 120, True),
    "te_mon_union_independence": ("te_mon_union_independence_months", 120, False),
}


class TimedClockTests(unittest.TestCase):
    """#470: each timed modifier a rebel win used to clear has a month counter."""

    def _adds(self):
        """(file, the 40 lines after each real add of a clocked modifier), show_as_tooltip copies left out."""
        found = []
        for parts in MONETARY_FILES:
            text = _read(_path(*parts))
            for m in re.finditer(r"add_modifier\s*=\s*\{\s*name\s*=\s*(\w+)([^{}]*)\}", text):
                if m.group(1) not in CLOCKED:
                    continue
                before = text[max(0, m.start() - 200):m.start()]
                if re.search(r"show_as_tooltip\s*=\s*\{[^}]*$", before):
                    continue
                found.append((parts[-1], m.group(1), m.group(2), text[m.end():m.end() + 400]))
        return found

    def test_every_add_sets_its_counter_to_the_full_term(self):
        adds = self._adds()
        self.assertEqual(sorted({name for _f, name, _b, _a in adds}), sorted(CLOCKED))
        for file, name, body, after in adds:
            counter, months, decaying = CLOCKED[name]
            with self.subTest(file=file, modifier=name):
                days = int(re.search(r"days\s*=\s*(\d+)", body).group(1))
                self.assertAlmostEqual(days / 30.4, months, delta=1)
                self.assertEqual(bool(re.search(r"is_decaying\s*=\s*yes", body)), decaying)
                self.assertRegex(
                    after, r"set_variable\s*=\s*\{\s*name\s*=\s*" + counter + r"\s+value\s*=\s*" + str(months) + r"\s*\}")

    def test_every_counter_is_copied_ticked_and_restored(self):
        take, _take_scope, body = _copied()
        effects = _read(EFFECTS)
        tick = _block(effects, "te_mon_cw_tick_penalty_clocks")
        for name, (counter, months, decaying) in CLOCKED.items():
            with self.subTest(modifier=name):
                self.assertIn(counter, take)
                self.assertRegex(tick, r"te_mon_cw_tick\s*=\s*\{\s*VAR\s*=\s*" + counter + r"\s*\}")
                if decaying:
                    self.assertRegex(
                        body, r"te_mon_cw_restore_decaying_" + str(months) + r"\s*=\s*\{\s*NAME\s*=\s*" + name
                        + r"\s+VAR\s*=\s*" + counter + r"\s*\}")
                else:
                    self.assertRegex(
                        body, r"te_mon_cw_restore_timed\s*=\s*\{\s*NAME\s*=\s*" + name
                        + r"\s+VAR\s*=\s*" + counter + r"\s*\}")
        # The copy comes before the re-adds that read it.
        self.assertLess(body.index("VAR = te_mon_union_independence_months }"),
                        body.index("te_mon_cw_restore_timed"))

    def test_the_clocks_tick_every_month_outside_the_update(self):
        monthly = _block(_read(ON_ACTIONS), "te_monetary_monthly_on_action")
        self.assertRegex(monthly, r"te_monetary_monthly_update\s*=\s*yes\s*te_mon_cw_tick_penalty_clocks\s*=\s*yes")
        self.assertRegex(
            _block(_read(EFFECTS), "te_mon_cw_tick"),
            r"has_variable\s*=\s*\$VAR\$\s*var:\$VAR\$\s*>\s*0\s*\}\s*"
            r"change_variable\s*=\s*\{\s*name\s*=\s*\$VAR\$\s+subtract\s*=\s*1\s*\}")

    def test_a_decaying_one_resumes_at_the_share_left(self):
        """Literal months and multipliers (cr_rebuild_outcome_modifier's ladder), never a variable."""
        effects = _read(EFFECTS)
        for term in (24, 120):
            ladder = _block(effects, f"te_mon_cw_restore_decaying_{term}")
            rungs = [
                (int(t), int(m), float(x)) for t, m, x in re.findall(
                    r"var:\$VAR\$\s*>\s*(\d+)\s*\}\s*add_modifier\s*=\s*\{\s*name\s*=\s*\$NAME\$\s+"
                    r"months\s*=\s*(\d+)\s+multiplier\s*=\s*([\d.]+)\s+is_decaying\s*=\s*yes\s*\}", ladder)]
            with self.subTest(term=term):
                self.assertEqual(len(rungs), ladder.count("add_modifier"))
                self.assertNotIn("var:te_mon_work", ladder)
                self.assertEqual(rungs[0][1], term)
                self.assertEqual(rungs[-1][0], 0)

                def added(remaining):
                    for threshold, months, mult in rungs:
                        if remaining > threshold:
                            return months, mult
                    return 0, 0

                self.assertEqual(added(0), (0, 0))
                width = 2 if term == 24 else 12
                for remaining in range(1, term + 1):
                    months, mult = added(remaining)
                    with self.subTest(term=term, remaining=remaining):
                        self.assertLessEqual(abs(months - remaining), width)
                        self.assertAlmostEqual(mult, months / term, delta=0.01)
        # The flat ladder stays flat.
        ladder = _block(effects, "te_mon_cw_add_timed")
        self.assertNotIn("is_decaying", ladder)
        self.assertNotIn("multiplier", ladder)


class WiringTests(unittest.TestCase):
    def test_the_copy_runs_only_behind_the_rebel_win_guard(self):
        won = _block(_read(SHARED_ON_ACTIONS), "te_civil_war_on_won")
        order = [won.index(f"{name} = yes") for name in
                 ("te_civil_war_resolve_sides", "te_monetary_repair_after_civil_war", "te_civil_war_clear")]
        self.assertEqual(order, sorted(order))
        body = _block(_read(EFFECTS), "te_monetary_repair_after_civil_war")
        self.assertRegex(
            body, r"^\s*if\s*=\s*\{\s*limit\s*=\s*\{\s*has_variable\s*=\s*te_cw_rebels_won"
            r"\s*var:te_cw_rebels_won\s*=\s*1\s*\}")
        guard = re.search(
            r"limit\s*=\s*\{\s*scope:te_cw_loser\s*\?=\s*\{\s*is_country_alive\s*=\s*no"
            r"\s*has_variable\s*=\s*te_rate_paid_pts\s*var:te_rate_paid_pts\s*>=\s*0\.5\s*\}"
            r"\s*NOT\s*=\s*\{\s*var:te_mon_cw_bank_taken\s*\?=\s*scope:te_cw_loser\s*\}\s*\}",
            body)
        self.assertIsNotNone(guard)
        self.assertEqual(body.count("te_monetary_inherit_central_bank"), 1)
        call = body.index("te_monetary_inherit_central_bank")
        self.assertGreater(call, guard.end())
        # Once per loser: the marker names the object the bank was taken from.
        self.assertRegex(
            body[call:],
            r"set_variable\s*=\s*\{\s*name\s*=\s*te_mon_cw_bank_taken\s+value\s*=\s*scope:te_cw_loser\s*\}")
        # Nothing else calls either effect.
        callers = {"te_monetary_inherit_central_bank": [], "te_monetary_repair_after_civil_war": []}
        for top in ("common", "events"):
            for root, _dirs, files in os.walk(_path(top)):
                for name in files:
                    if not name.endswith(".txt"):
                        continue
                    text = _read(os.path.join(root, name))
                    for effect, found in callers.items():
                        found.extend([name] * len(re.findall(re.escape(effect) + r"\s*=\s*yes", text)))
        self.assertEqual(callers["te_monetary_inherit_central_bank"], ["te_monetary_civil_war_effects.txt"])
        self.assertEqual(callers["te_monetary_repair_after_civil_war"], ["te_civil_war_on_actions.txt"])

    def test_the_private_pointer_is_retired(self):
        """The shared layer decides who won; this system hooks no civil-war end of its own."""
        text = _read(ON_ACTIONS)
        self.assertNotRegex(text, r"^on_civil_war_won\s*=", "the shared te_civil_war_on_won calls the repair")
        for hook in ("on_revolution_start", "on_secession_start"):
            with self.subTest(hook=hook):
                # The rebels' own monetary state stays: they price their loans with it.
                self.assertRegex(
                    _block(text, hook), r"^\s*on_actions\s*=\s*\{\s*te_monetary_on_country_released\s*\}\s*$")
        self.assertRegex(
            _block(text, "on_monthly_pulse_country"),
            r"^\s*on_actions\s*=\s*\{\s*te_monetary_monthly_on_action\s*\}\s*$")
        for top in ("common", "events"):
            for root, _dirs, files in os.walk(_path(top)):
                for name in files:
                    if name.endswith(".txt"):
                        with self.subTest(file=name):
                            self.assertNotIn("te_cw_parent", _read(os.path.join(root, name)))

    def test_the_marker_goes_once_its_loser_no_longer_resolves(self):
        monthly = _block(_read(ON_ACTIONS), "te_monetary_monthly_on_action")
        self.assertRegex(
            monthly, r"if\s*=\s*\{\s*limit\s*=\s*\{\s*has_variable\s*=\s*te_mon_cw_bank_taken"
            r"\s*NOT\s*=\s*\{\s*exists\s*=\s*var:te_mon_cw_bank_taken\s*\}\s*\}"
            r"\s*remove_variable\s*=\s*te_mon_cw_bank_taken\s*\}")

    def test_every_loser_read_is_through_the_saved_scope(self):
        """The repair reads the shared layer's results, never its raw pointers."""
        effects = _read(EFFECTS)
        for raw in ("var:te_cw_origin", "var:te_cw_parent", "global_var:te_cw_ending", "te_cw_role", "prev"):
            with self.subTest(raw=raw):
                self.assertNotIn(raw, effects)


if __name__ == "__main__":
    unittest.main()
