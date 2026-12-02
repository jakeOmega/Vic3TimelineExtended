# Ship models: building the mod's own 3D ships

How the mod builds 3D models for its ship types instead of borrowing vanilla's (GitHub issue #2228). Every one of the
mod's 19 ship types has one: seven models, each shared by the ship types of one class and told apart by what stands
on it, and three sets of attachments. The modern destroyer came first; the other six were built from it in parallel,
and what each builder learned is below.

## Quick start

```
.venv/bin/python scripts/ship_models/build_ship_model.py destroyer_modern --preview
```

About 80 s on the dev machine, including a first-time download of io_pdx_mesh. It needs Blender 4.2 or later
(tested on 5.3): set `VIC3_BLENDER` or `blender_exe` in `paths.local.json`, or let it find `blender` on `PATH`, under
`/mnt/*/blender*/` or in Program Files. A Windows `blender.exe` run from WSL works; the script converts paths with
`wslpath`. Intermediate files (bakes, logs, `.blend` files to inspect, previews) go to `VIC3_SHIP_MODEL_WORK`,
`ship_model_work_dir` in `paths.local.json`, or `.ship_model_build/` (gitignored); previews land in the work folder's
`preview/<target>/`. A worktree has no `.venv`: use the main checkout's.

The build writes the `.mesh` and `.dds` files under `gfx/models/military/navy_modular/<folder>/`; the `.asset` file
there is hand-written. Then run `python3 scripts/generators/gen_fleet_entities.py` if the fleet block changed, and
`test_ship_models.py`.

## The models

