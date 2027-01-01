"""Monte-Carlo simulation of the banking cycle + monetary policy loop.

WHY THIS EXISTS
---------------
`je_banking_cycle`'s monthly pulse and `te_monetary_monthly_update` are a coupled
feedback loop: the policy rate sets a stance gap, the stance gap pushes momentum
and bubble pressure, the cycle phase leans the mandate's rate target back. Nothing
in the repo tells you what that loop *does* over a century — how often it crashes,
how long downturns last, how much the currency law or the delegation mandate
matters. This runs the loop a few thousand times and reports the distribution.

WHAT IS PORTED, AND FROM WHERE
------------------------------
Control flow is hand-ported from script; every *number* is read out of the mod
files at import time by `ModConstants` (below), so retuning a script value or a
static modifier changes this simulation without editing it. A renamed or deleted
constant raises at startup rather than silently falling back to a literal.

Sources:
  common/journal_entries/je_banking.txt            monthly pulse order, seeds
  common/scripted_effects/banking_cycle_effects.txt  advance / crash / phase steps
  common/scripted_effects/te_monetary_effects.txt    target / drift / stance / gold
  common/script_values/te_monetary_script_values.txt the monetary constants
  common/script_values/extra_script_values.txt       nudge, crash mult, inertia
  common/static_modifiers/extra_modifiers.txt        phase, inertia, tool modifiers
  common/scripted_buttons/timeline_extended_scripted_buttons.txt  cb_* ai_chance
  common/laws/extra_laws.txt                         the four regime-rule grants
  events/minor_events.txt                            the crash event's options

TWO ENGINE SEMANTICS THAT CHANGE THE ANSWER
-------------------------------------------
1. `random_list` probability is w / (w + other weights), NOT w / 100. The crash
   check is `0 = { modifier = {...} }` against `100 = {}`, so p = w / (w + 100).
2. Inside a `random_list` entry's `modifier` block, `value =` REPLACES the entry's
   literal weight; only `add =` accumulates onto it. Vanilla does the same
   (`game/common/scripted_effects/04_neg_event_options_scripted_effects.txt`,
   `5 = { modifier = { value = neg_option_7_modifier } }`). So the mean-reversion
   nudge's `25 = { modifier = { value = var:finance_cycle_value subtract = 50
   divide = 5 } }` has weight (v-50)/5, not 25 + (v-50)/5.

THE ONE-MONTH LAGS, WHICH ARE LOAD-BEARING
------------------------------------------
`add_modifier`/`remove_modifier` are not visible inside the effect block that
issues them, so within one pulse:
  * `banking_cycle_advance_variables` reads the phase / inertia / fiscal modifiers
    that `banking_cycle_apply_phase_modifiers` put on at the END of LAST month;
    since vanilla 1.15 the journal entry declares them instead
    (`scaling_modifiers_while_active`, #1404), so the declarations read at most
    4 days late (the entry's update) instead of a pulse. The variables they
    follow move at the pulse, so they still carry last month's end state into
    this one and the model keeps the one-pulse lag;
  * the stance gap it reads is up to a month old by design (§16.3), because the
    order of `on_monthly_pulse_country` and the JE pulse is not guaranteed.
The simulation reproduces both. `--pulse-order` flips the second for sensitivity.

EXOGENOUS GAME STATE — THE FIDELITY RISK
----------------------------------------
Everything the script reads from the *engine* rather than from its own variables
has to be stubbed. These are the assumptions; they are the first thing to argue
with if a number here looks wrong.

  gdp                      1e7 at start, compounds at the sampled growth rate
  yearly GDP growth        AR(1), mean 2.0%, sd 1.2%  (feeds te_mon_growth_term)
  deficit as % of GDP      AR(1), mean 1.5%, sd 1.0%, x3 while at war
  scaled_debt              integrates the deficit, clamped 0..1.5. The deficit
                           term's `in_default` gate (#1084) reads scaled_debt >= 1,
                           which ANY steady deficit reaches within a few decades
                           here (no GDP denominator, no AI budget response), so the
                           term then stays off; compare the cap alone with
                           `--tune deficit_gates=off`
  is_at_war                2-state Markov, ~8% of months, mean run 24 months
  basket index (prices)    AR(1) log walk, sd 1.2%/yr  (feeds cost-push)
  scaled_gold_reserves     0.6 flat (only seeds the bank's vault)
  world inflation          1.5% flat (commodity money's specie term)
  world reference rate     te_mon_era_base by tech era: 3.0 / 2.5 / 2.0
  has_healthy_economy      false once scaled_debt > 0.6
  tech unlocks             by year, for the crash event's option list
  country_wage_pressure_add  0 by default (`--wage-pressure`). THE BIG ONE for
                           a delegated bank: labour laws grant +0.2 to +1.4pp
                           in game, and at zero this simulation had no standing
                           inflation pressure to fight, so it never saw the
                           15% overshoots players did (audit §12).

DELIBERATELY OUT OF SCOPE (pass 1)
----------------------------------
  * the 77 `banking_cycle_events.txt` random events. They are the bulk of the
    system's content and most of them move bubble/momentum, but every one is a
    player CHOICE. Excluding them makes this a study of the *mechanical* loop.
    `--event-channel` adds a crude aggregate stand-in for a sensitivity read.
  * crisis waves and the Great Depression chain: single-country sim.
    --imported-crash-years adds independent foreign arrivals, not cascades.
    Foreign severity is uniform over the five tier midpoints (10/30/50/70/90).
    Reach probability and delay are folded into the arrival interval; imported
    option modifiers (including decaying protectionism) and backstops are omitted.
  * te_peg.1, the convertibility crisis: only with --peg-slump (Config.peg_crisis),
    and always resolved as Defend. Elsewhere confidence can sit at 0 unanswered.
  * the FX index, monetisation, and phase-5 arrangements: held at par / zero.
    Foreign-borrowing limits, FX surrender and import financing therefore have
    no AI selection here, nor Sterilization on a floating currency (which slows
    the index); actual-script scenarios test their accounting. The
    two flow tools assume funding, since liquid treasury is not modeled.
    The currency's share of cost-push goes through the `fx_imported` hook, 0
    here; banking_deflation_trap.py plugs the script's loop into it. A deep
    deflation with the currency at par misses the loop that kept the §0.12
    playtest on the -10% clamp (banking_cycle_simulation.md F22), so measure
    deflation exits through that script.
  * --economy command|coop selects the alternate phases, laws and tool rules.
    --hold-tools fixes player tools for the entire run. --pool adds a toy weekly
    income/spending channel; it does not model the construction market itself.

USAGE
-----
    .venv/bin/python scripts/analysis/banking_cycle_sim.py --runs 400
    .venv/bin/python scripts/analysis/banking_cycle_sim.py --runs 400 --json out.json
    .venv/bin/python scripts/analysis/banking_cycle_sim.py --runs 200 --only fiat
    .venv/bin/python scripts/analysis/banking_cycle_sim.py --peg-slump --runs 400   # §24
"""

from __future__ import annotations

import argparse
import copy
import dataclasses
import json
import math
import os
import random
import re
import statistics
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
# Direct CLI execution starts with scripts/analysis on sys.path.
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from scripts.analysis.banking_sim_script import Rules, field as script_field  # noqa: E402

RULES = Rules(REPO)

SCRIPT_VALUE_FILES = [
    REPO / "common/script_values/te_monetary_script_values.txt",
    REPO / "common/script_values/extra_script_values.txt",
    REPO / "common/script_values/te_monetary_fx_script_values.txt",
    REPO / "common/script_values/banking_external_values.txt",
]
STATIC_MODIFIER_FILE = REPO / "common/static_modifiers/extra_modifiers.txt"
LAW_FILE = REPO / "common/laws/extra_laws.txt"
INSTITUTION_FILE = REPO / "common/institutions/extra_institutions.txt"


# ─────────────────────────────────────────────────────────────────────────────
# Reading the numbers out of the mod
# ─────────────────────────────────────────────────────────────────────────────


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def _block(src: str, name: str) -> str | None:
    """Return the brace-balanced body of `name = { ... }`, or None."""
    m = re.search(r"^%s\s*=\s*\{" % re.escape(name), src, re.M)
    if not m:
        return None
    depth = 0
    i = m.end() - 1
    j = i
    while j < len(src):
        c = src[j]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return src[i + 1 : j]
        j += 1
    return None


def _strip_comments(body: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in body.splitlines())


class ModConstants:
    """Flat constants and static-modifier fields, read from the mod files.

    Only `name = { value = <number> }` script values are read here. Anything with
    branches is ported as control flow in the simulation instead, because a
    branch's *shape* is the thing being modelled — `te_mon_target_max` differs by
    regime, so it is a function below, not a constant.
    """

    def __init__(self) -> None:
        self._sv_src = "\n".join(_read(p) for p in SCRIPT_VALUE_FILES)
        self._mod_src = _read(STATIC_MODIFIER_FILE)
        self._law_src = _read(LAW_FILE)
        self._law_inject_src = _read(REPO / "common/laws/construction_system_law_injections.txt")
        self._inst_src = _read(INSTITUTION_FILE)
        self._cache: dict[str, float] = {}
        self._blocks: dict[str, dict[str, float]] = {}

    def sv(self, name: str) -> float:
        """A script value whose whole body is a single numeric `value =`."""
        if name in self._cache:
            return self._cache[name]
        body = _block(self._sv_src, name)
        if body is None:
            raise KeyError(f"script value {name!r} not found in {SCRIPT_VALUE_FILES}")
        stripped = _strip_comments(body).strip()
        m = re.fullmatch(r"value\s*=\s*(-?[\d.]+)", stripped)
        if not m:
            raise ValueError(
                f"script value {name!r} is not a flat constant; port it as control "
                f"flow instead. Body was:\n{stripped}"
            )
        self._cache[name] = float(m.group(1))
        return self._cache[name]

    def phase_table(self, name: str, targets_inflation: bool) -> dict[str, float]:
        """A script value that branches on the cycle phase, as {phase: signed pp}.

        Reads every `banking_cycle_is_<phase> = yes` limit and the `add` or
        `subtract` that follows it, so `te_mon_phase_pressure` stays one branching
        value in the mod and this still reads its numbers rather than restating
        them. A branch that splits on `te_mon_targets_inflation = yes` (the slump
        side since 2026-10-02) gives its `if` number when `targets_inflation` and
        its `else` number otherwise. A phase with no branch is 0.
        """
        key = f"{name}/{targets_inflation}"
        if key in self._blocks:
            return self._blocks[key]
        body = _block(self._sv_src, name)
        if body is None:
            raise KeyError(f"script value {name!r} not found in {SCRIPT_VALUE_FILES}")
        body = _strip_comments(body)
        op = r"(add|subtract)\s*=\s*(-?[\d.]+)"
        heads = list(re.finditer(r"banking_cycle_is_(\w+)\s*=\s*yes\s*\}", body))
        out: dict[str, float] = {}
        for i, head in enumerate(heads):
            branch = body[head.end() : heads[i + 1].start() if i + 1 < len(heads) else len(body)]
            if "te_mon_targets_inflation" in branch:
                pick = r"te_mon_targets_inflation\s*=\s*yes\s*\}\s*" if targets_inflation else r"else\s*=\s*\{\s*"
                m = re.search(pick + op, branch)
            else:
                m = re.match(r"\s*" + op, branch)
            if not m:
                raise ValueError(f"{name!r}: cannot read the {head.group(1)!r} branch:\n{branch}")
            sign = -1.0 if m.group(1) == "subtract" else 1.0
            out[head.group(1)] = sign * float(m.group(2))
        if not out:
            raise ValueError(f"script value {name!r} has no banking_cycle_is_* branches")
        self._blocks[key] = out
        return out

    def modifier(self, name: str) -> dict[str, float]:
        """Every numeric field of a static modifier, as {key: value}."""
        body = _block(self._mod_src, name)
        if body is None:
            raise KeyError(f"static modifier {name!r} not found in {STATIC_MODIFIER_FILE}")
        out: dict[str, float] = {}
        for line in _strip_comments(body).splitlines():
            m = re.fullmatch(r"\s*(\w+)\s*=\s*(-?[\d.]+)\s*", line)
            if m:
                out[m.group(1)] = float(m.group(2))
        return out

    @staticmethod
    def _numeric_block(body: str, header: str) -> dict[str, float]:
        """The numeric fields of the first `<header> = { }` block inside body."""
        m = re.search(r"(?m)^\s*%s\s*=\s*\{" % re.escape(header), body)
        if not m:
            return {}
        depth, i = 0, m.end() - 1
        for j in range(i, len(body)):
            if body[j] == "{":
                depth += 1
            elif body[j] == "}":
                depth -= 1
                if depth == 0:
                    inner = body[i + 1 : j]
                    break
        else:
            return {}
        out: dict[str, float] = {}
        for line in _strip_comments(inner).splitlines():
            mm = re.fullmatch(r"\s*(\w+)\s*=\s*(-?[\d.]+)\s*", line)
            if mm:
                out[mm.group(1)] = float(mm.group(2))
        return out

    def law_institution_modifier(self, law: str) -> dict[str, float]:
        """A law's per-investment-level `institution_modifier = { }` fields.

        Cached: law_modifier_sum asks for it several times a simulated month.
        """
        key = "institution_modifier/" + law
        if key not in self._blocks:
            body = _block(self._law_src, law)
            if body is None:
                raise KeyError(f"law {law!r} not found in {LAW_FILE}")
            self._blocks[key] = self._numeric_block(body, "institution_modifier")
        return self._blocks[key]

    def institution_modifier(self, name: str) -> dict[str, float]:
        """An institution's own per-level `modifier = { }` fields."""
        body = _block(self._inst_src, name)
        if body is None:
            raise KeyError(f"institution {name!r} not found in {INSTITUTION_FILE}")
        return self._numeric_block(body, "modifier")

    def economy_value(self, name: str, economy: str) -> float:
        """Economic-law script-value branches, evaluated from the actual script."""
        body = RULES.values[name]  # a renamed value fails at import
        law = ECONOMY_LAWS.get(economy)
        return RULES.evaluate(body, lambda key: key == f"has_law:{law}")

    def law_modifier(self, law: str) -> dict[str, float]:
        """The numeric fields of a law's `modifier = { }` block."""
        body = _block(self._law_src, law)
        if body is None:
            body = _block(self._law_inject_src, "INJECT:" + law)
        if body is None:
            raise KeyError(f"law {law!r} not found in law files")
        inner = _block(body + "\n", "\tmodifier") or _block(body, "modifier")
        if inner is None:
            # `modifier = {` is indented inside the law body; find it directly.
            m = re.search(r"\n\s*modifier\s*=\s*\{", body)
            if not m:
                return {}
            depth = 0
            i = m.end() - 1
            j = i
            while j < len(body):
                if body[j] == "{":
                    depth += 1
                elif body[j] == "}":
                    depth -= 1
                    if depth == 0:
                        inner = body[i + 1 : j]
                        break
                j += 1
        out: dict[str, float] = {}
        for line in _strip_comments(inner or "").splitlines():
            m = re.fullmatch(r"\s*(\w+)\s*=\s*(-?[\d.]+)\s*", line)
            if m:
                out[m.group(1)] = float(m.group(2))
        return out


K = ModConstants()


# ── phase bands (banking_cycle_is_* in market_triggers.txt) ──────────────────
PANIC, DOWNTURN, STAGNATION, STABLE, EXPANSION, BOOM, FRENZY = (
    "panic",
    "downturn",
    "stagnation",
    "stable",
    "expansion",
    "boom",
    "frenzy",
)
PHASES = [PANIC, DOWNTURN, STAGNATION, STABLE, EXPANSION, BOOM, FRENZY]
PHASE_EDGES = [10, 25, 40, 60, 75, 88]


def phase_of(value: float) -> str:
    for edge, name in zip(PHASE_EDGES, PHASES):
        if value < edge:
            return name
    return FRENZY


# ── what the cycle does to the economy (te_banking_phase_values.txt) ──────────
# Each figure has its full value at a phase's midpoint and slides in a straight
# line to the next one; the phase modifiers below carry only the push on the
# cycle itself, which still changes at the phase's edge (§32).
PHASE_MIDPOINTS = [5, 17.5, 32.5, 50, 67.5, 81.5, 94]
PHASE_VALUE_FILE = REPO / "common/script_values/te_banking_phase_values.txt"


def phase_weights(value: float) -> dict[str, float]:
    """banking_phase_weight_<phase>: how much of each phase's figures applies."""
    points = PHASE_MIDPOINTS
    if value <= points[0]:
        return {PHASES[0]: 1.0}
    for i in range(len(points) - 1):
        if value <= points[i + 1]:
            t = (value - points[i]) / (points[i + 1] - points[i])
            return {PHASES[i]: 1 - t, PHASES[i + 1]: t}
    return {PHASES[-1]: 1.0}


def _phase_figures() -> dict[str, dict[str, dict[str, float]]]:
    """{economy: {modifier key: {phase: figure}}}, joining each banking_phase_*_pct
    to the one-point modifier (financial_cycle_econ_*) je_banking.txt declares at it."""
    src = _strip_comments(_read(PHASE_VALUE_FILE))
    row = re.compile(r"banking_phase_weight_(\w+) multiply = (-?[\d.]+)")
    out: dict[str, dict[str, dict[str, float]]] = {"market": {}, "command": {}, "coop": {}}
    for name in re.findall(r"(?m)^banking_phase_(\w+)_pct = \{", src):
        body = _block(src, f"banking_phase_{name}_pct")
        ((key, unit),) = K.modifier(f"financial_cycle_econ_{name}").items()
        for economy, trigger in (("market", "market"), ("command", "command"), ("coop", "cooperative")):
            part = body
            if "limit" in body:
                branches = re.split(r"limit = \{ banking_is_(\w+)_economy = yes \}", body)
                part = dict(zip(branches[1::2], branches[2::2])).get(trigger, "")
            figures = {phase: round(float(n) * unit, 10) for phase, n in row.findall(part)}
            if figures:
                out[economy][key] = figures
    return out


PHASE_FIGURES = _phase_figures()


def phase_economy(economy: str, value: float, key: str) -> float:
    """What the cycle adds to `key` at this cycle value (`--tune pre_slide`: by phase, as before §32)."""
    figures = PHASE_FIGURES[economy].get(key)
    if figures is None:
        return 0.0
    if TUNE.get("slide") == "off":
        return figures.get(phase_of(value), 0.0)
    return sum(w * figures.get(phase, 0.0) for phase, w in phase_weights(value).items())


# ── the modifiers the cycle reads, pulled from the mod ────────────────────────
PHASE_MODIFIERS = {p: K.modifier(f"financial_cycle_phase_{p}") for p in PHASES if p != STABLE}

# The economic side effects summed for the payoff index (State.payoff). All are
# read from the mod's own blocks, the phases' through phase_economy, so a retune
# of a phase's throughput figure changes the payoff without editing this.
PAYOFF_KEYS = (
    "building_group_bg_manufacturing_throughput_add",
    "goods_output_services_mult",
    "state_capitalists_investment_pool_contribution_add",
    "country_risk_premium_add",
    "state_capitalists_investment_pool_efficiency_mult",
    "country_sol_expectations_lower_offset_add",
    "state_tax_waste_add",
    "state_tax_collection_mult",
)
PHASE_MODIFIERS[STABLE] = {}  # stable applies nothing, by design
INERTIA_MODIFIERS = {
    "moderate": K.modifier("bubble_inertia_moderate"),
    "high": K.modifier("bubble_inertia_high"),
    "extreme": K.modifier("bubble_inertia_extreme"),
}
ECONOMY_LAWS = {"command": "law_command_economy", "coop": "law_cooperative_ownership"}
ECONOMY_PHASE_MODIFIERS = {"market": PHASE_MODIFIERS}
ECONOMY_INERTIA_MODIFIERS = {"market": INERTIA_MODIFIERS, "command": {}}
for economy, suffix in (("command", "_cmd"), ("coop", "_coop")):
    ECONOMY_PHASE_MODIFIERS[economy] = {
        p: K.modifier(f"financial_cycle_phase_{p}{suffix}") if p != STABLE else {}
        for p in PHASES
    }
ECONOMY_INERTIA_MODIFIERS["coop"] = {
    band: K.modifier(f"bubble_inertia_{band}_coop") for band in INERTIA_MODIFIERS
}
ECONOMY_LAW_MODIFIERS = {e: K.law_modifier(law) for e, law in ECONOMY_LAWS.items()}
ECONOMY_CRASH_MULT = {
    name: {e: K.economy_value(name, e) for e in ECONOMY_PHASE_MODIFIERS}
    for name in ("banking_crash_chance_economy_mult", "banking_crash_severity_economy_mult",
                 "banking_contagion_chance_economy_mult", "banking_contagion_severity_economy_mult")
}
FISCAL_MODIFIER = K.modifier("financial_cycle_government_fiscal_policy_effect")
POOL_BALANCE_MODIFIER = K.modifier("planning_treasury_pool_balance")

# The inflation-band family feeds the cycle too: deflation costs momentum, and
# the top two bands add bubble pressure.  te_monetary_apply_inflation_band.
INFLATION_BAND_MODIFIERS = {
    1: K.modifier("te_inflation_band_deflation"),
    2: K.modifier("te_inflation_band_comfort"),
    3: K.modifier("te_inflation_band_elevated"),
    4: K.modifier("te_inflation_band_high"),
    5: K.modifier("te_inflation_band_very_high"),
    6: K.modifier("te_inflation_band_hyper"),
    7: K.modifier("te_mon_dollarised_modifier"),
}

# ── the market-economy dashboard tools ──────────────────────────────
TOOL_MODIFIER_NAMES = {
    "omo": "banking_open_market_ops",
    "moral_suasion": "banking_moral_suasion",
    "buffer": "banking_countercyclical_capital_buffer",
    "margin": "banking_raise_margin_requirements",
    "deposit": "banking_expand_deposit_guarantee",
    "directed": "banking_directed_credit_infrastructure",
    "export_credit": "banking_export_credit_facility",
    "capital_controls": "banking_capital_controls_out",
    "eliq": "banking_emergency_liquidity_program",
    "asset_relief": "banking_asset_relief_program",
    # 2026-09-23 expansion (docs/superpowers/archive/specs/2026-09-23-banking-tools-expansion-design.md)
    "dc_heavy": "banking_directed_credit_heavy_industry",
    "dc_agri": "banking_directed_credit_agriculture",
    "dc_arms": "banking_directed_credit_armaments",
    "dc_elec": "banking_directed_credit_electrification",
    "reserve_requirements": "banking_reserve_requirements",
    "bank_holiday": "banking_bank_holiday",
    "bail_in": "banking_bail_in_regime",
    "restrict_inflows": "banking_restrict_inflows",
    "sterilize_inflows": "banking_sterilize_inflows",
    "foreign_borrowing_limits": "banking_foreign_borrowing_limits",
    "fx_surrender": "banking_fx_surrender",
    "emergency_import_financing": "banking_emergency_import_financing",
}
TOOL_MODIFIERS = {k: K.modifier(v) for k, v in TOOL_MODIFIER_NAMES.items()}
# The tools that lean against a boom rather than soften a crash (§10).
LEANING_TOOLS = ("buffer", "margin", "moral_suasion", "reserve_requirements")
# Point cost is the modifier's own negative country_banking_intervention_max_add.
TOOL_COST = {
    k: -v.get("country_banking_intervention_max_add", 0.0) for k, v in TOOL_MODIFIERS.items()
}
# Keys are the player-probe names from #720; full scripted-button names are
# accepted by --hold-tools as aliases. Market roster stays unchanged.
ALT_TOOL_BUTTONS = {
    "ce_plan_revision": "ce_plan_revision",
    "ce_allocation": "ce_emergency_allocation",
    "ce_target_cut": "ce_target_reduction",
    "ce_stockpile": "ce_strategic_stockpile",
    "ce_distribution": "ce_distribution_upgrade",
    "ce_admin_campaign": "ce_admin_campaign",
    "ce_coordination": "ce_coordination_protocol",
    "ce_consolidation": "ce_consolidation_order",
    "cw_dividend": "cw_dividend_restraint",
    "cw_mutual_aid": "cw_mutual_aid_fund",
    "cw_capital_plan": "cw_capital_plan",
    "cw_solidarity": "cw_solidarity_campaign",
    "cw_credit": "cw_credit_expansion",
    "cw_ceiling": "cw_consumption_ceiling",
    "cw_directive": "cw_council_directive",
    "cw_buyout": "cw_worker_buyout",
}
ALT_TOOL_MODIFIER_NAMES = {
    "ce_plan_revision": "planning_plan_revision",
    "ce_allocation": "planning_emergency_allocation",
    "ce_target_cut": "planning_target_reduction",
    "ce_stockpile": "planning_strategic_stockpile",
    "ce_distribution": "planning_distribution_upgrade",
    "ce_admin_campaign": "planning_admin_campaign",
    "ce_coordination": "planning_coordination_protocol",
    "ce_consolidation": "planning_consolidation_order",
    "cw_dividend": "cooperative_dividend_restraint",
    "cw_mutual_aid": "cooperative_mutual_aid",
    "cw_capital_plan": "cooperative_capital_plan",
    "cw_solidarity": "cooperative_solidarity_campaign",
    "cw_credit": "cooperative_credit_expansion",
    "cw_ceiling": "cooperative_consumption_ceiling",
    "cw_directive": "cooperative_council_directive",
    "cw_buyout": "cooperative_worker_buyout",
}
ALT_TOOL_MODIFIERS = {k: K.modifier(v) for k, v in ALT_TOOL_MODIFIER_NAMES.items()}
ALL_TOOL_MODIFIERS = {**TOOL_MODIFIERS, **ALT_TOOL_MODIFIERS}
TOOL_COST.update({k: -v["country_banking_intervention_max_add"] for k, v in ALT_TOOL_MODIFIERS.items()})
TRANSFER_BUTTONS = ("ce_invest_pool_inject", "ce_invest_pool_withdraw")
DEFAULT_TOOL_COST = dict(TOOL_COST)
# The five directed-credit sectors share one cap (banking_directed_credit_slots_free):
# one at a time, two under law_directed_credit_development_banks. "directed" is
# Infrastructure, the default sector; the other four are chosen by affinity.
DC_SECTORS = ("directed", "dc_heavy", "dc_agri", "dc_arms", "dc_elec")
DC_NEW_SECTORS = DC_SECTORS[1:]
# banking_effect_cb_bank_holiday: `days = 90` on the modifier, `days = 1825` on
# the cooldown variable.
BANK_HOLIDAY_MONTHS = 3
BANK_HOLIDAY_COOLDOWN_MONTHS = 60
# banking_effect_cb_emergency_liquidity_program's announcement, once per crisis
# (§25): two literal change_variable lines in the effect.
ELIQ_ANNOUNCEMENT_CYCLE = 12.0
ELIQ_ANNOUNCEMENT_BUBBLE = 10.0
# banking_cycle_eliq_wind_down: months at stable or above before an open program
# closes itself and its announcement can land again (§25).
ELIQ_WIND_DOWN_MONTHS = K.sv("banking_eliq_wind_down_months")

