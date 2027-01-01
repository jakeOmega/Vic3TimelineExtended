# States and population

The mod changes how people spread across your country and how its states
develop. Crowded states draw fewer migrants, homelands follow the cultures that
actually live in a region, related cultures can merge into one, a state's
tourism depends on what it offers visitors, a government can move settlers onto
an empty frontier, and a yearly census counts your people by age and sex. The
state panel gains tiles that show most of these.

Everything in this chapter is always on except internal resettlement, which the
Internal Resettlement game rule controls (see the
[Introduction](01-introduction.md)), culture merges, which the Culture Merges
rule controls (on by default), and the census, which is experimental and has a
game rule of its own (see [Demographics](#demographics)). How pops of another
heritage group assimilate is set by the Assimilation Across Heritages rule (see
[Assimilation across heritage groups](#assimilation-across-heritage-groups)).

## State panel additions

The mod adds tiles to the state panel's Overview, in two columns of their own
after the game's tiles and decrees: Local Climate and Arable Land head the left
column in every state, and the tiles that show only in some states follow,
Regional Bloc, Power Grid, Migration Crowding and Homeland Dynamics on the
right. Each tile is titled with a game concept you can hover for an explanation,
and its tooltip breaks the numbers down.

The round map button at the corner of Local Climate, Dynastic Wealth, Migration
Crowding, Power Grid and Regional Bloc opens the Map Room on that tile's map. On
your own states, the arrow beside it on Power Grid opens the Power Grids tab,
and on Regional Bloc the bloc's page in the Private Actors window. GDP per
Capita, at the head of the game's own tiles, gives the state's figure and the
country's.

A sixth tab, **Local Affairs**, holds the mod's larger cards: Private Actors,
Grand Monuments, Trophies on Display and Tourism. Each starts folded to one
line with a summary, such as how many firms and locals the state holds or its
tourism output and throughput; click the header to open it. Grand Monuments
holds the monument card, the construction site card and the monuments standing
beside it.

![A state panel's Overview scrolled to its end: the game's tiles, then the mod's in two columns.](images/state_panel.png)

From the 1930s technologies on, the picture at the top of the panel shows the
state as it would look in the decade of its owner's technology: its city, by
the size of its largest city and how well its people live, or the land it works.
Hover the picture to see which one is showing and why, with the figure that
chose it. Below a metropolis, a city shows only where the game gives the state
urban terrain, so two states with similar cities can show a street and a farm.

| Tile | Shown | What it tells you |
|---|---|---|
| Homeland Dynamics | Where a culture could gain or lose a homeland, even while changes are paused | Which cultures are gaining or losing homeland status here, with a progress bar for each, or why progress is paused. |
| Arable Land | Always | Total arable land, how much technologies and other regional effects add to the geographic base, and the arable-land multiplier. In a region several countries share, the land each one's technology adds goes to the whole region, and every part gets a share. |
| Migration Crowding | While the state is over its crowding threshold | Population, crowding threshold, crowding ratio with a bar, and the migration pull penalty. |
| Local Climate | Always | The climate where most of the region's people live: its hottest days, summer humidity, winter temperature, winter sunshine, water and malaria, and Comfort, what the climate costs or adds to the state's migration pull. A cost the climate doesn't impose here is left off the tile and listed as None in its tooltip. |
| Dynastic Wealth | While the state carries a modifier from its Dynastic Wealth or the inheritance law | The state's score heading for its target, and the modifiers it carries from them (Concentrated or Dispersed Property, Land Hunger, and the inheritance law's farming effect), which the state's modifier icons leave out; see [Who inherits](06-politics.md#who-inherits). |
| Regional Bloc | With Private Actors on, in a state of a regional bloc or carrying one of the blocs' or Regional Diversity's modifiers | The name of the bloc the state belongs to and the modifiers it carries from the blocs and Regional Diversity (a Development Board, a State Guard, Non-Compliance, a fiscal compact, Fiscal Autonomy, a Special Economic Zone, a Revenue Clawback, relief, an outlier's drag), which the state's modifier icons leave out; see [Regional blocs](03-economy.md#regional-blocs). |
| Solar Collector | In a state with a Solar Collector or a Solar Receiver | Your country's receiver slots available and generated (3 per staffed level); a receiver's build tooltip also gives the free slots. A megaproject; see [The extended timeline](02-timeline.md). |
| Seabed Licenses | On a coastal state, once your country has had its first share of seabed licenses | The state's ocean basin, the licenses its Deep-Sea Mine levels hold and how many are long-haul, your unused claims in that basin and the claim weight the state adds there; see [Seabed licenses](02-timeline.md#seabed-licenses). |
| Ocean Basin | On a coastal state without the Seabed Licenses tile (another country's, or one that never shared licenses), once you have researched Abyssal Plain Mining | The ocean basin the state faces, whose license pool its mines and ports would count in. |
| UN Mission | While a UN mission works in the state | The mission's type, months, strength and progress; see [The United Nations](10-united-nations.md). |
| Tourism card (Local Affairs) | Always | Tourism output and throughput from each source, with a bar toward each source's cap. |
| Grand Monument card (Local Affairs) | While a Grand Monument stands in the state, yours or another country's | The monument's status, name and dedication, its grandeur with a bar toward its next step, its levels and age once finished, and what it gives the state: tourism output and its dedication's local effect. A contested monument also names its Old Supporters and the group it is Resented By. On your own state, while six monuments stand there, the least grand has Clear It Away, and the arrow at its corner opens the Grand Monuments tab of the Timeline Extended window; see [The extended timeline](02-timeline.md#grand-monuments). |
| Grand Monument (Under Construction) card (Local Affairs) | While a Grand Monument is being built in the state | The levels built, the grandeur they come to, what a level finished now adds, whether levels are still being built, and on your own state the Dedicate button. |

In every version of the mod, the birth, death and workforce effects of laws,
technologies and institutions appear in the birth rate, mortality and workforce
tooltips of a state and its pops as Laws and Institutions lines, one for each
kind of effect rather than one for each law. The workforce line also holds the
workforce effects of amendments, interest groups, Woman Soldiers and pollution.
Each law's or technology's own tooltip still lists its effect.

## Migration crowding

Every state has a crowding threshold of 10,000 people for each unit of its
geographic arable land, the land the state starts with before technologies add
to it, plus 1,000 people for each point of Urban Engineering. Once the
population passes the threshold, the state carries a Population Pressure
modifier that cuts its migration pull. The modifier is recalculated once a
year.

Urban Engineering takes the place of the base game's Construction Sector Max
Level, which the mod's construction has no use for, on the same technologies:
Urbanization gives 10 points, and Urban Planning, Modern Sewerage, Steel-Frame
Buildings and Elevators 5 each. With all five, every state houses 30,000 more
people before crowding. That barely moves a large farming province, but it
doubles the threshold of a state with three units of arable land, so a small
state can still hold a large city.

Public Housing, a government building unlocked by Urban Planning, adds Urban
Engineering to its own state, for each staffed level:

| Method | Needs | Urban Engineering per level |
|---|---|---|
| Model Dwellings | | +100 |
| Sanitary Tenements | Modern Sewerage | +150 |
| Steel-Frame Apartments | Steel-Frame Buildings | +200 |
| High-Rise Apartments | Elevators | +300 |
| Prefabricated Tower Blocks | Prefabricated Construction | +450 |
| Arcologies | Advanced Structural Engineering | +700 |

Technology caps how many levels a state can hold: 12 with Urban Planning,
then +3 with Paved Roads, +5 with Modern Skyscrapers, +10 with
Computer-Aided Design and +5 each with Advanced Nanofabrication and
Programmable Matter, for 40 in all. On the newest method you can build, a
state at the cap houses 1.2 million people with Model Dwellings, 3.6 million
with High-Rise Apartments, 13.5 million with Prefabricated Tower Blocks and 21
to 28 million with Arcologies, before tolerance. With the tolerance your
technologies give, that is between half and nearly all of the world's largest
rich city of the time.

Its upkeep comes out of your budget, so build it where crowding bites: in a
state below its threshold it does nothing. When you pick Public Housing to
build, the list of states shows each one's crowding penalty where other
buildings show productivity, 0% where there is none; the column can't be
sorted.

The penalty starts gently and then climbs fast. Up to ten times the threshold it
grows with the square of the excess; beyond that it adds 10 percentage points
for each further multiple.

| Population (× threshold) | Migration pull penalty |
|---|---|
| 1× or less | none |
| 4× | 5% |
| 7× | 20% |
| 10× | 45% |
| 15× | 95% |
| 20× | 145% |

### Raising crowding tolerance

The Migration Crowding Tolerance modifier multiplies the threshold, Urban
Engineering's share included: +50% tolerance lets a state hold half as many
people again before the penalty starts. The tile's tooltip breaks the threshold
into arable land, Urban Engineering and tolerance; hover the Urban Engineering
and tolerance figures for their sources.

| Source | Tolerance |
|---|---|
| Ministry of Urban Planning (institution) | +10% per level |
| Highway on the Civil Highway, Electric Civil Highway or Autonomous Highway method | +10% per level, scaled by staffing |
| Modern Skyscrapers, Wireless Internet (Wi-Fi), Autonomous Vehicles, Post-Scarcity Economy | +15% each |
| Modern Urban Planning, Advanced Structural Engineering | +20% each |
| Urban Planning power bloc principle | +25% at tiers I to III, +50% at IV, +100% at V, plus +5% per Ministry of Urban Planning level (+10% at IV, +20% at V) |
| National Park building on National Park, National Forest or National Wildlife Refuge | −5%, −7.5% or −10% per level, scaled by staffing |
| Metropolitan Crowding, under the Demographics rule's Full setting (see [The urban pattern and a planned capital](#the-urban-pattern-and-a-planned-capital)) | Up to −10%: it starts when more than 40% of the state's urban people live in its largest city and reaches it at 60% |
| Green Belt or Urban Sprawl, from the Overspill event (see [Demographic events](#demographic-events)) | −10% or +20%, for twenty years |

Ministries are explained in [Ministries](06-politics.md#ministries). The same
tolerance multiplies the densities that open and close a resettlement frontier
(see [The Settlement Authority](#the-settlement-authority)).

## Local climate

Every state region has a climate record, taken where most of its people live:
the hottest day of a typical year and how hard such days are to bear, the
warmest month's humidity, the coldest month's temperature, how many hours of sun
a winter day gets, how much water there is, and how common malaria was in 1836.
The Local Climate tile shows it, and every part of a split region shares it.

Migrants weigh the climate, so a harsh one cuts a state's migration pull, and
through it the pull that draws mass migrations. Six things count:

| Part | When |
|---|---|
| Heat | The hottest days are hot and humid enough to strain the body; each degree costs more than the last |
| Winter | Measured against a winter like London's: a harsher one costs, a milder one adds a little unless the summer is hot |
| Frost | The coldest month averages below freezing, on top of Winter |
| Sunshine | Measured against London's winter sun: a gloomier winter costs a little, a sunnier one adds a little unless the summer is hot |
| Dry land | Water is limited (semi-arid country) or scarce (desert) |
| Malaria | It was seasonal or endemic in 1836 |

Heat counts a region's worst days rather than its average summer, so a steady
warm island such as Hawaii costs little and a city whose summers spike, such
as Paris, a little more. Humid heat counts for more than dry, since damp air
stops sweat cooling the body.

The tile's Comfort row gives the total as a percentage of the state's migration
pull, worked out again once a year, and hovering a reading shows what it costs
before and after technology. In 1836 a hot, humid, malarial state such as
Georgia loses about 27%, Bengal about 50% and Yakutsk about 64%; London loses
nothing and Paris 4%.

A mild, sunny winter with little else against it adds pull, at most 10%: Madeira
gains 10%, Hawaii 8% and Cape Town 7%. A hot summer cancels that, so Bengal's or
Singapore's warm, bright winter adds nothing. Sunshine on its own counts for
little: Denver's bright winters add 3%, Bergen's dark ones cost 1%, and London,
Seattle and Vancouver sit near nothing. Climate never costs more than 80%.

Technologies move each part toward the best climate, for the country that
researches them. A cost shrinks, and a winter moves toward the pull of a mild,
sunny one:

- Frost eases early, with steam heating and concrete.
- Winter moves toward a mild winter's pull more slowly, with heating and
  insulation, and gets there only with the last eras' technologies.
- Malaria goes with Quinine and then Malaria Prevention.
- Water follows mechanized farming, welding and chemistry.
- Heat waits for the 20th century's appliances and air conditioning.
- Sunshine moves last, since a warm, well-lit house doesn't bring the sun out.
  Geoengineering's weather modification brings a little of a bright winter's
  pull, and Terraforming the rest.

No technology lowers a state's comfort, and by the last era every state adds
10%, as the best climates do in 1836. Technology raises every state of a
country alike, so it doesn't change where people move inside the country, but a
country with the technologies draws more migrants than one without. On the
way, air conditioning eases the South's heat sooner than heating closes the gap
between winters, so once central air arrives Georgia costs less than
Massachusetts.

The record is today's climate. With [global warming](15-climate.md) at 0 the
world runs about a degree colder than that, and winters more toward the
poles. As it warms, every state's hot days and winters rise, winters most near
the poles: hot states lose more to heat, and cold ones less to cold.
The base game's own winter cold, which freezes seas and slows ships, is
fixed for each region, so warming leaves it as it is.

A harsh climate also costs the work done in a state, and the tile gives that
in three more rows:

| Row | What it cuts | What causes it |
|---|---|---|
| Building | Construction and infrastructure | Hard frost and scarce water. Technology eases both |
| Farming | Farm and plantation output, and ranching by half as much | Hard frost, scarce water and extreme heat. No technology lengthens a growing season, and irrigation only partly replaces rain |
| Extreme heat | Raises mortality and lowers standard of living, and adds to Farming | Warming that has made the hottest days hotter than in 1836 ([Climate](15-climate.md)). Shown only once it counts |

In 1836 Yakutsk loses 15% of its building and 25% of its farm output, a desert
state such as Arizona 10% and 15%, and London nothing. These take over part of
what the base game's climate traits did: Northern Canadian and Siberian Terrain
and the seven desert traits keep only what the land itself costs, such as sand
and distance, and no longer cut migration pull, which the climate's comfort now
covers.

A mass migration's target needs no arable land, so a city-state or a small
partial state can draw one. Deserts are kept back by their climate instead,
until the technologies catch up.

## Dynamic homelands

With the mod, homelands follow population. A primary culture of yours that makes
up enough of a state's people can gain a homeland there, and a culture that is
not primary and has dwindled can lose one. Each change fills its own progress
bar over years, with no random rolls. A completed change applies to the whole
state region, and you get a notification.

### Enabling homeland changes

Nothing changes until your country enables homeland changes with one of these:

- the Ancestral Citizenship law (Citizenship), Violent Hostility (Minority
Rights) or Linguistic Purity (Language Policy);
- tier II or higher of the Cultural Unity principle in your power bloc;
- the Mass Media technology.

You must also own the whole state region. Losing either condition pauses every
project in the state, and the Homeland Dynamics tile says why. Progress resumes
where it stopped.

### Homeland thresholds

A primary culture without a homeland in the state can start forming one once it
makes up at least the creation threshold of the state's population, 60% by
default. Laws and principles move the creation threshold, but never below 10% or
above 90%.

A culture with a homeland in the state that is not one of your primary cultures
starts losing it once its share falls below the removal threshold. The default
removal threshold is 0%, so no homeland can be removed until a law or principle
raises it.

A culture's progress resets to zero if the state changes owner or the culture
stops qualifying; the tile marks such a project before it is cleared.

### Speed of homeland change

A project gains 10 percentage points a year by default, so a homeland forms or
disappears in ten years. The Homeland Change Speed modifier scales that rate.
Turmoil of 25% or more multiplies it by 1.25, and 50% or more by 1.5. Legitimacy
below 25 halves it, and legitimacy of 75 or more multiplies it by 1.25. The rate
stays between 1 and 95 points a year.

The Promote National Values decree adds +300% speed in its state, which on its
own brings a change down to 30 months. In the states of a party to the UN
Convention on Cultural Diversity, a homeland is lost 30% more slowly at the
Established tier, scaled by the UN's enforcement (see [UN conventions and
agencies](10-united-nations.md#un-conventions-and-agencies)); forming one is not
affected.

Laws and principles that move the three numbers:

| Law or source | Creation threshold | Removal threshold | Change speed |
|---|---|---|---|
| Ancestral Citizenship | −20% | +10% | +50% |
| Violent Hostility | −20% | +10% | +25% |
| Ghettoization | −15% | none | none |
| Linguistic Purity | −10% | +10% | +50% |
| Cultural Assimilation | −10% | +5% | +25% |
| Racialized Citizenship | −10% | +5% | +25% |
| Protection | +10% | −5% | −15% |
| Affirmative Action | +20% | −10% | −25% |
| Universal Citizenship | +20% | −5% | −25% |
| Cultural Unity principle, tier II / III / IV / V | −5 / −15 / −25 / −35% | +5 / +10 / +20 / +40% | +5 / +10 / +20 / +30% |

Other Citizenship, Minority Rights and Language Policy laws, a few technologies
and the language-reform amendments move them too; the tile's tooltip lists every
source. Under Ancestral Citizenship alone, a primary culture needs 40% of a
state to start a homeland, a minority's homeland goes once it falls below 10%,
and each change takes under seven years.

The base game's Ukrainian and Byelorussian Cultural Renaissances involve the
countries that hold the culture's homelands. Once a culture has lost every
homeland, its renaissance closes within weeks of opening, with no awakening or
independence event, and it doesn't open again.

## Cultural acceptance and minorities

When a new cultural community appears in a state, the base game gives it a
temporary local acceptance penalty that wears off over time. The mod makes the
penalty harsher and much slower to fade: a new community starts 40 points of
acceptance down instead of 30 and recovers 1 point a year instead of 3, so the
penalty lasts about 40 years rather than 10. The mod also adds two state
modifiers that act on the penalty:

- Annual Cultural Acceptance closes the penalty faster, adding its value in
acceptance over a year to every culture that still carries one. The Cultural
Integration decree gives +5, the Ministry of Refugee Affairs +0.2 per level, and
tiers III to V of the Cultural Plurality principle +0.25 to +0.5.
- Minimum Local Acceptance limits how deep the penalty can go: no deeper than
−40 plus the modifier's value. Indifference gives +5, Protection +10 and
Affirmative Action +20 (all Minority Rights laws), and Cultural Plurality tiers
III to V give +5 to +10. Without either modifier there is no floor.

Universal Translation (era 11, after Globalization and Social Media) narrows the
language gap for good: it raises your acceptance of cultures that share no
language with yours, or share only a language family with it, by 5
under every citizenship law. It also unlocks the Ubiquitous Translation language
law.

These matter most where migration keeps bringing new communities into a state.
Pops that a culture merge or the Hybrid Cultures language step converts where
they live are not newcomers, so the culture they become carries no penalty in
their state.

The Violent Hostility law and the Cultural Emigration Initiative decree give a
state Violence Against Minorities. Each year, every culture there with
acceptance below 60 risks an outbreak, more likely the lower its acceptance. A
severe outbreak kills 10% of that culture in the state, radicalizes the
survivors, devastates the region and sets off a mass migration; a lesser one
kills 2% and does the same on a smaller scale. Minority laws are in [Rights and
society laws](06-politics.md#rights-and-society-laws).

## Assimilation across heritage groups

The base game assimilates a pop into the most accepted culture where it lives,
whatever its heritage. In the mod that happens only within a heritage group, the
base game's broad families of heritage such as African, European or East Asian,
so an Irish pop in London still becomes English as it would in the base game. A
pop whose heritage group none of your primary cultures shares, such as a Yoruba
pop in New York, is moved by the mod instead, once a year, and the Assimilation
Across Heritages game rule decides what it becomes:

| Setting | A pop whose heritage group none of your primary cultures shares |
|---|---|
| Hybrid Cultures (the default) | Takes up your majority's language and keeps its heritage, in a hybrid culture such as Anglophone African. It joins your majority culture only under a Bodily Autonomy law that allows it, unless its people are neighbors of yours (below). |
| Unrestricted | Joins your majority culture, as in the base game. |
| None | Stays as it is until a Bodily Autonomy law allows it to join your majority culture, unless its people are neighbors of yours (below). No hybrid cultures form. |

Your majority culture is worked out state by state: the primary culture of
yours with the most people in the state, or your capital's where none of your
primary cultures lives there. A Canada with Anglo-Canadian and Franco-Canadian
primary cultures draws Quebec's minorities toward Franco-Canadian and Ontario's
toward Anglo-Canadian.

The mod moves these pops in your incorporated states only, at about the base
game's pace: 2.4% of a pop a year with nothing to speed it, faster with the
laws, institutions and decrees that speed any assimilation, and slower where the
pop has radicals or its culture high fervor. A pop in one of its own homelands
doesn't assimilate unless something allows it there, such as the Promote
National Values decree or Linguistic Purity.

Your Minority Rights law decides which pops can assimilate, here as everywhere:
under Ghettoization only those at Provisional or Full Acceptance; under Violent
Hostility, Open Prejudice and above; under Discrimination and Indifference,
Latent Hostility and above; under Cultural Assimilation, Protection and
Affirmative Action, everyone.

Since the mod does the moving, a pop's panel doesn't show the base game's
assimilation line for it. After the mod's yearly step has taken people from a
pop, its Culture row shows an assimilation icon whose tooltip names the culture
they join and how many people a year. Where the mod moves none of a pop's
people, the icon shows grayed, and its tooltip gives the reason: an
unincorporated state, the pop's homeland, an acceptance too low for your
Minority Rights law, slavery, Ethnostate, no Bodily Autonomy law that allows it,
or something that brings the rate to zero.

A culture new to a state starts 40 points below its usual acceptance there and
gains back a point a year, so recent migrants can wait decades.

It may also show the pop assimilating into another culture of its own heritage
group that lives in the state, which the mod still allows. Under Unrestricted
the mod then moves as many people of that culture to your majority culture each
year, so the result is the base game's. AI countries follow the same rules.

![A pop's Culture row with the assimilation icon, its tooltip naming the culture its people join each year.](images/assimilation_icon.png)

Under Hybrid Cultures, a pop that doesn't speak your majority's language takes
it up first. Where a culture of the pop's own heritage group already speaks it
and belongs in your country, the pop joins that culture instead of a hybrid: a
culture whose homeland the state is, or one that shares a homeland state you
hold with one of your primary cultures. So an African-heritage pop in the United
States becomes Afro-American, in New York as in Georgia, while a Britain that
has taken Georgia makes Afro-Americans there and Anglophone Africans in London.
Either way the pop now shares your language but not your heritage, so it gets
the acceptance your Citizenship law gives a shared language.

Hybrid cultures exist for 84 languages: the most widely spoken in 1836, more of
Africa's and the Americas', and the twenty-five new languages culture merges
create. Where your majority culture's language has none, pops are treated as
under None.

Joining your majority culture across a heritage group, the step after the
language under Hybrid Cultures and the only step under None, needs a Bodily
Autonomy law or [The New Tongue](11-influence.md#specialties), which gives up to
a quarter of the usual rate. Without that form, it never happens under Natural
Form. Under Licensed Modification it runs at half the usual rate, and under
Morphological Freedom, Clade Citizenship and Prescribed Form at the full rate.
Each law's own assimilation figure applies on top, so Prescribed Form is the
fastest way across and Clade Citizenship's −300% can stop assimilation
altogether.

Those laws open from the Morphological Freedom technology (era 12), so under
Hybrid Cultures or None a pop keeps its heritage group for most of a game.
Slaves never join a culture of another heritage group; under Hybrid Cultures
they take up the language and go no further.

Neighbors need no law. The base game's heritage groups divide peoples who have
long shared the same land, such as Greeks and Turks. So under Hybrid Cultures
and None a pop joins your majority culture at the full yearly rate, with no
hybrid step, when two things hold:

- its heritage group and a primary culture's are one of the nine neighboring
  pairs in the table;
- you hold a state that is a homeland of both its culture and that primary culture.

| Heritage group | Its neighbors |
|---|---|
| Middle Eastern | European, African, Central Asian, South Asian |
| East Asian | North Asian, Southeast Asian, South Asian |
| South Asian | Middle Eastern, East Asian, Southeast Asian |
| Central Asian | Middle Eastern, North Asian |

A Turkey that holds Aydin makes Turks of the Greeks in Ankara, and a Greece that
holds Macedonia or Crete makes Greeks of the Turks in Athens, while a Greece
with no state that is also a Turkish homeland still makes Greek-speaking hybrids
of them. In the same way a China that holds Shengjing assimilates its Manchus.
Pairs that meet through settlement or slavery, such as Europeans with the
peoples of the Americas, Africa and Siberia, stay apart. Slaves don't cross this
way either.

Ancestral Citizenship closes the way while it is in force: under any setting and
whatever your Bodily Autonomy law, no pop joins a culture of another heritage
group, a neighbor's included. Under Hybrid Cultures pops still take up the
language. Under Unrestricted, a country with Ancestral Citizenship assimilates
only within its heritage group, which the base game doesn't do.

You can change the rule mid-game. Hybrid pops keep their culture: under
Unrestricted they go on to join your majority culture at the yearly rate, and
under None they stay until a law lets them across. A game begun before the rule
was added has no hybrid cultures, so it plays as Unrestricted unless you set it
to None.

## Culture merges

Closely related cultures can merge into one national culture over a few
decades: North and South German pops become German, Yankee and Dixie pops
American, and Occitan pops French. A merge starts in a country that holds most
of its constituent cultures and treats them as equals. Each year a share of
their pops converts. Once the merged culture is 60% of the merging peoples in a
constituent culture's homeland, every remaining pop of that culture in the
world switches at once. One culture where there were several clears homeland
thresholds more easily, and leaves the game fewer pops to simulate.

The Culture Merges game rule controls the system and is on by default. In a
game saved before it was added, the merges that make a new culture never start.
If you turn it off mid-game, every merge pauses where it stands: converted pops keep
their new culture, and each merge carries on when the rule is turned back on.

A second rule, Cross-Family Culture Merges, also on by default, controls the
four merges of cultures that speak unrelated languages, such as Flemish and
Wallonian into Belgian. Off, none of them starts; turned off mid-game, a
running one takes in no culture that needs Universal Translation, and the
cultures already in it finish converting.

### Merges and their cultures

The mod defines 54 merges. A merge's core cultures must all qualify before it
can start; an optional culture joins once it qualifies too, while the merge runs
or after it is complete. Most merges make a new culture, and thirteen, marked
existing, fold their constituent cultures into one that already exists, as
French takes in Occitan. A culture can belong to several merges,
but to only one running merge at a time. The tier, explained
[below](#starting-a-culture-merge), is the one a merge starts on; a culture
marked with another tier joins on that tier's conditions.

| Merge | Core cultures | Optional cultures | Tier |
|---|---|---|---|
| German | North German, South German | Alemannic, Eastern German | 1 |
| East Slavic | Russian, Ukrainian, Byelorussian | none | 1 |
| French (existing) | French, Occitan | Wallonian, Catalan (tier 2) | 1 |
| American | Yankee, Dixie | Afro-American (tier 1b) | 1 |
| Anglophone | English, Yankee (American once that merge is complete) | Anglo-Canadian (tier 1), Australian (tier 1), Scottish (tier 1), Dixie (tier 1), Afro-American | 1b |
| Latin | French, Italian, Spanish, Portuguese | Romanian | 2 |

Every merge is in the [Culture merge
list](20-appendix-reference-lists.md#culture-merge-list).

### Starting a culture merge

Each merge has a journal entry under Timeline Extended Systems, such as Cultural
Merge: German. It appears once one of the merge's core cultures is a primary
culture of yours and you have Pan-nationalism, whatever the merge's tier. Until
the merge can start, the entry lists its conditions and checks off each one that
holds; then a button, Begin the German Merge, starts it, and its tooltip lists
anything still missing. The AI starts a merge as soon as it qualifies. Only one
country runs each merge, and once another country has started it, your entry
ends.

The entry's description ends with a line for each optional culture: whether it
has joined or switched, or else the first of its conditions it still fails, with
the figures from the last yearly census.

The conditions are measured across your sphere: your country, your subjects and,
if you lead a power bloc, its members. For every core culture:

- your sphere holds at least 60% of the culture's pops that live in its homeland
  states (pops elsewhere don't count);
- every country of your sphere that holds a tenth or more of the sphere's share
  of those pops, and the one that holds the most, accepts the culture fully: its
  average acceptance is at least 80, Full Acceptance (Provisional Acceptance
  isn't enough), or 90 for a tier 1b culture;
- the core cultures' average standards of living across the sphere are less than
  3 apart. Once a yearly census has measured them, the condition names the
  best- and worst-off core cultures, their standards of living and the gap.
  Only cultures already held and accepted are measured.

An optional culture's standard of living only has to be less than 3 below the
best-off core culture's (the merged culture's, once every core culture has
switched). Living better than the core cultures never keeps it out.

Each constituent culture has a tier, set by how close it is to the others:

| Tier | The culture shares with the others | Technology | Also needed |
|---|---|---|---|
| 1 | A language and a heritage | Pan-nationalism | Nothing more |
| 1b | A language, across heritages | Mass Media | Acceptance of 90, and 30 years held and accepted together |
| 2 | A language family | Television | 50 years held and accepted together, and the merges it builds on complete (French and Italian for Latin) |
| 3 | A heritage group only, across language families | Universal Translation | 50 years held and accepted together, and the Cross-Family Culture Merges rule on |

A merge starts on its core cultures' tiers, and each optional culture joins on
its own. The years count from when you have Pan-nationalism and one of the
merge's core cultures as a primary culture, even before you have the technology
for the merge's tier, and only while the culture is held and accepted; they keep
what they have when it isn't. The culture's condition in the journal entry gives
its years so far against the years it needs.

The mod sets some tiers by hand where history differs from the game's traits:
Occitan and Wallonian join French at tier 1, Catalan at tier 2, and Boer joins
South African at tier 3. A tier 3 merge's culture speaks a language of a family
of its own.

Four tier 3 merges share a culture with another merge that neither builds on
nor is built on: Anglo-Canadian is in Anglophone and Canadian, Flemish in Dutch
and Belgian, Wallonian in French and Belgian, and Alemannic in German and Swiss.
Whichever of the two takes the culture in first keeps it.

Two tier 2 merges have no core cultures and start on a share instead: Latin
American, the Spanish- and Portuguese-speaking cultures of the Americas, and
Pan-Bantu, the Bantu-speaking cultures of central, eastern and southern Africa.
Their entry appears once one of their cultures is a primary culture of yours,
you have Pan-nationalism and your sphere holds at least 30% of all their
cultures' pops.

Each culture qualifies on its own, held, accepted, with its 50 years and a
standard of living no more than 3 below the qualifying cultures' average, and
the merge can start once the cultures that qualify hold at least half of all the
roster's homeland pops and at least a quarter of each pillar's: Spanish and
Portuguese speakers for Latin American; the Congolese, Eastern, Southern and
Southwestern Bantu heritages for Pan-Bantu.

The cultures that qualify then found the merge, and others join as optional
cultures do. If the cultures that joined fall below 40%, or a pillar below a
quarter, the merge stalls: no pop converts until they are back at half with
every pillar. The merge is complete once every founding culture has switched.

Eight tier 3 merges start on a share the same way, each with a language family
of its own:

| Merge | Led by | Pillars |
|---|---|---|
| European | French | Romance, Germanic and Slavic speakers |
| Indian | Hindustani | Indo-Aryan and Dravidian |
| Middle Eastern | Mashriqi | Semitic, Iranian and Turkic |
| Ethiopian | Amhara | Semitic and Cushitic |
| Pan-American | Yankee | English and Romance speakers |
| East Asian | Han | Chinese, Japanese and Korean |
| Southeast Asian | Javan | Austronesian, Tai and Austroasiatic |
| West African | Hausa | Volta-Niger, Mande and Chadic |

Each takes in the merges beneath it as cultures of its own: European lists
German, Latin, Pan-Slavic, Anglophone and the rest. Every one of their cultures
joins at tier 3, with Universal Translation and 50 years together. Some of these
share cultures with a neighbor: European with Middle Eastern and Pan-American,
Southeast Asian with East Asian and Indian, and West African with Pan-Bantu.
Whichever takes a culture in first keeps it.

Four indigenous merges start on a share too, with tier 3's rules but Mass
Media and 30 years together in place of Universal Translation and 50:
Native American (Algonquian leading; Algic, Siouan and Iroquoian speakers as
pillars), Mesoamerican (Nahua; Uto-Aztecan, Mayan and Oto-Manguean),
Native South American (Quechua; Quechuan and Tupian) and Siberian (Yakut;
Turkic and Tungusic). Only a country with one of their cultures as a primary
culture can start one.

Pan-Asian is the last merge, over East Asian and Southeast Asian. It can start
only once one of those two is complete, and then measures each of them as a
pillar: the cultures that qualify, the finished merge's culture among them,
must hold at least half of each side's homeland pops, not the usual quarter.
While the other side's merge is still running, its cultures are taken, so
Pan-Asian waits for that merge too. It takes Universal Translation and 50
years together.

Most merges also have a condition of their own: what history says had to be
settled before these peoples became one. Some need a nation formed, and count
it for good once you have: German needs Germany or Central Europe, Italian
Italy, Scandinavian Scandinavia, Yugoslav Yugoslavia, Czechoslovak
Czechoslovakia, Platine Rio de la Plata, Gran Colombian Gran Colombia, Andean
Peru-Bolivia or the Federation of the Andes, Dravidian Dravida Nadu and
Indonesian Indonesia. Japanese needs the Honorable Restoration concluded, or
the Bakufu law gone. The conditions below must keep holding instead, and while
one fails the merge pauses: no culture joins or converts, even after the merge
is complete.

| Merge | Its own condition |
|---|---|
| American | Slavery settled one way or the other, and any civil war over it ended: Slavery Banned with The Slavery Debate over, or slavery legal in every state under Slave Trade or Debt Slavery. Legacy Slavery and Colonial Slavery keep it shut |
| Anglophone | Slavery Banned |
| French, Han, Arab, East African | Public Schools, or 60% literacy under any school law |

State Religion forbids Public Schools, so a country that keeps its state
church reaches the schooling condition through literacy, under Religious
Schools. Afro-American pops (in American) and Afro-Brazilian pops join only under
Slavery Banned. A merge's journal entry lists its condition with the others.

A few cultures wait while any country has a base-game journal entry open that
works on them. A merge doesn't start while a core culture waits: East Slavic for
the Ukrainian and Byelorussian Renaissances, American for Readmit the
Secessionist States, and Brazilian for the Ragamuffin War. It waits at most 20
years, then goes ahead, and its condition gives the years waited so far. A waiting
optional culture stays out until the entry closes, or in American until the start
has waited its 20 years: Afro-American (Equality for All) in American and
Anglophone, and Dixie (Readmit the Secessionist States) in Anglophone.

A culture that has switched has no people left, but it keeps the fervor of the
culture it became: each month its fervor is set to the merged culture's, and at
the switch the merged culture takes the switching culture's fervor if its own is
lower. So base-game content that reads it goes on working: German National
Identity completes on German fervor once North and South German have switched,
The Balkan League reads Yugoslav fervor where it read Serb, and the German,
Italian and Yugoslav national movements can still form. Ukrainian and
Byelorussian are the exception: their fervor fades once they switch, so their
Cultural Renaissances don't open for a people who have become East Slavic.

Once a culture has switched it also leaves your primary cultures, and those of
every country that had it, as soon as nothing in the base game still depends on
it. A base-game journal entry that reads the culture keeps it while any country
has that entry running. Until 1936 it also stays while a country that needs it
to form (Italy, Scandinavia) doesn't exist, and for the base game's historical
characters and laws that ask for it. From 1936 only a running journal entry
keeps it.

Rulers and generals of the old culture take the merged one when it goes. A
ruler's title that belonged to all of the merged people stays: a German empire
keeps its Kaiser, and the United States its own forms of government. A French,
Japanese, Swedish or Brazilian title stays while the capital is in that nation's
homeland. Party names, and the titles of nations that share their homelands,
such as the Swahili sultans, fall back to the general ones. Companies the mod
adds for a culture stay open to the culture it merged into; the base game's own
companies for it do not.

You can still form the countries the old cultures could: the merged culture
counts for every formable that listed one of them, so a Germany that is only
German can form the European Union. A formable that asks for a share of its
cultures' homelands counts the merged culture's homelands too, which after a
wide merge such as Latin is far more land. The merged culture also takes the
traditions of the core cultures that switched into it, so East Slavic keeps
the acceptance Russian's Russosphere tradition gave.

### How fast a merge converts

When you start a merge, its culture becomes one of your primary cultures. Each
year a share of every joined culture's pops in your sphere converts to it.
Subjects and bloc members convert at half the pace their own literacy,
urbanization and Culture Merge Speed give, and gain the merged culture as a
primary culture where the culture they convert is one of theirs. Pops that
have already converted still count toward a culture's hold.

A culture switches in about 20 years in a country that holds all of its homeland
and has 80% literacy, 40% urbanization, Public Schools, a level 3 Ministry of
Culture, Radio and Film, and in about 40 in one with 30% literacy, 10%
urbanization and none of those. Only your sphere's pops convert, so the less of
a culture's homeland your sphere holds, the longer the switch takes: about 28
years at 80% and 40 at 70% in the first country. A sphere that holds just 60%
converts its own pops but can't switch the culture until it holds more of the
homeland, unless enough of the merged culture already lives there.

Culture Merge Speed raises the pace; a running merge's status line gives yours,
and hovering it shows where it comes from:

| Source | Culture Merge Speed |
|---|---|
| Public Schools (Education System law) | +10% |
| Ministry of Culture | +5% per level |
| Radio | +10% |
| Film | +5% |
| Mass Propaganda | +10% |
| Federal System (State Power law) | −20% |
| Devolved Administration (State Power law) | −40% |
| Multilingual Federalism (Language Policy law) | −35% |

However many penalties you carry, a merge never falls below a tenth of its
normal pace. A pop's literacy and its state's urbanization matter about as much
as the bonuses together. Pops living outside the culture's homeland states
convert twice as fast, and a pop whose acceptance is below 60 converts at a
tenth of the pace.

If a core culture's hold falls below 50%, or the core cultures' standards of
living drift more than 4 apart, the whole merge stalls until the hold is back at
60% and the gap under 3; so it does while a condition of its own that must keep
holding fails. The entry's status line then says the merge is stalled and why:
the culture out of reach, or the best- and worst-off core cultures, their
standards of living and the gap.

An optional culture also stalls on its own conditions, among them a standard of
living more than 4 below the best-off core culture's. A country of your sphere
whose acceptance of a culture falls below 75 (85 for a tier 1b culture) stops
converting that culture until it is back at 80 (90), and the rest of the sphere
carries on. Nothing converted is lost while a merge stalls.

<!-- screenshot: a running Cultural Merge journal entry, its status line and Merge Progress bar in view -->

### When a culture switches

Each constituent culture switches on its own, at the yearly count, once the
merged culture holds 60% of that culture's homeland states, counted against the
culture's own pops there and those of every other culture still merging. Where
cultures share a homeland, as Serbs, Croats and Bosniaks do in Bosnia, none can
switch early on the strength of its neighbors' conversions. The Merge Progress
bar shows how close the least converted culture is to switching; it is full
when the merged culture holds 60%. The entry's status line gives the share
itself. At the switch:

- every pop of the culture in the world converts, whoever owns it;
- every homeland state of the culture becomes a homeland of the merged culture too;
- every country with the culture as a primary culture gains the merged culture as
  one.

The country converting a culture hears of it in an event when that culture
switches: the one running the merge, or the one that brought the culture into a
complete merge.

When another country runs a merge, you hear of it if it reaches you: one of
its cultures is a primary culture of yours, or you hold a homeland of one. An
event tells you when it begins and when it completes, and a popup each time
one of those cultures of yours switches. If it doesn't reach you, a notice in
the feed tells you when it begins and when it completes. These events are for
information only: their one option changes nothing.

The old culture keeps its homelands, and it stays a primary culture only while
base-game content still needs it (see [Starting a culture
merge](#starting-a-culture-merge)). Its homeland in a state lasts as long as the
merged culture's homeland there: when [dynamic homelands](#dynamic-homelands)
remove the merged culture's, the old culture's goes too.

The merge is complete once every core culture has switched, and its journal
entry completes once every culture that joined has. A complete merge belongs to
no one: any country that has the merged culture or a core culture as a primary
culture, and the merge's technology, can bring in a culture that qualifies in
that country, the country that completed the merge included. The culture joins
at the next yearly count, and that country's subjects and bloc convert it.

The journal entry closes once the merge is complete, and comes back when your
sphere holds a tenth of the people in the homeland of a culture that could still
join.

A merge that builds on another, such as Latin on French, takes the other's
culture only once that merge is complete with every joined culture switched, or
before any culture has joined it, and from then on the smaller merge takes no
more cultures. A culture that never joined the smaller merge stays separate
afterwards: Corsicans who never joined the Italian merge stay Corsican once
Italian has become Latin.

If a revolution topples the country running a merge, the winner carries it on.
If the country is annexed, the merge goes idle with its progress kept, and any
country that qualifies can start it again from where it stood. In a complete
merge, if the country converting a culture is annexed, the merge lets go of that
culture, keeping the pops converted so far. Another merge can then take it, or
any country that qualifies can bring it in again. The merge also lets go of a
culture once the country converting it has converted none of it for 20 years in
a row, for example after losing its homeland.

### Merges and base-game content

Some base-game content reads a switched culture's pops directly, and after a
switch it finds none (fervor is kept; see [Starting a culture
merge](#starting-a-culture-merge)). Historical characters keep their old
culture; clothing and ship names tied to a switched culture don't carry over to
the merged culture; and some texts show a merged culture's plural name as its
singular. The Western Border (Russification) counts East Slavic pops as Russian,
so the East Slavic merge doesn't hold it back; its panel lists the success
condition twice. The Brazilian merge exists only without the Colossus of the
South content, whose own nation building merges the same cultures.

## State tourism

Tourism is a luxury good in the mod, made by the Tourism Industry building
(unlocked by Romanticism, see [The extended timeline](02-timeline.md)) and
bought by wealthy pops. Two state modifiers, refreshed monthly and shown on the
tourism card, set how much a Tourism Industry makes: Tourism Output and Tourism
Throughput.

### Tourism output

Three sources on the card set a state's output bonus:

| Source | Bonus |
|---|---|
| Base Appeal | A score for each state region, from its scenery, climate and townscape. It runs up to +100%; Wyoming scores 90%, Nebraska 20%, and any region without its own score gets 20%. A region's historical monuments count under Monuments and in its Grand Monuments instead, so their share goes with them: Attica's Acropolis takes 40 of its 100, and Base Appeal reads +60% while the Parthenon gives it back; Lower Egypt's pyramids take 50 and the Pyramids of Giza give it back. Ruins still buried, such as Teotihuacan, take theirs until they are dug up. The tooltip says how much has moved. |
| Cities | +100% for the largest city in the world, 5% less for each place below it, nothing below 20th. See [World city rankings](#world-city-rankings). |
| Monuments | +10% for each monument. The wonders that stood in 1836 give more: the Taj Mahal +40%, Angkor Wat +30%, and Hagia Sophia, the Vatican, the Forbidden City, Saint Basil's Cathedral and the White House +20%; the Great Mosque of Djenné gives +20% once rebuilt in Eastern Mali. |

The card's "All modifiers" line adds everything else that changes output. A
Grand Monument adds +10% for each step of its grandeur (see [Grand
monuments](02-timeline.md#grand-monuments)). An Airport or Spaceport adds +15%
per level, scaled by staffing. A Highway adds +5% on the Civil, Electric Civil
and Autonomous Highway methods and +2.5% on the Industrial and Electric
Industrial ones. Laws add between −30% (Secret Police, Outlawed Dissent) and
+15% (Universal Citizenship). Pollution, turmoil and obstinance cut output in
proportion to how bad they are, at their worst by 200%, 100% and 50%, so heavy
pollution can shut a state's tourism off entirely.

### Tourism throughput

Five sources set a state's throughput bonus, and each capped one shows a bar
toward its cap:

| Source | Bonus | Cap |
|---|---|---|
| Excess Infrastructure | The infrastructure the state produces less what its buildings use: +25% at 10,000, +50% at 30,000, +75% at 90,000. Each point adds less than the one before. | +100%, never quite reached |
| Art | +1% per Creative Industry level up to 20, +0.25% up to 100, +0.05% up to 500, +0.01% up to 1,500 | +70% |
| Parks | +25% with a National Park, rising with Base Appeal to +37.5% | +37.5% |
| Skyscraper | +10% | none |
| Visa Waivers | From the [treaty article](09-diplomacy.md), by the share of the world's GDP your partners hold together: +10% at a tenth of it, +15% at three tenths | +20%, never quite reached |

Railways and Highways raise Excess Infrastructure by supplying infrastructure.
Each building you add uses some, so a crowded industrial state has little to
spare for visitors.

The "All modifiers" line for throughput also carries the Promote Tourism decree
(+50%) and bonuses from events.

## World city rankings

Each month the game ranks every state in the world by city size: the services it
produces (only with an Urban Center), weighted up by its average standard of
living, ×1.5 for a capital and ×1.5 for a great power's states, halved for an
unrecognized country. The tourism card shows the rank. The top 20 get the Cities
bonus to tourism output, from +100% for first to +5% for twentieth; nothing else
uses the ranking.

## Demographics

The census is experimental. The Demographics game rule controls it, set to Full
by default: choose Display only or Disabled when you start a new game. With it
off, some laws, technologies and decrees still list lines only the census reads,
such as Contraception or Health Care Access; their names are grayed out and end
in (Demographics off), since they do nothing. The rest of this section describes
the census with the rule on.

With it on, every state keeps a census of its people by single year of age and
by sex. It is taken when the game starts and again once a year, and it opens a
Demographics tab in the Population panel, beside the base game's four, and a
Demographics subtab on the state panel's Population section. The tab is open
from the first day.

Under the Demographics rule's Full setting, the census sets each state's births
and deaths from its age structure, children per woman and causes of death,
described below. From its first step in a state, the Laws and Institutions lines
(see [State panel additions](#state-panel-additions)) go. The effects the census
models become part of its own rates. These are the child labor and women's
rights laws, the health laws, the Contraceptive Pill, State-Sponsored Family
Planning, vaccines and antibiotics, mild starvation, Primogeniture's larger farm
families, which late marriage replaces, and Forced Heirship's smaller ones,
which Family Limitation replaces.

The late medical technologies' cuts to deaths become part of its rates too (see
[Life extension](#life-extension)). Other effects, such as those of Communal
Child-Rearing, the State Eugenics Program, the Sexual Revolution and the
family-policy laws, and effects on the whole state, such as pollution,
devastation or a decree, apply at the census's rate. Either way, a new law or
technology takes effect at the state's next census step, up to a year later.

An effect on some of a state's people, such as severe starvation, applies to
their rate in the base game. The deaths that mines, plantations, construction
sites and working conditions add for their workers are part of the census's work
deaths instead: those workers still die more often than their neighbors, but the
state's total follows the census. Private Health Insurance's cut for the wealthy
works at the census's rate, and no pop's deaths fall below half of it.

A state's birth rate and mortality tooltips show the census's part as Census:
Births and Census: Deaths. The Birth Rate and Mortality lines it takes over, on
most laws and technologies, end in (Demographics).

Under Full the census also sets each state's workforce, from who is of working
age and how many of them work. The working ages run from 15, or 17 under
Compulsory Secondary Education (children of 10 to 14 work at a share each child
labor law lists among its modifiers), to the pension age, or with no pension law
for as long as people's health allows. The two extra years of school cost a
young, growing country about 7% of its workers and an old, rich one about 4%.

Men of working age mostly work; how many women work depends on the women's
rights laws, the technologies that free women's time and the state's lower
strata, whose women work under any law. This replaces the laws' and
technologies' own flat workforce lines: in 1836 a state works about as in the
base game, but a rich modern country has a sixth to a quarter fewer workers than
the flat lines would give it.

Each yearly count sets a state's workforce to the census's figure, shown as
Census: Workforce in its workforce tooltip. The game's own count takes up a new
figure only as people are born, so while it trails, the census sets the line
past its figure, far enough to close about half the gap in a year if births
allow (no pop is set past 95% workers this way). Where it trails by two points
or more and births are too few, the game also runs up to 20 extra births and as
many extra deaths per 1,000 people a year until it catches up; the population
and the census's figures leave them out.

A new pension age or women's rights law shows in the workforce within a few
years, more slowly where few children are born. Under Full, the laws' and
technologies' Workforce Ratio lines say what the census does with them: the ones
it counts toward how many women work read Women's Work, and the rest read
Workforce Ratio (replaced by the census), grayed out.

Under Full the census also decides who is qualified for which job. Each state
keeps six skills: Letters, Science, Mechanics, Crafts, Commerce and Command.
What its people can be trained to depends on their literacy and wealth, on
whether the state accepts them, and on serfdom and the laws that hold a caste
back. Three things raise single skills in incorporated states: each level of the
Ministry of Education adds 33% to Science, and each level of the Ministries of
Science, Commerce and War adds 5% to Science, Commerce and Command. Universities
raise all six by the people they teach out of everyone in the state. A level on
Scholastic Education adds about 10% in a state of 1.5 million people, but only 1%
in one of 15 million, so build them where your people are.

Each skill moves toward what the people can reach by a few percent a year, as
the young replace the old, so a better school law pays off over a generation,
and a neglected one costs you as slowly.

Skills also pay off when most people share them, whatever their jobs. Under Full
each skill gives your country a bonus of its own, which starts at a skill of 1 and
is full at 4. Every state counts by its workforce, and a state above 4 counts no
more than one at 4, so a few brilliant cities can't make up for the rest. A gold
star marks each skill that gives a bonus now, and hovering it shows how much.

| Skill | Bonus at full strength |
| --- | --- |
| Letters | +10% bureaucracy |
| Science | -10% deaths from chronic illness |
| Mechanics | +7.5% manufacturing throughput |
| Crafts | +10% services output |
| Commerce | +3% investment pool contribution from every profession |
| Command | +30% training rate, +10% morale recovery |

Skilled people also move within your country. Each year every state puts 1% of its
skills into a national pool, and the pool goes back out by the skill the states' jobs
call for. States full of offices, factories and universities slowly gain, and farming
states lose, but the country's total stays the same: only schools, literacy, wealth and
immigration add to it.

Migrants carry skills across borders. Those who leave are on average 20% more skilled
than those who stay, so a country that loses people loses skill as well. Those who
arrive bring what the world's migrants have that year, which the Demographics tab
shows when you hover a skill. Immigration from poorly schooled countries lowers a
well-schooled country's average for a time, and raises a backward one's.

Laws change who comes and who goes. Selective Immigration draws migrants 50%
more skilled than the world's average, Guest Workers 15% less, while Migration
Controls and National Quotas add 10%. Selective Immigration and Guest Workers
also bring more workers and fewer families, Guest Workers most of all.
Persecuting minorities, Outlawed Dissent, Censorship and Serfdom drive the
trained abroad, while Protected Speech and the Ministry of Science help keep
them. Closed Borders stops most of that loss.

People who flee devastation, famine, unrest or occupation count as refugees, and
they come at every age. Refugee Intake sets how many of a country's immigrants
are refugees: the Ministry of Refugee Affairs raises it 10% a level and the UN
refugee convention up to 25%, while Border Inspection lowers it 10%, Migration
Controls 30%, Guest Workers and Selective Immigration 40% and National Quotas
60%. A law's skill bonus never applies to refugees.

Under Full, a state in serious trouble sends up to 2% of its people abroad each
year. Two thirds go to neighboring countries first, the rest farther. A country
takes in up to 2% of its own population a year, more or less with its Refugee
Intake, and only cultures it accepts well enough. Refugees need 20 less
acceptance than other migrants, and 5 less again for each level of the Ministry
of Refugee Affairs. Closed Borders takes nobody, and neither do countries in
serious trouble or at war with the one people flee. The Net Migration tooltip
counts those who left and those who came.

Each profession draws on a mix of skills and needs a certain level of them, high
for engineers and officers, low for clerks and farmers. That gives the share of
your workforce trained for it. The people already in the profession count among
its trained, so once every trained person has the job, it grows only as fast as
your skills do. Nobody loses a job over it. Each quarter the census sets the
pops' qualifications from this, in place of the game's monthly growth, and a
pop's qualifications tooltip reads Set each quarter from the state's skills
(Demographics). Engineers draw mostly on Science, so a country that wants
industry late in the game needs schools long before.

Modern work asks for more. Later production methods raise the level for
professionals (the base game's Academics, renamed because they include doctors
and lawyers), bureaucrats, officers, clerks, machinists and shopkeepers, by the
figure they list as Skill Needed, and a few technologies add 5% or 10% across
the country. Government Administrations on Internet Communications need
bureaucrats four times as skilled as in 1836, so your schools have to keep up
with your upgrades. A state still on older methods keeps the lower level.
Engineers' level never rises.

With Old Age Pension, you choose the pension age with five buttons on the
Demographics tab. A setting holds for five years once chosen, and the AI picks
its own with the same considerations: a heavy bill or debt toward Raised or
Linked to Average, high unemployment toward Early. The two linked settings follow
Old Age From, the age at which your people have fifteen years of life left, which
the tab shows above the buttons.

| Setting | Pension age | What you gain and what you pay | Interest groups |
|---|---|---|---|
| Early Retirement | 60 | More of the old retire and jobs open for the young; the largest bill and the smallest workforce. | Trade Unions +2, Industrialists −1 |
| Standard | 65 | The default. It grows more generous as lives lengthen, since more people live to draw it, and for longer. | None |
| Raised Pension Age | 70 | A smaller bill and more old people at work. | Trade Unions −2, Rural Folk −1, Industrialists +1 |
| Linked to Average Longevity | Five years below Old Age From for all your people, the treated included; at least 65 | Follows lengthening lives, so the bill stays in check. Once longevity treatment spreads, the treated pull it up, and those who still age may die before they reach it. | Trade Unions −1, Rural Folk −1, Industrialists +1 |
| Linked to Common Longevity | Five years below Old Age From for the people outside longevity care, whose bodies still age; at least 65 | Grayed out until longevity care begins, since until then it gives the same age as Average. After that it stays within reach of those who still age, but the treated draw it for life, so the bill grows. | Trade Unions +1, Rural Folk +1, Industrialists −1 |

The pension age changes at once, but a linked setting moves toward its target by
at most one year each year; the bill and the workforce follow at the next
census. Under Full, Old Age Pension costs money for its pensioners: each year's
census sets a weekly expense worth 6% of your output per person for each
pensioner, per level of Social Security: Census: Pension Bill, which the Budget
panel's Breakdown tab lists under Old-Age Pensions.

A rich country at Standard with a fifth of its people pensioned pays about a
fifth of its revenue. Universal Basic Income and the Post-Scarcity Economy pay
everyone already and have no pension bill.

An older people also needs more care: the Ministry of Health costs more
bureaucracy as the census's health need rises above 1836's, and 5% more for each
of seven chronic-care technologies (Modern Pharmaceuticals, Telemedicine,
Personalized Medicine, Genetic Engineering, Rejuvenation Therapies, Molecular
Assemblers, Biological Immortality): about two fifths more for a rich country
today.

Outside Full none of this changes anything, and the buttons are grayed.

The census also counts each state's men of fighting age, 20 to 39, its young
adults and its men per 100 women aged 20 to 59, and takes war dead from the men
of fighting age. Under Full each count sets a state modifier, refreshed at the
state's yearly census:

- **Census: Fighting-Age Men** scales the state's conscription by its share of
  men of fighting age against 1836's: a state short of young men raises fewer
  conscripts, and one rich in them proportionally more, with no upper limit. An
  aging country loses conscripts as its people grow older. This one stays out of
  the state's modifier list; the conscription tooltip names it and the Fighting-Age
  Men row on the Demographics tab shows the figure.
- **Census: Youth Bulge** appears where young adults aged 20 to 29 are more than
  18% of the people while work is short. With 24% young adults and a fifth of
  the workforce without work, radicals from movements rise by 25% and the effects
  of turmoil by 15%. Past that each factor keeps adding at half the pace, up to
  twice those figures.
- **Census: Fewer Men** appears below 90 men per 100 women, as after a war with
  many dead. Fewer women marry, so children per woman fall with the balance (by
  at most a fifth), more women work, and support for women's rights movements
  rises, by 25% at 80. **Census: More Men** appears from 110 men per 100
  women and raises radicals from movements and the effects of turmoil, by 15%
  each at 130. Past those marks both keep growing at half the pace, up to twice
  their size at 60 or 170.

Under Full the state's Gini sets one more: **Census: Inequality** appears where
it is above 0.45 and raises radicals from movements, and support for the
socialist and labor movements, by 5% for each 0.1 above that, twice as fast
above 0.70, with no cap.

The census books migration as whole families once a state gains or loses many
people in a year, so migration alone seldom carries a state's balance past 90
or 110. Internal resettlement is the exception: settlers arrive as their program
recruits them, so a penal colony fills with young men and a Land Grants frontier
with families. The American West of 1836, from Michigan and Wisconsin to
Missouri and Arkansas, also starts with the surplus of men the 1840 census found
there, and so do the Old Southwest and Florida.

Display only keeps the tabs and changes nothing: births, deaths and the
workforce follow the base game's rules, and the tab reports what they produce.
Disabled also removes the census and both tabs. Dynastic Wealth and its effects
on each state (see [Who inherits](06-politics.md#who-inherits)) keep working
under all three.

### What the tab shows

The tab covers your country as a whole. Most figures have a tooltip that explains
them, and some break the figure down for your capital.

| Section | What it shows |
|---|---|
| Overview | Eight readings, each with an icon and a figure beneath: natural change (births less deaths per 1,000 people), net migration, life expectancy (over 10,000 past 10,000 years; the share of infants who die), the leading cause of death and its share of deaths, children per woman, median age (the share aged 65 and over), the working-age share (the dependency ratio) and the Gini coefficient (Dynastic Wealth and its target). Hover a reading for more; the life expectancy, children per woman and median age hovers also give the world's average and the great powers', worked out each January from every country's latest census. |
| Causes of Death | Last year's deaths per 1,000 people and a pie of those deaths by cause; see below. |
| Population pyramid | Men per 100 women aged 20 to 59 (the figure the sex balance's effects follow) and at all ages, then people by five-year age band (wider rows past 85 where many live past 100), with an outline twenty years ahead; once longevity care exists, a button shows the people in care at their biological ages. |
| Work and Retirement | The workforce as the working-age share times the share of them at work, plus those still working past the working ages; old age from (the age with fifteen years of life left; None when no age has); under Old Age Pension the pension age with its five buttons, the pensioners and, under Full, the pension bill; then health need against 1836's, the men of fighting age with the conscription they give, and young adults where they are many while work is short, with up to ten of the states where they are, strongest first. |
| Longevity | Once longevity care exists: Living to 100, the mean biological age beside the calendar one, the share of people within the care's reach, with the health system's part and the wealth from which the market brings it, and the longevity gap. |
| Family Policy | Under Full, your Family & Reproductive Policy law and the measures it allows, each with its running cost, its term and a button; the measures only other laws allow, dimmed. See [Family policy measures](#family-policy-measures). |
| Skills | The six skills, each with its figure now and, where it is moving, the one it is heading for; then the professions that ask for qualifications, by strata. Beside each stand the icons of the skills it uses, the most important first (up to three), the share of the workforce trained for it and, under Full, how many trained people there are for each job filled in it: 1.0 means nobody is left to hire. Hover a skill for what raises it, or a profession for its mix and counts. The skills themselves are described above. |
| History | Eight charts by year, over 5, 20 or 100 years: births and deaths per 1,000 people, net migration, life expectancy, children per woman, median age, deaths by cause, the Gini coefficient and Dynastic Wealth. A mark over a year shows war dead (your wars killed more than 1 in 100,000 of your people that year), a famine or a demographic event. |
| Wealth | The Gini coefficient, the average income of each stratum, a line naming which of four kinds of inequality the two figures make (Old Money, New Money, Quiet Dynasties or Broad Middle; the Gini is high from 0.40 and Dynastic Wealth above 50), and what sets the Dynastic Wealth target, with your states highest and lowest in it; the arrow beside each opens it. |
| Where people live | Urban share, the largest city's share of urban people, the effective number of cities, the urban pattern, how many of your states are Metropolises with up to ten of them listed, your largest cities (three, and up to ten under Show All), each a town named on the map with the people it is estimated to hold, and your three largest urban states. Under Full, the urban pattern's tooltip shows its effects. |
| States | Your ten largest states, with people, life expectancy, median age, children per woman and Gini; hover a row for its age shares, men per 100 women (aged 20 to 59 and at all ages) and Dynastic Wealth, and click it to open the state. Show All lists up to 40. |

The "?" at the right of the tab's header opens the Help page, How Demographics
Works, which explains the method, topic by topic, from the census to work and
retirement and longevity. A state's Demographics subtab has the same "?" at its
top right.

Every state the tab lists, in States, Where people live and Work and
Retirement, opens on its Demographics subtab when you click it.

The subtab shows one state's overview, causes of death, pyramid, work and
retirement (without the buttons), longevity, skills (hover a row for the level
the profession needs here), wealth and modifiers, in the tab's order, for any
state you open, and says when the state is next counted.

Its Modifiers section lists the standing modifiers the census gives the state,
each with its tooltip: Census: Inequality, Youth Bulge, Fewer Men and More Men,
the Longevity Gap, Metropolis, Dispersed Towns, Primate City and Provincial
Neglect. The state's own modifier list leaves them out, because the yearly count
works each one out again; the Planned Capital, and the modifiers your choices in
a demographic event give, stay in the list with their time left.

The first count of a state comes from the age structure its own birth and death
rates would settle into, so 1836 opens with a settled population, not a baby
boom or a gap.

National Info, the base game's Census Data window renamed, which the Population
panel's button opens for your country and which shows any other country's pops
too, has the census as well ([Introduction](01-introduction.md)). Its
Demographics tab, beside Pops, the base game's list, holds the same sections as
the Population panel's tab for whichever country the window shows, in three
columns.

Its Wealth section leaves out the strata's average incomes, which only the
Population panel shows. For another country it leaves out what only a played
country has: the buttons, the pyramid's twenty-year outline, and, for a country
that is not a major power, the history, whose empty charts say so. The tab shows
while the Demographics rule is on.

### Reading the pyramid

The pyramid has a row for each five years of age, from 0 to 4 at the bottom to 85
and over at the top, with men on the left and women on the right. A wide base
means many children; a column that narrows slowly means few births and long
lives. Hover a row for the numbers.

Where people aged 100 and over make up at least 1% of a state or country, its
top row splits into wider rows: 85 to 99, 100 to 124, 125 to 149, 150 to 199,
200 to 249, 250 to 299, and 300 and over. A row shows while the people of its
age and older are at least 1% of the people, and the highest row shown also
holds everyone older. A row wider than five years is drawn per five years of
age, so its bar compares with the rows below it; hover it for the people in it.
These rows have no outline. The biological view splits the same way by
biological age.

The pale outline behind the bars carries your people twenty years forward at the
census's own birth and death rates for this year, five years at a time. It
leaves out migration and holds the rates where they are, so it shows where
today's course leads, not a forecast. Only your own country gets it.

### Reading the figures

Each year, the people of every age lose their dead at that age's rate, the
newborn enter at age 0, and the war dead, people killed by events and migrants
are taken from or added to the ages they belong to. The war dead are people aged
18 to 40, nineteen in twenty of them men.

#### Births and family size

Children per woman follows wealth and women's legal standing, and two customs
lower it. Under late marriage, strongest at the start in north-western and
central Europe, women marry in their mid-twenties and many never marry. Under
birth spacing, strongest in Japan and slight in China and Korea, couples space
and stop births by custom.

Modern contraception wears both away, and health care wears away birth spacing;
women's paid work and farms that pass whole to one heir make late marriage more
common. Both customs also spread slowly from neighboring states.

Children per woman then falls with literacy, child survival and city life, and
family policy moves it (see [Family policy measures](#family-policy-measures)).
Under Full, the figure shown is what births came to that year, so decrees,
famine and other effects on births count in it; its tooltip lists them as births
added on top of the census.

The means to plan a family grow with literacy and with contraception:
Vulcanization, Feminism, the Contraceptive Pill and Modern Pharmaceuticals each
add some, in any order, spreading over decades after they are researched (about
half in use after 17 years), and State-Sponsored Family Planning adds more,
whoever can read. Their tooltips show each line.

Under Full, family limitation adds to them too: the share of couples who stop at
the family size they want by older methods, which France starts with at 60%. It
spreads from neighboring countries that practice it, grows under Forced Heirship
in farming countries and in nearly universally literate ones, less under a state
religion, and never falls back, though modern contraception takes over its part
of the means as it arrives. It shows as Family Limitation among a country's
modifiers.

Under Full, too, where a cultural hegemon's culture outweighs yours (the Foreign
Cultural Benchmark), the size of family its people want pulls yours a little
toward it: a few percent at most, shown as the cultural hegemon's example in the
children-per-woman tooltip.

#### Deaths and health care

Life expectancy follows five causes of death, which standard of living,
medicine, health laws and institutions bring down. Under Full it also counts the
deaths added on top of the census, such as pollution's (up to a quarter more
deaths in a fully polluted state), devastation's and severe starvation's.

Medicine saves lives only as far as health care reaches. Markets and charity
give some care everywhere; a health law adds more with each level of the
Ministry of Health, in incorporated states only, up to four in five people under
Charity Hospitals, nine in ten under Private Health Insurance and everyone under
Public Health Insurance. So a Public Health Insurance law does little before
antibiotics, and medicine without a health system reaches less than half the
people.

Once any country has researched Antibiotics, a country under No Health System or
Charity Hospitals is sent A Report on Social Insurance, which can pass Public or
Private Health Insurance at once; it comes sooner when a neighbor's infants die
far less often or after a war that cost a generation, and a shelved report
returns no sooner than ten years on.

From Modern Vaccines, vaccination campaigns and pharmacies carry medicine
against infection to some of the rest, more where more people read. Sewers and
safe milk cut infection in towns over decades, from Modern Sewerage a little and
from Pasteurization most: in full where three in five people are urban, less in
a rural state.

The medical technologies and the health, policing, criminal justice, pension and
labor laws show what they do to each cause in their tooltips. Deaths from
accidents and violence fall with each level of the Ministry of Public Safety in
incorporated states: 3% a level under a Dedicated or Militarized Police Force,
2% under Local Police or Private Policing, nothing under No Police. Restorative
Justice lowers them 4% and Rehabilitation-Focused Criminal Justice 8%; Penal
Labor Camps raise deaths at work.

Technologies make work and everyday life safer whatever the laws: Dynamite,
Electrical Generation and Steel Railway Cars prevent a fifth of deaths at work,
and Prefabricated Construction, Industrial Robotics, Containerization and
Knowledge Economy take that to nine in ten. Modern Urban Planning,
Computer-Aided Design and Cellular Networks prevent two in five deaths from
accidents and violence, half once Autonomous Vehicles is researched. One law
goes further: under Clade Citizenship, people born to bodies built for the work
raise those to nineteen in twenty deaths at work and thirteen in twenty from
accidents and violence.

Medicine cuts deaths from infection from age 5 by more than infants' and small
children's, since it cures the tuberculosis, typhoid and pneumonia that killed
the young and adults in 1836, so in a rich country they die of infection about
as rarely as in the rich world today; Personalized Medicine and Advanced
Nanofabrication cut deaths from infection to about a sixth of that. Genetic
Engineering and Rejuvenation Therapies let medicine prevent nine in ten deaths
from chronic disease where it reaches, and Molecular Assemblers and Biological
Immortality nearly every one.

Life expectancy and infant mortality are the census's own figures, before
famine, war and disasters.

Medicine also takes time to arrive. A new medical technology, health law or
Ministry of Health level moves a state's medicine part of the way at each yearly
count: a tenth of the gap at first, and up to just over a third once the
Electric Telegraph, Modern Nursing, Radio, the World Wide Web and Telemedicine
are researched.

A party to the Global Pandemic Response, the convention that founds the World
Health Organization, closes a further share, larger as the UN's enforcement
rises. A power bloc's Healthcare principle closes a further twentieth from tier
II and a tenth from tier IV, and adds a little health care access with each
Ministry of Health level: half a point at tiers I and II, one point at III and
IV, one and a half at V.

Under Full, the Medical Outreach decree closes a further fifth of the gap at
each count in one state. It can be issued only in a state whose next count would
leave its medicine short of the targets, and it ends once the state has caught
up.

Turmoil raises deaths from accidents and violence, by half at full turmoil.
Where the map marks a state with malaria (most of tropical Africa, parts of
Indonesia and the Pacific islands), deaths from infection run higher, more so
with severe malaria, until Malaria Prevention; Quinine protected colonists, not
the people who lived there, so it changes nothing here. A power bloc's
Healthcare principle brings a quarter of malaria's toll under control at tier
III and half from tier IV, for members still without Malaria Prevention.

The Causes of Death section, on the tab for your country and on the subtab for
one state, splits last year's deaths in a pie: infection and hunger, chronic
illness and old age, accidents and violence, work, childbirth, people killed by
events, and war and devastation. The census counts deaths, not causes, so the
five causes share out its own deaths by each cause's rate in each age band, at
the body's age for people in longevity care; the rest are counted as they are.

Under Full the game also adds deaths on top of the census's own (famine,
pollution, devastation, dangerous work, decrees and events), and each counts
under its own cause: severe starvation and epidemics under infection and hunger,
pollution and the climate's heat under chronic illness, dangerous workplaces
under work, and devastation's dead, people of every age, beside the war dead.
Each of those effects' tooltips names the cause it counts under.

Hover a cause for its rate against a poor country's without modern medicine,
what makes it up, where medicine is heading and, under Full, how many of its
deaths the game added on top. Below the pie are health care access and, for
infection, chronic illness and childbirth, the share of their deaths treatment
prevents among the people medicine reaches; a state's subtab shows where each is
heading while it moves.

Under Full the Deaths row's tooltip gives the census's own death rate against
the game's. The Landowners' Famine Reserves is the exception: under Full the
census sets the farm workers' saved lives against the rest of the state, so it
moves deaths within a state without lowering them.

An arrow beside a figure shows whether it rose or fell since the last census.
Life expectancy rising is green; the other figures are neutral. Arrows appear
only after the census has been brought forward a full year twice, so in a new
1836 game the first ones come with the census at the end of 1838. Births and
deaths per 1,000 people appear from the first full year.

### The urban pattern and a planned capital

The urban pattern counts each state as one city and its urban people as everyone
who does not work a farm, plantation, ranch, mine or other rural workplace. The
pattern is Primate when the largest city holds 40% or more of all urban people,
Dominant from 25%, Balanced from 10% and Dispersed below that.

Under the Full setting a Dominant or Primate pattern has effects; Balanced and
Dispersed are the baseline. Your largest city gets Primate City, with more Urban
Center and University throughput and migration attraction. Every other state
gets Provincial Neglect, with less migration attraction, higher penalties from
turmoil and, where the state has a culture of its own, more support for its
Cultural Minority Movement.

Both grow with the largest city's share of urban people, from nothing at 25% to
these figures at 50%: Urban Center throughput +20%, University throughput +10%
and migration attraction +25% for the city, migration attraction −15%, turmoil
penalties +15% and cultural minority support +15% for the rest. Past 50% they
keep growing at half the pace, to twice these figures when one city holds all
the urban people. A country of fewer than three states gets neither. Each state
takes the new figure at its yearly count, and the Urban Pattern tooltip names
your largest city and shows the current figures. Under Display only it says what
Full would do.

Within a state, the metropolitan share is the share of the state's urban people
who live in its largest city. It reads Metropolis at 60% or more, Leading City
from 40%, Several Cities from 20% and Market Towns below that, on the Settlement
row under Urban People on the state's subtab (a state with fewer than 5,000
urban people has none). The share moves a twentieth of the way to its target
each year.

The national capital, a World Market Hub and a Financial District raise the
target; a large region, a farming and mining economy, infrastructure to spare
over what the state uses, Migration Crowding and urban planning (the Ministry of
Urban Planning, Planned Towns and a Planned Capital) lower it, and a country's
urbanization raises it most at half its people in towns and lowers it a little
below a tenth or past nine tenths. Hover the row for each term as a bar.

Under Full a share above 40% has effects, which at 60% are: the state crowds 10%
sooner, its people give 20% more infrastructure, its Urban Center works at 10%
more throughput, turmoil penalties rise 10% and families are a little smaller.
Past 60% all but the crowding and family size keep growing at half the pace, to
nearly twice their size at the highest shares. Below 20% its towns give up to
20% less infrastructure. Where People Live counts your Metropolises.

Its Largest Cities list names real towns and estimates the people in each. A
state's towns are its capital and whichever of its port, mining, farming and
logging towns have work of their kind, as the map names them, ordered by the
people at that work, with farm, mine and logging work counted at a quarter. The
largest holds the state's metropolitan share of its urban people, and each next
town that share of what is left. A town you renamed keeps the map's name there.

The decision Plan a New Capital, also under Full, moves your seat of government
away from your largest city. It appears once you research Modern Sewerage and
can be taken with Steel-Frame Buildings, a Dominant or Primate pattern, 100
authority to spare, at peace and outside any diplomatic play, when you have not
moved your capital recently, and once in 50 years. It offers up to three sites:
your largest incorporated states that are a homeland of one of your primary
cultures, hold at least 1% of your people, and are neither the capital nor the
largest city. The capital moves at once.

| You pay | You get |
|---|---|
| 3% of a year's GDP, at once | The capital in the chosen state |
| 100 authority for five years (Building the New Capital) | Planned Capital on the new capital for 20 years: migration attraction +25%, state construction efficiency +20%, infrastructure +10 and Government Structures throughput +10% |

Planned Capital ends if the capital moves away again. Not now spends nothing,
and the decision stays open; it is also what happens if you let the choice
lapse. A site you lose, or a war that starts, while the choice is open takes
that site off the list. A planned capital draws migrants and building to a
region your largest city leaves behind, so over the years it can lower that
city's share and with it Provincial Neglect. The AI plans one only with a
Primate pattern of 42.5% or more, eight states or more, a largest city crowded to
Migration Crowding's ceiling (ten times the reference density), and the money
in its treasury.

### Life extension

From mRNA Therapeutics on, medicine slows aging itself as well as treating
illness, and the census tracks each person's body apart from the calendar.
People in longevity care age nine-tenths of a year each year with mRNA
Therapeutics, seven-tenths once Personalized Medicine, Genetic Engineering and
Synthetic Biology follow, half a year with Rejuvenation Therapies, and not at all
with Biological Immortality, under which bodies older than 35 also wind back
toward 35. Children are never treated: people join at 25.

Who is in care depends on your laws and your people's wealth. Each law below
lists its part among its modifiers.

| Law | Longevity care |
|---|---|
| Public Health Insurance | Everyone the health system reaches. |
| Charity Hospitals | A quarter of those it reaches. |
| Private Health Insurance, No Health System | The market alone; Private Health Insurance brings its price down twice as fast. |
| Mandatory Augmentation | At least nine in ten people. |
| Unrestricted Augmentation | The market reaches 20 levels of wealth further down. |
| Regulated Augmentation Market | The market's price falls half again as fast; with Private Health Insurance, two and a half times as fast. |
| Human Purity | None. |

The RejoovenEsense company also brings the market 10 levels of wealth further
down while its prosperity bonus is active.

The market reaches the rich first: from your first aging technology, people
from wealth 80 can buy care, and the line falls about a level a year, faster with
the technologies that spread medicine. Care rolls out as fast as new medicine
spreads, and a ban winds it down the same way; people who lose care keep the
bodies they have and age normally from there. The Longevity section shows the
share in reach and the gap between those in care and those not, as the chance of
living to 100.

Under Full, people in care die at their bodies' rates. Where the market reaches
the rich first they die less, so your wealthy pops grow against the poor. The
health system's share of the care costs your Ministry of Health more
bureaucracy.

Women in care can have children they put off, and births nobody planned go on as
long as their bodies allow, even past 50 by the calendar; State Youth Centers on
Ectogenesis carry a share of planned births with no risk in childbirth. A
society that stops aging turns a slow decline into slow growth, about 1% a year
at 1.6 children per woman: the brakes are the means to plan a family and the
size of family people want.

Old Age From rises with longer lives and reads None once no age has fifteen
years left; Linked to Average Longevity follows it, Linked to Common Longevity
follows those not in care, and the AI moves to Linked to Common when the gap is
wide. Under Full a wide gap also costs you politically: the Trade Unions and the
Rural Folk lose up to 3 approval, more the wider the gap and the fewer of your
people are in care, and the labor movement gains support in the states where the
gap is widest.

Mental Health Awareness cuts deaths from accidents and violence, and Mind
Backups halves deaths from accidents, violence and work among the people in
care, whose minds it restores to new bodies: a state with half its people in
care loses a quarter of those deaths. Outside Full these technologies cut deaths
by a flat share, and nothing else of this changes the game.

With Mind Backups and a Mind Upload Nexus, under Full, people in care who face
death from illness or old age upload instead and go on as minds, as far as your
Nexuses have room: a million minds a level, shared across the country. Their
bodies die and leave your states' people, but Living to 100 counts them as
living, deaths per 1,000 leave them out, and the Longevity section's Uploaded
Minds row shows how many you host. Minds are not pops, so the population the
game shows everywhere else leaves them out. Each year a thousandth of the minds
choose to end.

A Nexus makes only what its minds produce: an empty one makes nothing, and a
full level about five times what a Nexus makes outside Full, most of it
software, with its research bonus following the same share. That share moves
only with the yearly census, so a new Nexus makes nothing for a year or two:
your country's census counts its levels, each state's census over the next year
uploads into them, and the country's next census counts the minds, which the
Nexus puts to work within a month.

The fill is fastest in the decades after Biological Immortality, while bodies
that aged before it still die of old age; once they have wound back, few in care
die of illness and a Nexus fills slowly. If you lose Nexus levels, the minds
that no longer fit are archived, frozen, and come back before anyone new uploads
once you build again.

### Family policy measures

Under the Full setting, the tab's Family Policy section lets you act within your
Family & Reproductive Policy law. It shows the law in force, a row for each
measure that law allows, with its running cost, its term and a button, and,
dimmed, the measures only another law allows; hover one for the laws that allow
it. Under Display only the rows show what each measure would do and the buttons
are grayed.

A measure takes effect as soon as you start it and costs its upkeep while it
runs: a weekly share of GDP for the ones paid in money, recalculated each year,
authority, or a costlier Ministry of Education. A measure acts on every state at
once, so the ones that need enforcement cost more authority than a decree does
for one state, and one child with the Crash Campaign takes 700. As with a
decree, a measure paid in authority can't start until you have its upkeep free,
and Birth Limit can't tighten to one child without the further 100; ending a
measure needs no authority. Each also moves the approval of the interest groups
its tooltip lists.

Once started, a measure runs for at least five years, and its button can't end
it before then. A change to a law that doesn't allow a measure ends it at once,
with a notice, and taking it up again under another law starts a new term.

Under Communal Child-Rearing your form of government adds measures: a Council
Republic or Anarchy also allows Sex Education, and a Single-Party State or
Autocracy that has outlawed dissent also allows Honors for Large Families and
Restricted Contraception. A change of government ends what the new laws don't
allow.

Birth Limit's button moves from two children to one child, then ends the limit.
The Crash Campaign ends itself after five years and can't return for ten.

| Measure | Laws that allow it | What it aims at | Upkeep |
|---|---|---|---|
| Child Allowance | Pro-Natalist Policy, Communal Child-Rearing | Families want more children | 0.5% of GDP a year, more where children are many |
| Family Housing | Pro-Natalist Policy, State-Sponsored Family Planning, Communal Child-Rearing | Offsets half of city life's pull toward smaller families | 0.25% of GDP a year, by the share of people in cities |
| Honors for Large Families | Traditional Family Structure, Pro-Natalist Policy; Communal Child-Rearing under a Single-Party State or Autocracy with Outlawed Dissent | Families want a few more children | 50 authority |
| Restricted Contraception | Pro-Natalist Policy; Communal Child-Rearing under a Single-Party State or Autocracy with Outlawed Dissent | Families have less means to plan their children; more mothers die; the feminist movement gains support | 200 authority |
| Parental Leave | State-Sponsored Family Planning, Communal Child-Rearing | Families want more children, and more women work | 0.3% of GDP a year if every woman of working age worked, less as fewer do |
| Free Contraception | State-Sponsored Family Planning, Population Control Measures, Communal Child-Rearing | Families have more means to plan their children | 0.1% of GDP a year |
| Sex Education | State-Sponsored Family Planning, Population Control Measures; Communal Child-Rearing under a Council Republic or Anarchy | Knowing how to plan a family reaches people as if literacy were 20 points higher | The Ministry of Education costs 10% more bureaucracy |
| Later, Longer, Fewer | State-Sponsored Family Planning, Population Control Measures | Families want fewer children | 150 authority |
| Birth Limit | Population Control Measures | Families want far fewer children, fewer still at one child; once Microprocessor is researched, more boys are born than girls | 300 authority, 400 at one child |
| Rural Exemption | Population Control Measures, with Birth Limit | Halves Birth Limit for farming families, by the state's share of Peasants and Farmers | None |
| Crash Campaign | Population Control Measures | Families want fewer children still; legitimacy −10 and more radicals from movements | 300 authority |

The census reads a measure at each state's next yearly count: how many children
families want, city life's pull toward smaller families, the means to plan a
family, mothers' deaths in childbirth and, once Microprocessor is researched,
how many boys are born per 100 girls. Births follow over the year after.

Under Full, Pro-Natalist Policy itself makes families want a few more children,
and the law's own boost to births and Population Control Measures' cut no longer
apply: the measures carry those laws' force. Pro-Natalist Policy with Child
Allowance, Family Housing and Honors adds about 0.3 children per woman in a rich
country that has few, for 0.4–0.5% of GDP a year. Restricted Contraception,
Birth Limit and the Crash Campaign move births further, at their political
price. The Children per Woman tooltips list family policy beside the other
terms. Parental Leave's women's work counts toward the workforce as the women's
rights laws' does.

A power bloc's Healthcare principle cuts the money upkeep of Child Allowance,
Family Housing, Parental Leave and Free Contraception for its members: by 10%
at tier III, 20% at IV and 30% at V. A running measure's upkeep follows at your
next yearly count. The authority upkeeps stay as they are.

The AI starts the measures that raise births when its population shrinks or many
of its people are old, and the ones that lower births in a famine, when half its
people live in states crowded to Migration Crowding's ceiling, or with a youth
bulge, as its treasury and authority allow, at most one measure paid in money a
year. It takes Restricted Contraception, Birth Limit's one child and the Crash
Campaign only when the need is pressing and its legitimacy is high.

### Demographic events

Under the Full setting, ten events mark the moments the census records:

| Event | Comes with |
|---|---|
| The Demographic Dividend | A working-age share a tenth above 1836's |
| The Baby Boom | The end of a long war with heavy losses |
| The Lost Generation | War dead past a twentieth of the men of fighting age |
| The Graying of the Nation | Pensioners at a fifth of the people |
| The Youth Bulge | A fifth of the people in their twenties while work is short |
| Missing Girls | 110 boys born per 100 girls under Birth Limit |
| Bare Branches | 110 men per 100 women |
| The Empty Villages | An old, shrinking farm state |
| The Overspill | A Metropolis state crowded to Migration Crowding's ceiling |
| The Last Generation? | Biological Immortality |

Each comes at most once in 25 years, and the Last Generation? once a game; at
most one of the yearly ones arrives each year. The Lost Generation and the Empty
Villages offer only harms: each choice spares one and pays its own cost. Some
choices use the census's own levers: the pension age, Birth Limit and, for the
Overspill, your Settlement Authorities' Planned Towns. Every event and choice is
listed in [Demographic event
list](19-appendix-events.md#demographic-event-list).

![The Population Pyramid on the Demographics tab: men and women by age, with pale bars for the same ages twenty years on at today's rates.](images/demographics_pyramid.png)

## Internal resettlement

Internal resettlement is government-run settlement of an empty frontier. You
build a Settlement Authority in a thinly populated state. Each month it recruits
settlers across your country under its program and moves them there. You never
choose a culture or religion to move: programs select by occupation, strata,
acceptance and radicalism.

The Internal Resettlement game rule has three settings. Enabled (the default)
gives everyone every program their laws allow. AI Voluntary Only is the same for
players, but each month it switches AI countries off Penal Transportation,
Special Settlements and Rustication. Disabled removes the system. Moving people
between countries by treaty is a different mechanic, the Population Transfer
article in [Diplomacy](09-diplomacy.md).

![A Settlement Authority's building panel. Its three production method groups sit at the bottom left, and the tooltip shows the settlers who arrived last month.](images/settlement_authority.png)

### The Settlement Authority

The Settlement Authority is a government building available from the start of
the game, with a low construction cost. It can only be built on an open
frontier, measured over the whole state region whoever owns each part:

- a new Authority needs fewer than 2 people per km²;
- an existing one keeps running, and can add levels, until the region reaches
10 people per km².

These figures hold at a world population of one billion, about the world's
population at the 1836 start, and grow in proportion to it: at two billion
people they are 4 and 20. A frontier is thin compared with the rest of the
world, so it closes only when its region fills faster than the world grows.

[Migration Crowding Tolerance](#raising-crowding-tolerance) multiplies both
densities as it does the crowding threshold: at +50% tolerance and one billion
people they are 3 and 15. The tolerance that counts is that of the state the
Authority stands in, although the density is the whole region's, so two owners
of one region can face different limits. The building's requirements show the
region's current density against each limit, with the two multipliers. In an
1836 start the open frontiers include the American West, Siberia, the Kazakh
steppe, Hokkaido and the Argentine pampas.

An Authority can have up to 5 levels. Nationalism, Civilizing Mission, Mass
Propaganda, Keynesian Economics and Civil Rights Movement each add 5, to a
maximum of 30. Capacity and costs scale with level.

When the region reaches the closing density, the Authority is wound up and you
get the event "The Frontier Is Closed". To keep settling, build one on the next
frontier.

### Resettlement programs

The Resettlement Program method decides who is recruited and how many move each
month. Half the capacity comes with each level and half depends on staffing, so
a new Authority moves settlers from the first month and speeds up as it fills
its jobs. The state's modifiers show the total as Settlers Moved per Month. The
table gives each program's settlers a month for every fully staffed level.

| Program | Needs | Recruits | Settlers a month per level | Die in transit |
|---|---|---|---|---|
| Land Grants | nothing | Unemployed and peasants of the lower strata who are at least second-class citizens; no peasants under Serfdom | 300 | none |
| Military Colonies | Standing Army | As Land Grants, but fully accepted only | 250 | none |
| Penal Transportation | Law Enforcement; not under Guaranteed Liberties, Restorative Justice or Rehabilitation-Focused Criminal Justice | Lower-strata pops in which at least a fifth are radicals | 100 | 5% |
| Organized Colonization | Railways | Unemployed, peasants and laborers of the lower strata who are at least second-class citizens | 500 | none |
| Special Settlements | Mass Propaganda and Collectivized Agriculture; not under Guaranteed Liberties, Protected Speech or Right of Assembly | Farmers | 1,000 | 15% |
| Development Program | Keynesian Economics; not under Laissez-Faire | As Organized Colonization, plus machinists, engineers and clerks, all at least second-class citizens | 800 | none |
| Rustication | Mass Media and Single-Party State; not under Guaranteed Liberties, Protected Speech or Right of Assembly | Laborers and clerks who do not work in farming, plantations, ranching or subsistence | 800 | 1% |
| Managed Retreat | Environmental Movement | Everyone except slaves, from coastal states while you suffer Coastal Flooding or Coastal Population Relocation, and from states hit by a nuclear strike or a weapons accident | 600 | none |

Programs cost bureaucracy, paper and staff. The voluntary programs and Managed
Retreat also use services; Military Colonies and the coercive programs (Penal
Transportation, Special Settlements and Rustication) hire soldiers and use small
arms instead. Slaves are never recruited. If a law change retires the running
program, the Authority falls back to Land Grants. Managed Retreat's damage comes
from [Climate events](15-climate.md#climate-events) and [What a nuclear strike
does](14-nuclear.md#what-a-nuclear-strike-does).

Each program also speeds up the destination's incorporation and its growth as a
colony, by 10% to 25%. Military Colonies also reduce the effect of turmoil there
by 25%, and Penal Transportation and Special Settlements raise mortality there.
These bonuses grow with the month's arrivals and reach full strength at 2,000
settlers a month, so a small or idle Authority buys little of them.

### Settlement plans and transport

The Settlement Plan decides what settlers build. Any plan works with any
program, and every plan adds +1 migration pull per level to help the frontier
hold its settlers.

| Settlement plan | Needs | Effect on the destination |
|---|---|---|
| Homesteads | nothing | Virgin Soil: +10% farm and ranch throughput and more subsistence output. No arable land is added, and the bonus ends with the Authority. |
| Work Settlements | nothing | The Authority employs 100 laborers per level and uses tools; +10% mining and logging throughput, more infrastructure. |
| Planned Towns | Modern Urban Planning | +10% construction, more infrastructure and migration pull; employs engineers and uses services. |

The settlement bonuses scale with arrivals in the same way as the program's.

Transport adds capacity for every fully staffed level and costs transportation
goods:

| Transport | Needs | Extra settlers a month |
|---|---|---|
| Overland | nothing | none |
| Rail and Steamship | Railways | +200 |
| Motor Transport | Combustion Engine | +400 |
| Airlift | Commercial Aviation | +600 |

### How settlers are recruited

Each month an Authority works down your other states, most eligible people
first, until its capacity is met; it skips other Authorities' states. A state
gives at most 2% of its eligible people a month across all your Authorities, and
any draw of fewer than 100 people from a pop is skipped, so a pop smaller than
5,000 is never recruited. The Authority's Modifiers tab shows "Settlers arrived
last month" and "Died in transit last month", and each source state's modifiers
show how many it gave.

The Resettlement Recruitment Drive decree steers recruitment. Every Authority
recruits from a drive state before any other, and may take 4% of its eligible
people a month instead of 2%, which reaches pops of 2,500 or more. The decree
lowers the state's migration pull by 10% and needs at least one Authority
elsewhere.

### Costs and consequences of resettlement

Coercive programs lose some recruits in transit. Special Settlements radicalize
the farmers left behind, and Rustication the laborers and clerks.

Settlers press on the people already there: each month, destination pops below
second-class citizens gain radicals in proportion to the arrivals.

Each program has one political modifier for your country, however many
Authorities run it. It reaches full strength when the program settles 0.25% of
your population a year, and fades over several years after it stops (a third is
left after one year).

| Program | Interest group approval at full strength |
|---|---|
| Land Grants | Rural Folk +3, Landowners −3 |
| Military Colonies | Armed Forces +3, Rural Folk −3 |
| Penal Transportation | Intelligentsia −3 |
| Organized Colonization | Rural Folk +3 |
| Special Settlements | Rural Folk −10, Intelligentsia −5 |
| Rustication | Intelligentsia −10, Petite Bourgeoisie −5 |
| Development Program, Managed Retreat | none |

If you are a party to the Universal Declaration of Human Rights, a UN convention
([UN conventions and
agencies](10-united-nations.md#un-conventions-and-agencies)), running Penal
Transportation, Special Settlements or Rustication gives you Violating the
Declaration: up to −10% prestige as the programs grow. It fades over several
years after they stop. The first month you run a coercive program as a party, an
event explains the penalty and offers to switch every coercive program to your
best voluntary one.

Settlers change the culture shares at the destination. Over time that can create
or remove a homeland there, under the rules in [Dynamic
homelands](#dynamic-homelands).

### Resettlement events

While an Authority is receiving settlers, you have a 10% chance each month of a
resettlement event, and at most one every eighteen months however many
Authorities you run. The events follow the program. Voluntary programs bring
land rushes and speculators, Homesteads bring dust storms after ten years, and
settling among people below second-class citizens brings land disputes. The
coercive programs draw the harshest ones: reform campaigns, famine in Special
Settlements, and after five years a petition from the settlers to go home. Most
events offer a choice between paying (money, authority or fewer settlers) and
letting the settlers or their neighbors bear it (deaths, radicals, lost
throughput or prestige). Every event and option is listed in [Resettlement
event list](19-appendix-events.md#resettlement-event-list).

### Resettlement and the AI

The AI values a Settlement Authority on an open frontier when one of its states
has more than 10% of its workforce out of work or migration crowding, and on any
frontier emptier than 0.5 people per km² (at one billion people, scaled with
world population like the frontier densities). It stops founding new ones once
it has three. It issues the Recruitment Drive in states with more than 10% of
the workforce out of work or a crowding penalty above 10%. The mod gives the
coercive programs a low AI weight, but only the AI Voluntary Only rule
guarantees that AI countries stay off them.
