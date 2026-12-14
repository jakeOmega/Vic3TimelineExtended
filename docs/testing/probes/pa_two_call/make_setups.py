"""Write the game_qa setups for the two-call read-and-set probe (Directed Privatization's Step 0).

Run: python3 docs/testing/probes/pa_two_call/make_setups.py  (writes the .txt setups beside it).
Belgium, a fresh 1836 save. Two subjects, each government 3 and John Cockerill 2 (level 5) after the prep:
- A: Cockerill's level-2 steel mill in Wallonia, with 3 government levels added and Bessemer active.
- B: a new tooling workshop in Flanders, government 3 then Cockerill 2.
Case 1 (shrink, on A): Cockerill set to 1, the level read, C = L0 - L1 + 1, then Cockerill C + 1 and
the government G - 1 in one block. Case 2 (grow, on B): Cockerill set to L0, C = 2 L0 - L1, then the same.
Every reading goes to a global variable and one debug_log line, TE_PA2C, per reading point.
"""
from pathlib import Path

HERE = Path(__file__).parent
MAXN = 12
BOM = "﻿"

SUBJ = {
    "a": ("STATE_WALLONIA", "building_steel_mill"),
    "b": ("STATE_FLANDERS", "building_tooling_workshop"),
}
HQ = "s:STATE_WALLONIA.region_state:BEL.b:building_company_john_cockerill"


def ladder(var, scope, trig_fmt, values):
    """set_variable var to the highest value v for which trig_fmt.format(v) holds in scope."""
    out = [f"\tset_global_variable = {{ name = {var} value = -1 }}"]
    for v in values:
        out.append(f"\t{scope} ?= {{ if = {{ limit = {{ {trig_fmt.format(v)} }} "
                   f"set_global_variable = {{ name = {var} value = {v} }} }} }}")
    return out


def reading(tag, key):
    state, btype = SUBJ[key]
    b = f"s:{state}.region_state:BEL.b:{btype}"
    p = f"qa2c_{tag}"
    lines = [f"\t# reading {tag} of subject {key.upper()} ({btype} in {state})"]
    lines.append(f"\tset_global_variable = {{ name = {p}_l value = -1 }}")
    lines.append(f"\t{b} ?= {{ set_global_variable = {{ name = {p}_l value = level }} "
                 f"set_global_variable = {{ name = {p}_occ value = occupancy }} "
                 f"set_global_variable = {{ name = {p}_gov value = country_ownership_fraction }} }}")
    lines += ladder(f"{p}_cash", b, "cash_reserves_ratio >= {}", [x / 20 for x in range(0, 21)])
    lines += ladder(f"{p}_cl", b, "levels_owned_by_country = {{ target = c:BEL value >= {} }}", range(0, MAXN + 1))
    lines += ladder(f"{p}_hq", HQ, "num_building_assets_of_type = {{ type = " + btype + " value >= {} }}",
                    range(0, MAXN + 1))
    pm = "pm_bessemer_process" if key == "a" else None
    lines.append(f"\tset_global_variable = {{ name = {p}_pm value = 0 }}")
    if pm:
        lines.append(f"\t{b} ?= {{ if = {{ limit = {{ has_active_production_method = {pm} }} "
                     f"set_global_variable = {{ name = {p}_pm value = 1 }} }} }}")
    lines.append(f"\t{b} ?= {{ if = {{ limit = {{ can_queue_building_levels = 1 }} "
                 f"set_global_variable = {{ name = {p}_canq value = 1 }} }} }}")
    gv = lambda n, d=3: f"[GetGlobalVariable('{p}_{n}').GetValue|{d}]"  # noqa: E731
    lines.append(
        f'\tdebug_log = "TE_PA2C {tag} {key.upper()} level={gv("l", 0)} occ={gv("occ")} gov_frac={gv("gov")} '
        f'cash_ratio>={gv("cash", 2)} bel_levels={gv("cl", 0)} hq_assets={gv("hq", 0)} bessemer={gv("pm", 0)} '
        f'can_queue={gv("canq", 0)} date=[TimeKeeper.GetCurrentDate.GetString]"')
    return lines


def own_block(btype, firm, gov):
    return (f"create_building = {{ building = {btype} add_ownership = {{ "
            f"company = {{ type = company_john_cockerill country = c:BEL levels = {firm} }} "
            + (f"country = {{ country = c:BEL levels = {gov} }} " if gov is not None else "")
            + "} }")