# ── banking_law_base_points_value, restated as a table (it is an if-chain) ────
FIN_LAW_POINTS = {
    "law_unregulated_banking": 1,
    "law_free_mutual_banking": 3,
    "law_universal_banking_light_prudence": 4,
    "law_prudential_narrow_banking": 7,
    "law_directed_credit_development_banks": 5,
    "law_state_owned_banking": 7,
    "law_central_bank_independence": 7,
}
NATIONAL_BANK_POINTS = 1  # law_national_bank adds 1 on top

# te_mon_gold_hot_exit_speed is 2, or 1 for a swap-line recipient in a panic.
# Phase-5 arrangements are out of scope, so the fast branch is the only one.
GOLD_HOT_EXIT_SPEED = 2.0

# ── currency laws, and the modifiers they grant ───────────────────────────────
CURRENCY_LAWS = {
    "commodity": "law_commodity_money",
    "gold": "law_gold_standard",
    "fiat": "law_fiat_currency",
    "digital": "law_digital_currency",
}
CURRENCY_LAW_MODIFIERS = {k: K.law_modifier(v) for k, v in CURRENCY_LAWS.items()}
# institution_national_bank's own per-level modifier (every national bank)
NATIONAL_BANK_INSTITUTION = K.institution_modifier("institution_national_bank")

# The crash event's softening options — events/minor_events.txt,
# minor_events_timelineextended.6. Each is (cycle_add, momentum_add, modifier),
# and the modifier carries the option's real intervention-point cost for a year.
CRASH_SOFTENING_BY_LAW = {
    "law_unregulated_banking": (3, 1, "banking_crash_intervention_suspend_convertibility"),
    "law_free_mutual_banking": (4, 1, "banking_crash_intervention_mutual_clearing"),
    "law_universal_banking_light_prudence": (
        6, 1, "banking_crash_intervention_correspondent_liquidity"),
    "law_prudential_narrow_banking": (10, 2, "banking_crash_intervention_deposit_guarantee"),
    "law_directed_credit_development_banks": (6, 1, "banking_crash_intervention_dev_bank_lending"),
    "law_state_owned_banking": (12, 3, "banking_crash_intervention_nationalize"),
    "law_central_bank_independence": (10, 2, "banking_crash_intervention_open_market"),
}
# Tech-gated options: (year unlocked, cycle_add, momentum_add, modifier, law gate).
CRASH_SOFTENING_TECH = [
    # Not beside the central bank's own response, which opens the discount window (2026-12-18);
    # `--tune pre_crash_tools` offers both, as before.
    (10, 5, 1, "banking_crash_intervention_discount_window",
     lambda law: law != "law_unregulated_banking"
     and (law != "law_central_bank_independence" or TUNE.get("crash_tools") == "off")),
    (25, 4, 1, "banking_crash_intervention_swap_lines",
     lambda law: law in ("law_prudential_narrow_banking", "law_state_owned_banking",
                         "law_central_bank_independence")),
    (35, 5, 0, "banking_crash_intervention_capital_controls",
     lambda law: law not in ("law_unregulated_banking", "law_free_mutual_banking")),
    (55, 10, 2, "banking_crash_intervention_keynesian_stimulus",
     lambda law: law in ("law_directed_credit_development_banks", "law_state_owned_banking",
                         "law_central_bank_independence")),
]
CRASH_INTERVENTION_MODIFIERS = {
    name: K.modifier(name)
    for name in (
        [v[2] for v in CRASH_SOFTENING_BY_LAW.values()]
        + [t[3] for t in CRASH_SOFTENING_TECH]
    )
}
CRASH_INTERVENTION_COST = {
    n: -m.get("country_banking_intervention_max_add", 0.0)
    for n, m in CRASH_INTERVENTION_MODIFIERS.items()
}
# The responses that are a dashboard tool (owner, 2026-12-18; apply_banking_crash_tool_response_effect):
# each switches its tool on where the tool's gate holds, tried in this order; already on, the
# response is that tool; otherwise it is the one-off year of before. None of the year-long
# modifiers holds points any more; `--tune pre_crash_tools` restores their old costs and the
# one-off responses alone.
CRASH_RESPONSE_TOOLS = {
    "banking_crash_intervention_deposit_guarantee": ("deposit",),
    "banking_crash_intervention_dev_bank_lending": ("directed",),
    "banking_crash_intervention_discount_window": ("eliq",),
    "banking_crash_intervention_open_market": ("omo", "eliq"),
    "banking_crash_intervention_capital_controls": ("capital_controls",),
}
PRE_CRASH_TOOLS_COST = {
    "banking_crash_intervention_suspend_convertibility": 1,
    "banking_crash_intervention_mutual_clearing": 2,
    "banking_crash_intervention_correspondent_liquidity": 2,
    "banking_crash_intervention_deposit_guarantee": 3,
    "banking_crash_intervention_dev_bank_lending": 2,
    "banking_crash_intervention_open_market": 3,
    "banking_crash_intervention_nationalize": 4,
    "banking_crash_intervention_discount_window": 2,
    "banking_crash_intervention_swap_lines": 2,
    "banking_crash_intervention_keynesian_stimulus": 3,
    "banking_crash_intervention_capital_controls": 2,
}


def crash_intervention_cost(name: str) -> float:
    if TUNE.get("crash_tools") == "off":
        return PRE_CRASH_TOOLS_COST[name]
    return CRASH_INTERVENTION_COST[name]


# ─────────────────────────────────────────────────────────────────────────────
# Proposed retunings, so a recommendation can be measured rather than asserted
# ─────────────────────────────────────────────────────────────────────────────
#
# Each key names one change to the shipped script. `--tune k=v,...` applies them
# on top of the values read from the mod, so the same harness produces the
# before and the after. Nothing here is written back to the mod.

TUNE: dict[str, float | str] = {}

# The retune this study arrived at was WRITTEN INTO THE MOD on 2026-09-22
# (docs/audits/banking_cycle_simulation.md §3, §7), so a plain run now measures
# it. `--tune pre_retune` approximately restores the pre-retune script for an
# A/B: the multiplicative keys undo rounded file values, so it is close rather
# than exact (e.g. the frenzy bubble add reads 20 and x0.35 gives 7.0, but the
# expansion add reads 3 and gives 1.05 against the old 1).
PRE_RETUNE = {
    "below40": "off",       # the crash branch under cycle 40 was missing
    "sev_scale": 1.0,       # crash severity was seeded from 1.0 x bubble
    "phase_bubble": 0.35,   # expansion / boom / frenzy bubble adds were ~1/2.9 of today's
    "tool_bubble": 5.0,     # the cb_* tools' NEGATIVE bubble adds were x5
    "lean_bubble": 1 / 3,   # ...and buffer / margin / moral suasion were tripled again after (§10)
    "frenzy_bubble": 7.0,   # frenzy's bubble add was 7 (x0.35 of today's 8 would be 2.8)
    "inertia_top": 1.25,    # the inertia curve reached +1.25 at bubble 100 until §10
    "currency_bubble": 0.0, # fiat / digital carried no bubble add until §10
    "tool_momentum": 3.3,   # the cb_* tools' momentum adds were ~x3.3
    "gap_clamp_loose": 4.0, # the stance gap's LOOSE clamp was -4
    "recovery": 1 / 3,      # downturn / stagnation momentum adds were 1/3
    "climb": -0.5,          # no finance_value_monthly_add in downturn/stagnation
    "growth_bias": -1.0,    # te_mon_mandate_growth_bias was -1.0
    "fiscal_scale": 1 / 5.2,  # the fiscal channel was not annualised (and unclamped)
    "fiscal_clamp": 0,
    "ai_gate": "off",       # flavour / resource AI terms were unconditional
    "ai_directed_off": "off",  # directed credit was held through stable / expansion
}
# The mod as #371 left it, before §10's boom-rescue package: `--tune pre_boom_rescue`.
PRE_BOOM_RESCUE = {
    "lean_bubble": 1 / 3,   # buffer / margin / moral suasion bubble lines were a third of today's
    "frenzy_bubble": 20.0,  # frenzy added +20 bubble a month
    "inertia_top": 1.25,    # the inertia curve reached +1.25 at bubble 100
    "currency_bubble": 0.0, # fiat / digital carried no bubble add
}
# The delegated bank as it stood before §12 (2026-09-25): `--tune pre_delegation_fix`.
PRE_DELEGATION_FIX = {
    "outlook_factor": 0.0,  # te_mon_cycle_lean read today's phase, not the outlook
    "emergency_cut": 1.0,   # cuts moved at the ordinary third of a point a month
    "growth_reaction": 0.5, # te_mon_mandate_growth_reaction was half price stability's
}
# Central bank independence's institution_modifier before §13: -5% crash chance
# and -2% random momentum per National Bank level, no anchoring.
PRE_ANCHORING = {
    "inst_crash": -0.05,
    "inst_momentum": -0.02,
    "inst_anchoring": 0.0,
}
# The mandate bank's own asset purchases at the rate floor (2026-10-01,
# monetary_policy_design.md §0.12) switched off: `--tune pre_bank_qe`. With
# `bank_qe` at 0 the virtual target never goes under the floor either, so the
# real rate's path is exactly the pre-§0.12 one.
PRE_BANK_QE = {
    "bank_qe": 0.0,
}
# The slump side of te_mon_phase_pressure before 2026-10-02 (§16): a panic,
# downturn and stagnation pulled prices down by 1.5, 0.8 and 0.3pp under every
# currency, mirroring the boom side. Metal still does. `--tune pre_slump_pressure`.
PRE_SLUMP_PRESSURE = {
    "pressure_stagnation": -0.3,
    "pressure_downturn": -0.8,
    "pressure_panic": -1.5,
}
# The AI's lift weights before the banking_ai_hold_cb_* gates (2026-10-05, §18),
# with the capital-controls port that assumed no external crisis at par.
# `--tune pre_hold`; `--tune ai_hold=off` keeps the corrected port.
PRE_HOLD = {
    "ai_hold": "off",
    "cc_crisis": "off",
}
# The Bank Holiday before §19: a one-shot halving of a falling momentum, no
# floor while the banks are shut and no bounce when they reopen.
PRE_HOLIDAY = {
    "holiday": "old",
}
# The Emergency Liquidity Program before §25 (2026-10-07): it opened in any
# phase, its +12 cycle / +10 bubble announcement landed on every opening, and it
# stayed open until lifted. `--tune eliq_oneshot=off` drops the announcement, as
# the port stood before §25 (it never had one).
PRE_ELIQ_BOUNDS = {
    "eliq_bounds": "off",
}
# The deficit term before #1084 (owner, 2026-10-20): uncapped, charged to a
# dollarised or defaulting country too, and a dollarised country pulled to 0
# rather than to the anchor. `--tune pre_deficit_cap`.
PRE_DEFICIT_CAP = {
    "deficit_cap": 1e9,
    "deficit_gates": "off",
    "dollar_pull": "zero",
}
# The dial's reach before #1084 (owner, 2026-10-20): a free dial's ceiling of
# 25, a flat third of a point a month, and the stance term on the cycle's +4
# tight clamp. `--tune pre_rate_reach`; with pre_deficit_cap's keys as well,
# `--tune pre_1084`.
PRE_RATE_REACH = {
    "ceiling": 25.0,
    "drift_share": 0.0,
    "stance_pressure_tight": 4.0,
}
PRE_1084 = {**PRE_DEFICIT_CAP, **PRE_RATE_REACH}
# Open-Market Operations before §28 (2026-11-10): a flat te_mon_qe_pressure,
# whatever inflation was doing. `--tune pre_omo_scale`; `--tune omo_per_pp=X`
# and `omo_cap=X` measure other sizes of the shortfall term.
PRE_OMO_SCALE = {
    "omo_per_pp": 0.0,
}
# The crash event's responses before 2026-12-18: each a year-long modifier holding 1 to 4
# points, none switching a dashboard tool on, and the Discount Window offered beside the
# central bank's response. `--tune pre_crash_tools`.
PRE_CRASH_TOOLS = {
    "crash_tools": "off",
}
# What the cycle does to the economy before §32 (2027-01-01): each phase's whole figure
# from its edge. Moves the payoff and the toy pool only. `--tune pre_slide`.
PRE_SLIDE = {
    "slide": "off",
}
PRESETS = {
    "pre_retune": PRE_RETUNE,
    "pre_boom_rescue": PRE_BOOM_RESCUE,
    "pre_delegation_fix": PRE_DELEGATION_FIX,
    "pre_anchoring": PRE_ANCHORING,
    "pre_bank_qe": PRE_BANK_QE,
    "pre_slump_pressure": PRE_SLUMP_PRESSURE,
    "pre_hold": PRE_HOLD,
    "pre_holiday": PRE_HOLIDAY,
    "pre_eliq_bounds": PRE_ELIQ_BOUNDS,
    "pre_deficit_cap": PRE_DEFICIT_CAP,
    "pre_rate_reach": PRE_RATE_REACH,
    "pre_1084": PRE_1084,
    "pre_omo_scale": PRE_OMO_SCALE,
    "pre_crash_tools": PRE_CRASH_TOOLS,
    "pre_slide": PRE_SLIDE,
}
# Measured but NOT shipped (§3): `crash_mult`, `stance_bubble`, `hyper_edge`,
# `fiat_pull` (the last two contradict the documented fiat design), and
# `ai_eliq_first` (no measurable effect — the lender of last resort is priced
# out by the crash event's own option, §8).


def tuned(key: str, default: float) -> float:
    v = TUNE.get(key)
    return default if v is None else float(v)


# ─────────────────────────────────────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────────────────────────────────────

MODE_NOTHING = "nothing"
MODE_PRICE = "price"
MODE_GROWTH = "growth"
MODE_PEG = "peg"
# Inflation Targeting (#799): the Dual Mandate's rule ("price" here, the
# mandate's name before #799) with the cycle lean scaled by
# te_mon_mandate_inflation_lean_weight, and a credibility bonus.
MODE_INFLATION = "inflation"
MODES = [MODE_NOTHING, MODE_INFLATION, MODE_PRICE, MODE_GROWTH, MODE_PEG]

MANDATE_PRICE, MANDATE_GROWTH, MANDATE_PEG, MANDATE_INFLATION = 1, 2, 3, 4


@dataclass
class Config:
    currency: str = "fiat"
    mode: str = MODE_NOTHING
    points: int = 0            # the intervention-point budget; 0 means no tools
    fin_law: str = "law_universal_banking_light_prudence"
    national_bank: bool = True
    years: int = 100
    start_year: int = 1836
    pulse_order: str = "cycle_first"  # or "monetary_first"
    growth_feedback: bool = False
    event_channel: bool = False
    no_click_weight: float = 100.0
    excluded_tools: tuple[str, ...] = ()  # dashboard tools the AI never clicks
    simplified: bool = False   # banking_system_simplified: the capital-controls fallback branch
    ai_tools: bool = True      # False: the tools held are fixed from outside (--rescue)
    # The directed-credit sectors whose interest group is in government
    # (banking_dc_affinity_*; the sim has no interest groups). Armaments also
    # has an affinity whenever the country is at war. Empty: only
    # Infrastructure is ever chosen, as before the four new sectors.
    dc_affinity: tuple[str, ...] = ()

    # exogenous stubs
    gdp0: float = 1.0e7
    growth_mean: float = 2.0
    growth_sd: float = 1.2
    # Share of the people aged 65 and over, held for the run (te_mon_ageing_term,
    # §33). 0 by default, which leaves every run bit-identical.
    old_share: float = 0.0
    # Years already on the technology clock at the start: 80 puts the whole run
    # in the last era base (2.0).
    era_offset: int = 0
    deficit_mean: float = 1.5
    deficit_sd: float = 1.0
    war_start_p: float = 0.0035
    war_end_p: float = 1.0 / 24.0
    world_inflation: float = 1.5
    gold_reserves: float = 0.6
    # Standing country_wage_pressure_add, in pp (labour laws, events). 0 by
    # default; `--wage-pressure 1.0` is a country with factory councils and
    # workers' protections (§12).
    wage_pressure: float = 0.0
    # Standing country_bubble_pressure_monthly_add beyond the laws', a month:
    # Wealth Concentration's national line (Great Family Fortunes +0.3 at a
    # score of 80, Dispersed Wealth -0.4 at 20; the 2026-10-22 effects design).
    # 0 by default, which leaves every run bit-identical.
    extra_bubble: float = 0.0
    # Investment level of institution_national_bank (0-9 in this mod). Scales
    # the institution's modifier and the financial law's institution_modifier.
    bank_level: int = 0

    economy: str = "market"
    imported_crash_years: float = 0.0
    # §24: port te_peg.1 — at confidence <= te_mon_peg_crisis_threshold, behind
    # its 24-month cooldown, resolved as Defend (its default option). Off by
    # default so the century matrix's gold cells read as they always have.
    peg_crisis: bool = False
    hold_tools: tuple[str, ...] = ()
    # §25: a player who opens the Emergency Liquidity Program whenever it can be
    # opened and never closes it by hand; AI clicks off, like hold_tools.
    player_eliq: bool = False
    # The delegated regulator (banking_regulator_effects.txt): a player who has handed the
    # leaning tools to a posture, "lean" (Lean Early) or "crisis" (Crisis Only), with a yearly
    # budget of paid switch-ons; AI clicks off, as with hold_tools. §30.
    regulator: str = ""
    reg_budget: int = 4
    pool: bool = False
    pool_spend_cap: float = 1.2  # weekly spending in units of gross income
    pool_weekly_income: float = 1000.0  # cash scale for treasury-button thresholds

    def __post_init__(self):
        if self.economy not in ECONOMY_PHASE_MODIFIERS:
            raise ValueError(f"unknown economy {self.economy!r}")
        if not math.isfinite(self.imported_crash_years) or (
            self.imported_crash_years != 0 and self.imported_crash_years < 1 / 12
        ):
            raise ValueError("imported crash interval must be 0 or at least one month")
        if self.years <= 0 or self.points < 0:
            raise ValueError("years must be positive and points nonnegative")
        if not math.isfinite(self.pool_spend_cap) or self.pool_spend_cap < 1:
            raise ValueError("pool spending cap must be finite and at least 1")
        if not math.isfinite(self.pool_weekly_income) or self.pool_weekly_income <= 0:
            raise ValueError("pool weekly income must be finite and positive")
        if not math.isfinite(self.extra_bubble):
            raise ValueError("extra bubble must be finite")
        if any(t not in economy_tools(self.economy) for t in self.hold_tools):
            raise ValueError("held tools must belong to the selected economy")
        if len(set(self.hold_tools)) != len(self.hold_tools):
            raise ValueError("held tools must be unique")
        if sum(TOOL_COST[t] for t in self.hold_tools) > self.points:
            raise ValueError("held tools exceed the intervention-point budget")

    @property
    def interventions(self) -> bool:
        return self.points > 0

    def label(self) -> str:
        cell = f"{self.currency}/{self.mode}/{self.points}pt"
        return cell if self.economy == "market" else f"{self.economy}/{cell}"


# ─────────────────────────────────────────────────────────────────────────────
# Simulation state
# ─────────────────────────────────────────────────────────────────────────────


@dataclass
class ImportedEvent:
    month: int
    foreign_severity: float
    severity: float
    prior_value: float
    prior_momentum: float
    tier_value: float | None
    value_drop: float
    momentum_drop: float


@dataclass
class State:
    economy: str = "market"
    imported_crashes: list[ImportedEvent] = field(default_factory=list)
    imported_scares: list[ImportedEvent] = field(default_factory=list)
    silenced_scares: int = 0  # arrivals that rolled a scare inside the cooldown: no popup, no effect
    last_scare_month: int | None = None  # the month the last scare popup was shown
    pool_balance: float = 24.0  # units of weekly gross income
    treasury_balance: float = 0.0  # same units; initialized from gold_reserves
    pool_balance_add: float = 0.0  # monthly command net-income calibration
    pool_series: list[float] = field(default_factory=list)
    pool_peak: float = 24.0
    pool_trough: float = 24.0
    pool_months_above_settled: int = 0
    pool_transfer_counts: dict[str, int] = field(default_factory=lambda: {t: 0 for t in TRANSFER_BUTTONS})
    # cycle (je_banking.txt immediate)
    finance_cycle_value: float = 50.0
    finance_cycle_momentum: float = 0.0
    bubble_pressure: float = 0.0

    # monetary (te_monetary_init_variables)
    policy_rate: float = 3.0
    policy_rate_target: float = 3.0
    neutral_rate: float = 3.0
    neutral_walk: float = 0.0
    neutral_error: float = 0.0
    stance_gap: float = 0.0
    stance_band: int = 3
    stance_months: int = 0
    inflation: float = 0.0
    inflation_core: float = 0.0
    inflation_expected: float = 2.0
    # te_mon_mandate_cred (#799): the credibility adjustment lenders believe
    mandate_cred: float = 0.0
    inflation_noise: float = 0.0
    inflation_band: int = 2
    inflation_band_applied: int = 0
    hyper_cooldown: int = 0
    dollarised: bool = False
    growth_term: float = 0.0
    commodity_centre: float = 3.0
    world_rate: float = 3.0
    pending_recovery: int | None = None
    # §0.12's virtual pair (te_mon_virtual_rate / te_mon_virtual_target): None
    # until step 1d first seeds it from the real pair.
    virtual_rate: float | None = None
    virtual_target: float | None = None

    # gold (te_monetary_update_gold)
    bank_gold: float = 0.0
    bank_gold_seeded: bool = False
    gold_hot_money: float = 0.0
    gold_flow: float = 0.0
    gold_flow_pct: float = 0.0
    peg_confidence: float = 100.0
    peg_defend_months: int = 0
    peg_crisis_cooldown: int = 0
    # §24: months of each candidate deep-slump definition (SLUMP_DEFINITIONS),
    # the months the shipped one drained confidence, and te_peg.1's months.
    slump_def_months: dict[str, int] = field(default_factory=dict)
    deep_slump_months: int = 0
    peg_crises: list[int] = field(default_factory=list)
    # months from the last month confidence stood at 95 or more to the first
    # crisis after it (a repeat 24 months on is not a fresh fall from trust)
    peg_high_month: int = 0
    peg_fell_since_high: bool = False
    peg_crisis_lead: list[int] = field(default_factory=list)

    # modifiers currently ON the journal entry (applied at the END of last month)
    active_phase: str | None = None
    active_cycle_value: float | None = None  # the cycle value active_phase was read at
    active_inertia_mult: float = 0.0
    active_inertia_key: str | None = None
    active_fiscal_size: float = 0.0
    tools: set[str] = field(default_factory=set)
    timed: dict[str, int] = field(default_factory=dict)  # name -> months remaining
    tool_timers: dict[str, int] = field(default_factory=dict)  # timed TOOLS (bank holiday)
    holiday_cooldown: int = 0  # months until another bank holiday may be declared
    # banking_bank_holiday_reopening: a holiday is running that has not been ended
    # early, so it reopens with a momentum bounce when its timer runs out (§19)
    holiday_reopening: bool = False
    # banking_eliq_announced / banking_eliq_recovery_months (§25): the
    # announcement has landed in this crisis, and the months the cycle has held
    # at stable or above since; eliq_wind_downs counts the program closing itself
    eliq_announced: bool = False
    eliq_recovery_months: int = 0
    eliq_wind_downs: int = 0
    # banking_overdraft_wait: an earlier step of this month's pulse lifted a tool,
    # so prune_overdrawn_tools sits the month out (banking_overdraft_wait_a_pulse)
    overdraft_wait: bool = False

    # exogenous
    gdp: float = 1.0e7
    growth: float = 2.0
    deficit_pct: float = 1.5
    scaled_debt: float = 0.2
    at_war: bool = False
    basket_index: float = 1.0
    basket_avg: float = 1.0
    basket_seeded: bool = False

    # bookkeeping
    crashes: list[tuple[int, float, float]] = field(default_factory=list)  # month, severity, reset
    phase_months: dict[str, int] = field(default_factory=lambda: {p: 0 for p in PHASES})
    value_series: list[float] = field(default_factory=list)
    bubble_series: list[float] = field(default_factory=list)
    inflation_series: list[float] = field(default_factory=list)
    rate_series: list[float] = field(default_factory=list)
    currency_reforms: int = 0
    months_dollarised: int = 0
    recovery_months: list[int] = field(default_factory=list)
    months_at_floor: int = 0
    months_at_ceiling: int = 0
    tool_months: int = 0
    tool_slot_months: float = 0.0
    tool_usage: dict[str, int] = field(default_factory=lambda: {k: 0 for k in TOOL_MODIFIERS})
    # The delegated regulator's counts (banking_reg_*), and per run its paid switch-ons and the
    # months its yearly budget stopped one.
    reg_months: int = 0
    reg_spent: int = 0
    reg_above: int = 0
    reg_below: int = 0
    reg_held: list = field(default_factory=list)
    reg_paid: int = 0
    reg_blocked_months: int = 0
    # Tools a crash response switched on (apply_banking_crash_tool_response_effect), also in tool_usage.
    crash_tool_enactments: dict[str, int] = field(default_factory=lambda: {k: 0 for k in TOOL_MODIFIERS})
    # §18: the AI's lifts, and re-buys of a tool within FLIP_WINDOW_MONTHS of
    # the AI lifting it (a flip-flop: the toggle cost paid twice for nothing).
    tool_lifts: dict[str, int] = field(default_factory=lambda: {k: 0 for k in TOOL_MODIFIERS})
    tool_flips: dict[str, int] = field(default_factory=lambda: {k: 0 for k in TOOL_MODIFIERS})
    # lifts made while the tool's own enable button still scored above zero
    tool_wanted_lifts: dict[str, int] = field(default_factory=lambda: {k: 0 for k in TOOL_MODIFIERS})
    last_lift: dict[str, int] = field(default_factory=dict)
    # What the cycle DOES to the economy: month-by-month sums of the modifier
    # fields the phase / tool / band / intervention modifiers carry, so a cell's
    # crash count can be weighed against what it paid for.
    payoff: dict[str, float] = field(default_factory=lambda: {k: 0.0 for k in PAYOFF_KEYS})
    band_months: dict[int, int] = field(default_factory=lambda: {b: 0 for b in range(0, 8)})
    capctl_peace_months: int = 0
    # The delegated bank's overshoot (audit §12): months the stance sat at
    # +3 or tighter with the cycle below 40, entries into downturn with no
    # crash in the year before (the bank's own doing), and the mean clamped
    # stance over the twelve months after each crash.
    tight_slump_months: int = 0
    policy_downturns: int = 0
    post_crash_gaps: list[float] = field(default_factory=list)
    gap_series: list[float] = field(default_factory=list)
    # A slump's pull on prices (§16): of the months in panic or downturn, how
    # many the policy rate went UP in, and the sum of core inflation's monthly
    # change over them — so a bank still hiking through a recession, and core
    # inflation that does not fall in one, both show.
    recession_hike_months: int = 0
    recession_core_change: float = 0.0


