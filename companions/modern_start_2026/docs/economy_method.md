# The economy, 2026: the method

`tools/build_economy.py` turns `data/economy/` (people, income, work and schooling by territory) into populations, buildings, methods,
farmland and companies. How it balances a market is described in the 1946 start's `../../late_start_1946/docs/economy_method.md`.
What differs in 2026 is below.

## What stands where

| What | Follows | From |
|---|---|---|
| Mines of coal, iron, copper, lead, sulfur, bauxite, manganese, graphite and the three of tech metals | each country's part of what the world digs | `data/minerals.csv` |
| Steel, cars, chips, ships, fertilizer, aircraft, software, robots, tourism | each country's part of what the world makes, mixed with its own use (`MADE`) | `data/industry.csv` |
| Nuclear, hydro and renewable plants | each country's own mix of power. The rest is burnt, in oil plants where oil leads | `data/industry.csv` |
| Oil | wells for at least 90% of what a country really pumps (half in nine countries), or 35% of its income | `data/oil.csv` |
| Dams | states with a river on the map | `data/rivers.csv`, by `build_map.py rivers` |
| Everything else | the balance of what the country itself uses | |

The shares are goals. Land, workers (`DIGGERS`) and income (`DIGGING`) stop a country short of them, and what one can't dig goes to
the others. All of a country's mines together may bring in 40% of its income (`PITS`): Australia, among the first in six ores, dug
until nothing else had workers. Where the plan has no answer at all, the country holds 60%, 30% or none of its goals, and the tool
says so.

**Mines need people nearby.** Much of the map's ore lies where hardly anyone lives. A state's mines may take 70% of its own workers
(`MINERS`), the ores its country leads in come first, and where people are short the mines run their newest machines.

By the tool's own count, a fifth of the world's steel stands in the wrong country, and a fifth to a quarter of its cars, ships and chips.
**Still far off:** Taiwan makes 6% of the world's chips instead of 17%, though chips may take 45% of its income (`LIMITS`). Chile digs
less than a third of its real part of copper, for want of people in its deserts, and next to no lithium. Three quarters of the cobalt are in the wrong
countries, since the Congo is too poor in the plan to run more mines.

## Money and work

- **Starting wealth** follows what people settled at in the fifth test game for a given output a head: 20 in the rich countries, which had
  started at 26, and 11 to 15 in the poor ones (`SETTLED`, `SETTLING`). None starts under 9. Shops and factories are planned for what
  incomes could buy with everyone at work. Planned for the starting wealth, rich countries had a third less to do.
- **Town centers** come with the other buildings, whatever anyone buys. A plan that is paid for filling jobs takes department stores
  everywhere and makes three times the services people want, so no plan may have them. In the eighteenth test game the towns of Britain, France and Italy had them, found 46% of the staff that takes, against
  80 to 98% elsewhere, and these three made the least of what was planned for them.
  They are as many as the game gives a state for its urbanization (`town_size`: 42.5 a level in America, 32.5 in China), and make what laws, the ministry of
  urban planning and a skilled public add. Until the thirty-first test game both were counted too low: over a third of America's town center levels and over
  half of Germany's and China's sold services for next to nothing. The plan may also light towns with electric lights of an older kind, because LEDs make 20
  services a level, more than market stalls do. Nearly every country opens with those now, and can change to LEDs once its people buy more.
  Planning services for only what people buy on the first day was tried and left out: it hardly changed the number of town centers, and cost Germany and
  Britain an eighth of the rest of their output.
- **Universities** are 1.5 levels for a million people in rich countries, fewer in poor ones. Where `data/graduates.csv` gives the part of a state's adults with a degree, so
  far only in the United States, the country's levels are shared by those instead: a level teaches a number of people, so more of them stand where more have
  a degree. This moves some from Texas and Georgia to New York and Massachusetts.
- **Headquarters** stand where their buildings do. Financial districts all opened in each country's largest state before, 14,743 of them in California, and
  its town centers with them.
- **Methods nobody can weigh.** Where no method of a group makes or uses goods, the balance can't tell them apart, and the tool took the last in the game's list: military
  research in nearly every university, and the naval focus in every shipyard, which sells a fifth fewer ships. It now takes what `CHOSEN` says and stops if a group isn't there. Buildings the game puts up itself open on the first
  method of each group. Barracks and financial districts get theirs by script (`te_modern_start_barracks.txt`): publicly traded districts have as many jobs as
  private ones and pay no shopkeepers. `UNCHOSEN` names the rest with the reason, and a test finds any that are missing.
