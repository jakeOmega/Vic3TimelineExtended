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

A model with a `damage` entry moves its damage effects: the template's fires burn
at vanilla's deck heights, which on a taller superstructure fall inside it. The
generator clones the template's two damage VFX entities (the fires and smoke of a
damaged hull, and the explosion of a hit) from vanilla's
gfx/models/military/navy/vfx_entities.asset with the model's own points, writes
them to gfx/models/military/navy_modular/te_ship_vfx/te_ship_vfx.asset, and names
them in the model's blocks.

Run from repo root: `python3 scripts/generators/gen_fleet_entities.py`.
Re-run safe: overwrites the output file in place.
"""

import re
import sys
from dataclasses import dataclass, replace
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
from path_constants import mod_path, vanilla_source_repo_path  # noqa: E402

VANILLA = (
    Path(vanilla_source_repo_path) / "game" / "gfx" / "map" / "fleet_entities" / "01_fleet_entities.txt"
)
VANILLA_VFX = Path(vanilla_source_repo_path) / "game" / "gfx" / "models" / "military" / "navy" / "vfx_entities.asset"
OUT = Path(mod_path) / "gfx" / "map" / "fleet_entities" / "02_extra_fleet_entities.txt"
OUT_VFX = Path(mod_path) / "gfx" / "models" / "military" / "navy_modular" / "te_ship_vfx" / "te_ship_vfx.asset"

# (mod_ship_type, vanilla_template_block[, model]) — per #120 mapping + plan judgments.
# The optional third element names an entry of MODELS (#2228). Keep this a literal list:
# roster_membership_audit reads it with ast.literal_eval.
SHIPS = [
    ("ship_type_asw_destroyer",                          "ship_type_destroyer", "te_destroyer_modern_asw"),
    ("ship_type_guided_missile_ship",                    "ship_type_destroyer", "te_destroyer_modern"),
    ("ship_type_pulsed_laser_escort",                    "ship_type_destroyer", "te_destroyer_modern_laser"),
    ("ship_type_nuclear_submarine",                      "ship_type_submarine", "te_submarine_modern"),
    ("ship_type_stealth_attack_submarine",               "ship_type_submarine", "te_submarine_modern_stealth"),
    ("ship_type_autonomous_swarm_submarine",             "ship_type_submarine", "te_submarine_modern_swarm"),
    ("ship_type_nuclear_supercarrier",                   "ship_type_aircraft_carrier", "te_carrier_modern"),
    ("ship_type_fleet_carrier",                          "ship_type_aircraft_carrier", "te_carrier_modern_fleet"),
    ("ship_type_arsenal_ship",                           "ship_type_super_dreadnought", "te_capital_modern"),
    ("ship_type_antimatter_battleship",                  "ship_type_super_dreadnought",
     "te_capital_modern_antimatter"),
    ("ship_type_hypersonic_missile_platform",            "ship_type_super_dreadnought",
     "te_capital_modern_hypersonic"),
    ("ship_type_stealth_battlecruiser",                  "ship_type_dreadnought", "te_battlecruiser_modern"),
    ("ship_type_networked_air_defense_cruiser",          "ship_type_light_cruiser", "te_cruiser_modern"),
    ("ship_type_swarm_coordination_vessel",              "ship_type_light_cruiser", "te_cruiser_modern_swarm"),
    ("ship_type_amphibious_assault_ship",                "ship_type_troop_ship", "te_amphibious_modern"),
    ("ship_type_marine_assault_ship",                    "ship_type_troop_ship", "te_amphibious_modern_marine"),
    ("ship_type_expeditionary_sea_base",                 "ship_type_troop_ship", "te_amphibious_modern_seabase"),
    ("ship_type_expeditionary_fast_transport",           "ship_type_troop_ship", "te_amphibious_modern_fast"),
    ("ship_type_orbital_support_amphibious_mothership",  "ship_type_troop_ship", "te_amphibious_modern_orbital"),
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
class Damage:
    """Where a model's damage effects burn, in the model scripts' axes (x port, y aft with the
    bow at -y, z up from the waterline): on open deck or a roof, not inside the structure."""
    fires: tuple                    # one (x, y, z) per loc_damage_NN of the template's hull-damaged entity
    hit: tuple                      # (x, y, z): where a hit explodes (every point of its damage entity)


@dataclass(frozen=True)
class Model:
    entity: str                     # the base entity (.asset under gfx/models/military/navy_modular/)
    attach: tuple
    motion_intensity: float | None = None
    max_wind_lean: float | None = None
    damage: Damage | None = None    # the model's own damage effect points; None keeps the template's

    @property
    def stem(self) -> str:
        """The name the model's own entities share: te_destroyer_modern_base_entity -> te_destroyer_modern."""
        return self.entity.removesuffix("_base_entity")


