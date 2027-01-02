"""Solar System Colonization's 40 worlds, from one table.

Every per-world block of the colony record is written from ``SITES`` below.
Design: ``docs/superpowers/specs/2026-10-25-solar-colonization-holders-and-cession-design.md``
(slices 0-1), ``...-population-and-transit-design.md`` (slices 2-3),
``...-modules-and-bases-design.md`` (slice 4) and
``2026-10-26-solar-colonization-free-colonies-design.md`` (slice 5: autonomy,
free colonies, abandonment, the covert hooks, colony life). The Moon's six
worlds, stage 0, are ``2026-10-29-lunar-colonization-design.md`` § 3.

The global record is the truth: ``sr_site_holder_<key>`` (the holder, a
country), ``sr_site_spec_<key>`` (1 or 2, the specialization chosen in the
founding event), ``sr_site_region_<key>`` (the holder's capital state region),
``sr_site_mirror_<key>`` (the country whose variables show the site), and per
discovery ``sr_site_disc_<d>`` (1 or 2) and ``sr_site_disc_<d>_pending``. The
holder's ``<modifier>_held`` variables are the projection, written by
``sr_site_sync`` (called with the world's key); its journal entry declares each modifier while the
variable is held (1.15 ``scaling_modifiers_while_active``, #1404). Slice 5 adds ``sr_site_free_<key>``
(a free colony: claimed, no holder), ``sr_site_autonomy_<key>`` and the rest of
``slice5_vars()``, all cleared by a release.

Outputs:

- ``common/scripted_effects/sr_sites_generated.txt``: the founding draw and the
  stage check (``sr_launch_month`` calls the draw), and the sync, mirror,
  release, transfer and monthly step, each one effect a shape of world called
  with the world's key (``Shaped``; ``sr_site_by_key`` and its chains by index
  for a caller with only the key); the choice dispatcher
  (``sr_site_choose_spec`` and ``sr_site_choose_disc``, called by an option of
  the founding and discovery events as ``choose_call`` writes it); the revolution repoint, the panel snapshot, Cede
  Colony's apply and the console's helpers; each room building's next-day hook
  (``ROOM_BUILDINGS``, below).
- ``common/journal_entries/sr_sites_generated.txt``: the solar colonization
  entry's declarations of the 80 specializations, the 40 discovery outcomes
  (under races only; under simple and full colonies an outcome is its world's
  boon, ``DISCOVERY_BOONS``) and the six facilities (an ``INJECT:`` into the
  hand-written entry, ``je_space_race.txt``).
- ``common/scripted_triggers/sr_sites_generated.txt``: Cede Colony's input filter
  and ``sr_any_site_unclaimed``; each room building's build gates.
- ``common/script_values/sr_sites_generated.txt``: ``sr_sites_held_count`` and the
  AI's value of a ceded world; each world's index (``sr_site_index_<key>``, for
  ``sr_site_by_key``); each room building's levels and room.
- ``common/script_values/sr_sites_display_generated.txt``: the panel's
  ``sr_disp_site_<key>`` and each room building's overview cell, read by the GUI
  only.
- ``common/buildings/sr_site_buildings_generated.txt``: one hidden building type
  per world, which only names it in the treaty designer.
- ``common/customizable_localization/sr_sites_generated_custom_loc.txt``: a
  world's name from its index, for the notices.

The room buildings (``ROOM_BUILDINGS``, #1951) are the Extraplanetary Base and the
Resort Colony, whose levels fill a room their country's colonies give them: the
pieces of that room still the same shape for both are written by one function
each (``render_room_*``, ``site_room_*``), called once a building.

The table is the script's own: each world's stage, launch-window body
(``gen_launch_windows.BODIES``; Mercury and the Moon have none), founding event
(``space_race_colony_events.N``), the two specializations its event offers in
option order, and the discoveries its founding seeds. ``test_solar_sites.py``
re-derives all of them from the events and the launch windows and fails when the
table and the script disagree.

Run ``python3 scripts/generators/gen_solar_sites.py [--dry-run | --check]``.
A post-load regenerator (``mod_state_server.POST_LOAD_REGENERATORS``).
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

EFFECTS_OUT = Path("common/scripted_effects/sr_sites_generated.txt")
TRIGGERS_OUT = Path("common/scripted_triggers/sr_sites_generated.txt")
VALUES_OUT = Path("common/script_values/sr_sites_generated.txt")
ENTRY_OUT = Path("common/journal_entries/sr_sites_generated.txt")
DISPLAY_OUT = Path("common/script_values/sr_sites_display_generated.txt")
BUILDINGS_OUT = Path("common/buildings/sr_site_buildings_generated.txt")
CUSTOM_LOC_OUT = Path("common/customizable_localization/sr_sites_generated_custom_loc.txt")
GUI_OUT = Path("gui/journal_entry_widgets/sr_sites_generated_rows.gui")
# Each colony's banner on its page, colony_banner_<key>.dds: cut from its founding event's picture
# by scripts/image_pipeline/gen_colony_banners.py, which writes them here.
COLONY_BANNER_DIR = "gfx/interface/illustrations/space_race"

HEADER = "# AUTO-GENERATED by scripts/generators/gen_solar_sites.py - do not edit manually.\n"


@dataclass(frozen=True)
class Site:
    key: str  # the sr_colony_<key> suffix
    name: str  # the world as its founding event's title names it (comments only)
    stage: int
    location: str  # the panel's grouping, LOCATIONS (its fleet location: fleet_location)
    body: str | None  # launch-window body; None for Mercury and the Moon (never gated)
    event: int  # space_race_colony_events.<event>
    specs: tuple[str, str]  # suffixes of the event's two specializations, in option order
    discoveries: tuple[str, ...]  # seeded at founding, in the draw's order
    kind: str  # gfx/interface/icons/space_race_icons/colony_<kind>.dds
    room: int  # people, in thousands, before modules (slices 2-3 design § 10.2)
    slots: int  # generic module slots, shared by Habitat, Defences, Spaceport (slice 4 design § 1; no Spaceport on the Moon)
    ebase_room: int  # Extraplanetary Base levels the world's room holds
    ebase_grade: int  # the throughput a base level in its room gets, in percent

    @property
    def index(self) -> int:
        return SITES.index(self) + 1

    @property
    def propellant(self) -> bool:
        """Water or volatiles to crack: a Spaceport here refills a fleet fully
        (slice 6 design § 2)."""
        return self.key in PROPELLANT_WORLDS

    @property
    def ships(self) -> tuple[bool, bool]:
        """Which of its two specializations ship goods to Earth, and so run at
        nothing while it is blockaded (slice 6 design § 8)."""
        return SHIPPING[self.key]

    @property
    def resort_room(self) -> int:
        """Resort Colony levels the world's own room holds (#1948 design § 6.1)."""
        return RESORTS[self.key][0]

    @property
    def resort_draw(self) -> int:
        """The throughput a Resort Colony level in its room gets, in percent
        (#1948 design § 6.2)."""
        return RESORTS[self.key][1]


def _s(key, name, stage, location, body, event, specs, discoveries, kind, room, slots, ebase_room, ebase_grade):
    return Site(key, name, stage, location, body, event, tuple(specs), tuple(discoveries), kind, room,
                slots, ebase_room, ebase_grade)


SITES: tuple[Site, ...] = (
    # Stage 1: Mars and the asteroids
    _s("valles_marineris", "Valles Marineris", 1, "mars", "mars", 1, ("research", "mining"), (), "mars", 50, 4, 200, 10),
    _s("olympus_mons", "Olympus Mons", 1, "mars", "mars", 2, ("atmospheric", "geothermal"), ("olympus_tubes",), "mars", 40, 3, 150, 10),
    _s("hellas_planitia", "Hellas Planitia", 1, "mars", "mars", 3, ("settlement", "astrobiology"), ("hellas_fossils",), "mars", 50, 4, 200, 10),
    _s("utopia_planitia", "Utopia Planitia", 1, "mars", "mars", 4, ("ice", "agriculture"), ("utopia_glacier",), "mars", 50, 4, 200, 10),
    _s("arcadia_planitia", "Arcadia Planitia", 1, "mars", "mars", 5, ("civilian", "military"), ("arcadia_brines",), "mars", 40, 3, 150, 10),
    _s("ceres", "Ceres", 1, "asteroids", "ceres", 6, ("waystation", "observatory"), ("ceres_reservoir",), "asteroid", 40, 3, 200, 15),
    _s("vesta", "4 Vesta", 1, "asteroids", "vesta", 7, ("mining", "science"), ("vesta_impactor",), "asteroid", 25, 2, 200, 20),
    _s("psyche", "16 Psyche", 1, "asteroids", "psyche", 8, ("industrial", "careful"), ("psyche_metal",), "asteroid", 20, 2, 300, 30),
    _s("pallas", "2 Pallas", 1, "asteroids", "pallas", 9, ("composites", "observatory"), ("pallas_water",), "asteroid", 20, 2, 150, 10),
    _s("hygiea", "10 Hygiea", 1, "asteroids", "hygiea", 10, ("volatiles", "automated"), (), "asteroid", 15, 2, 100, 5),
    # Stage 2: the Jupiter system and Venus
    _s("io", "Io", 2, "jupiter", "jupiter", 11, ("mining", "research"), ("io_roof",), "jovian", 15, 2, 100, -5),
    _s("europa", "Europa", 2, "jupiter", "jupiter", 12, ("drilling", "surface"), ("europa_life", "europa_vents"), "jovian", 30, 3, 100, -5),
    _s("ganymede", "Ganymede", 2, "jupiter", "jupiter", 13, ("settlement", "command"), ("ganymede_layers",), "jovian", 40, 3, 150, 0),
    _s("callisto", "Callisto", 2, "jupiter", "jupiter", 14, ("gateway", "agricultural"), ("callisto_archive",), "jovian", 40, 3, 150, 0),
    _s("himalia", "Himalia", 2, "jupiter", "jupiter", 15, ("telescope", "depot"), (), "jovian", 10, 1, 100, 5),
    _s("amalthea", "Amalthea", 2, "jupiter", "jupiter", 16, ("physics", "rings"), (), "jovian", 10, 1, 50, 0),
    _s("venus", "Venus Cloud Habitat", 2, "inner", "venus", 17, ("atmospheric", "extraction"), ("venus_waves",), "venus", 30, 2, 50, -10),
    # Stage 3: Mercury and the Saturn system
    _s("mercury", "Mercury", 3, "inner", None, 18, ("solar", "ice"), ("mercury_archive",), "mercury", 25, 3, 200, 5),
    _s("titan", "Titan", 3, "saturn", "saturn", 19, ("hydrocarbons", "prebiotic"), ("titan_chemistry",), "saturnian", 40, 3, 100, -15),
    _s("enceladus", "Enceladus", 3, "saturn", "saturn", 20, ("astrobiology", "water"), ("enceladus_life",), "saturnian", 20, 2, 75, -20),
    _s("rhea", "Rhea", 3, "saturn", "saturn", 21, ("propellant", "observation"), (), "saturnian", 20, 2, 100, -15),
    _s("mimas", "Mimas", 3, "saturn", "saturn", 22, ("installation", "gravity"), (), "saturnian", 10, 1, 50, -20),
    _s("iapetus", "Iapetus", 3, "saturn", "saturn", 23, ("ridge", "organics"), (), "saturnian", 15, 2, 75, -20),
    # Stage 4: the Uranus and Neptune systems
    _s("titania", "Titania", 4, "uranus", "uranus", 24, ("mining", "geophysics"), ("titania_ocean",), "uranian", 20, 2, 75, -25),
    _s("oberon", "Oberon", 4, "uranus", "uranus", 25, ("relay", "research"), (), "uranian", 20, 2, 75, -25),
    _s("miranda", "Miranda", 4, "uranus", "uranus", 26, ("rupes", "drilling"), (), "uranian", 10, 1, 50, -30),
    _s("ariel", "Ariel", 4, "uranus", "uranus", 27, ("cryovolcanic", "quarrying"), (), "uranian", 15, 2, 50, -30),
    _s("triton", "Triton", 4, "neptune", "neptune", 28, ("geyser", "gateway"), ("triton_jet",), "neptunian", 20, 2, 75, -30),
    _s("proteus", "Proteus", 4, "neptune", "neptune", 29, ("probe", "extraction"), (), "neptunian", 10, 1, 50, -35),
    # Stage 5: the Kuiper Belt and beyond
    _s("pluto", "Pluto-Charon", 5, "kuiper", "pluto", 30, ("research", "harvesting"), ("pluto_antifreeze",), "dwarf", 20, 2, 75, -35),
    _s("eris", "Eris", 5, "kuiper", "eris", 31, ("selfsufficiency", "monitoring"), (), "dwarf", 10, 1, 50, -40),
    _s("makemake", "Makemake", 5, "kuiper", "makemake", 32, ("chemistry", "solarwind"), (), "dwarf", 10, 1, 50, -40),
    _s("haumea", "Haumea", 5, "kuiper", "haumea", 33, ("dynamics", "rings"), (), "dwarf", 10, 1, 50, -40),
    _s("sedna", "Sedna", 5, "kuiper", "sedna", 34, ("outpost", "interstellar"), (), "dwarf", 10, 1, 50, -45),
    # Stage 0: the Moon (lunar colonization design § 3.1). Appended, not placed
    # first: a world's index (its place here + 1) is stored in saves
    # (sr_cf_target, sr_cf_<n>_site, sr_mq_<n>_site, sr_fl_<n>_target), so the
    # earlier 34 keep theirs. The panel's order comes from LOCATIONS.
    _s("shackleton", "Shackleton Crater", 0, "earth", None, 35, ("depot", "outpost"), (), "moon", 25, 2, 75, 0),
    _s("peary", "Peary Crater", 0, "earth", None, 36, ("solar", "observatory"), (), "moon", 15, 1, 50, 0),
    _s("tranquility", "Tranquility Base", 0, "earth", None, 37, ("heritage", "helium"), (), "moon", 20, 2, 100, 5),
    _s("marius_hills", "Marius Hills", 0, "earth", None, 38, ("lavatubes", "hardened"), (), "moon", 40, 3, 125, 5),
    _s("daedalus", "Daedalus Crater", 0, "earth", None, 39, ("telescope", "relay"), (), "moon", 10, 1, 50, 0),
    _s("imbrium", "Mare Imbrium", 0, "earth", None, 40, ("massdriver", "kreep"), (), "moon", 25, 2, 125, 0),
    # The solar expansion's further sites (EXPANSION_SITES): on Mercury, Venus and
    # Titan, beside the one each has above. Out of play while its switch is off.
    _s("caloris", "Caloris Basin", 3, "inner", None, 41, ("mining", "impact"), (), "mercury", 25, 2, 200, 5),
    _s("rachmaninoff", "Rachmaninoff Basin", 3, "inner", None, 42, ("volcanic", "hollows"), (), "mercury", 20, 2, 150, 10),
    _s("maat_mons", "Maat Mons", 2, "inner", "venus", 43, ("watch", "sulfur"), (), "venus", 20, 2, 50, -10),
    _s("maxwell_montes", "Maxwell Montes", 2, "inner", "venus", 44, ("frost", "laboratories"), (), "venus", 10, 1, 75, -20),
    _s("kraken_mare", "Kraken Mare", 3, "saturn", "saturn", 45, ("shipping", "submarine"), (), "saturnian", 30, 2, 100, -15),
)

# The solar expansion's one switch (te_solar_expansion_on, sr_site_triggers.txt;
# docs/superpowers/specs/2026-12-24-solar-expansion-design.md) and the sites it
# puts in play. While it is off such a site is never drawn, targeted, listed or
# counted, and an unclaimed one holds no stage, race or launch window open: every
# test of "is it still unclaimed?" goes through unclaimed() and claimed_or_out()
# below. What reads a site's holder needs no gate: a site out of play has none.
EXPANSION_ON = "te_solar_expansion_on"
# On a read of a site's record that a tooltip can walk: tooltip_walk_variable_audit
# asks why a new site's needs no guard.
CLAIMED_ONLY = ("  # REVIEWED 2026-12-24 (tooltip_walk_new): runs only for a claimed site, whose record its "
                "founding wrote; an unclaimed one has none in any save")
EXPANSION_SITES = frozenset({"caloris", "rachmaninoff", "maat_mons", "maxwell_montes", "kraken_mare"})


def in_expansion(site: Site) -> bool:
    return site.key in EXPANSION_SITES


def unclaimed(site: Site) -> str:
    """A trigger, any scope: the site is in play and nobody has claimed it."""
    test = f"NOT = {{ has_global_variable = sr_colony_{site.key} }}"
    return f"AND = {{ {EXPANSION_ON} = yes {test} }}" if in_expansion(site) else test


def claimed_or_out(site: Site) -> str:
    """A trigger, any scope: the site is claimed, or not in play."""
    test = f"has_global_variable = sr_colony_{site.key}"
    return f"OR = {{ {test} NOT = {{ {EXPANSION_ON} = yes }} }}" if in_expansion(site) else test

# Propellant worlds (slice 6 design § 2): water or volatiles to crack, so a
# Spaceport there refills a fleet fully; any other Spaceport refills a quarter.
PROPELLANT_WORLDS = frozenset({"utopia_planitia", "ceres", "europa", "ganymede", "callisto", "titan",
                               "enceladus", "rhea", "triton", "pluto", "kraken_mare"})

# The sites with neither water nor volatiles at hand (solar expansion design § A):
# everywhere else a colony's local industry grows faster (sr_econ_pace_water). Not
# PROPELLANT_WORLDS turned round, which is about filling a fleet's tanks: the polar
# craters' ice and Mars's buried ice keep a colony, not a fleet.
DRY_SITES = frozenset({"valles_marineris", "olympus_mons", "vesta", "psyche", "io", "himalia", "amalthea", "venus",
                       "tranquility", "marius_hills", "daedalus", "imbrium",
                       "caloris", "rachmaninoff", "maat_mons", "maxwell_montes"})

# The specializations that ship goods to Earth (slice 6 design § 8), (first,
# second) in option order: those whose goods and throughput terms
# (building_*_throughput_add, goods_output_*_mult) outnumber their research
# terms (country_tech_research_speed_mult, country_military_tech_research_speed_mult,
# country_weekly_innovation_max_add), a tie going to the first term. A
# blockade stops these and leaves research, which is radioed home, running.
# Hand-checked 2026-10-26; test_solar_sites.py re-derives it from the modifiers.
SHIPPING: dict[str, tuple[bool, bool]] = {
    "valles_marineris": (False, True), "olympus_mons": (False, True), "hellas_planitia": (False, False),
    "utopia_planitia": (True, True), "arcadia_planitia": (False, False), "ceres": (True, False),
    "vesta": (True, False), "psyche": (True, False), "pallas": (True, False), "hygiea": (True, True),
    "io": (True, False), "europa": (False, False), "ganymede": (False, False), "callisto": (False, False),
    "himalia": (False, True), "amalthea": (False, True), "venus": (False, True), "mercury": (True, True),
    "titan": (True, False), "enceladus": (False, True), "rhea": (True, False), "mimas": (False, False),
    "iapetus": (False, True), "titania": (True, False), "oberon": (False, False), "miranda": (False, False),
    "ariel": (False, True), "triton": (True, False), "proteus": (False, True), "pluto": (False, True),
    "eris": (True, False), "makemake": (False, False), "haumea": (False, True), "sedna": (False, False),
    "shackleton": (True, False), "peary": (True, False), "tranquility": (True, True),
    "marius_hills": (False, False), "daedalus": (False, False), "imbrium": (True, True),
    "caloris": (True, False), "rachmaninoff": (True, False), "maat_mons": (False, True),
    "maxwell_montes": (True, False), "kraken_mare": (True, False),
}

# The Resort Colony (#1948, docs/superpowers/specs/2026-11-21-resort-colony-building-design.md
# § 6): each world's own room for Resort Colony levels and its draw, the throughput
# a level there gets in percent, (room, draw). The room started as the world's room
# for people in thousands (`room`), a world that houses more people housing more
# guests; it was twice that from 2026-11-28 (the owner: double the resort room
# from every source), and is four times that since 2026-12-04 (the owner:
# "Resort room should be comparable to mine slots"): 3,780 levels across the 40
# worlds, 40 to 200 a world, against 4,325 of Extraplanetary Mine room, 50 to
# 300. It is its own figure, to tune on its own. Habitats and
# Terraforming don't raise it, the Off-World Resort module does. The draw is
# spectacle against the length of the trip, set by hand (§ 6.2's table). A table
# beside SITES, read through Site.resort_room and Site.resort_draw, as SHIPPING is.
RESORTS: dict[str, tuple[int, int]] = {
    "valles_marineris": (200, 25),  # the longest canyon in the solar system
    "olympus_mons": (160, 25),  # the tallest volcano
    "hellas_planitia": (200, 5),  # the deepest basin, the thickest air on Mars
    "utopia_planitia": (200, 0),
    "arcadia_planitia": (160, 0),
    "ceres": (160, 5),  # Occator's bright salt spots
    "vesta": (100, 10),  # Rheasilvia's central peak, more than twice Everest
    "psyche": (80, 0),  # bare metal
    "pallas": (80, -5),
    "hygiea": (60, -10),
    "io": (60, -5),  # volcanoes inside the radiation belts
    "europa": (120, 0),  # Jupiter overhead, hard radiation
    "ganymede": (160, 0),
    "callisto": (160, 10),  # Jupiter in the sky, outside the radiation belts
    "himalia": (40, -15),
    "amalthea": (40, -5),  # Jupiter close up, inside the belts
    "venus": (120, 15),  # a city floating in the clouds
    "mercury": (100, -5),  # the Sun up to three times as large
    "titan": (160, 10),  # flying in thick air over methane lakes
    "enceladus": (80, 15),  # ice geysers under Saturn
    "rhea": (80, 5),  # Saturn filling the sky
    "mimas": (40, 5),  # Herschel crater
    "iapetus": (60, 15),  # the only large moon that sees the rings at an angle
    "titania": (80, -15),
    "oberon": (80, -15),
    "miranda": (40, 0),  # Verona Rupes, the tallest cliff known, at the edge of the trip
    "ariel": (60, -15),
    "triton": (80, -5),  # nitrogen geysers, Neptune overhead, years out
    "proteus": (40, -25),
    "pluto": (80, -10),  # the heart's nitrogen plains, Charon overhead
    "eris": (40, -30),
    "makemake": (40, -30),
    "haumea": (40, -25),  # a ring and a four-hour day
    "sedna": (40, -35),
    "shackleton": (100, 15),  # near-endless sunlight on the rim, Earth on the horizon
    "peary": (60, 10),  # the north pole's sunlit rim
    "tranquility": (80, 30),  # Apollo 11's landing site, three days from home
    "marius_hills": (160, 15),  # lava tubes to walk through
    "daedalus": (40, 0),  # the far side: no Earth in the sky
    "imbrium": (100, 10),  # Earth over the grey plains
    "caloris": (100, 0),  # one of the largest impact basins in the solar system
    "rachmaninoff": (80, -5),
    "maat_mons": (80, 10),  # a volcano that may still erupt, seen from above it
    "maxwell_montes": (40, -20),  # ground hot enough to melt lead, under 45 atmospheres
    "kraken_mare": (120, 15),  # a sea of liquid methane to sail on
}

# Discoveries' site boons (the owner, 2026-11-25: "module-specific modifiers that
# can be applied to the sites ... boost the effect of that module at that specific
# site"). Each discovery's two options, in option order, name the module type the
# find makes stronger at its own world: the option chosen (the world's record,
# sr_site_disc_<d>, 1 or 2) adds BOON_BONUS to that module's effect there, so its
# staffed levels count double (sr_site_<type>_eff_<key>). The boon is the world's,
# as the record is: a cession or an heir takes it, a release clears it. The first
# option studies the find (a Research Station); the second puts it to use, the
# module its text names. Until 2026-11-25 each option was a small national
# modifier (sr_discovery_<d>_<a|b>, +1% research and the like); races only, which
# has no modules, keeps it.
DISCOVERY_BOONS: dict[str, tuple[str, str]] = {
    "europa_life": ("lab", "culture"),  # a biology institute / an international consortium
    "europa_vents": ("lab", "yard"),  # chemical research / instruments for hot, pressurized water
    "enceladus_life": ("lab", "culture"),  # a biological reserve / samples shared abroad
    "titan_chemistry": ("lab", "foundry"),  # the deposit's history / industrial synthesis
    "hellas_fossils": ("lab", "culture"),  # a paleontology institute / the archive opened abroad
    "olympus_tubes": ("lab", "hab"),  # an archive of volcanism / sealed habitat modules
    "utopia_glacier": ("lab", "terra"),  # a climate core / the cleanest ice for water
    "arcadia_brines": ("lab", "yard"),  # salt chemistry / corrosion-resistant equipment
    "ceres_reservoir": ("lab", "mine"),  # geochemical research / brine extraction
    "vesta_impactor": ("lab", "foundry"),  # a scientific collection / mineral sorting
    "psyche_metal": ("lab", "mine"),  # the seam's context / selective mining
    "pallas_water": ("lab", "hab"),  # early water chemistry / local water supplies
    "venus_waves": ("lab", "resort"),  # an atmospheric observatory / aerostat navigation
    "mercury_archive": ("lab", "mine"),  # volatile chemistry / a water and propellant source
    "io_roof": ("lab", "mine"),  # monitoring from a distance / mobile foundations under the plant
    "ganymede_layers": ("lab", "yard"),  # the ocean's structure / deep-ice pressure vessels
    "callisto_archive": ("lab", "hab"),  # an impact chronology / shielding and construction
    "titania_ocean": ("lab", "hab"),  # an observatory / colony engineering
    "triton_jet": ("lab", "yard"),  # a geyser observatory / the landing field moved
    "pluto_antifreeze": ("lab", "foundry"),  # the buried ocean / cryogenic systems
}
# What a boon adds to its module's effect at its world: +100%, double strength.
BOON_BONUS = 1
# The module types a boon may name: the Habitat (its share of the room) and every
# facility whose effect is its world's levels at work. Not the Administration,
# whose staffed levels are also its authority bill (Facility.bills), nor Defences
# and Spaceport, whose levels other generators read (gen_space_fleets).
BOON_TYPES = ("hab", "mine", "yard", "lab", "culture", "resort", "black", "train", "bunker", "foundry", "terra")
# The boosted facilities the AI builds at their world whatever else it needs
# (sr_mod_ai_plan, before its fallback Research Station): those of use to
# any country. The others' boons work through the needs the plan already has.
AI_BOON_ALWAYS = ("yard", "culture", "black", "train", "foundry")


# The panel's locations, in its order: the owner's nine, Earth and the Moon
# one (the fleets' location; its worlds are the Moon's, lunar colonization
# design § 8). Mercury and Venus share one.
LOCATIONS: tuple[str, ...] = ("earth", "inner", "mars", "asteroids", "jupiter", "saturn", "uranus", "neptune", "kuiper")

# The panel's groups whose worlds are each a fleet location of its own (the
# owner, 2026-12-05: "it feels very odd that a fleet at Pluto can defend Makemake
# or whatever", and "can we also split Mercury and Venus into two locations?"):
# Mercury and Venus's, the Asteroid Belt's and the Kuiper Belt's. The map and
# the Colonies view keep the nine groups; fleets, their legs and battles go by
# fleet_location.
SPLIT_LOCATIONS: frozenset[str] = frozenset({"inner", "asteroids", "kuiper"})
# A split group's worlds in the fleets' order where it isn't SITES' (which runs
# by stage): Mercury before Venus, outward from the Sun as the group's name has
# them.
SPLIT_ORDER: dict[str, tuple[str, ...]] = {"inner": ("mercury", "venus")}

# The specialization's modifier is sr_colony_<prefix>_<suffix>; the prefix is
# the world's key except where the events shortened it.
SPEC_PREFIX = {
    "hellas_planitia": "hellas",
    "utopia_planitia": "utopia",
    "arcadia_planitia": "arcadia",
    "marius_hills": "marius",
    "maat_mons": "maat",
    "maxwell_montes": "maxwell",
    "kraken_mare": "kraken",
}

# A colony's goal at each stage (space_race_values.txt's sr_solar_colonization_goal
# reads them as sr_colonization_goal_stage_<n>). Stage 0 is the Moon (lunar
# colonization design § 3.2, the owner's 2026-10-29 goals).
STAGE_GOALS = {0: 300, 1: 450, 2: 525, 3: 600, 4: 700, 5: 800}
STAGES = tuple(sorted(STAGE_GOALS))

STAGE_TITLES = {
    0: "The Moon",
    1: "Mars & Asteroids",
    2: "Jupiter System & Venus",
    3: "Mercury & Saturn System",
    4: "Uranus & Neptune Systems",
    5: "Kuiper Belt & Beyond",
}

# Cede Colony's value of a world to the AI (colony management design § 3, the
# owner's 2026-10-30 range: a giver's score of -50 to -200 with the article's
# -30 reluctance): 30 plus 10 a stage (a lunar world, stage 0, is worth 30), 8 a
# module level past the first, 1 a 1,000 of its people, at most 170. Until
# 2026-10-30 it was 20 plus 5 a stage and 5 a level, and an AI sold a colony
# for a few tens of points.
AI_VALUE_BASE = 30
AI_VALUE_PER_STAGE = 10
AI_VALUE_PEOPLE = 1000
AI_VALUE_MAX = 170

# Colony fleets (slices 2-3 design §§ 4-8). Slots per country; the automatic
# pick's score, 100 - 10 x stage - transit months / 2 - 40 x premium - 10 a
# fleet inbound - 60 if another fleet lands first, within the horizon, + 1 a
# 10,000 people the world would hold at its Habitat cap at our share
# (SCORE_PER_CREW_ROOM; colony people design § 9): a large world beats a near
# small one, but not a near large one.
FLEET_SLOTS = 6
SCORE_BASE = 100
SCORE_PER_STAGE = 10
SCORE_TRANSIT_DIVISOR = 2
SCORE_PER_PREMIUM = 40
SCORE_PER_INBOUND = 10
SCORE_BEATEN = 60
SCORE_PER_CREW_ROOM = 1
SCORE_FLOOR = -900  # above sr_cf_no_score (-1000), the "nothing eligible" mark
# The route limit (the owner, 2026-12-05): no fleet and no colony program sets out
# on a trip longer than this, twice a fleet of tenders' 84 months of supply. It
# replaced the colony draw's 15-year horizon (180 months), and covers a target
# chosen by hand, Races Only's draw and every fleet leg (gen_space_fleets
# may_depart). The owner accepted that under Races Only the world can wait at
# stage 4 or 5 for someone's better drive ("it is acceptable").
ROUTE_LIMIT_MONTHS = 168

# Population (slices 2-3 design § 10): growth a month, people a crew of one
# module level, the priority weights (Closed, Low, Normal, High).
GROWTH_PER_MONTH = 0.002
# A held colony grows faster by its holder's GROWTH_MODIFIER, a script-only type
# (space_race_modifier_types.txt) that the Clade Citizenship law carries at +0.001,
# people born adapted to low gravity and radiation (era 13 spec § 7.3; its technology,
# Self-Directed Evolution, carried it until 2026-11-24). Each world's
# sr_site_growth_<key> reads it through the holder, as the Habitat share reads
# HABITAT_MODIFIER; a free colony has no holder and grows at the base rate.
GROWTH_MODIFIER = "country_sr_colony_growth_add"
# A world's base room for people, before Habitats and Terraforming (the owner,
# 2026-11-22): its table `room` times 1 plus its holder's ROOM_MODIFIER, a
# script-only type (space_race_modifier_types.txt) that Space Colonization and
# Terraforming carry at +0.5 each, so the base room doubles with both. A Habitat
# and Terraforming add shares of the base room, so they grow with it. Read through
# the holder as the Habitat share is, and the world keeps the best factor it has
# had (sr_site_room_mult_<key>, global, set in its monthly step and cleared on
# release), so a cession or a break-away doesn't cut its people (colony people
# design § 4.4's rule). A free colony has no holder and keeps its record.
ROOM_MODIFIER = "country_sr_colony_room_add"
# A crew of one module level (colony people design § 4.2; owner, 2026-11-22):
# 10,000 people, half with Artificial Intelligence, read through the world's
# holder (sr_site_crew_per_level_<key>), so a cession changes it with the holder.
# A free colony has no holder and counts at the full crew.
CREW_PER_LEVEL = 10000
AI_CREW_PER_LEVEL = 5000
# The People view's figure is colored by how full the colony is (the owner,
# 2026-12-08), to show where a Habitat is wanted next: green while its people fill
# under ROOMY_BELOW of its room (the share at which the AI queues a Habitat, so
# green is "no Habitat needed yet"), plain from there, yellow from FULL_FROM.
PEOPLE_ROOMY_BELOW = 0.75
PEOPLE_FULL_FROM = 0.95
AI_CREW_TECH = "artificial_intelligence"
# Local industry grows faster under a holder with it (solar expansion design § A).
ECON_PACE_TECH = "molecular_assemblers"
PRIORITY_WEIGHTS = (0, 1, 2, 4)

# Modules (slice 4 design §§ 2-8). The two specializations share SPEC_BUDGET
# levels (the owner's D18). A Habitat adds HABITAT_BASE_SHARE of the base room a
# level plus the holder's HABITAT_MODIFIER, which the five slot technologies
# carry at +0.1 each (colony people design § 5), and the world keeps the best
# share it has had (sr_site_hab_share_<key>, global, set in its monthly step and
# cleared on release; § 4.4), so a cession to a holder with fewer of them, or a
# break-away, keeps the room its Habitats were built with. Types, in the order
# fabrication takes a colony's queue, with the code a shipment slot records.
SPEC_BUDGET = 4
HABITAT_BASE_SHARE = 0.5
HABITAT_MODIFIER = "country_sr_habitat_room_add"


# The facilities (colony management design § 7): generic modules that take a
# slot and need crews, each giving its effect per staffed level, summed over
# the colonies THIS holds that serve it (sr_mod_units_<key>). `ships`: stopped
# by a blockade as a goods-shipping specialization is. `modifier`: the entry
# modifier its units scale (sr_module_<key>), or None for a hook into another
# system's numbers (Extraplanetary Base room, fabrication and Space Command,
# command reliability, autonomy, a world's room for people). Codes 6 on, in
# this order: saves keep 1 to 5. Terraforming (16, era 13 spec § 7.11) is
# appended last, so the ten before it keep theirs, and only TERRAFORMABLE
# worlds take it (module_types() and its kin).
@dataclass(frozen=True)
class Facility:
    key: str
    name: str
    head: str  # the Modules view's column head
    ships: bool
    modifier: bool
    # A cost the entry declares at its staffed levels, though it is a hook and
    # has no benefit modifier: the Administration's authority (colony people
    # design § 7; the owner, 2026-11-22: "~25 per level").
    bills: bool = False


FACILITIES: tuple[Facility, ...] = (
    Facility("mine", "Mining Complex", "Mine", True, False),
    Facility("yard", "Orbital Yard", "Yard", True, False),
    Facility("lab", "Research Station", "Lab", False, True),
    Facility("culture", "Cultural Center", "Arts", False, True),
    # A hook since #1948: Resort Colony room at its world (+3% tourism output before).
    Facility("resort", "Off-World Resort", "Tour", True, False),
    Facility("black", "Black Site", "Spy", False, True),
    Facility("train", "Training Ground", "Camp", False, True),
    Facility("bunker", "Nuclear Command Center", "Nuke", False, False),
    Facility("foundry", "Materials Foundry", "Mat", True, True),
    Facility("admin", "Administration", "Gov", False, False, bills=True),
    Facility("terra", "Terraforming", "Terr", False, False),
)
FACILITY_TYPES = tuple(f.key for f in FACILITIES)
FACILITY = {f.key: f for f in FACILITIES}
# The modules that also take Space Forces Personnel under Full Colonies (the
# owner, 2026-11-25: "spaceport, defenses, black site, training ground, and
# nuclear command center should each use 1k ... Personnel (in addition to
# Crew)"): sr_pers_per_module (1,000) a level at a colony THIS holds and no one
# occupies, counted in service with the fleets and marines (sr_pers_module_levels,
# sr_pers_in_service), and their effects run at the holder's crewed share
# (sr_site_pers_share_<key>), as the fleets fire at it.
PERSONNEL_TYPES = ("def", "port", "black", "train", "bunker")
MODULE_TYPES = ("hab", "a", "b", "port", "def", *FACILITY_TYPES)
MODULE_CODES = {"a": 1, "b": 2, "hab": 3, "def": 4, "port": 5,
                **{t: 6 + n for n, t in enumerate(FACILITY_TYPES)}}
GENERIC_TYPES = ("hab", "def", "port", *FACILITY_TYPES)
CREWED_TYPES = ("a", "b", "def", "port", *FACILITY_TYPES)  # a Habitat houses the crews
SHIP_SLOTS = 8
QUEUE_SLOTS = 20  # the national module queue, first in first out (owner, 2026-10-25)
QUEUE_TOP_OP = QUEUE_SLOTS  # the move-up scripted GUI's op for place n's alt-click: n + this
MODULE_NAMES = {"a": "Specialization I", "b": "Specialization II", "hab": "Habitat",
                "def": "Defences", "port": "Spaceport", **{f.key: f.name for f in FACILITIES}}
MODULE_AI_VALUE = 8  # Cede Colony's AI value of a module level past the first

# No slots (colony people design § 4.1; owner, 2026-11-22): any module may be
# queued at any colony at the flat price, sr_module_points, and crews are the
# limit. The Habitat is the one capped module (§ 4.3): the table's `slots` (1 to
# 4) is its cap, sr_site_hab_cap_<key>, which no technology changes. Past it the
# n-th Habitat costs sr_module_points x (1 + n), with no top (the owner's call 7:
# today's limit of 8 past went), and one is queued only while the module stock
# can hold its price (sr_mod_fab_stock_cap, sr_colony_module_values.txt): the
# base stock of 500 holds the fourth's, and storage and a year's fabrication the
# rest, so Module Storage buys reach past the cap.

# The Modules view's lines of cells (colony management design § 8), in order;
# Terraforming on a fourth line of its own, shown on the worlds that take it.
MODULE_LINES = (("a", "b", "hab", "port", "def"), FACILITY_TYPES[:5], FACILITY_TYPES[5:10], ("terra",))

# Terraforming (era 13 spec § 7.11): works on the world itself, so its room for
# people grows over decades. It is a world's (world_of: Mars's five sites are one
# world, the Moon's six another, every other site a world of its own; the
# owner, 2026-11-28), with a difficulty (TERRA_WORLDS) that multiplies both its
# job and how many levels may work at once, so every world takes 25 years at
# the quickest and the harder ones need that many times the crews. The worlds
# with the gravity to hold an air (about 0.1 g and up) and a way to get one:
#   Mars 1: thin air already, ice, a 24.6-hour day.
#   Callisto and Ganymede 2: ice to make air from; dim, with long days, and
#     Ganymede under Jupiter's radiation until the air reaches about 0.15 bar.
#   Titan 3: 1.5 bar of nitrogen already, but about 195 degrees of warming in 1%
#     of Earth's sunlight (mirrors or fusion: no greenhouse gas stays a gas in
#     its cold upper air), and its methane must go before there can be oxygen.
#   Europa 3: lethal radiation until the air reaches about 0.14 bar (an air
#     shields better on a light world, its mass overhead being pressure over
#     gravity), and its thin ice over an ocean melts into a sea.
#   The Moon 3: all its air shipped in, an iceberg some 170 km across for a bar;
#     two-week nights.
#   Venus 4: a sunshade, and 90 bar of carbon dioxide to be rid of.
#   Mercury 5: its air shipped deep into the sun's well, a sunshade, 88-day days.
# Not Io (no water, and its volcanoes repave it), nor the small moons, asteroids
# and dwarf planets (too little gravity to hold an air).
#
# A staffed level does a month's work a month into its world's record
# (sr_world_terra_done_<world>, global: the world's, so a cession, a release or
# a level coming down keeps it, and every colony there gains by it, rivals'
# included). The job is TERRA_FULL_MONTHS a site times the difficulty; each
# TERRA_LEVEL_MONTHS a site times the difficulty adds TERRA_ROOM_SHARE of each
# colony's base room there, so on Mars, worked in full, a level adds 4% of the
# base room a year. Up to TERRA_MAX_LEVELS a site times the difficulty work at
# once anywhere on the world, counting every holder's queue and every shipment;
# the whole job is TERRA_MAX_LEVELS shares (+300%), at least 25 years. Finished,
# the world's levels stand down and free their crews. Queued with the holder's
# TERRA_MARKER (the technology's), occupation stops a colony's work.
TERRA_WORLDS: dict[str, int] = {"mars": 1, "callisto": 2, "ganymede": 2, "titan": 3, "europa": 3,
                                "moon": 3, "venus": 4, "mercury": 5}
TERRA_LEVEL_MONTHS = 300
TERRA_ROOM_SHARE = 1
TERRA_MAX_LEVELS = 3
TERRA_FULL_MONTHS = TERRA_MAX_LEVELS * TERRA_LEVEL_MONTHS
TERRA_MARKER = "country_sr_terraforming_bool"
TERRA_AI_FILL = 0.5  # the AI terraforms a world once its people fill half its room

# Extraplanetary Bases from colonies (design § 9): every country's near-Earth
# room, the technology it needs (the Extraplanetary Base itself comes earlier,
# with In-Situ Resource Utilization: lunar colonization design § 6), and the
# grade of a level past all of its room, in percent.
NEAR_EARTH_ROOM = 10
NEAR_EARTH_TECH = "asteroid_mining"
OVERFLOW_GRADE = -75

# The Resort Colony (#1948 design § 6.1): Earth orbit's room, for every country
# with the building's technology, at draw 0 (10 until 2026-11-28, when the owner
# doubled the resort room from every source); the draw of a level past all of the
# room, the base's figure but its own constant.
ORBIT_RESORT_ROOM = 20
RESORT_TECH = "space_colonization"
RESORT_OVERFLOW_DRAW = -75


# The two buildings whose levels fill a room their country's colonies give it
# (#1951): the Extraplanetary Base (design § 9) and the Resort Colony (#1948
# design § 6). The resort's room began as a copy of the base's; what is still
# the same shape is written from here, one function a piece called once for each
# building: the levels built and queued, the room (each world's and the
# country's), the build gates, the next-day hook and the overview cell's display
# values. Where the levels go is each one's own: the base's month places them by
# record (gen_ebase.py, ground types design § 8), the resort's room fills best
# draw first (render_resort_fill). So are the two refreshes, the hook's events
# (space_race_events.110, .112), the cell's last line and the base's
# sr_disp_ebase_next_past / _next_profit, all hand-written.
@dataclass(frozen=True)
class RoomBuilding:
    key: str  # the names' infix: sr_<key>_room_total, sr_site_<key>_room_<site>, sr_disp_<key>_*
    name: str  # comments only
    design: str  # where its room is designed, comments only
    building: str
    tech: str  # the building's technology: the overview cell shows with it
    home: str  # the room every country has, comments only
    home_tech: str  # the technology that room needs
    home_room: int
    site_room: str  # the Site attribute holding a world's own room
    facility: str  # the module whose staffed levels add sr_mod_<facility>_room to its world's room
    measure: str  # what a level gets in the room, in percent: var:sr_<key>_<measure>, its average
    overflow: int  # a level past all of the room, in percent
    hook_event: str  # the room's refresh the day after a level finishes


EBASE = RoomBuilding("ebase", "Extraplanetary Base", "design § 9", "building_space_mine",
                     "in_situ_resource_utilization", "the near-Earth asteroids", NEAR_EARTH_TECH, NEAR_EARTH_ROOM,
                     "ebase_room", "mine", "grade", OVERFLOW_GRADE, "space_race_events.110")
RESORT = RoomBuilding("resort", "Resort Colony", "#1948 design § 6", "building_space_resort",
                      RESORT_TECH, "Earth orbit", RESORT_TECH, ORBIT_RESORT_ROOM,
                      "resort_room", "resort", "draw", RESORT_OVERFLOW_DRAW, "space_race_events.112")
ROOM_BUILDINGS = (EBASE, RESORT)

# The overview cell shows built and queued levels apart ("9999 +999 / 9999") only
# while each figure fits under these (test_space_race_labels.py measures the word
# at them); otherwise their sum.
SPLIT_QUEUED_UNDER = 1000
SPLIT_FIGURE_UNDER = 10000

# The Moon's six worlds (lunar colonization design § 3): stage 0, at Earth's
# location, never gated, founded the month their fleet leaves (§ 3.3). A module
# for one takes no shipment slot either (the owner, 2026-11-15): it is installed
# the month it is built, unless Earth is blockaded (sr_mod_fab_build_lunar).
LUNAR: tuple[Site, ...] = tuple(s for s in SITES if s.stage == 0)


# The worlds with several sites on them (owner, 2026-11-24): a holder's
# marines on one of its colonies there defend each of its colonies on that
# world, and its Defences fire for each of them and add half their hardness.
# The Moon's six sites are its Earth location's, Mars's five its location's;
# with the solar expansion Mercury and Venus have three each and Titan two
# (inert while it is off: the further sites have no holder). Every other site
# is a world of its own (Jupiter's six are six moons). An Orbital Yard reaches
# further: YARD_SYSTEMS below.
SHARED_WORLDS: dict[str, str] = {"moon": "the Moon", "mars": "Mars", "mercury": "Mercury", "venus": "Venus",
                                 "titan": "Titan"}

# The expansion's sites' worlds, each named after the site it had before.
_EXPANSION_WORLD: dict[str, str] = {"caloris": "mercury", "rachmaninoff": "mercury", "maat_mons": "venus",
                                    "maxwell_montes": "venus", "kraken_mare": "titan"}


def world_of(site: Site) -> str:
    """The world the site stands on: a SHARED_WORLDS key, or the site's own."""
    if site in LUNAR:
        return "moon"
    if site.location == "mars":
        return "mars"
    return _EXPANSION_WORLD.get(site.key, site.key)


def world_mates(site: Site) -> list[Site]:
    """The other sites on the same world, in table order (none for most)."""
    return [s for s in SITES if s is not site and world_of(s) == world_of(site)]


def world_sites(world: str) -> list[Site]:
    """The sites on a world (world_of), in table order."""
    return [s for s in SITES if world_of(s) == world]


def expansion_world(world: str) -> bool:
    """The solar expansion adds sites to the world."""
    return any(in_expansion(s) for s in world_sites(world))


def sites_before(world: str) -> int:
    """The world's sites in play while the solar expansion is off."""
    return sum(not in_expansion(s) for s in world_sites(world))


def world_name(world: str) -> str:
    """A world's name, for comments: the shared worlds' own, else its one site's."""
    return SHARED_WORLDS.get(world) or world_sites(world)[0].name


TERRAFORMABLE = frozenset(s.key for s in SITES if world_of(s) in TERRA_WORLDS)


def terra_worlds() -> list[str]:
    """The worlds that take Terraforming, in the order of their first site."""
    out: list[str] = []
    for s in SITES:
        if world_of(s) in TERRA_WORLDS and world_of(s) not in out:
            out.append(world_of(s))
    return out


def terra_difficulty(world: str) -> int:
    return TERRA_WORLDS[world]


def terra_cap(world: str) -> int:
    """The levels that may work on the world at once, every holder's."""
    return TERRA_MAX_LEVELS * terra_difficulty(world) * len(world_sites(world))


def terra_full(world: str) -> int:
    """The world's whole job, in months of a staffed level's work."""
    return TERRA_FULL_MONTHS * terra_difficulty(world) * len(world_sites(world))


def terra_per_share(world: str) -> int:
    """The months of work that add TERRA_ROOM_SHARE of each colony's base room."""
    return TERRA_LEVEL_MONTHS * terra_difficulty(world) * len(world_sites(world))


# The places an Orbital Yard builds for (the owner, 2026-11-25: "all Jupiter's
# moons, Saturn's moons, etc. should count as the same place - i.e. you can
# build modules on Europa with an Orbital Yard on Io. This should not be the
# case for defenses, though."). A yard builds for every colony of its holder's
# on its world (world_of) and, around a giant planet, on any of that planet's
# moons. Only the yard reads this: Defences and marines still share by
# world_of, so each of those moons defends itself. The asteroids, the Kuiper
# Belt's dwarf planets, Venus and Mercury stay a place each.
YARD_SYSTEMS: dict[str, str] = {"jupiter": "Jupiter", "saturn": "Saturn", "uranus": "Uranus",
                                "neptune": "Neptune"}

# The places with several sites, each with its own hover on a yard's cell
# (je_space_race_widget_mod_yard_tt_<place>); every other site's names itself
# alone (yard_tooltip).
YARD_PLACES: tuple[str, ...] = (*SHARED_WORLDS, *YARD_SYSTEMS)


def yard_place_of(site: Site) -> str:
    """The place an Orbital Yard at `site` builds for: its planet's name around a
    giant planet ("jupiter", "saturn", "uranus", "neptune"), else world_of."""
    if site.location in YARD_SYSTEMS:
        return site.location
    return world_of(site)


def yard_mates(site: Site) -> list[Site]:
    """The other sites a yard at `site` builds for, and whose yards build for it,
    in table order: its world's (world_mates) and its planet's other moons."""
    return [s for s in SITES if s is not site and yard_place_of(s) == yard_place_of(site)]


def yard_tooltip(site: Site) -> str:
    """The loc key of the hover on the site's Orbital Yard cell, which names the
    colonies its yard builds for."""
    place = yard_place_of(site)
    return f"je_space_race_widget_mod_yard_tt_{place if place in YARD_PLACES else 'alone'}"


def lunar_open_test(var: str, place_type: str | None = None) -> str:
    """A country-scope trigger: `var` (a queue place's site) names a lunar world
    that can take a module now, neither blockaded nor occupied (a module built
    for one would be lost at once; review of #1847); false while it is unset.
    With `place_type` (the place's type variable), also one the stock can pay
    for: every module at sr_module_points, a Habitat at the world's
    sr_mod_hab_cost_<key> (sr_mq_head_cost's prices)."""
    parts = []
    for s in LUNAR:
        terms = [f"{var} ?= {s.index}", f"NOT = {{ has_global_variable = sr_site_blockaded_{s.key} }}",
                 f"NOT = {{ has_global_variable = sr_site_occupier_{s.key} }}", *_paid_terms(s, place_type)]
        parts.append("AND = { " + " ".join(terms) + " }")
    return "OR = { " + " ".join(parts) + " }"


def _paid_terms(site: Site, place_type: str | None) -> list[str]:
    """With `place_type` (a queue place's type variable), the stock can pay for
    the place's module at `site`: every module at sr_module_points, a Habitat at
    the world's sr_mod_hab_cost_<key> (sr_mq_head_cost's prices). None without."""
    if not place_type:
        return []
    return ["sr_mod_fab_stock_value >= sr_module_points",
            f"OR = {{ NOT = {{ {place_type} ?= {MODULE_CODES['hab']} }} sr_mod_fab_stock_value >= sr_mod_hab_cost_{site.key} }}"]


def ready_test(var: str, place_type: str | None = None) -> str:
    """A country-scope trigger: `var` (a queue place's site) names a world whose
    module can be built now (the owner, 2026-11-23: a module waiting for a launch
    window stays in the queue, its points in the stock, rather than holding a
    shipment slot, and the first module that can go is built first). A world
    with one of our Orbital Yards on it (yard_ready_test: no slot, no window, the
    owner, 2026-11-24), a lunar
    world that can take it now (lunar_open_test: it needs no slot), or, with a
    shipment slot free, Mercury, or a world whose window is open or opens within
    sr_mod_build_lead_months (sr_mod_wait_months_<key>: 0 while it is open or
    windows don't bind THIS, and a window's last month counts as missed). False
    while `var` is unset. Launches barred is the caller's test. With
    `place_type`, also one the stock can pay for (_paid_terms)."""
    slot = []
    for s in SITES:
        if s in LUNAR:
            continue
        terms = [f"{var} ?= {s.index}"]
        if s.body:
            terms.append(f"sr_mod_wait_months_{s.key} <= sr_mod_build_lead_months")
        slot.append("AND = { " + " ".join(terms + _paid_terms(s, place_type)) + " }")
    return ("OR = { " + yard_ready_test(var, place_type) + " " + lunar_open_test(var, place_type)
            + " AND = { sr_ms_has_free_slot = yes OR = { " + " ".join(slot) + " } } }")


def yard_builds_test(site: Site) -> str:
    """A country-scope trigger: a module for `site` is built at an Orbital Yard in
    its place (the owner, 2026-11-24, and 2026-11-25 for a giant planet's moons):
    THIS holds the site, neither blockaded nor occupied, and has an Orbital Yard
    level there or at a colony of its own in the same place that serves it
    (yard_mates: its world, or any moon of its planet; site_serves: held, not
    blockaded, not occupied, as the yard's fabrication points need). Such a
    module takes no shipment slot, waits for no launch window or launch, and is
    not one of the month's sr_mod_fab_per_month (sr_mod_month); it costs the
    same points."""
    yards = [f"{level_value('yard', site)} >= 1"]
    yards += [f"AND = {{ {site_serves(m)} {level_value('yard', m)} >= 1 }}"
              for m in yard_mates(site) if "yard" in generic_types(m)]
    return f"{site_serves(site)} OR = {{ {' '.join(yards)} }}"


def yard_ready_test(var: str, place_type: str | None = None) -> str:
    """A country-scope trigger: `var` (a queue place's site) names a world whose
    module is built at an Orbital Yard in its place now (sr_site_yard_builds_<key>,
    yard_builds_test); false while it is unset. With `place_type`, also one the
    stock can pay for (_paid_terms)."""
    parts = [" ".join([f"{var} ?= {s.index}", f"sr_site_yard_builds_{s.key} = yes", *_paid_terms(s, place_type)])
             for s in SITES if "yard" in generic_types(s)]
    return "OR = { " + " ".join(f"AND = {{ {p} }}" for p in parts) + " }"

# No Spaceport on a lunar world (design § 3.1): fleets dock at Earth, the same
# location. module_types() and its kin
# drop the Spaceport for these, so no queue, shipment, building or panel cell
# is emitted for one; sr_site_port_value_<key> stays, a constant 0, because the
# integrity step (sr_fleet_combat_effects.txt) reads it for every world.
NO_SPACEPORT = frozenset(s.key for s in SITES if s.location == "earth")

# The Moon Landing's "Where the Eagle Shall Land" choice (space_race_events.txt,
# the country variable sr_moon_site_<site>) gives -25% progress on the lunar
# world it names, for that country (design § 3.4): sr_landing_site_factor in
# sr_cf_goal_<key>, so the target's goal and the fleet's cost both show it.
# Peary and Imbrium match no landing site.
LANDING_SITES = {
    "shackleton": "sr_moon_site_shackleton",
    "tranquility": "sr_moon_site_tranquility",
    "marius_hills": "sr_moon_site_equatorial",
    "daedalus": "sr_moon_site_far_side",
}


def _types_at(site: Site, types: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(t for t in types if not (t == "port" and site.key in NO_SPACEPORT)
                 and not (t == "terra" and site.key not in TERRAFORMABLE))


def terraformable(site: Site) -> bool:
    return site.key in TERRAFORMABLE


def module_types(site: Site) -> tuple[str, ...]:
    """MODULE_TYPES the world takes: all but a lunar world's Spaceport, and
    Terraforming only where it makes sense (TERRAFORMABLE)."""
    return _types_at(site, MODULE_TYPES)


def generic_types(site: Site) -> tuple[str, ...]:
    """GENERIC_TYPES the world takes (its slots)."""
    return _types_at(site, GENERIC_TYPES)


def crewed_types(site: Site) -> tuple[str, ...]:
    """CREWED_TYPES the world takes."""
    return _types_at(site, CREWED_TYPES)


def spec_modifiers(site: Site) -> tuple[str, str]:
    prefix = SPEC_PREFIX.get(site.key, site.key)
    a, b = (f"sr_colony_{prefix}_{suffix}" for suffix in site.specs)
    return a, b


def discovery_modifiers(discovery: str) -> tuple[str, str]:
    """A discovery's two outcomes, in option order: the events'
    choice (choose_call(<name>)), the boon's tooltip (<name>_tt) under simple and full
    colonies (DISCOVERY_BOONS), and the modifier races only declares."""
    return f"sr_discovery_{discovery}_a", f"sr_discovery_{discovery}_b"


def site_boons(site: Site) -> dict[str, list[tuple[str, int]]]:
    """The module types the world's discoveries can boost, each with the
    (discovery, option) pairs that boost it, in the table's order."""
    out: dict[str, list[tuple[str, int]]] = {}
    for d in site.discoveries:
        for option, t in enumerate(DISCOVERY_BOONS[d], start=1):
            out.setdefault(t, []).append((d, option))
    return out


def boosted(site: Site, t: str) -> bool:
    return t in site_boons(site)


def eff_value(site: Site, t: str) -> str:
    """The any-scope value of a facility's effective levels at the world: its
    staffed levels, times its boon where a discovery there can boost it."""
    k = site.key
    return f"sr_site_{t}_eff_{k}" if boosted(site, t) else f"sr_site_{t}_staffed_{k}"


def hab_share_eff(site: Site) -> str:
    """The share of the base room a Habitat level adds at the world, its boon
    included where a discovery there can boost Habitats."""
    k = site.key
    return f"sr_site_hab_share_eff_{k}" if boosted(site, "hab") else f"sr_site_hab_share_value_{k}"


def module_vars(site: Site, k: str | None = None) -> list[str]:
    """The world's module levels (slice 4 design § 2). `k`: the key's text, a
    shaped body's $KEY$ (the site gives only its module types)."""
    k = site.key if k is None else k
    return [f"sr_site_lvl_a_{k}", f"sr_site_lvl_b_{k}", *(f"sr_site_{t}_{k}" for t in generic_types(site))]


def level_value(t: str, site: Site) -> str:
    """The any-scope value of the world's level of module type t."""
    return f"sr_site_lvl_{t}_value_{site.key}" if t in ("a", "b") else f"sr_site_{t}_value_{site.key}"


def stage_sites(stage: int) -> list[Site]:
    return [s for s in SITES if s.stage == stage]


def site_building(site: Site) -> str:
    return f"building_sr_site_{site.key}"


# A world's name in the overview's 154-wide cells (audit SPC-6; 16-point
# tooltip face): sr_site_name_<key>, or for a name too long for them its short
# form, sr_site_short_<key> (test_space_race_labels.py measures every one).
SHORT_NAMES = frozenset({"venus", "shackleton", "rachmaninoff"})


def overview_name_key(site: Site) -> str:
    return f"sr_site_short_{site.key}" if site.key in SHORT_NAMES else f"sr_site_name_{site.key}"


def panel_order() -> list[Site]:
    return [s for loc in LOCATIONS for s in SITES if s.location == loc]


def ebase_tiers() -> list[Site | None]:
    """The Extraplanetary Base room in filling order (design § 9): the best grade
    first, ties in table order, the near-Earth room (None) first among grade 0."""
    keyed = [((-s.ebase_grade, 1, s.index), s) for s in SITES] + [((0, 0, 0), None)]
    return [s for _, s in sorted(keyed, key=lambda pair: pair[0])]


def resort_tiers() -> list[Site | None]:
    """The Resort Colony room in filling order (#1948 design § 6.3): the best
    draw first, ties in table order, Earth orbit (None) first among draw 0."""
    keyed = [((-s.resort_draw, 1, s.index), s) for s in SITES] + [((0, 0, 0), None)]
    return [s for _, s in sorted(keyed, key=lambda pair: pair[0])]


def choices() -> list[tuple[str, Site, str, int]]:
    """Every modifier an option of the founding and discovery events grants
    (choose_call(modifier)): (modifier, site, kind, option)."""
    out = []
    for site in SITES:
        for option, modifier in enumerate(spec_modifiers(site), start=1):
            out.append((modifier, site, "spec", option))
        for discovery in site.discoveries:
            for option, modifier in enumerate(discovery_modifiers(discovery), start=1):
                out.append((modifier, site, discovery, option))
    return out


# ---------------------------------------------------------------------------
# The founding draw and the stage check
# ---------------------------------------------------------------------------

# Stages 3-5 need Deep Space Exploration or a colony beyond the Moon, under
# every setting (design § 4): a lunar colony alone keeps the entry's
# `possible` (its first branch), so the draw and the target test it per world.
DEEP_SPACE_OPEN = ("OR = { modifier:country_sr_deep_space_exploration_program_bool = yes "
                   "sr_has_colony_beyond_moon = yes }")


def _draw_branch(site: Site, stage0: bool = False) -> list[str]:
    """One world's branch of the draw. `stage0`: the stage-0 block's own lunar
    worlds, which carry the lunar_stage0_draw self-check's OK (Races Only's
    first stage founds; lunar colonization plan, review focus 4)."""
    t = "\t\t\t"
    lines = [f"{t}10 = {{", f"{t}\ttrigger = {{",
             f"{t}\t\t{unclaimed(site)}"]
    if site.stage >= 1:
        # Beyond the Moon needs the Mars Landing (lunar colonization design § 4),
        # in whichever stage's block the world is listed.
        lines.append(f"{t}\t\tsr_colonization_beyond_moon = yes")
    if site.body is None:
        lines.append(f"{t}\t\tsr_launch_ungated_departs = yes")
    else:
        lines.append(f"{t}\t\tsr_launch_site_departs = {{ BODY = {site.body} }}")
    if site.stage >= 3:
        lines.append(f"{t}\t\t{DEEP_SPACE_OPEN}")
    lines += [f"{t}\t}}",
              f"{t}\tset_global_variable = {{ name = sr_colony_{site.key} value = yes }}",
              f"{t}\tset_global_variable = {{ name = sr_site_holder_{site.key} value = root }}",
              f"{t}\t{sync_call(site.key)}"]
    if site in LUNAR:
        # The first lunar colony takes the Moon Base's place (design § 3.6), in
        # the stage-0 block and as a released world under a later stage alike.
        lines.append(f"{t}\tsr_lunar_colony_founded = yes")
    if site.body is not None:
        lines.append(f"{t}\tsr_launch_window_gate_check = {{ BODY = {site.body} }}")
    if stage0:
        lines += [f"{t}\tif = {{",
                  f"{t}\t\tlimit = {{ NOT = {{ has_global_variable = sr_lunar_stage0_draw_ok_logged }} }}",
                  f"{t}\t\tset_global_variable = {{ name = sr_lunar_stage0_draw_ok_logged value = yes }}",
                  f'{t}\t\tdebug_log = "TE_SELF_CHECK OK lunar_stage0_draw world={site.key} '
                  "country=[THIS.GetCountry.GetNameNoFormatting] (the Moon's stage drew and founded a world "
                  'under Races Only; docs/testing/solar-colonies-playtest.md) date=[TimeKeeper.GetCurrentDate.GetString]"',
                  f"{t}\t}}"]
    for discovery in site.discoveries:
        lines.append(f"{t}\tsr_seed_colony_discovery = {{ DISCOVERY = {discovery} }}")
    lines += [f"{t}\ttrigger_event = {{ id = space_race_colony_events.{site.event} }}", f"{t}}}"]
    return lines


def render_draw() -> list[str]:
    out = [
        "# Solar System Colonization - establish a colony at a random unclaimed location.",
        "# Only a site a fleet can leave for now is drawn, and only among the cheapest",
        "# (Global Commons § 5.2): each site's trigger asks sr_launch_site_departs for",
        "# its window body (Mercury and the Moon, never gated, sr_launch_ungated_departs). The body of",
        "# each site is the generator's BODIES table (scripts/generators/",
        "# gen_launch_windows.py; test_launch_windows.py holds the two equal). Called",
        "# from sr_launch_month only, which checks first that some site can depart.",
        "# The claim names its holder (sr_site_holder_<key>), and the site's sync puts",
        "# it on the holder's count; the specialization follows in the event. Each",
        "# stage also lists every earlier stage's worlds: they are claimed while those",
        "# stages are full, so their branches pass only for a released world (a dead",
        "# holder with no heir, design § 6).",
        "sr_establish_colony_effect = {",
        "\t# Initialize stage if needed",
        "\tif = {",
        "\t\tlimit = { NOT = { has_global_variable = sr_colonization_stage } }",
        "\t\tset_global_variable = { name = sr_colonization_stage value = 0 }",
        "\t}",
        "\t# Count the world's claimed sites before the draw. Once every site is",
        "\t# claimed (stage 5 full) the stage lists below have no valid entry and",
        "\t# claim nothing, so the first-colony charter must follow an actual claim,",
        "\t# not the bar filling.",
        "\tset_local_variable = { name = sr_colonies_claimed_before value = sr_total_global_colonies }",
        "",
    ]
    for stage in STAGES:
        out.append(f"\t# ===== STAGE {stage}: {STAGE_TITLES[stage]} =====")
        out.append("\tif = {" if stage == STAGES[0] else "\telse_if = {")
        out.append(f"\t\tlimit = {{ global_var:sr_colonization_stage = {stage} }}")
        out.append("\t\trandom_list = {")
        for site in stage_sites(stage):
            out += _draw_branch(site, stage0=stage == 0)
        if stage > STAGES[0]:
            out.append("\t\t\t# Released worlds of the stages before")
            for earlier in range(STAGES[0], stage):
                for site in stage_sites(earlier):
                    out += _draw_branch(site)
        out += ["\t\t}", "\t}"]
    out += _draw_trailer() + ["}"]
    return out


def render_stage_check() -> list[str]:
    out = ["# Check if current colonization stage is complete and advance",
           "sr_check_colony_stage_effect = {"]
    for stage in STAGES:
        nxt = "All done" if stage == 5 else f"Stage {stage + 1}"
        out.append(f"\t# Stage {stage} complete → {nxt}")
        out.append("\tif = {" if stage == STAGES[0] else "\telse_if = {")
        out += ["\t\tlimit = {", f"\t\t\tglobal_var:sr_colonization_stage = {stage}"]
        out += [f"\t\t\t{claimed_or_out(s)}" for s in stage_sites(stage)]
        out.append("\t\t}")
        if stage == 5:
            out.append("\t\tset_global_variable = { name = sr_all_colonies_complete value = yes }")
        else:
            out.append(f"\t\tset_global_variable = {{ name = sr_colonization_stage value = {stage + 1} }}")
        out.append("\t}")
    out.append("}")
    return out


# ---------------------------------------------------------------------------
# Parameterized per-world effects (2026-11-30)
# ---------------------------------------------------------------------------
# The game never finishes loading once vanilla and the mods define about 8,190
# scripted effects. So an effect whose body is the same at every world, the
# world's key aside, is written once and called with the key, and with the
# world's index, launch-window body or terraformed world where its body names
# them: `sr_site_sync = { KEY = <key> }`, not `sr_site_sync_<key> = yes`. A
# family whose bodies take a different shape at some worlds has one such effect
# a shape (a lunar world's modules: no Spaceport; Shaped, below), its call
# naming whatever else differs, the Moon's and Mars's other colonies among it
# (they defend each other: sr_site_hold_on_<world>, sr_site_declare_on_<world>,
# sr_site_aut_step_on_<world>). The *_call helpers below name the right one for a
# world, and every call is written through them. A call passes exactly the
# arguments its callee's body names (script_argument_audit). A hand-written
# helper with no more than the key reaches its world's shape through
# `sr_site_by_key = { DO = <family> KEY = $KEY$ }` (set_free, rejoin, release,
# found, install): the world's index, then the family's
# chain by index, one effect with no parameters, so compiled once.
KEY_ARG = "$KEY$"
INDEX_ARG = "$INDEX$"


class _KeyArg:
    """A parameterized body's stand-in for a Site, for the helpers that read
    only a world's key (level_value, md_floor, md_level_var): its key is the
    $KEY$ argument."""
    key = KEY_ARG


def _call(name: str, **args: object) -> str:
    """A call of the parameterized effect `name`, its arguments in order."""
    return f"{name} = {{ " + " ".join(f"{a} = {v}" for a, v in args.items()) + " }"


def sync_call(k: str) -> str:
    """The world's projection (sr_site_sync). `k` a key or KEY_ARG."""
    return _call("sr_site_sync", KEY=k)


def clear_ties_call(k: str) -> str:
    return _call("sr_site_clear_ties", KEY=k)


def free_or_release_call(k: str) -> str:
    return _call("sr_site_free_or_release", KEY=k)


def self_build_call(k: str) -> str:
    return _call("sr_site_self_build", KEY=k)


def note_inbound_call(k: str) -> str:
    return _call("sr_cf_note_inbound", KEY=k)


def md_clear_call(k: str) -> str:
    return _call("sr_md_clear", KEY=k)


def transfer_call(site: Site, cause: str) -> str:
    return _call("sr_site_transfer", KEY=site.key, INDEX=site.index, CAUSE=cause)


def free_step_call(site: Site) -> str:
    return _call("sr_site_free_step", KEY=site.key, INDEX=site.index)


def terra_step_call(site: Site, months: int) -> str:
    return _call("sr_site_terra_step", KEY=site.key, WORLD=world_of(site), MONTHS=months)


def cf_dispatch_call(site: Site) -> str:
    """A fleet leaves for the world: a lunar world's founded at once
    (sr_cf_dispatch_lunar), Mercury's with no launch window (sr_cf_dispatch_ungated),
    any other's through its window body's gate (sr_cf_dispatch)."""
    if site in LUNAR:
        return _call("sr_cf_dispatch_lunar", KEY=site.key, INDEX=site.index)
    # Under Full Colonies the colony ship goes up as a fleet bound for the
    # world's fleet location (colony ships design § 3.1): its key and code.
    where = dict(LOC=fleet_location(site), CODE=location_code(fleet_location(site)))
    if site.body is None:
        return _call("sr_cf_dispatch_ungated", KEY=site.key, INDEX=site.index, **where)
    return _call("sr_cf_dispatch", KEY=site.key, INDEX=site.index, BODY=site.body, **where)


def fleet_location(site: Site) -> str:
    """Where a fleet guarding or bound for the world is: the world itself in a
    split group (SPLIT_LOCATIONS), else its panel group."""
    return world_of(site) if site.location in SPLIT_LOCATIONS else site.location


# The fleet locations in the panel's order: a split group's worlds in its place,
# in SITES' order (gen_launch_windows.LOCATIONS; test_colony_ships holds the two
# equal).
FLEET_LOCATIONS: tuple[str, ...] = tuple(
    k for loc in LOCATIONS
    for k in (SPLIT_ORDER.get(loc, tuple(s.key for s in SITES if s.location == loc))
              if loc in SPLIT_LOCATIONS else (loc,)))

# A fleet location's code (gen_launch_windows.LOCATIONS' `code`), stored in a
# fleet's variables: the nine of the old locations keep theirs, Mercury and
# Venus's 2 now Venus's, the Belt's 4 Ceres's and the Kuiper Belt's 9 Pluto's;
# the other nine take 10 to 18.
FLEET_CODES: dict[str, int] = {
    "earth": 1, "venus": 2, "mars": 3, "ceres": 4, "jupiter": 5, "saturn": 6, "uranus": 7, "neptune": 8,
    "pluto": 9, "vesta": 10, "psyche": 11, "pallas": 12, "hygiea": 13, "eris": 14, "makemake": 15,
    "haumea": 16, "sedna": 17, "mercury": 18,
}


def location_code(loc: str) -> int:
    """A fleet location's code, 1 to 18 (FLEET_CODES)."""
    return FLEET_CODES[loc]


# The body each fleet location's legs are measured to (gen_launch_windows.LOCATIONS'
# `body`; test_colony_ships holds the two equal): each its own, since Mercury
# stopped flying Venus's legs (2026-12-05).
LEG_BODY: dict[str, str] = {loc: loc for loc in FLEET_LOCATIONS}


# The drives by sr_drive_level (gen_launch_windows.DRIVES' keys, in order): the
# leg tables and propellant capacities sr_cf_reach_<loc> reads.
REACH_DRIVES: tuple[str, ...] = ("chemical", "fusion", "torch", "antimatter")


def full_reach(site: Site) -> str:
    """Under Full Colonies a lone colony ship's propellant covers the leg to the
    world's location this month (sr_cf_reach_<loc>; colony ships design § 3.1),
    no fleet of a power at war with us is at Earth (§ 3.1: a colony ship
    alone there would be caught at once), and none at the world's location or on
    its way there could catch a ship alone where it lands (sr_cf_war_clear_<loc>;
    § 5, Stage 2: at least as fast as our drive, or any where our colony ties
    the ship). A lunar world has none of the tests: it takes no
    fleet and can't be intercepted (the coordinator's decision for the owner).
    Under Simple Colonies, today's rule alone. The war test is last: it walks
    every fleet power's slots, and only a country at war reaches it."""
    return (f"OR = {{ NOT = {{ sr_colonies_full_enabled = yes }} "
            f"AND = {{ sr_cf_reach_{fleet_location(site)} = yes NOT = {{ sr_earth_hostile_present = yes }} "
            f"sr_cf_war_clear_{fleet_location(site)} = yes }} }}")


def cf_slot_for(site: "Site | None") -> str:
    """A slot for the world's colony ship: an empty one, or under Full Colonies our
    lowest store at Earth, whose slot the launch takes when none is empty
    (sr_cf_slot_free_for, sr_site_triggers.txt; colony ships design § 14 and the
    owner's every month's progress aboard, 2026-12-05). The same for every
    world: the cost no longer decides it."""
    return "sr_cf_slot_free_for = yes"


def cf_found_now_call(site: Site) -> str:
    """Founded at once: through the window body's gate (sr_cf_found_now), or with
    no window, Mercury and the Moon (sr_cf_found_now_ungated)."""
    if site.body is None:
        return _call("sr_cf_found_now_ungated", KEY=site.key)
    return _call("sr_cf_found_now", KEY=site.key, BODY=site.body)


def shares_world(site: Site) -> bool:
    """Other colonies stand on its world (the Moon, Mars): their marines defend
    it and it declares itself free with them, so its hold, declaration and
    autonomy step name them and stay its own."""
    return bool(world_mates(site))


def aut_step_call(site: Site) -> str:
    """On the Moon and Mars its world's own step, with the other colonies there
    (AUT_STEP); any other world's the shared one."""
    if shares_world(site):
        return AUT_STEP.call(site)
    return _call("sr_site_aut_step", KEY=site.key, INDEX=site.index)


def hold_call(site: Site | None) -> str:
    """`site` None: the call inside a parameterized body, for a world alone on its own."""
    if site is not None and shares_world(site):
        return HOLD.call(site)
    return _call("sr_site_hold", KEY=site.key if site else KEY_ARG, INDEX=site.index if site else INDEX_ARG)


def declare_call(site: Site | None) -> str:
    if site is not None and shares_world(site):
        return DECLARE.call(site)
    return _call("sr_site_declare", KEY=site.key if site else KEY_ARG, INDEX=site.index if site else INDEX_ARG)


# The module types a world takes (generic_types) come in three sets: a
# Spaceport and no Terraforming, both, or a lunar world's Terraforming and no
# Spaceport. The effects that walk them are one a set: <name><suffix>.
MODULE_SHAPES: dict[tuple[str, ...], str] = {
    tuple(t for t in GENERIC_TYPES if t != "terra"): "",
    GENERIC_TYPES: "_terra",
    tuple(t for t in GENERIC_TYPES if t != "port"): "_lunar",
}


def module_shape(site: Site) -> str:
    """The suffix of the world's module set (MODULE_SHAPES); a set not listed fails."""
    return MODULE_SHAPES[generic_types(site)]


def md_month_call(site: Site) -> str:
    return _call(f"sr_md_month_at{module_shape(site)}", KEY=site.key)


def md_finish_call(site: Site) -> str:
    return _call(f"sr_md_finish{module_shape(site)}", KEY=site.key)


def effect_body(text: str, call: str) -> str:
    """What `call` runs in `text` (an effects file's text): for `name = yes` the
    effect's own body, for `name = { A = x ... }` the parameterized effect's
    with each $A$ replaced by its value, as the engine does. It reads the
    definition (at a line's start), never a call. For tests and tools that read
    one world's effect: effect_body(text, sync_call(key))."""
    m = re.fullmatch(r"(\w+) = (?:yes|\{ (.*) \})", call.strip())
    if not m:
        raise ValueError(f"not a call: {call}")
    d = re.search(rf"(?m)^{re.escape(m.group(1))}\s*=\s*\{{", text)
    if not d:
        raise ValueError(f"no definition of {m.group(1)}")
    depth, i = 1, d.end()
    while depth:
        depth += (text[i] == "{") - (text[i] == "}")
        i += 1
    body = text[d.end():i - 1]
    for arg, value in re.findall(r"(\w+) = (\S+)", m.group(2) or ""):
        body = body.replace(f"${arg}$", value)
    return body


# ---------------------------------------------------------------------------
# Shaped families: a per-world effect written once a shape
# ---------------------------------------------------------------------------
# Every scripted effect counts against the engine's load ceiling, so a family of
# per-world effects is one parameterized effect a shape: the worlds whose bodies
# are the same once the tokens that name the world (its key, index, discoveries,
# specializations, the colonies it shares a world with) are arguments. A shape
# with members that differ only in their arguments is checked here, at every
# write: its body with each member's arguments put in is that member's own.
#
# A call that knows the world names its shape (Shaped.call). One that has only
# the key, a hand-written helper's `$KEY$` or a parameterized body's, goes
# through sr_site_by_key = { DO = <family> KEY = <key> }: the world's index
# (sr_site_index_<key>) into local_var:sr_site_key_now, then the family's chain
# by index (sr_site_<family>_by_index), which names each world's shape. The
# chain is one effect with no arguments, so a call through it compiles nothing
# per world.

BY_KEY_VAR = "sr_site_key_now"


def site_index_value(k: str) -> str:
    """The world's index as a script value, for sr_site_by_key."""
    return f"sr_site_index_{k}"


def by_key_call(do: str, k: str) -> str:
    """The family `do`'s effect for the world `k` (a key or KEY_ARG), through its
    chain by index: for a call that has only the key."""
    return _call("sr_site_by_key", DO=do, KEY=k)


def by_key_lines(do: str, k: str) -> list[str]:
    """What `by_key_call` does, written out, for an effect that sr_site_by_key itself runs: an effect with parameters
    that leads back to itself can hang a load (scripts/analysis/template_reentry.py)."""
    return [f"set_local_variable = {{ name = {BY_KEY_VAR} value = {site_index_value(k)} }}", f"sr_site_{do}_by_index = yes"]


def _mates_args(mates: "list[Site]") -> dict[str, object]:
    """The other colonies on a world, or of a launch body, as arguments: Mn its key
    and In its index, in table order."""
    out: dict[str, object] = {}
    for n, t in enumerate(mates, start=1):
        out[f"M{n}"] = t.key
        out[f"I{n}"] = t.index
    return out


def _mates_of(a: dict[str, object]) -> list[tuple[object, object]]:
    """The (key, index) pairs _mates_args put in `a`, in order."""
    out = []
    n = 1
    while f"M{n}" in a:
        out.append((a[f"M{n}"], a[f"I{n}"]))
        n += 1
    return out


def _disc_args(site: Site) -> dict[str, object]:
    """The world's discoveries as arguments: DISC, and DISC2 for a second."""
    return {("DISC" if n == 1 else f"DISC{n}"): d for n, d in enumerate(site.discoveries, start=1)}


def _discs_of(a: dict[str, object]) -> list[object]:
    return [a[x] for x in ("DISC", "DISC2", "DISC3") if x in a]


def _disc_suffix(site: Site) -> str:
    """A shape's name for its discoveries: none, one or two."""
    return ("", "_disc", "_disc2")[len(site.discoveries)]


def _subst(lines: list[str], args: dict[str, object]) -> list[str]:
    """`lines` with each $ARG$ replaced by its value, as the engine does."""
    out = []
    for line in lines:
        for a, v in args.items():
            line = line.replace(f"${a}$", str(v))
        out.append(line)
    return out


@dataclass(frozen=True)
class Shaped:
    """A family of per-world effects written one parameterized effect a shape.
    `name(site)` is the world's shape, `args(site)` its arguments in order (one
    token each), and `body(site, args)` the effect's lines with every token that
    names the world taken from `args` (the site gives only its shape). `do`: the
    family's chain by index, for sr_site_by_key."""
    name: Callable[[Site], str]
    args: Callable[[Site], dict[str, object]]
    body: Callable[[Site, dict[str, object]], list[str]]
    head: Callable[[str], list[str]]
    do: str | None = None
    only: Callable[[Site], bool] = lambda site: True  # the family's worlds

    def call(self, site: Site) -> str:
        """The world's effect, as a call (effect_body reads it)."""
        return _call(self.name(site), **self.args(site))

    def body_in(self, text: str, site: Site | str) -> str:
        """What the world's effect runs in `text` (an effects file's text), its
        arguments put in: for tests and tools that read one world's effect.
        `site` a Site or its key."""
        if isinstance(site, str):
            site = next(s for s in SITES if s.key == site)
        return effect_body(text, self.call(site))

    def shapes(self) -> dict[str, list[Site]]:
        out: dict[str, list[Site]] = {}
        for site in SITES:
            if self.only(site):
                out.setdefault(self.name(site), []).append(site)
        return out

    def render(self) -> list[str]:
        out: list[str] = []
        for name, members in self.shapes().items():
            holes = {a: f"${a}$" for a in self.args(members[0])}
            template = self.body(members[0], holes)
            for site in members:
                args = self.args(site)
                if list(args) != list(holes):
                    raise ValueError(f"{name}: {site.key} takes {list(args)}, the shape {list(holes)}")
                if _subst(template, args) != self.body(site, args):
                    raise ValueError(f"{name}: {site.key}'s body is not its shape's with its arguments")
            for line in template:
                if re.search(r"\[[^\]]*\$\w+\$", line):
                    raise ValueError(f"{name}: an argument inside a [...] accessor: {line.strip()}")
            out += ["", *self.head(name), f"{name} = {{", *template, "}"]
        return out

    def render_chain(self) -> list[str]:
        """The family's chain by index (sr_site_by_key), naming each world's shape.
        `?=`: a tooltip's walk writes no local variable, and then calls none."""
        name = f"sr_site_{self.do}_by_index"
        return [f"# The world local_var:{BY_KEY_VAR} (sr_site_by_key = {{ DO = {self.do} }}): its shape's effect.",
                *_by_index(name, f"local_var:{BY_KEY_VAR}", self.call, op="?=")]


def render_by_key() -> list[str]:
    return ["# The family DO's effect for the world KEY, for a call that has only the key: the",
            f"# world's index (sr_site_index_<key>) into local_var:{BY_KEY_VAR}, then the family's",
            "# chain by index, sr_site_<DO>_by_index (one effect with no arguments, so this",
            "# compiles nothing per world). DO one of set_free, rejoin, release, found, install.",
            "sr_site_by_key = {",
            f"\tset_local_variable = {{ name = {BY_KEY_VAR} value = {site_index_value('$KEY$')} }}",
            "\tsr_site_$DO$_by_index = yes",
            "}"]


# ---------------------------------------------------------------------------
# The record: sync, mirror, release, transfer, the monthly step
# ---------------------------------------------------------------------------

def _mirror_on_body(site: Site, a: dict[str, object]) -> list[str]:
    k = a["KEY"]
    # Each specialization at its level times the colony's staffing (slice 4
    # design § 3): the founding choice reads level 1, the other 0, until a
    # module raises them.
    # The entry declares each one at sr_site_mult_<a|b>_<key> while it is held
    # (render_entry_declarations).
    out = []
    for slot, held in (("a", a["A"]), ("b", a["B"])):
        out += ["\tif = {",
                f"\t\tlimit = {{ sr_site_lvl_{slot}_value_{k} >= 1 }}",
                f"\t\tsr_site_mark_held = {{ VAR = {held} }}",
                "\t}",
                "\telse = {",
                f"\t\tsr_site_clear_held = {{ VAR = {held} }}",
                "\t}"]
    # A discovery made there is ours as made. Its outcome is the world's boon
    # under simple and full colonies (DISCOVERY_BOONS, read from the record by
    # sr_site_boon_<type>_<key>), and under races only, which has no modules, the
    # outcome's modifier, which the entry declares while <modifier>_held is set.
    for d in _discs_of(a):
        da, db = discovery_modifiers(d)
        out += ["\tif = {",
                f"\t\tlimit = {{ has_global_variable = sr_site_disc_{d} global_var:sr_site_disc_{d} = 1 }}",
                f"\t\tsr_site_mark_held = {{ VAR = {da}_held }}",
                f"\t\tsr_site_clear_held = {{ VAR = {db}_held }}",
                f"\t\tsr_site_set_discovery_done = {{ DISCOVERY = {d} }}",
                "\t}",
                "\telse_if = {",
                f"\t\tlimit = {{ has_global_variable = sr_site_disc_{d} global_var:sr_site_disc_{d} = 2 }}",
                f"\t\tsr_site_mark_held = {{ VAR = {db}_held }}",
                f"\t\tsr_site_clear_held = {{ VAR = {da}_held }}",
                f"\t\tsr_site_set_discovery_done = {{ DISCOVERY = {d} }}",
                "\t}",
                "\telse_if = {",
                f"\t\tlimit = {{ has_global_variable = sr_site_disc_{d}_pending }}",
                f"\t\tsr_site_set_discovery_pending = {{ DISCOVERY = {d} }}",
                "\t}"]
    out += ["\tset_variable = { name = sr_colony_count value = sr_sites_held_count }"]
    return out


def _unmirror_body(site: Site, a: dict[str, object]) -> list[str]:
    k = a["KEY"]
    out = [f"\tsr_site_clear_held = {{ VAR = {a['A']} }}",
           f"\tsr_site_clear_held = {{ VAR = {a['B']} }}"]
    for d in _discs_of(a):
        da, db = discovery_modifiers(d)
        out += [f"\tsr_site_clear_held = {{ VAR = {da}_held }}",
                f"\tsr_site_clear_held = {{ VAR = {db}_held }}",
                f"\tsr_site_clear_discovery = {{ DISCOVERY = {d} }}"]
    out += [f"\tif = {{ limit = {{ has_variable = sr_emig_prio_{k} }} remove_variable = sr_emig_prio_{k} }}"]
    # The world leaves the holder's module queue (slice 4 design § 7), and any
    # level it was taking down stays up (dismantling, owner 2026-10-31).
    out += [f"\tsr_mq_drop_site = {{ INDEX = {a['INDEX']} }}", f"\t{md_clear_call(k)}"]
    out += ["\tset_variable = { name = sr_colony_count value = sr_sites_held_count }"]
    return out


def _spec_args(site: Site) -> dict[str, object]:
    """The world's two specializations as arguments: A and B, the variables that
    show each held (<modifier>_held, which the entry's declaration reads). The
    variable, not the modifier: a call never names a scaling modifier."""
    a, b = spec_modifiers(site)
    return {"A": f"{a}_held", "B": f"{b}_held"}


MIRROR_ON = Shaped(
    name=lambda s: f"sr_site_mirror_on{_disc_suffix(s)}",
    args=lambda s: {"KEY": s.key, **_spec_args(s), **_disc_args(s)},
    body=_mirror_on_body,
    head=lambda name: [f"# The holder of the world KEY shows it ({name}): its specializations at their",
                       "# levels (A and B, the variables that show each held), and the outcome of each",
                       "# discovery made there (DISC)."],
    do="mirror_on")

UNMIRROR = Shaped(
    name=lambda s: f"sr_site_unmirror{_disc_suffix(s)}",
    args=lambda s: {"KEY": s.key, "INDEX": s.index, **_spec_args(s), **_disc_args(s)},
    body=_unmirror_body,
    head=lambda name: [f"# The country that showed the world KEY (index INDEX) no longer does ({name}):",
                       "# its specializations (A and B, held) and its discoveries' outcomes (DISC) cleared, the",
                       "# world out of its module queue."],
    do="unmirror")


def _sync() -> list[str]:
    """The world KEY's projection (any scope): the old mirror unmirrors, the
    holder shows it. The same at every world: one parameterized effect."""
    k = KEY_ARG
    return [
        "# The world KEY's projection: the country that shows it and no longer holds it",
        "# unmirrors it, and its holder shows it: what sr_site_by_key does, written out, since it",
        "# runs this itself and a load can hang on an effect that leads back to itself.",
        "sr_site_sync = {",
        "\t# The country that shows the site and no longer holds it loses it.",
        "\tif = {",
        "\t\tlimit = {",
        f"\t\t\thas_global_variable = sr_site_mirror_{k}",
        "\t\t\tOR = {",
        f"\t\t\t\tNOT = {{ has_global_variable = sr_site_holder_{k} }}",
        f"\t\t\t\tNOT = {{ global_var:sr_site_mirror_{k} ?= global_var:sr_site_holder_{k} }}",
        f"\t\t\t\thas_global_variable = sr_site_occupier_{k}",
        "\t\t\t}",
        "\t\t}",
        f"\t\tglobal_var:sr_site_mirror_{k} ?= {{",
        "\t\t\tif = {",
        "\t\t\t\tlimit = { is_country_alive = yes }",
        *(f"\t\t\t\t{line}" for line in by_key_lines("unmirror", k)),
        "\t\t\t}",
        "\t\t}",
        f"\t\tremove_global_variable = sr_site_mirror_{k}",
        "\t}",
        "\t# The holder shows it, unless it is occupied (slice 6 design § 9.2: an occupied",
        "\t# world gives its modifiers to no one).",
        "\tif = {",
        "\t\tlimit = {",
        f"\t\t\tglobal_var:sr_site_holder_{k} ?= {{ is_country_alive = yes }}",
        f"\t\t\tNOT = {{ has_global_variable = sr_site_occupier_{k} }}",
        "\t\t}",
        f"\t\tglobal_var:sr_site_holder_{k} = {{ {' '.join(by_key_lines('mirror_on', k))} }}",
        f"\t\tset_global_variable = {{ name = sr_site_mirror_{k} value = global_var:sr_site_holder_{k} }}{CLAIMED_ONLY}",
        "\t}",
        "}",
    ]


def _release_body(site: Site, a: dict[str, object]) -> list[str]:
    k = a["KEY"]
    out = [f"\tif = {{ limit = {{ has_global_variable = sr_site_holder_{k} }} remove_global_variable = sr_site_holder_{k} }}",
           f"\t{sync_call(k)}",
           f"\tif = {{ limit = {{ has_global_variable = sr_colony_{k} }} remove_global_variable = sr_colony_{k} }}",
           f"\tif = {{ limit = {{ has_global_variable = sr_site_spec_{k} }} remove_global_variable = sr_site_spec_{k} }}",
           f"\tif = {{ limit = {{ has_global_variable = sr_site_region_{k} }} remove_global_variable = sr_site_region_{k} }}",
           f"\tif = {{ limit = {{ has_global_variable = sr_site_pop_{k} }} remove_global_variable = sr_site_pop_{k} }}",
           f"\tif = {{ limit = {{ has_global_variable = sr_site_hab_share_{k} }} remove_global_variable = sr_site_hab_share_{k} }}",
           f"\tif = {{ limit = {{ has_global_variable = sr_site_room_mult_{k} }} remove_global_variable = sr_site_room_mult_{k} }}"]
    out += [f"\tif = {{ limit = {{ has_global_variable = {var} }} remove_global_variable = {var} }}"
            for var in module_vars(site, k)]
    for d in _discs_of(a):
        out += [f"\tif = {{ limit = {{ has_global_variable = sr_site_disc_{d} }} remove_global_variable = sr_site_disc_{d} }}",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_disc_{d}_pending }} remove_global_variable = sr_site_disc_{d}_pending }}"]
    # Slice 5: a released world is free of autonomy, freedom and ties too.
    out += [f"\tif = {{ limit = {{ has_global_variable = {var} }} remove_global_variable = {var} }}"
            for var in (*slice5_vars(site, k), *economy_vars(k))]
    out += [f"\t{clear_ties_call(k)}"]
    # Slice 6: its marines are lost, its integrity, occupation and blockade cleared
    # (a ruin is set after the release, by the destruction itself).
    out += [f"\tif = {{ limit = {{ has_global_variable = {var} }} remove_global_variable = {var} }}"
            for var in slice6_vars(site, k)]
    out += [f'\tdebug_log = "TE_SR_SITES released {k}"']
    return out


RELEASE = Shaped(
    name=lambda s: f"sr_site_release{module_shape(s)}{_disc_suffix(s)}",
    args=lambda s: {"KEY": s.key, **_disc_args(s)},
    body=_release_body,
    head=lambda name: [f"# The world KEY released ({name}): its record cleared, its module levels and",
                       "# discoveries (DISC) among it, its ties and its marines."],
    do="release")


def _transfer() -> list[str]:
    """One parameterized effect for every world (KEY, INDEX, CAUSE)."""
    k, i = KEY_ARG, INDEX_ARG
    return [
        "# Moves the world KEY (index INDEX) to scope:sr_site_to_<key>; scope:sr_site_from_<key>,",
        "# when saved, is the country it leaves. CAUSE names what follows (sr_site_effects.txt):",
        "# treaty (Cede Colony), heir (a dead holder's), quiet (an adoption).",
        "sr_site_transfer = {",
        "\tif = {",
        f"\t\tlimit = {{ scope:sr_site_to_{k} ?= {{ is_country_alive = yes }} }}",
        f"\t\tset_global_variable = {{ name = sr_site_holder_{k} value = scope:sr_site_to_{k} }}",
        "\t\t# The garrison is its holder's and goes home (slice 5 design § 1), and with it",
        "\t\t# the hold at the break level (sr_site_hold).",
        f"\t\tif = {{ limit = {{ has_global_variable = sr_site_garrison_{k} }} remove_global_variable = sr_site_garrison_{k} }}",
        f"\t\tif = {{ limit = {{ has_global_variable = sr_site_resisting_{k} }} remove_global_variable = sr_site_resisting_{k} }}",
        f"\t\tif = {{ limit = {{ has_global_variable = sr_site_garrison_due_{k} }} remove_global_variable = sr_site_garrison_due_{k} }}",
        "\t\t# A treaty ends an occupation (slice 6 design § 9.2); an heir takes the world",
        "\t\t# occupied. Its marines go home, whoever gains it (§ 9.6, #2022).",
        f"\t\tsr_site_transfer_marines = {{ KEY = {k} }}",
        f"\t\tsr_site_transfer_occupation_$CAUSE$ = {{ KEY = {k} }}",
        f"\t\t{sync_call(k)}",
        f"\t\tscope:sr_site_to_{k} = {{ sr_site_gained_$CAUSE$ = {{ INDEX = {i} }} }}",
        f"\t\tscope:sr_site_from_{k} ?= {{",
        "\t\t\tif = {",
        "\t\t\t\tlimit = { is_country_alive = yes }",
        "\t\t\t\t# The sync recounts through the mirror, which an occupied world has none of.",
        "\t\t\t\tset_variable = { name = sr_colony_count value = sr_sites_held_count }",
        f"\t\t\t\tsr_site_lost_$CAUSE$ = {{ INDEX = {i} }}",
        "\t\t\t}",
        "\t\t}",
        "\t\tsr_sites_refresh_players = yes",
        "\t}",
        "}",
    ]


def _terra_monthly(site: Site, k: str | None = None) -> list[str]:
    """Terraforming's month (era 13 spec § 7.11), before the projection, so the
    sync sees levels that stand down. `k` as in module_vars: a world of its own
    is its key's world."""
    if not terraformable(site):
        return []
    k = site.key if k is None else k
    world = world_of(site) if shares_world(site) else k
    return [
        "\t# 3b. Terraforming (simple and full; era 13 spec § 7.11): the colony's staffed",
        "\t# levels add to its world's works, up to the whole job, unless it is occupied",
        "\t# (sr_site_terra_step).",
        "\tif = {",
        "\t\tlimit = {",
        "\t\t\tsr_colonies_contested_enabled = yes",
        f"\t\t\tsr_site_terra_value_{k} > 0",
        "\t\t}",
        f"\t\t{_call('sr_site_terra_step', KEY=k, WORLD=world, MONTHS=1)}",
        "\t}",
    ]


def render_expansion_begin() -> list[str]:
    """Once a game, the month the solar expansion's switch is first found on."""
    out = ["# The solar expansion's sites come into play (once a game, sr_sites_global_monthly). A",
           "# world's terraforming is a job a site, so on a world that gains sites the work done",
           "# grows with the job: its colonies keep the share of room it has given them.",
           "sr_expansion_sites_begin = {",
           "\tset_global_variable = { name = sr_expansion_sites_begun value = yes }"]
    for w in terra_worlds():
        if not expansion_world(w):
            continue
        out += ["\tif = {",
                f"\t\tlimit = {{ has_global_variable = sr_world_terra_done_{w} }}",
                f"\t\tset_global_variable = {{ name = sr_world_terra_done_{w} value = {{ "
                f"value = sr_world_terra_done_value_{w} multiply = sr_world_sites_{w} divide = {sites_before(w)} }} }}",
                "\t}"]
    out += ["}", "",
            "# The switch found off again: the job is a site's once more, so the work done shrinks",
            "# with it and the colonies keep their share. Rounded to a hundred-thousandth.",
            "sr_expansion_sites_end = {",
            "\tremove_global_variable = sr_expansion_sites_begun"]
    for w in terra_worlds():
        if not expansion_world(w):
            continue
        out += ["\tif = {",
                f"\t\tlimit = {{ has_global_variable = sr_world_terra_done_{w} }}",
                f"\t\tset_global_variable = {{ name = sr_world_terra_done_{w} value = {{ "
                f"value = sr_world_terra_done_value_{w} multiply = {sites_before(w)} divide = {len(world_sites(w))} }} }}",
                "\t}"]
    return out + ["}"]


def _terra_step() -> list[str]:
    """MONTHS months of the colony's share of its world's terraforming at this
    month's pace; once the world is finished, the colony's levels stand down
    (era 13 spec § 7.11). One parameterized effect for every site that takes
    Terraforming (KEY, WORLD its world_of, MONTHS)."""
    k, w = KEY_ARG, "$WORLD$"
    return [
        "# The colony KEY's part in its world WORLD's works, MONTHS months at this month's pace",
        "# (its staffed Terraforming levels; none while occupied), up to the world's whole job.",
        "# The world finished, the colony's levels stand down and free their crews; the work",
        "# done stays the world's.",
        "sr_site_terra_step = {",
        "\tif = {",
        f"\t\tlimit = {{ sr_site_terra_rate_{k} > 0 }}",
        "\t\tset_global_variable = {",
        f"\t\t\tname = sr_world_terra_done_{w}",
        "\t\t\tvalue = {",
        f"\t\t\t\tvalue = sr_site_terra_rate_{k}",
        "\t\t\t\tmultiply = $MONTHS$",
        f"\t\t\t\tadd = sr_world_terra_done_value_{w}",
        f"\t\t\t\tmax = sr_world_terra_full_{w}",
        "\t\t\t}",
        "\t\t}",
        "\t}",
        "\tif = {",
        "\t\tlimit = {",
        f"\t\t\thas_global_variable = sr_site_terra_{k}",
        f"\t\t\tNOT = {{ sr_world_terra_open_{w} = yes }}",
        "\t\t}",
        f"\t\tremove_global_variable = sr_site_terra_{k}",
        f'\t\tdebug_log = "TE_SR_MODULES {k}: {w} terraformed; the Terraforming levels here stand down"',
        "\t}",
        "}",
    ]


def _monthly_body(site: Site, args: dict[str, object]) -> list[str]:
    k, i = args["KEY"], args["INDEX"]
    a, b = args["A"], args["B"]
    return [
        "\t# 1. The holder's capital, for the dead-holder rule.",
        f"\tglobal_var:sr_site_holder_{k} ?= {{",
        "\t\tif = {",
        "\t\t\tlimit = { is_country_alive = yes exists = capital }",
        f"\t\t\tset_global_variable = {{ name = sr_site_region_{k} value = capital.state_region }}",
        "\t\t\t# The best Habitat share the world has had (colony people design § 4.4).",
        f"\t\t\tset_global_variable = {{ name = sr_site_hab_share_{k} value = sr_site_hab_share_value_{k} }}",
        "\t\t\t# ... and the best base room factor (Space Colonization, Terraforming).",
        f"\t\t\tset_global_variable = {{ name = sr_site_room_mult_{k} value = sr_site_room_mult_value_{k} }}",
        "\t\t}",
        "\t}",
        "\t# 2. A dead holder: its capital region's owner inherits, or the world is released.",
        "\tif = {",
        "\t\tlimit = {",
        f"\t\t\thas_global_variable = sr_site_holder_{k}",
        f"\t\t\tNOT = {{ global_var:sr_site_holder_{k} ?= {{ is_country_alive = yes }} }}",
        "\t\t}",
        "\t\t# Self-check (once a game): which guard caught the dead holder.",
        "\t\tif = {",
        "\t\t\tlimit = { NOT = { has_global_variable = sr_sites_dead_holder_noted } }",
        "\t\t\tset_global_variable = { name = sr_sites_dead_holder_noted value = yes }",
        "\t\t\tif = {",
        f"\t\t\t\tlimit = {{ exists = global_var:sr_site_holder_{k} }}",
        f'\t\t\t\tdebug_log = "TE_SELF_CHECK OK site_dead_holder {k}: the stored country exists, is_country_alive = no caught it"',
        "\t\t\t}",
        "\t\t\telse = {",
        f'\t\t\t\tdebug_log = "TE_SELF_CHECK OK site_dead_holder {k}: exists caught it"',
        "\t\t\t}",
        "\t\t}",
        f"\t\tglobal_var:sr_site_region_{k} ?= {{",
        "\t\t\tordered_scope_state = {",
        "\t\t\t\tlimit = { owner = { sr_site_can_hold = yes } }",
        "\t\t\t\torder_by = state_population",
        "\t\t\t\tmax = 1",
        f"\t\t\t\towner = {{ save_scope_as = sr_site_to_{k} }}",
        "\t\t\t}",
        "\t\t}",
        "\t\tif = {",
        f"\t\t\tlimit = {{ exists = scope:sr_site_to_{k} }}",
        f"\t\t\t{_call('sr_site_transfer', KEY=k, INDEX=i, CAUSE='heir')}",
        "\t\t\tif = {",
        f"\t\t\t\tlimit = {{ NOT = {{ global_var:sr_site_holder_{k} ?= {{ is_country_alive = yes }} }} }}",
        f'\t\t\t\tdebug_log = "TE_SELF_CHECK BROKEN site_dead_holder {k}: the heir did not take it"',
        "\t\t\t}",
        "\t\t}",
        "\t\t# No heir: an occupied world passes to its occupier (slice 6 design § 9.2); a",
        "\t\t# world with people becomes a free colony under simple and full (slice 5",
        "\t\t# design § 5), any other is released.",
        "\t\telse_if = {",
        f"\t\t\tlimit = {{ global_var:sr_site_occupier_{k} ?= {{ sr_site_can_hold = yes }} }}",
        f"\t\t\tglobal_var:sr_site_occupier_{k} = {{ save_scope_as = sr_site_to_{k} }}",
        f"\t\t\t{_call('sr_site_transfer', KEY=k, INDEX=i, CAUSE='heir')}",
        "\t\t}",
        "\t\telse = {",
        f"\t\t\t{free_or_release_call(k)}",
        "\t\t}",
        "\t}",
        "\t# 3. A claim with no holder (a free colony aside): a country showing it adopts it;",
        "\t# after the grace, released.",
        "\telse_if = {",
        "\t\tlimit = {",
        f"\t\t\thas_global_variable = sr_colony_{k}",
        f"\t\t\tNOT = {{ has_global_variable = sr_site_holder_{k} }}",
        f"\t\t\tNOT = {{ has_global_variable = sr_site_free_{k} }}",
        "\t\t}",
        "\t\trandom_country = {",
        "\t\t\tlimit = {",
        "\t\t\t\tis_country_alive = yes",
        f"\t\t\t\tOR = {{ has_variable = {a} has_variable = {b} }}",
        "\t\t\t}",
        f"\t\t\tsave_scope_as = sr_site_to_{k}",
        "\t\t}",
        "\t\tif = {",
        f"\t\t\tlimit = {{ exists = scope:sr_site_to_{k} }}",
        f"\t\t\t{_call('sr_site_transfer', KEY=k, INDEX=i, CAUSE='quiet')}",
        "\t\t}",
        "\t\telse = {",
        f"\t\t\t{by_key_call('release', k)}",
        "\t\t}",
        "\t}",
        *_terra_monthly(site, k),
        "\t# 4. The projection.",
        f"\t{sync_call(k)}",
        "\t# 5. A free colony: its suppliers, their ties, a petition (slice 5 design § 3).",
        "\tif = {",
        f"\t\tlimit = {{ has_global_variable = sr_site_free_{k} }}",
        f"\t\t{_call('sr_site_free_step', KEY=k, INDEX=i)}",
        "\t}",
        "\t# 6. Growth, up to the room (simple and full; slices 2-3 design § 10.2), less a",
        "\t# Habitat's share while one comes down (sr_site_room_held_<key>); at a free",
        "\t# colony only while someone supplies it. The month's factor, sr_site_growth_<key>,",
        "\t# is faster under the holder's Clade Citizenship law (era 13 spec § 7.3).",
        "\tif = {",
        "\t\tlimit = {",
        "\t\t\tsr_colonies_contested_enabled = yes",
        f"\t\t\tNOT = {{ {EXPANSION_ON} = yes }}",
        f"\t\t\thas_global_variable = sr_site_pop_{k}",
        f"\t\t\tglobal_var:sr_site_pop_{k} > 0",
        "\t\t\tOR = {",
        f"\t\t\t\tNOT = {{ has_global_variable = sr_site_free_{k} }}",
        f"\t\t\t\tsr_site_suppliers_value_{k} >= 1",
        "\t\t\t}",
        "\t\t}",
        "\t\tset_global_variable = {",
        f"\t\t\tname = sr_site_pop_{k}",
        "\t\t\tvalue = {",
        f"\t\t\t\tvalue = global_var:sr_site_pop_{k}",
        f"\t\t\t\tmultiply = sr_site_growth_{k}",
        f"\t\t\t\tmax = sr_site_room_held_{k}",
        "\t\t\t}",
        "\t\t}",
        "\t}",
        "\t# 6b. The colony a Sabotage Colony operation strikes loses its share of people",
        "\t# (sr_cov_colony_pushes_refresh picked it; its autonomy is in the pressure).",
        "\tif = {",
        "\t\tlimit = {",
        "\t\t\tsr_colonies_contested_enabled = yes",
        f"\t\t\tglobal_var:sr_site_holder_{k} ?= {{ var:sr_cov_push_sabotage_site ?= {i} }}",
        "\t\t}",
        f"\t\tglobal_var:sr_site_holder_{k} = {{ sr_site_sabotage_at = {{ KEY = {k} }} }}",
        "\t}",
        "\t# 6c. Its economy (solar expansion design § A): births and deaths in growth's",
        "\t# place, then its local industry. After the sabotage, whose losses it reads.",
        "\tif = {",
        "\t\tlimit = {",
        "\t\t\tsr_colonies_contested_enabled = yes",
        f"\t\t\t{EXPANSION_ON} = yes",
        f"\t\t\thas_global_variable = sr_site_pop_{k}",
        f"\t\t\tglobal_var:sr_site_pop_{k} > 0",
        "\t\t}",
        f"\t\tsr_site_econ_step = {{ KEY = {k} }}",
        "\t}",
        "\t# 7. A held colony's autonomy (simple and full; slice 5 design § 2).",
        "\tif = {",
        "\t\tlimit = {",
        "\t\t\tsr_colonies_contested_enabled = yes",
        f"\t\t\tglobal_var:sr_site_holder_{k} ?= {{ is_country_alive = yes }}",
        "\t\t}",
        f"\t\tglobal_var:sr_site_holder_{k} = {{ {_aut_step_in(site, args)} }}",
        "\t}",
        "\t# 8. Full colonies (slice 6 design §§ 7.3, 9): a garrison waiting for its marines,",
        "\t# integrity regained, an occupation returned at the peace.",
        "\tif = {",
        "\t\tlimit = { sr_colonies_full_enabled = yes }",
        "\t\tif = {",
        f"\t\t\tlimit = {{ has_global_variable = sr_site_garrison_due_{k} }}",
        f"\t\t\tsr_site_garrison_due_step = {{ KEY = {k} INDEX = {i} }}",
        "\t\t}",
        f"\t\tsr_site_integrity_step = {{ KEY = {k} }}",
        "\t\tif = {",
        f"\t\t\tlimit = {{ has_global_variable = sr_site_occupier_{k} }}",
        f"\t\t\tsr_site_occupation_step = {{ KEY = {k} INDEX = {i} }}",
        "\t\t}",
        "\t}",
    ]


def _aut_step_in(site: Site, args: dict[str, object]) -> str:
    """The autonomy step a monthly body calls: on the Moon or Mars its world's
    shaped one, with the other colonies there (AUT_STEP), else sr_site_aut_step."""
    mates = {x: v for x, v in args.items() if re.fullmatch(r"[MI]\d+", x)}
    if shares_world(site):
        return _call(AUT_STEP.name(site), KEY=args["KEY"], INDEX=args["INDEX"], **mates)
    return _call("sr_site_aut_step", KEY=args["KEY"], INDEX=args["INDEX"])


def _monthly_name(site: Site) -> str:
    if shares_world(site):
        return f"sr_site_monthly_on_{world_of(site)}"
    return "sr_site_monthly_terra" if terraformable(site) else "sr_site_monthly"


MONTHLY = Shaped(
    name=_monthly_name,
    args=lambda s: {"KEY": s.key, "INDEX": s.index, **_spec_args(s), **_mates_args(world_mates(s))},
    body=_monthly_body,
    head=lambda name: [f"# The world KEY's (index INDEX) month ({name}): a dead holder's heir, a",
                       "# claim no one holds adopted, the projection, growth, autonomy and Full Colonies'",
                       "# garrison, integrity and occupation. A and B its specializations held; on the Moon",
                       "# and Mars Mn and In the other colonies there, for its autonomy step."]
    + (["# Its world's terraforming first (sr_site_terra_step)."] if name != "sr_site_monthly" else []))


def choose_call(modifier: str) -> str:
    """The call an option of the founding or discovery events makes to record its choice: sr_site_choose_spec
    with the specialization's modifier, the world and its number among the world's specializations, or
    sr_site_choose_disc with the outcome's modifier, the world, the discovery, the outcome's number and its
    tooltip (passed whole, so organize_loc sees the key used)."""
    for m, site, kind, option in choices():
        if m == modifier:
            if kind == "spec":
                return _call("sr_site_choose_spec", MOD=m, KEY=site.key, N=option)
            return _call("sr_site_choose_disc", MOD=m, KEY=site.key, DISC=kind, N=option, TT=f"{m}_tt")
    raise KeyError(modifier)


def render_dispatcher() -> list[str]:
    out = ["# ===== The choice dispatcher =====",
           "# sr_site_choose_spec and sr_site_choose_disc, called by an option of",
           "# space_race_colony_events.1-40 or of space_race_discovery_events as",
           "# gen_solar_sites.choose_call writes it (MOD the option's modifier, KEY the",
           "# world, N its number; DISC the discovery and TT the outcome's tooltip). A",
           "# specialization records the world's choice and the world's sync marks",
           "# <MOD>_held, which the entry's declaration reads",
           "# (common/journal_entries/sr_sites_generated.txt); the option shows the modifier",
           "# the entry declares from then on (a new colony's founding specialization is",
           "# level 1, multiplier 1). A discovery outcome records the discovery's choice,",
           "# which under simple and full colonies is the world's boon",
           "# (gen_solar_sites.DISCOVERY_BOONS: the module it makes stronger there, read by",
           "# sr_site_boon_<type>_<key>), the option's tooltip saying which, and under races",
           "# only, with no modules, the outcome's modifier, declared as a specialization's",
           "# is. ROOT = THIS is the country choosing. A world claimed under a save from",
           "# before the record existed gets its holder here. Two effects, not one per",
           "# modifier: every scripted effect counts against the engine's load ceiling."]
    show_modifier = "show_as_tooltip = { je:je_space_race_solar_colonization ?= { add_modifier = { name = $MOD$ } } }"
    k = KEY_ARG
    holder = (f"\t\tif = {{ limit = {{ NOT = {{ has_global_variable = sr_site_holder_{k} }} }} "
              f"set_global_variable = {{ name = sr_site_holder_{k} value = root }} }}")
    out += ["sr_site_choose_spec = {",
            f"\t{show_modifier}",
            "\thidden_effect = {",
            "\t\tset_variable = { name = $MOD$_held value = yes }",
            holder,
            f"\t\tset_global_variable = {{ name = sr_site_spec_{k} value = $N$ }}",
            f"\t\t{sync_call(k)}", "\t}", "}"]
    out += ["sr_site_choose_disc = {",
            "\tif = { limit = { sr_colonies_contested_enabled = yes } custom_tooltip = $TT$ }",
            f"\telse = {{ {show_modifier} }}",
            "\thidden_effect = {",
            "\t\tset_variable = { name = $MOD$_held value = yes }",
            holder,
            "\t\tset_global_variable = { name = sr_site_disc_$DISC$ value = $N$ }",
            "\t\tif = { limit = { has_global_variable = sr_site_disc_$DISC$_pending } "
            "remove_global_variable = sr_site_disc_$DISC$_pending }",
            f"\t\t{sync_call(k)}", "\t}", "}"]
    return out


def render_monthly_list() -> list[str]:
    out = ["# ===== The global monthly step (sr_sites_global_monthly) =====",
           "sr_sites_monthly = {"]
    out += [f"\t{MONTHLY.call(s)}" for s in SITES]
    out.append("}")
    return out


def render_repoint() -> list[str]:
    out = ["# ===== A revolution's winner (sr_repair_after_civil_war) =====",
           "# ROOT the winner. When the rebels won, every world the old government held",
           "# is the winner's at once (the dead-holder rule would reach it a month later),",
           "# and every world it occupied (slice 6) stays occupied, by the winner.",
           "sr_sites_repoint_loser = {",
           "\tif = {",
           "\t\tlimit = {",
           "\t\t\thas_variable = te_cw_rebels_won",
           "\t\t\tvar:te_cw_rebels_won = 1",
           "\t\t\texists = scope:te_cw_loser",
           "\t\t}"]
    for site in SITES:
        k = site.key
        out += ["\t\tif = {",
                f"\t\t\tlimit = {{ global_var:sr_site_holder_{k} ?= scope:te_cw_loser }}",
                f"\t\t\tset_global_variable = {{ name = sr_site_holder_{k} value = ROOT }}",
                f"\t\t\t{sync_call(k)}",
                "\t\t}",
                "\t\tif = {",
                f"\t\t\tlimit = {{ global_var:sr_site_occupier_{k} ?= scope:te_cw_loser }}",
                f"\t\t\tset_global_variable = {{ name = sr_site_occupier_{k} value = ROOT }}",
                "\t\t}"]
    out += ["\t}", "}"]
    return out


def render_snapshot() -> list[str]:
    out = ["# ===== The panel's Solar System rows (players; monthly and after a transfer) =====",
           "# The holder's capital, which the row reads its name and flag through",
           "# (gui_modding_guide.md gotcha #15: a country is read through a stored state).",
           "sr_sites_refresh_snapshot = {"]
    for site in SITES:
        k = site.key
        claimed = CLAIMED_ONLY if in_expansion(site) else ""
        out += ["\tif = {",
                f"\t\tlimit = {{ global_var:sr_site_holder_{k} ?= {{ is_country_alive = yes exists = capital }} }}",
                f"\t\tglobal_var:sr_site_holder_{k} = {{ save_scope_as = sr_ss_holder }}{claimed}",
                f"\t\tset_variable = {{ name = sr_ss_cap_{k} value = scope:sr_ss_holder.capital }}",
                "\t}",
                f"\telse_if = {{ limit = {{ has_variable = sr_ss_cap_{k} }} remove_variable = sr_ss_cap_{k} }}",
                # The occupier's, for Colony Defences' flag (slice 6 design § 16).
                "\tif = {",
                f"\t\tlimit = {{ global_var:sr_site_occupier_{k} ?= {{ is_country_alive = yes exists = capital }} }}",
                f"\t\tglobal_var:sr_site_occupier_{k} = {{ save_scope_as = sr_ss_occupier }}{claimed}",
                f"\t\tset_variable = {{ name = sr_ss_occ_{k} value = scope:sr_ss_occupier.capital }}",
                "\t}",
                f"\telse_if = {{ limit = {{ has_variable = sr_ss_occ_{k} }} remove_variable = sr_ss_occ_{k} }}"]
    out.append("}")
    return out


def render_cede_apply() -> list[str]:
    out = ["# ===== Cede Colony (common/treaty_articles/124_cede_colony.txt) =====",
           "# on_entry_into_force, with scope:sr_cede_source and scope:sr_cede_target",
           "# saved. The world whose building type is the input, if the source still",
           "# holds it, goes to the target.",
           "sr_cede_colony_apply = {"]
    for i, site in enumerate(SITES):
        k = site.key
        out += ["\tif = {" if i == 0 else "\telse_if = {",
                "\t\tlimit = {",
                f"\t\t\tscope:article_options.input_building_type ?= bt:{site_building(site)}",
                f"\t\t\tglobal_var:sr_site_holder_{k} ?= scope:sr_cede_source",
                "\t\t}",
                f"\t\tscope:sr_cede_target = {{ save_scope_as = sr_site_to_{k} }}",
                f"\t\tscope:sr_cede_source = {{ save_scope_as = sr_site_from_{k} }}",
                f"\t\t{transfer_call(site, 'treaty')}",
                "\t\tset_local_variable = { name = sr_cede_matched value = 1 }",
                "\t}"]
    out += ["\tsr_cede_colony_self_check = yes", "}"]
    return out


def render_debug() -> list[str]:
    out = ["# ===== Console helpers (te_debug_space_race.2) =====",
           "# Log every world's record.",
           "sr_sites_debug_log = {"]
    for site in SITES:
        k = site.key
        out += ["\tif = {",
                f"\t\tlimit = {{ global_var:sr_site_holder_{k} ?= {{ is_country_alive = yes }} }}",
                f'\t\tglobal_var:sr_site_holder_{k} = {{ debug_log = "TE_SR_SITES {k}: held by [THIS.GetCountry.GetNameNoFormatting]" }}',
                "\t}",
                f"\telse_if = {{ limit = {{ has_global_variable = sr_site_holder_{k} }} "
                f'debug_log = "TE_SR_SITES {k}: held by a dead country" }}',
                f"\telse_if = {{ limit = {{ has_global_variable = sr_colony_{k} }} "
                f'debug_log = "TE_SR_SITES {k}: claimed, no holder" }}',
                f'\telse = {{ debug_log = "TE_SR_SITES {k}: unclaimed" }}']
    out.append("}")
    # Claim the first unclaimed world for ROOT, as the draw would.
    out += ["# Claim the first unclaimed world for ROOT (no event: the console picks option a).",
            "sr_sites_debug_claim_first_free = {"]
    for i, site in enumerate(SITES):
        k = site.key
        a, _ = spec_modifiers(site)
        out += ["\tif = {" if i == 0 else "\telse_if = {",
                f"\t\tlimit = {{ NOT = {{ has_global_variable = sr_colony_{k} }} }}",
                f"\t\tset_global_variable = {{ name = sr_colony_{k} value = yes }}",
                f"\t\tset_global_variable = {{ name = sr_site_holder_{k} value = root }}",
                f"\t\t{choose_call(a)}",
                "\t\tsr_sites_stage_after_claim = yes",
                "\t}"]
    out.append("}")
    # Give ROOT's first colony to scope:sr_debug_receiver through the article's own transfer.
    out += ["# Give ROOT's first colony to scope:sr_debug_receiver, as Cede Colony would.",
            "sr_sites_debug_give_first_held = {"]
    for i, site in enumerate(SITES):
        k = site.key
        out += ["\tif = {" if i == 0 else "\telse_if = {",
                f"\t\tlimit = {{ global_var:sr_site_holder_{k} ?= root }}",
                f"\t\tscope:sr_debug_receiver = {{ save_scope_as = sr_site_to_{k} }}",
                f"\t\troot = {{ save_scope_as = sr_site_from_{k} }}",
                f"\t\t{transfer_call(site, 'treaty')}",
                "\t}"]
    out.append("}")
    out += ["# Colony fleets and settlers (te_debug_space_race.3): every slot of ROOT's, and",
            "# every world's inbound record and people.",
            "sr_cf_debug_log = {"]
    for n in range(1, FLEET_SLOTS + 1):
        out += ["\tif = {",
                f"\t\tlimit = {{ has_variable = sr_cf_{n}_site has_variable = sr_cf_{n}_arrive }}",
                f"\t\tdebug_log = \"TE_SR_FLEETS slot {n}: world [THIS.Var('sr_cf_{n}_site').GetValue|0] lands at month "
                f"[THIS.Var('sr_cf_{n}_arrive').GetValue|0] (now [THIS.ScriptValue('te_history_month_index')|0])\"",
                "\t}"]
    for site in SITES:
        k = site.key
        out += ["\tif = {",
                f"\t\tlimit = {{ has_global_variable = sr_site_inbound_{k} }}",
                f"\t\tdebug_log = \"TE_SR_FLEETS {k}: [GetGlobalVariable('sr_site_inbound_{k}').GetValue|0] inbound, the first "
                f"at month [GetGlobalVariable('sr_site_inbound_first_{k}').GetValue|0]\"",
                "\t}",
                "\tif = {",
                f"\t\tlimit = {{ has_global_variable = sr_site_pop_{k} }}",
                f"\t\tdebug_log = \"TE_SR_SETTLERS {k}: [GetGlobalVariable('sr_site_pop_{k}').GetValue|0] people of [THIS.ScriptValue('sr_site_room_{k}')|0] room\"",
                "\t}"]
    out.append("}")
    out += ["# A fleet now for the first world ROOT may target, the part of its cost the bar",
            "# will pay added first, so the bar is unchanged (simple and full): the launch",
            "# draws our stores at Earth first under Full (sr_cf_spend; colony ships § 14),",
            "# and adding the whole cost made progress from nothing (the review of § 14).",
            "# A store drawn past a premium's fraction gives that fraction (below a point)",
            "# back to the bar.",
            "sr_cf_debug_dispatch_first = {"]
    for i, site in enumerate(SITES):
        k = site.key
        out += ["\tif = {" if i == 0 else "\telse_if = {",
                f"\t\tlimit = {{ sr_cf_targetable_{k} = yes sr_cf_departs_{k} = yes }}",
                f"\t\tchange_variable = {{ name = sr_progress_solar_colonization add = "
                f"{{ value = sr_cf_cost_{k} subtract = sr_cf_store_total min = 0 }} }}",
                f"\t\t{cf_dispatch_call(site)}",
                "\t}"]
    out.append("}")
    out += ["# ROOT's colonies filled to half their room.",
            "sr_cf_debug_half_fill = {"]
    for site in SITES:
        k = site.key
        out += ["\tif = {",
                f"\t\tlimit = {{ global_var:sr_site_holder_{k} ?= root }}",
                f"\t\tset_global_variable = {{ name = sr_site_pop_{k} value = {site.room * 500} }}",
                "\t}"]
    out.append("}")
    out += ["# Release ROOT's first colony, as a dead holder with no heir would.",
            "sr_sites_debug_release_first_held = {"]
    for i, site in enumerate(SITES):
        k = site.key
        out += ["\tif = {" if i == 0 else "\telse_if = {",
                f"\t\tlimit = {{ global_var:sr_site_holder_{k} ?= root }}",
                f"\t\t{RELEASE.call(site)}",
                "\t}"]
    out.append("}")
    return out


# ---------------------------------------------------------------------------
# Colony fleets (slices 2-3 design §§ 3-9)
# ---------------------------------------------------------------------------

def transit_body(site: Site) -> str:
    """The body a fleet's transit is read for: the window body, the Moon for a
    lunar world (gen_launch_windows' 0-month transit-only body), or Mercury."""
    if site.body:
        return site.body
    return "moon" if site in LUNAR else "mercury"


# Mission Control's Next Windows table (colony management design § 6): one row
# per destination, in sr_launch_window_lines' order. The Moon and Mercury have
# no window; the rest are gen_launch_windows' window bodies.
WINDOW_ORDER = ("moon", "mars", "ceres", "vesta", "psyche", "pallas", "hygiea", "jupiter", "venus",
                "mercury", "saturn", "uranus", "neptune", "pluto", "eris", "makemake", "haumea", "sedna")
NO_WINDOW = frozenset({"moon", "mercury"})


def window_worlds(body: str) -> list[Site]:
    """The worlds a fleet reaches through the destination's transit."""
    return [s for s in SITES if transit_body(s) == body]


def body_group(site: Site) -> list[Site]:
    """The worlds a fleet bound for this one can divert to: its window body's
    (design § 5)."""
    return [s for s in SITES if transit_body(s) == transit_body(site)]


def _index_chain(test: str, body: str | Callable[[Site], str], op: str = "=") -> list[str]:
    """An else_if chain dispatching on a world's index: `test = <index>` runs
    `body`, with {k} the world's key and {i} its index, or what `body(site)`
    returns."""
    out = []
    for n, site in enumerate(SITES):
        out += ["\tif = {" if n == 0 else "\telse_if = {",
                f"\t\tlimit = {{ {test} {op} {site.index} }}",
                f"\t\t{body(site) if callable(body) else body.format(k=site.key, i=site.index)}",
                "\t}"]
    return out


def _by_index(name: str, test: str, body: str | Callable[[Site], str], op: str = "=") -> list[str]:
    return [f"{name} = {{", *_index_chain(test, body, op), "}"]


def _found_body(site: Site, a: dict[str, object]) -> list[str]:
    k = a["KEY"]
    out = []
    if site in LUNAR:
        # Two countries, one lunar world, one month (lunar colonization plan,
        # review focus 5): the second's target is no longer valid, so this
        # must never find a holder. Engine-silent if it did.
        out += ["\tif = {",
                f"\t\tlimit = {{ has_global_variable = sr_site_holder_{k} }}",
                f'\t\tdebug_log = "TE_SELF_CHECK BROKEN lunar_double_claim {k} country=[THIS.GetCountry.GetNameNoFormatting] '
                '(a lunar world founded while it had a holder: two claims in one month; '
                'docs/testing/solar-colonies-playtest.md) date=[TimeKeeper.GetCurrentDate.GetString]"',
                "\t}"]
    out += [f"\tset_global_variable = {{ name = sr_colony_{k} value = yes }}",
            f"\tset_global_variable = {{ name = sr_site_holder_{k} value = this }}",
            f"\tset_global_variable = {{ name = sr_site_contact_{k} value = te_history_month_index }}",
            f"\t{sync_call(k)}"]
    if site in LUNAR:
        # Founded by our own fleet: the first lunar colony takes the Moon Base's
        # place in the race (design § 3.6; space_race_effects.txt).
        out.append("\tsr_lunar_colony_founded = yes")
    out += [f"\tsr_seed_colony_discovery = {{ DISCOVERY = {d} }}" for d in _discs_of(a)]
    out += ["\tsr_cf_open_entry = yes",
            f"\ttrigger_event = {{ id = {a['EVENT']} }}"]
    return out


FOUND = Shaped(
    name=lambda s: f"sr_site_found{'_lunar' if s in LUNAR else ''}{_disc_suffix(s)}",
    args=lambda s: {"KEY": s.key, "EVENT": f"space_race_colony_events.{s.event}", **_disc_args(s)},
    body=_found_body,
    head=lambda name: [f"# THIS founds the world KEY ({name}): a colony fleet's arrival, or a target under",
                       "# races only; its discoveries seeded (DISC), its founding event EVENT."],
    do="found")


def _arrive_body(site: Site, a: dict[str, object]) -> list[str]:
    k, i = a["KEY"], a["INDEX"]
    out = ["\tif = {",
           f"\t\tlimit = {{ NOT = {{ has_global_variable = sr_colony_{k} }} }}",
           f"\t\t{by_key_call('found', k)}",
           f"\t\tsr_cf_after_found = {{ INDEX = {i} }}",
           "\t}"]
    for other, other_i in _mates_of(a):
        out += ["\telse_if = {",
                f"\t\tlimit = {{ sr_site_unclaimed_{other} = yes }}",
                f"\t\t{by_key_call('found', other)}",
                f"\t\tsr_cf_after_found = {{ INDEX = {other_i} }}",
                f"\t\tsr_cf_note_diverted = {{ TARGET = {i} FOUNDED = {other_i} }}",
                "\t}"]
    out += ["\telse = {", f"\t\tsr_cf_note_lost = {{ TARGET = {i} }}", "\t}"]
    return out


def _arrive_name(site: Site) -> str:
    n = len(body_group(site))
    return "sr_cf_arrive" if n == 1 else f"sr_cf_arrive_of_{n}"


ARRIVE = Shaped(
    name=_arrive_name,
    args=lambda s: {"KEY": s.key, "INDEX": s.index, **_mates_args([t for t in body_group(s) if t is not s])},
    body=_arrive_body,
    head=lambda name: [f"# THIS's fleet bound for the world KEY (index INDEX) lands ({name}): the world if",
                       "# free, else another of its body (Mn, index In, in table order), else lost."])


def _dispatch() -> list[str]:
    """A fleet's dispatch, one parameterized effect a shape (cf_dispatch_call)."""
    k, i = KEY_ARG, INDEX_ARG
    # No transit to the Moon (lunar colonization design § 3.3): founded in the
    # launch month, through the races-only target's path; no slot, no inbound
    # record. Then what a landing does after founding (charter, stage, rows).
    out = ["# A fleet leaves for the lunar world KEY (index INDEX): founded at once, its cost",
           "# spent; no slot, no inbound record.",
           "sr_cf_dispatch_lunar = {",
           f"\t{_call('sr_cf_found_now_ungated', KEY=k)}",
           f"\tsr_cf_after_found = {{ INDEX = {i} }}",
           "}"]
    for name, gate in (("sr_cf_dispatch_ungated", ""), ("sr_cf_dispatch", "$BODY$")):
        out += [f"# A fleet leaves for the world KEY (index INDEX{', its launch window BODY' if gate else ', Mercury: no window'},",
                "# at the fleet location LOC of code CODE): its cost spent (sr_cf_spend: under",
                "# Full our stores at Earth first, then the bar; colony ships design § 14), a slot",
                "# filled (under Full Colonies a fleet slot: § 3.1), the world's inbound record."]
        out += [f"{name} = {{",
                f"\tset_local_variable = {{ name = sr_cf_new_site value = {i} }}",
                f"\tset_local_variable = {{ name = sr_cf_new_arrive value = sr_cf_arrival_{k} }}",
                f"\tset_local_variable = {{ name = sr_cf_new_goal value = sr_cf_goal_{k} }}",
                f"\tset_variable = {{ name = sr_goal_before_colony value = sr_cf_cost_{k} }}",
                "\tset_local_variable = { name = sr_cf_spend_amt value = var:sr_goal_before_colony }",
                "\tsr_cf_spend = yes"]
        if gate:
            out.append(f"\tsr_launch_window_gate_check = {{ BODY = {gate} }}")
        out += ["\tremove_variable = sr_goal_before_colony",
                "\tsr_cf_store_new = { LOC = $LOC$ CODE = $CODE$ }",
                "}"]
    return out


def _found_now() -> list[str]:
    """Races only, a target (D19): founded at once, at the stage's goal. Under
    simple and full, a lunar world's fleet too (lunar colonization design § 3.3).
    One parameterized effect a shape (cf_found_now_call)."""
    k = KEY_ARG
    out = []
    for name, gate in (("sr_cf_found_now_ungated", ""), ("sr_cf_found_now", "$BODY$")):
        out += [f"# The world KEY founded at once{', through its launch window BODY' if gate else ' (Mercury, the Moon: no window)'}.",
                f"{name} = {{",
                f"\tset_variable = {{ name = sr_goal_before_colony value = sr_cf_cost_{k} }}",
                "\tset_local_variable = { name = sr_cf_spend_amt value = var:sr_goal_before_colony }",
                "\tsr_cf_spend = yes",
                f"\t{by_key_call('found', k)}"]
        if gate:
            out.append(f"\tsr_launch_window_gate_check = {{ BODY = {gate} }}")
        out += ["\tremove_variable = sr_goal_before_colony", "}"]
    return out


def _note_inbound() -> list[str]:
    """The world KEY's inbound record, one parameterized effect."""
    k = KEY_ARG
    return [
        "# A fleet bound for the world KEY: its inbound record.",
        "sr_cf_note_inbound = {",
        f"\tif = {{ limit = {{ NOT = {{ has_global_variable = sr_site_inbound_{k} }} }} "
        f"set_global_variable = {{ name = sr_site_inbound_{k} value = 0 }} }}",
        f"\tchange_global_variable = {{ name = sr_site_inbound_{k} add = 1 }}",
        "\tif = {",
        "\t\tlimit = {",
        "\t\t\tOR = {",
        f"\t\t\t\tNOT = {{ has_global_variable = sr_site_inbound_first_{k} }}",
        f"\t\t\t\tglobal_var:sr_site_inbound_first_{k} > local_var:sr_cf_new_arrive",
        "\t\t\t}",
        "\t\t}",
        f"\t\tset_global_variable = {{ name = sr_site_inbound_first_{k} value = local_var:sr_cf_new_arrive }}",
        f"\t\tset_global_variable = {{ name = sr_site_inbound_by_{k} value = this }}",
        "\t}",
        "}",
    ]


def render_fleet_effects() -> list[str]:
    out = ["# ===== Colony fleets (slices 2-3 design §§ 3-9) =====",
           "# Per world: founding by THIS, a fleet's dispatch, a races-only target founded at",
           "# once, a landing, and the inbound record. Dispatchers by index follow; the",
           "# shared parts (slots, the launch month, notices) are hand-written in",
           "# sr_colony_fleet_effects.txt."]
    out += ["", "# The same at every world, or at every world of a shape: called with its key (and",
            "# index, launch-window body)."]
    out += _dispatch() + _found_now() + _note_inbound()
    out += FOUND.render() + ARRIVE.render()
    out += ["", "# A landing slot's world (local_var:sr_cf_site_now, sr_cf_arrive_slot)."]
    out += _by_index("sr_cf_arrive_by_index", "local_var:sr_cf_site_now", ARRIVE.call)
    out += ["", "# A new or rebuilt fleet's inbound record (local_var:sr_cf_new_site, _new_arrive)."]
    out += _by_index("sr_cf_note_inbound_by_index", "local_var:sr_cf_new_site", lambda s: note_inbound_call(s.key))
    out += ["", "# Simple and full: a fleet for the target (sr_cf_target_ready has passed)."]
    out += _by_index("sr_cf_dispatch_target", "var:sr_cf_target", cf_dispatch_call)
    out += ["", "# Races only: the target founded at once (sr_cf_target_ready has passed), then the",
            "# draw's own trailer: the first-colony charter, the stage check."]
    out += ["sr_cf_found_target_now = {",
            "\tset_local_variable = { name = sr_colonies_claimed_before value = sr_total_global_colonies }"]
    out += _index_chain("var:sr_cf_target", cf_found_now_call)
    out += _draw_trailer() + ["}"]
    out += ["", "# Simple and full, no target: the eligible world with the best score",
            "# (local_var:sr_cf_best, set from sr_cf_best_score), the first in table order on a tie.",
            "sr_cf_pick_auto = {"]
    for i, site in enumerate(SITES):
        k = site.key
        out += ["\tif = {" if i == 0 else "\telse_if = {",
                f"\t\tlimit = {{ sr_cf_eligible_{k} = yes sr_cf_score_{k} >= local_var:sr_cf_best }}",
                f"\t\t{cf_dispatch_call(site)}",
                "\t}"]
    out += ["}", "",
            "# The scripted GUI's chosen world (scope:site) becomes the target.",
            "sr_cf_set_target_from_scope = {"]
    out += _index_chain("scope:site", "set_variable = {{ name = sr_cf_target value = {i} }}")
    out += ["}", "",
            "# The inbound record, cleared before the monthly rebuild (sr_cf_rebuild_inbound).",
            "sr_sites_clear_inbound = {"]
    for site in SITES:
        k = site.key
        for var in (f"sr_site_inbound_{k}", f"sr_site_inbound_first_{k}", f"sr_site_inbound_by_{k}"):
            out.append(f"\tif = {{ limit = {{ has_global_variable = {var} }} remove_global_variable = {var} }}")
    out += ["}", "",
            "# Simple and full: the global stage is the lowest with an unclaimed world, and",
            "# the race is complete once none is left (design § 9). Worlds are claimed out",
            "# of order there, so the races-only step-by-one stage check would stall.",
            "sr_sites_recompute_stage = {"]
    for stage in STAGES:
        out += ["\tif = {" if stage == STAGES[0] else "\telse_if = {",
                "\t\tlimit = {", "\t\t\tOR = {"]
        out += [f"\t\t\t\t{unclaimed(s)}" for s in stage_sites(stage)]
        out += ["\t\t\t}", "\t\t}",
                f"\t\tset_global_variable = {{ name = sr_colonization_stage value = {stage} }}", "\t}"]
    out += ["\telse = {",
            "\t\tset_global_variable = { name = sr_colonization_stage value = 5 }",
            "\t\tset_global_variable = { name = sr_all_colonies_complete value = yes }",
            "\t}", "}"]
    return out


def _draw_trailer() -> list[str]:
    """The founding's trailer: the first-colony charter after a real claim, then
    the stage check (sr_establish_colony_effect and the races-only target)."""
    return [
        "",
        "\t# A site was claimed: the site's sync has counted it for this country.",
        "\t# The national/international charter story follows a real first colony.",
        "\t# Delay it past the location's own specialization event (duration = 3).",
        "\tif = {",
        "\t\tlimit = { local_var:sr_colonies_claimed_before < sr_total_global_colonies }",
        "\t\tif = {",
        "\t\t\tlimit = {",
        "\t\t\t\tvar:sr_colony_count = 1",
        "\t\t\t\tNOT = { has_variable = ste_event_18_fired }",
        "\t\t\t}",
        "\t\t\tset_variable = { name = sr_colony_charter_pending value = yes days = 14 }",
        "\t\t\ttrigger_event = { id = society_technology_events.18 days = 7 }",
        "\t\t}",
        "\t}",
        "",
        "\t# Check stage advancement after establishing colony",
        "\tsr_check_colony_stage_effect = yes",
    ]


# ---------------------------------------------------------------------------
# Population (slices 2-3 design § 10)
# ---------------------------------------------------------------------------

def render_population_effects() -> list[str]:
    out = ["# ===== Population (slices 2-3 design § 10) =====",
           "# The month's emigrants (local_var:sr_emig_sent, people), shared out among",
           "# THIS's colonies by weight (sr_emig_weight_<key>) over the sum",
           "# (local_var:sr_emig_weight_sum), each capped at its free room. A colony",
           "# the cap holds back passes the rest on: the next pass shares what is left",
           "# among the colonies with room (a full colony weighs 0). The month never",
           "# sends more than the open colonies' free room, and each pass either lands",
           "# everyone left or fills a colony, so every settler lands within one pass",
           f"# per world ({len(SITES)}).",
           "sr_emig_distribute = {",
           "\tset_local_variable = { name = sr_emig_left value = local_var:sr_emig_sent }",
           "\tset_local_variable = { name = sr_emig_passes value = 0 }",
           "\twhile = {",
           "\t\tlimit = {",
           "\t\t\tlocal_var:sr_emig_left >= 1",
           f"\t\t\tlocal_var:sr_emig_passes < {len(SITES)}",
           "\t\t\tsr_emig_weight_total > 0",
           "\t\t}",
           "\t\tchange_local_variable = { name = sr_emig_passes add = 1 }",
           "\t\tset_local_variable = { name = sr_emig_pass value = local_var:sr_emig_left }",
           "\t\tset_local_variable = { name = sr_emig_weight_sum value = sr_emig_weight_total }"]
    for site in SITES:
        k = site.key
        out += ["\t\tif = {",
                f"\t\t\tlimit = {{ sr_emig_weight_{k} > 0 }}",
                f"\t\t\tif = {{ limit = {{ NOT = {{ has_global_variable = sr_site_pop_{k} }} }} "
                f"set_global_variable = {{ name = sr_site_pop_{k} value = 0 }} }}",
                "\t\t\tset_local_variable = {",
                "\t\t\t\tname = sr_emig_share",
                "\t\t\t\tvalue = {",
                "\t\t\t\t\tvalue = local_var:sr_emig_pass",
                f"\t\t\t\t\tmultiply = sr_emig_weight_{k}",
                "\t\t\t\t\tdivide = local_var:sr_emig_weight_sum",
                f"\t\t\t\t\tmax = sr_site_free_room_{k}",
                "\t\t\t\t}",
                "\t\t\t}",
                f"\t\t\tchange_global_variable = {{ name = sr_site_pop_{k} add = local_var:sr_emig_share }}",
                f"\t\t\tset_global_variable = {{ name = sr_site_contact_{k} value = te_history_month_index }}",
                "\t\t\tchange_local_variable = { name = sr_emig_left subtract = local_var:sr_emig_share }",
                "\t\t}"]
    out += ["\t}", "}", "",
            "# The priority scripted GUI's world (scope:site): its priority steps",
            "# (sr_emig_step_prio, sr_colony_fleet_effects.txt).",
            *_by_index("sr_emig_step_prio_from_scope", "scope:site", "sr_emig_step_prio = {{ KEY = {k} }}")]
    return out


def render_effects() -> str:
    parts = [
        HEADER.rstrip("\n"),
        "# Solar System Colonization's per-world effects, from gen_solar_sites.SITES.",
        "# The shared helpers they call are hand-written in sr_site_effects.txt.",
        "",
        *render_draw(),
        "",
        *render_stage_check(),
        "",
        "# ===== Per world: the projection, release, transfer and monthly step =====",
        "# The projection and the transfer are the same at every world: one each, called",
        "# with the world's key (and index).",
        "",
        *_sync(),
        "",
        *_transfer(),
    ]
    parts += ["", "# ===== Per world, one effect a shape (Shaped): the mirror, the release, the month ====="]
    parts += MIRROR_ON.render() + UNMIRROR.render() + RELEASE.render() + MONTHLY.render()
    parts += ["", "# ===== A per-world effect for a call that has only the key (sr_site_by_key) ====="]
    parts += ["", *render_by_key()]
    for family in BY_KEY_FAMILIES:
        parts += ["", *family.render_chain()]
    parts += ["", *render_dispatcher(), "", *render_monthly_list(), "",
              *render_repoint(), "", *render_snapshot(), "", *render_cede_apply(), "", *render_debug(),
              "", *render_fleet_effects(), "", *render_population_effects(), "", *render_module_effects(),
              "", *render_dismantle_effects(), "", *render_autonomy_effects(), "", *render_economy_effects(), "", *render_overview_effects(),
              "", *render_autonomy_alert_effects(), "", *render_group_effects(), "", *render_expansion_begin()]
    return "\n".join(parts) + "\n"


# The two top-bar alerts' kinds (te_space_race_alerts.txt; owner, 2026-11-30):
# (kind, the autonomy it is reached at, the world's own condition beside it).
# A demand for self-government (space_race_events.94) waits out the world's
# five-year cooldown; a world held at the break level by force is already there.
AUTONOMY_ALERTS = (("ask", "sr_aut_ask_level", "NOT = {{ has_global_variable = sr_site_aut_asked_{k} }}"),
                   ("break", "sr_aut_break_level", "NOT = {{ has_global_variable = sr_site_resisting_{k} }}"))


def render_autonomy_alert_effects() -> list[str]:
    """Country scope, a player (sr_sites_refresh_players, after the worlds' month,
    and space_race_events.94's after): which of its colonies' autonomy reaches
    the demand or the break level within sr_aut_alert_months at today's
    pressure (sr_site_aut_ahead_<key>), for the top-bar alerts
    sr_colony_demand_ahead and sr_colony_break_ahead, whose `valid` is read on
    drawn frames and so cannot walk the worlds. sr_aut_alert_<kind>_site is the
    first in the panel's order, which the alert names; sr_aut_alert_<kind>_n
    how many."""
    out = ["# ===== The top-bar alerts on colony autonomy (te_space_race_alerts.txt) =====",
           "# Country scope, a player: sr_aut_alert_ask_site / _break_site, the first colony",
           "# of ours, in the panel's order, whose autonomy reaches sr_aut_ask_level /",
           "# sr_aut_break_level within sr_aut_alert_months at today's pressure",
           "# (sr_site_aut_ahead_<key>), and sr_aut_alert_ask_n / _break_n how many.",
           "sr_aut_alert_refresh = {"]
    for kind, _level, _cond in AUTONOMY_ALERTS:
        for var in (f"sr_aut_alert_{kind}_site", f"sr_aut_alert_{kind}_n"):
            out.append(f"\tif = {{ limit = {{ has_variable = {var} }} remove_variable = {var} }}")
    out += ["\tif = {", "\t\tlimit = { sr_colonies_contested_enabled = yes }"]
    for site in panel_order():
        k = site.key
        out += ["\t\tif = {",
                f"\t\t\tlimit = {{ global_var:sr_site_holder_{k} ?= this sr_site_peopled_{k} = yes }}"]
        for kind, level, cond in AUTONOMY_ALERTS:
            site_var, n_var = f"sr_aut_alert_{kind}_site", f"sr_aut_alert_{kind}_n"
            out += ["\t\t\tif = {",
                    f"\t\t\t\tlimit = {{ {cond.format(k=k)} sr_site_aut_ahead_{k} >= {level} }}"
                    + (CLAIMED_ONLY if in_expansion(site) else ""),
                    "\t\t\t\tif = {",
                    f"\t\t\t\t\tlimit = {{ has_variable = {n_var} }}",
                    f"\t\t\t\t\tchange_variable = {{ name = {n_var} add = 1 }}",
                    "\t\t\t\t}",
                    "\t\t\t\telse = {",
                    f"\t\t\t\t\tset_variable = {{ name = {site_var} value = {site.index} }}",
                    f"\t\t\t\t\tset_variable = {{ name = {n_var} value = 1 }}",
                    "\t\t\t\t}",
                    "\t\t\t}"]
        out.append("\t\t}")
    out += ["\t}", "}"]
    return out


# ---------------------------------------------------------------------------
# Triggers, values, buildings, custom loc
# ---------------------------------------------------------------------------

# ===== World groups: free colony confederations (#2061) and colony sets =====
# Free colonies sharing the Moon or Mars (CONFED_WORLDS; Mercury, Venus and Titan
# have too few sites for one) form a
# confederation once two or more of them are free (sr_confed_<world>, global,
# its name's number 1 to CONFED_NAMES; space_race_events.<CONFED_EVENTS>), and
# dissolve below two. A supplier of one member gains ties with every other
# member (_confed_spill, inline in sr_world_groups_monthly). Hand-written
# names: common/customizable_localization/sr_confed_custom_loc.txt.
CONFED_NAMES = 3
CONFED_EVENTS = {"moon": 160, "mars": 161}
CONFED_WORLDS: dict[str, str] = {w: SHARED_WORLDS[w] for w in CONFED_EVENTS}


@dataclass(frozen=True)
class ColonySet:
    key: str
    name: str
    event: int  # space_race_events.<event>, the flavor event for holding every world of it
    sites: tuple[Site, ...]


# The sets a holder of every world of gets a flavor event for, once a country
# (sr_set_done_<key>): each panel group of worlds of its own, and the whole
# system. Mercury and Venus share no set but the whole system's.
COLONY_SETS: tuple[ColonySet, ...] = (
    ColonySet("moon", "the Moon", 150, LUNAR),
    ColonySet("mars", "Mars", 151, tuple(s for s in SITES if s.location == "mars")),
    ColonySet("belt", "the Asteroid Belt", 152, tuple(s for s in SITES if s.location == "asteroids")),
    ColonySet("jupiter", "the moons of Jupiter", 153, tuple(s for s in SITES if s.location == "jupiter")),
    ColonySet("saturn", "the moons of Saturn", 154, tuple(s for s in SITES if s.location == "saturn")),
    ColonySet("uranus", "the moons of Uranus", 155, tuple(s for s in SITES if s.location == "uranus")),
    ColonySet("neptune", "the moons of Neptune", 156, tuple(s for s in SITES if s.location == "neptune")),
    ColonySet("kuiper", "the Kuiper Belt", 157, tuple(s for s in SITES if s.location == "kuiper")),
    ColonySet("system", "the whole solar system", 158, SITES),
)


def render_group_triggers() -> list[str]:
    out = ["# ===== World groups (#2061, colony sets) =====",
           "# Country scope: THIS country holds every world of the set (COLONY_SETS)."]
    for cs in COLONY_SETS:
        out += [f"# {cs.name}", f"sr_holds_set_{cs.key} = {{"]
        # The expansion's sites count toward their sets only while it is on.
        out += [f"\tOR = {{ {holds} NOT = {{ {EXPANSION_ON} = yes }} }}" if in_expansion(s) else f"\t{holds}"
                for s in cs.sites for holds in (f"global_var:sr_site_holder_{s.key} ?= this",)]
        out.append("}")
    out += ["# Country scope: THIS country supplies a free colony on the world's other",
            "# sites (a confederation's member besides KEY: _confed_spill)."]
    for world in CONFED_WORLDS:
        for site in world_sites(world):
            out += [f"sr_confed_supplies_other_{site.key} = {{", "\tOR = {"]
            out += [f"\t\tAND = {{ has_variable = sr_free_supply_{m.key} has_global_variable = sr_site_free_{m.key} }}"
                    for m in world_mates(site)]
            out += ["\t}", "}"]
    return out


def render_group_values() -> list[str]:
    out = ["# ===== World groups (#2061, colony sets) =====",
           "# The free colonies on a shared world, any scope."]
    for world in CONFED_WORLDS:
        out += [f"sr_world_free_count_{world} = {{", "\tvalue = 0"]
        out += [f"\tif = {{ limit = {{ has_global_variable = sr_site_free_{s.key} }} add = 1 }}" for s in world_sites(world)]
        out.append("}")
    return out


def render_confed_display() -> list[str]:
    out = ["# The panel's confederation lines (#2061; the Autonomy view's Free Colonies): 1",
           "# while the world's free colonies form one. Any scope."]
    for world in CONFED_WORLDS:
        out.append(f"sr_disp_confed_{world} = {{ value = 0 if = {{ limit = {{ has_global_variable = sr_confed_{world} }} "
                   "value = 1 } }")
    return out


def _confed_spill(k: str) -> list[str]:
    """Country scope, inline (an effect of its own would count against the load
    ceiling): THIS country supplies another member of k's confederation and not
    k, so its ties with k rise sr_confed_ties_month a month, net of the month's
    decay, which the world's step already took off ties it held."""
    ties = f"sr_free_ties_{k}"
    return ["\t\t\tif = {",
            "\t\t\t\tlimit = {",
            f"\t\t\t\t\thas_global_variable = sr_site_free_{k}",
            f"\t\t\t\t\tNOT = {{ has_variable = sr_free_supply_{k} }}",
            f"\t\t\t\t\tsr_confed_supplies_other_{k} = yes",
            "\t\t\t\t\tsr_free_can_supply = yes",
            "\t\t\t\t}",
            "\t\t\t\tif = {",
            f"\t\t\t\t\tlimit = {{ has_variable = {ties} }}",
            f"\t\t\t\t\tset_variable = {{ name = {ties} value = {{ value = var:{ties} add = sr_free_ties_decay_month "
            "add = sr_confed_ties_month max = sr_free_ties_full } }",
            "\t\t\t\t}",
            f"\t\t\t\telse = {{ set_variable = {{ name = {ties} value = sr_confed_ties_month }} }}",
            "\t\t\t}"]


def render_group_effects() -> list[str]:
    """sr_world_groups_monthly: from sr_sites_global_monthly, after the worlds' step."""
    out = ["# ===== World groups (#2061, colony sets), from sr_sites_global_monthly =====",
           "# After the worlds' step: each shared world's confederation forms (two or more",
           "# free colonies there; a notice to the players in the race) or dissolves (fewer),",
           "# and while it stands its suppliers' ties spill to every member (_confed_spill).",
           "# Then each country holding every world of a set for the first time gets its",
           "# flavor event (COLONY_SETS, sr_set_done_<set>).",
           "sr_world_groups_monthly = {"]
    for world, name in CONFED_WORLDS.items():
        sites = world_sites(world)
        out += [f"\t# {name}",
                "\tif = {",
                f"\t\tlimit = {{ sr_world_free_count_{world} >= 2 NOT = {{ has_global_variable = sr_confed_{world} }} }}",
                "\t\trandom_list = {"]
        out += [f"\t\t\t1 = {{ set_global_variable = {{ name = sr_confed_{world} value = {i} }} }}"
                for i in range(1, CONFED_NAMES + 1)]
        out += ["\t\t}",
                "\t\tevery_country = {",
                "\t\t\tlimit = { is_player = yes has_journal_entry = je_space_race_solar_colonization }",
                f"\t\t\ttrigger_event = {{ id = space_race_events.{CONFED_EVENTS[world]} popup = yes }}",
                "\t\t}",
                "\t}",
                "\telse_if = {",
                f"\t\tlimit = {{ sr_world_free_count_{world} < 2 has_global_variable = sr_confed_{world} }}",
                f"\t\tremove_global_variable = sr_confed_{world}",
                "\t}",
                "\tif = {",
                f"\t\tlimit = {{ has_global_variable = sr_confed_{world} }}",
                "\t\tevery_country = {",
                "\t\t\tlimit = {",
                "\t\t\t\tOR = {"]
        out += [f"\t\t\t\t\thas_variable = sr_free_supply_{s.key}" for s in sites]
        out += ["\t\t\t\t}", "\t\t\t}"]
        for s in sites:
            out += _confed_spill(s.key)
        out += ["\t\t}", "\t}"]
    out += ["\t# Colony sets: a flavor event once a country.",
            "\tevery_country = {",
            "\t\tlimit = { sr_has_space_colony = yes }"]
    for cs in COLONY_SETS:
        out += ["\t\tif = {",
                f"\t\t\tlimit = {{ NOT = {{ has_variable = sr_set_done_{cs.key} }} sr_holds_set_{cs.key} = yes }}",
                f"\t\t\tset_variable = {{ name = sr_set_done_{cs.key} value = yes }}",
                f"\t\t\ttrigger_event = {{ id = space_race_events.{cs.event} popup = yes }}",
                "\t\t}"]
    out += ["\t}", "}"]
    return out


def render_triggers() -> str:
    out = [HEADER.rstrip("\n"),
           "# Solar System Colonization's per-world triggers, from gen_solar_sites.SITES.",
           "",
           "# Cede Colony's input filter (building_type_valid_trigger): root the source,",
           "# scope:input the candidate. A world's building type, held by the source.",
           "sr_cede_site_input_valid = {",
           "\tOR = {"]
    for site in SITES:
        out.append(f"\t\tAND = {{ scope:input = bt:{site_building(site)} global_var:sr_site_holder_{site.key} ?= root }}")
    out += ["\t}", "}", "",
            "# Some world is unclaimed (never founded, or released). Any scope.",
            "sr_any_site_unclaimed = {",
            "\tOR = {"]
    out += [f"\t\t{unclaimed(s)}" for s in SITES]
    out += ["\t}", "}", "",
            "# The site KEY is in play and unclaimed: what a fleet that finds its target taken",
            "# asks of the other sites of its body (sr_cf_arrive_of_<n>). Any scope."]
    out += [f"sr_site_unclaimed_{s.key} = {{ {unclaimed(s)} }}" for s in SITES if len(body_group(s)) > 1]
    late = [s for s in SITES if in_expansion(s)]
    out += ["",
            "# One of the solar expansion's sites is in play, unclaimed and not a ruin. A race",
            "# that was over before they came can be taken up again for them, as for the Moon",
            "# (sr_sites_late_open, sr_site_triggers.txt). Any scope.",
            "sr_sites_expansion_open = {", f"\t{EXPANSION_ON} = yes", "\tOR = {",
            *[f"\t\tAND = {{ NOT = {{ has_global_variable = sr_colony_{s.key} }} "
              f"NOT = {{ has_global_variable = sr_site_ruined_{s.key} }} }}" for s in late],
            "\t}", "}", ""]
    out += (render_fleet_triggers() + [""] + render_module_triggers() + [""] + render_dismantle_triggers()
            + [""] + render_economy_triggers() + [""] + render_autonomy_triggers() + [""] + render_group_triggers())
    out += ["", "# ===== The room buildings' build gates (#1951; ROOM_BUILDINGS) ====="]
    for b in ROOM_BUILDINGS:
        out += ["", *render_room_gates(b)]
    return "\n".join(out) + "\n"


def render_fleet_triggers() -> list[str]:
    out = ["# ===== Colony fleets (slices 2-3 design §§ 3-8) =====",
           "# An inner world (the Moon and stages 1 and 2) is unclaimed: under simple and",
           "# full the outer-system rule reads it in place of the stage",
           "# (sr_colonization_inner_open).",
           "sr_sites_inner_unclaimed = {",
           "\tOR = {"]
    out += [f"\t\t{unclaimed(s)}" for s in SITES if s.stage <= 2]
    out += ["\t}", "}", "",
            "# A world of stages 1 and 2 is unclaimed: the inner worlds beyond the Moon,",
            "# where Begin Deep Space Exploration reads the inner rule without the Moon",
            "# (sr_colonization_inner_beyond_moon_open; lunar colonization 2b, review M4).",
            "sr_sites_inner_beyond_moon_unclaimed = {",
            "\tOR = {"]
    out += [f"\t\t{unclaimed(s)}" for s in SITES if 1 <= s.stage <= 2]
    out += ["\t}", "}", "",
            "# A lunar world (stage 0) is free to colonize: unclaimed and not a ruin, as",
            "# sr_cf_targetable_<key> reads it (review M4). Any scope.",
            "sr_sites_lunar_open = {",
            "\tOR = {"]
    out += [f"\t\tsr_lunar_world_free_{s.key} = yes" for s in LUNAR]
    out += ["\t}", "}", "",
            "# A lunar world, as sr_sites_lunar_open reads it: unclaimed and not a ruin.",
            "# Any scope."]
    for s_ in LUNAR:
        out += [f"sr_lunar_world_free_{s_.key} = {{",
                f"\tNOT = {{ has_global_variable = sr_colony_{s_.key} }}",
                f"\tNOT = {{ has_global_variable = sr_site_ruined_{s_.key} }}",
                "}"]
    out += ["",
            "# Colony ships (colony ships design § 3.1, the owner's C-7: \"today's rule, as",
            "# long as the trip is possible with the fleets' delta-v\"): under Full Colonies",
            "# Automatic sends a colony ship only where a fleet of that ship alone could",
            "# make the trip by hand, the leg from Earth this month at THIS's drive",
            "# (sr_leg_dv_<drive>_earth_<loc>) at most that drive's propellant",
            "# (sr_fl_capacity_<drive>). Country scope, a fleet location beyond Earth."]
    for loc in FLEET_LOCATIONS[1:]:
        out += [f"sr_cf_reach_{loc} = {{", "\tOR = {"]
        for level, drive in enumerate(REACH_DRIVES):
            test = f"sr_drive_level >= {level}" if level == len(REACH_DRIVES) - 1 else f"sr_drive_level = {level}"
            out.append(f"\t\tAND = {{ {test} sr_leg_dv_{drive}_earth_{loc} <= sr_fl_capacity_{drive} }}")
        out += ["\t}", "}"]
    out += ["",
            "# ... in some month: the leg's best month (sr_leg_dv_best_<drive>_earth_<loc>) at",
            "# most the drive's propellant. Never in reach, a target waits for a better drive",
            "# (Colony Fleets' hold line, the Target button's hover)."]
    for loc in FLEET_LOCATIONS[1:]:
        out += [f"sr_cf_reach_ever_{loc} = {{", "\tOR = {"]
        for level, drive in enumerate(REACH_DRIVES):
            test = f"sr_drive_level >= {level}" if level == len(REACH_DRIVES) - 1 else f"sr_drive_level = {level}"
            out.append(f"\t\tAND = {{ {test} sr_leg_dv_best_{drive}_earth_{loc} <= sr_fl_capacity_{drive} }}")
        out += ["\t}", "}"]
    out += ["",
            "# Colony ships at war (colony ships design § 5, Stage 2; a soft hold since the",
            "# stage's review): a colony ship sent alone would not be caught where it lands",
            "# (§ 3.5, the battle's pair rule for an Avoid unit). No fleet of a power at war",
            "# with THIS at the location or on its way there is at least as fast as our",
            "# drive (sr_cf_fast_enemy_bound: \"a better drive slips past\"), and where",
            "# our colony ties the ship there (sr_loc_tied_<loc>) no such fleet at all is",
            "# there or bound there (sr_loc_ai_enemy_fleets_<loc>,",
            "# sr_loc_hostile_inbound_strength_<loc>). So a slower picket holds nothing. A",
            "# country at no war passes at once; the walk over the fleet powers' slots is",
            "# last. Under Full Colonies Automatic skips a world that fails it (full_reach),",
            "# the bar keeping its progress, and Colony Fleets' hold line names it for our",
            "# target. Country scope, a fleet location beyond Earth (Earth is held by any",
            "# enemy fleet, sr_earth_hostile_present)."]
    for loc in FLEET_LOCATIONS[1:]:
        out += [f"sr_cf_war_clear_{loc} = {{", "\tOR = {", "\t\tis_at_war = no", "\t\tAND = {",
                f"\t\t\tOR = {{ NOT = {{ sr_loc_tied_{loc} = yes }} "
                f"AND = {{ NOT = {{ sr_loc_ai_enemy_fleets_{loc} > 0 }} "
                f"NOT = {{ sr_loc_hostile_inbound_strength_{loc} > 0 }} }} }}",
                f"\t\t\tNOT = {{ sr_cf_fast_enemy_bound = {{ CODE = {location_code(loc)} }} }}",
                "\t\t}", "\t}", "}"]
    beyond = [s for s in SITES if s not in LUNAR]
    out += ["",
            "# Our target (var:sr_cf_target) for Colony Fleets' hold line under Full (the review",
            "# of the colony ships PR): a world beyond the Moon; its leg in reach this month, and",
            "# in some month, on our drive; a slot for its colony ship (cf_slot_for).",
            "sr_cf_target_beyond_moon = {", "\tOR = {",
            *[f"\t\tvar:sr_cf_target ?= {s.index}" for s in beyond], "\t}", "}",
            "sr_cf_target_reach_now = {", "\tOR = {",
            *[f"\t\tAND = {{ var:sr_cf_target ?= {s.index} sr_cf_reach_{fleet_location(s)} = yes }}" for s in beyond],
            "\t}", "}",
            "sr_cf_target_reach_ever = {", "\tOR = {",
            *[f"\t\tAND = {{ var:sr_cf_target ?= {s.index} sr_cf_reach_ever_{fleet_location(s)} = yes }}" for s in beyond],
            "\t}", "}",
            "sr_cf_target_has_slot = {", "\tsr_cf_target_beyond_moon = yes",
            f"\t{cf_slot_for(None)}", "}",
            "# With no target: a free slot, or some world beyond the Moon open to us and a",
            "# slot for its colony fleet (cf_slot_for: our lowest store's, under Full;",
            "# colony ships design § 14).",
            "sr_cf_any_has_slot = {", "\tOR = {", "\t\tsr_cf_has_free_slot = yes",
            "\t\tAND = {", f"\t\t\t{cf_slot_for(None)}", "\t\t\tOR = {",
            *[f"\t\t\t\tsr_cf_targetable_{s.key} = yes" for s in beyond],
            "\t\t\t}", "\t\t}", "\t}", "}",
            "# ... no enemy fleet at its location or on its way there that could catch a",
            "# colony ship (Stage 2, § 5).",
            "sr_cf_target_war_clear = {", "\tOR = {",
            *[f"\t\tAND = {{ var:sr_cf_target ?= {s.index} sr_cf_war_clear_{fleet_location(s)} = yes }}" for s in beyond],
            "\t}", "}",
            "# A world beyond the Moon the programme would launch for now but for a fleet",
            "# slot: sr_cf_eligible_<key> without its slot term (the AI frees a slot only",
            "# then: sr_fl_ai_free_slot, colony ships Stage 2). Country scope.",
            "sr_cf_any_wants_slot = {", "\tOR = {",
            *[f"\t\tAND = {{ sr_cf_targetable_{s.key} = yes sr_cf_funds >= sr_cf_goal_{s.key} "
              f"sr_cf_departs_{s.key} = yes {full_reach(s)} sr_cf_funds >= sr_cf_cost_{s.key} "
              f"sr_transit_months_{transit_body(s)} <= sr_route_limit_months }}" for s in beyond],
            "\t}", "}",
            "# The Target button's world (scope:site) is beyond the Moon and never in reach on",
            "# our drive (its hover says so; choosing it stays open: a later drive reaches it).",
            "sr_cf_scope_site_never_reach = {", "\tOR = {",
            *[f"\t\tAND = {{ scope:site = {s.index} NOT = {{ sr_cf_reach_ever_{fleet_location(s)} = yes }} }}" for s in beyond],
            "\t}", "}"]
    out += ["",
            "# THIS holds a world beyond the Moon (stage 1 or later): Deep Space's colony",
            "# arm (sr_cf_targetable_<key>, stages 3 to 5; lunar colonization design § 4). A",
            "# lunar colony alone doesn't open the outer system. Country scope.",
            "sr_has_colony_beyond_moon = {",
            "\tOR = {"]
    out += [f"\t\tglobal_var:sr_site_holder_{s.key} ?= this" for s in SITES if s.stage >= 1]
    out += ["\t}", "}", "",
            "# Per world, country scope:",
            "#   sr_cf_targetable_<key>  THIS may send its next fleet there: unclaimed, beyond the",
            "#                           Moon only after its Mars Landing (sr_colonization_beyond_moon;",
            "#                           lunar colonization design § 4), and under races only of a",
            "#                           stage reached (the draw's candidates), under simple and full",
            "#                           of stage 0 to 2, or with Deep Space Exploration or a colony",
            "#                           held beyond the Moon (design § 3)",
            "#   sr_cf_departs_<key>     a fleet can leave for it this month (its body's window, a",
            "#                           paid launch the approach accepts, or a torch; Mercury and",
            "#                           the Moon always)",
            "#   sr_cf_eligible_<key>    the automatic pick may take it: targetable, a fleet slot free",
            "#                           or under Full our lowest store at Earth, whose slot the",
            "#                           launch takes (sr_cf_slot_free_for; not for the Moon, founded at",
            "#                           once), departs, under Full the leg in reach and no enemy",
            "#                           fleet at Earth (colony ships design § 3.1) or one at the",
            "#                           world's location or bound there that could catch it (§ 5),",
            "#                           its cost covered by our funds (the bar and, under Full, our",
            "#                           stores: sr_cf_funds), its transit within the route limit,",
            f"#                           {ROUTE_LIMIT_MONTHS} months (sr_route_limit_months; design § 7's horizon until 2026-12-05);",
            "#                           the goal alone first, the cheap test before the window's",
            "#   sr_cf_beaten_<key>      a fleet already on its way lands no later than ours would"]
    for site in SITES:
        k, tb = site.key, transit_body(site)
        out += [f"sr_cf_targetable_{k} = {{",
                *([f"\t{EXPANSION_ON} = yes"] if in_expansion(site) else []),
                f"\tNOT = {{ has_global_variable = sr_colony_{k} }}",
                f"\tNOT = {{ has_global_variable = sr_site_ruined_{k} }}"]
        if site.stage >= 1:
            out.append("\tsr_colonization_beyond_moon = yes")
        out += ["\tOR = {",
                f"\t\tAND = {{ NOT = {{ sr_colonies_contested_enabled = yes }} sr_current_colonization_stage >= {site.stage}"
                f"{' ' + DEEP_SPACE_OPEN if site.stage >= 3 else ''} }}"]
        if site.stage <= 2:
            out.append("\t\tsr_colonies_contested_enabled = yes")
        else:
            out += ["\t\tAND = {",
                    "\t\t\tsr_colonies_contested_enabled = yes",
                    "\t\t\tOR = {",
                    "\t\t\t\tmodifier:country_sr_deep_space_exploration_program_bool = yes",
                    "\t\t\t\tsr_has_colony_beyond_moon = yes",
                    "\t\t\t}",
                    "\t\t}"]
        out += ["\t}", "}"]
        if site.body:
            out.append(f"sr_cf_departs_{k} = {{ sr_launch_target_cost_{site.body} < sr_launch_never }}")
        else:
            out.append(f"sr_cf_departs_{k} = {{ always = yes }}")
        out += [f"sr_cf_eligible_{k} = {{",
                f"\tsr_cf_targetable_{k} = yes",
                *([] if site in LUNAR else [f"\t{cf_slot_for(site)}"]),
                f"\tsr_cf_funds >= sr_cf_goal_{k}",
                f"\tsr_cf_departs_{k} = yes",
                *([] if site in LUNAR else [f"\t{full_reach(site)}"]),
                f"\tsr_cf_funds >= sr_cf_cost_{k}",
                f"\tsr_transit_months_{tb} <= sr_route_limit_months",
                "}",
                f"sr_cf_beaten_{k} = {{",
                f"\thas_global_variable = sr_site_inbound_first_{k}",
                f"\tsr_cf_arrival_{k} >= global_var:sr_site_inbound_first_{k}",
                "}"]
    out += ["", "# The country's target (var:sr_cf_target, a world's index) is still targetable.",
            "sr_cf_target_valid = {", "\thas_variable = sr_cf_target", "\tOR = {"]
    out += [f"\t\tAND = {{ var:sr_cf_target = {s.index} sr_cf_targetable_{s.key} = yes }}" for s in SITES]
    out += ["\t}", "}", "",
            "# The target can be launched for now: targetable, a fleet slot free (not for the",
            "# Moon, founded at once; slots never fill under races only), under Full the leg in",
            "# reach and no enemy fleet at Earth, nor one at the world's location or bound",
            "# there that could catch it, departs, its transit within the route limit (the",
            "# owner, 2026-12-05: a target chosen by hand too, under every setting), its cost",
            "# covered. The bar keeps its progress while it waits.",
            "sr_cf_target_ready = {", "\thas_variable = sr_cf_target", "\tOR = {"]
    out += [f"\t\tAND = {{ var:sr_cf_target = {s.index} sr_cf_targetable_{s.key} = yes "
            + ("" if s in LUNAR else f"{cf_slot_for(s)} {full_reach(s)} ")
            + f"sr_cf_departs_{s.key} = yes sr_transit_months_{transit_body(s)} <= sr_route_limit_months "
            + f"sr_cf_funds >= sr_cf_cost_{s.key} }}" for s in SITES]
    out += ["\t}", "}", "",
            "# The Target button's world (scope:site): its trip on our drive now is longer than",
            "# the route limit (its hover says so; choosing it stays open: the program waits",
            "# for a drive or a month that brings it within).",
            "sr_cf_scope_site_too_long = {", "\tOR = {",
            *[f"\t\tAND = {{ scope:site = {s.index} sr_transit_months_{transit_body(s)} > sr_route_limit_months }}"
              for s in SITES if s not in LUNAR],
            "\t}", "}", "",
            "# The scripted GUIs' world (scope:site): targetable, our target, held by THIS.",
            "sr_cf_scope_site_targetable = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} sr_cf_targetable_{s.key} = yes }}" for s in SITES]
    out += ["\t}", "}",
            "# The scripted GUI's world (scope:site) is on the Moon: the Target button's",
            "# Mars Landing line holds for it without one (sr_colony_target_sgui).",
            "sr_cf_scope_site_is_lunar = {", "\tOR = {"]
    out += [f"\t\tscope:site = {s.index}" for s in LUNAR]
    out += ["\t}", "}",
            "sr_cf_scope_site_is_target = {", "\thas_variable = sr_cf_target", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} var:sr_cf_target = {s.index} }}" for s in SITES]
    out += ["\t}", "}",
            "sr_cf_scope_site_held = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} global_var:sr_site_holder_{s.key} ?= this }}" for s in SITES]
    out += ["\t}", "}"]
    out += render_found_pick_triggers()
    return out


def render_found_pick_triggers() -> list[str]:
    """The Found popup's world (scope:pick, a world's index; colony ships design
    § 6.3): each of Found's conditions on its own, so a greyed Found names its
    reason. Unclaimed; not ruined; open to us (sr_cf_targetable_<key>: the Mars
    Landing, Deep Space Exploration or a colony beyond the Moon); and the fleet
    can afford it (gen_space_fleets' sr_fl_<n>_pick_afford, § 14)."""
    out = ["", "# The Found popup's world (scope:pick): unclaimed, not ruined, open to us",
           "# (sr_cf_targetable_<key>).",
           "sr_cf_pick_unclaimed = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:pick = {s.index} NOT = {{ has_global_variable = sr_colony_{s.key} }} }}" for s in SITES]
    out += ["\t}", "}", "sr_cf_pick_unruined = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:pick = {s.index} NOT = {{ has_global_variable = sr_site_ruined_{s.key} }} }}" for s in SITES]
    out += ["\t}", "}", "sr_cf_pick_targetable = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:pick = {s.index} sr_cf_targetable_{s.key} = yes }}" for s in SITES]
    out += ["\t}", "}",
            "", "# By Hand (colony ships design § 14): some world is open to us",
            "# (sr_cf_targetable_<key>), so the month's load goes aboard. Country scope.",
            "sr_cf_any_targetable = {", "\tOR = {"]
    out += [f"\t\tsr_cf_targetable_{s.key} = yes" for s in SITES]
    out += ["\t}", "}"]
    return out


def render_values() -> str:
    out = [HEADER.rstrip("\n"),
           "# Solar System Colonization's per-world values, from gen_solar_sites.SITES.",
           "",
           "# The worlds THIS country holds (sr_colony_count is set from it by the sync).",
           "sr_sites_held_count = {",
           "\tvalue = 0"]
    out += [f"\tif = {{ limit = {{ global_var:sr_site_holder_{s.key} ?= this }} add = 1 }}" for s in SITES]
    out += ["}", "",
            "# The worlds claimed by anyone (never founded or released ones aside), any scope:",
            "# the draw's and the launch month's spend read it before and after a claim, the",
            "# panel shows it against sr_sites_world_count.",
            "sr_total_global_colonies = {",
            "\tvalue = 0"]
    out += [f"\tif = {{ limit = {{ has_global_variable = sr_colony_{s.key} }} add = 1 }}" for s in SITES]
    out += ["}",
            "# The sites in play: the solar expansion's only while it is on.",
            "sr_sites_world_count = {", f"\tvalue = {len(SITES) - len(EXPANSION_SITES)}",
            f"\tif = {{ limit = {{ {EXPANSION_ON} = yes }} add = {len(EXPANSION_SITES)} }}",
            # A site settled while it was on is still a colony, and still counted.
            "\telse = {",
            *(f"\t\tif = {{ limit = {{ has_global_variable = sr_colony_{s.key} }} add = 1 }}"
              for s in SITES if in_expansion(s)),
            "\t}", "}",
            "",
            "# Each world's index (gen_solar_sites.SITES), for sr_site_by_key: a call that has only",
            "# the key reaches its world's shaped effect through the family's chain by index."]
    out += [f"{site_index_value(s.key)} = {{ value = {s.index} }}" for s in SITES]
    out += ["",
            f"# Cede Colony's AI: what the article's input world is worth, {AI_VALUE_BASE} plus "
            f"{AI_VALUE_PER_STAGE} a",
            f"# stage, {MODULE_AI_VALUE} a module level past the first and 1 a {AI_VALUE_PEOPLE:,} of its "
            f"people, at most {AI_VALUE_MAX}",
            "# (colony management design § 3; design § 11.2 and slice 4 design § 7 before it).",
            "# scope:article in inherent_accept_score.",
            "sr_cede_ai_input_value = {",
            "\tvalue = 0"]
    for site in SITES:
        worth = AI_VALUE_BASE + AI_VALUE_PER_STAGE * site.stage
        out.append(f"\tif = {{ limit = {{ scope:article.input_building_type ?= bt:{site_building(site)} }} value = {worth} "
                   f"add = {{ value = sr_site_extra_levels_{site.key} multiply = {MODULE_AI_VALUE} }} "
                   f"add = {{ value = sr_site_pop_value_{site.key} divide = {AI_VALUE_PEOPLE} }} }}")
    out += [f"\tmax = {AI_VALUE_MAX}", "}", "",
            "# Cede Colony's picker (te_sr_cede_site_list_*, sr_sites_generated_rows.gui): 1",
            "# while THIS country holds the world, the test sr_cede_site_input_valid makes.",
            "# The engine's own list, ArticleDraft.GetValidBuildingTypes, crashes the game",
            "# without a company (gui_modding_guide.md), so the picker lists the worlds itself."]
    out += [f"sr_cede_held_{s.key} = {{ value = 0 if = {{ limit = {{ global_var:sr_site_holder_{s.key} ?= this }} value = 1 }} }}"
            for s in SITES]
    out += [""]
    out += (render_fleet_values() + [""] + render_population_values() + [""] + render_module_values()
            + [""] + render_terra_values() + [""] + render_dismantle_values() + [""] + render_economy_values() + [""] + render_autonomy_values() + [""] + render_slice6_values() + [""] + render_window_values()
            + [""] + render_group_values())
    return "\n".join(out) + "\n"


def render_fleet_values() -> list[str]:
    out = ["# ===== Colony fleets (slices 2-3 design §§ 4-7) =====",
           "# A colony's goal at each stage (the races-only bar reads the current stage's",
           "# through sr_solar_colonization_goal, space_race_values.txt).",
           *[f"sr_colonization_goal_stage_{s} = {{ value = {g} }}" for s, g in STAGE_GOALS.items()],
           "# The route limit (ROUTE_LIMIT_MONTHS; the owner, 2026-12-05): no fleet leg and no",
           "# colony program's trip longer, twice a fleet of tenders' 84 months of supply. In",
           "# quarters for the fleets' legs (sr_fl_<n>_leg_quarters_<loc>). Any scope.",
           f"sr_route_limit_months = {{ value = {ROUTE_LIMIT_MONTHS} }}",
           "sr_route_limit_quarters = { value = sr_route_limit_months multiply = 4 }",
           "sr_cf_no_score = { value = -1000 }",
           "",
           "# Per world, country scope:",
           "#   sr_cf_base_goal_<key> its own stage's goal, -25% at the lunar world our Moon Landing",
           "#                        named (LANDING_SITES); sr_cf_target_goal reads it, so the chain",
           "#                        sr_solar_colonization_goal -> sr_cf_target_goal never loops back",
           "#   sr_cf_goal_<key>     its colony's goal: its own stage's under simple and full, the",
           "#                        current stage's under races only (a released world costs that);",
           "#                        -25% at the lunar world our Moon Landing named (LANDING_SITES)",
           "#   sr_cf_cost_<key>     what a fleet leaving now spends: goal x (1 + premium);",
           "#                        sr_launch_never's x goal when it can't leave",
           "#   sr_cf_arrival_<key>  the month a fleet leaving now lands, by THIS's drive",
           f"#   sr_cf_score_<key>    the automatic pick: {SCORE_BASE} - {SCORE_PER_STAGE} x stage - transit / "
           f"{SCORE_TRANSIT_DIVISOR} - {SCORE_PER_PREMIUM} x premium",
           f"#                        - {SCORE_PER_INBOUND} a fleet inbound - {SCORE_BEATEN} if one lands first",
           f"#                        + {SCORE_PER_CREW_ROOM} a {CREW_PER_LEVEL:,} people at its cap",
           "#   sr_site_people_at_cap_<key> the people the world holds at its Habitat cap at THIS's",
           "#                        share and base room factor: the table's room x THIS's",
           "#                        sr_our_room_mult x (1 + share x cap), the panel's figure too"]
    for site in SITES:
        k, tb = site.key, transit_body(site)
        # Our Moon Landing named this world (design § 3.4).
        landing = ([f"\tif = {{ limit = {{ has_variable = {LANDING_SITES[k]} }} multiply = sr_landing_site_factor }}"]
                   if k in LANDING_SITES else [])
        out += [f"sr_cf_base_goal_{k} = {{", f"\tvalue = sr_colonization_goal_stage_{site.stage}", *landing, "}",
                f"sr_cf_goal_{k} = {{",
                f"\tvalue = sr_cf_base_goal_{k}",
                "\tif = {",
                "\t\tlimit = { NOT = { sr_colonies_contested_enabled = yes } }",
                "\t\tvalue = sr_solar_colonization_goal",
                *["\t" + line for line in landing],
                "\t}",
                "}"]
        if site.body:
            out += [f"sr_cf_cost_{k} = {{", f"\tvalue = sr_launch_target_cost_{site.body}", "\tadd = 1",
                    f"\tmultiply = sr_cf_goal_{k}", "}"]
        else:
            out.append(f"sr_cf_cost_{k} = {{ value = sr_cf_goal_{k} }}")
        out += [f"sr_cf_arrival_{k} = {{", "\tvalue = te_history_month_index", f"\tadd = sr_transit_months_{tb}", "}",
                f"sr_site_people_at_cap_{k} = {{",
                f"\tvalue = {HABITAT_BASE_SHARE}",
                f"\tadd = modifier:{HABITAT_MODIFIER}",
                f"\tmultiply = sr_site_hab_cap_{k}",
                "\tadd = 1",
                f"\tmultiply = {site.room * 1000}",
                "\tmultiply = sr_our_room_mult",
                "}",
                f"sr_cf_score_{k} = {{",
                f"\tvalue = {SCORE_BASE - SCORE_PER_STAGE * site.stage}",
                f"\tsubtract = {{ value = sr_transit_months_{tb} divide = {SCORE_TRANSIT_DIVISOR} }}"]
        if site.body:
            out.append(f"\tsubtract = {{ value = sr_launch_target_cost_{site.body} multiply = {SCORE_PER_PREMIUM} }}")
        crew_room = (f"divide = {CREW_PER_LEVEL}" if SCORE_PER_CREW_ROOM == 1
                     else f"divide = {CREW_PER_LEVEL} multiply = {SCORE_PER_CREW_ROOM}")
        out += [f"\tadd = {{ value = sr_site_people_at_cap_{k} {crew_room} }}",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_inbound_{k} }} "
                f"subtract = {{ value = global_var:sr_site_inbound_{k} multiply = {SCORE_PER_INBOUND} }} }}",
                f"\tif = {{ limit = {{ sr_cf_beaten_{k} = yes }} subtract = {SCORE_BEATEN} }}",
                f"\tmin = {SCORE_FLOOR}",
                "}"]
    out += ["", "# The best score among the eligible worlds; sr_cf_no_score when none is.",
            "sr_cf_best_score = {", "\tvalue = sr_cf_no_score"]
    out += [f"\tif = {{ limit = {{ sr_cf_eligible_{s.key} = yes }} min = sr_cf_score_{s.key} }}" for s in SITES]
    out += ["}", "",
            "# The target's goal (sr_solar_colonization_goal under simple and full, which",
            "# alone reads it): its world's sr_cf_base_goal_<key>, the landing site's",
            "# discount included. Not sr_cf_goal_<key>, which reads sr_solar_colonization_goal",
            "# under races only: a static cycle, even though the two legs never both run.",
            "sr_cf_target_goal = {", "\tvalue = sr_colonization_goal_stage_0"]
    for n, site in enumerate(SITES):
        word = "if" if n == 0 else "else_if"
        out.append(f"\t{word} = {{ limit = {{ has_variable = sr_cf_target var:sr_cf_target = {site.index} }} "
                   f"value = sr_cf_base_goal_{site.key} }}")
    out.append("}")
    # Colony Fleets' hold line under Full (the review of the colony ships PR): the
    # leg to our target's location from Earth this month and at its best month, on
    # our drive, and what a colony ship of our drive carries; 0 with no target
    # beyond the Moon.
    levels = list(enumerate(REACH_DRIVES))

    def by_drive(name: str) -> list[str]:
        body = [f"\tvalue = {name.format(drive=REACH_DRIVES[0])}"]
        for level, drive in levels[1:]:
            body.append(f"\tif = {{ limit = {{ sr_drive_level >= {level} }} value = {name.format(drive=drive)} }}")
        return body

    out += ["",
            "# Colony Fleets' hold line under Full Colonies (the review of the colony ships",
            "# PR): a colony ship's propellant on our drive, and the leg to each location",
            "# from Earth this month and at its best month on our drive; then our target's.",
            "sr_cf_capacity_now = {", *by_drive("sr_fl_capacity_{drive}"), "}"]
    for loc in FLEET_LOCATIONS[1:]:
        out += [f"sr_cf_leg_dv_now_{loc} = {{", *by_drive(f"sr_leg_dv_{{drive}}_earth_{loc}"), "}",
                f"sr_cf_leg_dv_best_{loc} = {{", *by_drive(f"sr_leg_dv_best_{{drive}}_earth_{loc}"), "}"]
    return out


def render_cf_hold_display() -> list[str]:
    """Colony Fleets' hold line under Full Colonies (the review of the colony
    ships PR): the leg to our target's location from Earth this month and at its
    best month, on our drive; 0 with no target beyond the Moon. The viewer's
    scope."""
    beyond = [s for s in SITES if s not in LUNAR]
    out = ["", "# Colony Fleets' hold line under Full Colonies: the leg to our target's",
           "# location from Earth, this month and at its best month, on our drive."]
    for kind in ("now", "best"):
        out += [f"sr_disp_cf_target_leg_dv_{kind} = {{", "\tvalue = 0"]
        out += [f"\tif = {{ limit = {{ var:sr_cf_target ?= {s.index} }} value = sr_cf_leg_dv_{kind}_{fleet_location(s)} }}"
                for s in beyond]
        out.append("}")
    return out


def _terra_room_line(site: Site) -> list[str]:
    """A terraformable world's room adds the share its Terraforming has done
    (era 13 spec § 7.11); the work stays when a level comes down, so a
    Habitat's dismantle reads it too."""
    return [f"\tadd = sr_site_terra_share_{site.key}"] if terraformable(site) else []


def render_population_values() -> list[str]:
    weights = PRIORITY_WEIGHTS
    out = ["# ===== Population (slices 2-3 design § 10) =====",
           "",
           "# Per world, any scope: its base room factor (now: 1 plus the holder's",
           f"# {ROOM_MODIFIER}, Space Colonization and Terraforming; value: never below the",
           "# factor the world has had, sr_site_room_mult_<key>), its base room (people, before",
           "# Habitats: the table's room times that factor), its Habitat share",
           f"# (now: {HABITAT_BASE_SHARE} plus the holder's {HABITAT_MODIFIER}; value: never below the",
           "# share the world has had, sr_site_hab_share_<key>), its room (the share of the base a",
           "# Habitat level, colony people design § 4.4, and on a world that takes it the",
           "# share its Terraforming has done, era 13 spec § 7.11), its people, its free room (of the",
           "# room held while a Habitat comes down, sr_site_room_held_<key>), and",
           "# the module levels above the first its people can crew, at its holder's crew size",
           f"# (sr_site_crew_per_level_<key>: {CREW_PER_LEVEL}, {AI_CREW_PER_LEVEL} with {AI_CREW_TECH}). Country scope:",
           "# THIS's priority weight for it (Closed 0, Low 1, Normal 2, High 4; Normal when",
           "# unset) and its emigration weight, priority x free room, 0 unless THIS holds it.",
           f"# Any scope: its growth a month, sr_site_growth_<key>, 1 + {GROWTH_PER_MONTH} and its",
           f"# holder's {GROWTH_MODIFIER} (the Clade Citizenship law, era 13 spec § 7.3)."]
    for site in SITES:
        k = site.key
        out += [f"sr_site_room_mult_now_{k} = {{",
                "\tvalue = 1",
                f"\tif = {{ limit = {{ exists = global_var:sr_site_holder_{k} }} "
                f"global_var:sr_site_holder_{k} = {{ add = modifier:{ROOM_MODIFIER} }} }}",
                "}",
                f"sr_site_room_mult_value_{k} = {{",
                f"\tvalue = sr_site_room_mult_now_{k}",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_room_mult_{k} }} min = global_var:sr_site_room_mult_{k} }}",
                "}",
                f"sr_site_base_room_{k} = {{ value = sr_site_room_mult_value_{k} multiply = {site.room * 1000} }}",
                f"sr_site_hab_share_now_{k} = {{",
                f"\tvalue = {HABITAT_BASE_SHARE}",
                f"\tif = {{ limit = {{ exists = global_var:sr_site_holder_{k} }} "
                f"global_var:sr_site_holder_{k} = {{ add = modifier:{HABITAT_MODIFIER} }} }}",
                "}",
                f"sr_site_hab_share_value_{k} = {{",
                f"\tvalue = sr_site_hab_share_now_{k}",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_hab_share_{k} }} min = global_var:sr_site_hab_share_{k} }}",
                "}",
                f"sr_site_room_{k} = {{",
                f"\tvalue = sr_site_hab_value_{k}",
                f"\tmultiply = {hab_share_eff(site)}",
                "\tadd = 1",
                *_terra_room_line(site),
                f"\tmultiply = sr_site_base_room_{k}",
                "}",
                f"sr_site_pop_value_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_pop_{k} }} value = global_var:sr_site_pop_{k} }}",
                "}",
                f"sr_site_free_room_{k} = {{",
                f"\tvalue = sr_site_room_held_{k}",
                f"\tsubtract = sr_site_pop_value_{k}",
                "\tmin = 0",
                "}",
                f"sr_site_fill_{k} = {{",
                f"\tvalue = sr_site_pop_value_{k}",
                f"\tdivide = sr_site_room_{k}",
                "}",
                f"sr_site_crew_per_level_{k} = {{",
                f"\tvalue = {CREW_PER_LEVEL}",
                f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= {{ has_technology_researched = {AI_CREW_TECH} }} }} "
                f"value = {AI_CREW_PER_LEVEL} }}",
                "}",
                f"sr_site_crews_{k} = {{",
                f"\tvalue = sr_site_pop_value_{k}",
                f"\tdivide = sr_site_crew_per_level_{k}",
                "\tfloor = yes",
                "}",
                f"sr_site_growth_{k} = {{",
                f"\tvalue = {1 + GROWTH_PER_MONTH}",
                f"\tif = {{ limit = {{ exists = global_var:sr_site_holder_{k} }} "
                f"global_var:sr_site_holder_{k} = {{ add = modifier:{GROWTH_MODIFIER} }} }}",
                "}",
                f"sr_emig_prio_weight_{k} = {{",
                f"\tvalue = {weights[2]}",
                f"\tif = {{ limit = {{ has_variable = sr_emig_prio_{k} var:sr_emig_prio_{k} = 0 }} value = {weights[0]} }}",
                f"\telse_if = {{ limit = {{ has_variable = sr_emig_prio_{k} var:sr_emig_prio_{k} = 1 }} value = {weights[1]} }}",
                f"\telse_if = {{ limit = {{ has_variable = sr_emig_prio_{k} var:sr_emig_prio_{k} = 3 }} value = {weights[3]} }}",
                "}",
                f"sr_emig_weight_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ {site_serves(site)} }} "
                f"value = sr_emig_prio_weight_{k} multiply = sr_site_free_room_{k} }}",
                "}"]
    out += ["", "# Country scope: THIS's base room factor, what a world's base room would be",
            f"# multiplied by were it THIS's (1 plus its {ROOM_MODIFIER}).",
            f"sr_our_room_mult = {{ value = 1 add = modifier:{ROOM_MODIFIER} }}"]
    out += ["", "# Country scope: the sum of THIS's emigration weights; the free room of the",
            "# colonies it holds that are open to settlers; its people off Earth.",
            "sr_emig_weight_total = {", "\tvalue = 0"]
    out += [f"\tadd = sr_emig_weight_{s.key}" for s in SITES]
    out += ["}", "sr_emig_open_room_total = {", "\tvalue = 0"]
    # An open colony: it serves THIS at a priority above closed. Not its weight,
    # which works out the free room a second time (0 adds nothing; #2080).
    out += [f"\tif = {{ limit = {{ {site_serves(s)} sr_emig_prio_weight_{s.key} > 0 }} add = sr_site_free_room_{s.key} }}"
            for s in SITES]
    out += ["}", "sr_offworld_pop_total = {", "\tvalue = 0"]
    out += [f"\tif = {{ limit = {{ global_var:sr_site_holder_{s.key} ?= this }} add = sr_site_pop_value_{s.key} }}"
            for s in SITES]
    out.append("}")
    # The shared worlds' people (playtest notes S2, 2026-12-03): what our marines on
    # the Moon or Mars would hold, shown in the system map's hovers and on the
    # colony page's marines tile.
    out += ["", "# Per shared world (Moon, Mars), country scope: THIS's people there, at the",
            "# colonies it holds that no one occupies; and the battalions a hold of them all by",
            "# force would need, one a sr_hold_people_per_battalion (sr_site_hold_need_<key> counts",
            "# only the colonies held so)."]
    for w in SHARED_WORLDS:
        out += [f"sr_world_people_{w} = {{", "\tvalue = 0"]
        out += [f"\tif = {{ limit = {{ global_var:sr_site_holder_{s.key} ?= this "
                f"NOT = {{ has_global_variable = sr_site_occupier_{s.key} }} }} add = sr_site_pop_value_{s.key} }}"
                for s in world_sites(w)]
        out += ["}", f"sr_world_hold_need_{w} = {{ value = sr_world_people_{w} divide = sr_hold_people_per_battalion }}"]
    return out


# ---------------------------------------------------------------------------
# Modules and Extraplanetary Base room (slice 4 design)
# ---------------------------------------------------------------------------

def _opt_var(name: str, var: str, *, global_: bool = True) -> list[str]:
    """A value that reads a variable, 0 when it is absent."""
    has, read = ("has_global_variable", "global_var") if global_ else ("has_variable", "var")
    return [f"{name} = {{", "\tvalue = 0", f"\tif = {{ limit = {{ {has} = {var} }} value = {read}:{var} }}", "}"]


def render_module_values() -> list[str]:
    out = ["# ===== Modules (slice 4 design §§ 2-4, 7-8) =====",
           f"sr_mod_spec_budget = {{ value = {SPEC_BUDGET} }}",
           "# What a discovery's boon adds to its module's effect at its world (the owner,",
           "# 2026-11-25: double strength).",
           f"sr_site_boon_bonus = {{ value = {BOON_BONUS} }}",
           "",
           "# Per world, any scope:",
           "#   sr_site_lvl_<a|b>_value_<key>  a specialization's level; the founding choice",
           "#                                  reads 1 until a module raises it, the other 0",
           "#   sr_site_<hab|def|port>_value_<key>  a generic module's level (a lunar world's",
           "#                                  Spaceport a constant 0: it has none)",
           "#   sr_site_levels_<key>          the levels that need crews (Habitats house them)",
           "#   sr_site_extra_levels_<key>    every module level past the founding outpost's",
           "#   sr_site_staffing_<key>        1 with the crews or under races only; else",
           "#                                  (crews + 1) / levels (design § 4)",
           "#   sr_site_mult_<a|b>_<key>      a specialization's multiplier: level x staffing",
           "#                                  x the charter's share (slice 5 design § 2)",
           "#   sr_site_<spec|generic>_built_<key>  the levels against each cap",
           "#   sr_site_<facility>_staffed_<key>  a facility's levels at the colony's staffing,",
           "#                                  and a personnel module's (PERSONNEL_TYPES) at its",
           "#                                  holder's crewed share too",
           "#   sr_site_pers_share_<key>      under Full Colonies its holder's crewed share",
           "#                                  (sr_pers_share_value), else 1",
           "#   sr_site_pers_levels_<key>     its levels that take Space Forces Personnel",
           "#   sr_site_boon_<type>_<key>     1, plus sr_site_boon_bonus for each discovery there",
           "#                                  whose recorded option boosts the type (only where",
           "#                                  one can: gen_solar_sites.DISCOVERY_BOONS)",
           "#   sr_site_<facility>_eff_<key>  ... the staffed levels times it, what the facility's",
           "#                                  effect reads; sr_site_hab_share_eff_<key> the",
           "#                                  Habitat's share times it",
           "# Country scope, counting THIS's queue and every shipment on its way:",
           "#   sr_mod_spec_used_<key> (against sr_mod_spec_budget), sr_mod_hab_used_<key> (against",
           "#   sr_site_hab_cap_<key>, colony people design § 4.3), sr_mod_crewed_pending_<key>",
           "#   (the crewed levels, against the crews)"]
    for site in SITES:
        k = site.key
        for slot, option in (("a", 1), ("b", 2)):
            out += [f"sr_site_lvl_{slot}_value_{k} = {{",
                    "\tvalue = 0",
                    f"\tif = {{ limit = {{ has_global_variable = sr_site_lvl_{slot}_{k} }} value = global_var:sr_site_lvl_{slot}_{k} }}",
                    f"\telse_if = {{ limit = {{ has_global_variable = sr_site_spec_{k} global_var:sr_site_spec_{k} = {option} }} "
                    "value = 1 }",
                    "}"]
        for t in generic_types(site):
            out += _opt_var(f"sr_site_{t}_value_{k}", f"sr_site_{t}_{k}")
        if k in NO_SPACEPORT:
            # No Spaceport here; the integrity step reads the level anyway.
            out.append(f"sr_site_port_value_{k} = {{ value = 0 }}")
        out += [f"sr_site_levels_{k} = {{",
                *[f"\t{'value' if i == 0 else 'add'} = {level_value(t, site)}" for i, t in enumerate(crewed_types(site))],
                "}",
                f"sr_site_extra_levels_{k} = {{",
                f"\tvalue = sr_site_levels_{k}",
                f"\tadd = sr_site_hab_value_{k}",
                "\tsubtract = 1",
                "\tmin = 0",
                "}",
                f"sr_site_crew_needed_{k} = {{",
                f"\tvalue = sr_site_levels_{k}",
                "\tsubtract = 1",
                "\tmin = 0",
                "}",
                f"sr_site_staffing_{k} = {{",
                "\tvalue = 1",
                "\tif = {",
                "\t\tlimit = {",
                "\t\t\tsr_colonies_contested_enabled = yes",
                f"\t\t\tsr_site_crews_{k} < sr_site_crew_needed_{k}",
                "\t\t}",
                f"\t\tvalue = sr_site_crews_{k}",
                "\t\tadd = 1",
                f"\t\tdivide = sr_site_levels_{k}",
                "\t}",
                "}",
                # The personnel modules' share (PERSONNEL_TYPES): the holder's
                # stored crewed share, as sr_site_marines_share_<key> reads it.
                f"sr_site_pers_share_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ sr_colonies_full_enabled = yes exists = global_var:sr_site_holder_{k} }} "
                f"global_var:sr_site_holder_{k} = {{ add = sr_pers_share_value }} }}",
                "\telse = { add = 1 }",
                "}",
                f"sr_site_pers_levels_{k} = {{",
                *[f"\t{'value' if i == 0 else 'add'} = sr_site_{t}_value_{k}"
                  for i, t in enumerate(_types_at(site, PERSONNEL_TYPES))],
                "}"]
        for slot, ships in zip(("a", "b"), site.ships):
            out += [f"sr_site_mult_{slot}_{k} = {{",
                    f"\tvalue = sr_site_lvl_{slot}_value_{k}",
                    f"\tmultiply = sr_site_staffing_{k}",
                    f"\tmultiply = sr_site_charter_factor_{k}"]
            if ships:
                # A blockade stops what it ships to Earth (slice 6 design § 8).
                out.append(f"\tif = {{ limit = {{ has_global_variable = sr_site_blockaded_{k} }} multiply = 0 }}")
            out.append("}")
        out += [f"sr_site_spec_built_{k} = {{ value = sr_site_lvl_a_value_{k} add = sr_site_lvl_b_value_{k} }}",
                f"sr_site_generic_built_{k} = {{",
                *[f"\t{'value' if i == 0 else 'add'} = sr_site_{t}_value_{k}" for i, t in enumerate(generic_types(site))],
                "}"]
        out += _hab_values(site)
        # sr_mod_crewed_pending_<key>: its crewed levels with THIS's queue and every
        # shipment of them, for the + button's crew line (sr_mod_scope_crew_spare;
        # the final review of #1958).
        for name, types, built in (("spec_used", ("a", "b"), "sr_site_spec_built"), ("hab_used", ("hab",), "sr_site_hab_value"),
                                   ("crewed_pending", crewed_types(site), "sr_site_levels")):
            out += [f"sr_mod_{name}_{k} = {{", f"\tvalue = {built}_{k}"]
            for t in types:
                out += [f"\tif = {{ limit = {{ has_variable = sr_mq_{t}_{k} }} add = var:sr_mq_{t}_{k} }}",
                        f"\tif = {{ limit = {{ has_global_variable = sr_site_ship_{t}_{k} }} add = global_var:sr_site_ship_{t}_{k} }}"]
            out.append("}")
        out += [f"# The next Habitat THIS queues at {site.name} costs this (colony people design § 4.3):",
                "# past its cap, a hundred points more than the last. Every other module costs sr_module_points.",
                f"sr_mod_next_hab_cost_{k} = {{",
                "\tvalue = sr_module_points",
                f"\tif = {{ limit = {{ sr_mod_hab_used_{k} >= sr_site_hab_cap_{k} }} value = sr_mod_hab_used_{k} "
                f"subtract = sr_site_hab_cap_{k} add = 2 multiply = sr_module_points }}",
                "}"]
    out += render_facility_values()
    out += ["", "# Country scope, the habitat_marker self-check's reading (colony management design",
            f"# § 11; colony people design § 5): what the holder's {HABITAT_MODIFIER} adds at the first",
            "# colony THIS holds, read through that world's own share (the holder's scope), or -1 with none.",
            "sr_site_hab_share_seen = {", "\tvalue = -1"]
    for n, s in enumerate(SITES):
        out.append(f"\t{'if' if n == 0 else 'else_if'} = {{ limit = {{ global_var:sr_site_holder_{s.key} ?= this }} "
                   f"value = sr_site_hab_share_value_{s.key} subtract = {HABITAT_BASE_SHARE} }}")
    out.append("}")
    out += ["", "# Country scope: the module levels past the first at the colonies THIS holds, the",
            "# upkeep's multiplier (design § 8).",
            "sr_mod_upkeep_levels = {", "\tvalue = 0"]
    out += [f"\tif = {{ limit = {{ global_var:sr_site_holder_{s.key} ?= this }} add = sr_site_extra_levels_{s.key} }}"
            for s in SITES]
    out.append("}")
    for b in ROOM_BUILDINGS:
        out += ["", *render_room_levels(b), "", *render_room_total(b)]
    out += render_shipment_wait_values()
    return out


def render_shipment_wait_values() -> list[str]:
    """The Next Module hover's wait (the owner, 2026-11-15: the hover says what
    holds the queue): per world, the months until a module waiting at Earth for
    it can leave, and per shipment slot the same for the module waiting there."""
    out = ["", "# Country scope: the months until a module waiting at Earth for the world can leave",
           "# (0 when it can now): its window's while windows bind THIS (sr_mod_departs). In a",
           "# window's last month (past its optimum) one still waiting missed it and leaves at",
           "# the next window's first month, about the gap since the last window less 2 (a",
           "# cycle varies by a month or so; review of #1847). The Moon and Mercury are never",
           "# gated and have none."]
    gated = [s for s in SITES if s.body]
    out += [f"sr_mod_wait_months_{s.key} = {{ value = 0 if = {{ limit = {{ sr_launch_windows_apply = yes }} "
            f"value = sr_window_months_to_next_{s.body} if = {{ limit = {{ te_history_month_index > "
            f"sr_window_next_optimum_{s.body} }} value = sr_window_previous_gap_{s.body} subtract = 2 }} }} }}"
            for s in gated]
    out += ["", "# Country scope: the same for the queue's first module (0 for one with no windows, or",
            "# nothing queued). It is built once this is at most sr_mod_build_lead_months",
            "# (sr_mq_head_ready; the owner, 2026-11-23), and the Next Module row counts down to that.",
            "sr_mq_head_wait_months = {", "\tvalue = 0"]
    out += [f"\t{'if' if m == 0 else 'else_if'} = {{ limit = {{ var:sr_mq_1_site ?= {s.index} }} "
            f"value = sr_mod_wait_months_{s.key} }}" for m, s in enumerate(gated)]
    out += ["}", "", "# Country scope: the same for the module waiting in shipment slot n, 999 while the",
            "# slot is empty or its module in flight (sr_disp_ms_first_leave, the panel's, takes the least)."]
    for n in range(1, SHIP_SLOTS + 1):
        out += [f"sr_ms_wait_months_{n} = {{",
                "\tvalue = 999",
                "\tif = {",
                f"\t\tlimit = {{ has_variable = sr_ms_{n}_site NOT = {{ has_variable = sr_ms_{n}_arrive }} }}",
                "\t\tvalue = 0"]
        for m, s in enumerate(gated):
            out.append(f"\t\t{'if' if m == 0 else 'else_if'} = {{ limit = {{ var:sr_ms_{n}_site = {s.index} }} "
                       f"value = sr_mod_wait_months_{s.key} }}")
        out += ["\t}", "}"]
    return out


def _hab_values(site: Site) -> list[str]:
    """A world's Habitat cap and the price past it (colony people design § 4.3),
    and each facility's staffed levels (colony management design § 7). Any scope."""
    k = site.key
    out = [f"# {site.name}'s Habitat cap: {site.slots} by its size; past it the n-th costs",
           "# sr_module_points x (1 + n), with no top.",
           f"sr_site_hab_cap_{k} = {{ value = {site.slots} }}",
           "# Its Habitats built or on their way, every shipper's: what the queue's head pays past.",
           f"sr_site_hab_pending_{k} = {{",
           f"\tvalue = sr_site_hab_value_{k}",
           f"\tif = {{ limit = {{ has_global_variable = sr_site_ship_hab_{k} }} add = global_var:sr_site_ship_hab_{k} }}",
           "}",
           "# A Habitat built for it now costs this.",
           f"sr_mod_hab_cost_{k} = {{",
           "\tvalue = sr_module_points",
           f"\tif = {{ limit = {{ sr_site_hab_pending_{k} >= sr_site_hab_cap_{k} }} value = sr_site_hab_pending_{k} "
           f"subtract = sr_site_hab_cap_{k} add = 2 multiply = sr_module_points }}",
           "}"]
    for t in FACILITY_TYPES:
        if t in generic_types(site):
            pers = f" multiply = sr_site_pers_share_{k}" if t in PERSONNEL_TYPES else ""
            # The staffing only where there is a level to staff: it sums the world's
            # modules and crews, and the country totals the panel reads each frame
            # (sr_mod_units_yard, the rooms) ask every world we hold (#2080).
            out.append(f"sr_site_{t}_staffed_{k} = {{ value = sr_site_{t}_value_{k} "
                       f"if = {{ limit = {{ sr_site_{t}_value_{k} > 0 }} multiply = sr_site_staffing_{k}{pers} }} }}")
    out += _boon_values(site)
    for b in ROOM_BUILDINGS:
        out += site_room_values(b, site)
    out += ["# Its Resort Draw, in percent: the table's, and a point (sr_mod_culture_draw) a",
            "# staffed Cultural Center level (the owner, 2026-11-24).",
            f"sr_site_resort_draw_{k} = {{",
            f"\tvalue = {site.resort_draw}",
            f"\tadd = {{ value = {eff_value(site, 'culture')} multiply = sr_mod_culture_draw }}",
            "}"]
    return out


def _boon_values(site: Site) -> list[str]:
    """A world's boons (DISCOVERY_BOONS), any scope: per module type one of its
    discoveries can boost, sr_site_boon_<type>_<key>, 1 plus sr_site_boon_bonus
    for each of them whose recorded option names the type; and the facility's
    effective levels, sr_site_<type>_eff_<key>, its staffed levels times that, or
    for the Habitat the share of the base room a level adds,
    sr_site_hab_share_eff_<key>. The record is the world's (sr_site_disc_<d>), so
    the boon is whoever holds it, and a release clears it."""
    k = site.key
    out = []
    for t, sources in site_boons(site).items():
        out += [f"sr_site_boon_{t}_{k} = {{", "\tvalue = 1"]
        out += [f"\tif = {{ limit = {{ has_global_variable = sr_site_disc_{d} global_var:sr_site_disc_{d} = {option} }} "
                "add = sr_site_boon_bonus }" for d, option in sources]
        out.append("}")
        if t == "hab":
            out.append(f"sr_site_hab_share_eff_{k} = {{ value = sr_site_hab_share_value_{k} multiply = sr_site_boon_hab_{k} }}")
        else:
            out.append(f"sr_site_{t}_eff_{k} = {{ value = sr_site_{t}_staffed_{k} multiply = sr_site_boon_{t}_{k} }}")
    return out


def render_terra_values() -> list[str]:
    """Terraforming (era 13 spec § 7.11): the work a world has had done, the
    room it adds to each colony there, and the levels its cap counts."""
    out = ["# ===== Terraforming (era 13 spec § 7.11) =====",
           f"# A share ({TERRA_ROOM_SHARE:+.0%} of each colony's base room on a world) takes",
           "# sr_terra_level_months of a staffed level's work a site there, times the world's",
           "# difficulty; up to sr_terra_max_levels a site times the difficulty work there at",
           "# once, counting every holder's queue and every shipment; the whole job is",
           "# sr_terra_full_months a site times the difficulty.",
           f"sr_terra_level_months = {{ value = {TERRA_LEVEL_MONTHS} }}",
           f"sr_terra_max_levels = {{ value = {TERRA_MAX_LEVELS} }}",
           f"sr_terra_full_months = {{ value = {TERRA_FULL_MONTHS} }}",
           f"sr_mod_ai_terra_fill = {{ value = {TERRA_AI_FILL} }}",
           "",
           "# Per world that takes it (world_of: mars, moon, or its one site's key), any scope:",
           "#   sr_terra_difficulty_<world>      how many times Mars's work a site it takes",
           "#   sr_world_terra_full_<world>      its whole job, in months of a staffed level's work",
           "#   sr_world_terra_cap_<world>       the levels that may work there at once",
           "#   sr_world_terra_done_value_<world> the work done there (its own record,",
           "#                                    sr_world_terra_done_<world>: it stays through a",
           "#                                    cession, a release and a level coming down)",
           "#   sr_world_terra_share_<world>     the share of each colony's base room that work adds",
           "#   sr_world_terra_rate_<world>      a month's work: every colony's there",
           "#   sr_world_terra_levels_<world>    its levels built, every holder's",
           "#   sr_world_terra_used_<world>      ... and those in a holder's queue or on their way",
           "# Per colony, any scope: sr_site_terra_share_<key>, its world's share, and",
           "# sr_site_terra_rate_<key>, its month's work: its staffed levels, none occupied."]
    for w in terra_worlds():
        sites = world_sites(w)
        n = len(sites)
        grows = expansion_world(w)
        by = f"sr_world_sites_{w}" if grows else str(n)
        times_n = [] if n == 1 else [f"\tmultiply = {by}"]
        out += ["", f"# {world_name(w)}: difficulty {terra_difficulty(w)}, {n} site{'s' * (n > 1)}"
                + (f" ({sites_before(w)} while the solar expansion is off)" if grows else "") + ", "
                f"{terra_cap(w)} levels at once, {terra_full(w)} months of work.",
                *([f"sr_world_sites_{w} = {{ value = {sites_before(w)} if = {{ limit = {{ {EXPANSION_ON} = yes }} "
                   f"add = {n - sites_before(w)} }} }}"] if grows else []),
                f"sr_terra_difficulty_{w} = {{ value = {terra_difficulty(w)} }}",
                f"sr_world_terra_full_{w} = {{",
                "\tvalue = sr_terra_full_months",
                f"\tmultiply = sr_terra_difficulty_{w}",
                *times_n,
                "}",
                f"sr_world_terra_cap_{w} = {{",
                "\tvalue = sr_terra_max_levels",
                f"\tmultiply = sr_terra_difficulty_{w}",
                *times_n,
                "}"]
        out += _opt_var(f"sr_world_terra_done_value_{w}", f"sr_world_terra_done_{w}")
        out += [f"sr_world_terra_share_{w} = {{",
                f"\tvalue = sr_world_terra_done_value_{w}",
                "\tdivide = sr_terra_level_months",
                f"\tdivide = sr_terra_difficulty_{w}",
                *([] if n == 1 else [f"\tdivide = {by}"]),
                *([] if TERRA_ROOM_SHARE == 1 else [f"\tmultiply = {TERRA_ROOM_SHARE}"]),
                "}",
                f"sr_world_terra_rate_{w} = {{",
                f"\tvalue = sr_site_terra_rate_{sites[0].key}",
                *(f"\tadd = sr_site_terra_rate_{t.key}" for t in sites[1:]),
                "}",
                f"sr_world_terra_levels_{w} = {{",
                f"\tvalue = sr_site_terra_value_{sites[0].key}",
                *(f"\tadd = sr_site_terra_value_{t.key}" for t in sites[1:]),
                "}",
                f"sr_world_terra_used_{w} = {{",
                f"\tvalue = sr_world_terra_levels_{w}"]
        for t in sites:
            k = t.key
            out += [f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= {{ has_variable = sr_mq_terra_{k} }} }} "
                    f"global_var:sr_site_holder_{k} = {{ add = var:sr_mq_terra_{k} }} }}",
                    f"\tif = {{ limit = {{ has_global_variable = sr_site_ship_terra_{k} }} "
                    f"add = global_var:sr_site_ship_terra_{k} }}"]
        out += ["}"]
        for t in sites:
            k = t.key
            out += [f"sr_site_terra_share_{k} = {{", f"\tvalue = sr_world_terra_share_{w}", "}",
                    f"sr_site_terra_rate_{k} = {{",
                    f"\tvalue = {eff_value(t, 'terra')}",
                    f"\tif = {{ limit = {{ has_global_variable = sr_site_occupier_{k} }} value = 0 }}",
                    "}"]
    return out


def _facility_serves(site: Site, facility: Facility) -> str:
    """THIS holds the world and its facility works for THIS: never occupied,
    and not blockaded for one that ships (design § 7.1)."""
    k = site.key
    if facility.ships:
        return site_serves(site)
    return f"global_var:sr_site_holder_{k} ?= this NOT = {{ has_global_variable = sr_site_occupier_{k} }}"


def render_facility_values() -> list[str]:
    out = ["", "# ===== Facilities (colony management design § 7) =====",
           "# Country scope: sr_mod_units_<type>, THIS's staffed levels of the facility at the",
           "# colonies that serve it, each doubled where a discovery there boosts the type",
           "# (sr_site_<type>_eff_<key>), the solar colonization entry's declared value for its",
           "# modifier (common/journal_entries/sr_sites_generated.txt)."]
    for f in FACILITIES:
        out += [f"# {f.name}", f"sr_mod_units_{f.key} = {{", "\tvalue = 0"]
        out += [f"\tif = {{ limit = {{ {_facility_serves(s, f)} }} add = {eff_value(s, f.key)} }}" for s in SITES
                if f.key in generic_types(s)]
        out.append("}")
    # Space Forces Personnel (PERSONNEL_TYPES; the owner, 2026-11-25): the levels
    # in service, at the colonies THIS holds and no one occupies (an occupied
    # colony's modules serve no one), blockaded or not; and those coming, THIS's
    # queue and the shipments to its colonies, for the + button's line.
    held = "global_var:sr_site_holder_{k} ?= this"
    out += ["# Country scope: THIS's module levels that take Space Forces Personnel",
            "# (gen_solar_sites.PERSONNEL_TYPES), at the colonies it holds unoccupied,",
            "# which sr_pers_modules counts in service (sr_fleet_values.txt).",
            "sr_pers_module_levels = {", "\tvalue = 0",
            *[f"\tif = {{ limit = {{ {held.format(k=s.key)} NOT = {{ has_global_variable = sr_site_occupier_{s.key} }} }} "
              f"add = sr_site_pers_levels_{s.key} }}" for s in SITES],
            "}",
            "# ... and those queued or on their way to its colonies (the + button's line).",
            "sr_mod_pers_pending = {", "\tvalue = 0"]
    for s in SITES:
        k = s.key
        types = _types_at(s, PERSONNEL_TYPES)
        out += [f"\tif = {{ limit = {{ has_variable = sr_mq_{t}_{k} }} add = var:sr_mq_{t}_{k} }}" for t in types]
        out += [f"\tif = {{ limit = {{ {held.format(k=k)} }}",
                *[f"\t\tif = {{ limit = {{ has_global_variable = sr_site_ship_{t}_{k} }} add = global_var:sr_site_ship_{t}_{k} }}"
                  for t in types],
                "\t}"]
    out.append("}")
    out += ["# The queue's head (sr_mq_1_site, sr_mq_1_type) costs this to build: a Habitat",
            "# (code 3) the world's sr_mod_hab_cost_<key>, every other module the base (colony",
            "# people design § 4.3).",
            "sr_mq_head_cost = {",
            "\tvalue = sr_module_points",
            "\tif = {",
            f"\t\tlimit = {{ has_variable = sr_mq_1_site has_variable = sr_mq_1_type var:sr_mq_1_type = {MODULE_CODES['hab']} }}"]
    for n, site in enumerate(SITES):
        out.append(f"\t\t{'if' if n == 0 else 'else_if'} = {{ limit = {{ var:sr_mq_1_site = {site.index} }} "
                   f"value = sr_mod_hab_cost_{site.key} }}")
    out += ["\t}", "}"]
    return out


class _Keyed:
    """A stand-in for a Site in the helpers that read only a world's key
    (level_value): its key the text given, a shaped body's argument."""
    def __init__(self, key: str):
        self.key = key


def _install_body(site: Site, a: dict[str, object]) -> list[str]:
    k = a["KEY"]
    keyed = _Keyed(k)
    out = ["\tif = {",
           "\t\tlimit = {",
           f"\t\t\thas_global_variable = sr_colony_{k}",
           "\t\t\t# A shipment landing at a blockaded or occupied world is lost (slice 6 design § 8).",
           f"\t\t\tNOT = {{ has_global_variable = sr_site_blockaded_{k} }}",
           f"\t\t\tNOT = {{ has_global_variable = sr_site_occupier_{k} }}",
           "\t\t}"]
    first = True
    for t in ("a", "b", *generic_types(site)):
        if t in ("a", "b"):
            cap, var = f" sr_site_spec_built_{k} < sr_mod_spec_budget", f"sr_site_lvl_{t}_{k}"
        else:
            cap, var = "", f"sr_site_{t}_{k}"
        if t == "terra":
            # No more than the world's cap built there, every holder's, and none on a
            # world already finished.
            w = a.get("WORLD", world_of(site))
            cap += f" sr_world_terra_levels_{w} < sr_world_terra_cap_{w} sr_world_terra_open_{w} = yes"
        out += ["\t\tif = {" if first else "\t\telse_if = {",
                f"\t\t\tlimit = {{ local_var:sr_ms_type_now = {MODULE_CODES[t]}{cap} }}",
                f"\t\t\tset_global_variable = {{ name = {var} value = {{ value = {level_value(t, keyed)} add = 1 }} }}",
                "\t\t\tset_local_variable = { name = sr_ms_installed value = 1 }",
                "\t\t}"]
        first = False
    out += ["\t\t# Contact, unless the shipper's Earth is blockaded (slice 6 design § 15: then",
            "\t\t# none of its colonies has contact).",
            "\t\tif = {",
            "\t\t\tlimit = { NOT = { sr_earth_blockaded = yes } }",
            f"\t\t\tset_global_variable = {{ name = sr_site_contact_{k} value = te_history_month_index }}",
            "\t\t}",
            "\t\t# Repairs come with it (slice 6 design § 7.3).",
            "\t\tif = {",
            f"\t\t\tlimit = {{ has_global_variable = sr_site_integrity_{k} }}",
            f"\t\t\tset_global_variable = {{ name = sr_site_integrity_{k} value = {{ value = global_var:sr_site_integrity_{k} "
            "add = sr_integrity_module_landing max = sr_integrity_full } }",
            "\t\t}",
            f"\t\t{sync_call(k)}", "\t}"]
    return out


# A world of Mars's or the Moon's terraforms its world; any other its own: its
# key, unless it is one of Mars's (WORLD).
INSTALL = Shaped(
    name=lambda s: f"sr_mod_install{module_shape(s)}",
    args=lambda s: {"KEY": s.key, **({"WORLD": world_of(s)} if module_shape(s) == "_terra" else {})},
    body=_install_body,
    head=lambda name: [f"# A module lands at the world KEY ({name}; local_var:sr_ms_type_now): installed for",
                       "# whoever holds the world, a specialization or Terraforming (on the world WORLD)",
                       "# while its cap has room, else lost (design § 6; every other module has no cap,",
                       "# colony people design § 4.1)."],
    do="install")


def _ai_boons(site: Site) -> list[str]:
    """The facilities a discovery at the world doubles that are always of use to the
    AI (AI_BOON_ALWAYS), in the table's order."""
    return [t for t in site_boons(site) if t in AI_BOON_ALWAYS]


def _ai_boon_args(site: Site) -> dict[str, object]:
    out: dict[str, object] = {}
    for n, t in enumerate(_ai_boons(site), start=1):
        out["BOON" if n == 1 else f"BOON{n}"] = t
        out["CODE" if n == 1 else f"CODE{n}"] = MODULE_CODES[t]
    return out


def _ai_plan_body(site: Site, args: dict[str, object]) -> list[str]:
    """The AI's one module for a colony with nothing queued or shipping (design
    § 10): a Habitat when it fills up, its specialization levels, then a
    facility (colony management design § 7.3), Terraforming among them where
    the world takes it. A Habitat only within its cap: the AI never pays the price
    past it; everything else only while its crews can run one more (colony people
    design § 9)."""
    k, i = args["KEY"], args["INDEX"]
    boon_args = [(args["BOON" if n == 1 else f"BOON{n}"], args["CODE" if n == 1 else f"CODE{n}"])
                 for n in range(1, len(_ai_boons(site)) + 1)]
    codes = {**{t: MODULE_CODES[t] for t in MODULE_CODES}, **{t: c for t, c in boon_args}}

    def queue(t: str) -> str:
        return f"sr_mod_queue = {{ KEY = {k} TYPE = {t} INDEX = {i} CODE = {codes[t]} }}"
    crew = f"sr_site_crews_{k} >= sr_site_levels_{k}"
    room = f"sr_mod_hab_used_{k} < sr_site_hab_cap_{k}"
    out = ["\tif = {",
           "\t\tlimit = {",
           f"\t\t\tglobal_var:sr_site_holder_{k} ?= this",
           f"\t\t\tNOT = {{ sr_mq_any_{k} = yes }}",
           f"\t\t\tNOT = {{ sr_site_shipping_{k} = yes }}",
           "\t\t}",
           "\t\tif = {",
           "\t\t\tlimit = {",
           f"\t\t\t\tsr_mod_can_queue_hab_{k} = yes",
           f"\t\t\t\t{room}",
           f"\t\t\t\tsr_site_fill_{k} >= 0.75",
           "\t\t\t}",
           f"\t\t\t{queue('hab')}",
           "\t\t}"]
    for first, second, option in (("a", "b", 1), ("b", "a", 2)):
        for slot in (first, second):
            out += ["\t\telse_if = {",
                    "\t\t\tlimit = {",
                    f"\t\t\t\thas_global_variable = sr_site_spec_{k}",
                    f"\t\t\t\tglobal_var:sr_site_spec_{k} = {option}",
                    f"\t\t\t\tsr_mod_can_queue_{slot}_{k} = yes",
                    f"\t\t\t\t{crew}",
                    "\t\t\t}",
                    f"\t\t\t{queue(slot)}",
                    "\t\t}"]
    # An Administration once autonomy reaches 25 and it is heading for 45 or more
    # (the owner, 2026-10-31, when the demand came down to 50), and only with twice
    # its authority cost to spare (colony people design § 9).
    # Terraforming (era 13 spec § 7.11) once the world's people fill half its room:
    # decades of work for room it will need.
    plan = (("admin", f"sr_site_autonomy_value_{k} >= sr_mod_ai_admin_autonomy"
                      f" sr_site_aut_pressure_{k} >= sr_mod_ai_admin_pressure"
                      " authority >= sr_mod_ai_admin_authority"),
            # A Mining Complex once the Extraplanetary Base room is full, queued levels
            # counted, as the resort's below (#1952). Built levels past the room never
            # happen by building: both of the base's build gates stop at the room.
            ("mine", "sr_ebase_queued_levels >= sr_ebase_room_total"),
            # An Off-World Resort once the Resort Colony room is full, queued levels
            # counted (#1948 design § 7): the AI and private investors stop at the room.
            ("resort", "sr_resort_queued_levels >= sr_resort_room_total"),
            ("terra", f"sr_site_fill_{k} >= sr_mod_ai_terra_fill"),
            ("bunker", "nd_is_armed = yes sr_mod_units_bunker < sr_mod_ai_bunker_max"),
            ("yard", "any_scope_building = { is_building_type = building_space_command }"),
            # A facility a discovery here doubles (DISCOVERY_BOONS; the owner,
            # 2026-11-25), when the world's record names it, before the Research
            # Station every colony falls back on: one that is always of use (the
            # mine, resort, Terraforming and Habitat boons work through the needs
            # above, and a Research Station boon through the fallback).
            *((t, f"sr_site_boon_{t}_{k} > 1") for t, _code in boon_args),
            ("lab", None))
    generic = generic_types(site)
    boons = {t for t, _code in boon_args}
    for t, why in plan:
        if t not in generic and t not in boons:
            continue
        out += ["\t\telse_if = {",
                "\t\t\tlimit = {",
                f"\t\t\t\tsr_mod_can_queue_{t}_{k} = yes",
                f"\t\t\t\t{crew}"]
        if why:
            out.append(f"\t\t\t\t{why}")
        out += ["\t\t\t}", f"\t\t\t{queue(t)}", "\t\t}"]
    out += ["\t}"]
    return out


AI_PLAN = Shaped(
    name=lambda s: f"sr_mod_ai_plan{module_shape(s)}{('', '_boon', '_boon2')[len(_ai_boons(s))]}",
    args=lambda s: {"KEY": s.key, "INDEX": s.index, **_ai_boon_args(s)},
    body=_ai_plan_body,
    head=lambda name: ["# The AI's one module for its colony KEY (index INDEX) with nothing queued or shipping",
                       f"# ({name}): a Habitat when it fills up, its specialization levels, then a facility,",
                       "# a facility a discovery there doubles (BOON, of module code CODE) before the",
                       "# Research Station every colony falls back on (design § 10; colony management",
                       "# design § 7.3; colony people design § 9)."])


def _queue_call(site: Site, t: str) -> str:
    return (f"sr_mod_queue = {{ KEY = {site.key} TYPE = {t} INDEX = {site.index} "
            f"CODE = {MODULE_CODES[t]} }}")


def mq_swap_call(n: int) -> str:
    """The queue's entries at places n - 1 and n change places (sr_mq_swap)."""
    return _call("sr_mq_swap", N=n, PREV=n - 1)


def mq_to_top_calls(n: int) -> str:
    """The queue's entry at place n moves to place 1, those at 1 to n - 1 down a
    place: the swaps at n, n - 1, ... 2 in turn."""
    return " ".join(mq_swap_call(m) for m in range(n, 1, -1))


def mq_remove_lines(n: int, tabs: str) -> list[str]:
    """The queue's entry at place n leaves; the ones behind it move up a place
    (sr_mq_pull, each place from n on), the last place emptied."""
    q = QUEUE_SLOTS
    return [*(f"{tabs}{_call('sr_mq_pull', TO=m, FROM=m + 1)}" for m in range(n, q)),
            f"{tabs}if = {{ limit = {{ has_variable = sr_mq_{q}_site }} remove_variable = sr_mq_{q}_site }}",
            f"{tabs}if = {{ limit = {{ has_variable = sr_mq_{q}_type }} remove_variable = sr_mq_{q}_type }}"]


def _queue_slot_copy(dst: object, src: object) -> list[str]:
    """Queue entry `src` moves to place `dst`; an empty `src` empties `dst`."""
    return ["\tif = {",
            f"\t\tlimit = {{ has_variable = sr_mq_{src}_site }}",
            f"\t\tset_variable = {{ name = sr_mq_{dst}_site value = var:sr_mq_{src}_site }}",
            f"\t\tset_variable = {{ name = sr_mq_{dst}_type value = var:sr_mq_{src}_type }}",
            "\t}",
            "\telse = {",
            f"\t\tif = {{ limit = {{ has_variable = sr_mq_{dst}_site }} remove_variable = sr_mq_{dst}_site }}",
            f"\t\tif = {{ limit = {{ has_variable = sr_mq_{dst}_type }} remove_variable = sr_mq_{dst}_type }}",
            "\t}"]


def render_module_queue() -> list[str]:
    """The national module queue (owner, 2026-10-25: first in first out). Country
    variables sr_mq_<n>_site (a world's index) and sr_mq_<n>_type (a module's code),
    n = 1 to QUEUE_SLOTS, filled from 1 without gaps. The per-world counts
    sr_mq_<type>_<key>, which the caps and the panel read, follow it."""
    q = QUEUE_SLOTS
    out = ["# ===== The module queue (first in first out) =====",
           f"# Places 1 to {q}: sr_mq_<n>_site (a world's index) and sr_mq_<n>_type (the module's",
           "# code: 1 the first specialization, 2 the second, 3 Habitat, 4 Defences, 5 Spaceport),",
           "# filled from place 1 without gaps. The per-world counts (sr_mq_<type>_<key>) follow",
           "# it: added to by sr_mod_queue, recounted after every removal and monthly.",
           "",
           "# A new entry (local_var:sr_mq_new_site, local_var:sr_mq_new_type) in the first free",
           "# place; the caller has checked one is free (sr_mq_has_room).",
           "sr_mq_append = {"]
    for n in range(1, q + 1):
        out += ["\tif = {" if n == 1 else "\telse_if = {",
                f"\t\tlimit = {{ NOT = {{ has_variable = sr_mq_{n}_site }} }}",
                f"\t\tset_variable = {{ name = sr_mq_{n}_site value = local_var:sr_mq_new_site }}",
                f"\t\tset_variable = {{ name = sr_mq_{n}_type value = local_var:sr_mq_new_type }}",
                "\t}"]
    out += ["}", "",
            "# The entry at place FROM moves to place TO, an empty FROM empties TO: an entry",
            "# leaving the queue, the ones behind it moving up a place (mq_remove_lines).",
            "sr_mq_pull = {", *_queue_slot_copy("$TO$", "$FROM$"), "}"]
    out += ["", "# The entries at places PREV and N, N - 1 (2 or later), change places (a queue line's",
            "# move-up button; mq_swap_call). A move leaves the per-world counts as they are. The",
            "# entry at place n moves to the top (alt-click) as the swaps at n, n - 1, ... 2 in turn",
            "# (mq_to_top_calls), the entries at 1 to n - 1 each down a place."]
    p, n = "$PREV$", "$N$"
    out += ["sr_mq_swap = {",
            "\tif = {",
            f"\t\tlimit = {{ has_variable = sr_mq_{p}_site has_variable = sr_mq_{n}_site }}",
            f"\t\tset_local_variable = {{ name = sr_mq_move_site value = var:sr_mq_{p}_site }}",
            f"\t\tset_local_variable = {{ name = sr_mq_move_type value = var:sr_mq_{p}_type }}",
            f"\t\tset_variable = {{ name = sr_mq_{p}_site value = var:sr_mq_{n}_site }}",
            f"\t\tset_variable = {{ name = sr_mq_{p}_type value = var:sr_mq_{n}_type }}",
            f"\t\tset_variable = {{ name = sr_mq_{n}_site value = local_var:sr_mq_move_site }}",
            f"\t\tset_variable = {{ name = sr_mq_{n}_type value = local_var:sr_mq_move_type }}",
            "\t}",
            "}"]
    out += ["",
            "# Every entry for the world INDEX leaves the queue (its row's clear button; the",
            "# unmirror, when the world leaves THIS), then the counts. The walk reads the world",
            "# from a local and not from $INDEX$, so the game reads it once and not once a world.",
            "sr_mq_drop_site = {",
            "\tset_local_variable = { name = sr_mq_drop_index value = $INDEX$ }",
            "\tsr_mq_drop_now = yes",
            "}",
            "# The entries for the world local_var:sr_mq_drop_index (sr_mq_drop_site's).",
            "sr_mq_drop_now = {",
            "\tset_local_variable = { name = sr_mq_passes value = 0 }",
            "\twhile = {",
            "\t\tlimit = {",
            f"\t\t\tlocal_var:sr_mq_passes < {q}",
            "\t\t\tOR = {"]
    out += [f"\t\t\t\tAND = {{ has_variable = sr_mq_{n}_site var:sr_mq_{n}_site = local_var:sr_mq_drop_index }}" for n in range(1, q + 1)]
    out += ["\t\t\t}", "\t\t}", "\t\tchange_local_variable = { name = sr_mq_passes add = 1 }"]
    for n in range(1, q + 1):
        out += ["\t\tif = {" if n == 1 else "\t\telse_if = {",
                f"\t\t\tlimit = {{ has_variable = sr_mq_{n}_site var:sr_mq_{n}_site = local_var:sr_mq_drop_index }}",
                *mq_remove_lines(n, "\t\t\t"),
                "\t\t}"]
    out += ["\t}", "\tsr_mq_recount = yes", "}", "",
            "# The per-world counts, rebuilt from the queue.",
            "sr_mq_recount = {"]
    for site in SITES:
        for t in module_types(site):
            var = f"sr_mq_{t}_{site.key}"
            out.append(f"\tif = {{ limit = {{ has_variable = {var} }} remove_variable = {var} }}")
    for n in range(1, q + 1):
        out += ["\tif = {",
                f"\t\tlimit = {{ has_variable = sr_mq_{n}_site has_variable = sr_mq_{n}_type }}",
                f"\t\tset_local_variable = {{ name = sr_mq_site_now value = var:sr_mq_{n}_site }}",
                f"\t\tset_local_variable = {{ name = sr_mq_type_now value = var:sr_mq_{n}_type }}",
                "\t\tsr_mq_count_by_index = yes",
                "\t}"]
    out += ["}", "sr_mq_count_by_index = {"]
    for n, site in enumerate(SITES):
        out += ["\tif = {" if n == 0 else "\telse_if = {",
                f"\t\tlimit = {{ local_var:sr_mq_site_now = {site.index} }}"]
        for m, t in enumerate(module_types(site)):
            out.append(f"\t\t{'if' if m == 0 else 'else_if'} = {{ limit = {{ local_var:sr_mq_type_now = {MODULE_CODES[t]} }} "
                       f"sr_mq_count_add = {{ VAR = sr_mq_{t}_{site.key} }} }}")
        out.append("\t}")
    out += ["}", "",
            "# Fabrication builds the queue's first entry (sr_mod_month has checked there is one",
            "# and the stock covers it). It leaves the queue first; an entry for a world THIS no",
            "# longer holds is dropped unbuilt. A lunar world's module takes no shipment slot",
            "# (sr_mod_fab_build_lunar, the owner, 2026-11-15).",
            "sr_mod_fab_head = {",
            "\tset_local_variable = { name = sr_mq_head_cost_now value = sr_mq_head_cost }",
            "\tset_local_variable = { name = sr_mq_head_site value = var:sr_mq_1_site }",
            "\tset_local_variable = { name = sr_mq_head_type value = var:sr_mq_1_type }",
            *mq_remove_lines(1, "\t")]
    for n, site in enumerate(SITES):
        k = site.key
        build = "sr_mod_fab_build_lunar" if site in LUNAR else "sr_mod_fab_build"
        out += ["\tif = {" if n == 0 else "\telse_if = {",
                f"\t\tlimit = {{ local_var:sr_mq_head_site = {site.index} global_var:sr_site_holder_{k} ?= this }}"]
        for m, t in enumerate(module_types(site)):
            # A Terraforming level for a world finished meanwhile is dropped unbuilt.
            extra = f" sr_world_terra_open_{world_of(site)} = yes" if t == "terra" else ""
            out.append(f"\t\t{'if' if m == 0 else 'else_if'} = {{ limit = {{ local_var:sr_mq_head_type = {MODULE_CODES[t]}{extra} }} "
                       f"{build} = {{ KEY = {k} TYPE = {t} CODE = {MODULE_CODES[t]} INDEX = {site.index} }} }}")
        out.append("\t}")
    out += ["\tsr_mq_recount = yes", "}", "",
            "# While the queue's first module can't be built (sr_mq_head_ready: its window is",
            "# more than sr_mod_build_lead_months off, every slot it needs is taken, or its Moon",
            "# colony is blockaded or occupied), the first one further down that can, and that",
            "# the stock can pay for, moves to the top, the entries it passes down a place, so",
            "# their order holds (the owner, 2026-11-23; for the Moon alone from 2026-11-15). An",
            "# unpaid one would hold a paid head back (review of #1847). Only while launches",
            "# aren't barred. From sr_mod_month, before each build.",
            "sr_mq_promote_ready = {",
            "\tif = {",
            "\t\tlimit = {",
            "\t\t\thas_variable = sr_mq_1_site",
            "\t\t\tNOT = { sr_mq_head_ready = yes }",
            "\t\t\tNOT = { sr_launches_barred = yes }",
            "\t\t}"]
    for n in range(2, q + 1):
        out += ["\t\tif = {" if n == 2 else "\t\telse_if = {",
                f"\t\t\tlimit = {{ {ready_test(f'var:sr_mq_{n}_site', f'var:sr_mq_{n}_type')} }}",
                f"\t\t\t{mq_to_top_calls(n)}",
                "\t\t}"]
    out += ["\t}", "}", "",
            "# Once the month's sr_mod_fab_per_month are built, or while launches are barred,",
            "# only modules built at an Orbital Yard on their world can still be (the owner,",
            "# 2026-11-24): while the queue's first module isn't one, the first one further",
            "# down that is, and that the stock can pay for, moves to the top as above.",
            "sr_mq_promote_yard = {",
            "\tif = {",
            "\t\tlimit = {",
            "\t\t\thas_variable = sr_mq_1_site",
            "\t\t\tNOT = { sr_mq_head_yard_ready = yes }",
            "\t\t}"]
    for n in range(2, q + 1):
        out += ["\t\tif = {" if n == 2 else "\t\telse_if = {",
                f"\t\t\tlimit = {{ {yard_ready_test(f'var:sr_mq_{n}_site', f'var:sr_mq_{n}_type')} }}",
                f"\t\t\t{mq_to_top_calls(n)}",
                "\t\t}"]
    out += ["\t}", "}"]
    return out


def render_module_effects() -> list[str]:
    out = ["# ===== Modules (slice 4 design §§ 5-7, 10) =====",
           "# Per world: a landing's install and the AI's plan; then the queue, first in first",
           "# out, and dispatchers by index. The shared parts (the month, the shipment slots,",
           "# the AI's review) are hand-written in sr_colony_module_effects.txt."]
    out += ["", "# Every site that takes Terraforming: its share of its world's works (KEY, WORLD)."]
    out += _terra_step()
    out += INSTALL.render() + AI_PLAN.render()
    out += [""] + render_module_queue()
    out += ["",
            "# A waiting shipment's world (local_var:sr_ms_site_now): local_var:sr_ms_go = 1 when it",
            "# can leave this month at no premium, with its landing month in local_var:sr_ms_arrive_now.",
            "sr_ms_departure_by_index = {"]
    for n, site in enumerate(SITES):
        out += ["\tif = {" if n == 0 else "\telse_if = {",
                f"\t\tlimit = {{ local_var:sr_ms_site_now = {site.index} sr_mod_departs_{site.key} = yes }}",
                "\t\tset_local_variable = { name = sr_ms_go value = 1 }",
                f"\t\tset_local_variable = {{ name = sr_ms_arrive_now value = sr_cf_arrival_{site.key} }}",
                "\t}"]
    out += ["}", "", "# A landing shipment's world (local_var:sr_ms_site_now, _type_now)."]
    out += _by_index("sr_ms_land_by_index", "local_var:sr_ms_site_now", INSTALL.call)
    out += ["", "# Every world's shipments on their way, cleared before the monthly rebuild",
            "# (sr_ms_global_after) and counted again from every country's slots.",
            "sr_ms_clear_counters = {"]
    for site in SITES:
        for t in module_types(site):
            var = f"sr_site_ship_{t}_{site.key}"
            out.append(f"\tif = {{ limit = {{ has_global_variable = {var} }} remove_global_variable = {var} }}")
    out += ["}", "sr_ms_count_by_index = {"]
    for n, site in enumerate(SITES):
        out += ["\tif = {" if n == 0 else "\telse_if = {",
                f"\t\tlimit = {{ local_var:sr_ms_site_now = {site.index} }}"]
        for m, t in enumerate(module_types(site)):
            out += [f"\t\t{'if' if m == 0 else 'else_if'} = {{ limit = {{ local_var:sr_ms_type_now = {MODULE_CODES[t]} }} "
                    f"sr_ms_count_add = {{ VAR = sr_site_ship_{t}_{site.key} }} }}"]
        out.append("\t}")
    out += ["}", "",
            "# The AI's review: one module for each colony it holds with nothing on the way.",
            "sr_mod_ai_plan_all = {"]
    out += [f"\t{AI_PLAN.call(s)}" for s in SITES]
    out += ["}", "",
            "# The module scripted GUI's world (scope:site) and type (scope:op: 1 the first",
            "# specialization, 2 the second, 3 Habitat, 4 Defences, 5 Spaceport, 6 on the facilities;",
            "# 0 clears the queue).",
            "sr_mod_queue_from_scope = {"]
    for n, site in enumerate(SITES):
        out += ["\tif = {" if n == 0 else "\telse_if = {", f"\t\tlimit = {{ scope:site = {site.index} }}"]
        for m, t in enumerate(("a", "b", *generic_types(site))):
            out.append(f"\t\t{'if' if m == 0 else 'else_if'} = {{ limit = {{ scope:op = {MODULE_CODES[t]} }} "
                       f"{_queue_call(site, t)} }}")
        out.append("\t}")
    out += ["}"]
    out += _by_index("sr_mod_clear_from_scope", "scope:site", "sr_mq_drop_site = {{ INDEX = {i} }}")
    out += ["", "# The queue scripted GUI's entry (scope:op, its place in the queue) is removed."]
    out += ["sr_mq_remove_from_scope = {"]
    for n in range(1, QUEUE_SLOTS + 1):
        out += ["\tif = {" if n == 1 else "\telse_if = {", f"\t\tlimit = {{ scope:op = {n} }}",
                *mq_remove_lines(n, "\t\t"), "\t}"]
    out += ["\tsr_mq_recount = yes", "}"]
    out += ["", "# The queue's move-up scripted GUI: the entry at place scope:op (2 or later) moves up",
            f"# one place; at place scope:op - {QUEUE_TOP_OP} (alt-click), to the top.",
            "sr_mq_move_up_from_scope = {"]
    for i, (op, effect) in enumerate([(n, mq_swap_call(n)) for n in range(2, QUEUE_SLOTS + 1)]
                                     + [(n + QUEUE_TOP_OP, mq_to_top_calls(n)) for n in range(2, QUEUE_SLOTS + 1)]):
        out += ["\tif = {" if i == 0 else "\telse_if = {", f"\t\tlimit = {{ scope:op = {op} }}",
                f"\t\t{effect}", "\t}"]
    out += ["}"]
    # The Extraplanetary Base's fill and its next level's place are gen_ebase.py's
    # (ground types design § 8); ebase_tiers() above stays the order by grade.
    out += render_resort_fill()
    out += ["# The room buildings' next-day hooks (#1951; ROOM_BUILDINGS)."]
    for i, b in enumerate(ROOM_BUILDINGS):
        out += [""] * bool(i) + render_room_hook(b)
    out += ["",
            "# Console (te_debug_space_race.4): every colony's modules, and its caps' use counting",
            "# our queue and every shipment.",
            "sr_mod_debug_log = {"]
    for site in SITES:
        k = site.key
        levels = " ".join(f"{t}=[SCOPE.ScriptValue('{level_value(t, site)}')|0]" for t in ("a", "b", *generic_types(site)))
        if terraformable(site):
            w = world_of(site)
            levels += (f" {w}_terraformed=[SCOPE.ScriptValue('sr_world_terra_done_value_{w}')|0]"
                       f"/{terra_full(w)} months")
        queue = (f"specializations [THIS.ScriptValue('sr_mod_spec_used_{k}')|0] of {SPEC_BUDGET}, "
                 f"Habitats [THIS.ScriptValue('sr_mod_hab_used_{k}')|0] of a cap of {site.slots}")
        out += ["\tif = {",
                f"\t\tlimit = {{ has_global_variable = sr_colony_{k} }}",
                f"\t\tdebug_log = \"TE_SR_MODULES {k}: {levels.replace('SCOPE.', 'THIS.')} "
                f"staffing=[THIS.ScriptValue('sr_site_staffing_{k}')|2] room=[THIS.ScriptValue('sr_site_room_{k}')|0]; "
                f"built, our queue and every shipment: {queue}\"",
                "\t}"]
    out += ["}", "",
            "# Console: one of each module our first colony's caps allow, queued.",
            "sr_mod_debug_queue_first = {"]
    for n, site in enumerate(SITES):
        k = site.key
        out += ["\tif = {" if n == 0 else "\telse_if = {",
                f"\t\tlimit = {{ global_var:sr_site_holder_{k} ?= this }}"]
        for t in ("a", "b", *generic_types(site)):
            out.append(f"\t\tif = {{ limit = {{ sr_mod_can_queue_{t}_{k} = yes }} {_queue_call(site, t)} }}")
        out.append("\t}")
    out += ["}", "",
            "# Console: ten years of terraforming at every colony of ours that takes it, at",
            "# this month's pace (era 13 spec § 7.11), then every colony's sync on those worlds,",
            "# after all the steps, so each sees its world's whole ten years.",
            "sr_terra_debug_advance = {"]
    terra = [s for s in SITES if terraformable(s)]
    for site in terra:
        k = site.key
        out.append(f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= this }} "
                   f"{terra_step_call(site, 120)} }}")
    for site in terra:
        k = site.key
        out.append(f"\tif = {{ limit = {{ has_global_variable = sr_colony_{k} }} {sync_call(k)} }}")
    out.append("}")
    return out


# ---------------------------------------------------------------------------
# The room buildings' shared pieces (#1951): one function a piece, called for
# each of ROOM_BUILDINGS
# ---------------------------------------------------------------------------

def _a(noun: str) -> str:
    return f"{'an' if noun[0] in 'AEIOU' else 'a'} {noun}"


def render_room_levels(b: RoomBuilding) -> list[str]:
    """The country's levels of the building, built, and built and queued."""
    t = b.building
    return [f"# Country scope. Its {b.name} levels, built, and built and queued. Each state's",
            "# building is the engine's b: lookup, which also finds one whose levels are all",
            "# queued, never a walk of the state's buildings: the building's can_build_private",
            "# reads the queued count, and the private investment pass reads that in every",
            "# state (scripting_best_practices.md § \"A Building's `possible` Runs in Every",
            "# State for Private Investment, Before `can_build_private`\").",
            f"sr_{b.key}_levels = {{",
            "\tvalue = 0",
            "\tevery_scope_state = {",
            f"\t\tlimit = {{ exists = b:{t} }}",
            f"\t\tadd = b:{t}.level",
            "\t}",
            "}",
            "",
            f"sr_{b.key}_queued_levels = {{",
            "\tvalue = 0",
            "\tevery_scope_state = { # REVIEWED 2026-11-22: investors must obey the room, so it stays in "
            "can_build_private; one b: lookup a state (the base's: 36 reads in a week of the 2024 USA)",
            f"\t\tlimit = {{ exists = b:{t} }}",
            f"\t\tadd = b:{t}.level_after_queued_constructions",
            "\t}",
            "}"]


def render_room_total(b: RoomBuilding) -> list[str]:
    """The country's room for the building, in levels: the room every country has,
    with its technology, and each colony that serves it (site_serves)."""
    out = [f"# Country scope: THIS's {b.name} room, in levels ({b.design}): {b.home},",
           f"# {b.home_room} with {b.home_tech}, and every colony that serves it.",
           f"sr_{b.key}_room_total = {{", "\tvalue = 0",
           f"\tif = {{ limit = {{ has_technology_researched = {b.home_tech} }} add = {b.home_room} }}"]
    out += [f"\tif = {{ limit = {{ {site_serves(s)} }} add = sr_site_{b.key}_room_{s.key} }}" for s in SITES]
    out.append("}")
    return out


def site_room_values(b: RoomBuilding, site: Site) -> list[str]:
    """A world's own room for the building: the table's, and its modules'. Any scope."""
    k = site.key
    return [f"# Its {b.name} room: the world's, and sr_mod_{b.facility}_room a staffed "
            f"{FACILITY[b.facility].name} level.",
            f"sr_site_{b.key}_room_{k} = {{",
            f"\tvalue = {getattr(site, b.site_room)}",
            f"\tadd = {{ value = {eff_value(site, b.facility)} multiply = sr_mod_{b.facility}_room floor = yes }}",
            "}"]


def render_room_gates(b: RoomBuilding) -> list[str]:
    """The building's can_build_government and can_build_private (extra_buildings.txt):
    an AI government and every private investor build within the room only."""
    return [f"# Country scope. One more {b.name} level, counting those queued, fits in the",
            "# country's room; always under races only, where the building is unlimited.",
            f"sr_{b.key}_has_room = {{",
            "\tOR = {",
            "\t\tNOT = { sr_colonies_contested_enabled = yes }",
            f"\t\tsr_{b.key}_queued_levels < sr_{b.key}_room_total",
            "\t}",
            "}",
            "",
            "# Country scope, the building's can_build_government: an AI government builds",
            "# within the room only; a player's builds past it, at the penalty.",
            f"sr_{b.key}_may_build_government = {{",
            "\tOR = {",
            "\t\tis_ai = no",
            "\t\tcustom_tooltip = {",
            f"\t\t\ttext = sr_{b.key}_room_full_tt",
            f"\t\t\tsr_{b.key}_has_room = yes",
            "\t\t}",
            "\t}",
            "}",
            "",
            "# Country scope, the building's can_build_private: no private investor builds",
            "# past the room, in anyone's country.",
            f"sr_{b.key}_may_build_private = {{",
            "\tcustom_tooltip = {",
            f"\t\ttext = sr_{b.key}_room_full_tt",
            f"\t\tsr_{b.key}_has_room = yes",
            "\t}",
            "}"]


def render_room_hook(b: RoomBuilding) -> list[str]:
    """The next day's refresh once a level finishes (extra_on_actions.txt's
    te_on_building_built and te_on_building_expanded call it on the owner)."""
    return [f"# Country scope, the owner of {_a(b.name)} just built or expanded",
            "# (te_on_building_built, te_on_building_expanded): the room's refresh the next",
            f"# day ({b.hook_event}), when the new level surely counts. One event a day",
            "# however many levels finish: each refresh removes and re-adds its modifier, and",
            "# whether a second same-day run's has_modifier sees the first's add is",
            "# unverified, so a batch must not run it twice. The marker lapses in two days if",
            "# the event never fires.",
            f"sr_{b.key}_hook_fire = {{",
            "\tif = {",
            f"\t\tlimit = {{ NOT = {{ has_variable = sr_{b.key}_hook_pending }} }}",
            f"\t\tset_variable = {{ name = sr_{b.key}_hook_pending value = yes days = 2 }}",
            f"\t\ttrigger_event = {{ id = {b.hook_event} days = 1 }}",
            "\t}",
            "}"]


def site_room_display(b: RoomBuilding, site: Site) -> str:
    """A world's room for the building, for its page and the Modules view."""
    return f"sr_disp_site_{b.key}_room_{site.key} = {{ value = sr_site_{b.key}_room_{site.key} }}"


def render_room_display(b: RoomBuilding) -> list[str]:
    """The overview's cell for the building (UI pass design § 8) and the Modules
    view's queued row: read by the GUI only."""
    k, m = b.key, b.measure
    return [f"# The overview's {b.name} cell (UI pass design § 8; {b.design}): our levels,",
            f"# our room for them, and the throughput the room gives them (percent, the average {m};",
            f"# negative past the room); levels queued and not yet built; the {m} the next level",
            "# would work at (the refresh's, queued levels counted); 1 once built and queued",
            "# levels pass the room; and 1 once the building is ours to build (its technology).",
            f"sr_disp_{k}_levels = {{",
            f"\tvalue = sr_{k}_levels",
            "}",
            "# The room is the stored one (var:sr_%s_room; #2080): the cells read it a dozen times" % k,
            "# a frame, and the live total walks every world. sr_sites_refresh_players stores it for a",
            "# player when a world changes hands or a blockade falls or lifts and at the end of the",
            "# worlds' month, and the building's refresh stores it for every country. The levels and",
            "# the queue stay live, and so do the build gates' room.",
            f"sr_disp_{k}_room = {{",
            "\tvalue = 0",
            f"\tif = {{ limit = {{ has_variable = sr_{k}_room }} value = var:sr_{k}_room }}",
            f"\telse = {{ value = sr_{k}_room_total }}",
            "}",
            f"sr_disp_{k}_{m} = {{",
            "\tvalue = 0",
            f"\tif = {{ limit = {{ has_variable = sr_{k}_{m} }} value = var:sr_{k}_{m} }}",
            "}",
            f"sr_disp_{k}_queued = {{",
            f"\tvalue = sr_{k}_queued_levels",
            f"\tsubtract = sr_{k}_levels",
            "\tmin = 0",
            "}",
            f"sr_disp_{k}_next_{m} = {{",
            "\tvalue = 0",
            f"\tif = {{ limit = {{ has_variable = sr_{k}_next_{m} }} value = var:sr_{k}_next_{m} }}",
            "\t# Live past all of the room, where the refresh's figure would lag a freshly",
            "\t# queued batch (or read 0 before any refresh has run).",
            f"\tif = {{ limit = {{ sr_{k}_queued_levels >= sr_disp_{k}_room }} value = {b.overflow} }}",
            "}",
            f"sr_disp_{k}_past = {{",
            "\tvalue = 0",
            f"\tif = {{ limit = {{ sr_{k}_queued_levels > sr_disp_{k}_room }} value = 1 }}",
            "}",
            "# The cell's word counts queued levels as well as built ones, as its red and",
            "# \"next at\" do: \"built +queued / room\" while levels are queued and the three",
            "# figures fit the cell's column (\"9999 +999 / 9999\" at the longest), and",
            "# otherwise their sum against the room (owner, 2026-11-04: \"0 / 75\" in red,",
            "# with more than 75 levels queued, hid the queue that made it red).",
            f"sr_disp_{k}_total = {{",
            f"\tvalue = sr_{k}_levels",
            f"\tadd = sr_disp_{k}_queued",
            "}",
            f"sr_disp_{k}_split = {{",
            "\tvalue = 0",
            "\tif = {",
            "\t\tlimit = {",
            f"\t\t\tsr_disp_{k}_queued > 0",
            f"\t\t\tsr_disp_{k}_queued < {SPLIT_QUEUED_UNDER}",
            f"\t\t\tsr_disp_{k}_levels < {SPLIT_FIGURE_UNDER}",
            f"\t\t\tsr_disp_{k}_room < {SPLIT_FIGURE_UNDER}",
            "\t\t}",
            "\t\tvalue = 1",
            "\t}",
            "}",
            f"sr_disp_{k}_shown = {{",
            "\tvalue = 0",
            f"\tif = {{ limit = {{ has_technology_researched = {b.tech} }} value = 1 }}",
            "}"]


def render_resort_fill() -> list[str]:
    """The Resort Colony room filled best draw first, and the draw the next level
    would work at (#1948 design § 6.3), over resort_tiers(). It began as the twin of
    the Extraplanetary Base's best-grade-first fill, which gen_ebase.py's month (the
    ground types design § 8) has since replaced."""
    def tier_parts(tier: Site | None) -> tuple[str, str, str, str]:
        if tier is None:
            return str(ORBIT_RESORT_ROOM), "0", "Earth orbit", f" has_technology_researched = {RESORT_TECH}"
        return f"sr_site_resort_room_{tier.key}", f"sr_site_resort_draw_{tier.key}", tier.name, f" {site_serves(tier)}"

    out = ["# Resort Colony room filled best draw first (#1948 design § 6.3): local_var:sr_rs_left",
           "# levels to place, local_var:sr_rs_sum the levels x draw so far (percent). The order",
           "# is the table's draws (resort_tiers()); a colony's Cultural Centers add to its draw",
           "# (sr_site_resort_draw_<key>; the owner, 2026-11-24) but don't move it up the order.",
           "sr_resort_fill = {"]
    for tier in resort_tiers():
        room, draw, name, held = tier_parts(tier)
        size = f"{ORBIT_RESORT_ROOM}" if tier is None else f"{tier.resort_room} and its Off-World Resorts'"
        at = "+0%" if tier is None else f"{tier.resort_draw:+d}% and its Cultural Centers'"
        out += [f"\t# {name}: room for {size} at {at}",
                "\tif = {",
                f"\t\tlimit = {{ local_var:sr_rs_left > 0{held} }}",
                f"\t\tset_local_variable = {{ name = sr_rs_take value = {{ value = local_var:sr_rs_left max = {room} }} }}"]
        if tier is not None:
            out.append("\t\tset_local_variable = { name = sr_rs_sum value = { value = local_var:sr_rs_take "
                       f"multiply = {draw} add = local_var:sr_rs_sum }} }}")
        out += ["\t\tchange_local_variable = { name = sr_rs_left subtract = local_var:sr_rs_take }", "\t}"]
    out += ["\t# Past all of it",
            "\tif = {",
            "\t\tlimit = { local_var:sr_rs_left > 0 }",
            "\t\tset_local_variable = { name = sr_rs_sum value = { value = local_var:sr_rs_left "
            f"multiply = {RESORT_OVERFLOW_DRAW} add = local_var:sr_rs_sum }} }}",
            "\t}",
            "}", "",
            "# The draw the next Resort Colony level would work at (#1948 design § 6.3): built",
            "# and queued levels fill the room best draw first, as sr_resort_fill does; the first",
            f"# room left unfilled is where the next one goes, past all of it {RESORT_OVERFLOW_DRAW}%.",
            "# Into var:sr_resort_next_draw, from sr_resort_refresh.",
            "sr_resort_next_fill = {",
            "\tset_local_variable = { name = sr_rs_next_left value = sr_resort_queued_levels }",
            "\tset_local_variable = { name = sr_rs_next_found value = 0 }",
            f"\tset_variable = {{ name = sr_resort_next_draw value = {RESORT_OVERFLOW_DRAW} }}"]
    for tier in resort_tiers():
        room, draw, name, held = tier_parts(tier)
        out += [f"\t# {name} at {'+0%' if tier is None else draw}",
                "\tif = {",
                f"\t\tlimit = {{ local_var:sr_rs_next_found = 0{held} }}",
                "\t\tif = {",
                f"\t\t\tlimit = {{ local_var:sr_rs_next_left >= {room} }}",
                f"\t\t\tchange_local_variable = {{ name = sr_rs_next_left subtract = {room} }}",
                "\t\t}",
                "\t\telse = {",
                f"\t\t\tset_variable = {{ name = sr_resort_next_draw value = {draw} }}",
                "\t\t\tset_local_variable = { name = sr_rs_next_found value = 1 }",
                "\t\t}",
                "\t}"]
    out += ["}", ""]
    return out


def render_module_triggers() -> list[str]:
    out = ["# ===== Modules (slice 4 design §§ 2, 5-6) =====",
           "# Per world, country scope:",
           "#   sr_mq_any_<key>               THIS has a module of it queued",
           "#   sr_mod_can_queue_<type>_<key> THIS may queue one more: it holds the world and the",
           "#                                 queue has a free place; a specialization while the",
           "#                                 budget has room counting queue and shipments and the",
           "#                                 founding choice is made; a Habitat only while the",
           "#                                 module stock can hold its price (the owner, 2026-11-15;",
           "#                                 colony people design § 4.3), or it could never be built",
           "#   sr_mod_departs_<key>          a module can leave for it this month at no premium",
           "# Any scope: sr_site_shipping_<key>, a module is on its way there."]
    for site in SITES:
        k = site.key
        out += [f"sr_mq_any_{k} = {{", "\tOR = {"]
        out += [f"\t\thas_variable = sr_mq_{t}_{k}" for t in module_types(site)]
        out += ["\t}", "}"]
        for slot in ("a", "b"):
            out += [f"sr_mod_can_queue_{slot}_{k} = {{",
                    f"\tglobal_var:sr_site_holder_{k} ?= this",
                    "\tsr_mq_has_room = yes",
                    f"\thas_global_variable = sr_site_spec_{k}",
                    f"\tsr_mod_spec_used_{k} < sr_mod_spec_budget",
                    "}"]
        for t in generic_types(site):
            out += [f"sr_mod_can_queue_{t}_{k} = {{",
                    f"\tglobal_var:sr_site_holder_{k} ?= this",
                    "\tsr_mq_has_room = yes"]
            if t == "hab":
                out.append(f"\tsr_mod_next_hab_cost_{k} <= sr_mod_fab_stock_cap")
            if t == "resort":
                # The Off-World Resort is room for Resort Colony levels (#1948 design § 7),
                # so it waits for the building's technology.
                out.append(f"\thas_technology_researched = {RESORT_TECH}")
            if t == "terra":
                # Terraforming (era 13 spec § 7.11): the technology's marker, fewer than
                # the world's cap at once, every holder's there, and only while the world
                # is unfinished.
                w = world_of(site)
                out += [f"\tmodifier:{TERRA_MARKER} = yes",
                        f"\tsr_world_terra_used_{w} < sr_world_terra_cap_{w}",
                        f"\tsr_world_terra_open_{w} = yes"]
            out.append("}")
        if terraformable(site) and site is world_sites(world_of(site))[0]:
            w = world_of(site)
            out += [f"# {world_name(w)} has terraforming still to do (any scope).",
                    f"sr_world_terra_open_{w} = {{ sr_world_terra_done_value_{w} < sr_world_terra_full_{w} }}"]
        if "yard" in generic_types(site):
            out += [f"# A module for {site.name} is built at an Orbital Yard in its place (yard_builds_test).",
                    f"sr_site_yard_builds_{k} = {{ {yard_builds_test(site)} }}"]
        if site.body:
            out.append(f"sr_mod_departs_{k} = {{ sr_mod_departs = {{ BODY = {site.body} }} }}")
        else:
            out.append(f"sr_mod_departs_{k} = {{ always = yes }}")
        out += [f"sr_site_shipping_{k} = {{", "\tOR = {"]
        out += [f"\t\thas_global_variable = sr_site_ship_{t}_{k}" for t in module_types(site)]
        out += ["\t}", "}"]
    out += ["", f"# THIS's module queue has a free place (of {QUEUE_SLOTS}).",
            f"sr_mq_has_room = {{ NOT = {{ has_variable = sr_mq_{QUEUE_SLOTS}_site }} }}",
            "", "# The queue's first module can be built now (ready_test; sr_mod_month's build loop):",
            "# one built at an Orbital Yard in its place or a lunar world's needs no slot, any",
            "# other a free one and, for a world with launch windows, its window open or at most",
            "# sr_mod_build_lead_months off (the owner, 2026-11-23). Never while launches are",
            "# barred: the loop asks sr_mq_head_yard_ready on its own for that.",
            f"sr_mq_head_ready = {{ NOT = {{ sr_launches_barred = yes }} {ready_test('var:sr_mq_1_site')} }}",
            "", "# The queue's first module is built at an Orbital Yard in its place (the owner,",
            "# 2026-11-24): no slot, window or launch, and not one of the month's",
            "# sr_mod_fab_per_month, so sr_mod_month builds it while launches are barred too.",
            f"sr_mq_head_yard_ready = {{ {yard_ready_test('var:sr_mq_1_site')} }}",
            "", "# The queue's first module is for a lunar world blockaded or occupied, where it would",
            "# be lost on landing, so it waits in the queue (the Next Module row's On Hold).",
            "sr_mq_head_lunar_closed = { OR = { " + " ".join(
                f"AND = {{ var:sr_mq_1_site ?= {s.index} OR = {{ has_global_variable = sr_site_blockaded_{s.key} "
                f"has_global_variable = sr_site_occupier_{s.key} }} }}" for s in LUNAR) + " } }",
            "", "# A module for a lunar world neither blockaded nor occupied waits further down the",
            "# queue (the Shipments Full hover's Moon note).",
            "sr_mq_lunar_behind = {", "\tOR = {",
            *[f"\t\t{lunar_open_test(f'var:sr_mq_{n}_site')}" for n in range(2, QUEUE_SLOTS + 1)],
            "\t}", "}",
            "", "# The queue scripted GUI's place (scope:op) holds an entry.",
            "sr_mq_scope_place_filled = {", "\tOR = {",
            *[f"\t\tAND = {{ scope:op = {n} has_variable = sr_mq_{n}_site }}" for n in range(1, QUEUE_SLOTS + 1)],
            "\t}", "}",
            "", f"# The move-up scripted GUI's place (scope:op, or scope:op - {QUEUE_TOP_OP} to the top) holds an",
            "# entry and is 2 or later.",
            "sr_mq_scope_place_movable = {", "\tOR = {",
            *[f"\t\tAND = {{ scope:op = {n} has_variable = sr_mq_{n}_site }}" for n in range(2, QUEUE_SLOTS + 1)],
            *[f"\t\tAND = {{ scope:op = {n + QUEUE_TOP_OP} has_variable = sr_mq_{n}_site }}"
              for n in range(2, QUEUE_SLOTS + 1)],
            "\t}", "}",
            "", "# THIS has a module queued at any world (the AI's method).",
            "sr_mq_any = {", "\tOR = {"]
    out += [f"\t\tsr_mq_any_{s.key} = yes" for s in SITES]
    out += ["\t}", "}",
            "", "# The module scripted GUI's world and type (scope:site, scope:op) may be queued.",
            "sr_mod_scope_can_queue = {", "\tOR = {"]
    for site in SITES:
        for t in ("a", "b", *generic_types(site)):
            out.append(f"\t\tAND = {{ scope:site = {site.index} scope:op = {MODULE_CODES[t]} sr_mod_can_queue_{t}_{site.key} = yes }}")
    out += ["\t}", "}",
            "# sr_mod_can_queue_<type>_<key>'s conditions one by one, for the scripted GUI's",
            "# is_valid, which gives each its own line (a tick or a cross); with",
            "# sr_cf_scope_site_held and sr_mq_has_room they are the whole of it.",
            "# The world's founding specialization is chosen.",
            "sr_mod_scope_spec_chosen = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} has_global_variable = sr_site_spec_{s.key} }}" for s in SITES]
    out += ["\t}", "}",
            "# Its two specializations have a level left between them, counting queue and shipments.",
            "sr_mod_scope_spec_room = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} sr_mod_spec_used_{s.key} < sr_mod_spec_budget }}" for s in SITES]
    out += ["\t}", "}",
            "# Its people can crew one more module level, counting the crewed modules queued and",
            "# on their way (colony people design § 10: the + button's line; the final review of #1958).",
            "sr_mod_scope_crew_spare = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} sr_site_crews_{s.key} >= sr_mod_crewed_pending_{s.key} }}" for s in SITES]
    out += ["\t}", "}",
            "# Its Habitats are at or past its cap, so the next one costs more (colony people design § 4.3).",
            "sr_mod_scope_past_hab_cap = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} sr_mod_hab_used_{s.key} >= sr_site_hab_cap_{s.key} }}" for s in SITES]
    out += ["\t}", "}",
            "# ... and its next Habitat costs no more than the module stock can hold (the owner, 2026-11-15).",
            "sr_mod_scope_hab_price_fits = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} sr_mod_next_hab_cost_{s.key} <= sr_mod_fab_stock_cap }}" for s in SITES]
    out += ["\t}", "}",
            "# ... has a queue to clear.",
            "sr_mod_scope_has_queue = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} sr_mq_any_{s.key} = yes }}" for s in SITES]
    out += ["\t}", "}"]
    terra = [s for s in SITES if terraformable(s)]
    out += ["# Terraforming (era 13 spec § 7.11; only the worlds that take it have its button):",
            "# the world has fewer than its cap of it (sr_world_terra_cap_<world>), every holder's",
            "# built, queued and on its way,",
            "sr_mod_scope_terra_room = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} sr_world_terra_used_{world_of(s)} < sr_world_terra_cap_{world_of(s)} }}"
            for s in terra]
    out += ["\t}", "}",
            "# ... and has terraforming still to do.",
            "sr_mod_scope_terra_open = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} sr_world_terra_open_{world_of(s)} = yes }}" for s in terra]
    out += ["\t}", "}"]
    return out


# ---------------------------------------------------------------------------
# Dismantling (owner, 2026-10-31): a module level taken down, one at a time
# ---------------------------------------------------------------------------
# The holder takes down one module type at a world at a time, over
# sr_mod_dismantle_months months (sr_colony_module_values.txt), so a colony
# can't be stripped bare the moment someone moves on it. An order takes down
# MD_STEPS' levels by the click (the owner, 2026-12-04: "more than one module of
# a type per colony at a time"), all together when the months run out. The order
# is the holder's (country variables sr_md_type_<key>, the module's code,
# sr_md_count_<key>, the levels, and sr_md_left_<key>, the months still to go):
# the world leaving the holder, or
# its occupation, ends it (sr_site_unmirror, and the month's check), and a
# blockade holds it where it is. A founding specialization keeps its first
# level (the outpost itself, which no module built); a Habitat can't come down
# while its people need its room, and while one does the colony takes in no
# more people than the room it will have (sr_site_room_held_<key>).

# The dismantle button's click_modifiers (the owner's stepper rule: a click 1,
# Shift 10, Ctrl 100), each clamped to the levels that can come down.
MD_STEPS = (("ondefault", 1), ("onshift", 10), ("onctrl", 100))


def md_floor(t: str, site: Site) -> str:
    """The level a dismantle stops at: a specialization's founding level, else 0."""
    return f"sr_md_floor_{t}_{site.key}" if t in ("a", "b") else "0"


def md_level_var(t: str, site: Site) -> str:
    k = site.key
    return f"sr_site_lvl_{t}_{k}" if t in ("a", "b") else f"sr_site_{t}_{k}"


def render_dismantle_values() -> list[str]:
    out = ["# ===== Dismantling (owner, 2026-10-31) =====",
           "# Per world, any scope:",
           "#   sr_md_floor_<a|b>_<key>      1 for the founding specialization, else 0: a",
           "#                                dismantle never takes the outpost's own level",
           "#   sr_md_count_value_<key>      the levels its holder's order takes down: 1 with",
           "#                                no order (what the button's first click asks)",
           "#   sr_md_room_less_hab_<key>    its room with that many Habitats fewer",
           "#   sr_site_room_held_<key>      its room, less a Habitat's share while its holder",
           "#                                takes one down: what growth and settlers fill"]
    for site in SITES:
        k = site.key
        for slot, option in (("a", 1), ("b", 2)):
            out.append(f"sr_md_floor_{slot}_{k} = {{ value = 0 if = {{ limit = {{ has_global_variable = sr_site_spec_{k} "
                       f"global_var:sr_site_spec_{k} = {option} }} value = 1 }} }}")
        out += [f"sr_md_count_value_{k} = {{",
                "\tvalue = 1",
                f"\tglobal_var:sr_site_holder_{k} ?= {{ if = {{ limit = {{ has_variable = sr_md_count_{k} }} "
                f"add = var:sr_md_count_{k} subtract = 1 }} }}",
                "}",
                f"sr_md_room_less_hab_{k} = {{",
                f"\tvalue = sr_site_hab_value_{k}",
                f"\tsubtract = sr_md_count_value_{k}",
                "\tmin = 0",
                f"\tmultiply = {hab_share_eff(site)}",
                "\tadd = 1",
                *_terra_room_line(site),
                f"\tmultiply = sr_site_base_room_{k}",
                "}",
                f"sr_site_room_held_{k} = {{",
                f"\tvalue = sr_site_room_{k}",
                f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= {{ has_variable = sr_md_type_{k} "
                f"var:sr_md_type_{k} = {MODULE_CODES['hab']} }} }} value = sr_md_room_less_hab_{k} }}",
                "}"]
    return out


def _md_world(shape: str, types: tuple[str, ...]) -> list[str]:
    """A world's dismantling, one parameterized effect (KEY) a module set
    (MODULE_SHAPES): the month's work and the level's removal. The month names
    the set's removal, so it is one a set too."""
    k, site = KEY_ARG, _KeyArg()
    types = ("a", "b", *types)
    out = ["# The world KEY's month's work, country scope (the holder's). Ended when the",
           "# world is no longer ours or is occupied; held while it is blockaded.",
           f"sr_md_month_at{shape} = {{",
           "\tif = {",
           f"\t\tlimit = {{ has_variable = sr_md_type_{k} }}",
           "\t\tif = {",
           "\t\t\tlimit = {",
           "\t\t\t\tOR = {",
           f"\t\t\t\t\tNOT = {{ global_var:sr_site_holder_{k} ?= this }}",
           f"\t\t\t\t\thas_global_variable = sr_site_occupier_{k}",
           "\t\t\t\t}",
           "\t\t\t}",
           f"\t\t\t{md_clear_call(k)}",
           "\t\t}",
           "\t\telse_if = {",
           f"\t\t\tlimit = {{ NOT = {{ has_global_variable = sr_site_blockaded_{k} }} }}",
           f"\t\t\tif = {{ limit = {{ NOT = {{ has_variable = sr_md_left_{k} }} }} set_variable = {{ name = sr_md_left_{k} value = 1 }} }}",
           f"\t\t\tchange_variable = {{ name = sr_md_left_{k} subtract = 1 }}",
           "\t\t\tif = {",
           f"\t\t\t\tlimit = {{ var:sr_md_left_{k} <= 0 }}",
           f"\t\t\t\t{_call(f'sr_md_finish{shape}', KEY=k)}",
           "\t\t\t}",
           "\t\t}",
           "\t}",
           "}",
           "# The order's levels of its type come down (never below its floor), then the",
           "# record is cleared and the world's modifiers follow (the sync).",
           f"sr_md_finish{shape} = {{",
           "\tset_variable = { name = sr_md_last_type value = 0 }"]
    for n, t in enumerate(types):
        out += ["\tif = {" if n == 0 else "\telse_if = {",
                f"\t\tlimit = {{ var:sr_md_type_{k} = {MODULE_CODES[t]} {level_value(t, site)} > {md_floor(t, site)} }}",
                f"\t\tset_global_variable = {{ name = {md_level_var(t, site)} value = {{ value = {level_value(t, site)} "
                f"subtract = sr_md_count_value_{k} min = {md_floor(t, site)} }} }}",
                f"\t\tset_variable = {{ name = sr_md_last_type value = {MODULE_CODES[t]} }}",
                "\t}"]
    out += [f"\t{md_clear_call(k)}",
            f"\t{sync_call(k)}",
            f"\tdebug_log = \"TE_SR_MODULES {k}: module levels of type [THIS.Var('sr_md_last_type').GetValue|0] "
            "dismantled country=[THIS.GetCountry.GetTagName]\"",
            "}"]
    # The order's levels, clamped when it is given: no more than stand above the
    # floor, and for a Habitat no more than leave its people room; at least one.
    out += ["# The order just given at KEY (sr_md_start): its levels clamped to those that",
            "# can come down, a Habitat's to those its people can spare.",
            f"sr_md_clamp{shape} = {{",
            # A button's tooltip walks this with nothing set (the walk writes
            # nothing), so every read sits behind the record's own guard.
            "\t# Behind the guard, the button's tooltip walk reads no unset variable.",
            "\tif = {",
            f"\t\tlimit = {{ has_variable = sr_md_type_{k} has_variable = sr_md_count_{k} }}"]
    body = []
    for n, t in enumerate(types):
        above = f"{{ value = {level_value(t, site)} subtract = {md_floor(t, site)} }}"
        body += ["\tif = {" if n == 0 else "\telse_if = {",
                 f"\t\tlimit = {{ var:sr_md_type_{k} = {MODULE_CODES[t]} var:sr_md_count_{k} > {above} }}",
                 f"\t\tset_variable = {{ name = sr_md_count_{k} value = {above} }}",
                 "\t}"]
    body += ["\tif = {",
             f"\t\tlimit = {{ var:sr_md_type_{k} = {MODULE_CODES['hab']} }}",
             "\t\twhile = {",
             f"\t\t\tlimit = {{ var:sr_md_count_{k} > 1 sr_site_pop_value_{k} > sr_md_room_less_hab_{k} }}",
             f"\t\t\tchange_variable = {{ name = sr_md_count_{k} subtract = 1 }}",
             "\t\t}",
             "\t}",
             f"\tif = {{ limit = {{ var:sr_md_count_{k} < 1 }} set_variable = {{ name = sr_md_count_{k} value = 1 }} }}"]
    out += ["\t" + line for line in body]
    out += ["\t}", "}"]
    return out


def _md_clear() -> list[str]:
    k = KEY_ARG
    return ["# The world KEY's dismantling record ends (also from the unmirror).",
            "sr_md_clear = {",
            f"\tif = {{ limit = {{ has_variable = sr_md_type_{k} }} remove_variable = sr_md_type_{k} }}",
            f"\tif = {{ limit = {{ has_variable = sr_md_left_{k} }} remove_variable = sr_md_left_{k} }}",
            f"\tif = {{ limit = {{ has_variable = sr_md_count_{k} }} remove_variable = sr_md_count_{k} }}",
            "}"]


def render_dismantle_effects() -> list[str]:
    out = ["# ===== Dismantling (owner, 2026-10-31) =====",
           "# A world's month's work (sr_md_month_at, KEY), the level's removal (sr_md_finish)",
           "# and the record's end (sr_md_clear; also from the unmirror), the first two one",
           "# for each set of module types a world takes (MODULE_SHAPES: _terra with",
           "# Terraforming, _lunar a lunar world's, no Spaceport). The scripted GUI's",
           "# dispatchers follow."]
    for types, shape in MODULE_SHAPES.items():
        out += [""] + _md_world(shape, types)
    out += [""] + _md_clear()
    out += ["", "# Country scope, from sr_mod_month: every world's dismantle, a month on.",
            "sr_md_month = {"]
    out += [f"\t{md_month_call(s)}" for s in SITES]
    out += ["}", "",
            "# The dismantle scripted GUI's world and type (scope:site, scope:op, the module's",
            "# code): the order is given (sr_md_start, sr_colony_module_effects.txt).",
            "sr_md_start_from_scope = {"]
    for n, site in enumerate(SITES):
        out += ["\tif = {" if n == 0 else "\telse_if = {", f"\t\tlimit = {{ scope:site = {site.index} }}"]
        for m, t in enumerate(("a", "b", *generic_types(site))):
            out.append(f"\t\t{'if' if m == 0 else 'else_if'} = {{ limit = {{ scope:op = {MODULE_CODES[t]} }} "
                       f"sr_md_start = {{ KEY = {site.key} CODE = {MODULE_CODES[t]} }} "
                       f"{_call(f'sr_md_clamp{module_shape(site)}', KEY=site.key)} }}")
        out.append("\t}")
    out += ["}"]
    out += _by_index("sr_md_cancel_from_scope", "scope:site", lambda s: md_clear_call(s.key))
    out += ["", "# Console (te_debug_space_race.4): every dismantle of ours finishes now.",
            "sr_md_debug_finish_all = {"]
    out += [f"\tif = {{ limit = {{ has_variable = sr_md_type_{s.key} }} {md_finish_call(s)} }}" for s in SITES]
    out += ["}"]
    return out


def render_dismantle_triggers() -> list[str]:
    out = ["# ===== Dismantling (owner, 2026-10-31) =====",
           "# The dismantle scripted GUI's conditions, one by one (scope:site, scope:op the",
           "# module's code), each its own line in its is_valid; country scope.",
           "# The world is not occupied.",
           "sr_md_scope_not_occupied = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} NOT = {{ has_global_variable = sr_site_occupier_{s.key} }} }}"
            for s in SITES]
    out += ["\t}", "}",
            "# Nothing is being dismantled there.",
            "sr_md_scope_idle = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} NOT = {{ has_variable = sr_md_type_{s.key} }} }}" for s in SITES]
    out += ["\t}", "}",
            "# The type is the one being dismantled there (the button stops it).",
            "sr_md_scope_is_this = {", "\tOR = {"]
    for site in SITES:
        for t in ("a", "b", *generic_types(site)):
            out.append(f"\t\tAND = {{ scope:site = {site.index} scope:op = {MODULE_CODES[t]} "
                       f"has_variable = sr_md_type_{site.key} var:sr_md_type_{site.key} = {MODULE_CODES[t]} }}")
    out += ["\t}", "}",
            "# It has a level of the type above its floor (a founding specialization's first",
            "# level is the outpost's own).",
            "sr_md_scope_above_floor = {", "\tOR = {"]
    for site in SITES:
        for t in ("a", "b", *generic_types(site)):
            out.append(f"\t\tAND = {{ scope:site = {site.index} scope:op = {MODULE_CODES[t]} "
                       f"{level_value(t, site)} > {md_floor(t, site)} }}")
    out += ["\t}", "}",
            "# Its people would fit in the room left (only a Habitat's dismantle asks).",
            "sr_md_scope_room_kept = {", "\tOR = {",
            f"\t\tNOT = {{ scope:op = {MODULE_CODES['hab']} }}"]
    out += [f"\t\tAND = {{ scope:site = {s.index} sr_site_pop_value_{s.key} <= sr_md_room_less_hab_{s.key} }}"
            for s in SITES]
    out += ["\t}", "}"]
    return out


def render_dismantle_display() -> list[str]:
    out = ["", "# Dismantling (owner, 2026-10-31), country scope: sr_disp_md_<type>_<key> 1 while",
           "# we take levels of the type down there; sr_disp_md_left_<key> the months to go;",
           "# sr_disp_md_count_<key> the levels (the owner, 2026-12-04)."]
    for site in SITES:
        k = site.key
        for t in ("a", "b", *generic_types(site)):
            out.append(f"sr_disp_md_{t}_{k} = {{ value = 0 if = {{ limit = {{ has_variable = sr_md_type_{k} "
                       f"var:sr_md_type_{k} = {MODULE_CODES[t]} }} value = 1 }} }}")
        out += _opt_var(f"sr_disp_md_left_{k}", f"sr_md_left_{k}", global_=False)
        out.append(f"sr_disp_md_count_{k} = {{ value = 0 if = {{ limit = {{ has_variable = sr_md_type_{k} }} "
                   f"value = sr_md_count_value_{k} }} }}")
    return out


# ---------------------------------------------------------------------------
# Autonomy, free colonies, abandonment, covert hooks, colony life (slice 5 design)
# ---------------------------------------------------------------------------

# The helpers a by-index or by-scope dispatcher reaches, as sr_site_<do>_at =
# { KEY = <key> } (hand-written in sr_colony_autonomy_effects.txt). Each names
# $KEY$, so every one takes the dispatcher's one argument (script_argument_audit).
SITE_ACTIONS = ("aut_add", "charter", "revoke", "garrison", "let_go", "abandon_home", "abandon_free",
                "rejoin", "decline", "breach", "toggle_supply", "focus_step", "debug_aut",
                "debug_integrity", "debug_occupy")


def slice5_vars(site: Site, k: str | None = None) -> list[str]:
    """The world's slice 5 globals, cleared by a release (design § 1). `k` as in
    module_vars."""
    k = site.key if k is None else k
    return [f"sr_site_free_{k}", f"sr_site_autonomy_{k}", f"sr_site_charter_{k}", f"sr_site_garrison_{k}",
            f"sr_site_aut_asked_{k}", f"sr_site_contact_{k}", f"sr_site_suppliers_{k}", f"sr_site_born_{k}",
            f"sr_site_petition_{k}", f"sr_site_self_{k}", f"sr_site_resisting_{k}"]


def economy_vars(k: str) -> list[str]:
    """The colony economy's globals at the world `k`, cleared by a release (solar
    expansion design § A). A cession keeps them; freedom clears the focus alone."""
    return [f"sr_site_ind_{k}", f"sr_site_native_{k}", f"sr_site_econ_pop_{k}", f"sr_site_focus_{k}"]


def slice6_vars(site: Site, k: str | None = None) -> list[str]:
    """The world's slice 6 globals (fleets design §§ 7-9, 12), cleared by a release.
    Not a lunar world's interdiction, which nothing sets (lunar colonization
    § 8.3): a read of it is logged as never set at load (#1243). `k` as in
    module_vars."""
    k = site.key if k is None else k
    return [f"sr_site_marines_{k}", f"sr_site_garrison_due_{k}", f"sr_site_integrity_{k}", f"sr_site_occupier_{k}",
            f"sr_site_blockaded_{k}", f"sr_site_bombard_{k}", f"sr_site_under_assault_{k}",
            *([] if site in LUNAR else [f"sr_site_interdicted_{k}"])]


def site_serves(site: Site) -> str:
    """THIS holds the world and it serves THIS: not occupied, not blockaded
    (slice 6 design § 8: settlers, base room and shipments stop)."""
    k = site.key
    return (f"global_var:sr_site_holder_{k} ?= this NOT = {{ has_global_variable = sr_site_blockaded_{k} }} "
            f"NOT = {{ has_global_variable = sr_site_occupier_{k} }}")


def _set_free_body(site: Site, a: dict[str, object]) -> list[str]:
    k = a["KEY"]
    return [
        f"\tset_global_variable = {{ name = sr_site_free_{k} value = yes }}",
        f"\tif = {{ limit = {{ has_global_variable = sr_site_holder_{k} }} remove_global_variable = sr_site_holder_{k} }}",
        f"\t{sync_call(k)}",
        *[f"\tif = {{ limit = {{ has_global_variable = {v} }} remove_global_variable = {v} }}"
          for v in (f"sr_site_autonomy_{k}", f"sr_site_charter_{k}", f"sr_site_garrison_{k}", f"sr_site_aut_asked_{k}",
                    f"sr_site_self_{k}", f"sr_site_resisting_{k}", f"sr_site_focus_{k}", *slice6_vars(site, k))],
        "\tsr_sites_refresh_players = yes",
        f'\tdebug_log = "TE_SR_SITES {k} is a free colony"',
    ]


def _rejoin_body(site: Site, a: dict[str, object]) -> list[str]:
    k = a["KEY"]
    return [
        f"\tif = {{ limit = {{ has_global_variable = sr_site_free_{k} }} remove_global_variable = sr_site_free_{k} }}",
        f"\tset_global_variable = {{ name = sr_site_holder_{k} value = this }}",
        f"\tset_global_variable = {{ name = sr_site_autonomy_{k} value = sr_aut_rejoin_level }}",
        f"\tset_global_variable = {{ name = sr_site_contact_{k} value = te_history_month_index }}",
        f"\tif = {{ limit = {{ has_global_variable = sr_site_suppliers_{k} }} remove_global_variable = sr_site_suppliers_{k} }}",
        f"\t{clear_ties_call(k)}",
        f"\t{sync_call(k)}",
        f"\tsr_site_gained_quiet = {{ INDEX = {a['INDEX']} }}",
        "\tsr_sites_refresh_players = yes",
    ]


SET_FREE = Shaped(
    name=lambda s: "sr_site_set_free_lunar" if s in LUNAR else "sr_site_set_free",
    args=lambda s: {"KEY": s.key},
    body=_set_free_body,
    head=lambda name: [f"# The world KEY becomes a free colony ({name}): no holder; its people, modules and",
                       "# discoveries stay. A lunar world has no interdiction to clear (slice6_vars)."],
    do="set_free")

REJOIN = Shaped(
    name=lambda s: "sr_site_rejoin",
    args=lambda s: {"KEY": s.key, "INDEX": s.index},
    body=_rejoin_body,
    head=lambda name: ["# THIS takes the world KEY (index INDEX) back from freedom (the petition, design § 3)."],
    do="rejoin")


def _world_args(site: Site) -> dict[str, object]:
    """A world shared with other colonies (the Moon, Mars): its key and index, and
    the others' (Mn, In), for its autonomy step, hold and declaration."""
    return {"KEY": site.key, "INDEX": site.index, **_mates_args(world_mates(site))}


AUT_STEP = Shaped(
    name=lambda s: f"sr_site_aut_step_on_{world_of(s)}",
    args=_world_args,
    body=lambda s, a: _aut_step_lines(a["KEY"], a["INDEX"], _call(HOLD.name(s), **a), _call(DECLARE.name(s), **a)),
    head=lambda name: ["# THIS holds the world KEY (index INDEX), which it shares with the colonies Mn (index",
                       f"# In): its autonomy step ({name}, as sr_site_aut_step), its hold and declaration its",
                       "# world's."],
    only=shares_world)

HOLD = Shaped(
    name=lambda s: f"sr_site_hold_on_{world_of(s)}",
    args=_world_args,
    body=lambda s, a: _hold_lines(a["KEY"], _mates_of(a), _call(DECLARE.name(s), **a), a["INDEX"]),
    head=lambda name: [f"# The world KEY (index INDEX) at the break level, held by our marines ({name}; with",
                       "# the colonies Mn there): at 100, the month's losses, then the test; short of",
                       "# marines, it declares itself free."],
    only=shares_world)

DECLARE = Shaped(
    name=lambda s: f"sr_site_declare_on_{world_of(s)}",
    args=_world_args,
    body=lambda s, a: _declare_lines(a["KEY"], a["INDEX"], _mates_of(a), {"moon": 1, "mars": 2}.get(world_of(s), 0)),
    head=lambda name: [f"# The world KEY (index INDEX) declares itself free ({name}; sr_aut_break_away), with",
                       "# every colony of ours there (Mn, index In) held at the break level, whose marines",
                       "# go with them. The marines lost (ours at the colonies freed, while none is",
                       "# occupied) are counted first, for the event (space_race_events.98)."],
    only=shares_world)


def _autonomy_shared() -> list[str]:
    """The autonomy effects the same at every world, or at every world alone on
    its own (not shares_world): one parameterized effect each (KEY, INDEX)."""
    k, i = KEY_ARG, INDEX_ARG
    return [
        "# A dead holder's world KEY with no heir: free when it holds people (simple and full),",
        "# else released.",
        "sr_site_free_or_release = {",
        "\tif = {",
        f"\t\tlimit = {{ sr_colonies_contested_enabled = yes sr_site_pop_value_{k} >= sr_free_colony_minimum }}",
        f"\t\t{by_key_call('set_free', k)}",
        "\t}",
        "\telse = {",
        f"\t\t{by_key_call('release', k)}",
        "\t}",
        "}",
        "# Every country's supply of the world KEY and ties with it.",
        "sr_site_clear_ties = {",
        "\tevery_country = {",
        f"\t\tlimit = {{ OR = {{ has_variable = sr_free_supply_{k} has_variable = sr_free_ties_{k} }} }}",
        f"\t\tif = {{ limit = {{ has_variable = sr_free_supply_{k} }} remove_variable = sr_free_supply_{k} }}",
        f"\t\tif = {{ limit = {{ has_variable = sr_free_ties_{k} }} remove_variable = sr_free_ties_{k} }}",
        "\t}",
        "}",
        "# The world KEY (index INDEX) free, its month (the global step): its suppliers counted,",
        "# their ties grown and every other country's worn down, contact from a supplier, and",
        "# once a year a petition to the supplier with full ties.",
        "sr_site_free_step = {",
        f"\tset_global_variable = {{ name = sr_site_suppliers_{k} value = 0 }}",
        "\tevery_country = {",
        f"\t\tlimit = {{ OR = {{ has_variable = sr_free_supply_{k} has_variable = sr_free_ties_{k} }} }}",
        "\t\tif = {",
        f"\t\t\tlimit = {{ has_variable = sr_free_supply_{k} sr_free_can_supply = yes }}",
        f"\t\t\tchange_global_variable = {{ name = sr_site_suppliers_{k} add = 1 }}",
        f"\t\t\tsr_free_ties_gain = {{ KEY = {k} }}",
        "\t\t}",
        "\t\telse = {",
        f"\t\t\tif = {{ limit = {{ has_variable = sr_free_supply_{k} }} remove_variable = sr_free_supply_{k} }}",
        f"\t\t\tsr_free_ties_decay = {{ KEY = {k} }}",
        "\t\t}",
        "\t}",
        "\tif = {",
        f"\t\tlimit = {{ sr_site_suppliers_value_{k} >= 1 }}",
        f"\t\tset_global_variable = {{ name = sr_site_contact_{k} value = te_history_month_index }}",
        "\t}",
        "\tif = {",
        "\t\tlimit = {",
        f"\t\t\tNOT = {{ has_global_variable = sr_site_petition_{k} }}",
        f"\t\t\tany_country = {{ sr_free_may_petition_{k} = yes }}",
        "\t\t}",
        f"\t\tset_global_variable = {{ name = sr_site_petition_{k} value = yes days = 365 }}",
        "\t\tordered_country = {",
        f"\t\t\tlimit = {{ sr_free_may_petition_{k} = yes }}",
        f"\t\t\torder_by = sr_free_ties_value_{k}",
        "\t\t\tmax = 1",
        f"\t\t\tsr_free_petition = {{ INDEX = {i} }}",
        "\t\t}",
        "\t}",
        "}",
        "# THIS holds the world KEY (index INDEX): its autonomy for the month, then its",
        "# thresholds (design § 2), each only with sr_free_colony_minimum people or more",
        "# (sr_site_peopled_<key>). A colony pushed to 100 since the last step (a revoked",
        "# charter's spike, a destroyed colony's resentment) declares itself free though the month's",
        "# settling takes it back under (design § 2: \"at 100 the colony breaks away whatever",
        "# its status\"), so the test reads local_var:sr_aut_peak, the higher of its autonomy",
        "# before the drift and after; a colony held at 100 by force reads it after alone,",
        "# since the hold set it there. Under Full Colonies our marines may hold it",
        "# (sr_site_hold; owner, 2026-11-25), else it declares (sr_site_declare). A world on",
        "# the Moon or Mars, which it shares with other colonies, has its world's step",
        "# (sr_site_aut_step_on_<world>), whose hold and declaration name them.",
        *_aut_step(None),
        *_hold(None),
        *_self_build(),
    ]


def _aut_step(site: None = None) -> list[str]:
    """The autonomy step of a world alone on its own (KEY, INDEX); the Moon's and
    Mars's are AUT_STEP."""
    return ["sr_site_aut_step = {",
            *_aut_step_lines(KEY_ARG, INDEX_ARG, hold_call(None), declare_call(None)), "}"]


def _aut_step_lines(k: object, i: object, hold: str, declare: str) -> list[str]:
    return [
        f"\tif = {{ limit = {{ NOT = {{ has_global_variable = sr_site_contact_{k} }} }} "
        f"set_global_variable = {{ name = sr_site_contact_{k} value = te_history_month_index }} }}",
        f"\tset_local_variable = {{ name = sr_aut_peak value = sr_site_autonomy_value_{k} }}",
        f"\tif = {{ limit = {{ has_global_variable = sr_site_resisting_{k} }} set_local_variable = {{ name = sr_aut_peak value = 0 }} }}",
        "\tset_global_variable = {",
        f"\t\tname = sr_site_autonomy_{k}",
        "\t\tvalue = {",
        f"\t\t\tvalue = sr_site_autonomy_value_{k}",
        f"\t\t\tadd = sr_site_aut_drift_{k}{CLAIMED_ONLY}",
        "\t\t\tmin = 0",
        "\t\t\tmax = sr_aut_break_level",
        "\t\t}",
        "\t}",
        "\t# The colony builds its own modules (colony management design § 4.3).",
        "\tif = {",
        f"\t\tlimit = {{ NOT = {{ has_global_variable = sr_site_occupier_{k} }} sr_site_self_rate_{k} > 0 }}",
        f"\t\tset_global_variable = {{ name = sr_site_self_{k} value = {{ value = sr_site_self_value_{k} "
        f"add = sr_site_self_rate_{k} max = sr_module_points }} }}",
        f"\t\tif = {{ limit = {{ sr_site_self_value_{k} >= sr_module_points }} {self_build_call(k)} }}",
        "\t}",
        f"\tset_local_variable = {{ name = sr_aut_peak value = {{ value = local_var:sr_aut_peak min = sr_site_autonomy_value_{k} }} }}",
        "\tif = {",
        f"\t\tlimit = {{ local_var:sr_aut_peak >= sr_aut_break_level sr_site_peopled_{k} = yes }}",
        "\t\tif = {",
        f"\t\t\tlimit = {{ sr_site_may_hold_{k} = yes }}",
        f"\t\t\t{hold}",
        "\t\t}",
        "\t\telse = {",
        f"\t\t\t{declare}",
        "\t\t}",
        "\t}",
        "\telse_if = {",
        "\t\tlimit = {",
        f"\t\t\tsr_site_autonomy_value_{k} >= sr_aut_ask_level",
        f"\t\t\tsr_site_peopled_{k} = yes",
        f"\t\t\tNOT = {{ has_global_variable = sr_site_aut_asked_{k} }}",
        "\t\t\tNOT = { has_variable = sr_aut_site }",
        "\t\t}",
        f"\t\tset_global_variable = {{ name = sr_site_aut_asked_{k} value = yes days = 1825 }}",
        f"\t\tsr_aut_ask = {{ INDEX = {i} }}",
        "\t}",
        "\t# The hold ends once the colony's terms take it back under the break level.",
        "\tif = {",
        f"\t\tlimit = {{ has_global_variable = sr_site_resisting_{k} sr_site_autonomy_value_{k} < sr_aut_break_level }}",
        f"\t\tremove_global_variable = sr_site_resisting_{k}",
        "\t}",
    ]


def _hold(site: None = None) -> list[str]:
    """A colony at the break level held by our marines, or declaring itself free
    (Full Colonies; owner, 2026-11-25). Holder scope. A battalion holds
    sr_hold_people_per_battalion of the people of our colonies at the break level
    on its world (on the Moon and Mars, our marines at every colony of ours there
    hold all of ours there together: sr_site_hold_need_<key>). Each month held the
    garrison loses sr_site_hold_loss_<key> battalions, its own first, then ours at
    our other colonies there, and every battalion lost adds radicals among the
    interest groups that oppose colonial exploitation (sr_hold_radicals). Once the
    marines fall short, every colony of ours held there declares itself free
    together (owner: "once the British couldn't hold it all, they couldn't hold
    any"). A player hears the hold begin (space_race_events.114). Here the
    parameterized hold and declaration of a world alone on its own (KEY, INDEX);
    a world's on the Moon and Mars, which name its world's other colonies, are
    HOLD and DECLARE."""
    name = "The world KEY (index INDEX)"
    return [f"# {name} at the break level, held by our marines: at 100, the month's losses,",
            "# then the test; short of marines, it declares itself free (sr_site_declare).",
            "sr_site_hold = {",
            *_hold_lines(KEY_ARG, [], declare_call(None), INDEX_ARG),
            "}",
            f"# {name} declares itself free (sr_aut_break_away): alone, or on the Moon and Mars",
            "# with every colony of ours there held at the break level, whose marines go with them.",
            "# The marines lost (ours at the colonies freed, while none is occupied) are counted",
            "# first, for the event (space_race_events.98).",
            "sr_site_declare = {",
            # The event's world: the Moon 1, Mars 2, any world alone on its own 0.
            *_declare_lines(KEY_ARG, INDEX_ARG, [], 0),
            "}"]


def _hold_lines(k: object, mates: list[tuple[object, object]], declare: str, i: object) -> list[str]:
    """The hold's body: the world `k` (index `i`), the other colonies on its world
    `mates` ((key, index) pairs), its declaration's call `declare`."""
    out = [f"\tset_global_variable = {{ name = sr_site_autonomy_{k} value = sr_aut_break_level }}",
           "\tset_local_variable = { name = sr_hold_new value = 0 }",
           "\tif = {",
           f"\t\tlimit = {{ NOT = {{ has_global_variable = sr_site_resisting_{k} }} }}",
           f"\t\tset_global_variable = {{ name = sr_site_resisting_{k} value = yes }}",
           "\t\tset_local_variable = { name = sr_hold_new value = 1 }",
           "\t}",
           f"\tset_local_variable = {{ name = sr_hold_left value = sr_site_hold_loss_{k} }}{CLAIMED_ONLY}",
           "\tset_local_variable = { name = sr_hold_lost value = local_var:sr_hold_left }",
           "\tif = {",
           "\t\tlimit = { local_var:sr_hold_left > 0 }",
           f"\t\tsr_hold_take_marines = {{ KEY = {k} }}"]
    for t, _ti in mates:
        out += ["\t\tif = {",
                f"\t\t\tlimit = {{ local_var:sr_hold_left > 0 sr_site_shares = {{ A = {k} B = {t} }} }}",
                f"\t\t\tsr_hold_take_marines = {{ KEY = {t} }}",
                "\t\t}"]
    out += ["\t\tchange_local_variable = { name = sr_hold_lost subtract = local_var:sr_hold_left }",
            "\t\tsr_hold_radicals = yes",
            "\t}",
            "\tif = {",
            f"\t\tlimit = {{ sr_site_hold_marines_{k} < sr_site_hold_need_{k} }}",
            f"\t\t{declare}",
            "\t}",
            "\telse_if = {",
            "\t\tlimit = {",
            "\t\t\tlocal_var:sr_hold_new = 1",
            "\t\t\tis_player = yes",
            "\t\t\tNOT = { has_variable = sr_rising_site }",
            "\t\t}",
            f"\t\tsr_site_event_open = {{ VAR = sr_rising_site INDEX = {i} }}",
            "\t\ttrigger_event = { id = space_race_events.114 days = 1 }",
            "\t}"]
    return out


def _declare_lines(k: object, i: object, mates: list[tuple[object, object]], world: int) -> list[str]:
    """The declaration's body: `world` the event's world, the Moon 1, Mars 2, any
    other world 0 (the event then tells one colony from several)."""
    out = ["\tset_local_variable = { name = sr_freed_marines_now value = 0 }",
           "\tset_local_variable = { name = sr_freed_together value = 0 }",
           "\tif = {",
           f"\t\tlimit = {{ NOT = {{ has_global_variable = sr_site_occupier_{k} }} }}",
           f"\t\tchange_local_variable = {{ name = sr_freed_marines_now add = sr_site_marines_value_{k} }}",
           "\t}"]
    for t, _ti in mates:
        out += ["\tif = {",
                f"\t\tlimit = {{ sr_site_shares = {{ A = {k} B = {t} }} has_global_variable = sr_site_resisting_{t} }}",
                f"\t\tchange_local_variable = {{ name = sr_freed_marines_now add = sr_site_marines_value_{t} }}",
                "\t\tchange_local_variable = { name = sr_freed_together add = 1 }",
                "\t}"]
    for t, ti in mates:
        out += ["\tif = {",
                f"\t\tlimit = {{ sr_site_shares = {{ A = {k} B = {t} }} has_global_variable = sr_site_resisting_{t} }}",
                f"\t\tsr_aut_break_away = {{ KEY = {t} INDEX = {ti} }}",
                "\t}"]
    out += [f"\tsr_aut_break_away = {{ KEY = {k} INDEX = {i} }}",
            f"\tsr_freed_note = {{ WORLD = {world} }}"]
    return out


def _self_build() -> list[str]:
    """The colony's own module, free and installed at once (colony management
    design § 4.3): a Habitat within its cap once it fills up, then, within its
    crews (colony people design § 9), its founding specialization's level up to
    3, the other's, then a Research Station or a Cultural Center, whichever it
    has fewer of. Holder scope. With nothing to build its points wait at
    sr_module_points. The same at every world: one parameterized effect (KEY)."""
    k = KEY_ARG
    room = f"sr_mod_hab_used_{k} < sr_site_hab_cap_{k}"
    crew = f"sr_site_crews_{k} >= sr_site_levels_{k}"
    spec = f"sr_mod_spec_used_{k} < sr_mod_spec_budget {crew}"

    def build(var: str, value: str) -> str:
        return f"set_global_variable = {{ name = {var} value = {{ value = {value} add = 1 }} }}"
    branches = [(f"{room} sr_site_fill_{k} >= 0.75", build(f"sr_site_hab_{k}", f"sr_site_hab_value_{k}"))]
    # Its founding specialization (option 1 is a, 2 is b) up to 3 levels, then
    # the other with the budget's last.
    for own, option in (("a", 1), ("b", 2)):
        branches.append((f"has_global_variable = sr_site_spec_{k} global_var:sr_site_spec_{k} = {option} {spec} "
                         f"sr_site_lvl_{own}_value_{k} < 3",
                         build(f"sr_site_lvl_{own}_{k}", f"sr_site_lvl_{own}_value_{k}")))
    branches.append((f"has_global_variable = sr_site_spec_{k} {spec}", "SPEC_OTHER"))
    branches.append((f"{crew} sr_site_lab_value_{k} <= sr_site_culture_value_{k}",
                     build(f"sr_site_lab_{k}", f"sr_site_lab_value_{k}")))
    branches.append((crew, build(f"sr_site_culture_{k}", f"sr_site_culture_value_{k}")))
    out = ["# The world KEY builds a module of its own (its autonomy's step, holder scope).",
           "sr_site_self_build = {",
           "\tset_local_variable = { name = sr_self_built value = 1 }"]
    for n, (limit, effect) in enumerate(branches):
        out += ["\tif = {" if n == 0 else "\telse_if = {", f"\t\tlimit = {{ {limit} }}"]
        if effect == "SPEC_OTHER":
            out += [f"\t\tif = {{ limit = {{ global_var:sr_site_spec_{k} = 1 }} "
                    f"{build(f'sr_site_lvl_b_{k}', f'sr_site_lvl_b_value_{k}')} }}",
                    f"\t\telse = {{ {build(f'sr_site_lvl_a_{k}', f'sr_site_lvl_a_value_{k}')} }}"]
        else:
            out.append(f"\t\t{effect}")
        out.append("\t}")
    out += ["\telse = {",
            "\t\tset_local_variable = { name = sr_self_built value = 0 }",
            "\t}",
            "\tif = {",
            "\t\tlimit = { local_var:sr_self_built = 1 }",
            f"\t\tset_global_variable = {{ name = sr_site_self_{k} value = 0 }}",
            f"\t\t{sync_call(k)}",
            f'\t\tdebug_log = "TE_SR_MODULES {k} built a module of its own"',
            "\t}",
            "}"]
    return out


def render_autonomy_effects() -> list[str]:
    out = ["# ===== Autonomy, free colonies, abandonment, colony life (slice 5 design) =====",
           "# Free or release, the ties' clearing, a free world's month and a held world's",
           "# autonomy (one effect each, called with the world's key and index; on the Moon and",
           "# Mars a world's own autonomy step, hold and declaration); per world, freedom and a",
           "# rejoin; then dispatchers by index and by scope, the",
           "# covert hooks, the life events' draw, the AI's supply pick and the console's",
           "# helpers. The shared parts are hand-written in sr_colony_autonomy_effects.txt."]
    out += [""] + _autonomy_shared()
    out += SET_FREE.render() + REJOIN.render() + AUT_STEP.render() + HOLD.render() + DECLARE.render()
    out += ["",
            "# A world's helper by its index (local_var:sr_site_idx): sr_site_<DO>_at = { KEY = <key> },",
            f"# DO one of {', '.join(SITE_ACTIONS)} (sr_colony_autonomy_effects.txt)."]
    out += _by_index("sr_site_by_index", "local_var:sr_site_idx", "sr_site_$DO$_at = {{ KEY = {k} }}")
    out += ["", "# ... by the scripted GUIs' world (scope:site)."]
    out += _by_index("sr_site_by_scope", "scope:site", "sr_site_$DO$_at = {{ KEY = {k} }}")
    out += ["", "# The Abandon button's world (scope:site, sr_colony_abandon_sgui) names the question's",
            "# world (space_race_events.93)."]
    out += _by_index("sr_site_abandon_ask_from_scope", "scope:site",
                     "sr_site_event_open = {{ VAR = sr_abandon_site INDEX = {i} }}")
    out += ["", "# The Revoke button's world (scope:site, sr_colony_revoke_sgui) names the question's",
            "# world (space_race_events.113)."]
    out += _by_index("sr_site_revoke_ask_from_scope", "scope:site",
                     "sr_site_event_open = {{ VAR = sr_revoke_site INDEX = {i} }}")
    # Covert hooks (design § 6), country scope = the operation's target.
    out += ["",
            "# local_var:sr_aut_delta points of autonomy at every colony THIS holds (the",
            "# resentment a colony's destruction stirs at its destroyer's own; slice 6 design § 9.3).",
            "sr_site_aut_add_all = {"]
    for site in SITES:
        out.append(f"\tif = {{ limit = {{ global_var:sr_site_holder_{site.key} ?= this }} sr_site_aut_add_at = {{ KEY = {site.key} }} }}")
    out += ["}", "",
            "# Sabotage Colony strikes THIS's most populous colony, the first in table order on a",
            "# tie: its index into var:sr_cov_push_sabotage_site, which the world's pressure and",
            "# step read; with no colony of people, no index and no sabotage figures",
            "# (sr_cov_colony_pushes_refresh, sr_colony_autonomy_effects.txt).",
            "sr_cov_sabotage_pick = {",
            "\tset_local_variable = { name = sr_site_idx value = 0 }",
            "\tset_local_variable = { name = sr_cov_best value = 0 }"]
    for site in SITES:
        k = site.key
        out += ["\tif = {",
                f"\t\tlimit = {{ global_var:sr_site_holder_{k} ?= this sr_site_pop_value_{k} > local_var:sr_cov_best }}",
                f"\t\tset_local_variable = {{ name = sr_cov_best value = sr_site_pop_value_{k} }}",
                f"\t\tset_local_variable = {{ name = sr_site_idx value = {site.index} }}",
                "\t}"]
    out += ["\tif = {",
            "\t\tlimit = { local_var:sr_site_idx >= 1 }",
            "\t\tset_variable = { name = sr_cov_push_sabotage_site value = local_var:sr_site_idx }",
            "\t}",
            "\telse = {",
            "\t\tif = { limit = { has_variable = sr_cov_push_sabotage_aut } remove_variable = sr_cov_push_sabotage_aut }",
            "\t\tif = { limit = { has_variable = sr_cov_push_sabotage_share } remove_variable = sr_cov_push_sabotage_share }",
            "\t}",
            "}", "",
            "# Colony life (design § 7): one of THIS's colonies of at least MIN people, drawn",
            "# evenly, into sr_life_site; nothing when none qualifies.",
            "sr_life_pick = {",
            "\trandom_list = {"]
    for site in SITES:
        k = site.key
        out += ["\t\t1 = {",
                f"\t\t\ttrigger = {{ global_var:sr_site_holder_{k} ?= this sr_site_pop_value_{k} >= $MIN$ }}",
                f"\t\t\tset_variable = {{ name = sr_life_site value = {site.index} }}",
                "\t\t}"]
    out += ["\t}", "}", "",
            "# The first of THIS's colonies to reach sr_life_first_child_people with no child's",
            "# event yet: marked, into sr_life_site.",
            "sr_life_first_child_pick = {"]
    for n, site in enumerate(SITES):
        k = site.key
        out += ["\tif = {" if n == 0 else "\telse_if = {",
                "\t\tlimit = {",
                f"\t\t\tglobal_var:sr_site_holder_{k} ?= this",
                f"\t\t\tsr_site_pop_value_{k} >= sr_life_first_child_people",
                f"\t\t\tNOT = {{ has_global_variable = sr_site_born_{k} }}",
                "\t\t}",
                f"\t\tset_global_variable = {{ name = sr_site_born_{k} value = yes }}",
                f"\t\tset_variable = {{ name = sr_life_site value = {site.index} }}",
                "\t}"]
    out += ["}", "",
            "# The AI's supply review (sr_free_ai_review): free colonies THIS doesn't supply, in",
            "# table order, while it supplies fewer than sr_free_ai_max.",
            "sr_free_ai_supply_pick = {"]
    for site in SITES:
        k = site.key
        out += ["\tif = {",
                "\t\tlimit = {",
                f"\t\t\thas_global_variable = sr_site_free_{k}",
                f"\t\t\tNOT = {{ has_variable = sr_free_supply_{k} }}",
                "\t\t\tsr_free_supply_count < sr_free_ai_max",
                "\t\t}",
                f"\t\tset_variable = {{ name = sr_free_supply_{k} value = yes }}",
                "\t}"]
    out += ["}", "# ... and every free colony THIS supplies, stopped.",
            "sr_free_stop_all = {"]
    out += [f"\tif = {{ limit = {{ has_variable = sr_free_supply_{s.key} }} remove_variable = sr_free_supply_{s.key} }}"
            for s in SITES]
    out += ["}", "",
            "# Console (te_debug_space_race.5): every world's autonomy, freedom and ties.",
            "sr_aut_debug_log = {"]
    for site in SITES:
        k = site.key
        out += ["\tif = {",
                f"\t\tlimit = {{ has_global_variable = sr_site_free_{k} }}",
                f"\t\tdebug_log = \"TE_SR_AUTONOMY {k}: free, [GetGlobalVariable('sr_site_pop_{k}').GetValue|0] people, "
                f"[THIS.ScriptValue('sr_site_suppliers_value_{k}')|0] suppliers, our ties "
                f"[THIS.ScriptValue('sr_free_ties_value_{k}')|0]\"",
                "\t}",
                "\telse_if = {",
                f"\t\tlimit = {{ has_global_variable = sr_site_holder_{k} }}",
                f"\t\tdebug_log = \"TE_SR_AUTONOMY {k}: held, autonomy [THIS.ScriptValue('sr_site_autonomy_value_{k}')|1], "
                f"[THIS.ScriptValue('sr_site_months_since_contact_{k}')|0] months since contact\"",
                "\t}"]
    out += ["}", "",
            "# Console: our first colony, as local_var:sr_site_idx (0 with none).",
            "sr_aut_debug_first_held = {",
            "\tset_local_variable = { name = sr_site_idx value = 0 }"]
    for n, site in enumerate(SITES):
        out += ["\tif = {" if n == 0 else "\telse_if = {",
                f"\t\tlimit = {{ global_var:sr_site_holder_{site.key} ?= this }}",
                f"\t\tset_local_variable = {{ name = sr_site_idx value = {site.index} }}",
                "\t}"]
    out += ["}", "",
            "# Console: the abandonment question for the world in local_var:sr_site_idx.",
            "sr_aut_debug_abandon_ask = {"]
    out += _index_chain("local_var:sr_site_idx", "sr_site_event_open = {{ VAR = sr_abandon_site INDEX = {i} }}")
    out += ["\tif = { limit = { has_variable = sr_abandon_site } trigger_event = { id = space_race_events.93 } }",
            "}", "",
            "# Console: every free colony supplied by THIS, and its ties with each set full.",
            "sr_free_debug_supply_all = {"]
    for site in SITES:
        k = site.key
        out += [f"\tif = {{ limit = {{ has_global_variable = sr_site_free_{k} }} "
                f"set_variable = {{ name = sr_free_supply_{k} value = yes }} }}"]
    out += ["}", "sr_free_debug_full_ties = {"]
    for site in SITES:
        k = site.key
        out += [f"\tif = {{ limit = {{ has_variable = sr_free_supply_{k} }} "
                f"set_variable = {{ name = sr_free_ties_{k} value = sr_free_ties_full }} }}"]
    out.append("}")
    return out


def render_autonomy_triggers() -> list[str]:
    out = ["# ===== Autonomy and free colonies (slice 5 design) =====",
           "# Some world is a free colony. Any scope.",
           "sr_free_any = {", "\tOR = {"]
    out += [f"\t\thas_global_variable = sr_site_free_{s.key}" for s in SITES]
    out += ["\t}", "}", "",
            "# THIS holds a colony of at least MIN people (the life events).",
            "sr_life_has_colony = {", "\tOR = {"]
    out += [f"\t\tAND = {{ global_var:sr_site_holder_{s.key} ?= this sr_site_pop_value_{s.key} >= $MIN$ }}" for s in SITES]
    out += ["\t}", "}", "",
            "# Per world, any scope: the world holds people enough for colony politics,",
            "# sr_free_colony_minimum, the size at which it could stand as a free colony. Below",
            "# it no autonomy builds (sr_site_aut_pressure_<key> is 0), and it neither demands",
            "# self-government nor breaks away (sr_site_aut_step; owner, 2026-11-12)."]
    out += [f"sr_site_peopled_{s.key} = {{ sr_site_pop_value_{s.key} >= sr_free_colony_minimum }}" for s in SITES]
    out += ["",
            "# Per world, holder scope: under Full Colonies our marines there, not occupied, may",
            "# hold the colony at the break level (sr_site_hold; owner, 2026-11-25). The",
            "# hold's own test, marines against need, comes after the month's losses."]
    out += [f"sr_site_may_hold_{s.key} = {{ sr_colonies_full_enabled = yes "
            f"NOT = {{ has_global_variable = sr_site_occupier_{s.key} }} sr_site_hold_marines_{s.key} > 0 }}" for s in SITES]
    out += ["",
            "# Per world, country scope: THIS may receive the free colony's petition: it supplies",
            "# it with full ties, can hold a colony, and has no petition open."]
    for site in SITES:
        k = site.key
        out += [f"sr_free_may_petition_{k} = {{",
                f"\thas_variable = sr_free_supply_{k}",
                f"\tsr_free_ties_value_{k} >= sr_free_ties_full",
                "\tsr_site_can_hold = yes",
                "\tNOT = { has_variable = sr_petition_site }",
                "}"]
    out += ["", "# THIS's event world (VAR, a country variable holding its index) holds at least MIN",
            "# people (space_race_events.93).",
            "sr_site_var_people = {", "\thas_variable = $VAR$", "\tOR = {"]
    out += [f"\t\tAND = {{ var:$VAR$ = {s.index} sr_site_pop_value_{s.key} >= $MIN$ }}" for s in SITES]
    out += ["\t}", "}"]
    out += ["", "# The scripted GUIs' world (scope:site): a free colony; one THIS supplies.",
            "sr_free_scope_site_free = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} has_global_variable = sr_site_free_{s.key} }}" for s in SITES]
    out += ["\t}", "}", "sr_free_scope_site_supplied = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} has_variable = sr_free_supply_{s.key} }}" for s in SITES]
    out += ["\t}", "}"]
    out += ["", "# The scripted GUIs' world (scope:site) holds a charter (sr_colony_revoke_sgui).",
            "sr_aut_scope_site_chartered = {", "\tOR = {"]
    out += [f"\t\tAND = {{ scope:site = {s.index} has_global_variable = sr_site_charter_{s.key} }}" for s in SITES]
    out += ["\t}", "}"]
    return out


# ---------------------------------------------------------------------------
# The colony economy (docs/superpowers/specs/2026-12-24-solar-expansion-design.md § A)
# ---------------------------------------------------------------------------


def supplied_trigger(site: Site) -> list[str]:
    """Any scope: Earth still ships to the world and buys from it."""
    k = site.key
    return [f"sr_site_supplied_{k} = {{",
            "\tOR = {",
            f"\t\tAND = {{ has_global_variable = sr_site_free_{k} sr_site_suppliers_value_{k} >= 1 }}",
            "\t\tAND = {",
            f"\t\t\tNOT = {{ has_global_variable = sr_site_blockaded_{k} }}",
            f"\t\t\tNOT = {{ has_global_variable = sr_site_occupier_{k} }}",
            f"\t\t\tglobal_var:sr_site_holder_{k} ?= {{ NOT = {{ has_variable = sr_econ_shipping_stopped }} }}",
            "\t\t}",
            "\t}",
            "}"]


def render_economy_triggers() -> list[str]:
    out = ["# ===== The colony economy (solar expansion design § A) =====",
           "# Any scope: ships still run between Earth and the world: a free colony with a",
           "# supplier, or a held one neither blockaded nor occupied, whose holder can launch",
           "# (sr_econ_shipping_stopped, sr_econ_refresh)."]
    for site in SITES:
        out += supplied_trigger(site)
    return out


def render_economy_values() -> list[str]:
    out = ["# ===== The colony economy (solar expansion design § A) =====",
           "# Per world; the numbers are sr_colony_economy_values.txt's. Any scope:",
           "#   sr_site_ind_value_<key>     its local industry, in people whose needs it meets",
           "#   sr_site_native_value_<key>  its people born there",
           "#   sr_site_focus_value_<key>   its focus: 1 Self-Sufficiency, 2 Balanced, 3 Export",
           "#   sr_site_suff_<key>          its self-sufficiency, 0 to 1",
           "#   sr_site_ind_target_<key>    where that heads; sr_site_ind_pace_<key> how fast",
           "#   sr_site_living_<key>        its living standard",
           "#   sr_site_births_<key>, sr_site_deaths_<key>  people a month",
           "#   sr_site_workers_<key>       its people at work on exports",
           "#   sr_site_imports_<key>       thousands of its people fed from Earth",
           "#   sr_site_aut_econ_<key>      its native-born's and living standard's autonomy a month",
           "# Holder scope: sr_site_freight_<key>, the share of its exports' worth left after the",
           "# haul by THIS's drive, and sr_site_exports_<key>, what they pay THIS a week."]
    for site in SITES:
        k = site.key
        out += _opt_var(f"sr_site_ind_value_{k}", f"sr_site_ind_{k}")
        out += _opt_var(f"sr_site_native_value_{k}", f"sr_site_native_{k}")
        out += [f"sr_site_focus_value_{k} = {{",
                "\tvalue = 2",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_free_{k} }} value = 1 }}",
                f"\telse_if = {{ limit = {{ has_global_variable = sr_site_focus_{k} }} value = global_var:sr_site_focus_{k} }}",
                "}",
                f"sr_site_suff_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ sr_site_pop_value_{k} > 0 }} value = sr_site_ind_value_{k} divide = sr_site_pop_value_{k} max = 1 }}",
                "}",
                f"sr_site_ind_target_{k} = {{",
                "\tvalue = sr_econ_target_balanced",
                f"\tif = {{ limit = {{ sr_site_focus_value_{k} = 1 }} value = sr_econ_target_self }}",
                f"\telse_if = {{ limit = {{ sr_site_focus_value_{k} = 3 }} value = sr_econ_target_export }}",
                "}",
                f"sr_site_ind_pace_{k} = {{",
                "\tvalue = 1",
                *(["\tadd = sr_econ_pace_water"] if k not in DRY_SITES else []),
                f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= {{ has_technology_researched = {ECON_PACE_TECH} }} }} "
                "add = sr_econ_pace_tech }",
                "\tmultiply = sr_econ_pace",
                "}",
                f"sr_site_living_{k} = {{",
                f"\tvalue = sr_site_suff_{k}",
                "\tmultiply = sr_econ_living_per_suff",
                "\tadd = sr_econ_living_base",
                f"\tsubtract = {{ value = sr_site_fill_{k} subtract = 0.8 multiply = 15 min = 0 max = 3 }}",
                f"\tadd = {{ value = sr_site_culture_staffed_{k} max = sr_econ_living_culture_max }}",
                f"\tif = {{ limit = {{ NOT = {{ sr_site_supplied_{k} = yes }} }} "
                f"subtract = {{ value = 1 subtract = sr_site_suff_{k} multiply = sr_econ_living_cut_off }} }}",
                "\tmin = 1",
                "\tmax = 25",
                "}",
                "# Per 1,000 people a year, so / 12,000 a month; the people last, for the fixed point.",
                f"sr_site_births_{k} = {{",
                f"\tvalue = sr_site_living_{k}",
                "\tsubtract = 15",
                "\tmultiply = sr_econ_births_per_living",
                "\tadd = sr_econ_births",
                f"\tmultiply = sr_site_pop_value_{k}",
                "\tdivide = 12000",
                "\t# The holder's Clade Citizenship, in sr_site_growth_<key> past its flat part.",
                f"\tadd = {{ value = sr_site_growth_{k} subtract = {1 + GROWTH_PER_MONTH} multiply = sr_site_pop_value_{k} }}",
                "\tmin = 0",
                "}",
                f"sr_site_deaths_{k} = {{",
                f"\tvalue = sr_site_living_{k}",
                "\tsubtract = 15",
                "\tmultiply = sr_econ_deaths_per_living",
                "\tadd = sr_econ_deaths",
                f"\tadd = {{ value = 10 subtract = sr_site_living_{k} min = 0 multiply = sr_econ_deaths_want }}",
                "\tmin = sr_econ_deaths_least",
                f"\tmultiply = sr_site_pop_value_{k}",
                "\tdivide = 12000",
                "}",
                f"sr_site_workers_{k} = {{",
                f"\tvalue = sr_site_levels_{k}",
                "\tsubtract = 1",
                "\tmin = 0",
                f"\tmultiply = sr_site_crew_per_level_{k}",
                f"\tmax = sr_site_pop_value_{k}",
                "\tmultiply = -0.5",
                f"\tadd = sr_site_pop_value_{k}",
                "}",
                f"sr_site_imports_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ sr_site_supplied_{k} = yes }} value = 1 subtract = sr_site_suff_{k} "
                f"multiply = sr_site_pop_value_{k} divide = 1000 }}",
                "}",
                f"sr_site_aut_native_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ sr_site_pop_value_{k} > 0 }} value = sr_site_native_value_{k} divide = sr_site_pop_value_{k} "
                "max = 1 multiply = sr_aut_native_born }",
                "}",
                f"sr_site_aut_living_{k} = {{",
                f"\tvalue = sr_site_living_{k}",
                "\tsubtract = 15",
                "\tmultiply = sr_aut_per_living",
                "\tmin = -0.15",
                "\tmax = 0.15",
                "}",
                f"sr_site_aut_econ_{k} = {{ value = sr_site_aut_native_{k} add = sr_site_aut_living_{k} }}",
                f"sr_site_freight_{k} = {{",
                f"\tvalue = sr_transit_months_{transit_body(site)}",
                "\tmultiply = sr_econ_freight_per_month",
                "\tadd = 1",
                "\tmin = sr_econ_freight_least",
                "}",
                f"sr_site_exports_{k} = {{",
                "\tvalue = 0",
                "\tif = {",
                f"\t\tlimit = {{ global_var:sr_site_holder_{k} ?= this sr_site_supplied_{k} = yes sr_site_pop_value_{k} > 0 }}",
                f"\t\tvalue = sr_site_suff_{k}",
                "\t\tmultiply = sr_econ_export_kept",
                "\t\tadd = 1",
                f"\t\tmultiply = sr_site_freight_{k}",
                f"\t\tmultiply = sr_site_charter_factor_{k}",
                "\t\tmultiply = sr_econ_export_per_worker",
                f"\t\tmultiply = sr_site_workers_{k}",
                "\t}",
                "}"]
    out += ["", "# Country scope: what THIS's colonies' exports pay it a week, and the thousands of",
            "# their people it feeds from Earth. Read monthly by sr_econ_refresh, which stores them.",
            "sr_econ_exports_value = {", "\tvalue = 0"]
    out += [f"\tadd = sr_site_exports_{s.key}" for s in SITES]
    out += ["}", "sr_econ_imports_value = {", "\tvalue = 0"]
    out += [f"\tif = {{ limit = {{ global_var:sr_site_holder_{s.key} ?= this }} add = sr_site_imports_{s.key} }}"
            for s in SITES]
    out.append("}")
    return out


def render_economy_effects() -> list[str]:
    out = ["# ===== The colony economy (solar expansion design § A) =====",
           "# The set-all buttons (sr_colony_focus_all_sgui): every colony THIS holds takes",
           "# the focus scope:op.",
           "sr_site_focus_set_all = {"]
    out += [f"\tsr_site_focus_set_at = {{ KEY = {s.key} }}" for s in SITES]
    out.append("}")
    return out


def render_economy_display() -> list[str]:
    out = ["", "# The colony economy, on a colony's page (solar expansion design § A). 0 while the",
           "# expansion is off; the boxes are hidden then (sr_disp_econ_on)."]
    for site in SITES:
        k = site.key
        out += [f"sr_disp_econ_suff_{k} = {{ value = sr_site_suff_{k} multiply = 100 }}",
                f"sr_disp_econ_target_{k} = {{ value = sr_site_ind_target_{k} multiply = 100 }}",
                f"sr_disp_econ_native_{k} = {{ value = 0 if = {{ limit = {{ sr_site_pop_value_{k} > 0 }} "
                f"value = sr_site_native_value_{k} divide = sr_site_pop_value_{k} max = 1 multiply = 100 }} }}",
                f"sr_disp_econ_growth_{k} = {{ value = sr_site_births_{k} subtract = sr_site_deaths_{k} "
                f"max = sr_site_free_room_{k} }}",
                f"sr_disp_econ_freight_{k} = {{ value = sr_site_freight_{k} multiply = 100 }}",
                f"sr_disp_econ_imports_{k} = {{ value = sr_site_imports_{k} multiply = sr_ccost_imports_lc }}",
                f"sr_disp_econ_cut_{k} = {{ value = 0 if = {{ limit = {{ NOT = {{ sr_site_supplied_{k} = yes }} }} value = 1 }} }}"]
    return out


def render_autonomy_values() -> list[str]:
    out = ["# ===== Autonomy and free colonies (slice 5 design §§ 2-3) =====",
           "# Per world, any scope: its autonomy (0 absent), the months since contact from",
           "# Earth, the charter's share of its specializations, a free colony's suppliers.",
           "# Holder scope: its autonomy's drift a month (the terms are",
           "# sr_colony_autonomy_values.txt's). Country scope: THIS's ties with a free",
           "# colony and its share of the colony's trade, in units."]
    for site in SITES:
        k, tb = site.key, transit_body(site)
        out += _opt_var(f"sr_site_autonomy_value_{k}", f"sr_site_autonomy_{k}")
        out += _opt_var(f"sr_site_self_value_{k}", f"sr_site_self_{k}")
        out += [f"sr_site_months_since_contact_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_contact_{k} }} "
                f"value = te_history_month_index subtract = global_var:sr_site_contact_{k} }}",
                "\tmin = 0",
                "}",
                "# Every term but settling: where autonomy heads (colony management design § 4.2).",
                "# Nothing under sr_free_colony_minimum people: autonomy only settles there.",
                f"sr_site_aut_pressure_{k} = {{",
                "\tvalue = sr_aut_home_pull",
                f"\tadd = {{ value = sr_site_pop_value_{k} divide = 10000 multiply = sr_aut_per_10k_people }}",
                f"\tadd = {{ value = sr_transit_months_{tb} multiply = sr_aut_per_transit_month max = sr_aut_distance_cap }}",
                f"\tif = {{ limit = {{ sr_site_months_since_contact_{k} > sr_aut_no_contact_months }} add = sr_aut_no_contact }}",
                "\tif = { limit = { is_at_war = yes } add = sr_aut_at_war }",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_garrison_{k} }} add = sr_aut_garrisoned }}",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_charter_{k} }} add = sr_aut_chartered }}",
                "\tif = { limit = { has_variable = sr_destroyed_colony_until var:sr_destroyed_colony_until > te_history_month_index } "
                "add = sr_aut_destroyed_colony }",
                f"\tadd = {{ value = sr_site_admin_staffed_{k} multiply = sr_aut_per_admin_level }}",
                "\t# Its native-born and its living standard (solar expansion design § A).",
                f"\tif = {{ limit = {{ {EXPANSION_ON} = yes }} add = sr_site_aut_econ_{k} }}",
                "\t# Hostile covert operations (sr_cov_colony_pushes_refresh): agitation at every",
                "\t# colony, sabotage at the one it strikes. Unattributed (owner, 2026-12-04).",
                "\tif = { limit = { has_variable = sr_cov_push_agitation } add = var:sr_cov_push_agitation }",
                f"\tif = {{ limit = {{ var:sr_cov_push_sabotage_site ?= {site.index} has_variable = sr_cov_push_sabotage_aut }} "
                "add = var:sr_cov_push_sabotage_aut }",
                f"\tif = {{ limit = {{ NOT = {{ sr_site_peopled_{k} = yes }} }} value = 0 }}",
                "}",
                "# The month's drift: the pressure less settling, a share of the autonomy itself, so",
                "# autonomy settles at the pressure / sr_aut_settle_rate (design § 4.2).",
                f"sr_site_aut_drift_{k} = {{",
                f"\tvalue = sr_site_aut_pressure_{k}",
                f"\tsubtract = {{ value = sr_site_autonomy_value_{k} multiply = sr_aut_settle_rate }}",
                "}",
                "# Its autonomy in sr_aut_alert_months at today's pressure, for the top-bar alerts",
                "# (sr_aut_alert_refresh): the drift's step, a(n+1) = a(n) x (1 - settle) + pressure,",
                "# taken that many months at once, where a settles at T = pressure / settle:",
                "# T + (a - T) x sr_aut_alert_decay. Unclamped, so a value past 100 is one that",
                "# reaches it within the months.",
                f"sr_site_aut_ahead_{k} = {{",
                f"\tvalue = sr_site_autonomy_value_{k}",
                f"\tsubtract = {{ value = sr_site_aut_pressure_{k} divide = sr_aut_settle_rate }}",
                "\tmultiply = sr_aut_alert_decay",
                f"\tadd = {{ value = sr_site_aut_pressure_{k} divide = sr_aut_settle_rate }}",
                "}",
                "# The points a month it builds its own modules with (design § 4.3).",
                f"sr_site_self_rate_{k} = {{",
                f"\tvalue = sr_site_autonomy_value_{k}",
                "\tdivide = 100",
                f"\tmultiply = {{ value = sr_site_pop_value_{k} divide = 10000 }}",
                "\tmultiply = sr_aut_selfbuild_per_10k",
                "\tmax = sr_aut_selfbuild_max",
                "}",
                f"sr_site_charter_factor_{k} = {{",
                "\tvalue = 1",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_charter_{k} }} value = sr_aut_charter_share }}",
                "}"]
        out += _opt_var(f"sr_site_suppliers_value_{k}", f"sr_site_suppliers_{k}")
        out += _opt_var(f"sr_free_ties_value_{k}", f"sr_free_ties_{k}", global_=False)
        out += [f"sr_free_trade_share_{k} = {{",
                "\tvalue = 0",
                "\tif = {",
                f"\t\tlimit = {{ has_variable = sr_free_supply_{k} has_global_variable = sr_site_free_{k} }}",
                f"\t\tvalue = sr_site_pop_value_{k}",
                "\t\tdivide = sr_free_trade_people_per_unit",
                f"\t\tdivide = {{ value = sr_site_suppliers_value_{k} min = 1 }}",
                "\t}",
                "}"]
    out += ["", "# Country scope: THIS's trade from the free colonies it supplies (units, at most",
            "# sr_free_trade_max_units), the free colonies it supplies, its garrisoned colonies.",
            "sr_free_trade_units = {", "\tvalue = 0"]
    out += [f"\tadd = sr_free_trade_share_{s.key}" for s in SITES]
    out += ["\tmax = sr_free_trade_max_units", "}", "sr_free_supply_count = {", "\tvalue = 0"]
    out += [f"\tif = {{ limit = {{ has_variable = sr_free_supply_{s.key} has_global_variable = sr_site_free_{s.key} }} add = 1 }}"
            for s in SITES]
    out += ["}", "sr_garrison_count = {", "\tvalue = 0"]
    out += [f"\tif = {{ limit = {{ global_var:sr_site_holder_{s.key} ?= this has_global_variable = sr_site_garrison_{s.key} }} add = 1 }}"
            for s in SITES]
    out += ["}",
            "# ... and its colonies held at the break level by force, under Full Colonies (the",
            "# interest groups' disapproval, sr_hold_ig_refresh).",
            "sr_hold_count = {", "\tvalue = 0", "\tif = {", "\t\tlimit = { sr_colonies_full_enabled = yes }"]
    out += [f"\t\tif = {{ limit = {{ global_var:sr_site_holder_{s.key} ?= this has_global_variable = sr_site_resisting_{s.key} }} add = 1 }}"
            for s in SITES]
    out += ["\t}", "}"]
    return out


def render_window_values() -> list[str]:
    """Whether a colony fleet of THIS can go to a destination (colony management
    design § 6): Next Windows' rows and the Staged in Orbit tooltip's lines."""
    out = ["# ===== Destinations in reach (colony management design § 6) =====",
           "# Country scope, per destination: 1 with a world THIS may target there",
           "# (sr_cf_targetable_<key>) within the route limit on its drive (sr_route_limit_months),",
           "# 2 with one beyond it, 0 with none."]
    for body in WINDOW_ORDER:
        targetable = " ".join(f"sr_cf_targetable_{s.key} = yes" for s in window_worlds(body))
        out += [f"sr_window_reach_{body} = {{",
                "\tvalue = 0",
                "\tif = {",
                f"\t\tlimit = {{ OR = {{ {targetable} }} }}",
                "\t\tvalue = 2",
                f"\t\tif = {{ limit = {{ sr_transit_months_{body} <= sr_route_limit_months }} value = 1 }}",
                "\t}",
                "}"]
    return out


def render_slice6_values() -> list[str]:
    """Fleets, combat and occupation (slice 6 design §§ 7-10), per world."""
    out = ["# ===== Fleets: defences, integrity, marines, occupation (slice 6 design §§ 7-10) =====",
           "# Per world, any scope:",
           "#   sr_site_marines_value_<key>    battalions standing there (the holder's; the",
           "#                                  occupier's while occupied)",
           "#   sr_site_integrity_value_<key>  0-100, 100 while unset",
           "#   sr_site_militia_value_<key>    a battalion a sr_militia_people, at least one",
           "#   sr_site_shared_marines_<key>   the marines defending it: its own and, on the Moon and",
           "#                                  Mars, its holder's at its other colonies there (owner,",
           "#                                  2026-11-24; sr_site_shares); its own alone while occupied",
           "#   sr_site_marines_share_<key>    the crewed share of the country whose marines stand there",
           "#                                  (the occupier's while occupied, else the holder's; 1 for",
           "#                                  none): space forces personnel design § 4",
           "#   sr_site_marines_mult_<key>     the Training Grounds' weight on the marines standing there",
           "#                                  (sr_marine_training_mult of the same country; 1 for none;",
           "#                                  the owner, 2026-11-24)",
           "#   sr_site_garrison_need_<key>    the marines a seizure must exceed: those, at that share",
           "#                                  and that weight, and the militia",
           "#   sr_site_assault_toll_<key>     the attacker's marines a seizure kills: half the need",
           "#                                  (sr_assault_loss_share; design § 5.2)",
           "#   sr_site_assault_need_<key>     the need and the toll: what the closing-in marines, at",
           "#                                  their own share and weight, must exceed",
           "#   sr_site_def_staffed_<key>      its Defences levels at its staffing and its holder's",
           "#                                  crewed share (PERSONNEL_TYPES)",
           "#   sr_site_port_crewed_<key>      its Spaceport levels at that share (the repairs')",
           "#   sr_site_def_others_<key>       ... the holder's at its other colonies on the same world",
           "#   sr_site_def_shared_<key>       ... the two: the Defences that fire for it",
           "#   sr_site_def_shared_levels_<key> the same in levels, unstaffed (the panel's)",
           "#   sr_site_def_fire_<key>         those Defences' fire on fleets closing in: 15 a level x",
           "#                                  1.5 (+25% Orbital Weapon Platforms, its holder's) x",
           "#                                  its own integrity; nothing while occupied. The combat",
           "#                                  pass splits it over every colony of the holder's on the",
           "#                                  world under attack (sr_cb_c_shared_<key>)",
           "#   sr_site_hardness_<key>         50 + 50 a Defences level of its own, + 50 x",
           "#                                  sr_def_shared_hardness_share a level of the others'",
           "#   sr_site_target_strength_<key>  what draws a closing-in fleet's defence fire from",
           "#                                  stationed hostiles: its own Defences and its hull",
           "#   sr_site_ws_weight_<key>        its weight in war support, 0.1 to 0.25 by its people"]
    for site in SITES:
        k = site.key
        mates = world_mates(site)
        shares = {t.key: f"sr_site_shares = {{ A = {k} B = {t.key} }}" for t in mates}
        out += _opt_var(f"sr_site_marines_value_{k}", f"sr_site_marines_{k}")
        out += [f"sr_site_shared_marines_{k} = {{", f"\tvalue = sr_site_marines_value_{k}",
                *[f"\tif = {{ limit = {{ {shares[t.key]} }} add = sr_site_marines_value_{t.key} }}" for t in mates],
                "}",
                f"sr_site_def_staffed_{k} = {{ value = sr_site_def_value_{k} multiply = sr_site_staffing_{k} "
                f"multiply = sr_site_pers_share_{k} }}",
                # A Spaceport repairs at its personnel's share (gen_space_fleets'
                # sr_loc_port_level_<loc>); it docks with a level of any staff.
                f"sr_site_port_crewed_{k} = {{ value = sr_site_port_value_{k} multiply = sr_site_pers_share_{k} }}"]
        if mates:
            out += [f"sr_site_def_others_{k} = {{", "\tvalue = 0",
                    *[f"\tif = {{ limit = {{ {shares[t.key]} }} add = sr_site_def_staffed_{t.key} }}" for t in mates],
                    "}",
                    f"sr_site_def_shared_{k} = {{ value = sr_site_def_staffed_{k} add = sr_site_def_others_{k} }}",
                    f"sr_site_def_shared_levels_{k} = {{", f"\tvalue = sr_site_def_value_{k}",
                    *[f"\tif = {{ limit = {{ {shares[t.key]} }} add = sr_site_def_value_{t.key} }}" for t in mates],
                    "}"]
        else:
            out += [f"sr_site_def_shared_{k} = {{ value = sr_site_def_staffed_{k} }}",
                    f"sr_site_def_shared_levels_{k} = {{ value = sr_site_def_value_{k} }}"]
        out += [f"sr_site_integrity_value_{k} = {{",
                "\tvalue = sr_integrity_full",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_integrity_{k} }} value = global_var:sr_site_integrity_{k} }}",
                "}",
                f"sr_site_militia_value_{k} = {{",
                f"\tvalue = sr_site_pop_value_{k}",
                "\tdivide = sr_militia_people",
                "\tfloor = yes",
                "\tmin = 1",
                "}",
                f"sr_site_marines_share_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ exists = global_var:sr_site_occupier_{k} }} global_var:sr_site_occupier_{k} = {{ add = sr_pers_share_value }} }}",
                f"\telse_if = {{ limit = {{ exists = global_var:sr_site_holder_{k} }} global_var:sr_site_holder_{k} = {{ add = sr_pers_share_value }} }}",
                "\telse = { add = 1 }",
                "}",
                f"sr_site_marines_mult_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ exists = global_var:sr_site_occupier_{k} }} global_var:sr_site_occupier_{k} = {{ add = sr_marine_training_mult }} }}",
                f"\telse_if = {{ limit = {{ exists = global_var:sr_site_holder_{k} }} global_var:sr_site_holder_{k} = {{ add = sr_marine_training_mult }} }}",
                "\telse = { add = 1 }",
                "}",
                "# A seizure must exceed the garrison (shared on the Moon and Mars), at its",
                "# owner's crewed share and Training Grounds' weight, and the militia; a",
                "# liberation, the occupier's garrison alone (its people are the holder's). A",
                "# colony held by force has no militia for its holder: it is fighting it (owner,",
                "# 2026-11-25).",
                f"sr_site_garrison_need_{k} = {{",
                f"\tvalue = sr_site_shared_marines_{k}",
                f"\tmultiply = sr_site_marines_share_{k}",
                f"\tmultiply = sr_site_marines_mult_{k}",
                f"\tif = {{ limit = {{ NOT = {{ has_global_variable = sr_site_occupier_{k} }} "
                f"NOT = {{ has_global_variable = sr_site_resisting_{k} }} }} add = sr_site_militia_value_{k} }}",
                "}",
                *_hold_values(site, mates, shares),
                f"sr_site_assault_toll_{k} = {{ value = sr_site_garrison_need_{k} multiply = sr_assault_loss_share }}",
                f"sr_site_assault_need_{k} = {{ value = sr_site_garrison_need_{k} add = sr_site_assault_toll_{k} }}",
                # Defences run at the colony's staffing, as every crewed level does
                # (colony people design § 4.1; the final review of #1958: with slots
                # gone, unstaffed Defences at full strength had no limit). The
                # others' fire falls with this colony's integrity too, so a long
                # siege of an undefended neighbour under full fire can't cost an
                # attacker more than the fortress itself (owner, 2026-11-24).
                f"sr_site_def_fire_{k} = {{",
                "\tvalue = 0",
                "\tif = {",
                f"\t\tlimit = {{ NOT = {{ has_global_variable = sr_site_occupier_{k} }} sr_site_def_shared_{k} > 0 }}",
                f"\t\tvalue = sr_site_def_shared_{k}",
                "\t\tmultiply = sr_def_strength_per_level",
                "\t\tmultiply = sr_def_fire_factor",
                f"\t\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= {{ has_technology_researched = orbital_weapon_platforms }} }} "
                "multiply = 1.25 }",
                f"\t\tmultiply = {{ value = sr_site_integrity_value_{k} divide = sr_integrity_full }}",
                "\t}",
                "}",
                f"sr_site_hardness_{k} = {{",
                *([f"\tvalue = sr_site_def_others_{k}", "\tmultiply = sr_def_shared_hardness_share",
                   f"\tadd = sr_site_def_staffed_{k}"] if mates else [f"\tvalue = sr_site_def_staffed_{k}"]),
                "\tmultiply = sr_def_hardness_per_level",
                "\tadd = sr_def_hardness_base",
                "}",
                f"sr_site_target_strength_{k} = {{",
                f"\tvalue = sr_site_def_staffed_{k}",
                "\tmultiply = sr_def_strength_per_level",
                "\tadd = sr_def_hull_strength",
                "}",
                f"sr_site_ws_weight_{k} = {{",
                f"\tvalue = sr_site_pop_value_{k}",
                "\tdivide = sr_ws_colony_full_people",
                "\tmax = 1",
                "\tmultiply = sr_ws_colony_growth",
                "\tadd = sr_ws_colony_base",
                "}"]
    out += ["", "# Country scope: war support from occupied colonies (design § 10), a beat: each",
            "# world THIS occupies from a holder it is at war with, less each of its own an",
            "# enemy occupies. The fleets' month stores it (sr_ws_colonies_net), so the",
            "# injection reads one variable.",
            "sr_ws_colonies_sum = {", "\tvalue = 0"]
    for site in SITES:
        k = site.key
        out += [f"\tif = {{ limit = {{ global_var:sr_site_occupier_{k} ?= this global_var:sr_site_holder_{k} ?= {{ has_war_with = root }} }} "
                f"add = sr_site_ws_weight_{k} }}",
                f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= this global_var:sr_site_occupier_{k} ?= {{ has_war_with = root }} }} "
                f"subtract = sr_site_ws_weight_{k} }}"]
    out.append("}")
    return out


def _hold_values(site: Site, mates: list[Site], shares: dict[str, str]) -> list[str]:
    """A colony held at the break level by force (sr_site_hold; owner, 2026-11-25),
    holder scope:
      sr_site_hold_people_<key>   its people and, on the Moon and Mars, those of our other
                                  colonies there held at the break level
      sr_site_hold_need_<key>     the battalions they need: a sr_hold_people_per_battalion
      sr_site_hold_marines_<key>  our marines there, shared on the Moon and Mars, at our
                                  crewed share
      sr_site_hold_loss_<key>     the battalions it costs a month: sr_hold_loss_per_excess a
                                  point a month its terms run past the break level's
                                  settling (sr_aut_break_level x sr_aut_settle_rate)
      sr_site_hold_world_loss_<key> the same for every colony of ours held there
      sr_site_hold_months_<key>   the months our marines hold at that loss, whole;
                                  sr_hold_months_none while they lose nothing"""
    k = site.key
    held = {t.key: f"{shares[t.key]} has_global_variable = sr_site_resisting_{t.key}" for t in mates}
    return [f"sr_site_hold_people_{k} = {{", f"\tvalue = sr_site_pop_value_{k}",
            *[f"\tif = {{ limit = {{ {held[t.key]} }} add = sr_site_pop_value_{t.key} }}" for t in mates],
            "}",
            f"sr_site_hold_need_{k} = {{ value = sr_site_hold_people_{k} divide = sr_hold_people_per_battalion }}",
            f"sr_site_hold_marines_{k} = {{ value = sr_site_shared_marines_{k} multiply = sr_site_marines_share_{k} }}",
            f"sr_site_hold_loss_{k} = {{",
            f"\tvalue = sr_site_aut_pressure_{k}",
            "\tsubtract = { value = sr_aut_break_level multiply = sr_aut_settle_rate }",
            "\tmin = 0",
            "\tmultiply = sr_hold_loss_per_excess",
            "}",
            f"sr_site_hold_world_loss_{k} = {{", f"\tvalue = sr_site_hold_loss_{k}",
            *[f"\tif = {{ limit = {{ {held[t.key]} }} add = sr_site_hold_loss_{t.key} }}" for t in mates],
            "}",
            f"sr_site_hold_months_{k} = {{",
            "\tvalue = sr_hold_months_none",
            "\tif = {",
            f"\t\tlimit = {{ sr_site_hold_world_loss_{k} > 0 }}",
            f"\t\tvalue = sr_site_hold_marines_{k}",
            f"\t\tsubtract = sr_site_hold_need_{k}",
            f"\t\tdivide = {{ value = sr_site_hold_world_loss_{k} multiply = sr_site_marines_share_{k} min = 0.001 }}",
            "\t\tmin = 0",
            "\t\tmax = sr_hold_months_none",
            "\t\tfloor = yes",
            "\t}",
            "}"]


def render_overview_display() -> list[str]:
    """The colonization overview's alert cells and the Solar System filter
    (audit SPC-6, SPC-7). Read by the GUI only."""
    out = ["",
           "# The Solar System list's filter (audit SPC-7): 1 while the world is one our",
           "# next colony fleet can go to (or our target), ours, or one a fleet is bound for;",
           "# and how many such worlds each location and the whole system has."]
    for site in SITES:
        k = site.key
        out += [f"sr_disp_ss_shown_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ OR = {{ sr_disp_site_target_{k} >= 1 sr_disp_site_{k} = 1 sr_disp_site_inbound_{k} >= 1 }} }} value = 1 }}",
                "}"]
    for loc in LOCATIONS:
        out += [f"sr_disp_ss_filtered_{loc} = {{", "\tvalue = 0"]
        out += [f"\tadd = sr_disp_ss_shown_{s.key}" for s in SITES if s.location == loc]
        out.append("}")
    out += ["sr_disp_ss_filtered = {", "\tvalue = 0"]
    out += [f"\tadd = sr_disp_ss_filtered_{loc}" for loc in LOCATIONS]
    out += ["}",
            "",
            "# The colony target popup (UI pass design § 5): 1 while we can target the",
            "# world (or it is our target); how many such worlds each location and the",
            "# whole system has."]
    for site in SITES:
        k = site.key
        out += [f"sr_disp_tp_shown_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ sr_disp_site_target_{k} >= 1 }} value = 1 }}",
                "}"]
    for loc in LOCATIONS:
        out += [f"sr_disp_tp_count_{loc} = {{", "\tvalue = 0"]
        out += [f"\tadd = sr_disp_tp_shown_{s.key}" for s in SITES if s.location == loc]
        out.append("}")
    out += ["sr_disp_tp_count = {", "\tvalue = 0"]
    out += [f"\tadd = sr_disp_tp_count_{loc}" for loc in LOCATIONS]
    out += ["}",
            "",
            "# The overview's Colonies cell (audit SPC-6): our colonies at or past the",
            "# autonomy that demands self-government (sr_aut_ask_level), with the people to.",
            "sr_disp_aut_restless_count = {", "\tvalue = 0"]
    out += [f"\tif = {{ limit = {{ global_var:sr_site_holder_{s.key} ?= this sr_site_autonomy_value_{s.key} >= sr_aut_ask_level "
            f"sr_site_peopled_{s.key} = yes }} add = 1 }}"
            for s in SITES]
    out += ["}",
            "# ... less the one the cell names.",
            "sr_disp_aut_restless_more = { value = sr_disp_aut_restless_count subtract = 1 min = 0 }",
            "",
            "# The overview's Crews cell (colony people design § 10): our colonies whose people",
            "# can't crew all their crewed module levels.",
            "sr_disp_understaffed_count = {", "\tvalue = 0"]
    out += [f"\tif = {{ limit = {{ global_var:sr_site_holder_{s.key} ?= this sr_site_crew_needed_{s.key} > sr_site_crews_{s.key} }} "
            "add = 1 }" for s in SITES]
    out += ["}",
            "",
            "# Our Habitat share, in percent: what a Habitat would hold of a world's starting",
            "# room were the world ours (the Solar System hovers).",
            f"sr_disp_our_hab_share = {{ value = {HABITAT_BASE_SHARE} add = modifier:{HABITAT_MODIFIER} multiply = 100 round = yes }}",
            "",
            "# Our next colony fleet's target (var:sr_cf_target, a world's index): its Habitat",
            "# cap and the people and crews it would hold there (the target line's hover).",
            ]
    for name, src in (("hab_cap", "sr_disp_ss_hab_cap"), ("people_at_cap", "sr_disp_ss_people_at_cap"),
                      ("crews_at_cap", "sr_disp_ss_crews_at_cap")):
        out += [f"sr_disp_cf_target_{name} = {{", "\tvalue = 0", "\tif = {", "\t\tlimit = { has_variable = sr_cf_target }"]
        out += [f"\t\t{'if' if n == 0 else 'else_if'} = {{ limit = {{ var:sr_cf_target = {s.index} }} value = {src}_{s.key} }}"
                for n, s in enumerate(SITES)]
        out += ["\t}", "}"]
    return out


def render_overview_effects() -> list[str]:
    """Display only: the overview's Colonies cell lists the colonies demanding
    self-government by name (sr_colony_overview_sgui, op 1), at the root's scope,
    so the lines print in order (gotcha #18)."""
    def restless(k):
        return (f"global_var:sr_site_holder_{k} ?= this sr_site_autonomy_value_{k} >= sr_aut_ask_level"
                f" sr_site_peopled_{k} = yes")
    out = ["# ===== The colonization overview's lists (audit SPC-6; display only) =====",
           "# Country scope: one line per colony of ours at or past sr_aut_ask_level with",
           "# sr_free_colony_minimum people or more, or",
           "# the line that none is.",
           "sr_ov_list_restless = {"]
    for site in panel_order():
        out += ["\tif = {", f"\t\tlimit = {{ {restless(site.key)} }}",
                f"\t\tcustom_tooltip = sr_site_name_{site.key}", "\t}"]
    out += ["\tif = {", "\t\tlimit = {", "\t\t\tNOT = {", "\t\t\t\tOR = {"]
    out += [f"\t\t\t\t\tAND = {{ {restless(s.key)} }}" for s in SITES]
    out += ["\t\t\t\t}", "\t\t\t}", "\t\t}",
            "\t\tcustom_tooltip_no_bullet = je_space_race_widget_ovc_colonies_line_none", "\t}", "}"]
    return out


def render_autonomy_display() -> list[str]:
    out = ["",
           "# Colony Autonomy (slice 5 design § 9), per world:",
           "#   sr_disp_site_aut_<key>        its autonomy, whole",
           "#   sr_disp_site_aut_drift_<key>  its drift a month, ours only (0 otherwise)",
           "#   sr_disp_site_aut_status_<key> 0 nothing, 1 chartered, 2 garrisoned, 3 both",
           "#   sr_disp_site_held_<key>       1 while ours and held at the break level by force",
           "#                                 (sr_site_hold): the status cell says so instead",
           "#   sr_disp_hold_<fig>_<key>      a hold's figures, ours only: marines, need, loss",
           "#                                 (the world's) a month, months it holds, and 1 while",
           "#                                 it loses nothing (steady)",
           "#   sr_disp_def_need_<key>        the marines it needs, ours only (the owner, 2026-12-04:",
           "#                                 beside its status): the battalions a hold of it at the",
           "#                                 break level takes, whole, and at least",
           "#                                 sr_garrison_marines_needed while a Garrison order waits",
           "#   sr_disp_def_need_short_<key>  1 while a garrison or a hold waits on more than stand there",
           "#   sr_disp_free_<key>            1 while it is a free colony",
           "#   sr_disp_free_ties_<key>       our ties with it, whole",
           "#   sr_disp_free_supplied_<key>   1 while we supply it"]
    for site in SITES:
        k = site.key
        out += [f"sr_disp_site_aut_{k} = {{", f"\tvalue = sr_site_autonomy_value_{k}", "\tfloor = yes", "}",
                f"sr_disp_site_aut_drift_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= this }} value = sr_site_aut_drift_{k} }}",
                "}",
                f"sr_disp_site_aut_status_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_charter_{k} }} add = 1 }}",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_garrison_{k} }} add = 2 }}",
                "}",
                f"sr_disp_site_held_{k} = {{ value = 0 if = {{ limit = {{ global_var:sr_site_holder_{k} ?= this "
                f"has_global_variable = sr_site_resisting_{k} }} value = 1 }} }}",
                *[f"sr_disp_hold_{fig}_{k} = {{ value = 0 if = {{ limit = {{ global_var:sr_site_holder_{k} ?= this "
                  f"has_global_variable = sr_site_resisting_{k} }} value = {val} }} }}"
                  for fig, val in (("marines", f"sr_site_hold_marines_{k}"), ("need", f"sr_site_hold_need_{k}"),
                                   ("loss", f"sr_site_hold_world_loss_{k}"), ("months", f"sr_site_hold_months_{k}"))],
                f"sr_disp_hold_steady_{k} = {{ value = 0 if = {{ limit = {{ global_var:sr_site_holder_{k} ?= this "
                f"has_global_variable = sr_site_resisting_{k} sr_site_hold_world_loss_{k} <= 0 }} value = 1 }} }}",
                f"sr_disp_def_need_{k} = {{",
                "\tvalue = 0",
                "\tif = {",
                f"\t\tlimit = {{ global_var:sr_site_holder_{k} ?= this }}",
                f"\t\tvalue = sr_site_hold_need_{k}",
                "\t\tceiling = yes",
                f"\t\tif = {{ limit = {{ has_global_variable = sr_site_garrison_due_{k} }} min = sr_garrison_marines_needed }}",
                "\t}",
                "}",
                f"sr_disp_def_need_short_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= this has_global_variable = sr_site_garrison_due_{k} "
                f"sr_site_shared_marines_{k} < sr_garrison_marines_needed }} value = 1 }}",
                f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= this has_global_variable = sr_site_resisting_{k} "
                f"sr_site_hold_marines_{k} < sr_site_hold_need_{k} }} value = 1 }}",
                "}",
                f"sr_disp_free_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_free_{k} }} value = 1 }}",
                "}",
                f"sr_disp_free_ties_{k} = {{", f"\tvalue = sr_free_ties_value_{k}", "\tfloor = yes", "}",
                f"sr_disp_free_supplied_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_variable = sr_free_supply_{k} }} value = 1 }}",
                "}"]
    out += ["",
            "# What a colony builds of its own (design § 4.3): its points toward a module, whole,",
            "# and a month's, ours only."]
    for site in SITES:
        k = site.key
        out += [f"sr_disp_site_self_{k} = {{ value = sr_site_self_value_{k} floor = yes }}",
                f"sr_disp_site_self_rate_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= this }} value = sr_site_self_rate_{k} }}",
                "}"]
    out += ["",
            "# A colony's autonomy drift by term (audit SPC-15: its drift hover lists its own",
            "# terms): its people, its distance by our drive, a year without contact, and 1",
            "# while it has too few people for any of them to count (sr_disp_aut_unpeopled). The",
            "# country's terms (a war, a colony we destroyed) are sr_disp_aut_war and",
            "# sr_disp_aut_destroyed; the flat ones are constants."]
    for site in SITES:
        k = site.key
        out += [f"sr_disp_aut_people_{k} = {{ value = sr_site_pop_value_{k} divide = 10000 multiply = sr_aut_per_10k_people "
                f"if = {{ limit = {{ {EXPANSION_ON} = yes }} add = sr_site_aut_econ_{k} }} }}",
                f"sr_disp_aut_distance_{k} = {{ value = sr_transit_months_{transit_body(site)} multiply = sr_aut_per_transit_month max = sr_aut_distance_cap }}",
                f"sr_disp_aut_nocontact_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ sr_site_months_since_contact_{k} > sr_aut_no_contact_months }} value = 1 }}",
                "}",
                f"sr_disp_aut_settle_{k} = {{ value = sr_site_autonomy_value_{k} multiply = sr_aut_settle_rate multiply = -1 }}",
                f"sr_disp_aut_admin_{k} = {{ value = sr_site_admin_staffed_{k} multiply = sr_aut_per_admin_level }}",
                f"sr_disp_aut_unpeopled_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ NOT = {{ sr_site_peopled_{k} = yes }} }} value = 1 }}",
                "}",
                f"sr_disp_aut_target_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= this }} value = sr_site_aut_pressure_{k} divide = sr_aut_settle_rate }}",
                "\tmin = 0",
                "\tmax = sr_aut_break_level",
                "\tfloor = yes",
                "}"]
    out += ["",
            "# A world's drift hover shows a Sabotage Colony operation's term while it is the",
            "# colony struck (1), and our colonies' agitation from abroad while there is any",
            "# (sr_disp_aut_agitated): the pressure's covert terms (owner, 2026-12-04)."]
    for site in SITES:
        k = site.key
        out += [f"sr_disp_aut_sabotaged_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ global_var:sr_site_holder_{k} ?= this var:sr_cov_push_sabotage_site ?= {site.index} "
                "has_variable = sr_cov_push_sabotage_aut } value = 1 }",
                "}"]
    out += ["sr_disp_aut_agitation = {", "\tvalue = 0",
            "\tif = { limit = { has_variable = sr_cov_push_agitation } value = var:sr_cov_push_agitation }", "}",
            "sr_disp_aut_agitated = {", "\tvalue = 0",
            "\tif = { limit = { has_variable = sr_cov_push_agitation var:sr_cov_push_agitation > 0 } value = 1 }", "}",
            "sr_disp_aut_sabotage = {", "\tvalue = 0",
            "\tif = { limit = { has_variable = sr_cov_push_sabotage_aut } value = var:sr_cov_push_sabotage_aut }", "}",
            "# The share of the struck colony's people lost a month, in percent.",
            "sr_disp_aut_sabotage_pct = {", "\tvalue = 0",
            "\tif = { limit = { has_variable = sr_cov_push_sabotage_share } value = var:sr_cov_push_sabotage_share multiply = 100 }", "}"]
    out += ["sr_disp_aut_war = {", "\tvalue = 0", "\tif = { limit = { is_at_war = yes } value = 1 }", "}",
            "sr_disp_aut_destroyed = {", "\tvalue = 0",
            "\tif = { limit = { has_variable = sr_destroyed_colony_until var:sr_destroyed_colony_until > te_history_month_index } value = 1 }",
            "}"]
    out += ["",
            "# The top-bar alerts on colony autonomy (te_space_race_alerts.txt): the colony each",
            "# names (sr_aut_alert_<kind>_site, sr_aut_alert_refresh's), its autonomy now and in",
            "# sr_aut_alert_months at today's pressure, whole; and how many more there are."]
    for kind, _level, _cond in AUTONOMY_ALERTS:
        site_var = f"sr_aut_alert_{kind}_site"
        for fig, src, clamp in (("now", "sr_site_autonomy_value_{k}", []),
                                ("ahead", "sr_site_aut_ahead_{k}", ["\tmin = 0", "\tmax = sr_aut_break_level"])):
            out += [f"sr_aut_alert_{kind}_{fig} = {{", "\tvalue = 0", "\tif = {",
                    f"\t\tlimit = {{ has_variable = {site_var} }}",
                    *["\t" + line for line in _index_chain(f"var:{site_var}", "value = " + src)],
                    "\t}", *clamp, "\tfloor = yes", "}"]
        out += [f"sr_aut_alert_{kind}_more = {{", "\tvalue = 0",
                f"\tif = {{ limit = {{ has_variable = sr_aut_alert_{kind}_n }} value = var:sr_aut_alert_{kind}_n subtract = 1 }}",
                "\tmin = 0", "}"]
    out += ["", "# The free colonies, for the section's empty note.",
            "sr_disp_free_count = {", "\tvalue = 0"]
    out += [f"\tif = {{ limit = {{ has_global_variable = sr_site_free_{s.key} }} add = 1 }}" for s in SITES]
    out.append("}")
    return out


def _free_row(site: Site) -> list[str]:
    k = site.key
    supplied = f"sr_disp_free_supplied_{k}"
    out = ["\t\tte_sr_free_row = {"]
    out += _override("free_visible", f'visible = "[{_eq(f"sr_disp_free_{k}", 1)}]"')
    out += _override("free_icon", f'texture = "gfx/interface/icons/space_race_icons/colony_{site.kind}.dds"')
    out += _override("free_name", f'text = "sr_site_name_{k}"')
    # A figure under its own hover, in its value color.
    out += _override("free_people", f'raw_text = "#v [{_sv(f"sr_disp_site_pop_{k}")}|K]#!"')
    out += _override("free_ties", f'raw_text = "[{_sv(f"sr_disp_free_ties_{k}")}|0]"')
    out += _override("free_supply_button",
                     f'enabled = "{_sgui_call("sr_free_supply_sgui", "IsValid", site)}"',
                     f'onclick = "{_sgui_call("sr_free_supply_sgui", "Execute", site)}"',
                     f'tooltip = "{_reasoned("sr_free_supply_sgui", _site_scope(site))}"')
    out += _override("free_supply_visible", f'visible = "[{_eq(supplied, 0)}]"')
    out += _override("free_stop_visible", f'visible = "[{_eq(supplied, 1)}]"')
    return out + ["\t\t}"]


def render_display() -> str:
    out = [HEADER.rstrip("\n"),
           "# The panel's Solar System rows (gui/journal_entry_widgets/space_race_widget.gui,",
           "# te_sr_sec_solar_system), from gen_solar_sites.SITES. Read by the GUI only,",
           "# as space_race_display_values.txt's sr_disp_* are. 0 unclaimed, 1 ours,",
           "# 2 another's (its capital snapshot to show), 3 another's without one,",
           "# 4 a free colony (slice 5 design § 9), 5 occupied, 6 ruined (slice 6 design § 16).",
           "# The viewer's scope."]
    for site in SITES:
        k = site.key
        out += [f"sr_disp_site_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_occupier_{k} }} value = 5 }}",
                f"\telse_if = {{ limit = {{ global_var:sr_site_holder_{k} ?= this }} value = 1 }}",
                f"\telse_if = {{ limit = {{ has_global_variable = sr_site_holder_{k} has_variable = sr_ss_cap_{k} }} value = 2 }}",
                f"\telse_if = {{ limit = {{ has_global_variable = sr_site_holder_{k} }} value = 3 }}",
                f"\telse_if = {{ limit = {{ has_global_variable = sr_site_free_{k} }} value = 4 }}",
                f"\telse_if = {{ limit = {{ has_global_variable = sr_site_ruined_{k} }} value = 6 }}",
                "}"]
    # The Colonies figure counts worlds, not specializations: a module raises
    # the second specialization too, so both <modifier>_held records can be set
    # and the sum of the per-specialization sr_disp_colony_* read 41 of 40
    # (#2054). One test a world, on the records the Colonies rows' hovers read.
    out += ["",
            "# Colonies held, in worlds (the overview's Colonies cell, Colonies Held above the",
            "# list, the count over the Colonies window's): one for each world where either of",
            "# its two specializations is held. A module can raise both, so the per-",
            "# specialization sr_disp_colony_* are not summed; this never passes",
            "# sr_sites_world_count (#2054).",
            "sr_disp_colonies_held = {", "\tvalue = 0"]
    for site in SITES:
        a, b = spec_modifiers(site)
        out.append(f"\tif = {{ limit = {{ OR = {{ has_variable = {a}_held has_variable = {b}_held }} }} add = 1 }}")
    out += ["}"]
    out += ["",
            "# 1 where one of the solar expansion's sites is drawn on the maps and lists: while the",
            "# expansion is on, and one settled before it was switched off."]
    out += [f"sr_disp_drawn_{s.key} = {{ value = 0 if = {{ limit = {{ OR = {{ {EXPANSION_ON} = yes "
            f"has_global_variable = sr_colony_{s.key} }} }} value = 1 }} }}" for s in SITES if in_expansion(s)]
    out += ["",
            "# Colony fleets and population (slices 2-3 design §§ 3, 8, 10), per world:",
            "#   sr_disp_site_target_<key>         2 our target, 1 we may target it now, 0 neither",
            "#   sr_disp_site_inbound_<key>        fleets on their way there",
            "#   sr_disp_site_inbound_months_<key> months until the first lands",
            "#   sr_disp_site_inbound_ours_<key>   1 when the first is ours",
            "#   sr_disp_site_pop_<key>            its people, whole",
            "#   sr_disp_site_pop_fill_<key>       how full the room is: 0 roomy, 1 plain, 2 nearly full",
            "#   sr_disp_site_prio_<key>           our priority for it: 0 Closed, 1 Low, 2 Normal, 3 High"]
    for site in SITES:
        k = site.key
        out += [f"sr_disp_site_target_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_variable = sr_cf_target var:sr_cf_target = {site.index} }} value = 2 }}",
                f"\telse_if = {{ limit = {{ sr_solar_colonization_running = yes sr_cf_targetable_{k} = yes }} value = 1 }}",
                "}",
                f"sr_disp_site_inbound_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_inbound_{k} }} value = global_var:sr_site_inbound_{k} }}",
                "}",
                f"sr_disp_site_inbound_months_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_global_variable = sr_site_inbound_first_{k} }} "
                f"value = global_var:sr_site_inbound_first_{k} subtract = te_history_month_index }}",
                "\tmin = 0",
                "}",
                f"sr_disp_site_inbound_ours_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ global_var:sr_site_inbound_by_{k} ?= this }} value = 1 }}",
                "}",
                f"sr_disp_site_pop_{k} = {{",
                f"\tvalue = sr_site_pop_value_{k}",
                "\tfloor = yes",
                "}",
                # The People view's color for it: how full the colony is, 0 roomy
                # (green), 1 plain, 2 nearly full or past it (yellow).
                f"sr_disp_site_pop_fill_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ sr_site_fill_{k} >= {PEOPLE_FULL_FROM} }} value = 2 }}",
                f"\telse_if = {{ limit = {{ sr_site_fill_{k} >= {PEOPLE_ROOMY_BELOW} }} value = 1 }}",
                "}",
                f"sr_disp_site_prio_{k} = {{",
                "\tvalue = 2",
                f"\tif = {{ limit = {{ has_variable = sr_emig_prio_{k} }} value = var:sr_emig_prio_{k} }}",
                "}"]
    out += ["",
            "# The lunar world our Moon Landing named (design § 3.4), for its Solar System",
            "# hover: 1 while its -25% is ours (sr_site_landing_discount_tt); 2 under races",
            "# only while it isn't our Target, which alone pays the discount there",
            "# (sr_site_landing_discount_target_tt)."]
    index = {s.key: s.index for s in SITES}
    for k, var in LANDING_SITES.items():
        out += [f"sr_disp_site_landing_{k} = {{",
                "\tvalue = 0",
                "\tif = {",
                f"\t\tlimit = {{ has_variable = {var} }}",
                "\t\tvalue = 1",
                "\t\tif = {",
                "\t\t\tlimit = {",
                "\t\t\t\tNOT = { sr_colonies_contested_enabled = yes }",
                f"\t\t\t\tNOT = {{ AND = {{ has_variable = sr_cf_target var:sr_cf_target = {index[k]} }} }}",
                "\t\t\t}",
                "\t\t\tvalue = 2",
                "\t\t}",
                "\t}",
                "}"]
    out += ["",
            "# Per fleet slot (Colony Fleets): 1 while it flies, the months until it lands,",
            "# the share of its flight behind it, the year it lands."]
    for n in range(1, FLEET_SLOTS + 1):
        out += [f"sr_disp_cf_slot_{n} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_variable = sr_cf_{n}_site has_variable = sr_cf_{n}_arrive }} value = 1 }}",
                "}",
                f"sr_disp_cf_slot_{n}_months = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_variable = sr_cf_{n}_arrive }} value = var:sr_cf_{n}_arrive subtract = te_history_month_index }}",
                "\tmin = 0",
                "}",
                # the share of its flight behind it (the slot's track)
                f"sr_disp_cf_slot_{n}_frac = {{",
                "\tvalue = 0",
                "\tif = {",
                f"\t\tlimit = {{ has_variable = sr_cf_{n}_arrive has_variable = sr_cf_{n}_depart }}",
                "\t\tvalue = te_history_month_index",
                f"\t\tsubtract = var:sr_cf_{n}_depart",
                "\t\t# a lunar fleet lands the month it leaves: never a division by nothing",
                f"\t\tdivide = {{ value = var:sr_cf_{n}_arrive subtract = var:sr_cf_{n}_depart min = 1 }}",
                "\t}",
                "\tmin = 0",
                "\tmax = 1",
                "}",
                f"sr_disp_cf_slot_{n}_year = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_variable = sr_cf_{n}_arrive }} value = var:sr_cf_{n}_arrive divide = 12 }}",
                "\tfloor = yes",
                "}"]
    out += ["",
            "# The module queue (slice 4 design § 5), per place: 1 while it holds an entry."]
    for n in range(1, QUEUE_SLOTS + 1):
        out += [f"sr_disp_mq_{n} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ has_variable = sr_mq_{n}_site }} value = 1 }}",
                "}"]
    out += ["# The queue's length (the overview's Modules cell, audit SPC-6).",
            "sr_disp_mq_count = {", "\tvalue = 0"]
    out += [f"\tadd = sr_disp_mq_{n}" for n in range(1, QUEUE_SLOTS + 1)]
    out += ["}"]
    out += ["",
            "# Modules (slice 4 design § 11), per world:",
            "#   sr_disp_mod_pending_<type>_<key>  our queue of the type and every shipment of it on its way",
            "#   sr_disp_site_staffing_<key>       the colony's staffing, in percent",
            "#   sr_site_crews_planned_<key>       the crews needed once our queue and shipments land",
            "#   sr_disp_site_crews_fit_<key>      the crews against that: 0 spare, 1 exact, 2 short"]
    for site in SITES:
        k = site.key
        for t in ("a", "b", *generic_types(site)):
            out += [f"sr_disp_mod_pending_{t}_{k} = {{",
                    "\tvalue = 0",
                    f"\tif = {{ limit = {{ has_variable = sr_mq_{t}_{k} }} add = var:sr_mq_{t}_{k} }}",
                    f"\tif = {{ limit = {{ has_global_variable = sr_site_ship_{t}_{k} }} add = global_var:sr_site_ship_{t}_{k} }}",
                    "}"]
        # Crews needed (the crewed levels less the founding one) against the
        # people's crews, and whether it is short (colony people design § 10).
        out += [f"sr_disp_site_crews_needed_{k} = {{ value = sr_site_crew_needed_{k} }}",
                f"sr_disp_site_crews_{k} = {{ value = sr_site_crews_{k} }}",
                f"sr_disp_site_crews_short_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ sr_site_crew_needed_{k} > sr_site_crews_{k} }} value = 1 }}",
                "}",
                # The People view's Crews color (the owner, 2026-11-23): the crews
                # needed once our queue and every shipment land, against the crews;
                # 0 with crews to spare (green), 1 exactly enough (yellow), 2 short
                # (red). Spare is the + button's crew line, sr_mod_scope_crew_spare.
                f"sr_site_crews_planned_{k} = {{",
                f"\tvalue = sr_mod_crewed_pending_{k}",
                "\tsubtract = 1",
                "\tmin = 0",
                "}",
                f"sr_disp_site_crews_fit_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ sr_site_crews_planned_{k} = sr_site_crews_{k} }} value = 1 }}",
                f"\telse_if = {{ limit = {{ sr_site_crews_planned_{k} > sr_site_crews_{k} }} value = 2 }}",
                "}"]
        out += [f"sr_disp_site_staffing_{k} = {{",
                f"\tvalue = sr_site_staffing_{k}",
                "\tmultiply = 100",
                "\tfloor = yes",
                "}",
                # Habitats against the cap (colony people design § 4.3): ours, counting our
                # queue; the share of the base room each holds, and its people.
                f"sr_disp_site_hab_used_{k} = {{ value = sr_mod_hab_used_{k} }}",
                f"sr_disp_site_hab_cap_{k} = {{ value = sr_site_hab_cap_{k} }}",
                f"sr_disp_mod_past_{k} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ sr_mod_hab_used_{k} > sr_site_hab_cap_{k} }} value = 1 }}",
                "}",
                f"sr_disp_mod_next_hab_cost_{k} = {{ value = sr_mod_next_hab_cost_{k} }}",
                f"sr_disp_site_hab_share_{k} = {{ value = {hab_share_eff(site)} multiply = 100 round = yes }}",
                f"sr_disp_site_hab_people_{k} = {{ value = {hab_share_eff(site)} multiply = sr_site_base_room_{k} }}",
                site_room_display(EBASE, site),
                # Its discoveries' recorded options, 0 for none: the page's boon lines.
                *[line for d in site.discoveries for line in _opt_var(f"sr_disp_site_disc_{d}", f"sr_site_disc_{d}")],
                site_room_display(RESORT, site),
                # Its draw with its Cultural Centers' points (the owner, 2026-11-24).
                f"sr_disp_site_resort_draw_{k} = {{ value = sr_site_resort_draw_{k} }}",
                # Solar System's line under the name: the world's Habitat cap.
                f"sr_disp_ss_hab_cap_{k} = {{ value = {site.slots} }}",
                # ... and, where a destination is picked (the owner; colony people
                # design § 10), the people and crews it would hold at the cap at
                # our share and our crew size.
                f"sr_disp_ss_people_at_cap_{k} = {{ value = sr_site_people_at_cap_{k} floor = yes }}",
                # ... and its people room as ours, the colony target popup's (the owner,
                # 2026-11-22): the table's room at our base room factor.
                f"sr_disp_ss_people_room_{k} = {{ value = {site.room * 1000} multiply = sr_our_room_mult floor = yes }}",
                f"sr_disp_ss_crews_at_cap_{k} = {{",
                f"\tvalue = sr_site_people_at_cap_{k}",
                f"\tdivide = {CREW_PER_LEVEL}",
                f"\tif = {{ limit = {{ has_technology_researched = {AI_CREW_TECH} }} multiply = {CREW_PER_LEVEL // AI_CREW_PER_LEVEL} }}",
                "\tfloor = yes",
                "}"]
    out += render_terra_display()
    out += render_dismantle_display()
    out += render_autonomy_display()
    out += render_economy_display()
    out += render_overview_display()
    out += render_window_display()
    out += [""] + render_confed_display()
    out += render_cf_hold_display()
    out += _ebase_view().render_view_display()
    for b in ROOM_BUILDINGS:
        out += ["", *render_room_display(b)]
    return "\n".join(out) + "\n"


def render_terra_display() -> list[str]:
    """Terraforming's line in the Modules view and its tile on a colony's page
    (era 13 spec § 7.11). The viewer's scope."""
    out = ["", "# Terraforming (era 13 spec § 7.11), per colony on a world that takes it:",
           "#   sr_disp_terra_shown_<key>  1 once we have the technology, or the colony has",
           "#                              levels or levels on their way, or its world work done",
           "#   sr_disp_terra_pct_<key>    the room its world's work has added to it, in percent",
           "#                              of its base",
           "# and per world (world_of):",
           "#   sr_disp_terra_state_<world>  0 no work going on, 1 under way, 2 finished",
           "#   sr_disp_terra_years_<world>  the years left at this month's pace, every colony's",
           "#                                there (under way), at most 999"]
    for w in terra_worlds():
        for site in world_sites(w):
            k = site.key
            out += [f"sr_disp_terra_shown_{k} = {{",
                    "\tvalue = 0",
                    "\tif = {",
                    "\t\tlimit = {",
                    "\t\t\tOR = {",
                    f"\t\t\t\tmodifier:{TERRA_MARKER} = yes",
                    f"\t\t\t\tsr_site_terra_value_{k} > 0",
                    f"\t\t\t\tsr_world_terra_done_value_{w} > 0",
                    f"\t\t\t\tsr_disp_mod_pending_terra_{k} > 0",
                    "\t\t\t}",
                    "\t\t}",
                    "\t\tvalue = 1",
                    "\t}",
                    "}",
                    f"sr_disp_terra_pct_{k} = {{",
                    f"\tvalue = sr_site_terra_share_{k}",
                    "\tmultiply = 100",
                    "\tfloor = yes",
                    "}"]
        out += [f"sr_disp_terra_state_{w} = {{",
                "\tvalue = 0",
                f"\tif = {{ limit = {{ NOT = {{ sr_world_terra_open_{w} = yes }} }} value = 2 }}",
                f"\telse_if = {{ limit = {{ sr_world_terra_rate_{w} > 0 }} value = 1 }}",
                "}",
                f"sr_disp_terra_years_{w} = {{",
                "\tvalue = 0",
                "\tif = {",
                f"\t\tlimit = {{ sr_world_terra_rate_{w} > 0 sr_world_terra_open_{w} = yes }}",
                f"\t\tvalue = sr_world_terra_full_{w}",
                f"\t\tsubtract = sr_world_terra_done_value_{w}",
                f"\t\tdivide = sr_world_terra_rate_{w}",
                "\t\tdivide = 12",
                "\t\tceiling = yes",
                "\t\tmax = 999",
                "\t}",
                "}"]
    return out


def render_window_display() -> list[str]:
    """Mission Control's Next Windows table (colony management design § 6).
    Read by the GUI only."""
    out = ["",
           "# Next Windows (colony management design § 6), per destination, the viewer's scope:",
           "#   sr_disp_win_row_<body>    sr_window_reach_<body>: 1 shown, 2 beyond our drive, 0 neither",
           "#   sr_disp_win_state_<body>  0 any month (no window, or a drive windows don't bind),",
           "#                             1 its window is open, 2 waiting, 3 waiting with propellant",
           "#                             depots (the premium to go now); under Full Colonies with",
           "#                             By Hand dispatch never 3, as a fleet sent By Hand pays no",
           "#                             premium (sr_cf_build_by_hand; #2390)",
           "# and the table's counts."]
    for body in WINDOW_ORDER:
        out.append(f"sr_disp_win_row_{body} = {{ value = sr_window_reach_{body} }}")
        if body in NO_WINDOW:
            out.append(f"sr_disp_win_state_{body} = {{ value = 0 }}")
        else:
            # The premium to go now, shown to +999% at most (its cell's width).
            out.append(f"sr_disp_win_premium_{body} = {{ value = sr_window_premium_country_{body} max = 9.99 }}")
            out += [f"sr_disp_win_state_{body} = {{",
                    "\tvalue = 2",
                    "\tif = { limit = { NOT = { sr_launch_windows_apply = yes } } value = 0 }",
                    f"\telse_if = {{ limit = {{ has_global_variable = sr_window_is_open_{body} }} value = 1 }}",
                    "\telse_if = { limit = { sr_disp_cf_by_hand = 1 } value = 2 }",
                    "\telse_if = { limit = { sr_launch_has_depots = yes } value = 3 }",
                    "}"]
    for name, code in (("shown", 1), ("beyond", 2)):
        out += [f"sr_disp_win_{name} = {{", "\tvalue = 0"]
        out += [f"\tif = {{ limit = {{ sr_disp_win_row_{b} = {code} }} add = 1 }}" for b in WINDOW_ORDER]
        out.append("}")
    out += ["# 1 once the month's windows are worked out (the global monthly pulse).",
            "sr_disp_win_cached = {",
            "\tvalue = 0",
            "\tif = { limit = { has_global_variable = sr_window_cache_month } value = 1 }",
            "}"]
    return out


def render_buildings() -> str:
    out = [HEADER.rstrip("\n"),
           "# One building type per world. Never built (potential is always false): it",
           "# only names the world in Cede Colony's treaty designer",
           "# (common/treaty_articles/124_cede_colony.txt, required_inputs = { building_type }).",
           ""]
    for site in SITES:
        out += [f"{site_building(site)} = {{",
                "\tbuilding_group = bg_sr_colony_sites",
                f'\ticon = "gfx/interface/icons/space_race_icons/colony_{site.kind}.dds"',
                '\tbackground = "gfx/interface/icons/building_icons/backgrounds/building_panel_bg_monuments.dds"',
                "\tcity_type = city",
                "\tlevels_per_mesh = -1",
                "\tbuildable = no",
                "\texpandable = no",
                "\tdownsizeable = no",
                "\tunique = yes",
                "\thas_max_level = yes",
                "\tproduction_method_groups = {",
                "\t\tpmg_sr_site_marker",
                "\t}",
                "\trequired_construction = construction_cost_low",
                "\townership_type = no_ownership",
                "\tpotential = {",
                "\t\talways = no",
                "\t}",
                "\tcan_build_government = {",
                "\t\talways = no",
                "\t}",
                "\tcan_build_private = {",
                "\t\talways = no",
                "\t}",
                "}",
                ""]
    return "\n".join(out)


def render_custom_loc() -> str:
    out = [HEADER.rstrip("\n"),
           "# A world's name from its index (gen_solar_sites.SITES order), for the",
           "# notices (space_race_events.90 / .91 / .92), the Colony Fleets section, the",
           "# module queue, slice 5's events (.93 to .99) and slice 6's (.102 to .107);",
           "# then each queue place's module.",
           "# Each branch has_variable-guarded.",
           ""]
    names = [("sr_site_notice_gained_name", "sr_site_notice_gained"),
             ("sr_site_notice_lost_name", "sr_site_notice_lost"),
             ("sr_site_notice_heir_name", "sr_site_notice_heir"),
             # Colony fleets (slices 2-3 design §§ 3, 8, 11): the target, each slot's
             # world, and the .92 notice's two worlds.
             ("sr_cf_target_name", "sr_cf_target"),
             *[(f"sr_cf_slot_{n}_name", f"sr_cf_{n}_site") for n in range(1, FLEET_SLOTS + 1)],
             ("sr_cf_notice_target_name", "sr_cf_notice_target"),
             ("sr_cf_notice_founded_name", "sr_cf_notice_founded"),
             # The caught notice's world, its own variable (colony ships Stage 3: the
             # caught and the waiting or diverted notices no longer share one).
             ("sr_cf_notice_caught_target_name", "sr_cf_notice_caught_target"),
             # The module queue (slice 4 design § 11): each place's world.
             *[(f"sr_mq_{n}_world_name", f"sr_mq_{n}_site") for n in range(1, QUEUE_SLOTS + 1)],
             # Slice 5's events (design § 10): each one's world.
             ("sr_aut_site_name", "sr_aut_site"),
             ("sr_abandon_site_name", "sr_abandon_site"),
             ("sr_revoke_site_name", "sr_revoke_site"),
             ("sr_freed_site_name", "sr_freed_site"),
             ("sr_petition_site_name", "sr_petition_site"),
             ("sr_life_site_name", "sr_life_site"),
             # Slice 6's events (fleets design § 9): each one's world.
             ("sr_occ_site_name", "sr_occ_site"),
             ("sr_destroyed_site_name", "sr_destroyed_site"),
             ("sr_seized_free_site_name", "sr_seized_free_site"),
             ("sr_garrison_lapsed_site_name", "sr_garrison_lapsed_site"),
             # A colony held at the break level by force (space_race_events.114).
             ("sr_rising_site_name", "sr_rising_site"),
             # The top-bar alerts on colony autonomy (te_space_race_alerts.txt).
             *[(f"sr_aut_alert_{kind}_name", f"sr_aut_alert_{kind}_site") for kind, _l, _c in AUTONOMY_ALERTS]]
    for name, var in names:
        out += [f"{name} = {{", "\ttype = country", "\trandom_valid = no", ""]
        for site in SITES:
            out += ["\ttext = {",
                    "\t\ttrigger = {",
                    f"\t\t\thas_variable = {var}",
                    f"\t\t\tvar:{var} = {site.index}",
                    "\t\t}",
                    f"\t\tlocalization_key = sr_site_name_{site.key}",
                    "\t}"]
        out += ["\ttext = {", "\t\tlocalization_key = sr_site_name_unknown", "\t}", "}", ""]
    # .92's waiting text (colony ships design § 3.4; the review of the colony ships
    # PR): why the fleet could not found its own world, as it stands when the
    # notice shows: claimed, ruined, else closed to us (sr_cf_targetable_<key>).
    out += ["# Why the .92 notice's world can't be founded: claimed, ruined, else closed to us.",
            "sr_cf_notice_target_why = {", "\ttype = country", "\trandom_valid = no", ""]
    for why, flag in (("claimed", "sr_colony"), ("ruined", "sr_site_ruined")):
        for site in SITES:
            out += ["\ttext = {",
                    "\t\ttrigger = {",
                    "\t\t\thas_variable = sr_cf_notice_target",
                    f"\t\t\tvar:sr_cf_notice_target = {site.index}",
                    f"\t\t\thas_global_variable = {flag}_{site.key}",
                    "\t\t}",
                    f"\t\tlocalization_key = space_race_events.92.why_{why}",
                    "\t}"]
    out += ["\ttext = {", "\t\tlocalization_key = space_race_events.92.why_closed", "\t}", "}", ""]
    out += ["# The overview's Colonies cell (audit SPC-6): the first colony of ours, in the",
            "# panel's order, at or past the autonomy that demands self-government, with the",
            "# people to (sr_site_peopled_<key>).",
            "sr_ov_restless_site = {", "\ttype = country", "\trandom_valid = no", ""]
    for site in panel_order():
        k = site.key
        out += ["\ttext = {",
                f"\t\ttrigger = {{ global_var:sr_site_holder_{k} ?= this sr_site_autonomy_value_{k} >= sr_aut_ask_level "
                f"sr_site_peopled_{k} = yes }}",
                f"\t\tlocalization_key = {overview_name_key(site)}",
                "\t}"]
    out += ["\ttext = {", "\t\tlocalization_key = sr_site_name_unknown", "\t}", "}", ""]
    out += _ebase_view().view_custom_loc()
    out += ["# Each queue place's module, from its type code."]
    for n in range(1, QUEUE_SLOTS + 1):
        out += [f"sr_mq_{n}_module_name = {{", "\ttype = country", "\trandom_valid = no", ""]
        for t in ("a", "b", *GENERIC_TYPES):
            out += ["\ttext = {",
                    "\t\ttrigger = {",
                    f"\t\t\thas_variable = sr_mq_{n}_type",
                    f"\t\t\tvar:sr_mq_{n}_type = {MODULE_CODES[t]}",
                    "\t\t}",
                    f"\t\tlocalization_key = sr_mq_module_{t}",
                    "\t}"]
        out += ["\ttext = {", "\t\tlocalization_key = sr_site_name_unknown", "\t}", "}", ""]
    return "\n".join(out)


# ---------------------------------------------------------------------------
# The panel's per-world and per-slot rows
# ---------------------------------------------------------------------------

def _sv(name: str) -> str:
    return f"JournalEntry.GetCountry.MakeScope.ScriptValue('{name}')"


def _eq(name: str, value: int) -> str:
    return f"EqualTo_CFixedPoint( {_sv(name)}, '(CFixedPoint){value}' )"


def _ge(name: str, value: float) -> str:
    return f"GreaterThanOrEqualTo_CFixedPoint( {_sv(name)}, '(CFixedPoint){value}' )"


def _site_scope(site: Site) -> str:
    return (f"GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope )"
            f".AddScope( 'site', MakeScopeValue( '(CFixedPoint){site.index}' ) ).End")


def _sgui_call(sgui: str, method: str, site: Site) -> str:
    return f"[GetScriptedGui('{sgui}').{method}( {_site_scope(site)} )]"


def _reasoned(sgui: str, scope: str) -> str:
    """A button's tooltip: why it is greyed (the is_valid clauses, ticked and
    crossed), a break, then what it does (gui_modding_guide.md gotcha #16)."""
    return (f"[Concatenate( GetScriptedGui('{sgui}').IsValidTooltip( {scope} ), Concatenate( Localize( 'te_tt_break' ), "
            f"GetScriptedGui('{sgui}').ExecuteTooltip( {scope} ) ) )]")


def _signed(n: int) -> str:
    """A signed whole percent with a true minus, as the rows print grades: +5, −20."""
    return f"{n:+d}".replace("-", "\u2212")


def _override(name: str, *lines: str) -> list[str]:
    return [f'\t\t\tblockoverride "{name}" {{', *[f"\t\t\t\t{line}" for line in lines], "\t\t\t}"]


def _paid_text(body: str, over: str = "win_paid_over") -> list[str]:
    """The text and hover of a window's cell while leaving now costs a premium.
    The cell's figure is capped (sr_disp_win_premium_<body>, +999%); at the cap
    it reads "Over 10× now" instead (GUI review B5), and the hover gives
    the uncapped figure either way. `over` is the key at the cap: the colony
    target popup's narrower cell takes a shorter one (win_site_over)."""
    under = f"Not( {_ge(f'sr_disp_win_premium_{body}', 9.99)} )"
    return [f"text = \"[SelectLocalization( {under}, 'je_space_race_widget_win_paid_{body}', "
            f"'je_space_race_widget_{over}_{body}' )]\"",
            f'tooltip = "je_space_race_widget_win_paid_tt_{body}"']


def _window_cell(body: str) -> list[str]:
    """A site's launch window in the colony target popup: the four states of
    Next Windows' row (_window_row) in te_sr_site_window_cell."""
    state = f"sr_disp_win_state_{body}"
    cell = _override("win_any_visible", f'visible = "[{_eq(state, 0)}]"')
    cell += _override("win_open_visible", f'visible = "[{_eq(state, 1)}]"')
    if body in NO_WINDOW:
        cell += _override("win_wait", "visible = no")
        cell += _override("win_paid", "visible = no")
    else:
        cell += _override("win_wait", f'visible = "[{_eq(state, 2)}]"', f'text = "je_space_race_widget_win_wait_{body}"')
        cell += _override("win_paid", f'visible = "[{_eq(state, 3)}]"', *_paid_text(body, "win_site_over"))
    # _override indents for a row's top level (three tabs); here one level in.
    return ["te_sr_site_window_cell = {", *["\t" + line[3:] for line in cell], "}"]


def ground_type(site: Site) -> str:
    """The site's Extraplanetary Base ground type (ebase_ground.GROUND; ground types
    design § 6.3). Imported here, not at the top: ebase_ground reads this module's
    grades."""
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    import ebase_ground

    return ebase_ground.GROUND[site.key]


def _ebase_view():
    """gen_ebase, for the Colonies section's Bases view (ground types design § 9.1): its
    rows' blocks, display values and custom loc are written there and land in this
    module's outputs. Imported here, not at the top: gen_ebase imports this module."""
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    import gen_ebase

    return gen_ebase


def _in_play(site: Site, test: str) -> str:
    """The GUI test `test`, and for one of the solar expansion's sites that it is drawn."""
    return f"And( {_eq(f'sr_disp_drawn_{site.key}', 1)}, {test} )" if in_expansion(site) else test


def _site_row(site: Site, *, picker: bool, surface: bool = False) -> list[str]:
    """One world: in Solar System (a list to read), or in the colony target
    popup (UI pass design § 5) with its Target button and launch window. `surface`:
    the popup's row again, under the Surface Maps window's map, shown while the
    site is the one picked there; ours has the arrow to its page, and choosing a
    target leaves the window open."""
    k = site.key
    disp, target = f"sr_disp_site_{k}", f"sr_disp_site_target_{k}"
    inbound, months, ours = f"sr_disp_site_inbound_{k}", f"sr_disp_site_inbound_months_{k}", f"sr_disp_site_inbound_ours_{k}"
    figure = f"[{_sv(inbound)}|0]·[{_sv(months)}|0]"
    out = ["\t\tte_sr_site_row = {"]
    if surface:
        picked = f"GetVariableSystem.HasValue('{SURFACE_SITE}', '{k}')"
        out += _override("site_visible", f'visible = "[{_in_play(site, picked)}]"')
        out += _override("site_open", f'visible = "[And( {_CONTESTED}, {_eq(disp, 1)} )]"', *_open_colony(k))
    elif picker:
        listed = f"Or( GetVariableSystem.Exists('{TP_ALL}'), {_eq(f'sr_disp_tp_shown_{k}', 1)} )"
        out += _override("site_visible", f'visible = "[{_in_play(site, listed)}]"')
    else:
        listed = _ss_listed(site.location, _eq(f"sr_disp_ss_shown_{k}", 1))
        out += _override("site_visible", f'visible = "[{_in_play(site, listed)}]"')
        # Ours: the arrow beside the word opens the colony's window (the owner, 2026-11-23).
        out += _override("site_open", f'visible = "[And( {_CONTESTED}, {_eq(disp, 1)} )]"', *_open_colony(k))
    out += _override("site_icon", f'texture = "gfx/interface/icons/space_race_icons/colony_{site.kind}.dds"')
    out += _override("site_name", f'text = "sr_site_name_{k}"', f'tooltip = "je_space_race_widget_ss_site_tt_{k}"')
    out += _override("site_ours_visible", f'visible = "[{_eq(disp, 1)}]"')
    out += _override("site_other_visible", f'visible = "[{_eq(disp, 2)}]"')
    out += _override("site_context", f"datacontext = \"[JournalEntry.GetCountry.MakeScope.Var('sr_ss_cap_{k}').GetState]\"")
    out += _override("site_unknown_visible", f'visible = "[{_eq(disp, 3)}]"')
    out += _override("site_target_mark_visible", f'visible = "[And( {_eq(disp, 0)}, {_eq(target, 2)} )]"')
    out += _override("site_unclaimed_visible", f'visible = "[And( {_eq(disp, 0)}, Not( {_eq(target, 2)} ) )]"')
    out += _override("site_free_visible", f'visible = "[{_eq(disp, 4)}]"')
    if world_of(site) in CONFED_WORLDS:
        # A free colony on the Moon or Mars names its confederation (#2061).
        out += _override("site_free_tooltip", f'tooltip = "je_space_race_widget_ss_free_tt_{world_of(site)}"')
    out += _override("site_occupied_visible", f'visible = "[{_eq(disp, 5)}]"')
    out += _override("site_ruined_visible", f'visible = "[{_eq(disp, 6)}]"')
    out += _override("site_inbound", f'visible = "[{_ge(inbound, 1)}]"', 'tooltip = "je_space_race_widget_ss_inbound_tt"')
    out += _override("site_inbound_ours", f'visible = "[{_eq(ours, 1)}]"', f'raw_text = "#v {figure}#!"')
    out += _override("site_inbound_rival", f'visible = "[{_eq(ours, 0)}]"', f'raw_text = "{figure}"')
    if picker:
        out += _override("site_window", *_window_cell(transit_body(site)))
        # Shown for every world, so a world we can't target says why on hover.
        out += _override("site_target_button",
                         f'enabled = "{_sgui_call("sr_colony_target_sgui", "IsValid", site)}"',
                         f'onclick = "{_sgui_call("sr_colony_target_sgui", "Execute", site)}"',
                         # Choosing closes the popup, as a picked destination does.
                         *([] if surface else ["onclick = \"[GetVariableSystem.Clear('te_popup')]\""]),
                         f'tooltip = "{_reasoned("sr_colony_target_sgui", _site_scope(site))}"')
        out += _override("site_target_set_visible", f'visible = "[Not( {_eq(target, 2)} )]"')
        out += _override("site_target_clear_visible", f'visible = "[{_eq(target, 2)}]"')
        # Its people room as ours, the people it would hold before any Habitat (the
        # owner, 2026-11-22: the popup didn't show it). Solar System's line has no width for it.
        out += _override("site_people", "te_sr_site_people_cell = {",
                         '\tblockoverride "people_room" {',
                         f'\t\traw_text = "#v [{_sv(f"sr_disp_ss_people_room_{k}")}|D]#!"',
                         "\t}", "}")
    else:
        out += _override("site_target_button", "visible = no")
    # What the site offers a colony (the owner, 2026-10-30): its Habitat cap, and
    # its own Extraplanetary Base room and grade, then its
    # ground type's word, with that type's mix on hover (ground types design § 9.2).
    ground = ground_type(site)
    out += _override("site_slots", f'raw_text = "#v [{_sv(f"sr_disp_ss_hab_cap_{k}")}|0]#!"')
    # Its Habitat cap, and the people and crews it holds at the cap at our share
    # (the owner: the cap wherever a destination is picked; colony people design § 10).
    out += _override("site_slots_tooltip", f'tooltip = "je_space_race_widget_ss_habs_tt_{k}"')
    out += _override("site_bases_tooltip", f'tooltip = "je_space_race_widget_ss_bases_tt_{ground}"')
    out += _override("site_bases", f'raw_text = "#v {site.ebase_room}#! ({_signed(site.ebase_grade)}%)"')
    out += _override("site_ground", f'text = "sr_ground_{ground}"')
    # Its own Resort Colony room and draw (#1948 design § 9).
    # Its draw is the table's plus its Cultural Centers' points (the owner, 2026-11-24).
    out += _override("site_resorts", f'raw_text = "#v {site.resort_room}#! ([{_sv(f"sr_disp_site_resort_draw_{k}")}|+0]%)"')
    return out + ["\t\t}"]


# The Colonies table's view tests (te_sr_colony_row holds the same; audit SPC-5).
_CONTESTED = "EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_colonies_contested'), '(CFixedPoint)1' )"
_FULL = "EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_colonies_full'), '(CFixedPoint)1' )"
_VIEW_DEFENCES = f"And( {_FULL}, GetVariableSystem.HasValue('sr_colony_view', 'defences') )"
# The Bases view (ground types design § 9.1), with In-Situ Resource Utilization.
_EBASE_SHOWN = "EqualTo_CFixedPoint( JournalEntry.GetCountry.MakeScope.ScriptValue('sr_disp_ebase_shown'), '(CFixedPoint)1' )"
_VIEW_BASES = f"And( {_EBASE_SHOWN}, GetVariableSystem.HasValue('sr_colony_view', 'bases') )"


def _FOCUS(k: str) -> str:
    return f"GetVariableSystem.HasValue('sr_colony_focus', '{k}')"
SS_ALL = "sr_panel_solar_system_all_open"
TP_ALL = "sr_panel_target_popup_all_open"   # the colony target popup's Show all (UI pass design § 5)
SS_LOC = "sr_ss_loc"                        # the location picked on the system map, absent for none


def _ss_listed(loc: str, usual: str) -> str:
    """Whether Solar System's list shows a row or a heading of `loc`: with a location
    picked on the map, that location's alone, every site of it; with none, `usual`
    (the row's or heading's own test) or everything under Show all."""
    return (f"Or( GetVariableSystem.HasValue('{SS_LOC}', '{loc}'), And( Not( GetVariableSystem.Exists('{SS_LOC}') ), "
            f"Or( GetVariableSystem.Exists('{SS_ALL}'), {usual} ) ) )")


def _open_colony(k: str) -> tuple[str, str]:
    """The click that opens the Colonies window on colony `k` (te_sr_colony_popup): the
    colony shown, then the popup's key."""
    return (f"onclick = \"[GetVariableSystem.Set('sr_colony_focus', '{k}')]\"",
            "onclick = \"[GetVariableSystem.Set('te_popup', 'sr_colony')]\"")


def _ours(k: str) -> str:
    """A colony of ours, occupied or not: what the Colonies window lists and shows."""
    return f"Or( {_eq(f'sr_disp_def_{k}', 1)}, {_eq(f'sr_disp_site_{k}', 1)} )"


def _colony_row(site: Site) -> list[str]:
    """One colony in Colonies: under every view but Defenses and Bases while it
    is ours and not occupied (sr_disp_site_<key> 1), under Defenses and Bases
    while it is ours at all (sr_disp_def_<key>, gen_space_fleets), so an
    occupied colony shows there with its occupier, or with its levels away."""
    k = site.key
    out = ["\t\tte_sr_colony_row = {"]
    held_all = f"Or( {_VIEW_DEFENCES}, {_VIEW_BASES} )"
    listed = (f"Or( And( {held_all}, {_eq(f'sr_disp_def_{k}', 1)} ), "
              f"And( Not( {held_all} ), {_eq(f'sr_disp_site_{k}', 1)} ) )")
    out += _override("colony_visible", f'visible = "[{listed}]"')
    # The name and its arrow open the Colonies window on this colony (the owner, 2026-11-23).
    out += _override("colony_focus", *_open_colony(k))
    return out + _without(_colony_blocks(site), _PAGE_ONLY) + ["\t\t}"]


def _colony_page(site: Site) -> list[str]:
    """One colony's page in the Colonies window (te_sr_colony_page), filled from the
    list row's own blocks: shown while the window is on this colony and it is ours."""
    k = site.key
    out = ["\t\tte_sr_colony_page = {"]
    out += _override("page_visible", f'visible = "[And( {_FOCUS(k)}, {_ours(k)} )]"')
    out += _override("page_place", f'text = "je_space_race_widget_ss_loc_{site.location}"')
    # A strip of its founding event's picture, cut by gen_colony_banners.py (the owner, 2026-12-08).
    out += _override("colony_banner", f'texture = "{COLONY_BANNER_DIR}/colony_banner_{k}.dds"')
    if site.key in SURFACE_COORDS:
        # To its place on its world's map, and from there back (solar expansion design § C).
        out += _override("page_map", "te_sr_surface_open_button = {",
                         f'\tvisible = "[{_eq("sr_disp_expansion_on", 1)}]"',
                         "\tparentanchor = top|right", "\tposition = { -10 10 }",
                         '\tblockoverride "surface_open" {',
                         *[f"\t\t{line}" for line in _open_surface(site)], "\t}", "}")
    return out + _without(_colony_blocks(site), _ROW_ONLY) + ["\t\t}"]


def _colony_gone(site: Site) -> list[str]:
    """The line the Colonies window shows in a page's place when the colony it was
    opened on is no longer ours (lost, ceded or abandoned with the window open)."""
    k = site.key
    return ["\t\tte_sr_note = {",
            f'\t\t\tvisible = "[And( {_FOCUS(k)}, Not( {_ours(k)} ) )]"',
            '\t\t\ttext = "je_space_race_widget_cw_gone"',
            "\t\t}"]


def _switch_row(site: Site) -> list[str]:
    """One colony in the Colonies window's list (te_sr_colony_switch_row): shown while
    ours, greyed while it is the colony shown, a click showing it."""
    k = site.key
    out = ["\t\tte_sr_colony_switch_row = {"]
    out += _override("switch_row",
                     f'visible = "[{_ours(k)}]"',
                     f'enabled = "[Not( {_FOCUS(k)} )]"',
                     f"onclick = \"[GetVariableSystem.Set('sr_colony_focus', '{k}')]\"",
                     f'tooltip = "je_space_race_widget_colony_site_tt_{k}"')
    out += _override("switch_icon", f'texture = "gfx/interface/icons/space_race_icons/colony_{site.kind}.dds"')
    out += _override("switch_name", f'text = "sr_site_name_{k}"')
    return out + ["\t\t}"]


# The blocks only one of the two has (test_solar_sites.py holds both to the types):
# a module's dismantling and its boons, Revoke, the Resort Colony room and the
# specializations' full names are the page's; the crews cell in its three colors
# is the list's.
_PAGE_ONLY = re.compile(r"mod_\w+_dismantl\w+|mod_\w+_boons|aut_revoke_button|module_(?:draw|resorts|resorts_tooltip)|page_name_[ab]"
                        r"|aut_held_(?:steady|months)_visible|world_people(?:_visible|_tt|_caption)?|econ_\w+")
_ROW_ONLY = re.compile(r"settler_crews(?:_exact|_short)?|aut_held_visible|def_need_visible")


def _without(lines: list[str], names: re.Pattern) -> list[str]:
    """`lines` (an instance's blockoverrides, as _override writes them) less the
    blocks whose name matches `names` whole."""
    out, skipping = [], False
    for line in lines:
        opened = re.fullmatch(r'\t\t\tblockoverride "(\w+)" \{', line)
        if opened:
            skipping = bool(names.fullmatch(opened.group(1)))
        if not skipping:
            out.append(line)
        elif line == "\t\t\t}":
            skipping = False
    return out


def _boon_lines(sources: list[tuple[str, int]]) -> list[str]:
    """A module's boon lines on a colony's page (te_sr_page_mod_row's row_boons):
    one for each (discovery, option) that boosts it, shown while the world's
    record names that option; the line names the discovery, its hover the
    outcome's tooltip, the event option's own."""
    tests = [_eq(f"sr_disp_site_disc_{d}", option) for d, option in sources]
    shown = tests[0] if len(tests) == 1 else f"Or( {', '.join(tests)} )"
    out = [f'visible = "[{shown}]"']
    for (d, option), test in zip(sources, tests):
        out += ["te_sr_page_boon_line = {",
                f'\tvisible = "[{test}]"',
                f'\ttext = "je_space_race_widget_mod_boon_{d}"',
                f'\ttooltip = "{discovery_modifiers(d)[option - 1]}_tt"',
                "}"]
    return out


def _colony_blocks(site: Site) -> list[str]:
    """A colony's blocks, for its row in the list (te_sr_colony_row) and its page in
    the Colonies window (te_sr_colony_page): each instance takes the ones its type
    has (_without)."""
    k = site.key
    prio, status, dstatus = f"sr_disp_site_prio_{k}", f"sr_disp_site_aut_status_{k}", f"sr_disp_def_status_{k}"
    out = _override("colony_icon", f'texture = "gfx/interface/icons/space_race_icons/colony_{site.kind}.dds"')
    out += _override("colony_name", f'text = "sr_site_name_{k}"', f'tooltip = "je_space_race_widget_colony_site_tt_{k}"')
    # People
    out += _override("priority_button",
                     f'enabled = "{_sgui_call("sr_colony_priority_sgui", "IsValid", site)}"',
                     f'onclick = "{_sgui_call("sr_colony_priority_sgui", "Execute", site)}"',
                     f'tooltip = "{_reasoned("sr_colony_priority_sgui", _site_scope(site))}"')
    for level in range(4):
        out += _override(f"prio_{level}_visible", f'visible = "[{_eq(prio, level)}]"')
    # The figures under a hover of their own are underlined by the type; #v
    # here keeps the value color the type's format used to give them. People
    # over room is green while the colony's people fill under PEOPLE_ROOMY_BELOW of
    # its room, white from there and yellow from PEOPLE_FULL_FROM (the owner,
    # 2026-12-08), one cell shown by sr_disp_site_pop_fill_<key>. Yellow is
    # `bold;yellow`, as the crews' is.
    people = f"[{_sv(f'sr_disp_site_pop_{k}')}|K] / [{_sv(f'sr_site_room_{k}')}|K]"
    fill = f"sr_disp_site_pop_fill_{k}"
    for block, value, color in (("settler_people_roomy", 0, "G"), ("settler_people", 1, "v"),
                                ("settler_people_full", 2, "bold;yellow")):
        out += _override(block, f'visible = "[{_eq(fill, value)}]"', f'raw_text = "#{color} {people}#!"')
    # The colony economy (solar expansion design § A), on the page.
    focus = f"sr_site_focus_value_{k}"
    out += _override("econ_focus_button",
                     f'enabled = "{_sgui_call("sr_colony_focus_sgui", "IsValid", site)}"',
                     f'onclick = "{_sgui_call("sr_colony_focus_sgui", "Execute", site)}"',
                     f'tooltip = "{_reasoned("sr_colony_focus_sgui", _site_scope(site))}"')
    for option in (1, 2, 3):
        out += _override(f"econ_focus_{option}_visible", f'visible = "[{_eq(focus, option)}]"')
    out += _override("econ_living", f'raw_text = "[{_sv(f"sr_site_living_{k}")}|1]"')
    out += _override("econ_growth", f'raw_text = "[{_sv(f"sr_disp_econ_growth_{k}")}|+=0]"')
    out += _override("econ_suff", f'raw_text = "[{_sv(f"sr_disp_econ_suff_{k}")}|0]% → [{_sv(f"sr_disp_econ_target_{k}")}|0]%"')
    out += _override("econ_native", f'raw_text = "[{_sv(f"sr_disp_econ_native_{k}")}|0]%"')
    out += _override("econ_exports", f'raw_text = "@money![{_sv(f"sr_site_exports_{k}")}|D] ([{_sv(f"sr_disp_econ_freight_{k}")}|0]%)"')
    out += _override("econ_imports", f'visible = "[{_eq(f"sr_disp_econ_cut_{k}", 0)}]"',
                     f'raw_text = "[{_sv(f"sr_disp_econ_imports_{k}")}|D]"')
    out += _override("econ_cut_off", f'visible = "[{_eq(f"sr_disp_econ_cut_{k}", 1)}]"')
    # Crews used / available (the owner, 2026-11-23): green with crews to spare
    # once the queue and every shipment land, yellow with exactly enough, red short.
    # Yellow is `bold;yellow`: `Y` is vanilla's zero-value format and draws white,
    # and plain `yellow` is thinner than the bold `G` and `R` beside it.
    used = f"[{_sv(f'sr_disp_site_crews_needed_{k}')}|0]/[{_sv(f'sr_disp_site_crews_{k}')}|0]"
    fit = f"sr_disp_site_crews_fit_{k}"
    for block, value, color in (("settler_crews", 0, "G"), ("settler_crews_exact", 1, "bold;yellow"),
                                ("settler_crews_short", 2, "R")):
        out += _override(block, f'visible = "[{_eq(fit, value)}]"', f'raw_text = "#{color} {used}#!"')
    # Modules
    # Crews needed / available, red when short, then the share they run (colony
    # people design § 10).
    crews = f"[{_sv(f'sr_disp_site_crews_needed_{k}')}|0]/[{_sv(f'sr_disp_site_crews_{k}')}|0]"
    out += _override("module_crews", f'visible = "[{_eq(f"sr_disp_site_crews_short_{k}", 0)}]"', f'raw_text = "{crews}"')
    out += _override("module_crews_short", f'visible = "[{_eq(f"sr_disp_site_crews_short_{k}", 1)}]"',
                     f'raw_text = "{crews}"')
    out += _override("module_staffing", f'raw_text = "[{_sv(f"sr_disp_site_staffing_{k}")}|0]%"')
    # Its Habitats against the cap, red past it (colony people design § 10), and its
    # Extraplanetary Base room (design § 5).
    used, cap, past = f"sr_disp_site_hab_used_{k}", f"sr_disp_site_hab_cap_{k}", f"sr_disp_mod_past_{k}"
    figure = f"[{_sv(used)}|0]/[{_sv(cap)}|0]"
    out += _override("module_slots_tooltip", f'tooltip = "je_space_race_widget_habs_tt_{k}"')
    out += _override("module_slots", f'visible = "[{_eq(past, 0)}]"', f'raw_text = "{figure}"')
    out += _override("module_slots_past", f'visible = "[{_eq(past, 1)}]"', f'raw_text = "{figure}"')
    out += _override("module_bases_tooltip", f'tooltip = "je_space_race_widget_bases_tt_{k}"')
    out += _override("module_bases", f'raw_text = "[{_sv(f"sr_disp_site_ebase_room_{k}")}|0]"')
    # Its grade beside the room, as Solar System prints it (the owner, 2026-10-31).
    out += _override("module_grade", f'raw_text = "({_signed(site.ebase_grade)}%)"')
    # Its Resort Colony room and draw, on the colony's page (#1948 design § 9).
    out += _override("module_resorts_tooltip", 'tooltip = "je_space_race_widget_resorts_tt"')
    out += _override("module_resorts", f'raw_text = "[{_sv(f"sr_disp_site_resort_room_{k}")}|0]"')
    out += _override("module_draw", f'raw_text = "([{_sv(f"sr_disp_site_resort_draw_{k}")}|+0]%)"')
    spec_tt = {slot: f"je_space_race_widget_colony_{m[len('sr_colony_'):]}_tt"
               for slot, m in zip(("a", "b"), spec_modifiers(site))}
    # A colony's page names its specializations in full (design § 8).
    for slot, m in zip(("a", "b"), spec_modifiers(site)):
        out += _override(f"page_name_{slot}", f'text = "{m}"', f'tooltip = "{spec_tt[slot]}"')
    # An Orbital Yard's hover names the colonies it builds for (yard_tooltip).
    spec_tt["yard"] = yard_tooltip(site)
    for t in ("a", "b", *generic_types(site)):
        pending = f"sr_disp_mod_pending_{t}_{k}"
        tooltip = spec_tt.get(t, f"je_space_race_widget_mod_{t}_tt")
        out += _override(f"mod_{t}_level", f'raw_text = "[{_sv(level_value(t, site))}|0]"', f'tooltip = "{tooltip}"')
        out += _override(f"mod_{t}_pending", f'visible = "[{_ge(pending, 1)}]"', f'raw_text = "+[{_sv(pending)}|0]"')
        site_op = (f"GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).AddScope( 'site', MakeScopeValue( "
                   f"'(CFixedPoint){site.index}' ) ).AddScope( 'op', MakeScopeValue( '(CFixedPoint){MODULE_CODES[t]}' ) ).End")
        out += _override(f"mod_{t}_button",
                         f"enabled = \"[GetScriptedGui('sr_colony_module_sgui').IsValid( {site_op} )]\"",
                         f"onclick = \"[GetScriptedGui('sr_colony_module_sgui').Execute( {site_op} )]\"",
                         f'tooltip = "{_reasoned("sr_colony_module_sgui", site_op)}"')
        # Dismantling, on the colony's page (owner, 2026-10-31): a level coming
        # down, its months to go, and the button that starts or stops it.
        out += _override(f"mod_{t}_dismantling", f'visible = "[{_eq(f"sr_disp_md_{t}_{k}", 1)}]"')
        out += _override(f"mod_{t}_dismantling_months", f'raw_text = "[{_sv(f"sr_disp_md_left_{k}")}|0]"')
        out += _override(f"mod_{t}_dismantling_count", f'raw_text = "[{_sv(f"sr_disp_md_count_{k}")}|0]"')
        # A click takes one level down, Shift 10, Ctrl 100 (scope:amt; MD_STEPS),
        # each clamped in the effect; the hover and the gate read the click's.
        md_op = {amt: site_op.replace(".End", f".AddScope( 'amt', MakeScopeValue( '(CFixedPoint){amt}' ) ).End")
                 for _, amt in MD_STEPS}
        out += _override(f"mod_{t}_dismantle_button",
                         f"enabled = \"[GetScriptedGui('sr_colony_dismantle_sgui').IsValid( {md_op[1]} )]\"",
                         f'tooltip = "{_reasoned("sr_colony_dismantle_sgui", md_op[1])}"',
                         "click_modifiers = {",
                         *[f"\t{handler} = \"[GetScriptedGui('sr_colony_dismantle_sgui').Execute( {md_op[amt]} )]\""
                           for handler, amt in MD_STEPS],
                         "}")
        if boosted(site, t):
            # Its boons (DISCOVERY_BOONS; the owner, 2026-11-25), on the colony's page:
            # a line under the name for each discovery here whose option boosts it.
            out += _override(f"mod_{t}_boons", *_boon_lines(site_boons(site)[t]))
    if terraformable(site):
        # Terraforming (era 13 spec § 7.11): its line in the Modules view, its row and
        # tile on the page, once we have the technology or the world has work done
        # (else the type's default, hidden); the room the work has added, and the
        # years left at this pace or the word that it is finished or idle.
        out += _override("terra_visible", f'visible = "[{_ge(f"sr_disp_terra_shown_{k}", 1)}]"')
        out += _override("terra_pct", f'raw_text = "+[{_sv(f"sr_disp_terra_pct_{k}")}|0]%"')
        w = world_of(site)
        out += _override("terra_years", f'raw_text = "[{_sv(f"sr_disp_terra_years_{w}")}|0]"')
        for code, name in enumerate(("idle", "under_way", "finished")):
            out += _override(f"terra_{name}_visible", f'visible = "[{_eq(f"sr_disp_terra_state_{w}", code)}]"')
    if k in NO_SPACEPORT:
        # No Spaceport on the Moon (lunar colonization design § 3.1): a dash where
        # its level would be, the column kept, no queue button.
        out += _override("mod_port_level", 'raw_text = "-"', 'tooltip = "je_space_race_widget_mod_port_none_tt"')
        out += _override("mod_port_pending", "visible = no")
        out += _override("mod_port_button", "visible = no")
        out += _override("mod_port_dismantling", "visible = no")
        out += _override("mod_port_dismantle_button", "visible = no")
    clear = (f"GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).AddScope( 'site', MakeScopeValue( "
             f"'(CFixedPoint){site.index}' ) ).AddScope( 'op', MakeScopeValue( '(CFixedPoint)0' ) ).End")
    out += _override("module_clear_button",
                     f"enabled = \"[GetScriptedGui('sr_colony_module_sgui').IsValid( {clear} )]\"",
                     f"onclick = \"[GetScriptedGui('sr_colony_module_sgui').Execute( {clear} )]\"",
                     f'tooltip = "{_reasoned("sr_colony_module_sgui", clear)}"')
    # Autonomy
    out += _override("aut_figure", f'raw_text = "#v [{_sv(f"sr_disp_site_aut_{k}")}|0]%#!"')
    out += _override("aut_drift_tooltip", f'tooltip = "je_space_race_widget_autonomy_drift_tt_{k}"')
    # Signed, positive red: more autonomy is the holder's loss (design § 4.1).
    out += _override("aut_drift", f'raw_text = "[{_sv(f"sr_disp_site_aut_drift_{k}")}|=-2]"')
    # What it builds of its own (design § 4.3): its points of a module, and a month's.
    out += _override("aut_build_tooltip", 'tooltip = "je_space_race_widget_autonomy_build_tt"')
    out += _override("aut_build", f'raw_text = "#v [{_sv(f"sr_disp_site_self_{k}")}|0]%#! '
                                  f'(+[{_sv(f"sr_disp_site_self_rate_{k}")}|1])"')
    held = f"sr_disp_site_held_{k}"
    for code, name in enumerate(("none", "charter", "garrison", "both")):
        out += _override(f"aut_{name}_visible", f'visible = "[And( {_eq(status, code)}, {_eq(held, 0)} )]"')
    # Held at the break level by our marines (owner, 2026-11-25): the row says Held,
    # the page how long they hold it at the month's losses, the hover every figure.
    held_tt = f'tooltip = "je_space_race_widget_autonomy_held_tt_{k}"'
    steady = f"sr_disp_hold_steady_{k}"
    out += _override("aut_held_visible", f'visible = "[{_eq(held, 1)}]"', held_tt)
    out += _override("aut_held_steady_visible", f'visible = "[And( {_eq(held, 1)}, {_eq(steady, 1)} )]"', held_tt)
    out += _override("aut_held_months_visible", f'visible = "[And( {_eq(held, 1)}, {_eq(steady, 0)} )]"', held_tt,
                     f'text = "je_space_race_widget_autonomy_held_months_{k}"')
    out += _override("aut_revoke_button",
                     f'visible = "[Or( {_eq(status, 1)}, {_eq(status, 3)} )]"',
                     f'enabled = "{_sgui_call("sr_colony_revoke_sgui", "IsValid", site)}"',
                     f'onclick = "{_sgui_call("sr_colony_revoke_sgui", "Execute", site)}"',
                     f'tooltip = "{_reasoned("sr_colony_revoke_sgui", _site_scope(site))}"')
    out += _override("aut_abandon_button",
                     f'enabled = "{_sgui_call("sr_colony_abandon_sgui", "IsValid", site)}"',
                     f'onclick = "{_sgui_call("sr_colony_abandon_sgui", "Execute", site)}"',
                     f'tooltip = "{_reasoned("sr_colony_abandon_sgui", _site_scope(site))}"')
    # Defenses (gen_space_fleets' sr_disp_def_* values)
    out += _override("def_level", f'raw_text = "#v [{_sv(f"sr_site_def_value_{k}")}|0]#!"')
    out += _override("def_integrity", f'raw_text = "#v [{_sv(f"sr_disp_def_integrity_{k}")}|0]%#!"')
    # The marines defending it: on the Moon and Mars, ours at our other colonies there too.
    out += _override("def_marines", f'raw_text = "#v [{_sv(f"sr_site_shared_marines_{k}")}|0]#!"')
    # On the Moon and Mars, the marines' hover adds the battalions a hold of our people
    # on the world would need (playtest notes S2); the people themselves are the
    # page's People box (the owner, 2026-12-04: "It should be under People"): Our
    # Lunar or Martian Population, its caption linking the planetary population
    # concept, the figure |0 under 1,000 and |K from it.
    if (world := world_of(site)) in SHARED_WORLDS:
        out += _override("def_marines_tt", f'tooltip = "je_space_race_widget_def_marines_tt_{world}"')
        # One site while the solar expansion is off: its People box says it already.
        out += _override("world_people_visible", f'visible = "[{_eq("sr_disp_expansion_on", 1)}]"'
                         if expansion_world(world) else "visible = yes")
        out += _override("world_people_tt", f'tooltip = "je_space_race_widget_world_people_tt_{world}"')
        out += _override("world_people_caption", f'text = "je_space_race_widget_world_people_label_{world}"')
        out += _override("world_people",
                         f"text = \"[SelectLocalization( LessThan_CFixedPoint( {_sv(f'sr_world_people_{world}')}, "
                         f"'(CFixedPoint)1000' ), 'je_space_race_widget_world_people_n_{world}', "
                         f"'je_space_race_widget_world_people_k_{world}' )]\"")
    # The marines the colony needs, beside its status in the list and in a tile of
    # its own on the page (the owner, 2026-12-04: "include the marines required for
    # garrisons next to the status"), red while a garrison or a hold waits on them.
    need, short = f"sr_disp_def_need_{k}", f"sr_disp_def_need_short_{k}"
    out += _override("def_need_visible", f'visible = "[{_ge(need, 1)}]"')
    out += _override("def_need", f'visible = "[{_eq(short, 0)}]"', f'raw_text = "[{_sv(need)}|0]"')
    out += _override("def_need_short", f'visible = "[{_eq(short, 1)}]"', f'raw_text = "[{_sv(need)}|0]"')
    for code, name in ((0, "calm"), (1, "blockaded"), (2, "assault"), (3, "occupied"), (4, "interdicted")):
        out += _override(f"def_{name}_visible", f'visible = "[{_eq(dstatus, code)}]"')
    out += _override("def_occupier_context",
                     f"datacontext = \"[JournalEntry.GetCountry.MakeScope.Var('sr_ss_occ_{k}').GetState]\"",
                     f'visible = "[{_eq(f"sr_disp_def_occupier_{k}", 1)}]"')
    # Bases (gen_ebase.colony_row_overrides; ground types design § 9.1)
    out += _ebase_view().colony_row_overrides(k)
    return out


# --- The system map (te_sr_system_map; the owner, 2026-11-23) ----------------
# A location's world, on the map and in the fleets' Locations strip
# (FLEET_LOCATION_ICONS, below, from this table): the colonies' kind-of-world
# icons, by the worlds found there, and for the Moon's location the Earth in
# its orbit ring (space_race_gui_icons.md, "Locations").
_SR_ICONS = "gfx/interface/icons/space_race_icons"
LOCATION_ICONS = {
    "earth": f"{_SR_ICONS}/location_earth.dds",
    "inner": f"{_SR_ICONS}/colony_venus.dds", "mars": f"{_SR_ICONS}/colony_mars.dds",
    "asteroids": f"{_SR_ICONS}/colony_asteroid.dds", "jupiter": f"{_SR_ICONS}/colony_jovian.dds",
    "saturn": f"{_SR_ICONS}/colony_saturnian.dds", "uranus": f"{_SR_ICONS}/colony_uranian.dds",
    "neptune": f"{_SR_ICONS}/colony_neptunian.dds", "kuiper": f"{_SR_ICONS}/colony_dwarf.dds",
}
# The map is of sites, and the first location's are on the Moon, so there it
# draws the Moon (the lunar colonies' own icon) where the fleets' strip, which
# is of places a fleet can be, draws the Earth it orbits.
MAP_ICONS = {**LOCATION_ICONS, "earth": f"{_SR_ICONS}/colony_moon.dds"}
# The fleets' strip is of fleet locations: a split group's world draws its own
# kind of world (gen_space_fleets.LOCATION_ICONS is this table).
FLEET_LOCATION_ICONS = {
    loc: LOCATION_ICONS[loc] if loc in LOCATION_ICONS
    else f"{_SR_ICONS}/colony_{next(s.kind for s in SITES if s.key == loc)}.dds"
    for loc in FLEET_LOCATIONS
}
# A marker's place in its location's column (te_sr_map_location, 50 wide): two
# abreast from 80 down, 20 apart, the pair centred; an odd one out centred alone.
# Past three rows (Saturn's seven, with the solar expansion) the rows close up, so
# the fourth still fits the map.
MAP_PIP, MAP_PIPS_TOP, MAP_COLUMN = 20, 80, 50
MAP_ROWS, MAP_CLOSE_ROW = 3, 15
# A location's short name, 100 wide and centred on its column, on one of two
# lines by turns so that neighbours never share one (the type's comment).
MAP_NAME_WIDTH, MAP_NAME_LINES = 100, (40, 58)


def map_pip_position(i: int, n: int) -> tuple[int, int]:
    """Marker `i` of a location's `n`, as (x, y) in the column."""
    row, col = divmod(i, 2)
    alone = n % 2 == 1 and i == n - 1
    x = (MAP_COLUMN - MAP_PIP) // 2 if alone else (MAP_COLUMN - 2 * MAP_PIP) // 2 + col * MAP_PIP
    return x, MAP_PIPS_TOP + row * (MAP_PIP if n <= 2 * MAP_ROWS else MAP_CLOSE_ROW)


def _map_pip(site: Site, i: int, n: int) -> list[str]:
    """One site's marker on the map, as lines of its location's loc_pips block."""
    k = site.key
    disp = f"sr_disp_site_{k}"
    x, y = map_pip_position(i, n)
    ours = f"And( {_CONTESTED}, {_eq(disp, 1)} )"
    hover = f'tooltip = "je_space_race_widget_ss_site_tt_{k}"'
    out_of_play = [f'visible = "[{_eq(f"sr_disp_drawn_{k}", 1)}]"'] if in_expansion(site) else []
    blocks = [("pip_position", [f"position = {{ {x} {y} }}", *out_of_play]),
              ("pip_target_visible", [f'visible = "[{_eq(f"sr_disp_site_target_{k}", 2)}]"']),
              ("pip_unclaimed_visible", [f'visible = "[{_eq(disp, 0)}]"']),
              ("pip_ours_visible", [f'visible = "[{_eq(disp, 1)}]"']),
              ("pip_other_visible", [f'visible = "[{_eq(disp, 2)}]"']),
              ("pip_context", [f"datacontext = \"[JournalEntry.GetCountry.MakeScope.Var('sr_ss_cap_{k}').GetState]\""]),
              ("pip_unknown_visible", [f'visible = "[{_eq(disp, 3)}]"']),
              ("pip_free_visible", [f'visible = "[{_eq(disp, 4)}]"']),
              ("pip_occupied_visible", [f'visible = "[{_eq(disp, 5)}]"']),
              ("pip_ruined_visible", [f'visible = "[{_eq(disp, 6)}]"']),
              ("pip_inbound_visible", [f'visible = "[{_ge(f"sr_disp_site_inbound_{k}", 1)}]"']),
              # Ours opens the colony's window; any other lists its location.
              ("pip_open", [f'visible = "[{ours}]"', *_open_colony(k), hover]),
              ("pip_select", [f'visible = "[Not( {ours} )]"',
                              f"onclick = \"[GetVariableSystem.Set('{SS_LOC}', '{site.location}')]\"", hover])]
    out = ["te_sr_map_pip = {"]
    for name, lines in blocks:
        out += [f'\tblockoverride "{name}" {{', *[f"\t\t{line}" for line in lines], "\t}"]
    return out + ["}"]


def _map_location(loc: str) -> list[str]:
    """One location's column on the map: its icon and short name, a button that lists
    its sites below the map (and back), and its sites' markers."""
    picked = f"GetVariableSystem.HasValue('{SS_LOC}', '{loc}')"
    hover = f'tooltip = "je_space_race_widget_map_loc_tt_{loc}"'
    sites = [s for s in SITES if s.location == loc]
    pips: list[str] = []
    for i, site in enumerate(sites):
        pips += _map_pip(site, i, len(sites))
    out = ["\t\tte_sr_map_location = {"]
    out += _override("loc_selected_visible", f'visible = "[{picked}]"')
    out += _override("loc_icon", f'texture = "{MAP_ICONS[loc]}"')
    out += _override("loc_name",
                     f"position = {{ {(MAP_COLUMN - MAP_NAME_WIDTH) // 2} {MAP_NAME_LINES[LOCATIONS.index(loc) % 2]} }}",
                     f'text = "je_space_race_widget_map_loc_{loc}"')
    out += _override("loc_select", f'visible = "[Not( {picked} )]"',
                     f"onclick = \"[GetVariableSystem.Set('{SS_LOC}', '{loc}')]\"", hover)
    out += _override("loc_clear", f'visible = "[{picked}]"', f"onclick = \"[GetVariableSystem.Clear('{SS_LOC}')]\"", hover)
    out += _override("loc_pips", *pips)
    return out + ["\t\t}"]


# --- The surface maps (te_sr_surface_popup; solar expansion design § C) -------
# The worlds with several sites, in order from the Sun but the Moon first, each
# with the longitude (east) at the middle of its mosaic (gen_surface_maps.py).
SURFACE_BODIES = {"moon": 0, "mercury": 0, "venus": 0, "mars": 0, "titan": 180}
SURFACE_BODY, SURFACE_SITE = "sr_surface_body", "sr_surface_site"   # client-side: the world shown, the site picked
SURFACE_W, SURFACE_H = 960, 480
SURFACE_LABEL_W = 150
# A site's latitude (north) and longitude (east), from the IAU gazetteer. Three
# aren't a named feature of the site's own name: Mercury's polar base is put at
# Prokofiev, a crater with ice; Titan's first colony where Huygens landed; and the
# Venus habitat drifts with the wind, so its place on the equator is nominal.
SURFACE_COORDS: dict[str, tuple[float, float]] = {
    "shackleton": (-89.7, 129.8), "peary": (88.6, 24.4), "tranquility": (0.7, 23.5),
    "marius_hills": (12.5, -54.0), "daedalus": (-5.9, 179.4), "imbrium": (32.8, -15.6),
    "mercury": (85.8, 62.9), "caloris": (31.5, 162.7), "rachmaninoff": (27.6, 57.5),
    "venus": (0.0, 60.0), "maat_mons": (0.5, 194.6), "maxwell_montes": (65.2, 3.3),
    "valles_marineris": (-13.9, -59.2), "olympus_mons": (18.7, -133.8), "hellas_planitia": (-42.4, 70.5),
    "utopia_planitia": (46.7, 117.5), "arcadia_planitia": (47.2, -175.7),
    "titan": (-10.6, 167.7), "kraken_mare": (68.0, 50.0),
}


def surface_position(site: Site) -> tuple[int, int]:
    """The site's point on its world's map, in the map's units, its marker kept
    whole inside the frame (a pole's row is the map's edge)."""
    lat, lon = SURFACE_COORDS[site.key]
    across = ((lon - SURFACE_BODIES[world_of(site)] + 180) % 360) / 360
    half = MAP_PIP // 2 + 2
    return (min(max(round(across * SURFACE_W), half), SURFACE_W - half),
            min(max(round((90 - lat) / 180 * SURFACE_H), half), SURFACE_H - half))


def surface_label_left(site: Site) -> bool:
    """Its name goes left of its marker where the map ends too soon on the right."""
    return surface_position(site)[0] + MAP_PIP + SURFACE_LABEL_W > SURFACE_W


def _open_surface(site: Site) -> list[str]:
    """The click that opens the Surface Maps window on `site`."""
    return [f"onclick = \"[GetVariableSystem.Set('{key}', '{value}')]\""
            for key, value in ((SURFACE_BODY, world_of(site)), (SURFACE_SITE, site.key), ("te_popup", "sr_surface"))]


def _surface_shown(world: str) -> str:
    """The GUI test that the window is on `world`; the first shows until one is picked."""
    here = f"GetVariableSystem.HasValue('{SURFACE_BODY}', '{world}')"
    return here if world != next(iter(SURFACE_BODIES)) else f"Or( {here}, Not( GetVariableSystem.Exists('{SURFACE_BODY}') ) )"


def _surface_tab(world: str) -> list[str]:
    shown = _surface_shown(world)
    out = ["\t\tte_sr_surface_tab = {"]
    out += _override("tab_shown_visible", f'visible = "[{shown}]"')
    out += _override("tab_click", f"onclick = \"[GetVariableSystem.Set('{SURFACE_BODY}', '{world}')]\"",
                     f"onclick = \"[GetVariableSystem.Clear('{SURFACE_SITE}')]\"")
    out += _override("tab_icon", f'texture = "{_SR_ICONS}/colony_{world_sites(world)[0].kind}.dds"')
    out += _override("tab_label", f'text = "je_space_race_widget_surface_{world}"')
    return out + ["\t\t}"]


def _surface_pin(site: Site) -> list[str]:
    """One site on its world's map: the system map's own marker, its name beside it,
    and a frame while it is the one picked. A click picks it, ours or not."""
    k = site.key
    x, y = surface_position(site)
    left = surface_label_left(site)
    out = ["te_sr_surface_pin = {"]
    blocks = [("pin_place", [f"position = {{ {x - MAP_PIP // 2} {y - MAP_PIP // 2} }}",
                             *([f'visible = "[{_eq(f"sr_disp_drawn_{k}", 1)}]"'] if in_expansion(site) else [])]),
              ("pin_picked_visible", [f"visible = \"[GetVariableSystem.HasValue('{SURFACE_SITE}', '{k}')]\""]),
              ("pin_label", [f"parentanchor = {'right' if left else 'left'}|vcenter",
                             f"position = {{ {-MAP_PIP - 2 if left else MAP_PIP + 2} 0 }}",
                             f'text = "{overview_name_key(site)}"'])]
    for name, lines in blocks:
        out += [f'\tblockoverride "{name}" {{', *[f"\t\t{line}" for line in lines], "\t}"]
    pip, skipping = _map_pip(site, 0, 1), False
    for line in pip[1:-1]:   # the marker's own blocks, less its place and its two clicks
        opened = re.fullmatch(r'\tblockoverride "(\w+)" \{', line)
        if opened:
            skipping = opened.group(1) in ("pip_position", "pip_open", "pip_select")
        if not skipping:
            out.append(line)
        elif line == "\t}":
            skipping = False
    hover = f'tooltip = "je_space_race_widget_ss_site_tt_{k}"'
    out += ['\tblockoverride "pip_open" {', "\t\tvisible = no", "\t}",
            '\tblockoverride "pip_select" {',
            f"\t\tonclick = \"[GetVariableSystem.Set('{SURFACE_SITE}', '{k}')]\"", f"\t\t{hover}", "\t}"]
    return out + ["}"]


def surface_rows() -> list[str]:
    """The Surface Maps window's tabs, its maps with their pins (only the shown
    world's are drawn), and a row of figures a site, shown while it is picked."""
    out = ["\ttype te_sr_surface_tabs = flowcontainer {", "\t\tdirection = horizontal", "\t\tspacing = 8"]
    for world in SURFACE_BODIES:
        out += [""] + _surface_tab(world)
    out += ["\t}", "", "\ttype te_sr_surface_maps = widget {", f"\t\tsize = {{ {SURFACE_W} {SURFACE_H} }}"]
    for world in SURFACE_BODIES:
        out += ["", "\t\twidget = {", f"\t\t\tsize = {{ {SURFACE_W} {SURFACE_H} }}",
                f'\t\t\tvisible = "[{_surface_shown(world)}]"', "", "\t\t\ticon = {",
                f"\t\t\t\tsize = {{ {SURFACE_W} {SURFACE_H} }}",
                f'\t\t\t\ttexture = "{COLONY_BANNER_DIR}/surface_{world}.dds"',
                "\t\t\t\talwaystransparent = yes", "\t\t\t}"]
        for site in world_sites(world):
            out += ["\t\t\t" + line for line in _surface_pin(site)]
        out += ["\t\t}"]
    out += ["\t}", "", "\ttype te_sr_surface_site_rows = flowcontainer {", "\t\tdirection = vertical",
            "\t\tignoreinvisible = yes"]
    for world in SURFACE_BODIES:
        for site in world_sites(world):
            out += [""] + _site_row(site, picker=True, surface=True)
    return out + ["\t}"]


def _op_scope(op: int) -> str:
    return (f"GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).AddScope( 'op', MakeScopeValue( "
            f"'(CFixedPoint){op}' ) ).End")


# Another country's colonies (National Info, spec docs/superpowers/specs/
# 2026-11-02-charts-help-national-info-design.md § 6.4): every world the shown
# Country holds, read on Country, with nothing to press. The player's own
# Colonies section (te_sr_colony_rows, under the entry) stays the player's.
def _country_sv(name: str) -> str:
    return f"Country.MakeScope.ScriptValue('{name}')"


def _brief_row(site: Site) -> list[str]:
    """One colony in another country's Colonies (te_sr_colony_brief_row):
    shown while the shown country holds it (sr_disp_site_<key> 1), its icon,
    its name with the colonies' hover, and under Simple and Full Colonies its
    people against its room."""
    k = site.key
    held = f"EqualTo_CFixedPoint( {_country_sv(f'sr_disp_site_{k}')}, '(CFixedPoint)1' )"
    contested = f"EqualTo_CFixedPoint( {_country_sv('sr_disp_colonies_contested')}, '(CFixedPoint)1' )"
    out = ["\t\tte_sr_colony_brief_row = {"]
    out += _override("brief_visible", f'visible = "[{held}]"')
    out += _override("brief_icon", f'texture = "gfx/interface/icons/space_race_icons/colony_{site.kind}.dds"')
    out += _override("brief_name", f'text = "sr_site_name_{k}"', f'tooltip = "je_space_race_widget_colony_site_tt_{k}"')
    out += _override("brief_people", f'visible = "[{contested}]"',
                     f"raw_text = \"#v [{_country_sv(f'sr_disp_site_pop_{k}')}|K]#! / "
                     f"[{_country_sv(f'sr_site_room_{k}')}|K]\"")
    return out + ["\t\t}"]


def _queue_row(n: int) -> list[str]:
    op = _op_scope(n)
    out = ["\t\tte_sr_mq_row = {"]
    out += _override("mq_visible", f'visible = "[{_eq(f"sr_disp_mq_{n}", 1)}]"')
    out += _override("mq_place", f'raw_text = "{n}."')
    out += _override("mq_world", f"text = \"[JournalEntry.GetCountry.GetCustom('sr_mq_{n}_world_name')]\"")
    out += _override("mq_module", f"text = \"[JournalEntry.GetCountry.GetCustom('sr_mq_{n}_module_name')]\"")
    if n == 1:
        out += _override("mq_up_button", "visible = no")
    else:
        up = "GetScriptedGui('sr_colony_module_queue_up_sgui')"
        out += _override("mq_up_button",
                         f"enabled = \"[{up}.IsValid( {op} )]\"",
                         "click_modifiers = {",
                         f"\tondefault = \"[{up}.Execute( {op} )]\"",
                         f"\tonalt = \"[{up}.Execute( {_op_scope(n + QUEUE_TOP_OP)} )]\"",
                         "}",
                         f'tooltip = "{_reasoned("sr_colony_module_queue_up_sgui", op)}"')
    out += _override("mq_remove_button",
                     f"enabled = \"[GetScriptedGui('sr_colony_module_queue_sgui').IsValid( {op} )]\"",
                     f"onclick = \"[GetScriptedGui('sr_colony_module_queue_sgui').Execute( {op} )]\"",
                     f'tooltip = "{_reasoned("sr_colony_module_queue_sgui", op)}"')
    return out + ["\t\t}"]


def _slot_row(n: int) -> list[str]:
    out = ["\t\tte_sr_cf_slot_row = {"]
    out += _override("slot_visible", f'visible = "[{_eq(f"sr_disp_cf_slot_{n}", 1)}]"')
    out += _override("slot_name", f"text = \"[JournalEntry.GetCountry.GetCustom('sr_cf_slot_{n}_name')]\"")
    out += _override("slot_frac", f'value = "[FixedPointToFloat( {_sv(f"sr_disp_cf_slot_{n}_frac")} )]"')
    out += _override("slot_eta", f'text = "je_space_race_widget_cf_slot_{n}_eta"')
    return out + ["\t\t}"]


def _window_row(body: str) -> list[str]:
    """One destination in Next Windows (colony management design § 6): its name,
    its window and its transit by our drive. Loc: sr_window_name_<body> and
    je_space_race_widget_win_<wait|paid|transit>_<body>."""
    row, state = f"sr_disp_win_row_{body}", f"sr_disp_win_state_{body}"
    out = ["\t\tte_sr_window_row = {"]
    out += _override("win_visible", f'visible = "[{_eq(row, 1)}]"')
    out += _override("win_name", f'text = "sr_window_name_{body}"')
    out += _override("win_any_visible", f'visible = "[{_eq(state, 0)}]"')
    out += _override("win_open_visible", f'visible = "[{_eq(state, 1)}]"')
    if body in NO_WINDOW:
        out += _override("win_wait", "visible = no")
        out += _override("win_paid", "visible = no")
    else:
        out += _override("win_wait", f'visible = "[{_eq(state, 2)}]"', f'text = "je_space_race_widget_win_wait_{body}"')
        out += _override("win_paid", f'visible = "[{_eq(state, 3)}]"', *_paid_text(body))
    out += _override("win_transit", f'text = "je_space_race_widget_win_transit_{body}"')
    return out + ["\t\t}"]


# Cede Colony's picker, one list per place it opens from. A war goal's ceding
# country is the one the goal is pressed against; a treaty's, the article's
# source. right_click_menu.gui shows the one that matches, hiding the other as
# vanilla hides its war-goal company list in a treaty.
CEDE_SOURCES = (("war", "WarGoalDraft.GetTarget"), ("treaty", "ArticleDraft.GetFirstOrSource"))
CEDE_ROW = 3  # tiles a row, as the engine's list wrapped them (datamodel_wrap)


def _cede_list(name: str, source: str) -> list[str]:
    out = [f"\ttype te_sr_cede_site_list_{name} = flowcontainer {{",
           "\t\tdirection = vertical",
           "\t\tignoreinvisible = yes",
           "\t\tspacing = 5"]
    for loc in LOCATIONS:
        here = [s for s in SITES if s.location == loc]
        for row in range(0, len(here), CEDE_ROW):
            out += ["", "\t\tflowcontainer = {",
                    "\t\t\tparentanchor = hcenter",
                    "\t\t\tignoreinvisible = yes",
                    "\t\t\tspacing = 5"]
            for site in here[row:row + CEDE_ROW]:
                held = f"{source}.MakeScope.ScriptValue('sr_cede_held_{site.key}')"
                out += ["", "\t\t\tte_sr_cede_site_tile = {",
                        f"\t\t\t\tdatacontext = \"[GetBuildingType('{site_building(site)}')]\"",
                        f"\t\t\t\tvisible = \"[EqualTo_CFixedPoint( {held}, '(CFixedPoint)1' )]\"",
                        "\t\t\t}"]
            out += ["\t\t}"]
    return out + ["\t}"]


def render_gui() -> str:
    out = [HEADER.rstrip("\n"),
           "### Solar System Colonization's per-world and per-slot rows, from",
           "### gen_solar_sites.SITES (slices 2-3 design §§ 3, 8, 10). The row types are in",
           "### space_race_widget.gui: te_sr_site_row (Solar System, every world under its",
           "### location, in panel_order(), filtered by default), te_sr_colony_row",
           "### (Colonies, every world, shown while ours; audit SPC-5), te_sr_cf_slot_row",
           "### (Colony Fleets, one per fleet slot), te_sr_mq_row (the Modules view's queue,",
           "### one per place), te_sr_free_row (the Autonomy view's Free Colonies, every",
           "### world, shown while free; slice 5 design § 9) and te_sr_window_row (Mission",
           "### Control's Next Windows, one per destination, sr_launch_window_widgets.gui;",
           "### colony management design § 6). Each value is a display value",
           "### of sr_sites_display_generated.txt (the Defenses view's, of",
           "### sr_fleets_display_generated.txt), the scripted GUIs are in sr_colony_sguis.txt.",
           "### te_sr_cede_site_list_war and _treaty are Cede Colony's picker, the worlds the",
           "### ceding country holds by location; its tile, te_sr_cede_site_tile, is in",
           "### right_click_menu.gui. te_sr_target_picker_rows is the colony target popup's",
           "### list (UI pass design § 5): every world by location, with its launch window,",
           "### Target button and people room, filtered to the worlds we can target by default.",
           "### te_sr_colony_brief_rows is another country's Colonies (National Info):",
           "### every world, shown while the shown Country holds it, read on Country,",
           "### with nothing to press (te_sr_colony_brief_row). The Colonies window",
           "### (te_sr_colony_popup; the owner, 2026-11-23) takes te_sr_colony_switch_rows,",
           "### its list of our colonies, and te_sr_colony_pages, a page a world",
           "### (te_sr_colony_page) filled from its row's blocks. te_sr_map_locations is the",
           "### system map's nine columns (te_sr_map_location), each with its sites'",
           "### markers (te_sr_map_pip); a location picked there (sr_ss_loc) lists that",
           "### location alone in te_sr_solar_system_rows. te_sr_surface_tabs, _maps and",
           "### _site_rows fill the Surface Maps window (te_sr_surface_popup).",
           "",
           "types sr_sites_generated_rows_types",
           "{",
           "\ttype te_sr_solar_system_rows = flowcontainer {",
           "\t\tdirection = vertical",
           "\t\tignoreinvisible = yes",
           "\t\tspacing = 2"]
    for loc in LOCATIONS:
        out += ["", "\t\tte_sr_subheader = {",
                f'\t\t\tvisible = "[{_ss_listed(loc, _ge(f"sr_disp_ss_filtered_{loc}", 1))}]"',
                '\t\t\tblockoverride "subheader_text" {',
                f'\t\t\t\ttext = "je_space_race_widget_ss_loc_{loc}"',
                "\t\t\t}",
                "\t\t}"]
        for site in SITES:
            if site.location == loc:
                out += [""] + _site_row(site, picker=False)
    out += ["\t}", "",
            "\ttype te_sr_target_picker_rows = flowcontainer {",
            "\t\tdirection = vertical",
            "\t\tignoreinvisible = yes",
            "\t\tspacing = 2"]
    for loc in LOCATIONS:
        out += ["", "\t\tte_sr_subheader = {",
                f'\t\t\tvisible = "[Or( GetVariableSystem.Exists(\'{TP_ALL}\'), {_ge(f"sr_disp_tp_count_{loc}", 1)} )]"',
                '\t\t\tblockoverride "subheader_text" {',
                f'\t\t\t\ttext = "je_space_race_widget_ss_loc_{loc}"',
                "\t\t\t}",
                "\t\t}"]
        for site in SITES:
            if site.location == loc:
                out += [""] + _site_row(site, picker=True)
    out += ["\t}", "",
            "\ttype te_sr_colony_rows = flowcontainer {",
            "\t\tdirection = vertical",
            "\t\tignoreinvisible = yes",
            "\t\tspacing = 4"]
    for site in panel_order():
        out += [""] + _colony_row(site)
    out += ["\t}", "",
            "\ttype te_sr_colony_switch_rows = flowcontainer {",
            "\t\tdirection = vertical",
            "\t\tignoreinvisible = yes",
            "\t\tspacing = 2"]
    for site in panel_order():
        out += [""] + _switch_row(site)
    out += ["\t}", "",
            "\ttype te_sr_colony_pages = flowcontainer {",
            "\t\tdirection = vertical",
            "\t\tignoreinvisible = yes"]
    for site in panel_order():
        out += [""] + _colony_page(site) + _colony_gone(site)
    out += ["\t}", "",
            "\ttype te_sr_map_locations = flowcontainer {",
            "\t\tdirection = horizontal"]
    for loc in LOCATIONS:
        out += [""] + _map_location(loc)
    out += ["\t}", ""] + surface_rows() + [""]
    # The near-Earth asteroids' box in the Bases view (gen_ebase.near_earth_row).
    out += _ebase_view().near_earth_row()
    out += ["",
            "\ttype te_sr_cf_slot_rows = flowcontainer {",
            "\t\tdirection = vertical",
            "\t\tignoreinvisible = yes",
            "\t\tspacing = 2"]
    for n in range(1, FLEET_SLOTS + 1):
        out += [""] + _slot_row(n)
    out += ["\t}", "",
            "\ttype te_sr_mq_rows = flowcontainer {",
            "\t\tdirection = vertical",
            "\t\tignoreinvisible = yes",
            "\t\tspacing = 2"]
    for n in range(1, QUEUE_SLOTS + 1):
        out += [""] + _queue_row(n)
    out += ["\t}", "",
            "\ttype te_sr_window_rows = flowcontainer {",
            "\t\tdirection = vertical",
            "\t\tignoreinvisible = yes",
            "\t\tspacing = 1"]
    for body in WINDOW_ORDER:
        out += [""] + _window_row(body)
    out += ["\t}", "",
            "\ttype te_sr_free_rows = flowcontainer {",
            "\t\tdirection = vertical",
            "\t\tignoreinvisible = yes",
            "\t\tspacing = 2"]
    # A confederation of a shared world's free colonies (#2061), above the rows
    # (te_sr_confed_line, space_race_widget.gui).
    for world in CONFED_WORLDS:
        out += ["", "\t\tte_sr_confed_line = {",
                f'\t\t\tvisible = "[{_eq(f"sr_disp_confed_{world}", 1)}]"',
                f'\t\t\ttext = "je_space_race_widget_free_confed_{world}"',
                f'\t\t\ttooltip = "je_space_race_widget_free_confed_{world}_tt"',
                "\t\t}"]
    for site in panel_order():
        out += [""] + _free_row(site)
    out += ["\t}", "",
            "\ttype te_sr_colony_brief_rows = flowcontainer {",
            "\t\tdirection = vertical",
            "\t\tignoreinvisible = yes",
            "\t\tspacing = 2"]
    for site in panel_order():
        out += [""] + _brief_row(site)
    out += ["\t}"]
    for name, source in CEDE_SOURCES:
        out += [""] + _cede_list(name, source)
    out += ["}"]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
# The entry's declarations (1.15 scaling_modifiers_while_active, #1404)
# ---------------------------------------------------------------------------

ENTRY = "je_space_race_solar_colonization"


def _declaration(modifier: str, limit: str, value: str) -> list[str]:
    """One scaling_modifiers_while_active block: VALUE while LIMIT holds, else 0."""
    return ["\tscaling_modifiers_while_active = {",
            f"\t\tmodifier = {modifier}",
            "\t\tvalue = {",
            "\t\t\tvalue = 0",
            "\t\t\tif = {",
            f"\t\t\t\tlimit = {{ {limit} }}",
            f"\t\t\t\tadd = {value}",
            "\t\t\t}",
            "\t\t}",
            "\t}"]


def entry_declarations() -> list[tuple[str, str, str]]:
    """(modifier, limit, value) for every modifier the generated file declares:
    each world's two specializations at sr_site_mult_<a|b>_<key>, and under
    races only its discoveries' two outcomes at 1, while the holder's
    <modifier>_held record (the world's sync) names it (under simple and full
    colonies an outcome is its world's boon, DISCOVERY_BOONS, and declares
    nothing); each facility's at its effective levels (boons included) under
    simple and full colonies, a hook's cost (Facility.bills) the same way."""
    out = []
    for site in SITES:
        for slot, modifier in zip(("a", "b"), spec_modifiers(site)):
            out.append((modifier, f"has_variable = {modifier}_held", f"sr_site_mult_{slot}_{site.key}"))
        for d in site.discoveries:
            for modifier in discovery_modifiers(d):
                out.append((modifier, f"has_variable = {modifier}_held NOT = {{ sr_colonies_contested_enabled = yes }}",
                            "1"))
    for f in FACILITIES:
        if f.modifier or f.bills:
            out.append((f"sr_module_{f.key}",
                        f"sr_colonies_contested_enabled = yes sr_mod_units_{f.key} > 0", f"sr_mod_units_{f.key}"))
    return out


def render_entry_declarations() -> str:
    out = [HEADER.rstrip("\n"),
           "# Solar System Colonization's per-world modifiers, from gen_solar_sites.SITES,",
           f"# declared on {ENTRY} (1.15 scaling_modifiers_while_active, #1404;",
           "# docs/superpowers/specs/2026-11-06-scaling-modifiers-design.md § 4.10). The",
           "# rest of the entry, its six population and autonomy modifiers and",
           "# sr_solar_system_trade among them, is hand-written in je_space_race.txt.",
           "#",
           "# The value's root is the owning country. A world's modifier is on while the",
           "# holder's <modifier>_held record names it: sr_site_sync marks it (the",
           "# world's mirror, sr_sites_generated.txt) and clears it when the world goes or is",
           "# occupied. A specialization is at its level times the colony's staffing and the",
           "# charter's share (sr_site_mult_<a|b>_<key>), a discovery outcome at 1 under races",
           "# only (under simple and full colonies it is its world's boon instead), a",
           "# facility at its staffed levels at the colonies that serve us, doubled where a",
           "# discovery there boosts it (sr_mod_units_<type>).",
           "# A declaration applies only while the entry is active; a colony holder's always",
           "# is (its `possible`). has_modifier cannot see a declared modifier: read the",
           "# record instead.",
           f"INJECT:{ENTRY} = {{ # REVIEWED 2026-11-06: generated declarations kept out of the hand-written entry; a cross-file INJECT onto a mod-only entry applies (scripting_best_practices.md § Load Order, facts 4 and 8)"]
    site_of = {}
    for site in SITES:
        for m in spec_modifiers(site):
            site_of[m] = site
        for d in site.discoveries:
            for m in discovery_modifiers(d):
                site_of[m] = site
    shown = None
    for modifier, limit, value in entry_declarations():
        site = site_of.get(modifier)
        heading = f"# {site.name} ({site.key})" if site else "# The facilities (colony management design § 7)"
        if heading != shown:
            out += ["", f"\t{heading}"]
            shown = heading
        out += _declaration(modifier, limit, value)
    out.append("}")
    return "\n".join(out) + "\n"


def plan_outputs(root: Path = ROOT) -> dict[Path, str]:
    return {
        EFFECTS_OUT: render_effects(),
        ENTRY_OUT: render_entry_declarations(),
        TRIGGERS_OUT: render_triggers(),
        VALUES_OUT: render_values(),
        DISPLAY_OUT: render_display(),
        BUILDINGS_OUT: render_buildings(),
        CUSTOM_LOC_OUT: render_custom_loc(),
        GUI_OUT: render_gui(),
    }


def regenerate(mod_state=None, *, root: Path = ROOT, dry_run: bool = False) -> dict:
    """Post-load entry point (mod_state_server.POST_LOAD_REGENERATORS) and CLI body.

    Needs no mod state. Writes a file only when its content changed; script
    files get one UTF-8 BOM.
    """
    changed = []
    for relative, text in plan_outputs(root).items():
        target = root / relative
        expected = text.encode("utf-8-sig")
        if not target.exists() or target.read_bytes() != expected:
            changed.append(str(relative))
            if not dry_run:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(expected)
    return {"changed": bool(changed), "changed_files": changed}


# The families a call with only the key reaches through sr_site_by_key (DO), each
# with its chain by index.
BY_KEY_FAMILIES = (SET_FREE, REJOIN, RELEASE, FOUND, INSTALL, MIRROR_ON, UNMIRROR)
# Every Shaped family.
SHAPED_FAMILIES = (*BY_KEY_FAMILIES, MONTHLY, ARRIVE, AI_PLAN, AUT_STEP, HOLD, DECLARE)


def per_world_text(text: str) -> str:
    """`text` (an effects file's) as each world runs it: every Shaped family's
    effects taken out and put back once a world, as `<family's effect>@<key> = {
    <its body, the world's arguments in> }`. For tests and tools that count what
    a world's effects write across the file."""
    out = text
    for family in SHAPED_FAMILIES:
        for name in family.shapes():
            d = re.search(rf"(?m)^{re.escape(name)}\s*=\s*\{{", out)
            if not d:
                raise ValueError(f"no definition of {name}")
            depth, i = 1, d.end()
            while depth:
                depth += (out[i] == "{") - (out[i] == "}")
                i += 1
            out = out[:d.start()] + out[i:]
    worlds = [f"{family.name(site)}@{site.key} = {{{family.body_in(text, site)}}}"
              for family in SHAPED_FAMILIES for site in SITES if family.only(site)]
    return out + "\n" + "\n".join(worlds) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="report what would change; write nothing")
    mode.add_argument("--check", action="store_true", help="exit 1 if any output is stale")
    args = parser.parse_args()
    result = regenerate(dry_run=args.dry_run or args.check)
    verb = "stale" if args.check else "would write" if args.dry_run else "wrote"
    for path in result["changed_files"]:
        print(f"{verb}: {path}")
    if not result["changed"]:
        print("solar sites: current")
    return int(args.check and result["changed"])


if __name__ == "__main__":
    raise SystemExit(main())
