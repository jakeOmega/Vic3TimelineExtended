# Banking and monetary policy

The banking cycle gives every economy with a stock exchange a financial cycle of
its own: booms that build speculative bubbles, crashes that burst them, and
contagion that carries a crash along trade routes into other countries. On top
of the cycle sits a monetary layer: a central-bank policy rate, inflation, an
exchange rate, gold reserves, and treaties that tie one currency to another. The
Banking System game rule controls both. *Enabled* gives you everything in this
chapter, *Simplified* keeps the cycle and drops the monetary layer, and
*Disabled* removes the journal entry (see the
[Introduction](01-introduction.md)).

Under every setting the mod replaces the base game's flat interest rate on
government debt. You borrow at a rate built from a world reference rate, your
country's credit standing and a risk premium, so a banking panic makes your
loans more expensive and a sound currency makes them cheaper.

## The Banking Cycle journal entry

The cycle lives in a journal entry in the Timeline Extended Systems section of
the journal. Its title follows your economic system: Boom & Bust Cycle in a
market economy, Logistics & Allocation Gauge under Command Economy, and
Cooperative Finance Dashboard under Cooperative Ownership. Its description
changes with the title and explains what the readings mean in that economy. The
model is the same in all three; the phase effects and the tools differ.

Every country has the entry from the start of the game, but its financial cycle
starts only once you have researched Stock Exchange and own an Urban Center of
level 5 or higher. Until then the entry shows the cycle as Not Started, with the
two conditions on hover. You see your Monetary Policy readings, Credit Standing
and Rate Paid among them, but the banking tools and the central bank's controls
stay grayed, and nothing in the cycle happens: no crashes, banking events or
contagion.

When you meet both conditions during the game, a notice tells you the cycle has
begun. It starts at Stable with no momentum or bubble, and keeps running for the
rest of the game, even if the city later shrinks.

