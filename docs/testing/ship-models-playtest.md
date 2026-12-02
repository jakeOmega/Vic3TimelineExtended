# Ship models play-test checklist

What the next play-test should look at in the mod's own 3D ship models (GitHub issue #2228; pipeline in
`docs/guides/ship_models.md`). In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the
play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own
section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** an unmerged model by copying its folders and the fleet file (`docs/guides/ship_models.md`, "Adding a
  model" step 9), or from `main` once it has merged.
- **Getting the ship.** The Guided Missile Ship needs the Guided Missiles technology; grant it from the console in a
  late start rather than playing up to it. Compare it with an ASW Destroyer, which still borrows vanilla's destroyer.
- **Logs.** Read `debug.log`, not `error.log`; search for `te_destroyer_modern`, `te_gun_naval_127`, `te_ciws`,
  `te_naval_weapons_modern` and `02_extra_fleet_entities`.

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
