# States' skills by their graduates: the method

`data/graduates.csv` says how many of a hundred people of 25 and over have a bachelor's degree or more. `tools/build_graduates.py` checks it and writes the
game file.

## Why

The main mod's census keeps six skills for each state, and a new game starts each at what the state's literacy, wealth and universities would give in the long
run. American states are alike in those, so Letters opened at 2.61 in Massachusetts and 2.12 in West Virginia (test game 33), where twice as many people
have a degree as in the other. Skills are what a state has built up over a lifetime, so the start can say what they are, and the main mod does the rest.

## The rule

- A state's Letters and its Science are the country's own mean x the state's share of graduates over the country's. So the country keeps exactly
  what the main mod gave it, and with it its public bonuses and the total of its trained people. The other four skills stay.
- It is one rule for every country in the table (`te_modern_start_share_out_skills`). Only the United States has figures by state so far: the fifty
  states, the District of Columbia and Puerto Rico. Eurostat has them for Europe's regions.
- The census runs again right after, on January 2, so that trained people, hiring and the vote follow from the new skills. It takes a year's step of a few percent toward
  its own figure.

## What it changes later

- The census moves each state a few percent of the way to its own figure every year. So the gaps narrow over some decades, unless universities, wealth
  or people moving keep them up.
- Hiring: with a third less Science, West Virginia still has more than two trained engineers for each at work (3.4 before). No profession falls short.
- Politics: professionals of a well-schooled state back the Intelligentsia more, and workers of a poorly schooled one the Petite Bourgeoisie. The effect
  on votes is small ([leanings_method.md](leanings_method.md)).

## The check

`TE_SELF_CHECK OK|BROKEN modern_start_graduates` on February 1, 2026: West Virginia's Letters are under 0.65 of Massachusetts's (0.81 without the rule, about 0.52
with it). `TE_MODERN_START skills` lines give both states and the country. Without the main mod's census there is nothing to check. Unplayed.

## Sources, December 31, 2026

- The states: the Census Bureau's American Community Survey, one-year estimates for 2024, as
  [mapped by the Maryland Department of Planning](https://planning.maryland.gov/MSDC/Documents/American_Community_Survey/2024/Maps/USBachDegOrHigher2024.pdf). They agree with
  [the Department of Education's table for 2022](https://nces.ed.gov/programs/digest/d23/tables/dt23_104.88.asp) to within 3 points, most of it two years' growth.
- Puerto Rico: [Census Bureau QuickFacts](https://www.census.gov/quickfacts/geo/chart/PA,KY,UT,MI,NJ/EDU685219), 2018 to 2022.
