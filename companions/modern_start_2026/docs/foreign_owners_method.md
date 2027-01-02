# Foreign owners, 2026: the method

Each country's private works open the game with foreign owners in the part that foreigners really own. Asked for by the mod's owner on January 2, 2027, for
Ireland: its GDP is swollen by foreign firms, and it should keep that GDP while the profits leave. It is one rule for all, and names no country.

## The table

`data/foreign_owners.csv` has a row for each country and industry: the percent of value added in firms under foreign control, and the owners' parts of it.

- **80 economies** come from the [OECD's database on multinationals](https://www.oecd.org/en/data/datasets/global-value-chain-data-across-trade-multinationals-and-services.html),
  2026 edition, for 2023. The percent is from value added, the owners from output. A firm counts as foreign with at least half of it in foreign hands.
  The OECD fills gaps with estimates, so single rows can be odd: all of Mexico's software is foreign there.
- **Serbia, Bosnia and North Macedonia** come from [Eurostat](https://ec.europa.eu/eurostat/databrowser/view/fats_activ/default/table). It withholds most owners by
  industry, so these three have the same owners in each.
- **Where both have a country they agree:** Irish software 95% and 96%, Irish food 70% and 72%, Czech cars 91% and 87%.
- **Every other country has no row and no change**, since there is no figure. Poor countries' mines are probably more foreign than the game shows.
- Hong Kong and Macau count as China, as on the map, so their firms in China are not foreign.
- `INDUSTRIES` says which buildings stand for which industry. Weapons have none, as most states keep them from foreigners, nor does land.
- The tables themselves (60 MB) are not in the repository. `build_foreign_owners.py table` writes the csv from them.

## In the game

`tools/build_foreign_owners.py` runs at the end of `build_economy.py`, after the companies, or by itself on the files that are there.

- **What companies own abroad counts toward the percent**, such as Volkswagen's works in Czechia. No company loses a level.
- The owners are investors: the foreign country's financial districts, in its states by what their investors own already.
- Russia and Ukraine own nothing in each other.
- **GDP stays where the works stand.** The game counts production, whoever owns it. The dividends go to the owners' country, and with them the jobs in its
  financial districts, 70 for each level. That is too little to plan the economy anew for: about 11,000 jobs in Ireland.
- No treaty goes with it. The companies' holdings of test game 39 had none either, and all were there after a year.

## To read in the first test game

- `TE_MODERN_START foreign owners` and `TE_SELF_CHECK modern_start_foreign_owners`, in February 2026 and January 2027: whether the owners keep what they have.
  An AI may nationalize it.
- GDP and standard of living of Ireland, Romania, Hungary, Czechia, Slovakia and Singapore against the game before: their investors have less to spend and invest.
- The game lets works with foreign owners aim for lower wages, by up to a quarter (`BUILDING_FOREIGN_OWNERSHIP_WAGE_FACTOR`).
