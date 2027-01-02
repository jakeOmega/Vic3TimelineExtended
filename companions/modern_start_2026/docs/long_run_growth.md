# What drives growth from 2027 to 2031

From the long test game (commit c8f51a6fc, January 2026 to February 2031), read on January 1, 2027. The world's GDP grew 7.0% a year from February 2026 to
January 2031, over the target of 3 to 6%. This page says what made it, year by year, and what is worth fixing. It is one game: a single country's
figures say little (see [growth_by_country.md](growth_by_country.md)), the world's and the mechanisms more.

## The answer

- **The excess is 2027.** The world grew 12.0% that year and 5.5% a year from January 2028 to January 2031, inside the target. The jump in 2027 is mostly the
  companies' bonuses arriving together ([company_prosperity.md](company_prosperity.md)).
- **After 2027 the growth is lasting, not boom, prices or idle workers.** About 3.6 points a year are new buildings, 2 are more output from each
  building, and prices, staffing and the financial cycle come to about nothing over the three years.
- **Two things are worth fixing.** Neither is the world's growth rate: the **workforce** grows by half in five years with no jobs for it, which leaves 22% of
  the world's workers without any, and **Russia's oil** grows to 43% of the world's.

## The world, year by year

Points of growth in value added, all buildings, each compared from January 1 to January 1. GDP follows with some delay, so the rows don't add up to it exactly.

| Year | GDP | New buildings | Staffing | Throughput | Output per building beyond throughput | Prices | Financial cycle, average weighted by GDP |
|---|---|---|---|---|---|---|---|
| 2027 | +12.0% | 6.6 | 0.5 | 2.9 | 7.4 | -6.9 | 51 to 57 |
| 2028 | +7.5% | 4.3 | 0.0 | 1.1 | 1.1 | 0.4 | 57 to 50 |
| 2029 | +6.7% | 3.2 | 0.5 | 1.3 | 2.5 | 0.4 | 50 to 53 |
| 2030 | +2.4% | 3.4 | 0.2 | 0.9 | -1.0 | -0.5 | 53 to 51 |

- **New buildings** are the steady part. Construction rose 62% from January 2027 to January 2031. The game's buildings never wear out, so everything built adds to the
  stock.
- **Throughput** is partly size: larger sites get more from each level (about half a percent a level), worth roughly half a point a year for the world.
- **Output per building** holds the companies' bonuses and the boom. A bonus comes once: firms that reached full prosperity added about 1.8% of the world's GDP
  in 2028 (Verizon's Chinese branch, Rosatom, SAP), 0.1% in 2029 and 0.6% in 2030 (Intel: America's 2.7%).
- **Technology hardly counts in rich countries.** America learned two technologies in five years, China one. India learned 14.
- **Jobs hardly count.** They grew 6% in five years, and staffing was full throughout.

## Boom and bust

Town centers' output of services follows the financial cycle closely: about 15 per staffed level at a cycle of 0, 27 at 45, 35 at 75 and 40 at 90, for the same
methods and workers. In the yearly figures, ten points of cycle go with about 2 points of GDP (1.5 weighted by size, 2.5 counting each country once).
The cycles don't move together, so the world's booms cancel out and the countries' don't.