| Model (`models/` module) | Vanilla template | Ship types (the `VARIANTS` they preview as) | LOD 0 triangles (template's) | Scale |
|---|---|---|---|---|
| Modern destroyer (`destroyer_modern`) | destroyer | Guided Missile Ship, ASW Destroyer, Pulsed Laser Escort | 16,044 (14,142) | 16 m a unit |
| Modern cruiser (`cruiser_modern`) | light cruiser | Networked Air Defense Cruiser, Swarm Coordination Vessel | 20,996 (18,807) | 13 m |
| Capital ship (`capital_modern`) | super-dreadnought | Arsenal Ship, Hypersonic Missile Platform, Antimatter Battleship | 19,742 (21,595) | 16 m |
| Stealth battlecruiser (`battlecruiser_modern`) | dreadnought | Stealth Battlecruiser | 22,988 (26,230) | 16 m |
| Modern submarine (`submarine_modern`) | submarine | Nuclear Submarine, Stealth Attack Submarine, Autonomous Swarm Submarine | 1,829 (1,988) | 18.5 m |
| Supercarrier (`carrier_modern`) | aircraft carrier | Nuclear Supercarrier, Fleet Carrier | 13,628 (15,588) | 20.7 m |
| Amphibious assault ship (`amphibious_modern`) | troop ship | Amphibious Assault Ship, Marine Assault Ship, Expeditionary Sea Base, Expeditionary Fast Transport, Orbital Support Mothership | 18,799 (20,931) | 25 m |

The attachment sets: `weapons_modern` (`te_weapons_modern/`: the 127 mm and 155 mm guns, the close-in gun, the RAM
launcher, torpedo tubes, the laser turret, the mass driver and the missile box, on one 2048 px atlas),
`aircraft_modern` (`te_aircraft_modern/`: helicopter, jet and propeller fighters, drone and tiltrotor, 1024 px) and
`submarine_fittings` (`te_submarine_fittings/`: the sail fairing, dry-deck shelter, drone hangar, UUV pods and
data-link mast, 512 px). Each model's `MODELS` entries in `gen_fleet_entities.py` say which part stands where at
each level, and its module's header says what the ship is.

The Fleet Carrier is unlocked in the propeller era but shares the supercarrier's hull, so it carries propeller
fighters on an angled deck and a modern island; a period hull of its own would be a model to add.

## How vanilla stores a ship

Three layers, all of which a new model needs:

1. **Fleet entity block** (`gfx/map/fleet_entities/`, syntax in vanilla's `fleet_entities.md` beside it). It ties a
   `ship_type` to a base entity and `attach`es one entity per modification level to each named locator of the base
   mesh: the hull on `root` for `ship_mod_slot_armor`, guns and funnels for the other slots. The ship designer, the
   map and naval battles all draw this one definition. The mod's blocks come from `gen_fleet_entities.py`; a row of
   its `SHIPS` table that names a `MODELS` entry gets that model's base entity, motion and attach list, and keeps the
   vanilla template's VFX, foam locator and damage decal positions.
2. **`.asset` file**: a `pdxmesh` names the `.mesh` file and gives each sub-mesh (`meshsettings`, by exact name) its
   textures and shader; an `entity` names the pdxmesh and its states (sounds, and for guns the `fire` state's muzzle
   particle on the `gun` node).
3. **`.mesh` and `.dds` files**. The mesh is Paradox's binary format (`@@b@`). The modular ships have no skeleton
   and no animation: a base mesh is static geometry plus named locators, and the engine rolls and pitches the whole
   ship and turns attachments to their `fire_angle`.

## The pipeline

`build_ship_model.py <target>` runs these steps; each script's header has the details.

1. **io_pdx_mesh** (ross-g's Blender add-on) is fetched at a pinned commit into the work folder and patched for
   Blender 5 and for LOD switches (see "What broke"). The repo carries no copy of it; a changed patch list fetches it
   again.
2. **Blender, headless** (`blender_build.py`). The model's script in `scripts/ship_models/models/` builds the geometry
   from measurements with the helpers in `blender_kit.py` (`prism`, `stacked_prism` for sloped and raked walls with
   window bands, `cylinder`, `dome`, `plate` for panels on a sloped wall, `beam` and `railing` for rails and masts,
   `Surface` and `text_on_hull` for plates and lettering laid on the hull, and the hull's loft in the model itself).
   Every face carries a category (`hull`, `deck`, `wall`, `glass`, `vls`, `mark`, `rail`, ...) that sets its color,
   roughness, weathering and its country-color and night-glow masks. Weathering and painted lines (plate seams, window
   frames, deck markings) come from position-based shader nodes, so they have no UV seams; the model's `procedural`
   adds its own. All parts that share an atlas are smart-projected into one UV layout (the hull's islands scaled to
   0.6, since plain plating needs fewer texels, and detail faces to 0.15), and Cycles bakes four passes: albedo (16
   samples a texel, so thin painted lines don't stair-step), material properties, masks and ambient occlusion, with
   the ship's `MOUNTS` standing on their locators so they cast occlusion. Blender bakes with no edge padding, and
   `kit.bake` then grows a 16 px margin out from every object's texels at once (see "What broke"). The parts are then
   exported with io_pdx_mesh, LOD 1 copies included.
3. **DDS** (`bake_to_dds.py`, the repo's `.venv`, Pillow 11.2+). Diffuse = albedo × AO (floor 0.40); properties,
   normal and color mask in the layout below, each capped below the bake's size (`MAX_SIDE`) since only the diffuse
   carries fine detail. DXT5 (DXT1 for the mask) with full mip chains.
4. **Install**: meshes and textures are copied into the target's folder.
5. **`--preview`** (`preview.py`): imports the installed meshes, reads their textures from the `.asset`, puts each
   weapon on its locator as the fleet block would, and renders side, top, quarter and close views with EEVEE: the
   `MOUNTS` into `preview/<target>/`, and each `VARIANTS` entry, one per ship type on the model, into its own
   subfolder. `--no-build` renders what is installed without building. Read these before any game launch.

`pdx_mesh_names.py` lists a mesh's sub-meshes with their triangles and size, its locators and its LOD switches,
with the stdlib alone, for the mod's meshes and vanilla's; `test_ship_models.py` uses it. `--damage-uv` fits a
hull's damage-decal mapping and `--tops` ray-casts a model's roofs (both below).

## Conventions a model must follow

- **Axes and scale.** In Blender: x is the beam (+x is port, as vanilla's `*_l_*` locators are), y the length with
  the bow at −y, z up, the waterline at z = 0. io_pdx_mesh converts to the game's y-up, −z-forward space. Vanilla's
  destroyer is 9.6 units long; keep a model near its template's size so the template's foam and damage effects fit.
  The destroyer is drawn at about 16 m to the unit.
- **Names.** Export sub-meshes as `LOD_Group|LOD_0|<part>_0` (the exporter takes Blender's mesh data name, which
  `make_exportable` sets); the `.asset`'s `meshsettings name` must match exactly. io_pdx_mesh's *import* flattens `|`
  to `_`, so a re-imported vanilla mesh needs its names put back before export.
- **Texture names are global.** The engine finds a texture by file name across `gfx/models/`, not by folder: vanilla's
  destroyer asset names `flag_wrinkles_diffuse.dds`, which lives in `gfx/models/utility/`. So every mod texture needs a
  `te_` name no vanilla file has, and vanilla's flag and hull-damage textures can be named bare.
- **Texture channels** (from `pdxmesh.shader` and `UnpackRRxGNormal`):
  - diffuse: RGB color; alpha must stay above 0 (the shader clips at 0.001).
  - properties (`texture_specular`): R 255 as vanilla's, G specular, B metalness, A roughness.
  - normal: x in G, y in A (y is flipped), B is the night-light glow under `EMISSIVE_NIGHT`; flat is 128/128.
  - color mask (`texture = { ... index = 6 }`): R, G, B tint the diffuse by the country's first, second and third
    unit colors under `UNIT_COLOR`. Paint the masked area light: the shader multiplies the diffuse by the color.
  - Sides must be multiples of 4 (the `dds-dimensions` CI job).
- **Hull UV set 2.** The hull's shader (`DYNAMIC_SHIP_SHADER`) places damage decals in the second UV set. Measure
  the vanilla hull being replaced with `pdx_mesh_names.py --damage-uv <hull.mesh>` and copy what it finds into
  `build_hull` (in the game's v; Blender's is 1 − v). Vanilla's hull sides are a straight side projection with one
  scale on both axes, u = a − b × y and v = c − b × z:

  | Template | a | c | b | Note |
  |---|---|---|---|---|
  | destroyer | 0.4977 | 0.7274 | 0.1031 | |
  | light cruiser, aircraft carrier | 0.4948 | 0.6753 | 0.0601 | the cruiser has one island a whole tile over |
  | dreadnought, super-dreadnought | 0.4991 | 0.7003 | 0.0569 | a fifth of the vertices on other islands |
  | troop ship | 0.4953 | 0.6826 | 0.0918 | a fifth on other islands |
  | submarine | 0.5034 | 0.7119 | 0.1562 (u), 0.1502 (v) | |

  The decks are not straight projections except the dreadnought's (v = 0.2588 + 0.0569 × |x|), so a deck mapping
  is a guess the battle check tests.
- **Locators turn.** A `LOCATORS` value may carry a fourth number, the yaw in degrees (0 faces the bow, 90 port,
  180 aft). An attachment rests along its locator and its `fire_angle` counts from there: vanilla turns its aft
  guns' locators 180° and fires them at −90, and its wing guns' 45° and 135°. `pdx_mesh_names.py` prints each
  locator's yaw, vanilla's included. That the engine reads the exporter's quaternion as it reads vanilla's matrix is
  unverified: the cruiser, capital ship, battlecruiser, carrier and amphibious ship all turn locators, and the
  play-test list checks them. If their aft mounts rest facing forward in game, fall back to yaw 0 and
  `fire_angle = 90` for them.
- **Ships fight to starboard.** As on vanilla's ships, a mount on the starboard side or the centreline turns to
  `fire_angle = 90` from a locator facing the bow (−90 from one turned aft; 45 or −45 from one turned 315 or 225), and
  a port-side mount stands still (`disabled = yes`). So do every aircraft and fitting: they have no fire state.
- **`MOUNTS` holds only what every ship type on the model carries.** The ambient-occlusion bake draws the shadow of
  each part in `MOUNTS` into the one atlas all the types share, so a part only some types mount would leave its
  shadow on the decks of the others. Each type's full fit goes in `VARIANTS`, which only `--preview` reads; aircraft
  go there alone, since a ship carries them only with a module fitted.
- **The ensign.** A two-sided grid on the `standard_flag_basic` shader with `COA_TEXTURE`; UV sets 1 and 2 both run 0
  to 1 across the flag with u = 0 at the hoist, because the wave grows with UV set 2's u.
- **Levels of detail.** Faces built while `Builder.detail` is True (rails, bollards, lettering, doors, small
  fittings) are dropped from the LOD 1 copy that `blender_kit.lod_copy` makes, so they don't shimmer once the ship is
  small on screen; parts that read from afar (launchers, domes, yards) are built with it False. The mesh's `lodperc`
  (from `export(..., lodperc=)`, the model's `LOD_PERCENT`) and the `.asset`'s `lod_percentages` must agree;
  `test_ship_models.py` checks it. Vanilla's destroyer switches at 16, 12, 8 and 4 percent of the screen.
- **Weapons** have their barrel along −y and a `gun` locator at the muzzle, which the entity's `fire` event names.
  They are drawn larger than life (`weapons_modern.SCALE`, 1.3 to 1.35), as vanilla's are, so they read at map zoom.
  Their bases sit a little below the locator, so a locator goes at deck height. Vanilla has no missile, rocket or
  beam particle: the RAM launcher, the missile box and the laser borrow gun flashes and smoke.
- **Aircraft are true size**, 20 m to the unit, origin at mid-length with the wheels at z = 0 and the nose to −y, so
  a locator marks a parking spot. Vanilla draws its biplanes nearly three times life size against its carrier; at
  true size the air wing fits a 16-unit supercarrier's deck and a Seahawk fits the destroyer's flight deck. The
  tiltrotor spans 1.22 across its rotors: space its spots for it.
- **Damage fires.** The fleet block's damage effects burn at the template's points, at 1900s deck heights: inside a
  modern superstructure or gunhouse. Each model's `DAMAGE` entry in `gen_fleet_entities.py` moves them; the generator
  clones the template's two effect entities into `te_ship_vfx/te_ship_vfx.asset` with the model's points, and
  `test_ship_models.py` fails a model without one. Keep the template's stations along the ship, and put each on a
  broad roof or deck that `pdx_mesh_names.py --tops <base.mesh> <hull.mesh> -- x,y ...` finds, clear of gunhouses,
  barrel sweeps and parking spots.
- **Vanilla's signal flags** (`flagship_signalflags_entity`) hang from vanilla's masts; a model of our own drops them.

## What a finished model looks like

The owner's verdicts on the destroyer set the bar (2026-12-01). The first build (blocky superstructure, radar faces,
stacks, missile cells, about 2,000 triangles of base) was "not bad already" but "could use a little more detailing",
and the turrets should be "a bit larger to be more visually distinct". The second pass, below, "looks great":

- **Detail to vanilla's level.** Set the model beside vanilla's ship of the same class in game (the owner compared a
  screenshot of each). Rails along every deck edge, bollards, anchors, doors, launchers and antennas of the era,
  davits, mast yards, painted plate seams, window frames and light weathering. Most of the triangles go here, and
  LOD 1 drops them.
- **Weapons larger than life**, about 1.3 times, so they read at map zoom (`weapons_modern.SCALE`).
- **Budget:** LOD 0 near vanilla's for the same class (measure it, step 1 below); the destroyer is 16,044 triangles
  against vanilla's 14,142.
- **Palette:** a little darker than real haze gray (`blender_kit.CATEGORIES`), so the ship sits with vanilla's under
  the game's lighting.

## Adding a model

Every ship type has a model, so a new one is either a new ship type, which takes the model of its class with a
`MODELS` entry and a `VARIANTS` fit of its own (step 7), or a model replacing one, such as a period hull for the
Fleet Carrier. Ask the owner which ship types a new model takes, and draw it at the length of the template those
types clone: their foam, decals and effects are the template's. One model, one PR, "Part of #2228"; several built
at once each take a branch and merge into one, as `docs/guides/git_workflow.md` describes for waves.

1. **Measure the vanilla template.** Vanilla's meshes are in the vanilla mirror (`vanilla_source_repo_path`,
   `~/src/vic3` on the dev machine) and the game install, under `game/gfx/models/military/navy_modular/<class>/`:
   `python3 scripts/ship_models/pdx_mesh_names.py <class>/*.mesh` gives each part's triangles per LOD, length and
   height, and the locator names and yaws; `--damage-uv` on its hull gives the damage UV layout. **The template's
   length wins over real-world scale**: the fleet block keeps the template's foam, damage decals and effects, so
   draw the new ship at the template's length and let the metres per unit follow (the destroyer came out near 16).
   **Budget:** LOD 0 (base, hull, flag and rigging together) within about 15% of the template's. Read the
   template's block in vanilla's `gfx/map/fleet_entities/01_fleet_entities.txt` for the slots, levels, motion values
   and any named `modification` blocks (`apply_model` drops those with the attaches). Its damage effects
   (`vfx_*_damage_entity` in `gfx/models/military/navy/vfx_entities.asset`) burn at fixed points, which step 7
   moves onto the model.
2. **Write `scripts/ship_models/models/<name>.py`.** What a module must define is in `blender_build.py`'s
   docstring; copy `destroyer_modern.py`'s layout: hull-line functions, `build_hull` with the damage UV set,
   `build_base` ending in a detail section, `build_flag`, `procedural`. Copy the helpers you need into the new
   module; move one into `blender_kit.py` once a second model uses it unchanged. Names: the module
   `<model>_modern.py` and its `NAME` `te_<model>_modern` (`cruiser_modern`, `te_cruiser_modern`), the model being
   the issue's grouping row. The atlas stays at 2048 px, as vanilla's carrier's does.
3. **New attachments**, if the class needs weapons the set lacks: add a builder, a muzzle position and a scale to
   `weapons_modern.py` (or a new set module with its own `TARGETS` row), and an `entity` to its `.asset`.
4. **Add a `TARGETS` row** in `build_ship_model.py` (atlas, folder, meshes, the attachment sets it mounts).
5. **Write the `.asset`** in the target's folder before the first preview, which reads its texture names: copy the
   destroyer's and rename every `te_destroyer_modern`. The meshsettings names are the build log's `BUILD` lines
   (`LOD_Group|LOD_0|ship_base_0` and so on), LOD 1's meshsettings and `lod_percentages` match the module's
   `LOD_PERCENT`, and the entity's states take the template's sound events.
6. **Build with `--preview` and review the renders** (next section) until they look right. A fresh work folder
   builds the attachment sets first; the bake is deterministic, so they come out byte for byte as committed.
7. **Wire it**: a `MODELS` entry in `gen_fleet_entities.py` (base entity, hull per armor level, attach per locator
   and level), the model's name on the `SHIPS` rows the owner chose, then run the generator; the fleet file's diff
   should be those blocks only.
   - **Motion**: a modern ship is heavier than its 1900s template and carries no rigging, so it rolls and leans
     less; the destroyer takes 0.6 and 2 against vanilla's 0.7 and 3.
   - **Levels**: follow the template. Vanilla's destroyer adds mounts at medium and high (an empty
     `modification = { }` at the lower levels), its light cruiser shows every mount at every level. Every level
     shows the main guns.
   - **Ship types that share a model but should look different** get one `MODELS` entry each, naming the same base
     entity with different attach lists, and a `VARIANTS` fit each for the previews.
   - **Damage fires**: a `DAMAGE` entry for the model (Conventions, "Damage fires"); the generator writes the
     effect entities.
8. **Check**: `test_ship_models.py` and `preflight.py --quick`.
9. **Deploy for the owner's look.** The model touches only its folders and the fleet file, so copying those is
   enough, and it rolls nothing else back (the game folder is usually on `main`):
   `T=$(python3 -c 'import path_constants as p; print(p.mod_deploy_target)')`, then copy every
   `gfx/models/military/navy_modular/te_*/` folder the fleet file names that `main` lacks (on a stacked branch, the
   earlier models' too; `te_ship_vfx/` with them) and `gfx/map/fleet_entities/02_extra_fleet_entities.txt` into the
   same paths under `$T`. A
   later deploy from `main` removes them. For anything else on the branch, use
   `docs/guides/git_workflow.md` § "Play-testing unmerged work".
10. **Add a section** to `docs/testing/ship-models-playtest.md` (the unlocking technologies, and anything the model
    is first to use, such as a turned locator), and a "Player guide" line to the PR body ("below the guide's level
    of detail": the guide lists ship stats, not looks). Record the numbers and anything that broke under "What broke,
    and the numbers".

## Reviewing the previews

Read every view before asking the owner to launch the game; an in-game look costs them a launch.

- `three_quarter`, `stern_quarter` and `bow` for the whole ship, `side` for proportions and the waterline, `close`
  for the superstructure.
- Crop and enlarge any fine painted line (Pillow: `crop`, then `resize` × 4 with `NEAREST`): a staircase means the
  line is too thin for the texel density; widen it or give the atlas room.
- Lettering must read left to right from both sides; parts must sit on the deck (place them with the model's
  `deck_at`), not float or sink.
- The build log's `BUILD` lines give each part's triangles; compare with step 1's budget.
- **Beside vanilla.** `preview.py` renders whatever a JSON spec lists, with the same cameras, so the template can be
  rendered for comparison. Copy its class folder, with the guns and funnels it mounts, from the game install
  (`base_game_path`; the mirror has no `.dds`) into the work folder, write a spec, and run
  `blender -b --factory-startup -P scripts/ship_models/preview.py -- spec.json` (Windows paths for a Windows
  Blender):

  ```json
  {"out": "D:\\...\\preview\\vanilla", "io_pdx_mesh_parent": "D:\\...\\vendor",
   "parts": [
    {"mesh": "...\\destroyer_base.mesh", "asset": "...\\destroyer_base.asset", "pdxmesh": "destroyer_base_mesh", "base": true},
    {"mesh": "...\\hull_destroyer.mesh", "asset": "...\\hull_destroyer.asset", "pdxmesh": "hull_destroyer_medium_mesh", "at": "root"},
    {"mesh": "...\\gun_deckmounted_01.mesh", "asset": "...\\gun_deckmounted_01.asset", "pdxmesh": "gun_deckmounted_01_mesh", "at": "gun_deckmounted_01"}]}
  ```

## What broke, and the numbers

- **io_pdx_mesh 0.91 on Blender 5.3** (Python 3.13): `from imp import reload` fails (no `imp` module); the importer
  sets `Material.shadow_method` and `blend_method`, both gone. Its export looks up each vertex with `list.index`,
  quadratic in the vertex count: vanilla's 30,000-vertex destroyer base took minutes. `IO_PDX_PATCHES` fixes all three.
- **N-gons**: the exporter's tangent pass (`calc_tangents`) takes tris and quads only; `make_exportable` triangulates
  larger faces (ear clipping, for concave ones such as the breakwater).
- **Face winding**: orienting faces by "away from the section's centre" flipped six faces at the narrow bow, where
  the outward normal is mostly along y; they baked the deck's color. The hull loft winds by construction order instead.
- **Round trip**: vanilla's `destroyer_base.mesh` imported and re-exported unchanged keeps every vertex, sub-mesh and
  locator. The export drops `sfs` (a per-UV-set float pair vanilla's newer meshes carry) and writes locators as
  position + quaternion (`p`, `q`) where vanilla writes a 4×4 `tx`. 2,302 of vanilla's 3,511 meshes have no `sfs`, so
  the engine reads meshes without it.
- **LOD switches**: the exporter writes each shape's `lod` from its name but never the object's `lodperc`, and its
  writer serializes no property of the object. Two patches add both; a dump of the built mesh now shows
  `object lodperc=[16.0]` as vanilla's shows `[16.0, 12.0, 8.0, 4.0]`.
- **Stair-stepped lines**: a painted line one or two texels wide, on a UV island turned slightly against the
  texture's axes, baked with one sample a texel as a staircase (the bridge's window frames). Wider panes and 16
  albedo samples a texel fixed it.
- **Counting triangles**: a dump's `tri[N]` is the index count, three per triangle.
- **Sizes**: LOD 0 is 12,808 triangles of base (about 10,700 of them rails and small fittings), 2,852 of hull and 384
  of ensign; LOD 1's base is 3,410. Vanilla's destroyer is 10,192 + 462 + 2,048 + 1,440 (base, hull, ensign, rigging) at LOD 0,
  down to 736 at LOD 4. The atlas bakes at 2048 px: 8.0 MB in four DDS files (the diffuse at 2048, properties and
  mask at 1024, normal at 512) and 1.9 MB of meshes, against vanilla's four 2048 px textures of 5.6 MB each. Every
  model since bakes at 2048 too (the submarine would do at 1024). The weapons' atlas grew from 512 px (1.2 MB) to
  2048 (8.0 MB) when eight parts came to share it; at 1024 it would be 3.8 MB at half the texels, which flat-colored
  weapons would barely show. The aircraft's is 1024 (3.8 MB), the submarine fittings' 512.
- **First in-game look** (2026-12-01): drawn, textured and the right way up in the ship designer and on the map, with
  bow foam and the country's flag, and the after close-in gun appears from the medium gun module up. The owner asked for more
  detail and larger turrets, which the second pass added.
- **Time**: the pipeline, from a working Blender to the first in-game build, took one session; a second model of the
  same kind should take an hour or two of measuring and preview rounds.

From the wave that built the other six models (2026-12-01, seven builders in parallel, one per model and one for
the attachments):

- **Bake padding painted over other parts.** Blender bakes the selected objects one at a time and pads each one's
  islands over every texel it doesn't own, so a later object's 16 px margin covered the islands of objects baked
  before it wherever they lay within 16 px; the packer leaves 0.004 of the atlas between islands (2 px at 512, 8 at
  2048). The submarine's orange drones smeared over its sail fairing, and the aircraft atlas came out mostly
  padding. `kit.bake` now bakes with no margin onto a cleared image, whose unbaked texels keep alpha 0, and grows
  the margin from all the texels together; it stops the build if a bake ever stops writing alpha.
- **Damage effects inside the ship.** The template's fires sat inside the destroyer's bridge and under its 01 roof,
  and inside the capital ship's barbettes. Hence the `DAMAGE` table and `te_ship_vfx.asset`.
- **`--damage-uv` misread the capital hulls.** A fifth of the dreadnought's and super-dreadnought's hull vertices
  sit on islands of another mapping, which pulled the least-squares line off; two builders refitted by hand. It now
  refits robustly (median slope, then least squares over the vertices near that line) and says how many it left out.
- **Texel density falls with length.** At 2048 px a 13-unit cruiser hull gets about 117 texels a unit against the
  destroyer's 210, so painted lines drawn for the destroyer stair-step: the cruiser widened its strakes, plate butts
  and window panes.
- **Superfiring clearance.** The battlecruiser's 155 mm gun is 0.32 tall, so the second gun's step rose from 0.80
  to 0.87 for its barrel to clear the first gunhouse; the capital ship's upper mass driver collided with the lower
  one until its barbette rose from 0.36 to 0.55 above the deck. Check every superfiring pair against the real part,
  not a stand-in.
- **Aircraft need room.** The carrier's first spots, 0.70 apart, overlapped once real jets stood on them turned 45°
  (0.66 span, 0.79 long): 0.95 clears them. On the amphibious ship a helicopter's rotor hung over the deck edge from
  spots 0.36 off the centreline, and the tiltrotor's rotors over the port edge from the spot line, so it got
  centreline spots of its own. Read the top view of every fit, aircraft included.
- **A static fitting needs a locator of its own.** The submarine's fittings stand on locators no gun uses, attached
  `disabled` in the guns slot at every level.
- **Importing vanilla's aircraft fails.** io_pdx_mesh's `object.join` raises "1-2 args execution context is
  supported" on Blender 5.3 for a mesh with several materials (vanilla's planes), so a vanilla preview leaves the
  planes out; importing with `join_materials=False` works round it.
- **`build_parts` lays parts 1.0 apart for the bake**, so a part wider than that (the tiltrotor, 1.22) shadows its
  neighbour: put it last, beside a small one.
- **`preview.py` places parts on locators only**: the attachment lineups used a copy that also takes positions.
