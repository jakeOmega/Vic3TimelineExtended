# Monetary Funds

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## What It Is

An international organization ([organizations.md](organizations.md)) whose members save together and lend to one that is deep in debt, on terms
it picks itself: purpose 11, with no other beside it, for any circle a founder picks. It uses the same container, window, rules, votes and AI.
`te_io_is_fund = yes` asks an organization, `te_io_rf_sits = yes` a country. The owner's idea (2027-01-01); the investment rights are the
owner's too, and every figure is a first proposal. Seen in a game of ten months from 1957 (2027-01-02,
`docs/testing/probes/monetary_fund_2027_01_02/README.md`): founding, a rescue, the vote, the rights given and ended, an AI rescued from default.

Founding takes International Exchange Standards, and a seat no influence. Names 1301 to 1305, 1309 and 1310, and motion 11's code 18
are its own.

**Not built:** loans for building (a development bank), a later rule of the same purpose rather than another one.

**Files:** `te_io_fund_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_guis`, `scripted_effects`, whose header lists every
variable), `te_io_mod_rf*`, `te_io_msg_rf_*`, `te_io_events.17` (five days after a default), the term that ends subsidies in
`te_subsidy_effects.txt`, and `test_te_io_fund.py`.

## The Money

- **Dues are its capital** (rule 15, at least the lowest; rule 16 has no meaning here). It asks for no more once its cash and loans come to
  five years of them (`te_io_rf_most`), and pays back what it earns beyond that.
- **Each member has an account** (`te_io_rf_c`): what it paid in. Every month all accounts are scaled to what the fund has (`te_io_rf_scale`),
  so interest and losses fall on all alike. A member that leaves takes its part of the cash, never of the loans.
- **Votes** go by account and a year of dues (`te_io_rf_raw`), so by GDP as it opens and by contribution as it fills.
- **A seat gives** -0.25 percentage points on the risk premium x strength, unless the member owes the fund, and +3% prestige to the largest
  contributor.
- Dues, repayments and what is paid back go through the month's sums, in the budget's International Organizations row. A part of a rescue goes
  straight into the treasury.

## A Rescue

A member of a year's standing may ask in default, or at 75% of its credit limit.

1. **The first part comes at once**, 1% of GDP, before any vote: an AI may declare bankruptcy 30 days after a default, and a vote takes three
   months. The terms take hold.
2. **The members vote** (motion 11, code 18, by simple majority). Refused, the terms end and the first part is a loan like any other.
3. **Six more parts**, half a year apart. From the third, each asks that the country borrowed in no more than three of the last six months
   (`te_io_rf_borrow_most`). One miss puts the part off half a year, a second ends the program. A fund short of cash pays less, or a month later.
4. **Repayment** over ten years at 3%. In default nothing is paid and the ten years wait; the debt stops growing at 1.5 times what was lent.

Failing or breaking off costs +3 percentage points of risk premium for five years. After two rescues in ten years a third needs a debt
restructuring first. Who answers a default first is decided by the five days: a guarantor, a Creditors' Consortium and a monetary union's
leader come before the fund. A fund's member gets no UN emergency loan.

A revolution's winner has the variables, so it owes the debt under the same terms, and `te_io_rf_sync` puts the modifiers back. The loan of a
country that is gone is lost, and all accounts shrink.

## The Terms

Two of the borrower's choice, three within ten years of another rescue, one at least from the first five where any is open. A term is open
only where it would change something (`te_io_rf_can_<n>`).

| n | Term | Does |
|---|---|---|
| 1 | Cut Government Pay | government wages -20%, Intelligentsia -2 |
| 2 | End Subsidies | every subsidy ends, those a law orders wait; Industrialists -2 |
| 3 | Cut Welfare | welfare payments -50%, Trade Unions -2 |
| 4 | Cut Military Pay | military wages -25%, Armed Forces -2 |
| 5 | Sell State Firms | government buildings are sold, as under Laissez-Faire |
| 6 | Foreign Officials | legitimacy -10, authority -100, prestige -5% |
| 7 | Investment Rights | a `foreign_investment_rights` treaty with each of the three largest contributors beside the borrower |

The seventh waits for the vote and stands until the debt is repaid. It is a real treaty of its own, bound for 13 years, which script withdraws
(`te_io_rf_rights_end`) where the debt ends first. `te_io_rf_rights_fit` and `te_io_rf_rights_give` must describe the same treaty. A rival, an
enemy, a lender short of influence or technology, and one with such rights already get none.

## The AI

- **Founding:** a major power or better, with little debt (`te_io_rf_ai_would`), rarely.
- **Joining:** `te_io_why_fund`. Members resist an applicant deep in debt (`te_io_rf_risk`).
- **Asking:** in default at once, else near its credit limit while it still borrows. It picks the terms that spare the groups in its government.
- **Voting:** `te_io_rf_view`: for a neighbor in default, its own debt and rights to come, against a third rescue and an empty fund.

## Tuning

| What | Where |
|---|---|
| Parts, interest, the debt at which one may ask, the cap | the figures at the top of `te_io_fund_values.txt` |
| Terms | `te_io_mod_rf1` to `te_io_mod_rf6` |
| How full a fund gets | the 60 months in `te_io_rf_most` |
| How often an AI asks | `te_io_rf_ai_chance`, `te_io_rf_ai_asks` |

`debug.log` has `TE_ORGANIZATIONS fund_rescue`, `fund_agreed`, `fund_refused`, `fund_late`, `fund_failed`, `fund_broken_off`, `fund_done`,
`fund_repaid`, `fund_lost` and `fund_no_rights`, and the self-checks `io_fund_accounts` and `io_fund_rights`.