def dispatch(key, firm_var, gov_var, firm_add, gov_sub):
    """In the subject's state: the literal block for (firm_var + firm_add, gov_var - gov_sub)."""
    state, btype = SUBJ[key]
    out = [f"\ts:{state}.region_state:BEL = {{"]
    first = True
    for c in range(0, MAXN + 1):
        for g in ([None] if gov_var is None else range(gov_sub, MAXN + 1)):
            lim = f"global_var:{firm_var} = {c}" + ("" if g is None else f" global_var:{gov_var} = {g}")
            kw = "if" if first else "else_if"
            first = False
            gov_n = None if g is None else g - gov_sub
            out.append(f"\t\t{kw} = {{ limit = {{ {lim} }} {own_block(btype, c + firm_add, gov_n)} }}")
    out.append(f'\t\telse = {{ debug_log = "TE_PA2C {key.upper()} no branch for the counts read" }}')
    out.append("\t}")
    return out


def write(name, lines, head):
    (HERE / f"{name}.txt").write_text(BOM + f"# {head}\n" + "\n".join(lines) + "\n", encoding="utf-8")


def main():
    write("pa2c_prep", [
        "\tadd_technology_researched = bessemer_process",
        "\ts:STATE_WALLONIA.region_state:BEL = {",
        "\t\tcreate_building = { building = building_steel_mill add_ownership = { country = { country = c:BEL levels = 3 } } }",
        "\t\tactivate_production_method = { building_type = building_steel_mill production_method = pm_bessemer_process }",
        "\t}",
        "\ts:STATE_FLANDERS.region_state:BEL = {",
        "\t\tcreate_building = { building = building_tooling_workshop add_ownership = { country = { country = c:BEL levels = 3 } } }",
        "\t}",
        "\ts:STATE_FLANDERS.region_state:BEL = {",
        "\t\tcreate_building = { building = building_tooling_workshop add_ownership = { company = { type = company_john_cockerill country = c:BEL levels = 2 } } }",
        "\t}",
        *reading("prep", "a"), *reading("prep", "b"),
    ], "Prep: subject A (Wallonia steel mill, government +3 beside Cockerill's 2, Bessemer) and B (Flanders workshop, government 3 then Cockerill 2). Then advance 60 days.")
    write("pa2c_read", [*reading("before", "a"), *reading("before", "b")],
          "Both subjects read (run before the cases, and again 7 days after them as the week-on reading).")
    state, btype = SUBJ["a"]
    a = f"s:{state}.region_state:BEL.b:{btype}"
    write("pa2c_shrink", [
        f"\t{a} ?= {{ set_global_variable = {{ name = qa2c_l0 value = level }} "
        f"set_global_variable = {{ name = qa2c_g value = {{ value = country_ownership_fraction multiply = level round = yes }} }} }}",
        f"\ts:{state}.region_state:BEL = {{ {own_block(btype, 1, None)} }}",
        *reading("mid", "a"),
        f"\t{a} ?= {{ set_global_variable = {{ name = qa2c_l1 value = level }} }}",
        "\tset_global_variable = { name = qa2c_c value = { value = global_var:qa2c_l0 subtract = global_var:qa2c_l1 add = 1 } }",
        '\tdebug_log = "TE_PA2C shrink A L0=[GetGlobalVariable(\'qa2c_l0\').GetValue|0] L1=[GetGlobalVariable(\'qa2c_l1\').GetValue|0] '
        'C=[GetGlobalVariable(\'qa2c_c\').GetValue|0] G=[GetGlobalVariable(\'qa2c_g\').GetValue|0] (expect 5 4 2 3)"',
        *dispatch("a", "qa2c_c", "qa2c_g", 1, 1),
        *reading("after", "a"),
    ], "Case 1, shrink-probe and restore, on subject A: expect after = level 5, Cockerill 3, government 2, occupancy, Bessemer and cash kept.")
    state, btype = SUBJ["b"]
    b = f"s:{state}.region_state:BEL.b:{btype}"
    write("pa2c_grow", [
        f"\t{b} ?= {{ set_global_variable = {{ name = qa2c_gl0 value = level }} "
        f"set_global_variable = {{ name = qa2c_gg value = {{ value = country_ownership_fraction multiply = level round = yes }} }} }}",
        *dispatch("b", "qa2c_gl0", None, 0, 0),
        *reading("mid", "b"),
        f"\t{b} ?= {{ set_global_variable = {{ name = qa2c_gl1 value = level }} }}",
        "\tset_global_variable = { name = qa2c_gc value = { value = global_var:qa2c_gl0 multiply = 2 subtract = global_var:qa2c_gl1 } }",
        '\tdebug_log = "TE_PA2C grow B L0=[GetGlobalVariable(\'qa2c_gl0\').GetValue|0] L1=[GetGlobalVariable(\'qa2c_gl1\').GetValue|0] '
        'C=[GetGlobalVariable(\'qa2c_gc\').GetValue|0] G=[GetGlobalVariable(\'qa2c_gg\').GetValue|0] (expect 5 8 2 3)"',
        *dispatch("b", "qa2c_gc", "qa2c_gg", 1, 1),
        *reading("after", "b"),
    ], "Case 2, grow-probe and restore, on subject B: expect after = level 5, Cockerill 3, government 2, occupancy and cash kept.")


if __name__ == "__main__":
    main()
