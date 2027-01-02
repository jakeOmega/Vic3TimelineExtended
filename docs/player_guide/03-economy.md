# Economy and construction

This chapter covers how the mod changes the way your economy builds, consumes
and stores. The largest change is the construction market: construction is a
good that Construction Sectors sell and that your government and investors buy,
and most industry uses a little of it as upkeep. It runs from the first day of
the game under the Free Market Construction game rule, which also offers four
alternative settings. The rest of the chapter covers what construction costs in rich
countries, how living-standard expectations adapt and move interest groups,
what wealthy pops buy, the transport goods, power grids, the firms of the Private
Actors game rule, setting tariffs for all goods at once, the Strategic Reserve
journal entry, wartime demand for ammunition and the mod's new mineral deposits.

## The construction market

In the base game, each Construction Sector adds construction points straight to
a national pool. Under Free Market Construction, which the game rule of the same name
turns on by default, construction is a tradeable good instead. Construction
Sectors sell it on the market like any factory, your government and your
investors buy it every week, and what they buy becomes the points your two
construction queues spend. The system is based on TOGFan's
[Free Market Construction](https://steamcommunity.com/sharedfiles/filedetails/?id=3257202613)
mod, which is worth a look on its own if you want only this mechanic.

### From Construction Sector to construction queue

Each week, construction moves through four steps.

1. Construction Sectors produce the good, which your market lists as
Construction Services (base price £1,000). In a market game the sector is
ordinary heavy industry: investors build it when it pays, and your government
can build it too. Barracks under the Engineering and Logistics power bloc
principle add a little.
2. The government buys the number of points you set in the construction panel,
paid from the treasury.
3. Investors buy for private projects on their own, paid from the investment
pool. Each week they spend a 24th of the pool. That settles at about the pool's
weekly income, more when the pool has built up and less when it runs low, and
they keep spending when the income stops.
4. Construction Sites turn the purchased good into construction points. They
appear on their own in every state where construction is under way, and one
always stands in your capital. Nobody builds or downsizes them. A new site
starts working about a month after it appears, once it has settled on its one
laborer, and the sites that are already at work deliver your whole purchase
meanwhile. The capital's site stands idle while other sites are at work and the
capital builds nothing.

Each purchase is capped at what its queue can use that week: at most one week's
maximum progress for each level in the queue. Construction efficiency makes a
level progress faster than the points it uses, so a full private queue takes
fewer points than that. What the private queue can't use goes to the
government queue, and the treasury pays for it; the market notices on the bill
and buys that much less for investors within a couple of weeks. The share of points that goes to
private projects is recalculated every week from the two purchases, and your
economic-system law no longer sets it.

When all buyers together want more construction than is on sale, the price
rises, as it does for any good in Victoria 3. You still get all the construction
you buy, for as long as the shortage lasts; each point just costs more, so the
treasury pays more for its weekly purchase and investors' money buys fewer
points. Think of the higher price as supply stretching in the short run. Every
country in your market buys from the same supply, and construction is imported
and exported like other goods.

Each level of a Construction Sector produces more with better production
methods:

| Production method | Weekly construction per level |
|---|---|
| Wooden Buildings | 1 |
| Iron-Frame Buildings | 2 |
| Steel-Frame Buildings | 3.5 |
| Arc-Welded Buildings | 5 |
| Reinforced Concrete Buildings | 6 |
| Advanced Construction | 10 |
| Nanomaterial Buildings | 16 |
| Self-Replicating Construction | 24 |

### Construction maintenance and retooling

Most industry, transport, power and service buildings use some construction
each week as maintenance, per level, at a rate that depends on the kind of
building:

| Rate per level | Buildings |
|---|---|
| 0.05 | Trade Centers, Arts Academies, State Youth Centers, Software Industries, the tech metals mines (lithium, nickel and cobalt, rare earths, platinum group metals), every other mine once it runs a mechanized pump; Railways, Ports and Power Plants on their early methods |
| 0.1 | Factories of every kind, military industry, synthetic and biotechnology plants, Shipyards, Skyscrapers, Tourism Industries, Public Housing; Railways, Ports and Power Plants on their middle methods |
| 0.15 | Highways, Airports, Network Infrastructure, Hydro Plants, Renewable Energy Plants, Grid Transfer Stations, HVDC Undersea Interconnectors, Oil Rigs; Railways and Ports on their latest methods |
| 0.2 | Nuclear Plants, Fusion Plants, Deep-Sea Mines, Extraplanetary Mines, Resort Colonies |

Railways, Ports and Power Plants pay by the method they run, because a level on
an early method carries a fraction of the traffic or power of a level on a late
one:

| Rate per level | Railway | Port | Power Plant |
|---|---|---|---|
| 0.05 | Early and steam trains | Anchorage, basic and industrial ports | Early and coal-fired plants |
| 0.1 | Electric and diesel trains, Centralized Traffic Control | Modern port | Oil-fired and both modern plants |
| 0.15 | Containerized cargo and later | Container ports and later | No method |

The rate follows the method by itself, up or down. Farms, plantations and urban
centers pay none. The other mines (coal, iron, lead, copper, sulfur and gold,
and the bauxite, graphite and similar mines that use the same equipment) pay
none while they run picks and shovels or the atmospheric engine pump, and start
paying when their equipment changes to a condensing engine pump or anything
later; going back to the old equipment stops the upkeep. A few company buildings
also use construction in their production. This upkeep competes with your queues for the same supply, so a
growing economy needs a growing construction sector, and a country built around
railways and power pays more than one built around trade.

Retooling applies under the Enabled setting, and to players under Without AI
Retooling Costs; the default setting, Without Retooling Costs, waives it (see
[Free Market Construction settings](#free-market-construction-settings)). Where
it applies, a building that switches production method gets the Production
Method Retooling modifier, which raises its construction use by +1,000% right
after the switch, falling steadily to nothing over five years (260 weeks); the
building shows when the modifier expires. Just after switching methods, a
20-level factory goes from 2 construction a week to 22, before cost scaling.

That adds up. Over the five years the 20-level factory buys 10 extra
construction a week on average, about £10,000 a week at base prices, so the
switch costs around £2.6 million: 2,600 construction, or about what it takes to
build all 20 levels of the cheapest kind of building (100 construction a level)
from scratch. You pay it, or the building's owners do. Switch production methods
when the new one earns that back, not on a whim.

A building that has no finished level yet can switch for free: the mod charges
no retooling on it. Set a new building's production methods while it is still
under construction. A building that is only adding levels already has finished
ones, so it pays.

### Reading the construction panel

The Construction Market section sits at the top of the construction panel's
National Queue tab.

![The Construction Market section under Fixed Budget: the weekly budget stepper, what the government buys against what the budget buys, how fast the gap closes, what private investors buy, the price, and what is on sale against what is wanted.](images/construction_market.png)

| Row | What it shows |
|---|---|
| Fixed Quantity / Fixed Budget | Whether you set the government purchase as a number of points or as weekly spending. The lit button is the mode in force; click the other to switch. |
| Purchase control | The government purchase you have set. Fixed Quantity: click for ±1, Shift+Click ±10, Ctrl+Click ±100, Alt+Click ±1,000; right-click on the plus adds 10,000. Fixed Budget: click for ±£1,000, Shift+Click ±£10,000, Ctrl+Click ±£100,000, Alt+Click ±£1,000,000; right-click on the plus adds £10,000,000. In both, right-click on the minus sets 0. |
| Government buys | Points bought this week and the approximate treasury cost. A red "Capped" appears when your setting is higher than the queue can take (the Queue Cap). |
| Budget buys | Fixed Budget only: how many points a week your budget buys at today's price, which is where the government purchase is heading. |
| Still closing | Fixed Budget only, and only while the purchase has not yet reached what your budget buys: the share of the remaining gap that closes this week. Its tooltip explains why the purchase moves in steps. |
| Treasury pays | What the treasury paid for construction this week, the Construction Goods line of your budget. It can be more than the purchase above, when the government queue takes construction the private queue couldn't use. |
| Private buys | Points investors bought this week and the share of construction going to private projects. |
| Price | What one construction point costs now: the market price, raised by Construction Cost Scaling in rich countries with few idle workers. |
| On sale / wanted | Construction on sale (including imports) against construction wanted (every buyer, including maintenance and exports). A red "Shortage" marks demand above supply: the price rises, but you still get all the construction you buy. |

### Fixed quantity or fixed budget

The two buttons above the purchase control set what you fix and what follows the
price.

| Mode | You set | What follows the price | Use it for |
|---|---|---|---|
| Fixed Quantity (default) | Points the government buys each week | The treasury cost, at once | A set build rate, such as finishing a queue by a date or rebuilding after a war |
| Fixed Budget | What the government spends each week | The points it buys, over a few weeks | A set cost: spending stays near your figure while the price moves |

Under Fixed Budget, the purchase moves each week toward what the budget buys at
that week's price. A raise closes at most half of the remaining gap a week, so
it gets most of the way in three or four weeks. A cut takes hold faster, often
within a week or two. The delay on a raise is deliberate. The government's
purchase moves the price, so a purchase that jumped straight to what the budget
buys would push the price up, buy less the next week, let the price fall, and
swing back and forth.

How far the price moves depends on your purchase next to the market. A small
purchase in a large market barely moves it, and a large one in a thin market, or
one that lifts a very low price, takes longer. While the purchase is still
moving, the panel shows how much of the gap closes that week. Setting the budget
to 0 stops government buying at once.

Switching keeps the purchase in force. Fixed Budget starts at what your current
purchase costs, to the nearest £1,000, and Fixed Quantity starts at the number
of points your budget is buying. In both modes only what the queue can use is
bought, so with a short queue a Fixed Budget spends less than you set.

### Free Market Construction settings

The game rule has five settings, fixed when you start the campaign.

| Setting | Construction good | Maintenance | Retooling | Private share of construction |
|---|---|---|---|---|
| Enabled | Traded on the market | By building type | +1,000%, fading over five years | Follows the two purchases |
| Without AI Retooling Costs | Traded on the market | By building type | None for AI countries; normal costs for players | Follows the two purchases |
| Without Retooling Costs (default) | Traded on the market | By building type | None | Follows the two purchases |
| Without Maintenance | Traded on the market; a few company buildings still use it in production | None | None | Follows the two purchases |
| Disabled | None | None | None | Set by your economic-system law |

Without AI Retooling Costs keeps normal maintenance for every country, but
charges AI countries no retooling surcharge after a production-method change.
Every human player still pays it, including in multiplayer. AI subjects are
exempt even when their overlord is a player. If you take control of an AI
country, its later changes pay normal retooling costs.

With the rule disabled, construction works as in the base game, but the
Construction Site takes the Construction Sector's place. The government builds,
expands and downsizes Construction Sites like any government building, and each
level provides 1 to 24 points a week by production method, the same tiers as the
table above. The government pays their wages, and they buy materials for each
point your queues spend. Construction Sites are built from the Development tab
of the production lens or from the state view. Every country also gets Base
Construction, 10 points a week (the base game's maximum), so a country without
any sites can still build its first one.

If you change the rule in a running game, your Construction Sectors become
Construction Sites of the same level within a day, and the other way when you
switch it back. Either way the levels end up owned by the government, whoever
owned them before.

The construction panel shows a Direct Construction section with your
construction per week and the private share, which the economic-system law sets:
25% under Traditionalism, 50% under Interventionism, Agrarianism, Extraction
Economy and Industry Banned, 75% under Laissez-Faire, 35% under Cooperative
Ownership and 10% under Command Economy.

### Running the construction market

- Your government purchase starts at 0 in a new game. Set it in your first week,
or the government queue builds nothing.
- Only what the queue can use is bought, so a purchase set above your queue
wastes nothing. With a long queue, though, a high setting buys all of it: that
is expensive for your budget, and a government buying heavily pushes up the
price for every buyer in your market, investors included. Set the purchase to
what you can afford rather than to the maximum, or switch to Fixed Budget and
set the weekly spending directly. To stop government construction
while private building carries on, set it to 0; the sector keeps selling to
investors.
- Watch the market line. A standing shortage keeps the price high, which means
you need more Construction Sector levels or a better production method. Cheap wood, iron and steel make
construction cheaper, because the sector buys them.
- Construction Sectors make a small profit at the base price and a large one
when the price is high, and investors then build them on their own.
- Where retooling applies (not under the default setting), spread
production-method switches out. Every switch adds five years of retooling
upkeep, heaviest in the first months, and switching a whole industry at once
can take the construction your queues were counting on.
- You can't downsize Construction Sites under the market settings: the game
  places and removes them as needed.

AI countries choose their own purchase each week, always as a fixed quantity.
They spend roughly their net income, more when their gold reserves are full and
less when they carry debt. A low interest rate lets them borrow a little to
build, and a high one makes them keep a reserve first. They cut back when a war
or banking stress meets thin reserves. A government with no surplus and no gold
to spare buys nothing and its queue waits, unless it is short of bureaucracy:
then it buys about a fifth of its income's worth. They buy nothing at all while
debt has paused their construction.

## Building in every state at once

When you pick one of these buildings to construct, the list of states it opens
has a "Build in every state" row under its filters: National Park, Network
Infrastructure, State Youth Centers, Airport, Highway, Railway, Port,
Government Administration, University, Public Housing, Grid Transfer Station,
every kind of power plant (Power Plant, Hydro, Nuclear, Renewable Energy and
Fusion), Trade Center and Power Bloc Statue. A state takes only one statue, so
its two buttons reach the same states.

- Where Missing queues one level in each of your states that can take one and
  has none, built or already queued.
- Everywhere queues one more level in each of your states that can take one,
  whether or not it has some already.

Both add government construction to your queue. Each button first asks you to
confirm and shows how many states it will reach, because queued levels can only
be canceled one at a time in the construction queue. A button is grayed out
when none of your states qualifies.

## Construction costs in rich countries

Two mechanics make construction more expensive as a country grows rich, and both work in
every setting of the Free Market Construction rule.

### Construction Cost Scaling

Once a year, the Development Cost Scaling modifier raises the construction each
point requires in a rich country, by two parts multiplied together:

- A part set by GDP. Above £1 of GDP per capita it rises in a straight line,
  about 10 percentage points for every £1, to +1,000% at £100.
- The share of that part which applies. This depends on how much of your
  workforce is idle: peasants and unemployed together. With 3% or less idle, all
  of the GDP part applies. With 15% or more, none does. Between the two, the
  share falls in a straight line. It moves a third of the remaining way toward
  its new value each year, so the price follows your hiring over a few years
  rather than at once.

The two multiply, and the result moves by at most a tenth of itself from one
year to the next, up or down. A country whose share steps sees its construction
price follow over several years.

A rich country with workers to spare builds cheaply until it has put them to
work. One at full employment pays the whole GDP part, which keeps it from
building faster than its population can staff. The scaling applies to every use
of construction: the points your queues spend and the maintenance your
buildings pay. It combines by multiplication with other construction-cost
modifiers, so another modifier that cuts construction costs by 20% still cuts
20% in a rich country. With Free Market Construction disabled, the same scaling
raises the cost of the materials your construction uses instead.

It is also a catch-up mechanic: a poor country, with many peasants and a low GDP
per capita, builds cheaply. With the Small-Economy Construction game rule on, a
small economy also pays less for construction and for construction maintenance:
half the price, a fifth or a tenth with almost no GDP, by the rule's setting,
rising in a straight line to the full price at a GDP of 10 million. The rule is
off by default.

For a government with £1,000 a week of income that spends a third of it on
construction, a 100-point building takes about seven years at full price, three
and a half at half, a year and a half at a fifth and nine months at a tenth. The
[Nation tab](01-introduction.md#the-nation-tab) shows the current scaling, and
below it any excess private construction in force. Its tooltip gives the cost of
a point as factors: the scaling in force and where it is heading, the GDP part,
the share that applies, your peasants and unemployed, and your other
construction-cost modifiers.

### Excess private construction

This only matters for extremely rich countries, and you will rarely meet it
before the late game. The private construction queue holds at most 1,000
buildings, so a huge investment pool can run out of projects to spend on; this
modifier lets each project absorb more construction instead. You generally won't
see it until your weekly investment pool income is in the billions.

Once a year, the game checks whether investors have more than 500 levels
waiting in the private queue while the investment pool takes in more than it
spends. If so, you get Excess Private Construction. Each project can then absorb
more construction a week, so the pool can spend its money, at a cost in
construction efficiency that grows with the modifier, up to −90% at its cap; the
tooltip lists the two effects as Max Weekly Construction Progress and State
Construction Efficiency. It starts small, at no more than +10 Max Weekly
Construction Progress, and each year moves by at most about a fifth toward what
the pool needs.

The modifier stays as long as it is needed: while 500 projects at normal speed
still couldn't spend the pool's income and the private queue isn't empty. A pool
that shrinks because the modifier is working doesn't end it. Once the need is
gone, the modifier is removed outright, and the efficiency penalty goes with it.
If it is needed again within five years, it comes back at its old strength or at
what the pool now needs, whichever is less, so a short banking panic doesn't
reset it. After longer it starts small again.

If the modifier passes +1,000 while the investment pool holds more than your
yearly GDP, Overinvestment follows and most pops stop paying into the pool. It
lasts until the pool is back down to a year's GDP, and meanwhile Excess Private
Construction holds its strength, neither growing nor shrinking. Investors keep
spending the pool on the private queue throughout, a 24th of it a week or as
much as the queue can absorb, whichever is less.

Overinvestment also comes without a long queue, once the pool holds more than
twice your yearly GDP, and lasts until the pool is back down to a year's GDP.
A country whose investors earn abroad but can't build at home, for want of
workers, would otherwise keep paying into a pool nobody spends. What the pool
already holds stays there for investors to spend once they can build again.

Investors in an economy this large also build in bigger steps. Once a country's
investors keep the private queue full and queue about 800 building levels a
month in their own country, each building they choose to expand there grows by
up to 100 levels at a time, where it grew by one, with no more than a tenth of
its size waiting in the queue; a building under 20 levels still grows by one.
Buildings whose output can't leave the state, such as the Railway and Power
Plants, grow by up to 10 at a time, with no more than a fiftieth of their size
waiting.

The private queue holds as many levels as before and the pool spends as much;
the game only has far fewer investment decisions to work out each week, which is
what makes late-game weeks pass faster. The cost is that these investors place
fewer levels abroad and buy fewer government-owned levels, because both still go
one at a time and the queue fills at home first. It stops when the investors no
longer fill the queue, and the Batched Private Investment game rule turns it
off.

## Adaptive standard-of-living expectations

In the base game, pops expect a standard of living set by their stratum,
literacy and laws, and pops below that expectation turn radical over time. The
mod drops the literacy part and adds Adaptive SoL Expectations: an extra
expectation that follows your country's actual average SoL, with a delay. It
aims at a level 10 SoL below your average SoL, moved up or down by some
technologies and laws, and each month it closes part of the gap: about half of
it in ten years and three-quarters in twenty. It only ever adds to the base-game
expectation. While your SoL is too low for that level to reach the base-game
expectation, expectations stay at the base-game level.

So the direction of your economy matters as much as its level. After a sudden
rise in SoL, expectations lag behind for years, pops live better than they
expect, and fewer turn radical. After a sudden fall, expectations stay high for
years and pops sit below them, which feeds radicals long after the shock itself.
Slow, steady growth is the calmest path. You see the adjustment as three country
modifiers: Lower, Middle and Upper Class Expectations Shift.

Technologies, laws and literacy move expectations further:

- The society technologies Egalitarianism, Labor Movement, Socialism, Political
Agitation and Mass Propaganda each raise the level expectations settle at by 0.5
SoL. They replace the literacy-based increase those technologies give in the
base game. Several of the mod's later technologies and laws raise or lower it
too, and Industry Banned lowers it by 1.
- Voting laws raise the expectations of the classes that hold power under them:
Autocracy, Landed Voting and Wealth Voting raise the upper class, Universal
Suffrage the lower class. Regulatory Bodies and Workers' Protections raise the
lower class.
- Poor Laws, Wage Subsidies and Old Age Pension keep expectations at least 1, 2
or 3 SoL above the base-game level, however long hard times last. Universal
Basic Income raises that floor to 10 SoL and the Post-Scarcity Economy to 15.
- Literate populations compare themselves with the rest of the world. Each
month the gap between the world's average standard of living (weighted by
population) and your country's average moves every stratum's expectations: for
each point your average trails the world's, a fully literate population expects
about 0.2 SoL more, and for each point it leads, 0.2 less. Literacy scales the
effect, so an illiterate population doesn't compare at all. A country 10 points
below the world average with 80% literacy expects 1.6 SoL more than it
otherwise would, because its people know others live better; one 10 points
above it expects 1.6 less, which makes a rich, educated country easier to keep
content. This comparison is added after the floors above, so it can take
expectations below the base-game level.

### Expectations and interest groups

How your pops fare against their expectations also moves their politics. While
your country's standard of living falls behind its expectations, middle-class
pops lean toward the Petite Bourgeoisie and lower-class pops toward the Trade
Unions, so a fall in living standards pulls politics apart to both sides. The
pull grows with the shortfall, up to 15 SoL, but never past how far expectations
have risen above the base-game level, so a country whose expectations still sit
at that level feels none of it.

While you run ahead of expectations, the Petite Bourgeoisie gain a little among
pops outside farming, and the lift fades as expectations catch up. Each pop's
own radicals and loyalists add a little: radical middle-class pops lean further
to the Petite Bourgeoisie, radical workers to the Trade Unions, and loyal
workers to the Petite Bourgeoisie. Each shows as its own line in an interest
group's attraction breakdown.

The Petite Bourgeoisie's pull from standard of living stops growing at SoL 10
for lower-class pops and 20 for middle-class ones. In the base game it keeps
growing, so that past about SoL 40 even a laborer leans more to the Petite
Bourgeoisie than to the Trade Unions. Laws move the balance too: the
Pro-Labor Ministry of Labor lowers Petite Bourgeoisie attraction by 15% and
raises the Trade Unions' by 15%, the Pro-Capital one raises the Petite
Bourgeoisie's and the Industrialists' by 10%, and Antitrust Enforcement raises
the Petite Bourgeoisie's by 15%.

## Pop consumption at high wealth

Pops in the base game stop at wealth 99; in the mod they can reach wealth 200.
Four new needs appear as pops grow rich:

| Need | Starts at wealth | Goods that meet it |
|---|---|---|
| Convenience | 20 | Services, Consumer Appliances, Digital Access, Software |
| Healthcare | 16 | Drugs |
| Art | 25 | Art and Entertainment, some Services |
| Tourism | 25 | Tourism, some Transportation |

Healthcare takes about 3% of what a pop spends from wealth 29 to 50. Past
wealth 50 it grows by the same amount at each level, so a richer pop buys more
Drugs but they take a falling share of its spending. These Drugs come on top of
the Drugs pops buy for Intoxicants ([Pharmaceutical Industries and
Drugs](02-timeline.md#pharmaceutical-industries-and-drugs)). The other needs,
and Services, grow steeply with wealth. By wealth 60, services and
leisure, Convenience, Art and Tourism take about four fifths of what a pop
spends, and by wealth 100 nearly all of it. Luxuries peak at a little under half
of spending around wealth 30 and then fade.

![How a pop's spending divides between needs as its wealth rises, at base prices. Left: wealth 5 to 60, where most pops spend most of a campaign. Right: the full range to 200.](images/pop_spending_by_wealth.png)

Tourism as an industry is covered in [State tourism](08-states.md#state-tourism), and the new goods in
[The extended timeline](02-timeline.md), which also lists the base-game goods
the mod renames. In the table above, Art and Entertainment is the base game's
Fine Art. Chemicals, in the Strategic Reserve below, is its Fertilizer.

## Transportation and shipping

The mod splits moving things the way the base game splits its goods, by
distance:

- Transportation is all movement inside a state, of people and of goods. Like
  Electricity it is only available in the state that produces it.
- Merchant Marine is shipping between markets. It is traded across the market as
  in the base game.

Transportation is produced by:

- Railways, on every train method. In a power bloc with tier III or higher of
  the Transportation Infrastructure principle, each railway past the earliest
  trains switches its method to a stronger Joint version on its own, which
  carries 20–29% more and adds more infrastructure. That switch costs no
  retooling. The last train method, Vactrain Freight (from the era 12 technology
  Vactrains), runs on Electricity and burns no oil.
- Railways' Rolling Stock (passenger carriages up to Maglev Trains and
Vactrains) and ports' Passenger Ships, which add more Transportation for a few
more inputs.
- Highways and Airports, and Urban Centers' public transit.
- Railway, logistics and fulfillment company buildings.

Pops buy it to travel, and industry buys it to move its own goods:
Construction Sectors from Iron-Frame Buildings onward, the Partial Bulk
Transport, rail-transport and tanker-car methods of logging camps, mines,
plantations and oil rigs, the cold
chain of fishing wharves, whaling stations and ranches, later mining and
oil-well methods, and many late-game factory and retail methods.

Merchant Marine is produced by Ports, by Airports in a small amount, and by
shipping and trading company buildings. Trade Centers buy it, and the base game
spends it on port connections for overseas states and on convoys.
A country with no port has none to buy. Its Trade Centers can run Hired Carriers,
which needs no Merchant Marine but trades a quarter as much as Regular Trading
with the same staff. Change it once wages rise, trade grows or a better trade
method is researched.

A newly independent country with a market of its own is given Trade Centers,
sized by how far its supply and demand differ. Half open within days. The rest
follow a year later if the first have staff, profit and cash, and given levels
that stay empty close over the next five years. A country that leaves a power
bloc's market is offered the same centers at the price of building them.

Railways and ports add infrastructure for every level, whether or not the
level is staffed. The AI doesn't subsidize either: a state that needs more of
them has expensive Transportation, and they pay their way there.

Interventionism and Command Economy make the government subsidize every airport
and highway. In default the requirement lapses, and it returns once you are out
with debt under half your credit limit; you can switch off those still
subsidized yourself. An AI country in default drops all its other subsidies too,
except for its Grid Transfer Stations.

Because Transportation can't be imported from another state, a state that buys
a lot of it needs railways or highways of its own. The largest buyer is
construction: a state with a large Construction Sector needs railways beside
it, and its Transportation price shows when it is short. An agrarian economy
barely touches the good.

## Power grids

Electricity is only available in the state that produces it, as in the base
game. A Grid Transfer Station, unlocked by Electrical Capacitors, joins its
state to a power grid so that states can share it.

A grid starts as your stations in one market area. Once a month it moves
Electricity from states where it is cheap to states where it is expensive, until
it sells at one price in the states that send it and at that price over their
transmission efficiency (below) in the states that receive it. A sending state's
station buys its spare power and sends it, and a receiving state's station
delivers it.

A grid with more power than it uses brings the price down in every state on it,
the senders' too, so plants that make more than the grid needs earn less. A grid
short of power raises the price in every state on it together, the same way. A
grid takes out what it puts in, so power never crosses to a grid it isn't joined
to. After a change, such as a new power plant or a new station, the grid takes a
few months to settle.

Some of the power a short state receives is lost on the way. Grid Transmission
Efficiency is the share that arrives. Some of the same technologies set how far
an undersea cable reaches (below):

| Technology | Era | Efficiency | Cable range |
|---|---|---|---|
| Electrical Capacitors | 4 | 75% | — |
| Rural Electrification | 6 | 85% | — |
| Transistor Technology | 7 | 90% | 1 Sea Node |
| Microprocessor | 8 | 92% | 1 Sea Node |
| Clean Energy Technologies | 9 | 95% | 1 Sea Node |
| Smart Grids | 11 | 98% | 2 Sea Nodes |
| Quantum Materials | 12 | 100% | 3 Sea Nodes |

A receiving state pays the senders' price over its efficiency, so at 75% its
Electricity costs a third more than theirs. A state whose price lies between
the two neither sends nor receives, since losses would eat what the grid could
move. An early grid evens prices out less than a late one.

You can build one station per state. Your first station in a market area can go
in any of your states there, and every later one must border a state of yours
that has a station, built or queued, so a grid grows outward from where it
starts. A station costs 100 construction, the same as a level of Barracks, and
joins its grid as soon as it is built.

Engineers and clerks seek station jobs out and stay in them, so a station fills
in two or three months and keeps its staff. A station moves its staff's share of
what it is asked, so the monthly balancing asks a thinly staffed one for more,
enough to move its full share down to a fifth staffed; while it is still hiring
it moves a little more than its share. With no workers at all it moves nothing,
and starts again as soon as it hires one.

Stations settle in Grid Power, a good whose price is fixed at 30, Electricity's
base, and which can't be traded between markets. A sending station is paid in
Grid Power what the Electricity it buys costs at the grid's price, and a
receiving station pays in it what the Electricity it delivers sells for, so a
station covers what its goods cost. The exception is a grid so short of power
that a receiving state's price would pass its ceiling, about twice base: the
receiving station then pays more for its power than it sells for.

Stations are private infrastructure that is always subsidized: your government
pays whatever a station's wages and upkeep cost beyond what it earns. That is
about their whole cost, give or take a little while a grid is settling and
prices are off the grid's.

Three things join grids that don't touch:

- An undersea cable, laid by an HVDC Undersea Interconnector at each end, joins
  your own grids across the sea, such as a mainland and a colony in your market,
  or a partner's under a Grid Interconnection Agreement.
- The Grid Interconnection Agreement treaty article (from Intergovernmental
Organizations) joins both countries' stations where they border, and their
cables across the sea. It can be signed between two countries that share a
border or a Sea Node, or whose cables already reach each other, which shows
up to a month after both are laid. The two can be in one market or in two.
- A power bloc that holds Market Unification IV or V, or Internal Trade IV or
V, joins its members' grids the same way without the agreement, from the
first monthly balancing after it takes the principle. The link ends at the
next balancing after a member leaves or the bloc gives the principle up, so
an agreement between two members is still worth signing if you mean to keep
the link. Members at war with each other aren't joined.

With Transistor Technology, you can build an HVDC Undersea Interconnector in a
coastal state that has a station, built or queued: one per state, for 400
construction. Your government pays its engineers, Electronic Components and
Conductive Metals. It joins nothing once its state's station is gone. The AI
builds one at a coastal station when a grid of its own, or a partner's, is
within its cable's reach, one at a time.

An interconnector has an Undersea Cable Range of 1 Sea Node, and Smart Grids and
Quantum Materials add 1 each. Two cables join their grids when either one's
range reaches the other: at 1, states on the same Sea Node. Each point of range
more crosses one more Sea Node, open ocean included, so a cable reaches an
island alone in mid-ocean (Bermuda, at 2). No cable crosses the Southern Ocean.

A grid that joins two markets sends power across the border from the market
with more to spare to the one with less. Because Grid Power's price is fixed,
the power is paid for at the grid's price on both sides: the sending market's
stations are paid for all the Grid Power they sell, and the receiving market's
pay for all they buy. One station in the
receiving market, at the border, takes the import in: it buys the import and
sells it into its market at the same price, which costs it nothing and keeps
the market from running short of Grid Power.

A state's lines can fail. Bombing [infrastructure](13-military.md#strategic-air-war)
cuts what they carry by up to 80%, sent or received, and what its power plants
make by up to half. Three things take a state off its grid altogether, its
undersea cable included:

| Cause | Chance a month | Lasts |
|---|---|---|
| A rebellion with more than 40 Ground Held | Up to 20% at 100, for one of its states; strong garrisons lower it to a quarter | Three months |
| Infrastructure Sabotage | 10% to 40%, by the operation's strength, for the state it strikes | Three months |
| A heatwave or extreme winds, on a grid short of power | Half the share of demand the grid can't meet, at most 25% | One month |

The state panel shows a Power Grid tile on a state with a station: whether its
station is sending or receiving, the grid's hub (its largest producer, which
names the grid), the Electricity the station moves a week (its hover gives the
price Electricity sells at in the state at that flow), how many states its grid
has and your transmission efficiency. A state with a cable also shows Sea
cables, how many stations from other grids its cable joins to this one; the
hover names them and gives the cable's range. On a grid that joins two markets
it also shows the Exports or Imports of the state's market across the border,
and Pass-through on the station that takes the import in. Its hover has the
grid's supply against its demand.

The hover of a station's mode, here and in the Power Grids tab, says why the
station moves what it does: it is the only station on its grid, nothing on its
grid uses or makes power, nothing in its state does, the grid has too little to
spare or needs too little, its price is close to the grid's, it has no staff
yet, or it joins its grid on the 1st.

The Power Grids tab of the Timeline Extended window opens once you research
Electrical Capacitors. Its overview counts your stations and how many are on a
grid, the grids they are on, the Electricity your stations send and receive a
week, your transmission efficiency, and your Grid Interconnection Agreements,
with the countries in reach: those whose stations border yours, or whose
undersea cables reach yours, but that aren't joined to you.

Subsidies and Profits show what your stations lost and made last week: a station
is always subsidized, so your government pays its losses. A station that loses a
lot is usually short of staff or of power to move. Under the boxes, Bloc
partners counts the members of your bloc joined to you through its principle
that you have no agreement with.

National Generation, under your flag in the same frame, shows how much
Electricity your power plants made a week in all your states, by kind of plant
(coal, oil, hydro, nuclear, renewables, fusion and space solar), each with its
share of the total; power your stations received from a grid isn't counted.

A card for each grid, named for its hub, gives its stations, its supply against
its demand, its price, what it sends and delivers a week, what its stations made
or lost, its own generation by kind of plant (every state on it, a partner's
too), and the flags of the countries on it.

The Stations table lists each of your stations with its mode, flow, grid, weekly
balance (red for a loss) and staffing: first those on no grid, then those that
move nothing or are short of staff, then the rest, the largest flow first. It
shows ten, and Show All lists the rest. Most figures are the last monthly
balancing's, so a new station joins them on the 1st.

Your own tab also has Next Steps. Suggested Stations lists the three states
where a station would help your grids most, ranked the way the AI ranks its own
sites, each with the reason and a Build button that queues a station there. It
is picked once a month and again after each Build, and a state drops off as soon
as it has a station. In Reach lists the countries whose stations could join
yours but aren't your grid partners, each with a Draft Treaty button that opens
a treaty draft with them; add a Grid Interconnection Agreement to it to join
your grids.

Private Stations shows up while companies or investors own any of your stations
and your economy isn't Laissez-Faire. The game won't nationalize a station, so
its Renationalize button demolishes each one and builds it again at once as your
government's. The owners get nothing, and the new stations hire their staff
again.

A station's building panel shows its own grid in brief, and when the station
moves nothing, the reason, with a button to the tab. National Info shows
another country's tab, without Next Steps. The map button in the tab's header
opens the Map Room on Power Grids, which colors every grid in the world in a
color of its own, with its hub striped white. Grid Flows, beside it, colors
each station's state by whether it sends power, receives it, sits idle or is
on no grid.

A station is worth building where power plants make more than the state uses,
and where Electricity is expensive. A state with no power uses none, because its
buildings can't run the methods that need it; a station lets it receive power
once a building there switches to one.

The AI builds stations in every market area where it makes Electricity: it
starts in a state with power plants and queues a station in one more bordering
state each month, larger states first. An AI country that makes none builds one
beside the station of a partner under a Grid Interconnection Agreement, or of a
member of its bloc when the bloc's principle joins their grids, so build yours
on the border if you mean to sell it power. The AI builds no station that would
have nothing to join: a one-state country builds one only once it has an
agreement with a neighbor.

## Private actors

With the Private Actors game rule on (it is on by default),
every company is a firm: an actor with an aim of its own, chosen each year from
its position, three currencies, and holdings it builds: cartels, captured
regulators, foundations, presses, laboratories, company towns and concessions
abroad, money it puts behind the side it takes on your laws, research it pays
for, how it handles its workers, and petitions you answer, a plea for rescue
and a call to protect a concession abroad among them. You set a posture toward each of your firms and can act against them. The Private Actors tab of the Timeline Extended window shows what each
firm wants and why, for your country or, in National Info, any other.

### Firms and their goals

A firm takes one turn a year, in a month of its own, so your firms' turns are
spread over the year. At its turn it reads its position, scores eight goals and
pursues the one that scores highest. Each goal's pressure, from 0 to 100, comes
from what the firm faces:

| Goal | What raises its pressure |
|---|---|
| Cheaper Inputs | One of its two largest inputs costing more than its base price, or a tariff on one your market imports |
| A Protected Market | Its output selling below its base price while your market imports it, or no tariff on that import |
| Security of Its Assets Abroad | Trouble at its concessions abroad, the most troubled one's, weighed by its strength |
| A Friendly Law | A law in force or being enacted that hurts its sector, one being enacted that helps it, a law you could enact that would help it and that someone in your government backs, or your tariffs: none on its output while your market imports it, or one on an input it buys |
| Dominance | Its Market Power (below: 50 reads 50, 100 the full 100); 20 more while a firm of another country contests one of its concessions; while it holds a cartel, less as the cartel nears its ceiling, and nothing at the ceiling, so a firm whose cartel is full turns to its other goals; nothing under Command Economy or Cooperative Ownership; weighed up where your antitrust law allows its cartel, and down where the law forbids one, more so the lower its Boldness |
| Labor Peace | Turmoil and radicals in its seat, the state with most of its buildings; a labor law being enacted against it; a strike; a harsh company town of its; half under State-Controlled Unions, three quarters under Sectoral Bargaining |
| A Technical Lead | Technologies its buildings use that you haven't researched; weighed at half under Minimal IP Protection and State Intellectual Property |
| Survival | Low or falling prosperity, months of failing, a banking downturn or panic, a law that would end private ownership, or Managed Fossil Phaseout for a coal or oil firm |

A firm's goods are those of its main building type: the type on its company's
list, company buildings aside, that it owns the most levels of anywhere. Its
output is the good that type makes, and its two inputs are the ones that type
uses most. A firm moves to another type only once it owns 25% more levels of
that type than of its current one, and a firm that owns none of them takes a
fixed type for its company. A goal keeps the goods it was chosen for until the
firm changes goal. The firm's page in the Private Actors window shows its main
building type and output.

The executive's temperament weighs each pressure by 0.5 to 1.5: a bold executive
leans toward Dominance and a technical lead, and one with strong views on
workers, kindly or harsh, toward labor peace. So does how the firm is doing: a
failing firm weighs Survival up, a prosperous one Dominance, a little.

The score is pressure times weight, plus a chance of up to 5 either way each
turn for a goal with any pressure, and the goal a firm already holds gets 15
more, so a goal changes only when another clearly outscores it. The firm's row
on the tab names its goal and, under it, a keyword for the reason, such as Input
Prices: hover the goal for what the firm wants and what it does about it, the
keyword for what the reason means, and the cell beside them for the reading
behind it ("Input Prices: Iron costs 34% more than its base price").

Each firm keeps three currencies. Funds are the firm's own money: each quarter
it keeps back a tenth a year of its estimated dividends, and your investment
pool falls by what it keeps, until its Funds reach their capacity of five years'
worth or the pool is empty; none accrue under Command Economy or Cooperative
Ownership. What it then spends, on holdings, campaign money, research, its
workers or a concession, is its own and takes nothing more from the pool, and a
firm dissolved returns its Funds to the pool.

What a firm keeps back is its Investment Reduction, money your pool does not
invest: its Funds hover gives it at last quarter's rate, as a yearly sum and as
a share of the pool's income, and the kept-back line of the firms' account in
the Year in Brief gives the total for all your firms.

Connections, from 0 to 100, are its reach into government: they grow with its
years and while its executive's interest group is in government, fade a little
each quarter, and pay for stalling or speeding a law and for a captured
regulator.

Standing, from 0 to 100, is how the public regards it: it drifts toward a
resting level of 50, lower by a fifth of the strength of its cartel, 10 lower
with a harsh company town and 5 higher with a mild one, and moved by four things
more: your politics (up to 10 either way, by the clout of the interest groups
friendly to business against those hostile to it), how large an employer it is
in its state (up to 10 higher), the share of its works' earnings it pays in
wages (up to 5 either way), and the price of its good (up to 10 lower when
expensive, up to 5 higher when cheap). A foundation raises it, and an exposure
costs it 15.

Market Power, from 0 to 100, is how far a firm can set its own prices. Each
building type the firm runs gets its hold on your market times its reach, both
read on the good that type makes, and the firm's Market Power is their average,
weighted by how many levels it holds of each. So handing a firm levels of a
second type moves its Market Power toward that type's reading, whichever type
counts as its main one.

Hold on a type is the firm's levels of it over all its levels in your market,
less what the market imports of the type's good beyond what it exports. A firm
counts only its levels inside your market: no game figure says where a firm's
levels stand, so its levels of each building type are split in and out of the
market as your country's investors' levels of that type are. It never counts
more of a type than your market has, and when your firms together own more of a
type than your market has, each firm's count of it is cut in proportion.

Reach is its freedom from the world price, the largest of three: the import
tariff on its good (a third a level, and all of it under a closed trade policy),
the square root of your market's share of the world's production of the good (a
hundredth reads a tenth, a quarter half, all of it in full), and your country's
advantage in exporting the good (nothing at 10% below par, a quarter at par, all
of it at 30% above). A good that can't be traded, such as electricity or
services, gives full reach, so a utility's Market Power is its hold.

The firm's page in the Private Actors window shows the averaged hold and reach,
and the three parts of reach for its main good. Dominance, the cartel, an AI
government's actions against a firm and its Boldness all read it. You get a
notification when one of your firms starts failing or reaches Market Power 40,
once each time it crosses the line.

### The Private Actors tab

The tab is the sixth on the Timeline Extended window's second strip, after
Global Warming. With the game rule off the tab is not shown. Full screen it
reads in three columns: what is happening and your standing rules at the left,
the actors in the middle, and where they act (Politics, Abroad and the Ledger)
at the right. While no law, petition or firm money is in play, Politics shows
its heading and one line; while no concession is held either way, Abroad
shows its heading with its "0 here, 0 abroad" and one line.

The overview gives four boxes, one for each kind of actor. Firms counts your
firms and how many are prospering and failing; Market Power names the firm with
the most and its figure, and the goal most of your firms pursue; Organizations
counts your organizations and gives the furthest stage any has reached and the
highest militancy among them; Regional Blocs counts your blocs and gives the
highest Regional Leverage among them. Under the boxes, a line counts any
criminal network.

While one of your firms has a petition under way, the petition box sits under
the overview (see [Petitions and the state's
actions](#petitions-and-the-states-actions)). Under it come the Year in Brief,
Standing Orders, which holds the three policies that act on your firms each
month without a click (also under that heading), and last What Our Actors Want,
while an actor wants something.

Then Firms lists one line per firm: its company's icon (hover for the company,
click to open it), its name, your posture toward it over its Favor, its Market
Power, its goal (hover for the reason behind it) over an icon for each holding
you know of, a mark while it has a petition under way, and an arrow that opens
its page in the Private Actors window.

Two buttons beside the count switch the firms and the movements together between
this Compact view and an Expanded one, a card per actor: your posture and its
Favor beside its name; a firm's Market Power, Boldness and Grievance; its goal
and the reason behind it in a sentence; its Funds in money and its Connections
and Standing with their figures (Standing also with the level it drifts to); and
each holding by name with its strength over its ceiling, in red while it stands
above its ceiling or went unpaid. A firm with no goal or no holdings shows
nothing in their place.

Each list runs from the most important down, re-sorted each month: firms by
Market Power (Funds breaking a tie), movements by their support, and blocs by
their share of the country's weight. A save just loaded takes up to a month to
show that order. Each list shows its five largest; where there are more, Show
All (N) under it shows the rest. The arrow beside each list's heading folds it
away, so you can pass a long list.

On the tab and in the window, hover a term where a label names it (Funds,
Connections, Standing, Favor, Market Power, Boldness, Grievance, posture, a
petition, a holding's strength and ceiling, a concession's Trouble, legal basis
and subsidy) for what it means and the figures behind it.

The Private Actors window lists your firms at the left, then your organizations,
then your Regional Blocs and any criminal network, in a list that scrolls apart
from the page; click one to show its page. Favor sits with each actor's
currencies rather than in its page's head.

The head of a firm's page sums up what matters most at a glance: its cartel's
strength (with "Unproven" while you hold no proof to sue it), its Market Power,
its Boldness and its Grievance, each with the same hover as its full section
below. The page reads in three columns:

- The left has the firm's posture and the buttons that set it, whether your
  Standing Orders act on it, its executive, its headquarters and its seat, its
  goal, its three currencies and its Favor, and its holdings.
- The middle has the petition box while its petition runs, the requests you can
  make of it, your actions against it and its Political Ties, then its eight
  goals with their pressure, weight and score, the law being enacted and its
  stance on it, its Grievance, its Boldness term by term and its Market Power
  with its parts.
- The right has its privileges and liabilities, the buildings it owns and its
  recent lines in the ledger.

The firm's icon at the head of the page, marked with an arrow, opens the
company. Each currency shows its amount and its bar; the arrow at its left opens
what moved it over the firm's last year (for Funds, its income by source and its
spending by use; for Standing, also its resting level term by term and the level
it drifts to). Goals, Boldness and Market Power each show one line until you
open them with the arrow at the heading's left: the goal the firm holds, its
Boldness total, and its Market Power.

Political Ties names its executive's and its owners' interest groups, the law it
wants while its goal is A Friendly Law, and the groups its open money gives
patronage, each with the political strength that money gives the group; money
given in secret is not counted there. A Watch line under its goal warns of what
its next turn may bring: another goal close enough to take its goal's place, its
cartel near the Market Power it ends below, a petition for relief coming, or a
concession nearing Trouble 60, where the firm may petition you for protection.
It names nothing the government doesn't know of.

Its seat, where its first laboratory and company town go, is the state with most
of its buildings, which need not be where its headquarters stands; the page
names one state when the two are the same.

Each holding is a card that shows one line until you open it with the arrow at
its left: the holding's name, how many the firm holds where it can hold several,
its strength (the strongest one's, where it holds several), and in red what puts
it near the top, if anything does. Opened, it shows its strength against its
ceiling, where the strength is heading (its change over a year at its last
quarter's pace, such as "+3/yr", "-5/yr" while it wears down above its ceiling,
or "Steady"), the next point's price, its upkeep and what it does in figures,
green where it helps your country and red where it harms it.

The cards come most pressing first: a holding in court, under a levy or facing
expulsion, then a concession whose Trouble is 50 or more, then a holding left
unpaid or above its ceiling, then the rest by strength.

An arrow beside a state's name, on the page, the cards and the Abroad section,
opens that state and moves the map to it; one beside the law being enacted
opens the Politics panel. An arrow beside a firm's name in your Politics and
Abroad sections or on a state's card opens its page: your own firm's with its
buttons, and a foreign firm's (one with a concession in your country)
read-only, as its own government sees it and with none of the buttons.

On a state's Local Affairs tab, a Private Actors card lists what the firms
hold in that state, under its actions: Ask a Firm, then the organizations you
can ask to open a local, folded to one line until you open it. It lists your firms' headquarters and works there, a line for each
holding with its strength and its effect on the state in figures, a foreign
firm's concession with its Trouble, and an arrow to the firm's page, read-only
for another country's firm.
A secret holding is not listed. The lines are brought up to date each quarter.
What the card lists, a foundation, a company town, a concession, a trading post
or an organization's local, is left out of the state's modifier icons.

The Year in Brief, under the overview, sums up the last year each January: how
many attacks and sabotage, attempts on a life, street fights, strikes, boycotts,
tax refusals and parallel administrations the country's actors began, the
treasury robbed, the money they spent on campaigns, patronage and movements,
how often a region refused national law, and how often foreign backing of an
organization was found or barred. Each line names the actor that did
the most of it and how much, and counts apart what was done by authors still
unknown. The tax line adds an estimate of the revenue lost to tax refusals,
parallel administrations and attacks on tax offices.

Under those lines, the firms' account sums what your firms cost and gave the
country over the same year, each figure measured as the money or the work moved:
what they kept back from the investment pool, what the treasury paid them
through Tax Exemptions, relief lines and Guaranteed Procurement, what they paid
it through the Levy and the Golden Share, the tax lost to offshore subsidiaries
you have exposed, and the net of those; then the research they funded, the
levels they built through Build Works, and how many ran a laboratory as the year
ended.

One line a firm gives its own net, with the rest in its hover. Compare a firm's
line the year before and the year after you favor or restrain it to see whether
the change paid off. Hovering the kept-back and research lines also gives their
current rates.

The Ledger, collapsed until you open it, lists the last 20 things your firms
did, newest first: a new goal and why, a new executive, a firm failing or
reaching Market Power 40, a firm founded or dissolved, a change of posture, the
trust's moves, its political money (one line a group, its sum raised as the firm
pays again) and its press, its research, laboratory and thefts, its workers'
welfare, strikes broken and company towns, its concessions abroad and their
rivals, bribes and expulsions, petitions and how they were answered, and your
actions against a firm.

A secret move's line reads "Author unknown: a firm …" until it is exposed. A
line your Standing Orders caused ends "by standing order". National Info shows
another country's tab, all of it but the petition box's and Standing Orders'
buttons and the arrows to firms' pages. The "?" in the header opens How Private
Actors Work.

<!-- screenshot: the Private Actors window on one firm's page, its holdings' cards in view -->

### Posture toward a firm

Three buttons at the head of each firm's page in the Private Actors window,
Favor, Tolerate and Restrain, set your posture toward it. The button of the posture in force is drawn pressed inside a bright
frame, and a change goes in the ledger.

| Posture | What it does |
|---|---|
| Favored | Its Connections grow 50% faster, and its holdings' ceilings, all but its cartel's, are 20 higher. Your other firms in its sector lose 2 Connections a quarter while it is Favored. A petition you leave unanswered is granted |
| Tolerated (the default) | Its Connections grow at the usual pace. You say Not Now to a petition you leave unanswered |
| Restrained | Its Connections grow at half the pace, its holdings' ceilings, its cartel's included, are 20 lower, it forms a cartel only at Market Power 60 rather than 50, the investment pool funds no new seats for it, and its Grievance rises by one every five years. You say No to a petition you leave unanswered. Under Censorship it may keep no press, and closing its press costs you nothing |

Posture is meant for one choice: whether you want the firm to do well or to rein
it in. It doesn't steer a firm's research, where it endows its foundation, or
its view of Dirigiste Policy, which a firm backs while it is a National
Champion, holds a procurement contract or a council seat, and opposes otherwise.

An AI government sets its posture toward each of its firms at the firm's turn:
Favored while the firm's executive's interest group is in government or the
country has Dirigiste Policy, Restrained while that group is marginalized or
while the firm holds a cartel under Antitrust Enforcement, Tolerated
otherwise.

A posture is an attitude, free to change at any time. What changes a firm's
legal standing, such as a monopoly charter or a National Champion's legal
cartel, is a grant, which you pay for and which is costly to undo.

### Privileges and liabilities

A **privilege** is a standing arrangement that favors one firm or organization,
and a **liability** one that restrains it. Each actor's page has a Privileges
and Liabilities card with a tile for each grant, lit while the actor holds it
and marked Available in green or Unavailable in red by whether you can act on it
now. Click a tile to see what the grant would do under your laws, in three parts
(on granting, each year while it holds and as it ages), with today's figures
beside the figures with the grant in force, and the buttons that grant, impose,
revoke and lift it.

A tile's name can differ from the name below, and six grants take a new name in
a later era; the concept's hover gives the tile's name. In game each grant is
also a concept under the name below, linked from the line a button prints for it
and from the actor's history, so its hover says what it does before you grant
it.

| Grant | For | Kind | What it does |
|---|---|---|---|
| Monopoly Charter | A firm with a cartel | Privilege | The charter (see [Petitions and the state's actions](#petitions-and-the-states-actions)) |
| National Champion | A firm with a cartel, under Dirigiste Policy or National Champion Exemption | Privilege | Under Dirigiste Policy its cartel is legal and proven; under National Champion Exemption it can't be sued. It takes 75 authority, a quarter less under Dirigiste Policy, and the Petty Bourgeoisie resent it. It ends at no cost if you leave both laws |
| Council Seat | A firm, except under Anarchy | Privilege | A Friendly Law presses it a quarter less, its press and foundation ceilings rise by 10 and its Connections grow 5 a year faster. It takes 75 authority, more or less under some laws, and the groups hostile to business resent it |
| Procurement Contract | A firm, except under Command Economy or Cooperative Ownership | Privilege | The treasury pays it a weekly sum set by its share of your buildings, up to 0.25% of GDP a year, credited to its Funds each quarter, and Survival and A Protected Market press it half as hard. It also takes 25 authority, more or less under some laws |
| Regulatory Autonomy | A firm, while your antitrust law has a regulator | Privilege | Its industry polices itself: its captured regulator's ceiling rises by 20 and you can't audit the regulator. Rather than take bureaucracy it gives 50% of an institution level back, and the groups hostile to business resent it. It can't stand beside Special Oversight |
| Overseas Charter | A firm with a concession abroad or a country of its own | Privilege | Its concessions' ceilings rise by 20 and their Trouble is halved, it may hold one concession more than its size allows, and its Boldness rises by 10. It takes 75 authority. A firm that owns a country, as the East India Company does, holds one from the start |
| Tax Exemption | A firm, except under Command Economy or Cooperative Ownership | Privilege | Its Funds grow half as fast again, the treasury paying the extra each week and the firm credited each quarter, and the tariffs on its inputs no longer push it toward Cheaper Inputs. The Petty Bourgeoisie resent it |
| Limited Liability | A firm, except under Command Economy or Cooperative Ownership | Privilege | Its Boldness rises by 20, it looks for a new concession abroad twice as often, and if it is failing it cuts back one thing every half-year rather than every quarter. It takes 25 authority |
| Special Oversight | A firm | Liability | A state monitor on its books: the chance its secret holdings are exposed rises by up to 20 points over its first year (an Inquiry's 30 counts instead while one is open), its captured regulator's ceiling falls by 15 and the cap on its open campaign money is halved. It takes a whole institution level's bureaucracy, less under the secret police and consumer protection laws, and 50 authority if imposed |
| State Golden Share | A firm, except under Command Economy or Cooperative Ownership | Liability | Each quarter the treasury takes a fifth of what the firm earned outside its cartel's rents, and its Boldness falls by 5. It takes 50% of an institution level's bureaucracy, less under the interventionist laws and more under the free-market ones |
| Compulsory IP Licensing | A firm with a laboratory, under Traditional or Strict IP Protection | Liability | Its patents are open to all comers: its laboratory works on the technology you are researching and its research counts a quarter more, but its edge over rivals is halved and its laboratory's and cartel's ceilings fall by 10. It takes 75 authority if imposed, less at war and under some laws, and the Industrialists resent it then. It ends at no cost if the firm loses its last laboratory or you leave both laws |
| Cartel Rent Levy | A firm with a legal, proven cartel | Liability | Each quarter the treasury takes half of a quarter's cartel rents from the firm's Funds; Grievance +1 when imposed |
| Investment Screening | A firm | Liability | You vet the money it takes abroad: it opens no new concession and asks no protection for the ones it holds, its concessions' ceilings fall by 15 and Security of Its Assets Abroad presses it half as hard. It takes 50% of an institution level's bureaucracy, and 50 authority if imposed. It can't stand beside an Overseas Charter |
| Public Utility | A firm in infrastructure or power, except under Laissez-Faire | Liability | You set its prices: its cartel's ceiling is held to 20 and Dominance presses it half as hard; agreed, its return is assured and Survival presses it half as hard too. It takes 50% of an institution level's bureaucracy, and 50 authority if imposed, a quarter less of each under Regulated Utilities or Interventionism. It ends at no cost if the firm leaves those sectors or you enact Laissez-Faire |
| Labor Consent Decree | A firm, except under Command Economy or Cooperative Ownership | Liability | Inspectors watch how it treats its workers: its harsh company towns turn mild at their next quarter, none is founded harsh, and it can't break strikes. It takes 50% of an institution level's bureaucracy, and 50 authority if imposed, when the Industrialists resent it |
| Political Activity Bar | A firm | Liability | It gives no campaign money, petitions for no law or tariff and runs no campaign, and A Friendly Law presses it half as hard. Imposed only, for 50 authority. It can't stand beside a Council Seat |
| Legal Recognition | An organization | Privilege | Lowers its militancy (see [Organizations and militancy](07-social-movements.md#organizations-and-militancy)) |
| Patronage Appointments | An organization that isn't banned, except under Anarchy | Privilege | Its militancy falls by 15, its Connections grow 5 a year faster, its open body's ceiling rises by 10 and its cells' and armed wing's fall by 10. Its movement is calmer and its group approves of you a little more. It takes a whole institution level's bureaucracy and 50 authority, less under some laws, and 3 legitimacy under each of five laws that open the state to scrutiny, and the governing groups that oppose its Demand resent it |
| State Media Access | An organization that isn't banned, once Mass Communication is researched | Privilege | Its movement draws people 10% more, 15% after Mass Media and 20% after Social Media, and its Standing rises by 10. It takes 50 authority, less under the censorship laws, and under Protected Speech, Right of Assembly, Open Government or Net Neutrality more, with 2 legitimacy. It can't stand beside Media Blackout |
| Exclusive Representation | A recognized organization, when no other organization backing its interest group is recognized | Privilege | It alone speaks for its group: its open body's ceiling rises by 20, its dues by half and its militancy falls by 5. The group's other organizations have their open bodies' ceilings cut by 15 and can't be recognized while it holds. It takes 75 authority, a quarter less under State-Controlled Unions, and the governing groups that oppose its Demand resent it. It ends with its recognition |
| Public Funding | An organization at Moderate or Militant that isn't banned | Privilege | The treasury pays it half its dues again, each week, credited to its Funds each quarter, and its militancy falls by 5. Its upkeep is those payments, and the governing groups that oppose its Demand resent it. It ends if the organization is banned or goes underground |
| Auxiliary Deputization | An organization at Moderate or Militant that isn't banned, except under Anarchy | Privilege | Its armed wing becomes a lawful auxiliary: open at any stage and never Unlocated, its ceiling 20 higher, and you can't prosecute its leaders. Every other organization's cells and armed wing have their ceilings cut by 10. It takes 75 authority, and the governing groups that oppose its Demand resent it. It ends if the organization is banned or goes underground |
| Delegated Administration | A recognized organization | Privilege | It runs public services for its members: its open body's ceiling rises by 15, its Connections grow 5 a year faster, its Standing rises by 10 and its militancy falls by 10. It gives back 75% of an institution level's bureaucracy, and the governing groups that oppose its Demand resent it. It ends with its recognition |
| Guaranteed Representation | An organization that isn't banned, except under Anarchy | Privilege | Seats of its own: it counts as in government for its militancy and Standing, its interest group's clout rises by 10%, and it waits half as long to press its Demand again after a refusal. It takes 75 authority, and the governing groups that oppose its Demand resent it |
| Special Oversight | An organization that isn't banned | Liability | Police watch it: the chance its secrets are exposed rises as a firm's does, and its cells' ceiling falls by 10. Under Guaranteed Liberties or Strong Privacy Rights the watch is secret, and each year it may come out: the organization's Grievance jumps by 2 and you lose 5 legitimacy for five years. Its upkeep is a firm's. A ban ends it |
| Media Blackout | An organization that isn't banned, once Mass Communication is researched | Liability | Its movement draws people 10% less, by the same steps as State Media Access, and its open body's ceiling falls by 10. Imposed only, for 50 authority, less under the censorship laws. Under the four laws that make State Media Access cost more it is secret, and may come out as Special Oversight does. A ban ends either |
| Public-Office Ban | An organization that isn't banned | Liability | Its people may hold no office: it counts as out of government for its militancy and Standing even while its interest group governs, and its Connections grow a quarter as fast. Imposed only, for 50 authority. It can't stand beside Patronage Appointments or Guaranteed Representation. A ban ends it |
| Assembly and Uniform Restrictions | An organization that isn't banned | Liability | It can't hold a Rally, a March or a Street Fight, and its open body's ceiling falls by 10. A paramilitary raises no armed wing before it is Armed, and its wing is Unlocated until exposed, as other organizations' are. Imposed only, for 50 authority, half as much again under Right of Assembly. It can't stand beside Auxiliary Deputization. A ban ends it |
| Asset Freeze | An organization | Liability | Half its dues are withheld, and its holdings cost 50% more to build. Imposed only, for 50% of an institution level's bureaucracy. It can't stand beside Public Funding. A ban leaves it in force |
| Direct-Action Injunction | An organization that isn't banned | Liability | It can't Strike, Boycott, take to Disobedience or set up a Parallel Administration, or boycott a concession; a parallel administration already running serves out its term. It takes 50% of an institution level's bureaucracy, and 50 authority if imposed. A ban ends it |
| Political Neutrality Clause | An organization that isn't banned | Liability | It petitions for neither its Demand nor its recognition and gives no campaign money: it runs no Campaign, and you can't ask it to back a law or the groups in government. If you impose it, its Standing rests 10 lower; by agreement it keeps its Standing. It takes 50% of an institution level's bureaucracy, and 50 authority if imposed. It can't stand beside Guaranteed Representation. A ban ends it |
| Proscription | An organization | Liability | The ban |

The bureaucracy a grant takes grows with your country, as an institution's
does. An institution level costs 1 bureaucracy for each 100,000 people in your
incorporated states, at least 1, and a grant takes its share of that. A
larger actor takes more, up to double, and a smaller one as little as half: a
firm by its share of your buildings, an organization by its movement's
support. The popup gives the figure for the actor you are looking at.

Granting a privilege earns you the actor's Favor at once, 10 a point of weight
(20 for a grant of weight 2, which its popup gives, 10 for the rest), once in
ten years for the same grant. A charter and recognition pay by their own rules.

An actor's privileges add up to its **Entrenchment**, their weights growing a
quarter heavier over fifteen years of **Tenure**. Entrenchment makes a firm
bolder, raises the level its Favor settles at from 20 toward 44, shown on its
page as *Rests At*, and makes each request of it cost 10% more a point. Below
that level, an actor holding a privilege gains 5% of the gap in Favor each year,
so the higher level also climbs faster.

Revoking a privilege costs Grievance, Favor and approval with the executive's
interest group (an organization's own group), twice as much after fifteen years,
and more the more Entrenchment the actor's other privileges hold. Favor the
actor can't pay becomes Grievance instead, 0.05 for each point short, so an
actor with no Favor left takes half as much Grievance again. The same holds for
a firm's refusals, broken pledges and hostile acts. A firm's grant, or a
charter, that a law change ends within ten years of paying Favor takes back the
share of that Favor for the years it did not serve, on the same terms.

An organization's Entrenchment is also its **clout**: each point raises its open
body's ceiling, and its locals', by 3, and its Connections grow 2 a year faster.

An actor's **Entitlement**, shown on its page as a percentage, is how far it
treats its privileges as its due. It is its Entrenchment times its size, and
reaches 100% at 8. Each liability, imposed or agreed, takes off half of what a
new privilege of its weight adds. A firm's size is 1 when it holds 2% of your
building levels, and an organization's is 1 at 10% support; either is held
between half and double, so a firm that dominates your economy reaches 100%
twice as fast as a middling one.

A firm's Entitlement has three effects, each in proportion to it. Its pressure
for the law it wants counts up to 50% more. It takes a refused petition or a
revoked privilege harder, its Grievance rising by up to half its Entrenchment
more. And it takes a larger movement to keep it from petitioning for a law the
movement would rise against: 10% support at no Entitlement, up to 50%, and at
100% none stops it.

An organization's Entitlement makes it cling to its Demand and pushes the
movements that oppose it toward revolt (see [Petitions from an
organization](07-social-movements.md#petitions-from-an-organization)). A few
effects can't come by degrees. From 50% Entitlement, an organization takes its
Demand to the far end of its cause, a regional bloc demands a permanent fiscal
settlement and a criminal network a permanent truce.

Liabilities you impose against an actor's will add up to its **Burden**. Each
year a firm's Grievance rises with it, faster the heavier it is, and an
organization's militancy rises by 3 to 30 while it lasts. Lifting a liability
costs nothing.

Special Oversight, State Golden Share, Compulsory IP Licensing, Investment Screening, a Public Utility designation, a Labor Consent Decree, a Direct-Action Injunction and a Political Neutrality Clause can be imposed in two ways, which the grant's
popup sets side by side. **Imposed**
against the actor's will, they cost Grievance, Favor and approval at once, as
the state's actions do, and count toward Burden. The popup names the interest
group that loses approval and by how much. **Negotiated**, by agreement, they cost
none of that and no Burden, but you pay the actor 8 Favor a year, and you can
only agree while you hold a year's worth. When you can't pay, the actor asks
what you mean to do: let the agreement lapse, at no cost, or enforce it, at the
price of imposing it.

An AI government never lets an actor's privileges weigh more than 3 in all, less
for a large actor (3 divided by its size), so none of its actors reaches 50%
Entitlement. It makes one grant a quarter, only where its free authority covers
the upkeep with 50 to spare, and revokes one only when its authority has stood
below zero for about half a year, its newest first. Its order is up to two National Champions, its largest Favored firms with a cartel
and no charter; failing that, a council seat for a Favored firm whose group
governs, a contract for a Favored arms or shipbuilding firm while at war or
under Ministry of War, or patronage for a Favored, Militant organization whose
group governs; failing all of these, it puts its most powerful Restrained firm
under Special Oversight.

It grants no Regulatory Autonomy, Overseas Charter, Tax Exemption or Limited
Liability, and no organization privilege below State Media Access in the table.
It imposes none of the four firm liabilities below Cartel Rent Levy, and none of
the five organization liabilities below Media Blackout. It agrees no liability
and lets an agreement lapse when it can't pay.

### Holdings and their strength

Every holding a firm has (a cartel, a captured regulator, a press, a foundation,
a laboratory, a company town, a concession, a launch provider, a security
contractor, a lobbying office, a data platform, an offshore subsidiary) has a
strength from 0 to 100, which the firm buys and keeps. Each point costs more
than the last, five times the first at 50 and seventeen times at 100, and the
upkeep each quarter rises with the strength. Both follow prices in the firm's
own country: half its wages, which rise with its GDP per person, and half the
goods an office needs, which rise with how developed the world's median person
is. A firm in a rich country pays more, but its income grows faster, so it can
still buy more than a poor country's firm.

Each quarter a firm pays its upkeep first, then buys up to three points a
holding, the holding its goal needs first, with no more than half of that
quarter's income and never into the year's upkeep it keeps in reserve. A firm
whose Funds have reached their cap spends everything above that reserve instead.
At its turn, a firm that isn't saving up for a move puts what it holds above
that reserve into points, up to 10 a holding. A holding left unpaid loses 5 a
year. The captured regulator is bought and kept with Connections instead.

Each holding also has a ceiling set by your laws and your posture, and above it
wears down 5 a year. The ceiling starts at 40, 20 higher for a Favored firm and
20 lower for a Restrained one (the cartel's is only lowered), and then:

| Holding | Its ceiling |
|---|---|
| Cartel | Its Market Power, 20 lower while Restrained; 20 lower under Minimal IP Protection, Creative Commons or Open Source Innovation |
| Captured Regulator | 20 higher under Contracted Administration or the Spoils System, and higher with the firm's Connections |
| Press | 20 higher under Protected Speech, 10 under Right of Assembly, 20 lower under Censorship; higher the more its law at stake weighs on its sector |
| Foundation | Higher with an executive of a reforming, humanitarian or religious bent, lower with a market-liberal or authoritarian one; 20 higher in a state where fewer than half can read |
| Laboratory | 20 higher with a Ministry of Science and under Strict IP Protection, 20 lower under Minimal IP Protection or Open Source Innovation |
| Company Town | Up to 20 higher by the firm's share of the building levels in the town's state, the full 20 at half or more; a harsh one no more than 40 under Worker Protections, Right to Associate or Sectoral Bargaining; 10 lower for each of Mass Media, Computer Networks, Globalization, Rapid Deployment Forces and Space Exploration you have researched, up to 30 |
| Launch Provider | 20 higher while you run a Space Program and 20 higher with Reusable Rocketry; 0 without a Space Program |
| Security Contractor | 10 higher for each concession its firm holds, up to 20, and 10 higher while you are at war |
| Lobbying Office | 20 higher with no electoral finance law, 10 under Unregulated Donations, 10 lower under Donation Limits, 20 lower under Publicly Funded Elections |
| Data Platform | 20 higher under Intrusive Surveillance, 10 under Minimal Privacy Protection, 20 lower under Strong Privacy Rights; 10 lower under Net Neutrality |
| Offshore Subsidiary | 20 higher under Laissez-Faire, 20 lower under Command Economy or Cooperative Ownership; 20 lower under Investment Screening, 10 lower under Special Oversight |
| Concession | 20 higher on your subject, Investment Rights or your power bloc's Foreign Investment, 10 on Corporate Concessions, and 4 higher where you have an interest in its region; a trading post 10 lower for each of those five late technologies its firm's country has researched, up to 30 |

A launch provider is a late-era holding: once you have Space Exploration and a
Space Program, an aerospace, electronics or arms firm can found one, first among
firms seeking A Technical Lead. Your strongest provider raises your Launch
Capacity output by up to 20%, and while you run the program its firm's Funds
grow up to 25% faster.

A security contractor is another: once you have Rapid Deployment Forces, a
firm that holds a concession or makes arms can found one, first among firms
seeking Security of Its Assets Abroad. It cuts the Trouble at each of its
firm's concessions by up to half.

A lobbying office opens to any firm once you have Mass Media, first among firms
seeking A Friendly Law. The firm's campaign money on a law, its own campaign or
its side of the law you are enacting, buys up to twice as much.

A data platform opens to media, finance and high-technology firms once you have
Computer Networks, first among firms seeking Dominance. It adds up to 15 points
to its firm's Market Power. Under Intrusive Surveillance your strongest platform
also raises your Intelligence Capacity by up to 10%.

An offshore subsidiary opens to any firm whose Funds stand at half their
capacity or more once you have Globalization, first among firms fighting for
Survival. It is secret: you don't see it until it is exposed, by the same
chances as the firm's other secrets. Meanwhile the firm keeps up to 25% more of
each quarter's Funds, and your treasury loses the same sum, though all your
firms' subsidiaries together cost no more than 0.5% of your GDP a year. Once one
is exposed, its card shows the tax it costs you, the firms' account counts it,
and you can Order It Closed at the cost of a hostile act.

The tooltip on a card's ceiling adds it up for that holding: the base, your
posture, each law by name, the holding's own terms and any rivals' pressure, in
figures.

A firm may hold several company towns, foundations and laboratories, as many as
its size allows: one laboratory for each 1% of the world's GDP that its yearly
profit makes up, and one town and one foundation for each third of a percent,
rounded up and at least one. Most firms hold one of each; the largest firms of a
late game hold many.

While it holds fewer than its size allows, a firm founds the next one by its own
rule in the state that rule would choose, never two of a kind in one state and
at most one of a kind a year. Its first of a kind must be full before it founds
a second; after that, one may still be below its ceiling when it founds the
next, so two build at once. A year of welfare grows a town the firm holds, a
harsh one first, and founds a further town only when every town it holds is mild
and no more than one is below its ceiling; arbitration's year never does.

Each one makes all of its kind cost more: each one after the first adds half of
what one alone costs to the price of a point and to the upkeep each quarter, so
with three, each costs twice what one alone would. Its laboratories work
together: the strongest counts in full and each other adds half its strength to
the throughput they give, and the strongest alone makes its research count for
more. The card for each kind heads its holdings with the strongest, how many it
holds of how many its size allows, and the worst status among them, and lists
each one with its own strength, ceiling and costs.

A captured regulator is secret: it shows on no row or page until it is exposed,
and its firm pays for it in secret. A cartel always shows.

Firms also press their rivals in your country: a competitor (of two firms, one
works a building type that the other works too or could take up under an
industry charter), the cartel that sells them an input, or a firm on the other
side of the law you are enacting or the petition before you. Once a year at
most, a firm that isn't cautious or retrenching pays a year of its income (at
least £1,000, keeping a year's upkeep in hand) to lower one rival holding's
ceiling by 10, but only where that puts the holding above its ceiling, and only
with money it has no other use for: it never saves up for it.

That pressure tops out at 30, fades 5 a year and never takes a ceiling below 10,
so the holding wears down 5 a year toward the lower ceiling but is never lost to
it. The holding's card says "Under pressure from" the firm and by how much, and
the Watch line warns when one more press would put a holding above its ceiling.

| Move | Who makes it | What it presses |
|---|---|---|
| Undercut the Cartel | A firm seeking Cheaper Inputs against the cartel selling to it; one seeking Dominance or A Protected Market against a competitor's cartel | Its cartel |
| Press War | A firm seeking A Friendly Law, or one with a strong stance on the law or petition, against the other side; one seeking Dominance or A Protected Market, against a competitor. Both hold a press | Its press. Not while the attacker's press was discredited in the last year |
| Hire Away Its Researchers | A firm seeking A Technical Lead with a laboratory of its own, against a competitor | Its laboratory |
| Stir Up Its Town | A bold firm seeking Dominance or A Protected Market, against a competitor's harsh company town | Its company town, in secret. Exposed, the attacker pays what any exposure costs (15 Standing, less with a press of its own; 30 strength off that press and 20 off its foundation) and 10 Connections, and its target gains 10 Connections |

### The trust and the foundation

At its turn a firm takes one action toward its goal, the first of its list
that it can afford and that applies, and then endows a foundation if it can:

| Goal | What the firm does |
|---|---|
| Dominance | Below Market Power 50, it queues a level of its main building type in its seat, as private construction your investment pool pays for. At Market Power 50 it forms a cartel, then defends it: it stalls a law that would outlaw it and pays off the regulator |
| A Protected Market | At Market Power 50 it forms a cartel and defends it the same way |
| Cheaper Inputs | It pays to find proof against an unproven cartel that makes one of its inputs |

A cartel cuts the throughput of the firm's building types across your country,
so their goods grow scarce and more expensive in your market. The cut falls on
each building type: it is the throughput bonus your companies give the buildings
they own (10% to start, more with prestige, principles, laws and traits) times
the type's Cartel Control, the share of its levels in your country the cartel
firms own, each counted in proportion to its cartel's strength.

Cartel Control never passes 100%, so the cut never passes the bonus, however
many cartels share the type. The cartel firms' own buildings keep the rest of
their bonus, and the type's other buildings, which never had it, lose output.
Guilds and Chartered Monopolies lowers the bonus, so under it a cartel cuts
little or nothing outside the great powers; Antitrust Enforcement and Regulated
Utilities raise it. Freedom of Contract leaves the bonus as it is.

A cartel earns in proportion to its part of the cut, averaged over its building
types: at full strength, one that withholds a fifth of their output makes the
firm's Funds accrue twice as fast and adds 5 to your wealth concentration, and
one that withholds more earns more, up to five times as fast and 20 (the
economic laws' part of wealth concentration never passes 15). The cartel's hover
gives its strength, whether the state can prove it, its part of the cut, how
much faster the firm's Funds accrue and what its rents add to the firm's
Investment Reduction. On its card, the Throughput hover gives your bonus and the
firm's Cartel Control now and at full strength, and the Funds Accrue hover how
its rents compare with a cartel withholding a fifth.

It forms at strength 5 and the firm buys its strength up to its Market Power; it
ends when Market Power falls below 45. A cartel that could withhold next to
nothing isn't worth having: where your company throughput bonus times the firm's
share of its sector is under 3% none forms, and one that spends a year under 2%
ends, unless it holds a monopoly charter.

Competition matters more here than in vanilla. There, a second company in a
sector adds only its own bonuses. Here it also splits the sector: the levels it
owns count in the sector's total but not in the first firm's, so each firm owns
less of it and has less Market Power. Each may then fall short of the 50 a
cartel needs, or below the 45 at which one ends, and a cartel that either does
form is weaker, cuts less and keeps less back from your investment pool. A competitor
seeking Dominance or A Protected Market also presses a rival's cartel (Undercut
the Cartel, above).

You always know of a cartel: your country's modifiers show the cut on each
building type (such as Cartels in Arms Industries) and each cartel's rents under
its company's name (such as Friedrich Krupp Cartel Rents), and the firm's row,
its page and the ledger show the cartel and its part. What a cartel your law forbids can lack
is proof. The antitrust law decides:

| Antitrust law | A cartel |
|---|---|
| Guilds and Chartered Monopolies | Legal |
| Freedom of Contract | Legal |
| Antitrust Enforcement | Illegal, and formed unproven |
| Regulated Utilities | Illegal, and formed unproven |
| Dirigiste Policy | Legal and proven for a National Champion, illegal and unproven for the rest |
| Command/Cooperative Economy | None; Command Economy and Cooperative Ownership end them too |

An unproven cartel reads "Unproven" on its card and at the head of its firm's
page. Until proof is found you can't sue it or levy its rents, and Bring Suits
passes it by. Each year proof may turn up, at a chance of about 10% that
Protected Speech, Law Enforcement, Home Affairs and Ministry of Intelligence and
Security funding and independent courts raise, Outlawed Dissent, Censorship,
Moderate Data Privacy and Strong Privacy Rights lower, an Inquiry raises by 30
points, and firms that buy its good raise by paying for it.

When it does, the ledger says so, and the firm loses 15 Standing and each of its
foundations 20 strength. A cartel your law allows is proven, and stays proven
when a new law makes it illegal. Under Dirigiste Policy, naming a firm a
National Champion makes its cartel legal and proves it.

A cartel firm under a law with a regulator to capture (Antitrust Enforcement,
Regulated Utilities, Dirigiste Policy) captures the regulator for 5
Connections, then buys and keeps its strength with Connections. The captured
regulator cuts the chance of finding proof against the cartel by its strength in
percent; it is secret, and is exposed much the same way, more often under
Freedom of Information (5 points) and Open Government (10), and for the
leader of a bloc with Rule of Experts III to V (2 to 5), less often under
State Secrets (10). While you enact a law that would
outlaw its cartel, the firm spends 20 Connections a year to give the enactment
a setback, never the setback that would make it fail.

A firm with Standing under 60 (as high as 80 for an executive with a
reforming, humanitarian or religious bent, as low as 40 for a market-liberal or
authoritarian one) and Funds to spare endows a foundation in its seat, or in
the next state if another firm's foundation is there. The state gets education access and lower mortality, up to +10% and
−5% at strength 100, and the firm gains 2 Standing a year up to the
foundation's strength. Unpaid, the foundation decays 5 a year, as it does once
its firm is gone. Each holding you know of shows as an icon on the firm's row,
whose hover gives its strength and what it does, and as a card on the firm's
page.

### Petitions and the state's actions

A firm's largest moves are petitions to you: it asks in the open, a notification
announces it, its row on the tab carries a mark, and a yellow alert sits on the
top bar until the petition is answered. The petition box, under the tab's
overview and on the firm's page, says who asks for what, the months left and
what the firm's posture will answer if you leave it. You answer Grant, Not Now
or No: at any time before its deadline with the box's buttons, which settle it
at once, or in the event that comes six months after the petition.

If you let the event lapse, the firm's posture answers for you, and the alert
turns red two months before the end while the firm still has the posture it
started with, since that answer is then one you never chose; setting any posture
on the firm's page turns it back to yellow.

Not Now is a delay: the matter stays open, and the firm may ask again in two
years. The first time you put a thing off costs nothing; each time after that
raises the petitioner's Grievance by 1, and from the third time you put off the
same law, every other firm and organization that backs it gains a point too. A
Grant or a No clears the count.

No settles the matter: the firm waits twenty years to ask again, its Grievance
rises, and it loses 10 Connections (forbidding a concession abroad costs 30, and
letting a failing firm fail costs none). A No to a law takes that law off the
table for twenty years for every firm and organization, unless it comes into
force some other way. The petitioner's Grievance rises by 2, every other
backer's by 1, and every firm and organization against the law gains 5 Favor;
the No's tooltip names each of them. Other laws, even of the same group, may
still be asked for.

Grievance fades by a twentieth of itself each year, so half of it is gone in
about fourteen years. One petition runs at a time, and none comes within a year
of the last.

| Petition | Who asks | Granted |
|---|---|---|
| A monopoly charter | A firm with a cartel, at strength 80 under Guilds and Chartered Monopolies, or at any strength while Favored | The company gets the monopoly on its main building type, which it keeps if the firm later moves to another type; its cartel is legal and no longer ends when its Market Power falls, and its Connections rise 15; the Petty Bourgeoisie lose 2 approval for five years. If its cartel has ended by then, or a law now bans cartels or forbids monopolies, nothing is granted or paid |
| A suit against a cartel | A firm seeking Cheaper Inputs with 30 Connections, whose input a proven cartel your antitrust law forbids makes | Your government sues the cartel's firm at once, at no cost in approval |
| A law or a tariff | A firm whose goal scores 50 or more, with 30 Connections; a law only once it would probably pass (see [Petitions for a law or a tariff](#petitions-for-a-law-or-a-tariff)) | A pledge: the tariff set at once and kept five years, or the law in force within five years |
| Relief | A failing firm with 5% of your building levels, or Favored (see [Relief for a failing firm](#relief-for-a-failing-firm)) | A tariff kept five years, or a relief line from the treasury |
| Investment rights | A firm seeking Cheaper Inputs or Dominance whose best site abroad has no legal basis (see [Concessions abroad](#concessions-abroad)) | A pledge to hold a legal basis in that host within three years: kept, the firm's Connections rise 10 and it opens its concession at once if it has the Funds; broken, it counts as a refusal; it lapses if the state changes hands. A journal entry tracks it. An AI government takes it up only where it can sign Investment Rights with the host itself, or with the overlord that grants a puppet's rights, which it then does: never with a player's country |
| Protection abroad | A firm seeking Security of Its Assets Abroad whose concession reaches Trouble 60 or faces expulsion (see [Pulled abroad](#pulled-abroad)) | Your Involvement in the region rises, and you pledge the firm a Corporate Concessions treaty from the host within five years, or on a frontier stake a claim to the land and take colonization rights over its people |

Your actions against a firm are buttons on its page, each on the card of the
holding it acts on (the Levy and the Charter on its Privileges and Liabilities
card) and the rest after the cards; a grayed one says what it
lacks, and each says on hover what it does and costs.

| Action | Needs | Does |
|---|---|---|
| Inquiry | Nothing open already | For a year, the chance its secret holdings are exposed, and proof against its cartel found, rises 30 points |
| Bring Suit | A proven cartel that your antitrust law forbids, not a National Champion's under National Champion Exemption | A year-long case. The court rules for you at 50%, more for a strong cartel and less for a weak one, 5 more for each level of your Ministry of Consumer Protection, less for the firm's Connections and a captured regulator, and more while you press the court. Won, the cartel is broken and can't re-form for ten years; lost, the firm can't be sued for ten years |
| Audit the Regulator | A law with a regulator; once a year | Usually finds and breaks a captured regulator; a miss still weakens it, unseen |
| Levy on Rents | A legal cartel | Each quarter the treasury takes half of a quarter's cartel rents from the firm's Funds, even once those Funds are full, until you lift it; Grievance +1 |
| Grant a Charter | Guilds and Chartered Monopolies, no law that forbids monopolies, and a cartel, while the firm has no charter petition of its own running | The charter above, unasked |
| Close the Press | A press, and Censorship or a suit you won against the firm in the last ten years | Closes the firm's press; it may found no other for five years. Free for a Restrained firm under Censorship |
| End the Relief Line | A relief line running | Ends it now, and the firm fails at half strength (see [Relief for a failing firm](#relief-for-a-failing-firm)); costs half |

Moving against a firm costs approval with its executive's interest group, up to
4 for five years, and radicals in its seat, both more the higher its Standing;
an Inquiry or an audit costs half. Censorship makes both 15% smaller, Outlawed
Dissent 25%, and leading a Rule of Experts bloc up to 15%. A firm with Standing
under 30 is unpopular enough that moving against it costs no approval and wins
loyalists in its seat, at most once in 12 months for each firm. So it pays to
act while a firm's Standing is low, or after an exposure has cut it.

#### Domestic investigation

Your intelligence service can keep standing Domestic Investigations on any of
your own firms, organizations or criminal networks: the Investigate button on an
actor's page, or Add an Investigation in the Covert tab, which lists every actor
of yours not yet under one. While one runs, that actor's chance of exposure is
higher (for a criminal network, its Exposure): 10 points at priority 1, times
1.65 at priority 2 and 2 at priority 3, scaled by your Intelligence Capacity
(half to one and a half times), by your agency's Tradecraft (a tenth more for
each tier), by its funding (a tenth more for each level above Operational, half
at Dormant) and by half your Covert Operation Efficiency.

An investigation adds to an Inquiry's and lasts until you call it off. It needs
the Covert Warfare journal entry, where every investigation shows under your
operations, and like an operation it fills one of your covert operation slots
for each level of its priority, so your slots limit how many you can run. If the
journal entry ends, every investigation is called off. An AI government with a
free slot keeps one investigation on its most dangerous armed or underground
organization, or on an organized criminal network.

Antitrust Enforcement and Laissez-Faire forbid monopolies: while either is in
force no firm petitions for a charter and you can't grant one. When one comes
into force while your firms hold charters, an event asks what becomes of all of
them at once. If the law applies to all, every charter ends now: the firm loses
its monopoly, and its cartel answers to your antitrust law like any other.

If existing charters stand, each lasts ten more years and earns you the Favor of
a charter granted unasked (once in ten years for each firm), but the Petty
Bourgeoisie lose 2 approval and you lose 5 legitimacy, each for five years. Let
the event lapse and the charters end. A charter you keep stands for good if you
leave every law that forbids monopolies before its ten years are out. An AI
government keeps its charters only when one of the chartered firms is Favored.

Standing Orders, on the tab, carry two of these out every month so you don't
have to, and a third sets your postures. Each costs what its button costs, each line it adds to the ledger says
it came by standing order, and the verdicts and exposures come as usual.

| Order | Settings | What it does |
|---|---|---|
| Bring Suits | Off, At 60%, At 75% | Sues every firm that isn't Favored and holds a proven cartel that your law forbids, once your chance in court reaches the setting. It skips a firm National Champion Exemption covers, one already in court and one still immune after winning. The suit starts at No Pressure; press the court yourself |
| Posture Doctrine | Settings opens its window: None, Hands Off, Trust-Busting, National Champions, Corporatist Bargain, Custom | Sets the posture of every firm that follows the orders, each month (below) |
| Oversight | Off, On | Keeps an inquiry open on every Restrained firm and organization, each at its own Inquiry's cost, and audits the regulator over each firm with a cartel whenever an audit can be made. Inquiry on those firms and organizations is closed meanwhile, since the order keeps one open |

Bring Suits at 75% sues only the cases you will very likely win; at 60% it
also sues the closer ones, and loses more of them. Oversight suits a country
that restrains many firms or organizations: each stays under inquiry, at an Inquiry's cost once a
year.

The Posture Doctrine sets your firms' postures by rule, for free. Under None
(the default) you set every posture yourself. Hands Off tolerates every firm.
Trust-Busting restrains every firm with a cartel or Market Power of 40 or more.
National Champions favors every firm with Market Power of 30 or more.
Corporatist Bargain favors firms whose executive's interest group is in
government and restrains those whose group is marginalized, much as an AI
government does.

Custom lets you tick those rules on and off and set both Market Power lines
yourself, in steps of 5; changing any rule switches the doctrine to Custom. A
restraining rule wins over a favoring one, and a firm no rule covers is
Tolerated. Paired with Oversight, Trust-Busting keeps every big firm under
inquiry.

Setting a firm's posture by hand on its page takes it out of the doctrine (its
page reads Posture by Hand) until you press Follow Orders there. The window's
**Let the doctrine answer petitions** switch, off by default, also hands the
doctrine the petitions of the firms it governs: when one falls due, it is
answered as an AI government would answer it, mostly by the posture the doctrine
gave the firm, with no event, and a notice and the ledger say what was decided
and why. You can still answer early from the petition box.

The orders are the rule, and each firm's or organization's page can make an
exception: under its posture, Follow Orders (the default) leaves it to the
orders, and Exempt takes it out of all three, so no order acts on it and you can
open an Inquiry into it by hand. A suit or an inquiry already under way runs its
course either way. The tab counts how many you have exempted.

While a suit runs, the cartel's card shows your chance in court and three
buttons: No Pressure, Pressure and Heavy Pressure. Pressure costs 100 authority
and Heavy Pressure 200 for as long as you keep it up, and what counts at the
verdict is the pressure kept up over the whole case: Heavy Pressure from the
start adds up to 40 to your chance, but held through the last month only a
twelfth of that. Each month counts at the lowest level you held through it, so a
rise counts from the next month; a level you choose the day you sue counts from
the start.

The more independent your courts, the less either side can sway them: at
Judicial Independence 100 neither the firm's Connections nor your pressure
counts, at 0 both count in full. Your Ministry of Consumer Protection counts
whatever your courts, and no court rules for you above 95%: a strong cartel
against a large ministry can be a sure case, where pressing adds nothing.

Some laws make a firm's Connections count for more in court, in every kind of
case: Neocameralism doubles them, Contracted Administration and Oligarchy add
half, Wealth Voting and Hereditary Bureaucrats a quarter (a regional variant of
one of these laws counts as that law), and together they never more than double.
The institution's and each law's tooltip shows its figure, and Bring Suit's
hover gives the chance and each term before you sue.

AI governments answer petitions by the firm's posture, moved by the price of the
cartel's good, their governing groups' stance on antitrust, the Standing of a
firm they would sue and, for investment rights, their rank against the country
that grants them, a power bloc they share and their relations with it; the
ledger line of each answer gives the reason in parentheses.

They also sue, levy, audit or inquire into a firm at Market Power 40 or more
while its good sells well above its base price, a Favored one only when its good
sells far higher, and never with the levy. A firm in a cartel they act on at
half those prices. They press their suits as hard as
their free authority allows, and not at all where the courts cannot be swayed or
the case is already sure. With the game rule on, a known cartel can also bring
Too Large to Break, the petition for National Champion Exemption, in good times
as in bad, naming the firm with the largest one.

### Favor

Favor is what your government has in hand with a firm, from 0 to 100. It starts
at 0. Its resting level is 20, raised by its Entrenchment up to 44 (see
[Privileges and liabilities](#privileges-and-liabilities)). A firm with a
privilege gains 5% of the gap each year while it holds less than that level; a
posture adds none. Favor at or below the resting level never fades. Above it, a
twentieth of the excess fades each year, but only once ten years have passed
since you last earned or spent Favor with the firm; any loss of Favor ends that
wait at once. So Favor you earn well ahead of a request is still there when you
need it.

An organization's Favor works the same way. A firm counts in your favor what it
wanted, done without its asking:

| What you did | Favor |
|---|---|
| A law it is for came into force | 15, or 30 if it is strongly for it |
| An import tariff moved its way (up on what it sells, down on what it buys) and held to its next turn | 5 |
| A legal basis abroad where it had a site in mind | 12 |
| A monopoly charter granted unasked | 15 |
| A suit against the cartel that sells it an input | 5 |
| A new export market: another country grants you trade privileges or a treaty port and imports what the firm sells, or agrees to set no tariffs on it | 12 |
| A technology it wanted researched, while it seeks A Technical Lead (one you were not researching when it named it) | 12 |
| Investment rights (or that country as your subject or in your power bloc) where it holds a concession on a weaker legal basis | 12 |

A law earns once per law group in ten years, a tariff once per good and a
charter or a suit once in ten years, so toggling a law or a tariff earns nothing
more. A market earns once per country and at most once in five years (one opened
within those years counts when they end, so a treaty can pay years after it was
signed, and one treaty pays every firm that exports a good the other country
imports). A technology earns at most once in three years, and investment rights
once per country, so a treaty signed again earns nothing more either.

Meeting a firm's own petition pays **twice** what the same thing earns unasked,
once the pledge is kept: 30 or 60 for a law when it comes into force, 10 for a
tariff held its five years, 40 for a rescue or a relief line that runs its
course and for Back abroad once the treaty is won (on a frontier, ten years with
the trading post still its own), 24 for investment rights when the basis stands;
a charter (30) and a suit (10) asked for pay at once. Each answer's tooltip says
what is at stake.

A refusal costs 10, a broken pledge 30 and each action against the firm (Bring
Suit, Levy on Rents, Close the Press, Send Troops, Break the Town) 5, never
below 0. Not Now changes nothing. A No to a law gives every actor against it 5.

#### Policies in force

Some of your government's choices outside the laws matter to private actors: the
twelve climate policies (see [Climate policies](15-climate.md#climate-policies))
and the three colonial programs (see [The three colonial
programs](12-decolonization.md#the-three-colonial-programs)), and your nuclear
posture (see [Private actors and the
bomb](14-nuclear.md#private-actors-and-the-bomb)). Each actor takes a side on
such a policy, from −2 to +2: an Environmental Movement organization supports
most of them and opposes Aerosol Injection, and fossil-fuel firms oppose the
Carbon Tax, Fossil-Fuel Divestment, Emission Standards and Fossil-Fuel Tariffs.
A colonial program counts a third of its side for each level it runs at.

Each year a policy is in force, each point of support earns the actor 0.25 Favor
while it is below its resting level, and each point of opposition adds 0.05
Grievance; at most 4 points of each count, so the whole set's Grievance weighs
no more than a Restrained posture's. Firms, organizations and regional blocs all
use the same rule.

The actor's page shows a **Policies** line whose tooltip lists each policy it
takes a side on, and each such policy's tooltip names the actors for and against
it. An AI government also weighs its actors' sides when it chooses climate
policy (see [How the AI adopts climate
policy](15-climate.md#how-the-ai-adopts-climate-policy)).

The **What Our Actors Want** section of the Private Actors tab, last in its
first column and shown only while an actor wants something, lists each firm that wants one of these now: the law it is for, the
legal basis it asks, the investment rights its concession lacks, the good it
exports and the technology it seeks. Each line's tooltip names the action and
what it pays, and a firm's Favors card shows the same lines. Each actor shows
its small icon beside its name, so firms, organizations and blocs tell apart.
Under the firms, the section lists each organization
pressing an aim other than defending its own, and each regional bloc pressing
an aim, with the aim and an arrow to its page, where its requests and the
state's actions answer it.

You spend Favor on the Favors card of a firm's page. A firm with the Favor
does what you ask; nothing is rolled. Each request's hover gives its price
term by term, and one more tenth for each point of the firm's Grievance. Under
Neocameralism every price but Mend Fences' is then halved, under Contracted Administration cut
by a quarter, and under both cut to a quarter: the laws that bring firms into
the state, and make their Connections count for more in court, make their
favors cheaper. No price is below 1 or above 100, the most Favor a firm can
hold:

| Request | What the firm does | Price |
|---|---|---|
| Ease the Cartel | For five years its cartel restricts no supply: its throughput cut is gone, though the cartel, its strength and its upkeep stand. Ends early, with no refund, if the cartel goes | 20 to 60 by the cartel's strength; more if its goal is Dominance or A Protected Market; under your antitrust law, plus half its base where the cartel is lawful (plus one and a half times its base with a charter; under Dirigiste Policy whatever posture you give the firm), less a quarter of its base where it is not |
| Stand Down | On the law being enacted, it stalls no more and puts no money against it | 10, or 20 if it is strongly against the law or the law threatens its cartel |
| Back This Law | Stands down, speeds the law now (unless a firm sped it this year) and puts a full spend of its campaign money behind it; grayed where none of the three would change anything | 15 for a law it is for, up to 60 for one it is strongly against or that threatens its cartel |
| Back the Groups in Government | Spends its own campaign money for your side: political strength for the largest group in government, or momentum for the governing party during an election campaign. None of it goes to the treasury. Once a year | 15, twice that while the largest group in government is hostile to business |
| Keep the Peace | Pays a year's welfare at its works now, then for five years breaks no strike, openly or in secret, and builds no harsh company town nor turns its town harsh; a harsh town it holds stands. Grayed under State-Controlled Unions or Factory Councils, where no firm breaks strikes | 15, plus half of that if its executive leans against paternalism, plus half where your Labor Associations law lets strikes be broken openly, less a quarter where only in secret or a court bars it |
| Invest Here | Asked from a state's own card, where Ask a Firm's Invest button lists your firms that could build there. For ten years the investors weigh its building types in that state as they would where it holds a concession. One state a firm at a time; ends early, with no refund, if the state leaves your country | 20, plus half of that where the state has none of its buildings or the resources they need, plus half under Laissez-Faire, less a quarter under Interventionism or Dirigiste Policy |
| Mend Fences | The firm lets go of a point of its Grievance, or of what is left below a point. Grayed for a firm with no Grievance. It rests on no money of the firm's, so it works under any economic system | 20 a point, more for an entrenched firm; your laws don't lower it |
| Share Your Research | For five years its research, its laboratory's included, goes into the technology you are researching before any of its own choosing. Grayed for a firm that does no research, or whose research already goes to yours first (every firm under State Intellectual Property) | 15, plus half of that while its goal is A Technical Lead, plus half under Strict IP Protection |
| Drop the Petition | The firm withdraws the petition it has before you. It goes unanswered with no ruling against the firm: no Grievance, and no wait beyond the usual year before any firm may petition again | 10, twice that for a petition for relief |
| Withdraw from a Concession | Asked from the Withdraw button under one of its concessions on the firm's page. The firm gives that concession up as a firm that complies with a Forbid does, and the Involvement it built there is taken back, but no Grievance comes of it | 15, plus up to that again by the concession's strength (a full concession doubles it) |
| A company town, a foundation or a laboratory on request | Asked from a state's own card, where Ask a Firm lists your firms for each kind. The firm founds the holding there and pays the cost from its own Funds; a town is always mild, and a new one comes with a year's welfare for its workers there. A town needs some of the firm's buildings in the state, and a state holds one town and one foundation. A firm that already keeps one of that kind founds another beside it. A firm can be asked for each kind once a year | 10 for a town or a foundation, 12 for a laboratory. Each of these adds a share of that base: 50% if the firm would not found one now on its own; up to 100% the fewer of its buildings the state has against the state of its works (for a foundation, the smaller of that and how far the state's literacy is above your least literate state without one; for a laboratory, half of it); 50% outside an incorporated state; 50% for each one of that kind the firm keeps at or above the number its size allows |
| A concession on request | Asked from a foreign state's card, where your country holds a legal basis for the firm (investment rights, a subject, your power bloc, the open world, a frontier, or a Corporate Concessions article). The firm opens a concession there and pays the opening cost | 15. Each of these adds a share of that base: 50% if it would not open one now on its own; up to 100% the poorer the site against the best its own search has found; 50% where the state has none of the buildings it looks for; 50% for each concession on a legal basis at or over its size's limit |

The money in Back This Law and Back the Groups in Government follows your
Electoral Finance law, as a firm's own campaign money does: the part that would
go in secret (past its yearly room under Donation Limits, all of it under
Publicly Funded Elections) adds up to its base again. A cautious firm gives only
the open part, so the button grays where nothing can go openly, and Back This
Law then does all but the money. If secret money you asked for is ever exposed,
the scandal is yours too: your legitimacy falls by 5 for five years, or 10 if
you asked under Publicly Funded Elections, one scandal at a time; the hover
warns of this beforehand.

Under Command Economy or Cooperative Ownership your firms keep no money of their
own, so Ease the Cartel, Back the Groups in Government, Keep the Peace, Invest
Here, Share Your Research and the holdings on request are grayed (and a term of
Keep the Peace or Invest Here in force ends); Stand Down and Back This Law's
stand-down and speed still work.

An AI government asks at most once a quarter: it backs a law with the largest
firm against it, eases a cartel whose good sells a fifth over its base price, or
backs its groups in a campaign, and asks for no secret money while its
legitimacy is below 50. Rarely, a year after its last request, it asks the firm
with the most Favor (45 or more) to invest in its capital; and before it sends
troops to a state in turmoil it asks the largest employer there to keep the
peace. With no request for a year, it may also ask a firm for a foundation in
its least literate state, below 40% literacy, or for a mild company town in its
state with the most turmoil.

### Privatizing to a firm

On one of your firms' pages, Privatize, under the requests, opens a window
listing each building of the firm's types where your government owns levels,
with how many. Pick one or more (click again to leave one out, or Choose All),
choose the terms and how many levels to hand over in all (as many as your
government owns there, and no more than the firm can pay for; Shift+Click on the
plus or minus changes it by 10, Alt+Click by 100, and Ctrl+Click goes to the
most or to one), and the window shows what the firm pays, what reaches your
treasury and the Favor it earns before you confirm.

The levels fill the chosen buildings in list order, and each row shows its
share. A building is grayed, with the reason on hover, while it has levels
queued for construction, or when the government or private owners hold more than
5,000 of its levels. The window remembers your last terms:

| Terms | The firm pays | Favor |
|---|---|---|
| Sell | vanilla's privatization price, £250 for each construction point of a level, into your treasury (past its gold reserve limit, into your investment pool) | none |
| Discount | half of it | for the half it doesn't pay |
| Grant | nothing | for the whole price |

Favor measures the gift against the firm's Funds cap: a gift worth the whole cap
earns 30 Favor. The price stays the same all game while firms' earnings grow, so
a level buys less Favor from a large firm than a small one, and less late in the
game. There is no cap beyond Favor's own maximum.

The firm pays from its Funds above a year's upkeep, so a firm short of Funds
takes fewer levels. The building
keeps its workers, production methods and cash reserves, and any levels the
firm or other owners already held. Queued levels block a building because they
would be finished as the government's. Under Cooperative Ownership nothing can be privatized. Each
transfer goes in the ledger, and the firm's spending on it shows as Buildings
on its page.

To choose which firm should get the levels, open Markets at the top of the
Private Actors window's list. It shows a card for each building type your firms
may run and your country holds levels of: how many levels there are, how many
your government owns, and the type's Cartel Control with the throughput cut it
causes. Under it, each firm that may run the type shows its share of the type's
levels, its Market Power on the type, its overall Market Power (red once it has
reached the figure where it may form a cartel) and its cartel's strength. The
firms are listed safest first: no cartel and the least Market Power. Grant on a
firm's line opens the privatize window for that firm, showing only that building
type.

### Build Works

A firm seeking Dominance, Cheaper Inputs or Security Abroad, or a large firm
with its holdings built up, may build a level of one of its own building types
that it will own, one your country has the technology for, and abroad one the
host has the technology for too. Dominance looks at home and in its concessions'
states, the other two only where it holds a concession, and a large firm at
both. It pays 10% of the cost from its Funds above a year's upkeep (15% while
Restrained) and takes the rest from your investment pool, never more than half
of the pool.

The works run 6 to 24 months, by the building's size, and one state takes one
firm's works at a time. Under Free Market Construction the firm's headquarters
buys the construction while they run, and its Works Investment output pays that
back. The level is placed when the works end, if the state can still take it. If
it can't, or the state changes hands, the works stop and the money not yet spent
goes back.

A firm's page shows its works under way, and the Investment Reduction line on
the tab's overview gives, on hover, what your pool spent through them over the
last year. A firm builds again after two years, or one for a firm with room for
three or more concessions.

### Politics at home

Firms take sides on the laws their sectors weigh. A firm with a cartel you know
of is against any law that would outlaw it, and a firm with a monopoly charter
is against a law that forbids monopolies (Antitrust Enforcement, Laissez-Faire),
whatever its size. The charter keeps its cartel legal under any law that doesn't
ban cartels outright. While you enact one of them, the Politics section of the
tab names the law and what the firms for and against it have put in, with the
three that have put in most on each side.

A law's tooltip counts your firms for and against it and names the three with
the most Market Power on each side. Once the sides of the law you are enacting
open, soon after the enactment starts, its tooltip gives what each side has put
in instead, naming the three that have put in most, or the three with the most
Market Power on a side where no firm has paid yet. The tooltip of the Enact
button gives the same two counts and the firm with the most Market Power on each
side. The tooltip of your trade policy in force names no firms: firms weigh a
trade policy as a change from the one in force, so a firm it burdens shows on
the policies it would rather have.

A firm whose goal is A Friendly Law puts money behind its side every year, and
others only when the law weighs heavily on their sector, at half as much. When
the enactment ends, every firm that paid for the winning side gains 5
Connections and every firm on the losing side loses 5.

A firm can also spend 20 Connections on the law itself, once a year: a setback
for a law it opposes, or ten points of progress toward the next checkpoint for
one it wants. All your firms together give a law at most one setback and one
push a year. Coal and oil firms oppose the Fossil Expansion Moratorium and the
Managed Fossil Phaseout this way.

A firm's money is campaign money. It splits it three ways: the side that stands
best on its law, its owners' interest group and its executive's own group. Half
goes to the law's side while its goal is A Friendly Law and to its owners' group
under any other goal, and a quarter to each of the others. Its owners' group is
the one the owners of its headquarters usually favor: the Landowners where
aristocrats outnumber capitalists there, otherwise the Industrialists. Two parts
that fall to one group both go to it; a part with no group (no side stands for
its law, or it has none at stake) goes to the others; when it backs the
government, the government's side takes it all.

Hover over a group in the Politics section to see which firms give it patronage,
how much of it each gave, and why:

| When | The money buys |
|---|---|
| During an election campaign | Momentum for the parties of those groups: the party whose interest groups stand best on the firm's law, and its owners' and its executive's groups' parties. You get one notification a campaign when the firms together have bought one party more than a medium election event would |
| At other times, from a firm campaigning for a law (see [Petitions for a law or a tariff](#petitions-for-a-law-or-a-tariff)) | Support for the political movement with most support that stands for the law, or against the one that stands against it: up to 25% more pull on pops in every state for it, or 10% less against it (no firm funds an insurrectionary movement, and none funds or works against a cultural or religious movement), fading over about three years once the money stops, with money for and against a movement canceling out. It shows as Money from Firms in your country's modifiers. With no such movement, patronage |
| At any other time, or without elections | Patronage: political strength for those interest groups, up to +20%, fading over about three years once the money stops. It shows as Patronage from Firms in your country's modifiers |

If the party it gave its largest part is in government after the election, or
the group it gave its largest part of patronage enters government, the firm
gains 10 Connections; if not, it loses 5. Your Electoral Finance law decides
how much may be given in the open:

| Electoral Finance law | Campaign money |
|---|---|
| No Campaign Finance Laws | Patronage only, open and unlimited |
| Unregulated Donations | Open and unlimited |
| Donation Limits | Open up to 1% of your investment pool's yearly income a firm a year; a bold executive gives the rest in secret |
| Publicly Funded Elections | Only in secret, by a bold executive, and at half effect |

Secret money shows in the Politics section as a sum with the author unknown,
and in no firm's figures until it is exposed. It may be exposed each year, as proof
against a cartel may be found, and more likely during an Inquiry; exposed, the firm loses
10 Standing (15, and 10 Connections, under Publicly Funded Elections), and the
patronage it bought is taken back.

A firm with a secret to hide or a law at stake, and a year's Funds to spare, may
found a press, at strength 5. At 100, the chance that its own secrets are
exposed falls 30 points, that of the firms on the other side of its law, and of
finding proof against a cartel that sells it its inputs, rises 30, its campaign
money goes a quarter further, and an exposure costs it half the Standing; two
presses on opposite sides cancel out.

When one of its secrets is exposed anyway, the press loses 30 strength. Your
speech law decides what you can do about it: Outlawed Dissent closes every
press, Censorship lets you close one with Close the Press, and under Right of
Assembly or Protected Speech you can close one only after winning a suit against
the firm.

### Petitions for a law or a tariff

A firm whose goal scores 50 or more and that holds 30 Connections may petition
you for what would serve that goal:

| Goal | It asks for |
|---|---|
| Cheaper Inputs | An import tariff one level lower on an input your market imports, or Antitrust Enforcement when a cartel your antitrust law allows sells it an input and someone in your government backs the law |
| A Protected Market | An import tariff one level higher on its output while your market imports it, under a trade policy that collects tariffs |
| A Friendly Law | The law you could enact that it favors most, weighed by its chance: how much it favors the law times the law's chance to advance if you enacted it now. Laws that weigh within about a tenth of each other are drawn at its turn, the closer the more evenly. A trade policy counts: Free Trade for a firm whose market exports its output or imports its inputs, Protectionism for one whose output your market imports, and under Isolationism or its variants any of Free Trade, Mercantilism and Protectionism for an exporter. No firm asks for Isolationism or its variants, or for any trade policy while forced market opening holds. While a law is being enacted, a firm asks only for one it favors more |
| Labor Peace | The labor law you could enact that it favors most, weighed by its chance in the same way, leaving out any that a political movement with 5% support or more opposes. While a law is being enacted, a firm asks only for one it favors more |

A firm never names a law whose chance to advance reads 5% or less: a law nobody
in your government backs reads only what spare authority (at most 5%) and any
modifier to every law's chance add. It asks instead for another law it favors
that has backing, or for none until one does. It keeps to a law it already
campaigns or petitions for, or that you pledged to enact, while that law has
some backing, unless another weighs a quarter more.

A firm asks for a law only once it would probably pass: an enactment begun now
would have a 25% chance or more to advance at each checkpoint, at least 10
points more than its chance to stall, and no political movement that opposes it
has 10% support and 25% activism, or is insurrectionary, since enacting a law
such a movement opposes drives its activism up.

Your country also hears only one petition for a law every five years, whichever
firm asks and however you answer; a petition that lapses does not count. Neither
holds a tariff. Until then the firm campaigns for the law: its page shows
"Campaigning for" the law with its chances to advance and to stall and what
holds it, and its campaign money goes to the law (see the campaign money table
above). While you enact its law, or another law it favors as much, the campaign
waits on the enactment.

Once private ownership has ended, under Command Economy or Cooperative
Ownership, firms spend no money on politics, and none campaigns or petitions for
an economic system or a labor law.

Under the Tax Code's customs option your tariffs are legislated, so no firm
asks for one. While the petition runs, the other firms that stand to gain or
lose spend Connections on it, once each: 5 or 10, by how much it weighs on
them. Makers of a good stand against a lower tariff on it and buyers against a
higher one; for a law, the firms its sector favors or burdens; for a trade
policy, the firms by what your market imports and exports of what they make
and buy. The Politics
section shows the petition, each side's total and the three firms that put in
most, and the event names them.

Taking it up is a pledge. A tariff is set at once and must stay there for five
years, unless you have already moved it as far as the firm asked, when nothing
is set or pledged; a law must be in force within five years, and while you enact
it the firm speeds it once a year at no cost. Another law you bring in instead
keeps the pledge too, if the firm likes it at least as much. An enactment of the
pledged law still under way at the deadline is waited for: the pledge is kept if
it passes and broken if it fails. An organization's pledge follows the same
rules. At the next election campaign the firm puts
money behind your governing party.

Each pledge, for a law, investment rights or protection abroad, gets its own
journal entry, which names the firm, what you promised and the month the pledge
falls due; its Announce Delay button moves the deadline three years later, once,
and halves what the pledge earns when kept. The firm's page also shows the
pledge and its deadline, and a notification reminds you six months before a
law's deadline.

A pledge broken (the law not in force in time, the tariff moved back, or a trade
policy under which a raised tariff no longer collects) counts as a No. A No
costs the firm 10 Connections and a point of Grievance, every firm on the other
side gains 5 Connections, and the law is barred for twenty years as above. Not
Now costs nothing the first time, and the firm may ask again in two years.

AI governments answer by the firm's posture, moved by their governing groups'
stance on the law or on free trade and by the Connections each side spent. An AI
government takes up a law only when its governing groups favor it, and says Not
Now otherwise, whatever the firm's posture. Once it has put the same thing off
twice, an AI government says No instead. Nor does it take up a law it would
never enact as things stand, such as Mercantilism while it holds Protectionism
or Free Trade. It keeps the pledge only if it chooses to enact that law within
the five years; nothing makes it.

### Technology

A firm whose goal is A Technical Lead pays for research once a year: half a
year's Funds buys up to 5% of a technology's cost in progress, which your
country keeps, and a firm short of that buys half as much at half the price.
The research goes to the technology you are researching if it is one the firm's
buildings use; otherwise to the earliest of its own that you can research, so a
firm may push a technology you did not choose. Under State Intellectual
Property every firm puts it into your current research whatever it is. The ledger names the technology and the progress.

With Funds to spare such a firm founds a laboratory in its seat, at strength 5,
which a Ministry of Science lets grow stronger (see [Holdings and their
strength](#holdings-and-their-strength)). At strength 100, in proportion below
that, the firm's research counts double and its building types' throughput
across your country rises 5%, shown as a modifier under its name, such as
Siemens & Halske Laboratory.

A firm keeps its laboratory working whatever its goal: in any year it doesn't
seek A Technical Lead, it funds a quarter of a grant, which the laboratory's
upkeep pays for, with the firm's Funds making up any shortfall. A laboratory
whose firm has none of its own technologies left to research works on your
current research. The laboratory's card says what the firm last funded, and the
tab's overview totals what your firms funded over the last year. Both also give
it as a share of a year of your innovation at today's rate.

Your Intellectual Property law shapes the edge:

| Intellectual Property law | For firms |
|---|---|
| Minimal IP Protection | No throughput edge; A Technical Lead weighed at half |
| Traditional IP Protection | As above |
| Strict IP Protection | The throughput edge is doubled, and a firm with a laboratory at 80 may form a cartel at Market Power 40, not 50 |
| Creative Commons | As above: it opens copyright and leaves patents alone |
| Open Source Innovation | No throughput edge; research counts a quarter more |
| State Intellectual Property | Research always goes to your current research; A Technical Lead weighed at half |

Studios and publishers care about copyright rather than patents. Art
academies and media headquarters produce 10% more under Strict IP Protection
and 5% more under Traditional IP Protection, 5% less under Creative Commons
and 10% less under Minimal IP Protection. A firm that owns either, such as
Disney or Universal, backs Strict IP Protection and opposes Creative Commons
and Minimal IP Protection whether or not it has a laboratory. Open Source
Innovation leaves copyright alone, so it is neutral there.

A firm with a bold executive steals instead when another country holds a
technology on its list that you lack and has a firm of the same kind there. The
theft costs a fifth of a year's Funds and gives 2.5% of the technology's cost.
The victim's counterintelligence catches it at a chance of 5% to 60%: higher the
greater its intelligence capacity, and higher still under Strict IP Protection,
lower under Minimal IP Protection. A theft that isn't caught shows in both
countries' ledgers with the author unknown. A caught one names the firm in
both, costs it 15 Standing, lowers relations between the two countries by 5,
and takes 10 strength from the victim's laboratory in that sector. Your own
firms can be robbed the same way.

### The workforce

A firm seeking Labor Peace answers its workers in one of two ways each year.
An executive with a reforming, humanitarian or religious bent, or none, pays for
their welfare; a market-liberal or authoritarian one breaks their strikes where
your law allows, and so does any firm that can't afford welfare.

| | Welfare | Strikebreaking |
|---|---|---|
| Costs the firm | 40% of a year's Funds | 20% of a year's Funds, half that where it is legal; 5 Standing |
| At its seat | Loyalists | For a year, its workers' movements radicalize a quarter fewer of them |
| For the firm | 2 Standing | A 10% chance of bloodshed |
| Builds | A mild company town | A harsh company town |

Your Labor Associations law decides what strikebreaking is:

| Labor Associations law | Strikebreaking |
|---|---|
| Guild System, Combination Acts, Anti-Strike Laws | Legal and open, at half cost |
| Right to Associate | Illegal, so done in secret: "author unknown" until it is exposed, and its harsh town comes only then. Exposed, it costs 10 more Standing, and half the time the courts take the firm to court for a year, a case you win at 50%, less for its Connections, 5 more for each level of a Pro-Labor Ministry of Labor and 5 less for each level of a Pro-Capital one; if you win, it may break no strike for ten years |
| Sectoral Bargaining | As under Right to Associate, and Labor Peace weighs three quarters |
| State-Controlled Unions | Not done, and Labor Peace weighs half |
| Factory Councils | Not done, and no harsh town can stand |
| Any law with the Worker Board Seats amendment | Not done |

Bloodshed radicalizes the seat, costs the firm 20 Standing and 20 of its
foundation's strength, halves a harsh town and exposes a secret strikebreaking.
You get a notification. If you favor the firm, the Trade Unions blame you too.

A company town sits in the firm's seat, or in another state where it works when a
town already stands there; a state holds one town. It starts at
strength 10, and each welfare or broken strike adds 5. At
strength 100, in proportion below:

- A mild town gives a quarter fewer radicals and loyalists from changes in its
  workers' standard of living, 10% more migration pull, and the firm a
  Connection a year.
- A harsh town raises the firm's building types' throughput in that state by 10%
  and gives it a Connection a year. Its workers grow angrier each year it
  stands, which raises the firm's Labor Peace. Under Worker Protections, Right
  to Associate or Sectoral Bargaining it is held to strength 40.

Five years of welfare turn a harsh town mild, and one broken strike turns a mild
town harsh. Each shows under its company's name in the state's modifiers.

A firm's page holds three more actions for its workers, Break the Town on the
company town's card:

| Action | Needs | Does |
|---|---|---|
| Send Troops | Labor Peace at 20 or more, and a law that allows strikebreaking | Breaks the strike at the firm's seat for a year, at no Standing and no risk of bloodshed for the firm. The Trade Unions lose 3 approval and the Industrialists gain 3, for five years, and the seat gains radicals |
| Arbitrate | Labor Peace at 20 or more | The firm pays a year of welfare at its next quarter, and its Labor Peace scores 0 for two years. The year grows one of its towns, or founds its first at its seat where no town stands, never a further one. It loses 5 Connections, none if Favored |
| Break the Town | A harsh company town | Ends the town; costs as Bring Suit does, by the firm's Standing |

AI governments take one of these where a firm's seat is in turmoil: they send
troops while the Industrialists govern without the Trade Unions, break a harsh
town while the Trade Unions govern, and otherwise arbitrate. A firm seeking
Labor Peace also petitions you for the labor law that would favor it most, as
any firm petitions for a law (see [Petitions for a law or a
tariff](#petitions-for-a-law-or-a-tariff)). After five years seeking Labor
Peace, a firm in an automated sector backs Unrestricted Automation twice as
hard.

Where your Strike journal entry runs, each strike a firm breaks brings the
general strike 3 months closer, and each year of welfare puts it 3 months off.
Firms never start a strike of their own. Your country's Union does, once it is
Militant, and a firm's strikebreaking, bloodshed and welfare each sway the Union
(see [Organizations and
militancy](07-social-movements.md#organizations-and-militancy)).

### Relief for a failing firm

A firm whose goal is Survival retrenches: it stops paying for what it can live
without, in a fixed order, one a quarter: its press, its foundations, its
laboratories (the weakest of a kind first), its weakest concession. Each decays while unpaid, the ledger says so, and its page shows
how far it has cut. It founds nothing new meanwhile but an offshore subsidiary,
which it never cuts. Once Survival is no longer
its goal it pays again, and buys strength for what is left.

A failing firm that matters (5% of your building levels, or Favored) and has
scored Survival 80 or more at two turns running petitions you for relief. It
asks for a tariff on what it makes, one level up, where your market imports it
and you set your own tariffs (not under the Tax Code's customs option), and for
a relief line from your treasury otherwise. In a slump the failing firms' petitions come before any
other, the largest first.

| Answer | Then |
|---|---|
| Rescue | The tariff is set and kept five years, as a granted tariff petition's is, or the relief line runs five years. The firm gains 10 Connections and loses a point of Grievance, and every firm of yours is bolder for ten years: you have shown you pay |
| Not Now | Nothing at first; it goes on cutting, and asks again in two years at the earliest. Putting it off again raises its Grievance |
| Let it fail | Its holdings, concessions included, lose half their strength at once, radicals rise in its seat as it lays off, its Grievance rises by 1, it may not ask again for ten years, and every firm of yours is less bold for ten years |

A relief line costs you each year a share of GDP a fifth of the firm's share of
your building levels, never more than 0.5% of GDP a year. It is a weekly
expense, shown in the Budget panel's Breakdown under Energy and Industry
Programs with the firm's name, such as Krupp Relief Line, and it starts at the
next quarter. What you pay reaches the firm's Funds, the firm stops retrenching,
and while the line runs its building types in its seat get 10% more throughput
(Krupp Relief Works on that state) and an AI country never drops the company for
failing. In a banking panic the first two years are paid at once.

The line ends after five years, or as soon as Survival is no longer the firm's
goal, and the rest is never paid. End the Relief Line on the firm's page stops
it sooner, which lets the firm fail at half strength: its holdings keep three
quarters of their strength, its Grievance rises by 1, it may not ask again for
five years, and your firms grow less bold by half as much as at a Let it fail.
It costs you as the other state actions do, at half.

When you rescue a firm with a cartel, or a captured regulator you know of, you
may name one term first: dissolve the cartel, or release the regulator. A firm
with Boldness 55 or more turns it down, and the rescue falls through as if you
had stood aside. The event shows its Boldness. Rescue and Let it fail move
every firm's Boldness, so a country that rescues often finds its firms readier
to refuse terms and to take secret moves.

AI governments rescue the larger firms and those of a solvent treasury, and let
a firm fail when deep in debt or when the firm's executive's interest group is
marginalized; the ledger gives the reason. A firm rescued twice is also a cause
for Too Large to Break, and a coal or oil firm under Managed Fossil Phaseout
weighs Survival up, so a rescue is how its owners can be paid.

### Concessions abroad

A firm seeking Cheaper Inputs or Dominance with Funds to spare opens a
concession in another country, without asking you: in a state that makes its
input or works its own trade, in a region where you have an interest, a state
on your border or a state with one of its regional headquarters, or anywhere
among a decentralized nation's people. It needs a legal basis your country
holds in the host:

- the host is your subject;
- the host, or the overlord of a host that is its subject, has granted you
  Investment Rights;
- your power bloc has Foreign Investment at tier III or higher, and the host is
  a member of lower rank than you;
- the host, or the overlord of a host that is its subject, has granted you a
  Corporate Concessions article naming the firm;
- you have researched Globalization, and the host is not closed to you;
- on a frontier, you have a colonial affairs law and an interest in the region,
  which allows a trading post.

The first three also let your investors own property there. Corporate
Concessions licenses that one firm and nothing more, for 10 of your influence
(see [Diplomacy](09-diplomacy.md#treaty-articles-by-purpose)), and protects its
concessions in the host: the host can't expel them, and a rival takes half as
much strength from them and never drives them out. A concession in your own
subject is protected the same way. A host under Isolationism, the Canton System,
Sakoku, Command Economy or Cooperative Ownership, or in an embargo with you
either way, takes no new concession of yours, and Globalization gives none
there; a concession on another basis stays.

The firm prefers a state with its own regional headquarters, then one where your
investors own its kinds of building. It costs a year of the firm's accrual,
doubled for each of: no interest of yours in the region, a host that ranks as
high as you or higher, and a host on poor terms with you; halved for an
unrecognized host and for your subject or a partner in your power bloc. A state
holds at most two concessions.

How many concessions a firm may hold depends on its size: one for each 0.1% of
the world's GDP that its yearly profit makes up, rounded up, and at least two.
At the start of 1836 the East India Company may hold three or four and every
other firm two; a firm whose profit is 6% of the world's GDP may hold 60. A firm
that may hold more than two looks for a site every year instead of every two
years. A firm whose profit falls keeps the concessions it has but opens no more
until it is under its limit again; it may still ask for investment rights to
restore one whose legal basis has ended. The concessions card on the firm's page
shows how many it holds of its limit.

A firm that may hold three or more, whose holdings at home are all at their
ceilings, branches out on its own whatever its goal: it founds a laboratory,
then a foundation, then, where its executive would not break strikes, a mild
company town at its seat, each when it has the money for it, and it opens
concessions in states with its own kind of building. Once it holds a kind, it
founds the next of that kind as its own rule does, two building at once.

A concession starts at strength 10, and its firm buys its strength after its
holdings at home, a point costing a third less where you hold investment rights
in the host. For each quarter whose upkeep its firm pays, the host pays the firm
a subsidy: 75% of that upkeep, rising to 150% where your investors own four
levels of the firm's building types in the state under one of the first three
bases. A concession whose subsidy covers its upkeep shows Pays for Itself: it
needs none of its firm's Funds, and retrenchment never cuts it.

The host's budget shows what it pays as one line, Concession Subsidies, under
Energy and Industry Programs in the Budget Breakdown, and its Abroad section
gives each concession's cost a week. A trading post earns its firm Frontier
Trade instead, new money worth half its upkeep. An unpaid quarter earns nothing
and costs the host nothing.

At full strength a concession also:

- in a country, raises the construction efficiency of the firm's kinds of
  building in that state by 20%, whoever builds them (Krupp Concession, say, on
  the state); investors favor building them there too, and an arts or
  entertainment firm's concession draws nothing;
- on a frontier, speeds a colony you grow in the same state region by 25%
  (Krupp Trading Post on your colony's state);
- adds to your Involvement in its strategic region each quarter, so a firm can
  give you an interest there, and with it a tier's plays and claims, that you
  never sought.

If its basis ends, as when your subject breaks free or the treaty is canceled,
both ledgers say so and you are told. The concession then shows No Basis: it is
owed no subsidy, draws nothing, adds no Involvement, speeds no colony, pays no
upkeep, buys no strength, loses 5 a year and has 30 more Trouble, until a basis
stands again.

Its firm may still open a concession elsewhere, and it asks first to restore the
one it holds: a firm whose concession has lost its basis, or whose best site has
none, may petition you for investment rights in that host (see [Petitions and
the state's actions](#petitions-and-the-states-actions)), and the host sees it
coming on an "A Move Abroad" alert. A subject that cannot sign treaties itself,
such as a puppet, has its rights granted by its overlord, whose grant covers it,
so the petition asks the overlord.

A firm asks first where the rights are within reach: a country below your rank,
sheltered by no other power bloc or great power, whose capital's region holds
your interest. It asks a great power or a sheltered major power only when its
goal scores 80 or more, or to restore a concession it holds. The petition box
gives the reach in a word and, on hover, who grants and the ways to meet the
petition.

Two concessions of different countries in one state or state region are rivals.
The stronger, by what it has spent there, its standing with the host and its
country's interest in the region, takes 5 strength a quarter from the weaker
until it is driven out, and relations between the two countries fall a little
each year it lasts. A rival also counts toward Dominance.

Each concession has Trouble, 0 to 100, from unrest in its state, a host law
against foreign property (Command Economy, Cooperative Ownership, a closed trade
policy), a host on poor terms with its country, a rival, a host firm protecting
its own market, native resistance on a frontier, and a minority's National
organization in its homeland once Militant, more for a year after it boycotts or
sabotages the concession (see [The National
organization](07-social-movements.md#the-national-organization)). UN sanctions
on the host add 20 while they last, or 10 for the voluntary measures a veto
leaves.

Above 50 it wears the concession down. A firm whose concessions are in trouble
takes Security of Its Assets Abroad as its goal and answers: a forceful
executive hires armed men, who may cause an incident that gives your country
infamy with the host as its victim; others bribe officials, in secret, until the
host's counterintelligence exposes it and costs the firm its standing in both
countries.

A host may declare it will expel a concession, six months in the open; your
firm's country is told, and the expulsion costs the host 20 relations with you.
For a foreign concession in your states, Expel in the tab's Abroad section, or
on the state's Private Actors card, does the same for you: after six months you
decide whether to carry it out.

The Abroad section lists the foreign concessions in your country and your firms'
concessions abroad by host, with each one's strength, Trouble and the country
whose flag it is under, and under it its basis and subsidy, and counts the
bribes taken in your country with their author unknown.

The Map Room's Concessions map shows the same: your firms' concessions, foreign
ones in your states, other countries', and at home your firms' seats, company
towns, laboratories and foundations, and your organizations' locals. The
stronger a state's strongest concession, the deeper its color. For one firm's
holdings, click the map button right of its name on its page: the Map Room opens
on Firm Holdings, which shows that firm's headquarters, seat, concessions,
laboratories, company towns, foundations and regional headquarters.

A newly independent country that nationalizes foreign property ends or
troubles the concessions in it, and a retrenching firm stops paying for its
weakest concession last.

### Pulled abroad

A firm whose concession reaches Trouble 60, or whose host declares it will
expel it, petitions you for protection, six months in the open like any
petition. A firm whose executive's interest group is in your government, or
whom you favor, goes ahead of others asking that month. Its host sees an "A
Move Abroad" alert for the six months, and the host's Abroad section says the
petition is coming, beside its Expel button. Any other country with an interest
in the region that is allied with or a rival of you or the host is told in a
notification.

| Answer | You | The firm |
|---|---|---|
| Back | Your Involvement in the region rises by 1,500 at once. In a country, which needs Corporate Charters, you guarantee the concession: its Trouble falls by 30 while your pledge holds, your relations with the host fall by 20, and you pledge the firm a Corporate Concessions treaty within five years (see below). On a frontier, you stake a claim to the state region and take colonization rights over the people who hold it, with a ten-year truce both ways: a colony of yours there grows faster, and neither of you may make war on the other meanwhile | Its Connections rise 15; it may ask again in two years |
| Not Now | Nothing | It answers its trouble on its own, at its own risk; it may ask again in two years, and putting it off again raises its Grievance |
| Forbid | The concession is to close and the Involvement it built comes off you; your relations with the host rise by 10, and the firm's executive's interest group loses 2 approval | Its Connections fall 30 and its Grievance rises; it may not obey |

Backing a firm on a frontier is not a colony by itself: it gives you the
claim, the Involvement and the colonization rights a colony needs, as if you
had won a war against the people there, and you plant the colony yourself in
the colonization lens. A Favored firm's petition left to its countdown is
backed, and the event and the alert say so.

#### The pledge to a firm abroad

Backing a firm in a country promises it a Corporate Concessions article from the
host, or from the overlord of a host that is its subject, within five years. A
journal entry tracks it. You can propose the article in a treaty, press Demand
the Treaty in the entry to start a play whose main demand is the article, at
half its usual infamy, or add that demand to a war. Once the article is in force
the pledge is kept, and the firm's Connections and Favor rise. A notification
reminds you six months before the deadline.

If the five years pass without the treaty, or the concession is expelled,
nationalized or driven out by a rival first, an event gives you two years to
move against the country responsible: the host (its overlord, if the host is a
subject), or the rival firm's country. You can press a play at once: for the
treaty, or against a rival's country a humiliation, with your infamy generation
halved for two years. Starting your own war or play against that country in time
also counts, and the treaty still keeps the pledge.

If you moved against it but the war or play ends without the treaty, the pledge
is honored: nothing is gained or lost. If you do neither, the pledge is broken:
your prestige suffers for five years, every firm grows bolder toward you and
loses 5 Connections, and the firm's Favor falls. A play can't be pressed while
you and that country are at war or either is committed to another play. The
pledge lapses, at no cost, if the state changes hands before the five years are
out.

#### Boldness and defiance

A forbidden firm's answer follows its Boldness, 0 to 100, which its page in the
Private Actors window shows: higher with a bold executive, Grievance, high
Market Power, Funds large against your treasury, rescues you have paid for and
its Entrenchment; lower with an executive attached to home, most of its assets
at home, a large navy of yours, a strong interest of yours in the concession's
region and the Favor you hold with it (a tenth of it, at most 10).

Most firms comply. From 30, a firm may keep the concession open at half strength
in secret, until your own scrutiny exposes it and embarrasses you with the host.
From 55, it may defy you openly: you pay authority for as long as the concession
stands, every firm grows bolder for ten years, and Enforce the Order on its
concessions' card takes it to court for a year (won, the concession closes and
its holdings halve). From 75, it may ask another country with an interest in the
region to take the concession under its flag; if that country agrees, you have
six months, shown on the top bar, to back the firm after all (at a cost in
prestige and authority), pay it to give the concession up, or let the concession
go to the other country, which then takes the Involvement it builds.

#### Secret money abroad

A bold firm whose host's government is behind its Trouble (a law against foreign
property, or poor relations with you), and which you stood aside from or were
never asked about, gives money in secret to the host's group least hostile to
foreign property: patronage, or momentum for its party in an election. Both
ledgers show it with the author unknown. The host's counterintelligence may
expose it, and then the concession's Trouble rises, your relations with the host
fall and the host may expel it at half the usual cost. For a foreign concession
in your states, Inquire in the Abroad section, or on the state's card, opens a
year's inquiry into its firm's money.

### Regional blocs

A country with at least 14 incorporated states divides them into **regional
blocs**, one for every 7 incorporated states and at most five. Each year the
states settle again: a state joins the bloc it is most like among those near it,
by the land they share, the work its people do (farming, industry, towns and,
where slavery is legal, slaves) and the people it holds in common with the
bloc's largest state, its **anchor**. A state tends to stay where it was. An
unincorporated state joins a bloc at half its weight, only one that reaches it
over your land, and never anchors one, so an overseas colony belongs to no bloc.

A bloc that stays below 4% of the country's weight (its people and wealth) for
two years dissolves, and a new one forms where a region has drifted away from
every bloc, but only if it would hold at least 5% of the weight. Once you hold
all the blocs you can, one with at least twice the average number of states can
split: if its far end outweighs your weakest bloc by a quarter for two years,
that end leaves as a bloc of its own and the weakest dissolves. After a split,
at least 15 years pass before the next.

An incorporated state overseas favors the blocs whose anchors lie nearest. The
page's Weight line shows where a bloc stands. The 1836 United States, for one,
settles into a northern, a southern and a western bloc.

A bloc is named for what most holds it together. Where its way of life does, it
takes its defining trait, as in the Industrial State Coalition or the
Slaveholding State Coalition. Where its people or faith do, it takes theirs, as
in the Catholic League. Where land does, it takes the part of the country it
lies in, as in the Western Province League: north, south, east or west where it
can, and a name like Northwestern only where other blocs have the better claim
to both.

The middle word is what your country calls its units: the United States, Mexico
and Germany say State, France and much of South America Department, Switzerland
Canton, Japan Prefecture, Russia Governorate, Britain County and the Ottoman
Empire Vilayet. Elsewhere it follows your state-power law: State under Federal
System, Region under Devolved Administration, Domain under Traditional Vassalage
and Province otherwise. The last word follows the law too: a League under a
unitary law, a Coalition under Federal System, a Congress under Devolved
Administration and an Assembly under Traditional Vassalage.

A name stays while it still fits, and no two of your blocs share one.

Your blocs are listed under the Private Actors tab's Regional Blocs, the largest
share of the weight first. Each row gives your posture over Favor, its Regional
Leverage over its weight, and its aim.

A bloc's page reads in three columns: its name with your posture buttons under
it, its currencies, its holdings and what it does to you; then Defiance and the
Capital, its Leverage and aim, its public money, politics, what holds it
together and its states; then its privileges and liabilities and its recent
history.

Its States table lists its states heaviest first, the anchor marked and an
unincorporated state starred, with each one's share of the bloc's weight, what
it pays the capital (its taxes less your spending there, a week), its pull to
the bloc and its turmoil; a click opens the state. Its map button opens the Map
Room's Regional Blocs map, which colors every state by its bloc and stripes each
anchor.

A member state's Overview has a Regional Bloc tile naming its bloc, with an
arrow to the bloc's page, and listing what the blocs and Regional Diversity do
to it, which the state's modifier icons leave out.

A bloc's page also shows its politics: the party
its states' interest groups back most, and the groups stronger in its states
than across the country. Under What Holds It Together it gives the bloc's
**cohesion** (0 to 100, how much more its states are drawn to it than to their
next-best bloc), its defining traits, such as Agrarian or Industrial, the
culture and faith its people share where they set it apart from the rest of the
country, and its
**swing states**, the members nearest to leaving at the next yearly count. A
state's hover in the list says what draws it to the bloc and to its next best.
A bloc of a single state says so there, in place of its states' pull and what
holds it most, which have nothing to compare.

#### Regional Diversity

Every country with four incorporated states or more reads, once a year, how much
its states differ from one another: in farming, industry, towns and slaves,
where a state's people are mostly not of the country's primary cultures, and, at
half that weight, where they mostly do not follow its state religion. Each state
gets its own score and the country's is their average, the larger states
counting for more; hover the score for what each kind of difference adds.

It shows on the National Politics tab, with the three states most unlike the
rest and what sets each apart, what it does to you under each state-power law,
and any relief your cooperative blocs give. Under Multilingual Federalism a
state of other cultures adds half as much, since its people are governed, taught
and judged in their own language; the breakdown shows what the law takes off,
and the score is read again within a month of enacting or repealing it.

50 is the neutral point. Below it your regions are alike and you gain **Regional
Cohesion**: at 0, bureaucracy rises by 10% and movements grow 10% less radical.
Above it you bear a **drag**: at 100, bureaucracy falls by 10% and movements
grow 10% more radical, and more again past 100. Each state scoring over 50 on
its own is an outlying state and, at a score of 100, collects 20% less tax and
costs 20% more bureaucracy to run, more past it.

Unitary State takes all of the effect either way, Federal System half and
Devolved Administration 35%, so a country of like regions gains most from a
centralized state and a country of unlike regions suffers most from one.
Traditional Vassalage takes none of it, neither drag nor cohesion, and has no
outlying states: its regions are run by their own lords.

Under Federal System and Devolved Administration, each regional bloc relieves
the drag (never the cohesion) by its share of the country and how far it
cooperates: a bloc cooperates in part whatever you do, and more while its
Standing is 50 or more, its Grievance is under 2 and its Regional Administration
is strong, and the relief reaches at most 80%. A bloc that cooperates at least
halfway also runs part of the administration, giving back bureaucracy, and its
states collect up to 10% more tax.

#### A bloc's holdings, Leverage and aims

A bloc earns a small income from its states and spends it on four holdings, each
bought point by point up to a ceiling as a firm's are: Regional Administration,
which adds to its cooperation; a Development Board, which draws migrants to its
states; a Regional Caucus, its voting block in the legislature; and a State
Guard, which damps turmoil in its states while the bloc cooperates.

Under Federal System, Devolved Administration and Traditional Vassalage a bloc
may hold all four. Under Unitary State a bloc is only a provincial lobby: it
keeps its Caucus, at a third of the ceiling. A Favored posture raises each
holding's ceiling by 20 and a Restrained one lowers it by 20; posture does not
change how far the bloc cooperates.

Once a year a bloc picks an aim: a larger fiscal share where its states bear the
drag, development where its wealth lags its weight, autonomy where its states
differ most from the rest, or the national law its region's work favors (slavery
kept, Protectionism, Free Trade or Worker Protections). Its **Regional
Leverage**, 0 to 100, measures what it can make the capital concede. It is a
bloc's sway over its own government, not the leverage that countries and power
blocs hold over each other; the page and its tooltips always say Regional
Leverage.

It rises with its Grievance, the drag its states bear, an unmet aim and its
Caucus, and rests 5 higher under Devolved Administration and 15 under
Traditional Vassalage. A unitary lobby's Leverage stays under 33. The bloc's
page shows Regional Leverage with its parts, its aim and its holdings, and under
each holding what it does for you now: the cooperation, migration pull, Leverage
or order it adds.

#### A bloc's effects on your country

On a bloc's page, What It Does to Us sums up its effects on your country now:
tax capacity in its states, with each cause on the hover (Fiscal Autonomy, a
Revenue Clawback, Non-Compliance, a fiscal compact and its own cooperation); the
bureaucracy it gives back; the upkeep of its privileges and liabilities and the
cost of Development Grants; the part of the Regional Diversity drag it lifts;
its Development Board's migration pull and its State Guard's calm in its states;
a Special Economic Zone's construction; and, what its Caucus takes from your law
enactment.

A line shows only while its figure is not zero. Under Defiance and the Capital
the page also says, while no Non-Compliance runs, the Leverage at which one can
begin and where the bloc stands now.

#### A bloc's public money

Public Money compares what the bloc's states pay in (their share of your GDP,
10% less under Fiscal Autonomy or a fiscal compact) with what your spending puts
back (their share of your staffed government-funded buildings and of your
government building there over the last five years or so). Above 1, the bloc
depends on national spending; below 1, it pays in more than it gets back. Each
state's actual taxes less your spending there is its Pays/Gets under States. A
bloc that pays in more than it gets back gains up to 15 Regional Leverage and
presses for its Fiscal Share; one that depends on national spending loses up to
15 instead. A bloc too small to matter (under 5% of your GDP) is left out.

Building there also wins it over: each year, government-funded building and
state-owned industry that add 1% or more to what stands in its states earn Favor
(1 a percent, at most 15), cuts of 5% or more cost Grievance, and while you
build 10% or more nationally, a bloc left at under half your rate feels passed
over and gains Grievance. Recent building answers its Regional Development aim.

#### Non-Compliance and your answers

A bloc with Leverage of 50 or more that does not cooperate and presses an aim
may begin **Non-Compliance**: for two years its states collect 15% less tax. Two
blocs pressing for the same national law form an Interstate Compact, which adds
10 to each one's Leverage. On your own bloc's page you can set its posture and
act:

- Audit Accounts takes 10 from its Regional Administration and Development Board
  and raises its Grievance, at 25 authority for six months. A bloc can be
  audited once in two years.
- Fiscal Compact, for a bloc pressing for a fiscal share or development with
  Leverage of 30 or more, settles its claims for five years: its aim adds no
  Leverage, its Grievance falls by 2, its Standing rises by 10 and any
  Non-Compliance ends, while its states keep 10% of their tax capacity.
- Enforce Federal Law ends a Non-Compliance at once, at 100 authority for a year
  (up to 175 against a strong State Guard) and 2 Grievance.

#### Directives on a bloc

Under The Capital's Directive you can place one directive on each of your blocs.
It holds its authority for as long as it stands, all of them together on one
line, Regional Bloc Directives, in the Authority breakdown. It stays when the
seat moves and lapses if the seat is lost or the bloc no longer qualifies.
Withdraw it to free the authority.

| Directive | Authority | What it does |
|---|---|---|
| Federal Patronage | 50 | Favor rests 10 higher and drifts up to it; Grievance fades 10% a year instead of 5%; Leverage −5 |
| Development Priority | 75 | +10% construction in its states; its public building counts 1.5 times for Favor; Regional Development presses half as hard. Every other bloc that pays in more than it gets back gains 0.25 Grievance a year |
| Regional Commissioner | 100 | Leverage −15; Regional Administration ceiling −20; +5% tax capacity in its states; no Non-Compliance can begin. Under Federal System, Devolved Administration or Traditional Vassalage, 0.25 Grievance a year. Not for a bloc under Appointed Governors |
| Federal Garrison | 100 | State Guard ceiling −30; turmoil weighs 25% less in its states; a running Non-Compliance costs half the taxes; 0.5 Grievance a year. Only while the bloc has 30 Leverage or more, or defies you |

#### A bloc's privileges and liabilities

You can grant your own blocs privileges from the grant picker, as you would a
firm, at an authority cost each month (Development Grants is paid in money
instead):

| Privilege | Weight | What it does |
|---|---|---|
| Fiscal Autonomy | 2 | Its states collect 10% less tax, and its Regional Administration can grow larger |
| Development Grants | 1 | The treasury pays it 1% of its states' GDP a year, and its Development Board can grow larger |
| Regulatory Carve-Out | 1 | Its Regional Administration can grow larger |
| Regional Veto | 2 | Its Caucus can grow larger, and its Leverage rises by 10 |
| Local Police Control | 1 | Its State Guard can grow larger and calms its states more |
| Home Rule Charter | 2 | An elected regional assembly. Under a unitary law it gives a provincial lobby a Regional Administration and a share of the relief from Regional Diversity's drag, at a third of a federal bloc's; elsewhere its Regional Administration can grow larger |
| Special Economic Zone | 1, also bureaucracy | Construction in its states is 10% faster, and its Development Board can grow larger |
| Regional Affairs Ministry | 1 | A cabinet seat for the region. It cooperates more, its Standing settles higher, and its Caucus can grow larger |

A privilege that answers the bloc's aim stops that aim from adding Leverage, but
every point of Entrenchment adds 4. Under a unitary law a provincial lobby can
hold only the Regional Veto, the Home Rule Charter and the Regional Affairs
Ministry, and its other privileges lapse. Revoking one costs Grievance and
Favor.

You can also impose eight liabilities on any bloc, at 1 Grievance and some Favor
each, and lift them for free. The bloc's Grievance rises a little each year
while it bears them:

| Liability | Weight | What it does |
|---|---|---|
| Internal Market Preemption | 1 | Its Development Board can grow less. It can't stand beside a Regulatory Carve-Out |
| Revenue Clawback | 1 | Its states collect 5% more tax, and its Regional Administration can grow less. It can't stand beside Fiscal Autonomy |
| Conditional Grants | 1 | It can't begin Non-Compliance, and its Leverage falls by 10 |
| Federal Receivership | 2 | The capital runs the region. Its holdings wear away, its Development Board and State Guard stop working, and any Non-Compliance ends and can't begin again |
| Reapportionment | 1 | Its Caucus can grow less, and its Leverage falls by 5. It can't stand beside a Regional Veto |
| Appointed Governors | 1 | Its Regional Administration can grow less and no longer adds to its cooperation, and its Leverage falls by 10. It can't stand beside a Home Rule Charter |
| Guard Federalization | 1 | Its State Guard can grow less, and enforcing federal law against it costs no more however strong its Guard. It can't stand beside Local Police Control |
| Unfunded Mandates | 1 | Its income is halved, and the country gets some bureaucracy back |

A bloc's Caucus votes down your reforms, so laws are harder to enact, and the
harder the stronger its Caucus and the higher the bloc's Entitlement. From 50%,
at Entrenchment 4 with no liabilities, every ten years it demands a permanent fiscal settlement. If you concede,
its states keep 10% of their tax capacity for good, a compact that never runs
out. If you refuse, its Grievance rises by 2 and you lose 20 Favor with it.
Federal Receivership takes a settlement back.

### Criminal networks

A country can hold one **criminal network**, listed among the Private Actors
tab's Criminal Networks, its row giving its stage, Heat and aim. Once a year the game weighs what crime could earn in your
country, its Opportunity, against how hard you make it, its Enforcement.
Opportunity comes from high tariffs and closed trade, goods you
ban, the UN's narcotics convention, cities, unemployment, coastal states and
states defying you under a regional bloc's Non-Compliance; bans and tariffs
count for less where there are few cities to sell in. Enforcement comes from
your Policing and Internal Security laws, Judicial Independence and how much
you fund the police. A network forms after Opportunity has led by 8 or more
for two years running, and dissolves after Enforcement has led for three.

A network operates in up to five of your states, those with the most people,
towns and unemployment, and is named after its seat and what it lives off: a
Smuggling Ring where tariffs and coasts lead, a Syndicate where cities and
unemployment do, a Cartel where bans do. Its page shows why it exists,
each term on hover, and where it operates, and its map button opens the Map
Room's Illicit Activity map. The lasting cures are structural:
lift a ban, lower high tariffs, or invest in policing and the courts.

A network spends its income on four holdings, each up to a ceiling that
Opportunity raises and Enforcement lowers; a Favored posture raises each by 20
and a Restrained one lowers each by 20. Rackets cut tax capacity in the
states it works by up to 10%. A Smuggling Pipeline lowers the import tariff in
its coastal states by up to 15 points. Enforcers appear only once it is armed.
Bought Officials stay hidden: you see them only as Unexplained Leakage, up to 5%
less bureaucracy, and they grow faster under Local Police or Private Policing.
The State Card lists its rackets in each state as Unlocated.

Its **Heat**, from 0 to 100, is how much violence it uses. Heat rises with
Enforcers, Militarized Police, punishing criminal justice, turf wars when its
Standing is low, and its Grievance: each raid, prosecution and liability you
put on it leaves a grudge that fades over the years. Heat makes turmoil hit
harder in its states. A network starts
as a Loose Ring, grows Organized as its holdings and Standing grow, and arms
itself only when it is strong and its Heat is high. Each year it picks an aim:
expanding its market, capturing enforcement, extortion, or lying low when Heat
runs high.

The network's page has a section, The State Against It, with your posture toward
it and four actions. **Open a Task Force** locates its holdings for three years
(four under Intrusive Surveillance), at an authority cost that rises with
privacy rights. Prosecute works only on located holdings and cuts each by up to
40%. It hits harder under punishing criminal justice and independent courts, and
the network's Bought Officials and Connections shield it. A Raid cuts located
holdings by half but unlocated ones by only 15%, and a raid on a located
Organized or Armed network breaks it down a stage. Militarized Police hit harder
but raise its Heat. An Anti-Corruption Purge cuts its Bought Officials, deeply
once they are known, at a cost in approval with your governing interest groups.

While your posture toward the network is Restrained, your government uses these
actions by itself, at most one a quarter and only with the authority to spare.
It raids and prosecutes only located holdings of strength 10 or more, and
doesn't raid during an Informal Truce.

Each year its Exposure adds to the search for its Bought Officials. Exposure
rises with a Ministry of Intelligence, weak privacy rights, a secret police, an
open task force and its Heat. Open government speeds the search. Punishing
criminal justice also raises Opportunity a little, since prisons recruit, while
rehabilitation lowers it.

Each year the network also acts on its aim. Expanding its market, it smuggles in
a surge of contraband for extra income and Heat. Capturing enforcement, it
quietly buys more officials. Extorting, it skims 2% of the funds of every firm
headquartered in its states. Lying low, it launders its takings into Connections
and cools its Heat. An Organized network at high Heat intimidates a task force's
investigators and cuts six months off it. An Armed one at higher Heat may murder
the judge on its case, ending the task force.

Three rare events follow its worst moments: a power vacuum after a raid breaks
it, a report naming its bought officials once they are found, and the murdered
judge. Each asks you to pay now or let it cost you later.

You can also strike quiet deals with a network, on the Deals section of its
page. There are eight, each paid for in authority, each earning the network's
Favor and costing Grievance and Favor to revoke. An Informal Truce cools its
Heat and its turf wars but lets its rackets grow. A Protected Smuggling Corridor
widens its pipeline. An Informant Network makes every other organization easier
to expose. A Political Machine Deal turns its Connections into legitimacy for
you. Tolerated Vice Districts and Leniency for Cooperation cool its Heat in
other ways. Hired Muscle, for an Organized network, cuts the Trade Unions'
clout. A Deniable Asset, under a Ministry of Intelligence, has its smugglers
work abroad for you.

Every deal is covert. Each year each one may come to light, more often the more
open your government's information is, and a deal that does costs you legitimacy
for up to five years.

The same section lists eight liabilities you can impose instead, each paid for
in authority or bureaucracy. Each one raises its Grievance and costs its Favor
when imposed, and the more it carries, the more Grievance it gathers each year.
A Special Task Force and an Anti-Corruption Commission raise its Exposure, the
commission also shrinking its Bought Officials. Asset Forfeiture and an
Anti-Money-Laundering Mandate cut its income and what it earns from laundering.
Witness Protection makes prosecutions bite harder and stops its intimidation, and
a Conspiracy Statute halves the shield its officials and Connections give it. A
Customs Inspection Regime narrows its pipeline but slows the ports in its
coastal states. A Militarized Crackdown shrinks its Enforcers but raises its Heat
and the turmoil in its states. A crackdown can't sit beside an Informal Truce,
nor customs beside a Smuggling Corridor.

A network fights reforms that hurt it, such as stronger policing, a secret
police, open government or free trade. With enough Bought Officials it spends
some of them to stall the law with a setback, once a year, rising with its
Entitlement to twice a year. A network at 50% Entitlement or more that holds an
Informal Truce will, about once a decade, demand that the truce be
made permanent. Concede, and you can no longer revoke it; only a raid breaks it.
Refuse, and its Grievance rises and its Favor with you falls.

Regional blocs change how a network fares in their states. Where a bloc defies
you under Non-Compliance, its rackets and pipeline can grow larger. A bloc
holding Local Police Control lets it buy more officials there, and a hostile or
low-Standing bloc shields it, lowering its Exposure unless your task force has
it located. A cooperative bloc of high Standing helps you instead: more
Exposure, and harder raids.

## Foreign property

This system is off by default, under the Nationalization of Foreign Property
rule. The Foreign Property journal entry opens for an independent country once
foreigners own 5% of its GDP. Its bar shows how strongly your people and
government want that property back.

From the entry you give one of the three largest owners notice, which costs 10
relations with it and makes lenders wary of you for a year. Its government
answers within a week or two with a price, a share in the profits or a refusal.
An owner is likely to refuse when the bar is below 50. Then you decide:

| Decision | Infamy | Relations | What the owner can still claim |
|---|---|---|---|
| Accept the share, if offered: the owner keeps its property and pays you 4% a year of the GDP it owns here, for ten years | 0 | 0 | Nothing |
| Take it for the full value, with interest, over five years | 0 | −5 to −25, or 0 if the owner agreed to sell | Nothing |
| Take it for a third, over five years | 2.5 to 7.5 | −15 to −50 | The rest |
| Take it for nothing | 5 to 15 | −30 to −80 | The full value |
| Withdraw the notice | 0 | 0 | Nothing |

A takeover covers everything that country owns in yours. It ends the treaty that
gave its investors rights, with 5 more infamy unless the owner agreed to sell.
Within the treaty's binding period you also pay the penalties for breaking it.
The decree waits while you are at war or either of you is in a diplomatic play,
for two years at most. Laissez-Faire bars any takeover. Most other market laws
forbid taking property for less than the full value. You can do it anyway, for up
to 5 more infamy and 10 less legitimacy for five years.

The full value is what the property would cost to build at your current price of
construction, without Development Cost Scaling and never below the base game's
£500 a point. Interest adds 15%. Laws and principles that change the base game's
cost of nationalization change it too. The price is set when you give notice and
doesn't move while a decree waits.

If you don't pay in full, the owner's government can let the matter go, press
its claim, organize a boycott that cuts your trade advantage, or open a
diplomatic play to humiliate you. You can pay the claim, offer half of it or
refuse. If you are humiliated, you owe all of it. If the play fails, you owe
nothing. A claim nobody settles lapses after ten years, and until then lenders
charge you more.

AI countries seldom give notice without an occasion. In the five years after a
revolution, a coup, independence, a new form of government or a move to Command
Economy or Cooperative Ownership, a country's demand rises by 15, yours
included, and an AI that wants its property back may act. It may also act, less
often, while its largest owner is in default, in a civil war or losing a war.
Without any of these, it acts only if foreigners own 30% of its economy and 25%
of its people are radicals, and then rarely. Good relations with a country
halve the risk, and so does adding to what you own there each year. The notice
says what set it off.

If you own property in many countries, the Popups window in the Timeline
Extended window takes a standing answer to their notices: sell, offer a share or
refuse. It takes another for property that wasn't paid for: press the claim or
drop it. You are still asked about sums of 1% of your GDP or more unless you
switch that off.

The base game's Nationalize button still works once an owner has no investment
rights, and charges the same construction price for property owned from outside
your power bloc, without the interest. Taking several of its levels without
compensation brings the same claim, or 5 to 15 infamy and wary lenders while an
earlier claim is open or its compensation unpaid. You can give the next notice
five years after a takeover, once the claim is closed and the compensation is
paid. No compensation is due while you are at war with the country it goes to.

## Tariffs for all goods at once

On your own market, the Trade tab of the Market panel opens with two All Goods
rows above the goods list, one for imports and one for exports. Each row has the
seven levels a good's own row has, from Maximum Tariffs to Maximum Subventions,
and a click sets that level on every tradeable good, including goods your market
doesn't trade yet. A good under a No Tariffs or No Subventions treaty article
keeps its level when the level you pick is one the article forbids.

Only the market owner can use the rows, and only at levels your Trade Policy
allows: under Free Trade the tariff levels are grayed out. After you use a row,
you have a week to change that direction again to correct it; then the row
waits 3 months, as each good's own buttons do after a change. Hover a level to
see what it will do and what is stopping it; while the row waits, it says about
how many days are left. Under *Tax Code and Customs
Enabled* the rows are grayed out with the other tariff buttons.

## The Strategic Reserve

The Strategic Reserve journal entry lets you stockpile strategic goods in your
capital, buying them when they are cheap and releasing them when prices rise or
supply fails. It is shown once you research Logistics and becomes active once
you have a Strategic Reserve Hub. Build one, or take the decision Establish a
Strategic Reserve, which places the hub in your capital at once with no
construction cost. No game rule controls it.

### Reserve hub and silos

Two buildings make up the reserve, both unlocked by Logistics.

| Building | Where | Construction cost | Adds | Staff |
|---|---|---|---|---|
| Strategic Reserve Hub | Capital only; one per country, at one level | Very low | 5,000 storage for each good; each good may move 1,000 units a week | 5,000 |
| Strategic Reserve Silo | Any state, any number of levels | High | Per level: 1,000 storage for each good; +100 to each good's weekly limit | 500 per level |

The hub is the reserve: it holds the controls and does the buying and selling.
It can't be expanded past its single level, downsized or demolished. Silos are
how a reserve grows: they only add room and flow, and do nothing without a
hub. The hub trades only when it is fully staffed. Below full occupancy the
panel marks the hub Understaffed and every good Blocked, and the hub neither
trades nor replaces what decays.

### Reserve goods and decay

The reserve holds ten goods. Stock decays every week at a yearly rate that
technology lowers.

| Good | Available from | Decay per year at first | After all technologies |
|---|---|---|---|
| Grain | Always | 25% | 0% |
| Small Arms | Always | 1.5% | 0.7% |
| Artillery | Always | 1% | 0.4% |
| Ammunition | Percussion Cap | 2% | 0.5% |
| Oil | Fractional Distillation | 0.5% | 0.05% |
| Chemicals | Intensive Agriculture | 4% | 0.1% |
| Conductive Metals | Electrical Generation | 0% | 0% |
| Aeroplanes | Military Aviation | 4% | 2% |
| Tanks | Mobile Armor | 2.5% | 1.4% |
| Antimatter | Antimatter Production | 5% | 5% |

Aeroplane and tank decay rises for a time with jets, stealth aircraft and
composite armor before later technologies bring it down. Conductive metals
don't decay at all, and antimatter leaks from its magnetic traps at a steady
5%. The hub buys each week's decay on top of whatever rate you
set, so a rate of 0 holds a stockpile steady at a small ongoing cost. Hover a
good's row for its decay rate broken down by source.

### The Strategic Reserve panel

The journal entry's panel has an overview and the Reserve Inventory, with a "?"
at its top right that opens the Help page. Before you have a hub the entry
shows only a line telling you how to get one. Once the hub stands there is no
status line, because the overview shows how the hub is doing.

The same panels appear as a Reserve tab in the Market panel, and a change made
in one shows in the other. The tab is there once you research Logistics and is
grayed until you build a hub; hover it for what is still missing. It shows only
while the Market panel shows your own market, the one your capital is in,
whether you lead it or joined it, because that is where the reserve buys and
sells. If you open another market with the tab still selected, it offers a
button back to your own. The tab ends with an Open Journal Entry button.

![The Strategic Reserve tab of the Market panel: the overview (the hub, purchases and sales income) above the Reserve Inventory, with the Grain row expanded to its figures and its Fill by Month chart, then the other goods' rows.](images/strategic_reserve_tab.png)

The overview at the top is always shown, as four boxes. Hub has the hub's
icon at full color while the hub is fully staffed, marked Operating, and
dimmed and marked Understaffed below that; hover it for the staffing. Under the
word is the Cap, how many units of each good the hub may move in a week (hover
it for where that comes from). Blocked counts the goods that are full, or empty
while a release is set; it turns red while one is empty, and its hover names
them. Purchases is what this week's buying costs at today's prices, and Sales
Income what this week's releases earn.

The Reserve Inventory starts open. Its first line shows the Adjustment Step,
with the Cycle Step and Reset Rates buttons beside it. The second line holds
All: Stabilize, Military: Stockpile and All: Manual, which set the policy of
every good at once (see [Reserve policies and presets](#reserve-policies-and-presets)).
Below them is a row for each good you have unlocked:

| Cell | What it shows |
|---|---|
| Good | The good's name. Click it to expand the row. |
| Stock | How full the good's reserve is. A marker shows the target stockpile when a buying policy stops short of full, and the protected stockpile when a selling policy keeps a floor. |
| Status | A crate icon: a yellow bar for Idle, a green arrow going in for Storing, an orange arrow coming out for Releasing, a striped barrier for Blocked. Hover it for the word and the reason. |
| Policy icon | A brass governor, lit while a reserve policy sets the good's rate and dimmed while you set it by hand. Hover it for the policy and what it is doing; click it to open the good's Policy Settings. |
| Rate | The decrease button, the good's rate, then the increase and stop buttons. Hover a button for the rate it would leave. |

Blocked means the stockpile is full, or empty while a release is set, or the
hub is understaffed. Hover the Stock bar for what is stored and what its marker
means.

An expanded row lists Stored, Rate Setting, Last Week (what actually moved),
Decay, Market Price (against the good's base price, with the average the policy
acts on) and Reserve Policy, then a line on what the policy is doing and why.
Hover Rate Setting for what the hub actually trades this week, the rate plus the
decay it replaces, and Decay for where the decay rate comes from.
Under them, Fill by Month charts how full the reserve was each month, with 1
Year, 5 Years and 20 Years ranges. Each bar is a share of capacity, so building
Silos lowers the bars of an unchanged stock. Policy Settings comes last,
collapsed until you open it or click the policy icon.

The "?" at the right of the tab's header, and at the top of the journal entry, opens the Help page,
How the Strategic Reserve Works. The page explains the hub and
silos, rates, status, decay, reserve policies, presets and settings, sales
income and the fill history.

### Storing and releasing reserve goods

You store and release goods from each good's row in the Reserve Inventory, as
set out in [The Strategic Reserve panel](#the-strategic-reserve-panel).

A positive rate buys that many units a week from the market into the reserve; a
negative rate releases that many onto the market. Every press of a good's
decrease or increase button moves its rate by the Adjustment Step, which the
Cycle Step button sets to 1, 10, 100, 1,000 or 10,000 (10 at first). The stop
button sets the good's rate to 0. Reset Rates sets every good's rate to 0 and
switches every good to Manual.
The game keeps each rate within the weekly flow limit and the room or stock
left, and sets it to 0 when the reserve fills or empties.

The hub is a government building in your capital, and the goods pass through it
as its inputs and outputs. Storing buys from your national market, paid from the
treasury, and adds demand that raises the price. Releasing sells onto your
market, adds supply that lowers the price, and pays the treasury; the overview
shows this as Sales Income.

The overview's Purchases and Sales Income boxes show the week's two sides
together. The budget panel shows them separately. Sales appear under Additional
Income, as the Strategic Reserve journal entry's income; purchases appear with the
hub's inputs under Goods for Government Buildings. They are not netted, so a
reserve that buys small arms while selling grain can show +1,000 a week of income
and −2,000 a week of expenses at the same time.

### Reserve policies and presets

Instead of setting a rate by hand, you can give each good a policy that decides
its rate every week from the national market price, measured against the good's
base price and averaged over several weeks. Click a good's policy icon, or
expand its row and open Policy Settings, to choose one. The five policy buttons
there use short names: Manual, Buy Cheap, Release High, Stabilize and Stockpile.

| Policy | What it does |
|---|---|
| Manual | You set the rate. The default for every good. |
| Buy When Cheap | Buys while the averaged price is below your purchase threshold. Never sells. |
| Release When Expensive | Sells while the averaged price is above your release threshold. Never buys. |
| Stabilize Prices | Does both. |
| Stockpile | Buys at full flow while the averaged price is at or below your purchase threshold. Sells above your release threshold while you are at war, and in peacetime only above +50%. |

Stockpile is for goods you want in hand before a war, such as ammunition. A
munitions industry is rarely profitable enough to push the price far below
base, so the other buying policies seldom fill a reserve of it. Choosing
Stockpile loads the Stockpile preset, which buys at or below +5% of base price,
and the response ramp does not slow its purchases. At war it sells into the
price spike; in peacetime it keeps the stock unless the price passes +50%, as it
can when an army mobilizes for a diplomatic play. Between your release
threshold and +50% in peacetime, the good's row says Holding.

Eight settings shape a policy, and four presets fill them all in one click:

| Setting | Conservative | Standard | Aggressive | Stockpile |
|---|---|---|---|---|
| Buy below (% of base price) | −20 | −10 | −5 | +5 (at or below) |
| Release above (% of base price) | +30 | +20 | +10 | +20 (at war) |
| Maximum weekly flow (units) | 2% of capacity | 5% of capacity | 12% of capacity | 5% of capacity |
| Weekly purchase budget (estimated) | 0.1% of weekly GDP | 0.3% of weekly GDP | 0.8% of weekly GDP | 0.3% of weekly GDP |
| Price memory (weeks averaged) | 8 | 4 | 2 | 4 |
| Response ramp (points) | 20 | 10 | 5 | 10 (sales only) |

The purchase threshold can be set from −50% to +25% of base price under any
policy.

Every preset uses the whole capacity: a protected stockpile of 0% and a target
stockpile of 100%. Set those two yourself if you want a floor the policy never
sells. The response ramp spreads the reaction out: the flow rises from nothing
at the threshold to the maximum that many points beyond it. At 0 the policy is a
switch that runs at full flow once the price crosses the threshold.

A preset keeps its flow and budget in step with your country, recalculating them
every week from your capacity and GDP, until you change either by hand. The
policy and the preset in force are shown selected, and changing any setting by
hand ends the preset. The
budget is set for each good and caps each week's spending; what goes unspent
doesn't carry over. A new reserve starts every good on Manual with the Standard
settings loaded, so switching a good to a policy works at once. The row's own
rate buttons, Reset Rates and All: Manual switch goods back to Manual. Policies
keep running while the journal entry is closed.

The buttons on the Reserve Inventory's second line act on every good you have
unlocked:

| Button | What it does | When to use it |
|---|---|---|
| All: Stabilize | Every good to Stabilize Prices with the Standard preset. | To lean against price swings in every market you stock. |
| Military: Stockpile | Ammunition, oil, small arms, artillery, aeroplanes and tanks to Stockpile with its preset. Grain, chemicals and conductive metals keep their policy. | To build a war reserve at about base price. |
| All: Manual | Every good to Manual. Each keeps its current rate and settings. | To take back control without stopping trade; Reset Rates also sets every rate to 0. |

### Moving or losing the reserve hub

The hub always follows your capital. If your capital moves, the next weekly
update builds a new hub in the new capital for free and removes the old one.
Your stock and your capacity carry over unchanged, since the hub has only one
level and your silos stay where they are. The cost is time: the new hub hires
its 5,000 workers from scratch and trades nothing until it is fully staffed, so
the reserve neither buys, releases nor replaces decay in the meantime. Avoid
moving your capital while you are counting on the reserve.

If a foreign power takes the hub's state, the hub is destroyed and the whole
stockpile is lost. Since the hub always stands in your capital, protecting the
reserve means keeping your capital state.

Losing the hub never closes the journal entry. Until you have a hub again the
reserve waits: it buys, sells and loses nothing to decay, every good reads
Blocked, its controls are grayed, and the entry offers a new hub. Build one in
your capital, or take the decision Establish a Strategic Reserve to place it at
once. After a capture the new hub starts empty.

A revolution or secession that takes the hub's state does not cost you the
stock. The rebels hold the building while the war lasts, and your stock waits
for a hub. If you win, the old hub comes back to you, and if you placed a new
one in the meantime, the next weekly update removes the spare. If a revolution
wins, its new government continues the nation and keeps the reserve. If a
secession wins, the new country keeps the building, and you keep your stock for
a new hub in your capital. Silos in states you lose go with them: when a hub
stands again, the reserve keeps only what the hub and your remaining silos can
hold.

### Pledging grain to the World Food Reserve

Once the United Nations has founded the World Food Reserve, a member with a
Strategic Reserve Hub can press Pledge Grain, under the World Food Reserve
heading in Our Obligations on the UN tab of the Diplomacy panel. When a UN aid mission opens in another country,
the Reserve takes up to a quarter of your grain, at most 2,500 units, if you
hold at least 500. The
grain leaves your reserve through its own bookkeeping, and you gain standing for
each draw. Withdraw Our Pledge stops it at any time (see [The World Food
Reserve and hunger](10-united-nations.md#the-world-food-reserve-and-hunger)).

### How the AI uses the reserve

The AI founds its reserve through Establish a Strategic Reserve: great and major
powers take it, more readily in peacetime, and so does a country that leads its
own market with a GDP above 10 million. A smaller country inside another
country's market founds one only above 100 million. AI reserves add silos once
any good passes 75% of capacity.

An AI reserve runs grain, chemicals and conductive metals on Stabilize Prices
with the Conservative preset: it buys below −20% and releases above +30%. Its
ammunition, oil, small arms, artillery, aeroplanes and tanks go on Stockpile
with the Stockpile preset while its treasury allows: it must not be borrowing or
in default, and to start it needs a weekly surplus and a tenth of its gold
reserve limit in hand.
It then buys them at about base price in peacetime and sells into a war's price
spike. Once it borrows, those goods go back to Stabilize Prices on Conservative.
The AI reviews this every week. It follows the same rules, limits and costs as
yours.

## Wartime demand for munitions

Peacetime armies train with half the base game's ammunition. When an army
mobilizes, Basic Supplies, which no army can switch off, raises its ammunition
use by +300% (+50% in the base game). A mobilized battalion therefore burns four
times its peacetime ammunition, twice the base game's peacetime figure. The mod
removes the extra ammunition that Extra Supplies and Luxurious Supplies add in
the base game, so the supplies you choose no longer change how much ammunition
an army uses. The Basic Supplies tooltip shows the ammunition figure. A few of
the mod's own mobilization options add more on top; see [Mobilization
options](13-military.md#mobilization-options).

The demand follows mobilization rather than war: an army mobilized for a
diplomatic play spikes it even if no war follows, and the demand falls away as
the army demobilizes. Where armies buy most of the ammunition, four times the
demand can push its price to the maximum. Build munitions capacity, put
ammunition on the Strategic Reserve's Stockpile policy (it buys at about base
price and sells into the spike), or both, before you go to war.

## New mineral deposits

The mod adds thirteen mine types, from Bauxite and Manganese Mines to Lithium,
Rare Earth Metals and Platinum Group Metals Mines, and places their deposits in
the regions that hold them in reality, such as lithium in the Atacama and cobalt
in Katanga. The mod's deposits start undiscovered and turn up over time, as
undiscovered resources do in the base game. Copper works the same way, though
the Copper Mine is the base game's: a state keeps the copper the base game gives
it from the start, and the rest of its deposit starts undiscovered.

Twenty-one state traits for famous mining regions, among them the Bushveld
Igneous Complex, the Central African Copperbelt, the Sudbury Basin and Bayan
Obo, raise the throughput of the mines there. The goods these mines produce are
covered in [The extended timeline](02-timeline.md).
