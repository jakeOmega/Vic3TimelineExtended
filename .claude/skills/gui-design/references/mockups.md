# Making a mock-up that looks like the game

The two worked examples: [Luminaries](https://claude.ai/artifact/X1tRbKwyw4DJyHtKXY1yjR) and [World Events](https://claude.ai/artifact/P91hNbo9tEhGkDK94LzXsK) (only the owner can open them).

## Making it

1. **Use a Design canvas** (the Artifact tools' Design type) where there is one, so the owner can comment on any part of it. Otherwise write one self-contained HTML file and hand it over.
2. **One artboard a surface**: the panel, each popup, a board of tooltips, a board of alerts and events. Give each the size it has in the game's GUI units, 1 unit to 1 px. A side-panel tab is 520 wide with rows of 480; the Timeline Extended window's full screen is 1,620 across, in three columns.
3. **Generate the HTML from a small script** with one helper for each piece (section header, cell, bar, button, tooltip, flag), so a comment such as "make the divider thicker" is one edit and every board stays alike.
4. **Use the mod's own art.** Convert the `.dds` icons in `gfx/interface/icons/` and the pictures in `gfx/event_pictures/` to PNG or JPG at the size drawn (Pillow opens them). Vanilla's look comes from the owner's screenshots, or from a raw vanilla mirror where the container has one.
5. **Render every board and look at it** before handing it over. Playwright headless is enough: compare each box's `scrollHeight` with its `clientHeight`, and check bars against the figures beside them. On these two mock-ups that caught a card taller than its box and bars drawn at twice their value.

Change the same canvas when comments come in, and answer each point in the reply.

## Colors

Text colors are vanilla's, from `game/gui/textformatting.gui`:

| Use | Format | Hex |
|---|---|---|
| Body text | `default_text` | `#c2bdb8` |
| Names and figures | `#v`, `#header` | `#f0f2e0`, bold |
| Section titles, notes | `#title`, `#lore` | `#99918c` |
| Concept links | `tooltippable_concept` | `#ffac74` |
| Hoverable names | `tooltippable_name` | `#fff7a8` |
| Good | `#G` | `#64ab54`, bold |
| Bad | `#R` | `#e05757`, bold |
| In between | `#bold;yellow` | `#fff7a8`, bold |

The surfaces below were matched to screenshots by eye for the two mock-ups. They are close, not measured:

| Piece | Look |
|---|---|
| Panel ground | dark gray-green `#262a26` |
| Box or cell | `rgba(60,64,57,.45)`, 1 px border `#4b4e45`, radius 4 |
| Icon's inset box | 54 square, `rgba(0,0,0,.35)`, icon at 46 |
| Collapsible header | 40 high, `#3a3a33` to `#57503f` to `#3a3a33` left to right, gold chevron `#e0b873` |
| Button | purple `#40365a`, border `#b08d57`; greyed `#33333a` with text `#96938c`; in force `#3b3f45` with a 2 px cream border `#efe6cc` |
| Bar | 9 high, ground `#14150f`, border `#6d5c3f`, fill `#c8975a` |
| Tooltip | ground `#33282c`, 3 px border `#7d653a` |

## Type

Panels are EB Garamond: 17 for rows, values and buttons, 20 for subheadings. Tooltips and the overview's cells are Open Sans, 14 to 16. Both are on Google Fonts. Nothing the player reads to decide something is smaller (style guide, rule 3).

## What HTML allows and the game doesn't

Draw these the way the game will, or say that the build will differ:

- **Text doesn't flow freely.** Every cell in the game has a fixed width, and long text is cut or shrunk. Give the mock-up's cells fixed widths and put the longest real name in one.
- **A figure has to be readable by the panel.** One that is costly to compute is stored monthly, so it can lag (style guide, rule 5: a call to action must be live).
- **The engine may not keep the data.** The luminaries' "Past Luminaries" list became "Luminaries Who Left Us", because no way was found to show a character after death. Check anything the design depends on before the owner approves it.
- **Tab slots run out.** A strip holds five or six tabs. Check for a free one before drawing a new tab.
