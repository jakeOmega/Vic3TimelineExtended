# People and buildings, 1946: the method

`tools/build_economy.py` turns `data/economy/` (people, income, work and literacy by territory) into populations and
buildings. It needs SciPy, which nothing else that runs here does: `pip install scipy`. Without arguments it writes the
files, in about a minute; `--check` says whether they are current; `report` prints each market's balance.
`test_late_start_1946.py` checks the files against the map, the tables and the game's own names, without SciPy.

## What it does

1. **People.** Each state gets its row's population, split by `state_pops` where known, otherwise in proportion to
   vanilla's 1836 populations. Cultures come from the row, or else from vanilla's 1836 mix. The game sorts people into
   jobs itself.
2. **Countries.** Each country is balanced by itself, subjects too, though in the game a subject trades in its overlord's
   market. Balanced as one market, an empire got each industry wholly in one of its parts: all of Britain's builders went
   to India and Japan had no coal mines, and when India left in the sixth test game its GDP halved within weeks.
   Territories of one owner with similar incomes are balanced together and shared out by state afterwards.
3. **Buildings.** A linear program picks how many levels of each building, and which production methods, make every
   country produce what its people and factories use, while farm, industry and service jobs come out as the tables say.
   Each country only uses methods its technology and laws allow; poor ones use older methods than their technology does.
   Methods from the newest technology era are left out but for a few (`IN_USE`), and so are oil-fired power and
   electric arc steel (`NOT_YET`), because factories had not changed over by 1946. The game's AI and players switch to them from there.
   What armies and fleets use, from `data/forces/`, is part of that, so rerun this after a change there.
   A country's buildings may add no more value than its real income allows (`Territory.output`), so jobs give way
   where the game's methods make too much for the workers a poor country had. The rest work their own land.
   Nor may its buildings, their owners' offices, its armies and its officials ask for more workers than it has: a quarter
   of its people, less the 4% out of work. Factories have two degrees of automation to pick from, by income.
   The game sets how many town centers there are: a level for each 50 urbanization of the other buildings, subsistence
   farms apart (matched against the logs of the test games, within 5% for the big countries). The program holds to that,
   and picks what each center makes to fit the buyers.
4. **Trade.** Goods tied to land (oil, rubber, metals, crops) flow between countries. Trade centers are sized to what crosses the border
   of a whole market, and sit in its leading country.
   Oil is known by country: `data/oil.csv` has what each pumped in 1946, no country pumps more, and those with more than
   they use sell all of it. `BARREL` is set so that America, two thirds of the world's oil, about covers its own use.
   A market that can't make what it promised to sell sells less. Where a market is short, the program spreads the
   shortage over many goods: past a third of what people want, each unit missing counts double.
5. **By state.** Farms and mines go where the land and deposits are, factories where industrial workers and people are.
   Government offices, universities, railways, power plants and ports follow population and what the state's buildings
   use. A country without a coast trades through a neighbor's ports, by a transit rights article in
   `common/history/treaties/`: without one it can't buy or sell anything. Every coastal state gets at least one port, because without one a state overseas is cut off from its market.
   A state whose buildings need electricity gets at least one power plant, and where people earned over $1,500 a year
   (1990 dollars) each state with one starts with a grid transfer station, the main mod's regional power grid.
   A split state's land and deposits are shared as the game does: a prime province counts five times, an impassable one
   not at all, and the result is rounded (matched against the first test game's log).
6. **Owners.** The state owns public buildings, and all industry under state-run economies. Farms belong to landowners,
   to their workers, or to cooperatives, by the law on land. The rest belongs to investors in the country's largest state.

7. **Farmland.** Vanilla's arable land suits 1836. Where over 70,000 farm people would share one unit, `te_late_start_add_farmland`
   adds land as the campaign opens (Java, Tonkin, Shandong and about thirty more); then every country gets at once the land
   the main mod gives for its technology. The game holds buildings to the map's own land as it sets them up, so farms are
   planned within that. It limits only a few small places (Transvaal, the Kuban, Hesse); the rest of the land goes to
   subsistence farms.
8. **Power.** As a new game opens no power plant has run, so the game puts every building whose method needs electricity
   back on the first method of its group: in the fifth test game wood stood at 99% over its base price, small arms at 87%
   and explosives at 51% for want of it. `te_late_start_power_on` puts the methods back ten days in.

## What it leaves rough

- Factories follow population, not real industrial districts, except where a region gave `state_pops`. American states
  have their real populations and an estimated industry.
- Railways are sized for infrastructure, so transportation is cheap in rich countries.
- War damage is in the income figures, and the states start devastated too ([war_damage_method.md](war_damage_method.md)).
  Buildings are not yet sized for that, so the hardest-hit countries start up to 9% below their income.
- Living standards in the model sit at its ceiling nearly everywhere, so real ones in the game may start lower.
- The game works out wealth and literacy again when a new game starts. Wealth comes out much lower in rich countries, and
  literacy between 20% and 40% everywhere, whatever the tables say: Americans at 29% in place of 96%, Ethiopians at 21% in
  place of 3%. `te_late_start_people_again` raises those left below the tables' wealth and sets the tables' literacy right
  after that, and `te_late_start_skills_again` has the main mod work out who can do skilled work again. The census of the
  first day is logged before both. In the first five test games literacy was still the game's own, so engineers ran out
  (0.9 to 1.0 trained for each job in the big economies) and factories stayed partly empty.

## Prices and profits without the game

`tools/estimate_economy.py [TAG]...` works out from the written files what each market makes and uses, its prices, each
country's GDP, and what each building earns over its costs at a wage tied to GDP per person. Run it after a change and
before a test game: prices should sit near base, and few buildings should lose money. With `--no-power --game <every
debug.log>` it sets itself beside the fifth test game's first day: half of 246 prices came within 8 points, the American
GDP within 10%, those of China and Britain at half and two thirds, because the poor there buy more services in the game. `--apart` shows the markets after India has left Britain's: neither's GDP should fall much.

By the owner's experience of games that began in 1836, oil, automobiles, tools, rubber and most mines earn well at this
stage, farms and food moderately, power little, and steel, engines, textiles, furniture, shipyards and most arms hardly
at all. A big difference is a warning, not a mistake in itself.

## Tuning after a test

`debug.log` has a `TE_LATE_START census` line for every country on the first day, after a month and each half year until
1948: GDP, wealth, standard of living, idle workers. The six biggest economies also log their prices and how full their
buildings are, which shows whether output is held back by buyers, workers or a missing good. `idle` lines name the states
where more than an eighth of the workers have no work, and the farmland still free there. `tools/read_census.py <every debug.log>` sets them beside the real
incomes in the tables. If a good is short everywhere, change the demand in `wants()`; if a country is too poor or too
rich, change its `gdp` in the table first.

What the first four test games showed: with the newest methods, steel mills alone used a third of America's electricity,
and motors, oil and power plants mostly fed each other. Towns sold three times the services people bought. In the fourth
game's January 1947, nine tenths of America's power plants and a third of its factories were less than half staffed, and
its peasants had risen from 3% to 17%. The methods and the town centers above are the answer to that.
The fifth showed the lost literacy and electric methods described above. Peasants rise in every country's first year
because its subsistence farms start empty and fill, not because jobs are lost.
