# Lessons from the December 2026 GUI Review

What a review of every Timeline Extended tab against vanilla's panels taught, written for the next session that reviews or reworks a panel. The house rules are in [`gui_style_guide.md`](gui_style_guide.md) and the engine's gotchas in [`gui_modding_guide.md`](gui_modding_guide.md); this page is the method and the faults that kept coming back.

The review covered sixteen tabs of the Timeline Extended window (not Private Actors or Grand Monuments, which another branch was editing) on a copy of a 1998 save, at 3840x2160 and UI scale 1.5. Its fixes are PRs #2701, #2702 and #2703. A separate pass on the Private Actors tab and window the same week (PR #2698, 31 screenshots at 1920x1080) gave the section "Showing which option is in force" and the items marked (Private Actors) below. Seabed and Tax Code were not open in that save, so they were not reviewed.

## How the review was run

1. **Shoot every tab twice, and vanilla beside it.** Each tab in full screen and in the side panel, plus vanilla's Budget, Politics, Market, Companies, Power Bloc and Diplomacy panels on the same day. Consistency with vanilla is the first test, and it cannot be judged from memory.
2. **Write proposals with an id, the evidence and the change.** "A2, `crop_45`: the header reads 'Head Start Report' and the rows '3 monthsPartial'; give the two cells a gap." An id lets a second reviewer and the owner answer item by item.
3. **Have a second reviewer judge the proposals from the screenshots alone**, without the first reviewer's reasoning, and implement only what both agree on. A finding only one reviewer made is confirmed by hand before it is fixed.
4. **Check each agreed item against the code, the tests and the help page before changing it.** See "Faults that were not faults" below: about a third of the "likely bugs" were documented behavior.
5. **Look at each change in game before the PR, and say in the PR which ones were not looked at.**

What the second reviewer added was worth the cost. It found the same fault on tabs the first pass had not connected (the lower-case chart captions were on three tabs, not one), it corrected a color the first pass misread by cropping the shot at full resolution (orange concept links taken for red), and it did the arithmetic that located a suspect figure.

### Capturing, in practice

The harness recipe is in the game-qa skill and `python_tools.md`. What mattered here:

- One tab, full screen: `view set:te_qa_capture=yes set:te_systems_window_tab=<tab> set:te_systems_window_wide=yes set:com_open_window=te_systems_window`, then `hover 0.1125 0.544` to park the cursor off the panel, then `crop <l> <t> <r> <b> --settle --label <name>`. `crop` needs its four fractions; without them it takes no picture.
- A changed `.gui` file in the variant folder reloads in the running game by itself, in about ten seconds. A shot taken sooner shows the panel washed out in mid reload. Wait, close and reopen the window (`view clear:com_open_window`, then set it again), and then crop.
- A label's loc key may be shared. Search the `.gui` files for the key before rewording it: "Total" under Boldness was also Militancy's.
- A tab whose system is not open in the save falls back to the Nation tab. Check the header before reviewing a shot.
- To see a change in game without deploying, copy the changed `gui/` and `localization/` files into a variant folder and pass it with `--add-mod`. Rebuild that folder from `git diff --name-only` each time. A file left there from an experiment that was later reverted still loads, and shows a change the branch no longer has.
- A downscaled screenshot hides small things. Crop the region at full resolution before saying a cell is red, a figure is bold or two words touch.

## What vanilla does

Observed in the vanilla panels shot for this review:

- **A tab's name never breaks inside a word.** A two-word name wraps between its words at a smaller size.
- **Column heads are plain text or icons**, with the explanation on hover. No head is drawn as a colored link.
- **A fixed section has a banner header**, often with its total at the right. **A collapsible section has an arrow header.**
- **A flat and a percentage modifier of the same thing are two lines with the same label.** That is vanilla's form, so a panel that prints both is not showing a duplicate.
- **Full-screen panels leave the outer margins empty.** An empty left and right edge is not a fault.
- **Icon columns are explained by their hovers**, not by a word over each icon.

## Showing which option is in force

The Private Actors pass started from one complaint in the screenshots: on a row of mode buttons (Favor, Tolerate, Restrain) the setting in force was the one grayed button, so the current choice read as "unavailable". What worked, and what did not:

