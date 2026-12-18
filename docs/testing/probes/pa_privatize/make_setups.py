"""Write the game_qa setups for the Directed Privatization probe (PR #2635, merged).

Run: python3 docs/testing/probes/pa_privatize/make_setups.py  (writes the .txt setups beside it).
Belgium, a fresh 1836 save with te_private_actors_rule switched on, advanced past the first month so the firms exist.
- pzp_prep: the government gets 3 levels of steel mill in Wallonia (beside John Cockerill's 2: a mixed site) and
  3 levels of tooling workshop in Flanders (government only), and Cockerill gets Funds to buy with. Then a reading.
- pzp_read: one reading, TE_PZP lines in debug.log: each site's level, the government's and Cockerill's levels,
  the treasury, Cockerill's Funds, reserve and Favor.
"""
from pathlib import Path

HERE = Path(__file__).parent
MAXN = 15
BOM = "﻿"
FUNDS = 2000000

SITES = {
    "mill": ("STATE_WALLONIA", "building_steel_mill"),
    "shop": ("STATE_FLANDERS", "building_tooling_workshop"),
}
HQ = "s:STATE_WALLONIA.region_state:BEL.b:building_company_john_cockerill"
FIRM = "every_company = { limit = { is_company_type = company_type:company_john_cockerill } "


def ladder(var, scope, trig_fmt, values):
    """set var to the highest value v for which trig_fmt.format(v) holds in scope."""
    out = [f"\tset_global_variable = {{ name = {var} value = -1 }}"]
    for v in values:
        out.append(f"\t{scope} ?= {{ if = {{ limit = {{ {trig_fmt.format(v)} }} "
                   f"set_global_variable = {{ name = {var} value = {v} }} }} }}")
    return out


def gv(name, d=0):
    return f"[GetGlobalVariable('{name}').GetValue|{d}]"


def reading(tag):
    lines = [f"\t# reading {tag}"]
    for key, (state, btype) in SITES.items():
        b = f"s:{state}.region_state:BEL.b:{btype}"
        p = f"qapz_{key}"
        lines.append(f"\tset_global_variable = {{ name = {p}_l value = -1 }}")
        lines.append(f"\t{b} ?= {{ set_global_variable = {{ name = {p}_l value = level }} }}")
        lines += ladder(f"{p}_gov", b, "levels_owned_by_country = {{ target = c:BEL value >= {} }}", range(0, MAXN + 1))
        lines += ladder(f"{p}_firm", HQ, "num_building_assets_of_type = {{ type = " + btype + " value >= {} }}",
                        range(0, MAXN + 1))
        lines.append(f"\tset_global_variable = {{ name = {p}_q value = 0 }}")
        lines.append(f"\t{b} ?= {{ if = {{ limit = {{ can_queue_building_levels = 1 }} "
                     f"set_global_variable = {{ name = {p}_q value = 1 }} }} }}")
        lines.append(f'\tdebug_log = "TE_PZP {tag} {key} {btype} level={gv(p + "_l")} gov={gv(p + "_gov")} '
                     f'cockerill={gv(p + "_firm")} can_queue={gv(p + "_q")}"')
    lines.append("\tset_global_variable = { name = qapz_gold value = gold_reserves }")
    for n in ("init", "funds", "res", "fv"):
        lines.append(f"\tset_global_variable = {{ name = qapz_{n} value = -1 }}")
    lines.append("\t" + FIRM + "set_global_variable = { name = qapz_init value = 0 } "
                 "if = { limit = { has_variable = te_pa_init } set_global_variable = { name = qapz_init value = 1 } } "
                 "if = { limit = { has_variable = te_pa_funds } set_global_variable = { name = qapz_funds value = var:te_pa_funds } } "
                 "set_global_variable = { name = qapz_res value = te_pa_st_reserve_value } "
                 "if = { limit = { has_variable = te_pa_fv } set_global_variable = { name = qapz_fv value = var:te_pa_fv } } }")
    lines.append(f'\tdebug_log = "TE_PZP {tag} firm init={gv("qapz_init")} funds={gv("qapz_funds")} '
                 f'reserve={gv("qapz_res")} favor={gv("qapz_fv", 1)} treasury={gv("qapz_gold")} '
                 f'date=[TimeKeeper.GetCurrentDate.GetString]"')
    return lines


def write(name, header, body):
    (HERE / f"{name}.txt").write_text(BOM + f"# {header}\n" + "\n".join(body) + "\n", encoding="utf-8")


prep = [
    "\ts:STATE_WALLONIA.region_state:BEL = {",
    "\t\tcreate_building = { building = building_steel_mill add_ownership = { country = { country = c:BEL levels = 3 } } }",
    "\t}",
    "\ts:STATE_FLANDERS.region_state:BEL = {",
    "\t\tcreate_building = { building = building_tooling_workshop add_ownership = { country = { country = c:BEL levels = 3 } } }",
    "\t}",
    "\t" + FIRM + f"if = {{ limit = {{ has_variable = te_pa_init }} te_pa_income = {{ AMOUNT = {FUNDS} SRC = other }} }} }}",
] + reading("prep")
write("pzp_prep", "Prep: government steel mill 3 in Wallonia (beside Cockerill's 2), government tooling workshop 3 "
      f"in Flanders, Cockerill +{FUNDS} Funds (only once its record exists). Then a reading.", prep)
write("pzp_read", "A reading: each site's level and owners, the treasury, Cockerill's Funds, reserve and Favor.",
      reading("read"))