- **Newer methods where incomes are high.** From an income of 16,000 (1990 dollars), food factories pack in flexible packaging and loggers use debarkers and
  chippers. The balance can't see why they would, as the older methods have more jobs. In a trial in the plan alone on December 31, 2026, food factories fell from 482 to 283 levels
  in the United States and 6% in the world, with 2% more groceries, and camps 27% in the world. Jobs moved by less than 1% in most countries, 1.4% in Spain and Poland for wood and
  2.4% for food.
- **Wood** is cut where it really is, like chips and cars (`MADE`): `data/industry.csv` has the FAO's roundwood removals of 2025, for fuel and for industry, and 40% of
  what a country uses is its own in any case. Hardwood counts as the two of wood it takes the place of. Left to choose, Canada bought all its wood abroad and opened without a
  logging camp; it now has 53, and the United States 241 in place of 795. By `estimate_economy.py` wood opens cheap where much is cut (-20% in America, -42% in Brazil) and hardwood
  dear in America and western Europe (+48 to +81%), which a camp can change by its second method.
- **Town centers keep theirs.** The same trial gave them covered markets or arcades, and then arcades or malls. Each level sells more for the same staff, people don't
  buy enough more, and nobody else hires the rest: America's plan put 5 million on rice farms. They would have to want more services first, which is the main mod's
  `pop_needs`. National output is fixed in the plan, so the table can't show a gain in it:

  | | Covered markets or arcades: jobs, services | Arcades or malls: jobs, services |
  |---|---|---|
  | United States | -6%, -3% | -9%, +7% |
  | Poland | -16%, +17% | -15%, +30% |
  | Canada | -13%, +25% | -17%, +33% |
  | South Korea | -10%, +29% | -8%, +48% |
  | Japan | -10%, +27% | -5%, +48% |
  | Russia | -9%, +30% | -8%, +46% |
  | Germany | 0%, -19% | 0%, -14% |
  | Britain | 0%, -7% | 0%, -2% |
  | World | -1.3%, -0.3% | -1.2%, +6.6% |

- **Company flagships** ([flagships_method.md](flagships_method.md)) raise the output of other buildings in their state. Real output already counts those plants, so the plan counts the
  bonuses too, fully staffed, and opens with fewer levels there. `estimate_economy.py` leaves out the bonuses on single goods, a tenth of Taiwan's chips.
- **Oil that covers its use.** The long test game opened with wells for 1.1M oil a week, where buildings alone wanted 1.6M. Russia filled the gap: from 163 levels to 597,
  and from 14% to 43% of the world's oil. There were three causes, and all are in the plan now. A barrel was worth too little (`BARREL`, 19 and now 21, for
  every country alike). The map has the fields of 1836, too small for what Saudi Arabia, Kuwait, the Emirates, Nigeria and nine others pump,
  so those get bigger ones as this start opens (`wider_fields`, `change_resource_potential`), which touches no other start. The game shares an addition out
  between a divided state's owners, so Kuwait's is counted for all of Basra, and Iraq gets more room there too. Brunei and Equatorial Guinea hold so little of
  their states that they keep one rig each (`SMALL_PART`). And producers stopped at
  under half of their real oil, since other work earned more, so each now pumps at least 90% of it, up to 35% of its income (`PUMPED`, `OIL_INCOME`). Nine countries
  lost 20% or more of their output that way by the estimate, Iran a third of it: their trade centers were full, or had little else to sell, and the oil went
  cheap at home. They were too small already, so they are asked for half (`least` in `data/oil.csv`). By the estimate the wells make 1.70M of the 2.06M
  used, against 1.29M of 1.79M before. Iran keeps its size and Saudi Arabia loses 6%. Small differences between countries in the estimate say little:
  South Africa's GDP comes out at 82M and 105M from the same files, as its iron sells or doesn't.
- **Medicines** come from drug works, not poppy fields, in every country that knows how to build them. Left to choose, the plan grew nearly all of China's in the
  field once its land went to small farms.
- **South Sudan's ministries** bring more town centers than its income has room for. Where that happens, a plan may pass the country's income by the least that
  lets them stand: 25% there.