# ─────────────────────────────────────────────────────────────────────────────
# Helpers that mirror named script values with branches
# ─────────────────────────────────────────────────────────────────────────────


def era_base(year_index: int) -> float:
    """te_mon_era_base — 3.0, then -0.5 at macroeconomics, -0.5 at globalization.

    Proxied by calendar year: those are late-game techs someone in the world has.
    """
    v = 3.0
    if year_index >= 40:
        v -= 0.5
    if year_index >= 80:
        v -= 0.5
    return v


def ageing_term(old_share: float) -> float:
    """te_mon_ageing_term: what an old population takes off the neutral rate, in pp."""
    term = (old_share - K.sv("te_mon_ageing_from")) * K.sv("te_mon_ageing_per_share")
    return max(0.0, min(K.sv("te_mon_ageing_max"), term))


def bubble_inertia_multiplier(bubble: float) -> float:
    """bubble_inertia_curve (extra_script_values.txt).

    Hand-ported (the script value is an if-chain). Above 50 it is
    0.25 + 0.005 (x-50) + a (x-50)^2 with `a` set so f(100) = top: 0.45 since
    §10, 1.25 before (`--tune inertia_top=1.25`).
    """
    if bubble <= 15:
        return 0.0
    if bubble < 50:
        return (bubble - 15) * 0.25 / 35
    top = tuned("inertia_top", 0.45)
    a = (top - 0.5) / 2500
    return 0.25 + 0.005 * (bubble - 50) + a * (bubble - 50) ** 2


def modifier_sum(state: State, key: str) -> float:
    """`modifier:<key>` as the cycle reads it — every modifier ON the JE now.

    These were all applied at the end of LAST month's pulse, which is the lag
    `banking_cycle_advance_variables` is written against.
    """
    total = 0.0
    if state.active_phase is not None:
        total += phase_economy(
            state.economy,
            state.finance_cycle_value if state.active_cycle_value is None else state.active_cycle_value,
            key,
        )
        val = ECONOMY_PHASE_MODIFIERS[state.economy][state.active_phase].get(key, 0.0)
        if key == "country_bubble_pressure_monthly_add" and val > 0:
            val *= tuned("phase_bubble", 1.0)
        if key == "country_bubble_pressure_monthly_add" and state.active_phase == FRENZY:
            # an absolute override, applied after phase_bubble (§10: 20 -> 8)
            val = tuned("frenzy_bubble", val)
        if (
            key == "country_finance_momentum_monthly_add"
            and state.active_phase in (DOWNTURN, STAGNATION)
        ):
            val *= tuned("recovery", 1.0)
        if (
            key == "country_finance_value_monthly_add"
            and state.active_phase in (DOWNTURN, STAGNATION)
        ):
            val += tuned("climb", 0.0)
        total += val
    if state.active_inertia_key is not None:
        total += ECONOMY_INERTIA_MODIFIERS[state.economy][state.active_inertia_key].get(key, 0.0) * state.active_inertia_mult
    total += FISCAL_MODIFIER.get(key, 0.0) * state.active_fiscal_size
    if state.inflation_band_applied:
        total += INFLATION_BAND_MODIFIERS[state.inflation_band_applied].get(key, 0.0)
    for tool in state.tools:
        val = ALL_TOOL_MODIFIERS[tool].get(key, 0.0)
        if key == "country_bubble_pressure_monthly_add" and val < 0:
            val *= tuned("tool_bubble", 1.0)
            # The three leaning tools' bubble lines were doubled after the
            # retune (§10); `lean_bubble=0.5` measures them as the retune left them.
            if tool in LEANING_TOOLS:
                val *= tuned("lean_bubble", 1.0)
        # A STANDING momentum add is worth 10x its face value in cycle points:
        # momentum decays x0.9 a month, so a permanent +x converges on x/0.1.
        # The dashboard tools carry +-0.15 to +-0.35 here, i.e. +-1.5 to +-3.5
        # cycle points a month, against the phase modifiers' own +-0.5 to +-2.
        if key == "country_finance_momentum_monthly_add":
            val *= tuned("tool_momentum", 1.0)
        total += val
    for name in state.timed:
        total += CRASH_INTERVENTION_MODIFIERS[name].get(key, 0.0)
    return total


def law_modifier_sum(cfg: Config, key: str) -> float:
    """The currency law's line, plus the National Bank's per-level lines.

    With `cfg.bank_level` > 0 (and a national bank) this adds level x the base
    institution's `modifier` and level x the financial-regulation law's
    `institution_modifier` (only law_central_bank_independence carries one).
    Every other line of the financial-regulation law is still not ported (§10).
    """
    total = CURRENCY_LAW_MODIFIERS[cfg.currency].get(key, 0.0)
    total += ECONOMY_LAW_MODIFIERS.get(cfg.economy, {}).get(key, 0.0)
    if cfg.bank_level and cfg.national_bank:
        per_level = NATIONAL_BANK_INSTITUTION.get(key, 0.0)
        per_level += fin_law_institution_modifier(cfg.fin_law).get(key, 0.0)
        total += per_level * cfg.bank_level
    return total


# `--tune inst_crash=X,inst_momentum=Y,inst_anchoring=Z` override those per-level
# lines of a financial law's institution_modifier (only a law that carries one:
# central bank independence). `--tune pre_anchoring` restores the 2026-09-25
# state, before anchoring replaced the crash and momentum lines (§13).
_INST_TUNE_KEYS = (
    ("country_banking_crash_chance_mult", "inst_crash"),
    ("country_banking_random_momentum_mult", "inst_momentum"),
    ("country_inflation_anchoring_add", "inst_anchoring"),
)
_inst_cache: dict[tuple, dict[str, float]] = {}


def fin_law_institution_modifier(law: str) -> dict[str, float]:
    ck = (law,) + tuple(TUNE.get(t) for _, t in _INST_TUNE_KEYS)
    if ck not in _inst_cache:
        mod = dict(K.law_institution_modifier(law))
        if mod:
            for field_, tkey in _INST_TUNE_KEYS:
                if TUNE.get(tkey) is not None:
                    mod[field_] = float(TUNE[tkey])
        _inst_cache[ck] = mod
    return _inst_cache[ck]


def intervention_points(cfg: Config, state: State) -> float:
    """`modifier:country_banking_intervention_max_add` — the budget minus tools.

    In game the budget is `banking_law_base_points_value`: 1 / 3 / 4 / 5 / 7 by
    financial-regulation law, plus 1 for a national bank, so a real country holds
    2, 4, 5, 6 or 8. `cfg.points` overrides it so the budget can be swept
    independently of which law happens to grant it.
    """
    spent = sum(TOOL_COST[t] for t in state.tools)
    spent += sum(crash_intervention_cost(n) for n in state.timed)
    return cfg.points - spent


# ── regime predicates (te_monetary_triggers.txt) ──────────────────────────────

# te_mon_inflation_anchor off metal: the 2% target. A branched value (0 on metal,
# an anchor's target when anchored), so a constant here rather than a K.sv read.
INFLATION_ANCHOR = 2.0


def has_dial(cfg: Config, state: State | None = None) -> bool:
    if state is not None and state.dollarised:
        return False
    return cfg.national_bank and cfg.economy != "command"  # currency law is always one of the four dial regimes


def has_narrow_dial(cfg: Config, state: State | None = None) -> bool:
    return has_dial(cfg, state) and cfg.currency == "commodity"


def is_on_gold(cfg: Config) -> bool:
    return cfg.currency == "gold"  # suspension is an event outcome, out of scope


def is_metallic(cfg: Config) -> bool:
    return cfg.currency in ("gold", "commodity")


def targets_inflation(cfg: Config, state: State) -> bool:
    """te_mon_targets_inflation: prices rest on the 2% anchor, not on metal (§16).

    The simulator has no crypto, anchoring or suspension, so this is fiat or
    digital and not dollarised.
    """
    return cfg.economy != "command" and not is_metallic(cfg) and not state.dollarised


def is_cbi(cfg: Config) -> bool:
    return cfg.fin_law == "law_central_bank_independence"


def has_gold_flows(cfg: Config, state: State | None = None) -> bool:
    return is_on_gold(cfg) and has_dial(cfg, state)


def in_external_crisis(cfg: Config, state: State) -> bool:
    """te_mon_in_external_crisis: a war, or te_mon_in_financial_crisis — a panic
    or downturn, a gold peg's confidence at 40 or below, or inflation band 6.

    Until 2026-10-05 (§18) the capital-controls weights assumed this was never
    true with FX at par; `--tune cc_crisis=off` restores that.
    """
    if TUNE.get("cc_crisis") == "off":
        return False
    if state.at_war:
        return True
    if phase_of(state.finance_cycle_value) in (PANIC, DOWNTURN):
        return True
    if has_gold_flows(cfg, state) and state.peg_confidence <= 40:
        return True
    return state.inflation_band >= 6


# ── the regime rate band (te_mon_target_min / te_mon_target_max) ──────────────


def target_bounds(cfg: Config, state: State, world_rate: float) -> tuple[float, float]:
    # te_mon_target_max. The free dial's ceiling is 60 since #1084 (it was 25);
    # `--tune ceiling=25` restores the old one.
    if is_on_gold(cfg):
        hi = K.sv("te_mon_target_ceiling_gold")
    elif has_narrow_dial(cfg, state):
        hi = max(0.0, state.commodity_centre + K.sv("te_mon_commodity_band_margin_up"))
    else:
        hi = tuned("ceiling", K.sv("te_mon_target_ceiling_free"))

    # te_mon_target_min
    if state.peg_defend_months > 0 and is_on_gold(cfg):
        lo = min(hi, math.ceil(world_rate + K.sv("te_mon_peg_defend_margin") - 0.05))
    elif has_narrow_dial(cfg, state):
        lo = max(0.0, state.commodity_centre - K.sv("te_mon_commodity_band_margin_down"))
    else:
        lo = law_modifier_sum(cfg, "country_policy_rate_floor_add") * 100
    return lo, hi


# ─────────────────────────────────────────────────────────────────────────────
# The monetary monthly update (te_monetary_effects.txt)
# ─────────────────────────────────────────────────────────────────────────────


def monetary_update(cfg: Config, state: State, rng: random.Random, year_index: int) -> None:
    world_rate = era_base(year_index + cfg.era_offset)
    state.world_rate = world_rate
    if cfg.economy == "command":
        # te_monetary_set_derived_rate / update_inflation: administered prices,
        # rate fixed at 3, comfort band and no monetary stance or random walks.
        state.policy_rate = 3.0
        state.inflation = state.inflation_core = state.inflation_expected = 0.0
        state.inflation_band = state.inflation_band_applied = 2
        state.stance_gap, state.stance_band = 0.0, 3
        return
    if not (has_gold_flows(cfg, state) or (has_dial(cfg, state) and not is_metallic(cfg))):
        state.tools.discard("restrict_inflows")
    if not has_gold_flows(cfg, state):
        state.tools.discard("sterilize_inflows")

    # step 0 — the commodity band's whole-point centre, re-rounded when stale
    if abs(state.commodity_centre - world_rate) >= 0.75:
        state.commodity_centre = round(world_rate)

    # step 1d — the virtual rate (§0.12) is reset to the real one unless the
    # bank is part-way through buying assets
    settle_virtual_rate(cfg, state, world_rate)

    # steps 2/3 — the dial
    if has_dial(cfg, state):
        monetary_update_target(cfg, state, world_rate)
        monetary_drift_rate(cfg, state)
    else:
        state.policy_rate = world_rate + 1.0

    # step 6 — inflation, then 6c the band and the hyperinflation crisis
    monetary_update_inflation(cfg, state, rng, world_rate)
    update_inflation_band(cfg, state, rng)

    # step 8 — hidden neutral rate, stance gap, band
    monetary_update_stance(cfg, state, rng, world_rate)

    # step 10 — gold flows, for a gold-standard country with a dial
    if has_gold_flows(cfg, state):
        monetary_update_gold(cfg, state, world_rate)


def mandate_for(cfg: Config, state: State) -> int | None:
    if state.dollarised:
        return None
    """Which mandate runs, or None when nobody is steering the dial.

    `te_monetary_update_target`'s formula branch requires the country to be
    delegated, AI, under central bank independence, or without the journal entry.
    A player who never delegates and is not under CBI leaves the target frozen —
    that is what MODE_NOTHING models.
    """
    if cfg.mode == MODE_NOTHING and not is_cbi(cfg):
        return None
    if cfg.mode == MODE_NOTHING:
        # CBI runs the formula anyway, on the default mandate the init seeds.
        mandate = MANDATE_PRICE
    elif cfg.mode == MODE_PRICE:
        mandate = MANDATE_PRICE
    elif cfg.mode == MODE_GROWTH:
        mandate = MANDATE_GROWTH
    elif cfg.mode == MODE_INFLATION:
        mandate = MANDATE_INFLATION
    else:
        mandate = MANDATE_PEG
    # Peg defence is a gold mandate only; otherwise it falls back to price.
    if mandate == MANDATE_PEG and not is_on_gold(cfg):
        mandate = MANDATE_PRICE
    return mandate


def mandate_cred_target(cfg: Config, state: State) -> float:
    """te_mon_mandate_cred_target (#799)."""
    mandate = mandate_for(cfg, state)
    if mandate is None or is_metallic(cfg) or cfg.fin_law == "law_state_owned_banking":
        return 0.0
    if mandate == MANDATE_INFLATION:
        return tuned("cred_it", K.sv("te_mon_mandate_cred_inflation"))
    # `--tune cred_growth=-0.1` measures the Growth penalty §26 turned down
    if mandate == MANDATE_GROWTH:
        return tuned("cred_growth", 0.0)
    return 0.0


def monetary_update_target(cfg: Config, state: State, world_rate: float) -> None:
    # Belief in the mandate (#799): a loss lands at once, a gain builds.
    want = mandate_cred_target(cfg, state)
    if want < state.mandate_cred:
        state.mandate_cred = want
    else:
        state.mandate_cred = min(want, state.mandate_cred + K.sv("te_mon_mandate_cred_build"))

    mandate = mandate_for(cfg, state)
    if mandate is None:
        clamp_target(cfg, state, world_rate)
        return

    if mandate == MANDATE_PEG:
        # te_mon_peg_defence_target = world rate + 0.5 x reserve shortfall,
        # with its own tenth-of-a-point hysteresis (ruling Q5).
        limit = bank_gold_limit(cfg, state)
        scaled = min(1.0, max(0.0, state.bank_gold / limit)) if limit > 0 else 0.0
        shortfall = min(2.0, max(0.0, (0.5 - scaled) * 4))
        want = world_rate + 0.5 * shortfall
        diff = state.policy_rate_target - want
        if diff < -0.005 or diff > 0.35:
            state.policy_rate_target = math.ceil((want - 0.005) * 10) / 10
    else:
        # 1 price stability: r* + error + pi_core + 1.0 x (pi_core - anchor) + lean
        anchor = 0.0 if is_metallic(cfg) else INFLATION_ANCHOR
        work = state.neutral_rate + state.neutral_error + state.inflation_core
        work += (state.inflation_core - anchor) * K.sv("te_mon_mandate_inflation_weight")
        lean = cycle_lean(state)
        if mandate == MANDATE_INFLATION:
            # 4 inflation targeting: the same rule, the lean scaled (#799)
            work += lean * tuned("it_lean", K.sv("te_mon_mandate_inflation_lean_weight"))
        else:
            work += lean

        if mandate == MANDATE_GROWTH:
            # 2 growth: lean/2 + r* + error + pi_core + bias + 1.0 x max(0, pi-4)
            work2 = lean / 2
            work2 += state.neutral_rate + state.neutral_error + state.inflation_core
            work2 += tuned("growth_bias", K.sv("te_mon_mandate_growth_bias"))
            work2 += (
                max(0.0, state.inflation_core - K.sv("te_mon_mandate_growth_threshold"))
                * tuned("growth_reaction", K.sv("te_mon_mandate_growth_reaction"))
            )
            work = min(work, work2)  # never more hawkish than price stability

        # Hysteresis (§4): move only on a 0.75pp miss, then take a whole point.
        # A bank that can buy assets runs it on its virtual target (§0.12).
        if bank_can_buy_assets(cfg, state):
            update_virtual_target(cfg, state, world_rate, work)
        elif abs(work - state.policy_rate_target) >= 0.75:
            state.policy_rate_target = round(work)

    clamp_target(cfg, state, world_rate)


def cycle_outlook(state: State) -> float:
    """te_mon_cycle_outlook — value plus six months of decaying momentum.

    `--tune outlook_factor=0` reads today's phase, as the lean did before §12.
    """
    factor = tuned("outlook_factor", K.sv("te_mon_outlook_momentum_factor"))
    return max(0.0, min(100.0, state.finance_cycle_value + state.finance_cycle_momentum * factor))


def cycle_lean(state: State) -> float:
    """te_mon_cycle_lean — on the phase of the OUTLOOK since §12."""
    p = phase_of(cycle_outlook(state))
    lean = {FRENZY: 2.0, BOOM: 1.0, PANIC: -3.0, DOWNTURN: -2.0}.get(p, 0.0)
    if state.bubble_pressure >= K.sv("te_mon_bubble_threshold"):
        lean += 1.0
    return lean


def clamp_target(cfg: Config, state: State, world_rate: float) -> None:
    lo, hi = target_bounds(cfg, state, world_rate)
    state.policy_rate_target = min(hi, max(lo, state.policy_rate_target))


def emergency_cuts(cfg: Config, state: State) -> bool:
    """te_mon_emergency_cuts: a mandate-run bank, cycle in stagnation or worse."""
    return mandate_for(cfg, state) is not None and state.finance_cycle_value < 40


def drift_toward(cfg: Config, state: State, rate: float, target: float) -> float:
    """te_monetary_drift_rate_toward — one month's step of `rate` toward `target`.

    The least step is te_mon_drift_step (a third of a point x the speed factor)
    and a month's step is that or a sixth of the distance x the speed factor,
    whichever is larger, never past the target (te_mon_drift_step_up_now /
    _down_now, #1084). The distance counted is at most |headline - anchor|
    (te_mon_inflation_gap_abs, last month's headline as step 3 sees it), so a
    target set past where the rate should go buys nothing (PR #1086's review).
    The emergency factor raises only a cut's least step. `--tune drift_share=0`
    restores the flat third of a point (pre-#1084).
    """
    speed = max(0.1, 1.0 + law_modifier_sum(cfg, "country_policy_rate_drift_speed_mult"))
    step = 0.3333 * speed
    down = step
    if emergency_cuts(cfg, state):
        # te_mon_drift_step_down (§12). `--tune emergency_cut=1` turns it off.
        down *= tuned("emergency_cut", K.sv("te_mon_emergency_cut_factor"))
    share = tuned("drift_share", 1.0 / K.sv("te_mon_drift_gap_divisor")) * speed
    anchor = 0.0 if is_metallic(cfg) else INFLATION_ANCHOR
    gap = target - rate
    distance = min(abs(gap), abs(state.inflation - anchor))
    if gap > step:
        return rate + min(gap, max(step, distance * share))
    if gap < -down:
        return rate - min(-gap, max(down, distance * share))
    return target


def monetary_drift_rate(cfg: Config, state: State) -> None:
    """te_monetary_drift_policy_rate (step 3).

    A bank that can buy assets drifts its virtual rate, and the real rate is the
    virtual one held at the floor (§0.12); everyone else drifts the real rate.
    """
    if bank_can_buy_assets(cfg, state):
        state.virtual_rate = drift_toward(cfg, state, state.virtual_rate, state.virtual_target)
        lo, _ = target_bounds(cfg, state, state.world_rate)
        state.policy_rate = max(lo, state.virtual_rate)
    else:
        state.policy_rate = drift_toward(cfg, state, state.policy_rate, state.policy_rate_target)


def fx_imported(cfg: Config, state: State, world_rate: float) -> float:
    """te_fx_imported, the exchange rate's share of cost-push, in pp: 0 here.

    The simulator holds the exchange rate at par (see the module docstring), so a
    currency imports nothing. scripts/analysis/banking_deflation_trap.py swaps in
    the script's loop for the playtest scenario of design doc §0.12.
    """
    return 0.0


def monetary_update_inflation(
    cfg: Config, state: State, rng: random.Random, world_rate: float
) -> None:
    # cost-push from the goods basket, plus the currency's share (te_fx_imported),
    # which the script adds inside the same +/-te_mon_cost_push_clamp
    if not state.basket_seeded:
        state.basket_avg = state.basket_index
        state.basket_seeded = True
        basket = 0.0
    else:
        basket = (state.basket_index - state.basket_avg) * K.sv("te_mon_basket_k") * 100
        state.basket_avg += (state.basket_index - state.basket_avg) * (1 / 36)
    cost_push = max(
        -K.sv("te_mon_cost_push_clamp"),
        min(K.sv("te_mon_cost_push_clamp"), basket + fx_imported(cfg, state, world_rate)),
    )

    # the noise walk
    state.inflation_noise *= 0.95
    if has_dial(cfg, state):
        state.inflation_noise += rng.choice([0.1, 0.0, -0.1])
    state.inflation_noise = max(-0.75, min(0.75, state.inflation_noise))

    pressure = pressure_total(cfg, state, world_rate)
    work = (pressure + state.inflation_expected - state.inflation_core) * K.sv("te_mon_core_speed")
    state.inflation_core = max(-10.0, min(100.0, state.inflation_core + work))
    state.inflation = max(-10.0, min(100.0, state.inflation_core + cost_push))

    anchor = 0.0 if is_metallic(cfg) else INFLATION_ANCHOR
    if is_metallic(cfg):
        state.inflation_expected = 0.0
    elif state.dollarised:
        # owner decision K: a dollarised country's expectations are pinned at
        # the anchor (te_monetary_update_inflation's expectations block). The
        # simulator lacked this until #1084.
        state.inflation_expected = INFLATION_ANCHOR
    else:
        # te_mon_expectation_target: credibility-weighted blend of realised and anchor
        gap_abs = abs(state.inflation - anchor)
        c_own = 0.7 if is_cbi(cfg) else (0.4 if cfg.mode != MODE_NOTHING else 0.25)
        if cfg.fin_law == "law_state_owned_banking":
            c_own = 0.15
        else:
            # what lenders believe of the mandate (#799), moved in step 2
            c_own += state.mandate_cred
        cred = max(0.0, 1 - gap_abs / K.sv("te_mon_deanchor_span")) * c_own
        target = state.inflation * (1 - cred) + anchor * cred
        alpha = 1 / 12 if is_cbi(cfg) else 1 / 24
        state.inflation_expected += (target - state.inflation_expected) * alpha
        state.inflation_expected = max(-10.0, min(100.0, state.inflation_expected))


BAND_EDGE_NAMES = {
    1: "te_mon_band_edge_deflation",
    2: "te_mon_band_edge_elevated",
    3: "te_mon_band_edge_high",
    4: "te_mon_band_edge_very_high",
    5: "te_mon_band_edge_hyper",
}


def update_inflation_band(cfg: Config, state: State, rng: random.Random) -> None:
    """te_monetary_apply_inflation_band (step 6c), with its 0.25pp hysteresis.

    The band is not cosmetic: deflation costs momentum and the top two bands add
    bubble pressure, so it closes a loop from prices back into the cycle. Band 6
    also fires `te_inflation.1`, the currency-reform crisis, on a 24-month
    cooldown — the only scripted exit from a runaway.
    """
    hyst = K.sv("te_mon_band_hysteresis")
    pi = state.inflation
    band = 6
    for b in range(1, 6):
        edge = K.sv(BAND_EDGE_NAMES[b])
        if b == 5:
            edge = tuned("hyper_edge", edge)
        if state.inflation_band_applied != 0:
            edge += -hyst if state.inflation_band >= b + 1 else hyst
        if b == 5 and state.inflation_band >= 6:
            edge = tuned("hyper_edge", K.sv(BAND_EDGE_NAMES[5])) - hyst
        if pi < edge:
            band = b
            break
    state.inflation_band = band
    state.inflation_band_applied = 7 if state.dollarised else band

    if state.hyper_cooldown > 0:
        state.hyper_cooldown -= 1
    if band == 6 and not state.dollarised and state.hyper_cooldown == 0:
        state.hyper_cooldown = int(K.sv("te_mon_hyper_cooldown_months"))
        hyperinflation_crisis(cfg, state, rng)


def hyperinflation_crisis(cfg: Config, state: State, rng: random.Random) -> None:
    """`te_inflation.1`, resolved on its own `ai_chance` weights.

    Not folded into either axis the study varies: currency reform is neither a
    delegation mandate nor a dashboard tool, so every arm resolves it the same
    way — the way the mod's own AI would. Weights with monetisation at zero and
    no war: new currency 8, dollarise 2, ride it out 3.
    """
    reform = 4 + 4  # base 4, +4 because te_monetisation_level is 0 here
    dollarise = 2
    ride = 3
    if state.at_war:
        reform -= 3
        dollarise -= 1
        ride += 4
    roll = rng.random() * (reform + dollarise + ride)
    if roll < reform:
        reset = K.sv("te_mon_currency_reform_reset")
        state.inflation = reset
        state.inflation_core = reset
        state.inflation_expected = reset
        state.currency_reforms += 1
    elif roll < reform + dollarise:
        anchor = 0.0 if is_metallic(cfg) else INFLATION_ANCHOR
        state.dollarised = True
        state.inflation = anchor
        state.inflation_core = anchor
        state.inflation_expected = anchor


