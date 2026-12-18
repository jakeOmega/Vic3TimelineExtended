# Colonization pace: play-test

Colonial growth half again vanilla's and a new AI score for Colonial Affairs (a Workshop report, 2026-12-01; `docs/systems/mod_systems/ai.md` § AI Institution Scores: Colonial Affairs). `test_colonization_pace.py` checked the defines against vanilla's and the four scores offline. What the game does with them was not checked.

## How to run

An AI-only observer run from 1836 with the AI probe on (`docs/testing/ai-probe-runbook.md`), to 1914 at least, and a player game as a colonial power for the first checks. The baseline is the run of 2026-12-01 on main (`runs/20261201T102948Z`): 259 decentralized states in 1836, 201 in 1860, 146 in 1880, 116 in 1890, 87 in 1899.

## Checks

3. **The AI's funding.** In the probe's yearly snapshots, AI countries with a colony growing hold Colonial Affairs at its cap in most readings from 1860 (the baseline: below the cap in 74%). The probe's `colony_growth` now reads in thousandths, not 0.0.
4. **Letting it go.** By the 1960s, AI countries with Decolonization and no colony growing have lowered Colonial Affairs, most to 0, unless they hold Neocolonialism or a Colonial Offices principle.
