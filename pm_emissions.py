"""Recipe-derived building emissions, owned by gen_carbon_capture_pms.

Each fuel method carries one workforce-scaled state modifier: the line players
see in the method's tooltip, and the figure the annual market sum reads.
Vanilla PMs take INJECTs; mod-owned and REPLACEd PMs must be amended in place.
Fuel contributions, synthetic net emissions and the removal credit are
generated in those handwritten recipes. Coal and oil that are a product's raw
material count only for the share that ends up in the air (BURNED_GROUPS). What
farms, mines, wells and cement give off without burning anything is a second
modifier (PROCESS_MODIFIER, `process_amounts`), which no capture method cuts. Source-capture contributions are owned
by the capture-method generator. The removal-only PM has its own capacity
parameter, independent of goods output.
"""

from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import re

from paradox_file_parser import INJECT_DIRECTIVES, ParadoxFileParser, directive_prefixes

STATE_MODIFIER = "state_greenhouse_gas_emissions_add"
PROCESS_MODIFIER = "state_process_emissions_add"
ATMOSPHERIC_MODIFIER = "state_atmospheric_carbon_capture_add"
OUTPUT = Path("common/production_methods/greenhouse_gas_generated_injects.txt")
FACTORS = Path("common/script_values/greenhouse_gas_factors.txt")
# Retired fields stripped from owned recipes. The building-scoped copy of
# STATE_MODIFIER went because a method tooltip lists building and state
# modifiers alike, so it showed every figure twice.
OBSOLETE_MODIFIERS = ("state_carbon_capture_add", "building_greenhouse_gas_emissions_add")
REMOVALS = {"pm_direct_air_capture": ("coal", "gw_direct_air_capture_coal_equivalent")}
SYNTHETIC_CREDITS = {"pm_synthetic_oil_1": "oil", "pm_synthetic_oil_2": "oil", "pm_synthetic_coal": "coal"}
# Fuel a method burns out of the goods it makes. Vanilla's Coal Mine takes the
# coal its machinery burns off the output instead of listing it as an input, so
# the recipe shows no fuel and recipe-derived emissions would be zero. Evidence,
# per level at full staffing:
#   - Iron, lead, sulfur and gold mines list the same pumps and donkey with
#     coal inputs of 10 (atmospheric), 15 (condensing) and 4 (steam donkey).
#   - The Coal Mine's gross output runs 1.25x the iron mine's (picks and shovels
#     25/20, every explosive 15/12 ... 250/200). Its pumps come out exactly net
#     of that coal: 40 = 1.25 x 40 - 10, 60 = 1.25 x 60 - 15.
#   - Its steam donkey outputs -3 coal, the coal it takes off the output.
# Oil-fuelled Coal Mine methods list their oil input, so they are not here.
NETTED_FUEL = {
    "pm_atmospheric_engine_pump_building_coal_mine": {"coal": Decimal(10)},
    "pm_condensing_engine_pump_building_coal_mine": {"coal": Decimal(15)},
    "pm_steam_donkey_building_coal_mine": {"coal": Decimal(3)},
}
# Methods whose coal/oil goods flow is not fuel, so they carry no emissions line
# and offer no capture. The Strategic Reserve hub's recipe is a 1-unit base per
# reserve good that runtime flow modifiers scale; it stores and releases oil and
# burns none, so reading the base as fuel would charge every hub a fixed figure.
EXEMPT_METHODS = {
    "pm_st_res_hub_reserve": "Goods flow is a reserve stockpile, not burnt fuel.",
    "pm_te_seat_of_government": "Script scales the oil line, 0 for a country without nuclear weapons.",
}
# Coal and oil bought as raw material: most of it leaves as the product, so only
# this share counts as burned (Jake, 2026-12-29). A group's boilers and assembly
# lines are groups of their own and count in full.
#   1/5   fertilizer and explosives: the hydrogen and the process heat.
#   1/10  rubber, fibers, dyes, plastics and engines: the plant's own fuel.
BURNED_GROUPS = {
    **dict.fromkeys((
        "pmg_fertilizer_production", "pmg_explosives_building_chemical_plant",
        "pmg_anglo_persian_abadan_refinery", "pmg_basf_ludwigshafen_plant", "pmg_bp_refinery_complex",
        "pmg_caribbean_petroleum_maracaibo_depot", "pmg_chr_hansen_copenhagen_laboratory",
        "pmg_el_aguila_tampico_refinery", "pmg_galician_boryslaw_oil_field", "pmg_generic_mineral_refinery",
        "pmg_generic_tank_farm", "pmg_nederlandse_petroleum_pangkalan_depot", "pmg_nioc_masjed_soleyman_field",
        "pmg_nobel_baku_refinery", "pmg_norsk_hydro_rjukan_plant", "pmg_reliance_jamnagar_refinery",
        "pmg_romanian_star_ploiesti_refinery", "pmg_sibur_tobolsk_complex", "pmg_standard_oil_refinery",
        "pmg_steel_brothers_syriam_depot", "pmg_turkish_petroleum_kirkuk_depot",
        "pmg_uniao_fabril_barreiro_plant", "pmg_west_ural_oil_depot"), Decimal("0.2")),
    **dict.fromkeys((
        "pmg_synthetic_dyes", "pmg_synthetic_rubber", "pmg_synthetic_silk", "pmg_ig_farben_buna_werke",
        "pmg_jsr_yokkaichi_complex", "pmg_generic_dye_fiber_park",
        "pmg_base_building_motor_industry"), Decimal("0.1")),
}
# The plastics methods share their groups with glass furnaces, which burn all they buy.
BURNED_METHODS = dict.fromkeys(("pm_houseware_plastics", "pm_injection_molding", "pm_blow_molding",
                                "pm_massed_produced_plastics"), Decimal("0.1"))
