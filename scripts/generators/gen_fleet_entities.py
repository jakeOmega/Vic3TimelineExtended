#!/usr/bin/env python3
"""One-shot generator for gfx/map/fleet_entities/02_extra_fleet_entities.txt.

Extracts vanilla fleet_entity blocks from vic3's 01_fleet_entities.txt and
emits one per mod ship_type (GitHub issue #120). Each block starts as a copy
of its row's vanilla template with two key substitutions:
  - top-level key (e.g. `ship_type_destroyer = {` -> `ship_type_asw_destroyer = {`)
  - inner `ship_type = ship_type_destroyer` -> `ship_type = ship_type_asw_destroyer`

A row with no third element keeps every other line (entity, vfx_entity, attach,
locator, damage_decal_positions) verbatim, so the ship renders with the vanilla
template's 3D model.

A row whose third element names an entry of MODELS gets the mod's own model
(issue #2228): the base `entity`, `motion_intensity` and `max_wind_lean` come
from the model, vanilla's attach blocks are replaced by the model's, and the
flagship signal flags are dropped (vanilla's hang from vanilla's mast). The
template still supplies the VFX entities, the foam locator and the damage decal
positions, which suit a model of about the template's size. The models
themselves are built by scripts/ship_models/build_ship_model.py.

Run from repo root: `python3 scripts/generators/gen_fleet_entities.py`.
Re-run safe: overwrites the output file in place.
"""

import re
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
from path_constants import mod_path, vanilla_source_repo_path  # noqa: E402

VANILLA = (
    Path(vanilla_source_repo_path) / "game" / "gfx" / "map" / "fleet_entities" / "01_fleet_entities.txt"
)
OUT = Path(mod_path) / "gfx" / "map" / "fleet_entities" / "02_extra_fleet_entities.txt"

# (mod_ship_type, vanilla_template_block[, model]) — per #120 mapping + plan judgments.
# The optional third element names an entry of MODELS (#2228). Keep this a literal list:
# roster_membership_audit reads it with ast.literal_eval.
SHIPS = [
    ("ship_type_asw_destroyer",                          "ship_type_destroyer"),
    ("ship_type_guided_missile_ship",                    "ship_type_destroyer", "te_destroyer_modern"),
    ("ship_type_pulsed_laser_escort",                    "ship_type_destroyer"),
    ("ship_type_nuclear_submarine",                      "ship_type_submarine"),
    ("ship_type_stealth_attack_submarine",               "ship_type_submarine"),
    ("ship_type_autonomous_swarm_submarine",             "ship_type_submarine"),
    ("ship_type_nuclear_supercarrier",                   "ship_type_aircraft_carrier", "te_carrier_modern"),
    ("ship_type_fleet_carrier",                          "ship_type_aircraft_carrier", "te_carrier_modern_fleet"),
    ("ship_type_arsenal_ship",                           "ship_type_super_dreadnought"),
    ("ship_type_antimatter_battleship",                  "ship_type_super_dreadnought"),
    ("ship_type_hypersonic_missile_platform",            "ship_type_super_dreadnought"),
    ("ship_type_stealth_battlecruiser",                  "ship_type_dreadnought"),
    ("ship_type_networked_air_defense_cruiser",          "ship_type_light_cruiser"),
    ("ship_type_swarm_coordination_vessel",              "ship_type_light_cruiser"),
    ("ship_type_amphibious_assault_ship",                "ship_type_troop_ship"),
    ("ship_type_marine_assault_ship",                    "ship_type_troop_ship"),
    ("ship_type_expeditionary_sea_base",                 "ship_type_troop_ship"),
    ("ship_type_expeditionary_fast_transport",           "ship_type_troop_ship"),
    ("ship_type_orbital_support_amphibious_mothership",  "ship_type_troop_ship"),
]

@dataclass(frozen=True)
class Weapon:
    """One modification level's entity on a locator."""
    entity: str
    fire_angle: int | None = None   # yaw the attachment turns to in the combat state
    disabled: bool = False          # static: never changes state


@dataclass(frozen=True)
class Attach:
    locator: str                    # a locator in the model's base mesh
    slot_type: str
    levels: tuple                   # one Weapon (or None: nothing) per modification level


@dataclass(frozen=True)
class Model:
    entity: str                     # the base entity (.asset under gfx/models/military/navy_modular/)
    attach: tuple
    motion_intensity: float | None = None
    max_wind_lean: float | None = None


