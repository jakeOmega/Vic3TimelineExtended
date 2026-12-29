"""Production methods' rises in what a profession's workers must know (the census's skill levels).

RISES below is the list the owner approved (2026-12-21): the extra skill each worker of a profession needs under a
method, over 1836. The generator turns it into the state modifier the census reads: the profession's jobs in one level of
the building x the rise, workforce-scaled, so the sum over a state divided by the people employed is the mean rise.
Vanilla methods get an INJECT in OUTPUT; the mod's own recipes are amended in place.

Jobs a level are MEASURED_JOBS' where given, else the method's own plus those of the building's other method groups, each
on the method its country would have by then (`_typical`); a power bloc principle's own group is left out. A method shared
by several buildings gets the mean over them.

Run ``.venv/bin/python scripts/generators/gen_skill_levels.py [--check | --table]``. No game install is needed.
Design: docs/superpowers/specs/2026-12-21-skill-areas-design.md.
"""

from __future__ import annotations

import argparse
from decimal import Decimal
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pm_emissions  # noqa: E402
from paradox_file_parser import INJECT_DIRECTIVES, ParadoxFileParser  # noqa: E402

OUTPUT = Path("common/production_methods/te_skill_levels_generated_injects.txt")
MODIFIER = "state_skill_need_{}_add"
LABEL = "skill levels (gen_skill_levels.py)"
unwrap = pm_emissions.unwrap


def _ladder(methods, **rises):
    """One method group's ladder: {method: {profession: rise}}, with each profession's rises in the methods' order."""
    out = {}
    for profession, values in rises.items():
        for method, rise in zip(methods, values, strict=True):
            if rise:
                out.setdefault(method, {})[profession] = rise
    return out


_HQ = ["", "_aristocrats", "_shopkeepers", "_bureaucrats", "_academics"]
# Factories' automation methods by step: assembly lines, advanced lines, robots and computers, AI management. A method
# that leaves a profession no jobs in its buildings carries no rise for it, so most of the last step is absent.
_FACTORY_MACHINISTS = {
    .10: ["pm_assembly_lines_building_arms_industry", "pm_assembly_lines_building_automotive_industry",
          "pm_assembly_lines_building_furniture_manufactory", "pm_assembly_lines_building_motor_industry",
          "pm_assembly_lines_building_munition_plant", "pm_assembly_lines_building_tooling_workshop",
          "pm_continuous_processing"],
    .20: ["pm_advanced_assembly_lines_building_arms_industry", "pm_advanced_assembly_lines_building_furniture_manufactory",
          "pm_advanced_assembly_lines_building_motor_industry", "pm_advanced_assembly_lines_building_munition_plant",
          "pm_automated_assembly_lines", "pm_standardized_aerospace_production", "pm_advanced_process_control",
          "pm_advanced_process_control_explosives_factory", "pm_textile_finishing_machinery"],
    .35: ["pm_robotic_assembly_lines", "pm_robotic_assembly_lines_building_motor_industry",
          "pm_robotic_assembly_handling", "pm_networked_control_systems", "pm_cleanroom_fabs",
          "pm_distributed_control_systems", "pm_distributed_control_systems_explosives_factory",
          "pm_computerized_process_control"],
}
_FACTORY_SHOPKEEPERS = {
    .30: ["pm_advanced_assembly_lines_building_arms_industry", "pm_advanced_assembly_lines_building_furniture_manufactory",
          "pm_advanced_assembly_lines_building_motor_industry", "pm_advanced_assembly_lines_building_tooling_workshop",
          "pm_automated_assembly_lines", "pm_advanced_process_control", "pm_advanced_process_control_explosives_factory",
          "pm_textile_finishing_machinery"],
    .50: ["pm_robotic_assembly_lines", "pm_robotic_assembly_lines_building_furniture_manufactory",
          "pm_robotic_assembly_lines_building_motor_industry", "pm_robotic_assembly_lines_building_tooling_workshop",
          "pm_intelligent_manufacturing_systems", "pm_cleanroom_fabs", "pm_distributed_control_systems",
          "pm_distributed_control_systems_explosives_factory", "pm_robotic_food_processing",
          "pm_robotic_food_processing_synthesis"],
    .80: ["pm_ai_managed_building_furniture_manufactory", "pm_ai_managed_textile_factory"],
}