# Emissions that aren't burnt fuel. Each rate is a parameter in FACTORS, in
# display units: a flat figure a level, or one for each unit of a goods flow.
#   building -> (its group, parameter)
PROCESS_FLAT_GROUPS = {
    "building_livestock_ranch": ("pmg_base_building_livestock_ranch", "gw_emission_livestock_ranch"),
    "building_rice_farm": ("pmg_base_building_rice_farm", "gw_emission_rice_farm"),
}
#   method -> parameter. The later construction methods build with nanomaterials.
PROCESS_FLAT_METHODS = dict.fromkeys(("pm_reinforced_concrete_buildings", "pm_advanced_construction"),
                                     "gw_emission_cement")
#   building -> (goods flow, parameter). Only a positive flow counts.
PROCESS_FLOWS = {
    "building_coal_mine": ("goods_output_coal_add", "gw_emission_leak_coal"),
    "building_oil_rig": ("goods_output_oil_add", "gw_emission_leak_oil"),
}
# Fields, by building group: the nitrogen in the chemicals they spread.
FIELD_BUILDING_GROUPS = {"bg_agriculture", "bg_staple_crops", "bg_plantations", "bg_rubber"}
FIELD_FLOW = ("goods_input_fertilizer_add", "gw_emission_field_chemicals")
# A definition, with any of the six merge directives (paradox_file_parser).
_DEFINITION = re.compile(
    r"(?m)^((?:" + "|".join(map(re.escape, directive_prefixes)) + r")?[\w-]+)\s*=\s*\{")


def unwrap(value):
    return value[1] if isinstance(value, tuple) and len(value) == 2 else value


def load_state(root):
    from mod_state import ModState, VANILLA_COMMON_DIRS
    from vanilla_parsed import load

    kinds = ("Buildings", "PM Groups", "PMs", "Buy Packages", "Goods", "Pop Needs", "Pop Types")
    snapshot = load(str(root / "vanilla_parsed"))
    state = ModState(
        {kind: "/nonexistent" for kind in kinds},
        {kind: str(root / "common" / VANILLA_COMMON_DIRS[kind]) for kind in kinds},
        vanilla_data=snapshot.data,
    )
    if state.parse_failures:
        raise ValueError(f"Cannot derive emissions from an incomplete parse: {state.parse_failures}")
    return state


