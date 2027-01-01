# Money, 2026: the method

`data/money.csv` has one row for each country except Cuba, North Korea and Eritrea, whose plans set prices.
`tools/build_money.py` checks it and writes `common/history/countries/zz_te_modern_start_money.txt` and
`common/history/treaties/te_modern_start_money_treaties.txt`. `data/mandates.csv` says what each independent central bank answers for,
and goes into `common/scripted_effects/te_modern_start_central_bank_table.txt`.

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
- **January's prices are forgotten in April.** The main mod measures goods against their average, which it takes from the first month, when
  they are too dear. Until April it takes it anew (`te_modern_start_prices_settle`, [growth_by_country.md](growth_by_country.md)).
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

## What the central banks answer for

Under Central Bank Independence the main mod asks what the bank is for (`te_mandate.1`) until the law carries an act. In 2026 that was
settled long ago, so the 131 countries with that law open with their act, and the bank already runs it. The event's year of waiting and
its interest groups' approval are left out. The act can't be repealed for five years, as after the event.

- **`prices`, the Inflation Targeting Act (114 countries)**: the bank's law puts stable prices, or a stable currency, first or alone. The
  starting point is Garriga's score for a central bank's objectives in 2023 (`score`): 0.6 or more means that no aim in the law conflicts
  with stable prices. The euro's members all have it, by Article 127 of the EU treaty.
- **`jobs`, the Dual Mandate Act (9)**: the law sets jobs, growth or development beside prices and ranks neither first. The United
  States, Australia, Argentina, Bangladesh, Mauritius, Trinidad and Tobago, the Bahamas, Ecuador and Lebanon.
- **Scores of 0.4 or less were read one by one**, in the law or the bank's own words. Canada, Kenya, Iraq, the Philippines, Papua New
  Guinea, the Comoros, Uruguay, Sierra Leone and Norway put prices first after all. Ecuador, the Bahamas and Lebanon rest on the score
  alone; all three are tied to the dollar, so their act does nothing until they leave it.
- **Argentina** has the Dual Mandate because its charter of 2012 was in force on January 1, 2026. Prices come first since December 2026.
- **`none` (8)**: Panama, four Pacific states, Kosovo, Abkhazia and Northern Cyprus use another country's money and have no bank that sets
  a rate. The game asks them only if they start running their own.

A country that gains or loses the law needs its row added or taken out; `build_money.py` says which. An inflation target ignores booms
and slumps, where every AI bank without an act leans against them. In the twenty-fifth test game 41 banks had chosen the one and 32 the
other by chance. **Look at the banking cycle in the next test game**, now that nearly all follow prices alone.

## Currency areas

`peg` ties a currency to another by the main mod's `currency_peg` treaty, one treaty for each. All but the euro's bind until about 2031 ([later_years.md](later_years.md)).

- **Dollar**: the Gulf states, Jordan, Lebanon, Iraq, Turkmenistan, Djibouti, the Maldives, the Bahamas, Barbados, Belize and the
  Eastern Caribbean. Kuwait's basket is left floating. `dollars` means the country uses the dollar itself: Ecuador,
  El Salvador, Panama, East Timor and three Pacific states.
- **Euro**, by a treaty with Germany: Denmark, Bosnia, Morocco, North Macedonia, Cape Verde, the Comoros, São Tomé and the
  two CFA franc zones. Kosovo and Montenegro use the euro without belonging to it. The members of the euro have no `peg`,
  because the opening script has them adopt it on the first day. The six members
  of the EU without it are in the next section.
- **Others**: Nepal and Bhutan to India, Lesotho, Eswatini and Namibia to South Africa, Brunei to Singapore, Kiribati, Nauru
  and Tuvalu to Australia, Abkhazia to Russia, Northern Cyprus to Turkey.

The game asks a currency's anchor for a high rank only when a treaty is signed, so South Africa and Singapore should do.
`modern_start_currency_areas` in the log says whether they did.

## Outside the euro

