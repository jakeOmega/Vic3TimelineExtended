# Ship models play-test checklist

What the next play-test should look at in the mod's own 3D ship models (GitHub issue #2228; pipeline in
`docs/guides/ship_models.md`). In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the
play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own
section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** an unmerged model by copying its folders and the fleet file (`docs/guides/ship_models.md`, "Adding a
  model" step 9), or from `main` once it has merged.
- **Getting the ships.** Each ship type needs its technology (the table in "The fleet" below); grant them from the
  console in a late start rather than playing up to them. Compare each with vanilla's ship of its class.
- **Logs.** Read `debug.log`, not `error.log`; search for `te_` model and part names (`te_destroyer_modern`,
  `te_naval_weapons_modern`, `te_ship_vfx` and so on) and `02_extra_fleet_entities`.

## The modern destroyer (proof of concept, PR for #2228)

**First look, 2026-12-01 (owner):** the ship designer and modules rows passed, and the ship drew correctly on the map
with bow foam and its flag. Battle, night and logs are still to check.

| Check | Expect | If it fails |
|---|---|---|
| **Ship designer.** Open a Guided Missile Ship design. | A gray modern destroyer: angular deckhouse with four octagonal radar faces and a dark bridge-window band, raked mast with the country's flag on its gaff, two square stacks with a band in the country's color, missile-cell grids fore and aft, a hangar and a flight deck with a white circle aft. Previews: the build's work folder, `preview/destroyer_modern/`, after a `--preview` build. | **Nothing drawn, or only the hull:** the exporter's file isn't read; look in `debug.log` for the mesh name. **Black or magenta:** a texture isn't found; check its name. **Lying on its side, or reversed:** an axis is wrong in export. |
| **Modules.** Switch the gun module light → medium → high, then the armor module. | Gun: a faceted gun forward and a white-domed close-in gun before the bridge at every level; a second close-in gun on the hangar from medium up. Armor: the hull doesn't change. | An attachment missing at every level: its locator or entity isn't found. |
| **Map.** Put the ship in a fleet and look at it on the sea, zoomed in and out. | Sits at the waterline like a vanilla destroyer, rolls gently, foam at the bow, flag waving. Readable at map zoom. | Floating or sunk: the waterline (z = 0) is off. |
| **Battle.** Fight a naval battle with it. | The gun and close-in guns turn to starboard and fire (smoke at the muzzles); hits leave damage decals and fire on the hull. Decals on the deck sit on a guessed mapping (vanilla's deck mapping isn't a straight projection), so note where they land. | No muzzle flash: the `gun` node isn't found. No damage on the hull: its second UV set is wrong. |
| **Night.** Look at it at night on the map. | The bridge windows glow faintly. | No glow is minor; note it. |
| **Logs.** After the session. | No line naming the new files. | Copy the lines into the PR. |

## The modern destroyer: detailing pass (PR for #2228)

After the first look the owner asked for more detail and larger turrets. The model gained railings, a bow bulwark,
bollards, anchors, a hull number, draft marks, doors, Harpoon and torpedo launchers, decoy launchers, satellite domes,
boat davits, mast yards and painted seams and weathering; the gun and close-in guns are drawn 35% and 30% larger. A
second level of detail (LOD 1) without the rails and small fittings takes over below 16% of the screen.

| Check | Expect | If it fails |
|---|---|---|
| **Zoom in and out** on the map and in the designer. | Close up: rails along every deck edge, the number 71 on both bows reading left to right, the turrets clearly larger than the first build's. Zooming out, the rails and fittings drop away at about the distance vanilla's destroyer simplifies, with no other change; the ship never vanishes or doubles. | **Vanishes or flickers at a distance:** the engine doesn't take our `lodperc`; drop LOD 1 (`lod_copy` in `blender_build.py`) and its `meshsettings`. **Both levels drawn at once:** the same. |
| **Rails at map zoom.** | No crawling or shimmering lines along the hull. | Shimmer: raise `LOD_PERCENT` (and the `.asset`'s `lod_percentages`) so LOD 1 takes over sooner. |
| **Battle and night** (from the first section). | As above; the larger guns still turn and fire from their muzzles. | No muzzle smoke: the `gun` locator moved with the scale; check `weapons_modern.PARTS`. |

## The fleet: a model for every ship type (PR for #2228)

Six new models, two more fits on the destroyer, and the parts they mount: 155 mm guns, RAM launchers, torpedo tubes,
laser turrets, mass drivers, missile boxes, and five aircraft drawn at true size. Every ship type's damage fires now
burn on its own roofs and decks (`te_ship_vfx.asset`), the destroyer's included.

| Ship type | Model | Technology |
|---|---|---|
| Guided Missile Ship, ASW Destroyer, Pulsed Laser Escort | modern destroyer | Guided Missiles, Sonar, Directed Energy Weapons |
| Networked Air Defense Cruiser, Swarm Coordination Vessel | modern cruiser | Network Centric Warfare, Swarm Technology |
| Arsenal Ship, Hypersonic Missile Platform, Antimatter Battleship | capital ship | Network Centric Warfare, Hypersonic Weapons, Antimatter Production |
| Stealth Battlecruiser | stealth battlecruiser | Network Centric Warfare |
| Nuclear Submarine, Stealth Attack Submarine, Autonomous Swarm Submarine | modern submarine | Advanced Submarine Technology, Rapid Deployment Forces, Swarm Technology |
| Nuclear Supercarrier, Fleet Carrier | supercarrier | Nuclear Energy, Bombing Aircraft |
| Amphibious Assault Ship, Marine Assault Ship, Expeditionary Sea Base, Expeditionary Fast Transport, Orbital Support Mothership | amphibious assault ship | Combined Arms, Precision Guided Munitions, Rapid Deployment Forces, Network Centric Warfare, Orbital Weapon Platforms |

Previews of every type are in the builders' work folders (`preview/<model>/<ship type>/`); the PR lists them.

### Every model

| Check | Expect | If it fails |
|---|---|---|
| **Ship designer**, each type, gun module light → medium → high. | Each type draws its own fit; parts appear level by level as the model's `MODELS` entry lists them, the main armament from the light level. | A part missing at every level: its locator or entity isn't found (`debug.log`). |
| **Turned mounts** (first used here): aft mounts on the cruiser, capital ship, battlecruiser and amphibious ship; the carrier's sponsons, turned 45° outboard. | At rest an aft mount points aft and a carrier sponson mount points out at 45°; in battle each turns to starboard. | Resting facing forward: the engine ignores the exported locator rotation. Fall back to yaw 0 and `fire_angle = 90` for those mounts (`docs/guides/ship_models.md`, "Locators turn"). |
| **Port mounts** in battle. | Stay still, as vanilla's port wing guns do. | |
| **Aircraft** (static entities with no states). | Drawn in the designer, on the map and in battle, standing on the deck, not turning. True size: small at map zoom beside vanilla's oversized biplanes; say whether they should be drawn larger. | Not drawn: `disabled = yes` is vanilla's documented flag for a static attachment and vanilla draws stateless entities (its hulls), so look for the entity or locator name in `debug.log`. |
| **Damage fires** in a battle. | A damaged ship burns on its decks and roofs, never inside a deckhouse; hits explode on the deck. | No fire at all: the cloned effect entities aren't read; look for `te_ship_vfx` in `debug.log`. |
| **Damage decals.** | Land on the hull sides unstretched. The deck mappings are guesses: note where they land. | |
| **New weapons firing.** | The 155 mm and mass driver fire heavy-gun flashes; RAM and the missile box puff gun smoke (vanilla has no missile trail); the laser flashes as an autocannon; the torpedo tubes leave a torpedo trail. | A trail starting in mid-air: the tubes' muzzle is 0.10 above the mount; note it. |
| **Zoom out.** | Each model drops its rails and small fittings at 16% of the screen without vanishing or doubling. | As in the destroyer's detailing pass. |
| **Logs.** | No line naming a `te_` file. | Copy the lines into an issue. |

### Each model

| Model | Look for |
|---|---|
| **Modern cruiser** | A Ticonderoga-type cruiser with two square-stacked deckhouses. The swarm vessel carries drones on its flight deck and fantail where the air-defense cruiser has its after gun, and a helicopter on the spot. |
| **Capital ship** | A long missile cruiser of the Kirov kind. Arsenal Ship: cell-covered decks and 127 mm guns; Hypersonic Missile Platform: a box launcher on each big position; Antimatter Battleship: twin-rail mass drivers and lasers. The second forward mount fires over the first. |
| **Stealth battlecruiser** | A tumblehome Zumwalt-type hull in a darker radar-absorbent gray; three 155 mm guns, the second firing over the first; lasers in place of the close-in guns at the high level; a helicopter on the flight deck only with a range module fitted. |
| **Modern submarine** | Low in the water, sail with a band in the country's color. Stealth Attack Submarine: a faceted sail fairing and a dry-deck shelter; Autonomous Swarm Submarine: a data-link mast, a drone hangar and UUV pods. Fires torpedo trails as vanilla's submarine; two damage fires, as vanilla's. |
| **Supercarrier** | Island to starboard aft of amidships, angled deck to port. More aircraft at each gun level: jets on the Nuclear Supercarrier, propeller fighters on the Fleet Carrier. The Fleet Carrier's angled deck and modern island are a known anachronism. |
| **Amphibious assault ship** | A flat-decked LHD with its island to starboard: helicopters on the Amphibious Assault Ship, jump jets and the most defenses on the Marine Assault Ship, a sparse deck on the Sea Base, one gun and a drone on the Fast Transport, every spot filled and lasers on the Orbital Support Mothership. Deck numbers read the right way up from astern. |
| **Modern destroyer: ASW and laser fits** | ASW Destroyer: trainable torpedo tubes beside the after missile cells (the starboard set turns and fires torpedo trails, the port set stands still) and a helicopter on the flight deck, besides the small fixed tubes every destroyer has amidships, so it shows two pairs; say if that reads wrong. Pulsed Laser Escort: laser turrets where the others carry close-in guns. The Guided Missile Ship looks as before. |

