# War Aid: play-test list

System: `docs/systems/mod_systems/war_aid.md`.

## Self-checks

| Name | OK means | If BROKEN |
|---|---|---|
| `war_aid` | A payment script signed still stands a month later and its money can be read | Look for `TE_WAR_AID refused`, then at whether the AI left the treaty (the mark's score). Fallback: pay with `add_treasury` each month, which the AI's budget doesn't count |

## To look at

1. The 2026 start, Ukraine, January to September: the `TE_WAR_AID month` lines. Does the aid stay in the treasury, or does `borrows_without_it` grow with `gets`?
2. The same game: no payer's treaty is signed and ended month after month (`signed` and `ended` lines for one giver).
3. The same game: no aid for the RSF or Sudan, no payment from China to Ukraine, and a `month country=UKR` line from January.
4. After a peace: no War Aid Payment is left, and the largest payers hold an obligation.
5. A civil war in a country that gets War Aid: what happens to the payments.
