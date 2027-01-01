# The jump of December 2027: company bonuses that all arrive at once

In the long test game America's GDP went from 5,966M on December 1, 2027 to 7,014M on January 1, 2028, up 17.6% in a month. Read from
the saves of July 1 and December 1, 2027 and January 1, 2028.

## The cause

**36 companies became prosperous in the same week, at the end of November, and each gave its whole country a bonus at once.** Four more followed in
December. Before that, none had been prosperous since the game began.

- A company's bonus (`prosperity_modifier`) needs a prosperity of 100. Prosperity rises by 1 a week at most
  (`COMPANY_PROSPERITY_WEEKLY_INCREASE_BASE` 0.2 and `_SCALED_MAX` 0.8), and every company of this start opens at 0 on January 1, 2026.
  A hundred weeks later is December 2, 2027. All 36 had climbed by a point a week
  from the start: 97 on November 8, 98 on the 15th, 99 on the 22nd.
- In a game that begins in 1836 companies are founded years apart, so their bonuses come one by one. Here some 1,040 companies start on the same day.
- It is real output, not prices. America made 13% more at unchanged prices in December, and its prices took back 1 point. Levels and staff
  hardly moved (0.4 points), no law or technology changed, and no building runs a method twice.

Nine of them are American:

| Company | Its bonus to all of America |
|---|---|
| Google | software +20%, digital access +10% |
| Microsoft | software +15% |
| Amazon | software +10%, towns +10%, ports +20% |
| Nvidia | chips +25% |
| ExxonMobil | oil +10%, railways +20% |
| Boeing | aircraft +15%, engines +5% |
| Ford | engines +15%, cars +5% |
| Apple, Lockheed Martin | nothing for output |

Software and chips weigh most, for two reasons. The bonuses of Google, Microsoft and Amazon add up to 45% on **all** the country's software, not
only their own. And they raise what is made without raising what goes in, so all of it is value added.

## How much it explains

What the bonuses are worth a year at January's prices, against the rise of GDP from July 1 to January 1. Without them prices would have been a
little higher, so these are upper figures.

| | Bonuses | Rise of GDP | Companies |
|---|---|---|---|
| United States | 931M | 1,257M | nine |
| China | 273M | 487M | Alibaba, ByteDance, Huawei, Tencent |
| Russia | 68M | 71M | Gazprom, Sibur, Lukoil |
| Saudi Arabia | 55M | 41M | Aramco |
| India | 53M | 176M | Tata, JSW Steel, Coal India |
| Japan | 43M | 94M | Fanuc, SoftBank, Sony, TEPCO, Toyota |
| Brazil | 22M | 64M | Vale |
| Germany | 10M | 136M | BASF, Siemens, Thyssenkrupp, Volkswagen |
| The world | 1,481M | 2,693M | 40 |

The world grew 12.0% in 2027. Without the bonuses it would have been about 8%, and America about 10% instead of 27%. So this is the largest single
cause, and **not the only one**: growth would still have been over the target of 3 to 6%.

GDP in the game follows output with some delay. The bonuses were in part of the buildings by December 1 already, and December's GDP caught up.

## The other countries of that quarter

- **Chile, up**: its unions came to approve (4 to 5), so the unions' 20% bonus switched on.
- **Turkey, down**: interest rates of 32 to 38% against inflation of 16 to 17% have run its banking cycle down to 6 of 100, and its towns make a good
  deal less.
- **Belgium, down**: it made 5% more and was paid 8% less, most of all for software, which America and China now make far more of.
- **America's credit limit didn't double** in these saves: 4,930M on December 1 and 5,439M on January 1, which is half its GDP and what its
  buildings hold in cash, as always. A figure of 9,730M must come from somewhere else.

## Whose it is, and what could be done

Both. The **start** opens real firms of long standing at no prosperity, and all on one day. The **main mod** sets the bonuses, and lets those on the
same good add up without a limit. No effect can set a company's prosperity; script can only read it (`company_prosperity`, `company_is_prosperous`).

1. **Open them prosperous, in the start (recommended).** In 2026 Google and Nvidia are at their height. Let prosperity fill within the first weeks,
   by the two figures above in this start's own defines file, and plan buildings for the bonuses. The jump then falls in the opening weeks, and
   `build_economy.py` has to place fewer software and chip levels in countries with such firms, or the jump only moves to
   January 2026. Companies founded later would fill as fast.
2. **Smaller bonuses on software and chips, in the main mod.** It would change every start. Bonuses of output could become bonuses of throughput, which also
   use more inputs, or count only so many firms for one good.
3. **Leave it.** The jump comes once. Smaller ones follow: 23 more companies stood between 80 and 100 on January 1, 2028, among them Calcutta Electric, BHP,
   Eni, SAP, Nintendo, ASML and Petrobras.

The 1946 start opens its companies on one day too, so it may have the same jump in late 1947. That wasn't checked.
