# Colonization pace: play-test

Colonial growth half again vanilla's and a new AI score for Colonial Affairs (a Workshop report, 2026-12-01; `docs/systems/mod_systems/ai.md` § AI Institution Scores: Colonial Affairs). `test_colonization_pace.py` checked the defines against vanilla's and the four scores offline. What the game does with them was not checked.

## How to run

An AI-only observer run from 1836 with the AI probe on (`docs/testing/ai-probe-runbook.md`), to 1914 at least, and a player game as a colonial power for the first checks. The baseline is the run of 2026-12-01 on main (`runs/20261201T102948Z`): 259 decentralized states in 1836, 201 in 1860, 146 in 1880, 116 in 1890, 87 in 1899.

## Checks

1. **The tooltip.** As a colonial power, the colonial growth tooltip shows incorporated pops / 1,000 × 0.000015 × 0.1 a Colonial Affairs level, between 0.0075 and 0.15 a day (vanilla's is two thirds of that), and a single colony grows at most 3% a day (vanilla 2%).
2. **The pace.** In the observer run, count the decentralized states left in 1860, 1880, 1900 and 1914 against the baseline above. Faster is the aim; Africa colonized by about 1914 would match history. If it is done by the 1880s, note which powers took most of it.
3. **The AI's funding.** In the probe's yearly snapshots, AI countries with a colony growing hold Colonial Affairs at its cap in most readings from 1860 (the baseline: below the cap in 74%). The probe's `colony_growth` now reads in thousandths, not 0.0.
4. **Letting it go.** By the 1960s, AI countries with Decolonization and no colony growing have lowered Colonial Affairs, most to 0, unless they hold Neocolonialism or a Colonial Offices principle.
5. **Uprisings.** Note the native uprisings (wars against decentralized nations) before 1900 against a vanilla-pace game if one is to hand: each colonized province adds tension, so more come sooner.