_GUN = Weapon("te_gun_naval_127_entity", fire_angle=90)
_CIWS = Weapon("te_ciws_entity", fire_angle=90)
# The cruiser's: after mounts rest on locators turned 180 and fire at -90, as vanilla's after guns
# do; a port-side mount stands static, as vanilla's port wing guns do (the ship fights to
# starboard); aircraft are static fittings.
_CRUISER_GUN_AFT = Weapon("te_gun_naval_127_entity", fire_angle=-90)
_CRUISER_RAM = Weapon("te_ram_launcher_entity", fire_angle=90)
_CRUISER_RAM_AFT = Weapon("te_ram_launcher_entity", fire_angle=-90)
_CRUISER_CIWS_PORT = Weapon("te_ciws_entity", disabled=True)
_CRUISER_UAV = Weapon("te_uav_entity", disabled=True)
_CRUISER_HELICOPTER = Weapon("te_helicopter_entity", disabled=True)

# Vanilla's destroyer fires burn at y -3.1, -2.0, -0.9 and 1.5; on our model the third is
# inside the bridge and the fourth under the 01 level's roof. The same stations, on top; the
# second beside the forward close-in gun or laser rather than in it, and the hit beside a
# fitting on the 01 roof's centreline.
_DESTROYER_DAMAGE = Damage(
    fires=((0.0, -3.1, 0.49), (-0.3, -2.0, 0.71), (0.0, -0.9, 1.19), (0.0, 1.5, 0.71)),
    hit=(-0.25, 0.3, 0.71),
)
# The ASW destroyer's torpedo tubes rest fore and aft; the starboard set trains outboard to fire,
# the port set stays put, as vanilla's destroyer's port tubes do. The laser escort's lasers stand
# on the centreline, facing the bow.
_DESTROYER_TUBES = Weapon("te_torpedo_tubes_entity", fire_angle=90)
_DESTROYER_TUBES_PORT = Weapon("te_torpedo_tubes_entity", disabled=True)
_DESTROYER_LASER = Weapon("te_laser_turret_entity", fire_angle=90)

# The missile capital ship's mounts. A mount on a locator turned 180 (aft) fires at -90, and the
# corner sponsons follow vanilla's super-dreadnought casemates: the starboard ones, resting at 315
# and 225, fire at 45 and -45; the port ones stay put (disabled), turned outboard.
_GUN_AFT = Weapon("te_gun_naval_127_entity", fire_angle=-90)
_CIWS_AFT = Weapon("te_ciws_entity", fire_angle=-90)
_CIWS_FORE_R = Weapon("te_ciws_entity", fire_angle=45)
_CIWS_PORT = Weapon("te_ciws_entity", disabled=True)
_RAM_AFT_R = Weapon("te_ram_launcher_entity", fire_angle=-45)
_RAM_PORT = Weapon("te_ram_launcher_entity", disabled=True)
_LASER_FORE_R = Weapon("te_laser_turret_entity", fire_angle=45)
_LASER_AFT_R = Weapon("te_laser_turret_entity", fire_angle=-45)
_LASER_AFT = Weapon("te_laser_turret_entity", fire_angle=-90)
_LASER_PORT = Weapon("te_laser_turret_entity", disabled=True)
_MASS_DRIVER = Weapon("te_mass_driver_entity", fire_angle=90)
_MASS_DRIVER_AFT = Weapon("te_mass_driver_entity", fire_angle=-90)
_MISSILE_BOX = Weapon("te_missile_box_entity", fire_angle=90)
_MISSILE_BOX_AFT = Weapon("te_missile_box_entity", fire_angle=-90)
_HELICOPTER = Weapon("te_helicopter_entity", disabled=True)


