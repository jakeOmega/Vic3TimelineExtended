# The economy, 2026: the method

`tools/build_economy.py` turns `data/economy/` (people, income, work and schooling by territory) into populations, buildings, methods,
farmland and companies. How it balances a market is described in the 1946 start's `../../late_start_1946/docs/economy_method.md`.
What differs in 2026 is below. None of it has been played: the first game with it is still to come.

## What stands where

| What | Follows | From |
|---|---|---|
| Mines of coal, iron, copper, lead, sulfur, bauxite, manganese, graphite and the three of tech metals | each country's part of what the world digs | `data/minerals.csv` |
| Steel, cars, chips, ships, fertilizer, aircraft, software, robots, tourism | each country's part of what the world makes, mixed with its own use (`MADE`) | `data/industry.csv` |
| Nuclear, hydro and renewable plants | each country's own mix of power. The rest is burnt, in oil plants where oil leads | `data/industry.csv` |
| Oil | wells, as far as the map has fields | `data/oil.csv` |
| Dams | states with a river on the map | `data/rivers.csv`, by `build_map.py rivers` |
| Everything else | the balance of what the country itself uses | |

The shares are goals. Land, workers (`DIGGERS`) and income (`DIGGING`) stop a country short of them, and what one can't dig goes to
the others. Where the plan has no answer at all, the country holds 60%, 30% or none of its goals, and the tool says so. By the
tool's own count, a sixth of the world's steel stands in the wrong country, a fifth of its cars, and a quarter of its ships and
chips. Taiwan's chips fall furthest short: 6% of the world's instead of 17%, though chips may take 45% of a country's income (`LIMITS`).

**Still far off:** half the bauxite and three quarters of the cobalt are in the wrong countries, and a third of the manganese. China, Ghana, Brazil and others
have no land for one or more of these mines on the map. Guinea and the Congo do, but mines at the plan's size may take no more than
35% of a country's income (`DIGGING`), which stops both early.

## Money and work

- **Starting wealth** is what incomes suggest, but no more than the country can keep up on 65% of what its buildings add (`SPENT`).
  In the fourth test game the rich countries started at 26 and fell to 17 to 19 within the year, and their towns' services with them.
- **Town centers** come with the other buildings, whatever anyone buys. A plan that is paid for filling jobs takes department stores
  everywhere and makes three times the services people want, so services left unsold cost it dearly (`UNSOLD`).
- **Methods.** Countries over 16,000 dollars of 1990 a person run the newest method or the one two steps behind, poorer ones older ones too (`OLDER`).
  On the newest alone, nearly half of America's workers had no job.
- **People without land.** The Comoros and East Congo hold next to no farmland on the map. Those who would farm work in simple
  factories instead (`LANDLESS`). A quarter to two fifths of them are still idle in the estimate.
- **Trade.** Every country of 30,000 people has a trade center, one more level than the plan's goods fill. The smallest buy most of
  what they use, and food cost double there. Nauru and Tuvalu are too small for one.
- **Small states** (under 500,000 people) get no power grid, and no data network or power plant unless it would be used.
- **Memory.** A country opens a factory in a second state only past ten levels (`TOGETHER`). The files hold about as many buildings
  as those of the fifth test game, which ran at the test laptop's limit.

## Checking it without the game

`tools/estimate_economy.py [TAG]...` reads the written files as the game would and works out prices, output and each building's
profit on the first day. It carries goods between about 190 markets. In December 2026 most world prices came out within 20% of
their base. Ships, opium, wine, tea, coffee and tanks were dearer, by a third to two thirds. Airports and tourism run at a loss
everywhere, because the main mod's methods use nearly as much as they make.

It is an estimate. It leaves out throughput bonuses, qualifications and tariffs, and its trade is freer than the game's.

In the game, `TE_MODERN_START poor` names each month of 2026 the countries whose average standard of living is under 5. The main mod's
State Collapse opens under 4 and takes a country down a year later.
