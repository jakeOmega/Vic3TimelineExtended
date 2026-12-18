# The grant picker: privileges and liabilities as icons, with a confirmation popup

The picker the privileges spec (`docs/superpowers/specs/2026-12-07-pa-privileges-design.md`, status line: "The grant
picker is not built: each grant has its own buttons") left for later, as the owner asked for it on 2026-12-08.

- **Status:** designed 2026-12-08; built on branch `pa-grant-picker`.
- **Written against:** `main` at `daf949d3e`.
- **Marks:** "(owner)" is the owner's answer of 2026-12-08; "(call)" is mine, for the owner to check in the PR.

## 1. Why

A firm's page shows its grants as a card of text: an Entrenchment and Burden line, a line a grant held, and five rows
of text buttons (Grant a Council Seat, Negotiate Oversight, Impose Golden Share, ...). The owner asked for "a grid of a
couple rows of icons, one per type of privilege, on the actor details page. When one is clicked, it pops up a
confirmation page that shows both the immediate and long-term effects of it. It should show what those effects are
for your particular laws and have a breakdown of relevant numbers when applicable."

The buttons' hovers say what a grant does, but give its upkeep at its base ("more or less under the laws in force")
although the script holds the figure under the laws (`te_pa_gen_pv_upk_<id>_<axis>`), and say nothing of what the grant
does to the actor over the years: Entrenchment, Boldness, Favor's resting level, Burden and the price of undoing it.

## 2. The owner's answers (2026-12-08)

| Question | Answer |
|---|---|
| Immediate and long-term | Three parts: **On granting**, **Each year while it holds**, **As it ages** |
| A liability with two modes (Special Oversight, Golden Share, Compulsory IP Licensing, an organization's Oversight) | Side by side in one popup, with **Negotiated** and **Imposed** as concepts "so players know that they apply when you do/don't have favors" |
| Icons | Placeholders first; once the GUI looks right in game, paint them and wire the picks (lower priority) |
| Laws | The laws in force: each figure under them, the laws that move it on hover; no what-ifs |

## 3. Approaches

- **Generated from the grants table (chosen, call).** `gen_private_actors.py` already writes every grant's figures
  from `private_actors_config.PV_GRANTS`. It also writes the picker's GUI (one file), its per-grant figure strings
  (the generated loc file) and the "after" values (the generated values file), from the table and a small display
  table beside it. A grant added to the table gets its tile and its popup, and a test holds the two tables together.
- **Hand-written per grant.** Fourteen popups of about thirty lines each in `te_pa_widgets.gui`. Simpler to read, but
  each grant's generic rows (upkeep, Favor, Entrenchment, revocation) would be written fourteen times and drift.
- **The popup inside the page.** A nested window in the page's item would inherit the row, but rests on a window
  inside a scroll area, unproven, and would scroll with the page. A popup in `te_popups` on its own key, over the
  window, is the Fleets window's proven shape (its pickers over it, seen in game 2026-11-25).

## 4. The grid

The card keeps its subheading and its Entrenchment and overmighty lines. The grant lines, the "none held" line (the
dimmed tiles say it) and the five button rows give way to two rows of tiles, each under a small heading that links its
concept:

| Actor | Privileges | Liabilities |
|---|---|---|
| Firm | Monopoly Charter, National Champion, Council Seat, Procurement Contract | Special Oversight, Golden Share, Compulsory IP Licensing, Cartel Rent Levy |
| Organization | Legal Recognition, Patronage Appointments, State Media Access | Special Oversight, Targeted Throttling, Proscription |

- **A tile** is 114 × 132, four to a 480 row (4 × 114 + 3 × 8); an organization's three sit in the first three
  slots, left-aligned under the row's heading, which is left-aligned too, so each slot sits where a firm's does
  (as built, against the centring first planned). Its icon (44) in an inset box (52), as the overview's boxes; under it the
  grant's concept name at 16 in a box of 108 × 46, two lines at most ("Compulsory IP Licensing" is the longest, 23
  letters, about 200 at 16: two lines of 106; a line at 16 is 22 high, and a box of 40 cut each name to one line in
  game, 2026-12-08);
  under that one status word. The era name, up to 53 letters, is the popup's title and the tile's hover, not the
  tile's caption (call: style rule 3, nothing ends in "...").
  **Amended 2026-12-08**, with eight grants a side (the privileges spec's § 7.3 amendment): a side's tiles wrap into
  rows of four under its one heading (`gen_private_actors.PV_TILES_A_ROW`), and no word of a concept name may be wider
  than the box, since a word does not wrap: Regulatory Self-Governance's tile reads Regulatory Autonomy and the
  Extraterritorial Charter's Overseas Charter ("Self-Governance" is about 120 at 16).
  **Amended 2026-12-09** (the owner: "I was hoping to have the era-localized name be in the button - e.g. Standing
  Procurement"): the tile's caption is the grant's name in our era (`te_pa_pvgen_<id>_name`), not its concept's. A name
  too long for two lines at 16, or with a word wider than the box ("Extraterritorial", "Self-Regulation"), shrinks to
  12 (`fontsize_min`) before it elides, as vanilla's tab labels do.
- **States** (style rule 4: lit when it exists, dimmed when not):
  - held: the icon at full colour on a gold-edged box, the word its years ("4 years"), or its mode for a two-mode
    liability ("Negotiated", "Imposed") and "Covert" for a covert one;
  - not held: the icon dimmed, the word "Available" while its button would be valid, "Unavailable" in grey while not.
- **Hover:** held, the grant line's hover as today (`te_pa_pv_line_<id>_tt`, nothing lost); not held, its era name, its
  concept's text and why it is unavailable where it is.
- **Click** opens the popup on that grant: `GetVariableSystem.Set('te_pa_pv_pick', '<id>')`. A tile is a button for
  the player's own actor only (`te_own_country_only`, and not for an observer); another country's page draws the
  tiles with no click, its covert grants hidden as today.

## 5. The popup

`te_pa_pv_popup`, a `te_ui_popup` in `gui/te_popups.gui` after the Private Actors window, on its own client-side key
`te_pa_pv_pick` (the grant's id), shown only while the window is (`te_popup = pa_actor`). While it is open the window's
close buttons hide (the Fleets window's rule), so Escape and a click outside close the popup alone. Every opener of the
window and its list's switch buttons clear the key, so a reopened window never shows a stale popup. 760 × 820, content
660 wide. Its body is the window's own datamodel of the country's rows, the item shown whose actor the focus names,
under which one section a grant shows, on the key's value: so it reads the row as the page does.

**The head:** the icon at 64, the era name at 20 (its concept on hover), "Privilege" or "Liability" (concepts) and the
actor's name, and a status line: "Held for N years", with the mode or "Covert" where it has one, or "Not held".

**The three parts** (owner), each a ruled heading over a table of rows, label left and figure right, each figure's
breakdown on its hover (style rule 5). What each holds by case:

| Case | On granting (on imposing / on revoking / on lifting) | Each year while it holds | As it ages |
|---|---|---|---|
| Privilege, not held | Favor it pays (or "none: paid within ten years"); who resents it and by how much; the Charter's and Recognition's own Favor and Connections | Upkeep on each axis under the laws, the base and the law price on hover, with the engine's breakdown of the law modifier (`GetModifier.GetValueWithBreakdownFor`); legitimacy where a law charges it; its effects (the grant's rows); Favor's resting level now → with it | Entrenchment now → with it (and at fifteen years); a firm's Boldness from Entrenchment now → with it; the overmighty line where it would cross it; what revoking it would cost at first, and that it doubles by fifteen years |
| Privilege, held | What revoking costs now (the row's Grievance, Favor, approval), and that its effects end | Its upkeep now; its effects | Its part of Entrenchment now and at fifteen years; what revoking will cost at fifteen years |
| Liability, not held | Imposed: Grievance or militancy, Favor, approval at once; Negotiated: nothing at once | Shared: its effects; then per mode: upkeep (authority only while imposed), and Negotiated's Favor a year | Imposed: Burden now → with it, and its Grievance a year (firm) or militancy (organization) now → with it; Negotiated: nothing builds; oversight's exposure ramps over its first year |
| Liability, held | Lifting costs nothing (Lift the Ban wins Favor once in ten years) | Its upkeep now, its mode's charge; its effects | Its part of Burden while imposed |

**Two modes** (owner): after the head and the shared rows, two columns of 320, **Negotiated** and **Imposed**, each a
concept, with what differs and its own button at its foot.

**Buttons** at the foot, centred, each the existing scripted GUI with its existing hover (its reasons and its effect,
`IsValidTooltip` and `ExecuteTooltip`): Grant, Revoke, Negotiate, Impose, Lift (and Recognize, Ban, Lift the Ban), and
Cancel. A click acts and closes the popup. Greyed with its reasons as today; the popup still opens on an unavailable
grant, so a player can read what it would do (call).

## 6. The figures

- **Under the laws:** `te_pa_gen_pv_upk_<id>_<axis>` already applies the law price (`country_pv_<id>_cost_mult`, held to
  `te_pa_pv_law_floor`); the row reads it live through a row-scope wrapper. The hover names the base, the price and the
  laws (the modifier's breakdown).
- **"With it":** a new privilege has a tenure factor of 1, so Entrenchment with it is E + its weight (1 or 2); a coerced
  liability adds its weight to Burden. The generator writes actor-scope values for E + 1, E + 2, B + 1 and B + 2, and
  the curves at them (Boldness's `te_pa_bd_entr_value`, the resting level's `te_pa_fv_rest_value`, a firm's Burden
  Grievance `te_pa_pv_burden_griev_value`, an organization's Burden militancy `te_pa_ml_burden_value`) by copying each
  curve's body from its hand-written file with its input renamed, so a retuned curve regenerates its copies.
- **Favor at grant:** the grant pays its `te_pa_gen_pv_gfv_<id>` unless its stamp (`<var>_fv_month`) is within
  `te_pa_favor_again_years`; a row value says which.
- **Live or stored** (style rule 5, calls to action read live): the buttons' validity and the tiles' "Available" read
  live; every figure that only describes reads the row's copy or a live value, as the page does.

## 7. Concepts

Two new: **Negotiated** ("the actor agrees to the liability: it costs Favor each year at the actor's turn and builds no
Burden; when Favor runs short, an event asks whether to enforce it or let it lapse") and **Imposed** ("the liability is
forced on the actor: Grievance or militancy, Favor and approval at once, authority upkeep, and its weight on Burden").
The Liability concept links both.

## 8. Not in scope

- The tab's one line per country and the budget line (§ 11 of the privileges spec) are unchanged.
- No what-if laws (owner).
- The painted icons are a second step, after the in-game check (owner).
- Another country's page shows the tiles read-only, as its card did.

## 9. Checks

`check_gui_lint.py`, `gui_reference_audit.py --strict`, `button_reason_audit`, `test_private_actors_window.py`
(widths), `test_pa_privileges.py` (the display table against `PV_GRANTS`; every grant a tile and a popup section; the
generated ladder copies match their sources), the generator's freshness check, and `preflight.py`. In game, by
`game-qa`: the grid and the popup by `gui-show`, then on a save with grants applied. Play-test items in
`docs/testing/private-actors-playtest.md`.