_GUN = Weapon("te_gun_naval_127_entity", fire_angle=90)
_CIWS = Weapon("te_ciws_entity", fire_angle=90)

MODELS = {
    # gfx/models/military/navy_modular/te_destroyer_modern/ and te_weapons_modern/
    # Motion below vanilla's destroyer (0.7, 3): a modern destroyer is several times its
    # displacement and carries no rigging, so it rolls and leans less. Every gun level shows
    # the main gun and the fore close-in gun; the after one comes with the medium level.
    "te_destroyer_modern": Model(
        entity="te_destroyer_modern_base_entity",
        motion_intensity=0.6,
        max_wind_lean=2,
        attach=(
            Attach("root", "ship_mod_slot_armor", ("te_destroyer_modern_hull_entity",) * 3),
            Attach("gun_fore", "ship_mod_slot_guns", (_GUN, _GUN, _GUN)),
            Attach("ciws_fore", "ship_mod_slot_guns", (_CIWS, _CIWS, _CIWS)),
            Attach("ciws_aft", "ship_mod_slot_guns", (None, _CIWS, _CIWS)),
        ),
    ),
}

# The supercarrier (gfx/models/military/navy_modular/te_carrier_modern/), shared by two ship types.
# Its RAM launchers and close-in guns stand on deck-edge sponsons. Ships fire to starboard, so,
# as on vanilla's carrier, the starboard mounts rest turned 45 degrees outboard (locator yaw 315
# forward, 225 aft) and turn the last 45 to fire, and the port mounts are static. The aircraft
# are static on their parking spots, more of them at the higher gun levels, as vanilla's planes.
_CV_HULL = Attach("root", "ship_mod_slot_armor", ("te_carrier_modern_hull_entity",) * 3)
_CV_RAM_FWD = Weapon("te_ram_launcher_entity", fire_angle=45)
_CV_RAM_AFT = Weapon("te_ram_launcher_entity", fire_angle=-45)
_CV_RAM_STATIC = Weapon("te_ram_launcher_entity", disabled=True)
_CV_CIWS_FWD = Weapon("te_ciws_entity", fire_angle=45)
_CV_CIWS_AFT = Weapon("te_ciws_entity", fire_angle=-45)
_CV_CIWS_STATIC = Weapon("te_ciws_entity", disabled=True)
_CV_JET = Weapon("te_jet_fighter_entity", disabled=True)
_CV_PROP = Weapon("te_prop_fighter_entity", disabled=True)
_CV_HELO = Weapon("te_helicopter_entity", disabled=True)


def _cv_spots(slot_type, rows):
    """Attach blocks for (locator, levels) rows that share a slot type."""
    return tuple(Attach(loc, slot_type, levels) for loc, levels in rows)