def bank_can_buy_assets(cfg: Config, state: State) -> bool:
    """te_mon_bank_can_buy_assets — a mandate-run fiat or digital bank (§0.12).

    The mandate must be what runs the dial (delegated, AI or CBI, which
    `mandate_for` already says) and the currency one a bank can create (the
    fiat/digital pair `te_mon_can_monetise` reads, so never metal).
    """
    if not has_dial(cfg, state) or cfg.currency not in ("fiat", "digital"):
        return False
    return mandate_for(cfg, state) is not None


def bank_may_go_under_floor(cfg: Config, state: State) -> bool:
    """te_mon_bank_may_go_under_floor — growth always, price stability under target.

    `state.inflation` is last month's headline here (step 2 runs before step 6),
    as in the script. `--tune bank_qe=0` keeps the virtual target on the floor.
    """
    if not bank_can_buy_assets(cfg, state) or tuned("bank_qe", 1.0) == 0:
        return False
    return mandate_for(cfg, state) == MANDATE_GROWTH or state.inflation < 2.0


def virtual_depth_max() -> float:
    """te_mon_virtual_depth_max — how far under the floor the virtual target may go."""
    return K.sv("te_mon_bank_qe_cap") / K.sv("te_mon_bank_qe_per_pp")


def settle_virtual_rate(cfg: Config, state: State, world_rate: float) -> None:
    """te_monetary_settle_virtual_rate (step 1d): reset unless part-way through buying."""
    if state.virtual_rate is None:
        state.virtual_rate = state.policy_rate
    if state.virtual_target is None:
        state.virtual_target = state.policy_rate_target
    can = bank_can_buy_assets(cfg, state)
    threshold = target_bounds(cfg, state, world_rate)[0] + 0.01
    if (not can or state.policy_rate_target > threshold
            or state.virtual_target >= state.policy_rate_target):
        state.virtual_target = state.policy_rate_target
    if not can or state.policy_rate > threshold or state.virtual_rate >= state.policy_rate:
        state.virtual_rate = state.policy_rate


def update_virtual_target(cfg: Config, state: State, world_rate: float, work: float) -> None:
    """te_monetary_update_virtual_target (step 2c): the hysteresis on the virtual target.

    Clamped to te_mon_virtual_target_min (the floor, less the depth while the
    mandate may go under it) and the regime's ceiling; the real target is the
    virtual one, which `clamp_target` then holds at the floor.
    """
    if abs(work - state.virtual_target) >= 0.75:
        state.virtual_target = round(work)
    lo, hi = target_bounds(cfg, state, world_rate)
    if bank_may_go_under_floor(cfg, state):
        lo -= virtual_depth_max()
    state.virtual_target = min(hi, max(lo, state.virtual_target))
    state.policy_rate_target = state.virtual_target


def bank_qe_pressure(cfg: Config, state: State, world_rate: float) -> float:
    """te_mon_pressure_bank_qe — per_pp x (floor - virtual rate), capped (§0.12).

    `tuned("bank_qe", 1)` scales it, so `--tune bank_qe=0` is the pre-§0.12 world
    for a before/after read.
    """
    if not bank_can_buy_assets(cfg, state) or state.virtual_rate is None:
        return 0.0
    lo, _ = target_bounds(cfg, state, world_rate)
    depth = max(0.0, lo - state.virtual_rate)
    pressure = min(K.sv("te_mon_bank_qe_cap"), K.sv("te_mon_bank_qe_per_pp") * depth)
    return pressure * tuned("bank_qe", 1.0)


def omo_pressure(cfg: Config, state: State) -> float:
    """te_mon_pressure_qe — Open-Market Operations' pressure while the tool runs (§28).

    te_mon_qe_pressure, plus te_mon_qe_pressure_per_pp for every point last
    month's headline (`state.inflation`, not yet overwritten when step 6 sums the
    pressure) sits under the anchor, capped at te_mon_qe_pressure_cap. The tool
    needs unbacked money, so the anchor is never metal's 0 here. `--tune
    pre_omo_scale` is the flat point it was before.
    """
    if "omo" not in state.tools:
        return 0.0
    base = K.sv("te_mon_qe_pressure")
    anchor = 0.0 if is_metallic(cfg) else INFLATION_ANCHOR
    shortfall = max(0.0, anchor - state.inflation)
    pressure = base + tuned("omo_per_pp", K.sv("te_mon_qe_pressure_per_pp")) * shortfall
    return min(tuned("omo_cap", K.sv("te_mon_qe_pressure_cap")), pressure)


def deficit_pressure(state: State) -> float:
    """te_mon_pressure_deficit — min(cap, 0.3 x max(0, deficit - 1)), x2 at war.

    The cap (te_mon_deficit_pressure_cap, 1.5pp) bounds the figure after the
    coefficient and before the war doubling, so it is 3pp at war; and a country
    that cannot borrow gets no term at all: dollarised, or in default
    (`in_default`, which this simulation reads as scaled_debt >= 1, as the
    alternate economies' reader does). Both from #1084 (owner, 2026-10-20).
    `--tune deficit_cap=X` moves the cap (a large X removes it) and
    `--tune deficit_gates=off` keeps the term for dollarised and defaulting
    countries; `--tune pre_deficit_cap` does both, the script before #1084.
    """
    gated = TUNE.get("deficit_gates") != "off"
    if gated and (state.dollarised or state.scaled_debt >= 1.0):
        return 0.0
    deficit = max(0.0, state.deficit_pct - K.sv("te_mon_deficit_tolerance"))
    deficit *= K.sv("te_mon_deficit_coeff")
    deficit = min(tuned("deficit_cap", K.sv("te_mon_deficit_pressure_cap")), deficit)
    if state.at_war:
        deficit *= 2
    return deficit


def pressure_total(cfg: Config, state: State, world_rate: float) -> float:
    """te_mon_pressure_total — the standing inflation pressure sum (§9.1)."""
    total = 0.0

    # stance: a tight rate is disinflationary
    total += -K.sv("te_mon_stance_pressure_coeff") * clamped_gap_pressure(state)

    # phase: te_mon_phase_pressure, read from the mod, whose slump side splits on
    # te_mon_targets_inflation (§16). `--tune pressure_<phase>=X` overrides one
    # phase under an inflation target, `pressure_metal_<phase>=X` on metal or
    # dollarised; `--tune pre_slump_pressure` restores the slump side as it
    # stood before 2026-10-02.
    phase = phase_of(state.finance_cycle_value)
    if targets_inflation(cfg, state):
        total += tuned("pressure_" + phase, K.phase_table("te_mon_phase_pressure", True).get(phase, 0.0))
    else:
        total += tuned(
            "pressure_metal_" + phase, K.phase_table("te_mon_phase_pressure", False).get(phase, 0.0)
        )

    # bubble
    if state.bubble_pressure >= K.sv("te_mon_bubble_threshold"):
        total += K.sv("te_mon_bubble_pressure_term")

    total += deficit_pressure(state)

    # QE, while open market operations are running
    total += omo_pressure(cfg, state)

    # the bank's own purchases at the floor (te_mon_pressure_bank_qe, §0.12)
    total += bank_qe_pressure(cfg, state, world_rate)

    # te_mon_pressure_modifiers: the wage half (the standing labour-law
    # pressure) plus the other half — country_inflation_pressure_add from laws,
    # the National Bank institution and the dashboard tools (reserve
    # requirements: -0.005, i.e. -0.5pp), read x 100 as
    # te_mon_other_pressure_display does — less te_mon_pressure_anchoring, which
    # absorbs up to the anchoring capacity of the net positive sum (§13).
    other = 100 * law_modifier_sum(cfg, "country_inflation_pressure_add")
    for tool in state.tools:
        other += 100 * ALL_TOOL_MODIFIERS[tool].get("country_inflation_pressure_add", 0.0)
    modifiers = cfg.wage_pressure + other
    capacity = max(0.0, 100 * law_modifier_sum(cfg, "country_inflation_anchoring_add"))
    total += modifiers - min(capacity, max(0.0, modifiers))

    # te_mon_pressure_wage_spiral: above the high band edge the positive wage
    # pressure counts twice
    if state.inflation >= K.sv("te_mon_band_edge_high"):
        total += max(0.0, cfg.wage_pressure)

    total += state.inflation_noise

    # regime pull: metal drags core back toward zero, a dollarised country
    # toward the anchor (#1084; `--tune dollar_pull=zero` restores the pull to
    # zero it had before). Fiat and digital have no such term in the shipped
    # script, which is why an unsteered fiat dial has no fixed point (finding
    # F4). `--tune fiat_pull=X` adds a proportional one, to measure what a
    # "real balance" pull would be worth.
    if is_metallic(cfg):
        total -= state.inflation_core
    elif state.dollarised:
        anchor = 0.0 if TUNE.get("dollar_pull") == "zero" else INFLATION_ANCHOR
        total -= state.inflation_core - anchor
    else:
        pull = tuned("fiat_pull", 0.0)
        if pull:
            anchor = INFLATION_ANCHOR
            total -= pull * max(0.0, state.inflation_core - anchor)

    # gold flow
    gold_pressure = state.gold_flow_pct * K.sv("te_mon_gold_flow_pressure_per_pct")
    if gold_pressure > 0 and has_gold_flows(cfg, state) and "sterilize_inflows" in state.tools:
        gold_pressure *= K.sv("banking_external_sterilized_factor")
    total += max(-6.0, min(6.0, gold_pressure))

    # commodity money's specie discipline (§0.6 R7)
    if cfg.currency == "commodity":
        gap = max(-5.0, min(5.0, state.inflation_core - cfg.world_inflation))
        specie = -K.sv("te_mon_commodity_specie_per_pp") * max(
            0.0, gap - K.sv("te_mon_commodity_specie_tolerance")
        )
        total += max(K.sv("te_mon_commodity_specie_clamp"), specie)

    return total


def clamped_gap_pressure(state: State) -> float:
    """te_mon_stance_gap_clamped_pressure — the bounds the inflation term reads.

    The cycle's loose bound, and a tight bound of its own
    (te_mon_pressure_stance_clamp_tight, 10 since #1084; it shared the cycle's
    +4 before). `--tune stance_pressure_tight=4` restores the shared bound.
    """
    lo = -tuned("gap_clamp_loose", -K.sv("te_mon_stance_gap_clamp_loose"))
    hi = tuned("stance_pressure_tight", K.sv("te_mon_pressure_stance_clamp_tight"))
    return max(lo, min(hi, state.stance_gap))


def clamped_gap(state: State) -> float:
    """te_mon_stance_gap_clamped — the bounds the cycle channel reads.

    The bound SATURATES: a country that leaves its dial alone while inflation
    runs sits at the loose bound for ever and takes the maximum loose-money push
    every month (finding F5), which is why the loose side is -2 and the tight
    side 4 (te_mon_stance_gap_clamp_loose / _tight). `--tune gap_clamp_loose=X`
    overrides the loose side's magnitude.
    """
    lo = -tuned("gap_clamp_loose", -K.sv("te_mon_stance_gap_clamp_loose"))
    return max(lo, min(K.sv("te_mon_stance_gap_clamp_tight"), state.stance_gap))


def monetary_update_stance(
    cfg: Config, state: State, rng: random.Random, world_rate: float
) -> None:
    if has_dial(cfg, state):
        state.neutral_walk = state.neutral_walk * 0.95 + rng.choice([0.1, 0.0, -0.1])
        # the bank's estimation error: 1/6 up, 4/6 nothing, 1/6 down
        roll = rng.randrange(6)
        if roll == 0:
            state.neutral_error += 0.1
        elif roll == 5:
            state.neutral_error -= 0.1
    state.neutral_walk = max(-1.0, min(1.0, state.neutral_walk))

    state.neutral_rate = world_rate + state.growth_term + state.neutral_walk
    if cfg.economy == "coop":
        state.neutral_rate -= 0.5  # te_monetary_update_stance, cooperative credit
    state.neutral_rate = max(1.0, min(6.0, state.neutral_rate))
    state.neutral_rate -= ageing_term(cfg.old_share)

    bound = max(0.1, 1.5 + law_grant(cfg, "country_bank_forecast_error_add") * 100)
    state.neutral_error = max(-bound, min(bound, state.neutral_error))

    if has_dial(cfg, state):
        gap = state.policy_rate - state.inflation - state.neutral_rate
        state.stance_gap = max(-10.0, min(10.0, gap))
        read = state.stance_gap - state.neutral_error
        if read <= -2:
            state.stance_band = 1
        elif read <= -0.75:
            state.stance_band = 2
        elif read < 0.75:
            state.stance_band = 3
        elif read < 2:
            state.stance_band = 4
        else:
            state.stance_band = 5
    else:
        state.stance_gap = 0.0
        state.stance_band = 3

    # Step 8b's counter (te_monetary_apply_stance_politics): months of the same
    # stance side, capped, fading a month per month in the middle band. Ported
    # for §24's "sustained" slump definition; the politics modifiers it drives
    # touch interest groups only and are not simulated.
    cap = K.sv("te_mon_stance_months_cap")
    if not has_dial(cfg, state):
        state.stance_months = 0
    elif state.stance_band >= 4:
        state.stance_months = min(cap, max(0, state.stance_months) + 1)
    elif state.stance_band <= 2:
        state.stance_months = max(-cap, min(0, state.stance_months) - 1)
    elif state.stance_months > 0:
        state.stance_months -= 1
    elif state.stance_months < 0:
        state.stance_months += 1


def law_grant(cfg: Config, key: str) -> float:
    """A regime-rule modifier granted by the currency law or the financial law."""
    total = CURRENCY_LAW_MODIFIERS[cfg.currency].get(key, 0.0)
    if is_cbi(cfg):
        total += K.law_modifier("law_central_bank_independence").get(key, 0.0)
    return total


def bank_gold_limit(cfg: Config, state: State) -> float:
    return max(1.0, state.gdp * K.sv("te_mon_bank_gold_limit_share"))


def peg_confidence_heal(confidence: float) -> float:
    """te_mon_peg_confidence_heal: the monthly recovery for confidence's band."""
    if confidence < K.sv("te_mon_peg_doubted_below"):
        return K.sv("te_mon_peg_heal_doubted")
    if confidence < K.sv("te_mon_peg_watched_below"):
        return K.sv("te_mon_peg_heal_watched")
    return K.sv("te_mon_peg_heal_trusted")


# §24 (2026-10-05): te_mon_peg_in_deep_slump. The shipped definition is "tight":
# the cycle in a Downturn or Panic while the stance band the bank reads is Tight
# or Very Tight. `--tune slump_def=<key>` makes another the active one, to compare.
SLUMP_DEFINITIONS = ("tight", "very_tight", "sustained", "deflation", "either")


def slump_condition(state: State, definition: str) -> bool:
    if phase_of(state.finance_cycle_value) not in (PANIC, DOWNTURN):
        return False
    tight = state.stance_band >= 4
    deflation = state.inflation_band <= 1
    return {
        "tight": tight,
        "very_tight": state.stance_band >= 5,
        # tight, and tight for the six months §13's Dear Money Politics needs
        "sustained": tight and state.stance_months >= K.sv("te_mon_stance_politics_months"),
        "deflation": deflation,
        "either": tight or deflation,
    }[definition]


def in_deep_slump(state: State) -> bool:
    """te_mon_peg_in_deep_slump, under `--tune slump_def` (default "tight")."""
    definition = str(TUNE.get("slump_def", "tight"))
    if definition not in SLUMP_DEFINITIONS:
        raise ValueError(f"slump_def must be one of {SLUMP_DEFINITIONS}")
    return slump_condition(state, definition)


def monetary_update_gold(cfg: Config, state: State, world_rate: float) -> None:
    limit = bank_gold_limit(cfg, state)
    if not state.bank_gold_seeded:
        state.bank_gold = min(1.0, max(0.5, cfg.gold_reserves)) * limit
        state.bank_gold_seeded = True

    # `cc_damp=X` overrides te_mon_controls_damp_value (§20's A/B: 1 = controls
    # leave gold flows alone).
    damp = (
        tuned("cc_damp", K.sv("te_mon_controls_damp_value"))
        if "capital_controls" in state.tools else 1.0
    )
    clamp = K.sv("te_mon_gold_gap_clamp")
    gap = max(-clamp, min(clamp, state.policy_rate - world_rate)) * damp
    flow_unit = state.gdp * K.sv("te_mon_gold_flow_per_pp")

    scaled = min(1.0, max(0.0, state.bank_gold / limit)) if limit > 0 else 0.0
    under_pressure = scaled < K.sv("te_mon_peg_reserve_floor")

    flow = 0.0
    if gap > 0:
        inflow_damp = K.sv("banking_external_inflow_factor") if "restrict_inflows" in state.tools else 1.0
        flow = min(flow_unit * gap * inflow_damp, max(0.0, limit - state.bank_gold))
        state.gold_hot_money += flow
    elif gap <= 0 and not under_pressure:
        work = -gap
        if state.gold_hot_money > 0:
            work = max(work, K.sv("te_mon_gold_hot_exit_gap_floor"))
            work *= GOLD_HOT_EXIT_SPEED
        work *= flow_unit
        if state.gold_hot_money > 0:
            work = min(work, state.gold_hot_money)
        work = min(work, state.bank_gold)
        if state.gold_hot_money > 0:
            state.gold_hot_money = max(0.0, state.gold_hot_money - work)
        flow = -work

    state.bank_gold = max(0.0, state.bank_gold + flow)
    state.gold_flow = flow
    state.gold_flow_pct = flow / max(1.0, state.gdp) * 1200

    # peg confidence
    slump_drain = tuned("slump_drain", K.sv("te_mon_peg_slump_drain"))
    deep_slump = slump_drain > 0 and in_deep_slump(state)
    per_pp = K.sv("te_mon_peg_confidence_per_pp")
    if under_pressure:
        if state.gold_hot_money > 0 and gap <= 0:
            move = (
                -max(-gap, K.sv("te_mon_gold_hot_exit_gap_floor"))
                * GOLD_HOT_EXIT_SPEED
                * per_pp
            )
        elif gap < 0:
            move = gap * per_pp
        else:
            # Capped at the healthy heal: +2, or +1 from 70.
            move = min(K.sv("te_mon_peg_pressure_heal"), peg_confidence_heal(state.peg_confidence))
        if phase_of(state.finance_cycle_value) in (PANIC, DOWNTURN):
            move -= 2
        if state.scaled_debt >= 0.5:
            move -= 2
        state.peg_confidence += move
    elif gap >= 0 and (gap > 0 or state.gold_hot_money <= 0) and not deep_slump:
        # Hot money blocks the heal only while it is leaving (gap <= 0); a deep
        # slump holds it for as long as it lasts (§24).
        state.peg_confidence += peg_confidence_heal(state.peg_confidence)
    # §24: the slump drain, whatever the vault holds. `--tune slump_drain=0` is
    # the script before it (and lifts the hold on the heal with it).
    if deep_slump:
        state.peg_confidence -= slump_drain
        state.deep_slump_months += 1
    state.peg_confidence = max(0.0, min(100.0, state.peg_confidence))

    if state.peg_confidence >= 95:
        state.peg_high_month = len(state.value_series)
        state.peg_fell_since_high = False

    # the three clocks tick before any option of te_peg.1 is taken
    if state.peg_crisis_cooldown > 0:
        state.peg_crisis_cooldown -= 1
    if state.peg_defend_months > 0:
        state.peg_defend_months -= 1

    # te_peg.1, resolved as Defend (§24, `--peg-crisis`): the floor at the world
    # rate + 4 for a year (target_bounds reads it) and confidence +40.
    if (cfg.peg_crisis and state.peg_crisis_cooldown == 0
            and state.peg_confidence <= K.sv("te_mon_peg_crisis_threshold")):
        state.peg_crisis_cooldown = int(K.sv("te_mon_peg_crisis_cooldown_months"))
        state.peg_crises.append(len(state.value_series))
        if not state.peg_fell_since_high:
            state.peg_crisis_lead.append(len(state.value_series) - state.peg_high_month)
            state.peg_fell_since_high = True
        state.peg_defend_months = int(K.sv("te_mon_peg_defend_months"))
        state.peg_confidence = min(100.0, state.peg_confidence + K.sv("te_mon_peg_defend_confidence"))


# ─────────────────────────────────────────────────────────────────────────────
# The banking cycle monthly pulse (banking_cycle_effects.txt)
# ─────────────────────────────────────────────────────────────────────────────


def cycle_pulse(cfg: Config, state: State, rng: random.Random, month: int) -> None:
    # 1. fiscal policy modifier — remove + re-add. Its NEW size is not visible
    #    to step 2 in the same block, so step 2 reads last month's. We therefore
    #    advance first and stage the new size for next month.
    next_fiscal = fiscal_effect_size(cfg, state)

    # 1b. banking_cycle_bank_holiday_reopen: a holiday that ran its full term
    #     (its timer ran out at the end of last month) reopens with a bounce
    if state.holiday_reopening and "bank_holiday" not in state.tools:
        state.holiday_reopening = False
        state.finance_cycle_momentum += tuned(
            "holiday_bounce", K.sv("banking_bank_holiday_reopen_momentum")
        )

    # 2. advance the variables
    advance_variables(cfg, state, rng)

    # 3. crash check
    crashed = check_and_execute_crash(cfg, state, rng, month)

    # Imported arrivals have their own population, without origin softening.
    if cfg.imported_crash_years and rng.random() < 1 / (12 * cfg.imported_crash_years):
        imported_crash(cfg, state, rng, month)

    # 3c. banking_cycle_eliq_wind_down, on the month's settled value (§25)
    eliq_wind_down(cfg, state)

    # (3b history sampling — not modelled)

    # 4. phase + bubble-inertia modifiers, applied for NEXT month
    apply_phase_modifiers(cfg, state)
    state.active_fiscal_size = next_fiscal

    for name in list(state.timed):
        state.timed[name] -= 1
        if state.timed[name] <= 0:
            del state.timed[name]
    for tool in list(state.tool_timers):
        state.tool_timers[tool] -= 1
        if state.tool_timers[tool] <= 0:
            del state.tool_timers[tool]
            state.tools.discard(tool)
    if state.holiday_cooldown > 0:
        state.holiday_cooldown -= 1

    # the dashboard tools: the AI's ai_chance blocks, once a month
    if cfg.player_eliq:
        player_opens_eliq(cfg, state)
    elif cfg.regulator:
        regulator_monthly(cfg, state)
    elif cfg.points > 0 and cfg.ai_tools and not cfg.hold_tools:
        consider_tools(cfg, state, rng, month)
    prune_overdrawn_tools(cfg, state)

    return crashed


# The regulator's leaning tools, softest first (banking_regulator_monthly's order), and which
# of them cost radicals to switch on, and so count against its yearly budget.
REGULATOR_ORDER = ("moral_suasion", "reserve_requirements", "buffer", "margin")
REGULATOR_FREE = ("moral_suasion",)


def regulator_monthly(cfg: Config, state: State) -> None:
    """banking_regulator_monthly: the delegated regulator's rules, read from its script values."""
    lean = cfg.regulator == "lean"
    on_line = K.sv("banking_reg_lean_on" if lean else "banking_reg_crisis_on")
    off_line = K.sv("banking_reg_lean_off" if lean else "banking_reg_crisis_off")
    state.reg_months += 1
    if state.reg_months >= 12:
        state.reg_months = 0
        state.reg_spent = 0
    state.reg_held = [t for t in state.reg_held if t in state.tools]
    if cfg.economy != "market":
        return
    if state.bubble_pressure >= on_line:
        state.reg_above += 1
        state.reg_below = 0
    elif state.bubble_pressure < off_line:
        state.reg_below += 1
        state.reg_above = 0
    else:
        state.reg_above = state.reg_below = 0
    if state.reg_above >= K.sv("banking_reg_on_months"):
        for tool in REGULATOR_ORDER:
            if tool in state.tools or not tool_possible(cfg, state, tool):
                continue
            if tool not in REGULATOR_FREE:
                if state.reg_spent >= cfg.reg_budget:
                    state.reg_blocked_months += 1
                    return
                state.reg_spent += 1
                state.reg_paid += 1
            state.tools.add(tool)
            state.tool_usage[tool] += 1
            state.reg_held.append(tool)
            on_tool_enabled(state, tool)
            return
    elif state.reg_below >= K.sv("banking_reg_off_months") and state.reg_held:
        state.tools.discard(state.reg_held.pop())
        state.overdraft_wait = True  # banking_overdraft_wait_a_pulse


def fiscal_effect_size(cfg: Config, state: State) -> float:
    """financial_cycle_government_fiscal_policy_effect_size.

    Since 2026-09-22 the script annualises the WEEKLY (total_expenses - income)
    by te_mon_deficit_annualise_factor before dividing by the annual `gdp`, then
    multiplies by 10 and clamps to +-1: 0.1 cycle points a month per 1% of GDP
    of deficit (0.25 until the same day's §6 follow-up). Before that it skipped
    the annualisation, i.e. was 1/52 of its own comment's claim (F8); `--tune fiscal_scale=X` multiplies the size and
    `fiscal_clamp=X` overrides the bound (0 = none).
    """
    annual_deficit_share = state.deficit_pct / 100.0
    size = annual_deficit_share * 10.0 * tuned("fiscal_scale", 1.0)
    clamp = tuned("fiscal_clamp", 1.0)
    if clamp:
        size = max(-clamp, min(clamp, size))
    return size


