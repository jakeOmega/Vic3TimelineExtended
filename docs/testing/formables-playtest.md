# Formables play-test checklist

What the next play-test should look at in the mod's formable countries and the events that follow their formation
(`common/country_formation/te_formable_countries.txt`, `events/te_formable_formation_events.txt`). In-game checks do
not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and
adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through
with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Forming India fast.** A save from the decolonization era with India (`BHA`) formed is quickest; otherwise form it
  from the console as an Indian major power that holds the core.
- **Logs.** Read `debug.log`, not `error.log`.
