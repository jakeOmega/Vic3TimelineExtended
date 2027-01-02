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
   Territories of one owner with similar incomes are balanced together and shared out by state afterwards. Bolivia, both
   Chinas, India, Japan and the Philippines have a row for each state or region, with its own work and income (`BY_STATE`):
   each is balanced as one, because split by income Japan's textiles all went to Kyushu and Shanghai had a quarter of its
   factories.
3. **Buildings.** A linear program picks how many levels of each building, and which production methods, make every
   country produce what its people and factories use, while farm, industry and service jobs come out as the tables say.
   Each country only uses methods its technology and laws allow; poor ones use older methods than their technology does.
   Methods from the newest technology era are left out but for a few (`IN_USE`), and so are oil-fired power and
   electric arc steel (`NOT_YET`), because factories had not changed over by 1946. The game's AI and players switch to them from there.
   America alone starts with about twenty of the newest methods (`AHEAD`): catalytic cracking, kraft paper, electrified drilling,
   draglines, centralized traffic control and the like, which it ran by 1946 or within a year or two. Started on the older ones like
   everyone else, it made 84% more by January 1951 than in April 1946 (games S and T; about 20% in fact), and 53 points of that
   came from its AI switching methods in place. The same real income now takes 8,549 levels instead of 9,316. Running every building on the best method
   its technology allows would now add 42% to its output instead of 67%; what is left is mostly steel, offices and textiles,
   whose next methods did come later. The price is that 81% of its workers have jobs by the calculator instead of 91%, and 19% are peasants instead of
   9% (18% of Americans lived on farms in 1946, from memory). Left alone, the program spent those hands on mines dug without explosives, half again as many
   builders or 350 aeroplane factories, so for a country ahead it may not (`ways`, `most_builders`, `glut`).
   What armies and fleets use, from `data/forces/`, is part of that, so rerun this after a change there.
   A country's buildings may add no more value than its real income allows, less what its peasants grow
   (`Territory.output`), so jobs give way where the game's methods make too much for the workers a poor country had. The
   rest work their own land. `data/measured.csv` corrects that by how rich the last test games showed each country beside
   the United States, a month in and in July 1947: by the short game of December 25, 2026 most countries beside America were a tenth to a fifth too rich, and the Soviet Union 28%, so they build less
   (`measured`). In the table, `used` is the correction those games' files were built with, so replace all three
   columns together. A country's companies get at least the works they need to stay open, and countries over 30 million
   people have cotton mills whatever the balance says (`floors`). Every country also has the builders for four fifths of the new
   building it asks for (`BUILDERS`; with all of it, Communist China's couldn't pay their staff). Both Chinas had three fifths of theirs, building cost 40% over its base price there, and in the
   twenty-fourth test game neither economy grew after 1948. The war was the greater part of it: in the twenty-fifth, where it ended in May
   1948, China's income a head grew 24% by 1955 and was 0.054 of America's (about 0.053 really, Maddison, from memory), without these builders. Indonesia, South Africa and Venezuela were short too. Countries under $7,000 a head (1990 dollars) may also run farms, mines and factories a step
   behind their newest method, which gives more people work for the same output.
   The balance is struck twice. The first shows how many buildings of a kind stand together in each state, and the
   second counts what economies of scale add to them (1% for each level past the first, up to 20 to 50) and what war
   damage takes (`at_scale`). Landowners and capitalists are few but buy much, at a wealth of about 45, so their number
   comes from the farms and factories they own. Peasants sell what `Territory.garden` says and buy a twentieth of what
   they need, or 15% on collective farms (`COLLECTIVE_SPENDING`, as the main mod's law has it).
   Nor may its buildings, their owners' offices, its armies and its officials ask for more workers than it has: 30%
   of its people, less a tenth (`IDLE`): about 4% were out of work, and the rest go to what the game adds. With 4% Switzerland
   had more jobs than people in the test games, and its trade center lost its staff to other employers. Factories have two degrees of automation to pick from, by income.
   The game sets how many town centers there are: a level for each 50 urbanization of the other buildings, subsistence
   farms apart (matched against the logs of the test games, within 5% for the big countries). In the Soviet Union
   `te_late_start_few_shops` makes it 100, fading over 20 years. At 50 its towns made twice the services the country could buy, and in
   the big cities more than that. Private trade was banned there in October 1931 ([source](https://www.gw2ru.com/history/1214-private-business-ussr)).
   100 for every country left a fifth of Americans on subsistence farms. The program holds to that,
   and picks what each center makes to fit the buyers.
4. **Trade.** Goods tied to land (oil, rubber, metals, crops) flow between countries. Trade centers are sized to what crosses the border
   of a whole market, and sit in its leading country.
   Oil is known by country: `data/oil.csv` has what each pumped in 1946, no country pumps more, and those with more than
   they use sell up to six tenths of it (`OIL`: with more, the calculator has Venezuela's oil fall a third under base). Half of
   what exported oil earns doesn't count against the seller's own income, since foreign companies took it (`ABROAD`). `BARREL` is set so that America, two thirds of the world's oil, about covers its own use.
   For America, Canada and Britain it is also known by field: `data/oil_fields.csv` has the barrels of each state (the Bureau of Mines'
   Minerals Yearbook for 1947), a level for each 14,700 barrels a day (`RIG`), or 23,500 for America's electrified rigs. They have rigs nowhere else at the start, and only these
   deposits are found. Left to the size of vanilla's deposits, California had no wells and the Dakotas had 24, half of Canada's stood in
   Ontario, and Britain's stood in East Anglia and Lancashire instead of Trinidad and Brunei. A state with a rig has its whole deposit
   found on the first day, so in test games S and T (to 1951) Ontario grew to 36 to 46 rigs and pumped 6 to 8.5% of the world's oil. The other countries still go by the
   deposits; the Soviet Union's are as far off (Siberia has 20 levels, where nothing was pumped before the 1960s, and Baku 7).
   Rubber is known by state: `data/rubber.csv` has what each producer grew in 1946 (the International Rubber Study Group's
   figures), a level for each 10,250 tons (`KILOTONNES`), so that Malaya's 410,000 fill the 40 levels its state has room for.
   Nowhere else has any at the start, and growers sell all they don't use. Producers under 5,000 tons are left out, and
   Mexico, Ecuador and Bolivia, whose figures for 1946 can't be read in the source (about 11,000 tons together). Left to
   the balance, France grew half of the world's plantation rubber in Gabon, and Malaya, Sumatra's estates, Sarawak, Liberia and
   Nigeria had none. A country that can neither grow it nor make it from oil gets about three fifths of what it would use.
   Synthetic rubber keeps too large a part, four fifths of the world's against about half in fact: vanilla's plants also
   stand for the tire makers.
   Cars, steel and ships are made part of the way toward where `data/real_output.csv` says (`factories_abroad`), and carried to
   where they are used. `MEASURED` says how far for each good: three quarters for cars, about a third for steel and all of it for ships.
   Going further with cars and steel moved small countries' incomes and took workers from America's farms. With a third for ships, the size of
   Britain's yards hung on what the first balance happened to give them (36 levels in one build, 16 in the next). The Soviet Union, Germany and Japan
   made no returns of ships, so theirs stay as they are (`UNKNOWN`). A country delivers what it sells of these goods, oil and
   grain before its own people have enough (`FIRM`). Where a country is in both tables, `real_output.csv` decides the goods it
   lists and `exports.csv` the rest.
   Every country with a port and 140,000 industrial workers (`YARD`) gets a shipyard of its own, and so do six subjects
   that leave their overlord's market by 1952 (`APART`). The plan had Britain sell steamers to all of them, but in the
   twenty-fourth test game a dozen got none: a port without any gives a quarter of its ships and hires nobody, and then
   buys no steamers either. A yard makes far more than a small country's ports use, so it will stand partly idle.
   In the twenty-fifth game about half of all ports had staff in 1948 to 1955, with ships cheap nearly everywhere, so a
   country in `data/ports.csv` gets at most 1.3 times what had staff there (`PORT_ROOM`), and one for each coastal state.
   Norway's ports follow its merchant fleet (`data/works.csv`), and the ships they sail for others count as sold abroad
   (`freight`). The calculator doesn't trade ships, so it reads Norway about a tenth too poor.
   Eight small countries sell what they really sold (`data/exports.csv`: Swiss machines, Finnish paper, Uruguayan wool)
   until it pays for all they buy (`paid_for`). Before that the plan let Denmark buy goods for a fifth of its income and
   sell almost nothing. Their centers are sized to four fifths of that trade (`SELLERS`), because the calculator says more
   could not pay their staff, and the clerks count among the workers a country has.
   Gold is known by country too (`data/gold.csv`), since the mints buy any amount at one price. Vanilla's gold fields,
   the Rand's among them, are used up and turned into mines as the game is set up.
   `data/works.csv` lists works known to have run that no balance would ask for, by state: Bolivia's tin (as lead), Kuwait's
   first well, Japan's silk, the steel of Yawata and Jamshedpur, and the mills of Calcutta, Bombay and Ahmedabad. They are
   built whatever the balance says, within what the land allows, and what such a mine or farm makes beyond its market's use is the first
   to be sold abroad.
   A market that can't make what it promised to sell sells less. Where a market is short, the program spreads the
   shortage over many goods: past a third of what people want, each unit missing counts double.
5. **By state.** Farms and mines go where the land and deposits are, factories where people are left over from them and
   from the free land (`spare_hands`): shared by population alone, half of Hamburg's and Berlin's workers stood idle.
   In the countries of `BY_STATE` they go by the industrial workers in the tables, less the state's miners.
   Government offices follow what the country's services need, less what economies of scale add: without that China made
   almost twice the bureaucracy it used, on a third of its GDP. Universities, railways, power plants and ports follow population and what the state's buildings
   use. A country without a coast trades through a neighbor's ports, by a transit rights article in
   `common/history/treaties/`: without one it can't buy or sell anything. Its trade centers import the ships they need,
   and need the full amount: with a tenth of it they bought none and lost three quarters of their trade. Switzerland gets most of its ships from France by a second treaty, because its traders
   stop buying after two shipments: a third would bring the price at home down to the world's. Once a treaty no longer binds, an AI
   may leave it, so the transit treaties and the Swiss ships bind past 2000: when Switzerland's lapsed in October 1959 its GDP fell by three quarters. Every coastal state gets at least one port, because without one a state overseas is cut off from its market.
   A state whose buildings need electricity gets at least one power plant, and where people earned over $1,500 a year
   (1990 dollars) each state with one starts with a grid transfer station, the main mod's regional power grid.
   The American zone's south can't reach its port, Bremen, by land, so in America's market its five states, with 15 million people,
   were cut off, the only ones in the world on day one. The zone has a market of its own (`grant_own_market`, in
   `history/diplomacy/te_late_start_zone_markets.txt`) and transit rights through the British zone. Its 16 trade centers come from
   `traders()` but are built by script as the game opens (`OWN_MARKET`). Bremen, with 444,000 people, is the part cut off now.
   A split state's land and deposits are shared as the game does: a prime province counts five times, an impassable one
   not at all, and the result is rounded (matched against the first test game's log).
6. **Owners.** The state owns public buildings, and all industry under state-run economies. Farms belong to landowners,
   to their workers, or to cooperatives, by the law on land. The rest belongs to investors in the country's largest state.
   Its trade center stands there too. India's and Portugal's are named (`SEATS`): the most people were in East Bengal and
   Mozambique, so that in every game to December 27, 2026 Pakistan left with India's trade center and a third of its firms,
   and India's GDP fell 18% in 1947.

7. **Farmland.** Vanilla's arable land suits 1836. Where a state's land has no room for nine tenths of its farmers on
   subsistence farms, counting the land technology adds, `te_late_start_add_farmland`
   adds land as the campaign opens (Shandong, Java, the Nile delta, Bihar and about 160 more). It gives more where the
   buildings left too many people without work, and where one owner of a split state has more people than land; then every country gets at once the land
   the main mod gives for its technology. The game holds buildings to the map's own land as it sets them up, so farms are
   planned within that. It limits only a few small places (Transvaal, the Kuban, Hesse); the rest of the land goes to
   subsistence farms.
   How many stay without work, and why states shared by two countries need an effect of their own, is in
   [unemployment_method.md](unemployment_method.md).
8. **Power.** As a new game opens no power plant has run, so the game puts every building whose method needs electricity
   back on the first method of its group: in the fifth test game wood stood at 99% over its base price, small arms at 87%
   and explosives at 51% for want of it. `te_late_start_power_on` puts the methods back ten days in.
   It goes by country only where every building of a kind there runs on electricity, and by state elsewhere. Until January 1, 2027 each
   country's most used electric method went to all of them: 987 levels in 17 countries, planned for diesel, steam or hand work, among them 201 of Britain's
   railways and 156 of America's motor works. In the save of April 1946 from game S 711 of them had switched. By the calculator
   it cost America 1.5% and Britain 1.3% of what their buildings add, and gave Brazil 18% and France and Portugal 2%.
   A method given to a building that already runs it is listed twice, and the building then works, sells and employs twice over. In a
   save of the 2026 start, whose files began as copies of these, 738 of 743 town centers had one so, with about 8,100 workers a level
   instead of 4,000. So no history file sets a method any more, and every switch by script asks first (`te_late_start_run_on`). The town
   centers get theirs on the first day (`te_late_start_run_towns`). In the short game of December 25, 2026 (build
   a2563e15, to January 1948) no building of 14,896 had a method twice, and town centers employed about 5,000 workers a level. `data/measured.csv` comes from it.

## What it leaves rough

- Factories follow population, not real industrial districts, except in the countries of `BY_STATE`, which go by the
  tables' industrial workers. American states have their real populations and an estimated industry.
- Railways are sized for infrastructure, so transportation is cheap in rich countries.
- Living standards in the model sit at its ceiling nearly everywhere, so real ones in the game may start lower.
- The game works out wealth and literacy again when a new game starts. Wealth comes out much lower in rich countries, and
  literacy between 20% and 40% everywhere, whatever the tables say: Americans at 29% in place of 96%, Ethiopians at 21% in
  place of 3%. `te_late_start_people_again` raises those left below the tables' wealth and sets the tables' literacy right
  after that, and `te_late_start_skills_again` has the main mod work out who can do skilled work again. The census of the
  first day is logged before both. In the first five test games literacy was still the game's own, so engineers ran out
  (0.9 to 1.0 trained for each job in the big economies) and factories stayed partly empty.

## How builders choose their method

The AI goes by what a method earns, since the main mod took vanilla's `ai_selection = most_productive` out of
`common/production_method_groups/13_construction.txt`. That line has the AI run the method that builds the most, whatever it earns, which
suits vanilla, where the state pays the sectors. Here they live off their sales. By January 1950 in the twenty-fifth test game China's AI had 84 of
97 levels on steel frames, 41.5 of them staffed: glass was 71% over base, steel and explosives also dear, and two sectors looked at
could offer 12% and 35% of the usual wage. Iron frames next door were full.

China starts on iron frames, but at start prices steel frames earn more there, as in most countries, so the start alone can't hold it. With
both Chinas all on steel frames the estimate has glass 78% over base and a loss on every level, as the game had. Going by profit, as
the AI does for factories, it should stop at about a fifth on steel frames, where the two earn about the same and both pay. That
rests on a reading of the AI's defines (a base of 1,000 plus a level's profit, times 0.9 for a change to a method that makes more), which no game has
confirmed; the self-check `late_start_builders` asks in January 1950.

## Prices and profits without the game

`tools/estimate_economy.py [TAG]...` works out from the written files what each market makes and uses, its prices, each
country's GDP, and what each building earns over its costs at a wage tied to GDP per person. Run it after a change and
before a test game: prices should sit near base, and few buildings should lose money. Set beside the eighth
test game a month in, the big countries' GDP came within a fifth but for Japan's, Canada's, Belgium's and Mexico's, and goods' prices close but for services, which the game had far cheaper. `--no-power --game <every debug.log>` sets it beside a game's first day instead.
`--apart` shows the markets after India has left Britain's: neither's GDP should fall much.

Laws count since the balance pass: lightly regulated banks give town centers 20% more output, unregulated ones 25%. America, Belgium,
France, Czechoslovakia and the Soviet zone lost that 20% when their banking laws were corrected. It costs them little, because
their towns made more services than people could buy: America, France, Belgium and Czechoslovakia lose under half a percent of
GDP and the Soviet zone about 2.5%, while services cost 6 to 9 points more in the first four and towns pay about as well as before.
`build_economy.py` leaves the bonus out (`by_law`): with it, poor countries came out 3% to 5% poorer beside America.

`--real [GOOD]...` sets each country's part of the world's cars, steel, coal, oil, electricity, ships and grain beside its
real part in 1946 or 1947, from `data/real_output.csv` (sources in `data/sources/real_output.csv`, estimates marked), and
lists the widest gaps. Until December 25 each country made what it used itself, so 50 countries made cars, America half of
them instead of four fifths, and Venezuela pumped a third of its real part of the world's oil. Since then, against the version before:

| Good | Country | Real | Before | After |
|---|---|---|---|---|
| Cars | United States | 81.6% (1947) | 50.7% | 75.0% |
| Ships | United Kingdom | 56.7% (1947) | 34.1% | 55.9% |
| Ships | United States | 7.8% (1947) | 27.0% | 12.6% |
| Steel | United States | 51.3% (1946) | 35.8% | 40.0% |
| Coal | United States | 43.1% (1946) | 30.1% | 31.7% |
| Oil | United States | 62.6% (1946) | 75.6% | 70.0% |
| Cars | United Kingdom | 7.6% (1947) | 17.7% | 9.5% |
| Oil | Venezuela | 14.9% (1946) | 5.4% | 12.0% |
| Ships | Sweden | 10.6% (1947) | 1.3% | 2.8% |
| Steel | Soviet Union | 17.3% (1946) | 8.2% | 11.7% |

Moving steel further than a third of the way was tried again for the balance pass. At 0.55 America goes from 39.8% to 42.7% and the
Soviet Union from 11.6% to 13.7%, but American mills fall from 5% over their costs to 3%, steel costs up to a quarter more in
small countries, and Norway loses 9% of its income beside America's, New Zealand 6%. A mill hires at 15% over its costs, and pay is
only a tenth of what it sells, so no method helps: steel has to cost some 10% more than its base price. It does in small countries,
and doesn't in America, which has mills to spare. More mills there would only stand emptier.
In the twenty-fifth test game American steel stood at its base price from 1948 to 1955, with iron and coal under theirs, while
factories lacked workers: `te_late_start_home_and_college` fades sooner since.

## How fast it grows

In the long game of December 27, 2026 (d9fd8188, to January 1956) America's income a head grew 56% from 1948 to 1955, against 20% in
fact, so everybody else fell behind it. Its investors put 14% of its GDP into new buildings in 1948 and 26% in 1955; the real share was
about a sixth (a figure from memory). `te_late_start_spending_at_last` takes over half of what they put aside, fading over twenty years. It works
through the main mod's `country_weekly_investment_pool_mult`, which the banking entry reads, so it does nothing with that rule off.
American firms owned 58 levels abroad in 1948 and 2,169 in 1955, 498 of them in France and 419 in Britain, so this slows those too.

What is left and why: Britain's and Canada's power can't cross a border, and the game has no rivers to make it from. More
coal and steel in America takes the workers who grow its grain. The trade needs 1,028 trade centers instead of 848, and by the
calculator an average one still earns twice what it pays its staff and ships.

By the owner's experience of games that began in 1836, oil, automobiles, tools, rubber and most mines earn well at this
stage, farms and food moderately, power little, and steel, engines, textiles, furniture, shipyards and most arms hardly
at all. A big difference is a warning, not a mistake in itself.

## The plan

In a market economy investors order most new buildings, from the investment pool. A command economy has next to no pool, so
its government has to, and the AI's hardly does. Read from the saves of games Q, S and T:

- **No builders.** The Soviet Union had 102 Construction Sectors in April 1946 and still 102 in April 1957 (T) and April 1965 (Q),
  99% staffed in 1957 and earning five times what its average building did. Yugoslavia stayed at 18, and Communist China at 132
  from 1950 to 1957. Britain went from 105 to 275 and 406, America from 252 to 673 and 832. The main mod gives a sector a high `ai_value`, and
  why the engine doesn't act on it for a government isn't known.
- **Hardly any factories.** From October 1949 to April 1957 (T) Soviet tooling workshops stayed at 140, paper mills at 251, glassworks at 95,
  explosives at 11 and automobile plants at 26, all staffed and making money. Universities went from 186 to 456.
- **So the money lay idle.** In T the treasury grew from about £13M in 1952 to £185M in April 1957. The queue held 14 levels then,
  which can take 840 points a week, and the government could have paid for about 2,400 (worked out from the save).

`common/scripted_effects/te_ls_plan.txt` does what the planners did. Each month an AI with a command economy and money its queue
can't use (`te_ls_plan_idle_points`, by the main mod's own sums) orders:

1. up to three Construction Sectors, while the construction good costs at least 95% of its base price and under a tenth of the sectors are under way;
2. two, four or six levels of the factories and mines that earn most for what they cost to build, each fully staffed and
   profitable, never more than a level and a twentieth of a kind at once.

It stops by itself: with no idle money nothing is ordered, and a good made in plenty stops earning. It gives no bonus and no
free building, and it applies to every AI with a command economy. A player's country is left alone.

**What it should do, an estimate, unplayed.** About 1,000 more points a week in the 1950s are worth some £15M to £25M of Soviet GDP
for each year they go on. That is a good deal beside £378M in January 1955 (game U) and doesn't reach Britain's £680M. The rest is Britain: from 1946 to 1957 its real output grew 24% and the Soviet Union's 118%
(Maddison Project, [Our World in Data](https://ourworldindata.org/grapher/gdp-maddison-project-database)), and game T's grew about 106% and 150% at base prices. Before 1949 it does next to nothing,
since the Soviet budget has no surplus then. The self-check `late_start_plan` and the monthly lines `TE_LATE_START plan:` say what it ordered.

## British building licenses

Until November 1954 nobody in Britain could put up more than a small building without a license under
Defence Regulation 56A. From January 1954 a factory needed none for work of up to £25,000, where the limit had been £2,000
([Hansard, November 30, 1953](https://api.parliament.uk/historic-hansard/commons/1953/nov/30/building-licensing-arrangements)), and the
regulation was to be revoked on November 10 ([Hansard, November 2, 1954](https://api.parliament.uk/historic-hansard/commons/1954/nov/02/building-licensing-termination)).
The game's Britain had nothing of the kind. Its government ordered no buildings at all in games S, T and U (the purchase it sets is 0 in every save read),
and its investors bought 180 points of construction a week in April 1946, 1,170 in April 1949 (S), 1,640 in October 1950 and
2,050 in April 1957 (T).

`te_late_start_building_licenses` takes half of what goes into Britain's investment pool to the end of 1950, then fades to nothing in
November 1954 (`te_ls_licenses.txt`). Investors spend a 24th of the pool a week, so they build half as much from about half a year
on. The owner chose this (January 1, 2027) over dearer building in every start and over waiting for a test game.

- **What it should do, an estimate, unplayed:** a quarter to a third less British building from 1946 to 1954, and about 10% less GDP in 1955.
  That brings game U's £680M to about £610M, still well above the Soviet Union's £378M there; the plan and the reserves are the other part.
- **The shape is a choice.** The real limits went up and down between 1945 and 1953, and the game's half to 1950 is a round figure.
- **It covers the colonies too**, since a country has one pool.
- **A way out:** it ends when Britain takes Laissez-Faire. The AI kept Interventionism to 1957 in game T.
- It works through the main mod's `country_weekly_investment_pool_mult`, as the American one does, so it does nothing with the banking rule off.
- The self-check `late_start_licenses` reads in January 1948 whether the pool holds less than it would without it.

## Tuning after a test

Rich small countries come out poor in money, though their people live nearly as well as Americans do. At base prices
their buildings are worth about their real income. What takes it away is that they buy oil, copper, sulfur and coal
at up to double price, and that services, of which they have too many, are cheap. In the twenty-second test game
Switzerland's oil, copper and sulfur stood 36% to 74% over base. `data/exports.csv` closes part of the gap by the
calculator: Switzerland from 0.70 to 0.80 of its real income beside America's, Finland 0.79 to 0.89, Uruguay 0.74 to 0.84,
Sweden 0.84 to 0.90, Ireland 0.80 to 0.84, Denmark 0.53 to 0.57. Iceland and Luxembourg stay far too poor: with 130,000 and
290,000 people, one level of a building is too much of anything. Tried without use: letting everyone import all it lacks
rather than 60%, twice the trade centers and nothing more to sell, half the town centers, and no steel mills where there
is neither coal nor ore. Read a small country's figure as the mean of several runs: the order in which the calculator settles trade
moves Denmark's by a tenth.

`debug.log` has a `TE_LATE_START census` line for every country on the first day, after a month, each half year until
1948 and each January from then to 1955: GDP, wealth, standard of living, idle workers. Fifteen countries also log their prices and how full their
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