def advance_variables(cfg: Config, state: State, rng: random.Random) -> None:
    state.finance_cycle_momentum *= 0.9
    state.finance_cycle_momentum += modifier_sum(state, "country_finance_momentum_monthly_add")
    state.bubble_pressure += modifier_sum(state, "country_bubble_pressure_monthly_add")
    state.finance_cycle_value += modifier_sum(state, "country_finance_value_monthly_add")
    # The script reads these as country-scope `modifier:` values, so the
    # currency law's lines count too (fiat / digital +0.2 bubble since §10).
    # The FINANCIAL-regulation law's lines are still not ported (§10).
    state.finance_cycle_momentum += law_modifier_sum(cfg, "country_finance_momentum_monthly_add")
    state.bubble_pressure += (
        law_modifier_sum(cfg, "country_bubble_pressure_monthly_add") * tuned("currency_bubble", 1.0)
    )
    if cfg.extra_bubble:
        state.bubble_pressure += cfg.extra_bubble
    state.finance_cycle_value += law_modifier_sum(cfg, "country_finance_value_monthly_add")

    # the monetary stance channel (§16.3)
    gap = clamped_gap(state)
    state.finance_cycle_momentum += gap * -tuned("stance_momentum", 0.125)
    state.bubble_pressure += gap * -tuned("stance_bubble", 0.75)

    # the random mean-reversion nudge.  `value =` in the modifier block REPLACES
    # the literal 25, so the weights are (v-50)/5 and (50-v)/5 against a 50.
    v = state.finance_cycle_value
    w_down = max(0.0, (v - 50) / 5)
    w_up = max(0.0, (50 - v) / 5)
    total = w_down + 50.0 + w_up
    roll = rng.random() * total
    nudge_mult = 1.0 + law_modifier_sum(cfg, "country_banking_random_momentum_mult")
    if roll < w_down:
        state.finance_cycle_momentum += -1.0 * nudge_mult
    elif roll < w_down + 50.0:
        pass
    else:
        state.finance_cycle_momentum += 1.0 * nudge_mult

    # a bank holiday stops the run: no negative momentum while the banks are
    # shut (§19; `--tune pre_holiday` for the old one-shot halving alone)
    if (
        TUNE.get("holiday") != "old"
        and "bank_holiday" in state.tools
        and state.finance_cycle_momentum < 0
    ):
        state.finance_cycle_momentum = 0.0

    state.finance_cycle_value += state.finance_cycle_momentum
    state.finance_cycle_value = max(0.0, min(100.0, state.finance_cycle_value))
    state.bubble_pressure = max(0.0, min(100.0, state.bubble_pressure))


def crash_weight(cfg: Config, state: State) -> float:
    """The `0 = { modifier = {...} }` entry's weight in the crash random_list."""
    cm = tuned("crash_mult", 1.0)
    w = state.bubble_pressure
    v = state.finance_cycle_value
    if v >= 88:
        w = (w - 15) * 0.35 * cm
    elif v >= 75:
        w = (w - 25) * 0.15 * cm
    elif v >= 60:
        w = (w - 50) * 0.05 * cm
    elif v >= 40:
        w = (w - 75) * 0.02 * cm
    elif TUNE.get("below40") != "off":
        # Added 2026-09-22 (F4). Before it the weight fell through as raw
        # bubble pressure below cycle 40; `--tune below40=off` restores that.
        w = (w - 90) * 0.01 * cm
    w = max(0.0, w)
    mult = max(0.0, 1.0 + modifier_sum(state, "country_banking_crash_chance_mult")
               + law_modifier_sum(cfg, "country_banking_crash_chance_mult"))
    return w * mult * ECONOMY_CRASH_MULT["banking_crash_chance_economy_mult"][cfg.economy]


def check_and_execute_crash(cfg: Config, state: State, rng: random.Random, month: int) -> bool:
    w = crash_weight(cfg, state)
    p = w / (w + 100.0)
    if rng.random() >= p:
        return False

    severity = state.bubble_pressure * tuned("sev_scale", K.sv("banking_crash_severity_scale_value"))
    r = rng.random()
    if r < 0.10:
        severity *= 0.5
    elif r < 0.30:
        severity *= 0.75
    elif r < 0.70:
        pass
    elif r < 0.90:
        severity *= 1.5
    else:
        severity *= 2.0
    severity *= ECONOMY_CRASH_MULT["banking_crash_severity_economy_mult"][cfg.economy]
    severity = min(100.0, severity)

    apply_crash(cfg, state, severity, month)
    return True


def crash_tier(severity: float) -> tuple[float, float]:
    """Shared origin/imported cycle and momentum ceilings."""
    e1 = tuned("tier1", 80)
    e2 = tuned("tier2", 60)
    e3 = tuned("tier3", 40)
    e4 = tuned("tier4", 20)
    if severity >= e1:
        value, momentum = 5.0, -5.0
    elif severity >= e2:
        value, momentum = 10.0, -4.0
    elif severity >= e3:
        value, momentum = 20.0, -3.0
    elif severity >= e4:
        value, momentum = 30.0, -2.0
    else:
        value, momentum = 40.0, -1.0
    return value, momentum


def lower_to_crash_tier(state: State, severity: float) -> float:
    value, momentum = crash_tier(severity)
    state.finance_cycle_value = min(state.finance_cycle_value, value)
    state.finance_cycle_momentum = min(state.finance_cycle_momentum, momentum)
    state.bubble_pressure = 0.0
    return value


def apply_crash(cfg: Config, state: State, severity: float, month: int) -> None:
    """apply_banking_crash_origin_effects, plus the chosen crash-event option."""
    # The tier figures are ceilings (banking_crash_lower_cycle_to /
    # _lower_momentum_to): a crash never raises either figure, and a response
    # (banking_crash_hold_to_prior_state) cannot lift them above where they stood.
    prior_value = state.finance_cycle_value
    prior_momentum = state.finance_cycle_momentum
    value = lower_to_crash_tier(state, severity)

    state.crashes.append((month, severity, value))  # the tier's figure, for depr%
    state.pending_recovery = month

    choice = best_softening(cfg, state, month)
    if choice is not None:
        add_v, add_m, name = choice
        enacted = crash_response_tool(cfg, state, name)
        if enacted is not None:
            # banking_effect_cb_<tool>, inside the response's bracket
            state.tools.add(enacted)
            state.tool_usage[enacted] += 1
            state.crash_tool_enactments[enacted] += 1
            on_tool_enabled(state, enacted)
        elif not any(t in state.tools for t in CRASH_RESPONSE_TOOLS.get(name, ())) \
                or TUNE.get("crash_tools") == "off":
            state.timed[name] = 12  # the one-off response's `days = 365`
        state.finance_cycle_value = min(prior_value, state.finance_cycle_value + add_v)
        state.finance_cycle_momentum = min(prior_momentum, state.finance_cycle_momentum + add_m)


def crash_response_tool(cfg: Config, state: State, name: str) -> str | None:
    """The dashboard tool a response switches on, if its gate holds (banking_crash_tool_ready_*).

    The tier has landed already, so tool_possible reads the crash's phase, as the script's
    second read of the gate does."""
    if TUNE.get("crash_tools") == "off" or cfg.economy != "market":
        return None
    for tool in CRASH_RESPONSE_TOOLS.get(name, ()):
        if tool_possible(cfg, state, tool):
            return tool
    return None


def apply_imported_effects(cfg: Config, state: State, severity: float | None) -> float | None:
    """apply_banking_contagion_effects, without event-option modifiers."""
    if severity is not None:
        return lower_to_crash_tier(state, severity)
    value, momentum = state.finance_cycle_value, state.finance_cycle_momentum
    drops = {"market": (3.0, 1.0), "command": (1.0, 0.5), "coop": (2.0, 0.5)}
    dv, dm = drops[cfg.economy]
    state.finance_cycle_value = min(value, max(5.0, value - dv))
    state.finance_cycle_momentum = min(momentum, max(-5.0, momentum - dm))
    return None


def crashed_last_year(state: State, month: int) -> bool:
    """banking_contagion_scare_only: the country crashed, its own crash or an imported one, in the
    last year (banking_crashed_last_year, 365 days; twelve of the simulator's months)."""
    return (any(month - crash[0] < 12 for crash in state.crashes)
            or any(month - event.month < 12 for event in state.imported_crashes))


# banking_contagion_scare_cooldown: a scare is shown once in two years, 730 days (owner, 2026-10-22).
SCARE_COOLDOWN_MONTHS = 24


def scare_cooling(state: State, month: int) -> bool:
    """banking_contagion_scare_cooling: a scare popup was shown within the last two years. Only a
    shown scare starts the cooldown; a crash neither starts it nor waits for it."""
    return state.last_scare_month is not None and month - state.last_scare_month < SCARE_COOLDOWN_MONTHS


def imported_crash(cfg: Config, state: State, rng: random.Random, month: int) -> bool:
    """An arrival has already reached the country; roll crash versus scare.

    Fixed uniform foreign tier mix avoids coupling imports to local tuning.
    Backstop and decaying contagion event options are deliberately omitted.
    Within a year of a crash the arrival is a scare, with no roll (banking_contagion_scare_only).
    A scare inside the scare cooldown is not shown and changes nothing (banking_contagion_decide).
    """
    foreign = rng.choice((10.0, 30.0, 50.0, 70.0, 90.0))
    boost, severity_boost = (30, 20) if foreign >= 80 else (20, 15) if foreign >= 60 else (10, 10) if foreign >= 40 else (5, 5)
    chance_mult = max(0.0, 1.0 + modifier_sum(state, "country_banking_crash_chance_mult")
                      + law_modifier_sum(cfg, "country_banking_crash_chance_mult"))
    weight = (state.bubble_pressure + boost) * chance_mult
    weight *= ECONOMY_CRASH_MULT["banking_contagion_chance_economy_mult"][cfg.economy]
    crashed = not crashed_last_year(state, month) and rng.random() < weight / (weight + 100)
    if not crashed and scare_cooling(state, month):
        state.silenced_scares += 1
        return False
    if not crashed:
        state.last_scare_month = month
    severity = 0.0
    if crashed:
        severity = state.bubble_pressure * tuned("sev_scale", K.sv("banking_crash_severity_scale_value")) + severity_boost
        roll = rng.random()
        severity *= 0.5 if roll < .1 else .75 if roll < .3 else 1 if roll < .7 else 1.5 if roll < .9 else 2
        severity *= ECONOMY_CRASH_MULT["banking_contagion_severity_economy_mult"][cfg.economy]
        severity = min(100.0, severity)
    prior_value, prior_momentum = state.finance_cycle_value, state.finance_cycle_momentum
    tier = apply_imported_effects(cfg, state, severity if crashed else None)
    event = ImportedEvent(month, foreign, severity, prior_value, prior_momentum, tier,
                          prior_value - state.finance_cycle_value,
                          prior_momentum - state.finance_cycle_momentum)
    (state.imported_crashes if crashed else state.imported_scares).append(event)
    return crashed


def best_softening(cfg: Config, state: State, month: int) -> tuple[float, float, str] | None:
    """The strongest crash-event softening option the point budget affords.

    Every softening option leaves a `banking_crash_intervention_*` modifier on the
    country for a year, and every one of those costs intervention points — so a
    country with no points left takes the bare option, which is what a 0-point
    budget models throughout.
    """
    year = month // 12
    options = []
    law_opt = CRASH_SOFTENING_BY_LAW.get(cfg.fin_law)
    if law_opt:
        options.append(law_opt)
    for unlock_year, cyc, mom, name, gate in CRASH_SOFTENING_TECH:
        if year >= unlock_year and gate(cfg.fin_law):
            options.append((cyc, mom, name))
    budget = intervention_points(cfg, state)
    affordable = [o for o in options if crash_intervention_cost(o[2]) <= budget]
    if not affordable:
        return None
    return max(affordable, key=lambda o: o[0])


def apply_phase_modifiers(cfg: Config, state: State) -> None:
    state.economy = cfg.economy
    state.active_phase = phase_of(state.finance_cycle_value)
    state.active_cycle_value = state.finance_cycle_value
    if cfg.economy == "command":
        state.active_inertia_key, state.active_inertia_mult = None, 0.0
        return
    b = state.bubble_pressure
    if b >= 65:
        state.active_inertia_key = "extreme"
    elif b >= 35:
        state.active_inertia_key = "high"
    elif b > 0.5:
        state.active_inertia_key = "moderate"
    else:
        state.active_inertia_key = None
    state.active_inertia_mult = bubble_inertia_multiplier(b) if state.active_inertia_key else 0.0


# ─────────────────────────────────────────────────────────────────────────────
# The dashboard tools, driven by the buttons' own ai_chance blocks
# ─────────────────────────────────────────────────────────────────────────────


def economy_tools(economy: str) -> dict[str, dict[str, float]]:
    if economy == "market":
        return TOOL_MODIFIERS
    prefix = "ce_" if economy == "command" else "cw_"
    return {t: mod for t, mod in ALT_TOOL_MODIFIERS.items() if t.startswith(prefix)}


TOOL_ALIASES = {button: tool for tool, button in ALT_TOOL_BUTTONS.items()}


def alternate_read(cfg: Config, state: State):
    """Country/JE reads used by the actual ce/cw numeric and trigger blocks."""
    def read(key):
        if key.startswith("var:"):
            return getattr(state, key[4:])
        if key == "modifier:country_banking_intervention_max_add":
            return intervention_points(cfg, state)
        if key.startswith("modifier:"):
            return modifier_sum(state, key[9:]) + law_modifier_sum(cfg, key[9:])
        if key.startswith("has_modifier:"):
            name = key[13:]
            return any(ALT_TOOL_MODIFIER_NAMES[t] == name for t in state.tools)
        if key.startswith("has_law:"):
            return key[8:] == ECONOMY_LAWS.get(cfg.economy)
        if key in ("root.gdp", "gdp"):
            return state.gdp
        if key == "investment_pool":
            return state.pool_balance * cfg.pool_weekly_income
        if key == "investment_pool_gross_income":
            return pool_income(cfg, state) * cfg.pool_weekly_income
        if key == "investment_pool_net_income":
            income = pool_income(cfg, state)
            spending = min(state.pool_balance / 24, cfg.pool_spend_cap)
            return (income - spending) * cfg.pool_weekly_income
        if key == "gold_reserves":
            return max(0.0, state.treasury_balance) * cfg.pool_weekly_income
        if key == "in_default":
            return state.scaled_debt >= 1.0
        if key == "always":
            return True
        if key == "has_healthy_economy":
            return state.scaled_debt <= 0.6
        raise ValueError(f"unsupported alternate-economy read {key!r}")
    return read


def alternate_scores(cfg: Config, state: State, disable: bool = False) -> dict[str, float]:
    read = alternate_read(cfg, state)
    scores = {}
    for tool in economy_tools(cfg.economy):
        button = ALT_TOOL_BUTTONS[tool]
        if disable:
            prefix, suffix = button.split("_", 1)
            button = f"{prefix}_disable_{suffix}"
        body = script_field(RULES.buttons[button], "ai_chance")
        if TUNE.get("ai_hold") == "off":
            body = [item for item in body if not (
                item[0] == "if" and any(k.startswith("banking_ai_hold_")
                                       for k, _, _ in script_field(item[2], "limit")))]
        scores[tool] = RULES.evaluate(body, read)
    return scores


def pool_income(cfg: Config, state: State) -> float:
    """Toy inflow: half from capitalists at a 30% base contribution (as #720)."""
    if cfg.economy == "market":
        contribution = modifier_sum(state, "state_capitalists_investment_pool_contribution_add")
        return max(0.0, 1.0 + contribution / 0.30 * 0.5)
    return 1.0


def calibrate_pool_balance(cfg: Config, state: State) -> None:
    if cfg.economy == "command":
        state.pool_balance_add = RULES.evaluate(
            RULES.values["ce_treasury_pool_balance_multiplier"], alternate_read(cfg, state)
        ) / cfg.pool_weekly_income


def transfer_pool(cfg: Config, state: State, button: str) -> None:
    """One-shot command transfers, in cash, with the script's GDP floor/cap."""
    value = "ce_pool_transfer_amount" if button == "ce_invest_pool_inject" else "ce_pool_withdraw_amount"
    amount = RULES.evaluate(RULES.values[value], alternate_read(cfg, state)) / cfg.pool_weekly_income
    if button == "ce_invest_pool_withdraw":
        amount = -amount
    state.pool_balance += amount
    state.treasury_balance -= amount
    state.pool_transfer_counts[button] += 1
    calibrate_pool_balance(cfg, state)


def advance_pool(cfg: Config, state: State) -> None:
    """52 weekly ticks per year; no random draws and no cycle feedback."""
    calibrate_pool_balance(cfg, state)
    # Integer weekly schedule: months receive 4 or 5 ticks, 52 each year.
    month = len(state.pool_series)
    weeks = (month + 1) * 52 // 12 - month * 52 // 12
    for _ in range(weeks):
        income = pool_income(cfg, state)
        spending = min(state.pool_balance / 24, cfg.pool_spend_cap)
        gain = RULES.evaluate(RULES.values["investment_pool_banking_cycle_income_add"],
                              alternate_read(cfg, state)) / cfg.pool_weekly_income
        flat = modifier_sum(state, "country_weekly_investment_pool_add") / cfg.pool_weekly_income
        gain += flat + state.pool_balance_add * POOL_BALANCE_MODIFIER["country_weekly_investment_pool_add"]
        state.pool_balance = max(0.0, state.pool_balance + income - spending + gain)
        if cfg.economy == "command":
            state.treasury_balance -= state.pool_balance_add * POOL_BALANCE_MODIFIER["country_expenses_add"]
        state.treasury_balance -= state.deficit_pct / 100 * state.gdp / 52 / cfg.pool_weekly_income
        state.pool_peak = max(state.pool_peak, state.pool_balance)
        state.pool_trough = min(state.pool_trough, state.pool_balance)
    state.pool_series.append(state.pool_balance / 24)
    state.pool_months_above_settled += state.pool_balance > 1.5 * 24


def tool_scores(cfg: Config, state: State) -> dict[str, float]:
    """The economy's own scripted-button ai_chance blocks."""
    if cfg.economy != "market":
        return alternate_scores(cfg, state)
    p = phase_of(state.finance_cycle_value)
    m = state.finance_cycle_momentum
    pts = intervention_points(cfg, state)
    low, med, high = pts <= 2, 3 <= pts <= 5, pts >= 6
    risk_falling = m <= -3
    risk_rising = m >= 3
    bubble_high = state.finance_cycle_value >= 90 or (
        state.finance_cycle_value >= 75 and m >= 3
    )
    recession = p in (PANIC, DOWNTURN)
    fiscal_high = state.scaled_debt > 0.6
    fiscal_low = cfg.gold_reserves < 0.01
    s: dict[str, float] = {}

    # The law-flavour and points-budget terms only count once a core
    # (cycle-state) term is positive — the banking_ai_core_cb_* gates in
    # banking_policy_triggers.txt (2026-09-22, finding F10). Before that they
    # were unconditional adds on a base of 0, so a tool with no cycle reason at
    # all still scored 5-25 in the stable phase and got clicked; `--tune
    # ai_gate=off` restores that. `flavour()` is every gated term; `core` is
    # what precedes it.
    gate = TUNE.get("ai_gate") != "off"

    def flavour(core: float, extra: float) -> float:
        return extra if (core > 0 or not gate) else 0.0

    # cb_open_market_ops
    v = 0.0
    v += 70 if p == PANIC else 0
    v += 45 if p == DOWNTURN else 0
    v += 25 if p == STAGNATION else 0
    v += 15 if risk_falling else 0
    v += 40 if state.inflation < K.sv("te_mon_band_edge_deflation") else 0
    v += flavour(v, (15 if is_cbi(cfg) else 0) + (10 if med else 0) + (5 if low else 0))
    v -= 40 if p == FRENZY else 0
    v -= 30 if bubble_high else 0
    v -= 35 if state.inflation >= K.sv("te_mon_band_edge_elevated") else 0
    v -= 15 if fiscal_high else 0
    s["omo"] = v

    # cb_countercyclical_buffer
    v = 0.0
    v += 10 if p == EXPANSION else 0
    v += 30 if p == BOOM else 0
    v += 35 if p == FRENZY else 0
    v += 15 if risk_rising else 0
    v += flavour(v, (15 if cfg.fin_law == "law_prudential_narrow_banking" else 0)
                 + (10 if cfg.fin_law == "law_universal_banking_light_prudence" else 0)
                 + (5 if cfg.fin_law == "law_free_mutual_banking" else 0)
                 + (10 if low else 0))
    v -= 60 if recession else 0
    s["buffer"] = v

    # `ai_eliq_first=on`: in a panic, while the lender of last resort is
    # affordable and not yet running, the cheaper panic tools stand aside so the
    # budget is not spent before the strongest tool can be bought (F12).
    eliq_room = (
        TUNE.get("ai_eliq_first") == "on" and p == PANIC and "eliq" not in state.tools
        and pts >= TOOL_COST["eliq"]
    )

    # cb_expand_deposit_guarantee
    v = 0.0
    v += 70 if p == PANIC else 0
    v += 25 if p == DOWNTURN else 0
    v -= 50 if eliq_room else 0
    v += flavour(v, (10 if "eliq" not in state.tools else 0)
                 + (15 if cfg.fin_law == "law_prudential_narrow_banking" else 0)
                 + (10 if is_cbi(cfg) else 0))
    v -= 30 if p == FRENZY else 0
    v -= 10 if low else 0
    s["deposit"] = v

    # banking_dc_ai_weight — the weight all five directed-credit sectors share
    # (Infrastructure's ai_chance before 2026-09-23), SPLIT among the sectors
    # with an affinity that could be started now; with none, Infrastructure
    # takes all of it (banking_policy_triggers.txt, "AI: which directed-credit
    # sector?").
    v = 0.0
    v += 40 if p == DOWNTURN else 0
    v += 30 if p == STAGNATION else 0
    v += 15 if (p == STABLE and risk_falling) else 0
    v += flavour(v, (25 if cfg.fin_law == "law_directed_credit_development_banks" else 0)
                 + (10 if "eliq" in state.tools else 0) + (10 if med else 0))
    v -= 35 if p == FRENZY else 0
    v -= 30 if p == PANIC else 0
    candidates = [
        t for t in DC_NEW_SECTORS
        if dc_affinity(cfg, state, t) and tool_possible(cfg, state, t)
    ]
    s["directed"] = 0.0 if candidates else v
    for t in DC_NEW_SECTORS:
        s[t] = v / len(candidates) if t in candidates else 0.0

    # cb_emergency_liquidity_program
    v = 0.0
    v += 85 if p == PANIC else 0
    v += 35 if (p == DOWNTURN and m <= tuned("eliq_downturn_mom", -4)) else 0
    v += flavour(v, (10 if is_cbi(cfg) else 0)
                 + (10 if cfg.fin_law == "law_directed_credit_development_banks" else 0)
                 + (10 if low else 0))
    v -= 60 if p == EXPANSION else 0
    v -= 65 if p == BOOM else 0
    v -= 70 if p == FRENZY else 0
    s["eliq"] = v

    # cb_moral_suasion
    v = 0.0
    v += 5 if p == EXPANSION else 0
    v += 30 if risk_rising else 0
    v += flavour(v, 20 if low else 0)
    v -= 30 if p == PANIC else 0
    v -= 25 if p == FRENZY else 0
    v -= 20 if p == DOWNTURN else 0
    s["moral_suasion"] = v

    # cb_raise_margin_requirements
    v = 0.0
    v += 10 if p == BOOM else 0
    v += 15 if p == FRENZY else 0
    v += 35 if risk_rising else 0
    v += flavour(v, (15 if cfg.fin_law == "law_prudential_narrow_banking" else 0)
                 + (10 if cfg.fin_law == "law_universal_banking_light_prudence" else 0)
                 + (5 if cfg.fin_law == "law_free_mutual_banking" else 0)
                 + (10 if low else 0))
    v -= 60 if recession else 0
    s["margin"] = v

    # cb_capital_controls_outflow. Under the full system (the default game rule)
    # the core term is the external-crisis rule: 70 when something external is at
    # stake (a currency in flight, a draining vault, a peg losing confidence), 15
    # for a crisis with nothing at stake. FX sits at par here, so the 70 needs a
    # gold-flow country's vault or peg. `--simplified` runs the game rule's
    # fallback branch, the pre-phase-1 cycle rule (panic 60 / downturn 35).
    # The button is AI-only and every AI on gold runs peg defence, so of the gold
    # cells only gold/peg is an AI's; the 70 fires in the price and growth cells
    # alone (banking_cycle_simulation.md §20).
    v = 0.0
    if cfg.simplified:
        v += 60 if p == PANIC else 0
        v += 35 if p == DOWNTURN else 0
        v += 15 if risk_falling else 0
    elif in_external_crisis(cfg, state):
        limit = bank_gold_limit(cfg, state)
        vault = min(1.0, max(0.0, state.bank_gold / limit)) if limit > 0 else 0.0
        at_stake = has_gold_flows(cfg, state) and (
            (state.gold_flow < 0 and vault < 0.3) or state.peg_confidence <= 40
        )
        # `cc_weak=X` scores the "nothing at stake" case X instead (§20's A/B).
        v += 70 if at_stake else tuned("cc_weak", 15.0)
    v += flavour(v, (15 if cfg.fin_law == "law_prudential_narrow_banking" else 0)
                 + (10 if cfg.fin_law == "law_directed_credit_development_banks" else 0)
                 + (10 if med else 0) + (5 if low else 0))
    v -= 40 if p == FRENZY else 0
    v -= 20 if bubble_high else 0
    s["capital_controls"] = v

    # cb_export_credit_facility
    v = 0.0
    v += 60 if p == PANIC else 0
    v += 35 if p == DOWNTURN else 0
    v += 25 if p == STAGNATION else 0
    v += 15 if risk_falling else 0
    v -= 50 if eliq_room else 0
    v += flavour(v, (15 if cfg.fin_law == "law_directed_credit_development_banks" else 0)
                 + (10 if med else 0) + (5 if low else 0))
    v -= 40 if p == FRENZY else 0
    v -= 20 if bubble_high else 0
    v -= 30 if state.stance_band >= 4 else 0
    v -= 15 if fiscal_high else 0
    s["export_credit"] = v

    # cb_asset_relief_program
    v = 0.0
    v += 70 if p == PANIC else 0
    v += 40 if p == DOWNTURN else 0
    v += 25 if p == STAGNATION else 0
    v -= 50 if eliq_room else 0
    v += flavour(v, (10 if fiscal_low else 0) + (10 if fiscal_high else 0)
                 + (10 if high else 0))
    v -= 30 if p == BOOM else 0
    v -= 50 if p == FRENZY else 0
    s["asset_relief"] = v

    # cb_reserve_requirements — the buffer's weights. Its "+15 while the buffer
    # is still locked" never fires here: the sim unlocks every tool...
    v = 0.0
    v += 10 if p == EXPANSION else 0
    v += 30 if p == BOOM else 0
    v += 35 if p == FRENZY else 0
    v += 15 if risk_rising else 0
    v += flavour(v, (15 if cfg.fin_law == "law_prudential_narrow_banking" else 0)
                 + (10 if cfg.fin_law == "law_universal_banking_light_prudence" else 0)
                 + (5 if cfg.fin_law == "law_free_mutual_banking" else 0)
                 + (10 if low else 0))
    v -= 60 if recession else 0
    # ...and it defers to the buffer, the stronger lean, whenever the buffer
    # could be bought instead (a second lean beside a running buffer, never a
    # weaker stand-in for it; §11)
    if "buffer" not in state.tools and tool_possible(cfg, state, "buffer"):
        v = 0.0
    s["reserve_requirements"] = v

    # cb_bank_holiday — emergency liquidity's core. Its "+20 while ELIQ is
    # still locked" never fires here either.
    v = 0.0
    v += 60 if p == PANIC else 0
    v += 30 if (p == DOWNTURN and m <= -4) else 0
    v += flavour(v, -20 if "eliq" in state.tools else 0)
    s["bank_holiday"] = v

    # cb_bail_in_regime — asset relief's core
    v = 0.0
    v += 70 if p == PANIC else 0
    v += 40 if p == DOWNTURN else 0
    v += 25 if p == STAGNATION else 0
    v += flavour(v, (20 if state.scaled_debt >= 0.5 else 0) + (10 if fiscal_low else 0))
    v -= 30 if p == BOOM else 0
    v -= 50 if p == FRENZY else 0
    s["bail_in"] = v

    # External tools: FX stays at par and treasury is not simulated here.
    # Only the gold/carry tools have modeled reasons to run. Funding is assumed;
    # treasury exhaustion, FX protection and reserve purchases have script tests.
    s["restrict_inflows"] = 30 if state.policy_rate > state.world_rate + state.inflation_expected and state.finance_cycle_value >= 60 else 0
    if has_gold_flows(cfg, state):
        s["restrict_inflows"] = 30 if state.policy_rate > state.world_rate and state.finance_cycle_value >= 60 else 0
    s["sterilize_inflows"] = 30 if state.gold_flow > 0 and state.finance_cycle_value >= 60 else 0
    return s


