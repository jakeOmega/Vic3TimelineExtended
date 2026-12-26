# Money, 2026: the method

`data/money.csv` has one row for each country except Cuba, North Korea and Eritrea, whose plans set prices.
`tools/build_money.py` checks it and writes `common/history/countries/zz_te_modern_start_money.txt` and
`common/history/treaties/te_modern_start_money_treaties.txt`. Not played yet.

## Inflation

- **The start is the rise of prices over 2025**, December on December (`cpi_2025`), from the IMF's World Economic Outlook of
  October 2026. It is the figure closest to January 1, 2026. It is held between -3 and 100: deeper falls gave the
  simulator a crash within years in the 1946 start, and the main mod counts no higher. A figure in `inflation` overrides it.
- **Seven countries use `inflation`**: Iran, Haiti, Egypt, Ethiopia, Pakistan, India and Afghanistan. The IMF reports them by
  fiscal year, so its figure isn't for December. Theirs is the rise from December 2024 to December 2025 as published at home
  or by the World Bank; Egypt's is for its cities.
- **What people expect** decides how long it lasts: 2, and half of whatever prices rose by beyond that. Figures for 2026 are
  known by now, but nobody expected them on January 1, so they aren't used.
- **Venezuela, Iran and both Sudans open above 50**, where the main mod's hyperinflation crisis begins. They are spared it for
  a year (`te_mon_hyper_cooldown`), so that it isn't the first thing a player sees.
- A country the IMF has no figure for takes a neighbor's or a guess, and `note` says so.

## Interest rates

`rate` is the central bank's main rate on January 1, 2026; for the euro, the 2% deposit rate. 26 countries have no rate we could
find: two points above inflation, from 2 to 20. A handful rest on lists of mid-2025, as `note` says.

There are no price controls as in the 1946 start, because banks in 2026 fight inflation with their rates. In
`scripts/analysis/banking_cycle_sim.py`, 60 games of eight years for each kind of country, under a bank that aims at stable prices:

- The United States, the euro area, China and Japan stay close to a normal year, with 2 to 3% inflation and rates near 5%.
- Turkey and Argentina fall from 31% to about 15% in two years and 10% in four, but their rates near 40% hold the banks in a
  slump for five or more. **Look for this in a test game.** If it cripples them, controls as in 1946 are the way out.
- Iran and Venezuela, without the crisis, fall below zero within two years, faster than is likely.

## Currency areas

`peg` ties a currency to another by the main mod's `currency_peg` treaty, one treaty for each. All bind until about 2031.

- **Dollar**: the Gulf states, Jordan, Lebanon, Iraq, Turkmenistan, Djibouti, the Maldives, the Bahamas, Barbados, Belize and the
  Eastern Caribbean. Kuwait's basket is left floating. `dollars` means the country uses the dollar itself: Ecuador,
  El Salvador, Panama, East Timor and three Pacific states.
- **Euro**, by a treaty with Germany: Denmark, Bosnia, Morocco, North Macedonia, Cape Verde, the Comoros, São Tomé and the
  two CFA franc zones. Kosovo and Montenegro use the euro without belonging to it. The members of the euro have no `peg`,
  because the opening script has them adopt it in February. The AI took Czechia, Hungary, Poland and Sweden into it in the first month
  of the thirteenth and fourteenth test games. An AI in any of the six members of the EU without it is now locked out for ten years.
- **Others**: Nepal and Bhutan to India, Lesotho, Eswatini and Namibia to South Africa, Brunei to Singapore, Kiribati, Nauru
  and Tuvalu to Australia, Abkhazia to Russia, Northern Cyprus to Turkey.

The game asks a currency's anchor for a high rank only when a treaty is signed, so South Africa and Singapore should do.
`modern_start_currency_areas` in the log says whether they did.

## In a test game

Two months in, `modern_start_money` and `modern_start_currency_areas` report. `TE_MODERN_START money` lines come at the opening and
each month of 2026, and `build_money.py game <debug logs>` lists them.