def netted_fuel(name, method):
    """Fuel `name` burns out of its own output (see NETTED_FUEL), checked against its recipe.

    A method that already lists the fuel as an input would count it twice, so a
    vanilla change that adds the input to one of these methods fails loudly
    here instead of doubling the emissions.
    """
    netted = NETTED_FUEL.get(name, {})
    building = unwrap(unwrap(method).get("building_modifiers", {}))
    workforce = unwrap(building.get("workforce_scaled", {}))
    for fuel in netted:
        if Decimal(unwrap(workforce.get(f"goods_input_{fuel}_add", 0))):
            raise ValueError(f"{name} lists a {fuel} input and also nets {fuel} from its output; "
                             "remove it from NETTED_FUEL")
    return netted


def burned_shares(groups):
    """{method: share of its coal and oil that is burned}, for methods below 1."""
    if groups and (unknown := BURNED_GROUPS.keys() - groups.keys()):
        raise ValueError(f"Raw-material groups are not defined: {sorted(unknown)}")
    shares, whole = dict(BURNED_METHODS), set()
    for group, data in groups.items():
        for name in unwrap(unwrap(data)["production_methods"]):
            if group in BURNED_GROUPS:
                if shares.setdefault(name, BURNED_GROUPS[group]) != BURNED_GROUPS[group]:
                    raise ValueError(f"{name} has two burned shares")
            else:
                whole.add(name)
    if mixed := (shares.keys() - BURNED_METHODS.keys()) & whole:
        raise ValueError(f"Methods in a raw-material group and in another: {sorted(mixed)}")
    return shares


def process_amounts(state, parameters):
    """{method: display units a level} given off without burning fuel."""
    methods = state.mod_parsers["PMs"].data
    groups = state.mod_parsers["PM Groups"].data
    def rate(parameter):
        value = Decimal(unwrap(parameters[parameter]))
        if not value.is_finite() or value < 0:
            raise ValueError(f"Invalid emission rate {parameter}: {value}")
        return value
    def flow(name, key):
        building = unwrap(unwrap(methods[name]).get("building_modifiers", {}))
        amount = Decimal(unwrap(unwrap(building.get("workforce_scaled", {})).get(key, 0)))
        return max(amount, Decimal(0))
    amounts = {}
    for building, data in state.mod_parsers["Buildings"].data.items():
        for group in unwrap(unwrap(data).get("production_method_groups", [])):
            if group.startswith("pmg_carbon_capture_"):  # buys chemicals for its scrubbers
                continue
            for name in unwrap(unwrap(groups[group])["production_methods"]):
                total = Decimal(0)
                if PROCESS_FLAT_GROUPS.get(building, ("",))[0] == group:
                    total += rate(PROCESS_FLAT_GROUPS[building][1])
                if name in PROCESS_FLAT_METHODS:
                    total += rate(PROCESS_FLAT_METHODS[name])
                if building in PROCESS_FLOWS:
                    key, parameter = PROCESS_FLOWS[building]
                    total += flow(name, key) * rate(parameter)
                if unwrap(unwrap(data).get("building_group", "")) in FIELD_BUILDING_GROUPS:
                    total += flow(name, FIELD_FLOW[0]) * rate(FIELD_FLOW[1])
                total = total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                if amounts.setdefault(name, total) != total:
                    raise ValueError(f"{name} would need a different process figure in {building}")
    return {name: amount for name, amount in amounts.items() if amount}