def _factories():
    out = {}
    for profession, steps in (("machinists", _FACTORY_MACHINISTS), ("shopkeepers", _FACTORY_SHOPKEEPERS)):
        for rise, methods in steps.items():
            for method in methods:
                out.setdefault(method, {})[profession] = rise
    return out


RISES = {
    # University
    **_ladder(["pm_philosophy_department", "pm_analytical_philosophy_department", "pm_national_labs",
               "pm_academic_computing", "pm_ai_assisted_research"],
              academics=[.25, .60, 1.10, 1.60, 2.20], clerks=[0, 0, 0, .60, 0]),
    # Urban Center
    **_ladder(["pm_covered_markets", "pm_arcades", "pm_department_stores", "pm_shopping_malls", "pm_e-commerce",
               "pm_drone_delivery_systems"],
              academics=[0, 0, .50, .90, 1.50, 2.00], clerks=[.05, .10, .25, .45, .80, .90],
              shopkeepers=[.10, .20, .40, .60, 1.00, 0]),
    # Financial District and Company Headquarters
    **_ladder(["pm_electronic_brokerage", "pm_digital_trading", "pm_automated_trading"],
              academics=[1.00, 1.50, 2.00], clerks=[.40, 0, 0]),
    **{f"pm_company_headquarter_{step}{owner}": {"academics": a, "clerks": c} for owner in _HQ
       for step, a, c in (("electronic_brokerage", 1.00, .40), ("digital_trading", 1.50, .75),
                          ("automated_trading", 2.00, 1.00))},
    # Government Administration
    **_ladder(["pm_horizontal_drawer_cabinets", "pm_vertical_filing_cabinets", "pm_switch_boards",
               "pm_teletype_communications", "pm_internet_communications"],
              bureaucrats=[.20, .50, 1.00, 1.80, 3.00], clerks=[0, 0, .15, .35, .80]),
    # Construction Sector, Port, Trade Center, Railway, power plants
    **_ladder(["pm_steel_frame_buildings", "pm_reinforced_concrete_buildings", "pm_advanced_construction",
               "pm_nanomaterial_buildings"], bureaucrats=[.30, 1.00, 1.50, 2.50]),
    **_ladder(["pm_modern_port", "pm_container_ports", "pm_global_ports"],
              bureaucrats=[.50, 1.50, 2.50], machinists=[0, .25, .40]),
    **_ladder([f"pm_trade_center_trade_quantity_advanced_{n}" for n in (1, 2, 3)], clerks=[.20, .40, .70]),
    **_ladder(["pm_centralized_traffic_control", "pm_containerized_cargo", "pm_automated_loading_and_unloading"],
              clerks=[.20, .35, .60], machinists=[.15, .15, .30]),
    **_ladder([f"{pm}_principle_transport_3" for pm in  # the same crews under the Transport principle
               ("pm_centralized_traffic_control", "pm_containerized_cargo", "pm_automated_loading_and_unloading")],
              clerks=[.20, .35, .60], machinists=[.15, .15, .30]),
    **_ladder(["pm_power_centralized_control_systems", "pm_power_integrated_smart_systems"], machinists=[.15, .30]),
    # The army and navy. Conscription centers share the training steps but employ nobody of their own.
    **_ladder(["pm_general_training", "pm_advanced_tactics_training", "pm_training_streamlining", "pm_nco_incorporation",
               "pm_mobile_warfare_tactics"], officers=[.10, .20, .35, .50, .75]),
    **_ladder(["pm_officer_academies", "pm_expeditionary_logistics", "pm_neural_grafting", "pm_reserve_cadre"],
              officers=[1.10, 1.40, 1.60, .50]),
    **_ladder(["pm_computerized_logistics", "pm_predictive_logistics", "pm_automated_supply_depots",
               "pm_autonomous_supply_chains", "pm_autonomous_ship_crews"], officers=[.90, 1.20, 1.40, 1.60, 1.60]),
    **_factories(),
}
# Jobs in one staffed level as counted in the owner's saves of 1909 to 2062, where the recipe alone misleads because
# countries mix the building's other methods (tower cranes, trade limits, 3D-printed buildings, religious academia).
MEASURED_JOBS = {
    "pm_academic_computing": {"academics": 900},
    "pm_horizontal_drawer_cabinets": {"bureaucrats": 730}, "pm_vertical_filing_cabinets": {"bureaucrats": 860},
    "pm_switch_boards": {"bureaucrats": 890}, "pm_teletype_communications": {"bureaucrats": 1110},
    "pm_internet_communications": {"bureaucrats": 1100},
    "pm_reinforced_concrete_buildings": {"bureaucrats": 200}, "pm_advanced_construction": {"bureaucrats": 70},
    "pm_nanomaterial_buildings": {"bureaucrats": 130},
    "pm_trade_center_trade_quantity_advanced_2": {"clerks": 380},
    "pm_trade_center_trade_quantity_advanced_3": {"clerks": 130},
    "pm_centralized_traffic_control": {"clerks": 55, "machinists": 210},
    "pm_centralized_traffic_control_principle_transport_3": {"clerks": 55, "machinists": 210},
    "pm_containerized_cargo": {"clerks": 75, "machinists": 125},
    "pm_containerized_cargo_principle_transport_3": {"clerks": 75, "machinists": 125},
    "pm_automated_loading_and_unloading": {"clerks": 25, "machinists": 50},
    "pm_automated_loading_and_unloading_principle_transport_3": {"clerks": 25, "machinists": 50},
    "pm_power_centralized_control_systems": {"machinists": 315},
    "pm_power_integrated_smart_systems": {"machinists": 145},
    "pm_assembly_lines_building_motor_industry": {"machinists": 450},
    "pm_assembly_lines_building_tooling_workshop": {"machinists": 430},
    "pm_advanced_assembly_lines_building_tooling_workshop": {"shopkeepers": 245},
    "pm_robotic_assembly_lines_building_tooling_workshop": {"shopkeepers": 40},
    "pm_robotic_assembly_lines_building_motor_industry": {"shopkeepers": 45},
    "pm_robotic_food_processing": {"shopkeepers": 240}, "pm_robotic_food_processing_synthesis": {"shopkeepers": 240},
    "pm_textile_finishing_machinery": {"shopkeepers": 900},
}
# Where a group has no ladder, the method most countries of the period run.
TYPICAL = {"pmg_government_administration_bureaucrat_professionalism": "pm_professional_bureaucrats",
           "pmg_government_administration_religious_administration": "pm_secular_bureaucrats",
           "pmg_university_academia": "pm_secular_academia"}