- **Old companies** ([old_firms_method.md](old_firms_method.md)) give their whole country their bonus from the first day, such as 45% more software in America from
  Google, Microsoft and Amazon together. The plan counts these on output and throughput, so it opens with fewer buildings there. What they change in
  inputs (IKEA's wood) or only in companies' own buildings (Infosys) is left out: both are small.
- **Industry that buys services.** Twelve industries can pay a town center for accountants, haulers and agencies and make a little more for it (the
  main mod's Business Services). `contracts` gives them out state by state. `data/service_prices.csv` has what services sold at on July 1 of the
  thirty-third test game, when nobody had such a contract, and from that comes how much each town center makes beyond what its people buy.
  The industries that make most of a service take theirs first, each on the best contract that still fits, until that is used up; where
  services are dear, nobody has one. So the rule is the same for every country and names no industry. Contracts take a fifth of China's and India's services, an
  eighth of America's and a tenth of Britain's and France's. If all opened without, the AI would sign them in the first months, and
  output would grow without anyone building or working for it. The plan doesn't count the extra goods.
- **Methods.** Countries over 16,000 dollars of 1990 a person run the newest method or the one before it, poorer ones older ones too (`OLDER`), and
  plantations nowhere more than one step back (`PLANTATIONS`). On the newest alone the plan has work for 68% of America's workers, and with the one before it
  for 83%. From February to July of the nineteenth test game two fifths of the growth in world output was buildings turning to newer methods, most of it in
  India and China, whose sugar, tea and mills had started on the oldest.
- **Small workplaces.** The game hires badly for a building type that has few jobs in a state, whatever it pays: in June of the eighteenth test game
  China's stood at 66% staff under 1,000 jobs, 80% under 10,000 and 97% above. So the types that are few in a state don't start on
  their most automated method: railways (`NEWEST_TRAIN`), reactors, wind farms and data networks, and builders (`TOWER_CRANES`).
- **Grains.** `data/crops.csv` holds the rice, wheat and maize harvests of China, India and the United States, and each crop keeps at least 0.6 of its real part of the
  grain farms (`GRAIN_SHARE`). Without that the plan changed between all rice and mostly wheat with every small edit.
- **The opening day.** While the game works out January 1 no power plant has run, so it takes every method that requires electricity or
  digital access out of use: in the tenth test game world GDP read 11,603M on January 1 and 21,424M a day later, and the first prices and trade
  came from a world on its oldest machines. The methods used here are therefore copied without `required_input_goods`
  (`zz_te_modern_start_free_methods.txt`, generated). They still buy the power. The cost: a building may now take them in a state without power, and run short.
- **Methods that need electricity** come on by script as the campaign opens and again on January 2 to 5, 9 and 16 (`te_modern_start_power_on`), since no plant has run as the
  campaign opens. A building switched to a method it already has runs it twice, and makes, uses and employs double: 2,796 did in the
  seventh test game, nearly every town center among them. So every switch asks first (`te_modern_start_switch_on_here`).
  A method comes on for a whole country at once only where every state with that building has it. Until January 2027 it was enough that no state had
  another method that needs power, so states on a method without power were switched as well: 7,684 levels in 50 countries.
- **What a level makes** counts technology and trade unions as well as size (`extra`). Power plants make half as much again as their
  method says, farms up to a fifth more, and factories a fifth more where influential unions approve of their country (`data/unions.csv`,
  from the seventh test game's save). With these, most kinds of building come within a few percent of that game's.
  The thirty-ninth game showed what was missing, 4.8% of the world's output and 12% of Taiwan's. A building makes more by the part of it that
  companies own (`company_bonus`): 10%, up to 20% by the country's rank, and what its laws say, 54% in America and 32% in Russia. And each highway or airport
  lets five more levels count for economies of scale in its state (`ROADS_SCALE`). The unions table was corrected by that game: eight
  countries such as Taiwan, Nigeria and Argentina have the unions' fifth, and six such as Iraq and the Czech Republic don't. With all three, most factories'
  throughput comes out within 0.05 of the game's.
- **Countries under a million people** were at 31% of their real size in February of game 39 and 16% in December. Their works got 0.8 of the base price for
  what they made and paid 1.1 for what they used, and a textile mill or an engine works can't live on that. So rounding now favors what still earns at
  such prices, such as software, medicines and cars (`whole_works`, `ALONE`). Offices and construction sites don't explain the gap: what they buy
  seems to count toward the game's GDP, not against it (a fit over the larger countries in February, July and December of game 39, half of them within 7 to 8%). Fewer offices
  ([services_method.md](services_method.md)) help these countries' budgets, and may not make them larger.
- **Since games 38 and 39** the rows hold what those games showed (the note in the file), and 49 countries are corrected for being off by 7% or more to
  the same side in both. What follows is how the older rows came about.
- **What the last games showed.** `data/measured.csv` holds each country's share of the world's output over its share by income, in
  February and July of the twenty-first to twenty-third test games together, the last with half the weight, since one game says little (below).
  China stood at 0.95 and 0.99, the United States at 1.00 and 1.10, India at 0.98 and 0.98, Russia at 1.01 and 1.02, Japan at 1.09 and 1.03, Germany at
  1.02 and 0.98, France at 1.03 and 0.95, Italy at 1.04 and 0.92, Britain at 0.96 and 0.93 and Taiwan at 0.90 and 1.00.
  `measured` turns that into more or fewer buildings, part of the way and by 1.6 times at most; Britain and Italy are at that limit.
  China, India and Indonesia were set again after the thirty-third (0.92 and 0.92, 0.90 and 0.88, 0.92 and 0.91). Their plans stop at this limit
  and not for want of workers, and it had been set while the plan counted too few of their town centers. Once it counted them all, their factories
  and farms had to make room, and China's made 11% less. America's row stays: its share is above its income's, but fewer buildings
  would leave its people without work. 62 rows are of the thirty-sixth and thirty-seventh test games, where a country stood on the same side of
  the plan in February and July of both, by 7% or more: Japan (0.90), Brazil (0.90), Mexico (0.88), Russia (0.92), Taiwan (1.25) and Egypt (1.19) among them.
- **Rich countries without jobs.** The thirty-seventh test game opened with 43% of Japan's people on subsistence farms, 36% of Canada's and 35% of South Korea's, where
  America and Germany had 12%. Their buildings earn much for each worker, and the plan stops at a country's income, not at its workers. Three causes are gone:
  Canada had three tenths of the world's nickel mines, with a fortieth of its real output (a mine of tech metals now has the limit of other mines, `AT_MOST`); fifteen
  plans went without nearly all their electricity, which the files then added on top, so the games found those countries too rich and `measured` cut the rest (`DARK`); and
  `measured` no longer takes more than 15% from a rich country (`LEAST_RICH`), at the price of some output above its share. Canada's row was set anew by the estimate, since
  the old one was measured on plans without its electricity. By `estimate_economy.py` 72% of Canada's workers have a job (66% before) and 60% of Japan's (55%), and Canada makes
  a tenth more. South Korea has 61% (64% before): chips and the industries around them are its income, and nothing here changes that. Not seen in a game yet.
- **Metals for chips.** That game opened with 2% less tech metals made than used. By September the AI had opened 76 rare earth mines in California beside
  the 22 there, and those were nearly half of what America's industry had gained since February. The plan counted mines for what the world used in its first pass, before trade,
  and the finished plan used more. It now counts mines a second time for what the finished plan uses, and asks for more of these metals (`SCARCE`), so that
  it opens with a surplus. In the thirty-fourth test game the AI opened such mines all the same, 40 more in California and 75 in China by September, and the surplus
  grew from 25% to 67%. The cause is their profit: they use what an iron or copper mine uses and sell for about twice as much. So since January 2027 these mines buy
  what processing takes, and about two thirds of what they earned above a copper mine is gone (`docs/systems/mod_systems/production_methods.md`). The plan asks for 20% more of these
  metals than are used.
- **Jobs in every state.** Until then a country's jobs stood where its plan's first choices fell: 37% of Nebraska's workers and 56% of Quebec's had none, and California's
  none to spare. Factories and services now go where the most hands are still free, counting the farms, the mines and the town centers that come with every building
  (`spare_hands`, `settle`). The average part of a country's workers without a job stays the same; the spread between states falls from 11 points to 5 in America, 17 to 3
  in Canada and 24 to 15 in France.
- **Highways and railways** do the same work at nearly the same cost, so a plan took all of one or none. Every country now opens with at least half of the highways its
  technology allows (`HIGHWAYS`), if a fiftieth of its workers can staff them. The few small markets that then have no plan go without.
  State by state, highways then go until the state buys at least four fifths of their transportation (`TRAFFIC`), which can't leave it, as long as there is
  infrastructure to spare. Every country's economic law subsidizes highways, so those without buyers drained the treasury from the first day: in the long test
  game 284 of 2,192 levels, in 63 countries, sold theirs for nothing and took half of all highway subsidies.
- **Airports** in countries with incomes under 10,000 are a part of what technology allows, in proportion (`FLIES`). None pays for itself: in the long test game all 543 levels
  bought more than they sold, and North Korea's 12 cost a tenth of what it spent.
- **Small countries** get whole factories. A plan of Barbados's size has a third of a factory of nearly every kind, and rounding left it without three fifths of its
  output. Where rounding would take more than a tenth (`ROUNDED`), `whole_works` opens one each of the kinds the plan has most of, as far as workers go, and a trade center or two to
  sell what they make. Nauru and Tuvalu, too small for a trade center, stay as they were.
- **North Korea** sells no coal, iron or lead (`BUYERS`), as the United Nations has banned it since 2017: its 19 coal mines sold for a fiftieth of their cost.
  Two games on one economy have differed by up to 4 points for the large countries and 11 for France, Italy and Taiwan, so one game's dip says
  little. Small countries that made under a tenth of their share are left out: more buildings would find no workers. Rich countries
  are also planned for people who buy 30% more than incomes suggest (`WANTING`) and spend three quarters of what is earned (`SPENT`), since
  what people buy, not the number of workers, held their plans back.
- **What the AI builds in the first year** says what the plan lacks. In the twenty-first test game it built software companies (705 levels in
  February, 1,548 in December, and in America 66 and 322), art academies (354 and 2,137) and builders (6,576 and 10,452). The first two make
  far more a level than anything else, and all three were short at the start: data networks alone wanted 345,000 digital assets and the world made
  238,000, and art cost 1.18 of its base price. America gained most, and ended at 1.13 of its share after 0.99. So the plan now makes more
  software and fertilizer (`SCARCE`) and has more builders (`BUILDERS`) and academies (`ACADEMIES`). The software crowded out half of China's
  mills at first, so big countries keep more of them (`MILLS`).
- **Builders again.** In the thirty-seventh test game the world opened with enough builders for December's work, in the wrong places. Where sites asked for more
  than a country's own builders made, the AI added 35 to 41% by December, and elsewhere 7 to 15%. So each country now has at least 65% of what its sites
  are expected to ask for (`LEAST_BUILDERS`, `new_building`), and the world no more than before (`BUILDERS`). Art academies and software also grew by
  a third and a sixth, and have a little more from the start (`ACADEMIES`, `ART`, `SCARCE`).
- **Services** opened at 0.49 of their base price in the twentieth and twenty-first test games and stood at 0.71 and 0.74 in December, with no more of them made. The
  game counts output about half at what it sells for, by a fit over 60 countries' output that is good to a sixth, so by that reckoning this alone
  is some fifth of the growth from February to December. The plan now follows how the game sets the number of town centers (above).
- **No season.** In the twenty-fourth test game the world grew 0.4% from February to July and 7.1% from July to December by the log. Counted building
  by building, goods made grew by some 7% and 6%, so there is no rhythm to the year: falling prices, those of services above all, hid the first half's growth.
  The count gives the first half 3.5% with prices in, and why the log shows less isn't known. The fifteenth, the only log past New Year, stood still
  in January 2027.
- **Building firms' work** hardly counts in the game's output: over the twenty-first to twenty-fourth test games it is worth 0.02 of its base
  value and 0.07 of its sales, against 0.41 and 0.59 for most buildings. So construction was less of the sixteenth game's growth than the two thirds given below.
- **India slides** by December (0.98, 0.95 and 0.88 of its share in the twenty-fourth) as the main mod's business cycle turns down there: from 50 to 18
  of 100, which takes a quarter off its services. It did so in five of the six games looked at, and boomed in the twentieth. Prices fall there after
  the opening while the policy rate comes down late, which may be why. The mod's own system at work, so the plan leaves it.
- **Growth in the first year.** World output grew 22% from February to December in the fifteenth test game and 11.8% from February to August in
  the sixteenth. In the fifteenth, buildings took newer methods and pay rose two and a half times, so the start gives newer methods (`OLDER`) and higher
  pay, and the AI looks for new methods less often (both in `zz_te_modern_start_defines.txt`). In the sixteenth only 9% of buildings changed methods by
  July, and about two thirds of the growth was construction: investors spend a 24th of their pool a week, and the pools began empty. So
  each country starts with a pool (`te_modern_start_fill_investment_pools`) and orders waiting (`te_modern_start_building_work`). In the
  seventeenth output grew 9.2% from February to August. By June it had grown 4.7%, and in the eighteenth 5.7%.
- **What investors put aside.** The twenty-second test game grew 24% from February to December against a target of 3 to 6% for the year. Of the
  28% by the count used here, new levels gave 12 points, output per worker 9 (half of it in workplaces that had tripled in size), newer methods 9
  and better staffing 2, and prices took 4. The pools never settled: 3% of GDP on the first day, 9.5% in December. So every country's investors
  put aside 65% less (`te_modern_start_thrift`), fading over forty years. What a government orders and pays for is untouched.
- **What was left.** With that cut the twenty-third test game grew 11.7% from February to December by its own count and 14% by the one used here:
  new levels gave 6 points, output per worker 4.4, newer methods 3.8 and staffing 1.2, and prices took 1.3. Three things stood out.
  - **Art, software and builders** gave about a third. Academies went from 710 to 1,723 levels and software companies from 1,097 to 1,474 (in
    America from 89 to 232), while their prices fell from 1.06 and 1.02 of the base to 0.80 and 0.81. Builders sold at 0.70 in February, in America at 0.46,
    and at 0.84 in December, which counts as growth. That was much of America's lead. So the plan makes more art (`ART`, `ACADEMIES`) and
    software (`SCARCE`) and has a quarter fewer builders (`BUILDERS`).
  - **Events of the 1800s** gave a third more output to the mines of 32 countries, the wells of 34 and more: the game's pool of first uses of
    inventions runs in 2026 too. It is closed now, with seven pools of old national stories, as the 1946 start does
    (`zz_te_modern_start_on_actions.txt`).
  - **Climate policy.** 31 more countries took up the main mod's renewable investment between February and July, America, Germany, Britain and France
    among them, and their wind and solar plants made a fifth more. Many such policies are older than 2026, so 30 countries now open with it (`docs/systems_method.md`).
  The AI also looks for new methods less often still (0.003). The war with Russia from August shows little: from July to December Russia's output
  stood still and that of the NATO members without America grew 9%, much like China's.
- **The second year.** The twenty-sixth test game ran to April 2027, by accident without any DLC, so the EU had no euro and it can't be set beside
  the twenty-fifth closely. The world grew 6.1% from February to December, 8.2% from February to February and 11.2% from April to April: no slower in the
  second year. By the count used here, 12.6% from April to April, art gave 1.3 points, software 0.9 and rare earths 0.9, and towns 1.6,
  mostly as their services got dearer. Academies went from 1,284 to 2,423 levels and software companies from 1,489 to 1,913 while their prices fell to 0.64
  and 0.77 of the base. So the plan opens with about 80% more academies (`ART`, `ACADEMIES`) and 36% more software (`SCARCE`). A software
  company in America made some 12 times what the median building there did in February and 7 times in April 2027, so the AI may well go on
  building them. An academy made about as much as the median.
- **Investors who buy instead of build.** In the seventeenth test game the pools of the United States, China, Japan and Taiwan were empty by February 1.
  In America companies had spent some 330M and in China 420M on buildings that stood already. Buying costs 250 per construction point, so a
  chip factory is 2.5M and a data network 1.25M. At a tenth of vanilla's `BUILDING_PRIVATIZATION_CHANCE` they still spent 250M and 140M in
  the eighteenth, and America's builders had a quarter of their work on February 1. Now it is a fiftieth. (To count this from a save,
  compare with the holdings companies start with: a save writes `building_company_apple` for the files' `company_apple`.) Where the pools were
  left alone, builders were asked for half again what they could make in February, so the pools start at 3% of GDP instead of 5%, and there
  are a fifth more builders. They have no work until about the third week, when the first sites have their crews, and some leave.
- **Happy unions.** Trade unions that are happy (5 or more) and have influence add 20% to all of a country's manufacturing, construction and software,
  and 10% without influence. That can turn on one point of approval: between the twenty-first and twenty-second test games' Februaries it came or went
  in some thirty countries, France losing it and India gaining it, and Italy lost it within the second. It is much of why one economy gives
  different games. China's unions stood at -3 until July and 14 in December, which gave some 3 points of the world's growth by itself, so for ten
  years they are held up (`te_modern_start_party_unions`): the ruling party runs them.
- **Government pay.** Universities and wonders lost staff in rich countries though people with the right training were plentiful. In the July and
  later saves of the twentieth to twenty-fifth and the thirtieth test games, universities were 99.6% staffed where the state paid normally and 96% where the
  AI had cut pay to "very low", and Germany's stood at 70 to 86%. Italy, Poland and Britain were mostly full in games where they paid normally and
  often not where they had cut. It is a pattern, not proof: America's were 99% full on very low pay in the twenty-second, and a save doesn't say why
  someone left. The AI cuts under a 5% surplus or over a quarter of the debt limit, where America opens, and restores only at a 25%
  surplus. So here it cuts at a deficit of 15% or half the limit, and restores once the budget balances (`WAGE_CUT_...` and
  `WAGE_RESTORE_...` in `zz_te_modern_start_defines.txt`). Normal pay costs about 1.6% of America's spending and 3% of Germany's. Replayed on the
  games' monthly budgets, a rough check, fewer countries went back and forth than under vanilla's settings, and none more neared its debt limit.
  Played in the thirty-fourth game, universities stayed 99 to 100% full in all 14 countries checked and debt was no worse. Unhappy staff leave by
  moving to another state, and some do at normal pay too (`docs/guides/hiring_and_empty_buildings.md`), so a dip can still come.
- **Party-led unions.** The main mod's Party-Led Unions amendment is the general form of that: each month the unions' approval moves to the
  ruling party's, by 10 points at most. Five countries open with it (`te_modern_start_party_led_unions`), those where one party leads the only
  federation there is: [China](https://en.wikipedia.org/wiki/All-China_Federation_of_Trade_Unions),
  [Vietnam](https://en.wikipedia.org/wiki/Vietnam_General_Confederation_of_Labour), [Laos](https://en.wikipedia.org/wiki/Lao_Federation_of_Trade_Unions),
  [Cuba](https://en.wikipedia.org/wiki/Workers%27_Central_Union_of_Cuba) and [North Korea](https://en.wikipedia.org/wiki/General_Federation_of_Trade_Unions_of_Korea).
  About thirty more have both laws it needs. Eritrea and Turkmenistan come closest, but the sources say that the government controls the unions there,
  not that the party leads them, so they are left out. The main mod can still give it to any of them later.
  China keeps its 9 points until a test game shows that it can do without: `TE_MODERN_START party unions CHI` in `debug.log`, each month of the
  first year, gives what its unions would show without them (`without_bonus`). If that stays at 5 or more, take the 9 points out. If it doesn't, `party`
  says whether the ruling party is unhappy itself. `TE_SELF_CHECK modern_start_party_unions` in February says whether all five have the amendment.
- **Electricity.** Buildings used 14% more than was made in February of the sixteenth test game, so plants make 15% more than the plan uses
  (`SPARE_POWER`). In the eighteenth they made enough in February and 6% too little by June. The smart systems of the newest plants cost a level
  1,100 a week and save some 500 in wages, so a sixth of the plants that had them went back to manual work, with four times the staff to
  find, and the others kept 78% of theirs. Plants with centralized control kept 97%, so those that burn fuel start with that (`CONTROL_ROOM`).
- **Steel furnaces.** A country's mills burn coal or run on electricity in the parts its real ones do (`furnaces`, from the worldsteel rows of
  `data/industry.csv`), each on the newest method it knows of that kind, and the balance sees both as one kind of mill. Left to choose, the plan
  ran China's on an electric method with more jobs, though 89% of its steel comes from coal, and in the twenty-fifth test game the world's steel
  gave off 2% of all emissions where really it is about 7%. A coal furnace makes more, so China's part of the world's steel rose from 23% to 33%.
- **What China buys.** China digs a large part of the world's coal, copper, lead and sulfur and still buys more abroad, so its mines make no more than it
  uses (`BUYERS`; in 2025 it imported 30 million tonnes of [copper ore](https://www.miningweekly.com/article/chinas-2025-copper-imports-lowest-since-2020-amid-major-price-rally-2026-01-14),
  1.4 of [lead concentrate](https://static-metal.smm.cn/production/subscribe/email/SzjgS20260209180050.pdf) and 9.6 of
  [sulfur](https://news.metal.com/newscontent/103899139-smm-analysis-after-sulfur-breaks-through-1200-how-far-is-the-ceiling)). Selling them as well as its real steel filled the income the plan allows it, and 13 million fewer worked in its rice fields.
- **Who digs instead.** What China leaves goes to others by their real shares, but none digs more than it uses or twice its real part of the
  world's (`AT_MOST`). Without that limit the United States was given 43% of the world's lead (really 7%), and its people bought 8% less for it.
  The world stays short of lead and sulfur for it, by about two fifths of what it would use; lead was as short before.
- **Mines on modern methods.** A country's mines are counted by their number, and the plan ran many of them on old methods because those need less.
  In the twenty-sixth test game China's rare earth mines opened on diesel pumps and made a fifth of what they had the game before, the world
  made 187,000 tech metals for the 250,000 it used, and America went from 24 rare earth mines to 121, which alone was nearly 6 points of its
  growth from April to April. The world's coal and iron were also a third short of what the same mines make at their best. So mines must now make nine tenths of
  what their number makes on a country's best method. Counting them by output alone gave China 20 million miners. In the estimate the world is short of 14%
  of its tech metals (41% before), 31% of its sulfur (40%) and 23% of its lead (40%). China's richer mines leave 10% fewer people in its
  other work, most of them rice farmers.
- **Cars, plastics and fertilizer.** These are held to a country's part of the world's output by what its factories make and not by how many it has
  (`BY_OUTPUT`): on older methods China fell well short of its part. The game's glass stands for plastics too, so glassworks follow `plastics` in
  `data/industry.csv`. China opens about halfway between the old plan and its real part: 23% of the cars and 20% of the glass and plastics.
  All car plants open on one of a country's two newest methods, since China's went from the oldest to electric cars within a month in the
  twenty-fifth test game. That added 4% to its output, which `data/measured.csv` had counted, so its row there is 4% lower.
- **Gas.** The game has no such good, so a gas plant burns coal here, with a method of this mod's own that halves its emissions
  (`pm_te_modern_start_natural_gas`). Countries that burn more gas than coal have it (`on_gas`), Russia among them. Without it America
  emitted more than China in the sixteenth test game. In the seventeenth the main mod's carbon capture stood for gas, and its steel, engines and
  fertilizer made 71% of those plants run at a loss by July. After a nuclear strike a plant that burned gas comes back burning coal.
- **Chips.** Newer methods use far more of them. Half of each country's own use is made at home, and no country may live on them for more than 30% of its
  income: in the estimate the buyers' trade centers could not take in what Taiwan and South Korea made at the old 45%.
- **Taiwan** keeps a fifth of its workers free of the plan instead of a tenth (`TIGHT`). It has next to no peasants to hire, and once every
  job was taken its one state's trade centers, which carry all its chips, lost their clerks to better pay.
- **Free land from the first day.** The new farmland comes while history loads (`te_modern_start_economy_setup`). If it is not there
  when the campaign opens, it is added then, and the log says which. That was not enough: in the fifteenth test game the farms stood there on January 2 with 81 of
  India's 21,572 levels at work, because a building hires a tenth of its places a week. Subsistence farms may now fill in a week or two
  (`common/building_groups/zz_te_modern_start_building_groups.txt`).
- **Subsistence farmers** are 63% of India's workers by July, 54% of China's, 55% of Brazil's and 43% of Mexico's. Read as everyone who works informally,
  that is under the real share in India (88%) and Mexico (56%), and over it in Brazil (37%). (Wikipedia's list of informal employment by country, 2024 and 2025; it
  has no figure for China.) More jobs would mean more output than these countries have, since a worker's output differs less in the game than in life.
- **People without land.** The Comoros and East Congo hold next to no farmland on the map. Those who would farm work in simple
  factories instead (`LANDLESS`). A quarter to two fifths of them are still idle in the estimate.
- **Trade.** Every country of 30,000 people has a trade center. The game counts what one carries by value, and globalization's method
  carries nine times as much as the plainest (`carried`). They get 15% more than the plan's trade fills (`HEADROOM`), since
  large mines dig more than planned and other goods are traded too: about 10,700 in all. The sixth test game had 24,611, and people for 11,380
  of them at the end of 2026, which carried all they could. The game runs 40 rounds of trade before the first day instead of its 10, or the
  mines of Chile, Mexico and Australia sell nothing for two months and spend their savings. They stand in ports, or everywhere if the ports are too few, by
  the workers there. Landlocked countries get no ports or shipyards. Nauru and Tuvalu are too small for a trade center.
- **Small states** (under 500,000 people) get no power grid, and no data network or power plant unless it would be used.
- **Memory.** A country opens a factory in a second state only past ten levels (`TOGETHER`). The files hold about as many buildings
  as those of the fifth test game, which ran at the test laptop's limit.

## Checking it without the game

`tools/estimate_economy.py [TAG]...` reads the written files as the game would and works out prices, output and each building's
profit on the first day. It carries goods between about 190 markets. In December 2026 most world prices came out within 20% of
their base. Ships were half as dear again, and tanks, wine, tea and coffee a quarter to a third. Airports and tourism run at a loss
everywhere, because the main mod's methods use nearly as much as they make.

It is an estimate. It leaves out companies' and passing throughput bonuses, qualifications and tariffs, and its trade is freer than the game's.

In the game, `TE_MODERN_START poor` names each month of 2026 the countries whose average standard of living is under 5. The main mod's
State Collapse opens under 4 and takes a country down a year later.
