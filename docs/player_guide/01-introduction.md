# Introduction

Vic3TimelineExtended carries Victoria 3 past its 1936 end date, through the
twentieth century and into a speculative future; a campaign now runs to 2136. It
adds eight eras of technology, new goods and buildings, over a hundred laws, and
a set of systems that run alongside the base game: a banking cycle with monetary
policy, a construction market, climate change, decolonization, nuclear weapons,
a United Nations, a space race, cultural and covert competition between powers,
and social movements. Most of these systems have their own journal entry, and
most can be switched off with a game rule.

The journal lists the systems' entries together in a section of their own,
Timeline Extended Systems, and the social movements in another, Rights and
Society.

This guide explains what each system does and how to play it. It assumes you
know the base game: pops, interest groups, laws, markets, construction and
diplomatic plays are not explained here except where the mod changes them.

## How to use this guide

Each chapter covers one area of the game and can be read on its own. Start with
the chapters for the systems you meet first. In an 1836 start the construction
market changes how building works from the first day ([Economy and
construction](03-economy.md)), and the banking cycle begins once you have
researched Stock Exchange and have an Urban Center of level 5 or more ([Banking
and monetary policy](04-banking.md)). Most later systems unlock with technology,
so you can read about them as they approach.

Numbers in this guide are there to help you plan: thresholds, tiers, durations
and caps. They are rounded, and they can change between versions of the mod. The
game's tooltips show the exact values for your country, and many of the mod's
journal entries and panels break their numbers down line by line when you hover
over them.