def recipe_emissions(method, factors, display_scale=Decimal(1000), netted=None, burned=Decimal(1)):
    building = unwrap(unwrap(method).get("building_modifiers", {}))
    workforce = unwrap(building.get("workforce_scaled", {}))
    total = Decimal(0)
    for fuel, factor in factors.items():
        amount = Decimal(unwrap(workforce.get(f"goods_input_{fuel}_add", 0)))
        if not amount.is_finite() or amount < 0:
            raise ValueError(f"Invalid merged {fuel} input: {amount}")
        total += (amount + (netted or {}).get(fuel, 0)) * factor
    return (total * burned * display_scale / 10000).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _mask(text):
    return re.sub(r'"[^"\\]*(?:\\.[^"\\]*)*"|#[^\n]*',
                  lambda match: " " * len(match[0]), text)


def _end(text, opening):
    depth = 0
    for index in range(opening, len(text)):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return index + 1
    raise ValueError("Unbalanced production method")


def _with_state_modifier(block, amount, *, modifier, label="state accounting"):
    pattern = re.compile(r"(?m)^([\t ]*)" + modifier + r"\s*=\s*(-?[\d.]+)[^\n]*\n")
    matches = list(pattern.finditer(block))
    if len(matches) > 1:
        raise ValueError("Duplicate generated state credits")
    if matches:
        match = matches[0]
        if Decimal(match[2]) == amount:
            return block
        line = f"{match[1]}{modifier} = {amount:.2f} # AUTO-GENERATED: {label}\n" if amount else ""
        return block[:match.start()] + line + block[match.end():]
    if not amount:
        return block
    masked = _mask(block)
    state = re.search(r"\bstate_modifiers\s*=\s*\{", masked)
    if state:
        end = _end(masked, state.end() - 1)
        workforce = re.search(r"\bworkforce_scaled\s*=\s*\{", masked[state.end():end])
        if workforce is None:
            index = end - 1
            return (block[:index] + "\tworkforce_scaled = {\n"
                    f"\t\t\t{modifier} = {amount:.2f} # AUTO-GENERATED: {label}\n\t\t}}\n\t" + block[index:])
        index = state.end() + workforce.end()
        return (block[:index] + f"\n\t\t\t{modifier} = {amount:.2f}"
                f" # AUTO-GENERATED: {label}" + block[index:])
    index = block.index("{") + 1
    return (block[:index] + "\n\tstate_modifiers = {\n\t\tworkforce_scaled = {\n"
            f"\t\t\t{modifier} = {amount:.2f} # AUTO-GENERATED: {label}\n"
            "\t\t}\n\t}\n" + block[index:])


