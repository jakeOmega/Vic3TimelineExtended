# Inheritance second-wave events: play-test list

The second wave of generation events (2026-10-25; `docs/superpowers/archive/specs/2026-10-08-inheritance-laws-design.md`
§ 11; `docs/systems/mod_systems/inheritance.md` § Inheritance). They passed the offline gate. In-game checks don't gate a merge
(CLAUDE.md, "In-game checks"); the play-test before a release works through this list. Nothing here rests on an
unverified engine fact, so there is no self-check.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main` once merged).
- The events are rare: 10% a year after a generation under the law (`te_inh_law_recent` lapsed), or 25% a year once
  the Endowment has been held five years. They share one yearly pool (`te_inh_generation_events`), so when two or
  three qualify at once each comes a little less often, and never two in one year. The console shows each: `event inheritance_events.14` (its trigger still
  applies).

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

Item 1's effects OK (Estate Audits and −3, Hidden Estates and +5, on the capital's and the national Dynastic Wealth). The 20-year timing was not run.
