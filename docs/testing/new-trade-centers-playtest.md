# Trade Centers for a new market: play-test

The rule that gives a newly independent country Trade Centers and offers them to one that leaves a shared market (`docs/systems/mod_systems/transport_goods.md`, "Trade Centers for a new market"). A short check on a fresh 1836 game (December 31, 2026, to February 9, 1836, no crash) had the self-check OK, and giving, buying and closing levels came out exact. Its fixes (the count without ships, the log and notice figures, paying for fewer) have not been in a game.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … new_country_centers` | once a game, at the first country given or sold Trade Centers | the levels it gained are the levels asked for, and its market's goods were read | `got` differs from `asked`: the government's count isn't set as expected. `gap=0`: `every_market_goods` reads nothing in a script value | for the gap, name each tradeable good (`mg:<good>`) in a generated list |

Every grant and purchase also writes a `TE_NEW_TRADE:` line with the gap, the method (0 Hired Carriers to 8), the need, and the levels before and after. Every closing writes one with `closed=`.

## Does it help? (the owner's condition for the bonus, 2026-12-31)

The bonus is off (`te_nct_bridge_on`) until a test game shows it helps. From one save just before Canada leaves Britain's market (1946 start, 1949):

| Run | Centers | Bonus |
|---|---|---|
| A | none | no |
| B | the start's own 24 | no |
| C | the rule | no, as merged |
| D | the rule | yes (`te_nct_bridge_on = { always = yes }`) |

Read GDP after one year and the staffed levels and cash after five. C should do at least as well as B after a year, with four fifths of its levels staffed after five. The bonus is switched on if D's GDP after a year is above C's. Then Japan (the start's 15 against the rule's own figure, which the estimate puts at 47 and is the least trusted; take the `te_nct_skip` line out of `te_asia46_free_japan` for that run) and a few releases in an 1836 game, one of them small and one without a coast.

## Look for

- **The offer, where a country has no ships for sale.** In that check Saxony, Bavaria and Hamburg left the Zollverein, were measured, and came out at no need, because their markets sold no Merchant Marine. They should now be offered one or two levels if they can pay.

- **The AI's answer to the offer.** `TE_NEW_TRADE:` lines for countries that left a bloc: levels bought by a country that then can't pay its bills mean `te_nct_can_pay` is too loose.
- **The offer without a departure.** `on_create_market` is taken to mean that a country left a market. A country asked after forming a new nation or moving its capital needs a test of its own.
