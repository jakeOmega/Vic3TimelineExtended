# Era Themes

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

Proposal (three eras, loading screens, music): https://claude.ai/artifact/4x9P25ZYk8HseSFqLrwEc3. Built so far: Modern.

## Era Themes

- **What:** entries in the game's own Theme menu that swap the interface skin, the paper map's sea and the table for an era's look. Cosmetic: no script reads them. The player picks the group ("Modern") or each part alone.
- **Files:**
  - `scripts/image_pipeline/gen_era_themes.py`: draws every image. One `Palette` an era; the drawing code is shared, so Mid-century and Future start as new palettes. It needs the Inter Display font (sea names, speed numerals); the map also reads the game's `land_mask.dds` (`--land-mask`), and `--only skin` skips it.
  - `common/themes/te_era_themes.txt`: the menu entries. Vanilla's `themes.md` names old fields; copy `00_themes.txt`. `dlc` is optional.
  - `gfx/skins/<name>.skin` and `gfx/skins/<name>/`: each image stands in for the vanilla one of the same path under `gfx/interface`. An image a skin lacks falls back to vanilla's.
  - `gfx/map/textures/maptextures_<name>.settings` with `flatmap_<name>.dds`; `gfx/models/papermap/papermap_<name>.asset` puts the theme's textures on the base game's map edges and table meshes (a DLC's mesh would be missing for most players).
  - `test_era_themes.py`: contrast, button states, wiring and the images' sizes.

### Readability rules

A theme nobody can read for an hour is not worth its looks (owner, 2026-12-24). The tests hold the measurable ones.

- **A skin can't change text.** Font and colors stay: cream, two greys, red, green, gold, blue. So panels stay dark, and every surface is measured against all of them (WCAG contrast ratio): cream at least 7 everywhere; red and green at least 3.5 and the light grey 7 on panels. Vanilla's own panel gives 11.0, 3.4 and 6.7.
- **Muted, mid-dark, flat.** No pure black, no saturated large area, no pattern under text. Vanilla's glow at the top of a panel is cut to a slight fall-off.
- **A button's state shows in brightness, not hue alone**: normal, hovered, pressed and disabled each differ, and action, map and danger buttons keep green, blue and red with a frame on the first two. The selected ring stays vanilla's cream, which the mod's panels use as their cue.
- **Keep every sliced image's size, frame layout and edge positions.** The `.gui` cuts them at fixed borders. A one-color overlay is not sliced and can be 32 px.

### How the images combine

- The speed control is sheets of frames: `speedometer_current_speed` is 5 speeds by 2 rows (running, paused) of 220x128, `speedometer_pointer` 5 by 2 of 160x100, `play_button` three states of 70x54. The lever and cogwheel textures are plain metal the game cuts to shape. Running is green and paused red as in vanilla, and the play and pause symbols say the same without color.
- Overlay-blended (50% grey does nothing): the shadings, `fancy_pattern*`, `big_header_pattern`, `cloth_texture`, `velvet_texture`, `top_header_dec`, the buttons' wood, the round buttons' hover and selected images. Multiplied (white does nothing): `bg_tiling_pattern`. Color-dodged (black does nothing): `default_button_mouseover`. Alpha masks: the `*_mask` images.
- `default_button_frame` marks an action button, `default_button_frame_fancy_*` a main one. `default_button_bg*` holds three frames: normal, pressed or selected, disabled.
- **The paper map's land is not the theme's.** `coloroverlay.fxh` (`ApplyDynamicFlatmap`) replaces land with a fixed near-white and multiplies the country's color in, so a theme only sets the sea, the coast and lakes, and can't muddy country colors. `FlatmapOverlay`'s channels are folds (white), lines (black), the equator band and relief stains; an empty one turns all four off.

### Not verified in game

Whether the entries show and apply, whether the map edges match the sea's brightness, and whether unselected map images take memory (`flatmap` is 20 MB). How the speed control's parts line up in motion (the lever, the pointer's swing, the cogwheel). The HUD's icons and the pale outline round a hovered speed are still vanilla's.