- **A view switch uses `down`, not `enabled`.** `default_button` and `default_button_action` are toggle buttons with a pressed frame. `down = "[<this view is showing>]"` draws the view in use pressed and bright, and every button stays clickable; a click on the pressed one sets the value it already has. The roster's Compact and Expanded, the charts' 1, 5 and 20 year buttons and the Grand Monuments views all work this way since #2698. Do not gray the view in use.
- **A button that must not be clicked while its setting holds needs a stand-in.** Its `enabled` comes from a scripted GUI's `IsValid`, which is false for the setting in force, and that is right: the tooltip then says why. But a disabled button grays and stripes everything inside it. An overlay drawn as a child of the button came out gray in game, and `disableframe` on the child changed nothing. `te_pa_current_mark` (`gui/te_pa_widgets.gui`) is a second button beside the real one: pressed (`down = yes`), under `highlighted_square_selection`, its word in `#v`, with no click. It shows on the test the real button hides on, and the row has `ignoreinvisible = yes` so the two take one place. Give the stand-in the real button's `datacontext` and `tooltip` so the hover is unchanged.
- **The selected row of a list gets a frame, not `enabled = no`.** A `highlighted_square_selection` icon shown for the open actor keeps the row as bright as the others. A grayed row is the hardest one to read, and it is the one the player is looking at.
- **Dim what cannot be used, not what is merely not in use.** The grant tiles were at 45% unless held, so everything on offer looked unavailable. Now a tile is dim only when it can't be granted.
- **Names in `#header` or `#v` (white, bold), section headings in `#title` (gray).** With both in gray, an actor's name was the faintest text on its own page.

Tests count these things. A stand-in repeats its button's scripted GUI, so a test that counts `GetScriptedGui('...')` or `size = { 140 28 }` in a type doubles. Change the count and say why in a comment beside it.

## Faults that kept coming back

Each of these turned up on more than one tab. When one is found, look for it on the other tabs before closing the item.

| Fault | What it looked like | The fix |
|---|---|---|
| Two cells with no gap | "3 monthsPartial", "64.1M Secured" under "People Status" | A right-aligned cell followed by a left-aligned one needs a fixed gap. Shrink a cell by the gap's width and put an empty `widget = { size = { 8 24 } }` between them, in the head and in the row. |
| A word repeated on every row | "Exposure +18" four times, and the name beside it cut to "..." | Say the word once in a column head. The row prints the figure, and the name cell gets the width. |
| Two facts on one line | "Outlying States: 92, Tax Capacity up to -8.6%" | One "Label: value" per line. A multiline row type takes `\n` in its loc, so this is often a loc-only change. |
| A tile alone beside an empty place | Two tiles each on their own row, the right half empty | Put the tiles that always show together, and leave the one that comes and goes alone in the last row. If the tiles read different countries, give the moved tile its own datacontext block. |
| A bare or misleading figure | A tile's third line "52"; a red "+0" | Label the figure ("Score 52"). A value that rounds to zero but still takes a color needs a decimal. |
| One label for two figures | "Stations: 374" and "Stations: £-3.32M a week" in one block | Name the second by what it is ("Balance:"), as the table beside it already did. |
| A box narrower than its column | List rows ending two thirds of the way across their section | A flowcontainer is as wide as its content. Give the row type `minimumsize = { 480 -1 }`. |
| Row text used as a heading | A bold white line over a group of rows | Use the tab's own subheader type (`te_sr_subheader`, `nd_subheader`), and title case. |
| Lower-case values and captions | "none received", "restraint", "one bar per month" | A value starts with a capital ("None received"). A chart caption is a sentence with a full stop. |
| A count that reads wrongly at one | "1 market leaders", "1 nations" | The "Label: N" form ("Nations: 1") needs no plural. |
| A row running under the scrollbar (Private Actors) | The Privatize popup's price cut off at the right | Rows in a scrollbox are about 20 narrower than the box. |
| A zero half printed (Private Actors) | "+0.20 Grievance, +0.00 Favor a year" | A `SelectLocalization` over three keys (both, the one, the other) on which half is not zero. |
| A good color on a bad rise (Private Actors) | Boldness terms green when they rose | `\|+=` colors a rise green. For a figure the player wants to fall use `\|=-`. |
| A figure far from its label (Private Actors) | "Market Power" at a card's left, "95" at its right | Put label and figure in one left-anchored horizontal flowcontainer with a small spacing. |
| A word that breaks mid-word | "Demographi / cs" in the tab strip | The engine breaks a single word before it applies `fontsize_min`. Start the text at the size that fits instead of asking the engine to shrink it. Size for the bold, selected state, which is wider. |

