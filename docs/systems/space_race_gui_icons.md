# Space Race GUI: Icons

The Space Race panels' overview (the GUI style guide pass, September 2026) draws 63 icons of its own, including three pie layers, ten for the kinds of world in Our Colonies, thirteen on a colony's page and the twenty-two of the fleet cards and Locations, and four banner pictures. They were vanilla or borrowed placeholders in the first rounds of the pass (`gui_style_guide.md` rule 10), and PR #586 replaced them. The icons live in `gfx/interface/icons/space_race_icons/`, the banners in `gfx/interface/illustrations/space_race/`. The programme row's seven single-state icons are the journal-entry icons painted in PR #571 (`gfx/interface/icons/event_icons/je_space_race_<m>.dds`), used as they are.

**Where each is set.** Every icon is a literal `texture = "…"` line in `gui/journal_entry_widgets/space_race_widget.gui`, in the type named below, and the states are chosen by a display value's code. No script reads the paths. `SpaceRaceIconsTest` in `test_space_race_layout.py` holds each state to its file, and each tile and module row on a colony's page to its own. It also fails on any placeholder left in the widget, and, once #586's files are in the repo, on any path that does not exist.

**Remaking one.** The icons come from the icon pipeline (`scripts/image_pipeline/`). Their registry entries are the `space_part` (the one rocket, the colony's pennant, the postures' world, the battle's burst), `space` (the first, the first-to-finish mark, the stage, the ten colony kinds, the warship, the module, a colony page's crew and seven modules, the fleets' two emblems and four of their ship roles, and Earth Orbit), `space_state` (the five states, the risk, the four interstellar states, a colony page's five derived tiles, the Warships role, the four postures and Locations' three statuses) and `space_banner` (Space Fleets' four banners) categories in `icon_prompts.py`. Each entry's `now` field names the placeholder it replaced. The pies are plain discs from `scripts/image_pipeline/gen_ch_model_pie_textures.py`. Change the entry, re-render, review, then `write`. The GUI needs no edit unless a file name changes.

**The rule for the set** is the UN's (`un_gui_icons.md`): simple and easy to recognize at 32–40 px. The five state icons and the risk share one emblem, a silver rocket with red fins, and differ by what surrounds it.

## Overview: the milestone's state

