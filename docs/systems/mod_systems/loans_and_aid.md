# Loans and Aid Between Governments

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Loans and Aid Between Governments

One government lends another money, to be repaid with interest, or pays for new industry in another country. Built on December 25, 2026, from the 1946 start's list of missing systems (candidate 9), as a proposal, and **switched off**: `te_ln_on` in `common/scripted_triggers/te_ln_triggers.txt` is `always = no`. Played once, by the AI in a 1946 game to January 1956 (December 25, 2026).

Files, all `te_ln_*`: triggers, values (every figure), effects (the variables are listed in the header), buttons, messages, on_actions, the decision and `events/te_ln_events.txt`. The two articles are in `common/treaty_articles/129_te_loans_and_aid.txt`, the entry in `je_te_government_loans.txt`.

With the switch off, a monthly pulse drops the records a game with it on left behind (`te_ln_clear`); no money moves.

**Every payment is one sum taken from one country and given to another.** `test_loans_and_aid.py` holds which four effects may move money.

## What It Extends

| Already there | What this adds |
|---|---|
| Swap Line (article 111), a revolving line in a currency crisis | A loan in peacetime, for any use, paid back on a schedule |
| Lender of Last Resort (112), Debt Receivership (114) | Nothing changes. They answer a default; this is lent before one |
| Vanilla Money Transfer (05) and Take On Debt | A transfer that comes back with interest. A plain gift stays Money Transfer |
| The eight aid articles | They give a capacity (arms, technology, food). Economic Aid pays into the investment pool, where the recipient's own investors build with it |
| Foreign investment | No ownership passes to the donor |
| Monetary Policy | A lender asks its own market rate (`te_rate_paid_pts`) plus a point, so a country the markets charge 8% can borrow at 4% from one they charge 3% |
| Debt restructuring (`banking_debt_effects.txt`) | Repudiation carries a restructuring's own modifiers, by the share of GDP |
| Creditors' Consortium, the UN emergency loan, the banking rescue | Unchanged. The rescue is called a loan and is never repaid; giving it a record here is a possible follow-up |

## The Loan

`te_government_loan` is one-time and not renegotiable, because renegotiating runs `on_entry_into_force` again and would lend twice. The sum (1% to 10% of the borrower's GDP) moves at signing, and a record opens on the borrower: `te_ln_lender`, `te_ln_left`, `te_ln_rate`, `te_ln_part`. The debt is not the treaty and outlives it.

| Rule | Figure |
|---|---|
| Repayment | 240 monthly parts of the principal, plus interest on what is left, from the next month |
| Interest a year | the lender's own rate plus 1 point, 2% to 9%, fixed at signing |
| A lender's loans together | at most 5% of its GDP |
| In default | nothing is paid; the interest joins the balance, up to 1.5 times the sum lent (`te_ln_most_owed`), and the lender can forgive the debt |
| At war with the lender | nothing is paid and no interest runs |
| The lender is gone | the debt lapses |
| The borrower is gone (annexed) | the debt goes with it, and the lender is told |

A country owes one government at a time. A loan from another lender must cover the old balance and pays it off at signing. An AI subject lends to nobody but its overlord. There is no grace period by treaty: with one, a chain of loans, each paying off the last, would be free money.

The entry (Loans Between Governments) has three buttons for a debtor. **Pay It Off** needs the reserves. **Ask for Better Terms** works once a loan, and the lender picks five more years, 25% off, or no. **Repudiate the Debt** costs 50 relations, 5 to 25 infamy and a debt restructuring's modifiers (under 2% of GDP, under 5%, more), and no AI lends to that country for ten years. It is barred for the first two years of a loan (`te_ln_age`, 2027-01-01): a country could borrow 10% of its GDP and refuse to repay it the same day. A lender has **Forgive a Debt** while a debtor of its is in default (`te_ln.2`, the three largest): the debt goes, and relations rise by 40.

## The Aid

`te_economic_aid` moves a twelfth of the year's sum (1% to 4% of the recipient's GDP) each month from the donor's treasury into the recipient's investment pool, or its treasury under a command economy. It stops in the donor's default. A treaty that holds nothing else is ended by the recipient's pulse when its term is up. One with no binding period runs until somebody leaves. The least was 0.25% until 2027-01-01, for the same leverage. Two countries have one such treaty at a time. A donor that leaves before the term pays what breaking a Money Transfer costs (5 to 20 infamy, 10 relations). The recipient is under the donor's leverage while it runs. The article costs the donor no influence: at 10 a treaty, a great power's AI, which keeps its influence spent, got only the first three of ten accepted offers through.

**Announce an Aid Program** is a decision for a major power or better with debt under 25% of its limit, once in ten years. The donor picks war-hurt or indebted countries (2.5% of their GDP a year) or its friends (1.5%); up to 20 are asked, the poorest first, until a year of the offers would pass 1% of the donor's GDP. A country the engine wouldn't let the donor sign with (`can_create_treaty`) isn't asked, and a program that could ask nobody can be announced again after a year. Each yes is its own four-year treaty. The AI donor gives only this way and never proposes the article.

## A Companion Mod's Starting Loans

For a loan paid out before the campaign: on the borrower set `te_ln_new_sum`, `te_ln_new_rate`, `te_ln_new_months` and `te_ln_new_wait`, save the lender as `scope:te_ln_creditor`, and call `te_ln_record`, which moves no money. `te_ln_open` is the same with the money. `te_ln_new_wait` is months in which nothing is due and no interest runs.

- **The American loan to Britain**, agreed December 1945: 9% of Britain's GDP at 2%, 600 payments, first due December 1951 (a wait of about 65 months from July 1946).
- **The Marshall Plan**, April 1948 to 1951: about 264 basis points a year of each recipient's GDP on the 1946 start's figures, over 46 months.

The 1946 start's own stand-ins for both stay until the owner decides on this system.

## Before Switching It On

[`testing/loans-and-aid-playtest.md`](../../testing/loans-and-aid-playtest.md). Two adversarial reviews (24 findings) changed the first version; what they settled is in the rules above.
