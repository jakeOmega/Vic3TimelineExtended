# Renewable Investment and the Clean Power group: play-test checklist

What the next play-test should look at in the Renewable Investment climate policy and the `bg_clean_power` building
group behind its construction bonus. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the
play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own
section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The Climate panel's policy row for Renewable Investment (needs Clean Energy Technologies and
  0.5 °C of warming; the console's `event te_debug_gw.1` option j adopts all nine policies), the Budget panel's Breakdown tab, and a
  hydro, nuclear, fusion or renewable plant's building panel.
- **Logs.** Read `debug.log`, not `error.log`.

## A fixed running cost and a Clean Power child group (2026-10-20, owner)

Renewable Investment no longer forces subsidies on Renewable Energy Plants. It cost 0.5% of GDP a year until the section below
(`renewable_investment_cost_modifier`), gives Renewable Energy Plants +20% throughput and the four clean generators
+25% construction efficiency through their own group `bg_clean_power`, a child of `bg_power`.

| Check | Expect | If it fails |
|---|---|---|
| **Treaty 109.** Sign Emissions Reduction as the source. | The row appears within a few days. | A policy with no cost: the declaration's gate does not see the policy modifier the treaty's `on_entry_into_force` adds. |

## A subsidy on what the plants sell (2026-12-31, owner)

The bill is a tenth of the value of the plants' electricity and £50 a week for each million people, in place of 0.5% of
GDP; the policy no longer cuts industrial emissions by itself. In a 2026 start, with the policy in force for two months:

| Check | Expect | If it fails |
|---|---|---|
| **The bill follows the plants.** America's Climate Policy row in the Budget Breakdown, against its Renewable Energy Plants' electricity in the building panels. | About a tenth of their sales, plus £17,000 a week of grants: about £500,000 a week in all at the base price, less where electricity is cheap or plants are short of staff or goods. | Only the £17,000: the state modifier `state_te_renewable_power_add` isn't read. A sixth less than a tenth of the sales: it doesn't follow throughput, so multiply by the plant's. |
| **The AI keeps it.** The countries that open with the policy, after two years. | Few drop it, and none for debt that the subsidy alone caused: Britain, Germany and Denmark pay more than before. | Raise the debt lines, or cut the share of sales. |