def _capital(big_fore_01, big_fore_02, big_aft_01, sec_fore, sec_aft, pd_aft):
    """The missile capital ship's attach list: three big centreline positions, four corner
    sponsons (port, starboard), a close-in gun before the bridge, a point-defence mount on the
    hangar and the helicopter. Each argument is a tuple of three levels."""
    hull = Attach("root", "ship_mod_slot_armor", ("te_capital_modern_hull_entity",) * 3)
    attach = [hull]
    for loc, levels in (("turret_fore_01", big_fore_01), ("turret_fore_02", big_fore_02),
                        ("turret_aft_01", big_aft_01)):
        if any(levels):
            attach.append(Attach(loc, "ship_mod_slot_guns", levels))
    for loc, (port, starboard) in (("sec_fore", sec_fore), ("sec_aft", sec_aft)):
        attach.append(Attach(loc + "_l", "ship_mod_slot_guns", port))
        attach.append(Attach(loc + "_r", "ship_mod_slot_guns", starboard))
    attach.append(Attach("pd_fore", "ship_mod_slot_guns", (_CIWS, _CIWS, _CIWS)))
    attach.append(Attach("pd_aft", "ship_mod_slot_guns", pd_aft))
    attach.append(Attach("heli_deck", "ship_mod_slot_guns", (_HELICOPTER,) * 3))
    return tuple(attach)


# vanilla's submarine fires from a meshless entity on root: a torpedo trail and its sound
_SUB_TORPEDO = Weapon("submarine_gun_torpedo_single_01_entity", fire_angle=90)


def _sub_fitting(locator: str, entity: str) -> Attach:
    """A static fitting of te_submarine_fittings, the same at every gun level."""
    return Attach(locator, "ship_mod_slot_guns", (Weapon(entity, disabled=True),) * 3)


_SUB_ARMOR = Attach("root", "ship_mod_slot_armor", ("te_submarine_modern_hull_entity",) * 3)
_SUB_GUNS = Attach("root", "ship_mod_slot_guns", (_SUB_TORPEDO,) * 3)


_GUN_155 = Weapon("te_gun_naval_155_entity", fire_angle=90)
_GUN_155_AFT = Weapon("te_gun_naval_155_entity", fire_angle=-90)   # on a locator turned to face aft
_LASER = Weapon("te_laser_turret_entity", fire_angle=90)

# The amphibious assault ship (te_amphibious_modern) serves five ship types, each with its own
# weapons and aircraft. Mounts on the starboard sponsons and the island train to starboard in
# battle (90 from a locator facing the bow, -90 from one facing aft); those on the port
# sponsons stay still, as vanilla's troop ship's port guns do, and so do the aircraft.
_LHD_FIRE = {"mount_bow_s": 90, "mount_mid_s": 90, "mount_island_f": 90, "mount_stern_s": -90,
             "mount_island_a": -90}


def _lhd_attach(locator, part, first=0):
    """One locator of the amphibious ship: `part` (an attachment's mesh name, or a tuple with
    one per level) from level `first` (0 light, 1 medium, 2 high) up."""
    parts = (part,) * 3 if isinstance(part, str) else part
    angle = _LHD_FIRE.get(locator)
    return Attach(locator, "ship_mod_slot_guns", tuple(
        None if i < first or p is None else Weapon(f"{p}_entity", fire_angle=angle, disabled=angle is None)
        for i, p in enumerate(parts)))


def _lhd(*attach):
    """The amphibious ship with these (locator, part, first level) attachments.

    Motion below vanilla's troop ship (0.7, 3) and the modern destroyer (0.6, 2): a 40,000-tonne
    flat-decked ship rolls far less than either; its slab sides and island still catch the
    wind, so it leans as the destroyer does."""
    return Model(entity="te_amphibious_modern_base_entity", motion_intensity=0.5, max_wind_lean=2,
                 attach=(Attach("root", "ship_mod_slot_armor", ("te_amphibious_modern_hull_entity",) * 3),
                         *(_lhd_attach(*a) for a in attach)))

