# War Aid: play-test list

System: `docs/systems/mod_systems/war_aid.md`.

## Self-checks

| Name | OK means | If BROKEN |
|---|---|---|
| `war_aid` | A payment script signed still stands a month later and its money can be read | Look for `TE_WAR_AID refused`, then at whether the AI left the treaty (the mark's score). Fallback: pay with `add_treasury` each month, which the AI's budget doesn't count |

## To look at

1. After a peace: no War Aid Payment is left, and the largest payers hold an obligation.
2. A civil war in a country that gets War Aid: what happens to the payments.

Seen in the 2026 games of 2027-01-01 (runs 36 and 37): aid reaches Ukraine and goes to its army, nobody pays either side in Sudan, and China pays nothing.