def dc_affinity(cfg: Config, state: State, tool: str) -> bool:
    """banking_dc_affinity_* — the government favours this sector."""
    if tool == "dc_arms" and state.at_war:
        return True
    return tool in cfg.dc_affinity


def dc_slots_free(cfg: Config, state: State) -> int:
    """banking_directed_credit_slots_free."""
    cap = 1 + (1 if cfg.fin_law == "law_directed_credit_development_banks" else 0)
    return cap - sum(1 for t in DC_SECTORS if t in state.tools)


def tool_possible(cfg: Config, state: State, tool: str) -> bool:
    """`banking_possible_cb_*` — point cost plus the regime / law gates."""
    if tool not in economy_tools(cfg.economy) or tool in state.tools:
        return False
    if cfg.economy != "market":
        return intervention_points(cfg, state) >= TOOL_COST[tool]
    if intervention_points(cfg, state) < TOOL_COST[tool]:
        return False
    if cfg.simplified and tool in {"restrict_inflows", "sterilize_inflows"}:
        return False
    if tool in {"foreign_borrowing_limits", "fx_surrender", "emergency_import_financing"}:
        # The FX index, export reliance and spendable treasury are outside this model.
        return False
    # banking_external_rate_moves_money: gold flows, or a floating currency with
    # a dial. Commodity money has a dial and nothing for the tool to act on.
    if tool == "restrict_inflows" and not (
            has_gold_flows(cfg, state) or (has_dial(cfg, state) and not is_metallic(cfg))):
        return False
    # The script's floating Sterilization slows the FX index, which this model
    # holds at par, so only the gold version is selected here (2026-11-14).
    if tool == "sterilize_inflows" and not has_gold_flows(cfg, state):
        return False
    if tool == "omo":
        # needs unbacked money (fiat / digital) AND the rate at its floor
        if not CURRENCY_LAW_MODIFIERS[cfg.currency].get("country_can_create_unbacked_money_bool"):
            return False
        lo, _ = target_bounds(cfg, state, state.world_rate)
        if state.policy_rate > lo + 0.01:
            return False
    if tool in DC_SECTORS and dc_slots_free(cfg, state) <= 0:
        return False
    if tool == "bank_holiday":
        if phase_of(state.finance_cycle_value) not in (PANIC, DOWNTURN):
            return False
        if state.holiday_cooldown > 0:
            return False
    if tool == "eliq" and TUNE.get("eliq_bounds") != "off":
        # banking_possible_cb_emergency_liquidity_program's phase gate (§25)
        if phase_of(state.finance_cycle_value) not in (PANIC, DOWNTURN):
            return False
    if tool == "bail_in" and "asset_relief" in state.tools:
        return False
    if tool == "asset_relief" and "bail_in" in state.tools:
        return False
    return True


def on_tool_enabled(state: State, tool: str) -> None:
    """The one-shot parts of a `banking_effect_cb_*` beyond its modifier."""
    if tool == "bank_holiday":
        state.tool_timers[tool] = BANK_HOLIDAY_MONTHS
        state.holiday_cooldown = BANK_HOLIDAY_COOLDOWN_MONTHS
        if TUNE.get("holiday") == "old":
            if state.finance_cycle_momentum < 0:
                state.finance_cycle_momentum *= 0.5
        else:
            state.finance_cycle_momentum = max(0.0, state.finance_cycle_momentum)
            state.holiday_reopening = True
    elif tool == "eliq":
        # The announcement, once per crisis (§25). Unclamped, as in script: the
        # next advance_variables clamps both before the crash check reads them.
        if TUNE.get("eliq_oneshot") == "off":
            return
        if TUNE.get("eliq_bounds") == "off" or not state.eliq_announced:
            state.eliq_announced = True
            state.finance_cycle_value += ELIQ_ANNOUNCEMENT_CYCLE
            state.bubble_pressure += ELIQ_ANNOUNCEMENT_BUBBLE


def eliq_wind_down(cfg: Config, state: State) -> None:
    """banking_cycle_eliq_wind_down (§25).

    While the program or its announcement is outstanding, count the months the
    cycle holds at stable or above; any month below restarts the count. At
    banking_eliq_wind_down_months an open program closes itself and the
    announcement can land again. A held tool (--hold-tools) is fixed from
    outside, so it stays, as prune_overdrawn_tools leaves it.
    """
    if TUNE.get("eliq_bounds") == "off":
        return
    if not (state.eliq_announced or "eliq" in state.tools):
        return
    if state.finance_cycle_value >= 40:
        state.eliq_recovery_months += 1
    else:
        state.eliq_recovery_months = 0
    if state.eliq_recovery_months >= tuned("eliq_wind_down", ELIQ_WIND_DOWN_MONTHS):
        if "eliq" in state.tools and "eliq" not in cfg.hold_tools:
            state.tools.discard("eliq")
            state.eliq_wind_downs += 1
            state.overdraft_wait = True  # banking_overdraft_wait_a_pulse
        state.eliq_announced = False
        state.eliq_recovery_months = 0


def player_opens_eliq(cfg: Config, state: State) -> None:
    """--player-eliq (§25): opens the program whenever it can and never closes it."""
    if tool_possible(cfg, state, "eliq"):
        state.tools.add("eliq")
        state.tool_usage["eliq"] += 1
        on_tool_enabled(state, "eliq")