Shown at 36 px, one at a time, chosen by `sr_disp_status_<m>` (and Idle by the scripted GUI's `is_shown`). Set in `te_sr_overview_milestone`.

| State | Shows | File |
|---|---|---|
| Idle (colonization not running) | the rocket, greyed | `state_idle.dds` |
| Standard (where every milestone starts) | the rocket rising on a short flame | `state_standard.dds` |
| Safe (the word carries the weekly cost) | the rocket on its pad inside a blue shield | `state_safe.dds` |
| Ambitious (the word carries the weekly cost) | the rocket climbing at a slant on a long flame | `state_ambitious.dds` |
| Shielded (post-setback review; no longer shown since the cooldown went, 2026-10-31) | the rocket under a glass dome, vanilla's clock at its foot | `state_shielded.dds` |

The list asked for an empty launch gantry for Idle; at 36 px the gantries were thin lattices, so Idle is the rocket greyed. It also asked for a white rocket, which loses its body in the cut-out, so the rocket is silver.

## Overview: risk, the first, the stage

| Cell | Shows | File |
|---|---|---|
| Setback risk (lit while a roll is made, 25% otherwise) | the rocket cracked, under vanilla's warning mark | `risk.dds` |
| The first: open (lit) / claimed (25%) | a gold pennant on a staff, planted on a grey crater rim | `first.dds` |
| Colonization's stage | a rust-red ringed planet, a small domed settlement on its upper edge | `stage.dds` |

The risk icon was to be a cracked nozzle; the nozzle alone is a speck at 36 px, so the whole rocket is cracked. The First cell is set in `te_sr_ov_first`, the stage in the solar colonization overview root. The 25% fades are by design: they are the icon's "off" state, not a placeholder.

## Programme row: the first-to-finish mark

| Mark | Shows | File |
|---|---|---|
| We were first (18 px, top right of the entry's icon) | a bold gold pennant on a short staff | `first_mark.dds` |

Set in `te_sr_ov_prog_cell` and `te_sr_ov_prog_cell_interstellar`.

## Programme row: the interstellar icon, four states

The Interstellar Probe and Interstellar Probe: Awaiting Data share one 44 px icon in the programme row (owner's play-test, round 3). Each state is its own icon with its own texture and tooltip (`je_space_race_widget_prog_interstellar_<n>`), shown by one test on `sr_disp_prog_interstellar`, so only one ever shows. The art carries the state, so none is faded. Set in `te_sr_ov_prog_cell_interstellar`.

| Code | State | Shows | File |
|---|---|---|---|
| 0 | Not begun (or another power finished it first) | the #571 probe icon, greyed | `interstellar_not_begun.dds` |
| 1 | Under way | the probe icon, a brass wrench at its corner | `interstellar_under_way.dds` |
| 2 | Launched, awaiting data | the #571 radio-dish icon, vanilla's clock at its corner | `interstellar_awaiting_data.dds` |
| 3 | Data received | the dish icon, vanilla's green check at its corner | `interstellar_data_received.dds` |

The list asked for four new drawings. The art builds them on the #571 journal icons instead, so the row keeps the Space Race's painted disc.

## Colonization: the worlds pie

Three stacked `progresspie` layers in `te_sr_ov_pie` (the recipe in `gui_modding_guide.md`, "Pie charts of script-held data"), each a 256×128 texture drawn as frame 2 of 128. Plain discs from `gen_ch_model_pie_textures.py`, checked for colour-blind contrast on every pair.

| Layer | Colour | File |
|---|---|---|
| The unclaimed rest (the disc) | muted grey `#8c8474` | `pie_unclaimed.dds` |
| Worlds claimed by anyone | rust red `#cf4a2a` | `pie_claimed.dds` |
| Ours, on top | bright gold `#ecc043` | `pie_ours.dds` |

## Colonies: the kind of world

One icon for each of ten kinds of world, not one for each of the 40 worlds. It shows at 24 px, left of the world's name, in `te_sr_colony_row`, which takes the file from a `colony_icon` block override on each of the 40 generated rows (`gen_solar_sites.py`, audit SPC-19). A row shows the icon of the kind its world belongs to. `ColoniesTest` holds every row to its kind.

| Kind | Worlds | Shows | File |
|---|---|---|---|
| The Moon | Shackleton, Peary, Tranquility, Marius Hills, Daedalus, Imbrium | a mid-grey Moon, evenly lit, with dark seas across its face and a few bright craters | `colony_moon.dds` |
| Mars | Valles Marineris, Olympus Mons, Hellas, Utopia, Arcadia | a rust-red planet with canyon scars and a pale polar cap | `colony_mars.dds` |
| Asteroid | Ceres, Vesta, Psyche, Pallas, Hygiea | a lumpy, cratered grey-brown rock | `colony_asteroid.dds` |
| Jovian moon | Io, Europa, Ganymede, Callisto, Himalia, Amalthea | a cratered moon before a banded orange gas giant | `colony_jovian.dds` |
| Venus | Venus | a smooth pale-yellow planet with soft cloud bands | `colony_venus.dds` |
| Mercury | Mercury | a grey planet of cracked rock, shaded on its lower right | `colony_mercury.dds` |
| Saturnian moon | Titan, Enceladus, Rhea, Mimas, Iapetus | a hazy orange planet with a tan ring tilted across its middle | `colony_saturnian.dds` |
| Uranian moon | Titania, Oberon, Miranda, Ariel | an icy grey-blue moon with dark craters | `colony_uranian.dds` |
| Neptunian moon | Triton, Proteus | a pink moon with a dark geyser streak across it | `colony_neptunian.dds` |
| Dwarf planet | Pluto, Eris, Makemake, Haumea, Sedna | a tan-and-brown dwarf planet with a pale heart patch and a tiny moon | `colony_dwarf.dds` |

The kinds group worlds by the body they orbit. Each falls inside one stage (the Moon in stage 0, Mars and the asteroids in stage 1, the Jovian moons and Venus in 2, Mercury and the Saturnian moons in 3, the Uranian and Neptunian moons in 4, the dwarf planets in 5), so no kind's icon sits under two stage headings. A world that is mostly white or pale loses its body in the cut-out, so Venus and the dwarf planet are drawn in colour. The modifiers' own icons (`icon =` on the 80 `sr_colony_*` static modifiers) are not these: they are the shared lightbulb and coins glyphs that say what kind of effect it is.

## Colonization overview and Locations: warships and modules

Where a cell names what a building does (audit SPC-6, SPC-16), it showed that building's icon until icon batch 7 (2026-10-30): Space Command's and the Space Program's. Solar System's inbound column keeps the colony fleets' rocket, so warships on their way wear their own.

| Cell | Shows | File |
|---|---|---|
| Defense and Hostile Fleet (44 px, under Full colonies) and Locations' inbound column (16 px) | a dark grey armed spacecraft with a twin turret on its back | `warship.dds` |
| Modules (44 px) | a silver habitat module in gold foil bands, a docking ring at one end | `module.dds` |

## A colony's page (2026-10-30)

The page a colony's name opens (colony management design § 8, rebuilt on the owner's review of 2026-10-30) shows each reading in a tile with its icon in an inset box at 34 px (`te_sr_page_tile`), and each module on a line with its icon at 24 px (`te_sr_page_mod_row`). Every icon is a literal `texture` line in the page body of `te_sr_colony_row`. The specializations use `module.dds`, the Slots tile too.

**Kept.** Icons that already show the thing: vanilla's population (People), battalions (Marines), construction mark (Building) and level trend (Drift), and the government administration building (Administration); the mod's Extraplanetary Base (Base Room, Mining Complex), Space Command (Orbital Yard), tourism industry (Off-World Resort), covert operation slot (Black Site) and advanced material fabricator (Materials Foundry); and the Mars colony's own icon (`colony_mars.dds`) for Terraforming's module row and Terraformed tile (era 13 spec § 7.11), the red world being made over, until the module has an icon of its own.

**Its own** (icon batch 8, 2026-10-31), each a vanilla or borrowed placeholder until then. Four tiles are the Habitat's dome with something drawn on or around it (`space_state`, derived), so the Autonomy and Defenses sections read as one family; Modules Crewed is the Modules cell's module with vanilla's population mark as its crew badge. `PAGE_ICONS` in `test_space_race_layout.py` holds each to its tile or row.

| Where | Was | Shows | File |
|---|---|---|---|
| Crews tile | `character_trait_icons/engineer.dds` | a colonist in an orange pressure suit with a gold visor, a big wrench in hand, seen from the side | `page_crews.dds` |
| Modules Crewed tile | `generic_icons/employment_not_full.dds` | the silver module with vanilla's population mark at its lower right | `page_crewed.dds` |
| Autonomy tile | `diplomatic_action_icons/liberty_desire.dds` | the Habitat's dome flying a teal flag of its own | `page_autonomy.dds` |
| Autonomy status tile | `ai_strategy_icons/subject_maintain_autonomy.dds` | the Habitat's dome with a red wax seal on a blue ribbon | `page_aut_status.dds` |
| Defenses tile and module | `building_icons/building_naval_fortification.dds` | a grey armored gun turret on a stepped armored base, on moon rock | `module_def.dds` |
| Integrity tile | `state_status_icons/has_devastation.dds` | the Habitat's dome with a crack down it | `page_integrity.dds` |
| Defense status tile | `state_status_icons/colony.dds` | the Habitat's dome with a radar dish beside it | `page_def_status.dds` |
| Habitat | `building_icons/urban_center.dds` | a dome of blue-tinted panes over a band of lit yellow windows | `module_hab.dds` |
| Spaceport | `building_icons/building_port.dds` | a gold lander on four legs on a grey pad ringed in orange | `module_port.dds` |
| Research Station | `building_icons/building_university.dds` | a silver observatory dome, a brass telescope out of its slot | `module_lab.dds` |
| Cultural Center | `building_icons/building_arts_academy.dds` | two gold theater masks, comedy and tragedy, on an amber glass dome | `module_culture.dds` |
| Training Ground | `building_icons/building_barracks.dds` | a marine in a sand-tan pressure suit leaping, rifle raised | `module_train.dds` |
| Nuclear Command Center | `building_icons/building_nuclear_plant.dds` | a steel blast door in a concrete frame, a yellow radiation sign beside it | `module_bunker.dds` |

Three of the briefs changed in review, because at 24 px they were scenes: the amphitheater under a dome was a ring of steps, so Cultural Center shows the theater masks; the twin turrets on a crater rim were specks on a large rock, so Defenses is one turret; two marines drilling were two specks, so Training Ground is one marine (in sand-tan: the first round's olive armor and orange visor drew Halo's Master Chief). The Habitat is the lighter of its candidates, so the drawn crack shows on Integrity.

## Space Fleets: the fleet cards (2026-11-14)

Each fleet in Space Fleets is a card (`te_sr_fleet_row`; owner, 2026-11-14): its ships by role as a row of icons, its readings as bars, and icons on its posture and order buttons. The first set was seventeen flat line pictograms, so the cards could be judged in game with art of their own (`gui_style_guide.md` rule 10). Ten are painted now, under the file names the pictograms had, so the GUI did not change: the emblem, the five ship roles and the four postures. The six orders and the transit marker stay drawn, because an order reads best as a sign: `scripts/image_pipeline/gen_space_fleet_pictograms.py` draws those seven on a 24-unit grid and writes them at 64 px, in cream (`#e9e2cf`, the panel's text). `FleetCardTest` in `test_space_race_layout.py` holds each cell and button to its file, the script's `--check` to the drawn files as committed, and every file to one source, the script or the registry.

| Where | Shows | File |
|---|---|---|
| A card's emblem (24 px, in the head's inset box) | a gold shield badge, a silver chevron band across it under a small silver star | `fleet.dds` |
| Warships (24 px, lit with any, 30% with none, as every role) | the Locations warship (`warship.dds`) in silver: dark grey, it sank into the card's ground at 24 px | `role_war.dds` |
| Rapid response | a slim steel-blue dart of an interceptor, its swept fins tipped in yellow | `role_rapid.dds` |
| Siege ships | a bronze armored gunship built around one huge grey cannon barrel | `role_siege.dds` |
| Assault carriers | a wide grey hull with three open hangar bays lit orange | `role_carrier.dds` |
| Tenders | an orange propellant tank in grey bands, a docking probe at its nose | `role_tender.dds` |
| Station (20 px, over the posture's word) | the world inside a blue shield | `posture_station.dds` |
| Stand off | the world inside a white ring held off it | `posture_standoff.dds` |
| Close in | the world, four arrows closing on it | `posture_closein.dds` |
| Interdict | the world behind a red-and-white striped barrier | `posture_interdict.dds` |
| Go (16 px, left of the order's word, as every order) | an arrow (drawn) | `order_go.dds` |
| Transfer | two arrows passing (drawn) | `order_transfer.dds` |
| Land (marines) | an arrow down to a line (drawn) | `order_land.dds` |
| Embark (marines) | an arrow up from a line (drawn) | `order_embark.dds` |
| Seize | a flag planted (drawn) | `order_seize.dds` |
| Destroy (in Seize's place while the order is to destroy) | a burst (drawn) | `order_destroy.dds` |
| The transit track's marker (18 px, on the bar at the share of the leg flown) | a filled dart (drawn) | `track_ship.dds` |

The five roles sit side by side, lit or at 30%, so each has a silhouette and a color of its own: the silver warship, a steel-blue dart, a bronze hull behind one gun, a grey box with orange bays, an orange tank. Four of the list's subjects changed, each for a reason the pipeline's notes already give (`icon_prompts.py`'s docstring):

- **Rapid response** was to trail a long blue exhaust. A glow cuts out to a grey blob, so the interceptor has none. Asked for in silver it came out near white, the warship's color, so its hull is steel-blue.
- **Siege ships** were to be dark grey, the warship's color; the hull is bronze, and the candidate with the most bulk was picked, since a long ship seen from the side is a sliver at 24 px.
- **Assault carriers** were a flat deck with two landers lifting off. The landers were specks and the deck came out seen from the bow, a grey wedge; three lit hangar bays read at 24 px.
- **Tenders** were a white sphere in a girder frame. White loses its body in the cut-out and a girder frame is hairlines, so the tank is orange in thick grey bands.

**The postures** share one emblem, as the milestone's states share the rocket: a teal-green world (`space_part/world`, the color of none of the kind-of-world icons) under one bold mark that says what the fleet does about it. The list asked for four scenes (a ship parked on an orbit ring, a line of ships held off, ships diving at a targeting ring, a freighter stopped at a barrier); at 20 px a scene is specks.

The roll-up and roll-down buttons at the right of a card's head are vanilla's `generic_icons/up_up.dds` (the module queue's move-up, already kept) and `generic_icons/down_down.dds`, in vanilla's round action button.

Disband, under Orders in the Fleets window only (#2387), is vanilla's `military_icons/disband_formation.dds`, the base game's own Disband Formation, on Disband and on Confirm Disband; Keep has no icon.

## Locations and a card's world (2026-11-14)

Locations is a strip (`te_sr_location_cell`, a column per location from Earth outward; owner, 2026-11-14; since 2026-12-05 eighteen locations on two lines of nine, Earth to Hygiea and Jupiter out, each line with its captions), and a fleet card's head shows the world of where the fleet is, or is bound. Both take a location's icon from `LOCATION_ICONS` in `scripts/generators/gen_space_fleets.py`: the kind-of-world icons above, by the worlds found there, at 30 px in the strip and 24 px on a card. Earth Orbit holds no colony, so it has an icon of its own (the Earth-orbit production method's embossed icon stood in at first).

| Location | Shows | File |
|---|---|---|
| Earth Orbit | the Earth, blue oceans and green and tan continents, inside a thick gold orbit ring | `location_earth.dds` |
| Mercury | Mercury | `colony_mercury.dds` |
| Venus | Venus | `colony_venus.dds` |
| Mars | Mars | `colony_mars.dds` |
| Ceres, Vesta, Psyche, Pallas, Hygiea (each its own) | the asteroid | `colony_asteroid.dds` |
| Jupiter | the Jovian moon before its giant | `colony_jovian.dds` |
| Saturn | the Saturnian moon's ringed world | `colony_saturnian.dds` |
| Uranus | the Uranian moon | `colony_uranian.dds` |
| Neptune | the Neptunian moon | `colony_neptunian.dds` |
| Pluto, Eris, Makemake, Haumea, Sedna (each its own) | the dwarf planet | `colony_dwarf.dds` |

The strip's captions and statuses are icons with their word on hover (`te_sr_location_captions`, `te_sr_location_cell`). Ours is the card's emblem (`fleet.dds`), the warships on their way the warship (`warship.dds`), and a status of ours wears its posture's icon (`posture_standoff.dds` for Blockading, `posture_interdict.dds` for Interdicting). The rest:

| Where | Shows | File |
|---|---|---|
| The others' line (18 px, left of every other power's strength) | a plain steel-grey shield badge | `fleet_other.dds` |
| Battle (20 px) | an explosion's burst on a red disc | `status_battle.dds` |
| Blockaded, Earth Blockaded | the Stand off icon, the world in its ring, on the red disc | `status_blockaded.dds` |
| Interdicted | the Interdict icon, the world behind its barrier, on the red disc | `status_interdicted.dds` |

The three statuses that are bad for us share the red disc, so red still says which side of a blockade we are on: the enemy's posture is our posture's icon on it. The battle was to be two crossed red beams over a small explosion; beams are hairlines at 20 px, and the explosion alone lost its reds to the folder's grade, so it is the burst (`space_part/burst`) on the same disc.

Space Command's four overview cells use art the panel already has: Space Command's building icon (Built a month), the warship (Fleet strength), the colonist with a wrench (`page_crews.dds`, Upkeep) and the Spaceport's lander on its pad (`module_port.dds`, Reserve). The build mix's five buttons wear the cards' role icons.

## Space Fleets: the banner (2026-11-14)

A picture heads Space Fleets (`te_sr_fleet_banner`, 480 × 110; owner, 2026-11-14): a fleet of the day, chosen by the drive our program flies on (`sr_drive_level`), so it changes as the drives do. Each is a literal `texture` line in `te_sr_fleet_banner`, and `FleetBannerTest` in `test_space_race_layout.py` holds each drive to its file. Event pictures the mod already ships stood in for the four at first.

| Drive (`sr_drive_level`) | Shows | File |
|---|---|---|
| Chemical (0) | two dark rocket warships on long orange flames over the night side of the Earth, city lights below them | `fleet_banner_chemical.dds` |
| Fusion (1) | three long dark warships under way in echelon, each on a ring-shaped engine with a blue-white fusion flame, an orbital yard falling behind at the left | `fleet_banner_fusion.dds` |
| Fusion torch (2) | three silver warships in a level line on white exhaust that runs off the picture, Jupiter a small disc at the right | `fleet_banner_torch.dds` |
| Antimatter (3) | two sleek dark warships, each throwing a thin violet beam from a ring-shaped nozzle, closing on a ringed planet | `fleet_banner_antimatter.dds` |

The exhaust carries the drive (owner, 2026-11-14): orange for chemical, blue for fusion, white for the torch, violet for antimatter. The first chemical and torch pictures were redone for it: white shuttles over a blue Earth with no flame, and plumes run back in a steep perspective that read as odd depth. The banners are the registry's `space_banner` category. Each is rendered wide (1792 × 416) and written at 960 × 220, twice the slot and exactly its shape, so the game has nothing to crop and the scene is composed for the shape: the ships sit in a band across the middle. Both sides are multiples of 4, which block compression needs.

## The Colonies window: a colony's banner (2026-12-08)

A colony's page in the Colonies window opens on a banner (owner, 2026-12-08: "we have an event image for the founding of each colony in the space race. Can we insert a cutout from each as a banner image for each colony?"): a strip of the picture its founding event (`space_race_colony_events.<n>`) shows, 960 × 140, with the world's icon, name and location over its left end on vanilla's `dark_area` under the `fade_horizontal_right` mask. `scripts/image_pipeline/gen_colony_banners.py` cuts them: `CUTOUTS` gives each world its picture, the strip's left and top edges and width in the picture's 1700 × 1200 pixels, and a mirror. Each strip was chosen by eye (`--preview` draws them as the page shows them) for what it shows right of the fade, so a subject the event window keeps at the left is mirrored to the right. Worlds that share a founding picture (Rhea, Mimas and Iapetus; the four Uranian moons; Eris, Makemake and Haumea; Shackleton and Imbrium; Peary and Daedalus) take different strips of it. That is good for now (owner, 2026-12-08): each of those worlds but the first of its group (Rhea, Titania, Eris, Shackleton) has a founding picture of its own pending in `event_image_prompts.py` (`colony_<key>`), as Peary and Daedalus do for their meeting room, and the next picture batch renders them. Each strip is written at the slot's own size, both sides multiples of 4, BC7 with mips. `test_colony_banners.py` fails when a world's founding picture changes: choose its strip again and re-run the script for that world.

## Solar System: the system map (2026-11-23)

The Solar System tab opens on a map (`te_sr_system_map`; owner, 2026-11-23: "some kind of schematic view of the solar system"): the Sun, the nine locations on their orbits and a marker for each of the 40 sites. A location's icon is its world's from "Colonies: the kind of world" and "Locations", as the fleets' Locations strip draws it. The backdrop and the markers are a diagram's parts, so they are drawn by code, not rendered (`scripts/image_pipeline/gen_space_map_art.py`, deterministic; `--check` in `test_space_race_map.py`), as the fleet cards' order signs are. Another power's colony whose holder we know is that power's flag, drawn small, so it has no file here.

| Where | Shows | File |
|---|---|---|
| Behind the map's nine columns (480 × 148) | the Sun at the left edge, an orbit through each column's center on the icons' line, the asteroid belt and the Kuiper belt as bands of specks, a few faint stars (drawn) | `map_backdrop.dds` |
| A site of ours (14 px, as every marker) | a gold disc, the Sites pie's color for ours (drawn) | `map_pip_ours.dds` |
| A site another power holds, while we have not learned whose | a red disc, the pie's color for claimed (drawn) | `map_pip_other.dds` |
| An unclaimed site | a pale ring (drawn) | `map_pip_unclaimed.dds` |
| A free colony | a teal disc (drawn) | `map_pip_free.dds` |
| An occupied colony | the red disc with a pale bar across it (drawn) | `map_pip_occupied.dds` |
| A ruined site | a grey cross (drawn) | `map_pip_ruined.dds` |
| Round our colony fleets' target (20 px, the marker inside it) | a gold ring in four arcs (drawn) | `map_target.dds` |

A colony fleet on its way to a site is the transit track's dart (`track_ship.dds`, 9 px at the marker's corner). The map's key under it shows the same files at 14 px.

## The Fleets window (2026-11-25)

A fleet's page in the Fleets window (`te_sr_fleet_page`; owner, 2026-11-25) draws nothing new: its tiles reuse the set at
a tile's 34 px. The five roles wear the cards' role icons (`role_*.dds`), the emblem at the head and the place's world are
the card's (`fleet.dds`, `LOCATION_ICONS`), and the orders' buttons and the postures keep theirs. Five tiles take an
icon from elsewhere in the panel, each for what it already means there:

| Tile | Icon | Where it comes from |
|---|---|---|
| Drive | `track_ship.dds` | the transit track's ship under way |
| Fire on Fleets | `warship.dds` | Space Command's Fleet strength cell, Locations' inbound line |
| Fire on Defenses | `module_def.dds` | the colonies' Defenses module |
| Dock | `module_port.dds` | the colonies' Spaceport module, where a fleet docks |
| Repair a Month | `page_crews.dds` | the colonist with a wrench (a colony page's crews, Space Command's Upkeep) |

`test_space_fleet_window.py` (`test_each_tile_wears_an_icon_of_the_set`) holds the pairs.

The page opens on the banner (`te_sr_fleet_page_banner`; owner, 2026-11-25): the four pictures of "Space Fleets: the
banner" below, the same files, drawn at the 960 × 220 they were painted at (the panel shows them at half that). Here
the picture follows the fleet's own drive, not the program's. A fifth drive needs its picture in both types;
`test_the_page_opens_on_the_picture_of_its_fleet_s_drive` holds the page's four to the panel's.

## Top-bar alerts (2026-11-26)

The colony module queue's two alerts (`common/alert_types/te_space_race_alerts.txt`, PR #2051) borrowed vanilla alert icons until the next icon round, as the owner asked (2026-11-25). A vanilla alert icon is one painted object on a transparent background, 150 × 150, which the game's round alert button frames; the rim's green or yellow comes from the alert's `color`, not the icon. Each is a literal `texture` line in the alert file. `/placeholder-icons?type=Alert%20Types` and `/duplicate-images` read `common/alert_types/` since #2052; this table records what each showed before. The registry entries are in the `space` category; `wire` does not reach the alert file, so a renamed file is edited there by hand.

| Alert | Was | Shows | File |
|---|---|---|---|
| No Colony Modules Queued (green: the queue is empty while the stock fills) | `alert_icons/wasted_construction.dds` (vanilla's hammer, from Insufficient Construction for Investment) | the panel's silver module with its gold bands and solar panels, idle on a dark steel cradle: fabrication with nowhere to send it | `module_queue_empty.dds` |
| Colony Module Stock Full (yellow: the stock is full and each month's points are lost) | `alert_icons/market_over_capacity.dds` (vanilla's crate under a falling red arrow, from Low Market Access) | the modules piled high, a red arrow falling past them as vanilla's falls past its crate: a full store losing value | `module_stock_full.dds` |

Three of the first four Stock Full candidates drew the arrow rising, which says the opposite: check its direction at 40 px.

The four alerts of 2026-11-30 use the panel's own icons, not vanilla's: A Rival May Lead the Race (yellow) the Rivals list's mark for a first (`space_race_icons/first.dds`), A Colony Will Demand Self-Government (yellow) and A Colony Nears Independence (red) the colony page's Autonomy tile (`space_race_icons/page_autonomy.dds`), and A Hostile Fleet Bound for Earth (red) the panel's warship (`space_race_icons/warship.dds`). None was painted at the alert's 150 px; if one reads poorly on the top bar, it is a candidate for the next icon round. Hulls or Marines Wait for Personnel (yellow, 2026-12-03) uses the Space Command's crewman, its Upkeep cell's icon (`space_race_icons/page_crews.dds`), on the same terms.

## Kept as they are

The pie's frame (`gfx/interface/backgrounds/round_frame_dec.dds`) is vanilla's decoration, used as vanilla uses it. So are the Rivals rows' band marker (`gfx/interface/progressbar/progressbar_marker.dds`) and the transparent track under it (`generic_icons/transparent.dds`), drawn as the UN's authority bar draws them. The rows have no icons of their own.