def load_state(root):
    from mod_state import ModState, VANILLA_COMMON_DIRS
    from vanilla_parsed import load

    kinds = ("Buildings", "PM Groups", "PMs", "Technologies")
    state = ModState({kind: "/nonexistent" for kind in kinds},
                     {kind: str(root / "common" / VANILLA_COMMON_DIRS[kind]) for kind in kinds},
                     vanilla_data=load(str(root / "vanilla_parsed")).data)
    if state.parse_failures:
        raise ValueError(f"Cannot derive skill levels from an incomplete parse: {state.parse_failures}")
    return state


class Jobs:
    """Jobs a level by method, group and building, from the merged recipes."""

    def __init__(self, state):
        self.methods = state.mod_parsers["PMs"].data
        self.groups = state.mod_parsers["PM Groups"].data
        self.buildings = state.mod_parsers["Buildings"].data
        self.techs = state.mod_parsers["Technologies"].data

    def own(self, method, profession):
        body = unwrap(self.methods[method])
        if "profession_ratio" in body:  # an army building: shares of a battalion of 1,000
            return 10 * float(unwrap(unwrap(body["profession_ratio"]).get(profession, 0)))
        block = unwrap(unwrap(body.get("building_modifiers", {})).get("level_scaled", {}))
        return float(unwrap(block.get(f"building_employment_{profession}_add", 0)))

    def era(self, method):
        techs = unwrap(unwrap(self.methods[method]).get("unlocking_technologies", []))
        eras = [int(str(unwrap(unwrap(self.techs[t])["era"])).removeprefix("era_")) for t in techs if t in self.techs]
        return max(eras, default=0)

    def _typical(self, group, era):
        if group in TYPICAL:
            return TYPICAL[group]
        methods = list(unwrap(unwrap(self.groups[group])["production_methods"]))
        reached = [m for m in methods if self.era(m) <= era]
        if not reached:
            return methods[0]
        best = max(self.era(m) for m in reached)
        return next(m for m in reached if self.era(m) == best)

    def by_building(self, method, profession):
        out = {}
        for name, body in self.buildings.items():
            groups = list(unwrap(unwrap(body).get("production_method_groups", [])))
            mine = [g for g in groups if method in unwrap(unwrap(self.groups[g])["production_methods"])]
            if not mine:
                continue
            jobs = self.own(method, profession) + sum(
                self.own(self._typical(g, self.era(method)), profession)
                for g in groups if g not in mine and "principle" not in g)
            out[name] = max(0.0, jobs)
        return out