## Faults that were not faults

Before fixing a figure that looks wrong, read the head's tooltip, the tab's help page and the tests. These looked like bugs in a screenshot and were the documented design:

- **Budget Breakdown's Administration row showed £72.0M and 14.7%** where its neighbors implied 10%. A group's share counts its positive children only, while its amount is net, so that expanding a group never changes the shares. The help page says so.
- **Our own row in Nuclear Powers showed 32 warheads** against 40 in the overview. The table shows every arsenal as the world estimates it, ours included, and the head's tooltip says so.
- **"+999% now" in Next Windows** is a deliberate cap with a test behind it (`WINDOW_PREMIUM_SHOWN`).
- **Orange concept-link column heads and subheadings** ("Stealth", "Detection Risk") break the vanilla rule above, but an owner ruling keeps them, and a test names the ruling (`test_covert_layout.py`).
- **Top Emitters' shares added to more than 100%** because each is a share of net world emissions.
- **An organization's "Labor's Share 109"** beside a bar looked like a percentage past 100. The score's scale runs to 170 (Private Actors).

One that was a real bug, and how it showed: a ledger line read "begins works on a level of a building type ... for £0.00K over 0 months". Placeholder words and zeros together in one line mean a dead scope, not a formatting fault. Here the caller read `scope:te_pa_l_actor` after `te_pa_ledger_add` had cleared it. An effect that saves a scope under a shared name should expect a helper to clear it, and save its own.

Whether to change any of these is the owner's call. List them for the owner with what you found. Do not "fix" them.

A quick way to find a ruling: search the tests and the `.gui` comments around the widget for "owner". Comments such as "the owner, 2026-12-05" and test names such as `test_detection_risk_and_funding_stealth_are_concepts` record decisions that a screenshot review will otherwise undo.

## Working with the layout tests

Most panels have a test that holds their layout, and a small visual change usually needs a matching test edit:

- **Column lists.** A table's widths are listed in its test (`COLUMNS = [28, 120, 112, 40, 84, 8, 66]`). Add the gap there too.
- **Label budgets.** `test_space_race_labels.py` and its like find the textbox that holds a key and check that the text fits. Moving a label into another type (a row textbox to a subheader) means moving its entry to that type's line in the test.
- **Counts and comment text.** `test_global_warming_layout.py` counts how many widgets carry a block and matches the text of "### Row 2:" comments. Keep such comments in the form the test reads.
- **Generated files.** Tab names, fleet rows and site rows come from `scripts/generators/`. Change the generator and regenerate; `--check` must pass.

Run the two or three test files for the panel first (`python -m pytest -q -n 8 <files>`, a few seconds), and only then `scripts/preflight.py --changed --jobs 8`, which takes about fifteen minutes. Never run the test suite at the default worker count on this machine.

Other checks that a GUI change trips:

- **A new tooltip that embeds a concept's description** fails `long_tooltip_audit` or `loc_root_context_audit`. Write a short tooltip of its own.
- **New loc keys** must be sorted: run `python3 organize_loc.py` and commit what it rewrites.
- **A label the player guide quotes** needs the chapter edited and the PDF rebuilt (`scripts/build_player_guide.py`). On a rebase conflict in the PDF, take main's and rebuild.

## What was left

Not implemented, with the reason, so the next pass does not start from nothing:

- Cultural Hegemony shows our share as 83.4% in the dial and 83.1% in the table and pie. The dial is live and the table is the last monthly count. One source needs the stored figure for our own row.
- Power Grids' Grids list would be shorter behind "Show All" after five, as the Stations table is.
- Section header styles still differ between tabs (banner, arrow header, and Power Grids' grey title with a figure at the right), and Space Race shows two headers with a "?" each in full screen.
- Private Actors: the larger proposals of its brainstorm were not started. The grant popup shrinks to its content and has no grant name in its title bar, and long tile names break mid-word ("Reapportionm / ent").
- Units are written several ways ("a week", "/week", "/wk"), and some lists mix signed and unsigned figures.
