# Era Themes

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

Proposal (three eras, loading screens, music): https://claude.ai/artifact/4x9P25ZYk8HseSFqLrwEc3. Built so far: the interface, map and table of all three, Mid-Century, Modern and Future; eleven loading screens.

## Era Themes

- **What:** entries in the game's own Theme menu that swap the interface skin, the paper map's sea and the table for an era's look. Cosmetic: no script reads them. The player picks a group (Mid-Century, Modern, Future) or each part alone, or leaves the menu on "Country Dynamic", which follows the country's technology.
- **Country Dynamic** (owner, 2026-12-27): `dynamic_weight` decides, highest in the category wins, read for the player's own country. Television Broadcasting (era 7) opens Mid-Century at 1000, World Wide Web (era 9) Modern at 2000, Humanoid Robotics (era 11) Future at 3000; before that the base game's country themes (250 at most) show as usual. A country that is behind keeps the older look. The table's objects and cloth have no era version, so they stay the country's. **Not known: whether the game reads the weights again during play or only when a save is loaded.** Vanilla's `papermap_ep1` weight flips with every pound of GDP, which would make the map flicker if it were read often, so expect the switch at a load.
- **Files:**
  - `scripts/image_pipeline/gen_era_themes.py`: draws every image. One `Palette` an era, `--theme` draws one. The drawing code is shared; a palette also sets its corners (`corner` scales their radius, `cut` cuts them at 45 degrees) and the sea names' font. It needs the Inter Display font (sea names, speed numerals); the map also reads the game's `land_mask.dds` (`--land-mask`), and `--only skin` skips it.
  - `common/scripted_triggers/te_theme_triggers.txt`: the technology that opens each era.
  - `common/themes/te_era_themes.txt`: the menu entries. Vanilla's `themes.md` names old fields; copy `00_themes.txt`. `dlc` is optional.
  - `gfx/skins/<name>.skin` and `gfx/skins/<name>/`: each image stands in for the vanilla one of the same path under `gfx/interface`. An image a skin lacks falls back to vanilla's.
  - `gfx/map/textures/maptextures_<name>.settings` with `flatmap_<name>.dds`; `gfx/models/papermap/papermap_<name>.asset` puts the theme's textures on the base game's map edges and table meshes (a DLC's mesh would be missing for most players).
  - `test_era_themes.py`: contrast, button states, wiring and the images' sizes.

### Readability rules

A theme nobody can read for an hour is not worth its looks (owner, 2026-12-24). The tests hold the measurable ones.

- **A skin can't change text.** Font and colors stay: cream, two greys, red, green, gold, blue. So panels stay dark, and every surface is measured against all of them (WCAG contrast ratio): cream at least 7 everywhere; red and green at least 3.5 and the light grey 7 on panels. Vanilla's own panel gives 11.0, 3.4 and 6.7.
- **Muted, mid-dark, flat.** No pure black, no saturated large area, no pattern under text. Vanilla's glow at the top of a panel is cut to a slight fall-off.
- **A button's state shows in brightness, not hue alone**: normal, hovered, pressed and disabled each differ, and action, map and danger buttons keep green, blue and red with a frame on the first two. The selected ring stays vanilla's cream, which the mod's panels use as their cue.
- **Corners fit inside the slice.** A round corner wider than the border the `.gui` cuts at is stretched. 1.6 times Modern's radii fits everywhere but the tooltips (borders of 8 and 6), which keep Modern's.
- **Keep every sliced image's size, frame layout and edge positions.** The `.gui` cuts them at fixed borders. A one-color overlay is not sliced and can be 32 px.

### How the images combine

- The speed control is sheets of frames: `speedometer_current_speed` is 5 speeds by 2 rows (running, paused) of 220x128, `speedometer_pointer` 5 by 2 of 160x100, `play_button` three states of 70x54. The lever and cogwheel textures are plain metal the game cuts to shape. Running is green and paused red as in vanilla, and the play and pause symbols say the same without color.
- Overlay-blended (50% grey does nothing): the shadings, `fancy_pattern*`, `big_header_pattern`, `cloth_texture`, `velvet_texture`, `top_header_dec`, the buttons' wood, the round buttons' hover and selected images. Multiplied (white does nothing): `bg_tiling_pattern`. Color-dodged (black does nothing): `default_button_mouseover`. Alpha masks: the `*_mask` images.
- `default_button_frame` marks an action button, `default_button_frame_fancy_*` a main one. `default_button_bg*` holds three frames: normal, pressed or selected, disabled.
- **The paper map's land is not the theme's.** `coloroverlay.fxh` (`ApplyDynamicFlatmap`) replaces land with a fixed near-white and multiplies the country's color in, so a theme only sets the sea, the coast and lakes, and can't muddy country colors. `FlatmapOverlay`'s channels are folds (white), lines (black), the equator band and relief stains; an empty one turns all four off.

- **The sidebar's backing runs on behind the Timeline Extended button** (owner, 2026-12-28: it hung off the bottom). Vanilla's last piece, `sidebar_skin_bg_5`, ends at 853 and the button's slot at 865, so ours fills that image and `te_systems_window_strip`, an icon of the mod's own in `te_systems_window.gui`, carries the backing on. The base copy under `gfx/interface/main_hud/` is transparent, so the default and DLC looks are unchanged. **Not seen in game: that a skin replaces a mod's own image as it does vanilla's.** If it doesn't, the backing stops 12 short of the button's end.
- `ui_paus_frame` is the edge round the whole screen while the game is paused, sliced at 600 and 400, so it can be far smaller than vanilla's 3840x2160 (44 MB). Every DLC skin has its own.
- `paper_bg` is the journal in the outliner, message cards and the selected row of the Theme menu; `paper_bg_dark` a card inside them. Both are drawn. `paper_bg_light` (treaties, dark text) and `paper_card_bg` (tooltips the game tints) stay vanilla's. So does `tooltip_title_bg`, the purple corner behind a tooltip's title: the purple is `tooltip.gui`'s tint, and the same image carries the colors of interest groups, parties and countries, so tinting it for a theme would falsify those.
- **The map's `coast` color is also every lake's**: the land mask holds the lakes and the game paints country colors on land alone. Keep it near the sea's.

### Loading screens

- `scripts/image_pipeline/gen_loading_screens.py` holds each scene's description, the picked render and the lettering painted out of it (`PATCHES`), and writes `gfx/loadingscreens/te_load_<name>.dds`: 2560x1440, DXT1 with mips, 2.4 MB each. Four scenes are mid-century, three modern, four future.
- The game shows any picture in `gfx/loadingscreens` at random, so nothing else is wired. No theme, year or country picks one (owner, 2026-12-24: random is fine if they are roughly in the game's style). Don't override `loadingscreen_settings.txt`.
- What two rounds of FLUX.1-schnell taught: asking for "no text" brings signatures, so `LOOSE` doesn't mention text; shop fronts and modern farm machines come out lettered or badged however they are described (`wheat_harvest` has no pick); "oil painting" turns yellow, "gouache" pale.
- The raw renders are not in the repository; the picks' are in the branch history of the pull request that added them.

### Seen in game

Modern, on the laptop, 2026-12-25, Great Britain 1836: the entry shows last in the Theme menu and applies at once, the map's top edge strip matches the sea, the speed control's parts sit in place paused and at speeds 1 and 3, the Banking tab and an event read well, and the logs name no theme, skin, texture or mesh. The choice is stored in `pdx_settings.json`. The table's objects and cloth and the main menu image are other menu rows and keep the player's choice.

All three, on the laptop, later the same day (17 minutes, commit f507aca29): panels, tabs, tooltips, laws, buildings and an event read well, a hovered button is clearly brighter, nothing glares, no seam or stretched corner, the top and bottom edge strips match the sea, and the logs name nothing of ours. A loading screen of ours came up sharp and uncropped. That look led to the drawn paper sheets, the quieter alert ring, lighter lakes, a lighter Future sea (shipping lanes and names over water were faint), the darker Mid-Century header and the teak's grain, **none of which has been seen in game**.

Not looked at: pressed and greyed buttons, the map's left and right edges, memory use, an hour of play. The HUD's icons, the wreath round the country's rank and the pale outline of a hovered speed are still vanilla's.
