# Victoria 3 GUI Modding Guide

Comprehensive reference for creating and modifying GUI elements in Victoria 3 mods.

What the mod's own panels should look like (the house style) is in [`gui_style_guide.md`](gui_style_guide.md); this guide is how to build them.

## Table of Contents

1. [Overview](#overview)
2. [File Structure](#file-structure)
3. [Widget Types](#widget-types)
4. [Layout System](#layout-system)
5. [Styling & Appearance](#styling--appearance)
6. [Data Binding Expressions](#data-binding-expressions)
7. [Types & Templates](#types--templates)
8. [Blocks & Blockoverrides](#blocks--blockoverrides)
9. [Data Models & Item Repeaters](#data-models--item-repeaters)
10. [State Animations](#state-animations)
11. [Interactive Elements](#interactive-elements)
12. [Scripted GUIs](#scripted-guis)
13. [Creating Standalone Panels](#creating-standalone-panels)
14. [Modifying Existing Panels](#modifying-existing-panels)
15. [Tooltips](#tooltips)
16. [Text Icons](#text-icons)
17. [Global Accessors & Functions](#global-accessors--functions)
18. [Format Specifiers](#format-specifiers)
19. [GetVariableSystem (UI State)](#getvariablesystem-ui-state)
20. [GetDefine (Engine Constants)](#getdefine-engine-constants)
21. [MakeScope & Variable Access](#makescope--variable-access)
22. [Mod Compatibility](#mod-compatibility)
23. [Common Gotchas](#common-gotchas)
24. [Patterns from Workshop Mods](#patterns-from-workshop-mods)
25. [This Mod's GUI Files](#this-mods-gui-files)
26. [Seeing a GUI in the Running Game](#seeing-a-gui-in-the-running-game)

---

## Overview

Victoria 3 uses the **Jomini** GUI framework (Clausewitz engine family). GUI is defined in `.gui` files using a declarative widget hierarchy with data binding expressions that connect to the game's data model.

**Key concepts:**
- **Widgets** — UI elements (buttons, text, icons, containers, etc.)
- **Types** — Custom widget class definitions (reusable, parameterized via blocks)
- **Templates** — Mixin-style property bundles applied via `using`
- **Blocks/Blockoverrides** — Extension points for customization without full replacement
- **Data Binding** — `"[Expression]"` syntax connecting GUI to game data
- **Scripted GUIs** — Bridge between GUI clicks and game script effects
- **Scripted Widgets** — Standalone panels registered for auto-creation at startup

**All `.gui` files must be saved in UTF-8 BOM encoding.**

---

## File Structure

### Vanilla GUI Layout (`game/gui/`)
```
gui/
├── shared/                    # Base types, templates, reusable components
│   ├── defaults.gui           # shared defaults (default_popup and default_block_window are in block_windows.gui)
│   ├── buttons.gui            # Button types
│   ├── backgrounds.gui        # Background textures/types
│   ├── animations.gui         # Shared animations
│   ├── character.gui          # Character display types
│   ├── dividers.gui           # Separator lines
│   ├── dropdown.gui           # Dropdown widgets
│   ├── flags.gui              # Country flag widgets
│   ├── layout.gui             # Layout helper types
│   ├── progressbars.gui       # Progress bar types
│   ├── selections.gui         # Selection indicators
│   ├── sounds.gui             # UI sounds
│   ├── special_buttons.gui    # Complex button types
│   ├── tab_bars.gui           # Tab bar types
│   └── textures.gui           # Texture constants
├── jomini/                    # Engine-level shared (save/load, settings)
├── scripted_widgets/          # .txt files registering standalone widgets
│   └── scripted_widgets.md    # Documentation
├── notifications/             # Notification popup definitions
├── *.gui                      # Panel definitions (80+ files)
│   ├── topbar.gui
│   ├── construction_panel.gui
│   ├── building_details_panel.gui
│   ├── politics_panel_overview.gui
│   ├── journal_entry.gui
│   ├── decisions_panel.gui
│   ├── states_panel.gui
│   └── ...
```

### Mod GUI Structure
```
gui/
├── my_panel.gui               # Overrides vanilla (same filename = replacement)
├── my_new_panel.gui           # New panel (needs scripted_widgets registration)
├── my_texticons.gui           # Additive (unique filename)
└── scripted_widgets/
    └── my_widgets.txt         # Register standalone widgets
```

**Important:** If a mod creates `gui/construction_panel.gui`, it **completely replaces** vanilla's file. There is no merge.

---

## Widget Types

### Container Widgets

| Widget | Description | Notes |
|---|---|---|
| `widget` | Generic container | No layout logic |
| `window` | Top-level window | Rarely used directly; use `default_popup` type |
| `container` | Simple grouping | Minimal overhead |
| `flowcontainer` | Auto-layout children | `direction = vertical/horizontal`. **Hidden items take zero space.** |
| `fixedgridbox` | Grid layout | `datamodel_wrap`, `flipdirection`. **Always reserves cells even for hidden items.** |
| `dynamicgridbox` | Dynamic grid | Handles visibility correctly (excludes hidden) |
| `hbox` | Horizontal box | Flexbox-like, children share horizontal space |
| `vbox` | Vertical box | Flexbox-like, children share vertical space |
| `margin_widget` | Adds margins | Wraps a single child with margin spacing |
| `scrollarea` | Scrollable region | Requires `scrollwidget = { ... }` + `scrollbar_vertical`/`scrollbar_horizontal` |

### Display Widgets

| Widget | Description | Notes |
|---|---|---|
| `textbox` | Text display | Supports data binding, rich text, multiline |
| `icon` | Image/texture | `texture = "gfx/path.dds"` |
| `background` | Background fill | Inside any widget, uses `texture` or `color` |
| `progressbar` | Horizontal bar | `value`, `min`, `max` (float 0.0–1.0 or data-bound) |
| `progresspie` | Circular progress | Same as progressbar but circular |
| `piechart` | Pie chart | `datamodel` + `item = { pieslice = { value color } }`; slice colour must come from an engine object's colour getter, so script data needs the stacked-`progresspie` pattern (see *Charting script-held data*) |
| `video_icon` | Video playback | `video = "gfx/path.bk2"` |
| `minimap` | Map preview | Engine-controlled |
| `portrait_button` | Character portrait | `portrait_texture = "[Character.GetPortrait(...)]"` |
| `cameracontrolwidget` | 3D camera | For 3D renders |
| `texticon` | Inline icon glyph | Used in text, defined globally |

### Interactive Widgets

| Widget | Description | Notes |
|---|---|---|
| `button` | Clickable button | `onclick`, `enabled`, `click_modifiers` |
| `checkbutton` | Toggle button | Checked/unchecked state |
| `editbox` | Text input | User-editable text |
| `dropDown` | Dropdown menu | Selection from list |
| `scrollbar` | Scroll control | Paired with `scrollarea` |

### Layout Widgets

| Widget | Description | Notes |
|---|---|---|
| `caligula_table` | Data table | Rows, columns, sorting, filtering |

---

## Layout System

### Size & Position

```
widget = {
    size = { 400 300 }           # width height (pixels)
    position = { 10 20 }         # x y offset from anchor
    minimumsize = { 200 100 }    # min width height
    maximumsize = { 800 600 }    # max width height
    
    # Anchoring
    parentanchor = top|left      # Where in parent this widget attaches
    widgetanchor = center        # Which point of THIS widget is used
    
    # Common parentanchor values:
    # top|left, top|right, top|hcenter
    # bottom|left, bottom|right, bottom|hcenter
    # vcenter|left, vcenter|right, vcenter|hcenter
    # center (= vcenter|hcenter)
    
    # Resize behavior (for hbox/vbox children):
    layoutpolicy_horizontal = expanding    # Fill available space
    layoutpolicy_vertical = preferred      # Use natural size
    # Values: fixed, preferred, expanding, growing
}
```

### Flowcontainer Layout

```
flowcontainer = {
    direction = vertical           # or horizontal (default)
    spacing = 5                    # Pixels between children
    margin = { 10 10 }             # Inner margin (left/right, top/bottom)
    margin_top = 5                 # Individual margins
    margin_bottom = 5
    margin_left = 10
    margin_right = 10
    ignoreinvisible = yes          # Default: yes — hidden children take no space
    
    # Children are laid out sequentially
    textbox = { ... }
    icon = { ... }
    button = { ... }
}
```

### Scrollarea

```
scrollarea = {
    size = { 400 500 }
    
    scrollwidget = {
        # Content goes here — can be larger than scrollarea
        flowcontainer = {
            direction = vertical
            # ... children
        }
    }
    
    scrollbar_vertical = {
        using = Scrollbar_Vertical   # Standard scrollbar template
    }
}
```

### hbox / vbox

```
hbox = {
    spacing = 5
    
    # Children share horizontal space
    textbox = {
        layoutpolicy_horizontal = expanding   # Takes remaining space
        text = "Label"
    }
    button = {
        size = { 30 30 }                       # Fixed size
    }
}
```

### fixedgridbox (Data-Driven Grid)

```
fixedgridbox = {
    datamodel = "[AccessPlayer.AccessIdeas]"
    addcolumn = 48                # Column width
    addrow = 48                   # Row height
    datamodel_wrap = 5            # Wrap after 5 columns
    flipdirection = yes           # Fill columns first, then rows
    maxhorizontalslots = 5        # Max columns
    
    item = {
        # Repeated for each item in datamodel
        icon = {
            size = { 44 44 }
            texture = "[Idea.GetIcon]"
        }
    }
}
```

---

## Styling & Appearance

### Text

```
textbox = {
    text = "Static text"                              # Static or...
    text = "[GetPlayer.GetName]"                      # Data-bound
    raw_text = "[GetPlayer.GetGDP|D]"                 # Raw (no loc processing)
    
    # Fonts
    using = Font_Size_Medium                          # Via template
    fontsize = 18                                     # Direct
    fontsize_min = 12                                 # Minimum for auto-size; must be below fontsize
    
    # Available font families:
    # EBGaramond (headers, serif)
    # OpenSans (body, sans-serif)  
    # PlayfairDisplay (formal headers)
    # Fancy (decorative)
    # TitleFont, HeaderFont, BodyFont (aliases)
    
    # Text formatting
    align = left|top                                  # Alignment
    # Values: left, right, hcenter, top, bottom, vcenter, nobaseline
    
    elide = right                                     # Truncate with "..."
    autoresize = yes                                  # Resize widget to fit text
    multiline = yes                                   # Allow text wrapping
    max_width = 400                                   # Max width before wrapping
    
    # Colors (in loc: #bold text#!, #v value#!, #R red#!, etc.)
    fonttintcolor = "[GetPlayer.GetMapColor]"         # Data-bound color
    
    # Margin/padding
    margin = { 10 5 }
    margin_left = 5
    margin_right = 5
    margin_top = 3
    margin_bottom = 3
}
```

### Colors & Textures

```
icon = {
    texture = "gfx/interface/icons/icon.dds"
    
    # Color tinting
    color = { 1.0 0.5 0.0 1.0 }                     # RGBA float
    
    # Texture compositing
    modify_texture = {
        texture = "gfx/interface/masks/fade_horizontal.dds"
        blend_mode = alphamultiply                    # or: colordodge, overlay, multiply
        spriteType = corneredTiled
    }
    
    # Frame selection (sprite sheets)
    frame = 2
    framesize = { 40 40 }
    
    # Sprite types
    spriteType = corneredTiled                        # 9-slice scaling
    # corneredStretched, corneredTiled, Corneredtiled
}
```

### Backgrounds

```
widget = {
    background = {
        using = Background_Area_Dark                  # Template
    }
    
    # Or explicit:
    background = {
        texture = "gfx/interface/backgrounds/bg_dark.dds"
        spriteType = corneredTiled
        color = { 0.15 0.15 0.15 0.8 }
        margin = { -5 -5 }                           # Extend beyond widget bounds
    }
}
```

### Visibility & Transparency

```
widget = {
    visible = "[GetPlayer.HasTechnology('example_tech')]"   # Boolean expression
    visible = no                                             # Static hidden
    
    alpha = 0.5                                              # Transparency (0.0–1.0)
    alpha = "[TransparentIfFalse(condition)]"                # Dynamic transparency
    alpha = "[TransparentIfZero(GetPlayer.GetGDP)]"          # Dim if zero
}
```

### Common Templates (via `using`)

```
using = Font_Size_Small          # ~14px
using = Font_Size_Medium         # ~16px  
using = Font_Size_Big            # ~20px
using = Font_Type_Bold

using = Background_Area_Dark     # Dark panel background
using = Background_Area_Light    # Light panel background
using = Background_Area_Border_Solid   # Bordered background

using = Scrollbar_Vertical       # Standard vertical scrollbar
using = Scrollbar_Horizontal     # Standard horizontal scrollbar

using = Animation_FadeIn_Quick   # Quick fade-in animation
using = Animation_FadeOut        # Fade-out

using = Tooltip_Above            # Position tooltip above widget
using = Tooltip_Below            # Position tooltip below widget
```

---

## Data Binding Expressions

All dynamic values use the `"[Expression]"` syntax. Expressions can access game data, perform comparisons, format numbers, and call actions.

### Basic Access

```
text = "[GetPlayer.GetName]"                      # Country name
text = "[Country.GetFlag]"                        # Flag
text = "[Building.GetNameNoFormatting]"            # Building name
text = "[Character.GetFullName]"                   # Character name
texture = "[JournalEntry.GetIcon]"                # JE icon path
value = "[FixedPointToFloat(State.GetInfrastructureUsage)]"   # Progress bar
```

### Boolean Expressions

```
visible = "[GetPlayer.HasTechnology('example_tech')]"
visible = "[Not(Country.IsLocalPlayer)]"
visible = "[And(Country.IsAtWar, Country.IsLocalPlayer)]"
visible = "[Or(Building.IsGovernmentFunded, Building.IsPrivatelyOwned)]"
visible = "[And3(a, b, c)]"                       # 3-way AND
visible = "[And4(a, b, c, d)]"                    # 4-way AND
visible = "[Or5(a, b, c, d, e)]"                  # 5-way OR
```

### Comparisons

```
visible = "[GreaterThan_CFixedPoint(Country.GetGDP, '(CFixedPoint)1000')]"
visible = "[LessThan_int32(GetDataModelSize(list), '(int32)5')]"
visible = "[EqualTo_string(BuildingType.GetKey, 'building_factory')]"
visible = "[NotEqualTo_CFixedPoint(value, '(CFixedPoint)0')]"
```

**Literal constants:** `'(CFixedPoint)0'`, `'(int32)5'`, `'(int64)0'`, `'(float)1.0'`

### Numeric Operations

```
value = "[FixedPointToFloat(ratio)]"              # CFixedPoint → float (for progressbars)
text = "[Negate_CFixedPoint(value)|D]"            # Negate
text = "[Abs_CFixedPoint(value)|D]"               # Absolute value
text = "[Max_CFixedPoint(val1, val2)|D]"          # Maximum
text = "[IntToFloat(count)]"                      # int → float
```

### String Operations

```
visible = "[Not(StringIsEmpty(Country.GetRulerTitle))]"
text = "[Concatenate('PREFIX_', Country.GetTag)]"
text = "[Localize('loc_key')]"                    # Localize a key
text = "[SelectLocalization(condition, 'key_true', 'key_false')]"
text = "[AddLocalizationIf(condition, 'extra_text_key')]"
text = "[Concept('game_concept_key')]"            # Hoverable concept
```

**A key named in `SelectLocalization` or `AddLocalizationIf` renders without `SCOPE`, so keep every `SCOPE` read in the parent string.** In loc that reads `SCOPE` (seen in a `custom_tooltip` in a diplomatic action's `possible`), the parent's own `SCOPE` reads work, the conditions included, but inside the named key each `[SCOPE.…]` logs `Promote 'SCOPE' returned nullptr` and comes out blank. The Subjugate tooltip's identity lines did this through `AddLocalizationIf` (#710; 2,796 lines of each failing read in four seconds, 2026-10-06). #767 moved them to `SelectLocalization`, after vanilla's Zanzibar notifications, which pass `SCOPE`-reading keys that way, and the France game that evening logged the same failures 993 times from the new form. So a named key holds fixed text, or reads something that needs no `SCOPE` (`GetPlayer.MakeScope.ScriptValue(…)` in a tooltip only the player sees), and a `SCOPE` number stays in the parent: `From our identity: [SCOPE.ScriptValue('x')|+2][SelectLocalization(cond, 'label_key', 'te_tt_blank')]`. A `GetName` as the second argument of `AddLocalizationIf` is fine, since the parent evaluates it. `ROOT` goes the same way: the Civil Rights entry's status read its months run through `ROOT.GetCountry` in the parent, which worked, and again inside `je_civil_rights_months_line`, named by `AddLocalizationIf`, where each read logged `Promote 'ROOT' returned nullptr` (about 220 renders in 36 seconds, 2026-10-28; the named keys read `GetPlayer` since). `THIS` too: a journal entry's `map_tooltip` (the state as `THIS`) named a key reading `THIS.GetState…` in `SelectLocalization`, and every hover logged `Promote 'THIS' returned nullptr` and showed no figure (2026-11-05); branch in the tooltip's script instead. The Map Room has one `map_tooltip` per case. A button's or an option's `custom_tooltip` picks its key with `if`/`else_if`/`else`, one key per case, each splicing the shared text and that case's lines (`"$gm_tear_down_tt$$gm_prev_td_base_line$"`; a splice is inlined at load, so its reads are the parent's): Grand Monuments' Pull Down and Rededicate, `gm_state_choose_tear_down` (#1413). Keep one `custom_tooltip` whatever the case: in a state event, two lines in the state's scope are listed under its name. `test_loc_add_localization_if_scope.py` fails on a key named in either function that reads `SCOPE`, `ROOT` or `THIS`. Treat `JournalEntry` the same way (untested, by analogy): the Space Race's per-world hovers and its Solar System count line (2026-10-27) root their named keys on `GetPlayer`, and a play-test item checks them.

**`SelectLocalization`'s branches can be strings, not only key names.** Vanilla's tariff buttons pass a getter, `SelectLocalization( Goods.GetMarket.IsSame(...), GetPlayer.GetExportTariffsDescMax(Goods.Self), 'NOT_PLAYER_MARKET_PRIORITY' )` (`budget_panel.gui`), and Banking's not-started cell a `Concatenate( Localize(...), ...IsValidTooltip(...) )`. That is how a hover adds a checklist only while it has something to say: `SelectLocalization( <handler>.IsValid(...), '<ready key>', Concatenate( SelectLocalization( ..., '<key with data>', ... ), Concatenate( Localize( 'te_tt_break' ), <handler>.IsValidTooltip(...) ) ) )` (the Tax Code overview's cells), with no key ending in `\n`. Keep data in keys passed to `SelectLocalization`: `Localize` here is used only for plain text.

### Conditional Selection

```
# Ternary for numbers: use Select_int32 in scalar bindings.
# Brace-vector size/position components must be literals (see gotcha #39).

# Ternary for colors
color = "[Select_CVector4f(condition, color1, color2)]"
```

### Datamodel Functions

```
visible = "[Not(IsDataModelEmpty(Country.AccessStates))]"
visible = "[DataModelHasItems(list)]"
text = "[GetDataModelSize(Country.AccessStates)]"
datamodel = "[DataModelSkipFirst(list)]"          # Skip first item
datamodel = "[DataModelSubSpan(list, '(int32)0', '(int32)5')]"  # First 5
```

---

## Types & Templates

### Defining Types

Types are custom widget classes. They create reusable, parameterized components.

```
# Define a type
type my_info_row = hbox {
    spacing = 5
    
    textbox = {
        layoutpolicy_horizontal = expanding
        block "label" {
            text = "Default Label"
        }
    }
    
    textbox = {
        block "value" {
            text = "0"
        }
    }
}

# Use the type
my_info_row = {
    blockoverride "label" { text = "Population" }
    blockoverride "value" { text = "[GetPlayer.GetTotalPopulation|D]" }
}
```

### Type Inheritance

```
# Base type
type base_panel = widget {
    size = { 400 600 }
    background = { using = Background_Area_Dark }
    
    block "content" {}
}

# Derived type (overrides base):
type detail_panel = base_panel {
    blockoverride "content" {
        # Custom content
    }
}
```

### Defining Templates

Templates are mixin-style property bundles — they inject properties into the widget that uses them.

```
# Define a template
template tooltip_info_style {
    using = Font_Size_Small
    fontsize = 14
    max_width = 350
    multiline = yes
    autoresize = yes
    align = left|top
}

# Use it
textbox = {
    using = tooltip_info_style
    text = "Some tooltip text"
}
```

### Template with Overridable Defaults

```
template my_button_style {
    size = { 200 40 }
    using = Font_Size_Medium
    
    block "button_text" {
        text = "Click Me"
    }
}
```

### Types and Templates Resolve Across Files

A `type` or `template` defined in one `.gui` file can be used, instanced or derived from in any other, whatever order the two files load. That fits the engine registering each definition as it reads the files (gotcha #30's log lines) and resolving a name when a widget is built. The mod relied on it in game before it was written down: `te_pa_widgets.gui` took the template `te_own_country_only` (28 uses) from `te_system_tab_widgets.gui` and derived `te_pa_actor_popup` from `te_widget_library.gui`'s `te_ui_popup`, both files sorting after it; `te_pa_grants_generated.gui` instances `te_pa_pv_*` types from a file that sorts after it; and `te_demographics_metro.gui` takes `te_demog_fontsize_overview` from `te_demographics_widgets.gui`. So a type library can be split by area with no thought for file order, as the Private Actors library was on 2026-12-09 (six `te_pa_*.gui` files, mapped in `te_pa_widgets.gui`'s header). Order matters only between two definitions of the same name, where the first read wins (gotcha #30). One cost: an open widget does not rebuild when a type it uses changes in another file ([Seeing a GUI in the Running Game](#seeing-a-gui-in-the-running-game)), so after a split, recreate the widget to see an edit.

---

## Blocks & Blockoverrides

Blocks define **extension points** in types and templates. Blockoverrides fill those points.

### How It Works

```
# Type definition with blocks
type my_window = default_popup {
    blockoverride "window_header_name" {
        text = "MY_WINDOW_TITLE"
    }
    
    blockoverride "entire_scrollarea" {
        scrollarea = {
            # ... panel content
        }
    }
    
    blockoverride "header_close_button_visibility" {
        visible = yes
    }
    
    blockoverride "header_close_button" {
        onclick = "[GetVariableSystem.Clear('my_window_open')]"
    }
}
```

### Common Vanilla Blocks

The `default_popup` type (from `gui/block_windows.gui:99` in 1.15) exposes these blocks:

| Block | Purpose |
|---|---|
| `"window_header_name"` | Title text |
| `"entire_scrollarea"` | Main content area |
| `"header_close_button"` | Close button onclick |
| `"header_close_button_visibility"` | Close button visibility |
| `"header_back_button_visibility"` | Back button visibility |
| `"scrollbar_visibility"` | Scrollbar type |

The `default_block_window` and `default_block_window_two_lines` types expose:

| Block | Purpose |
|---|---|
| `"window_header_name"` | Title |
| `"window_header_name_line_two"` | Subtitle |
| `"content"` | Main content |
| `"fixed_top"` | Fixed header area |
| `"fixed_bottom"` | Fixed footer area |
| `"bottom_bar"` | Bottom bar content |

### Best Practice

When overriding vanilla panels, use blockoverrides to modify specific sections rather than replacing entire files — but note that **vanilla panels often don't expose enough blocks**, so full file replacement is often necessary.

---

## Data Models & Item Repeaters

Data models are lists of game objects that drive repeated UI elements.

### Basic Pattern

```
fixedgridbox = {
    datamodel = "[AccessPlayer.AccessStates]"      # List of State objects
    addcolumn = 300
    addrow = 40
    
    item = {
        # This block repeats for each State in the datamodel
        # Inside item, the datacontext is automatically set to the current State
        hbox = {
            textbox = {
                text = "[State.GetName]"          # "State" is the type name
            }
            textbox = {
                text = "[State.GetPopulationSize|D]"
            }
        }
    }
}
```

### Flowcontainer with Datamodel

```
flowcontainer = {
    direction = vertical
    datamodel = "[Country.AccessInterestGroups]"
    
    item = {
        widget = {
            size = { 300 50 }
            # InterestGroup is the data context
            textbox = { text = "[InterestGroup.GetName]" }
            textbox = { text = "[InterestGroup.GetClout|1%]" }
        }
    }
}
```

### Nested Datamodels

```
flowcontainer = {
    datamodel = "[AccessPlayer.AccessStates]"
    direction = vertical
    
    item = {
        flowcontainer = {
            datamodel = "[State.AccessBuildings]"   # Nested: buildings in each state
            direction = horizontal
            
            item = {
                icon = { texture = "[Building.GetIcon]" }
            }
        }
    }
}
```

### Sorting & Filtering

The GUI has no built-in sort/filter. Use game-side `ordered_` iterators or script value sorting in scripted_guis, or rely on the game data model's own ordering.

### Ordering a fixed set of cards

A GUI cannot sort a fixed set of widgets either, but script can give each one a place. The Private Actors window shows a firm's holdings, seven kinds each with a card type of its own, the most pressing first, each closed to its head line until opened (`te_pa_page_holdings` in `gui/te_pa_window.gui`, the values in `common/script_values/te_pa_window_values.txt`):

1. **A key a card, all distinct.** A script value a card (`te_pa_page_holding_key_<h>`) packs the order's terms into one number, the first term in the highest digits: the rank × 100000, plus the strength floored to a tenth × 100, plus a fixed digit, 1 to 7, a card. The digit breaks every tie, so no two keys are equal.
2. **A place a card.** `te_pa_page_holding_pos_<h>` is 1 plus the number of other cards' keys above its own (six `if` lines), so the cards held take the places 1 to N exactly; a card not held has rank 0 and place 0.
3. **A slot a place.** The section draws seven slots in order. Slot k instances every card, each `visible` only while its place is k, so the slot draws exactly one; the slot is hidden whole while fewer than k are held.
4. **Opening a card** is a client-side flag a card (`GetVariableSystem.Toggle('te_pa_hold_<h>_open')`) on its body, not on its slot, so a card stays open as its place changes. Until 2026-12-08 a flag around slots 4 to 7 held the rest under Show All; closed cards made the room for all seven.

It costs N × N instances (49 here), each `visible` working out its card's place from seven keys: cheap for the one page that is shown, too dear for a list of rows. A list that script builds is better sorted in script, with `ordered_in_list` into a variable list the GUI shows as a datamodel (`te_pa_ledger_view_rebuild`).

### Charting script-held data (column charts)

**`plotline` cannot render mod data.** Its `plotpoints` property only accepts the output of `GetTrendPlotPoints` / `GetTrendPlotPointsNormalized` / `GetDynTrendPlotPoints`, and all three take an engine-side `DataTrend` (`Country.GetGDPTrend`, `Goods.GetPriceTrend`, …). No global function in `data_types_*.txt` returns a `DataTrend`, and no `DataTrend` exists for a script variable, so stored samples cannot feed a line graph. Draw a column chart instead — one bar per stored sample over a datamodel. Worked example: `gui/journal_entry_widgets/te_history_chart.gui`.

**Size a bar from data with a `progressbar`, never with `size`.** `size` takes no data expression; `progressbar` takes `value` / `min` / `max` and does.

```
progressbar = {
    size = { 100% 100% }
    direction = vertical            # fills upward from the floor
    min = 0
    max = 100
    value = "[FixedPointToFloat( ScriptContainer.GetVariableValue( 'my_value' ) )]"
    progresstexture = "gfx/interface/progressbar/progressbar_white.dds"
    noprogresstexture = "gfx/interface/icons/generic_icons/transparent.dds"
    texture_density = 2
    skip_initial_animation = yes
    color = { 0.42 0.62 0.85 1.0 }  # tints the white progress texture
}
```

Use a **bare `progressbar`**, not `white_progressbar_vertical`: that type inherits `progressbar_properties`, whose frame texture has 6 px sprite borders and whose glow animations are sized for a 300×40 bar — at a few pixels wide it renders as noise.

**Negative values: vanilla's "REVERSE HACK".** Stack two half-height bars around a zero axis. The lower one swaps `progresstexture` and `noprogresstexture` and uses a `min = -N`, `max = 0` range, so the coloured part is drawn from the far end and hangs *down* from the axis (`gui/shared/progressbars.gui` → `double_direction_progressbar`). Clamp each half's value in the expression (`Max_CFixedPoint('(CFixedPoint)0', v)` / `Min_CFixedPoint`) so a positive sample draws nothing below the axis.

**Bars that share the width.** An `hbox` of fixed width whose items are `size = { 0 <height> }` + `layoutpolicy_horizontal = expanding` (optionally with a `maximumsize` cap) divides the width between the *visible* items — vanilla `levels_progressbar` (`gui/shared/progressbars.gui`, used by `country_panel.gui`). With `ignoreinvisible = yes` on the hbox, hiding out-of-range samples widens the remaining bars instead of leaving empty slots, which is how a 1 / 5 / 20-year range selector works without three separate layouts.

**History charts must also handle partial stores.** Choosing 480px only avoids the expanding-hbox remainder for full 12 / 60 / 240-month ranges. A partial store can contain any count: 121 expanding items in 480px produce 120 columns of 3px and a final column of 120px. The shared history chart therefore uses a right-anchored horizontal `flowcontainer` with fixed monthly widths of 40 / 8 / 2px for the 1 / 5 / 20-year ranges. A partial history leaves space on the left; no month absorbs unused plot width. Keep these widths in sync with the range lengths and the 480px inner plot. A chart whose full ranges total another width (Cultural Hegemony's annual chart: 400px) overrides the frame's `plot_size` to match, or a full history stops short of the frame's left edge.

**Per-bar tooltips.** Give the item widget a `tooltip = "<loc key>"`; the loc key reads the item's datacontext (`[ScriptContainer.GetVariableValue('x')|1]`) and can branch with `[SelectLocalization( ScriptContainer.HasVariable('x'), 'key_a', 'key_b' )]` — the way to show "not recorded" rather than a misleading zero.

### Pie charts of script-held data (stacked `progresspie`)

**`piechart` can't colour a slice from script.** Its `datamodel` can be a script list (the mod's trade-partner pies at `gui/market_panel.gui` do this), but every vanilla `pieslice` takes `color` from an engine object's getter: `LoyaltyType.GetColor`, `Culture.GetColor`, `PieTimerSlice.GetColor`. Nothing builds a colour from script numbers, and there is no `PieChart`/`PieSlice` data type.

**Stack one plain `progresspie` per category instead.** Fill each one to the category's **cumulative** share and declare them largest first, so later, smaller layers draw on top. Slice *n* then shows between cum *n−1* and cum *n*. `gfx/FX/gui_progresspie.shader` draws frame 1 of the texture (× the widget colour) as the unfilled background and frame 2 (× `BarColor`) as the fill, so:
- **Frame 1 must be transparent**, or each layer hides the ones below.
- **Bake each category's colour into its own texture's frame 2.** This is how vanilla colours its progresspies: `main_hud/sidebar_progress.dds` vs `sidebar_progress_red.dds`, `round_progress_default` vs `round_progress_bad`. That avoids depending on which property maps to `BarColor`.
- **Feed each layer a 0–1 fraction with `max = 1`.** Every vanilla progresspie is fed 0–1 (`window_component_library.gui` uses `value = 0.7`), and none sets `max` above 1. The first play-test (2026-09-19) fed 0–100 with `max = 100`, and every layer drew a full disc, so the top layer's colour covered the whole pie.
- Compute the cumulative values in script values, not `.gui` arithmetic.
- Hover is per widget rectangle, so there are no per-slice tooltips. Give the whole pie one tooltip and use a legend. The same textures (frame 2) make round legend swatches.

```
progresspie = {
    size = { 100% 100% }
    min = 0
    max = 1                         # values are 0-1 fractions
    value = "[FixedPointToFloat(GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).ScriptValue('ch_model_pie_cum_15_display'))]"
    texture = "gfx/interface/journal_entry_widgets/ch_model_pie/ch_pie_fascist.dds"
    framesize = { 128 128 }
    frame = 2
}
```

Reference implementation: the Cultural Hegemony "Political Models" section (`gui/journal_entry_widgets/cultural_hegemony_widget.gui`), with textures from `scripts/image_pipeline/gen_ch_model_pie_textures.py` (numpy only). **Status: works in game (confirmed 2026-09-19).** Fifteen stacked layers render as correctly ordered, correctly coloured slices that match the legend. The first test drew a solid disc; the only fix needed was the 0–1 value range above. Reuse this pattern for any script-driven pie.

---

## State Animations

States provide animation and conditional triggers for widgets.

### Basic Animation

```
widget = {
    state = {
        name = _show                             # Triggered when widget becomes visible
        alpha = 1.0
        duration = 0.3
        using = Animation_Curve_Default
    }
    
    state = {
        name = _hide                             # Triggered when widget becomes hidden
        alpha = 0.0
        duration = 0.2
    }
}
```

### Conditional Trigger

```
widget = {
    state = {
        name = flash_warning
        trigger_when = "[GreaterThan_CFixedPoint(value, '(CFixedPoint)100')]"
        
        # Animation properties
        alpha = 0.5
        duration = 0.5
        next = flash_warning_back                # Chain to next state
    }
    
    state = {
        name = flash_warning_back
        alpha = 1.0
        duration = 0.5
        next = flash_warning                     # Loop
    }
}
```

### `trigger_when` + `on_finish` Pattern

Used for auto-executing effects when conditions change (invisible widget pattern):

```
widget = {
    size = { 0 0 }
    alpha = 0
    
    state = {
        trigger_when = "[SomeCondition]"
        on_finish = "[GetScriptedGui('my_effect').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
    }
}
```

### Built-in State Names

| State | When Triggered |
|---|---|
| `_show` | Widget becomes visible |
| `_hide` | Widget becomes hidden |
| `_mouse_enter` | Mouse hovers over widget |
| `_mouse_leave` | Mouse leaves widget |

---

## Interactive Elements

### Buttons

```
button = {
    size = { 200 40 }
    text = "BUTTON_LOC_KEY"
    
    # Click handler
    onclick = "[GetPlayer.ToggleIgnoreDecision(Decision.Self)]"
    
    # Dynamic enabled/disabled
    enabled = "[Decision.IsValid(GetPlayer.Self)]"
    
    # Disabled tooltip
    tooltip = "[Decision.GetTooltip(GetPlayer.Self)]"
    
    # Sound
    using = Click_Default                           # Or specific sounds
    clicksound = "event:/SFX/UI/Generic/sfx_ui_generic_confirm"
    
    # Visual style (textures for different states)
    texture = "gfx/interface/buttons/default_button.dds"
    
    # Keyboard shortcut
    shortcut = "close_window"
}
```

**Several `onclick` lines run in order.** Vanilla chains them to open a place and set its view: the state panel's population button runs `InformationPanel.SelectTab('population')`, then `GetVariableSystem.Set('population_subtab', 'statistics')` (`states_panel.gui`). A row in another panel can open a state on a subtab the same way, `InformationPanelBar.OpenStatePanel( State.AccessSelf )` then the subtab's `Set` (the Demographics States rows, issue #1029). Whether it can also pick the state panel's tab is unverified: the row's `InformationPanel` is its own panel's, so the tab the state panel opens on is a play-test check (`docs/testing/demographics-playtest.md`).

### Click Modifiers (Shift/Ctrl/Alt)

```
button = {
    text = "Adjust Value"
    
    click_modifiers = {
        ondefault = "[GetScriptedGui('adjust_1').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
        onshift = "[GetScriptedGui('adjust_10').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
        onctrl = "[GetScriptedGui('adjust_100').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
        onalt = "[GetScriptedGui('adjust_neg').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
    }
    
    onrightclick = "[GetScriptedGui('reset').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
}
```

### Checkbuttons

```
checkbutton = {
    size = { 30 30 }
    checked = "[GetVariableSystem.Exists('option_enabled')]"
    onclick = "[GetVariableSystem.Toggle('option_enabled')]"
}
```

### Dropdowns

```
dropDown = {
    datamodel = "[AccessPlayer.AccessAvailableLaws]"
    selected_index = 0
    
    # ... complex dropdown patterns vary
}
```

---

## Scripted GUIs

Scripted GUIs bridge the gap between GUI clicks and game script effects. They allow buttons to execute Paradox script effects.

### Definition (`common/scripted_guis/my_sgui.txt`)

```
my_button_sgui = {
    scope = country                     # ROOT scope type
    
    is_shown = {                        # Controls visibility (trigger block)
        has_technology = tech_example
    }
    
    is_valid = {                        # Controls enabled state (trigger block)
        NOT = { has_modifier = cooldown_modifier }
    }
    
    effect = {                          # What happens on click (effect block)
        add_modifier = {
            name = my_effect_modifier
            days = normal_modifier_time
        }
    }
    
    ai_is_valid = { always = no }       # AI never uses this (default)
    ai_chance = { base = 0 }           # AI activation chance
    
    # Optional: confirmation dialog
    # confirm_title = { ... }
    # confirm_text = { ... }
    
    # Optional: saved scopes from GUI (passed via AddScope if needed)
    # saved_scopes = { my_scope }
}
```

### GUI Binding

**Method 1: Via `datacontext`** (preferred for multiple references)

```
widget = {
    datacontext = "[GetScriptedGui('my_button_sgui')]"
    
    visible = "[ScriptedGui.IsShown(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
    
    button = {
        enabled = "[ScriptedGui.IsValid(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
        onclick = "[ScriptedGui.Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
        tooltip = "[ScriptedGui.BuildTooltip(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
        text = "DO_THING"
    }
}
```

**Method 2: Inline** (for one-off calls)

```
button = {
    onclick = "[GetScriptedGui('my_sgui').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
    enabled = "[GetScriptedGui('my_sgui').IsValid(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
}
```

### ScriptedGui Methods

| Method | Returns | Purpose |
|---|---|---|
| `.IsShown(scope)` | bool | Evaluates `is_shown` trigger |
| `.IsValid(scope)` | bool | Evaluates `is_valid` trigger |
| `.Execute(scope)` | void | Runs `effect` block |
| `.ExecuteTooltip(scope)` | string | Shows effect preview tooltip |
| `.BuildTooltip(scope)` | string | Combined tooltip (is_valid + effect) |

### Scoping Pattern

The scope argument tells the engine what `ROOT` is inside the scripted_gui's triggers/effects:

```
# ROOT = player's country
GuiScope.SetRoot(GetPlayer.MakeScope).End

# ROOT = a specific character (from datamodel context)
GuiScope.SetRoot(Character.MakeScope).End

# ROOT = a specific building
GuiScope.SetRoot(Building.MakeScope).End

# ROOT = a specific state
GuiScope.SetRoot(State.MakeScope).End
```

**An observer has no `GetPlayer`, so gate a `GetPlayer` root on a panel an observer can open.** Script can't guard it: the engine checks the root against the scripted GUI's `scope = country` before the block runs, and logs `untyped trigger [ Scoped object of type 'country' is not valid (Country  (4294967295)) ]` at the `is_shown` line every frame the widget draws. An observer session on 2026-10-25 logged 10,000 such lines in nine minutes from the state view's Carry It Off buttons and the market panel's Climate and Reserve tabs, and error.log rotated five times. Put `Not( GetMetaPlayer.IsObserver )` first in an `And`: `visible = "[And( Not( GetMetaPlayer.IsObserver ), ScriptedGui.IsShown( GuiScope.SetRoot( GetPlayer.MakeScope )…End ) )]"` (vanilla's `country_panel.gui` gates `GetPlayer.CanSignTreatyWith` the same way). Every host of a system tab is guarded so (2026-11-02): the tab buttons of the budget (Banking, Tax Code, and from 2026-11-07 Breakdown, whose button reads no `GetPlayer` but whose sections build every figure from it), society (Cultural Hegemony), military (Nuclear, Covert), diplomacy (UN), pops (Demographics) and market (Climate, Reserve) panels, while the Timeline Extended window hides its root for an observer. A tab's content needs nothing more, as it draws only once its tab is selected, which an observer can't do, with one exception: National Info. An observer can open any country's National Info and choose its public tabs, so a `GetPlayer` read a public tab keeps for another country (a `# world:` read `BindingTest` allows, such as a ranking that marks the player's own row) needs an observer gate as well, on a container around the read (`visible = "[Not( GetMetaPlayer.IsObserver )]"`, gotcha #42's proven form; an `And` with the observer test first rests on one observed case); Cultural Hegemony's Leading Powers slots (#1364) are the first. `test_te_system_tab_bodies.py`'s `ObserverTest` holds every public tab's `# world:` reads to it (`gui_test_helpers.ungated_world_reads`, #1368): the gate on a widget around the read, on the read's own `visible` with the test first, or around every place that draws the read's type, a type's own root counting only while every instance is `{}` (gotcha #17). National Info's own markup reads no `GetPlayer` (the window and `te_national_info_generated.gui`, held by `test_demographics_census_window.py` and `test_national_info.py`), its "?" buttons are hidden for an observer, and its player's mounts show only on `Country.IsLocalPlayer`, which is false for every country an observer opens (play-test item 10 of F1's section checks it). `test_gui_observer_guard.py` fails on a tab button of those panels that reads `GetPlayer` with the observer test not first, on a `GetPlayer.MakeScope` gate there outside a guarded tab, on a tab in its `CONTENT_READS_PLAYER` (a button that reads no `GetPlayer` over content that does) without the observer test first, and on a tab strip elsewhere whose window isn't gated at its root. `enabled` and `onclick` need nothing, since a hidden button doesn't evaluate them. A journal entry's widgets need nothing either, as an observer can't open one. A `GetPlayer.GetCustom(...)` in loc logs `jomini_custom_text.h:91 Object of type 'country' is not valid` for an observer too, on hover only.

### Tooltip Lists (Dynamic Content)

Scripted GUIs can generate dynamic tooltip lists using `custom_tooltip` in the effect:

```
# Definition
my_list_sgui = {
    scope = country
    effect = {
        every_scope_state = {
            limit = { state_population > 100000 }
            custom_tooltip = "STATE_LIST_ENTRY"    # Each generates a line
        }
    }
}
```

```yml
# Localization
STATE_LIST_ENTRY:0 "  [ROOT.GetName]: [ROOT.GetPopulationSize|D] people"
```

```
# GUI usage (in tooltip)
tooltip = "[GetScriptedGui('my_list_sgui').ExecuteTooltip(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
```

Or in localization:
```yml
MY_TOOLTIP:0 "[GetScriptedGui('my_list_sgui').ExecuteTooltip(GuiScope.SetRoot(ROOT.GetCountry.MakeScope).End)]"
```

### Click Modifiers with ScriptedGuis

Create separate scripted_gui definitions for each modifier:

```
# In common/scripted_guis/:
adjust_value_1 = { scope = country  effect = { change_variable = { name = val add = 1 } } is_valid = { always = yes } }
adjust_value_10 = { scope = country  effect = { change_variable = { name = val add = 10 } } is_valid = { always = yes } }
adjust_value_100 = { scope = country  effect = { change_variable = { name = val add = 100 } } is_valid = { always = yes } }
```

```
# In GUI:
button = {
    click_modifiers = {
        ondefault = "[GetScriptedGui('adjust_value_1').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
        onshift = "[GetScriptedGui('adjust_value_10').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
        onctrl = "[GetScriptedGui('adjust_value_100').Execute(GuiScope.SetRoot(GetPlayer.MakeScope).End)]"
    }
}
```

**On an op-coded scripted GUI** (one `op` saved scope per control, as in the journal-entry widgets), give each modifier its own op code instead of a new sgui, and put it in the plain op's `is_valid` branch as `OR = { scope:op = <plain> scope:op = <shift> scope:op = <ctrl> }`. These sguis end in a fail-closed `trigger_else = { always = no }`, so a modifier op left out of that `OR` fails closed silently. Bind the button's `enabled` to the plain op only, and let the effect's clamp stop an oversized step at the bound. Two conventions exist in this mod: shift ×10 / ctrl ×100 for large ranges (construction panel, Strategic Reserve flow and budget: ops + 20 / + 40), and ctrl a tenth / shift to the limit for a fine dial (banking rate target, ops 9–12).

---

## Creating Standalone Panels

A widget registered in `gui/scripted_widgets/*.txt` is created at startup, on top of the HUD, without replacing any vanilla file. Vanilla documents the mechanism in `game/gui/scripted_widgets/scripted_widgets.md`. Workshop mods add windows and HUD buttons this way (Historical Record, Statistics, Demography). `docs/systems/system_panels_feasibility.md` surveys them, along with what it would take to move a journal entry's UI into such a window.

### Step 1: Register the Widget

Create `gui/scripted_widgets/te_widgets.txt` with one `gui_file_path = widget_name` per line:

```
gui/te_example_window.gui = te_example_window
```

Every file in the folder loads, so each mod ships its own. The widget name must match the `name` of a top-level widget in that `.gui`. The same file may list several widgets.

### Step 2: Create the Window

This is Demography's shipping shape (`demography_cmf_panel.gui`, Workshop `3759720467`), trimmed and renamed. It instances vanilla's `default_block_window` type (`block_windows.gui:319` in 1.15), so the window gets the native header, back and close buttons and scroll area, and sits where vanilla's side panels sit:

```
widget = {
	name = "te_example_window"
	size = { 100% 100% }
	layer = layer_ingame_menu
	visible = "[GetMetaPlayer.GetPlayedOrObservedCountry.IsValid]"   # scripted widgets exist from the main menu on

	# The engine does not close this window when a vanilla panel or the ledger opens.
	# These two do (the Community Mod Framework's com_gui_sidebar.gui does the same).
	widget = { state = { trigger_when = "[InformationPanelBar.IsAnyPanelOpen]" on_finish = "[GetVariableSystem.Clear('te_open_window')]" } }
	widget = { state = { trigger_when = "[MapListPanelManager.IsVisible]" on_finish = "[GetVariableSystem.Clear('te_open_window')]" } }

	vbox = {
		parentanchor = top|left
		layoutpolicy_horizontal = expanding
		layoutpolicy_vertical = expanding
		margin_top = 85

		widget = {
			layoutpolicy_horizontal = expanding
			layoutpolicy_vertical = expanding
			hbox = {
				layoutpolicy_horizontal = expanding
				layoutpolicy_vertical = expanding
				te_example_panel = {}
				expand = {}
			}
		}
	}
}

types te_example_window_types {
	type te_example_panel = default_block_window {
		name = "te_example_panel"
		datacontext = "[AccessPlayer]"
		visible = "[GetVariableSystem.HasValue('te_open_window', 'te_example')]"

		blockoverride "animation_state_block" {
			state = {
				name = _show
				on_start = "[InformationPanelBar.ClosePanel]"          # close any vanilla side panel...
				on_start = "[MapListPanelManager.CloseCurrentPanel]"   # ...and the ledger
			}
		}
		blockoverride "window_header_name" { text = "TE_EXAMPLE_HEADER" }
		blockoverride "header_back_button" { onclick = "[GetVariableSystem.Clear('te_open_window')]" }
		blockoverride "header_close_button" { onclick = "[GetVariableSystem.Clear('te_open_window')]" }
		blockoverride "fixed_top" {}
		blockoverride "scrollarea_content" {
			flowcontainer = {
				direction = vertical
				# content
			}
		}
	}
}
```

The close button keeps Escape: `default_block_window` sets `shortcut = "close_window"` outside the `header_close_button` block. An earlier version of this section instanced the window as `my_custom_panel = { type = default_popup … }`. That is not how a type is instanced: a type is used by its own name, as in `default_popup = { … }` or `te_example_panel = {}` above.

### Step 3: Add an Open Button

The button does not need a vanilla file replaced. Shipping shapes:
- **Its own scripted widget, pinned beside or below the sidebar.** Historical Record (Workshop `3772525185`) registers `historical_record_button`: a `window` with `layer = top`, `parentanchor = top|left` and `position = { 74 93 }`, holding a vanilla `sidepanel_button_small` whose `onclick` toggles the window's variable. The sidebar itself sits at `{ 0 200 }`, and its last button, Map List, is at +580 (`information_panel_bar.gui`), so a fixed position below it stays put. `using = hud_visibility` (a `topbar.gui` template) hides the button on the pause and game-over screens, but it does not get the sidebar's own hide animation or hover label.
- **The Community Mod Framework's sidebar registry**, when the player runs CMF (`docs/systems/system_panels_feasibility.md` § 7.2).
- **A button in a journal entry widget or another panel**: `onclick = "[GetVariableSystem.Set('te_open_window', 'te_example')]"`.

Replacing `information_panel_bar.gui` also works, but it is a 790-line full-file replacement, and CMF redefines that type (gotcha #30).

**This mod's own: `gui/te_systems_window.gui`** (the Timeline Extended window, 2026-09-30; not yet seen in game). What it takes from vanilla's `information_panel_bar.gui` and `block_windows.gui`:
- **The launcher** takes the next small slot under Map List, at `{ 0 825 }`: the bar sits at `{ 0 200 }`, its buttons' flowcontainer has a 5 px top margin, and the small slots are 40 high, Map List's at +580. It is built as vanilla builds Map List, with `sidepanel_button_small`, `selected_sidepanel_animation_small` (lit while the window is open) and `sidebar_tooltip_area_small`. Its hover label is copied from `information_panel_bar.gui`: a flowcontainer whose `onmousehierarchyenter` / `onmousehierarchyleave` run `PdxGuiInterruptThenTriggerAllAnimations('hide_sidebar_labels','show_sidebar_labels')` (and the reverse) drives the `show_sidebar_labels` / `hide_sidebar_labels` states of vanilla's `sidebar_label_button_small` and `sidebar_label_text_small` types and of a dark strip (`dark_area` with `fade_horizontal_right.dds`). A scripted widget builds its own copy of that trio, so the label slides out when its own button is hovered. Whether the call is global, so that hovering either slides out both, is untested (as of 2026-09-30).
- **The window.** In `default_block_window` the close button carries `shortcut = "close_window"` outside its `header_close_button` block, so overriding the block keeps Escape. Keep the back button: the header art has a socket for it, so emptying `entire_back_button` leaves a hole (play-test 2026-09-30). The window overrides `header_back_button` to clear its open state, so Back closes it. Vanilla's default there, `InformationPanelBar.OpenPreviousPanel`, reopened nothing in game: the window closes the panel it replaces with `ClosePanel`, which leaves no history.
- **The open state** gates the registered root, not the panel type, so the root's own `_show` runs `ClosePanel` and `CloseCurrentPanel`. The two clearing widgets sit in the launcher's root, which is up whenever the window can be.
- **The tabs** come from a registry (2026-11-02). `scripts/generators/gen_te_systems_window.py` writes the strips, the selection templates and each tab's mount into `gui/te_systems_window_generated.gui`. Each mount holds the tab's body type, a `te_system_tab_frame` (`te_system_tab_widgets.gui`) with its blocks filled. To add a tab, write the body, add a `Tab` line and run the generator. Since 2026-11-02 the window also mirrors the ten system tabs that live in vanilla panels: each host's tab mounts the same body as the window's, and keeps its outer flowcontainer and what reads its panel (the Market's other-market views through the body's blocks). Details: `docs/systems/mod_systems/state_and_nation_panels.md` § "Timeline Extended Window Tabs".
- **Two frames** (2026-11-02, not yet seen in game). The client-side key `te_systems_window_wide` switches the window between the side panel (`default_block_window`, under the top bar) and `te_fullscreen_block_window`. That frame is vanilla's `fullscreen_block_window`, generated from `test_fixtures/vanilla_gui/block_windows.gui` with Back and Close clearing `com_open_window` (vanilla's call `InformationPanelBar`, which a scripted widget isn't in) and its `_hide` instant, so Side Panel and closing take it away at once. It has a registered root of its own, `te_systems_window_fullscreen`, with the whole gate (the played country, the window open, the width) on that root's `visible` and none on the frame: inside the window's root, hidden while the window is closed, the frame went unread and flickered over the screen on the window's first opening, and with the gate on the frame and its root left without a `visible` it never drew (gotcha #56). The window's root keeps the side panel and the `_show` that closes vanilla's panels, which runs in either width. The frame sits at its root's origin, as vanilla's full-screen panels sit in `ingame_hud.gui`, because it draws its own top filler under the top bar. A text button in each frame's `fixed_top` writes only that key, so the chosen tab survives the switch. The HUD parts vanilla hides under its own full screens (the outliner, the "Paused" button, the lens toolbar) hide while the full-screen frame draws: `00_te_fullscreen_hide.gui` redefines vanilla's three visibility templates with a term that is the full-screen root's `visible` (gotcha #30). Open in-game questions: `docs/testing/te-window-wide-playtest.md`.

**This mod's other window: National Info, `gui/pop_browser_panel.gui`** (charts-help-national-info plan, PR F1, 2026-11-02; not yet seen in game). Vanilla's Census Data window, overridden, renamed by its one key `POP_BROWSER` (its title and both buttons that open it), shows the country it was opened for: `datacontext = "[PopBrowserPanel.GetCountry]"`, the player's from the Population panel, another's from the foot of its Politics tab. Its strip holds Pops (vanilla's window) and each public tab (`Tab.public` in `gen_te_systems_window.TABS`, in `NI_ORDER`), five a strip side by side; the generator writes the strip, the selection templates and the column of mounts into `gui/te_national_info_generated.gui`, and the window places them in `### MOD: National Info` blocks. The tab shown is the client-side `te_ni_tab`: the last chosen while it is open for that country, otherwise Pops, every gate rooted on the window's `Country` (`COUNTRY_ROOT`). Each tab has two mounts. For the player's own country (`Country.IsLocalPlayer`), the Timeline Extended window's full-screen mount: the body with its layout override, so its gate, its `GetPlayerJournalEntry` and its controls, then what the window draws in its frames' `fixed_bottom` (`Tab.footer`: Tax Code's draft and bill summaries). For another country, what the body's frame shows, without the frame (its `tab_country` is `GetPlayer`) and under the window's own `Country`, with no entry: the tab's header (its name and its "?", hidden for an observer), then its wide composer. A tab that opens without its entry (`Tab.readout`: Banking's and the Colonial Empire's) shows the readout under the readout's gate and the composer under the entry's, both rooted on `Country`, as the frame's `tab_before_gate` and `tab_gate` do, with the readout's header where the frame swaps it. A system joins with its `public` flag and a rerun of the generator, once its binding PR has bound it (gotcha #45). `test_national_info.py`.

**This mod's popups: `gui/te_popups.gui`** (Space Race UI pass, 2026-10-31; not yet seen in game). One scripted widget root, `te_popups`, on `layer = popups`, up while the client-side key `te_popup` is set, holds one instance of each popup type. A popup derives from `te_ui_popup` (`gui/te_widget_library.gui`), vanilla's `principle_selection_window` shape: a full-size `Background_Full_Dim`, a full-size button behind the body that clears the key (a click outside), and `header_pattern`, whose close button carries `shortcut = "close_window"` (Escape), with its `button_close` block clearing the key. One popup is open at a time; the key's value says which: `sr_target` for the colony target popup, and `sr_xfer_<n>` for slot n's Transfer (its nine bodies generated, one shown per value); the fleet pickers planned next take `sr_dest_<n>`, `sr_ftarget_<n>` and `sr_icpt_<n>`, per fleet slot. A popup has no journal entry, so each body sits under the entry's scope-free gate and a `GetPlayerJournalEntry` datacontext on a child (gotchas #22, #29), and the panel's generated rows draw in it unchanged.

**Draggable popups** (2026-12-08, the owner's ask with the Private Actors window; **not yet seen in game**). The body of `te_ui_popup` is a `window`, as vanilla's `default_popup` is (`block_windows.gui`: `movable = yes`, `layer = popups`, `allow_outside = yes`), so a drag on its header or any bare part of it moves it while the dim and the click-outside button, in the widget around it, stay put; the `popup_movable` block carries `movable = yes` and `allow_outside = yes`, which lets a window as wide as a 1920 screen be dragged part way off it, and a popup that should not move overrides it with `movable = no` (vanilla's `principle_selection_window` and `right_click_menu` say `movable = no` for the same reason a full-size window must). Unproven: a `window` nested in a widget (vanilla's instances are top-level), where a moved popup reopens, and Escape and the click outside after a move. If it fails, the body goes back to `widget` and the `layer` line and the block go (the comment in `te_widget_library.gui`). A size can be a share of the screen on one axis, `size = { 1840 90% }` (vanilla's `size = { 100% 82 }` and `{ 70% 40 }` mix the units); the Private Actors window's height is one, unproven in game as well.

**Help pages** (charts-help-national-info plan, PR H1, 2026-11-02; not yet seen in game). A system's "How X Works" explanations are a popup in the same root, one per system. The page is `type te_<key>_help_popup = te_ui_help_popup` (`gui/te_widget_library.gui`: `te_ui_popup` at 640 × 820, room for the sections' 480 to 520 of text), shown on `te_popup = help_<key>`, titled with the section's own header key, its list `te_<key>_help_body = {}`. The body holds what the section's panel held, its topics and subheadings as they were, and reads `GetPlayer` only, never `JournalEntry` (a loc key it shows included), so the page needs no gate or datacontext and opens from any host, the entry held or not. A "?" opens it, `te_help_button` (`gui/te_system_tab_widgets.gui`), with `onclick = "[GetVariableSystem.Set('te_popup', 'help_<key>')]"`: in a tab, the last child of each `default_header` in the tab body's `tab_header`, right-aligned as vanilla's list toggle sits in `states_panel_buildings.gui`'s header; where there is no header, in `te_help_row` (below). Until the help-button-everywhere PR the section, `te_<system>_sec_how`, stayed in its panel as a second way in, its header alone. A header used as a link hides its arrows with `blockoverride "arrow_visible" { visible = no }`, not by hiding `onclick_showmore` and `onclick_showless`: `section_header_button` also puts `onclick_showmore` on its `expand_button` widget, and the click sound is "increment" only while that widget is visible. To add a page: move the section's content into the body, rewrite any `JournalEntry.GetCountry` read to `GetPlayer`, delete the section, add the popup type and its instance in `te_popups`, give every host its "?" (below), and add the page's row to `PAGES` in `test_te_help_pages.py`. The names' `help` token keeps the text out of `long_tooltip_audit`'s 500-character cap (`gui_tree.how_named`).

**Help pages, PR H2** (charts-help-national-info plan, 2026-11-02; not yet seen in game). Every system tab has its page now (`test_te_help_pages.py`'s `test_every_system_with_a_tab_has_a_page` reads the window's `TABS`). Three shapes beyond one section, one page. A **second How text**: a How section elsewhere (the Light Tax Code's, Solar Colonization's, the Fossil Transition's, the state subtab's) was a second link to the same page until the help-button-everywhere PR removed the links. The Space Race's and Global Warming's bodies hold the second section's topics after the system's own, under a `default_header` of that section's name (`blockoverride "size" { size = { 480 38 } }`), and Demographics' its two notes under one subheading. The popup opens at its top, so those topics are at the foot of the page. A **topic gate** on the player, as Banking's monetary topics: Tax Code's two texts on `te_tax_show_light_sgui`, Global Warming's climate topics on its game rule (`gw_rule_enabled_sgui`), the Space Race's colony topics on `sr_disp_colonies_*`. A **title that follows a gate**: Tax Code's `popup_title` is a `SelectLocalization` on the same scripted GUI (`PAGES`' `popup_title`), and so is Global Warming's, How the Fossil Transition Works with the rule off, when its `default_header` hides so the name isn't printed twice. A tab with no header (Nation, Budget Breakdown, Demographics) had the link alone; each has a header now (below). The Space Race's tab body is no frame, and its entries' headers are generated, so their "?" comes from `gen_te_systems_window.py` (`SR_HELP_BUTTON`; `SpaceRaceHeaderTest`).

**The "?" in every host** (help-button-everywhere PR, 2026-11-03; not yet seen in game). The owner's rule: no "How X Works" link now that the "?" opens the page. Every `te_<system>_sec_how` link is gone, with the reference composers and journal roots that held nothing else and `te_help_link_tt`, and every host has a "?". A tab's is in its header. Nation, Budget Breakdown and Demographics now mount a frame body, `te_nation_tab_body`, `te_budget_breakdown_tab_body` and `te_demog_window_body`, whose `tab_header` carries it, with `tab_open_journal` empty since they have no entry; the Budget panel's Breakdown tab and the Population panel's Demographics tab mount the same bodies, and each body's layout block (`te_<x>_tab_layout`) is what the wide mount overrides. A host with no header shows `te_help_row` (`gui/te_system_tab_widgets.gui`): a fixed 520 × 29 `widget`, centred, holding the button at its right (`parentanchor` needs a fixed-size parent), its onclick passed in `blockoverride "help_onclick"`. It is the first child of every journal entry's overview root (`widget_je_*_overview`, `direction = vertical`, ahead of `te_je_country`) and of the state subtab's `te_state_demog_content`. Every "?" carries `visible = "[Not( GetMetaPlayer.IsObserver )]"`, on the row rather than its button so the hidden row collapses in its `ignoreinvisible` host, since `te_popups` never opens for an observer. A full-screen layout whose column held only the link lost the column: Seabed, Budget Breakdown and the Space Race are on `te_ui_columns_two`, and the Strategic Reserve's two columns are the overview and the inventory. A composer emptied by the link's removal goes with its journal root and the entry's `widget` block, since an empty container still takes the journal panel's spacing. A composer, root or column left holding only sections that hide takes their gate itself (review of the same PR): Banking's record waits for the cycle to run in its composer, its root and its full-screen column, Tax Code's for the full code, and Global Warming's root and column for its rule. A full-screen column closes up through `column_<n>_visible` on `te_ui_columns_three` and `te_ui_columns_two` (`blockoverride "column_3_visible" { visible = "[...]" }`), with the row's `ignoreinvisible` centring what is left; without it an empty column keeps its 520. `assert_wide_matches_narrow` counts the column's visible as one more gate on each of its sections; where it joins the sections' own gates (Grand Monuments' Trophies and Held Abroad, Covert Warfare's Known Foreign Operations, the Nation tab's Where These Come From), `assert_column_closes_with_its_sections` holds it equal to them. `test_te_help_pages.py` holds it all: each host's "?" (`tabs`, `entries` and `rows` in `PAGES`, the vanilla panels in `VANILLA_MOUNTS`, National Info's headers), the observer gate on every one, and no `Set('te_popup', 'help_…')` outside the button and the row.

**History chart viewers** (charts-help-national-info plan, PR C2, 2026-11-02; not yet seen in game). Each of the 34 history charts opens alone at full size in a popup of the same root: `te_chart_<id>_popup`, shown on `te_popup = chart_<id>`, which the round button beside the panel chart's title sets (`te_chart_open_button`, in `te_history_chart.gui`'s new `chart_open` block, beside the title's own width block, `chart_title_width`). `scripts/generators/gen_te_history_charts.py` writes them, with the charts, into `gui/te_history_charts_generated.gui`, and `te_chart_popups` holds all 34 for the root to instance once. A popup's list is a `GetPlayer` datacontext carrying the tab's scope-free gate (`Chart.gate`), the Country the Demographics charts read, and under it a `GetPlayerJournalEntry('<Chart.entry>')` child for the others: the range buttons (`te_chart_range_row_<var>`, generated to match the sections', so the panel and the viewer share one range), the large wrapper `te_hist_<id>_large`, and the key the section draws (`KEYS`: a type each section shows too). With the gate shut, one line (`te_chart_gone`) replaces it. The popup applies the gate and nothing else of what hides a chart in its panel; the generator's "THE GATE AND NOTHING ELSE" says why. Sizes: 1320 wide for a monthly chart, 1360 for an annual one, 580 to 760 tall, within 1600 × 900.

**Another country's chart viewers** (charts-help-national-info plan, PR F1, 2026-11-02; not yet seen in game). `te_popups` reads the player, so a chart National Info shows for another country opens in a viewer the window holds itself, at window level, outside its scroll area, under its own `Country`: `te_ni_chart_<id>_popup`, shown on the client-side key `te_ni_chart = <id>`, the player's viewer's range buttons, large chart and key with no gate and no `GetPlayer`, all 33 in `te_ni_chart_viewers` (generated by `gen_te_history_charts.py`). Each chart's open button is two in one slot: for `Country.IsLocalPlayer` it sets `te_popup` (the player's viewer), for any other country `te_ni_chart`; outside National Info `Country` is the player, so only the first shows. `te_ui_popup`'s two close buttons take their click from one block, `popup_close` (vanilla repeats a block name in one type, as `country_panel.gui`'s `overlord_datacontext`), whose default clears `te_popup`; the foreign viewers override it to clear `te_ni_chart`. The window's `_show` state clears `te_ni_chart` too (`on_start`), so a viewer left open never reopens with the window.

### Key Points

- `GetVariableSystem` is client-side and not saved, so whether a window is open is per player and per session.
- Scripted widgets are created at startup, before a game loads. Gate the root on `GetMetaPlayer.GetPlayedOrObservedCountry.IsValid` (this also hides it in observer mode), and put any game-object `datacontext` below that gate, not on the root.
- A scripted-widget window is not in the engine's panel stack. Without the `_show` `ClosePanel` and the two `trigger_when` widgets above, it stays open on top of Budget, and Budget on top of it.
- To show a journal entry's data in a window, set `GetPlayerJournalEntry('<key>')` as the datacontext (gotcha #29).
- The widget name in the `.gui` and in the registration `.txt` must match.
- **Scripted widget files are additive.** Multiple mods can each ship their own.

---

## Modifying Existing Panels

### Full File Replacement (Most Common)

1. Copy the vanilla `.gui` file from `game/gui/` to your mod's `gui/` folder
2. Make modifications
3. The mod's version completely replaces vanilla

**Pros:** Full control, any change possible.
**Cons:** Breaks compatibility with other mods that modify the same file; must manually merge vanilla updates after game patches.

### What Can't Be Modified Without Replacement

- Widget hierarchy changes (adding/removing siblings)
- Datamodel sources
- Layout structure changes
- Adding new blocks to vanilla types

### TextIcon Addition (Additive)

Text icons in uniquely-named `.gui` files are additive:

```
# gui/my_texticons.gui — this file adds icons, doesn't replace anything
texticon = {
    icon = "icon_nuclear"
    texture = "gfx/interface/icons/nuclear_icon.dds"
    pointsize = 20
    fontsize = 18
}
```

---

## Tooltips

### Simple Tooltips

```
widget = {
    tooltip = "TOOLTIP_LOC_KEY"                   # Static localized text
    tooltip = "[Country.GetTooltip]"              # Dynamic from data model
}
```

### Rich Tooltips

```
widget = {
    tooltipwidget = {
        FancyTooltip_Country = {}                 # Typed tooltip widget
    }
}
```

### Custom Tooltip Widgets

```
widget = {
    tooltipwidget = {
        widget = {
            size = { 350 0 }                      # Width fixed, height auto
            
            flowcontainer = {
                direction = vertical
                
                textbox = {
                    text = "HEADER"
                    using = Font_Size_Medium
                    autoresize = yes
                    max_width = 340
                }
                
                textbox = {
                    text = "[GetPlayer.GetGDP|D]"
                    autoresize = yes
                    max_width = 340
                }
            }
        }
    }
}
```

### Tooltip Positioning

```
using = Tooltip_Above                             # Show above widget
using = Tooltip_Below                             # Show below widget
```

### Tooltip with Appended Content

```
tooltipwidget = {
    TooltipWidgetType = {
        blockoverride "tooltip_content_after" {
            # Additional content appended after standard tooltip
            my_custom_graph = {}
        }
    }
}
```

---

## Text Icons

Text icons are small inline glyphs usable within text strings. They're referenced via localization markers.

### Defining Text Icons

```
# gui/my_texticons.gui
texticon = {
    icon = "icon_my_custom"                       # Reference name
    texture = "gfx/interface/icons/my_icon.dds"
    pointsize = 20
    fontsize = 18
}
```

### Using in Localization

```yml
my_loc_key:0 "Production: @icon_my_custom! 500 units"
```

### Text icons are additive — put them in uniquely-named `.gui` files to avoid replacing vanilla.

---

## Global Accessors & Functions

### Top-Level Accessors

| Accessor | Returns | Description |
|---|---|---|
| `GetPlayer` | Country (const) | Player's country, for reading data (`GetName`, `MakeScope.ScriptValue`, `Get…` promotes) |
| `AccessPlayer` | Country (non-const) | Player's country, for `Access…` promotes and commands such as `SortStates` (gotcha 4) |
| `GetMetaPlayer` | MetaPlayer | `.GetPlayedOrObservedCountry` for observer checks |
| `GetVariableSystem` | UI state | Client-side toggles (not saved) |
| `GetCurrentDate` | Date | Current in-game date |
| `GetDefine('CAT','KEY')` | CFixedPoint/string | Engine constants |
| `GetScriptedGui('name')` | ScriptedGui | Bridge to game effects |
| `GetExilePool` | Pool | Exiled characters |
| `GetBuildingType('key')` | BuildingType | Static building type lookup |
| `GetPopType('key')` | PopType | Static pop type lookup |
| `GetCountryDiplomaticAction('key')` | DiplomaticAction | Action lookup |
| `HasDlcFeature('feature')` | bool | DLC check |

### Global Functions Reference

See the full catalog in [/memories/repo/gui_data_model_notes.md](/memories/repo/gui_data_model_notes.md).

Key categories:
- **Boolean:** `Not`, `And`, `And3`, `And4`, `Or`, `Or5`
- **Comparison:** `EqualTo_*`, `GreaterThan_*`, `LessThan_*`, etc. (for `int32`, `int64`, `CFixedPoint`, `float`, `string`)
- **Numeric:** `FixedPointToFloat`, `Negate_CFixedPoint`, `Abs_CFixedPoint`, `Max_CFixedPoint`, `Min_CFixedPoint`
- **String:** `Concatenate`, `Localize`, `SelectLocalization`, `Concept`
- **Selection (ternary):** `Select_float`, `Select_int32`, `Select_CVector4f`
- **Datamodel:** `IsDataModelEmpty`, `DataModelHasItems`, `GetDataModelSize`, `DataModelFirst`, `DataModelSubSpan`
- **Transparency:** `TransparentIfFalse`, `TransparentIfZero`
- **Action:** `Execute`, `IsValid`

---

## Format Specifiers

Appended after `|` in data binding expressions. Combinable.

| Spec | Meaning | Example |
|---|---|---|
| `D` | Thousands delimiter; keeps a fraction (`80.7`), so `D0` for a whole number | `1,234,567` |
| `K` | K/M abbreviation, at any size: a script value or variable of 80 prints `0.08K`, and 0 `0.00K` (in game, 2026-11-24) | `12.3K` |
| `v` | Value formatting | Standard number format |
| `0` | 0 decimal places | `42` |
| `1` | 1 decimal place | `42.3` |
| `+` | Always show sign | `+42` |
| `=` | Always show sign (alt) | `+42` |
| `%` | Percentage | `45%` |
| `-` | Reverses the color: positive red, negative green. With `=`, `\|=-2` is signed and colored as a cost (vanilla's devastation; a colony's autonomy drift, where up is the holder's loss) | `+0.12` in red |
| `*` | ×100 (fraction→%) | `0.15 → 15` |

### Common Combinations

| Format | Use Case | Result |
|---|---|---|
| `\|D` | Large numbers | `1,234,567` |
| `\|D+=` | Signed large numbers | `+1,234,567` |
| `\|%0` | Percentage (integer), truncated like `\|K`: a movement's support of 0.1997 printed `19%` (2026-12-01), so a share that can be small or sits near a whole percent takes `\|%1`. Plain `\|0` truncates too: a fleet's 86.755 strength printed `86` and 0.675 printed `0` (2026-12-05), so a figure that eases toward a whole target must arrive at it exactly or it reads one less for good | `45%` |
| `\|%1` | Percentage (1 decimal) | `45.3%` |
| `\|v1*` | Clout display (fraction→%) | `15.3` |
| `\|Kv` | Abbreviated | `12.3K` |
| `\|0+=` | Signed integer | `+42` |

**Prefer `|K` for money and other large amounts, in tooltips above all.** A bare `|0` or `|D` amount (`1,234,567`) takes reading digit by digit, and a tooltip full of them is hard to take in; `|K` reads at a glance (`1.23M`). Use it for money, GDP, treasury and investment figures and for scaled indices such as emissions. Keep `|D` or `|0` where the exact figure matters: a count the player plans around, or a quantity the player sets. The mod uses `|D` in 102 loc values and `|K` in 28 (2026-10-03). Convert the money amounts among the `|D` ones when their file is next touched. **The owner's rule (2026-12-08): a pound figure that can reach the millions prints `|K`, always, where the player is charged or paid it.** "It is easy to miss a digit and get charged 10x more than you think." Private Actors is converted whole (`test_pa_money_figures.py` fails on a pound figure printed `|0`, `|1` or `|D0`, apart from a switch's own small branch); other systems follow when their files are touched.

**`|K` never prints a small figure whole, so a figure that can be under 1,000 goes through a switch.** The Strategic Reserve's rates read `0.00K` at zero and the Causes of Death table `0.08K` for 80 deaths (2026-11-24). The fix is a key per figure, `<fig>` = `[SelectLocalization( LessThan_CFixedPoint( Abs_CFixedPoint( x ), '(CFixedPoint)1000' ), '<fig>_n', '<fig>_k' )]`, with `<fig>_n` = `[x|0]` and `<fig>_k` = `[x|K]` (the same sign flags on both, `+0`/`+K`), spliced where the figure was (`$<fig>$`) or named by a cell's `text`. It prints `0`, `80`, `999`, then `1.00K`. `|K` truncates rather than rounds (255,600 printed `255K`, 2026-11-24), so cut at 1,000 itself: a cut at 999.5 would print 999.7 as `0.99K`. A raw figure that can pass 9,999 (`+255600`) takes the same switch, or `|D0` where the player sets it and the exact figure matters (a stepper's value). The switch works where a widget's datacontext (`Country`, `State`, `JournalEntry`, `ScriptContainer`) reaches its branches; a key named in `SelectLocalization` renders without `THIS`, `ROOT` or `SCOPE`, so a script-printed tooltip keeps `|D0` (§ "String Operations"). A count's noun in such a line goes in a splice of its own, which renders in the line's context (`gm_com_accept_build_tt` already prints the `SCOPE`-reading `gm_com_accept_build_line` through `$…$`): `#v [SCOPE.…|0]#! $x_word$`, with `x_word` = `[SelectLocalization( EqualTo_CFixedPoint( SCOPE.…, '(CFixedPoint)1' ), 'gm_word_level', 'gm_word_levels' )]` (`gm_com_accept_build_line`). The splice also keeps the line's translations shipping, since it changes no number in it. `test_panel_figures.py` holds the switch over every key the Strategic Reserve, Demographics, Seabed and Grand Monuments panels reach.

---

## GetVariableSystem (UI State)

Client-side state system for UI toggles, tab selection, etc. **NOT saved in save files.** String key-value pairs.

### Methods

```
GetVariableSystem.Exists('name')                  # Does key exist? (bool)
GetVariableSystem.Toggle('name')                  # Toggle key existence
GetVariableSystem.Set('name', 'value')            # Set key to value
GetVariableSystem.HasValue('name', 'value')       # Check specific value
GetVariableSystem.Clear('name')                   # Remove key
GetVariableSystem.SetIf('name', condition)        # Set if condition true
```

### Common Patterns

```
# Panel toggle
visible = "[GetVariableSystem.Exists('my_panel_open')]"
onclick = "[GetVariableSystem.Toggle('my_panel_open')]"

# Tab selection (radio-button pattern)
onclick = "[GetVariableSystem.Set('active_tab', 'economy')]"
onclick = "[GetVariableSystem.Clear('tab_military')]"
onclick = "[GetVariableSystem.Clear('tab_diplomacy')]"
visible = "[GetVariableSystem.HasValue('active_tab', 'economy')]"

# Dynamic key from object
onclick = "[GetVariableSystem.Toggle(Concatenate('expanded_', State.GetIDString))]"
visible = "[GetVariableSystem.Exists(Concatenate('expanded_', State.GetIDString))]"
```

### Typed text into script: only through a base-game rename popup (tested in game, 1.14.5)

**A mod's own editbox can't hand its text to script.** `PdxGuiEditboxGetText( PdxGuiWidget.AccessParent.FindChild('my_edit') )` reads the box, and a textbox renders the result (`.AccessSelf` after `FindChild` also works; `.Self` does not). But it returns a `CUTF8String`, and in 1.14 nothing turns that into the `CString` that `MakeScopeFlag`, the variable system and the string functions take. A prototype on the Grand Monuments row (2026-10-05, branch `proto/gm-typed-name`) passed the box's text to every candidate; each logged `FetchData failed` every frame and produced nothing:

| The box's text passed to | Result |
|---|---|
| `MakeScopeFlag( … )` inside `AddScope` | `Promote 'AddScope' returned nullptr`; the scripted GUI gets no scope |
| `StringIsEmpty`, `Concatenate`, `AddTextIf`, `ConcatIfNeitherEmpty`, `Select_CString`, `Localize` | renders blank |
| `GetVariableSystem.Set( 'x', … )` | stores nothing; a readout of `Get('x')` stays blank |
| `ontextedited = "[GetVariableSystem.Set('x')]"`, in case the engine supplies the text as it does for `TreatyDraft.OnEditName` | stores nothing |

The box's text doesn't even outlive the panel: it is gone after the journal is closed and reopened, paused or not.

**A base-game rename popup can.** Each one stores the typed name on its own object, and that object's name reads back as a `CString`. A mod GUI can open the popup on any object the player owns: `PopupManager.ShowCompanyChangeName( <company>.Self )` (also `ShowStateChangeName`, `ShowMilitaryFormationChangeName`, `ShowPrestigeGoodChangeName`, `ShowShipChangeName`). The name then goes `MakeScopeFlag( <object>.GetNameNoFormatting )` → `AddScope` → a scripted GUI's `set_variable = { name = x value = scope:x }` → `[….Var('x').GetFlagName]`, all of which works and survives a save and reload. The rename popups take no argument and expose no getter for the text being typed, so the object has to be renamed first and read afterwards. Which object can carry the text, each tried in play:

| Carrier | Reads back | Verdict |
|---|---|---|
| A placeholder company (`add_company`, `remove_company`) | `Company.GetNameNoFormatting` | **Works.** Costs a company-limit alert for a moment at each end (`scripting_best_practices.md` § "Player-Typed Names") |
| A state's name | `State.GetNameNoFormatting` | Reads back, but the rename can't be undone: `reset_state_name` resets only the script name, and clearing the popup's field from the GUI doesn't count as an edit |
| A state's hubs (city, port, farm, mine, logging town) | `State.Get*HubName` | No: the accessor returns the default hub name, not the player's (seen for the logging town; the others are the same family) |
| A state the player doesn't own | — | No: the popup's Confirm is refused ("This action is not allowed for …") |
| An empty army (`create_military_formation`) | `MilitaryFormation.GetNameNoFormatting` | No: formations hold no variables, so the new army can't be told from the old ones, and `Disband` can't be sent through `Var` (below) |

The Grand Monuments v2 spec (§3.5) has the company recipe in full.

Data-system facts from the same tests:

- **A global function can't be chained.** `MakeScopeFlag( … ).GetFlagName` fails to load with `Could not find promote for 'MakeScopeFlag'`; only promotes chain. That also rules out `PdxGuiEditboxGetText( … ).GetString`.
- **A popup opened in the same click as the scripted GUI that creates its object opens on nothing.** The effect lands after the click, so the popup gets no object and its Confirm is refused. Open it from a `state = { name = _show on_start = "[PopupManager.Show…]" }` on a container that becomes visible once the object exists; `_show` fires on an inner container as well as on a window.
- **A popup's Confirm applies the rename a moment after the click,** so nothing in the same click can read the new name. A watcher reads it: `widget = { size = { 1 1 } state = { trigger_when = "[<the name differs from the one stored at the start>]" on_finish = "[<Execute the scripted GUI>]" } }` (the Community Mod Framework's pattern, `com_hidden_trigger.gui`). It works in a `datamodel` row. A watcher can fire again before its command has landed, so the scripted GUI must ignore a repeat.
- **`Execute` of a command on an object reached through `Var` doesn't load:** `Invalid promote 'Var'(2) for '….Var('x').GetMilitaryFormation.Disband', requires non const promote`. Opening a popup that way works (`ShowCompanyChangeName( ….Var('x').GetCompany.Self )`).
- **`PdxClearEditBoxText` doesn't reach the popup:** it doesn't call `ontextedited`, so a Confirm afterwards applies the previous text. (Whether it empties what the box shows was not checked.)
- **A failing binding on a visible widget logs every frame.** Two of them in one journal-entry row rotated `debug.log` every five seconds, and the startup log went with it. Put diagnostic readouts behind a `GetVariableSystem.Toggle`, keep box reads out of `enabled` and `visible`, and copy the logs right after the test.

---

## GetDefine (Engine Constants)

Access engine defines from `common/defines/`:

```
text = "[GetDefine('NDiplomacy', 'MAX_RELATIONS')]"
visible = "[GreaterThan_CFixedPoint(value, GetDefine('NEconomy', 'COMPANY_PROSPERITY_MAX'))]"
```

### Known Categories

| Category | Example Keys |
|---|---|
| `NGUI` | `SCROLLBAR_WIDTH`, `BUILDING_CONSIDERED_FULLY_EMPLOYED` |
| `NEconomy` | `COMPANY_PROSPERITY_MAX` |
| `NDiplomacy` | `MIN_RELATIONS`, `MAX_RELATIONS`, `DIPLOMATIC_PLAY_OPENING_PHASE_END` |
| `NMilitary` | `MAX_NUM_COMMANDERS_PER_FORMATION` |
| `NPowerBlocs` | `COHESION_TARGET_MAX` |

---

## MakeScope & Variable Access

### MakeScope

Converts a typed GUI data object to a generic `Scope` reference. Required for `ScriptValue()`, `Var()`, and `ScriptedGui` scope building.

```
GetPlayer.MakeScope                               # Player country → scope
Character.MakeScope                               # Character → scope
Building.MakeScope                                # Building → scope
State.MakeScope                                   # State → scope
```

### Reading Game Variables in GUI

```
# Country variable:
text = "[GetPlayer.MakeScope.Var('my_var').GetValue|0]"

# State variable:
text = "[State.MakeScope.Var('infrastructure_bonus').GetValue|1]"
```

### Reading Script Values in GUI

```
# Via MakeScope (required — ScriptValue is on Scope, not typed objects):
text = "[GetPlayer.MakeScope.ScriptValue('my_script_value')|D]"
```

### Reading Global Variables

```
text = "[GetGlobalVariable('my_global').GetValue|1]"
```

### Typed Accessors from Var (for display)

When a variable stores a reference to a game object:

```
# Variable stores a state:
text = "[ROOT.Var('target_state').GetState.GetName]"

# Variable stores a character:
text = "[ROOT.Var('leader').GetCharacter.GetFullName]"

# Variable stores a country (via capital workaround):
text = "[ROOT.Var('ally_capital').GetState.GetCountry.GetName]"
```

### Modifier Access in GUI

```
# Get modifier value:
text = "[GetPlayer.GetModifier.GetValueFor('country_tax_income_add')|D+=]"

# Get value with hoverable breakdown:
text = "[GetPlayer.GetModifier.GetValueWithBreakdownFor('country_cultural_pull_add')]"

# Get full description:
tooltip = "[Market.GetModifier.GetFullEntryDescFor('market_land_trade_capacity_add')]"

# Check if empty:
visible = "[Not(Amendment.GetType.GetModifier.IsEmpty)]"
```

## A Movement Read Out of a Variable Is Const: Its Name Reads From There, Its Country Does Not (2026-12-02)

`ScriptContainer.MakeScope.Var('x').GetPoliticalMovement` is a const `PoliticalMovement`, and `PoliticalMovement.GetCountry` wants a non-const one. The engine refuses the chain when it loads the `.gui` file and drops the property. These were the first two lines of `error.log` at every launch from the Private Actors chassis S3 (#2243) to 2026-12-02:

```
[pdx_data_factory.cpp:1662]: Invalid promote 'Var'(1) for 'ScriptContainer.MakeScope.Var('te_pa_r_firm').GetPoliticalMovement.GetCountry', requires non const promote
[pdx_gui_factory.cpp:275]: failed reading property, at gui/te_pa_widgets.gui:7929
```

The property was a `datacontext`, so the widget kept its parent's `Country` without a word. That happened to be the right country, since the page is drawn from that country's own list of movement rows, so the page drew correctly (the play-test list's item 442) and nothing looked wrong. The same chain sat in a loc key, an organization's adjective (`te_pa_org_adj_row`), where it is read only when the text is drawn; #2253 replaced it with `[Country.GetAdjectiveNoFormatting]`, which failed for another reason (next section).

From a movement held in a variable:

- **Its functions work**: `GetNameNoFormatting`, `GetTexture` and `IsValid` were read in game (the S3 session, 2026-12-01), and so was the movement as a widget's `datacontext` (`datacontext = "[ScriptContainer.MakeScope.Var('te_pa_r_firm').GetPoliticalMovement]"`). Vanilla goes no further than its name: `…Var('russian_government_popular_opposition_var').GetPoliticalMovement.GetName` (`ip5_05_l_english.yml`).
- **`.GetCountry` is refused.** Vanilla calls `PoliticalMovement.GetCountry` only on a panel's own movement (`political_movement_panel.gui:37`, `SUPPRESSION_EFFECTS`), never on one taken from a variable.
- **The movement's other promotes** (`GetCivilWar`, `GetCoreIdeology`, `GetSupportingPops`, `GetType`, `GetUprisingDefinition`) and any `Access…` step have never been tried from a variable. Treat them as refused.
- **The movement as one widget's `datacontext` and `[PoliticalMovement.GetCountry]` on a child is unproven.** `PoliticalMovement.AccessSelf` under such a datacontext logs nothing at load (`te_pa_ma_row`'s icon), which suggests a datacontext hands its children a non-const object, as `GetPlayerJournalEntry`'s does (gotcha #29). Nobody has seen the child's country drawn.

So reach the country another way. Read it from the widget's own data when the widget is drawn from that country's list: a row of `Country.MakeScope.GetList('te_pa_ma_rows')` is a movement of that `Country`, so the movement page's Recent reads `Country` (#2253), and so does the organization's adjective, in the widget's own key (`te_pa_org_row_name`, `te_pa_org_page_name`). Not in a key that custom loc picks: #2253 put the adjective there, on the reasoning that such a key reads the widget's data as one `SelectLocalization` picks does (gotcha #53), and it does not (next section). Otherwise, carry the country on the container in script, as its capital, and read `Var('x').GetState.GetCountry` (gotcha #15: the direct `Var('x').GetCountry` is unproven as a `datacontext`, though it names the country in loc, gotcha #11).

The same holds beyond movements. Seen refused at load from a variable (`error.log`, 2026-12-11), each with `Invalid promote 'Var'(1) … requires non const promote` and the property or callback dropped:

- **`Var('x').GetState.GetIDString`.** #2513 keyed the Private Actors window's bloc pages on it; every binding that read it was dropped, so no click set the focus and each page's `visible` fell back to shown, and the window stacked every bloc. A dropped `visible` shows the widget. `Var('x').GetState.GetNameNoFormatting`, `.GetName` and `.GetCountry` are read from a variable all over the mod.
- **`Var('x').GetInterestGroup.GetParty`.** Store the party itself (`set_variable = { name = x value = scope:ig.party }`) and read `Var('x').GetParty.GetName`, as vanilla reads `GetGlobalVariable('paramount_socialist_party_var').GetParty.GetName`.

`check_gui_lint.py` errors on a movement read out of a variable (`Var('x')`, `GetGlobalVariable('x')`) and chained to one of its promotes or an `Access…` step, in a `.gui` expression or an added loc value. `test_check_gui_lint.py` holds every `.gui` and English loc value to the same rule. After the first launch with a new chain, read the *first* lines of `error.log`: the GUI files load before the database, so a copy of the log that begins at the database's checks (`Flag '…' is set but is never used`) holds none of these lines. The S3 sessions' copies began there, and so item 444 read them as clean.

## Text a Custom Localization Picks Reads a Data Context Only When Called Directly on It (2026-12-02; corrected 2026-12-04)

`[X.GetCustom('entry')]` draws one of a `customizable_localization` entry's keys. That key's text reads a data context (`Country.`, `JournalEntry.`, `ScriptContainer.`) only when `X` is that context itself, the widget's own data: `Country.GetCustom` gives the picked text the widget's `Country`, and nothing else of the widget's. Called through anything else, a promote (`JournalEntry.GetCountry.GetCustom`), a global (`GetPlayer.GetCustom`) or a scope (`ROOT.GetCountry.GetCustom`), the picked text has no data context at all, not even the type the chain ends on. Two failures show the two halves, each in the same four lines.

**Another of the widget's contexts (2026-12-02).** #2253 made an organization's adjective `te_pa_org_adj_row`, `"[Country.GetAdjectiveNoFormatting]"`, reached from the tab's row through `ScriptContainer.GetCustom('te_pa_org_name_c')` and a generated name key's `ScriptContainer.GetCustom('te_pa_org_adj_c')`. The row sits under the country's own list, so the widget had a `Country`; the key did not. Each time the row drew, `error.log` took these lines (run `20261202T123116Z`, the 1900 save as Britain):

```
[pdx_data_callstack.cpp:325]: New data types does not contain a 'Country' data context
[pdx_data_callstack.cpp:16]: No context supplied (Use SetDataContext), wanted context of type 'Country' for 'Country.GetAdjectiveNoFormatting'
[pdx_data_localize_helper.cpp:286]: FetchData failed for 'Country.GetAdjectiveNoFormatting'
[pdx_data_localize.cpp:151]: Data error in loc string 'te_pa_org_adj_row'
```

891 times in a few minutes, until the window stopped answering and the session had to be stopped. The adjective drew blank.

**A call through a promote (2026-12-04, #2393).** This section first said that a call through `JournalEntry.GetCountry` or `GetPlayer` gives the picked text the `Country` the chain ends on, and #2256 moved the space race's target intelligence keys from `JournalEntry.GetCountry…` to `Country.` on that word, unseen. The colony fleet rows called `sr_fl_<n>_cf_when` the same way, `"[JournalEntry.GetCountry.GetCustom('sr_fl_3_cf_when')]"`, and the key it picks for a fleet more than a few weeks out, `je_space_race_widget_fl_3_cf_lands_months`, reads `Country.MakeScope.ScriptValue('sr_disp_fl_3_months_left')` and `..._land_year`. The owner's 2029 session (1.15.3, 15:24:58 to 15:30:49, mostly paused with the panel open) logged, in `debug.log` and `error.log` alike:

```
[pdx_data_callstack.cpp:325]: New data types does not contain a 'Country' data context
[pdx_data_callstack.cpp:16]: No context supplied (Use SetDataContext), wanted context of type 'Country' for 'Country.MakeScope.ScriptValue('sr_disp_fl_3_months_left')'
[pdx_data_localize_helper.cpp:286]: FetchData failed for 'Country.MakeScope.ScriptValue('sr_disp_fl_3_months_left')'
... the same two for 'sr_disp_fl_3_land_year'
[pdx_data_localize.cpp:151]: Data error in loc string 'je_space_race_widget_fl_3_cf_lands_months'
```

2,128 draws in six minutes, 14,896 lines in each log, which rotated `debug.log` four times. The figures drew blank. No other key failed that way in the session.

What a key that custom loc picks may read, through `$key$` splices and the keys it names in `SelectLocalization` all the way down:

- **The data context the call is made directly on**: `Country.` for `Country.GetCustom`, `ScriptContainer.` for `ScriptContainer.GetCustom`, `State.` for `State.GetCustom`. About 150 of the mod's entries did this before #2393 (94 as `Country.GetCustom`, in Banking, Tax Code and Nuclear Deterrence among others, under `te_je_country` or a panel's own `Country`; 55 as `ScriptContainer.GetCustom` on Private Actors' rows; 4 as `State.GetCustom`), with no such line in any archived log, and vanilla's `JournalEntry.GetCustom('get_sepoy_mutiny_progress_bengal')` picks keys that read `JournalEntry.GetCurrentBarValue` (`00_ip2_custom_loc.txt`, `ip2_misc_03_l_english.yml`).
- **Never as a key a binding compares** (`GetVariableSystem.HasValue`, `Set`). The Private Actors window keyed a container actor's page on `Concatenate( 'te_pa_ca:', ScriptContainer.GetCustom('te_pa_ca_name') )`, inside a `datamodel` item, and the name's key reads the bloc's anchor (`ScriptContainer.MakeScope.Var('te_pa_r_rb_anchor').GetState.GetName`). In game every Regional Bloc's key came out the same, so one click drew every bloc's page together (owner, 2026-12-10). Key on something the binding reads directly instead: `….Var('te_pa_r_seat').GetState.GetNameNoFormatting` (not `GetIDString`, which is refused from a variable: next section's list).
- **No data context through any other call**: `JournalEntry.GetCountry.GetCustom`, `GetPlayer.GetCustom`, `ROOT.GetCountry.GetCustom`, `State.GetOwner.GetCustom`, `SCOPE.sState('x').GetCustom`. The type the chain ends on is refused (above). Whether its first context is kept (`JournalEntry.` through `JournalEntry.GetCountry.GetCustom`) is unproven: vanilla has one such key, `IMPOSE_LAW_NO_OPTIONS_NO_COOLDOWN`'s `Law.GetGroup.GetName` through `Law.GetCountry.GetCustom('impose_law_error')`, and nobody has seen it drawn. Count it as none.
- **Never another of the widget's contexts.** An entry called on a `ScriptContainer` cannot read the `Country` the widget sits under, and one called on a `Country` cannot read its `JournalEntry`.
- **The object the entry is called on, as `ROOT`, through any call.** Vanilla's default demonym, `SINGULAR_DEMONYM_DEFAULT`, `"[ROOT.GetCulture.GetNameNoFormatting]"`, is picked by `SCOPE.sCulture('x').GetCustom('getSingularDemonym')` in events whose own `ROOT` is a country, and `coup_je_reason_text_1` reads `ROOT.Var('coup_loc_law_var')` through `ROOT.GetCountry.GetCustom('get_coup_je_text')`. In a key a widget draws, though, `loc_root_context_audit` flags a `ROOT` read (a plain widget key has no script scope), and the mod has not yet seen one drawn there, so a widget calls the entry on its own context instead.
- **A scope or a global**: `SCOPE`, `THIS`, `GetPlayer`, `GetGlobalVariable('x')`, `Concept(…)`, `TimeKeeper`. **Not `THIS` in a journal entry's `map_tooltip`, though (2026-12-13, #2600):** there the hover key reads `THIS.GetState…`, but a key that `[THIS.GetState.GetCustom('x')]` picks does not get `THIS`. `te_rb_st_nm_d_seat`, `"[THIS.GetState.MakeScope.Var('te_rb_anchor_st').GetState.GetName]"`, drew blank and logged `Promote 'THIS' returned nullptr` and `Data error in loc string 'te_rb_st_nm_d_seat'` on every frame of the hover. In a map hover, have custom loc pick plain words only, and give each data-reading variant a hover key of its own, picked by the `map_tooltip` branch (`te_jmap_tt_rb_nm_faith`, `_people`, `_seat`).

So there are three ways to bring the widget's data into what custom loc picks:

- **Call it on the widget's own context**, where the widget has one: a journal entry's sections under `te_je_country` (`datacontext = "[JournalEntry.GetCountry]"`), a panel's own `Country`, a popup under `datacontext = "[GetPlayer]"`. The colony fleet rows' `[Country.GetCustom('sr_fl_<n>_cf_when')]`, the Fleets window's `[Country.GetCustom('sr_fl_<n>_target_intel')]`, the target button's hover and the colony ship hold line (`je_space_race_widget_cf_hold`) are called this way since #2393, and their keys read `Country.` as before. Check every mount of the type: the Space Race's sections draw in the entry (`te_je_country`) and in the Timeline Extended window (the frame's `Country`).
- **Put the read in the widget's own key, around the `GetCustom` call.** The organization's name is `te_pa_org_row_name`, `"[Country.GetAdjectiveNoFormatting] [ScriptContainer.GetCustom('te_pa_org_name_c')]"`, a key the row's `text` names directly (as the tab's section heading's count, `te_pa_ma_roster_count`, reads `Country.MakeScope.ScriptValue('te_pa_ma_tab_n')` from its `text`), and the custom loc returns only the part, "Labor Assembly". Not in a tooltip, though: a hover on a `datamodel` item sees only the item's own context (gotcha #24), and the row and the page are items of the country's list, so their hover, `te_pa_org_page_name_tt`, names the organization with the article alone ("The Labor Assembly"), as a ledger line does. The row's own hover put the adjective back from #2284 to 2026-12-08, and the game drew "The  Labor Assembly" and logged each failure. Where only a stored value will do, carry it on the container the entry is called on and read it there (`ScriptContainer.MakeScope.Var('x')`).
- **Read the called-on object as `ROOT`, where no widget draws the key**: an event's or a notice's text. Private Actors' staged names (`te_pa_org_name_cn`, `te_pa_org_pt_name_cn`), which an event calls as `ROOT.GetCountry.GetCustom` and a notice as `GetPlayer.GetCustom`, read the staged people as `ROOT.Var('te_pa_l_who')` since #2393. They read `Country.MakeScope.Var(…)` before, which neither call gives.

`check_gui_lint.py` finds every key an entry picks that roots an expression in a data context not every call of the entry is made directly on: an ERROR for a key the checkout adds, a WARN for one already on the base. `test_check_gui_lint.py` holds the repository to it. Until #2393 the lint took a call for one on the type its chain ends on (`JournalEntry.GetCountry` for a `Country`), as this section did. Under the corrected rule its first run found 50 keys on `main`: the colony fleet rows (18), the target intelligence (18), the hold line (3) and the Private Actors staged names (11).

---

## Mod Compatibility

### Additive (Safe for Multi-Mod)

These can coexist across multiple mods without conflict:

| File Type | Location | Notes |
|---|---|---|
| Text icons | `gui/unique_name.gui` | Must have unique filename |
| Scripted widgets registration | `gui/scripted_widgets/*.txt` | Each mod uses own file |
| Scripted GUIs | `common/scripted_guis/*.txt` | Must have unique key names |
| New standalone panels | `gui/new_panel.gui` + scripted_widgets | Must have unique widget names |

### Destructive (Only One Mod Wins)

| File Type | Location | Notes |
|---|---|---|
| Panel overrides | `gui/existing_panel.gui` | Replaces vanilla entirely |
| Type redefinitions | a `gui/*.gui` that sorts before vanilla's file (`00_`), declaring a vanilla `type` | Replaces that one type: the first definition read wins, and a `00_` mod file is read before vanilla's (gotcha #30) |
| Template redefinitions | a `gui/*.gui` that sorts before vanilla's file (`00_`), declaring a vanilla `template` | Replaces that one template, by the same rule as types: the first definition read wins, and a `00_` mod file is read before vanilla's (gotcha #30) |

If two mods both override `gui/construction_panel.gui`, only one loads (load order dependent). This is the #1 source of mod incompatibility.

### Compatibility Strategies

1. **Minimize overrides** — Only override panels you must change
2. **Use scripted widgets** for new panels instead of cramming into existing ones
3. **Use scripted GUIs** for game logic instead of embedded effects
4. **Document which vanilla files are overridden** for compatibility patch creators

---

## Common Gotchas

1. **`.gui` files must be UTF-8 BOM encoded.** Missing BOM causes loading failures.

2. **File replacement is total.** `gui/x.gui` in your mod replaces the entire vanilla `x.gui`. There is no partial merge.

3. **`flowcontainer` vs `fixedgridbox` visibility:** `flowcontainer` collapses hidden children (zero space). `fixedgridbox` always reserves cells. Use `flowcontainer` when items should disappear; `fixedgridbox` for consistent grid layouts.

4. **`GetPlayer` vs `AccessPlayer`:** `GetPlayer` is the const country, enough for reading data. `AccessPlayer` is the non-const one, needed for an `Access…` promote (`AccessPlayer.AccessActiveLawFromGroup('lawgroup_taxation')`, `budget_panel.gui`) and for a command that changes the country's lists (`AccessPlayer.SortStates('name')`). Vanilla says so at `diplomatic_overview.gui:17`: `datacontext = "[AccessPlayer]" # using AccessPlayer instead of GetPlayer here because sorting subjects requires a non-const country`. A non-const call on `GetPlayer` logs `requires non const promote` at load and the engine drops the binding, as gotcha #35's `GetOwner` chain did. **On a `datamodel` it crashes the game:** the list's widget logs `Property 'datamodel'(1002) not handled` when it is built, and drawing it is an access violation at address 0 (the Core Public Funding grant popup, `GetPlayer.AccessInterestGroupsInGovernment`, 2026-12-17). `test_gui_const_player.py` fails on any `GetPlayer.Access…` in `gui/`. `GetPlayerJournalEntry` and `AccessPlayerJournalEntry` split the same way (gotcha #29).

5. **`ScriptValue` requires `MakeScope`.** `Country.ScriptValue('x')` does NOT work. Use `Country.MakeScope.ScriptValue('x')`. `Var` too: `THIS.GetState.Var('x')` logged `Could not find promote for 'Var'` on every frame of a hover (#2297), and `THIS.GetState.MakeScope.Var('x')` is the form. `localization_accessor_audit` flags both in loc. **The value sees only the scope it is called on, no saved scope**: one that reads `scope:x` for each member of a list logs an error for each member each frame (a joint project's page, 12,000 lines a second at 18 frames a second, 2026-12-31). Keep such a figure in a variable, set where it changes, and have the text read that with `GetVariableValue`.

6. **`AddScope` DOES exist in V3** — an earlier version of this list claimed otherwise. `TopScope.AddScope(Arg0, Arg1)` is in the engine data-type docs (`data_types_script.txt`) and vanilla uses it: `gui/journal_entry_widgets/ep2_japan_widgets.gui` and `gui/character_panel.gui` both call `GuiScope.SetRoot(X.MakeScope).AddScope('frame', MakeScopeValue('(CFixedPoint)0')).End`. The receiving scripted GUI declares `saved_scopes = { frame }` and reads `scope:frame` in its triggers/effects. This mod uses it in two places: `gui/market_panel.gui` passes a partner market (`AddScope('base_market', …)`) into a script value, and `gui/journal_entry_widgets/strategic_reserve_widget.gui` passes a small integer to **parameterize one scripted GUI across several buttons** — see the pattern note below.

7. **`@variables` are compile-time constants.** `@my_width = 400` is resolved at load time, not runtime. Use data binding for dynamic values. **One is known only in the file that defines it**, so a type copied from vanilla into a mod file needs the definitions it uses copied too: the Build in Every State panel copied `min_width = @panel_width` without vanilla's `@panel_width = 540`, and the engine logged `Malformed token: @panel_width` at every load and dropped the property (2026-12-13 to 12-18). `check_gui_lint.py` and `test_check_gui_lint.py` catch an undefined one.

8. **`datacontext` sets the implicit type for child expressions.** When you write `datacontext = "[GetPlayer.Self]"`, children can use `Country.GetName` directly. Change the datacontext and all child expressions must match the new type.

9. **Literal constant syntax:** Use `'(CFixedPoint)0'`, `'(int32)5'`, `'(float)1.0'` when functions need typed literals.

10. **JournalEntry scope:** `JournalEntry.GetCountry` returns the owning country. In JE context, `ROOT.GetCountry.MakeScope.ScriptValue('x')` is the pattern.

11. **`Var('x').GetCountry.GetName` works in loc, on a variable that holds a country**, as in vanilla (`ep2_04_l_english.yml`, `ip4_misc_01_l_english.yml`): `[ScriptContainer.MakeScope.Var('te_pa_ab_home').GetCountry.GetName]` in the Private Actors tab's Foreign Concessions Here drew "Hyundai of North American Union", flag and all (owner's game of 1998, seen 2026-12-18). This entry said until 2026-12-22 that the chain rendered blank in this mod, and much of the mod was built around that; the early test's cause was never found (a variable read without `MakeScope`, or one holding a state, draws nothing too). Leave the working detours below as they are, and don't build new ones for a name in loc. They still have uses: a stored capital gives a `.gui` `datacontext` (gotcha #15) and follows the state to its next owner, and a scripted GUI lists countries no variable names one by one. (a) If the variable is yours to write, store the country's **capital** and chain `Var('cap').GetState.GetCountry.GetName` — what the covert-operations widget does with `iw_target_capital`. (b) If the variable belongs to data you must not change — a read-only view over someone else's script containers — navigate it **in script** from a `scripted_gui` and render the result with `[GetScriptedGui('x').ExecuteTooltip(GuiScope.SetRoot(<obj>.MakeScope).End)]`, printing `[THIS.GetCountry.GetName]` on each `custom_tooltip` line. That is vanilla's own shape for a country variable list (`je_hispanoamerica_not_recognized_countries_sgui` + `HISPANOAMERICA_RECOGNITION_COUNTRIES_LIST_ENTRY` in `ip4_spain_l_english.yml`), and it brings the annexed-country guard `AddLocalizationIf(THIS.GetCountry.Exists, 'FALLBACK_KEY')` with it. `gui/journal_entry_widgets/un_chamber_widget.gui` is this mod's worked example.

12. **HUD elements *can* be added, through scripted widgets rather than by overriding the HUD.** An earlier version of this entry said the HUD was engine-level and that mods could not add HUD elements. That was wrong. A widget registered in `gui/scripted_widgets/*.txt` is created at startup on top of the HUD (vanilla documents this in `game/gui/scripted_widgets/scripted_widgets.md`), and Workshop mods ship sidebar buttons and full windows that way without replacing any vanilla file. See [Creating Standalone Panels](#creating-standalone-panels). The other half of the old entry, that mods cannot add map markers or map layers, has not been re-checked.

13. **`trigger_when` + `on_finish` in state blocks** can auto-execute scripted_gui effects. This is the pattern for extracting GUI-only data (like `GetConstructionGoodsExpenses`) into game variables. For an engine figure too dear to show live, gate `trigger_when` on a timed variable the scripted GUI sets, and read the figure only in `on_finish` (`te_ship_construction_sguis.txt`: once a week).

14. **A JE widget with `is_shown_when_inactive` renders for countries whose entry never activated.** The first in-game test of the UN chamber produced ~1,000 "Failed to fetch variable" errors this way: every display scripted GUI ran in the scope of countries that had none of the system's variables. Guard every `var:` read in display script (`var:X ?= { … }`, `has_variable`), and gate the widget's *root* with `visible = "[JournalEntry.IsActive]"` when its content is meaningless without an active entry. Vanilla uses the same test at `gui/journal_entry.gui:552`. The gate also stops the per-frame `ExecuteTooltip` re-render for countries that will never look at the panel.

15. **A country cannot be read straight out of a GUI list or variable; go through its capital state or a scripted GUI.** Both routes work in this mod. The covert operations rows bind `datacontext = "[ScriptContainer.MakeScope.Var('iw_target_capital').GetState.GetCountry]"`, a state stored in script, and the Cultural Hegemony leader flags read `ch_leader_seat_N` the same way. The UN chamber iterates countries in script and prints `[THIS.GetCountry.GetName]` from a scripted GUI's `ExecuteTooltip` in fixed rows. What is unverified is the direct form in a `.gui` property: a datamodel of countries, or `Var('x').GetCountry` as a `datacontext`. (In a loc string the direct form works: gotcha #11.) Vanilla ships exactly one `GetList` datamodel (`gui/journal_entry_widgets/ep2_japan_widgets.gui:527`, `JournalEntry.GetCountry.MakeScope.GetList('daimyos_list')`), its items are `Scope`s read through `Scope.GetCharacter`, and `Scope.GetCountry` — which `data_types_script.txt:774` does define — appears in **no** vanilla `.gui` file at all. Nobody has seen a datamodel of countries drawn, so don't count on one until someone has. `ordered_country` with a script-value `position` (the "cycle through candidates" alternative) has no vanilla precedent either; every vanilla `position` is a literal. Until one of those is confirmed, a widget that needs to name a country should pick it **in script** and preview the pick, which is what the UN chamber's proposal rows do. **Reading the country out of a global variable is not a way around this**, on two counts. `GetGlobalVariable` is documented as a global promote returning `Scope` (`data_types_script.txt:28`) and works in *localization*, but it appears in **no** vanilla `.gui` file and in none of this mod's — so `GetGlobalVariable('x').GetCountry.GetName` in `.gui` stacks an unexercised accessor on top of the `Scope.GetCountry` doubt above. (`GetGlobalVariable('x').GetList('y')` has since worked as a datamodel, gotcha #37; the `.GetCountry` step is the untested part.) And there is **no `HasGlobalVariable`** anywhere in the data-type docs, so a widget cannot even ask whether the global exists in order to hide an empty slot. The fixed-row answer (rows that are each an `ExecuteTooltip` on a scripted GUI whose `is_shown` answers "is this slot filled" and whose effect enters a global's scope and prints `[THIS.GetCountry.GetName]`) was the Cultural Hegemony leaderboard's until 2026-10-27. The GUI audit's follow-up wave replaced it there and in several other lists (the leaderboard, the Colonial Empire's holdings, Space Powers and Rivals, the Nuclear Powers and World Crises tables, the seabed claimants) with a datamodel over stored capital states, each row reading its country through the state (`State.GetCountry` or `State.GetOwner`). That route is not yet seen in game: each list ships with a `TE_SELF_CHECK` line and a fallback in its play-test list (`ch_board_rows`, `ce_subject_row`, `sr_powers_list`, `seabed_claimant_list`). For a short list inside fixed rows, the seen route is a per-player capital mirror read as `JournalEntry.GetCountry.MakeScope.Var('x_<n>').GetState.GetCountry` with a count beside it, as the Security Council seats (`un_p5_seat_<n>`), the Delegations rows and the mission rows' contributors (`un_msn_cap_<slot>_<n>`) do. Rebuild such a mirror whole, from every effect that writes its source, and test that each does: `test_un_chamber_mission_slots.MissionContributorFlagsTest` finds the writers by their writes, so a new one can't skip the rebuild. The other way round, a list of states whose rows show figures their country stored beside the list reads them on that country (`Country.MakeScope.Var`, the `Country` of the datamodel), not through `State.GetOwner`: a listed state can change hands before the list is rebuilt, and its new owner has other figures or none, so every row fails its read each frame (Demographics' Largest Cities, PR #1379's review).

16. **`IsValidTooltip` and `ExecuteTooltip` compose with `Concatenate`.** `tooltip = "[Concatenate( ScriptedGui.IsValidTooltip( <gui scope> ), ScriptedGui.ExecuteTooltip( <gui scope> ) )]"` gives one tooltip carrying both *why the control is greyed out* (the `is_valid` custom_tooltip clauses, with ticks and crosses) and *what pressing it would do* (the effect, rendered without running). In-repo: `gui/journal_entry_widgets/banking_dashboard_widget.gui:69` and every vote / propose control in `un_chamber_widget.gui`. Loc values can reference the inherited `ScriptedGui` datacontext the same way (`st_res_policy_*_tooltip` in `te_miscellaneous_l_english.yml`), so the composed tooltip can live in either place. Note that `ExecuteTooltip` does **not** consult `is_shown`: it renders the effect regardless, so a "nothing to show here" case has to be an `if` inside the effect, not a gate beside it. **`Concatenate` inserts nothing between the two**, so the last condition line and the effect's first bullet run together on one line ("This is not the mandate already in force• Orders your central bank to …"). Put a break between them: `Concatenate( ScriptedGui.IsValidTooltip( … ), Concatenate( Localize( 'te_tt_break' ), ScriptedGui.ExecuteTooltip( … ) ) )`, where `te_tt_break` is a mod loc key whose whole value is `"\n\n"`. `Localize('<key>')` with a literal key is the engine's own idiom for this — `data_binding/gui_macros.txt` builds `MakeLineIf` out of `Localize( 'NEWLINE' )`. All 48 composed tooltips under `gui/journal_entry_widgets/` use this form. **Only context-free text goes through `Localize()`, in a journal entry widget.** The key renders outside the widget's journal entry, so a `[JournalEntry.…]` in its value comes out blank and logs `Wrong context supplied, wanted context of type 'JournalEntry' … got context 'Container'` on every render. `nd_w_survivability_tt` lost its effective-survivability figure that way (#762, fixed 2026-10-06). A tooltip that needs the journal entry is a plain key, `tooltip = "nd_w_survivability_row_tt"`, and it can pull other keys in with `$key$`; their data functions evaluate in the plain key's context. `test_gui_localize_context.py` fails on a `Localize()`'d key that reads `JournalEntry`. A State or Country datacontext does reach a `Localize()`'d key: in a widget with `datacontext = "[Country.GetCapital]"`, a key found by `Localize( Concatenate( 'prefix_', State.GetBestTextureEffect ) )` rendered its `[State.…]` data and a `SelectLocalization` inside it (seen in game 2026-11-13; the state banner's hover rests on it, `scripting_best_practices.md` § "State pictures").

17. **Two `visible` properties on one widget is a bug, not a conjunction.** When a type instance needs to combine its own condition with one coming from a `blockoverride`, write a single `visible = "[And( A, B )]"` (vanilla: `gui/journal_entry.gui:552`). Multiple `onclick` lines on one button, by contrast, *are* ordinary vanilla and all run (`gui/panel_military.gui:966` in 1.15, `gui/market_panel.gui:553`) — which is how an arm/confirm pair executes a scripted GUI and clears its `GetVariableSystem` flag in one click.

18. **Script-built tooltip text prints a scope's own lines before its nested blocks' lines.** Confirmed in-game: in an `ExecuteTooltip` block, every `custom_tooltip` at the current scope renders first, then everything produced inside nested country-scope iterations (`every_in_list` over a country list, `every_country`, …). A "header, list, header, list" structure therefore renders as both headers on top and one undivided list below. Never put a header above a script-built country list: make each entry say which group it belongs to (`#G In favour#! — X` / `#R Opposed#! — X`), and where the structure really matters, use real GUI rows — one widget and one `ExecuteTooltip` call each — instead of one script-built block.

19. **A formatted country name already carries its flag.** In tooltip text, `[….GetCountry.GetName]` and `[SCOPE.sCountry('x').GetName]` render the flag as well as the name, so a `GetFlagTextIcon` in front of them shows the flag twice. That is why vanilla always pairs `GetFlagTextIcon` with `GetNameNoFormatting`. The rule holds both for lines printed inside a country scope change and for lines that reference a country through a saved scope. The UN chamber and the UN ledger log both shipped doubled flags on the saved-scope form before this was seen in game (2026-09-25). This entry's first version said the saved-scope form needed the explicit flag; that was wrong. Use either `GetName` alone or `GetFlagTextIcon` + `GetNameNoFormatting`.

20. **`JournalEntry.GetCountry.GetCustom('x')` works in JE widget loc** — confirmed in-game, alongside `.MakeScope.ScriptValue('x')` and `.MakeScope.Var('x')`. **That root is for widget loc only:** a key rendered by the journal entry's own `status_desc` / `desc` / `progress_desc` is built in the entry's script scope, where the `JournalEntry` GUI datacontext need not exist, and the proven country root there is `ROOT.GetCountry…` (66 uses in `te_journal_entries_l_english.yml`). A key reachable from *both* contexts — typically a `customizable_localization` target, which either root can call — should carry **no** country accessor at all, because no single root is correct for both. (An absolute root is no country accessor in that sense: `GetPlayer` reads the same in a `status_desc` and in a widget, so a shared key may use it, except on a public tab, where another country's panel would show the player's figure: gotcha #45, `WORLD_LOC`.) `loc_root_context_audit` holds this to the keys each context reaches, through `$KEY$`, named keys and `GetCustom`, and gives the path. It flags a `ROOT.`, `SCOPE.` or `THIS.` read in a key a widget reaches, which renders blank, and a `JournalEntry.` or `Country.` read in a key that a `status_desc` or a scripted button's `name` or `desc` reaches. **That second half is a convention, not a known failure** (#319; nobody has seen such a read come out blank, #317's included). For it: none of the 215 keys vanilla's `status_desc` blocks name and none of its 539 scripted-button keys reads `JournalEntry` or `Country` (1.15 snapshot), so `ROOT.GetCountry…` is the proven root there. Against it, for `JournalEntry`: the status line falls back to `<je>_status`, drawn in the same slot (`scripting_best_practices.md` § "A Journal Entry's Description Is `<key>_reason`"), and vanilla reads `JournalEntry` in 22 `_status` keys (`je_princely_states_status` is `Gain independence for [JournalEntry.GetCountry.GetNameNoFormatting].`); `je_tutorial_colonize_state` has a `status_desc` and a `_status` key that reads `JournalEntry.GetTarget`. `Country` has no such support: no vanilla `_status` key reads it. The rule stays because the proven root costs nothing to use; `docs/testing/vanilla-panels-other-jes-playtest.md` row 16 would confirm or drop its `JournalEntry` half. The entry's own frame text is not judged at all: its implicit `<je>_status`, `_goal` and `_reason` keys, its `progress_desc` and a scripted progress bar's `name` and `desc` are drawn with the entry in context, and vanilla reads `JournalEntry` there in 61 keys and in every bar's `JournalEntry.GetCurrentBarProgress(ScriptedProgressBar.Self)`, beside `ROOT` and `SCOPE`. The audit's CLI and CI run also restate the public-tab rule for loc; a reload leaves that to them.

21. **A `scripted_progress_bar` already ships a full per-term breakdown tooltip — reuse it instead of mirroring the formula.** `gui/journal_entry.gui:434/455/477/517` renders every scripted bar with `tooltip = "[ScriptedProgressBar.GetPeriodicProgressBreakdown]"`, which the engine builds from the `desc =` key on each `add` in the bar's `weekly_progress` / `monthly_progress` / `yearly_progress` block. So a bar whose terms all carry a `desc` is *already* explaining itself to the player, and a widget can render the identical string — it cannot drift from the mechanic, because it is the mechanic. A JE widget reaches it the way vanilla does, through the entry's own datamodel:
    ```
    flowcontainer = {
        datamodel = "[JournalEntry.GetScriptedProgressBars]"
        item = {
            textbox = {
                text = "je_x_bar_headline"    # [JournalEntry.GetCurrentBarProgress(ScriptedProgressBar.Self)|%0]
                tooltip = "[ScriptedProgressBar.GetPeriodicProgressBreakdown]"
            }
        }
    }
    ```
    `GetCurrentBarProgress` returns a **normalised 0–1 fraction**, not the bar's own units, so render it as a percentage (`|%0`) rather than trying to scale it — scaling would mean hard-coding the bar's `min_value`/`max_value` in the `.gui`. Keep the whole thing in one self-contained container: this chain is new to the mod (`colonial_empire_widget.gui` is the first user) and **not yet confirmed in-game**, so the fallback should be deleting one block. Note the complement: `scripted_bar_progress` is a trigger with no script-value form, so *script* cannot read the bar as a number — anything numeric the widget or a chart needs has to come from a script value the bar also consumes.

    **A bar that script sets from a variable shows "No progress currently"** until it has `monthly_progress` lines (owner, 2026-12-28). Give it the terms of the change script makes, one leaf value a line, with a last line for what the limits take off, so they add up. For a bar that moves toward a target, the lines are the target's terms and minus the present level. The engine adds the lines to the bar as well, so the entry's weekly pulse must set it back to the variable (not seen in game: `docs/testing/proxy-war-playtest.md`). `te_ins_resistance_bar` and `te_nz_pressure_bar` are the pattern; `test_bar_breakdowns.py` holds them.
22. **A saved scope reaching a scripted GUI's `is_shown` is thinly evidenced — weigh it against the failure direction, and check `is_shown` not `is_valid` before citing precedent.** `saved_scopes` is documented as giving "event targets for in triggers / effects" and `is_shown` is a trigger, but the evidence is one-sided. **Vanilla:** of the two sguis declaring `saved_scopes`, neither `is_shown` reads one. **Strategic Reserve is not evidence either way, and is easy to misread as such:** the rate buttons in `strategic_reserve_widget.gui` really do pass `AddScope('dir', …)` into `IsShown`, but `st_res_adjust_<good>_sgui.is_shown` is only `has_journal_entry` + `st_res_<good>_unlocked_trigger` — the `trigger_if = { limit = { scope:dir = 0 } … }` a few lines below it lives in **`is_valid`**. So st_res proves the call is harmless and that `is_valid` / `Execute` / the tooltips receive the scope; it proves nothing about `is_shown`. Since 2026-10-27 its *policy* handlers do read one there: `st_res_policy_<good>_sgui.is_shown` is false for the op of the policy or preset in force, under `trigger_if = { limit = { exists = scope:op } … }`, so the widget draws that choice in the selected-tab look. That is permissive too (a missing scope draws every choice as a button, the one in force grayed by `is_valid`), so it is one more instance to watch in a play-test, not proof. **One in-repo instance does read it:** `un_chamber_vote_sgui.is_shown` (`common/scripted_guis/un_chamber_sguis.txt`) gates its veto control on `trigger_if = { limit = { exists = scope:op scope:op = 2 } … }`, driven from `un_chamber_widget.gui:232,244,256`, and ships on main. Note that it hedges with `exists = scope:op`, and that its failure direction is **permissive** — if the scope never arrived the limit would simply fail, the `trigger_if` would be skipped, and the veto button would show for every member on every topic. That is a bug you could ship without noticing, so treat it as weak positive evidence rather than proof. **In-game evidence (2026-09-29): the saved scope does reach `is_shown`.** The Cultural Hegemony panel's political-models legend gates each of its 15 rows on `ch_show_sgui.IsShown( …AddScope( 'op', … ) )`, and those ops fail *open*: with no `scope:op` the row shows. The player guide's screenshot (`docs/player_guide/images/cultural_hegemony.png`) lists 5 of the 15, the ones above half a percent, so the op arrived; and the fail-closed `ch_board_is_us_sgui` marks exactly one leaderboard row. The decision rule below still holds: this is one engine behaviour seen once, so a control whose only surface is the widget should still not bet on it where a missing scope would hide it.

    **The engine also runs `is_shown` with no saved scope at all (2026-12-18), so test for the scope before reading it.** Besides the calls the `.gui` makes, something in the engine evaluates a scripted GUI's `is_shown` on the country alone: the log of 2026-12-18 held bursts of exactly one evaluation of each of the grant popup's three Resented by handlers, none with a saved scope, always on the same country. What starts a burst is not known. An unguarded `scope:X` there logs `Undefined event target 'X'` and `Event target link 'scope' returned an unset scope` per read, and a helper with 206 branches made 412 lines an evaluation (8,500 in the eleven minutes the logs kept). Put `exists = scope:X` first in the block (children are read in order and stop at the first false one), or read it as `scope:X ?= { … }`; `is_valid` and `effect` were not run this way. A test inside one branch's `limit` covers that branch only: `ch_we_boycott_sgui` tested in its `trigger_if` and read `scope:op` bare in the two `trigger_else_if`s, which logged 15,000 lines in twelve minutes (#2735). `test_scripted_gui_saved_scopes.py` fails on an `is_shown` that reads a saved scope where no earlier test covers the read.

    **The decision rule is the failure direction, not the odds.** Where a missing scope shows a control too often, using it in `is_shown` is a reasonable risk. Where it would show **nothing** — the on/off pair of a widget whose vanilla button grid is hidden behind `is_ai = yes`, so there is no fallback surface — don't take it: answer "which half of the pair applies?" with a separate, scope-free read-only scripted GUI (`is_shown = { <trigger> }`, `is_valid = { always = no }`, `effect = { }`), and keep the op saved scope for `is_valid` / `Execute` / the tooltips, which are proven. Set the scope-free handler as the row's `datacontext`, wrap each control in a `widget` whose `visible` is `[ScriptedGui.IsShown(…)]` / `[Not(ScriptedGui.IsShown(…))]`, and let the buttons carry their own action-handler `datacontext` inside the blocks; a row instance is still ~10 lines. `gui/journal_entry_widgets/global_warming_widget.gui` plus the `gw_active_<policy>_sgui` family is the worked example.

23. **`EqualTo_CFixedPoint` exists (35 vanilla uses), and it is what lets you stop encoding thresholds in `.gui`.** The comparison family is `EqualTo_`, `NotEqualTo_`, `GreaterThanOrEqualTo_`, `LessThanOrEqualTo_CFixedPoint`. Testing a *band* in the `.gui` (`GreaterThanOrEqualTo_CFixedPoint(Var('iw_duration'), '(CFixedPoint)12')`) copies a balance number out of script; have script write the classification into its own variable at the site that already recomputes the input, then test identity here. The catch is that a newly introduced variable is absent on containers and countries restored from an older save until the next pulse, and a `.gui` read of a missing variable logs "Failed to fetch variable" *every frame* — so gate the lines that use it on an `is_shown`-only scripted GUI that asks script whether it has landed (`covert_ops_phase_ready_sgui` in `covert_operations_widget.gui`). The gate must ask for the variable the line reads, not a sibling the same effect writes: `te_demog_wc_national` writes the country's target under one condition and its Gini under a narrower one, so a Gini read under the target's gate showed 0.00 (a missing variable reads 0, which looks like a real figure); the Gini now has its own `te_demog_gini_ready_sgui`.

24. **A tooltip on a `datamodel` item renders with that item's datacontext and *nothing above it*.** The chart in `te_history_chart.gui` set `datamodel = "[JournalEntry.GetCountry.MakeScope.GetList('te_hist')]"` (`Country.MakeScope` since 2026-11-02, gotcha #45) and gives each item `datacontext = "[Scope.GetScriptContainer]"`. Widget properties on that item still see the whole chain — the datamodel resolved `JournalEntry` a line earlier — but a loc string rendered as the item's `tooltip` gets a **fresh** context set holding only `ScriptContainer`. `JournalEntry` is gone, and the engine says so:

```
New data types does not contain a 'JournalEntry' data context
No context supplied (Use SetDataContext), wanted context of type 'JournalEntry' for 'JournalEntry.GetCountry.MakeScope '
Promote 'SetRoot' returned nullptr, in 'GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).AddScope( ... ).End '
Data error in loc string 'te_hist_tt_markers'
```

    The tooltip section simply does not appear — nothing in the UI says why — while the log takes four lines per bar per frame (**2,239 lines of it in debug.log in two and a half minutes** of hovering, mirrored again in error.log — enough to rotate all six generations of both). This is the harder half of the bug: **the failure is indirect**, because the key named in the `.gui` is innocent. `te_hist_tt_bank_value` mentions no `JournalEntry`; it splices in `te_hist_tt_markers` through `SelectLocalization`, and *that* key holds the bad root. Nine of the eleven history charts were broken this way at once. When auditing for it, follow `$splices$` and `SelectLocalization` transitively, and look for the root anywhere in the expression, not just after the `[` — here it sat four tokens deep inside `GuiScope.SetRoot( ... )`.

    **The fix is to stop needing the context.** `te_history_marker_tooltip` and `ch_history_marker_sgui` (since removed with its chart) are `scope = country` but never read the country root — their whole body is `scope:te_hist_sample = { ... }` — so the root moved to `GetPlayer.MakeScope`, which is a global and needs no context at all (34 other uses in this mod's loc). `test_history_chart_tooltip_context.py` is the regression guard: no loc key reachable from a `bar_tooltip` blockoverride may name a data context the bar does not have.

25. **A temporary scope saved while a script-built list prints survives into the next entry.** In an `ExecuteTooltip` builder that iterates entries, `var:x = { save_temporary_scope_as = x_disp }` on one entry leaves `x_disp` set when the next entry prints, so a line that reads `SCOPE.sState('x_disp')` for an entry *without* `var:x` names the previous entry's state — no error, just the wrong name. Save the scope only when the entry has the variable, and print a line that reads it only from a branch that has checked for it; the plain fallback line must not read it. The UN ledger log (`un_authority_log_reason_on` in `un_authority_display_effects.txt`) is the worked form, and `test_un_ledger_reason_codes.py` checks it; the mission register (`un_chamber_mission_entry`) guards its host and state the same way.

26. **Headings inside a collapsible section, and a section nested in another.** A section that has grown several groups of lines reads better with a heading over each: a `#title` textbox with a `divider_clean` under it, one GUI row per heading, each group its own scripted GUI (gotcha #18 rules out script-built headings). A heading over a group that can be empty carries the group's `visible`, from an `is_shown`-only scripted GUI that reads nothing but the root (gotcha #22). A collapsible section *inside* another goes inside the parent's panel as a smaller `section_header_button` (fontsize medium, ~30 high, narrower) in a `flowcontainer` with `margin_left`; placed between the parent's header and its panel at full width, it reads as the next section. `un_chamber_widget.gui` has all three (`un_chamber_subheader`, `un_chamber_subsection_header` for the archive's "Voting Details").

27. **In one `ExecuteTooltip`, every line printed in a country's scope is gathered under that country's first appearance.** The UN chamber's Missions in the Field printed each mission's contributors with `every_in_list = { variable = un_msn_contributors custom_tooltip_no_bullet = ... }` inside an `ordered_in_global_list` over the missions. Spain served in two missions: the first listed "Spain" three times (an unindented scope header, then both missions' lines, indented) and the second did not list it at all. A save read with the `check_save_history_order.py` decoder showed both contributor lists holding one Spain each, so the data was right and the rendering wrong. Countries that appear once render normally, which is why it looks intermittent. Any builder that iterates entries and prints inside a country scope per entry is exposed, whenever a country can recur across entries: voters across archived resolutions, contributors across missions. Two fixes, both shipped: (a) print from the entry's own scope, never the country's: `ordered_in_list = { variable = X limit = { exists = this } order_by = gdp position = N check_range_bounds = no save_temporary_scope_as = x_disp }`, then a line at the entry's scope that reads `SCOPE.sCountry('x_disp')`, guarded by `any_in_list = { variable = X count >= N+1 exists = this }` (gotcha #25). An iterator block that prints nothing adds no header; the mission register's host line has always entered the host's scope this way. `un_chamber_mission_contributor_at` unrolls eight positions. (b) Give each entry its own GUI row, with its own `ExecuteTooltip` and the entry's number passed as `op`. The archive's Voting Details does this, one row per resolution through `un_chamber_history_details_row_sgui`. Use (b) when the list per entry is long, such as a ballot. Gotcha #18's "both headers on top, one undivided list below" may be the same mechanism seen from the other side. `test_un_chamber_mission_slots.py` fails if the mission entry goes back to printing inside the contributor's scope.

28. **Vanilla draws a treaty article's input widgets by article *type name*, so a new article with an input can open an empty Add dialog.** `article_input_fixed_bottom` in `right_click_menu.gui` shows the quantity slider only for `HasType('money_transfer')` / `'bankroll'`, and the goods-and-amount one only for `goods_transfer`. `nuclear_arms_limitation` (`required_inputs = { quantity }`) therefore opened a dialog with its title, two dividers and a greyed Add button, and the engine logged nothing. `ArticleDraft.RequiresInput('<input>')` / `Article.RequiresInput('<input>')` accept any key from `required_inputs`, including `company` and `quantity`, which vanilla's GUI never tests. Give each new input shape a generic branch in all three places: the Add dialog (`article_input_items` for a list, `article_input_fixed_bottom` for the selected value), the draft row (`article_draft` in `treaty_draft_panel.gui`) and the signed row (`article` in `treaty_panel.gui`). The `### COMPANY (GENERIC)` and `### QUANTITY (GENERIC - NOT MONEY OR GOODS)` blocks are the worked examples. A quantity field's prompt and unit can't be keyed on the article from the GUI (`ArticleType` and `ArticleDraft` expose no key to `Concatenate`), so they are chosen in loc: the widgets show `TE_ARTICLE_QUANTITY_PROMPT`, `_UNIT` and `_UNIT_SIGNED`, each a `SelectLocalization` chain over `HasType`, and a new quantity article adds a link to each chain and its own two keys, no GUI change (2026-12-19, #544; `test_treaty_article_input_widgets.py` holds every quantity article to the chains). A list is where an input can crash the game: `ArticleDraft.GetValidBuildingTypes` lists the draft's company's building types, and read with no company it logs `Assertion failed: This data is likely not a container` in `debug.log` and the game dies with an access violation in `pdx_gui_data_model.h`. Cede Colony's first picker read it that way (`datamodel` and `IsDataModelEmpty`) and crashed the game from a war goal and from the treaty designer alike (2026-10-30); the build without the read opened in the treaty designer without a crash the same day. Vanilla reads it only under `datacontext = "[ArticleDraft.GetCompany]"` with `Company.IsValid` in `visible`, for `acquire_monopoly_for_company`. So an article with a `building_type` input and no company needs a picker of its own: Cede Colony's (`### BUILDING TYPE (CEDE COLONY, TE)`) is a fixed list generated by `gen_solar_sites.py`, one `GetBuildingType('<type>')` tile per world, shown while the ceding country holds it (`ArticleDraft.GetFirstOrSource` in a treaty, right in game on 2026-10-30; `WarGoalDraft.GetTarget` in a war goal, not yet seen: `docs/testing/solar-colonies-playtest.md`). A mutual row spans both columns, and its short-desc textbox (290 in the draft, 310 signed) already fills it next to the two influence costs, so narrow it for the input case rather than appending a widget. Also hide `available_options_number` on the article-type button, which otherwise counts options for an input that has none. `test_treaty_article_input_widgets.py` fails when an input of a mod article has no branch in one of the three places, on a `GetValidBuildingTypes` read whose widget has no company, and on a `building_type` article with no company and no picker of its own.

29. **`GetPlayerJournalEntry('<key>')` gives any panel a journal entry's data.** It is a global promote returning `JournalEntry`; `Country.GetJournalEntry(<key>)` is the country form, which did not work in game (gotcha #35). Vanilla uses it with a literal key: `states_panel.gui:1059` sets `datacontext = "[GetPlayerJournalEntry('je_meiji_restoration')]"` on a button in the state view. It is a promote **only**, with no function form, and a const one, so it can't name the entry inside a callback at all. Set it as the widget's `datacontext` and pass `JournalEntry.AccessSelf`: `datacontext = "[GetPlayerJournalEntry('<key>')]"` with `onclick = "[InformationPanelBar.OpenJournalEntryPanel(JournalEntry.AccessSelf)]"`, vanilla's own form (`states_panel.gui:1062`, `journal.gui:941`). Both inline forms fail at load and the engine drops that `onclick` (the map test strip, 2026-11-05): passed bare, it logs `Could not find data system function 'GetPlayerJournalEntry'` and `failed reading callback`; ended with `.AccessSelf`, `Invalid promote 'GetPlayerJournalEntry'(0) for '…AccessSelf', requires non const promote` and `failed reading callback`, both in `error.log`. `AccessPlayerJournalEntry('<key>').AccessSelf`, the non-const promote, is untested. Names the dump lists as both a global function and a global promote (`GetPlayer`, `GetBuildingType`, `GetDecreeType`) can go bare. `check_gui_lint.py` errors on a promote-only call passed bare and on a const `Get…` promote ended with `Access…`, and `test_check_gui_lint.py` scans every mod `.gui` for both. `OpenJournalEntryPanel` toggles: on the page already open it closes it, so a button that reopens the page (the Map Room's picks, to repaint its map) calls `InformationPanelBar.ClosePanel` first, then `OpenJournalEntryPanelDontToggle` (in the dump, unused in vanilla; if the close hadn't landed, a toggling open would close the page for good). An inactive entry's page opens the same way (2026-11-05). To run those a beat after the click, give the button a `state` with a `duration` and the `on_finish` lines, and trigger it from the `onclick` with `PdxGuiWidget.TriggerAnimation('<state>')` (`te_jmap_pick_button`; several `on_finish` lines run in order, vanilla's `ingame_hud.gui:318`). A panel's root takes a bound `alpha` too (the see-through journal page, `journal_entry.gui`; untested in game), but alpha doesn't let clicks through.
    - **What works under it.** Every `JournalEntry.*` expression a JE widget uses, and the widget's loc. That includes `GetScriptedButtons` (drawn with vanilla's `scripted_journal_entry_button` type, `journal_entry.gui:990`), `GetScriptedProgressBars` and `IsActive`.
      The exception is a loc string shown as the `tooltip` of a `datamodel` item. It gets a fresh context without `JournalEntry` (gotcha #24), in a window just as in the journal.
    - **Gate it.** Vanilla shows that block only after a scripted GUI's `is_shown` passes `owner ?= { has_journal_entry = je_meiji_restoration }` (`journal_entry_sguis.txt:110`). Do the same, and put the datacontext on a child of the gated widget.
    - **Confirmed in game (2026-09-28)** for an active entry: the Budget panel's Banking tab (`gui/budget_panel.gui`) draws the banking entry's three panels this way.
    - **Found for a contextless entry nobody is involved in** (the Map Room, 2026-11-05). **Untested:** what it returns for an entry the player lacks or holds inactive (`docs/testing/journal-map-modes-playtest.md` check 7).

    `docs/systems/system_panels_feasibility.md` § 3.2 uses this to show the journal widgets in a standalone window.

30. **A vanilla type can be redefined from a differently named file instead of replacing the whole file.** The Community Mod Framework (Workshop `3385002128`) redefines 29 vanilla types this way. Examples: `type information_panel_bar` inside `types com_sidebar_overwrite { … }` in `com_gui_sidebar.gui`, `type society_panel` in `com_gui_society_panel.gui`, `type journal_entry_panel` in `com_gui_journal_entry.gui`. CMF names these files `00_…` / `com_…`.
    - **Why use it.** One type replaced instead of a 2,000-line file means less to merge each patch.
    - **The mod's definition wins over vanilla's.** Seen in game on 2026-10-18: the Nation tab's `00_te_country_panel_information.gui` redefines the Information tab, which then showed its modifier list filtered (`docs/testing/nation-tab-playtest.md`, check 1; the list has since moved to the Nation tab, #1372). `00_te_law_effects.gui` relies on it too. Which of two *mods'* definitions wins is not seen in game; the next point says what the log shows.
    - **The first definition read wins, for templates as for types, and `gui.log` names the one dropped.** The engine keeps the first definition of a name it reads and logs each later one (`pdx_gui_factory.cpp`): `gui/country_panel.gui:379 - Type 'country_panel_information_content' already registered at 'gui/00_te_country_panel_information.gui:19'`, and from another mod, `gui/graph_tooltips.gui:1 - Template 'GDP_tooltip_with_graph' already registered at 'gui/00_GDPPP_graph_tooltips.gui:1'` (the owner's `gui.log`, read 2026-11-02). In every such line so far the earlier file is a mod's `00_` file, so what the log shows is that a `00_` mod file is read before vanilla's. That fits plain file-name order across vanilla and the mods, and also the mods' files first, then name order; which holds for a mod file that sorts after vanilla's, and between two mods, is untested. So a redefinition goes in a `00_` file, which wins under both. `00_te_fullscreen_hide.gui` redefines vanilla's three HUD visibility templates (`block_windows.gui`) this way, so the Timeline Extended window's Full Screen hides the outliner and the "Paused" button as vanilla's full screens do; read `gui.log` for its three lines after a launch. Don't read a missing line as a lost redefinition: on 1.15.2 (2026-11-30) `gui.log` held no "already registered" line at all for `00_te_alert_clicks.gui`'s `alert_icon`, which plainly won in game, so the proof is the behavior.
    - **Compatibility, either way.** CMF redefines 11 types that this mod customizes through its full-file replacements: `journal_entry_panel`, `mobilization_widget`, the production-method and building-details items, and the state-buildings content. With CMF enabled, one side's changes to each are dropped, with only the `gui.log` line above to say so. CMF also redefines those three templates (`00_com_fullscreen_hide.gui`, adding its own `com_fullscreen` key). If file names decide between two mods, its file sorts first, and with CMF the window's Full Screen keeps the HUD; the mod's copies OR in `com_fullscreen` too, so CMF's full screens hide it whichever wins. `GET /external-mod-overlap?path=<mod root>` lists every such name for a given mod (`gui_type_collisions`, #1184): a `type`, `template`, `layer` or `texticon` both define in different files.
    - **To add lines after a vanilla tooltip type's content, redefine the type; its use sites can't.** A tooltip type (`RegularTooltip_X = RegularTooltip { blockoverride "tooltip_content_after" { ... } }`) has used its one content block, and `TooltipWidgetType` leaves a use site only `tooltip_content_before` (above the tooltip's own header) and `instruction_text` (one textbox's properties: no gates per line, no widgets), and GUI types take no `INJECT`. So the Enact button's firms summary (play-test notes U6) redefines `RegularTooltip_LawEnactment` whole in `00_te_law_effects.gui`, generated from the vanilla fixture so that only its `### MOD:` block differs (`gen_law_effects_gui.py`). `check_gui_lint.py` warns on the copied vanilla lines ("unproven data method") until a copy is on `main`: they are vanilla's own and need no change.

    The type list and a test plan are in `docs/systems/system_panels_feasibility.md` § 7.3–7.4 and § 8.

31. **A vanilla panel takes a tab name it does not define.** `gui/budget_panel.gui` adds a fourth Budget tab with `InformationPanel.SelectTab('te_banking')` and gates its content on `IsTabSelected('te_banking')`; it selects and stays selected (confirmed in game 2026-09-28).
    - **Slots.** Vanilla's `tab_buttons` type (`shared/tab_bars.gui`) has five, and slots four and five are `visible = no` until a `*_button_visibility` / `*_button_visibility_checked` blockoverride says otherwise. Both halves of a slot need the tab test *and* any gate of your own. For a panel whose five are full (Diplomacy), `gui/te_system_tab_widgets.gui` has `te_tab_buttons_six`: vanilla's type copied with a `sixth_button*` slot, which has no hotkey because the input profile defines `tab_1` to `tab_5` only.
    - **The sidebar cycle skips it.** The sidebar opens Budget with `OpenPanelCycleTabs('budget', 'default|states|assets')` (`information_panel_bar.gui`), so pressing Budget never lands on the new tab, and pressing it on Assets closes the panel as in vanilla. Adding the tab to the cycle means replacing that file.
    - **Greying a tab.** `tab_button` is a plain `button` that carries `using = disabled_stripes`, so an `enabled = "[…]"` placed in the `*_button_click` blockoverride greys it; its tooltip still shows. The Banking tab does this until the entry activates, except for a country with a monetary stance, which gets it enabled with a read-only readout (`te_budget_banking_readout_sgui`, #805). Not yet seen in game. An `OR` in the unlock trigger printed as a bare "All of these:" with nothing under it (the UN tab, 2026-09-29): wrap the `OR` in one `custom_tooltip` whose line names every way in (`un_entry_unlocked`). `IsValidTooltip` renders nothing when `is_valid` passes, so a tab greyed with every unlock condition met (its entry had run its course) read "It opens once:" over nothing (the window's Colonial Empire tab, play-test 2026-09-30). Every tab tooltip therefore asks the unlock gate's `IsValid` first and then says so (`te_system_tab_met_tt`, and the Market and window tabs' own keys).
    - **The Military panel (the Nuclear and Covert tabs, 2026-09-30; not yet seen in game).** `panel_military.gui` fills three of `tab_buttons`' five slots (Army, Mobilization, Navy), so the fourth is free and no six-slot copy is needed. Its `scrollarea_content` is one `flowcontainer` holding each tab's block, and the new block goes in it after Mobilization's. The window's datacontext is `PanelMilitary.AccessCountry`, so a bare `Country` there means the panel's country; gate on `GetPlayer`, as every tab does. `fixed_bottom` is gated per vanilla tab, so a new tab gets no footer without any edit. The Covert tab takes the fifth slot, so five tabs still needed no six-slot copy; the Air War tab (2026-12-29) is the sixth, so the strip is now `te_tab_buttons_six`, and a slot is 87.3 wide when all six show. **System tabs carry no icon** (`gui_style_guide.md` rule 9), as vanilla's don't. Two things to know if a tab strip ever needs one: vanilla's fifth slot draws `fourth_button_icon` on its selected half (the slip `te_tab_buttons_six` keeps) and has no `fifth_button_icon` there, so an icon in slot 4's icon block also shows on a selected fifth tab; and the `*_button_name` blocks are drawn in both halves of their own slot and nowhere else. With five tabs each slot is 104.8 wide in 540 ((540 − 2 × 3 margin − 2 × 5 dividers) / 5). Vanilla's `tab_text_properties` centres the name with a 10 margin each side, shrinks it down to `fontsize_min = 12`, then elides it. The tab font is the default EB Garamond 17 (bold on the selected half): "Nuclear" is 52.5 wide (bold 56.1), "Covert" 44.9 (48.8) and vanilla's "Mobilization" 84.7 (91.9), so all five fit the 84.8 and only the selected Mobilization shrinks a little. An entry's goal bar (`progressbar = yes`) is in no composer, so the tab draws it with `te_je_goal_bar` (`te_system_tab_widgets.gui`).
    - **The Market panel (the Climate and Reserve tabs, 2026-09-30; not yet seen in game).** Vanilla fills four of `tab_buttons`' five slots (Goods, Trade, Food Security, Members), so two more tabs need `te_tab_buttons_six`, as Diplomacy does; the type name is the only vanilla line changed. The window's datacontext is `MarketPanel.GetMarket`, and the panel also opens markets that are not the player's, so a tab that belongs to the player's own market tests `MarketPanel.GetMarket.IsSame( GetPlayer.GetCapital.GetMarket )`, vanilla's own test (`budget_panel.gui`'s tariff buttons), which holds for a market the player leads or joined. Keep that test off the tab's selected half: if the panel opens another market with the tab still selected, the selected half marks it and the content shows a note instead of an empty body under no tab. The sidebar opens the player's market with `OpenMarketPanelCycleTabs(AccessPlayer.AccessFirstMarket.Self, 'market', 'default|world_market_trade|food_security|states')`, so, as with Budget, pressing Market never lands on a mod tab; `OpenMarketPanelTab( <market>, '<tab>' )` (vanilla, `states_panel.gui`) opens one directly. `scrollarea_content` is a `container` of overlapping tab blocks, and `fixed_bottom` (the World Market button) is not gated per tab, so it shows under a new tab too. The tabs carry no icon, as vanilla's tabs have none (the owner, 2026-09-30). Each tab's tooltip has three branches: its own while the entry runs; `te_system_tab_met_tt` (the line every system tab shares) when the unlock gate's `IsValid` passes but the entry is not running (`IsValidTooltip` prints nothing for a passing test, so the locked tooltip's "It opens once:" would stand over an empty list, as the Colonial Empire tab showed after its entry completed); otherwise the locked line and the checklist. **Another market's data.** The Climate tab shows another market's emissions and policies from that market's leader as a `Country` datacontext, `MarketPanel.GetMarket.GetOwner`, not from the leader's journal entry, which did not work in game (gotcha #35). The parts sit under a gate whose scripted GUI takes the leader as its root (`GuiScope.SetRoot( MarketPanel.GetMarket.GetOwner.MakeScope )`). To keep a shared type's controls from acting on another country, test `Country.IsLocalPlayer` (vanilla uses it in GUI and loc): the type's `Country` is the entry's own country in the journal, so there it is always true and the journal is unchanged. Vanilla's own "Food Security" is over the width budget at six slots (143 against 87), as Diplomacy's "Nation Formation" already is at vanilla's five (176 against 105); the label is unchanged, and its full name is on its hover. `tab_text_properties` (`multiline = yes`, `fontsize_min = 12`, then `elide = right`) wraps such a name and shrinks it, so a strip full of two-word names needs no second strip: the Timeline Extended window's five tabs share one since 2026-10-17 (owner).

32. **A hover can sit on a word inside a scripted GUI's `ExecuteTooltip` text.** Write `#tooltippable;tooltip:<key> Word#!` in the loc line the scripted GUI prints; the word is underlined and hovering it shows `<key>`. When `<key>` reads data (`[GetStaticModifier('<name>').GetDesc]` and the like), use the tagged form vanilla uses, `#tooltippable;tooltip:[GetPlayer.GetTooltipTag],<key> Word#!`. Both confirmed in game 2026-09-29 (PR #567): the plain form on the UN proposal rows' "None", and the tagged form on Our Obligations' conventions, whose hover lists the modifier's name and effects. `GetDesc` shows the definition's values, so a modifier applied with a `multiplier` needs the scaling said in the tooltip. `organize_loc.py` counts a key named after `tooltip:` as used only if the key is plain `\w+` (no dots). What to use it for: `gui_style_guide.md`, "Hover recipes".

33. **The bars-on-top marker hides the goal bar as well as the scripted bars.** An entry that mounts `te_je_bars_on_top_marker` (`custom_widget_container_7`) drops two blocks of the mod's `gui/journal_entry.gui`: the `GetScriptedProgressBars` block, and vanilla's goal bar (the one `progressbar = yes` draws, `visible = "[And(JournalEntry.HasProgressBar, JournalEntry.IsActive)]"` in vanilla). The marker at first hid only the scripted bars, so an overview that also showed the goal's progress showed it twice: Global Warming's temperature and every Space Race milestone did in the style-guide pass (PRs #575, #580). An entry that mounts the marker must therefore draw both itself. The journal list's own bar comes from another file and still shows, so keep `progressbar = yes`.
34. **The top bar is laid out by its declared `size`, not by its content, so anything added to it must widen that `size` too.** In vanilla's `ingame_hud.gui` the bar sits in an `hbox` beside the alerts (`topfrontend`) and the time controls: roughly `hbox { vbox { topbar } topfrontend timemanip }`. The hbox places the alerts at the `topbar` widget's declared `size = { 705 80 }`. The bar's content grows past that without moving them, because its flowcontainer resizes only the inner widget, and the wood background with it. #588 added three Banking icons after MONEY and left the size alone, and in game the alerts (the round "9 !" and the hand over chess pieces) sat on two of them. The fix widens the size line to the widest bar, with supply ships: 130 + 5 × 100 + 5 × 12 + 40 (the one Banking icon that stayed) + 35 = 765. `test_topbar_banking.py` recomputes that sum from the markup. The lock toggle is anchored to the declared size's bottom-right corner (`position = { -25 -9 }`, y 47–71), so a wider size also moves it, and it must clear whatever the bar gained; on the bottom row it sits under the top-row icon. The declared height is the same 80 however tall the content is, so keep the content no taller: the primary row ends at y 74, where the locked secondary row does. No `ingame_hud.gui` override is needed.
35. **Another country's journal entry is out of reach in GUI; read its data through a `Country` datacontext.** `Country.GetJournalEntry( Arg0 )` is documented as a promote to `JournalEntry` (1.14 data types), but neither way to it worked in game (the Market panel's Climate tab on another market, play-tests 2026-09-30). `MarketPanel.GetMarket.GetOwner.GetJournalEntry('je_global_warming')` logged `Invalid promote 'GetOwner'(1) for '...', requires non const promote` and `failed reading property` in `error.log` at load, and the game crashed when the panel switched to another market: `GetJournalEntry` wants a non-const country, and `Market.GetOwner` gives a const one. `Market.AccessMarketCapital.AccessOwner.GetJournalEntry(...)`, a non-const chain, loads cleanly and logs nothing in `error.log` or `debug.log`, but in game it still did not give the other country's entry: every widget under it silently kept its parent's `JournalEntry`, the player's own, so the Chinese Imperial Market's tab showed Byzantium's figures, while the header in the same panel (`Market.GetNameNoFormatting`) named the right market and a gate on the leader (`has_journal_entry`) passed. The likely reading is that `Country.GetJournalEntry` returns nothing usable for an AI country and the widget falls back without a word. What works is the country itself as the datacontext, `datacontext = "[MarketPanel.GetMarket.GetOwner]"` (the trade-partner rows' `Scope.GetMarket.GetOwner` is the same form): read-only access (`Country.MakeScope.ScriptValue`, `Country.GetCustom`, `Country.GetName`, `Country.IsLocalPlayer`, a scripted GUI rooted on `Country.MakeScope`) works on a const country. So a type shared with the journal reads `Country` in the parts that may show someone else, with a block whose default is `datacontext = "[JournalEntry.GetCountry]"` (the Global Warming overview's market cells and its Mitigation Policies, block `gw_market_country`). `GetPlayerJournalEntry` (gotcha #29) is unaffected. `check_gui_lint.py` errors on any `.GetJournalEntry(`; after the first launch with a new chain, read `error.log` for `requires non const promote`.
36. **A plain `widget` or `icon` takes no margins: `margin`, `margin_left`/`_right`/`_top`/`_bottom` belong to containers.** Flowcontainers, hboxes, vboxes and textboxes handle them; on a `widget` or `icon` the engine writes `<file>:<line> - Property 'margin_right'(815) not handled` and then `Error setting properties for '' (widget)` to `gui.log` (and `error.log`) when the widget is first built, and the offline lint used to pass it because `margin_right` is a known property elsewhere. #633's world-history chart carried one on the widget wrapping its bar layouts (`cultural_hegemony_widget.gui:2412`). Removing it cleared the error but did not bring the bars back, which was a separate fault (gotcha #37), so whether the engine still builds a widget after this error is not known. Inset with position instead, as vanilla does about 140 times: `parentanchor = right|vcenter` plus `position = { -8 0 }`. Vanilla's own `right_click_menu.gui` has the same mistake (`margin_top`/`margin_left` on the Unassigned header widget). `check_gui_lint.py` errors on a margin directly inside `widget = {` / `icon = {` (or a type declared `= widget {`), and only warns when the line is already on `--base`.
37. **Don't put a chart's plot blocks in a type derived from `te_history_plot`; override them on the `te_history_chart` instance.** #633's world-history chart defined `type ch_model_history_plot = te_history_plot { blockoverride "sample_datamodel" { … } blockoverride "bar_body" { … } … }` and placed three instances inside the chart's `blockoverride "plot_layouts"`. It drew no bars and no tooltips, and the engine logged nothing. A diagnostic build (2026-10-02) split the chain. `GetDataModelSize` on the datamodel gave 13, plain items from the same list printed their years, and bare bars with the same `ScriptContainer` reads and tooltip drew and hovered. The derived type, placed on its own outside any chart, drew nothing. Moving the same blocks onto the `te_history_chart` instance, with plain `te_history_plot` layouts in `plot_layouts` that set only `visible` and `bar_size`, drew every bar. That is how every other history chart is built. Why the engine ignores the derived type is not known: types with type-level blockoverrides are common in vanilla, and so is deriving from a type in a later file. `test_cultural_hegemony_history.py` fails on any `type … = te_history_plot`. The same build showed that `GetGlobalVariable('<x>').GetList('<list>')` works as a datamodel (13 items from a list held by a parentless script container), so a list kept once on a global container needs no per-country copy.
38. **A row of PM groups must scroll sideways: the mod's buildings have more groups than vanilla's rows hold.** Vanilla's buildings carry at most four visible PM groups, and its rows are laid out for that. The building browser's type rows and the construction panel use a `fixedgridbox`, and the goods-by-state cards use a plain `flowcontainer` 270 wide. With the mod, 27 buildings carry five to seven, counting neither maintenance group, which the panels hide: seven for most mines, six for coal mines, five for steel mills. In the Buildings panel the coal mine's fifth and sixth groups were drawn under its nationalize and privatize buttons. Every strip is now a horizontal `flowcontainer` in the `scrollwidget` of a `scrollarea` with `maximumsize = { 208 -1 }` (four 50-wide cells and their spacing), `autoresizescrollarea = yes`, `scrollbarpolicy_horizontal = as_needed` and both scrollbars defined. That is the form `condensed_building_information_pms` (`building_details_panel.gui`) has used, with a scrollbar seen in game. The goods cards cap at 270, five cells. A `flowcontainer` also drops the hidden maintenance groups, where a `fixedgridbox` keeps an empty cell for each (gotcha #3). The type rows had such a wrapper until the 1.13 re-merge dropped it from `production_methods.gui` ([merge note](#gui-3-way-merge-across-vanilla-patches)); when a patch is merged in, keep it. A `flowcontainer` strip is not skipped off screen as vanilla's grid is, so in a long list each row's top sits in a one-item `fixedgridbox` (gotcha #54). `test_pm_group_strips.py` fails if a `ProductionMethodGroups` datamodel sits anywhere else.

39. **Brace-vector components cannot contain unquoted GUI expressions.** Budget Breakdown (#708) used `size = { 480 [FixedPointToInt(...)] }` and similar `position` bindings. The engine tokenized the expression as extra vector components, logged `Index out of bounds for gui percent value`, gave the list no height and stacked its rows at the same position. Use literal vectors or supported quoted whole-vector getters. To sort script-derived rows, use ordinary flow slots with rank-based visibility: layout computes their sizes and positions. `check_gui_lint.py` now rejects unquoted bindings inside size/position vectors.

40. **A timed modifier can be kept out of a list by its name, never by its icon.** `TimedModifier` has no `GetKey` (1.14 data types: `GetName`, `GetDesc`, `GetOneLineDesc`, `GetTooltip` and `GetTooltipTag` return `CString`; `GetIcon` and the dates return unregistered types). `EqualTo_string(TimedModifier.GetIcon, '<path>')` fails at runtime with `FetchData failed` on every frame the row is drawn. #872 used it in both of `gui/states_panel.gui`'s modifier rows and logged 13,690 lines in minutes (2026-10-10); the condensed view's copy had failed unseen since df848da7, because that view is a debug-mode toggle. Compare the name instead, against the modifier's own loc key rendered in the current language: `EqualTo_string(TimedModifier.GetName, Localize('<modifier key>'))` (`EqualTo_string` takes two `CString`s; the global `Localize` returns one), joined by two-argument `Or`. The mod's bookkeeping state modifiers carry its one invisible modifier icon, `gfx/interface/icons/timed_modifier_icons/modifier_system.dds`, and both rows hide them by name: `visible` on the item, with `ignoreinvisible = yes` on the full view's `flowcontainer` (an `overlappingitembox` hides an item on `visible` alone). The condensed view's box fades out when a state carries only those: a fade on `IsDataModelEmpty` would count them, so it compares `GetDataModelSize` with `gui_state_hidden_modifier_count`, a script value counting them by `has_modifier`. To hide a state modifier, give it `modifier_system.dds`, add its key to both rows' name filter and one count term; `test_hidden_state_modifiers.py` fails until you do, and on any icon comparison. The breakdown tooltips still name it. A modifier that a card in the state panel already shows is hidden the same way but keeps its own icon. The Grand Monument card's `gm_local_*` modifiers are hidden like this, and the test picks them out by the name prefixes in `SHOWN_ON_A_CARD_PREFIXES`; the Dynastic Wealth tile's six `inh_` state modifiers by name, in `SHOWN_ON_A_CARD_NAMES`. Hide a modifier from the rows only where its card shows whenever the modifier is there, whatever the game rules: the plan put the six in the Demographics subtab, which is gone while that rule is off, so the tile's gate counts them instead (`gui_state_wealth_modifier_count`). A card's own list is the same datamodel with `visible = "[Or(...)]"` on the item, the names it shows. The Demographics subtab's Modifiers section (`te_state_demog_modifiers`) is a second card, for the nine census modifiers in `SHOWN_ON_THE_DEMOGRAPHICS_TAB_NAMES`: that one is safe, because they exist under Full only, which runs the census and so the subtab (`gui_state_demog_modifier_count` gates its "none" line). The one edge is the pulse after the rule leaves Full for Disabled, which takes them off. The actors' state modifiers are hidden the same way (2026-12-11): an organization's local by the `te_pa_local_` prefix and the regional blocs' by name, in `SHOWN_ON_THE_RB_TILE_NAMES`, which the Regional Bloc tile (`te_state_rb_tile`) lists. **A family of one modifier a type is matched by the one name the state's type variable picks, not by every name.** The firms' holdings the Private Actors state card lists are a modifier a firm type each, 325 a family, far too many to test a row at a time, but a state carries at most one of a family a slot, and the type it carries is a state variable (`te_pa_st_found_type` …). The generator writes an alias of each type's name, `te_pa_mn_<family>_<N>: "$<modifier key>$"` (and `_0` for none), a script value reads the variable or 0, and the row's term is `EqualTo_string(TimedModifier.GetName, Localize(Concatenate('te_pa_mn_found_', ToString_int32(FixedPointToInt(State.MakeScope.ScriptValue('te_pa_gui_st_found_t'))))))`: seven terms in place of some 2,000 names (`STATE_CARD_SLOTS` in `gen_private_actors.py`). `ToString_int32` is a global function of the 1.15 data types, unseen in game as of this writing (`private-actors-playtest.md` items 1141 to 1146); if it fails, the holdings only stay among the icons. **A name filter costs rows × names every frame (gotcha #42), so keep a long one off a panel that is always drawn, and gate it by group where it stays.** The country panel's Information tab compared each of New York's 45 rows with 260 names, about 11,700 lookups a frame, and lagged (owner, 2026-11-03, PR #1372). The list left that tab: it now says how many modifiers the country has, `GetDataModelSize(Country.GetTimedModifiers)` with no filter, beside a goto to the Nation tab, whose All Modifiers section (`te_nation_all_panel`) draws vanilla's row unfiltered, collapsed by default on the `GetVariableSystem` flag `te_nation_all_open` with its rows inside the panel the flag shows, so a closed section evaluates none of them. Where These Come From's lists still filter by name, gated: `gen_nation_tab.py` puts their names in groups of one system's modifiers (`SOURCE_GROUPS`; names that read the same in English must share a group, since the filter compares text and a count compares keys), a monthly pulse and the game start store on every country how many of each group it holds (`te_nation_src_<group>`, then a sentinel `te_nation_src_set_<hash of the group set>`), and a list tests a group's names only behind `And( <its flag> > 0, … )`. The flags are read bare: each list sits in a container shown on its count, every count is 0 until the sentinel is set, and a widget in a hidden container isn't evaluated, so a country the pulse hasn't reached reads no unset variable. The counts read the same flags, so a list and its count agree (a modifier added mid-month in a group whose flag is off is missing from both until the country's next pass). Whether `And` stops at a false first argument is seen in one case only, so the saving is likely, not proven; the log safety doesn't rest on it.

41. **Another country's pacts and treaties show to every player in one file, `country_panel.gui`, and no script field hides them.** Researched 2026-10-16 for covert agreements (spec `docs/superpowers/archive/specs/2026-10-16-covert-counterintel-backlash-design.md` § D). `diplomatic_action.md` and `treaty_articles.md` document no visibility field: `should_notify_third_parties = no` mutes only the third-party notification feed, `show_in_outliner` and `show_in_lens` act on the owner's own outliner and lens, and an article's `visible` trigger only decides who may put it in a treaty. The country panel lists any country's pacts (`diplomatic_pact_container` → `diplomatic_pact_type_item` → `diplomatic_pact_item`) and treaties (`treaties_country_list`, `treaty_country_dropdown`, `compact_treaty_item`, `article_icon_all_items`) with no party filter; the outliner, map markers and diplomatic overview already show only the player's own. Hiding a pact type from non-parties means overriding that file (or redefining its seven types, gotcha #30), with `DiplomaticPact.IsFirstCountry`/`IsSecondCountry`, `Treaty.Binds`, `GetPlayer` and `Article.HasType`, and hiding the type header row too. It hides nothing from the AI or from script (`has_diplomatic_pact`, `any_treaty` read any pact), nor the article's infamy or its modifiers in breakdown tooltips. The target of an action is still notified by name through `<action>_action_notification_desc`; whether a covert operation's launch toast reaches its target in game is unverified (`docs/testing/covert-counterintel-playtest.md`).

42. **A tooltip or panel rebuilds its text every frame it shows, so a costly data function costs every frame, and the script profiler can't see it.** Hovering a taxation law held a late game near 4 fps (238 frames in 56.5 s) while the profiler put a few milliseconds of script in each frame. `LawType.GetEffectDesc` for a taxation law prices the country's taxes at each of the five tax levels, and vanilla's law tooltip calls it three times a frame (two `visible` checks and the text). Two engine facts make the cure cheap, both seen in game on 2026-10-18 with a test copy of `custom_tooltip.gui` in the deploy folder:
    - **A widget inside an invisible container is not evaluated.** Wrapping vanilla's two widgets in `flowcontainer = { visible = "[Not(...)]" … }` stopped the cost for the laws it hid. `And( cheap, costly )` seems to work as well: `And` looks to skip its second argument when the first is false. That rests on one case, an observer session on 2026-10-25. `te_state_panel_widgets.gui`'s monument card evaluated two `visible`s under one ancestor every frame. The Carry It Off button's ungated `gm_tr_take_sgui` logged 9,591 null-country lines. The goto widget's `And(ObjectsEqual(State.GetOwner, GetPlayer.Self), …te_window_grand_monuments_tab_sgui…IsShown(…))` logged none, and no `FetchData failed` either. The container is still the proven form.
    - **A nested tooltip's text is built only while it is hovered.** A line written `#tooltippable #tooltip:[Law.GetTooltipTag],<key> <label>#!#!`, whose `<key>` holds the costly call, was fast until the player hovered it.
    - **1.15 added a comparison view to the selected law** (`politics_panel_change_law.gui`'s `selected_or_enacting_law_content`): an All effects / Comparative effects toggle whose `visible` builds `GetEffectDesc` a fourth time each frame, and `GetDeltaEffectDesc`, three calls more, which for a taxation law prices the taxes at the current level (`DATA_LAW_DELTA_TAX_EFFECTS`). `gen_law_effects_gui.py` puts the toggle and the comparison in the hidden container too, and a taxation law gets a copy of the toggle gated on the law group alone and a hover line for each view (`te_law_tax_effects`, `te_law_tax_delta_effects`). The other three types kept 1.14's three calls.
    - **A picture picked by one icon per code costs icons × rows, every frame.** Grand Monuments' `gm_picture` was 238 icons, each `visible` on `EqualTo_CFixedPoint( State.MakeScope.ScriptValue('gm_disp_picture_code'), N )`, so 27 monument rows asked that one-line value 6,400 times a frame and 24 trophy rows asked theirs 9,500 times: the profiler's two largest roots, about 1.6 s of 14.7 s, in a tab drawing 10 to 16 frames a second (`late_game_performance.md`, "The Grand Monuments tab"). Put the icons in group widgets by code range, each shown on its range, so a row tests a dozen ranges and then only its own group's icons; read the stored variable (`Var('x').GetValue`), not a script value; and guard those reads with one wrapper on the display value, since an unset variable may not be read. The same goes for any value several icons or lines of a row each ask: save it once inside the value (`save_temporary_value_as`, which the budget's generated values compare in their limits; `gm_disp_frame_tier`), or nest the widgets so each step asks once.
    - **A list over `Country.GetTimedModifiers` costs per item, however short its filter.** The Nation tab's six score-row lists filter by one to four names each, and over the United States' 61 timed modifiers in 1992 they cost about 3 ms a frame with the tab open (paused, vsync off: 13.9 ms with them, 10.9 with the list type emptied; `docs/audits/late_game_performance.md`, "The USA of 1992"). A count gate pays only where the country holds none of the names; five of the six held one.
    - **A list's items cost whether they show or not, so give a datamodel only the items it can show.** Each item builds its widget and evaluates its datacontext and `visible`, so hiding an item on `visible` saves only what is below it. The history charts read the whole store, up to 240 months, and cut the range per item, and the Banking tab drew 23 frames a second at 1 Year (12 bars a chart shown) against 16 at 20 Years (240) and 75 with its charts closed (2026-11-24, `docs/audits/late_game_performance.md`, "The history charts"). The engine slices a datamodel: `DataModelFirst( <list>, '(int32)N' )` (the first N), `DataModelSkipFirst( <list>, '(int32)N' )` (all but the first N), `DataModelLast( <list>, '(int32)N' )` (the last N; vanilla's `building_workforce_panel.gui`) and `DataModelSubSpan( <list>, '(int32)from', '(int32)count' )`. Over a script list, `Country.MakeScope.GetList('<name>')`, `DataModelFirst` and `DataModelSkipFirst` are proven in game (2026-11-24, the Power Grids tab's Stations table, `te_grid_widgets.gui`). So is `DataModelLast` over a script list: proven in game 2026-11-24 (Banking's history, the 1-year and 5-year plots, `gen_te_history_charts.plot_layouts`), 12 and 60 bars to the right edge. The Banking tab then drew 74 frames a second at 1 Year and 47 at 5 Years, from 23 and 18. A script list keeps the order it was built in, so the last N are the newest only for a store appended at the end and re-sorted after an eviction (`history_charts.md`, "Caps and eligibility"). **Never ask `DataModelLast` for more items than the list holds**: it logs `Trying to reshape data model with negative offset -N` every frame for every widget that does (2026-11-24: 300 to 430 lines a second from Banking's History in a game of January 1836, whose store was shorter than the 60 months asked for; the tab took over ten seconds to open under the QA harness). Guard it on the list's size with a pair of widgets that take turns, `visible = "[GreaterThanOrEqualTo_int32( GetDataModelSize( <list> ), '(int32)N' )]"` on the one that slices and `LessThan_int32` on one that reads the whole list (vanilla's pair, `building_details_panel.gui`); a hidden widget's datamodel is not evaluated. `DataModelSkipFirst` does the same: asked to skip more than the list holds it logs `Trying to reshape data model with negative count -N` (`pdx_gui_data_model.cpp:100`) every frame, about 75 lines a second for one widget; `DataModelFirst` past a list's end is silent (both seen in game 2026-11-24 with a scratch type over an empty script list, `'(int32)500'`). So the Stations table's rest-of-the-list container shows only while more than ten stations are listed (`te_grid_widgets.gui`): its Show All flag is the panel's, and outlives the country it was set on. `test_gui_datamodel_slices.py` fails on a `DataModelLast` or `DataModelSkipFirst` over a script list (`...GetList('<name>')`) whose widget, or one above it, does not test the list's size in its `visible`.
    - **Finding it.** When the profiler shows little script but frames are slow, subtract the suspect: copy the vanilla `.gui` into the deployed mod folder with the binding removed, relaunch, and compare (the next `deploy.sh` deletes the copy). How to read the profiler: `scripting_best_practices.md` § Script Performance.
43. **A centred wrapper sized by its content is centred once, at its first width, so a control that appears later drifts out of the panel.** The 2026-10-27 audit's UN controls (`un_act_control`) were each a `flowcontainer` with `parentanchor = hcenter` holding one button whose `visible` asks a scripted GUI, inside a centred `un_act_row`. A hidden button made the wrapper 0 wide; the engine centred the row at the width it had when first drawn and did not re-centre it when a button appeared, so Champion and Undermine the Order started a third of the way across the Authority section and ran past the window, and the programmes' Join buttons sat well right of their cell, past the panel's edge (play-test, 2026-10-28; the same drift as rule 8's journal-entry roots in `gui_style_guide.md`). A row of fixed-size, always-present children is safe to centre: the mission rows' centred buttons are 236 wide in a column a 460 text fixes. So a control is now a fixed-size `widget` with the button at `size = { 100% 100% }`, controls that take turns (an on/off pair) overlap in one `un_act_slot` of their size, and a row hides itself with a `visible` that names its controls' scripted GUIs, so it is the same width whenever it shows. Where one button comes and goes in a row of others, use two rows with fixed contents, each with its own `visible`: Grand Monuments' Rename row (two buttons, or three with Clear Name) and the Tax Code bill footer (Pass, Force Through and Withdraw, or Pass and Withdraw). A row of cells where the later one only appears (Global Warming's treaty cell) sits in the grid uncentred. Don't anchor a content-sized wrapper at all, and in a column as wide as its controls don't anchor them. `test_un_widths.py` (`test_controls_keep_their_size_whichever_shows`) holds the UN to this; `gui_style_guide.md` rule 8 states it for every panel. A sweep of 2026-10-28 found the drift in panels that predate it and applied the same cures: ungated fixed slots for the later cells of Cultural Hegemony's and Covert's overview first rows, two rows (running and idle) for Space Race's, and a fixed width for the covert slot strip (318, its ten slots), the Nuclear Powers head (480, its rows), the nuclear reputation panel (512) and Banking's second mandate row (456, Peg Defence only on a gold standard). A layout test walks a row with `gui_tree.node_after`, `gui_tree.widgets` and `gui_tree.size` (`test_covert_layout.py`, `test_the_rows_keep_their_width_whichever_cells_show`).

44. **`Country.GetName` draws the country's small flag in front of its name; beside a flag widget, print `GetNameNoFlag`.** The same audit put a `tiny_flag` or `flag` widget beside the names in the UN's Delegations, the covert networks, operation cards and known operations, the Cultural Hegemony leaderboard and the Banking balance sheet, and every row showed two flags (play-test, 2026-10-28). `GetNameNoFlag` keeps the name's link and hover; `GetNameNoFormatting` is the plain string, with neither. `test_gui_flag_names.py` scans every `.gui` for a flag widget followed by a country's `GetName`, and checks the Delegations rows' scripted-GUI text by key.

45. **To draw a section for any country, read the `Country` in its context, not `GetPlayer`.** The vanilla windows set one: the Population panel's window `AccessPlayer` (`pops_overview.gui`), the Census Data window `PopBrowserPanel.GetCountry` (`pop_browser_panel.gui`), so `Country.MakeScope.Var(...)` and `GuiScope.SetRoot( Country.MakeScope ).End` give the player's figures in one and the window's country's in the other, and a loc key rendered as a widget's text or tooltip reads the same `Country`. The Demographics sections moved over on 2026-10-31 so the Census Data window could show them for any country. Four limits: a tooltip on a `datamodel` item has only the item's context (gotcha #24), so a key it reaches can't read `Country`; a loc key a state panel also shows can't either, since that panel has a `State` and no `Country` (`te_demog_fam_rule` keeps `GetPlayer` for a constant); a control that changes the country (a scripted GUI's `Execute`) must sit under `using = te_own_country_only` (`Country.IsLocalPlayer`), or the player could set another country's policy; and a vanilla key that reads its own window's panel renders only in that window. Wealth's strata incomes are vanilla's `POPS_OVERVIEW_AVERAGE_INCOME_*`, which read `PopsOverviewPanel`. The Census Data window has no such panel, so there they logged nine lines a frame (about 40,000 across debug.log and error.log in two minutes, 2026-10-31) and showed no figure. Its composer now blanks their block with an empty `blockoverride`. Check vanilla's loc as well as the mod's for such reads: `test_demographics_census_window.py`'s `BrowserContextTest` does. Text that says "our" reads wrong for another country: write "the country's". Not yet seen in game: `docs/testing/demographics-playtest.md` § The Census Data window's Demographics tab.

    **Every system panel has a `Country` (2026-11-02, for National Info).** Each mount supplies the player's: a window tab's mount and the frame's `block "tab_country"` (`te_system_tab_frame`) set `datacontext = "[GetPlayer]"`, and a journal entry's widget root wraps its composer in `te_je_country` (`gui/te_system_tab_widgets.gui`), a content-sized `flowcontainer` with `datacontext = "[JournalEntry.GetCountry]"` and nothing else that moves it. So a section can read `Country` anywhere it is drawn, and National Info's panel will supply another country's. A datacontext adds an object of its type and a child sees the nearest of each type, so `Country` under a `GetPlayerJournalEntry('<key>')` child (a tab body's, a chart viewer's) is still the outer `GetPlayer`, as in vanilla's `pop_browser_panel.gui:1849-1852`, where a button with `datacontext = "[Pop.AccessCulture]"` reads its `Culture` and, in its `onclick`, still `Pop`. What only the player may see or do goes under the template `te_own_country_only` (`visible = "[Country.IsLocalPlayer]"`): a widget with no `visible` takes `using = te_own_country_only`, one with its own `visible` gets a wrapper that takes it (gotcha #17: one `visible` a widget), and in a fixed-size row the wrapper keeps the slot's size. The guard on a row type's `block "x"` covers what each instance's `blockoverride "x"` puts there, in game and in the tests, which follow an override to the blocks it fills (#1363), so a button fed through an override needs no wrapper in the instance while every block of that name is guarded. An override of a block written on the guard's own widget (or at the root of the type a guarded instance draws) must not set a `visible`, use a template or hold another `blockoverride` at its own level: a second `visible` on that widget replaces the guard (gotcha #17). Put what it adds in a child widget; `SkippedOverrideTest` fails on one, anywhere under `gui/`. The same holds where the guard itself is written in a `blockoverride` (the Colonial Empire's `down_action`): it sits on the widget its block is written on, with every other block there. And on a guard-carrying instance of a vanilla type (`button_icon_minus_action`), whose blocks the tests can't place, no `blockoverride` written on that instance may set a `visible`, use a template or hold another. A value that depends only on the date reads on `Country` like any other (the charts' `te_history_month_index`): `GetPlayer` is no country for an observer, who can open the journal's charts. A world read proper (a world list kept on the player, the same for every country) keeps `GetPlayer` under a `# world: <why>` comment line directly above it, and a loc key that does goes in `WORLD_LOC` in `national_info_binding.py`, under its system's heading. `test_te_system_tab_bodies.py`'s `BindingTest` and `GuardTest` hold each public tab (`Tab.public` in `gen_te_systems_window.py`) to this, and `scripts/analysis/te_rebind_country.py <tab key>` lists what a tab still reads, by class, and rewrites the mechanical part with `--write`. A hover that asks a scripted GUI for its tooltip (`ExecuteTooltip`, `IsValidTooltip`, `IsShownTooltip`) prints the script's `custom_tooltip` keys for whoever looks, and those render in script's context, where there is no `Country`: such a key reads the scripted GUI's root, `SCOPE.GetRootScope`, with the markup passing `GuiScope.SetRoot( Country.MakeScope )` (Seabed's Free hover, `covert_last_exposed_sgui`'s lines), or the hover is the player's own: under the guard, or in the first branch of a `SelectLocalization( Country.IsLocalPlayer, … )` (Tax Code's Pass checklist). `BindingTest` judges those keys with the rest of the panel's text (#1361: `panel_loc_keys` follows each tooltip to the scripted GUI's `effect`, `is_valid` or `is_shown` and the scripted effects and triggers it calls), and the tool lists them as **scripted tooltip**. A frame drawn inside another panel (the Space Race's milestones) still sets the player in its `tab_country` block: give it an empty `blockoverride "tab_country" {}` there (once every place that draws the frame overrides a block, `BindingTest` stops reading its default), and root its gates on `Country` (`gen_te_systems_window.rooted(expr, COUNTRY_ROOT)`).

46. **Give a centered wrapper a fixed width: a history chart's, sized by its content, was centered at the width of its text alone, without its plot.** Charts PR C1 (#1343) put each `te_history_chart` in a wrapper type, `type te_hist_<id> = flowcontainer { parentanchor = hcenter … }`, sized by its content, in the section's centered column. In game (2026-11-02, Budget's Banking tab and the Demographics charts, seen with C1 and C2 (#1345) in place, so blaming C1's wrapper is an inference) each chart's left edge sat at the column's center less half the width of its title and legend, as if its plot (496 px, Demographics' 456) weren't there, and the plot spilled out of the panel. Bubble Pressure, whose title row is 158 px wide, sat 157 px right of Rate Paid on Debt, whose two-line legend is 476 px (the predicted offset is half the difference, 159); Median Age sat 163 px right of Net Migration; nine charts on two screenshots fit that to within 3 px. Before C1 the same chart, a direct child of the column, drew in place. Why the engine left the plot out is not known: the plot is the chart's one child anchored `hcenter`, and gotcha #43's drift may be the same thing. The cure needs no answer: the wrapper is a vertical column with `minimumsize` and `maximumsize` at the chart's width, and the chart is fixed at the same width (its block `chart_width`) and is not anchored, nor is its title-and-legend column, so only the wrapper centers and nothing in the chain takes its width or its place from its content (`gen_te_history_charts.Dims.width`: the frame, or the text over it where that is wider). `test_te_history_charts.py`'s `ChartWidthTest` holds every wrapper to it. Banking's pip key took a fixed width too (496 px, so on the panel its icons line up with the chart titles; in the viewer it sits centered under the wider chart), and its lines now wrap (`multiline = yes`: with `autoresize` alone, the line ran on past its `max_width` and out of the panel). Not yet seen in game: `docs/testing/charts-help-national-info-playtest.md` § Chart alignment fix.

47. **A child of a `vbox` or `hbox` can't carry `position` or `parentanchor`: the layout places it, and the engine logs `<file>:<line> - Widget cannot have a position in a layout` (`pdx_gui_layout.cpp:186`, in gui.log and error.log) each time it lays the widget out.** Both of vanilla's block windows put `fixed_bottom` inside a `vbox` (`default_block_window`, the side panel, and `fullscreen_block_window`), so the Tax Code footer's `parentanchor = hcenter` logged it in bursts of about 25 whenever the footer was laid out, at the instance's line in each frame (`te_systems_window.gui:162` and `:206`, 2026-11-03). Give a `fixed_bottom` child no anchor, as Budget's footer (`budget_panel.gui`) has none; center what is inside it instead.
48. **Never put an `hbox` or `vbox` directly inside a `flowcontainer`: building it crashed the game with a stack overflow.** The engine logs `<file>:<line> - A (flow)container (...) can't have an hbox/vbox (...) as a direct child` (`pdx_gui_container.cpp:145`, gui.log and error.log) as it builds the widget, then can recurse until the stack runs out (`EXCEPTION_STACK_OVERFLOW`, about 26,700 frames, nothing else logged). #1402 moved vanilla 1.15's law-effects view toggle, an `hbox`, into the mod's tax-law wrapper in `00_te_law_effects.gui`, which was a `flowcontainer`. The game crashed in the same second as that line on both of its first two launches (2026-11-05). Vanilla 1.15 has no such nesting. Hide a group that holds a box with a `vbox = { visible = … }`, which also takes no space when hidden, or make the child a `flowcontainer`. `check_gui_lint.py` errors on it, and `test_check_gui_lint.py` checks every mod `.gui`.
49. **A scripted progress bar's `desc` is drawn inside the bar, on one line that doesn't wrap: keep it under about 60 characters.** `gui/journal_entry.gui` puts `[ScriptedProgressBar.GetDesc]` (and a green bar's `GetSecondDesc`) in an `autoresize` textbox on a bar 504 wide, so about 80 characters fill it and the rest runs past the panel's edge. The culture merges shipped a 224-character explanation there (2026-11-08). Vanilla's are a label and the bar's figure, under 50 characters (`Bolshevik Support: #v [JournalEntry.GetCurrentBarProgress(ScriptedProgressBar.Self)|%]#!`); an explanation belongs in the entry's status text or reason, and the bar's tooltip is its periodic breakdown (gotcha #21). `test_progress_bar_desc_length.py` fails on a longer one; `KNOWN_TOO_LONG` lists the offenders still to shorten. **In vanilla's markup the sliding marker of a bar between two poles covers those texts** whenever the value is near that end, and at a pole half the marker hangs outside the bar. The mod's own renderer, `te_je_scripted_bars` (Banking's overview), puts both texts on a line above the bar and runs the marker on a track 32 px short at each end (`te_je_progressbar_dynamic`, a copy of vanilla's `scripted_progressbar_dynamic`: vanilla sets the marker in a `blockoverride` of its own, and an instance's second `blockoverride` of the same block is ignored; seen in game 2026-11-24). An entry whose bars the stock block draws still gets vanilla's look.

50. **The engine's number formats cut toward zero; they do not round.** Seen in game on 2026-11-24: `|K` printed 255,600 as "255K", `|0` printed a remainder of -0.9 as a green "-0", and a two-decimal figure of 0.007 printed "+0.00" in red. So a threshold that decides whether a figure is shown is the first value its format prints as non-zero (0.01 for two decimals, 1 for `|0`), and a figure that can be a little below zero has its sign tested before it is printed (the state view's slot tiles, `TE_STATE_SOLAR_AVAILABLE`). `|K` also abbreviates at every size, zero included ("0.00K"): switch on the value at 1,000 between a plain form and the `|K` form (`scripting_best_practices.md`, "`|K` Abbreviates Every Figure").
51. **A `fixedgridbox` with `maxhorizontalslots` drew only the first line of a datamodel's items; `dynamicgridbox` with `datamodel_wrap` wraps them.** Banking's flag groups showed nine of 26 flags, with no gap left for the rest (2026-11-24); vanilla's journal page uses the `dynamicgridbox` form for its involved-country flags (`gui/journal_entry.gui`), and with it the row grows by a line for each nine. It bit again on the organizations' founding page (two of 14 countries, 2026-12-28). Vanilla's `fixedgridbox`es wrap by `datamodel_wrap` too (`states_panel_buildings.gui`), and `test_check_gui_lint.py` refuses `maxhorizontalslots` without it in the mod's own files.
52. **A child placed by `parentanchor` inside a vertical `flowcontainer` keeps the place the first layout gave it when a sibling above it grows afterwards** (a wrapped text's second line, a grid's second row): Banking's Stop Pressing button drew over the last line above it while the room for it stayed empty below (2026-11-24; the cause is read from the shots, the fix was seen to work). Flow it instead: a `widget` slot of a fixed size with no anchor, the button centred inside. This is rule 8's "never centre what changes width" for height. The same evening's pass (from #2016) gave Banking's other centred children of its vertical flowcontainers the form: the meters (`banking_dash_mon_meter` is the 460 slot, the bar centred in it), Recapitalise and the mandate grid's two rows (460 slots), and every policy row (`banking_dash_policy_row` is a 520 slot, 460 in the Monetary Policy block, the row centred in it, its hover in `row_tooltip` so it stays the row's); the rows' containers and the intervention categories, each now the section's full width, dropped their anchors, and so did Banking's and Cultural Hegemony's status sections, each its header's 520 in a composer of 520 (one sat under the dial's rewrapping lines, the other under the CH board's list). In #2040 (2026-12-22) every tab's section below another took it too: a section type's root has `minimumsize = { 520 -1 }` (its column's width) and no anchor, and the tab frame's foot (`te_je_modifier_strip`, Open Journal Entry's slot) takes its width from two hooks that the full-screen mount fills with 1620; `test_te_system_tab_bodies.FlowedSectionTest` lists the sections still anchored. Not yet seen in game. An element as wide as its content-sized parent needs no anchor to be centred, so dropping one costs nothing. `test_banking_layout.FlowedSlotTest` and `test_cultural_hegemony_layout.PanelWidthTest` hold them. A `vcenter` anchor there misplaces a child even with nothing growing: the Space Race fleet page's Pursue toggle (`te_sr_pursue_toggle`, 180 × 26, third in a column under two 26-high stance rows) drew 15 below its flowed place, half of 56 − 26, over the Destination row, while the container still left the room for it where it should have been (play-test, 2026-12-03; the 15 is read from the shot). Dropping the anchor fixed it; `test_space_fleet_window` holds it. The Air War's "Other enemies in reach" line did the same over the Auto checkbox (owner's game, 2026-12-30), from the anchor in its type, `te_ct_text`: use `te_ct_line` in a column.
53. **A key that `SelectLocalization` picks still reads the widget's data** (`Scope`, `MarketPanel`, `Country`, `JournalEntry`, `ScriptContainer`: seen on the Market panel's partner legends and Banking's groups, 2026-11-24), but not `THIS`, `ROOT` or `SCOPE`. In a line that reads one of those, pick the word in a `$key$` splice of its own instead. A key that custom loc picks (`X.GetCustom('entry')`) is different: it reads a data context only when `X` is that context itself (`Country.GetCustom`), none through a promote (`JournalEntry.GetCountry.GetCustom`), and the called-on object as `ROOT` ("Text a Custom Localization Picks Reads a Data Context Only When Called Directly on It"). **Not in an item of a `datamodel`**: there a picked key sees only the item's own context, as a hover does (gotcha #24). The Private Actors organization page's name line picked `te_pa_org_page_name`, which reads `Country.GetAdjectiveNoFormatting`, and it logged `New data types does not contain a 'Country' data context` with three more lines each time it drew, the whole time the page was open (2026-12-08: 1,014 times in one session's `error.log`). A key the widget's `text` names directly still reads it (`te_pa_org_row_name`), so give each choice its own widget with a `visible`. `check_gui_lint.py` and its test catch both cases in every script list (`GetList('…')`); an item widget that needs the panel's object can set it itself, as `datacontext = "[State.MakeScope.GetState]"` does on the state panel's Open a Local Here button (#2462).
54. **A `flowcontainer` works out every child every frame, on screen or not; a `fixedgridbox` leaves out what is scrolled out of view, so a long list of rows wants its rows' fixed-size part in a one-item `fixedgridbox`.** The sidebar's Buildings panel (`compact_building_browser_panel`) lists a row per building type in a vertical `flowcontainer`, and on the USA of 2050 (201 types, nine on screen) it drew a frame in 341 ms with the game paused (2026-11-27, `docs/audits/buildings_panel_performance.md`). Two thirds of that was the mod's PM strip, a `flowcontainer` (gotcha #38) where vanilla's was a `fixedgridbox`: the same groups cost 225 ms one way and 34 the other, and neither the strip's `visible` filter nor its `scrollarea` was the difference. The skip is inferred from the figures, and it fits vanilla's note at the head of `building_browser_panel.gui` ("The spreadsheet cells are a fixed size in order to be optimized"). The cure keeps the rows where they are: the fixed-size part of each row goes in `fixedgridbox = { addcolumn = <its width> addrow = <its height> datamodel = "[DataModelFirst(<a list that always has an element>, '(int32)1')]" item = { <the part> } }`, which made an unseen row free (341 to 59 ms), and `max_update_rate = 10` on the list (vanilla's Building Registry has it) took it to 20. The list's one element becomes the item's context, so pick one whose type nothing in the part reads (the Buildings panel uses the type's first production method group; the strip's groups come from its own datamodel). A part that changes height (an expanded list under a row) stays outside the wrapper. `test_buildings_panel_culling.py` holds the Buildings panel and the Registry to it. Look for the same shape before adding per-row work to any long list: a tab that lists every state, building or pop in a `flowcontainer` pays for all of them.
55. **A top-bar alert's click reaches a mod window only from the GUI: lay a button over the alert's picture, shown for that alert by its name.** An alert type's `open_panel` names an engine panel (and a tab of one, `military|te_nuclear`), never a window shown on a client-side key, and script can't tell that an alert opened a panel. Vanilla draws each round alert inline in `topfrontend.gui`'s `topfrontend` type, its picture through the four-line type `alert_icon`, three instances inside the 70 square button whose onclick is `PopupManager.OpenAlert(Alert.AccessSelf)`. `00_te_alert_clicks.gui` redefines `alert_icon` (gotcha #30) with invisible buttons (`te_alert_click`: `Alert.GetToolTip`, the click sound, `Alert.MarkAsHidden` on a right click) over the 63 square picture, one a destination, each `visible` only for its alerts: `EqualTo_string( Alert.GetName, Localize( 'alert_<key>_name' ) )` after the observer test. `Alert` is the item's data, as vanilla's own lines read it; `ALERT_TOOLTIP_FORMAT` prints `Alert.GetName` and `Alert.GetAction` (the `_action` text, after "Click to open the"). Seen in game on 2026-11-30 (1.15.2, QA harness run 20261130T223032Z): the names compare equal and a button inside the picture takes the click from vanilla's, with nothing in `error.log` or `debug.log` (`docs/testing/private-actors-playtest.md`, items 330 and 331). While a popup is open, its click-outside backdrop (`te_ui_popup`) covers the top bar, so the first click on an alert only closes the popup and a second reaches it. Not yet seen: the outer ring of the alert, which should still reach vanilla's button, and the hover glow (item 332). If a later build's buttons don't take the click, the fallback is a `topfrontend` redefined from the same `00_` file with the buttons as children of vanilla's own (the whole 70); the Community Mod Framework's `00_com_topfrontend.gui` redefines that type too (it adds `com_alert_action` on a click), so one of the two would be dropped. The names to compare are plain words (`test_alert_clicks.py` holds them, and their translations), so a binding or a splice can't print one way in the alert and another in `Localize`. A destination inside a tab is the keys its own buttons set, before the tab and the window: the Space Race's alerts land on Colonies' Modules or Autonomy view or on Fleets by `sr_tab`, `sr_colony_view` and the section's fold key (#2186).
56. **A widget under a hidden container is still at its default, shown, when the container first shows, and it can draw so before its `visible` is read; and a registered root needs a `visible` of its own. So a child that must not draw then goes in a registered root of its own, the whole gate on that root's `visible` and none on the child.** A hidden container's children aren't evaluated (gotcha #42's notes), and a widget starts out shown. So a child whose `visible` is false when its container first shows starts that showing as shown, and any `_hide` state on it runs as if it had been up. The Timeline Extended window's root hides the whole window while it is closed, and its full-screen frame sat in it, gated on the width alone: on the window's first opening in Side Panel mode the full-screen frame flickered over the screen, and later openings were clean (owner, 2026-12-02). Making the frame's `_hide` instant (it was vanilla's 0.2 s fade) did not cure it (owner, the same day), so the stale default seems to draw for at least a frame, not only through the fade. The next try (#2292) moved the frame into a registered root of its own, `te_systems_window_fullscreen`, with no `visible` on the root and the whole gate on the frame, meant to be read every frame while the window was closed. In game nothing drew at all in Full Screen, while the HUD templates in `00_te_fullscreen_hide.gui`, which read the same gate, hid the top bar's background and the "Paused" button (owner, the same day; no log line in `error.log`, `debug.log` or `gui.log`). Every other registered root, the mod's four and the 15 of the seven other workshop mods with scripted widgets on the owner's machine, carries a `visible` of its own, so the likely fact is that the engine creates a registered root hidden and only a `visible` binding shows it. That is inferred from the one report and the precedents, not watched, but the cure that follows from it worked: with the gate moved onto the root, Full Screen drew in game (owner, 2026-12-02). So the gate now sits on the full-screen root's `visible` and the frame has none: a root's `visible` is read while the root is hidden (the window's root opens on it), and a child with no `visible` is shown whenever its root is, so it never starts an opening at a stale default. Play-test items in `docs/testing/te-window-wide-playtest.md`; `test_te_systems_window.py` (`test_each_root_has_a_visible_of_its_own`) holds every registered root to a `visible` of its own. For a child whose one stale frame would not show, an instant `_hide`, or no `_hide`, is enough.
57. **`Or( )` and `And( )` take exactly two arguments: nest them for more.** Given five, as PR 2800's late-era holdings chip in `te_pa_tab.gui` was, the engine logs an error at startup and drops the expression, so the widget's `visible` no longer hides it. Write `Or( Or( a, b ), Or( c, d ) )`. `test_gui_or_and_arity.py` checks every `.gui` file.
58. **Never put `resizeparent = yes` on a `dynamicgridbox`'s item: its parent is the grid, and opening the page crashed the game with a stack overflow.** Two items of different heights each set the grid to their own size, and each change starts the other again (`EXCEPTION_STACK_OVERFLOW`, about 37,000 frames, nothing logged about the GUI). Private Actors' Markets page wrapped each card in `widget = { size = { 510 10 } resizeparent = yes … }` and crashed the owner's game on its first opening (2026-12-19). The grid measures its items itself, so make the card the item, as vanilla's character traits do (`character_panel.gui`, a `flowcontainer` in a grid three wide), and space the cards with its margins. `check_gui_lint.py` refuses it (`resizeparent_in_grid`), and its test covers every mod `.gui`. The widget classes were read from the crash's minidump, by looking up the vtables of the objects on the stack.

---

## Patterns from Workshop Mods

### Pattern: Construction Spending Slider (PSC / FMC)

Uses scripted_guis with click_modifiers for +/- buttons, game variables for state, and an invisible widget with `state { trigger_when }` to extract GUI-only economic data into game variables.

### Pattern: One scripted GUI, several buttons (`AddScope` parameterization)

When a row of related buttons differs only by *which* action it takes, don't write one scripted GUI per button. Write one per row-entity and pass the action in as a saved scope holding a plain number:

```gui
# in the row's type — datacontext comes from the row instance,
# so this markup is identical for every row
button_icon_minus_action = {
    visible = "[ScriptedGui.IsShown( GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).AddScope( 'dir', MakeScopeValue( '(CFixedPoint)0' ) ).End )]"
    enabled = "[ScriptedGui.IsValid(  GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).AddScope( 'dir', MakeScopeValue( '(CFixedPoint)0' ) ).End )]"
    onclick = "[ScriptedGui.Execute(  GuiScope.SetRoot( JournalEntry.GetCountry.MakeScope ).AddScope( 'dir', MakeScopeValue( '(CFixedPoint)0' ) ).End )]"
}
```

```txt
my_sgui = {
    scope = country
    saved_scopes = { dir }
    is_valid = {
        trigger_if   = { limit = { scope:dir = 0 } <triggers for action 0> }
        trigger_else = { <triggers for the other action> }
    }
    effect = { if = { limit = { scope:dir = 0 } … } else = { … } }
}
```

Notes learned building the Strategic Reserve inventory widget:
- Set the `ScriptedGui` **datacontext on the row instance**, not on each button. The buttons inherit it, so the three control buttons can live in the shared row *type* with zero per-row markup.
- Use non-negative integers for the selector (`0/1/2`). A `'(CFixedPoint)-1'` literal is untested here; there is no vanilla precedent for a negative one.
- The mapping is an implicit contract between the `.gui` and the script. Document it in *both* file headers.
- Variable *names* can't be built from a scope (`set_variable = { name = st_res_$scope:good$_rate }` is not a thing), so a saved scope can select a branch but cannot replace per-entity script. One scripted GUI per entity with the action as the saved scope is usually the right split.
- Phrase `custom_tooltip` text inside `is_valid` as a **condition** ("Stays within the weekly cap"), not a complaint ("Cannot change rate"): `ScriptedGui.IsValidTooltip` renders it with a tick when valid and a cross when not, and a negative phrasing reads wrong in the valid case.

Note learned wiring the covert-warfare operation rows (**when a row must pass an object, not a number**):
- An `AddScope` argument does not have to be a `MakeScopeValue` literal. This mod already passes an object — `gui/market_panel.gui:515` sends a partner market as `AddScope('base_market', Scope.GetMarket.MakeScope)` and `gui_chart_script_values.txt` reads it back as `scope:base_market`. That is proven for a **script value**; whether the same object arrives in a **scripted GUI's** `saved_scopes` has no vanilla precedent, so treat it as unverified until someone sees it work in-game, and make the receiving `is_valid` fail closed (`exists = scope:x` plus an exact match against the entity the row names) so an unset scope greys the control instead of acting on the wrong thing.
- When a row needs to tell script **two** things (which entity *and* which action), prefer one scripted GUI per action with the entity as the single saved scope over chaining two `AddScope` calls. Chaining type-checks — `TopScope.AddScope` returns `TopScope` — but no vanilla `.gui` does it, and `.gui` errors only surface in-game. If the row already has per-entity `visible` markup (one `HasTag` block per type, say), that markup can carry the `datacontext` that picks the handler, so the second dimension costs a `blockoverride` rather than an unproven engine shape.

Notes learned adding the reserve-policy panel to the same widget:
- **One saved scope, wider op codes, beats two chained `AddScope`s.** `TopScope.AddScope` returns `TopScope`, so chaining type-checks, but no vanilla `.gui` chains it and `.gui` errors only surface in-game. A single `op` integer that encodes both the action and which setting it acts on (`0-3` select, `10-12` preset, `20-31` six +/- steppers) keeps the exact shape vanilla demonstrates while backing 20 controls from one scripted GUI.
- **A shared control panel needs only its datacontext overridden per entity.** Put the whole panel in one `type`, give it a `block` that the instance fills with `datacontext = "[GetScriptedGui('..._<entity>_sgui')]"`, and every button inside can then address the action by op code alone. In the Strategic Reserve that turned a would-be ~900-line per-good GUI into one ~270-line type plus ~20 lines per row.
- **Both composition steps vanilla actually uses are safe**, and they are what make that work: a `type` may instance another `type` and supply `blockoverride`s for it (1055 sites in vanilla), and a `blockoverride` body may itself declare a new `block` for the *instance* to fill (296 sites). That second one is how a shared stepper template can still show a per-entity value.
- **`text` accepts an inline data function**, not just a loc key — `text = "[Country.GetRank|v]"` is vanilla (`diplomatic_overview.gui`). For a value cell that only ever shows one variable, inlining `[JournalEntry.GetCountry.MakeScope.Var('x').GetValue|+0]` in the `.gui` avoids a loc key per entity per setting. Keep units in the (shared) label instead, so the value cell needs no literal `%` or `@money!` escaping.
- **Expanders are presentation-only state, and should stay that way.** `GetVariableSystem.Toggle('key_<entity>')` / `.Exists(...)` (vanilla: `states_panel.gui`, and already used in this mod's `building_details_panel.gui`) is per-client, unsaved, and invisible to script. That is the right property: collapsing a settings panel must not change what the system does, and the system must keep running with the panel — and the whole journal entry — closed.
- **`is_valid` doubles as a "you are here" indicator.** For a selector, making the *currently active* option invalid greys it out for free, with a tooltip that says why, and saves a whole parallel highlight path.
- **Verify every template name against `gui/shared/`, not `gui/frontend/`.** `window_component_library.gui` says outright that `button_standard`, `button_primary` and friends are CK3 names kept only for the frontend. The in-game text-button idiom is a plain `button` with `using = default_button_action` (see `scripted_journal_entry_button` in `journal_entry.gui`).


### Pattern: Dynamic Tooltip Lists (DAUI)

Uses `ExecuteTooltip` in localization to generate ordered lists:
```yml
tooltip_key:0 "[GetScriptedGui('my_list').ExecuteTooltip(GuiScope.SetRoot(Country.MakeScope).End)]"
```
With the scripted_gui using `ordered_country { custom_tooltip = "LINE_ENTRY" }`.

### Pattern: Tab System (Statistics Mod)

Full standalone panel with sidebar tabs using `GetVariableSystem`:
- Toggle-based tab switching
- Multiple content areas, each gated by `visible = "[GetVariableSystem.Exists('tab_X')]"`
- Clear other tabs on each tab click

### Pattern: Vanilla Panel Extension (GDP Plotline)

Overrides vanilla tooltip widget to append graph content using `blockoverride "tooltip_content_after"`.

### Pattern: Confirmation Dialogs

Scripted GUIs support `confirm_title` and `confirm_text` for confirmation windows before executing dangerous effects:
```
my_dangerous_sgui = {
    scope = country
    confirm_title = { ... }
    confirm_text = { ... }
    effect = { ... }
}
```

---

## This Mod's GUI Files

Currently 82 GUI files at the top of `gui/`: 29 full-file replacements of vanilla panels plus 53 additive files (marked below):

| File | Vanilla Panel | Purpose of Override |
|---|---|---|
| `00_te_alert_clicks.gui` | (additive file, redefines vanilla's `alert_icon`) | Where a click on a mod alert on the top bar leads (#2179, #2186): an alert type's `open_panel` reaches only the engine's panels, never a mod window. Vanilla draws each round alert inline in its `topfrontend` type (`topfrontend.gui`), the picture through the four-line `alert_icon` inside the button that opens the panel; the mod's copy adds invisible buttons over the picture, each shown only for the alerts it serves, matched by `EqualTo_string( Alert.GetName, Localize( 'alert_<key>_name' ) )`: the Private Actors petitions open the Private Actors window on the firm's page, a move abroad the window's Private Actors tab; the Space Race's six open the Space Race tab (the module queue's on Colonies' Modules view, the autonomy pair on its Autonomy view, a fleet bound for Earth on Fleets), Colonial Stability Falling the Colonial Empire tab and Unused Seabed Claims the Seabed tab (#2186). Over any other alert, or if the names never match, vanilla's button takes the click. The Community Mod Framework redefines `topfrontend` itself (`00_com_topfrontend.gui`) and instances `alert_icon` unchanged, so the clicks hold under it. Vanilla's copy is `test_fixtures/vanilla_gui/topfrontend.gui`, and `test_alert_clicks.py` fails on any change to the type beyond the marked block. Gotchas #30 and #55. Seen in game on 2026-11-30 for the three alerts (QA harness run 20261130T223032Z: the redefinition wins, the names compare equal, the buttons take the click); the right click, German and the Community Mod Framework are still to see (`docs/testing/private-actors-playtest.md`, items 330 to 334), and #2186's eight (items 335 to 341) |
| `00_te_build_list_columns.gui` | (additive file, redefines vanilla's `productivity_or_other_information`, `construction_headers_condensed` and `construction_headers_full`) | The list of states shown when the player picks a building to construct (`map_list_panel.gui`): the column vanilla gives productivity, and tax or trade capacity for Government Administration and Trade Center, shows a National Park's state pollution impact, Public Housing's crowding pull penalty and Carbon Conversion Works' state Electricity price, under a header of their own (an icon and a tooltip, no sort: `MapListPanel.Sort` takes only the engine's keys). Generated by `scripts/generators/gen_build_list_columns.py` from `test_fixtures/vanilla_gui/map_list_panel.gui`; only its `### MOD: Build list columns` blocks differ (`test_build_list_columns.py`). CMF and the Multi-line Production Methods framework redefine the list's row (`construction_interaction_item_full`) but keep instancing this cell. Gotcha #30; not yet seen in game (`docs/testing/build-list-columns-playtest.md`) |
| `00_te_bulk_build.gui` | (additive file, redefines vanilla's `build_building_map_list_panel`) | Build in Every State: when the player picks one of a few public buildings to construct, a bar under the list's filters queues a level in every state of theirs that has none (Where Missing) or one more in every state that can take one (Everywhere), each after a confirmation row that counts the states. A scripted GUI and a count a building (`common/scripted_guis/te_bulk_build_sguis_generated.txt`, `common/script_values/te_bulk_build_values_generated.txt`), since the GUI can't hand a building type to script. Generated by `scripts/generators/gen_bulk_build.py` (table `BUILDINGS`) from `test_fixtures/vanilla_gui/map_list_panel.gui`; only its `### MOD: Build in every state` block differs from vanilla (`test_bulk_build.py`). Gotcha #30; not yet seen in game |
| `00_te_country_panel_information.gui` | (additive file, redefines vanilla's `country_panel` and `country_panel_information_content`) | The country panel's Information tab with its MODIFIERS list removed: under vanilla's header, a line saying how many modifiers the country has (`GetDataModelSize`, no filter) and that they are on the Nation tab, with a goto there (the window's Nation tab for the player's own country, National Info for another). And the panel itself, with another country's National Info button in its fixed footer above Draft a Treaty, on every tab (vanilla's sits at the foot of the Politics tab, `country_politics_panel.gui`, which stays). Generated by `scripts/generators/gen_nation_tab.py` from `test_fixtures/vanilla_gui/country_panel.gui`; only its `### MOD: Nation tab` and `### MOD: National Info` blocks differ from vanilla (`test_nation_tab.py`). Gotcha #30: its definition wins over vanilla's, confirmed in game on 2026-10-18 for the Information tab (`docs/testing/nation-tab-playtest.md`, check 1); the panel's, not yet seen in game (`docs/testing/charts-help-national-info-playtest.md`) |
| `00_te_diplomatic_actions.gui` | (additive file, redefines vanilla's `country_panel_interactions_content`) | The General diplomatic actions split into Covert Operations, Soft Power, Nuclear and Strategic, United Nations and the rest, in the country panel and, through `te_da_group_right_click`, in `right_click_menu.gui`. An action's `groups` takes only the engine's names, so each group reads the whole General list and hides the rows its `te_da_in_*` template doesn't name (`DiplomaticAction.GetType.GetKey`). An empty group's header is hidden, and its figure drawn, from `PdxGuiWidget.CountVisibleChildren` on a list of invisible pixels (`te_da_count`), which no `.gui` of vanilla's or the mod's used before. Seen in game 2026-12-28: the function counts only visible children, the groups' counts added up to the engine's General list for four countries, and empty groups left no gap. A new General action must be sorted in `test_diplomatic_action_groups.py`, which also holds the type to vanilla's |
| `00_te_fullscreen_hide.gui` | (additive file, redefines vanilla's `fullscreen_hide`, `half_and_fullscreen_show` and `half_and_fullscreen_hide` templates) | The HUD under the Timeline Extended window's Full Screen: each template is vanilla's `block_windows.gui` expression ORed with the window's full-screen state (the full-screen frame's `visible`) and CMF's `com_fullscreen`, so the outliner, the "Paused" button, the lens toolbar and the construction box hide while the frame draws, as under vanilla's full screens. Hand-written; `test_te_fullscreen_hud.py` holds it to vanilla's fixture and to the window's file. Gotcha #30: the `00_` name makes it load before `block_windows.gui` |
| `00_te_law_effects.gui` | (additive file, redefines vanilla's `FancyTooltip_Law`, `FancyTooltip_LawWithCountryContext`, `RegularTooltip_LawEnactment`, `politics_panel_change_law` and `selected_or_enacting_law_content`) | A taxation law's effects text, which prices the country's revenue at each tax level every frame it shows, behind a hover in the law tooltip and the change-law panel, the selected law's 1.15 comparison view (Comparative effects) too; other laws unchanged (gotcha #42). And, in the player's own law tooltip, the Private Actors firms for and against the law (`### MOD: Private Actors firms`, `private_actors.md` § Politics at Home, "The law tooltip"), with their counts and leading firms in the Enact button's tooltip (`### MOD: Private Actors enact summary`). Generated by `scripts/generators/gen_law_effects_gui.py` from `test_fixtures/vanilla_gui/custom_tooltip.gui` and `politics_panel_change_law.gui`; only its `### MOD:` blocks differ (`test_law_effects_gui.py`) |
| `00_te_laws_list.gui` | (additive file, redefines vanilla's `laws_list`) | The Politics panel's Laws tab without the law groups the mod sets elsewhere. The tab's four columns list the country's active law in every group (`AccessActiveEconomyLaws` and its siblings), and a law's `is_visible = { always = no }` does not take its group's row out, so the Capture Standard drew a row in Economy that could not be changed there (owner, 2026-12-18). Vanilla's type plus one marked block, a `visible` on the row that is false for `lawgroup_capture_standard`; another group is one more term, and only a group whose every law is hidden and refuses enactment belongs there. Vanilla's copy is `test_fixtures/vanilla_gui/politics_panel_types.gui`, and `test_laws_list_hidden_groups.py` fails on any change to the type beyond the block. Gotcha #30; the filter is not yet seen in game (`docs/testing/global-warming-playtest.md`) |
| `00_te_pop_details.gui` | (additive file, redefines vanilla's `pop_details_panel`) | The pop panel's Culture row shows the assimilation cultures' yearly step across heritage groups, which the engine's own assimilation icon never names (Workshop, 2026-12-20). Vanilla's type plus one marked block: two assimilation icons, shown while `Pop.IsAssimilating` is false and the script value `te_hc_gui_people` (the pop, with the state's record of the pass, `te_hc_shown` and `te_hc_host_rec`, read through `GuiScope.AddScope`) is above 0; `te_hc_gui_lang` picks the tooltip `te_hc_pop_joining_tt` or `te_hc_pop_language_tt`. A pop takes no variables, so the record is the state's. Vanilla's copy is `test_fixtures/vanilla_gui/pop_details_panel.gui`, and `test_pop_details_cross_heritage.py` fails on any change to the type beyond the block. Gotcha #30 |
| `add_consumption_tax_menu.gui` | Budget's add-consumption-tax menu | The legislated tax code: one `### MOD: Tax Code` block ANDs `te_tax_native_controls_sgui` into the item's `enabled`, so the menu cannot tax a good while the code sets the taxed goods. Otherwise vanilla 1.14.5; its copy is `test_fixtures/vanilla_gui/add_consumption_tax_menu.gui`, and `test_tax_code_bypass.py` fails on any other change |
| `budget_panel.gui` | Budget | A fourth tab, Banking: the banking journal entry's panel types under `GetPlayerJournalEntry('je_banking_cycle')` (gotcha #29). Prototype for `docs/systems/system_panels_feasibility.md`. A fifth tab, Tax Code (`te_tax_code`, the legislated tax code rule only): the `je_tax_code` entry's panel types, which read the player's country (`GetPlayer`), under the same gate and datacontext, greyed until the entry runs; while a draft is open, the draft summary in a `fixed_bottom` footer (Budget had none; `te_tax_status_sections` there empties its `draft_summary` block). Under the tax code rule, `### MOD: Tax Code` blocks AND a read-only scripted GUI into vanilla's own `enabled`: `te_tax_native_controls_sgui` on the five tax-level buttons and the consumption-tax "+", `te_tax_native_tariff_controls_sgui` on the 14 tariff and subvention buttons of the two `set_level_bar` types (customs option only); with the rule off both pass, so the controls are vanilla's. A sixth tab, Breakdown (`te_breakdown`), is always available: weekly income and expenses as pies, stacked bars and lists, with Government Administration costs allocated to institutions by bureaucracy use and current investment levels. It mounts `te_budget_breakdown_tab_body`, for its header and the "?" to the Help page. Its strip uses `te_tab_buttons_six`; see `docs/systems/budget_breakdown.md` |
| `building_browser_panel.gui` | Building browser | Vanilla 1.15.0 with three changes: a building type row's PM groups scroll sideways past four (gotcha #38), the maintenance groups and the Space Program's Mission Limit (the AI's mission ceiling, `ai.md` § Space Program Mission Budget) left out of that strip, and the state column's header reads `STATE_NAME` (vanilla's `STATE` has no loc) |
| `building_details_panel.gui` | Building details | Vanilla 1.15.1 with two changes. On a Grid Transfer Station, a Power Grid section (`te_grid_building_section`, `te_grid_widgets.gui`): the station's grid in brief and, for the player's own, a link to the Power Grids tab. And `condensed_building_information_pms`, which the building rows elsewhere use too, scrolls sideways (a `scrollarea` over a horizontal `flowcontainer`, the maintenance groups and the Space Program's Mission Limit left out; 290 px wide in this panel, gotcha #38); the panel's `pms_slot_sizes` override goes with it, as the type has no such block |
| `construction_panel.gui` | Construction queue | Construction-market section: government purchase stepper, live read-out, collapsible explainer |
| `culture_panel.gui` | Society | A fifth tab, Hegemony: the cultural hegemony journal entry's panel types under `GetPlayerJournalEntry('je_cultural_hegemony')`. CMF redefines this file's `society_panel` type (`system_panels_feasibility.md` § 7.4) |
| `diplomatic_overview.gui` | Diplomacy | A sixth tab, UN: the strip becomes `te_tab_buttons_six` (vanilla's five slots are full), and the tab shows the United Nations journal entry's panel types plus its bar, status description and scripted buttons under `GetPlayerJournalEntry('je_united_nations')`. The Overview tab's foot has a button to the Organizations window while its game rule is on |
| `gm_archaeology_widgets.gui` | (additive, type library) | Grand Monument archaeology: the journal entry's Archaeological Expeditions section (`te_gm_sec_archaeology`, composed by `grand_monuments_widget.gui`), with a row for each dig and each site open to dig and the launch and suspend buttons |
| `gm_trophy_widgets.gui` | (additive, type library) | Grand Monument trophies: the journal entry's Trophies and Held Abroad sections (composed by `grand_monuments_widget.gui`), Carry It Off for a monument's row and state card, and the state view's Trophies on Display card (instanced from `states_panel.gui`) |
| `goods_panel.gui` | Goods panel | The legislated tax code: one `### MOD: Tax Code` block ANDs `te_tax_native_controls_sgui` into the `enabled` of the type `consumption_tax_button_toggle`, which vanilla's `goods_state_panel.gui` and `custom_tooltip.gui` also instantiate, so the one edit greys the consumption-tax toggle in every goods view. Otherwise vanilla 1.15.0; its copy is `test_fixtures/vanilla_gui/goods_panel.gui`, and `test_tax_code_bypass.py` fails on any other change |
| `goods_state_panel.gui` | Goods by state | Vanilla 1.15.0 with one change: a building card's PM groups scroll sideways past five (gotcha #38), the maintenance groups and the Space Program's Mission Limit left out |
| `journal_entry.gui` | Journal entry panel | Hides the bottom bar block and the goal bar for an entry that draws its own (`custom_widget_container_7` marker); a see-through eye in the header's top-left slot on every page, fading the panel (root `alpha` bound to `te_je_see_through`) so a journal map shows through, cleared by the header's close and back buttons (`docs/systems/mod_systems/journal_map_modes.md`); the header's scaling and timed modifier icons only while they fit its two rows of four (each list at most four, or one empty and the other at most eight), and otherwise a strip under the header, twelve to a row (`TIMED AND SCALING MODIFIERS, WIDE`; the United Nations' 26 icons ran over the page's first lines; `test_journal_entry_header_modifiers.py`) |
| `market_panel.gui` | Market panel | Vanilla 1.15.2 with: the Trade tab's Export/Import by Value charts, import/export partner charts and Top Trade Partners table (directly after vanilla's own charts, which 1.15.1 moved below the filters; the mod's read the whole market, where vanilla's read the selected world market hub; vanilla's Monthly Price Report stays out, as the mod's copy never had it); a fifth and sixth tab, Climate and Reserve: the Global Warming and Strategic Reserve journal entries' panel types under `GetPlayerJournalEntry` (gotcha #29), greyed until each entry runs, Reserve on the player's own market only. The strip becomes `te_tab_buttons_six`. Above the Trade tab's goods list, on the player's own market, the All Goods rows (`te_bulk_tariff_panel`) |
| `military_formation_panel.gui` | Military formation | Vanilla 1.15.2 plus the deviations its header lists: mobilization groups one a row for selected armies, the formation settings' borrow and lending settings for armies only (the section itself shows for armies and for the player's fleets, which hold 1.15.1's Auto-replace lost ships), Raise Conscripts and Mobilize not greyed by `IsValid`, `STATE_NAME` for vanilla's missing `STATE` key |
| `panel_military.gui` | Military overview | Vanilla 1.15.2 with the mobilization group cards one a row (a mod group holds up to ten options, too wide for two cards a row); a fourth tab, Nuclear: the nuclear journal entry's panel types and its goal bar under `GetPlayerJournalEntry('je_nuclear_program')` (gotcha #29), greyed until the entry runs; a fifth tab, Covert: the covert journal entry's three composers under `GetPlayerJournalEntry('je_covert_warfare')`, greyed the same way; a sixth tab, Air War (2026-12-29), on `te_tab_buttons_six`: `te_aw_tab_body`, which stands on no entry and reads the frame's own `GetPlayer` |
| `politics_panel.gui` | Politics (the window, full screen) | Vanilla's file plus a fifth tab, National Politics (`te_np`): `te_national_politics_tab_body` with the full-screen composer `te_np_wide_sections` in its layout block, for the player's country, hidden for an observer. Its base is `test_fixtures/vanilla_gui/politics_panel.gui`; only its `### MOD: National Politics` blocks differ (`test_national_politics_tab.py`) |
| `politics_panel_institutions.gui` | Institutions tab | Custom institution display |
| `politics_panel_overview.gui` | Politics overview | Vanilla 1.15.0 plus the ruler's aptitude traits in three featured slots, matched by trait name, and the other traits without them |
| `pop_browser_panel.gui` | Census Data (the pop browser, fullscreen), renamed National Info | The country it was opened for, whichever it is: a strip of Pops (vanilla's pops) and a tab for each public system, its strip, selection templates and column of mounts generated into `te_national_info_generated.gui` (the player's own country gets each tab's Timeline Extended full-screen mount, with its controls; another country its header, readout and wide composer under the window's `Country`), and at window level another country's chart viewers (`te_ni_chart_viewers`). The strip shows while a public tab could; the tab shown is the client-side `te_ni_tab`, the last chosen while it is open for that country, else Pops. Otherwise vanilla 1.14.5, changed only in `### MOD: National Info` blocks that add lines; the base is committed as `test_fixtures/vanilla_gui/pop_browser_panel.gui` and `test_demographics_census_window.py` holds the override to it |
| `pops_overview.gui` | Population | A fifth tab, Demographics (`te_demog`): the census, one instance of `te_demog_tab_sections` (`te_demographics_layout.gui`) in the layout block of `te_demog_window_body`, the tab's frame, for its header and the "?" to the Help page, whose section types are in `te_demographics_widgets.gui`. On the strip while the demographics rule runs the census (`te_pops_demog_tab_sgui`), greyed until the country's first census (`te_pops_demog_tab_unlock_sgui`'s `is_valid`). Otherwise vanilla 1.15.0 (the fifth slot's blockoverrides and the content block, each in a `### MOD: Demographics tab` block): a full replacement re-merged every vanilla patch, holding only instances. The sidebar's Population button cycles only vanilla's first three tabs, so it never lands on Demographics |
| `power_bloc_formation_panel.gui` | Power bloc creation | Vanilla 1.15.1 with the primary principle groups one a row: the mod's groups have five levels, too wide for two a row |
| `power_bloc_panel.gui` | Power bloc details | Vanilla 1.15.2 plus principle slots 5-8 with their locked-slot tooltips and the remove button (`te_pb_remove_principle_sgui`), `principle_group` 550 wide for five-level groups (`test_pb_principle_slots.py`), and the Convene a Summit button beside the leader's mandate count (`te_pb_summit_sgui`, `test_pb_summit.py`) |
| `principle_selection_window.gui` | Principle selection | Modified selection |
| `production_methods.gui` | PM display | Vanilla 1.15.0 with four changes: the Construction panel's site row (`construction_queue_sector_actions`) draws the week's cost under the construction points, not beside them, both in the body size (the row has a third method group here, and under the construction market "238K/654K" ran into "-703M"; `test_construction_figures.py`); its Ships tab's row (`ship_construction_sector_actions`) does the same, and its "used/total" reads `TE_SHIP_CONSTRUCTION_VALUE_PANEL`, abbreviated from 1,000 (vanilla's `SHIP_CONSTRUCTION_VALUE` with the usage, which the box under the date shows from a weekly copy: #2089, `te_ship_construction_sguis.txt`; five digits a side ran under the cost, #2093); the PM groups of the Buildings panel's type rows (also the fleet panel's naval administration row) and of the construction panel's sector rows scroll sideways past four (gotcha #38), and their filter that leaves out the maintenance groups leaves out the Space Program's Mission Limit too (the AI's mission ceiling, `ai.md` § Space Program Mission Budget) |
| `right_click_menu.gui` | Right-click menu | Vanilla 1.15.2 plus the treaty-article inputs vanilla draws only for its own articles (a quantity for any article, a company, a building type, Cede Colony's colonies; `test_treaty_article_input_widgets.py`); under the tax code rule, `te_tax_native_goods_controls_sgui` ANDed into the `enabled` of the four goods Tax/Untax items (`### MOD: Tax Code` blocks), so the right-click menus cannot change the taxed goods the code holds |
| `sr_launch_window_widgets.gui` | (additive, type library) | Solar System Colonization's launch windows: the overview's Staged in Orbit line (`te_sr_ov_staged`) and Mission Control's Next Windows (`te_sr_sec_windows`), composed by `journal_entry_widgets/space_race_widget.gui` |
| `states_panel.gui` | States list | Vanilla 1.15.2 with the mod's state view; instances the state-view types below. The status grid's TE tiles follow vanilla's Claims and Cold tiles; both modifier rows leave out the mod's bookkeeping, Grand Monument and Wealth Concentration modifiers by name (`test_hidden_state_modifiers.py`); a GDP per capita tile; the building rows show a subsidized building's subsidy. The Population tab's subtab strip gains a fourth subtab, Demographics (`te_demog`, shown while `te_pops_demog_tab_sgui` is), and its three others shrink from 170 to 135 px; the content block instances `te_state_demog_content` (each change in a `### MOD: Demographics subtab` block). While the rule hides the subtab the other three keep 135 px and the strip ends early |
| `states_panel_buildings.gui` | State buildings tab | Enhanced building display |
| `te_budget_breakdown.gui` | (additive, type library) | The Budget Breakdown tab's layout, shared category rows, Help page (`te_budget_breakdown_help_body`) and tab body (`te_budget_breakdown_tab_body`: the frame, for its header and "?") |
| `te_budget_generated_charts.gui` | (additive, generated type library) | Budget income/expense pies, stacked bars and category lists; regenerate with `scripts/generators/gen_budget_breakdown.py` |
| `te_bulk_tariff_widgets.gui` | (additive, type library) | The Market panel Trade tab's All Goods rows: an import and an export level bar built from vanilla's `set_level_bar_item` and icons, each button a scripted GUI that sets its level on every tradeable good (`common/scripted_guis/te_bulk_tariff_sguis.txt`), with `te_tax_native_tariff_controls_sgui` ANDed into `enabled` as on the 14 per-good buttons |
| `te_debug_tax_widgets.gui` | (additive, temporary) | The tax probe harness's panel (`te_tp_panel`), shown only under the armed-country tab of the Timeline Extended window; removed before release (`docs/testing/tax-code-probes.md`) |
| `te_demographics_layout.gui` | (additive, type library) | The one order of the Demographics sections for both hosts (issue #1029, Banking's layout file): `te_demog_tab_sections` for the Population panel's tab, in `te_demog_window_body` (the tab's frame, with the window's tab), and `te_state_demog_content` for the state panel's subtab, which opens with the "?" in `te_help_row`; `test_demographics_layout.py` holds both orders, the collapse flags and the widths |
| `te_demographics_metro.gui` | (additive, type library) | The metropolitan share's hover (phase 3, spec §5.2): `te_demog_mt_tooltip`, a type derived from vanilla's `TooltipWidgetType` whose `tooltip_content_after` holds the target's eight terms as bars, the state subtab's Settlement row's `tooltipwidget`. The first mod GUI to use vanilla's custom-tooltip form; the plain fallback is the row's `te_demog_mt_st_tt_plain` |
| `te_demographics_towns_generated.gui` | (additive, generated type library) | The Demographics tab's Largest Cities (owner, 2026-11-03): `te_demog_town_rows`, the ten slots the country census fills (`te_dg_tw_l<i>`, a list of one state each), three shown and the rest under Show All, each slot six `te_demog_town_row`s, one per kind of town, the right one shown by the slot's `te_dg_tw<i>_c` read on the country shown (`Country.MakeScope`, not the state's owner, which changes when the state changes hands); written by `scripts/generators/gen_demog_towns.py` with the town triggers; never edit it by hand |
| `te_demographics_widgets.gui` | (additive, type library) | The Demographics sections as types, one per section (issue #1029): the overview as an eight-cell icon grid, Causes of Death (a pie of last year's deaths by cause and its legend), the population pyramid (a row type a state's pyramid reuses through its range and value blocks), Work and Retirement, Longevity, Family Policy, History (eight charts with war, famine and event pips), Wealth, Where People Live, States (rows that open the state), and the Help page's body (How Demographics Works); and the state subtab's from the same blocks with the state's figures. Every figure sits under a gate that asks script whether it exists (`common/scripted_guis/te_demog_sguis.txt`); placeholder icons in `docs/systems/demographics_gui_icons.md` |
| `te_grid_widgets.gui` | (additive, type library) | The Power Grids tab's panels: the overview, a card for each grid the country's stations are on (a datamodel of its `te_grid_hubs`, each grid's countries a nested one of its hub's `te_grid_rec_capitals`), the Stations table (of `te_grid_stations`), the Help page's body (How Power Grids Work) and `te_grid_tab_body`, the window's Power Grids tab; and `te_grid_building_section`, a station's building panel section |
| `te_history_charts_generated.gui` | (additive, generated type library) | The 34 history charts, each as two wrapper types: `te_hist_<id>` at the panel's size, which its system's history section instances where the chart sits, and `te_hist_<id>_large` at the full-screen viewer's, then the viewer itself: each chart's popup (`te_chart_<id>_popup`), the range rows they use and `te_chart_popups`, which `te_popups.gui` instances; written by `scripts/generators/gen_te_history_charts.py` from its `CHARTS` registry and the fragments in `scripts/generators/te_history_charts/`; never edit it by hand |
| `te_legislature.gui` | (additive, type library) | The Legislature's card in the National Politics tab (`te_np_card_legislature`; `docs/systems/mod_systems/legislature.md`): seats, the bill's votes, the benches and the government's moves; drawn only where a chamber sits |
| `te_luminaries.gui` | (additive, type library) | Luminaries (`docs/systems/mod_systems/luminaries.md`): the Nation tab's section (`te_nation_section_luminaries`, a card for each scientist or artist who lives here) and the window it opens (`te_lum_world_popup`, every one abroad with Offer a Chair) |
| `te_map_widgets.gui` | (additive, type library and scripted widget) | Journal entry map modes (`docs/systems/mod_systems/journal_map_modes.md`): the round map button (`te_map_button`), its two mounts in tab headers left of the "?" (`te_jmap_demog_map_button`, which picks life expectancy and opens the Map Room; `te_jmap_banking_map_button`, which opens Banking's entry), the Map Room's pick button and group header types (`te_jmap_pick_button`, `te_jmap_category_header`; the picks themselves, `te_jmap_pick_row`, are generated into `journal_entry_widgets/te_map_room_picks_generated.gui`) and its options, Area and Outliers (`te_jmap_options` of `te_jmap_option_button`, a collapsed section below the picks); one scripted widget, `te_jmap_repainter` (registered in `gui/scripted_widgets/te_systems_window.txt`), which closes the page a beat after a pick or an option and reopens it to repaint the map |
| `te_nation_generated.gui` | (additive, generated templates and types) | The Nation tab's name filters: `te_nation_list_<section>` for Where These Come From's lists, gated by group on the monthly `te_nation_src_<group>` flags (gotcha #40), and `te_nation_row_<row>` for the score rows, ungated; and each section's type rows, `te_nation_types_<section>`; regenerate with `scripts/generators/gen_nation_tab.py` |
| `te_nation_tab.gui` | (additive, type library) | The Nation tab of the Timeline Extended window: the overview, five sections (each its score rows, then its type rows), Where These Come From (the country's own permanent modifiers, collapsed), All Modifiers (every timed modifier in vanilla's row, unfiltered, collapsed), the Help page's body (How the Nation Works) and `te_nation_tab_body`, the tab's frame (its header and "?"), which the window mounts |
| `te_national_info_generated.gui` | (additive, generated templates and types) | National Info's selection templates, strips (`te_ni_strips`) and column of mounts (`te_ni_tabs`): Pops, then each public tab, the player's own country's mount and another country's; written by `scripts/generators/gen_te_systems_window.py` from its `TABS` registry (`public`, `NI_ORDER`), and instanced by `pop_browser_panel.gui`; never edit it by hand |
| `te_national_politics_tab.gui` | (additive, type library) | The National Politics tab (Politics window, Timeline Extended window, National Info): the overview, a card a national political system (Judiciary, Cultural Friction; Regional Diversity and Corruption to come), its Help page. `docs/systems/mod_systems/state_and_nation_panels.md` § National Politics Tab |
| `te_berlin_conference.gui` | (additive, type library) | The Berlin Conference (`docs/systems/mod_systems/congresses.md`): the popup `te_berlin_conference_popup` (three columns while it bargains, the reserved regions after), and the Nation tab's button `te_nation_berlin_conference` |
| `te_organizations.gui` | (additive, type library) | International Organizations (`docs/systems/mod_systems/organizations.md`): the popup `te_organizations_popup`, with the list, an organization's page and the founding page, and the Nation tab's line `te_nation_organizations` |
| `te_pa_ca.gui` | (additive, type library) | The Private Actors container actors (`te_pa_ca_*`, Phase 1's container host): the tab's Other Actors section, the window's list of them, a container actor's read-only page section by section and its ledger line; each shows only while the country's `te_pa_ca_rows` holds a row, which nothing makes on `main` |
| `te_pa_cards.gui` | (additive, type library) | The Private Actors window's holding cards: `te_pa_holding_card`, a card's head and body, and each holding's card derived from it (`te_pa_card_<h>`), which a firm's page places in its seven slots in the order of [Ordering a fixed set of cards](#ordering-a-fixed-set-of-cards) |
| `te_pa_grants.gui` | (additive, type library) | The Private Actors grant picker's shapes (`te_pa_pv_*`): a grant's tile, the popup's head, rows, columns and buttons, and the popup itself (`te_pa_pv_popup`, which `te_popups.gui` instances); `te_pa_grants_generated.gui` instances them a grant |
| `te_pa_grants_generated.gui` | (additive, generated type library) | The Private Actors grant picker (spec 2026-12-08-pa-grant-picker-design.md), written by `gen_private_actors.py` from `PV_GRANTS` and `PV_PICKER`: each kind's grid of grant tiles (`te_pa_pv_grid_firm`, `te_pa_pv_grid_org`) for its Privileges and Liabilities card, and each kind's sections of the popup a tile opens (`te_pa_pv_popup_firm`, `te_pa_pv_popup_org`), one a grant, on the client-side key `te_pa_pv_pick`. The shapes and the popup itself (`te_pa_pv_tile`, `te_pa_pv_row`, `te_pa_pv_column`, `te_pa_pv_popup`) are in `te_pa_grants.gui`. |
| `te_pa_movement.gui` | (additive, type library) | The Private Actors movement actors (`te_pa_ma_*`): the tab's Movements section, the window's list of them, a movement actor's page section by section and its ledger line |
| `te_pa_tab.gui` | (additive, type library) | The Private Actors tab's panels: the overview, the petition box, Standing Orders, the roster (a datamodel of the country's `te_pa_rows`, a row a firm on one line with an arrow to its page, or a card a firm), Politics, Abroad, What Our Firms Want, the ledger (of `te_pa_ledger_view`), the Help page's body (How Private Actors Work) and `te_pa_tab_body`, the window's Private Actors tab. Its header is the library's contract |
| `te_pa_widgets.gui` | (additive, type library) | The Private Actors GUI library's shared templates (`te_pa_fontsize_*`) and the small types more than one of its files draws (the panel, headings, lines, cells, the cross-link arrows, the action buttons, a page's figure cells, meters, bars and marks, the drop-down); its header maps the library's seven files |
| `te_pa_window.gui` | (additive, type library) | The Private Actors window (`te_pa_actor_popup`, which `te_popups.gui` instances: the firms at the left, a firm's page at the right) and a firm's page section by section (`te_pa_page_*`) |
| `te_popup_settings.gui` | (additive types file) | The Popups window (`te_popup_settings_popup`, `te_popup = popup_settings`): a row for each kind of event the player can have as its popup, a notification or nothing, and the button beside Map Room that opens it. `docs/systems/mod_systems/popup_settings.md` |
| `te_popups.gui` | (additive, scripted widget) | The mod's centred popups: one root, `te_popups`, on the popups layer, holding each picker's popup (the Space Race's colony target first) and each history chart's full-screen viewer (`te_chart_popups`, generated), shown on the client-side `te_popup` key. Registered in `gui/scripted_widgets/te_systems_window.txt`; see the popups paragraph under [Creating Standalone Panels](#creating-standalone-panels) |
| `te_seabed_widgets.gui` | (additive, type library) | The Seabed tab's panels (Global Commons): the overview, the seabed policy buttons, the basins table, the Help page's body (How Seabed Licenses Work) and `te_seabed_tab_body`, the window's Seabed tab |
| `te_state_panel_widgets.gui` | (additive, type library) | State-view types: the mod's tile (`te_state_tile`) and its two columns of tiles on the Overview (`te_state_tiles`), aligned label/value rows, headroom bars, the tourism card, the Grand Monument card (only where one stands; it instances the journal entry's `gm_row_status`), the Private Actors card (`te_state_pa_card`, only where the state holds a firm's holding) |
| `te_system_tab_widgets.gui` | (additive, type library) | For system tabs in vanilla panels and the Timeline Extended window: a journal entry's bars, goal bar, status description and button grid (`te_je_*`), `te_tab_buttons_six`, vanilla's tab strip with a sixth slot (the Budget, Diplomacy and Market panels), `te_system_tab_frame`, the shape a system's tab body takes (header, gate, entry, 520 column, the entry's modifier strip `te_je_modifier_strip`, Open Journal Entry), and the "?" to a Help page: `te_help_button` for a header, `te_help_row` for a host with none |
| `te_systems_window.gui` | (additive, scripted widget) | The Timeline Extended window, the mod's own, Nation first (always open; `te_nation_tab.gui`), then a tab for each of the mod's systems on three of vanilla's five-slot `tab_buttons` strips: the Space Race, Grand Monuments, the Colonial Empire and the Seabed, then the ten whose hosts are vanilla panels, each tab a body type on `te_system_tab_frame` that its host mounts too, and its launcher, a small sidebar button under Map List, whose root also holds the widget that takes the weekly copy of the ship construction in use. The strip, the selection templates and the tab mounts are generated (`te_systems_window_generated.gui`). Registered in `gui/scripted_widgets/te_systems_window.txt`, so it replaces nothing; see [Creating Standalone Panels](#creating-standalone-panels) |
| `te_systems_window_generated.gui` | (additive, generated templates and types) | The Timeline Extended window's selection templates, strips, tab mounts and the Space Race tab's per-milestone frames, written by `scripts/generators/gen_te_systems_window.py` from its `TABS` registry; never edit it by hand |
| `te_trade_partner_tooltips.gui` | (additive) | Per-partner goods-breakdown tooltip used by `market_panel.gui` |
| `te_widget_library.gui` | (additive, type library) | Shared `te_ui_*` types (Space Race UI pass design § 13): `te_ui_popup`, the shell every popup derives from; `te_ui_columns_three` and `te_ui_columns_two`, the full-screen layouts' fixed 520 columns, 30 apart (wide-mode spec § 9.4; the Census Data window's Demographics tab is the first on them). The rest of the panels' shared types move here one system at a time |
| `te_world_events.gui` | (additive, type library) | World Events (`docs/systems/mod_systems/world_events.md`): the popup `te_world_events_popup`, with the calendar, a card for each recurring event (bids, chances, standing instruction) and the Past Hosts and Winners page |
| `tooltip.gui` | Tooltip widget | Custom tooltip content |
| `topbar.gui` | Top bar (the HUD's treasury row) | The Banking cycle's phase as one icon after MONEY: two `### TIMELINE EXTENDED` blocks, the line `te_banking_topbar_readings = {}` and the bar's declared width, 705 widened to 765 so the alerts sit after the phase (gotcha #34). The type is in `banking_dashboard_widget.gui`. Vanilla's copy is kept as `test_fixtures/vanilla_gui/topbar.gui`, and `test_topbar_banking.py` fails on any other change. Top bars are a common target for UI mods, so this is a likely collision (`system_panels_feasibility.md` § 7.4) |
| `treaty_draft_panel.gui` | Treaty drafting | Vanilla 1.15.1 plus the quantity, company and building-type article inputs (marked TE) |
| `treaty_panel.gui` | Treaty view | Vanilla 1.15.1 plus the same three inputs shown on a signed treaty (`quantity_generic_article`, `company_generic_article`, `building_type_generic_article`) |
| `zzz_extra_goods_texticons.gui` | (additive) | Custom goods text icons |
| `zzz_te_pa_texticons.gui` | (additive) | Private Actors' holdings as text icons (`@te_pa_open!` …), for the grant popup's ceiling rows |
| `zzz_te_service_workers_texticons.gui` | (additive) | The Service Workers' text icon, borrowed from the politically unaligned (`docs/systems/mod_systems/service_workers.md`) |
| `te_infantry_minimum_widgets.gui` | (additive file) | the two infantry shares an army is held to (`te_army_infantry_rules`), above the unit groups in `military_formation_panel.gui` |

Scripted GUIs (`common/scripted_guis/`): `te_construction_market_scripted_gui.txt` — public/private construction ratio slider with +/- buttons and shift/ctrl/alt click modifiers. `st_res_scripted_gui.txt` — one `op`-parameterized handler per Strategic Reserve good, plus the panel's two reserve-wide buttons. `banking_dashboard_scripted_gui.txt` — the banking policy dashboard's handlers. `un_chamber_sguis.txt` — the UN chamber's tooltip builders (called only through `ExecuteTooltip`) plus its vote/propose handlers. `te_history_scripted_gui.txt` — the history charts' marker tooltip. `te_demog_sguis.txt` — the Demographics tab's read-only gates, each asking whether a family of census figures exists yet (no GUI scope can); four are country scope (called with `GuiScope.SetRoot( GetPlayer.MakeScope ).End`) and three are state scope, for the state panel's subtab (`GuiScope.SetRoot( State.MakeScope ).End`). One handler file per journal-entry widget added in the second widget wave, each holding that widget's `op`-parameterized action handlers plus its read-only yes/no and tooltip-builder handlers: `cultural_hegemony_sguis.txt`, `space_race_sguis.txt`, `colonial_empire_sguis.txt`, `global_warming_sguis.txt`, `covert_warfare_sguis.txt`, `nuclear_program_sguis.txt`. In all of them a control's `visible` never depends on a saved scope reaching `is_shown` (gotcha #22): action visibility comes from scope-free handlers, and display-only handlers that branch on `op` fail open.

Journal-entry widgets are **additive**, not overrides: a `.gui` under `gui/journal_entry_widgets/` is attached to a JE with a `widget = { gui = "..." name = "..." container = "custom_widget_container_N" }` block and renders inside vanilla's `journal_entry.gui` slots, so it costs no panel replacement. `custom_widget_container_1` sits above the status description, `_2` between the status description and the scripted-button grid, `_3` below the button grid. `_4` sits in the description column below the progress conditions (it moved there in 1.15); `_5`–`_7` are further down the panel. Mounting anything in `custom_widget_container_buttons` (new in 1.15) hides vanilla's scripted-button grid, so a widget that draws its own buttons goes there. Keep content within `@panel_width_minus_20` (520 px) — the existing widgets use a 480 px text column plus a `margin = { 20 8 }`. The current widgets (add a row here when a journal entry gains one):

| File | Journal entry | Purpose |
|---|---|---|
| `covert_operations_widget.gui` | `je_covert_warfare` | the sections as types (`te_covert_*`) and the two named roots that compose them, whose two composers the Military panel's Covert tab also instances: the overview (under the "?"; standing, funding, Tradecraft tier and a recent catch as icons; operation slots as lit/dimmed icons; capacity and Tradecraft bars), the live sections (Operations: the shared detection factors, then one row per running operation with its icon, phase, detection, priority stepper and Stand down; Funding, with the stepper and a Funding Levels table; Agent Networks, one row per network led by the target's flag, with its strength, bar and trend; Counterintelligence); and the Help page's body (How Covert Warfare Works) |
| `strategic_reserve_widget.gui` | `je_strategic_reserve` | the panel as types in one order: overview, four of Banking's cells (the hub with its flow cap, goods blocked full or empty, purchases, sales income); the inventory, with the step size and reset-all buttons beside the adjustment step, and one `te_st_res_good_row` per good (fill bar with stock-band markers, status, a policy icon that opens the settings, the rate between its buttons) that expands into its figures, a fill-by-month history chart and a collapsed Policy Settings subsection; the Help page's body (How the Strategic Reserve Works) |
| `banking_dashboard_widget.gui` | `je_banking_cycle` | the banking sections as types: the overview (the entry's bars, the readings as icon cells), Active Policies, Monetary Policy (the dial block), Available Interventions |
| `banking_history_widget.gui` | `je_banking_cycle` | the banking history charts as a type, in one shell, open by default in both hosts |
| `banking_layout_widget.gui` | `je_banking_cycle` | the one order of the banking sections for both the journal entry (its named roots) and the Budget panel's Banking tab; also the Help page's body (How Banking Works) |
| `un_chamber_widget.gui` | `je_united_nations` | the General Assembly's sections as types (`te_un_sec_*`): the session card and ballot, delegations, proposals, missions, mandates, obligations, exposure, the archive, how standing works |
| `un_authority_widget.gui` | `je_united_nations` | the authority sections as types: why authority is moving (pillar bars with last-month trends, the ladder, the powers, the ledger), how it works, the history chart |
| `un_overview_widget.gui` | `je_united_nations` | the overview: membership, tier, crisis, standing, authority and target, members' share pies, Security Council flags, agencies |
| `un_layout_widget.gui` | `je_united_nations` | the one order of the UN's sections for both the journal entry (its named roots) and the Diplomacy panel's UN tab; also the General Assembly's session strip |
| `cultural_hegemony_widget.gui` | `je_cultural_hegemony` | one type per section and two composers, also instanced by the Society panel's Hegemony tab: the overview (tier, world rank, exported model, benchmark alert, share pie with a trend arrow, the three leading powers as flags), then open by default the top-10 leaderboard built in script, the programmes (funding stepper, four programme rows), the pull breakdown (a bar per component) and the political-models pie, then the share history chart; and the Help page's body (How Cultural Hegemony Works) |
| `space_race_widget.gui` | the nine `je_space_race_*` | the milestone panels as types, and two per milestone (`te_sr_<m>_overview`, `te_sr_<m>_status`) that the Timeline Extended window's Space Race tab instances too; two named roots per entry: an overview (under the "?"; state, setback risk, the first, progress bar, the programme as eight icons, one of them four-state; colonization's worlds pie), the live sections (Mission Control: approach, funding, setbacks, estimate, profile; Rivals); the Help page's body (How the Space Race Works, with How Solar Colonization Works); Rivals as up to five estimate rows (a band and a marker, the rival passed to the script values by `AddScope`); and two sections only the window's tab mounts, Space Powers and Orbit, which read the player and other powers' capitals, never an entry |
| `colonial_empire_widget.gui` | `je_colonial_empire` | the colonial empire's sections as types (`te_ce_sec_*`) and their one order, also instanced by the Timeline Extended window's Colonial Empire tab (`te_ce_status_sections`, `te_ce_reference_sections`): the overview (band, programmes, what holds the entry, the stability bar with where it is heading and a line at the next band's edge, completion clocks in the top band, the condemners' and supporters' prestige pie; the bar is drawn here, so the entry attaches the bars-on-top marker), Colonial Holdings (the territories and the colonial subjects from a monthly snapshot, each row with its own buttons passing the row's state, `AddScope( 'ce_state' | 'ce_capital', State.MakeScope )`, then Planned Full Decolonization), why stability is moving (the terms as pillar bars), the great-power pressure roster, three programme rows, two history charts; the Help page's body (How the Colonial Empire Works) |
| `global_warming_widget.gui` | `je_global_warming` | the climate sections as types (`te_gw_*`) and their order: an overview (Banking's cells for the tier, the penalty, market role and the treaty; a temperature bar with a projection stretch and a next-threshold line, the yearly emissions table, share and cut pies), the eight mitigation policies as rows with world adoption counts nested, the top five emitting countries with annual, share and cumulative emissions (a datamodel over the viewer's `gw_te_top` list of their capitals), two history charts; the Help page's body (How Global Warming Works) |
| `nuclear_program_widget.gui` | `je_nuclear_program` | the programme half's sections as types (`te_nuclear_sec_*`): the programme (funding stepper, production rate, time to the next warhead, first device), the nuclear taboo with its chart, delivery and defence, the nuclear-powers leaderboard |
| `nuclear_deterrence_widget.gui` | `je_nuclear_program` | the deterrence half's sections as types: the crisis and our moves, the posture with its doctrine and readiness/authority choices as collapsed subsections, forces, at home, reputation |
| `nuclear_overview_widget.gui` | `je_nuclear_program` | the overview: programme state, warheads, crisis, credibility, the posture as three icons, the taboo as a bar with its target and trend (icons: `docs/systems/nuclear_gui_icons.md`) |
| `nuclear_layout_widget.gui` | `je_nuclear_program` | the one order of the nuclear sections for both the journal entry and the Military panel's Nuclear tab, and the entry's named roots (overview in container 1, programme above the native bar in container 3, live sections in container 4); the Help page's body (How Nuclear Weapons Work) |
| `te_history_chart.gui` | (type library) | reusable `te_history_chart` column-chart types, usable from any JE widget |
| `grand_monuments_widget.gui` | `je_grand_monuments` | also instanced by the Timeline Extended window's Grand Monuments tab: the overview (monuments by status as lit or dimmed icons, Hard Times while it holds), National Effects (a step bar per stepped total, approval and fading-legitimacy tables), Our Monuments (one row per monument: status icon, grandeur, the three choices while contested) and the Help page's body (How Grand Monuments Work); the sections are types (`te_gm_sec_*`) composed by `te_gm_status_sections` behind two named roots |
| `te_tax_overview_widget.gui` | `je_tax_code` | the legislated tax code's sections as types, also instanced by the Budget panel's Tax Code tab: the overview (Banking's `te_banking_ov_cell` boxes: the code and its version with the next change and the snapshot date on hover, the draft and whether it is blocked, the bill under debate and whether it can pass, the passed bills, the promises failing or binding, each row only while it has something to show), the enacted code (a row per tax with its rate, since-when on hover and any expiry, the taxed goods as icons, the two reliefs and the relieved states) and the history (the ring's eight entries newest first with the code version each made, collapsed); all of it on the 17/20/16 type ladder through `te_tax_fontsize_*` templates; every number a guarded `te_tax_view_*` value read from `GetPlayer`, every state-dependent row gated by a scope-free `te_tax_show_*_sgui` |
| `te_tax_layout_widget.gui` | `je_tax_code` | the one order of the tax code's sections for both the journal entry (its three named roots; the overview root adds Open Budget) and the Budget panel's Tax Code tab (`te_tax_status_sections`, whose `draft_summary` block the tab empties, and `te_tax_reference_sections`); also the Help page's body (How Tax Legislation Works) |
| `te_tax_workbench_widget.gui` | `je_tax_code` | the tax code's workbench: Draft a Reform, then Changed Since Drafted with Accept (`te_tax_cmd_draft_rebase_sgui`) when the enacted code has moved, and the draft in six nested accordions (`te_tax_subsection_header`): income, land and head, and consumption (with the goods catalog nested, grouped by goods category with each good's icon) as instrument rows (`te_tax_instrument_row`: law in the commencement month, draft, steppers, change; the instance's datacontext is the op-coded `te_tax_step_<key>_sgui`, click one step, shift-click to the limit, right-click to revert); relief, editable, with Choose States and a Name/Drop row per candidate state (a datamodel over `Country.MakeScope.GetList('te_tax_dr_relief_candidates')`, the state passed to `te_tax_relief_state_sgui` by `AddScope('te_tax_st', …)`); customs, under the customs option (the generated per-category rows, import and export levels as vanilla's tariff icons with steppers for the market's owner, "Set by" its owner for a member, the Market-panel note under the plain option); and Dates, the commencement and expiry steppers; plus the draft summary (`te_tax_draft_summary`, the changes to accept and the revenue change, Review / Discard / Introduce or Revise), which the Budget tab draws in its `fixed_bottom` |
| `te_tax_review_widget.gui` | `je_tax_code` | the review of the draft, collapsed until the summary's Review opens it: one entry per changed tax, existing law's timeline over what the bill would make of it ("then reverts to" the scheduler's successor at commencement), the goods and relief it changes (who benefits on hover), each customs level it changes and any blocked by a treaty or the tariff cooldown, and the static revenue estimate as a table, per Budget line, of the law, the bill and the change |
| `te_tax_politics_widget.gui` | `je_tax_code` | the bill under debate (every passage condition as an open row gated by a `te_tax_show_pass_*_sgui` that repeats a line of `te_tax_can_pass`, the first holding the five-layer threshold bar; Pass / Revise Bill / Withdraw, Force Through while short, Move to Next Month under them; one card per interest group over `AccessPlayer.AccessAllInterestGroups` reading `InterestGroup.MakeScope.ScriptValue('te_tax_disp_ig_*')`, with vanilla's `ig_button` and the group's offer and Accept, whose handler takes the card's group by `AddScope('te_tax_ig', InterestGroup.MakeScope)`), the bill footer for the Budget tab (`te_tax_bill_summary`), the passed bills waiting to take effect (Move to Next Month and Drop for a held one) and the Promises section (one row per obligation slot: the group, what it promises and where it stands, Renegotiate once in force) |
| `te_tax_generated_rows.gui` | `je_tax_code` | generated by `scripts/generators/gen_tax_code.py`: the goods catalog's toggle rows (under a heading per goods category, each with the good's icon) and the review's goods lines, one per consumption-catalog good, the goods icon rows of the Enacted Code and the passed bills, and the customs rows, one type per goods category with a row per tradeable good, and the review's customs and blocked lines; every good's name carries itself as a hover |
| `te_map_room_picks_generated.gui` | `je_te_map_room` | generated by `scripts/generators/gen_journal_map_picks.py`: the Map Room's picks (`te_jmap_pick_row`), a collapsible section per group by theme, each a header and rows of `te_jmap_pick_button`s, a group or row whose maps share a gate hiding with it (#1974) |

**The state view uses the same idiom, from its own type library.** `gui/te_state_panel_widgets.gui` holds the types; `states_panel.gui`, a full-file override re-merged every vanilla patch, holds only instances.
- Rows root on `State.MakeScope.ScriptValue(...)`: the JE widgets' `JournalEntry.GetCountry.MakeScope` doesn't exist in the state view.
- Vanilla's status grid is a `wrap_count = 2` flowcontainer of 260 px `state_panel_status_item_small` tiles (10 + 70 icon + 10 + 160 text + 10), and it pairs items by count, not by width, so each row is as tall as its taller tile. The mod's tiles stay out of it: they are `te_state_tile`s (10 + 60 inset icon box + 10 + 170 text + 10) in `te_state_tiles`, two vertical flows of 260 after vanilla's grid and decrees, so a short tile never waits on a tall one beside it. A new tile is one `te_state_tile` in the column whose height it balances (`docs/systems/mod_systems/state_and_nation_panels.md` gives the split); the full-width cards (Grand Monument, tourism) follow the columns.
- Put a tile's readings in its `rows` block as `te_state_tile_row`s (92 label + 74 value, the one split every tile shares), not as `\n`-stacked lines in the name loc; a name as the value is a `te_state_tile_word_row`, a line across the column a `te_state_tile_line`. `test_state_tiles.py` budgets every English label and value against the game font's glyph widths.

## GUI 3-way merge across vanilla patches

When a vanilla patch updates a GUI file the mod overrides, hand-merging is rarely needed — `git merge-file` resolves most cases automatically. The pattern:

```bash
# Stage vanilla's pre-patch and post-patch versions
git -C ~/src/vic3 show <OLD_REF>:game/gui/<file> > /tmp/<file>.old
git -C ~/src/vic3 show <NEW_REF>:game/gui/<file> > /tmp/<file>.new

# Take the mod's current (pre-patch-based) override as the work copy
cp gui/<file> /tmp/<file>.work

# 3-way merge: base = vanilla pre-patch, ours = mod, theirs = vanilla post-patch
git merge-file -p /tmp/<file>.work /tmp/<file>.old /tmp/<file>.new > /tmp/<file>.merged

# Exit code 0 = clean merge, copy to mod; non-zero = N conflicts to resolve
echo "Conflicts: $(grep -c '<<<<<<<' /tmp/<file>.merged)"
```

`gui/topbar.gui` also has its base committed, as `test_fixtures/vanilla_gui/topbar.gui`: after merging a patch into it, replace that file with the new vanilla copy (BOM kept), or `test_topbar_banking.py` fails. `gui/goods_panel.gui` and `gui/add_consumption_tax_menu.gui` have theirs too, as `test_fixtures/vanilla_gui/goods_panel.gui` and `add_consumption_tax_menu.gui`, byte-for-byte vanilla (no BOM, unlike the overrides): `test_tax_code_bypass.py` fails when the installed game no longer matches them, so merge the patch into the override and replace the fixture together. `gui/pop_browser_panel.gui` has its base as `test_fixtures/vanilla_gui/pop_browser_panel.gui`, byte-for-byte vanilla too: `test_demographics_census_window.py` fails when the override differs from it outside its `### MOD: Demographics tab` blocks, and, on a machine with the game, when the installed file no longer matches it.

For the 1.13 migration this resolved 14 of 17 GUI overrides cleanly; the giants (`right_click_menu.gui` 4845-line vanilla diff, `military_formation_panel.gui` 5012-line) had only 0 and 4 conflicts respectively.

**1.15.1 (2026-11-11): the first merge on an exact base, and what a clean merge still hid.** The mirror held 1.15.0 and 1.15.1, so the nine overrides vanilla changed were 3-way merged: eight with no conflict and an identical delta proof, and the market panel by hand (vanilla rebuilt the Trade tab around a world market hub filter and moved its charts below the filters; the mod's three chart blocks now follow vanilla's). One merge was clean, passed the proof and was still wrong: the mod showed the formation panel's settings section for armies only, and 1.15.1 put a fleet checkbox (Auto-replace lost ships) inside that section, where the mod's gate would have hidden it for good. **After a merge, read every mod `visible` or `enabled` gate against the lines vanilla added inside the container it gates.** The proof compares the mod's delta, so it cannot see a vanilla addition the delta swallows. Vanilla also began passing two new blocks (`text_margin`, `binding_period_tooltip`) from files the mod doesn't override into types it does, so an override left stale would have dropped them: a changed override is never optional.

**1.15 (2026-11-05): no 1.14.5 base, so the military, diplomacy and politics overrides were rebuilt, not merged.** With no 1.14.x in the mirror, eight overrides (`military_formation_panel`, `panel_military`, `politics_panel_overview`, `power_bloc_formation_panel`, `power_bloc_panel`, `right_click_menu`, `treaty_draft_panel`, `treaty_panel`) became vanilla 1.15.0 with the mod's hunks re-applied. Each hunk of `difflib` on (1.15, override) was sorted by `git blame` on its override-side lines: lines from a feature commit (#542, #589, #593, #787, #836, #845, #1140, #1215, #1255, #1325, #1330, the heir-education rework, and `f644f96f6`'s company inputs) are kept, and lines from a vanilla merge or copy (`9e9a5d438`, `b34b97d1e`, `776ece52f`'s 1.14.2 merge, `03fbc53a7`'s 1.14.5 rebuild) or present in 1.13.9 are stale. A line in 1.13.9 that the blame puts on a feature commit is still vanilla: that commit copied it. Proof per file: the non-blank changed lines of diff(1.15, result) equal those of the kept hunks; then no type, template or block another mod GUI uses may have gone, and every mod type must still sit at depth one in its `types` block. Three files had taken no vanilla change since 1.13.9 (`politics_panel_overview`, both power bloc panels), so there the 1.13.9 diff showed the mod's hunks directly. Layout deviations stay only with a reason in the file header: the mod's mobilization groups hold up to ten options and its principle groups five levels, so their grids go one a row. Each rebuilt file's header says what differs from vanilla.

**Resolving conflicts:**
- Conflicts cluster at indentation/nesting boundaries when vanilla restructured a panel. The mod's intent (the "<<<<<<< work" side) usually goes inside the vanilla post-patch wrapper.
- For a textbox/widget that was *moved* by vanilla, take vanilla's new position and keep mod-added attributes.
- For a section vanilla *deleted entirely* (e.g. `commander_panel.gui` was deleted in 1.13), delete the mod's override; the panel content typically moved into another file (in that case, into `military_formation_panel.gui`).

**When auto-merge produces visually-broken output**: the mod may have customized a structure vanilla heavily restructured (e.g. mod's `production_methods.gui` wrapped a `fixedgridbox` in a `scrollarea` that broke when vanilla resized parents in 1.13). Take vanilla post-patch as the new baseline and re-apply only the mod's *intent* (e.g. a 3-line `visible = "[Not(EqualTo_string(ProductionMethodGroup.GetKey, 'pmg_maintenance'))]"` filter rather than a 90-line `scrollarea` wrapper). Faster and less brittle than hand-resolving deep nesting conflicts. But list every intent before dropping a wrapper: that `scrollarea` was one too. Without it the type rows' fifth PM group onward ran under the action buttons, and it went back in as gotcha #38 describes.

**Bulk-running** for all overridden files at once:

```bash
mkdir -p /tmp/gui_merge
for f in gui/*.gui; do
    name=$(basename "$f")
    git -C ~/src/vic3 show "<OLD_REF>:game/gui/$name" > "/tmp/gui_merge/$name.old" 2>/dev/null || continue
    git -C ~/src/vic3 show "<NEW_REF>:game/gui/$name" > "/tmp/gui_merge/$name.new" 2>/dev/null || continue
    cp "$f" "/tmp/gui_merge/$name.work"
    git merge-file -p "/tmp/gui_merge/$name.work" "/tmp/gui_merge/$name.old" "/tmp/gui_merge/$name.new" \
        > "/tmp/gui_merge/$name.merged" 2>/dev/null
    ec=$?
    conflicts=$(grep -c '<<<<<<<' "/tmp/gui_merge/$name.merged" 2>/dev/null || echo 0)
    printf '%-40s exit=%d conflicts=%d\n' "$name" "$ec" "$conflicts"
done
```

**1.15: rebuilt without a pre-patch base (the economy panels, 2026-11-05).** No copy of vanilla 1.14.5 was left (the mirror holds 1.13.9 and 1.15.0), so eight of the economy panels (`budget_panel`, `building_browser_panel`, `building_details_panel`, `goods_state_panel`, `market_panel`, `production_methods`, `states_panel`, `pops_overview`) were rebuilt as vanilla 1.15 with the mod's hunks re-applied; `goods_panel` had its 1.14.5 fixture and a plain 3-way merge. List the `difflib` hunks of diff(1.15, mod) and mark each one a mod feature (it names `te_` types, mod loc or scripted GUIs, or `git blame` traces it to a feature commit) or stale vanilla (its mod side is 1.13.9's text, or lacks a vanilla line the mod's copy never had). Apply the feature hunks to 1.15 and prove the result: the non-blank changed lines of diff(1.15, rebuilt) are exactly those hunks. A 3-way merge on 1.13.9 is then a cross-check; it gave the same file for six of the eight (`market_panel` up to trailing whitespace), and one conflict each in `production_methods` and `states_panel`. Three lessons:
- A 3-way merge on a base older than the mod's copy reads a vanilla line that copy never had as one the mod removed, and drops it. In `states_panel.gui` that was the market tile's goto `datacontext = "[State.GetMarket]"`, absent from every version of the mod's file; the rebuild keeps it.
- A hunk that re-indents vanilla's lines under a mod wrapper (the PM strips' `scrollarea`) carries the old vanilla text along. Compare the wrapped lines, stripped of indentation, with 1.15's: that caught 1.15's new `PRODUCTION_METHOD_OPTIONS_BULK_ENTRY` in `production_methods.gui`.
- A `blockoverride` vanilla adds for a block the mod's redefined type no longer has (`pms_slot_sizes`, which `building_details_panel.gui`'s scrolling `condensed_building_information_pms` dropped) does nothing, and the engine doesn't say so; `check_gui_lint.py` warns.

## Seeing a GUI in the Running Game

Probed on 1.15.2 with `-debug_mode`, in a `game_qa` session on the country-select screen (2026-11-23, run `20261123T221454Z`). The harness verb built on these, `python3 -m game_qa gui-show TYPE`, shows one type from your checkout alone in the game and returns a full-resolution crop (the `game-qa` skill; design `docs/superpowers/specs/2026-11-23-gui-preview-design.md`).

- **`gui.createwidget <file> <widget>` opens any top-level widget of a mod's `.gui` file**, named by its path from the mod root and its `name` (`gui.createwidget gui/te_qa_preview.gui te_qa_preview`); `gui.clearwidgets` removes every widget so created. Neither answers in the console. A wrapper window with `datacontext = "[GetPlayer]"` drew the mod's `te_tax_overview_panel` with the played country's data.
- **A `.gui` edit hot-reloads within a second**, unlike a script edit (40-90 s with this mod). An open widget rebuilds when its own file changes, but **not when a type it uses changes in another file**: recreate it (`gui.clearwidgets`, then `gui.createwidget`) to see a type edit. A `.gui` file added mid-game to a loaded mod folder was picked up too.
- **A broken `.gui` file reloads silently**: an unclosed brace logged nothing in `error.log`, `debug.log` or `gui.log`. Parse it yourself (`paradox_file_parser`) before trusting a quiet log.
- **Each reload logs `Unlocalized text '<text>' at gui/<file>:<line>`** in `error.log` for every `text =` that is not a loc key; `raw_text` takes the same bindings and logs nothing.
- **`gui.debug`, then `gui.debug.drawall`, outline every widget's box** (each answers `Enabled`; `gui.debug` toggles). `drawall` alone draws nothing.
- **A `window` does not grow with a `resizeparent` flowcontainer whose content lays out late** (live, 2026-11-23, `gui-show`'s first run): it kept the size the flowcontainer had before an instanced type's autoresized text laid out, and the type drew outside it. A flowcontainer carrying the background itself (`using = Window_Background`) grew round all of its content.
- **`Window_Background` draws its background 23 by 17 units inside its widget** (`margin = { -23 -17 }` in vanilla's `windows.gui`): pad content by more than that, or it overhangs the background.
- **A type shown where its bindings have no context logs every frame**: a Country-reading type under a journal entry's datacontext logged `FetchData failed` hundreds of times a second and the window stopped answering for over 10 s.
- **A `trigger_on_create = yes` state's `on_start = "[GetVariableSystem.Set( 'k', 'v' )]"` works in a created widget**, and a second widget's `Clear` clears it (live, 2026-11-23).
- **A window that opens pickers takes a key of its own, and is instanced before them** (the Fleets window, live 2026-11-25). `te_popup` holds one popup at a time, so a window shown on it closes under the first picker its buttons open and does not come back. Show the window on its own client-side key instead (`sr_fleet_focus`), put its instance before the pickers' in `te_popups` (a later sibling draws over an earlier one, dim and all), add the key to the root's `visible`, and hide the window's two close buttons while `te_popup` exists (`visible` in its `popup_close` override, which sits in both buttons): the picker's click-outside then closes the picker alone, and the window is there again with the choice made (both seen). Escape should do the same, a hidden button taking no shortcut: **not yet tried**. A picker needs no change, so the same picker still opens from the panel with no window under it. The window may open only popups instanced after it: one drawn under it hides the window's close buttons with nothing in reach, so hold the window's openers to a list in a test.
- **A type takes its size as a block when one host needs it narrower**: `block "pc_size" { size = { 114 46 } }` in the type, `blockoverride "pc_size" { size = { 90 46 } }` in the instance; the same for a child's `max_width` (`te_sr_posture_choice`, live 2026-11-25). The other instances keep the default.
- **`gui.setscale <s>` rescales the game's UI live** (not the console): at 0.5 a 560-unit window was 258 px on a 3840x2160 screen, and 1.5 restored the owner's scale.