If a revolution succeeds, the new government carries on the cycle and the
central bank where the old one left them (see [After a
revolution](06-politics.md#after-a-revolution)), with the policies you had
switched on, at no new cost. A Bank Holiday ends, and a tool the new
government's economic system or money can't use is dropped. Any your budget no
longer covers are lifted, as after a law change.

The same panels appear as a Banking tab in the Budget panel, and a change made
in one shows in the other. The tab ends with an Open Journal Entry button,
which opens the entry with its description. [The banking
panels](#the-banking-panels) describes what they show.

Another country's Banking tab, in National Info ([Introduction](01-introduction.md)),
shows its phase, momentum and bubble pressure, the four bars, its Monetary
Policy readings, the policies it has in force and its history. It has none of
the buttons and no Available Interventions.

![The Banking tab of the Budget panel: the four bars, the overview's icons, Active Policies and the start of Monetary Policy.](images/banking_tab.png)

### Cycle value, momentum and bubble pressure

Three readings drive the cycle, each drawn as a bar at the top of the panels:
Banking Cycle Value, Banking Momentum and Bubble Pressure. The cycle value runs
from 0 to 100 and decides the phase. Momentum is added to the cycle value every
month, so it sets how fast conditions change; it loses a tenth of itself each
month. Bubble pressure, also 0 to 100, is accumulated speculation. It decides
how likely a crash is and how hard it hits. A fourth bar, Policy Stance, runs
from tight to loose and shows where your interest rate sits; it moves only
under the full Banking System.

The overview's icons report momentum and bubble pressure as bands, not figures.
Momentum reads Freefall (−5 or less), Collapsing (−5 to −3), Falling (−3 to −1),
Steady (−1 to +1), Rising (+1 to +3), Surging (+3 to +5) or Overheating (+5
and up); the two outer bands are past the ends of the momentum bar. Bubble pressure
reads Low (under 15), Building (15 to 29), Elevated (30 to 49), High (50 to 74) or Severe <!-- style: allow ai-vocab -->
(75 and up).

Beside the phase, momentum and bubble pressure icons, a third line gives how far
the cycle value, momentum and bubble pressure can move at the next monthly
update, as a range such as −1.1 to +2.2. It is worked out from what the panels
show: the bands, your modifiers, your policy stance and the random nudge. The
ranges are wide because the bands are: Steady momentum lies anywhere from −1 to
+1, so the cycle value's range is nearly two points wide before anything else
moves it. Crashes and events can move a reading further. Hover a range for its
parts, and hover a figure in it for the modifiers behind it.

### The seven banking cycle phases

The low phases hurt output and drain bubble pressure; the high phases raise
output and build it. Bubble pressure changes at the phase's edge. Everything
else slides with the cycle value: the figures below are for the middle of each
phase, and between two middles they move in a straight line. At 60, where an
Expansion begins, services output is at +14%, and it reaches +25% at 67.5.

| Phase | Cycle value | Effects in a market economy |
|---|---|---|
| Panic | under 10 | Services output −50%, manufacturing throughput −20%, capitalists' investment-pool contribution −25%, +2 points of risk premium, bubble −7 a month |
| Downturn | 10–24 | Services −25%, manufacturing −10%, capitalists' contribution −10%, +1 point of risk premium, bubble −3 a month |
| Stagnation | 25–39 | Services −10%, manufacturing −5%, +0.4 points of risk premium, bubble −1 a month |
| Stable | 40–59 | None at 50 |
| Expansion | 60–74 | Services +25%, manufacturing +5%, capitalists' contribution +5%, bubble +3 a month |
| Boom | 75–87 | Services +35%, manufacturing +10%, capitalists' contribution +10%, bubble +4 a month |
| Frenzy | 88 and up | Services +50%, manufacturing +15%, capitalists' contribution +15%, bubble +8 a month |

The capitalists' contribution figures are percentage points, not percentages.
Capitalists put a share of their income into the investment pool, and a Panic
takes 25 points off that share rather than a quarter of it.

A command economy's phases change construction costs and bureaucracy instead of
services and investment; a cooperative economy's add to the investment pool's
weekly income or take from it, from a quarter more in a Frenzy to about a third
less in a Panic. Both are far less exposed to crashes.

### What moves the banking cycle

Two forces pull the cycle back toward the middle: the phases, and a random
monthly nudge that your laws scale (Banking Cycle Volatility).

Two others can push against that pull. In a market economy, bubble pressure
feeds momentum, so a boom keeps climbing once a bubble forms; the tooltip shows
this as the Speculative Inertia, Feedback and Euphoria modifiers. A cooperative
economy feels a fifth of that pull (Reinvestment Drive, Overcommitment and
Overcommitment Spiral), and a command economy none. A budget
deficit lifts the cycle by a tenth of a point a month per 1% of GDP, up to one
point, and a surplus lowers it (the Government Fiscal Policy Effect).

Policies, laws, events and, under the full Banking System, your policy stance
push the readings directly. Fiat Money and Digital Currency add 0.2 bubble
pressure a month, and Digital Currency and Decentralized Cryptocurrency make the
cycle more volatile. Dynastic Wealth moves it too: Great Family Fortunes
adds up to 0.5 bubble pressure a month and Dispersed Wealth takes up to 0.53
off (see [Who inherits](06-politics.md#who-inherits)).

## Banking crashes and contagion

A crash is the cycle's failure state. It starts at home from your own bubble, or
arrives from a trading partner's crash.

### How a banking crash starts

Every month the game rolls for a crash. The higher the phase, the lower the
bubble at which risk begins and the faster it grows. Base monthly chances in a
market economy, before the Banking Crash Likelihood your laws and policies add:

| Phase | Risk begins above bubble | At bubble 50 | At bubble 75 |
|---|---|---|---|
| Frenzy | 15 | about 11% | about 17% |
| Boom | 25 | about 4% | about 7% |
| Expansion | 50 | none | about 1% |
| Stable | 75 | none | none |
| Stagnation or lower | 90 | none | none |

A command economy rolls at about a third of these chances, a cooperative economy
at about two thirds.

### Banking crash severity

Severity is about half the bubble pressure at the moment of the crash,
multiplied by a random factor between a half and two. It decides the event and
how far the cycle falls, and every crash wipes bubble pressure to 0.

| Severity | Event | Cycle value falls to | Momentum falls to |
|---|---|---|---|
| 80 and up | Systemic Collapse | 5 | −5 |
| 60–79 | Banking Panic | 10 | −4 |
| 40–59 | Financial Crash | 20 | −3 |
| 20–39 | Market Downturn | 30 | −2 |
| under 20 | Market Correction | 40 | −1 |

A crash never raises either figure. A country already below the tier's figure,
such as one in a Downturn that an imported Market Correction reaches, keeps the
cycle value and momentum it has; only the bubble pressure is wiped.

Climbing back from a Panic-level crash to Stable takes more than a year without
a crash response. Command economies suffer 40% less severity and cooperative
economies 20% less, and less still when the crash is imported.

### Responding to a banking crash

The crash event always offers "Let the losses fall where they fall.", which is free but angers the
upper and middle strata. Beside it you get one response set by your financial
regulation law and up to four more, depending on your technology and laws: an
emergency discount window (Central Banking), coordinated swap lines (Investment
Banks; not the treaty article), a fiscal stimulus (Keynesian Economics) and
emergency capital controls (Corporate Governance).

Each response adds back 3 to 12 cycle value and up to 3 momentum, but never lifts
either above where it stood before the crash.

Five responses are dashboard tools, and choosing one switches that tool on:

| Response | Tool it switches on |
|---|---|
| Activate the deposit guarantee scheme | Expand Deposit Guarantee |
| Direct development banks to crisis lending | Directed Credit: Infrastructure |
| Open the emergency discount window | Emergency Liquidity |
| Open-market operations and discount window | Open-Market Operations, or Emergency Liquidity where Open-Market Operations is closed |
| Impose emergency capital controls | Outflow Controls |

The tool costs what its own button costs and holds its points of [the
intervention budget](#the-intervention-budget) until you lift it, as if you had
pressed it on the dashboard. If the tool is already running, the response costs
nothing more. If the tool cannot be switched on, because you lack its technology,
your law locks it or you are short of points, the response is a one-off instead.
The central bank's own response includes the discount window, so under Central
Bank Independence the Discount Window response is not offered.

The other responses, and a tool response that falls back to a one-off, cost a
GDP-scaled treasury expense that fades over six months, put a modifier on your
country for a year, and radicalize some of the upper strata. They hold no
intervention points.

If your intervention budget goes negative, for example after a law downgrade,
the game lifts one of the five monetary interventions in External & Currency
each month, and then your other tools, the cheapest first, until the budget
balances. A notification names each tool as it goes. Lift a costlier
tool yourself if you would rather keep a cheap one. A Bank Holiday is left to
run out. In a month when something else has already lifted a tool, such as a
new banking law's cap on credit sectors or Emergency Liquidity winding down,
nothing more is lifted until the next month.

### Banking contagion

A crash can spread to any country whose financial cycle has started and that is
tied to the crashing one by a shared market, customs union, currency or border,
economic dependence, or more than 1% of its market's trade, production or
consumption. A country more than 20 times the crashing economy's size is
immune, and the limit applies at every step of a cascade, so a crisis wave
rarely climbs from small economies to large ones. Each exposed country has a
25% base chance to be reached, more when the source is at least your size, when
the ties are close and when the crash was severe.

A week later, the reached country's own bubble pressure (plus a bump for the
original crash's severity) decides whether it crashes outright or only suffers a
scare of −3 cycle value and −1 momentum. A country with a small bubble is mostly
safe, and one whose banks crashed in the last year, at home or by contagion, can
only take the scare. A scare event reaches you at most once every two years:
one that lands sooner passes with no event and no effect, and does not restart
the two years. A crash always reaches you. One that does crash passes contagion
on, so one crash can become a wave.

Command and cooperative economies are harder to infect. A Bank Holiday or a
banking union lowers the chance of catching a crash, and a Lender of Last Resort
guarantee makes an imported one start less deep. The contagion event lets you
shut your markets to protect domestic banks or keep them open at the cost of
more radicals.

## The banking panels

The journal entry and the Budget panel's Banking tab show the same overview and
sections, in the same order. The overview at the top is always shown: the four
bars, then six boxes, two to a row, each with its icon on the left and three
lines beside it: a caption, a word and a figure.

Hover a caption for what the term means, and hover the box for the reading in
detail; the cycle's tooltips also list what pushes it each month. Hover the word
for what that reading does: the phase's monthly modifiers (they differ for a
market, a command and a cooperative economy) and its crash risk, what a band of
momentum or bubble pressure means for the cycle and the crash roll, what the
stance and the price band put on your country, and what holds the budget's
points.

For the cycle value, momentum and bubble pressure, the third line is next
month's range (see [Cycle value, momentum and bubble
pressure](#cycle-value-momentum-and-bubble-pressure)), with a tooltip of its
own. With momentum Overheating the range has no top for the cycle value, which
reads "+4.2 or more", and no bottom for momentum; with momentum in Freefall it
is the reverse.

| Caption | Icon | Word | Third line |
|---|---|---|---|
| Cycle Phase | A bank front with a mark: arrows down in a Panic or Downturn, a level bar in Stagnation or Stable, arrows up from Expansion, and the bank gilded in a Boom or Frenzy | The phase | Next month's range for the cycle value |
| Momentum | An arrow, doubled from Collapsing and Surging outward | The momentum band | Next month's range for momentum |
| Bubble Pressure | Coins inside a bubble that grows band by band, its rim going from green to red, cracked at Severe | The bubble band | Next month's range for bubble pressure |
| Budget | A stack of gold tokens | How many intervention points your active policies hold | How many are free |
| Policy Stance | A tap: the more coins fall from it, the looser the stance, and a padlock at Very Tight | Very Loose, Loose, Neutral, Tight or Very Tight | The policy rate |
| Inflation | A price tag marked for the band, from a blue arrow down at Deflation to a flame at Very high; a wheelbarrow of banknotes at Hyperinflation | The price band, or Foreign money once you dollarize, or Set by plan in a command economy | Inflation over the past year |

Policy Stance appears only once you hold a dial, and Inflation only under the
full Banking System. A warning mark on the bubble means a crash is at its most
likely: the cycle value is 90 or more, or a Boom or Frenzy has momentum Surging
or Overheating. The words are colored by how far the reading is from calm: green
and white are safe, yellow and gold warn, and red marks an extreme (Panic,
Frenzy, Freefall or Overheating momentum, Severe bubble pressure). A Boom reads
blue.

In a market economy, while the warning mark is up and none of the four
[leaning tools](#leaning-against-a-boom) is running, a yellow Banking Crash Risk
High alert shows at the top of the screen. It goes as soon as one of them runs,
and a click opens the Banking tab.

Before your financial cycle starts, the overview has one box in place of the
bars, the cycle's three boxes and Budget: Cycle Phase reads Not Started, its
third line says how many of the two conditions you meet, and its hover lists
them with ticks. Active Policies and History wait for the cycle. Monetary Policy
and Available Interventions show their rows with every control grayed, under a
line that says why.

The cycle's phase also shows in the top bar, as its icon right after your
weekly balance, once your cycle has started. Hover it for the phase's
word and the same tooltip, with a crash-risk warning while that risk is high,
and click it to open the Banking tab.

Below the overview come four sections. Each heading opens or closes its
section:

| Section | Starts | Shows |
|---|---|---|
| Active Policies | Open | The tools in force, each with its point cost and a Disable button. |
| Monetary Policy | Open | Under the full Banking System, the rate, gold, the exchange rate, what borrowing costs and prices (see [Monetary policy under the full Banking System](#monetary-policy-under-the-full-banking-system)). Under Simplified, only the Open-Market Operations row, in a market economy. |
| Available Interventions | Open | Your economic system's other tools, in categories you can close one by one, each tool with its point cost and an Enable button. |
| History | Open | The charts in [Banking history charts](#banking-history-charts). |

The "?" at the right of the tab's header, and at the top of the journal entry, opens Banking's Help page, How Banking Works. It explains the cycle,
crashes and the intervention budget, and under the full Banking System the
policy rate and the stance, the mandates, gold and the peg, the exchange rate,
international arrangements, what borrowing costs and prices.

Hover a tool's name for what the tool does, its full name and what it
requires. A grayed button means you cannot use the tool now, and
its tooltip says why. Enabling a tool moves it to Active Policies. Some rows
carry a shortened name: under Directed Credit each row names only its sector,
and Counter-cyclical Buffer stands for Enable Counter-cyclical Buffer. The
tables in this chapter use the full names.

### The intervention budget

The intervention budget is the pool of points your active policies hold. Your
financial regulation law gives 1 to 7 points, National Bank Established 1 more,
a power bloc's banking union 1 more, and leading a common currency up to 3 on
top of that (see [The Monetary Union principle
group](#the-monetary-union-principle-group)). The overview's Budget box shows how
many are in use and how many are free. Hover the free figure to see what each
grant adds and what each active tool holds.

Switching a tool on has a small price, the same for every tool you use from
cycle to cycle: 0.5% of pops radicalize, or, for Open-Market Operations, the
directed-credit sectors and Export Credit Facility, 0.2% of GDP comes out of the
treasury. Lifting the tool costs nothing, so neither does a lift forced by a law
change or by the tool's own conditions ending. Expand Deposit Guarantee works
the other way round: 2% of pops turn loyalist when you expand it and 2.5%
radicalize when you withdraw it, so a round trip nets the same 0.5%. Moral
Suasion costs nothing either way.

The four crisis tools (Bank Holiday, Emergency Liquidity, Asset Relief and
Bail-in) have a larger price of their own, and Capital Controls costs infamy and
great-power relations. Sterilization and Emergency Import Financing also add a
weekly government expense while they run, a quarter of their monthly rate, so a
year costs 13 months' worth. It shows in the Budget panel under Banking, and
their tooltips show the current weekly cost.

### Market economy banking tools

A market economy has twenty-two tools under the full Banking System, seventeen
under Simplified. The leaning tools drain bubble pressure and cool a boom, the
credit tools feed growth, the crisis tools shorten a slump, and the foreign
capital tools manage gold and the exchange rate. The sections below say what
each group buys, what it needs and when it is worth its points. [Banking tool
list](20-appendix-reference-lists.md#banking-tool-list) gives every tool with its
category, points and requirements in one table.

Because momentum loses a tenth of itself each month, a steady push settles at
about ten times its monthly figure. A tool worth −0.05 momentum a month ends up
taking about half a point a month off the cycle value.

### Automatic interventions

The Interventions row at the top of Available Interventions is set to **Manual**
or **Automatic**. On Automatic your officials choose the tools for you by the
same rules an AI country follows, in any economic system. Each month they may
switch one tool on or off, depending on the phase, momentum, bubble pressure,
your laws and your free points. The sections below say when the AI uses each
tool.

Automatic saves attention, not money. Each tool costs what its own button costs,
with no yearly limit, and in a deep slump that can include Asset Relief at 2.5%
of GDP. Your officials may also lift a tool you switched on yourself. The
[regulator](#the-regulator) stands aside while Automatic is on. Monetary policy
and the choices in banking events stay yours. Switching back to Manual leaves
the tools that are on running.

### Leaning against a boom

The four leaning tools in Prudential Regulation drain bubble pressure and slow
momentum every month they run. Switch them on once the cycle reaches Expansion
and bubble pressure starts to build. Lift them when it falls back to Stable: in
a slump they slow the recovery you want. The counter-cyclical buffer needs
International Exchange Standards; the other three are available from the start.

| Tool | What you gain each month | What you pay or give up |
|---|---|---|
| Moral Suasion | −0.15 bubble pressure, −0.02 momentum | 1 point and nothing else. |
| Raise Reserve Requirements | −0.9 bubble pressure, −0.04 momentum; under the full Banking System, half a point less inflation pressure | 2 points and 5% lower investment efficiency for capitalists. |
| Enable Counter-cyclical Buffer | −1.5 bubble pressure, −0.05 momentum | 2 points. Capitalists pay 1 point and shopkeepers 5 points less of their income into the investment pool. |
| Raise Margin Requirements | −1.2 bubble pressure, −0.05 momentum | 2 points and −1 standard of living for the middle strata. |

Measure them against the phases: Expansion adds 3 bubble pressure a month, Boom
4 and Frenzy 8. All four together drain about 3.75 and take 7 points, enough to
hold an Expansion's bubble steady but not a Boom's. Under the full Banking
System a Tight or Very Tight policy stance drains up to 3 more (see [Monetary
policy stance](#monetary-policy-stance)), so the rate and the tools together can
hold a Boom. In a Frenzy the bubble outgrows everything you can drain, so lean
early.

The AI uses Moral Suasion in an Expansion, reserve requirements and the buffer
from Expansion upward, and margin requirements in a Boom or Frenzy. It uses any
of them while momentum reads Surging or Overheating. It keeps the buffer, reserve requirements
and margin requirements until the cycle is back below Expansion and no longer
climbing, and drops Moral Suasion more freely, since switching it costs nothing.

#### The regulator

The Regulator row at the top of Prudential Regulation hands the four leaning
tools to a regulator, which switches them on and off for you by bubble pressure.
**Lean Early** switches on once bubble pressure has stood at 25 or more for 2
months, and lifts once it has stood under 10 for 3 months. **Crisis Only** waits
for 50 and lifts under 25. It switches on Moral Suasion first, then reserve
requirements, the buffer and margin requirements, one a month while the reading
holds, passing over any you lack the points or technology for, and lifts them
in the reverse order. It only lifts tools it switched on
itself, so a tool you switch on stays yours.

The regulator pays the same price you would: each switch-on but Moral Suasion
radicalizes 0.5% of pops. The **Yearly Budget** (4 by default, 0 to 12) caps how
many paid switch-ons it makes a year. Once the year's budget is spent, the row
says so and how many months are left, and the regulator switches nothing more on
until the year turns, though it still lifts tools. Switching the regulator off
leaves its tools running as your own.

### Directing credit into growth

Directed credit steers cheap loans to one sector. Each sector builds its
buildings 10% faster, pleases some interest groups and angers others, and adds
momentum and bubble pressure, so it belongs in a cycle at or below Stable, not in
a boom. Switching one on costs 0.2% of GDP from the treasury. Only one
sector runs at a time, two under Directed Credit & Development Banks, and
Prudential / Narrow Banking forbids them all. Electrification needs Rural
Electrification; the other four are available from the start.

The sectors are priced and built differently, so they are not interchangeable.

| Sector | Points | What you gain | Approve | Disapprove | Each month |
|---|---|---|---|---|---|
| Directed Credit to Infrastructure | 3 | Infrastructure buildings build 10% faster; infrastructure in every state +5%; decrees cost 10% less | Armed Forces +1, Trade Unions +1 | Industrialists −3 | +0.03 momentum, +0.1 bubble pressure |
| Directed Credit to Heavy Industry | 4 | Heavy industry builds 10% faster and runs at +5% throughput | Industrialists +2 | Landowners −3 | +0.06 momentum, +0.5 bubble pressure; greenhouse gas emissions +5% |
| Directed Credit to Agriculture | 2 | Farms, plantations and ranches build 10% faster; food security +5% | Landowners +3, Rural Folk +2 | Industrialists −3 | +0.03 momentum, +0.4 bubble pressure |
| Directed Credit to Armaments | 3 | Military industry and shipyards build 10% faster; military industry runs at +5% throughput; military goods cost 10% less | Armed Forces +3 | Intelligentsia −3 | +0.06 momentum, +0.05 bubble pressure |
| Directed Credit to Electrification | 1 | Power plants build 10% faster; electricity output +5% | Intelligentsia +2, Trade Unions +1 | Industrialists −3 | +0.04 momentum, +0.2 bubble pressure |

Heavy Industry is the strongest push and the one that overheats a cycle, so it
costs the most, adds emissions, and is the sector to lift first when the cycle
warms. Armaments pushes as hard with almost no bubble pressure, but it pays only
where you build or buy military goods. Infrastructure also adds little bubble
pressure and is the one to hold into a recovery, though it is a weak rescue in a
slump. Agriculture gives the least momentum for its bubble pressure, which is
why it is cheap. Electrification covers only power plants, which makes it the
cheapest sector and a modest one. Heavy Industry also builds high-tech industry
faster, because high tech is part of it.

Under Directed Credit & Development Banks the second sector has to fit in its 5
points. Electrification fits beside any sector, and Agriculture beside
Infrastructure or Armaments. A National Bank's sixth point adds Infrastructure
with Armaments, and Heavy Industry with Agriculture. Heavy Industry beside
Infrastructure or Armaments takes 7.

Export Credit Facility, listed under External & Currency, is the credit tool for
exporters. It gives +25% export advantage, +0.05 momentum and +0.15 bubble
pressure a month, for 2 points, 0.2% of GDP at the start and 2% less tax
collection while it runs. It needs Corporate Governance, and Prudential / Narrow
Banking forbids it.

AI countries direct credit in a Downturn, in Stagnation, or while a Stable cycle
has momentum Collapsing or in Freefall. They choose the sector by who governs: heavy industry
for Industrialists, agriculture for Landowners or Rural Folk, armaments for the
Armed Forces or in war, electrification for the Intelligentsia, infrastructure
otherwise. They pay the same points as you, so a sector they cannot afford is
not chosen. They lift it in a Panic or once a Stable cycle stops falling, and
run Export Credit Facility from Stagnation down.

### Pulling out of a slump

Six tools help in a Downturn or Panic: the four in Crisis Response, Expand
Deposit Guarantee from Prudential Regulation, and Open-Market Operations from
Monetary Policy. Some of the crash event's responses switch these tools on (see
[Responding to a banking crash](#responding-to-a-banking-crash)). Emergency Liquidity needs Investment Banks,
Asset Relief and Open-Market Operations Keynesian Economics, the bail-in
Globalization and the deposit guarantee Consumer Credit.

| Tool | What you gain | What you pay or give up |
|---|---|---|
| Declare a Bank Holiday | Falling momentum stops at once and cannot drop below 0 for 90 days. Crash likelihood −90% for those days, which keeps contagion out. If the banks stay shut the full 90 days, +1 momentum when they reopen. | 2 points; −20% services output and −5% tax collection while it lasts. Radicals: 5% of middle-strata pops, 3% of upper and 2% of lower, about 2.5 to 3% of your population. Only in a Downturn or Panic, and once in five years. Ending it early gives up the +1. |
| Emergency Liquidity Program | +12 cycle value at once, once per crisis, then −0.8 points of risk premium and +0.08 momentum a month. | 4 points; 1.2% of GDP when you open it, 1% refunded when you close it. +10 bubble pressure at once, with the +12, and +0.8 a month. Only in a Downturn or Panic. Closes itself, with the refund, once the cycle has held at Stable or above for 12 months. |
| Asset Relief Program | +0.3 cycle value a month. | 5 points; 2.5% of GDP at once; −5% tax collection and −5% bureaucracy; 3% of pops radicalize. |
| Bail-in Regime | +0.15 cycle value and −0.3 bubble pressure a month. | 3 points and nothing from the treasury: the banks' creditors take the losses. +0.1 point of risk premium, and 3% of upper-strata pops radicalize. |
| Expand Deposit Guarantee | −0.2 points of risk premium, +0.03 momentum and −0.2 bubble pressure a month. | 4 points. 2% of pops turn loyalist when you expand it; 2.5% radicalize when you withdraw it. |
| Open-Market Operations | +0.1 momentum a month and +5% services output. | 4 points and 0.2% of GDP at the start; +1.5 bubble pressure a month and, under the full Banking System, 1 point of inflation pressure, more while inflation is under target. |

A Bank Holiday is the first answer to a Panic: it stops the fall at once, holds
it while the banks are shut and keeps a trading partner's crash out, but you get
one every five years. It ends by itself after 90 days and the banks reopen with
+1 momentum. You can end it sooner to stop paying for it, but then the banks
reopen without the bounce.

Emergency Liquidity lifts the cycle most at once, but only the first time you
open it in a crisis: reopen it before the cycle has held at Stable or above for
12 months and you get neither the +12 nor the +10 bubble pressure. Closing it
hands most of its cost back, so close it once you are out of the slump, before
its bubble pressure feeds the next boom. If you leave it open, it closes itself,
refund included, after those 12 months. A deposit guarantee is cheap to open and
costly to withdraw, so keep it for a lasting slump.

In a Panic in a market economy, while neither the Bank Holiday nor Emergency
Liquidity is running and one of them is open to you (the holiday off its
cooldown, or Emergency Liquidity unlocked), a red Banking Panic alert shows at
the top of the screen. It goes once either runs.

Asset Relief Program and Bail-in Regime exclude each other. Asset Relief lifts
the cycle twice as fast, at 2.5% of GDP and a standing cost in tax and
bureaucracy; a bail-in costs the treasury nothing and angers the upper strata
instead.

Open-Market Operations is what is left when you can't cut any further: under the
full Banking System it needs Fiat Money or Digital Currency with your policy
rate at its floor. Its inflation pressure grows with the shortfall: 1 point with
inflation on its 2% target or above, half a point more for each point below, up
to 5 points from −6% down. A bank running its mandate also buys assets itself at
the floor (see [When the bank cannot cut](#when-the-bank-cannot-cut)); that adds
to this tool rather than replacing it.

The AI declares a Bank Holiday and opens Emergency Liquidity in a Panic, or in a
Downturn that is still falling fast. It expands the deposit guarantee in a
Downturn or Panic, uses Asset Relief or a bail-in from Stagnation down, and
uses Open-Market Operations at the rate floor in a slump or deflation. It keeps
each tool until the slump that prompted it is over, and lifts them as the cycle
climbs back to Stable and beyond. In default, or once its debt passes half its
credit limit, it leaves Asset Relief alone.

### Managing foreign capital and import credit

External & Currency groups Export Credit Facility and Capital Controls with
five monetary interventions. These five appear only under the full Banking
System. Each holds 2 points while it runs (Emergency Import Financing 3),
leaving fewer for deposit guarantees, domestic credit or crisis relief. Restrict
Speculative Inflows, Sterilization and the surrender requirement need your own
policy rate on a convertible Gold Standard or a floating currency; Limit
Foreign-Currency Borrowing and Emergency Import Financing need National Bank
Established, and Limit Foreign-Currency Borrowing is hidden while your currency
is held at par on metal. The tooltips show their current costs and
restrictions.

What the exchange tools do depends on your currency. On a convertible Gold
Standard with National Bank Established, the gap between your policy rate and
the World Rate moves gold in and out of the central bank's vault. On a floating
currency (Fiat Money or Digital Currency with a national bank, or a Gold
Standard whose convertibility is suspended) it moves the target your Exchange
Rate Index heads for instead (see [The exchange-rate index and capital
controls](#the-exchange-rate-index-and-capital-controls)).

On Commodity Money no rate of yours moves money across the border, so Capital
Controls does nothing there beyond its modifiers and the other three flow tools
are unavailable. Each tool's tooltip has an "On this currency" line that says
what it does on the currency you have, with the figure it changes now and with
the tool.

| Intervention | What you gain | What you pay or give up |
|---|---|---|
| Capital Controls | Your interest rate moves a quarter as much money across the border, in or out. On gold the World Rate Gap counts at a quarter, both for the gold it moves and for the Peg Confidence a low rate drains; on a floating currency the rate's push on the exchange rate falls to a quarter. Under a treaty peg, an overvalued peg loses a quarter as much Peg Confidence. | Infamy and great-power relations when imposed, 100 influence and −5% bureaucracy while it runs, and a step of Trapped Capital for each peacetime year it stays on. It does nothing for a currency distrusted for its inflation or its debts. |
| Restrict Speculative Inflows | Money drawn in by a rate above the world's arrives at half speed, and money leaving is not slowed. On gold it halves the gold, and so the Borrowed Gold, that a high rate brings in; on a floating currency it halves the rise a high real rate gives the exchange rate. | −3% bureaucracy and slightly slower credit growth. Bubble pressure also falls. On gold the vault fills more slowly. |
| Sterilization | Money crossing the border moves prices at home less. On gold it removes 75% of the inflation pressure from incoming gold; on a floating currency the exchange rate moves toward its target at half speed, up or down, so a fall reaches prices more slowly and a rise reaches exporters more slowly. | 0.01% of annual GDP a month, charged weekly as a government expense, with slightly slower credit growth and less bubble pressure. On gold, foreign lenders retain their claims on the vault, and outgoing gold still causes deflation. |
| Limit Foreign-Currency Borrowing | Gradually reduces the risk premium caused by a currency below par, reaching half that component after about 24 months. On metal your currency stays at par unless you devalue, so the tool is hidden there. | Adds 0.25 percentage points of risk premium while active and slows credit growth. Protection takes time to build; it also takes about 24 months to disappear after you lift the limits. |
| Foreign Exchange Surrender Requirement | Exporters must sell what they earn abroad to the central bank. On gold the treasury buys gold for the bank with it, without adding Borrowed Gold that foreign lenders can withdraw; on a floating currency the earnings hold up the currency, lifting the target your exchange rate heads for by up to 4 points. | −10% export advantage and −3% bureaucracy. On gold, the cash spent on reserves: purchases stop at the vault's capacity and cannot exceed available cash. On a floating currency no cash is spent, but the stronger currency costs a further 1.25% export advantage a point. |
| Emergency Import Financing | +15% import advantage while a financial crisis lasts. | A weekly government expense of a quarter of the monthly rate: initially 0.05% of annual GDP a month, rising to 0.10% after 12 funded months. Holds 3 intervention points. |

Surrender purchases depend on your market's exports. The monthly cap is 0.05%
of annual GDP when export reliance is above 30%, half that amount above 10%,
and a quarter with any smaller positive share. A market with no exports buys
nothing. Cash needed for the other funded interventions reduces what you can
spend on these purchases. On a floating currency the same bands set the lift:
4 points above 30%, 2 above 10%, 1 below, and none without exports.

Emergency Import Financing is available during a Downturn or Panic, a gold
crisis with Peg Confidence at 40 or below, or hyperinflation. War alone does not
qualify. It supports imports generally; it does not guarantee supplies or get
ships through a blockade. The tool ends when the crisis passes or you cannot
fund it. Each inactive month removes one month of its accumulated surcharge;
switching it off and back on does not reset the cost.

Sterilization ends if the treasury cannot cover a month of it. The surrender
requirement's purchases stay monthly: the treasury pays the same day, and the
same sum, as the vault receives. Restrict Speculative Inflows, Sterilization and
the surrender requirement end when your rate no longer moves money across the
border: on Commodity Money, or without a national bank setting your own rate.
Moving between gold and a floating currency, by suspending convertibility for
instance, changes what they do but does not lift them.

Limit Foreign-Currency Borrowing is lifted when your currency comes to be held
at par on metal, and its protection then unwinds as after any repeal. Other
tools are lifted when their law or monetary requirements no longer hold.
Restrict Speculative Inflows and the surrender requirement share Capital
Controls' wartime exception to restrictive financial regulation laws.

The AI restricts inflows when positive rate pressure accompanies an Expansion
or hotter cycle, and sterilizes when gold is arriving during those phases or,
on a floating currency, when its exchange rate still has 8 points or more to
move. It uses borrowing limits when the Exchange Rate Index is below 95,
surrender requirements when its vault is less than half full and it has cash
or, on a floating currency, when the index is below 95, and import
financing during a financial crisis. It favors lifting each tool when those
reasons end.

### Command economy and cooperative tools

Under Command Economy the cycle measures planning strain, and the panels offer
eight planning tools plus two transfers, which have a Transfer button and no
point cost. Under Cooperative Ownership it measures the balance between what
worker-owners pay themselves and what they reinvest, and there are eight council
tools. Changing economic system switches the old system's tools off. An open
Emergency Liquidity Program still refunds 1% of GDP when that closes it.

Switching a planning or council tool on costs 0.5% of pops radicalized, as in a
market economy, and lifting it costs nothing. The three one-point tools cost
nothing either way. Five tools pay with one stratum instead, 2.5% radicalized on
one switch and 2% turned loyalist on the other, so a round trip nets the same
0.5%: Production Target Reduction and Administrative Performance Campaign (upper
strata), Dividend Restraint Resolution (middle) and Consumption Ceiling
Resolution (lower) radicalize when you switch them on, and Mutual Aid Fund
Deployment (lower) wins loyalists when you deploy it.

| Economy | Category | Tools (points) |
|---|---|---|
| Command Economy | Plan Management | Emergency Plan Revision (3), Production Target Reduction (2), Plant Consolidation Order (2) |
| Command Economy | Allocation & Supply | Emergency Resource Allocation (3), Strategic Material Stockpile (2), Central Distribution Upgrade (4) |
| Command Economy | Administration | Administrative Performance Campaign (3), Inter-Sectoral Coordination Protocol (1) |
| Command Economy | Investment Pool Transfers | Capital Injection moves 0.2% of GDP from the treasury into the investment pool. While private projects are queued, the pool then spends about a 24th of itself a week, and the treasury keeps topping it up as State Investment Funding. Capital Withdrawal moves 0.2% of GDP back, or the whole pool if it holds less |
| Cooperative Ownership | Surplus & Reserves | Dividend Restraint Resolution (2), Mutual Aid Fund Deployment (4) |
| Cooperative Ownership | Investment & Credit | Collective Capital Investment Plan (4), Cooperative Credit Union Expansion (3) |
| Cooperative Ownership | Council Direction | Federation Council Advisory Directive (1), Consumption Ceiling Resolution (2) |
| Cooperative Ownership | Membership Mobilization | Worker Solidarity Campaign (1), Worker Buyout Facilitation (3) |

### Banking history charts

The History section starts open in both the journal entry and the Banking tab.
It charts the last 1 Year, 5 Years or 20 Years month by month: Banking Cycle
Value, Banking Momentum, Bubble Pressure, Policy Rate and Rate Paid on Debt, plus
Inflation and the Exchange Rate Index under the full Banking System. Markers
flag policy changes, including tools a change of economic system switches off,
and crashes, including imported ones. Hover a bar for that month's phase or
band and the policies switched on or off. History is kept for the player and
for major powers and above.

## Financial regulation laws

The Financial Regulation law group sets how volatile your banking system is, how
likely it is to crash, how large your intervention budget is, which tools you
may use and which response the crash event offers.

| Law | Unlocked by | Points | Volatility | Crash likelihood | Locks |
|---|---|---|---|---|---|
| Unregulated Banking | default | 1 | +50% | +25% | Capital Controls, Asset Relief Program |
| Free & Mutual Banking | Postal Savings | 3 | – | −10% | Capital Controls, Asset Relief Program |
| Universal Banking (Light Prudence) | Central Banking | 4 | +10% | – | Capital Controls, Asset Relief Program |
| Prudential / Narrow Banking | Modern Financial Instruments | 7 | −60% | −50% | Open-Market Operations, all directed credit, Export Credit Facility |
| Directed Credit & Development Banks | Central Planning | 5 | −20% | −20% | none (two credit sectors) |
| State-Owned Banking | needs Command Economy | 7 | −35% | −35% | Capital Controls, Asset Relief Program |
| Central Bank Independence | Keynesian Economics, with National Bank Established | 7 | −10% | – | Capital Controls |

The capital-controls locks in the table also apply to Restrict Speculative
Inflows and Foreign Exchange Surrender Requirement. All three are allowed in
any war and lifted when it ends if your law forbids them. The laws also have
effects outside the cycle, listed in their tooltips, and these apply under every setting of the Banking System rule,
Disabled included: Urban Center throughput, the investment pool, innovation and
government dividends. Central Bank Independence, for one, strengthens your
economic defense against covert operations (see [Covert
defense](11-influence.md#covert-defense)).

The National Bank law group decides whether you have a central bank. National
Bank Established (Central Banking) adds an intervention point and the National
Bank institution, and gives you a policy rate under the full Banking System.
Most countries start in 1836 with Unregulated Banking, Commodity Money and no
national bank. Britain starts with Universal Banking (Light Prudence), a
national bank and the Gold Standard; France, Sweden and the Netherlands with
Universal Banking and a national bank; Austria and Denmark with a national bank;
and the United States with Free & Mutual Banking.

## Monetary policy under the full Banking System

With the rule on Enabled, every country runs the monetary model from 1836,
whether or not its financial cycle has started. A dial needs a National Bank,
not the cycle, so you can have one, or a pegged currency, before the cycle
starts. Until then the Monetary Policy section is read-only: it shows every
reading, but its controls are grayed, and your central bank runs the Dual
Mandate (under Central Bank Independence, the mandate its act names). The
controls open when the cycle starts.

The Monetary Policy section's rows are grouped under The Rate, Gold and the Peg (on a gold standard with a dial),
Exchange Rate, International Arrangements (while you are anchored, party to a
monetary treaty or in a bloc with a Monetary Union principle), What Borrowing
Costs and Prices. International Arrangements can be closed on its own, since in
a monetary union it lists every partner and member. Hover a row's label for what the term means and the row for
its reading and what moves it; the Help page has the rules behind each
group. Each mandate button says what its rule does. Your Policy Stance and price band are in the
overview, with the policy rate and the past year's inflation under them.

![The Monetary Policy block of the banking dashboard: the rates with the Rate Target stepper and the central bank's delegation and mandate, the exchange rate, the international arrangements, what borrowing costs, and prices.](images/banking_rate.png)

### Who sets the policy rate

You have a dial, a policy rate of your own, with National Bank Established and a
currency law of Commodity Money, Gold Standard, Fiat Money or Digital Currency,
unless you run a Command Economy, have dollarized, or tie your currency to
another country's. Everyone else still has a rate, and the Monetary Policy
section says why it is out of your hands: without a national bank or under
Decentralized Cryptocurrency it is the world rate plus expected inflation plus a
point, a command economy's is fixed at 3%, and an anchored country takes its
anchor's.

### Rate target, delegation and mandates

You choose a Rate Target, the stepper labeled Target beside your Policy Rate,
and each month the policy rate moves a sixth of the distance toward it, never
less than a third of a point; Digital Currency doubles both. The distance it
counts is at most how far inflation is from its target, so with inflation on
target the rate moves a third of a point a month however far you set the
target, and a small change of course takes months. A bank chasing a runaway
inflation from 25 points off covers most of the way in about a year. Click the
stepper for a point, Ctrl-click for a tenth,
Shift-click for the limit of your currency law. Changes are free and have no
cooldown.

You start with the dial delegated: the central bank sets the target every month
from its mandate. Take Control and Delegate switch between you and the bank,
free of charge. Command Economy has no dial; when you leave it, the rate goes back
to whoever held it before.

| Mandate | What the bank does |
|---|---|
| Inflation Targeting | Raises the rate more than a point for each point of inflation above target, and leaves the financial cycle to prices, so booms run further and slumps go deeper before it acts. Lenders believe it most, which holds expected inflation nearer the target |
| Dual Mandate | Reacts to inflation as hard, and also leans fully against where the cycle is heading. Every bank starts on it |
| Growth | A quarter point looser at target, half as responsive to the cycle, and blind to inflation below 4% |
| Peg Defense | Holds the world rate, up to a point above while gold is short, and ignores the domestic cycle; convertible gold standard only |

A mandate-run bank cuts at least a point a month (two under Digital Currency)
once the cycle falls into Stagnation or worse.

A new mandate takes effect at the next monthly update, and is then fixed for a
year. Lenders price a looser rule at once: for each step from Inflation
Targeting to the Dual Mandate to Growth, expected inflation rises by half a
point and the Looser Mandate modifier adds half a point of risk premium, fading
over two years. A tighter rule earns nothing at once, and Inflation Targeting's
extra credibility takes two years to build and is gone the month you leave it.

Lenders also remember how your government has treated its bank. Where the bank
sets its own rate, affirming its independence in the Central Bank Independence
Debate builds credibility, which holds expected inflation nearer the target.
Overriding the bank there, and each step of loosening the mandate, spends it.
The record fades by half in about six years, and at its best or worst it is
worth about a step of law: it adds up to 0.15 to the credibility your laws give,
or takes up to 0.15 away.

An AI bank moves to Growth at war, unless its country is deep in debt, and back
to the Dual Mandate in peace or once the debt is high. It waits out the same
year between changes.

Central Bank Independence makes delegation permanent, and you no longer set the
rate or print money. Lenders reward it. Your credit
standing improves by half a point and its floor drops from 0.5 to 0.25 points,
and the bank's estimate of what your economy can bear (see [Monetary policy
stance](#monetary-policy-stance)) errs by less. Each level of the National Bank
institution adds a tenth of a point of Inflation Anchoring, which absorbs that
much standing wage and price pressure.

Under Central Bank Independence the mandate is an act on the law rather than a
dashboard choice: the Inflation Targeting Act or the Dual Mandate Act. When the
law has no act, because it has just passed or an act was repealed, the event
What the Bank Is For asks you to pass one. The Industrialists gain approval for
the Inflation Targeting Act and the Trade Unions for the Dual Mandate Act, and
each loses it when the other's act passes. An interest group can also sponsor an
act while the law is debated, and the Central Bank Independence Debate's
compromise passes the Dual Mandate Act.

The bank moves to the act's mandate 12 months after it passes. The dashboard
shows the act in a Mandate by Law row in place of the mandate buttons, and a
Takes Effect In row counts the months down. To change the act, repeal it in the
law panel, which needs an interest group in government that opposes it. By
default the Trade Unions and Rural Folk oppose the Inflation Targeting Act, and
the Industrialists, Petite Bourgeoisie and Intelligentsia the Dual Mandate Act.

On a convertible gold standard an independent bank defends the peg whatever its
act says. AI countries pass and follow acts the same way, so an independent AI
bank does not loosen for a war.

### When the bank cannot cut

A rate on its floor can't fall further, and a deflation can hold it there. Every
mandate asks for far less than the floor allows, and falling prices keep the
real rate high even at −3%, so the Policy Stance can read Neutral while prices
fall. A bank that runs its mandate, whether delegated or independent, carries on
cutting on paper. It works out where it would put the rate if there were no
floor, and buys assets on its own account for the difference. Each point it
would cut below the floor adds 1 point of inflation pressure, up to 5 points
at 5 points below, on top of Open-Market Operations.

The purchases grow and shrink at the speed the rate moves: up to a sixth of
the distance a month and at least a third of a point, doubled under Digital
Currency, and at least a point a month while the bank cuts with the cycle in
Stagnation or worse. They never start or stop all at once. When the
bank's rule asks for a higher rate again, the purchases wind down first, and the
rate leaves the floor only once they reach zero.

The mandate decides when the bank buys:

| Mandate | Buys assets |
|---|---|
| Inflation Targeting, Dual Mandate | Only while inflation is under its 2% target. Once inflation reaches 2%, it winds the purchases down. |
| Growth | Whenever its rule asks for a rate below the floor, including a slump with inflation on target. |

The purchases cost no intervention points and no money, and you don't switch
them on. While there are any, an Asset Purchases row below Price Pressure shows
how much they add, together with Open-Market Operations, and its tooltip gives
the rate the bank would set without the floor. They need Fiat Money or Digital
Currency. A dial you set by hand gets none of them, because you have Monetize
Deficit instead; while your rate is on its floor and prices are falling, the
Delegation tooltip reminds you that a delegated bank would buy. AI countries
are always delegated, so they get the purchases too.

Under Central Bank Independence you can't print for the treasury, so a long
deflation leaves you the bank's purchases, Open-Market Operations and a budget
deficit above 1% of GDP, which adds a little pressure of its own. Together the
two purchases can add up to 10 points of pressure in a deep deflation. Switch
Open-Market Operations on as soon as the rate reaches its floor: under Fiat
Money a Panic with prices falling 10% a year holds the real rate near +10%, and
climbing out of it still takes two to three years. Leaving independence for Monetize Deficit is
possible but costly: you lose its credit-standing bonus and some of the
intervention budget.

### Monetary policy stance

Policy Stance reports your rate as Very Loose, Loose, Neutral, Tight or Very
Tight against what your economy can bear. The loose bands add momentum and
bubble pressure every month, and the tight bands drain them. What the economy
can bear is hidden even from your bank, and the band is the bank's estimate, so
stepping the dial will not find the exact turning point.

An old population lowers the rate your economy can bear, so the same rate is
tighter in an old country than in a young one. The effect starts once a tenth of
your people are 65 or over and reaches its full 2 points at about 27%.

The push is capped unevenly. On the loose side it tops out at about +0.25
momentum and +1.5 bubble pressure a month, so loosening much further adds
nothing to the cycle. On the tight side it goes to about −0.5 momentum and −3
bubble pressure a month.

Six months on the tight side bring Tight Money Politics (Landowners and Petite
Bourgeoisie approve; Industrialists, Rural Folk and Trade Unions disapprove),
and six months on the loose side bring Cheap Money Politics, the reverse. Both
fade after a return to Neutral.

### What your government pays to borrow

Rate Paid shows the yearly interest on your debt. It adds up the market yield
(the higher of your policy rate and the Reference Rate plus expected
inflation), your credit standing and your risk premium, less the inflation that
actually happened, and never falls below 0.5%.

Credit standing is what your country is: rank, finance technologies and a stock
exchange, institutions, your courts (the Judiciary law and Judicial
Independence) and currency credibility. It cannot go below its floor of 0.5
points, which Central Bank Independence lowers by 0.25 and Machine Learning and
Universal Digital Identity by 0.1 each. Risk premium is what is happening: the
cycle phase, crisis tools, banking events, bankruptcy, a debt load past a
quarter of your credit limit (up to +4 points at the limit), expectations that
have strayed from target, money printing and a weak currency.

The Reference Rate is 3% for every country, 2.5% once any great power has
Macroeconomics and 2% once one has Globalization. The World Rate is the real
interest rate of the great powers that set their own; gold flows and exchange
rates are measured against it.

### Inflation and price bands

Inflation shows what prices did over the last year, and Expected Inflation what
lenders and workers assume they will do. A loose stance, a boom, deficits, money
printing, costlier goods and imports, and inflowing gold push it up, as do the
Wage Pressure of your labor and welfare laws and any other standing Inflationary
Pressure, such as a devaluation. A deficit adds at most 1.5 points of pressure
(3 at war), and none in default or once dollarized, when nobody lends to cover
it. Above 8% inflation, the wage pressure of your labor and welfare laws counts
twice.

A slump pulls inflation down. Under Fiat Money or Digital Currency, Stagnation
pulls it half a point below where it would otherwise settle, a Downturn 2 points
and a Panic 4, and inflation closes most of that gap within a year. A Downturn
alone outweighs the wage pressure of all your labor and welfare laws together, so
prices slow through a recession and your bank can cut instead of holding its rate
up against inflation. On metallic money and under Decentralized Cryptocurrency,
prices already rest near zero and the pulls are 0.3, 0.8 and 1.5 points; more
would hold them in Deflation. A dollarized economy takes the same smaller pulls,
though its prices rest near the 2% target of the money it adopted.

Every country starts on metallic money, Commodity Money or the Gold Standard,
and there expected inflation is fixed at 0%: money redeemable in metal promises
stable prices, lenders take the promise at face value, and the money itself
pulls inflation back toward zero. Expected inflation sets the floor under your
borrowing, so on metal any inflation erodes your debt and any deflation adds to
it.

Fiat Money and Digital Currency replace that promise with the bank's inflation
target of 2%. Expected inflation then follows actual inflation, pulled toward
the target the more lenders trust the bank: most under Central Bank
Independence, less when you delegate the dial, less again when you set it
yourself, and least under State-Owned Banking. That trust wears away as
inflation strays from the target and is gone 10 points from it. Expectations
adjust twice as fast under an independent bank, and only inflation that lenders
did not foresee erodes your debt.

Inflation puts you in one of six price bands, each a modifier on your country;
the overview's Inflation icon shows which. You leave a band only once inflation
is a quarter point past its edge. Above Stable prices, each band is worse than
the one below on every count; the modifier's tooltip gives the figures.

| Band | Inflation | Main effects |
|---|---|---|
| Deflation | below −1% | Momentum drains; Rural Folk and Trade Unions disapprove |
| Stable prices | −1% to 3% | None; labor laws pay the Real-Wage Dividend |
| Elevated | 3% to 8% | Lower strata expect more; Petite Bourgeoisie disapprove | <!-- style: allow ai-vocab -->
| High | 8% to 20% | Tax waste, weaker investment, more interest groups disapprove |
| Very high | 20% to 50% | Less minting, and bubble pressure builds |
| Hyperinflation | 50% and up | The hyperinflation crisis fires |

The Real-Wage Dividend turns your labor laws' wage pressure into a lower
standard-of-living expectation for the lower strata (see [Economy and
construction](03-economy.md)) and a little momentum, while prices are stable.
Command and dollarized economies never get it.

### Monetizing the deficit

Monetize Deficit, from 0 to 3, has your national bank print money for the
treasury. Each level mints about 1% of a year's GDP before minting bonuses (the
same ones as for [seigniorage](#the-monetary-union-principle-group)), adds about
2.5 points of inflation pressure and half a point of risk premium. It needs Fiat Money or
Digital Currency and a bank that takes instructions, so Central Bank
Independence, Command Economy, dollarization and an anchored currency rule it
out. An independent bank still buys assets by itself in a deflation (see [When
the bank cannot cut](#when-the-bank-cannot-cut)). The Sovereign Debt Scare's
central bank option adds one level for a year (see [Banking
events](#banking-events)).

### Currency regimes and the policy rate

Your Monetary Policy law sets the dial's range.

| Currency law | Unlocked by | Rate range | Notes |
|---|---|---|---|
| Commodity Money | default | World rate −1 to +3, with a national bank | Prices that outrun the world's are pulled back down; fixed at par |
| Gold Standard | Central Banking | 0% to 15% | A point off credit standing; gold reserve; Peg Defense; fixed at par |
| Fiat Money | Keynesian Economics, with National Bank Established | 0% to 60% | Open-Market Operations and money printing; floats |
| Digital Currency | Universal Digital Identity, with National Bank Established | −3% to 60% | As Fiat, and the rate moves twice as fast; floats |
| Decentralized Cryptocurrency | Cybersecurity | no dial | Borrows at the world rate plus a spread; floats |

### Gold reserves and the run on the vault

A gold-standard country with a dial gets a Gold and the Peg group in the
Monetary Policy section. The Bank's Gold is the central bank's vault, not your
treasury. Each point your rate sits above the World Rate draws in gold worth
0.2% of GDP a month, and each point below sends as much out. Gold drawn in is
Borrowed Gold. It costs your budget nothing, but it leaves first, at double
speed, once your rate is no longer above the world's. What the high rate costs
you is a tighter Policy Stance and costlier borrowing for your government.
Recapitalize the Bank moves a tenth of the reserve's limit from treasury to
vault, in cash, for good.

Peg Confidence (0 to 100) reacts to your rate while the vault is under a tenth
of its limit:

| While the vault is low | Peg Confidence a month |
|---|---|
| Each point your rate is below the World Rate | −3 |
| Downturn or Panic | −2 |
| Debt at half your credit limit or more | −2 |
| Rate at or above the World Rate | +2 (+1 at 70 or more) |

With more gold in the vault, it recovers while your rate is at or above the
world's and no Borrowed Gold is leaving. Borrowed Gold leaves only once your
rate is no longer above the world's, so a bank holding its rate above the World
Rate keeps recovering while it draws gold in. The lower confidence is, the
faster it comes back:

| Peg Confidence | Recovery a month |
|---|---|
| Under 40 (Doubted) | +3 |
| 40 to 69 (Watched) | +2 |
| 70 or more (Trusted) | +1 |

An overvalued currency drains it at any time and stops the recovery. So does a
deep slump: a Downturn or Panic while your Policy Stance reads Tight or Very
Tight costs 3 a month however full the vault is, because the peg is holding your
rate up while the economy sinks. From full confidence that reaches 20 in a little
over two years. Peg Defense holds the World Rate whatever the cycle does, so a
bank left on it rides a long slump down to the run unless you cut the rate and
pay for it in gold. At 20, The Run on the Vault fires:

| Option | Effect |
|---|---|
| Defend the peg: "Raise the rate until the gold comes back." | For a year the rate target stays at least 4 points above the World Rate; Peg Confidence +40 |
| Suspend convertibility: "Suspend payment in gold. For the duration." | Five years as a paper currency with a free rate; +2 points of risk premium for five years; gold's credit-standing bonus lost for ten, or until you leave gold; then the choice below |
| Devalue: "The peg holds. The price of gold does not." | The vault gains 15% of its limit, Peg Confidence resets to 50, the exchange-rate index drops to 88 and recovers over five years; prices rise; the great powers resent it |

When the five years are up, The Suspension Lapses asks what the currency is now.
The currency stays suspended until you answer; left unanswered for three months,
the event restores convertibility by itself:

| Option | Effect |
|---|---|
| Restore convertibility | Back on gold at the old parity; Peg Confidence starts at 50 |
| Keep the paper | Fiat Money becomes law at once, ending any currency law you were enacting; the lost credit-standing bonus stops counting against you. Needs Keynesian Economics and National Bank Established, and a currency of your own; grayed out otherwise |

### The exchange-rate index and capital controls

The Exchange Rate Index is your currency's real value to foreigners, where 100
is par. On Commodity Money and the Gold Standard your currency is fixed at par
and the index moves only after a devaluation. The pressure that would move it
shows up as overvaluation instead, which pulls prices down on commodity money
and drains Peg Confidence on gold.

Fiat Money, Digital Currency and Decentralized Cryptocurrency float, and nobody
sets the index: it moves between 50 and 150, drifting toward a target that
rises when your real interest rate beats the World Rate and falls when your
inflation runs above the world's (running below it does not raise it), when
lenders charge you a risk premium, or
when events knock it; the tooltip lists each term. The Foreign Exchange
Surrender Requirement adds up to 4 points to the target, and Sterilization
halves the speed at which the index closes on it. Every point below par
gives +1.25% export advantage and −1.25% import advantage, and above par the
reverse. A weak currency adds risk premium, and a fall below its three-year
average raises prices for a while.

When other countries are in distress, a great power whose own money nobody is
worried about becomes a safe haven: its risk premium is under 1%, it doesn't
peg to another currency, and its banking cycle isn't in Downturn or Panic. The
money fleeing the distressed countries lands on the havens in proportion to
their GDP. It raises a floating haven's exchange-rate target by up to 10 points, and the
Safe-Haven Inflow modifier on the Banking entry takes up to 1% off its risk
premium and adds up to 0.5 bubble pressure a month. In a world-wide crisis, the
havens' own boom is worth watching.

Capital Controls, an External & Currency tool for 2 points, cut to a quarter
how far the gap between your rate and the world's moves money across the
border, in or out: the exchange rate on a floating currency, gold and Peg
Confidence on the Gold Standard. Each peacetime year
they stay on adds a step of Trapped Capital, up to five, costing Industrialist
and Petite Bourgeoisie approval and investment efficiency. The count freezes in
a war or crisis and fades after the controls come off.

### Hyperinflation and dollarization

When inflation reaches 50%, Not Worth the Paper offers three answers. Bond
fortunes vanish whichever you choose: every state's Dynastic Wealth ([Who
inherits](06-politics.md#who-inherits)) falls 5 when the crisis fires.

| Option | Effect |
|---|---|
| Currency reform: "Call in every note. We begin again." | Inflation and expectations reset to 5%; printing stops; the investment pool is wiped out; Dynastic Wealth falls 5 more; middle and upper strata radicalize; Currency Reform adds 5 points of risk premium for ten years |
| Dollarize: "Let them keep the foreign money. They already have." | A Dollarized Economy: inflation drops to the bank's target, but the dial and money printing are gone and minting falls 75%. Enacting any monetary law brings back your own currency, with inflation at 5% and ten years of Currency Reform; Command Economy ends it free. An AI country does the same by itself after ten years with no war and no default |
| Wait: "It will pass. Everything passes." | Nothing; if inflation is still 50% or more in two years, the crisis fires again and takes another 5 |

### Monetary treaty articles

Five treaty articles tie money or debts across borders; all need the full
Banking System (treaties in general: [Diplomacy](09-diplomacy.md)).

A pegged country is anchored. It has no dial and prints no money: its policy
rate is the anchor's plus a spread, its exchange rate is the anchor's, and it
gets up to 80% of the anchor's credibility. It keeps its own inflation and
banking cycle; when its inflation runs ahead of the anchor's, the difference
shows as overvaluation, which drains Peg Confidence. While overvaluation stays at
5 points or less, confidence recovers on the same schedule as a gold peg's: +3,
+2 or +1 a month by band.

| Article | Unlocked by | What it does |
|---|---|---|
| Currency Peg | International Exchange Standards | The weaker party pegs to the stronger at the anchor's rate plus half a point, and its credit standing improves |
| Swap Line | Macroeconomics | Lowers the recipient's risk premium and steadies its peg; in a financial crisis it borrows from the provider, up to the line's agreed size, repaid interest-free |
| Lender of Last Resort | Intergovernmental Organizations | Halves the ward's debt-load premium, or less under a smaller agreed cover; if the ward defaults, the guarantor pays out or reneges at a cost in infamy and prestige |
| Imposed Currency Peg | International Exchange Standards | A peg at the anchor's rate plus a point, with no credit benefit and −10 legitimacy, that the pegger cannot break |
| Debt Receivership | International Exchange Standards | The debtor pays the creditor an agreed 0.05% to 0.3% of GDP a month (0.1% unless changed), with −10 legitimacy, until its debt stays low for 12 months |

The last two are hostile: a larger power can demand them only of a country in
default. If the stronger party leads a power bloc, each article also gives it
leverage generation over the weaker, from 150 to 500 by article, which builds
the Leverage Advantage it needs to invite that country into its bloc (see [Other
power bloc changes](09-diplomacy.md#other-power-bloc-changes)). Bloc or not, the
stronger party also builds Involvement in the regions where the weaker is local:
up to 2,000 from either peg or a receivership, and 1,000 from a swap line or a
guarantee (see [Treaty articles](09-diplomacy.md#treaty-articles)).

A country may receive only one swap line at a time. A treaty pegger at Peg
Confidence 20 gets The Peg Under Siege: impose capital controls for a year (+40
confidence), break the peg by leaving the treaty, or re-peg lower. AI countries
look for a swap line when their peg wobbles and a guarantee when heavily in
debt, and are reluctant to peg their own currency.

Each side signs for its own reasons:

| Article | Why the weaker side takes it | Why the stronger side agrees |
|---|---|---|
| Currency Peg | A small economy that trades mostly inside a bigger country's market, or a fiat currency whose bank commands little trust (a rate set by hand, State-Owned Banking, inflation running high). It borrows more cheaply and takes on the anchor's credibility, but gives up its dial and money printing, and suffers when its inflation outruns the anchor's. | A great or major power, or a market leader, drawing trading partners into its monetary orbit at no risk to itself: up to +10% prestige, by the share of world GDP pegged to it (half at 10%), better relations, and cheaper borrowing as more of the world's GDP pegs to it, in credit standing or, once its standing is at the floor, in risk premium. A bloc leader also gains 200 leverage generation over the pegger. It pays the article's upkeep. |
| Swap Line | A country with high borrowing costs, a shaky gold peg or a habit of financial crises: −1 point of risk premium at once, +2 Peg Confidence a month, and credit in a crisis, repaid afterwards, up to the line's size: 0.5% to 5% of its GDP, set in the draft (2% unless changed). | A larger economy backing a partner cheaply: prestige by the partner's share of world GDP, up to +15% from all its lines and guarantees together (a line counts half), better relations, and as a bloc leader 150 leverage generation over the partner, for extra risk premium in proportion to the partner's size (a sliver when a great power backs a minor) and to the line's size against 2%, and loans in a crisis. It pays the upkeep. |
| Lender of Last Resort | A heavily indebted country: its debt-load premium halves, imported panics start shallower, and a default brings a payout unless the guarantor refuses. Each payout makes the guarantee worth less. | A rich power sure of its ward: prestige by the ward's share of world GDP (about +2% for a ward with 1.5% of it), better relations, and as a bloc leader 300 leverage generation over the ward, for extra risk premium in proportion to the ward's size. On a default it pays 5% to 15% of the ward's GDP, or refuses at a cost in infamy, prestige, relations and its own borrowing costs. A cover of 25% to 100%, set in the draft, scales the ward's relief, the extra risk premium and the payment alike. |
| Imposed Currency Peg | Nothing it would choose: it is forced on a country in default. | A major power or better that wants a defaulted country's money tied to its own for good; a bloc leader also gains 400 leverage generation over it. |
| Debt Receivership | A defaulted country that needs cheaper credit more than it needs legitimacy, though it is usually forced. | A larger financial power facing a defaulted country: it collects the agreed share of the debtor's GDP each month until the debtor recovers, and takes on a little of its risk. A heavier payment slows the debtor's recovery and costs more infamy as a war goal. A bloc leader also gains 500 leverage generation over the debtor. |

### The Monetary Union principle group

A power bloc can bind its members' money together through the Monetary Union
principles. Each tier includes the ones before, and all need Central Banking.
The leader's column applies once at least one member has adopted its currency.

| Tier | Principle | Members | The leader |
|---|---|---|---|
| I | Monetary Cooperation | Every member gets half a swap line from the leader | Nothing |
| II | Common Currency | Members may adopt the leader's money: its rate with no spread, its exchange rate, +5% export and import advantage and 2 points more capitalists' investment-pool contribution | What its adopters get; seigniorage of up to 0.5% of its GDP a year before minting bonuses; up to 0.5 points off its risk premium; 1 intervention point |
| III | Fiscal Backstop | The leader is lender of last resort to every adopter | Up to 0.75% and 0.75 points; 2 intervention points |
| IV | Banking Union | Adopters get −25% crash likelihood and volatility, an intervention point and 1 point more pool contribution; needs Keynesian Economics | Up to 1% and 1 point; 3 intervention points |
| V | Reserve Currency | Adopters gain 5% more trade advantage, better credit standing and 2 points more pool contribution; needs Globalization | Up to 1.5% and 1.5 points; 4 intervention points; countries pegged to its money by treaty count toward its reach |

Leading costs risk premium: the leader backs every member, every adopter's debts
from tier III and their banks from tier IV, each in proportion to the member's
GDP beside its own. What it earns depends on its currency's reach, which grows
with the economies that use its money beside its own. Reach is a half when they
come to 15% of the leader's GDP and three quarters at 45%, so the first adopters
count most; the Monetary Union row's tooltip shows it.

Seigniorage and the cut in risk premium are the tier's figures times reach: at
tier V with a reach of a half, the leader mints 0.75% of its GDP a year and pays
0.75 points less. The cut is risk premium, not credit standing, so it counts
even for a country whose credit standing is already at its floor. A leader at
its floor also has the reserve-currency cut an anchor gets, since its adopters
count toward it as pegs do; it gets the larger of the two cuts, not both.

The seigniorage figures are before minting bonuses, which raise it as they
raise all your minting: 10% under Fiat Money or 25% under Digital Currency, and
10% for each of the five finance technologies from Banking to Modern Financial
Instruments, so up to 75% more. At tier V and full reach that is about 2.6% of
its GDP a year. Very High inflation takes 30 points off the bonus and
Hyperinflation 80. The Monetary Union row's tooltip gives the leader's
seigniorage in pounds a week, before the bonuses and with them.

The intervention points are room in [the intervention
budget](#the-intervention-budget) for more tools at once: under Central Bank
Independence, two of them keep the three two-point leaning tools on beside
Expand Deposit Guarantee. A leader under Unregulated Banking gets none, and no
country under that law is in the banking union, leader or adopter: it gets
neither the union's intervention point nor its steadier cycle, and its Monetary
Union row says so. If the points go, because the last adopter leaves, the bloc
loses the tier or you stop leading, the tools your budget no longer covers are
lifted one a month. A country under Excess Private Construction gets none of the
extra pool contribution.

Adopting needs Fiat Money or Digital Currency with a national bank, two years in
the bloc, inflation within 3 points of the leader's and debt under half your
credit limit. An adopter keeps its own banking cycle and inflation, but goods traded in one money
sell at one price, so its inflation is pulled toward the leader's, harder the
further apart they are. Leaving worsens your credit standing for ten years,
costs investment pool, relations and bloc cohesion, and bars you for ten years.

A leader can Press for Convergence at 50 influence per holdout, which waives the
debt condition and puts The Question of the Common Currency to each holdout; one
that refuses costs the bloc cohesion and gains Monetary Independence.

Each member's people have a view of the common currency, from 0 to 100% support;
the Monetary Union row's tooltip lists what moves it. Interest groups that like
Free Trade and Multiculturalism, high inflation at home, years in the bloc and
members already in raise it. A trusted central bank and high inflation in the
leader's country lower it. You may adopt against your people, but below 50% it
turns 2% of them radical for every 10 points missing. AI members weigh it too.

Below 50% you can instead Seek an Opt-Out. If the leader agrees, your monetary
law gains the Common Currency Opt-Out amendment: you can't be pressed to adopt,
and you have 5% less influence. A refusal costs relations and support, and you
can't ask again for five years. You can give the opt-out up at any time, and it
ends if you leave the bloc.

Under the Monetary Union row a leader sees each member: adopted, holding out, or holding
out and set to refuse, with what backing it costs. The Backstops row lists each
treaty partner the same way, received and extended, and a Creditors'
Consortium's standing guarantee on a line of its own. Power blocs in general are
covered in [Power bloc principles and
identities](09-diplomacy.md#power-bloc-principles-and-identities).

### Currency boards for subjects

A puppet, vassal, colony or crown land whose overlord has a dial runs a currency
board: the overlord's rate plus a quarter point, its exchange rate, and half of
what the subject mints before its bonuses goes to the overlord, whose own
minting bonuses then raise it. Six months at Very Tight or Very Loose
bring The Overlord's Rate, which raises liberty desire. More autonomy ends the
board.

### How the AI runs monetary policy

AI countries always delegate. They run Peg Defense on a convertible gold
standard, Growth at war while their debt is under half their credit limit, and
the Dual Mandate otherwise. Once Fiat Money is open to them they stop favoring
gold and lean toward fiat, more so in later eras, in deflation and while
convertibility is suspended; at the end of a suspension they keep the paper more
often the later the era and the deeper the slump. They print money only at war
with heavy debt and stop gradually afterwards, and a gold-standard AI tops up
its vault when it is under a quarter full and the treasury is flush.

## The Simplified banking setting

*Simplified* keeps the cycle and everything tied to it: crashes, contagion,
rescue appeals, the Great Depression, the seventeen cycle tools and the
financial regulation laws. The five additional monetary interventions in
External & Currency are unavailable; Export Credit Facility and Capital
Controls remain. It drops the monetary layer: no rate target or
mandates, inflation,
exchange rate, gold reserve, monetary treaty articles, Monetary Union principles
or currency boards.

You still borrow at a rate of your own: the Reference Rate, a point more
without a national bank, plus credit standing and risk premium, so a Panic still
raises your interest. Open-Market Operations needs only Keynesian Economics,
four points and a law that allows it, and A Run on Gold, a
gold-standard crisis event, appears only under this setting. With the rule on
*Disabled* interest works the same way, minus the cycle's premium.

## Restructuring the public debt

Once your debt passes a quarter of your credit limit, or you are in default, the
decision Restructure the Public Debt opens talks with your creditors. It needs
a financial cycle that has started. In Restructuring Talks you choose how much of
the debt they write off:

| Option | Written off | What it costs |
|---|---|---|
| Reprofile: write off a tenth and stretch the rest | 10% | Reprofiled Debt: +1.5 points of risk premium and −5% prestige, fading over five years; −10 relations with your investors |
| Negotiate a haircut of a quarter | 25% | Partial Default: +4 points of risk premium and −15% prestige, fading over ten years; Wary Lenders: −10% building cash reserves, fading over five years; −25 relations with your investors |
| Make them take half (in default only) | 50% | Deep Default: +6 points of risk premium and −25% prestige, fading over ten years; Shut Out of the Markets: −25% building cash reserves, fading over five years; −50 relations with your investors |
| Break off the talks | Nothing | Nothing; the talks wait a year |

Your investors are the countries that own more than 5% of your GDP. Every
haircut also radicalizes the upper strata who held the bonds, more for a larger
one, and costs the banks some cycle value. Your credit limit is your buildings'
cash reserves plus a base set by your GDP, so the cash-reserve cuts shrink it
for a few years: that is the markets shutting you out. After a reprofiling your
creditors will not talk again for five years, after a haircut for ten.

A write-off buys room under your credit limit, not cheaper credit. The debt-load
part of your risk premium falls by a point and a third for a quarter of a debt
at the limit, while the haircut's own premium adds four. Half is for a government that
has already stopped paying: the middle way between paying and the base game's
Declare Bankruptcy, which erases every loan at a far heavier price. The Sovereign
Debt Scare's partial default is the same quarter haircut, with the same costs.
The AI opens talks in default, or with debt at three quarters of its credit
limit and still growing.

## Bailouts and the Great Depression

One country can ask another to rescue its banks, a wave of crashes can become a
worldwide depression, and the United Nations can lend to a member caught in one.

### Appeals for a banking rescue

A rescue comes through the random banking events of a possible rescuer: a
country that has researched Keynesian Economics, holds cycle value 40 or more
and is not in default. Its event can pick a smaller trading partner in a
Downturn or Panic, not at war with it, where one of the two markets relies on
the other for at least 5% of its trade. Two countries in the same market, such
as a customs union or an overlord and its subject, qualify without that. That
partner gets Appeal for a Rescue?;
asking costs 5% prestige for a while (Hat in Hand). The rescuer then answers
A Partner Asks for Help:

| Answer | Effect |
|---|---|
| Extend a generous rescue package | A sum scaled to the rescuer's GDP, capped at a fifth of the recipient's; +30 relations; five years of Restored Banking Confidence for the recipient |
| Offer a smaller emergency grant | An eighth of the package; +10 relations; two and a half years of Restored Banking Confidence |
| They must solve their own problems | −20 relations, and the largest of the three hits to the rescuer's own cycle |
| Lend, on conditions | The rescue package's sum, offered as a loan on conditions; +10 relations. Nothing is paid unless the recipient signs |

Restored Banking Confidence lowers crash likelihood by 10%, raises company
throughput by 5% and blocks another appeal while it lasts.

A loan on conditions reaches the recipient as The Rescue's Terms. Refusing, the
default, costs nothing. Signing pays a third of the sum at once and puts you
under two years of Rescue Program (−1 point of risk premium, −5 legitimacy)
and Restored Banking Confidence; Trade Unions disapprove and Industrialists
approve. The other two thirds come at yearly reviews, each only if your budget
took loans in no more than 6 of the 12 months before it. Miss a review and the
program is suspended: no more payments, −20 relations with the rescuer and +2
points of risk premium fading over five years. Both sides get a notice at each
review. While a program still owes you money, no one else is asked to rescue
you.

### The Great Depression

Every crash that starts at home begins a new crisis wave, replacing any wave
still running, and each contagion crash adds to it. If ten or more countries
crash in one wave and together hold half of world GDP, every country whose
financial cycle has started gets The Great Depression three days later. It happens at
most once per game.

| Your situation | Modifier |
|---|---|
| Crashed in the wave | Great Depression for ten years: −0.4 momentum a month, +3 points of risk premium, −5% prestige; radicals |
| Not crashed, under Isolationism or Command Economy | Global Depression (Sheltered) for five years: −0.1 momentum a month |
| Not crashed, any other country | Global Depression for ten years: −0.2 momentum a month, +1 point of risk premium |

### The UN emergency loan

A United Nations member whose financial cycle has started and that is in a
Panic or in default can be offered An Emergency Lending Facility through the UN's docket
(see [The UN docket](10-united-nations.md#the-un-docket)), once a crisis wave
has reached it or while any country suffers the Great Depression. The offer
comes at most once in ten years, and never while you are still repaying a UN
loan or your representation is suspended.

| Option | Effect |
|---|---|
| Accept the facility and its conditions | 2% of your GDP at once, repaid as 110% over five years through the weekly UN Emergency Loan Repayments expense. For the same five years you carry UN Emergency Loan Conditions (−5 legitimacy, −50 Authority, the government resource rather than UN Authority) and Restored Banking Confidence. Cycle value +10. Trade Unions and Rural Folk disapprove, Industrialists approve. The loan adds to UN Authority's delivery pillar |
| We will weather this alone | Nothing |

The loan is capped at half a year of the dues members pay together, so a
Moribund UN, which collects no dues, has nothing to lend.

## Banking events

The cycle also draws random events: railway bond fever, bank runs, derivatives
scandals, mortgage-backed securities, shadow banking and many more, with their
own versions for command economies and cooperatives. Which ones can fire depends
on the phase, the bubble, your technology and your economic system. After one,
no random banking event fires for at least four and a half years, and none in a
crash month: expect one every five to nine years. Their options move the cycle's
readings, and the tooltip shows by how much.

The Sovereign Debt Scare, drawn only while your debt is past a quarter of your
credit limit, can end in a partial default, the quarter haircut of
[Restructuring the public debt](#restructuring-the-public-debt) at the same
price. Its central bank option, where your bank may monetize the deficit under
the full Banking System, has the bank buy government bonds: Monetize Deficit
rises one level for 12 months, with that level's inflation and risk premium,
then steps back.

A few tie into the banking tools: The Bank Holiday appears only when you could
declare one, and its first option does.
