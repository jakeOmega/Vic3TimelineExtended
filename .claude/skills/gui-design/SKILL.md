---
description: Design a new panel, tab, window or popup for the Vic3TimelineExtended mod, or rework how an existing one looks - optionally as a mock-up the owner comments on before anything is built - with a checklist of what makes a good GUI here (concepts, short text, icons, what the player can do). Use whenever the user asks to add, design, redesign, lay out, declutter or polish a panel, tab, section, window, popup or tooltip layout, asks for a mock-up, or when a new system needs a UI. Not for how a widget is written (docs/guides/gui_modding_guide.md) or for looking at one in the running game (see game-qa).
---

# Designing a GUI

This skill is the order of work and a checklist. The rules and their reasons are in the guides:

- `docs/guides/gui_style_guide.md`: the house style. Read it whole before designing a panel.
- `docs/guides/gui_review_lessons.md`: what vanilla does, the faults that keep coming back, and "faults" that are documented design. Read it before reworking an existing panel.
- `docs/guides/gui_modding_guide.md`: how to build each piece, and the engine's gotchas. Search it; it is long.
- `docs/guides/tooltip_style_guide.md`: tooltips, concepts and labels (the `event-text` skill is the order of work for text).

## The order of work

1. **Write down what the player comes to the panel for**, in two lists: what they check, and what they can do. The first list is the overview, and the second is the buttons. Anything in neither list is a hover, a Help page topic, or not needed.
2. **Pick where it goes** (style guide, rule 9): a tab in a vanilla window, a tab or section in the Timeline Extended window, or a popup. Look at the nearest existing panel of the mod and of vanilla, and reuse their types.
3. **Consider a mock-up** (next section).
4. **Build it** from the shared types, each section as a type of its own, then run `python3 scripts/analysis/check_gui_lint.py` and the panel's layout tests.
5. **Go through the checklist below**, with the longest names, a new game's empty state and a late game's large figures in mind.
6. **Say in the PR whether anyone has seen it in the game.** A look needs the owner's yes to a launch (the `game-qa` skill; `gui-show TYPE` draws one type alone).

## A mock-up first, for something new or large

**Suggested, not required.** It is worth it for a new panel or window, or a redesign that moves most of a panel. Skip it for a new row, a wording change, a fix, or a section that copies one the mod already has.

The luminaries and World Events mock-ups (December 2026) are why. The owner's comments on them changed what was shown, what an action cost, whether an event was needed and what a choice meant, all before any script existed.

How to make one, with the game's colors, type and shapes: `references/mockups.md`. What makes it useful:

- **Draw the whole interaction**: the panel, the popup a button opens, the tooltips that carry the reasoning, and the alert or event that sends the player there.
- **Draw every state**, not only the busy one: empty, not unlocked yet, greyed out with its reason, ours and another country's.
- **Use the real words**: existing concept and modifier names, and hover breakdowns that add up by the formula the script will use. Say which numbers are placeholders.
- **List your own choices** when you hand it over, so the owner can overrule them.
- **It is the spec afterwards.** Record its link in the system doc, and say in the PR where the build differs.

## The checklist

These are strong guidelines, not laws: break one for a good enough reason, and say why in the PR. A line that says "usually" is looser, and needs less of one (owner, 2026-12-22).

**What the player can do**
- The available actions are visible without a hover, each beside the thing it acts on. Its label says what it does.
- A choice shows its cost, its effect and its chance before the click. A choice with a downside on each side says both; if one option has no reason to be picked, fix the design.
- What can't be done now is shown greyed with the reason on hover, not left out. The reason names what would fix it. On cooldown, the button itself shows the time left.
- Something that needs the player soon is a top-bar alert that names the biggest reason and opens the panel, as in vanilla. An event should be for a decision or a real occasion.

**Text**
- Game terms are concepts, in vanilla's or the mod's existing names (`[concept_x]`; "Technology Research Speed", not "research speed"). A new term gets a concept.
- "Label: value", one fact a line. No sentence where a figure, an icon or a table will do.
- Explanations of the system live in concepts and the Help page, not in the panel.
- A reason says it is one: "Biggest reason: Freedom to publish (25 behind)", not a bare comparison of two laws.
- A raw internal figure becomes something the player can judge, such as a percentage, with why it matters on hover.
- A tab that other countries' panels also show can't say "we" or "our".

**Icons and visuals**
- Each status, category and repeated item has an icon, with a small word under or beside it. Column heads may be icons alone, explained on hover, as vanilla's are.
- Reuse the icon the game already gives a thing. A placeholder is fine, listed in the system's `docs/systems/*_gui_icons.md`.
- Progress is a bar, a share is a pie, related figures are a table. A bar has a label or a hover that says what full means.
- A total that comes from many places lists them, largest effect first (style guide, rule 5).
- Green is good for the player and red is bad, whichever way the figure moves.
- The option in force is drawn pressed in a bright frame, never greyed (review lessons, § "Showing which option is in force").

**Layout**
- Each column answers one question (where we stand, what we choose, what the world does), and the columns should be about the same height.
- What matters most is at the top. A list that can grow usually goes at the bottom of its column, with its section's buttons above it, and it folds.
- Tiles and rows of one kind share one anatomy and one height. A button that comes and goes has a fixed slot of its own.
- Two groups that mean different things have a divider the eye catches.
- A long list can be sorted, starts with the most important rows, and folds the rest behind "Show All (N)".
- A section with nothing in it is its heading and one line, or hidden.

## What past redesigns taught

From pull requests that changed how a panel looks rather than what it does:

- **Don't guess which options are rarely used.** Ten grants went behind a "More" row (#2805), and the owner had every one put back after playing with it (#2817). Folding an explanation or a history is safe; folding choices is a question for the owner.
- **A name on one line gets cut.** Firm names were put on one line (#2578) and wrapped to two again a day later (#2585). Budget for the longest name first.
- **A bar without a label misleads.** The rosters' currency bars were removed because a share of a cap read as a balance (#2578).
- **Close detail, keep the answer.** A closed section still shows its headline: the total, the goal held, the amount (#2475, #2482).
- **Say an empty state once.** A new game's Banking history drew eight frames, each with the same sentence. Now one line says it (#2043). Idle sections shrink the same way (#2581).
- **A confirmation popup is a ledger, not prose**: label and right-aligned figure, signed and colored, Cancel on the left and Confirm on the right. It opens on terms the player can afford (#2639, #2642, #2676).
- **Show what is blocked.** The Privatize popup left out buildings it couldn't take, and the owner couldn't tell why nothing was on offer. Now they are listed, greyed, with a short reason (#2647).
- **Take the control out of the grid.** One cell with a button under it made its whole row taller; the controls moved to a fixed row below (#2029).
- **Let sections flow.** An anchored section keeps its first place when the one above it grows, and is drawn over (#2897, #2911; modding guide gotcha #52).

When a redesign teaches something new, add it to the guide it belongs to, or here if it is about choosing a design.
