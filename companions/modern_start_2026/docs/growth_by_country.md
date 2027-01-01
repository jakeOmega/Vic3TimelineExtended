# Why so many economies shrink in 2026

Read from test games 36 and 37, each a full year played by the AI. The world grew within the target of 3 to 6%, yet nearly half of its
countries ended the year with a smaller GDP. This says why, with what was done about it and what is left. The plan behind the
economy is in [economy_method.md](economy_method.md).

## In short

**Most of them didn't make less. They were paid less for it.** From March and April to December and January, in game 37:

| | Game 37 | Game 36 |
|---|---|---|
| The world's GDP | +3.2% | +2.8% |
| Countries whose GDP fell | 82 of 166 | 75 of 164 |
| Countries that made less, at unchanged prices | 35 | 36 |
| All but the United States and China: GDP | +0.8% | -0.1% |
| what they made | +6.4 points | +5.7 |
| what they were paid for it | -5.3 | -4.3 |

Game 36 has no save for March, so its figures run from April to December. January and February are left out: prices are still finding their level.

The middle country made about 7% more and its GDP stood still. Of the 39 countries above 20M GDP that fell in game 37, 31 had made as much
or more. Three causes explain most of it, in this order:

1. Builders, art and software are made faster than anyone wants them, so they get cheaper everywhere.
2. Central banks are stricter than they think, because the main mod remembers January's prices.
3. Governments start laws that their unions hate, and lose the unions' bonus.

GDP in the game is close to what buildings sell less what they buy (within 1.6% for the middle country). That is about a quarter of their
sales, so **goods that lose 1% against what goes into them take about 4% off GDP.** Small movements of prices look like slumps.

## 1. More builders, art and software than anyone buys

| | Made, March to December | Price, of the base price |
|---|---|---|
| Builders' work | +33%; buyers took 5% more | 0.99 to 0.93 |
| Art | +49% | 0.79 to 0.67 |
| Software and digital goods | +22%; buyers took about the same | 0.78 to 0.73 |

- The world's Construction Sectors went from 4,619 levels at work to 6,065 in nine months.
- Nearly every country, growing or not, loses 1.5 to 2 points of GDP to the price of builders alone. In the falling ones services take
  another 1.7, household goods 1.7, art 0.8 and software 0.5 (the middle country, game 37).
- Steel, tools, power and most other industrial goods hardly changed price, so this isn't a general slump in demand.

**What it needs:** builders, art and software that open nearer to what buyers take in December, or fewer of them added. That is for
`build_economy.py`, whose owner has these figures. Nothing is changed here.

## 2. Central banks remember January's prices

The main mod's banking cycle falls when a bank's rate is high against inflation. Where it ended below 30, the middle country lost 6.7% of
its GDP; at 30 to 40 it lost 1.8%, at 40 to 60 it gained 1.5 to 1.9%, above 60 it gained 4.3% (190 countries and games). Ten points of the
cycle go with 1.8 points of growth. Each moves the other, so not all of that is the cycle's doing.

**The cause is a figure from the first month.** The main mod counts cheap goods as falling prices by comparing them with their own average over about three
years. It takes that average from the first month, when this start's goods are some 6 points dearer than they soon are. So:

- In April, July and December 141 to 152 of 200 countries read a fall in prices of more than a point a year, though prices had
  been nearly still since March.
- The bank sets its rate by inflation without those goods, 2 points higher, and sees no reason to cut. The cycle reckons
  with the lower figure and finds money tight.

**India** is the clearest case: a rate of 4% from April on, inflation of 1.8% by the bank's measure and -1.2% by the cycle's. Its cycle
went from 50 to 38 in game 37 and to 23 in game 36, and its towns and factories made less per level.

**Done:** until April the average follows the market (`te_modern_start_prices_settle`). The 1946 start does the same until July. Worked out from
the saves, countries reading falling prices go from about 150 to 38-51 in July, and countries with money more than 2 points too tight
from about 128 to about 86 in December. `TE_SELF_CHECK modern_start_opening_prices` reports in June.

**What is left.** Turkey, Russia, Kazakhstan and Nigeria have high rates against real inflation, so their downturn stays.

## 3. Laws that the unions hate

Influential unions that approve of their country (5 or more) add 20% to its factories, builders and software. The bonus goes all at once below
5, and many unions open at 5 or 6. In both games a country that lost it grew about 4 points less.

| Unions at 5 or more, from one save to the next | Lost the bonus |
|---|---|
| The government began a new law | 18 of 66 |
| It didn't | 36 of 452 |
| They came to resent the privileges of companies | 28 of 106 |
| They didn't | 26 of 412 |

- **Germany**: its government set out on February 23 to replace Forced Heirship by Freedom of Testation. The unions went from 7 to 1 by April, and the
  factories lost the bonus. The bill was dropped later, but by then the unions also resented the companies' privileges, and they stood at 4 in December.
  In game 36 Germany took up another law; its unions stood at 13 to 15 all year and it kept the bonus.
- **France** began the same law on January 3 (game 37, passed on November 25) and on February 22 (game 36).
- **The Netherlands**, down 11% and 13%, and **Czechia** began it too, and their unions fell by 11 points.
- Elsewhere it was another law: India took up Primogeniture, Belgium a professional navy, Portugal Laissez-Faire.

Twenty-two governments began an inheritance law in the two games. The AI weighs which of its interest groups want a law, not what the others
take away when it starts. In the real 2026 no government of the civil-law countries is about to end forced shares.

**Done:** until 2031 an AI leaves inheritance law alone unless a strong movement asks for it, as it does with the choice between a
unitary and a federal state (`zz_te_modern_start_law_weights.txt`). That rule has held: none of the 384 laws begun in the two games was
about the regions.

**What it needs in general, in the main mod:** an AI that counts a bonus it would lose before it begins a law. The unions' bonus itself stays as it is.

## What it isn't

- **Workers.** The middle country's staff made no difference. Singapore is the exception: it lost 27 points to empty posts in game 37 and
  36% of its GDP, after growing 18% in game 36.
- **Budgets.** Germany, France, Britain and the Netherlands were paying debts off.
- **The wrong methods when power comes on.** In both games `power_on` in `build_economy.py` gave 8,932 levels in 53 countries another state's method
  in January. Those countries did no worse from March on: 19 and 20 of the 50 above 20M GDP fell, with a middle growth of 1.4% and 1.2%; of the
  45 others 20 and 21 fell, at 0.7% and 0.4%. It may well have changed prices in January and February, which are left out here.
- **Too little building.** New levels add about 3.5 points everywhere, in falling countries too.

## How far to trust one game

A country's growth in one game says little about the next: the two agree by 0.34, where 1 is the same and 0 is chance. So look at
a country only when it does the same in several games. 23 countries fell in both: India, Russia, France, Turkey, Nigeria, the Netherlands, Argentina,
Kazakhstan, Czechia, Uzbekistan, Denmark, Morocco, the Dominican Republic, Qatar, Belarus, Slovakia, Bulgaria, Tunisia, Croatia, DR Congo, Lithuania,
Paraguay and Zimbabwe.

## In the next test game

1. `TE_SELF_CHECK modern_start_opening_prices` should be OK in June, with some 40 to 50 countries.
2. India's cycle in December, against 38 and 23. If it still sinks, money wasn't the reason.
3. The unions of Germany, France, the Netherlands and Czechia should keep 5 or more unless another law costs it.
4. World growth: both changes push it up a little, and it was inside the target.

GDP alone hides all this. Split it into what was made and what it sold for first: add up each building's goods at the mean of the two
saves' prices, and then the prices at the mean of the two amounts.