# Motion below vanilla's carrier (0.7, 3): a supercarrier is several times the template's
# displacement on a broader beam, so it rolls and pitches least of any ship; the tall island
# and the deck's broad side keep a little lean.
MODELS["te_carrier_modern"] = Model(
    # ship_type_nuclear_supercarrier: the full jet air wing and the most mounts. Light: four jets
    # and a helicopter; medium: eight jets; high: ten jets and two helicopters, RAM launchers at
    # three corners and close-in guns at three.
    entity="te_carrier_modern_base_entity",
    motion_intensity=0.5,
    max_wind_lean=2,
    attach=(_CV_HULL,) + _cv_spots("ship_mod_slot_guns", (
        ("plane_01", (_CV_JET, _CV_JET, _CV_JET)),
        ("plane_04", (_CV_JET, _CV_JET, _CV_JET)),
        ("plane_06", (_CV_JET, _CV_JET, _CV_JET)),
        ("plane_07", (_CV_JET, _CV_JET, _CV_JET)),
        ("helo_02", (_CV_HELO, _CV_HELO, _CV_HELO)),
        ("plane_02", (None, _CV_JET, _CV_JET)),
        ("plane_05", (None, _CV_JET, _CV_JET)),
        ("plane_08", (None, _CV_JET, _CV_JET)),
        ("plane_09", (None, _CV_JET, _CV_JET)),
        ("plane_03", (None, None, _CV_JET)),
        ("plane_10", (None, None, _CV_JET)),
        ("helo_01", (None, None, _CV_HELO)),
        ("mount_fwd_s", (_CV_RAM_FWD, _CV_RAM_FWD, _CV_RAM_FWD)),
        ("mount_aft_p", (_CV_RAM_STATIC, _CV_RAM_STATIC, _CV_RAM_STATIC)),
        ("mount_aft_s2", (_CV_CIWS_AFT, _CV_CIWS_AFT, _CV_CIWS_AFT)),
        ("mount_fwd_p", (None, _CV_CIWS_STATIC, _CV_CIWS_STATIC)),
        ("mount_aft_s1", (None, None, _CV_RAM_AFT)),
        ("mount_waist_p", (None, None, _CV_CIWS_STATIC)),
    )),
)
MODELS["te_carrier_modern_fleet"] = Model(
    # ship_type_fleet_carrier, unlocked by the propeller-aircraft era: propeller fighters on
    # fewer spots, a helicopter at the high level, and close-in guns only. Light: three
    # fighters; medium: five; high: seven and the helicopter.
    entity="te_carrier_modern_base_entity",
    motion_intensity=0.5,
    max_wind_lean=2,
    attach=(_CV_HULL,) + _cv_spots("ship_mod_slot_guns", (
        ("plane_01", (_CV_PROP, _CV_PROP, _CV_PROP)),
        ("plane_06", (_CV_PROP, _CV_PROP, _CV_PROP)),
        ("plane_07", (_CV_PROP, _CV_PROP, _CV_PROP)),
        ("plane_04", (None, _CV_PROP, _CV_PROP)),
        ("plane_08", (None, _CV_PROP, _CV_PROP)),
        ("plane_02", (None, None, _CV_PROP)),
        ("plane_09", (None, None, _CV_PROP)),
        ("helo_02", (None, None, _CV_HELO)),
        ("mount_fwd_s", (_CV_CIWS_FWD, _CV_CIWS_FWD, _CV_CIWS_FWD)),
        ("mount_aft_s2", (_CV_CIWS_AFT, _CV_CIWS_AFT, _CV_CIWS_AFT)),
        ("mount_aft_p", (None, _CV_CIWS_STATIC, _CV_CIWS_STATIC)),
    )),
)

TEMPLATE_FAMILIES = {
    "ship_type_destroyer":         "Destroyer-class escorts",
    "ship_type_submarine":         "Submarines",
    "ship_type_aircraft_carrier":  "Aircraft carriers",
    "ship_type_super_dreadnought": "Capital ships (super-dreadnought template)",
    "ship_type_dreadnought":       "Battlecruisers (dreadnought template)",
    "ship_type_light_cruiser":     "Light cruisers / coordination vessels",
    "ship_type_troop_ship":        "Amphibious / troop ships",
}