def disable_scores(cfg: Config, state: State) -> dict[str, float]:
    """The `cb_disable_*` ai_chance blocks — the AI's path back off a tool.

    These compete in the same pool as the enable buttons, which is what keeps the
    AI from parking a permanent prudential stack on the journal entry.
    """
    if cfg.economy != "market":
        return alternate_scores(cfg, state, disable=True)
    p = phase_of(state.finance_cycle_value)
    m = state.finance_cycle_momentum
    risk_rising = m >= 3
    risk_falling = m <= -3
    bubble_high = state.finance_cycle_value >= 90 or (
        state.finance_cycle_value >= 75 and m >= 3
    )
    recession = p in (PANIC, DOWNTURN)
    s: dict[str, float] = {}

    v = 0.0
    v += 10 if p == EXPANSION else 0
    v += 25 if p == BOOM else 0
    v += 55 if p == FRENZY else 0
    v += 30 if bubble_high else 0
    v += 35 if state.stance_band >= 4 else 0
    v += 40 if state.inflation >= K.sv("te_mon_band_edge_elevated") else 0
    s["omo"] = v

    v = 0.0
    v += 75 if recession else 0
    v += 55 if p == DOWNTURN else 0
    v += 45 if p == PANIC else 0
    v += 35 if p == STAGNATION else 0
    v += 15 if (p == STABLE and not risk_rising) else 0
    s["buffer"] = v

    v = 0.0
    v += 15 if p == STABLE else 0
    v += 30 if p == EXPANSION else 0
    v += 45 if p == BOOM else 0
    v += 55 if p == FRENZY else 0
    v += 20 if ("eliq" in state.tools and p != PANIC) else 0
    s["deposit"] = v

    v = 0.0
    v += 35 if p == PANIC else 0
    v += 25 if p == DOWNTURN else 0
    v += 30 if p == FRENZY else 0
    v += 20 if (p == STABLE and not risk_rising) else 0
    v += 15 if p == BOOM else 0
    s["moral_suasion"] = v

    v = 0.0
    v += 75 if recession else 0
    v += 55 if p == DOWNTURN else 0
    v += 40 if p == PANIC else 0
    v += 30 if p == STAGNATION else 0
    v += 20 if (p == STABLE and not risk_rising) else 0
    s["margin"] = v

    v = 0.0
    v += 45 if p == PANIC else 0
    if TUNE.get("ai_directed_off") != "off":
        # lift it once the recovery it was bought for has arrived (F11,
        # 2026-09-22); `--tune ai_directed_off=off` restores the old weights
        # +20 on stable / expansion since 2026-09-30 (audit §14, F19): the cheaper
        # sectors are enabled at budgets they were not, so the AI lifts them sooner.
        # `--tune dc_lift_boost=0` restores the 20 / 30 of §7.
        boost = tuned("dc_lift_boost", 20.0)
        v += 20 + boost if (p == STABLE and not risk_falling) else 0
        v += 30 + boost if p == EXPANSION else 0
    else:
        v += 10 if p == EXPANSION else 0
    v += 35 if p == BOOM else 0
    v += 55 if p == FRENZY else 0
    v += 20 if "eliq" in state.tools else 0
    s["directed"] = v

    v = 0.0
    v += 15 if p == STABLE else 0
    v += 15 if p == EXPANSION else 0
    v += 35 if p == BOOM else 0
    v += 55 if p == FRENZY else 0
    v += 20 if bubble_high else 0
    s["export_credit"] = v

    if cfg.simplified:
        v = 0.0
        v += 20 if p == STABLE else 0
        v += 35 if p == EXPANSION else 0
        v += 45 if p == BOOM else 0
        v += 55 if p == FRENZY else 0
        v += 15 if (state.scaled_debt <= 0.6 and p != PANIC) else 0
    else:
        # Out of the external crisis: +40, plus +10 per peacetime year held
        # (te_mon_controls_fatigue_steps, capped at 5).
        v = 0.0
        if not in_external_crisis(cfg, state):
            v += 40.0 + 10 * min(5, state.capctl_peace_months // 12)
        v += 10 if p == BOOM else 0
        v += 20 if p == FRENZY else 0
    s["capital_controls"] = v

    v = 0.0
    v += 25 if p == STABLE else 0
    v += 45 if p == EXPANSION else 0
    v += 60 if p == BOOM else 0
    v += 70 if p == FRENZY else 0
    v += 20 if (m > -4 and p != PANIC) else 0
    s["eliq"] = v

    v = 0.0
    v += 20 if p == STABLE else 0
    v += 30 if p == EXPANSION else 0
    v += 45 if p == BOOM else 0
    v += 60 if p == FRENZY else 0
    v += 15 if cfg.gold_reserves < 0.01 else 0
    s["asset_relief"] = v

    # the four new directed-credit sectors lift exactly as Infrastructure does
    for t in DC_NEW_SECTORS:
        s[t] = s["directed"]

    # reserve requirements: the buffer's
    s["reserve_requirements"] = s["buffer"]

    # bank holiday: usually left to run out; reopened early once recovered
    v = 0.0
    v += 30 if p == STABLE else 0
    v += 50 if p == EXPANSION else 0
    v += 60 if p == BOOM else 0
    v += 60 if p == FRENZY else 0
    s["bank_holiday"] = v

    # bail-in: asset relief's, without its fiscal term
    v = 0.0
    v += 20 if p == STABLE else 0
    v += 30 if p == EXPANSION else 0
    v += 45 if p == BOOM else 0
    v += 60 if p == FRENZY else 0
    s["bail_in"] = v

    external_scores = tool_scores(cfg, state)
    for tool in ("restrict_inflows", "sterilize_inflows"):
        s[tool] = 60 if external_scores[tool] == 0 else 0

    # The banking_ai_hold_cb_* gates (2026-10-05, §18): no lift while the reason
    # the tool was bought still holds. `--tune ai_hold=off` restores the
    # ungated weights.
    if TUNE.get("ai_hold") != "off":
        for tool, held in ai_holds(cfg, state).items():
            if held:
                s[tool] = 0.0
    return s


def ai_holds(cfg: Config, state: State) -> dict[str, bool]:
    """banking_ai_hold_cb_* in banking_policy_triggers.txt: every market tool
    but moral suasion, which costs nothing to switch on or off."""
    if cfg.economy != "market":
        read = alternate_read(cfg, state)
        return {tool: RULES.check(RULES.triggers["banking_ai_hold_" + button], read)
                for tool, button in ALT_TOOL_BUTTONS.items()
                if tool in economy_tools(cfg.economy) and "banking_ai_hold_" + button in RULES.triggers}
    v = state.finance_cycle_value
    p = phase_of(v)
    m = state.finance_cycle_momentum
    recession = p in (PANIC, DOWNTURN)
    risk_rising = m >= 3
    risk_falling = m <= -3
    bubble_high = v >= 90 or (v >= 75 and m >= 3)
    lean = not recession and (v >= 60 or risk_rising or (p == STABLE and m > 0))
    slump = v < 40 or (p == STABLE and m < 0)
    omo_core = (
        p in (PANIC, DOWNTURN, STAGNATION) or risk_falling
        or state.inflation < K.sv("te_mon_band_edge_deflation")
    )
    # cb_disable_open_market_ops lifts it on a tight stance whatever the hold
    omo = (
        omo_core and p != FRENZY and not bubble_high
        and state.inflation < K.sv("te_mon_band_edge_elevated")
        and state.stance_band < 4
    )
    ec_core = p in (PANIC, DOWNTURN, STAGNATION) or risk_falling
    if cfg.simplified:
        cc = p in (PANIC, DOWNTURN) or risk_falling
    else:
        cc = in_external_crisis(cfg, state)
    dc = p != PANIC and slump
    h = {
        "omo": omo,
        "buffer": lean,
        "reserve_requirements": lean,
        "margin": lean,
        "deposit": recession,
        "eliq": recession,
        "bank_holiday": recession,
        "directed": dc,
        "export_credit": p != FRENZY and not bubble_high and (ec_core or slump),
        "asset_relief": slump,
        "bail_in": slump,
        "capital_controls": cc,
    }
    for t in DC_NEW_SECTORS:
        h[t] = dc
    return h


# A re-buy this soon after the AI lifted the same tool counts as a flip-flop.
FLIP_WINDOW_MONTHS = 12


def consider_tools(cfg: Config, state: State, rng: random.Random, month: int = 0) -> None:
    """One button click a month at most, weighted by `ai_chance`.

    The engine offers every `visible` + `possible` scripted button on the entry
    and weights them by `ai_chance`; enable and disable buttons for the same tool
    are separate buttons in the same pool. `cfg.no_click_weight` stands in for the
    engine's own click cadence, which script does not state — it is the largest
    single assumption on the intervention arms. `--no-click-weight` varies it.
    """
    pool: list[tuple[str, str, float]] = []
    for tool, v in tool_scores(cfg, state).items():
        if tool in cfg.excluded_tools:
            continue
        if v > 0 and tool_possible(cfg, state, tool):
            pool.append(("on", tool, v))
    if cfg.economy == "command" and cfg.pool:
        read = alternate_read(cfg, state)
        for button in TRANSFER_BUTTONS:
            if button in cfg.excluded_tools:
                continue
            score = RULES.evaluate(script_field(RULES.buttons[button], "ai_chance"), read)
            possible = RULES.check(RULES.triggers["banking_possible_" + button], read)
            if score > 0 and possible:
                pool.append(("transfer", button, score))
    for tool, v in disable_scores(cfg, state).items():
        if v > 0 and tool in state.tools:
            pool.append(("off", tool, v))
    if not pool:
        return
    total = sum(v for _, _, v in pool) + cfg.no_click_weight
    roll = rng.random() * total
    acc = 0.0
    for action, tool, v in pool:
        acc += v
        if roll < acc:
            if action == "transfer":
                transfer_pool(cfg, state, tool)
            elif action == "on":
                state.tools.add(tool)
                state.tool_usage[tool] += 1
                if tool in state.last_lift and month - state.last_lift[tool] <= FLIP_WINDOW_MONTHS:
                    state.tool_flips[tool] += 1
                on_tool_enabled(state, tool)
            else:
                if tool_scores(cfg, state).get(tool, 0.0) > 0:
                    state.tool_wanted_lifts[tool] += 1
                if tool == "bank_holiday":
                    state.holiday_reopening = False  # reopened early: no bounce
                state.tools.discard(tool)
                state.tool_lifts[tool] += 1
                state.last_lift[tool] = month
            return


# banking_crash_check_overdrawn_interventions' chain after the crash interventions, by
# economy: the tool lifted first comes first. The five External & Currency tools, then
# (since 2026-11-14, when the script's chain was extended to them) the standing tools,
# cheapest first. Until then the script stopped at the external tools and this port shed
# the rest in an order of its own. The Bank Holiday is not in the chain: it runs out its
# ninety days. test_banking_overdraft_shed.py holds each list to the script's order.
OVERDRAFT_SHED_ORDER = {
    "market": (
        "emergency_import_financing", "sterilize_inflows", "fx_surrender",
        "restrict_inflows", "foreign_borrowing_limits",
        "moral_suasion", "dc_elec",
        "export_credit", "dc_agri", "capital_controls", "reserve_requirements", "margin", "buffer",
        "directed", "dc_arms", "bail_in",
        "dc_heavy", "omo", "deposit", "eliq",
        "asset_relief",
    ),
    "command": (
        "ce_coordination",
        "ce_target_cut", "ce_stockpile", "ce_consolidation",
        "ce_plan_revision", "ce_allocation", "ce_admin_campaign",
        "ce_distribution",
    ),
    "coop": (
        "cw_solidarity", "cw_directive",
        "cw_dividend", "cw_ceiling",
        "cw_credit", "cw_buyout",
        "cw_mutual_aid", "cw_capital_plan",
    ),
}


def prune_overdrawn_tools(cfg: Config, state: State) -> None:
    """banking_crash_check_overdrawn_interventions, for the dashboard tools.

    Not in a month where an earlier step of the pulse lifted a tool: in the game the
    chain still reads the budget the pulse opened with, so the script has it clear the
    mark and wait for the next month's true sum (review of PR #1810, finding B). The
    only such step modelled here is the Emergency Liquidity wind-down; the script's
    other two, the Outflow Controls cleanup and the directed-credit cap, follow a law
    change, and a run's laws are fixed. The AI's own switches and a timer running out
    are separate effects in the game and mark nothing.
    """
    if state.overdraft_wait:
        state.overdraft_wait = False
        return
    if intervention_points(cfg, state) < 0:
        # Before 2026-12-18 the crash responses held points and were shed first, family
        # interventions, then the per-law base options. They hold none now.
        if TUNE.get("crash_tools") == "off":
            for name in ("banking_crash_intervention_capital_controls",
                         "banking_crash_intervention_swap_lines",
                         "banking_crash_intervention_discount_window",
                         "banking_crash_intervention_keynesian_stimulus"):
                if name in state.timed:
                    del state.timed[name]
                    return
            for name in list(state.timed):
                del state.timed[name]
                return
        for tool in OVERDRAFT_SHED_ORDER[cfg.economy]:
            if tool in state.tools and tool not in cfg.hold_tools:
                state.tools.discard(tool)
                break


# ─────────────────────────────────────────────────────────────────────────────
# Exogenous game state
# ─────────────────────────────────────────────────────────────────────────────


def advance_exogenous(cfg: Config, state: State, rng: random.Random, month: int) -> None:
    # war, as a two-state Markov chain
    if state.at_war:
        if rng.random() < cfg.war_end_p:
            state.at_war = False
    elif rng.random() < cfg.war_start_p:
        state.at_war = True

    # deficit as % of GDP, AR(1)
    target = cfg.deficit_mean * (3.0 if state.at_war else 1.0)
    state.deficit_pct += (target - state.deficit_pct) * 0.08
    state.deficit_pct += rng.gauss(0, cfg.deficit_sd * 0.25)
    state.deficit_pct = max(-4.0, min(20.0, state.deficit_pct))

    # debt integrates the deficit
    state.scaled_debt += state.deficit_pct / 100.0 / 12.0 * 2.0
    state.scaled_debt = max(0.0, min(1.5, state.scaled_debt))

    # the yearly GDP-growth snapshot -> te_mon_growth_term
    if month % 12 == 0:
        drift = 0.0
        if cfg.growth_feedback:
            # `--tune growth_fb_scale=N` (§24): the invented coefficient, as a
            # sensitivity arm for an economy whose slumps cut growth harder.
            drift = (state.finance_cycle_value - 50) / 50.0 * tuned("growth_fb_scale", 1.5)
        state.growth += (cfg.growth_mean + drift - state.growth) * 0.4
        state.growth += rng.gauss(0, cfg.growth_sd)
        state.growth_term = max(-1.5, min(1.5, 0.25 * (state.growth - 2.0)))
    state.gdp *= (1 + state.growth / 100.0) ** (1 / 12)

    # goods prices, an AR(1) log walk feeding cost-push
    state.basket_index *= math.exp(rng.gauss(0, 0.012 / math.sqrt(12)))

    # the optional aggregate stand-in for banking_cycle_events.txt: a third as
    # often with twice the bubble since 2026-12-24 (study §31)
    if cfg.event_channel and rng.random() < 1 / 54.0:
        state.bubble_pressure = max(0.0, min(100.0, state.bubble_pressure + rng.gauss(4, 12)))
        state.finance_cycle_momentum += rng.gauss(0, 1.0)


# ─────────────────────────────────────────────────────────────────────────────
# A run
# ─────────────────────────────────────────────────────────────────────────────


def run_once(cfg: Config, seed: int) -> State:
    rng = random.Random(seed)
    state = State(economy=cfg.economy, gdp=cfg.gdp0, growth=cfg.growth_mean, deficit_pct=cfg.deficit_mean)
    if cfg.economy != "market":
        for attr in ("tool_usage", "tool_lifts", "tool_flips", "tool_wanted_lifts"):
            setattr(state, attr, {t: 0 for t in economy_tools(cfg.economy)})
    state.tools = set(cfg.hold_tools)
    for tool in cfg.hold_tools:
        on_tool_enabled(state, tool)
    state.treasury_balance = cfg.gold_reserves * cfg.gdp0 / cfg.pool_weekly_income
    state.policy_rate = era_base(0)
    state.policy_rate_target = round(era_base(0))
    state.commodity_centre = round(era_base(0))
    state.inflation_expected = 0.0 if is_metallic(cfg) else 2.0

    months = cfg.years * 12
    last_crash = -10_000
    for month in range(months):
        year_index = month // 12
        advance_exogenous(cfg, state, rng, month)
        imports_before = len(state.imported_crashes) + len(state.imported_scares)
        value_before = state.finance_cycle_value
        crashes_before = len(state.crashes)
        rate_before = state.policy_rate
        core_before = state.inflation_core

        if cfg.pulse_order == "monetary_first":
            monetary_update(cfg, state, rng, year_index)
            cycle_pulse(cfg, state, rng, month)
        else:
            cycle_pulse(cfg, state, rng, month)
            monetary_update(cfg, state, rng, year_index)

        crashed = len(state.crashes) > crashes_before
        if crashed:
            last_crash = month
        elif (value_before >= 25 > state.finance_cycle_value and month - last_crash > 12
              and len(state.imported_crashes) + len(state.imported_scares) == imports_before):
            state.policy_downturns += 1
        if has_gold_flows(cfg, state):
            for definition in SLUMP_DEFINITIONS:
                if slump_condition(state, definition):
                    state.slump_def_months[definition] = state.slump_def_months.get(definition, 0) + 1
        gap = clamped_gap(state)
        state.gap_series.append(gap)
        if gap >= 3 and state.finance_cycle_value < 40:
            state.tight_slump_months += 1
        if state.finance_cycle_value < 25:
            if state.policy_rate > rate_before + 0.01:
                state.recession_hike_months += 1
            state.recession_core_change += state.inflation_core - core_before

        if cfg.pool:
            advance_pool(cfg, state)
        if state.pending_recovery is not None and state.finance_cycle_value >= 40:
            state.recovery_months.append(month - state.pending_recovery)
            state.pending_recovery = None
        state.phase_months[phase_of(state.finance_cycle_value)] += 1
        state.value_series.append(state.finance_cycle_value)
        state.bubble_series.append(state.bubble_pressure)
        state.inflation_series.append(state.inflation)
        state.rate_series.append(state.policy_rate)
        if state.tools:
            state.tool_months += 1
        state.tool_slot_months += len(state.tools)
        for key in PAYOFF_KEYS:
            state.payoff[key] += modifier_sum(state, key)
        state.band_months[state.inflation_band_applied] += 1
        if "capital_controls" in state.tools and not state.at_war:
            state.capctl_peace_months += 1
        elif "capital_controls" not in state.tools:
            state.capctl_peace_months = max(0, state.capctl_peace_months - 3)
        if state.dollarised:
            state.months_dollarised += 1
        lo, hi = target_bounds(cfg, state, state.world_rate)
        if has_dial(cfg, state):
            if state.policy_rate <= lo + 0.01:
                state.months_at_floor += 1
            if state.policy_rate >= hi - 0.01:
                state.months_at_ceiling += 1

    for m, _, _ in state.crashes:
        after = state.gap_series[m + 1 : m + 13]
        if after:
            state.post_crash_gaps.append(statistics.mean(after))
    return state


def extension_summary(cfg: Config, states: list[State]) -> dict:
    """Opt-in fields only: historical market JSON and printed tables stay identical."""
    out = {}
    if cfg.economy != "market" or cfg.pool or cfg.hold_tools or cfg.imported_crash_years:
        out["economy"] = cfg.economy
        out["hold_tools"] = list(cfg.hold_tools)
    if cfg.regulator:
        out["regulator"] = {
            "posture": cfg.regulator,
            "budget": cfg.reg_budget,
            "paid_switch_ons_per_century": statistics.mean(s.reg_paid / cfg.years * 100 for s in states),
            "blocked_months_per_century": statistics.mean(
                s.reg_blocked_months / cfg.years * 100 for s in states),
        }
    if cfg.imported_crash_years:
        out["imported_crash_years"] = cfg.imported_crash_years
        out["silenced_scares_per_century"] = sum(s.silenced_scares for s in states) / len(states) / cfg.years * 100
        for attr in ("imported_crashes", "imported_scares"):
            events = [event for state in states for event in getattr(state, attr)]
            out[attr] = {
                "per_century": len(events) / len(states) / cfg.years * 100,
                "value_drop_mean": statistics.mean(e.value_drop for e in events) if events else 0.0,
                "momentum_drop_mean": statistics.mean(e.momentum_drop for e in events) if events else 0.0,
                "already_below_tier_share": (
                    sum(e.prior_value < e.tier_value for e in events) / len(events)
                    if events and attr == "imported_crashes" else None
                ),
            }
    if cfg.pool:
        out["pool"] = {
            "spend_cap": cfg.pool_spend_cap,
            "weekly_income": cfg.pool_weekly_income,
            "peak_median": statistics.median(s.pool_peak / 24 for s in states),
            "trough_median": statistics.median(s.pool_trough / 24 for s in states),
            "months_above_1_5_pct": statistics.mean(
                s.pool_months_above_settled / (cfg.years * 12) * 100 for s in states),
            "treasury_final_mean": statistics.mean(s.treasury_balance for s in states),
            "transfer_counts_mean": {t: statistics.mean(s.pool_transfer_counts[t] for s in states)
                                     for t in TRANSFER_BUTTONS},
        }
    return out


def print_extensions(rows: list[dict], args) -> None:
    if args.economy != "market" or args.hold_tools:
        print(f"\nEconomy: {args.economy}; held tools: {args.hold_tools or 'none (AI selection)'}")
    if args.player_eliq:
        print("\nA player opens the Emergency Liquidity Program whenever it can and never closes it (§25).")
    if args.imported_crash_years:
        print(f"\nImported arrivals: mean {args.imported_crash_years:g} years; origin counts above exclude imports")
        print(f"{'cell':<32} {'crash/100y':>10} {'scare/100y':>10} {'held/100y':>10} {'under%':>7} {'crash dV':>9} {'dM':>7} {'scare dV':>9} {'dM':>7}")
        for row in rows:
            crash, scare = row["imported_crashes"], row["imported_scares"]
            print(f"{row['label']:<32} {crash['per_century']:10.2f} {scare['per_century']:10.2f} "
                  f"{row['silenced_scares_per_century']:10.2f} "
                  f"{100 * (crash['already_below_tier_share'] or 0):7.1f} "
                  f"{crash['value_drop_mean']:9.2f} {crash['momentum_drop_mean']:7.2f} "
                  f"{scare['value_drop_mean']:9.2f} {scare['momentum_drop_mean']:7.2f}")
        print("under% = imported crashes arriving below their tier ceiling; dV/dM = mean drops; "
              "held = scares inside the two-year cooldown (not shown, no effect)")
    if args.pool:
        print("\nToy pool: peak/trough relative to settled balance (24 weeks of baseline income)")
        print(f"{'cell':<32} {'peak':>7} {'trough':>7} {'>1.5%':>7} {'treasury':>10} {'inject':>7} {'withdraw':>8}")
        for row in rows:
            pool = row["pool"]
            print(f"{row['label']:<32} {pool['peak_median']:7.2f} {pool['trough_median']:7.2f} "
                  f"{pool['months_above_1_5_pct']:7.2f} {pool['treasury_final_mean']:10.1f} "
                  f"{pool['transfer_counts_mean']['ce_invest_pool_inject']:7.1f} "
                  f"{pool['transfer_counts_mean']['ce_invest_pool_withdraw']:8.1f}")
        print("treasury = final balance in units of baseline weekly income; transfers = clicks per run")


def summarise(cfg: Config, states: list[State]) -> dict:
    months = cfg.years * 12
    per_century = [len(s.crashes) / cfg.years * 100 for s in states]
    severities = [sev for s in states for _, sev, _ in s.crashes]
    resets = [r for s in states for _, _, r in s.crashes]
    gaps: list[float] = []
    for s in states:
        ms = [m for m, _, _ in s.crashes]
        gaps += [(b - a) / 12.0 for a, b in zip(ms, ms[1:])]
    occupancy = {
        p: statistics.mean(s.phase_months[p] / months * 100 for s in states) for p in PHASES
    }
    recession_share = occupancy[PANIC] + occupancy[DOWNTURN]

    def flat(attr: str) -> list[float]:
        return [x for s in states for x in getattr(s, attr)]

    infl = flat("inflation_series")
    bubble = flat("bubble_series")
    rate = flat("rate_series")
    peak_rates = [max(s.rate_series) for s in states]
    post_crash = flat("post_crash_gaps")

    # longest run below the stable band, a proxy for depression length
    worst = []
    for s in states:
        run = best = 0
        for v in s.value_series:
            run = run + 1 if v < 40 else 0
            best = max(best, run)
        worst.append(best)

    return {
        **extension_summary(cfg, states),
        "label": cfg.label(),
        "currency": cfg.currency,
        "mode": cfg.mode,
        "points": cfg.points,
        "crashes_per_century_mean": statistics.mean(per_century),
        "crashes_per_century_p10": percentile(per_century, 10),
        "crashes_per_century_p90": percentile(per_century, 90),
        "years_between_crashes_median": statistics.median(gaps) if gaps else float("nan"),
        "crash_severity_mean": statistics.mean(severities) if severities else 0.0,
        "crash_severity_p90": percentile(severities, 90) if severities else 0.0,
        # What the crash actually DID: the cycle value it reset to. 5 and 10 are
        # the panic band, 20 is downturn, 30 stagnation, 40 the bottom of stable.
        "depression_share": (
            sum(1 for r in resets if r <= 10) / len(resets) if resets else 0.0
        ),
        "mild_crash_share": (
            sum(1 for r in resets if r >= 30) / len(resets) if resets else 0.0
        ),
        "reset_mean": statistics.mean(resets) if resets else float("nan"),
        "phase_occupancy": occupancy,
        "recession_share": recession_share,
        "frenzy_share": occupancy[FRENZY],
        "recovery_months_median": (
            statistics.median([m for s in states for m in s.recovery_months])
            if any(s.recovery_months for s in states)
            else float("nan")
        ),
        "longest_slump_months_median": statistics.median(worst),
        "longest_slump_months_p90": percentile(worst, 90),
        "cycle_value_mean": statistics.mean(flat("value_series")),
        "cycle_value_sd": statistics.pstdev(flat("value_series")),
        "bubble_mean": statistics.mean(bubble),
        "bubble_p90": percentile(bubble, 90),
        "inflation_mean": statistics.mean(infl),
        "inflation_sd": statistics.pstdev(infl),
        "inflation_outside_band": sum(1 for x in infl if x < -1 or x > 3) / len(infl) * 100,
        "policy_rate_mean": statistics.mean(rate),
        # The delegated bank's overshoot (audit §12). peak = each run's highest
        # policy rate in the century; tight-slump = months at a stance of +3 or
        # tighter with the cycle below 40; policy downturns = entries below 25
        # with no crash in the twelve months before; post-crash stance = mean
        # clamped gap over the year after a crash (positive = still tight).
        "peak_rate_median": statistics.median(peak_rates),
        "peak_rate_p90": percentile(peak_rates, 90),
        "rate_ge10_pct": sum(1 for x in rate if x >= 10) / len(rate) * 100,
        "tight_slump_pct": statistics.mean(s.tight_slump_months / months * 100 for s in states),
        "policy_downturns_per_century": statistics.mean(
            s.policy_downturns / cfg.years * 100 for s in states
        ),
        "post_crash_stance_mean": statistics.mean(post_crash) if post_crash else float("nan"),
        # §16: pooled over every recession month of every run. hike = % of them
        # with the policy rate rising; core = core inflation's mean change over
        # them, annualised (pp a year; negative = prices decelerating).
        "recession_hike_pct": (
            sum(s.recession_hike_months for s in states)
            / max(1, sum(s.phase_months[PANIC] + s.phase_months[DOWNTURN] for s in states))
            * 100
        ),
        "recession_core_pp_a_year": (
            sum(s.recession_core_change for s in states)
            / max(1, sum(s.phase_months[PANIC] + s.phase_months[DOWNTURN] for s in states))
            * 12
        ),
        "months_at_floor_pct": statistics.mean(s.months_at_floor / months * 100 for s in states),
        "months_at_ceiling_pct": statistics.mean(
            s.months_at_ceiling / months * 100 for s in states
        ),
        "tool_months_pct": statistics.mean(s.tool_months / months * 100 for s in states),
        "tool_slots_mean": statistics.mean(s.tool_slot_months / months for s in states),
        "currency_reforms_per_century": statistics.mean(
            s.currency_reforms / cfg.years * 100 for s in states
        ),
        "dollarised_pct": statistics.mean(s.months_dollarised / months * 100 for s in states),
        "tool_usage": {
            t: statistics.mean(s.tool_usage[t] for s in states) for t in economy_tools(cfg.economy)
        },
        # Tools a crash response switched on (2026-12-18), per century
        "crash_tool_enactments_per_century": {
            t: statistics.mean(s.crash_tool_enactments[t] / cfg.years * 100 for s in states)
            for t in ("deposit", "directed", "eliq", "omo", "capital_controls")
        },
        # §25: the Emergency Liquidity Program closing itself, per century
        "eliq_wind_downs_per_century": statistics.mean(
            s.eliq_wind_downs / cfg.years * 100 for s in states
        ),
        # §18: per century, all tools and per tool
        "lifts_per_century": statistics.mean(
            sum(s.tool_lifts.values()) / cfg.years * 100 for s in states
        ),
        "flips_per_century": statistics.mean(
            sum(s.tool_flips.values()) / cfg.years * 100 for s in states
        ),
        "wanted_lifts_per_century": statistics.mean(
            sum(s.tool_wanted_lifts.values()) / cfg.years * 100 for s in states
        ),
        "tool_wanted_lifts": {
            t: statistics.mean(s.tool_wanted_lifts[t] / cfg.years * 100 for s in states)
            for t in economy_tools(cfg.economy)
        },
        "tool_lifts": {
            t: statistics.mean(s.tool_lifts[t] / cfg.years * 100 for s in states)
            for t in economy_tools(cfg.economy)
        },
        "tool_flips": {
            t: statistics.mean(s.tool_flips[t] / cfg.years * 100 for s in states)
            for t in economy_tools(cfg.economy)
        },
        # Time-weighted means of the economic modifier fields, i.e. what the
        # cycle did to the economy on average over the century.
        "payoff": {
            k: statistics.mean(s.payoff[k] / months for s in states) for k in PAYOFF_KEYS
        },
        "band_occupancy": {
            b: statistics.mean(s.band_months[b] / months * 100 for s in states)
            for b in range(0, 8)
        },
    }


def percentile(xs: list[float], q: float) -> float:
    if not xs:
        return float("nan")
    ys = sorted(xs)
    k = (len(ys) - 1) * q / 100.0
    lo, hi = math.floor(k), math.ceil(k)
    if lo == hi:
        return ys[int(k)]
    return ys[lo] * (hi - k) + ys[hi] * (k - lo)


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────


def valid_cells(only: str | None) -> list[tuple[str, str]]:
    """(currency, mode) pairs that are not duplicates of another cell.

    Peg defence is a gold-standard mandate only — `te_monetary_update_target`
    rewrites mandate 3 to price stability off gold, so those three cells would be
    byte-identical to the price-stability ones and are dropped.
    """
    cells = []
    for currency in CURRENCY_LAWS:
        if only and currency != only:
            continue
        for mode in MODES:
            if mode == MODE_PEG and currency != "gold":
                continue
            cells.append((currency, mode))
    return cells


def self_test() -> int:
    """Check the monetary port against `events/te_debug_monetary_events.txt`.

    That file's .5-.7 header carries the numbers a live game should show, which
    is the only oracle in the repo for the monetary half of this simulation.
    Sequence 1 is the fixed point; sequence 3 states the instability threshold.
    """
    failures = 0

    def check(name: str, got: float, want: float, tol: float) -> None:
        nonlocal failures
        ok = abs(got - want) <= tol
        failures += 0 if ok else 1
        print(f"  [{'ok ' if ok else 'FAIL'}] {name}: {got:.3f} (want {want:.3f} +-{tol})")

    # --- SEQUENCE 1: fiat + national bank, not independent, delegation off,
    # target 5, pi = core = expected = 2, r* = 3. The header says the tuple
    # (policy, pi, expected, gap) = (5, 2.00, 2.00, 0.00) reproduces for ever.
    print("sequence 1 - the fixed point (te_debug_monetary .5a/.7a/.6a)")
    cfg = Config(currency="fiat", mode=MODE_NOTHING, points=0,
                 fin_law="law_universal_banking_light_prudence")
    st = State(policy_rate=5.0, policy_rate_target=5.0, inflation=2.0,
               inflation_core=2.0, inflation_expected=2.0, neutral_rate=3.0)
    st.basket_seeded = True
    st.deficit_pct = 0.0
    rng = random.Random(0)
    for _ in range(12):  # twelve more months, as the header's .6 option a does
        # zero the walks each month: the header says "within a tenth or two"
        # precisely because they are redrawn, and the fixed point is the
        # no-noise case.
        st.neutral_walk = 0.0
        st.neutral_error = 0.0
        st.inflation_noise = 0.0
        st.growth_term = 0.0
        monetary_update(cfg, st, rng, 0)
    check("policy rate", st.policy_rate, 5.0, 0.01)
    check("headline inflation", st.inflation, 2.0, 0.05)
    check("expected inflation", st.inflation_expected, 2.0, 0.05)
    check("stance gap", st.stance_gap, 0.0, 0.05)

    # --- SEQUENCE 3: "no fixed point under a held real stance once P > 2.5 x c,
    # which on a manual target (c = 0.25) is P > 0.625 - a boom phase alone
    # (+0.8) clears it ... twenty years should be a slow climb, not a runaway."
    print("\nsequence 3 - a pinned manual target under boom pressure is unstable BY DESIGN")
    st = State(policy_rate=5.0, policy_rate_target=5.0, inflation=2.0,
               inflation_core=2.0, inflation_expected=2.0, neutral_rate=3.0,
               finance_cycle_value=80.0)  # boom: te_mon_phase_pressure = +0.8
    st.basket_seeded = True
    st.deficit_pct = 0.0
    for _ in range(240):  # twenty years
        st.neutral_walk = 0.0
        st.neutral_error = 0.0
        st.inflation_noise = 0.0
        st.growth_term = 0.0
        st.finance_cycle_value = 80.0
        monetary_update(cfg, st, rng, 0)
    print(f"  after 20 years of a held 5% target in a boom: headline {st.inflation:.1f}%")
    ok = 4.0 < st.inflation < 30.0
    failures += 0 if ok else 1
    print(f"  [{'ok ' if ok else 'FAIL'}] climbs, but is a slow climb rather than a "
          f"runaway inside 60 months (want 4 < pi < 30)")
    print("  [info] the header calls this EXPECTED: 'a pinned manual target under "
          "standing pressure is therefore EXPECTED to drift away'")

    print(f"\n{'all checks passed' if failures == 0 else str(failures) + ' CHECK(S) FAILED'}")
    return 1 if failures else 0


# ─────────────────────────────────────────────────────────────────────────────
# --rescue: can a player who maxes the leaning tools pull a boom back?
# ─────────────────────────────────────────────────────────────────────────────
#
# The century matrix answers "how often does it crash"; it cannot answer "once
# a boom starts, does the player have a chance", because the AI's click model
# decides when tools go on. This forks each simulated run at every month the
# cycle enters boom (crosses 75 from below) and replays the next `horizon`
# months twice on the same random stream:
#
#   passive  no tools; the mandate keeps steering the dial as it was
#   maxed    after `delay` months (the player noticing), the given tools are
#            switched on and held, and on a dial regime the player takes
#            control and sets the rate target to its ceiling (the rate still
#            drifts there at the law's speed, so the stance tightens gradually)
#
# An arm is "pulled back" if the cycle falls below 60 before any crash.

RESCUE_HORIZON = 48
RESCUE_BUCKETS = ((0, 20), (20, 40), (40, 60), (60, 101))


def _rescue_step(cfg: Config, state: State, rng: random.Random, month: int) -> bool:
    advance_exogenous(cfg, state, rng, month)
    crashed = cycle_pulse(cfg, state, rng, month)
    monetary_update(cfg, state, rng, month // 12)
    return bool(crashed)


def _rescue_arm(cfg: Config, state: State, rng: random.Random, month: int,
                tools: tuple[str, ...], delay: int) -> str:
    cfg = dataclasses.replace(cfg, ai_tools=False, points=int(sum(TOOL_COST[t] for t in tools)))
    state.tools = set()
    state.timed = {}
    state.tool_timers = {}
    for m in range(month, month + delay):
        if _rescue_step(cfg, state, rng, m):
            return "crash"
    month += delay
    if tools:
        state.tools = set(tools)
        if has_dial(cfg, state):
            cfg = dataclasses.replace(cfg, mode=MODE_NOTHING)  # Take Control
            state.policy_rate_target = target_bounds(cfg, state, state.world_rate)[1]
    for m in range(month, month + RESCUE_HORIZON):
        if _rescue_step(cfg, state, rng, m):
            return "crash"
        if state.finance_cycle_value < 60:
            return "pulled"
    return "neither"


def rescue_run(cfg: Config, seed: int, tools: tuple[str, ...], delay: int,
               entry: float = 75.0) -> list[tuple[float, str, str]]:
    """(bubble at entry, passive outcome, maxed outcome) per crossing of `entry`
    (75 = boom, 88 = frenzy)."""
    rng = random.Random(seed)
    cfg = dataclasses.replace(cfg, points=0)
    state = State(gdp=cfg.gdp0, growth=cfg.growth_mean, deficit_pct=cfg.deficit_mean)
    state.policy_rate = era_base(0)
    state.policy_rate_target = round(era_base(0))
    state.commodity_centre = round(era_base(0))
    state.inflation_expected = 0.0 if is_metallic(cfg) else 2.0
    out = []
    prev = state.finance_cycle_value
    for month in range(cfg.years * 12 - RESCUE_HORIZON - delay):
        _rescue_step(cfg, state, rng, month)
        v = state.finance_cycle_value
        if prev < entry <= v:
            fork_seed = seed * 7919 + month
            res = []
            for arm_tools in ((), tools):
                res.append(_rescue_arm(cfg, copy.deepcopy(state), random.Random(fork_seed),
                                       month + 1, arm_tools, delay))
            out.append((state.bubble_pressure, res[0], res[1]))
        prev = v
    return out


def _run_rescue_cell(job: tuple[Config, int, int, dict, tuple[str, ...], int, float]) -> dict:
    cfg, seed, runs, tune, tools, delay, entry = job
    TUNE.clear()
    TUNE.update(tune)
    base = seed + zlib.crc32(f"rescue/{cfg.currency}/{cfg.mode}".encode()) % 10_000
    entries = [e for i in range(runs) for e in rescue_run(cfg, base + i, tools, delay, entry)]

    def share(rows: list, arm: int) -> float | None:
        return 100.0 * sum(r[arm] == "pulled" for r in rows) / len(rows) if rows else None

    row = {"cell": f"{cfg.currency}/{cfg.mode}", "entries": len(entries),
           "passive": share(entries, 1), "maxed": share(entries, 2)}
    for lo, hi in RESCUE_BUCKETS:
        sub = [e for e in entries if lo <= e[0] < hi]
        row[f"maxed_b{lo}"] = share(sub, 2)
        row[f"n_b{lo}"] = len(sub)
    return row


def print_rescue(rows: list[dict], args, tools: tuple[str, ...]) -> None:
    cost = int(sum(TOOL_COST[t] for t in tools))
    what = "frenzy" if args.rescue_entry >= 88 else "boom" if args.rescue_entry >= 75 else f"cycle {args.rescue_entry:g}"
    print(f"Rescue — {args.runs} runs x {args.years} years per cell; at each {what} entry, "
          f"{'+'.join(tools)} ({cost} pt) plus the rate target at its ceiling, "
          f"switched on {args.rescue_delay} months in")
    print("share of boom entries pulled below 60 before any crash, %, by bubble at entry\n")
    head = f"{'cell':18s} {'entries':>7s} {'passive':>8s} {'maxed':>7s}"
    for lo, hi in RESCUE_BUCKETS:
        head += f" {f'b{lo}-{min(hi, 100)}':>9s}"
    print(head)
    print("-" * len(head))

    def f(x: float | None) -> str:
        return "      -" if x is None else f"{x:7.1f}"

    for r in rows:
        line = f"{r['cell']:18s} {r['entries']:7d} {f(r['passive']):>8s} {f(r['maxed'])}"
        for lo, _ in RESCUE_BUCKETS:
            line += f"  {f(r[f'maxed_b{lo}'])}"
        print(line)


# ─────────────────────────────────────────────────────────────────────────────
# --holiday: what a Bank Holiday does to the recovery (§19)
# ─────────────────────────────────────────────────────────────────────────────

HOLIDAY_HORIZON = 36  # months followed after each declaration


def holiday_fork_run(cfg: Config, seed: int, arms: list[tuple[str, dict | None]]) -> list[dict]:
    """Fork at every entry below cycle 25 (at most once in the holiday's
    five-year cooldown) and follow each arm for HOLIDAY_HORIZON months on the
    same random draws. An arm's tune is None for no holiday; otherwise the
    holiday is declared the month after the entry, with that tune in force.
    The AI clicks nothing, so no arm leans on the recovery it causes."""
    rng = random.Random(seed)
    base_tune = dict(TUNE)
    cfg = dataclasses.replace(cfg, points=int(TOOL_COST["bank_holiday"]), ai_tools=False)
    state = State(gdp=cfg.gdp0, growth=cfg.growth_mean, deficit_pct=cfg.deficit_mean)
    state.policy_rate = era_base(0)
    state.policy_rate_target = round(era_base(0))
    state.commodity_centre = round(era_base(0))
    state.inflation_expected = 0.0 if is_metallic(cfg) else 2.0
    out: list[dict] = []
    prev, cooldown = state.finance_cycle_value, 0
    for month in range(cfg.years * 12 - HOLIDAY_HORIZON):
        _rescue_step(cfg, state, rng, month)
        v = state.finance_cycle_value
        cooldown = max(0, cooldown - 1)
        if prev >= 25 > v and cooldown == 0:
            entry: dict = {}
            for name, tune in arms:
                arm_state = copy.deepcopy(state)
                arm_rng = random.Random(seed * 7919 + month)
                TUNE.clear()
                TUNE.update(base_tune)
                if tune is not None:
                    TUNE.update(tune)
                    arm_state.tools.add("bank_holiday")
                    on_tool_enabled(arm_state, "bank_holiday")
                path, crash = [], None
                for k in range(HOLIDAY_HORIZON):
                    if _rescue_step(cfg, arm_state, arm_rng, month + 1 + k) and crash is None:
                        crash = k
                    path.append(arm_state.finance_cycle_value)
                entry[name] = (path, crash)
            TUNE.clear()
            TUNE.update(base_tune)
            out.append(entry)
            cooldown = BANK_HOLIDAY_COOLDOWN_MONTHS
        prev = v
    return out


def holiday_arms(bounces: list[float]) -> list[tuple[str, dict | None]]:
    return [("none", None), ("old", {"holiday": "old"})] + [
        (f"bounce {b:g}", {"holiday_bounce": b}) for b in bounces
    ]


# §24: the slump drain on a gold peg. Each arm is a growth coupling crossed with
# a drain setting; every run ports te_peg.1 (resolved as Defend) so a crisis is
# counted once per 24-month cooldown rather than every month at zero.
PEG_SLUMP_GROWTH_ARMS = (
    ("exogenous", False, None),     # the matrix's default: growth ignores the cycle
    ("fb 1.5", True, 1.5),          # --growth-feedback as shipped
    ("fb 6", True, 6.0),            # a slump that cuts growth hard enough to pin r* low
)
PEG_SLUMP_DRAIN_ARMS = (
    ("off", {"slump_drain": "0"}),
    ("tight (shipped)", {}),
    ("very tight", {"slump_def": "very_tight"}),
    ("sustained tight", {"slump_def": "sustained"}),
    ("tight or deflation", {"slump_def": "either"}),
    ("deflation", {"slump_def": "deflation"}),
)


def _run_peg_slump_arm(job: tuple[Config, int, int, dict, str, str]) -> dict:
    cfg, seed, runs, tune, growth_arm, drain_arm = job
    TUNE.clear()
    TUNE.update(tune)
    base = seed + zlib.crc32(f"{cfg.currency}/{cfg.mode}/{cfg.points}".encode()) % 10_000
    states = [run_once(cfg, base + i) for i in range(runs)]
    months = cfg.years * 12
    crises = [len(st.peg_crises) / cfg.years * 100 for st in states]
    worst = []
    for st in states:
        run = best = 0
        for v in st.value_series:
            run = run + 1 if v < 40 else 0
            best = max(best, run)
        worst.append(best)
    return {
        "cell": cfg.label(),
        "growth": growth_arm,
        "drain": drain_arm,
        "definition_pct": {
            d: statistics.mean(st.slump_def_months.get(d, 0) / months * 100 for st in states)
            for d in SLUMP_DEFINITIONS
        },
        "drain_pct": statistics.mean(st.deep_slump_months / months * 100 for st in states),
        "crises_per_century": statistics.mean(crises),
        "runs_with_crisis_pct": sum(1 for st in states if st.peg_crises) / len(states) * 100,
        # Only crises reached from a trusted peg: the first after a stretch at 95+,
        # not the 24-month repeats of a slump Defend did not end.
        "lead_from_trusted_median": (
            statistics.median(x for st in states for x in st.peg_crisis_lead)
            if any(st.peg_crisis_lead for st in states) else float("nan")),
        "first_crises_per_century": statistics.mean(
            len(st.peg_crisis_lead) / cfg.years * 100 for st in states),
        "recession_pct": statistics.mean(
            (st.phase_months[PANIC] + st.phase_months[DOWNTURN]) / months * 100 for st in states),
        "longest_slump_median": statistics.median(worst),
        "crashes_per_century": statistics.mean(len(st.crashes) / cfg.years * 100 for st in states),
    }


def print_peg_slump(rows: list[dict], args) -> None:
    print(f"Peg slump study (§24) — {args.runs} runs x {args.years} years per arm; "
          "te_peg.1 ported, resolved as Defend\n")
    print("How often each candidate definition holds, in % of months (read on the drain-off arm):")
    print(f"{'cell':<18} {'growth':<10} " + " ".join(f"{d:>11}" for d in SLUMP_DEFINITIONS)
          + f" {'recess%':>8}")
    for row in rows:
        if row["drain"] != "off":
            continue
        print(f"{row['cell']:<18} {row['growth']:<10} "
              + " ".join(f"{row['definition_pct'][d]:11.2f}" for d in SLUMP_DEFINITIONS)
              + f" {row['recession_pct']:8.1f}")
    print()
    print(f"{'cell':<18} {'growth':<10} {'drain':<20} {'drain%':>7} {'crises/100y':>11} "
          f"{'first/100y':>10} {'runs w/ crisis':>14} {'lead':>5} {'slump':>6} {'crash/100y':>10}")
    for row in rows:
        print(f"{row['cell']:<18} {row['growth']:<10} {row['drain']:<20} {row['drain_pct']:7.2f} "
              f"{row['crises_per_century']:11.2f} {row['first_crises_per_century']:10.2f} "
              f"{row['runs_with_crisis_pct']:13.0f}% "
              f"{row['lead_from_trusted_median']:5.0f} "
              f"{row['longest_slump_median']:6.0f} {row['crashes_per_century']:10.1f}")
    print()
    print("drain% = months the active definition drained confidence   crises/100y = te_peg.1 per century")
    print("first/100y = crises reached from a trusted peg (95+), not a repeat 24 months after Defend")
    print("lead = median months from confidence last at 95+ to that first crisis")
    print("slump = median longest unbroken run below cycle 40 (months)")


def _run_holiday_cell(job: tuple[Config, int, int, dict, list[float]]) -> dict:
    cfg, seed, runs, tune, bounces = job
    TUNE.clear()
    TUNE.update(tune)
    base = seed + zlib.crc32(f"holiday/{cfg.currency}/{cfg.mode}".encode()) % 10_000
    arms = holiday_arms(bounces)
    entries = [e for i in range(runs) for e in holiday_fork_run(cfg, base + i, arms)]
    return {"cell": f"{cfg.currency}/{cfg.mode}", "entries": entries, "arms": [a for a, _ in arms]}


def print_holiday(rows: list[dict], args) -> None:
    print(f"Bank Holiday — {args.runs} runs x {args.years} years per cell; at each entry below "
          f"cycle 25, a holiday declared the next month, followed {HOLIDAY_HORIZON} months, no AI tools")
    print("cycle value is the median over entries; @18 = 18 months after declaring\n")
    pooled = {"cell": "all cells", "entries": [e for r in rows for e in r["entries"]],
              "arms": rows[0]["arms"] if rows else []}
    for r in rows + ([pooled] if len(rows) > 1 else []):
        entries = r["entries"]
        if not entries:
            continue
        print(f"{r['cell']}: {len(entries)} entries")
        print(f"  {'arm':10s} {'@12':>5s} {'@18':>5s} {'@24':>5s} {'<25':>5s} {'25-40':>6s} {'40-60':>6s}"
              f" {'60-75':>6s} {'75+':>5s} {'boom24':>7s} {'crash36':>8s} {'to40':>5s}")
        for arm in r["arms"]:
            paths = [e[arm][0] for e in entries]
            n = len(paths)
            at18 = [p[17] for p in paths]

            def med(k: int, paths: list = paths) -> float:
                return statistics.median(p[k - 1] for p in paths)

            def share(lo: float, hi: float, at18: list = at18, n: int = n) -> float:
                return 100.0 * sum(lo <= x < hi for x in at18) / n

            to40 = statistics.median(
                next((i + 1 for i, x in enumerate(p) if x >= 40), HOLIDAY_HORIZON + 1) for p in paths
            )
            boom = 100.0 * sum(max(p[:24]) >= 75 for p in paths) / n
            crash = 100.0 * sum(e[arm][1] is not None for e in entries) / n
            print(f"  {arm:10s} {med(12):5.1f} {med(18):5.1f} {med(24):5.1f} {share(0, 25):4.0f}%"
                  f" {share(25, 40):5.0f}% {share(40, 60):5.0f}% {share(60, 75):5.0f}% {share(75, 101):4.0f}%"
                  f" {boom:6.0f}% {crash:7.1f}% {to40:5.0f}")
        print()
    print("<25 ... 75+ = where the cycle stands 18 months after declaring")
    print("boom24 = reached 75 within 24 months   crash36 = crashed within 36 months")
    print("to40 = median months to reach Stable (37 = not within the horizon)")


def _run_cell(job: tuple[Config, int, int, dict]) -> dict:
    cfg, seed, runs, tune = job
    TUNE.clear()
    TUNE.update(tune)
    # `eliq_cost=N` overrides the lender of last resort's point cost (F12).
    TOOL_COST["eliq"] = float(TUNE.get("eliq_cost", DEFAULT_TOOL_COST["eliq"]))
    # `cc_cost=N` overrides capital controls' point cost (§20's crowd-out A/B).
    TOOL_COST["capital_controls"] = float(
        TUNE.get("cc_cost", DEFAULT_TOOL_COST["capital_controls"])
    )
    # crc32, not hash(): Python salts hash(str) per interpreter, so --seed would
    # not actually reproduce a run.
    base = seed + zlib.crc32(f"{cfg.currency}/{cfg.mode}/{cfg.points}".encode()) % 10_000
    return summarise(cfg, [run_once(cfg, base + i) for i in range(runs)])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=int, default=200, help="runs per cell (default 200)")
    ap.add_argument("--years", type=int, default=100)
    ap.add_argument("--seed", type=int, default=20260922)
    ap.add_argument("--only", help="restrict to one currency law")
    ap.add_argument("--points", default="0,2,5,8",
                    help="comma-separated intervention-point budgets to sweep "
                         "(default 0,2,5,8). 0 means the dashboard tools are never "
                         "used. In game the budget is 1/3/4/5/7 by financial-"
                         "regulation law plus 1 for a national bank, so a real "
                         "country holds 2, 4, 5, 6 or 8.")
    ap.add_argument("--fin-law", default="law_universal_banking_light_prudence",
                    choices=sorted(FIN_LAW_POINTS))
    ap.add_argument("--no-national-bank", action="store_true")
    ap.add_argument("--pulse-order", default="cycle_first",
                    choices=["cycle_first", "monetary_first"])
    ap.add_argument("--growth-feedback", action="store_true",
                    help="let the cycle phase move GDP growth (off by default: the "
                         "coefficient is invented, not read from script)")
    ap.add_argument("--economy", choices=list(ECONOMY_PHASE_MODIFIERS), default="market")
    ap.add_argument("--imported-crash-years", type=float, default=0.0,
                    help="mean years between foreign arrivals; 0 disables (default)")
    ap.add_argument("--hold-tools", default="",
                    help="comma-separated fixed player tools; disables AI clicks")
    ap.add_argument("--player-eliq", action="store_true",
                    help="a player who opens the Emergency Liquidity Program whenever it "
                         "can be opened and never closes it by hand (§25); disables AI clicks")
    ap.add_argument("--regulator", choices=("lean", "crisis"), default="",
                    help="a player who hands the leaning tools to the delegated regulator's posture "
                         "(banking_regulator_effects.txt, §30); disables AI clicks")
    ap.add_argument("--reg-budget", type=int, default=4,
                    help="the regulator's yearly budget of paid switch-ons (default 4)")
    ap.add_argument("--pool", action="store_true", help="simulate a toy weekly investment pool")
    ap.add_argument("--pool-spend-cap", type=float, default=1.2,
                    help="private spending cap in units of weekly gross income (default 1.2)")
    ap.add_argument("--pool-weekly-income", type=float, default=1000.0,
                    help="cash scale for pool and treasury-button thresholds (default 1000)")
    ap.add_argument("--event-channel", action="store_true",
                    help="add a crude aggregate stand-in for banking_cycle_events.txt")
    ap.add_argument("--no-click-weight", type=float, default=100.0,
                    help="weight of 'the AI clicks nothing this month' against the "
                         "buttons' ai_chance (default 100; the engine's own cadence "
                         "is not stated in script)")
    ap.add_argument("--exclude-tool", default="",
                    help="comma-separated dashboard tools the AI never clicks "
                         "(keys: " + ",".join(ALL_TOOL_MODIFIERS) + "; 'all' for none "
                         "at all while keeping the crash-event options)")
    ap.add_argument("--dc-affinity", default="",
                    help="comma-separated directed-credit sectors whose interest group is "
                         "in government (dc_heavy, dc_agri, dc_arms, dc_elec); armaments "
                         "also has one at war. Default none: Infrastructure only")
    ap.add_argument("--wage-pressure", type=float, default=0.0,
                    help="standing country_wage_pressure_add in pp (labour laws; "
                         "+0.2 to +1.4 in game, 0 by default). Counts twice above "
                         "the 8%% band edge, as te_mon_pressure_wage_spiral does")
    ap.add_argument("--extra-bubble", type=float, default=0.0,
                    help="standing country_bubble_pressure_monthly_add a month beyond the "
                         "laws' (Wealth Concentration's national line: +0.3 at a score of "
                         "80, -0.3 at 20); 0 by default")
    ap.add_argument("--bank-level", type=int, default=0,
                    help="investment level of the National Bank institution (0-9); "
                         "scales its modifier and the financial law's "
                         "institution_modifier (default 0: neither)")
    ap.add_argument("--deficit-mean", type=float, default=1.5,
                    help="mean peacetime deficit, %% of GDP (x3 at war; default 1.5)")
    ap.add_argument("--simplified", action="store_true",
                    help="the banking_system_simplified game rule: capital controls "
                         "score on the cycle fallback branch instead of the "
                         "external-crisis rule")
    ap.add_argument("--tune", default="",
                    help="comma-separated overrides to measure a proposed retune, "
                         "e.g. --tune sev_scale=0.4,phase_bubble=1.5. Pass "
                         "--tune pre_retune for (approximately) the script as it "
                         "stood before the 2026-09-22 retune, or --tune "
                         "pre_boom_rescue for the mod as #371 left it (§10), or "
                         "--tune pre_delegation_fix for the delegated bank before §12, or "
                         "--tune pre_anchoring for independence's institution bonus before §13, or "
                         "--tune pre_bank_qe for a mandate bank with no asset purchases at the floor, or "
                         "--tune pre_slump_pressure for the slump phases' inflation pull before §16, or "
                         "--tune pre_hold for the AI's lift weights before the hold gates of §18, or "
                         "--tune pre_eliq_bounds for the Emergency Liquidity Program before §25, or "
                         "--tune pre_deficit_cap for the uncapped deficit term before #1084, or "
                         "--tune pre_rate_reach for the 25 ceiling, flat drift and shared stance clamp "
                         "before #1084, or --tune pre_1084 for both, or --tune pre_omo_scale "
                         "for Open-Market Operations' flat point before §28, or --tune pre_slide "
                         "for the phases' economic figures by phase before §32.")
    ap.add_argument("--self-test", action="store_true",
                    help="check the monetary port against the expected numbers in "
                         "events/te_debug_monetary_events.txt")
    ap.add_argument("--rescue", action="store_true",
                    help="instead of the century matrix: fork every boom entry and "
                         "measure how often maxed leaning tools pull it back before "
                         "a crash (price-stability cells; see RESCUE_HORIZON)")
    ap.add_argument("--rescue-tools", default="buffer,margin,moral_suasion",
                    help="the tools --rescue switches on (default: the three leaning "
                         "tools, 5 points)")
    ap.add_argument("--rescue-delay", type=int, default=3,
                    help="months into the boom before --rescue acts (default 3)")
    ap.add_argument("--rescue-entry", type=float, default=75.0,
                    help="the cycle value whose upward crossing --rescue forks at "
                         "(75 = boom, the default; 88 = frenzy)")
    ap.add_argument("--holiday", action="store_true",
                    help="instead of the century matrix: fork at every entry below cycle 25 "
                         "and compare no Bank Holiday, the pre-§19 holiday and the §19 one "
                         "at each --holiday-bounces size")
    ap.add_argument("--holiday-bounces", default="0,1,2",
                    help="reopening bounces --holiday compares (default 0,1,2; the shipped "
                         "one is banking_bank_holiday_reopen_momentum)")
    ap.add_argument("--peg-slump", action="store_true",
                    help="instead of the century matrix: the gold peg's slump drain (§24) — "
                         "each candidate deep-slump definition, the drain on and off, under "
                         "three growth couplings, with te_peg.1 ported as Defend")
    ap.add_argument("--peg-slump-cells", default="peg:2,price:2",
                    help="mode:points gold cells --peg-slump runs (default peg:2,price:2)")
    ap.add_argument("--jobs", type=int, default=0, help="worker processes (0 = all cores)")
    ap.add_argument("--json", help="write the full result table here")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    # A preset's name expands to its keys, alone or beside others (`pre_1084,pre_crash_tools`).
    parts = []
    for part in args.tune.split(","):
        preset = PRESETS.get(part.strip())
        if preset is not None:
            TUNE.update(preset)
            parts.extend(f"{k}={v}" for k, v in preset.items())
        else:
            parts.append(part)
    args.tune = ",".join(parts)
    for part in args.tune.split(","):
        if part.strip():
            k, _, v = part.partition("=")
            TUNE[k.strip()] = v.strip()
    if args.runs <= 0 or args.jobs < 0:
        ap.error("runs must be positive and jobs nonnegative")
    held = tuple(TOOL_ALIASES.get(t.strip(), t.strip()) for t in args.hold_tools.split(",") if t.strip())
    try:
        Config(economy=args.economy, imported_crash_years=args.imported_crash_years,
               years=args.years, pool_spend_cap=args.pool_spend_cap,
               pool_weekly_income=args.pool_weekly_income)
    except ValueError as exc:
        ap.error(str(exc))
    if (args.rescue or args.holiday) and (args.economy != "market" or held or args.pool or args.imported_crash_years):
        ap.error("rescue/holiday forks support the market baseline only; use the century matrix for extensions")
    budgets = [int(x) for x in args.points.split(",") if x.strip() != ""]
    excluded = tuple(t.strip() for t in args.exclude_tool.split(",") if t.strip())
    affinity = tuple(t.strip() for t in args.dc_affinity.split(",") if t.strip())
    for t in affinity:
        if t not in DC_NEW_SECTORS:
            ap.error(f"unknown sector {t!r}; keys are {', '.join(DC_NEW_SECTORS)}")
    if "all" in excluded:
        excluded = tuple(economy_tools(args.economy)) + TRANSFER_BUTTONS
    for t in excluded:
        if t not in ALL_TOOL_MODIFIERS and t not in TRANSFER_BUTTONS:
            ap.error(f"unknown tool {t!r}; keys are {', '.join(ALL_TOOL_MODIFIERS)}")
    if args.peg_slump:
        pjobs = []
        for cell in args.peg_slump_cells.split(","):
            mode, _, pts = cell.strip().partition(":")
            for growth_arm, feedback, scale in PEG_SLUMP_GROWTH_ARMS:
                for drain_arm, drain_tune in PEG_SLUMP_DRAIN_ARMS:
                    tune = dict(TUNE)
                    tune.update(drain_tune)
                    if scale is not None:
                        tune["growth_fb_scale"] = str(scale)
                    pjobs.append((
                        Config(currency="gold", mode=mode, points=int(pts or 2),
                               fin_law=args.fin_law, years=args.years,
                               growth_feedback=feedback, peg_crisis=True,
                               wage_pressure=args.wage_pressure, extra_bubble=args.extra_bubble,
                               deficit_mean=args.deficit_mean, bank_level=args.bank_level),
                        args.seed, args.runs, tune, growth_arm, drain_arm))
        workers = args.jobs or min(len(pjobs), os.cpu_count() or 1)
        if workers > 1:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                prows = list(pool.map(_run_peg_slump_arm, pjobs))
        else:
            prows = [_run_peg_slump_arm(j) for j in pjobs]
        print_peg_slump(prows, args)
        if args.json:
            Path(args.json).write_text(json.dumps(prows), encoding="utf-8")
        return 0
    if args.holiday:
        bounces = [float(x) for x in args.holiday_bounces.split(",") if x.strip()]
        hjobs = [
            (Config(currency=c, mode=m, fin_law=args.fin_law,
                    national_bank=not args.no_national_bank, years=args.years,
                    wage_pressure=args.wage_pressure, extra_bubble=args.extra_bubble, deficit_mean=args.deficit_mean,
                    bank_level=args.bank_level),
             args.seed, args.runs, dict(TUNE), bounces)
            for c, m in valid_cells(args.only)
        ]
        workers = args.jobs or min(len(hjobs), os.cpu_count() or 1)
        if workers > 1:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                hrows = list(pool.map(_run_holiday_cell, hjobs))
        else:
            hrows = [_run_holiday_cell(j) for j in hjobs]
        print_holiday(hrows, args)
        if args.json:
            Path(args.json).write_text(json.dumps(hrows), encoding="utf-8")
        return 0
    if args.rescue:
        tools = tuple(x.strip() for x in args.rescue_tools.split(",") if x.strip())
        for x in tools:
            if x not in TOOL_MODIFIERS:
                ap.error(f"unknown tool {x!r}; keys are {', '.join(TOOL_MODIFIERS)}")
        rjobs = [
            (Config(currency=c, mode=m, fin_law=args.fin_law,
                    national_bank=not args.no_national_bank, years=args.years,
                    wage_pressure=args.wage_pressure, extra_bubble=args.extra_bubble, deficit_mean=args.deficit_mean,
                    bank_level=args.bank_level),
             args.seed, args.runs, dict(TUNE), tools, args.rescue_delay, args.rescue_entry)
            for c, m in valid_cells(args.only) if m == MODE_PRICE
        ]
        workers = args.jobs or min(len(rjobs), os.cpu_count() or 1)
        if workers > 1:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                rrows = list(pool.map(_run_rescue_cell, rjobs))
        else:
            rrows = [_run_rescue_cell(j) for j in rjobs]
        print_rescue(rrows, args, tools)
        if args.json:
            Path(args.json).write_text(json.dumps(rrows, indent=2), encoding="utf-8")
        return 0
    for budget in budgets:
        try:
            Config(economy=args.economy, points=budget, hold_tools=held)
        except ValueError as exc:
            ap.error(str(exc))
    cfgs = []
    for currency, mode in valid_cells(args.only):
        for points in budgets:
            cfgs.append(
                Config(
                    currency=currency,
                    mode=mode,
                    economy=args.economy,
                    imported_crash_years=args.imported_crash_years,
                    hold_tools=held,
                    player_eliq=args.player_eliq,
                    regulator=args.regulator,
                    reg_budget=args.reg_budget,
                    pool=args.pool,
                    pool_spend_cap=args.pool_spend_cap,
                    pool_weekly_income=args.pool_weekly_income,
                    points=points,
                    fin_law=args.fin_law,
                    national_bank=not args.no_national_bank,
                    years=args.years,
                    pulse_order=args.pulse_order,
                    growth_feedback=args.growth_feedback,
                    event_channel=args.event_channel,
                    no_click_weight=args.no_click_weight,
                    excluded_tools=excluded,
                    simplified=args.simplified,
                    dc_affinity=affinity,
                    wage_pressure=args.wage_pressure, extra_bubble=args.extra_bubble,
                    deficit_mean=args.deficit_mean,
                    bank_level=args.bank_level,
                )
            )
    jobs = [(cfg, args.seed, args.runs, dict(TUNE)) for cfg in cfgs]
    workers = args.jobs or min(len(jobs), os.cpu_count() or 1)
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            rows = list(pool.map(_run_cell, jobs))
    else:
        rows = [_run_cell(j) for j in jobs]

    print_table(rows, args)
    print_extensions(rows, args)
    if args.json:
        Path(args.json).write_text(json.dumps(rows, indent=2), encoding="utf-8")
        print(f"\nwrote {args.json}")
    return 0


def print_table(rows: list[dict], args) -> None:
    print(
        f"Banking cycle simulation — {args.runs} runs x {args.years} years per cell, "
        f"pulse order {args.pulse_order}, no-click weight {args.no_click_weight:g}"
        + (f", wage pressure {args.wage_pressure:g}" if args.wage_pressure else "")
        + (f", extra bubble {args.extra_bubble:g}" if args.extra_bubble else "")
        + (f", deficit mean {args.deficit_mean:g}" if args.deficit_mean != 1.5 else "")
        + (f", bank level {args.bank_level}, {args.fin_law}" if args.bank_level else "")
        + (f", TUNE {args.tune}" if args.tune else "")
    )
    print()
    head = (
        f"{'cell':<26}{'crash/100y':>11}{'yrs btwn':>9}{'sev':>6}{'depr%':>7}"
        f"{'recess%':>9}{'frenzy%':>8}{'slump':>7}{'bubble':>8}{'infl':>7}"
        f"{'rate':>6}{'floor%':>8}{'slots':>7}{'cyc':>6}{'reform':>7}{'$ised%':>8}"
        f"{'thru':>7}{'serv':>7}{'pool':>7}{'prem':>6}"
        f"{'peak':>6}{'pk90':>6}{'r>=10%':>7}{'tight%':>7}{'polDn':>6}{'pcGap':>7}"
        f"{'rcHike':>7}{'rcCore':>7}{'lifts':>7}{'flips':>7}{'wanted':>7}"
    )
    print(head)
    print("-" * len(head))
    for r in rows:
        print(
            f"{r['label']:<26}"
            f"{r['crashes_per_century_mean']:>11.1f}"
            f"{r['years_between_crashes_median']:>9.1f}"
            f"{r['crash_severity_mean']:>6.0f}"
            f"{r['depression_share'] * 100:>7.0f}"
            f"{r['recession_share']:>9.1f}"
            f"{r['frenzy_share']:>8.1f}"
            f"{r['longest_slump_months_median']:>7.0f}"
            f"{r['bubble_mean']:>8.1f}"
            f"{r['inflation_mean']:>7.2f}"
            f"{r['policy_rate_mean']:>6.2f}"
            f"{r['months_at_floor_pct']:>8.1f}"
            f"{r['tool_slots_mean']:>7.2f}"
            f"{r['cycle_value_mean']:>6.1f}"
            f"{r['currency_reforms_per_century']:>7.1f}"
            f"{r['dollarised_pct']:>8.1f}"
            f"{r['payoff']['building_group_bg_manufacturing_throughput_add'] * 100:>7.2f}"
            f"{r['payoff']['goods_output_services_mult'] * 100:>7.1f}"
            f"{r['payoff']['state_capitalists_investment_pool_contribution_add'] * 100:>7.2f}"
            f"{r['payoff']['country_risk_premium_add'] * 100:>6.2f}"
            f"{r['peak_rate_median']:>6.1f}"
            f"{r['peak_rate_p90']:>6.1f}"
            f"{r['rate_ge10_pct']:>7.1f}"
            f"{r['tight_slump_pct']:>7.2f}"
            f"{r['policy_downturns_per_century']:>6.1f}"
            f"{r['post_crash_stance_mean']:>7.2f}"
            f"{r['recession_hike_pct']:>7.1f}"
            f"{r['recession_core_pp_a_year']:>7.2f}"
            f"{r['lifts_per_century']:>7.1f}"
            f"{r['flips_per_century']:>7.1f}"
            f"{r['wanted_lifts_per_century']:>7.1f}"
        )
    print()
    print("crash/100y = mean crashes per century   yrs btwn = median gap between crashes")
    print("sev = mean crash severity roll   depr% = share of crashes that reset the")
    print("      cycle into the panic band (value 5 or 10) — a multi-year depression")
    print("recess% = months in panic+downturn   frenzy% = months at cycle >= 88")
    print("slump = median longest unbroken run of months below cycle 40")
    print("bubble = mean bubble pressure   infl = mean headline inflation (%)")
    print("floor% = months with the policy rate pinned at the regime floor")
    print("slots = mean number of dashboard tools active   cyc = mean cycle value (50 = neutral)")
    print("reform = currency reforms per century   $ised% = months dollarised after a hyperinflation")
    print("thru / serv / pool / prem = time-weighted mean of the manufacturing throughput (pp),")
    print("      services output (%), capitalists' pool contribution (pp) and risk premium (pp)")
    print("      the cycle's phase, tool, band and intervention modifiers carried")
    print("peak / pk90 = median / p90 of each run's highest policy rate in the century")
    print("r>=10% = months with the policy rate at 10% or more")
    print("tight% = months with the stance at +3 or tighter while the cycle is below 40")
    print("polDn = entries into downturn per century with no crash in the year before")
    print("pcGap = mean clamped stance gap over the 12 months after a crash (+ = tight)")
    print("rcHike = % of panic+downturn months in which the policy rate rose")
    print("rcCore = core inflation's mean change over panic+downturn months, pp a year")
    print("lifts = tools the AI switched off per century   flips = tools it bought back")
    print(f"      within {FLIP_WINDOW_MONTHS} months of switching them off (toggle costs paid for nothing)")
    print("wanted = lifts made while that tool's own enable button still scored above zero")


if __name__ == "__main__":
    raise SystemExit(main())