MODELS = {
    # gfx/models/military/navy_modular/te_destroyer_modern/ and te_weapons_modern/
    # Motion below vanilla's destroyer (0.7, 3): a modern destroyer is several times its
    # displacement and carries no rigging, so it rolls and leans less. Every gun level shows
    # the main gun and the fore close-in gun; the after one comes with the medium level.
    "te_destroyer_modern": Model(
        entity="te_destroyer_modern_base_entity",
        motion_intensity=0.6,
        max_wind_lean=2,
        damage=_DESTROYER_DAMAGE,
        attach=(
            Attach("root", "ship_mod_slot_armor", ("te_destroyer_modern_hull_entity",) * 3),
            Attach("gun_fore", "ship_mod_slot_guns", (_GUN, _GUN, _GUN)),
            Attach("ciws_fore", "ship_mod_slot_guns", (_CIWS, _CIWS, _CIWS)),
            Attach("ciws_aft", "ship_mod_slot_guns", (None, _CIWS, _CIWS)),
        ),
    ),
    # The ASW destroyer: the guided missile ship's mounts, with triple torpedo tubes either side
    # of the after missile cells and a helicopter on the flight deck at every level, as vanilla's
    # destroyer shows its first pair of tubes at every level.
    "te_destroyer_modern_asw": Model(
        entity="te_destroyer_modern_base_entity",
        motion_intensity=0.6,
        max_wind_lean=2,
        damage=_DESTROYER_DAMAGE,
        attach=(
            Attach("root", "ship_mod_slot_armor", ("te_destroyer_modern_hull_entity",) * 3),
            Attach("gun_fore", "ship_mod_slot_guns", (_GUN, _GUN, _GUN)),
            Attach("tube_r", "ship_mod_slot_guns", (_DESTROYER_TUBES,) * 3),
            Attach("tube_l", "ship_mod_slot_guns", (_DESTROYER_TUBES_PORT,) * 3),
            Attach("heli_deck", "ship_mod_slot_guns", (_HELICOPTER,) * 3),
            Attach("ciws_fore", "ship_mod_slot_guns", (_CIWS, _CIWS, _CIWS)),
            Attach("ciws_aft", "ship_mod_slot_guns", (None, _CIWS, _CIWS)),
        ),
    ),
    # The pulsed laser escort: a laser turret where the guided missile ship has its close-in
    # guns, the after one from the medium level as there.
    "te_destroyer_modern_laser": Model(
        entity="te_destroyer_modern_base_entity",
        motion_intensity=0.6,
        max_wind_lean=2,
        damage=_DESTROYER_DAMAGE,
        attach=(
            Attach("root", "ship_mod_slot_armor", ("te_destroyer_modern_hull_entity",) * 3),
            Attach("gun_fore", "ship_mod_slot_guns", (_GUN, _GUN, _GUN)),
            Attach("ciws_fore", "ship_mod_slot_guns", (_DESTROYER_LASER,) * 3),
            Attach("ciws_aft", "ship_mod_slot_guns", (None, _DESTROYER_LASER, _DESTROYER_LASER)),
        ),
    ),
    # gfx/models/military/navy_modular/te_cruiser_modern/, te_weapons_modern/ and te_aircraft_modern/
    # Motion as the modern destroyer's (vanilla gives every steel ship 0.7 and 3 whatever its
    # size; a modern cruiser displaces about what the modern destroyer does and carries no
    # rigging). Every mount shows at every gun level, as on vanilla's light cruiser.
    "te_cruiser_modern": Model(
        entity="te_cruiser_modern_base_entity",
        motion_intensity=0.6,
        max_wind_lean=2,
        attach=(
            Attach("root", "ship_mod_slot_armor", ("te_cruiser_modern_hull_entity",) * 3),
            Attach("gun_fore", "ship_mod_slot_guns", (_GUN,) * 3),
            Attach("gun_aft", "ship_mod_slot_guns", (_CRUISER_GUN_AFT,) * 3),
            Attach("ram_fore", "ship_mod_slot_guns", (_CRUISER_RAM,) * 3),
            Attach("ram_aft", "ship_mod_slot_guns", (_CRUISER_RAM_AFT,) * 3),
            Attach("ciws_r", "ship_mod_slot_guns", (_CIWS,) * 3),
            Attach("ciws_l", "ship_mod_slot_guns", (_CRUISER_CIWS_PORT,) * 3),
        ),
    ),
    # The swarm coordination vessel: the same ship with drones parked on the flight deck and on
    # the fantail where the after gun stands on the air-defense cruiser, and a helicopter on the
    # landing spot.
    "te_cruiser_modern_swarm": Model(
        entity="te_cruiser_modern_base_entity",
        motion_intensity=0.6,
        max_wind_lean=2,
        attach=(
            Attach("root", "ship_mod_slot_armor", ("te_cruiser_modern_hull_entity",) * 3),
            Attach("gun_fore", "ship_mod_slot_guns", (_GUN,) * 3),
            Attach("ram_fore", "ship_mod_slot_guns", (_CRUISER_RAM,) * 3),
            Attach("ram_aft", "ship_mod_slot_guns", (_CRUISER_RAM_AFT,) * 3),
            Attach("ciws_r", "ship_mod_slot_guns", (_CIWS,) * 3),
            Attach("ciws_l", "ship_mod_slot_guns", (_CRUISER_CIWS_PORT,) * 3),
            Attach("gun_aft", "ship_mod_slot_guns", (_CRUISER_UAV,) * 3),
            Attach("uav_deck_l", "ship_mod_slot_guns", (_CRUISER_UAV,) * 3),
            Attach("uav_deck_r", "ship_mod_slot_guns", (_CRUISER_UAV,) * 3),
            Attach("heli_deck", "ship_mod_slot_guns", (_CRUISER_HELICOPTER,) * 3),
        ),
    ),
    # gfx/models/military/navy_modular/te_capital_modern/, te_weapons_modern/ and te_aircraft_modern/:
    # one base for three capital ships, told apart by what stands on it. Motion below vanilla's
    # super-dreadnought (0.7, 3) and the modern destroyer (0.6, 2): a 270 m hull of some 30,000
    # tonnes with no rigging rolls and leans least of all. As vanilla's super-dreadnought shows
    # its main battery and casemates at every level and adds a turret from the medium one, every
    # level shows the main armament and the forward sponsons, and the after sponsons (and on the
    # hangar a further mount) come with the medium (high) level.
    # The arsenal ship: its look is its cells; a 127 mm gun forward, a second aft from the medium
    # level; the second forward barbette stays empty, a ring of cell hatches.
    "te_capital_modern": Model(
        entity="te_capital_modern_base_entity",
        motion_intensity=0.5,
        max_wind_lean=1,
        attach=_capital((_GUN, _GUN, _GUN), (None, None, None), (None, _GUN_AFT, _GUN_AFT),
                        sec_fore=((_CIWS_PORT,) * 3, (_CIWS_FORE_R,) * 3),
                        sec_aft=((None, _RAM_PORT, _RAM_PORT), (None, _RAM_AFT_R, _RAM_AFT_R)),
                        pd_aft=(None, None, _CIWS_AFT)),
    ),
    # The hypersonic missile platform: an armoured box launcher on each big position.
    "te_capital_modern_hypersonic": Model(
        entity="te_capital_modern_base_entity",
        motion_intensity=0.5,
        max_wind_lean=1,
        attach=_capital((_MISSILE_BOX,) * 3, (_MISSILE_BOX,) * 3, (_MISSILE_BOX_AFT,) * 3,
                        sec_fore=((_CIWS_PORT,) * 3, (_CIWS_FORE_R,) * 3),
                        sec_aft=((None, _RAM_PORT, _RAM_PORT), (None, _RAM_AFT_R, _RAM_AFT_R)),
                        pd_aft=(None, None, _CIWS_AFT)),
    ),
    # The antimatter battleship: a twin-rail mass driver on each big position, lasers at the corners
    # and on the hangar.
    "te_capital_modern_antimatter": Model(
        entity="te_capital_modern_base_entity",
        motion_intensity=0.5,
        max_wind_lean=1,
        attach=_capital((_MASS_DRIVER,) * 3, (_MASS_DRIVER,) * 3, (_MASS_DRIVER_AFT,) * 3,
                        sec_fore=((_LASER_PORT,) * 3, (_LASER_FORE_R,) * 3),
                        sec_aft=((None, _LASER_PORT, _LASER_PORT), (None, _LASER_AFT_R, _LASER_AFT_R)),
                        pd_aft=(None, None, _LASER_AFT)),
    ),
    # gfx/models/military/navy_modular/te_submarine_modern/ and te_submarine_fittings/
    # Motion below vanilla's submarine (0.7, 3): a modern attack boat displaces about ten
    # times as much and carries no rigging, but a round hull still rolls on the surface, so
    # no lower than the destroyer's. Vanilla's torpedo fires from root at every level; the
    # three ship types differ only by static fittings, shown at every level.
    "te_submarine_modern": Model(
        entity="te_submarine_modern_base_entity",
        motion_intensity=0.6,
        max_wind_lean=2,
        attach=(_SUB_ARMOR, _SUB_GUNS),
    ),
    "te_submarine_modern_stealth": Model(
        entity="te_submarine_modern_base_entity",
        motion_intensity=0.6,
        max_wind_lean=2,
        attach=(_SUB_ARMOR, _SUB_GUNS,
                _sub_fitting("fit_sail", "te_submarine_lo_sail_entity"),
                _sub_fitting("fit_deck_aft", "te_submarine_dry_deck_entity")),
    ),
    "te_submarine_modern_swarm": Model(
        entity="te_submarine_modern_base_entity",
        motion_intensity=0.6,
        max_wind_lean=2,
        attach=(_SUB_ARMOR, _SUB_GUNS,
                _sub_fitting("fit_sail", "te_submarine_datalink_mast_entity"),
                _sub_fitting("fit_deck_aft", "te_submarine_drone_hangar_entity"),
                _sub_fitting("fit_deck_fore", "te_submarine_uuv_pods_entity")),
    ),


    # gfx/models/military/navy_modular/te_battlecruiser_modern/; the guns from te_weapons_modern,
    # the helicopter from te_aircraft_modern. Motion well below vanilla's dreadnought (0.7, 3) and
    # below the modern destroyer's (0.6, 2): a capital ship of some 250 m with no top hamper.
    # Levels follow the dreadnought's: the main guns at every level and one aft gun from the
    # medium level up (vanilla's gun_bigturret_aft_02); where vanilla's high level grows its
    # turrets from twin to triple, ours trades the close-in guns for lasers. The helicopter
    # stands on the flight deck at every range level.
    "te_battlecruiser_modern": Model(
        entity="te_battlecruiser_modern_base_entity",
        motion_intensity=0.5,
        max_wind_lean=1,
        attach=(
            Attach("root", "ship_mod_slot_armor", ("te_battlecruiser_modern_hull_entity",) * 3),
            Attach("gun_fore_01", "ship_mod_slot_guns", (_GUN_155, _GUN_155, _GUN_155)),
            Attach("gun_fore_02", "ship_mod_slot_guns", (_GUN_155, _GUN_155, _GUN_155)),
            Attach("gun_aft", "ship_mod_slot_guns", (None, _GUN_155_AFT, _GUN_155_AFT)),
            # pd_l is the port mount: static, as vanilla's port wing guns are (ships fight to starboard)
            Attach("pd_l", "ship_mod_slot_guns", (_CIWS_PORT, _CIWS_PORT, _LASER_PORT)),
            Attach("pd_r", "ship_mod_slot_guns", (_CIWS, _CIWS, _LASER)),
            Attach("helo_deck", "ship_mod_slot_range", (_HELICOPTER, _HELICOPTER, _HELICOPTER)),
        ),
    ),
    # gfx/models/military/navy_modular/te_amphibious_modern/; the aircraft fill the deck's spots
    # level by level, as vanilla's carrier's planes do. The landing helicopter assault ship
    # (unlocked in the Second World War era) flies helicopters only.
    "te_amphibious_modern": _lhd(
        ("mount_bow_s", "te_ram_launcher"), ("mount_stern_s", "te_ciws"),
        ("mount_island_f", "te_ciws", 1), ("mount_bow_p", "te_ram_launcher", 1),
        ("mount_island_a", "te_ram_launcher", 2), ("mount_stern_p", "te_ciws", 2),
        ("air_01", "te_helicopter"), ("air_02", "te_helicopter"), ("air_03", "te_helicopter"),
        ("air_04", "te_helicopter", 1), ("air_05", "te_helicopter", 1),
        ("air_06", "te_helicopter", 2), ("air_07", "te_helicopter", 2),
    ),
    # the Cold War LHA: jump jets on the landing spots beside the helicopters, more defences
    "te_amphibious_modern_marine": _lhd(
        ("mount_bow_s", "te_ram_launcher"), ("mount_stern_s", "te_ram_launcher"), ("mount_island_f", "te_ciws"),
        ("mount_island_a", "te_ciws", 1), ("mount_bow_p", "te_ciws", 1), ("mount_stern_p", "te_ram_launcher", 1),
        ("mount_mid_s", "te_ciws", 2), ("mount_mid_p", "te_ciws", 2),
        ("air_01", "te_jet_fighter"), ("air_02", "te_helicopter"), ("air_03", "te_jet_fighter"),
        ("air_04", "te_helicopter"), ("air_05", "te_helicopter", 1), ("air_06", "te_jet_fighter", 1),
        ("air_07", "te_helicopter", 2), ("air_08", "te_jet_fighter", 2),
    ),
    # the expeditionary sea base: a few tiltrotors and helicopters, close-in guns only
    "te_amphibious_modern_seabase": _lhd(
        ("mount_island_f", "te_ciws"), ("mount_stern_s", "te_ciws", 1),
        ("air_10", "te_tiltrotor"), ("air_02", "te_helicopter"), ("air_11", "te_tiltrotor", 1),
        ("air_05", "te_helicopter", 2),
    ),
    # the fast transport: one gun, and a drone that a helicopter replaces from the medium level
    "te_amphibious_modern_fast": _lhd(
        ("mount_bow_s", "te_gun_naval_127"),
        ("air_03", ("te_uav", "te_helicopter", "te_helicopter")),
    ),
    # the orbital mothership: every spot filled, lasers on the island and amidships
    "te_amphibious_modern_orbital": _lhd(
        ("mount_bow_s", "te_ram_launcher"), ("mount_stern_s", "te_ciws"), ("mount_island_f", "te_laser_turret"),
        ("mount_island_a", "te_laser_turret", 1), ("mount_mid_s", "te_laser_turret", 1),
        ("mount_bow_p", "te_ram_launcher", 1), ("mount_mid_p", "te_laser_turret", 2),
        ("mount_stern_p", "te_ciws", 2),
        ("air_10", "te_tiltrotor"), ("air_02", "te_jet_fighter"), ("air_11", "te_tiltrotor"),
        ("air_04", "te_helicopter"), ("air_05", "te_uav"), ("air_06", "te_jet_fighter", 1),
        ("air_07", "te_uav", 1), ("air_08", "te_jet_fighter", 2), ("air_12", "te_tiltrotor", 2),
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

# Where each model's damage fires burn and its hits explode (Blender axes, as LOCATORS: x
# port, y aft, z up), shared by every ship type on the model. The template's own points sit at
# 1900s deck heights, inside a modern superstructure or a gunhouse; these keep each template's
# stations along the ship where they can, raised onto a broad roof or deck (ray-cast on the
# model's meshes) and moved clear of gunhouses, barrels and parking spots.
DAMAGE = {
    "te_destroyer_modern": _DESTROYER_DAMAGE,
    # light cruiser: fore deck behind the gun, the bridge roof, the 01 level, the fantail
    "te_cruiser_modern": Damage(
        fires=((0.0, -3.7, 0.63), (0.2, -1.5, 1.31), (0.0, 0.5, 0.77), (0.0, 5.1, 0.53)),
        hit=(0.0, 0.0, 0.77),
    ),
    # super-dreadnought: the deck between the forward barbettes and the close-in gun, the two
    # superstructure roofs, the quarterdeck between the after mount's reach and its gun platform
    "te_capital_modern": Damage(
        fires=((0.0, -3.1, 0.68), (0.0, -1.0, 1.87), (0.0, 1.6, 1.60), (0.0, 5.25, 0.67)),
        hit=(0.0, 0.0, 1.64),
    ),
    # dreadnought: the forecastle ahead of the first gun's muzzle, the bridge and after
    # superstructure roofs, the deck between the hangar and the helicopter's spot
    "te_battlecruiser_modern": Damage(
        fires=((0.0, -5.9, 0.63), (0.0, -1.6, 1.87), (0.0, 1.1, 1.41), (0.0, 4.6, 0.63)),
        hit=(0.2, 0.0, 1.87),
    ),
    # submarine (vanilla's has two fires): the sail's roof, above every fitting on it, and the
    # deck aft of the after fittings
    "te_submarine_modern": Damage(
        fires=((0.0, -1.45, 0.63), (0.0, 0.45, 0.13)),
        hit=(0.0, 0.1, 0.13),
    ),
    # carrier: the flight deck at the template's stations, its island fire on our island's roof
    "te_carrier_modern": Damage(
        fires=((0.0, -5.0, 1.01), (-1.1, 1.8, 1.83), (0.3, -1.8, 1.01), (0.0, 4.0, 1.01)),
        hit=(0.0, 0.0, 1.01),
    ),
    # troop ship: the flight deck between landing spots, and the island's roof
    "te_amphibious_modern": Damage(
        fires=((-0.45, -1.85, 0.79), (-0.67, 0.6, 1.37), (0.0, 1.15, 0.79), (0.3, 2.65, 0.79)),
        hit=(0.1, -0.35, 0.79),
    ),
}
MODELS = {name: replace(model, damage=DAMAGE.get(model.stem, model.damage)) for name, model in MODELS.items()}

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


HULL_DAMAGED_VFX = re.compile(r'"(vfx_ship_hull_\w+_damaged_entity)"')
HIT_VFX = re.compile(r'"(vfx_ship_(?!hull_)\w+_damage_entity)"')


def vfx_names(model: Model) -> dict:
    """The model's own damage VFX entities, keyed by kind."""
    return {"hull": f"{model.stem}_hull_damaged_vfx_entity", "hit": f"{model.stem}_damage_vfx_entity"}


def apply_model(block: str, model: Model) -> str:
    """Swap a cloned vanilla block onto one of the mod's own models. The template's attach
    blocks go, and so do its named top-level modification blocks (the light cruiser's
    funnels), which only its attach blocks referred to."""
    spans = _depth_one_blocks(block, "attach") + _depth_one_blocks(block, "modification")
    for start, end in sorted(spans, reverse=True):
        block = block[:start] + block[end:]
    block = re.sub(r'^(\s*entity\s*=\s*)"[^"]*"', rf'\g<1>"{model.entity}"', block, count=1, flags=re.MULTILINE)
    block = re.sub(r"^\s*flagship_signalflags_entity\s*=.*\n", "", block, flags=re.MULTILINE)
    if model.damage:
        names = vfx_names(model)
        for kind, pattern in (("hull", HULL_DAMAGED_VFX), ("hit", HIT_VFX)):
            block, n = pattern.subn(f'"{names[kind]}"', block, count=1)
            assert n == 1, f"{model.entity}: the template names no {kind} damage VFX entity"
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


LOC_DAMAGE = re.compile(r'name\s*=\s*"loc_damage_(\d+)"\s*position\s*=\s*\{[^}]*\}')


def top_entity(text: str, name: str) -> str:
    """The `entity = { ... }` block of `text` whose name is `name`."""
    m = re.search(rf'^entity\s*=\s*\{{\s*\n\s*name\s*=\s*"{re.escape(name)}"', text, flags=re.MULTILINE)
    if not m:
        sys.exit(f"could not find vanilla VFX entity: {name}")
    return extract_block(text[m.start():], "entity")


def _game(co) -> str:
    """A point in the model scripts' axes as a VFX locator position (the game's x, y up, z along)."""
    def num(v):
        s = f"{round(v, 3) + 0.0:.3f}".rstrip("0")
        return s + "0" if s.endswith(".") else s

    x, y, z = co
    return "{ " + " ".join(num(v) for v in (x, z, y)) + " }"


def render_vfx(vanilla_text: str, vfx_text: str) -> str:
    """The text (without its BOM) of te_ship_vfx.asset: each model's damage VFX entities,
    cloned from its template's with the model's own points."""
    parts = [
        "# Damage effects of the mod's own ship models (GitHub issue #2228).\n"
        "# AUTO-GENERATED by scripts/generators/gen_fleet_entities.py from vanilla's\n"
        "# gfx/models/military/navy/vfx_entities.asset and the MODELS table's `damage` points:\n"
        "# do not edit manually. Each entity copies its template's, with the fires and the hit\n"
        "# moved onto the model's open deck and roofs; vanilla's points would burn inside the\n"
        "# model's taller structure.\n"
    ]
    done = set()
    for row in SHIPS:
        if len(row) < 3 or not MODELS[row[2]].damage or MODELS[row[2]].stem in done:
            continue
        model = MODELS[row[2]]
        done.add(model.stem)
        template = extract_block(vanilla_text, row[1])
        names = vfx_names(model)
        for kind, pattern in (("hull", HULL_DAMAGED_VFX), ("hit", HIT_VFX)):
            vanilla_name = pattern.search(template).group(1)
            block = top_entity(vfx_text, vanilla_name).replace(f'"{vanilla_name}"', f'"{names[kind]}"', 1)
            if kind == "hull" and len(LOC_DAMAGE.findall(block)) != len(model.damage.fires):
                sys.exit(f"{model.stem}: {vanilla_name} has {len(LOC_DAMAGE.findall(block))} fire points, "
                         f"the model gives {len(model.damage.fires)}")

            def move(m, kind=kind, model=model):
                co = model.damage.fires[int(m.group(1)) - 1] if kind == "hull" else model.damage.hit
                return f'name = "loc_damage_{m.group(1)}" position = {_game(co)}'

            parts.append(f"\n# {model.stem}: {kind} damage, from {vanilla_name}\n{LOC_DAMAGE.sub(move, block)}\n")
    return "".join(parts)


def main() -> None:
    vanilla_text = VANILLA.read_text(encoding="utf-8-sig")
    text = render(vanilla_text)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8-sig")  # emit Paradox BOM
    line_count = OUT.read_text(encoding="utf-8-sig").count("\n")
    print(f"wrote {OUT} ({line_count} lines, {len(SHIPS)} ship blocks)")
    vfx = render_vfx(vanilla_text, VANILLA_VFX.read_text(encoding="utf-8-sig"))
    OUT_VFX.parent.mkdir(parents=True, exist_ok=True)
    OUT_VFX.write_text(vfx, encoding="utf-8-sig")
    print(f"wrote {OUT_VFX} ({vfx.count(chr(10))} lines)")


if __name__ == "__main__":
    main()
