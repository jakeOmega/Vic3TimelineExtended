# Grand Monuments: the monument policy, upkeep and prestige, play-test checklist

What the next play-test should look at for the policy pass (spec
`docs/superpowers/archive/specs/2026-10-23-gm-policy-prestige-design.md`, plan
`docs/superpowers/archive/plans/2026-10-23-gm-policy-prestige.md`). In-game checks do not gate a merge (CLAUDE.md, "In-game
checks: self-checks and the play-test list"): the PR lands on the offline gate and this is what only the game can show.
A fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work".
- **Start a game in 1836** with the Grand Monuments rule on, as Egypt (seven steps of standing grandeur, no regime
  monuments) or Greece (the Parthenon). Keep a save from a game before this change for the rank comparison.
- **Logs.** Read `debug.log`; grep `TE_SELF_CHECK` and `TE_MONUMENTS`.

## Self-checks

| Line | Means | If BROKEN, take the fallback |
|---|---|---|
| `TE_SELF_CHECK OK/BROKEN gm_education_reaches_states` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T205322Z: Public Education's modifier on the journal entry reached the capital: its education access rose by 0.017, the steps give 0.017; OK in all 5 runs that read it, 2 fixtures since 2026-12-11) | Once a game, a month after a country under Public Education with at least one step first had `gm_national_education` on its journal entry (a scaling modifier `je_grand_monuments` declares since #1404): OK when a state of that country reads the education access the modifier gives. The line prints both numbers. | The engine doesn't pass a JE-held modifier's `state_*` field to the states. The fallback (design `docs/superpowers/specs/2026-11-06-scaling-modifiers-design.md` § 7, call 7): the four national keys with `state_*` fields (`gm_national_education`, `gm_national_sig_liberty`, `gm_national_sig_olympic`, `gm_national_sig_heroes`) go back to the country as plain `add_modifier`s. Delete their four `scaling_modifiers_while_active` blocks from `je_grand_monuments.txt`, and in `gm_country_refresh`, after `gm_compute_totals`, remove each from the country and add it again with its variable as the multiplier when that is above 0.001 (the shape of the pre-#1404 `gm_add_national`, on the country instead of the entry; with the last monument gone the totals read 0, so the refresh leaves them off); give each its own row in `scripts/generators/gen_nation_tab.py`. Four boons carry `state_*` fields too (`gm_boon_centenary`, `gm_boon_faith`, `gm_boon_tech_athletic`, `gm_boon_tech_naturalist`): move them the same way, added while their countdown variable exists. |

## Checks

| Check | Expect | If it fails |
|---|---|---|
| **The AI.** Run ten years and look at a few AI countries' policies. | Low-legitimacy AIs on State Ceremonial, AIs with a Tourism Industry beside a monument on Open, low-literacy AIs on Public Education, the rest on Cultural Promotion. | |

## The panel after the GUI audit (2026-10-27, issue #1210)

| Check | Expect | If it fails |
|---|---|---|
| **Carry It Off's infamy** (GM-11) on a trophy on display and on a monument beside another. | The figure on hover matches the infamy gained. | Off by the form's share on a secondary: `gm_mon_disp_take_infamy` reads `gm_mon_tr_start` and `gm_mon_tr_age`. |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

`gm_education_reaches_states` OK (education access rose by 0.017, the steps give 0.017).