def extract_block(text: str, key: str) -> str:
    pattern = re.compile(rf"^{re.escape(key)}\s*=\s*\{{", re.MULTILINE)
    m = pattern.search(text)
    if not m:
        sys.exit(f"could not find vanilla block: {key}")
    depth = 0
    i = m.end() - 1
    while i < len(text):
        c = text[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[m.start():i + 1]
        i += 1
    sys.exit(f"unterminated block: {key}")


def rekey(block: str, old: str, new: str) -> str:
    out = re.sub(
        rf"^{re.escape(old)}(\s*=\s*\{{)",
        f"{new}\\1",
        block,
        count=1,
        flags=re.MULTILINE,
    )
    out = re.sub(
        rf"(^\s*ship_type\s*=\s*){re.escape(old)}\b",
        f"\\1{new}",
        out,
        count=1,
        flags=re.MULTILINE,
    )
    return out


def _depth_one_blocks(block: str, key: str) -> list[tuple[int, int]]:
    """(start, end) spans of `key = { ... }` blocks directly inside `block`, each
    widened to take the full-line comments and indentation just before it."""
    spans = []
    depth = 0
    i = 0
    pattern = re.compile(rf"{re.escape(key)}\s*=\s*\{{")
    while i < len(block):
        c = block[i]
        if c == "#":
            i = block.find("\n", i)
            if i < 0:
                break
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif depth == 1 and pattern.match(block, i) and (i == 0 or not block[i - 1].isalnum() and block[i - 1] != "_"):
            j = block.index("{", i)
            d = 0
            while True:
                if block[j] == "{":
                    d += 1
                elif block[j] == "}":
                    d -= 1
                    if d == 0:
                        break
                j += 1
            start = block.rfind("\n", 0, i) + 1
            # take the comment lines directly above too ("# Guns", "# Armour")
            while start > 0:
                prev = block.rfind("\n", 0, start - 1) + 1
                if block[prev:start].strip().startswith("#"):
                    start = prev
                else:
                    break
            end = block.find("\n", j)
            spans.append((start, len(block) if end < 0 else end + 1))
            i = j + 1
            continue
        i += 1
    return spans


def _render_attach(a: Attach) -> str:
    lines = ["\tattach = {", f"\t\tlocator = {a.locator}", f"\t\tslot_type = {a.slot_type}"]
    for level in a.levels:
        if level is None:
            lines.append("\t\tmodification = { }")
            continue
        if isinstance(level, str):
            level = Weapon(level)
        extra = ""
        if level.fire_angle is not None:
            extra += f" fire_angle = {level.fire_angle}"
        if level.disabled:
            extra += " disabled = yes"
        lines.append(f'\t\tmodification = {{ entity = "{level.entity}"{extra} }}')
    lines.append("\t}")
    return "\n".join(lines)


def apply_model(block: str, model: Model) -> str:
    """Swap a cloned vanilla block onto one of the mod's own models. The template's attach
    blocks go, and so do its named top-level modification blocks (the light cruiser's
    funnels), which only its attach blocks referred to."""
    spans = _depth_one_blocks(block, "attach") + _depth_one_blocks(block, "modification")
    for start, end in sorted(spans, reverse=True):
        block = block[:start] + block[end:]
    block = re.sub(r'^(\s*entity\s*=\s*)"[^"]*"', rf'\g<1>"{model.entity}"', block, count=1, flags=re.MULTILINE)
    block = re.sub(r"^\s*flagship_signalflags_entity\s*=.*\n", "", block, flags=re.MULTILINE)
    for key in ("motion_intensity", "max_wind_lean"):
        value = getattr(model, key)
        if value is not None:
            block = re.sub(rf"^(\s*{key}\s*=\s*)\S+", rf"\g<1>{value}", block, count=1, flags=re.MULTILINE)
    body = block.rstrip()
    assert body.endswith("}")
    body = body[:-1].rstrip()
    attach = "\n\n".join(_render_attach(a) for a in model.attach)
    return f"{body}\n\n\t# The mod's own model ({model.entity}): armor, guns\n{attach}\n}}"


def render(vanilla_text: str) -> str:
    """The output file's text (without its BOM) from vanilla's 01_fleet_entities.txt."""

    needed = sorted({row[1] for row in SHIPS})
    cache = {tpl: extract_block(vanilla_text, tpl) for tpl in needed}

    parts = [
        "###################################################################\n"
        "### Mod-added ship fleet_entity bindings (GitHub issue #120).\n"
        "###\n"
        "### AUTO-GENERATED by scripts/generators/gen_fleet_entities.py.\n"
        "### Do not edit manually — re-run the generator after changing\n"
        "### the SHIPS table or after a vanilla 1.X bump.\n"
        "###\n"
        "### Each block below is a copy of the named vanilla fleet_entity\n"
        "### from gfx/map/fleet_entities/01_fleet_entities.txt, with the\n"
        "### top-level key and inner `ship_type =` line changed to the mod\n"
        "### ship_type ID. Most keep every other field, so they render with\n"
        "### the vanilla template's 3D model. A ship type with a model of\n"
        "### its own (GitHub issue #2228, the MODELS table) takes its base\n"
        "### entity, motion and attach blocks from that model instead.\n"
        "###################################################################\n"
    ]

    last_family = None
    for row in SHIPS:
        new, old = row[0], row[1]
        family = TEMPLATE_FAMILIES[old]
        if family != last_family:
            parts.append(f"\n# ===== {family} (clones of {old}) =====\n")
            last_family = family
        parts.append("")
        block = rekey(cache[old], old, new)
        if len(row) > 2:
            block = apply_model(block, MODELS[row[2]])
        parts.append(block)
    return "\n".join(parts) + "\n"


def main() -> None:
    text = render(VANILLA.read_text(encoding="utf-8-sig"))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8-sig")  # emit Paradox BOM
    line_count = OUT.read_text(encoding="utf-8-sig").count("\n")
    print(f"wrote {OUT} ({line_count} lines, {len(SHIPS)} ship blocks)")


if __name__ == "__main__":
    main()
