#!/usr/bin/env python3
"""Write the game_qa setups for the Moon variant (run in the played country's scope; play the USA)."""

import re
import sys
from pathlib import Path

HERE = Path(__file__).parent / "setups"
S = [
    "STATE_MOON_IMBRIUM",
    "STATE_MOON_SERENITATIS",
    "STATE_MOON_TRANQUILLITATIS",
    "STATE_MOON_PROCELLARUM",
]
variant = Path(sys.argv[1]) if len(sys.argv) > 1 else None


def out(name, body):
    HERE.mkdir(exist_ok=True)
    (HERE / f"{name}.txt").write_text("\ufeff" + body, encoding="utf-8", newline="\n")


def yes_no(scope, trigger, label):
    return (f'\t{scope} ?= {{ if = {{ limit = {{ {trigger} }} debug_log = "TE_MOON {label}=yes" }} '
            f'else = {{ debug_log = "TE_MOON {label}=no" }} }}\n')  # fmt: skip


def number(scope, value, label):
    return (f"\tset_global_variable = {{ name = te_moon_n value = -1 }}\n\t{scope} ?= {{ set_global_variable = {{ name = te_moon_n value = {value} }} }}\n"
            f"\tdebug_log = \"TE_MOON {label}=[GetGlobalVariable('te_moon_n').GetValue|2]\"\n")  # fmt: skip


read = '\tdebug_log = "TE_MOON ---- read"\n'
for s in S:
    for tag in ("LUN", "USA", "GBR"):
        r, k = f"s:{s}.region_state:{tag}", f"{s[11:].lower()}.{tag}"
        read += yes_no(r, "always = yes", f"{k}.exists")
        if tag != "LUN":
            read += yes_no(r, "is_isolated_from_market = yes", f"{k}.isolated")
            read += yes_no(r, "is_coastal = yes", f"{k}.coastal")
            read += number(r, "market_access", f"{k}.market_access")
            read += yes_no(r, "has_building = building_port", f"{k}.port")
        read += number(r, "state_population", f"{k}.population")
for tag in ("USA", "GBR"):
    for target in ("LUN", "GBR", "USA"):
        if tag != target:
            read += yes_no(
                f"c:{tag}",
                f"has_military_reach = {{ target = c:{target} min_reach = 0.01 }}",
                f"{tag}.reach.{target}",
            )
read += yes_no(
    "s:STATE_FLORIDA.region_state:USA",
    "has_building = building_te_spaceport",
    "spaceport",
)
out("moon_read", read)


def settle(state, tag, provinces=None):
    """Hand a Moon state to `tag` with people, a port, a mine and barracks. With `provinces`, make the state first: a
    save from before the Moon has no country there, so its provinces belong to nobody."""
    take = f"\ts:{state}.region_state:LUN ?= {{ set_state_owner = c:{tag} }}\n"
    if provinces:
        take = f"\ts:{state} = {{ create_state = {{ country = c:{tag} owned_provinces = {{ {provinces} }} }} }}\n"
    return (
        (
            take + f"\ts:{state}.region_state:{tag} ?= {{\n"
            f"\t\tcreate_pop = {{ culture = c:{tag}.culture size = 60000 }}\n"
            "\t\tcreate_building = { building = building_port level = 2 }\n"
            "\t\tcreate_building = { building = building_iron_mine level = 3 }\n"
            "\t\tcreate_building = { building = building_barracks level = 5 }\n\t}\n"
        )
        .replace("c:USA.culture", "cu:yankee")
        .replace("c:GBR.culture", "cu:british")
    )


out(
    "moon_settle",
    settle(S[0], "USA")
    + settle(S[3], "USA")
    + settle(S[1], "GBR")
    + settle(S[2], "GBR"),
)
out(
    "moon_spaceport",
    "\ts:STATE_FLORIDA.region_state:USA ?= { create_building = { building = building_te_spaceport level = 1 } }\n",
)
out("moon_war", "\tc:USA ?= { create_diplomatic_play = { name = te_moon_war type = dp_conquer_state "
    "target_state = s:STATE_MOON_SERENITATIS.region_state:GBR war = yes } }\n")  # fmt: skip
if variant:
    regions = (variant / "map_data/state_regions/zz_te_moon.txt").read_text(
        encoding="utf-8-sig"
    )
    land = {
        m[1]: m[2].replace('"', "").strip()
        for m in re.finditer(
            r"(STATE_\w+) = \{.*?provinces = \{([^}]*)\}", regions, re.S
        )
    }
    out(
        "moon_settle_old_save",
        settle(S[0], "USA", land[S[0]]) + settle(S[1], "GBR", land[S[1]]),
    )
if (
    variant
):  # two provinces that face each other across the Imbrium / Serenitatis border
    text = (variant / "map_data/state_regions/zz_te_moon.txt").read_text(
        encoding="utf-8-sig"
    )
    city = {
        m[1]: m[2]
        for m in re.finditer(r"(STATE_\w+) = \{.*?city = \"(x\w+)\"", text, re.S)
    }
    front = f"p:{city[S[1]]}.front"
    out("moon_front", f"\tc:USA ?= {{ random_scope_army = {{ limit = {{ exists = {front} }} teleport_to_front = {front} }} }}\n"
        f"\tc:GBR ?= {{ random_scope_army = {{ limit = {{ exists = {front} }} teleport_to_front = {front} }} }}\n"
        + yes_no(f"p:{city[S[1]]}", f"exists = {front}", "front_at_serenitatis_city")
        + yes_no("c:USA", "any_scope_war = { any_scope_front = { always = yes } }", "war_has_a_front"))  # fmt: skip
