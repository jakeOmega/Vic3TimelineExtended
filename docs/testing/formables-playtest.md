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

## Regional unions need ten-year partners (2026-12-31)

Every constituent must be the founder's subject, ten years in its bloc, or with it in a ten-year-old organization at 50 Each
(`te_union_long_partner`), for players and the AI, in the formation and in the unification play.

1. A long AI run past Decolonization: which regional unions form, and when. None by 2000 would mean the rule, or the AI's 75% cohesion
   and outside great power on top of it, asks too much; the North American Union in the first years of the technology, too little.
2. As the United States with allies in no bloc of yours: the Atlantic Union's unification play can't be started, and the
   Nation Formation screen names the powers that fall short. Whether the engine shows that list is unverified.
