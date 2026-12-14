# State panel play-test checklist

What the next play-test should look at in the state panel: the Overview's tiles and the Local Affairs tab. In-game
checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline
gate and adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck
through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** Open one of your own states with firms or locals, a Grand Monument, trophies and a regional bloc,
  then a foreign state.
- **Logs.** Read `debug.log`, not `error.log`; a GUI property that fails to parse is logged there.

## Local Affairs tab and tile rebalance (2026-12-14)

- **Sixth tab.** "Local Affairs" sits after Information and the six buttons fit the panel's width in English, German,
  Spanish, Russian and Chinese (the German label is *Lokales*).
- **Sections fold.** Private Actors, Grand Monuments, Trophies and Tourism each show a header with one chevron, start
  folded, open on a click, and stay as left when the state changes. Each header's right-hand summary reads sensibly:
  "Firms 5 · Locals 6", "5 (238 Grandeur)", "Construction site", the trophy count, the two tourism percentages. A
  state with none of a section's content shows no header for it (Tourism always shows).
- **Private Actors section.** Ask a Firm comes first; "Ask an Organization to Open a Local (N)" is folded and N matches
  the rows inside; a laboratory row's hover ends with the whole-country throughput note.
- **Trophy and monument rows.** A Short row is one line at 510 wide ("Royal Palace of Kumasi — the gold regalia
  (2 Grandeur)" does not wrap), with its buttons on the line under it.
- **Tiles.** Overview ends with the tiles; the left column is Local Climate, Arable Land, Dynastic Wealth, then the
  optional tiles; the right is Regional Bloc, Power Grid, Migration Crowding, Homeland Dynamics. The columns' heights
  look balanced in an ordinary state.
- **Local Climate.** No "None" rows; the hover lists the readings that are None.
- **Regional Bloc tile.** Shows the bloc's own name (the same name as the Map Room's hover), the seat on hover, and its
  arrow opens that bloc's page in the Private Actors window (own states in a bloc only).
- **Power Grid tile.** Its arrow opens the Timeline Extended window on Power Grids (own states only).
- **Map buttons.** Dynastic Wealth, Migration Crowding, Power Grid and Regional Bloc each open the Map Room on their
  map mode; the button sits at the tile's top right without covering the title or the arrow.