| Country | GDP a year, January 2028 to January 2031 | Cycle, start to end | Without the cycle, about | What grew |
|---|---|---|---|---|
| United States | 6.6% | 75 to 43 | 9% | chips (237 levels and Intel's bonus in 2030), aircraft, software prices recovering in 2028 |
| China | 2.7% | 68 to 77 | 2% | networks. Its builders are two fifths staffed, after 1,400 new levels in 2027 |
| India | 8.6% | 39 to 38 (93 in between) | 9% | services, steel, medicines. Its 13% and 17% in 2028 and 2029 were largely the boom, its -3.5% in 2030 the end of it |
| Russia | 21.4% | 36 to 36 | 21% | oil |
| Japan | 9.3% | 42 to 85 | 6% | services, so a fall is likely after 2030 |
| Germany | 5.1% | 65 to 43 | 7% | medicines |
| Britain | 6.3% | 58 to 85 | 4% | services, as Japan |

The world without the United States and Russia grew 4.6% a year in these three years.

## Worth fixing first: a workforce that grows by half

| World, January 1 | February 2026 | 2027 | 2028 | 2029 | 2030 | 2031 |
|---|---|---|---|---|---|---|
| Workers, million | 2,078 | 2,215 | 2,418 | 2,672 | 2,919 | 3,129 |
| Of all people | 25% | 26% | 29% | 31% | 34% | 36% |
| Jobs outside subsistence farms, million | 946 | 957 | 974 | 983 | 991 | 1,003 |
| On subsistence farms, million | 1,073 | 1,165 | 1,249 | 1,324 | 1,386 | 1,445 |
| Workers without work | 3% | 4% | 8% | 14% | 19% | 22% |

People grew by 4% and workers by 51%. Every country opens with 25 workers in 100 people (the game's `WORKING_ADULT_RATIO_BASE`), and `build_economy.py` sizes
the jobs for that (`WORKING = 0.25`). From 2027 the main mod's census steers each state to its real share, from ages, schools and laws: 43 in the United
States, 45 in India, 40 in China (`build_ages.py report`). It sets new people to up to 95% to get there, and by 2031 it is two thirds of the way. No
country builds jobs that fast, so the newcomers farm for themselves or find nothing: America's peasants go from 12% to 35%, Germany's from 13% to 39%,
and 27% of India's and 34% of Indonesia's workers have no work. Rich countries also took many immigrants (the United States 352 to 415 million people, Germany 84 to 118).

It adds little to growth directly (subsistence farms' output rose by 0.9% of the world's value added in three years). More workers also eat and buy more than children do,
which may have held prices up after 2027. That wasn't measured.

The 1946 start met the same thing and solved it: its defines open at 0.3, its plan uses 0.3, and a script value tells the census. Two ways here:

1. **Keep one worker for every four people, and let the census move around that (recommended first).** This start gives its own `te_demog_wf_target`, the
   census's target times about 0.6, so that the world stays near 25%. Ages, schools and laws still move each country up or down. It is one script value, like
   `zz_te_late_start_workforce.txt`, and the buildings stay as they are. The cost: the game's figure for people at work is then a scale, not a headcount, and any
   panel that shows it has to be checked. The countries' real differences (29 in Congo, 50 in Brazil) would still move their workforces by about a fifth either way.
2. **Open at the real share, about 0.42, and build jobs for it**, as 1946 does. Truer, but it needs about 70% more jobs at less output each, so the whole
   economy planned again.

## Worth fixing second: Russia's oil

Oil wells made about half of Russia's rise from 2028 to 2031. Its levels went from 163 to 597, and its share of the world's oil from 14% to 43% (really about 12%).

- **The world opens short of oil.** On January 1, 2027, buildings alone wanted 1.53 million a week and wells made 1.21 million. By 2031 wells made 2.20 and buildings
  wanted 1.82. So this is catching up, and mostly over: Russia's growth fell to 9.7% in 2030, and new wells met lower prices.
- **Russia has the most room.** Its states' fields hold 809 levels and it opened with 163. Saudi Arabia's 60, China's 120 and Egypt's 45 were full on
  the first day. America had 380 levels free and built 29. Why it didn't build more wasn't looked into.
- Larger sites also pump more per level: Samara went from 19 levels at 149% to 77 at 239%.

The cause to fix is the opening shortage: when the plan is next worked out, wells should cover what the plan's own buildings and people use (more oil per real barrel,
the same for every producer). Then no one country is left to fill the gap.

## What the next test games may already cover

| Finding | Test game 38 | Test game 39 |
|---|---|---|
| Companies' bonuses all at once in 2027 | no | yes: 61 firms open with theirs. The hand-over to the real bonus comes from November 2027, so only a later long game shows it |
| China's builders: too many, then idle | likely: builders are planned anew | as 38 |
| Cycles pushed down by January's prices | yes | as 38 |
| Software and art made faster than bought | yes | as 38 |
| The workforce growing by half | **no**: both plan for 25%. The jobs added for Canada, Japan and South Korea would be outgrown again from 2027 | **no** |
| Russia's oil | **no**: neither changes the wells' plan | **no** |

Neither game can show the workforce or the oil in its one year. Read `peasants=` in the census lines, and Russia's `gdp=`, in the next long game. **Don't read
`idle=` as it stands after 2026**: it multiplies by four because one person in four worked, so it gives 32% for January 2031 where the save has 22%.

## How it was read

Each building type's value added is split by changing one thing at a time at average prices: levels, staff per level, throughput, output and inputs at full
throughput, prices. Companies' bonuses are valued at what the buildings they touch sold. Boom is read from town centers' services per staffed level and from a
regression of yearly growth on the change in the cycle (265 country-years, correlation 0.5). The scripts are in the project files, `economy-2026/growth/`
(`yr.py`, `top.py`, `jobs.py`, `more.py`, `fin.py`, `co3.py`, `oil.py`).

## The second long game: who moves, and who builds

From the long test game of commit 53eaf1041, read on January 2, 2027. The world grew 7.0% a year from January 2027 to January 2031, and 5.0% without the United
States and China.

| A year, January 2027 to January 2031 | First long game | Second |
|---|---|---|
| World | 7.1% | 7.0% |
| Without the United States and China | 6.2% | 5.0% |
| United States | 11.4% | 12.8% |
| of it, output per head | 7.1% | 7.8% |
| China | 6.4% | 6.9% |

- **America took in the world's people.** It had 355 million in January 2027 and 425 million in January 2031, 42 million of them added in 2030. Between January
  2029 and January 2031 it gained 31 million Russians, while Russia fell from 154 to 119 million though its people lived better each year. Germany went from 84 to 111
  million in five years. The first long game did much the same.
- **Why:** up to half a percent of a state's people may leave each week (26% a year), three times that in a mass migration. The room where they arrive grows with infrastructure, 5 people
  a point, and American states have some 9,800 points each. In 1836 those limits hold; in 2026 they don't.
- **Done, not yet played:** `zz_te_modern_start_defines.txt` lets about 1% of a state's people leave in a year, and 3% in a mass migration. It counts
  moves inside a country as well. The unemployed may leave on top of that, 0.2% of them a week instead of 5%.
- **What to read next:** the people of the United States, Germany and Russia in the census lines. If nobody moves at all, the limit is too low: the game moves people
  in groups, and how it rounds small ones isn't known.
- **Building is private.** In January 2029 and 2031 the governments of America and China had at most one project in their queues, and investors 1,236 to
  2,000. America's staffed construction rose from 1,031 levels to 1,913 in four years, China's from 732 to 1,987 in two.
