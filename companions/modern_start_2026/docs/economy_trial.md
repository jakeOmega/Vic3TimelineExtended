# Phase 0 economy trial: the US, China and Germany

`tools/trial_economy.py --cache FILE` balances the three as one small world, with the modern goods the 1946 model leaves
out. Its people, incomes and shares of work are **round figures from memory**, good enough to test the model and nothing
else. It leaves out armies, companies, economies of scale and government beyond a share of the jobs. December 24, 2026.

At the living standards their incomes suggest (`--living 1`):

| Machines in use | Jobs for the workers there are: US / China / Germany | Income beside America's: China / Germany |
| --- | --- | --- |
| Only the newest, to era 9 | 33% / 27% / 39% | 0.57 / 0.96 |
| Up to two steps older too, and three kinds of town (`--behind 2 --idle 0.15 --towns 3`) | 74% / 86% / 68% | 0.57 / 0.90 |
| The same, with five kinds of town and a dearer missing job (`--idle 0.3 --towns 5`) | 74% / 100% / 81% | 0.58 / 0.97 |
| In the tables | | 0.32 / 0.75 |

- **Goods balance.** Components, appliances, software, network access and robots are all made in the amounts used, and
  prices sit at base but for wine and, in the runs with older machines, services. The US still buys about a tenth of what
  it uses from outside the three, mostly metals and art.
- **Work and incomes don't yet.** With only the newest machines most workers have nothing to do. Mixing in older ones
  finds most of them work, but town centers then pay less than the average wage, and China comes out too rich.
- **So** the 2026 model has to choose how modern each country's works are, by income, as `ways()` does for 1946 with a
  scale that stops at $9,000 a head. China needs a much older mix than America. That comes before any table is filled in.

Two mistakes in the 1946 tool only matter once later eras are in use. Both are fixed in the copy here:

- `in_use()` compared eras as text, where era_10 comes before era_2.
- `ways()` dropped a method that needs one from a later group, so towns never got department stores, malls or e-commerce.
