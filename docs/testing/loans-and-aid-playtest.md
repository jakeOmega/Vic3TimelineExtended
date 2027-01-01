# Loans and Aid Between Governments: play-test

The system is `docs/systems/mod_systems/loans_and_aid.md`. It is off (`te_ln_on`); a test build sets it to `always = yes`. 

**Seen in a 1946 game to January 1956 (December 25, 2026):** six countries accepted one aid program in April 1951, and five stayed marked as aided until their four years ended; the sixth, North Korea, had lost its war by the next count in July. A staged loan from Sweden to Finland was paid down. The AI made one loan by itself, from Morocco to Tunisia, both French protectorates, so an AI subject no longer lends to others. The records stayed after the switch went off; they are cleared now, and the second game left none.

**And in a second one (December 25, 2026):** the AI made no loan in ten years. America announced one program in March 1954; ten countries accepted, and only Britain, Iceland and China, the first three, got their treaty (`te_ln_aid_treaty` OK for Britain, no treaty error). America's influence was near nothing that winter, so the cost of 10 a treaty is the likely cause. The article now costs none, countries the engine would refuse aren't asked, and a refusal is logged. Unplayed.

## Self-checks

| Line | Broken means | Fallback |
|---|---|---|
| `te_ln_aid_treaty` | An accepted aid offer made no treaty with an amount, so no aid arrives | Keep the pledge as variables on the recipient and pay from `te_ln_month` without a treaty |

## Look for

- **How often the AI lends.** Read the `TE_LN loan` and `TE_LN program` lines of `debug.log` in an observer game from 1836 to about 1960. No loan at all, or every country in debt to another, means the AI's scores in `129_te_loans_and_aid.txt` are off.
- **Every accepted offer becomes a treaty.** No `TE_LN aid refused` line. One with plenty of free influence means the cause is something else: read what the article's gates ask of that pair.
- **A large sum arrives whole.** Lend 10% of its GDP to a country whose gold reserves are nearly full. If the treasury's limit cuts the sum, the money is lost, and it should then arrive in parts.
- **An aid treaty ends with its term.** After four years the treaty is gone and nobody's infamy or relations moved.
- **A revolution on either side.** A borrower's winner still owes, and a lender's winner is still paid.
- **The switch off again.** Load a save with a loan after setting `te_ln_on` back to `no`: the entry closes, nothing more is paid, and a month later no `te_ln_` variable is left on a country.
- **An aid treaty drafted with no binding period pays.** Aid arrives each month and the treaty stays until somebody leaves (`binding_period > 0` in `te_ln_aid_month` is read from the engine's docs, not seen).
- **A donor that breaks its aid treaty early** gains at least 5 infamy, and one whose term runs out gains none.