Six members of the EU keep their own money: Czechia, Denmark, Hungary, Poland, Romania and Sweden. The main mod weighs what a country's
people think of the common currency, and this start gives it what the surveys found:

| | For the euro | Survey |
|---|---|---|
| Hungary | 72% | Eurobarometer 104, October and November 2025 (`eb104_euro`) |
| Romania | 59% | the same |
| Poland | 45% | the same |
| Sweden | 38% | Eurobarometer 106, October and November 2026 (`eb106_euro`) |
| Denmark | 34% | the same |
| Czechia | 30% | the same |

The reports of 2025 that we could open give only the share against for the last three: 57%, 62% and 67%. A year later it was 57%, 59% and 65%, so
the shares for it of that survey stand in. The question is the same: for or against "one single currency, the euro".

- **When.** Support reads each country's money after its first month, so it is set on February 4, 2026
  (`te_modern_start_euro_support`). It then drifts by 2 points a year toward what the main mod works out for the country, and moves with the
  politics of its interest groups. In test game 33 Denmark's election of March 25 took it from 34 to 21, and Hungary's of April 13 from 71 to 66.
- **Denmark** gets the opt-out it negotiated in 1992 on the same day, an amendment on its monetary law. Not earlier: in January its support
  reads 61, and from 60 the AI gives an opt-out up. It also has its tie to the euro.
- **The euro's own members start clean.** They adopt as the campaign opens (`te_modern_start_euro_members`), once
  the main mod has set money up. Until game 33 they did so on February 1 and looked like countries that stay out in January: France,
  Lithuania, Slovakia and Croatia held opt-outs all year. Adopting also ends an opt-out (#3413) and takes the ill feeling away.
- **The other five can't join before 2028.** The EU treaty asks for two years in the exchange-rate mechanism (Article 140), and
  none of the five was in it, on January 1 or in the European Central Bank's report of June 2026 (`ecb_convergence_2026`). The main mod has no
  such rule, so an AI in one of the five waits 24 months (`te_modern_start_keep_own_money`). A player doesn't have to.
- **Why the wait stays.** By the main mod's rules of December 31, 2026, an AI joins from 50% support, or from 35% where its government likes free trade
  and multiculturalism, and a treaty that ties its money to Germany's no longer stands in the way. In the thirtieth and thirty-first test games
  all but Romania were within 1 point of Germany's inflation and owed under a tenth of their limit. So Hungary, at 72%, would join in the spring of
  2026, and it may do so in January 2028. Romania follows once its inflation is within 3 points of Germany's: the gap was 4.8 in
  September 2026. Poland, Sweden and Czechia join only if their people or their governments come round.

## Growth, for the central banks

The main mod raises or lowers the rate a central bank takes for normal by a quarter of each point that the last year's growth is off 2%, at most
1.5 points either way. It notes a country's GDP on the country's yearly day, which falls anywhere in the year, and compares it a year later; until
then growth counts for nothing.

The opening takes two months to settle. In the thirty-sixth test game the median country gained 6.3% in January, lost 0.1% in February and stayed
flat after that; the world gained 6.2%, 1.4% and then about 0.3% a month. A yearly day before March would count that as growth a year later: India,
Indonesia, Tajikistan and Uzbekistan have theirs in January. So on March 1 those countries' noted GDP is forgotten, and their next yearly day, in
early 2027, notes a new one. March rather than February, because China and a few others still grew 3% in February.

The census keeps its own copy of last year's GDP, to tell how far capital outgrows the economy. That one is noted again on March 1 instead, so
those few countries' first reading covers about ten months.

## In a test game

Two months in, `modern_start_money`, `modern_start_central_banks` and `modern_start_currency_areas` report, `modern_start_euro_support` on
February 4 (each of the six within 3 points of its survey), and `modern_start_euro_outsiders` in April (Denmark is outside, with its
opt-out).
`TE_MODERN_START euro` lines give each month until 2029 the six countries' support, the AI's score and whether they may join.
`TE_MODERN_START money` lines come at the opening and
each month of 2026, and `build_money.py game <debug logs>` lists them.