The Markdown source of this guide is kept in the mod's repository, and the
[chapters](https://github.com/jakeOmega/Vic3TimelineExtended/tree/main/docs/player_guide)
can be read there as web pages.

## How the guide is organized

The chapters follow the game's own areas rather than the order systems appear.

| Chapter | Covers |
|---|---|
| [The extended timeline](02-timeline.md) | The eight new eras, their technologies, new goods and buildings, company buildings, wonders, megaprojects, Grand Monuments and seabed licenses. |
| [Economy and construction](03-economy.md) | The construction market, construction costs, living-standard expectations, transport goods, power grids, private actors, the Strategic Reserve and wartime demand for munitions. |
| [Banking and monetary policy](04-banking.md) | The banking cycle, crashes and contagion, the policy rate, inflation, exchange rates and international monetary arrangements. |
| [Taxation (experimental)](05-tax-code.md) | The Legislated Tax Code rule: the Light Tax Code's rates within your taxation law; drafting tax bills, winning interest groups over, promises, passed bills and legislated customs. |
| [Government, laws and characters](06-politics.md) | New laws and law groups, ministries, political movements and parties, rebellions and garrisons, elections, heir education, custom religions and state collapse. |
| [Social movements](07-social-movements.md) | The movement journal entries, from civil rights to post-scarcity, and the movements carried by events. |
| [States and population](08-states.md) | Migration crowding, local climate, dynamic homelands, cultural acceptance, culture merges, tourism, world city rankings, the Demographics census and internal resettlement. |
| [Diplomacy](09-diplomacy.md) | New treaty articles, diplomatic play escalation, irredentism and reunification, power blocs, international organizations and formable countries. |
| [The United Nations](10-united-nations.md) | Founding the UN, its authority, the Security Council, votes, resolutions, conventions and missions. |
| [Cultural hegemony and covert warfare](11-influence.md) | Soft Power, World Events, luminaries and intelligence operations. |
| [Colonial empires and decolonization](12-decolonization.md) | Colonial stability, independence and what follows it. |
| [Military and war](13-military.md) | Combined arms, new units and ships, military bases, the strategic air war, arms for other countries' wars, resistance under occupation and the World War journal entry. |
| [Nuclear weapons](14-nuclear.md) | Building a bomb, doctrine and posture, crises, strikes, the nuclear taboo and disarmament. |
| [Climate and pollution](15-climate.md) | Emissions, warming, climate policy and state pollution. |
| [The space race](16-space.md) | The milestones from suborbital flight to colonizing the solar system. |
| [Quick reference](17-reference.md) | When each system appears, the journal entries at a glance, and a glossary. |
| [Appendix: social movement details](18-appendix-social-movements.md) | The numbers and event lists behind the social movements chapter. |
| [Appendix: events](19-appendix-events.md) | The event lists behind the chapters, from resettlement to the space race, with when each event fires and what its options do. |
| [Appendix: reference lists](20-appendix-reference-lists.md) | The longer lists the chapters summarize: wonders, banking tools, government types, culture merges, combat units, ships, ship modifications, mobilization options and military base production methods. |

## Setting up a game

Two things need attention before your first campaign: where the mod sits in your
load order, and which of its game rules you want.

### Installing the mod

Subscribe to the mod on the Steam Workshop, or copy it into your Victoria 3
`mod` folder, then enable it in a playset in the launcher. The mod overrides the
base game's ideologies, a number of its production methods, the state-region map
files and several interface panels, so other mods that change those will
conflict with it. Put Vic3TimelineExtended last in the load order so its
versions win. Mods that only add content usually work alongside it.

Start a new campaign with the mod enabled. Don't add it to, or remove it from, a
game already in progress. In multiplayer, every player needs the same version of
the mod.

### The era themes

The game's Theme menu has three entries from the mod. Each changes the panels
and buttons, the paper map's sea and the table:

| Theme | Panels | Paper map | Table | Country Dynamic shows it after |
|---|---|---|---|---|
| Mid-Century | Deep green with brass edges | A pale atlas sea | Teak | Television Broadcasting (era 7) |
| Modern | Flat slate | A plain blue sea | A dark desk | World Wide Web (era 9) |
| Future | Dark glass with cut corners | A night sea | A black desk | Humanoid Robotics (era 11) |

With the menu on Country Dynamic, the look follows your country's own research:
each theme takes over from the last, and from the base game's country themes,
once you have the technology in the table. If the look doesn't change when the
technology arrives, save and load the game. You can also pick all three parts
together or each one alone, whatever you have researched, and your pick stays. A
theme changes nothing but looks, and you can switch back at any time.

The mod also adds loading screens from later times, from a 1950s car factory to
a shipyard in orbit. They come up at random among the game's own, whatever the
theme or the year.

### Game rules

The mod adds thirty-three game rules to the game setup screen. Each one turns a
system on or off, and a few offer a reduced version of the system. You choose
them when you start a campaign, and outside Ironman you can change them later.

Turning a system off hides its journal entry and stops its events, but the
technologies, laws and buildings connected to it stay in the game and keep their
ordinary effects. With the Banking System off, for example, the financial
regulation laws still change Urban Center output, investment, innovation and
government dividends; only their effects on the banking cycle go.

Switched off in a campaign already under way, a system's journal entry closes
within a few days, with no reward and no penalty, and what the system was doing
goes with it: its bonuses and costs, covert operations, nuclear status, the
United Nations itself. A legislated tax code gives way to the base-game taxation
law closest to it. What you finished stays: completed space milestones,
monuments already built, a religion already founded. Culture merges and a probe
already on its way to another star pause instead, and carry on when the rule is
turned back on.

Turned back on, the Banking Cycle, Monuments, Colonial Empire, Covert Warfare,
Cultural Hegemony and space race entries come back within a month or two
wherever their conditions are met (Covert Warfare with no operations or agent
networks). So does the World War entry, unless a world war was being fought or
winding down when you turned the rule off, and the United Nations, which has to
be founded anew. The other systems' entries don't return in that campaign.

The mod is balanced with its default systems on, and switching one off removes
its costs along with its benefits. A choice whose drawback lives in a disabled
system loses that drawback: a financial regulation law that trades faster growth
for a more volatile banking cycle is simply better with the Banking System off.
Expect some laws, technologies and policies to become obvious picks when you
turn a default system off.

![The mod's rules on the Game Rules screen, with the Cultural Hegemony tooltip open. The text under each setting says what it turns on or off.](images/game_rules.png)

| Rule | Default | Settings and what they control | Chapter |
|---|---|---|---|
| Banking System | Enabled | *Enabled*: the banking cycle with the full monetary-policy layer (policy rate, inflation, exchange rate, currency pegs and shared currencies). *Simplified*: the banking cycle only; you still borrow at your own interest rate but can't set it. *Disabled*: no banking cycle. | [Banking and monetary policy](04-banking.md) |
| Free Market Construction | Without Retooling Costs | *Enabled*: construction is a good bought on the market, and buildings use some as maintenance, and more after switching production methods. *Without AI Retooling Costs*: as Enabled, but AI countries' buildings don't retool; players' still do. *Without Retooling Costs*: as Enabled, but switching production methods doesn't raise that maintenance. *Without Maintenance*: construction is still a market good, but buildings don't consume it. *Disabled*: base-game construction sectors. | [Economy and construction](03-economy.md) |
| Global Warming | Enabled | Greenhouse emissions, rising temperatures, climate events and climate policies. | [Climate and pollution](15-climate.md) |
| United Nations | Late Unlock | Founding and joining the UN, its votes, resolutions and agencies. *Late Unlock*: a great power founds it with Intergovernmental Organizations. *Early Unlock*: with Multilateral Alliances, and it can't reform its charter until some country has Intergovernmental Organizations. *Disabled*: no UN. | [The United Nations](10-united-nations.md) |
| Nuclear Weapons | Enabled | Nuclear programs, arsenals, doctrine, crises, strikes and the nuclear taboo. | [Nuclear weapons](14-nuclear.md) |
| Space Race | Full Colonies | *Races Only*: the space race milestones and their events, with colonies founded the month their fleet leaves and staying with their holder. *Simple Colonies*: as Races Only, and colony fleets travel for months or years; colonies hold settlers, are built up with modules and give Extraplanetary Mines room; and they can change hands by treaty, break away or be abandoned. *Full Colonies*: as Simple Colonies, and Space Command builds warships that fight between the planets, blockade, seize or destroy colonies, and hold or block Earth orbit. *Disabled*: no space race. | [The space race](16-space.md) |
| Decolonization | Enabled | Colonial stability, the decolonization journal entry and its events. | [Colonial empires and decolonization](12-decolonization.md) |
| Cultural Hegemony | Late Unlock | The competition for global cultural influence. *Late Unlock*: the journal entry opens once any country has Mass Media. *Early Unlock*: once any country has the Electric Telegraph; broadcast programs and events still wait for Mass Media. *Disabled*: no hegemony. | [Cultural hegemony and covert warfare](11-influence.md) |
| Covert Warfare | Late Unlock | Intelligence agencies and covert operations against other countries. *Late Unlock*: the agency opens with Mainframe Computers, a later technology that adds an operation slot, or the Ministry of Intelligence and Security. *Early Unlock*: it opens with Central Archives, with funding and operations limited until then. *Disabled*: no covert operations. | [Cultural hegemony and covert warfare](11-influence.md) |
| Social Movements | Enabled | The six social-movement journal entries (civil rights, human augmentation, morphological freedom, digital rights, mental health and post-scarcity) and their events. Feminism, LGBTQ+, religious, anti-war, transhumanist and environmental events fire either way. | [Social movements](07-social-movements.md) |
| Internal Resettlement | Enabled | *Enabled*: the Settlement Authority and government resettlement programs. *AI Voluntary Only*: AI countries run only voluntary programs. *Disabled*: no resettlement. | [States and population](08-states.md) |
| Grand Monuments | Enabled | Grand Monuments, their dedications, the Monuments journal entry and contested monuments. *Historical Only*: the monuments standing in 1836 and those archaeology digs up, with no new ones built and no opportunities. *Disabled*: no monuments. | [The extended timeline](02-timeline.md#grand-monuments) |
| Demographics | Full | *Full*: every state keeps a census of its people by age and sex, shown in a Demographics tab in the Population panel and National Info and a subtab on the state panel, and the census sets each state's births and deaths. *Display only*: the same census and panels, with births and deaths left to the base game. *Disabled*: no census and no tabs. Dynastic Wealth keeps working. The census is experimental; a game saved before it was added keeps it off. | [States and population](08-states.md#demographics) |
| Culture Merges | Enabled | Closely related cultures merging into one national culture. In a game saved before it was added, the merges that make a new culture never start. Turned off mid-game, every merge pauses where it stands and carries on when the rule is turned back on. | [States and population](08-states.md#culture-merges) |
| Cross-Family Culture Merges | Enabled | Merges of cultures that speak unrelated languages, once Universal Translation is researched. Needs the Culture Merges rule. | [States and population](08-states.md#culture-merges) |
| Assimilation Across Heritages | Hybrid Cultures | How pops assimilate when none of your primary cultures shares their heritage group. *Hybrid Cultures*: they take up your majority's language and keep their heritage, in a hybrid culture such as Anglophone African, and join your majority culture only under a Bodily Autonomy law that allows it. *Unrestricted*: they join your majority culture, as in the base game. *None*: no hybrid cultures; they stay as they are until such a law. Under Hybrid Cultures and None, a neighboring people that shares a homeland you hold with one of your primary cultures, such as Greeks under Turkey, joins it without one. Changed mid-game, hybrid pops keep their culture. A game begun before the rule was added has no hybrid cultures and plays as Unrestricted unless set to None. | [States and population](08-states.md#assimilation-across-heritage-groups) |
| Small-Economy Construction | Full Cost for Every Country | Experimental. Construction and construction maintenance cost a small economy less, rising to the full price at a GDP of 10 million. *Half the Cost*, *A Fifth of the Cost* and *A Tenth of the Cost for Small Economies* set the price with almost no GDP. Switched in a running game, on, off or to another strength, it reaches each country within a year. | [Economy and construction](03-economy.md) |
| Private Actors | Private Actors Enabled | Every company becomes a firm with an aim of its own: each year it reads its markets, the laws and its workers, picks one of eight goals and keeps Funds, Connections and Standing. You are told when one of your firms starts failing or reaches Market Power 40, see them put money behind their side of your laws and into research, pay for their workers' welfare or break their strikes, open concessions abroad that can win you an interest in a region, and answer the petitions they bring, a failing firm's plea for rescue and a call to protect a concession abroad among them; a firm you order out of a concession may defy you or turn to another power. AI countries' firms play the same way. Switched off in a running game, the firms stop, and pick up where they were when it is switched back on. | [Private actors](03-economy.md#private-actors) |
| Cultural Friction | Cultural Friction Enabled | A yearly measure of how strongly your primary cultures resent newcomers unlike them. It raises support for the cultural majority and fascist movements and the militancy of their organizations, and can bring on the nativist backlash event. A radical mood and hard times raise that support too. *Disabled*: none of it. Turned off in a running game, it ends within a year. | [Social movements](07-social-movements.md#cultural-friction) |
| Rebellions and Proxy Warfare | Rebellions Enabled | Rebellions by angry movements, garrisons for conquered and rebellious land, Resistance in occupied states, and arms for wars and rebellions you stay out of. *Disabled*: none of it. Turned off in a running game, it ends within a month, and garrisons already built stay until you take them down. | [Government, laws and characters](06-politics.md#rebellions), [Military and war](13-military.md#arming-other-countries-wars) |
| Luminaries | Luminaries Enabled | Named scientists, artists, stars and pioneers who help the country they live in and can move abroad. *Disabled*: none appear. Turned off in a running game, those who exist return to private life within a month. | [Cultural hegemony and covert warfare](11-influence.md#luminaries) |
| Batched Private Investment | Batched Investment Enabled | A late-game speed measure. *Enabled*: once a country's investors queue hundreds of building levels a week, each building they choose at home grows by up to a tenth of its size at once. *Disabled*: one level at a time, as in the base game, and each late-game week takes longer to work out. Switched in a running game, it applies at once. | [Economy and construction](03-economy.md#excess-private-construction) |
| Global Commons | Enabled | *Enabled*: seabed licenses that cap the Deep-Sea Mine, which only governments build, the Law of the Sea's seabed terms at the UN, Antarctic research stations and the Antarctic Treaty. *Disabled*: the Deep-Sea Mine has no cap, and private investors build it too. | [The extended timeline](02-timeline.md#seabed-licenses) |
| Power Bloc Principle Slots | Up to Eight | *Up to Eight*: four technologies the bloc leader researches each add a principle slot, up to eight. *Four (Base Game)*: the base game's slots only. | [Diplomacy](09-diplomacy.md#principle-slots) |
| Strategic Air War | Air War Enabled | *Air War Enabled*: Air Bases form air wings, which bomb an enemy's industry, railways or cities or defend your own states. *Air War Disabled*: aircraft only fight in battles. Switched off in a running game, every campaign ends within a month and bombed states recover. | [Military and war](13-military.md#strategic-air-war) |
| International Organizations | Organizations Enabled | Countries found and join standing organizations for defense, trade, consultation, common standards, a cause, relief, a great work, shared intelligence or a space program, several at once and beside any power bloc. *Disabled*: none are founded. Turned off in a running game, those that exist end within a month. | [Diplomacy](09-diplomacy.md#international-organizations) |
| World War | Disabled | A journal entry for great powers that tracks ideological tension into a world war and its aftermath. *Late Unlock*: it opens with Combined Arms. *Early Unlock*: it opens with Trench Works, democratic and authoritarian powers also count as opposed until Combined Arms, and a world war begun before Combined Arms can be followed by a second. | [Military and war](13-military.md) |
| Heir Education | Disabled | Educating your heir, and administrative, diplomatic and military aptitude traits for rulers and heirs. | [Government, laws and characters](06-politics.md) |
| Universal Aptitude Traits | Disabled | Gives aptitude traits to every adult character, with or without Heir Education. | [Government, laws and characters](06-politics.md) |
| Legislated Tax Code | Tax Code Disabled | Experimental. *Tax Code Enabled*: the five taxation laws can't be enacted; every country holds the Legislated Tax Code instead, and each tax rate changes only through a bill that enough interest groups commit to, taking effect on the 1st of its month. AI countries legislate their taxes the same way. *Tax Code and Customs Enabled*: as Enabled, and a country that owns its market sets its tariffs and subsidies by bill too. *Light Tax Code*: the taxation laws stay and set each tax's range; within it you set each tax directly from the Tax Code tab, your heaviest tax sets the tax level, and interest groups react to each change. AI countries keep choosing their tax level. *Tax Code Disabled*: base-game taxes. | [Taxation (experimental)](05-tax-code.md) |
| Nationalization of Foreign Property | Basic Nationalization | Untested. *Expanded Nationalization*: a country where foreigners own much of the economy can give one owner notice, hear its answer, and take its property at a price it chooses; an owner who isn't paid in full may press a claim, organize a boycott or threaten war. *Basic Nationalization*: nationalization as in the base game. | [Economy and construction](03-economy.md#foreign-property) |
| Service Workers | Service Workers Disabled | Untested. A ninth interest group for people who work in services and small firms outside the unions. It grows with services and is weaker where labor law favors the unions. Events and laws that name interest groups do not know it yet. | |
| Custom Religion Allowed | Not allowed | A journal entry that lets you design a religion of your own. | [Government, laws and characters](06-politics.md) |

The base game's Base Construction Capacity rule shows one setting, No Effect.
The mod removes the base construction that rule scales to GDP, and the Free
Market Construction rule decides what replaces it ([Economy and
construction](03-economy.md)).

## The Timeline Extended window

The mod adds one button to the sidebar, under Map List, in every game. It opens
the Timeline Extended window, which gathers every system in one place:

- the [Nation tab](#the-nation-tab), which it opens on;
- a tab each for the space race, your Grand Monuments and your colonial empire,
  the same panels as their journal entries;
- a tab for the seabed and one for your [power grids](03-economy.md#power-grids);
- the tabs the mod adds to the Budget, Market, Population, Society, Diplomacy,
  Military and Politics panels, the same as they are there.

Four buttons run along the window's top. Full Screen spreads it across the
screen, each tab in columns, and Side Panel brings it back to the width of the
other panels; the tab you chose stays chosen. Map Room opens the
[Map Room](#the-map-room). Popups sets whether three events, Whose War Is It?,
The Rising and the opening of a [joint project](09-diplomacy.md#joint-projects)
you belong to, come as a popup, as a notification or not at all, and turns
notifications of orbital debris on or off. It also sets whether the end of a vote
in one of your organizations shows on the screen, only in the feed or not at all,
and takes a standing answer to countries that want to
[nationalize your property](03-economy.md#foreign-property).

A tab with a journal entry ends on the entry's modifier icons, the ones its
journal page shows at the top right, above the Open Journal Entry button. Hover
an icon for its effects.

Many panels chart a system's history month by month or year by year. The round
button beside a chart's title opens that chart alone, across most of the screen,
with the same range buttons and hovers. Escape or a click outside closes it.

### Help pages

Each system has a Help page that explains how it works, with a heading for
each topic. The "?" opens it: at the right of the tab's header, and at the top
right of the system's journal entry and of a state's Demographics subtab. Press
Escape or click outside the page to close it.

### National Info

National Info, the base game's Census Data window under a new name, shows
another country's panels. Open it from the button above Draft a Treaty at the
foot of that country's panel, on any of its tabs, or for your own country from
the Population panel. A row of tabs over the window holds Pops, the base game's
list, then a tab for each of the mod's systems a country shows the world,
Demographics and the Seabed among them.

For another country a tab shows its figures and none of its buttons; for your
own it is the same tab as in the Timeline Extended window, buttons included. A
tab is grayed where its system isn't running in that country, and the tab you
chose stays chosen when you open another country's window, where it runs. Another
country's charts open full size the same way, and an empty chart there says when
the country keeps no history: only played countries and major powers do.

## Reading the Budget breakdown

The Budget panel's Breakdown tab, also the Timeline Extended window's Budget
Breakdown tab, shows weekly income and expenses as pie charts and expandable
lists. Groups start collapsed; click an arrow to see their
components. Entries are ordered from largest to smallest amount at each level.
The tab is available under every game-rule setting.

Colors and percentages match across the pies and lists. Hover a tax, tariff,
welfare or interest amount for the Overview's graph of it, an institution for
its share of the pool, and Administration for the pool itself. Investment Pool Transfer and the construction it funds are
private spending, so they are excluded from the totals and Construction Goods.

Taxes groups the individual tax receipts. Military expands into Army and Navy,
which each expand into Wages plus Materials and Support. Materials and Support
includes logistics centers and naval fortifications, whose operating costs
combine their own wages, goods and any slave upkeep. Barracks, conscription
and naval administration stay in the native branch entries, while support
buildings contribute their full upkeep. Navy also includes warship construction and
maintenance. Shipping and diplomatic flows have their own expandable groups. A collapsed group occupies one pie slice; expanding it
replaces that slice with its visible components.

Administration groups your institutions and General Administration. Government
Administration's operating costs are divided between your institutions
and General Administration. Institutions receive the share corresponding to the
bureaucracy they use, then divide it in proportion to their current levels.
General Administration covers the remainder, including unused capacity. Other
civil buildings, the military, construction and welfare have their own rows.

Recurring costs from Banking, Covert Actions, Cultural Hegemony, the United
Nations and other journal systems appear under Program Costs, and so does the
Space Program building's running cost, in the Space Race row. Expand it and
hover over a system to see its
current sources and amounts. One-time treasury payments and costs in resources
such as innovation are outside this weekly money breakdown. The Banking row's
hover also names what the Foreign Exchange Surrender Requirement buys for the
central bank's gold each month, which stays outside the weekly budget.

The charts show positive component amounts; negative adjustments stay in the
list. Expanding a group preserves the chart total, including when costs and
refunds offset each other inside that group. The "?" in the tab's header
opens the Help page with the accounting details.

## The Nation tab

The Timeline Extended window opens on its Nation tab, unless the tab you last
chose is open. The Nation tab gathers what your country carries for good, and it
is open in every game from the first day.

At the top, five boxes: Legislative Override Capacity, Dynastic Wealth and
the score it is heading for, Construction Cost, Global Technology, and Judicial
Independence and its ceiling, whose details are on the
[National Politics tab](#the-national-politics-tab). The first names the strongest Forceful Legislation
option open to you, which also depends on the authority you produce.

Below them are five sections: Governance, Society, Economy, Science and Space,
and International, with GDP by Good after Economy and, once your country has
[luminaries](11-influence.md#luminaries), a section for them after Governance.
Each starts with its scores, if it has any.

Legislative Override Capacity's figure names every source on hover, and the
lines on its bar mark where Forceful Legislation's options open, at 0, 2 and 4.
Once a United Nations exists, International starts with your place in it: a
member, a permanent member, suspended, or outside. Once you have joined it adds
your International Standing, kept if you leave, and while you are a member your
UN Dues, with any months in arrears. Unless the International Organizations rule
is off, it also counts the organizations you belong to; click the line to open
them.

Under the scores, each section has a row for each kind of effect the mod's
permanent effects give your country, grouped under small headings: "Arable Land:
+45%" under Production, Prestige under Standing Abroad, each interest group's
approval under Interest Groups. The figure is your country's whole total. Hover
the row for what the effect does and then every source: the technologies, laws,
institutions and principles that add to it as well as the mod's effects, such as
agricultural diffusion, space race milestones, demographic policies and the UN
conventions you are bound by.

A row appears once one of those permanent effects adds to it. A state, building
or interest group row is what your country gives each of them; their own panels
add their local sources.

GDP by Good, after Economy, adds up the state panel's GDP hover over all your
states: what a week's output of each good is worth across the country, largest
first, with each good's share and a bar. Ten goods show; Show All lists the
rest. It is counted once a month, and only for players' countries, so National
Info shows it for another country only while a player holds it. Each state's
output is valued at that state's price, so a figure can differ from the sum of
the state hovers.

The total is gross output, so it is larger than a week of GDP: GDP counts only
the value each building adds, its sales less the cost of its inputs, while gross
output counts a good again in the price of everything made from it. A line under
the total gives a week of GDP to compare.

Where These Come From, collapsed below the sections, lists the permanent effects
themselves under the section whose systems granted them, and its heading gives
how many there are. Hover one to see what it does at its current size.

All Modifiers, collapsed under it, lists every modifier your country holds, as
the base game's country panel does: the timed effects, such as what an event has
just done to you, with the time each has left; the permanent effects the sections
add up; and a few that no section covers, such as Nuclear Power and what a
foreign operation is doing to you. Its heading gives how many there are.

The country panel's Information tab doesn't list modifiers. Under its Modifiers
heading, a line gives how many the country holds. On your own country an arrow
beside that line opens the Nation tab; on another country's it opens that
country's Nation tab in National Info, which shows all of it: the scores, the
rows, the permanent effects, All Modifiers and the UN lines. A system's weekly
costs are in the Budget panel's Breakdown tab. Tooltips that break down a
figure, such as legitimacy, still name every source.

## The National Politics tab

The Politics panel has a fifth tab, National Politics, also in the Timeline
Extended window and, for any country, in National Info. It gives each of the
country's national political systems a card: its score and where it is heading,
what drives it, and what it does now. Boxes at the top sum them up.

| Card | What it shows |
|---|---|
| Judiciary | [Judicial Independence](06-politics.md#the-mods-new-laws) heading for its ceiling, with next year's change, where the ceiling comes from, whether the courts can strike down a law you force through, a challenge before them, and what the courts give you now. The Nation tab keeps its Judicial Independence box. |
| Cultural Friction | Your [cultural friction](07-social-movements.md#cultural-friction), its three parts as bars, the standard-of-living factor, and what it gives: support for the cultural majority and fascist movements in each incorporated state, the militancy it adds to their organizations under Private Actors, and, from 1, nativist unrest. |
| Regional Diversity, under Private Actors | Your [Regional Diversity](03-economy.md#regional-blocs) with what each kind of difference adds, the states most unlike the rest and why, the drag or cohesion each state-power law would make of it, and what it does to you now, with any relief your cooperative regional blocs give. |
| Displaced Workers, from Industrial Robotics | Your automated share, its rise so far this year, the workers machines have put out of work, and what moves them: unemployment, your [automation law](06-politics.md#automation-policy) and the pace at which the displaced find other work. |

## The Map Room

The Map Room is a page of world maps with a button for each, in ten groups by
theme. Open it from the top of the Timeline Extended window, or from the map
button on a system's own tab ([below](#map-buttons)). Click a group's header to
open it or close it; every group starts closed, and one you open stays open as
you switch maps. The census's maps show only while the Demographics census runs,
and a system's map only while its game rule is on; a group with none of its maps
to show is hidden.

| Group | Maps |
|---|---|
| Population | Population, Population Density, Urban People, Population Growth, Net Migration, Crowding Penalty, City Rank, Refugees |
| Families and Ages | Birth Rate, Death Rate, Natural Change, Fertility, Family Planning, Median Age, Aged 65 and Over, Sex Balance |
| Living Conditions | Standard of Living, Wealth, SoL vs Wealth, SoL vs Expected, Below Expected SoL, Literacy, Life Expectancy, Infant Mortality, Leading Cause, Health Care |
| Skills | Letters, Science, Mechanics, Crafts, Commerce, Command |
| Classes | Every pop type, from Aristocrats to Soldiers and the mod's Spacers |
| Economy | GDP, GDP per Capita, Unemployment, Vacant Jobs, Gini Coefficient, Dynastic Wealth, Ownership, Company HQs, Investment, Trade Capacity, Infrastructure, Market Access, Concessions, Firm Holdings, Leading Firms, Power Grids, Grid Flows |
| Politics | Turmoil, Radicals/Loyalists, Discrimination, Elections, Leading Parties, Cultural Distance, Locals, Locals by Stage, Illicit Activity, Organizations, Political Models, United Nations, Colonies, Regional Blocs, Bloc Status, Regional Diversity |
| Military and Security | Armed Forces, Fighting-Age Men, War Dead, Devastation, Nuclear Weapons, Nuclear Reach, Bomber Range, Agent Networks, Resistance, Rebellions, Garrisons |
| Climate | Base Comfort, Current Comfort, Comfort Change, Building Harshness, Farming Harshness, Farming Change, Extreme Heat, Emissions |
| Land and Environment | Tourism Appeal, Pollution, Ocean Basins, Grandeur |

Hover a state for its figure, and hover a map's button for what the map shows,
its range now and its colors. The sections below cover what the names don't tell
you.

### How a map of figures is colored

A map of figures shows how states differ now, not how the world has moved. Its
colors run from the fifth lowest state in the world to the fifth highest, and the
few beyond each end take that end's color. [Map Options](#map-options) can set
another area or leave out more or fewer states. The range is measured when you
pick a map and again each month, and the button's tooltip gives it.

A map with a meaningful middle keeps that middle at the same color, and each
side's colors run to the world's extreme on that side:

- For Fertility the middle is replacement, and for Sex Balance even numbers.
- For Natural Change, Net Migration, Population Growth, Refugees, SoL vs Wealth,
  SoL vs Expected, Infrastructure and Radicals/Loyalists it is zero.
- For the comfort maps it is no penalty, for the change maps no change, and for
  Dynastic Wealth a score of 50.

Where every state is on one side, the colors run over the states there, with the
middle's color at the state nearest it. A few maps keep a fixed scale instead,
such as Agent Networks (0 to 100), Extreme Heat and Resistance. City Rank colors
by rank.

Some maps start gray. The two comfort maps, Crowding Penalty and Tourism Appeal
are gray for a game's first month. Standard of Living, Wealth, SoL vs Wealth,
Discrimination and the class maps wait for a state's first yearly count, and
Population Growth for its second. Leading Cause, Birth Rate, Death Rate, Natural
Change, Net Migration and War Dead need a state's first full census year.

### Maps of people and living conditions

Population Density counts people per km² of land; where countries split a state
region, each part takes the region's land in proportion to its provinces.
Population Growth counts land changing hands as well as births, deaths and
migration. Crowding Penalty is the cut
[Migration Crowding](08-states.md#migration-crowding) makes. City Rank shows the
ranking that tourism's Cities bonus reads: the 20 largest cities run from amber
to crimson, the rest are blue and pale as the rank falls. Refugees, under the
Full census, shows where people fled abroad last year in rust and where they were
taken in in blue.

Standard of Living and Wealth are each state's averages at the yearly count. SoL
vs Wealth is the first less the second: what a place adds to its people's living
standards, or takes from them, beyond what they can afford, from pollution, health
institutions, laws, rulers, principles and events. It is small at the start and
grows through the game. SoL vs Expected compares the standard of living with the
one people expect, the gap that turns them radical, and Below Expected SoL is the
share of a state's people on the wrong side of it.

Leading Cause colors a state by what killed most of its people, in the colors of
the Causes of Death chart. The color is full where that cause took 90% of the
deaths and pales as its share falls toward 30%. Stripes in a second cause's color
mark a state where that cause took at least half as many deaths as the leader.

The Skills maps show each state's level in one of the census's six skills, to
compare states for a university or a skilled industry. A class map colors each
state by how many of the class live there, a doubling at a time, in the color the
state panel's pop chart gives that pop type. Set Map Options' Classes row to Share
and it colors the class's share of the state's people instead; the hover gives
both. The classes are counted once a year.

### Economic maps

Unemployment is the share of a state's workforce without work, and Vacant Jobs
the jobs open in its buildings, subsistence farms aside. Infrastructure is what a
state has less what it uses: below the middle it is short and loses market access.
Market Access is crimson where a state falls short of full access, because it uses
more infrastructure than it has or is cut off from its market's capital. Trade
Capacity is what a state's own Trade Center can carry. Investment is what a
state's owners pay into the Investment Pool each week, an estimate from the profit
of its financial districts, manor houses and company headquarters.

Ownership colors a state by who holds most of its buildings, private owners gold,
their own workers green and the state red, paler where the lead is narrow. Urban
Centers, which always own themselves, are left out. Company
HQs colors each state that holds a company's headquarters by their weekly profit
and sets a loss apart, red in the map's own colors; gold stripes mark a company's
regional headquarters.

Power Grids colors each grid, bordering grids apart, with its hub striped white
and a station on no grid gray. Grid Flows colors each state with a station by what
the station does this month: blue where it sends power to its grid, orange where
it receives it, pale where it is on a grid but moves nothing, and gray where it is
on no grid. Its hover gives the flow, or why the station moves nothing.

Three maps show while Private Actors is on:

- Concessions colors your firms' concessions abroad, foreign firms' concessions
  in your states and other countries' elsewhere, each in its own color.
- Firm Holdings shows one firm's holdings: its headquarters and seat crimson, its
  concessions blue, laboratories teal, company towns ochre, foundations violet and
  regional headquarters gold. A holding is paler the weaker it is, and stripes mark
  a state with two kinds. The map button on a firm's page in the Private Actors
  window chooses the firm; the Map Room's own button is grayed until then.
- Leading Firms colors each of your states by the firm with the most holdings
  there. The six firms leading the most states each have a color, and any other
  firm is gray-brown.

### Political maps

Radicals/Loyalists is the loyalists' share of the people less the radicals', and
Discrimination the share short of Full Acceptance, counted once a year. Cultural
Distance, while Cultural Friction is on, is the share of a state's people of no
primary culture, each counted by how far their culture stands from the primary
ones. Colonies colors each colony by its empire's colonial stability.

Elections colors each of your states by its leading party, paler where the race is
close, and its hover gives each party's share. During a campaign it is a forecast
that changes month by month, and afterwards it keeps the result until the next
one. The shares are estimates from each state's people and your voting laws, so
expect them to differ a little from the national result in the politics panel,
whose Election heading has a button for the map. Leading Parties colors every
country by the party with the most clout.

Organizations shows one international organization: its members green, subjects
that came in with a member pale green, and the country it acts against red. Amber
stripes mark a country it is voting to admit, expel or act against. The map button
on an organization's page chooses it.

These maps show while Private Actors is on:

- Regional Blocs colors each of your states by its
  [regional bloc](03-economy.md#regional-blocs), its anchor striped white.
- Bloc Status colors a bloc's states by what the bloc has won or done:
  Non-Compliance, a Revenue Clawback, a fiscal compact, Fiscal Autonomy or a
  Special Economic Zone, with a second striped.
- Regional Diversity colors each state by what sets it most apart from the rest of
  its country (farming, industry, town work, slaves, other cultures or other
  faiths), fuller the more it diverges.
- Locals colors a state where an organization keeps a local, the Union red and a
  Reform league teal, by the stronger, paler the weaker it is.
- Locals by Stage colors the same states by the furthest stage among the
  organizations there: Moderate slate, Militant yellow, Underground orange and
  Armed red.
- Illicit Activity colors each state a criminal network works by the strength of
  its rackets, striped orange where a task force has located it. It never shows
  the officials a network has bought.

### Military and nuclear maps

Armed Forces counts each state's Soldiers and Officers, and Fighting-Age Men its
men aged 20 to 39, the pool conscription draws on. War Dead shows a state's deaths
to war and devastation in the last census year. The census shares a country's war
dead out by where its soldiers live, so the map shows where the dead came from,
not where they fell.

Resistance colors each occupied state by its Resistance, striped where foreign
arms have reached it. Rebellions colors each rebel state by its Ground Held, and
Garrisons each state that needs one by how much of it stands. Bomber Range colors
each state by how much of its damage a raid by your bombers would do there. Agent
Networks shades each country by your network in it.

Nuclear Weapons shows the nuclear powers as the world sees them, the countries
that host your weapons or shelter under your umbrella, and, while the world
believes you armed, those whose independence you guarantee.

Nuclear Reach shows where your weapons can strike, by what carries them there:

| Color | What reaches it |
|---|---|
| Blue | Your own states |
| Orange | Your bombers: the state is next to you, lies in a strategic region where you hold a state, or is next to or shares a region with a subject or a host of your weapons |
| Green | Only your missile submarines, on a coast |
| Pink | Only your ICBMs |
| Pale | Nothing you have |

Green stripes mark a coast both your bombers and your submarines reach. The hover
says why your bombers reach a state, or what would reach a pale one. Before your
first warhead the orange shows where your bombers would fly. Your bombers' reach is
worked out when you pick the map and each month after, and a war that brings a
country into reach shows at once.

### Climate and land maps

The two comfort maps show what a state's
[Local Climate](08-states.md#local-climate) does to its migration attraction: Base
Comfort before any technology eases it, Current Comfort after its owner's, in the
same colors so you can compare them. Building Harshness and Farming Harshness show
what the climate costs construction and infrastructure, and farm output. Extreme
Heat shows the points of heat warming has brought, on a fixed scale so early
warming reads as mild.

Farming Change and Comfort Change show what the climate's change since 1836 has
done, green a gain and red a cost: farm output from frost and heat, with the
owner's Climate Dislocation cut on top, and the comfort that draws or repels
migrants, before any technology.

Emissions colors a state by its share of the world's emissions last year. Pollution
is the state region's, 0 to 255, so every state of a region shares it; it drives
the Pollution Impact the state panel shows. Tourism Appeal is a state's Base
Appeal.

### Map Options

Map Options, below the groups, changes where the Map Room draws its maps, how a
map of figures measures its range, the scale and colors it uses, and whether the
class maps count people or shares. Its header names whatever is off its default,
and a map's tooltip says which options are in force.

| Option | Settings | What it does |
|---|---|---|
| Area | World, Continent, Market, Power Bloc, Country | Limits every map to one continent, your market, your power bloc or your own country. States outside turn slate and show no figure, and a map of figures runs its colors over the states inside. |
| Outliers | Trim 4 Each End, Keep All, Trim 5% | Sets how many states each end of a range leaves out: four, none, or 5% of the states with a figure. |
| Scale | Map Default, Linear, Logarithmic, Ranked | Sets how the colors run between the range's ends: on the curve drawn for the map, straight, by doublings, or by each state's place in line. |
| Color | Map Default, Colorblind-Safe, Grayscale | Sets the colors a map of figures is painted in: the map's own, a ramp that stays readable with color blindness, or grays. |
| Classes | Count, Share | Sets whether a class's button picks its people or its share of the state's people. A class map on the page changes at once; on any other map the buttons are grayed. |

Limit GDP per Capita to Europe and its colors run over Europe's states alone, so
you see how they differ where the world map shows them all as rich. Continent
starts on the one your capital stands in, and each continent's tooltip lists its
strategic regions: the Middle East and Siberia count as Asia, Mexico and the
Caribbean as North America. Market, Power Bloc and Country follow your country, a
month behind at most; if you leave your bloc, the area goes back to the world. In
an area smaller than the world, Trim 4 Each End leaves out at most a tenth of the
area's states at each end.

Outliers, Scale and Color do nothing to a map of categories or on a fixed scale,
such as Leading Cause or City Rank, and their buttons are grayed there. The options
apply to the Map Room only: a system's own journal entry draws its map over the
whole world, in its own colors, whatever you set here.

#### Map scales

Map Default leaves each map on the curve drawn for its figure: straight for some,
most of the color for the common figures on others, a doubling at a time for money
and head counts. Linear runs the colors straight instead. Logarithmic gives each
doubling the same share of the color, so low figures spread apart. Ranked colors
each state by its place in line, lowest to highest, with states that share a figure
sharing a place, so no outlier matters and the Outliers buttons are grayed.

On a map with a meaningful middle, Logarithmic and Ranked work outward from the
middle on each side, and the middle keeps its color. A Ranked map takes its places
when it is measured, so it can be a month old.

#### Map colors

Colorblind-Safe paints every map of figures from one ramp, pale yellow at the low
end to brown at the high, which stays readable with red-green or blue-yellow color
blindness. A map with a meaningful middle runs orange below it and purple above,
near white at it. A state its map sets apart below its scale, such as a company
headquarters at a loss, is blue.

Grayscale runs light gray at the low end to dark gray at the high, with a
meaningful middle at the middle gray. A state with no figure, with none, or off the
scale is striped, since a gray of its own would read as a figure. Company HQs' gold
stripes are not drawn.

### Map buttons

A system's tab has a map button left of the "?" that opens the Map Room on its map:

| Tab | Map it opens |
|---|---|
| Global Warming | Extreme Heat |
| Nuclear Weapons | Nuclear Weapons |
| Air War | Bomber Range |
| Covert Warfare | Agent Networks |
| United Nations | United Nations |
| Cultural Hegemony | Political Models |
| Seabed | Ocean Basins |
| Grand Monuments | Grandeur |
| Colonial Empire | Colonies |
| Power Grids | Power Grids |

The Demographics tab's opens Life Expectancy, with the census's other maps a click
away. Its Net Migration figure has a button to Refugees, and each skill one to its
own map. The Local Climate tile on the state panel opens Farming
Harshness. Banking's button opens its journal entry instead, which colors every
country by the phase of its banking cycle.

Every system in the table but the Seabed and Power Grids also draws a map in its own
journal entry while its page is open (Emissions, for Global Warming). The journal
page covers part of the map, so the crossed-out eye at its top left fades it until
you click it again or close the page. The faded page still takes your clicks.

## Reporting problems

A mod this size has bugs. Report them on the Steam Workshop page or, better, on
the [issue tracker](https://github.com/jakeOmega/Vic3TimelineExtended/issues).
The most useful report says what you did, what you expected and what happened,
and attaches a save and the game's `debug.log` and `error.log` (in the `logs`
folder under `Documents/Paradox Interactive/Victoria 3`). If a mechanic is
confusing even when it works as intended, that is worth reporting too.

Three systems have had the least play-testing: the monetary-policy layer of the
banking system, the United Nations, and nuclear deterrence and crises. This guide describes what their scripts are written to
do. Where the game behaves differently, either the game or the guide is wrong,
and a report helps fix whichever it is.