def plan_outputs(state, root):
    parser = ParadoxFileParser()
    parser.parse_file(str(root / FACTORS))
    factors = {fuel: Decimal(unwrap(parser.data[f"gw_emission_factor_{fuel}"]))
               for fuel in ("coal", "oil")}
    if any(not factor.is_finite() or factor < 0 for factor in factors.values()):
        raise ValueError("Emission factors must be finite and nonnegative")
    display_scale = Decimal(unwrap(parser.data["gw_emission_display_scale"]))
    if not display_scale.is_finite() or display_scale <= 0:
        raise ValueError("Emissions display scale must be finite and positive")
    methods = state.mod_parsers["PMs"].data
    groups = state.mod_parsers["PM Groups"].data
    buildings = state.mod_parsers["Buildings"].data
    covered = set()
    for building in buildings.values():
        for group in unwrap(unwrap(building).get("production_method_groups", [])):
            covered.update(unwrap(unwrap(groups[group])["production_methods"]))
    if unknown := NETTED_FUEL.keys() - methods.keys():
        raise ValueError(f"Netted-fuel methods are not defined: {sorted(unknown)}")
    if unknown := EXEMPT_METHODS.keys() - methods.keys():
        raise ValueError(f"Emissions-exempt methods are not defined: {sorted(unknown)}")
    shares = burned_shares(groups)
    amounts = {name: Decimal(0) if name in EXEMPT_METHODS else
               recipe_emissions(methods[name], factors, display_scale, netted_fuel(name, methods[name]),
                                shares.get(name, Decimal(1)))
               for name in covered}
    process = process_amounts(state, parser.data)
    fuel_methods = sum(bool(amount) for amount in amounts.values())
    credits = {}
    for name, fuel in SYNTHETIC_CREDITS.items():
        workforce = unwrap(unwrap(unwrap(methods[name])["building_modifiers"])["workforce_scaled"])
        output = Decimal(unwrap(workforce[f"goods_output_{fuel}_add"]))
        if not output.is_finite() or output <= 0:
            raise ValueError(f"Invalid synthetic {fuel} output: {output}")
        credits[name] = (output * factors[fuel] * display_scale / 10000).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP)
        amounts[name] = recipe_emissions(methods[name], factors, display_scale) - credits[name]
    for name, (fuel, parameter) in REMOVALS.items():
        if name not in methods:
            raise ValueError(f"Missing removal method: {name}")
        capacity = Decimal(unwrap(parser.data[parameter]))
        if not capacity.is_finite() or capacity <= 0:
            raise ValueError(f"Invalid carbon removal capacity: {capacity}")
        credits[name] = (capacity * factors[fuel] * display_scale / 10000).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP)
    outputs, owned = {}, set()
    for path in sorted((root / "common/production_methods").rglob("*.txt")):
        if path == root / OUTPUT or path.name == "carbon_capture_generated_pms.txt":
            continue
        original = path.read_text(encoding="utf-8-sig")
        masked = _mask(original)
        edits = []
        for match in _DEFINITION.finditer(masked):
            directive, name = parser._split_directive(match[1])
            if directive in INJECT_DIRECTIVES:
                continue
            if name in owned:
                raise ValueError(f"Duplicate owned production method: {name}")
            owned.add(name)
            end = _end(masked, match.end() - 1)
            block = original[match.start():end]
            replacement = _with_state_modifier(block, amounts.get(name, Decimal(0)),
                                               modifier=STATE_MODIFIER, label="industrial emissions")
            replacement = _with_state_modifier(replacement, process.get(name, Decimal(0)),
                                               modifier=PROCESS_MODIFIER, label="process emissions")
            for obsolete in OBSOLETE_MODIFIERS:
                # A zero amount deletes the line, whichever block holds it.
                replacement = _with_state_modifier(replacement, Decimal(0), modifier=obsolete)
            if name in credits:
                atmospheric = credits[name] if name in REMOVALS else Decimal(0)
                replacement = _with_state_modifier(replacement, atmospheric, modifier=ATMOSPHERIC_MODIFIER,
                                                 label="atmospheric removal")
            if replacement != block:
                edits.append((match.start(), end, replacement))
        result = original
        for start, end, replacement in reversed(edits):
            result = result[:start] + replacement + result[end:]
        if result != original:
            outputs[path.relative_to(root)] = result
    if missing := credits.keys() - owned:
        raise ValueError(f"Removal methods must have owned definitions: {sorted(missing)}")
    lines = ["# AUTO-GENERATED by gen_carbon_capture_pms.py; do not edit.",
             "# Workforce-scaled fuel and process emissions, in display units, for covered vanilla PMs.",
             "# Mod-owned and REPLACEd recipes carry the same generated fields in place.", ""]
    for name in sorted(amounts.keys() | process.keys()):
        figures = [(modifier, figure) for modifier, figure in
                   ((STATE_MODIFIER, amounts.get(name)), (PROCESS_MODIFIER, process.get(name))) if figure]
        if not figures or name in owned:
            continue
        if name not in state.base_parsers["PMs"].data:
            raise ValueError(f"Cannot INJECT into a non-vanilla method: {name}")
        for fuel, burn in NETTED_FUEL.get(name, {}).items():
            lines.append(f"# {burn:g} {fuel} burned from this method's own output; its recipe lists no {fuel} input.")
        lines.extend([f"INJECT:{name} = {{", "\tstate_modifiers = {", "\t\tworkforce_scaled = {",
                      *(f"\t\t\t{modifier} = {figure:.2f}" for modifier, figure in figures), "\t\t}", "\t}", "}", ""])
    outputs[OUTPUT] = "\n".join(lines)
    return outputs, fuel_methods