def amounts(state):
    """{method: {profession: modifier value}}: jobs a level x the rise, in jobs."""
    jobs = Jobs(state)
    if unknown := sorted(RISES.keys() - jobs.methods.keys()):
        raise ValueError(f"Methods with a rise that don't exist: {unknown}")
    out = {}
    for method, rises in RISES.items():
        for profession, rise in rises.items():
            if not rise:
                continue
            found = list(jobs.by_building(method, profession).values())
            if not found:
                raise ValueError(f"{method} is in no building")
            per_level = MEASURED_JOBS.get(method, {}).get(profession, sum(found) / len(found))
            if per_level <= 0:
                raise ValueError(f"{method} leaves {profession} no jobs, so its rise would do nothing")
            out.setdefault(method, {})[profession] = Decimal(str(round(rise * per_level, 2)))
    return out


def plan_outputs(state, root):
    values = amounts(state)
    parser = ParadoxFileParser()
    owned, outputs = set(), {}
    for path in sorted((root / "common/production_methods").rglob("*.txt")):
        if path == root / OUTPUT:
            continue
        original = path.read_text(encoding="utf-8-sig")
        masked = pm_emissions._mask(original)
        edits = []
        for match in pm_emissions._DEFINITION.finditer(masked):
            directive, name = parser._split_directive(match[1])
            if directive in INJECT_DIRECTIVES:
                continue
            owned.add(name)
            end = pm_emissions._end(masked, match.end() - 1)
            block = original[match.start():end]
            wanted = values.get(name, {})
            replacement = block
            for profession in sorted(set(re.findall(r"state_skill_need_(\w+)_add", block)) | wanted.keys()):
                replacement = pm_emissions._with_state_modifier(
                    replacement, wanted.get(profession, Decimal(0)), modifier=MODIFIER.format(profession), label=LABEL)
            if replacement != block:
                edits.append((match.start(), end, replacement))
        result = original
        for start, end, replacement in reversed(edits):
            result = result[:start] + replacement + result[end:]
        if result != original:
            outputs[path.relative_to(root)] = result
    lines = ["# AUTO-GENERATED by scripts/generators/gen_skill_levels.py; do not edit manually.",
             "# How much more a profession's workers must know under each vanilla method, as jobs a level x the rise",
             "# (te_demog_sk_prof reads the state's sum). The mod's own methods carry the same line in place.", ""]
    for name in sorted(values.keys() - owned):
        lines += [f"INJECT:{name} = {{", "\tstate_modifiers = {", "\t\tworkforce_scaled = {"]
        lines += [f"\t\t\t{MODIFIER.format(p)} = {v}" for p, v in sorted(values[name].items())]
        lines += ["\t\t}", "\t}", "}", ""]
    outputs[OUTPUT] = "\n".join(lines)
    return outputs


def regenerate(mod_state=None, *, root: Path = ROOT, dry_run: bool = False):
    state = mod_state if mod_state is not None else load_state(root)
    changed = []
    for relative, text in plan_outputs(state, root).items():
        target, expected = root / relative, text.encode("utf-8-sig")
        if not target.exists() or target.read_bytes() != expected:
            changed.append(str(relative))
            if not dry_run:
                target.write_bytes(expected)
    return {"changed": bool(changed), "output": str(OUTPUT), "changed_files": changed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report what would change and exit 1 if anything would")
    parser.add_argument("--table", action="store_true", help="print method, profession, jobs a level, rise and value as JSON")
    args = parser.parse_args()
    if args.table:
        state = load_state(ROOT)
        jobs = Jobs(state)
        print(json.dumps({m: {p: [jobs.by_building(m, p), RISES[m][p], float(v)] for p, v in x.items()}
                          for m, x in amounts(state).items()}, indent=1))
        return 0
    result = regenerate(dry_run=args.check)
    print("\n".join(result["changed_files"]) or "current")
    return int(args.check and result["changed"])


if __name__ == "__main__":
    raise SystemExit(main())
