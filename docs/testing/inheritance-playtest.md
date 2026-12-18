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

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 1 | The Hidden Estates | Under State as Universal Heir, 20 years after enacting it. Auditing shows Estate Audits (authority cost, fading) and lowers every state's Dynastic Wealth by 3; looking away raises it by 5 and shows Hidden Estates for ten years. | No event after 20 years: check `te_inh_law_recent` with `save_country_probe.py --var te_inh`. |
| 2 | The Empty Holding | Under Possession by Use. The commune's answer shows Repartitioned Holdings (agriculture −3%), the family's Holdings Kept in the Family (+5%) and displeases anarchist-led groups. | |
| 3 | The First Cohort | Five years after the Birthright Endowment is attached (`te_inh_endowment_years` counts the years). It comes once; repeal the Endowment and attach it again, and after five more years it can come again. | It comes twice in one tenure: `te_inh_first_cohort_paid` didn't hold. |
| 4 | Tooltips | Every answer that moves Dynastic Wealth says by how much; no line shows a raw key. | |
| 5 | One a year | Hold Freedom of Testation with Estate Duties for 25 years or more (or load the owner's 2002 Ottoman save, DAR). The Founder's Will and The Great Estates for Sale come in different years: in the save, the cooldown entries for `inheritance_events.4` and `.5` hold different day counts. | They still come the same day: the shared pool isn't the one rolling them (check `/on-actions/on_yearly_pulse_country`). |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

Item 1's effects OK (Estate Audits and −3, Hidden Estates and +5, on the capital's and the national Dynastic Wealth). The 20-year timing was not run.
