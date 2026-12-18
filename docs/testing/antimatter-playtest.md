# Antimatter as a good: play-test list (2026-12)

What only the game can show about the antimatter good (phase 1). In-game checks don't gate the merge (CLAUDE.md, "In-game checks"). Use a late save, or the QA harness with a country given `antimatter_production`, `aneutronic_fusion`, `space_elevator` and `compact_fusion_reactors`.

| # | Check | Expect | If it fails |
|---|---|---|---|
| 1 | Warship module goods (probe) | A country with no other antimatter buyer queues one Antimatter Battleship on the default design and one on a design with high guns and propulsion. `c:TAG.market.mg:antimatter.market_goods_buy_orders`, read weekly, is higher for the second: the engine pays for the modules' `construction_goods`. | Same for both: only the hull's 20 is bought (as supply ships, `scripting_best_practices.md` § supply ships). Move the module antimatter onto the hull and record the lesson. |

## Phase 2 (2026-12-17)

| # | Check | Expect | If it fails |
|---|---|---|---|
| 8 | Strategic Reserve row | With `antimatter_production`, the reserve shows an Antimatter row whose icon renders and name fits; storing moves the market's Antimatter buy orders; the stock loses about 5% a year. | No row: the unlock trigger. No movement: the hub-flow modifiers (`goods_input_antimatter_mult`). |
| 9 | Io's antimatter | A base with Self-Replicating Miners and levels at Io makes about 0.5 Antimatter a week per Io level (the building's output); a base with none at Io makes none. The Bases view's "Antimatter from Io" line matches. | Antimatter everywhere: `sr_ebase_mix_antimatter_penalty` is not applied (`sr_eb_apply_mix`). Negative output: the multiplier went past -100%. |
| 10 | Containment-Grade Antimatter | Privatize Facility levels to Yoyodyne Propulsion (Privatize on its page lists the Facility); once the firm is prosperous, the Facility makes Containment-Grade Antimatter. Build Works never builds a Facility. | Not listed: `te_pa_pz_site_seen` refuses it. No prestige good: company-owned megaproject levels don't count; drop the prestige good. |
