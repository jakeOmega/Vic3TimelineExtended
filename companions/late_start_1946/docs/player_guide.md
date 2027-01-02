<!-- For whoever adds events: a new event is a row in its country's table under "Country by country", in date order. A new journal entry is a row in the table under "Journal entries" and a section below it. A new limit on the AI is a row under "What the AI may not do". An event from a little-known law (te_annals) gets no row, so that it stays a surprise. Dates are when the game sends the event: the first of a month, plus any delay. -->

# Playing the 1946 start

The 1946 start is a companion to Vic3TimelineExtended. It opens a campaign on
January 1, 1946 instead of 1836, a few months after the end of the Second World
War, and the game still runs to 2136. The borders, governments, laws,
technology, people, factories, leaders, armies, navies and treaties are those of
that day.

The setup is historical and the play is free. For the first ten years, dated
events bring up the questions the real governments faced, and each has more than
one answer. A few [large ones](#after-1955) follow until the early 1960s. Otherwise the main mod's own systems carry the game, as they do in
any campaign. This guide covers what the 1946 start changes. For everything else,
read the [main guide](../../../docs/player_guide/README.md).

This is an alpha: it isn't polished yet, and its events are still being checked and corrected.

## Switching it on

You need Victoria 3 version 1.15 and both mods: Vic3TimelineExtended and the 1946
start. The two are made to match, so use a copy of the main mod that came with or
after your copy of the 1946 start.

1. On the Steam Workshop, subscribe to both mods. If you have the 1946 start as a
   folder instead, put it in your Victoria 3 `mod` folder.
2. In the launcher, add both mods to one playset and enable them. The 1946 start
   is listed as Vic3TimelineExtended - 1946 Start (Alpha).
3. Put the 1946 start **after** Vic3TimelineExtended in the load order. The main
   guide tells you to load Vic3TimelineExtended last. With this start, it comes
   second to last.
4. Start a new campaign. The date on the setup screen is January 1, 1946. If it
   says 1836, the load order is wrong or the 1946 start isn't enabled.

Don't add the 1946 start to a campaign already under way, or remove it from one.
In multiplayer, every player needs the same version of both mods. To go back to
1836, disable the 1946 start and leave the main mod on.

The main mod's [game rules](../../../docs/player_guide/01-introduction.md#game-rules)
work here too. A system you switch off doesn't get its 1946 setup: with
Decolonization off, for example, no empire opens with a Colonial Stability figure.
The dated events run whatever the rules say. NATO and the other power blocs need
the expansion that adds power blocs, Sphere of Influence. Without it, NATO is
never offered.

The text is written in English and machine-translated into German, Spanish, Russian,
Simplified Chinese, Japanese and Korean. In any other language it appears in English,
and so does a line that has changed since it was translated.

## What is different

The start is built by hand for 1946, so little of what you know from 1836 holds.
The parts below are the ones to know before you pick a country.

### Who holds what

The map shows who controlled the land, not who claimed it.

- Germany is four countries: the American Zone, the British Zone, the French Zone
  and the Soviet Zone, each a subject of the power that occupies it. Berlin is in
  the Soviet Zone. The American Zone has a market of its own and trades abroad
  through the British Zone, because its port, Bremen, has no land route to the rest.
- Korea is two: North Korea under the Soviet Union and South Korea under the
  United States. Japan is an American puppet.
- China is two: China, under the Nationalists, and Communist China. A truce holds
  between them.
- Vietnam, governed from Hanoi, sits beside French Indochina, and Indonesia beside
  the Dutch East Indies.
- Iran has two breakaway governments in its northwest, in Tabriz and Mahabad.
- Trieste is under British rule. Italy and Yugoslavia both claim it.

Britain's empire is the largest. Canada, Australia, New Zealand and South Africa
are dominions, and for twenty years the Statute of Westminster keeps anyone from
lowering their autonomy. Canada can ask for full independence in December 1949.
British India, Burma, Ceylon, Newfoundland and Transjordan are subjects, and Britain
owns most of its African colonies outright. The princely states are part of British India.

### Blocs and treaties

Three power blocs stand on the first day.

| Bloc | Leader | Members |
|---|---|---|
| The Eastern Bloc | Soviet Union | Poland, Romania, Bulgaria, Yugoslavia, Albania and Mongolia, with strong leverage on Czechoslovakia and Hungary |
| The British Commonwealth | Britain | Britain's subjects |
| The Pan-American Union | United States | Nineteen countries of Latin America. Argentina stays out |

While Stalin rules, the Red Army's presence holds the Eastern Bloc together
with 45 points of cohesion and makes outsiders far less willing to join. The
bonus fades over five years once he is gone, so expect the bloc to loosen then.

Every defeated country has a truce until September 1950 with those that had been
at war with it: Italy, Japan, Austria, Hungary, Romania, Bulgaria, Finland, Siam and the
German zones. A country under one of the victors has none with that victor. A truce also
rules out covert operations between the two. The United
States, Britain and France each have a truce with the Soviet Union until January 1949.

The Soviet Union opens with the Total War law, its economy still geared to the
war. It pays no infamy for that, and gets none taken off if it gives the law up
for Traditional Rules of War. The United States, Britain and France open with War
Crimes Forbidden.

Relations between the United States and the Soviet Union start at 0. They won the
war together and haven't fallen out yet. Countries of one camp start on good terms:
the western Allies, the Commonwealth's Dominions, Moscow's friends, the American
republics, the Arab League and the Nordic countries.

Some have a stronger country bound to defend them if they are attacked. A pact works
both ways, a guarantee doesn't.

| Defender | Pacts | Guarantees |
|---|---|---|
| Britain | Portugal, Egypt, Iraq, Turkey | Greece, Norway, Denmark, Austria |
| United States | None | Iceland, Italy, Iran, Saudi Arabia, Austria |
| Soviet Union | Czechoslovakia, Poland, Yugoslavia, Mongolia | Romania, Hungary, Bulgaria, Albania, Austria |
| France | None | Austria |

Few of the guarantees were ever written down. They stand for troops on the ground, a
declaration or what everyone expected. Britain's and America's can be dropped without
penalty at some point between 1947 and 1951, Austria's from May 1955, and the Soviet
Union's others between 1955 and 1968. Nobody guarantees Belgium, the Netherlands,
Luxembourg, Finland or China.

A guarantee costs its giver 50 influence. For its first ten years the United States has
250 more influence than usual to pay for the promises it makes, and other countries pay
from their own.

#### The pacts that come later

Five more treaties are put to the countries that signed them in fact. Most of them ask
for help and don't demand it. If somebody attacks a country that signed, its partners
get An Attack on a Friend, and choose between weapons, war and a note. The AI mostly
sends weapons. The question comes at most once in three years for the same country, and
never for a revolt or where a pact, a guarantee or NATO already calls the partner in.

| Treaty | Asked in | What it does |
|---|---|---|
| Dunkirk: Britain and France | February 1947 | They ask each other about an attack by Germany, the Soviet Union or its camp, and about no other |
| Rio: the American republics | August 1947 | The United States is asked if a country outside the treaty attacks a member |
| Brussels: Britain, France and the Low Countries | February 1948 | Britain and France guarantee Belgium, the Netherlands and Luxembourg. The Dutch have to leave the Indies first |
| ANZUS: Australia, New Zealand, United States | February 1951 | The United States is asked if one of the others is attacked |
| The Balkan pact: Yugoslavia, Greece, Turkey | January 1953 | At first each is asked about the others. From August 1954 Yugoslavia may have defensive pacts with both |

From December 1950 NATO takes over the guarantees of Brussels for its members. Britain
can also offer France an alliance against anyone, which is an ordinary defensive pact.

#### Organizations of the time

With the International Organizations rule on, its window holds eight real ones.

| Organization | From | Members | What it is for |
|---|---|---|---|
| Arab League | The first day | Egypt, Syria, Transjordan, Iraq, Saudi Arabia, Lebanon and Yemen. Other Arab states may ask later | Consultation |
| International Red Cross | The first day | 56 countries, with Switzerland as the host. The conventions on the wounded and on prisoners are in force, the one on civilians isn't. The Soviet Union is outside | Relief and limits to war |
| International Standards Union | The first day | 80 countries and colonies, with Switzerland as the host. They share a railway gauge, a telegraph code and the Greenwich meridian. Broadcasting is still open, so any member with Radio can propose its own | About 5% more infrastructure and trade capacity |
| UKUSA Agreement | March 1946 | The United States and Britain. Canada is asked in 1949, Australia and New Zealand in 1956 | Shared intelligence, with the Covert Warfare rule on |
| GATT | January 1948 | The United States and those of 22 other countries that can pay for a seat. More are asked in 1950, 1951, 1953 and 1955 | Trade: about 7% more trade advantage and trade capacity |
| Organization of American States | April 1948 | The United States and those of the other 20 republics that can pay for a seat | Consultation: about 3% more prestige, and infamy that fades faster |
| Comecon | January 1949 | Moscow and its Communist friends | Trade |
| Council of Europe | May 1949 | Britain and those of nine others that can pay: Belgium, Denmark, France, Ireland, Italy, Luxembourg, the Netherlands, Norway and Sweden. Greece and Turkey may ask from August 1949, Iceland and West Germany from 1950, Austria from 1956 | Consultation: about 2% more prestige, and infamy that fades faster |

A seat costs 25 influence, except in the Red Cross and the standards union, where it is free. If
you play a member of one that stands from the first day you hold its seat already, and may leave it.
The other five ask you first. A country that joins the standards union later pays nothing to change over to the
three old standards, because it uses them already.

### Standing in the world

Three countries' prestige is adjusted for what economies, armies and fleets don't show.
The Soviet Union has 25% more, for the army that took Berlin. That fades from December
1955 and is gone ten years later. Britain
has 10% less, which fades by January 1951, because it can't pay for its empire. Italy
has 30% less, which fades by January 1956, because it lost the war. The United States
opens far ahead of everyone, and the Soviet Union opens second and Britain third.

Britain pays in prestige for each large colony it loses: 15% for India, and 5% each for
Burma, Ceylon, the Sudan, Malaya, the Gold Coast, Nigeria, Tanganyika, Uganda and Kenya. If
the new country is on good terms with Britain or in its bloc, that is 12% and 4%. A colony
counts as lost once it is no longer Britain's or a subject's. In each year without a loss
half a point comes back. [Suez](#suez) can cost Britain and France more.

### War damage

The states the war was fought over open with devastation: Okinawa at 60, the west
of the Soviet Union and Hamburg near 50, the Ruhr at 42, Tokyo and Osaka at 38,
London at 10. It fades by itself. A state at 50 takes about two years to recover,
one at 20 about a year. Hiroshima and Nagasaki carry a weaker form of the main
mod's nuclear aftermath for about two years.

Populations have the ages and sexes the war left. The Soviet Union has about 65
men for every 100 women between 20 and 59, so its workforce and its reserves of
soldiers are smaller than its population suggests.

### Money and prices

Many countries open with high inflation and low interest rates, because their
governments still hold prices down by law. While the Price and Credit Controls
modifier lasts, a rate below inflation doesn't overheat your banking cycle, and
your central bank keeps the rate it started with, as AI banks do. You start with
the rate delegated to it, so you can leave it alone. Take Control, in the banking
dashboard, lets you set the rate yourself at any time. If you delegate again while
the controls last, the bank goes back to its 1946 rate.

| Country | Controls end |
|---|---|
| Italy and Trieste | November 1947 |
| Most countries that have them | January 1, 1948 |
| The four zones of Germany | June 1948 |
| France | January 1949 |
| Japan | April 1949 |
| United States | March 1951 |
| Britain | November 1951 |

When controls end, inflation comes down to 6% or less if your bank is delegated, or
if your currency follows another country's. From then on a delegated bank sets the
rate by its mandate. If you set the rate yourself, inflation stays where it is, so
bring prices under control before the date. Hungary, Romania and China start in
hyperinflation. If you play one, the main mod's inflation crisis is your first
problem.

Much of the world's money follows someone else's. Australia, New Zealand, South
Africa, Ireland, Egypt, Iraq and the British colonies follow the pound. Canada,
Mexico and much of Latin America follow the dollar, and the French colonies the
franc. A country in a currency area takes its leader's interest rate.
[Banking](../../../docs/player_guide/04-banking.md) explains how.

Britain opens deep in debt, at about 70% of its limit. The United States opens
with its gold reserve almost full.

### Trade and migration

Belgium, Denmark, Finland, Luxembourg, the Netherlands, Norway, Sweden, Switzerland and
Saudi Arabia open with Free Trade, as do the Gulf sheikhdoms. Nearly everyone
else has Protectionism.

Most countries open with Migration Controls or a stricter law, so the great
movements of people go to few places. Britain and France keep Border Inspection.
Canada and Australia draw somewhat more settlers until 1961, fewer each year.
Almost nobody moves to or from 36 small or empty places, such as Gibraltar, the
Yukon, Greenland and the Bonin Islands.

Investors in the United States put less aside for new buildings than those
elsewhere. The gap is 40% at first and closes over forty years.

### Parties and governments

Seventy-two countries have the parties of 1946 under their own names. Britain
votes between Labour and the Conservatives, France among the Communists, the
SFIO, the Popular Republican Movement and others. Interest groups stay in the
party they belonged to until January 1, 1956, and choose for themselves
afterward. A party governs whole: to bring in one of its interest groups, you
take them all. Some groups belong to no party, such as the armed forces in most
countries.

In a one-party state, such as the Soviet Union, China or the Dominican Republic, only the ruler's party is legal. Groups outside it have none until they join it,
and then they govern too. Turkey is the exception: it had begun to allow other parties,
so they stand beside the ruling one. Turkey in February 1946 and China in December 1946
choose whether to open up: Universal Suffrage and a date for the vote, or one party.

The older leaders of 1946 don't die of old age before they did in fact, whoever plays
their country. Adenauer, for example, can govern into the 1960s. Wars, coups and events
can still end a career, or a life, sooner.

### Systems already running

Several of the main mod's systems open with a history behind them.

| System | At the start |
|---|---|
| United Nations | Founded in the first months, with its real founding members, five permanent seats and the International Court of Justice |
| Nuclear Weapons | The United States has two warheads and three levels of Plutonium Works, works on the hydrogen bomb, and nuclear weapons were last used in war in 1945. The Soviet Union and Britain have none: at the pace the AI keeps, their first bombs come about 1949 and 1952 |
| Colonial Empire | Colonial Stability is 50 for the United States, 45 for Britain, 40 for France and 30 for the Netherlands. The peoples of France's colonies start with 15 less acceptance than its laws give them, which fades by 1 a year: French law treated them as citizens, but French rule didn't. The West Indies, Guiana and Réunion are spared |
| Covert warfare | Agent networks are in place. The strongest are Soviet ones in Britain and Chinese Communist ones in China |
| Space race | The United States, the Soviet Union and Britain have a head start on guided rockets |
| State and Revolution | The Soviet Union, Mongolia, Yugoslavia, Albania and Communist China have the entry from the first day; the last three have Social Revolution too |
| Culture merges | The American, German, Italian and French merges are complete. Yugoslavia's takes about 40 years under its starting laws: Memories of the War slow it by 60%, fading until 1976, and Federal System and Multilingual Federalism by 55% |
| Air War | Thirteen countries have Air Bases with their wings already formed: 40 wings in the Soviet Union, 30 in the United States, 18 in Britain and six or fewer elsewhere. American and British wings take two years to change over to jets |
| Rebellions | From February 1946 the Soviet Union faces one in Eastern Galicia and one in Lithuania, and Poland one in Lesser Poland. Until the wars that this start's own events tell are over, no others begin in Greece, Palestine, Luzon, Hyderabad, Tenasserim, Malaya, Kenya and Algeria |
| Companies | About a hundred companies stand in 45 countries. The United States, Britain, France and Japan use every slot they have. Until 1966 a real company can only be founded at home, which takes incorporated land in the region of its headquarters, and one founded later than 1966 waits for its real year. Samsung, for example, is for the Koreas alone until 1966, and Intel for the United States until 1968. Afterwards anyone may found it. IG Farben, seized by the Allies, is closed to everyone until 1966. If you play the American zone and take in the British one, Volkswagen, Bayer and the steel trust come with it even if you have no slot left: being over the limit cuts all your companies' bonuses, so close some of your own |

The base game's journal entries and events about the nineteenth century are
closed. Its flu pandemic can't break out before 1957.

## How the dated events work

An event comes up near its real date, usually once, and only if the world still has what it
is about. If Tito no longer rules Yugoslavia, Moscow doesn't quarrel with him. If
Burma is already free, nobody asks Britain about it. An event that doesn't fit is
skipped or waits, so your changes to the world change which questions you get.

The first answer is usually the historical one, and the AI usually takes it. It
sometimes takes another, so no two campaigns run quite alike. Tooltips say what an
answer commits you to and when it is really the other side that decides.

An answer often lands on another country's desk. If you play the Soviet Union and
send a note about the Turkish Straits, Turkey decides how to answer, and then the
United States decides whether to back it. Playing any of these countries, you get
the question yourself.

When another country's answer changes yours a great deal, an event tells you the next
day: India hears what London decided about partition, and Japan what Washington did
with its constitution. These events ask nothing. On the largest, India, Indonesia, Britain
and France are asked what they want before partition, the Dutch withdrawal and the founding
of West Germany are decided. If an answer joins your country to
another one, as with Newfoundland and Canada, you go on as the country it joined.
Smaller changes, such as American arms or a new mark, come as a notice in the feed.

The largest events reach you wherever you play. You get an event when a war begins in
China, Greece, Palestine, Vietnam or Korea, when Berlin is cut off, and when the rockets
on Cuba become public, and another when it is over. Partitions, new countries, risings,
alliances and the Soviet bomb come as a notice.

A few events come from laws and plans that most people have forgotten. They come up only for
a player, each once, and no more than two in a campaign. More than twenty countries have one.
The tables below leave them out, so that they can surprise you.

## Journal entries

The longer stories have journal entries, in a section of the journal called The
World After the War. China's two are listed with the international situations.

| Entry | Who sees it | From |
|---|---|---|
| [Two Powers](#two-powers) | United States, Soviet Union | February 1946 |
| [A Truce in China](#china-the-truce-and-the-war), then The Chinese Civil War | The two Chinas, the United States and the Soviet Union, with East Asia looking on | January 1946 |
| [The Talks on Vietnam](#vietnam-the-talks-and-the-war), then The War in Indochina | France, Vietnam | March 1946 |
| [Promised Dates](#countries-with-a-promised-date) | United States, Britain | Early 1946 |
| [Waiting for Our Date](#countries-with-a-promised-date) | Philippines, Transjordan, Burma, Ceylon | Early 1946 |
| [War in the Mountains](#war-in-the-mountains) | Greece | November 1946 |
| [American Aid](#american-aid) | Members of the recovery program | Spring 1948 |
| [The Berlin Airlift](#the-blockade-of-berlin) | United States | Summer 1948 |
| [The Road to Berlin](#the-blockade-of-berlin) | Soviet Union | Summer 1948 |
| [The Korean War](#the-korean-war) | Countries fighting in it | 1950 at the earliest |
| [The Oil of Abadan](#the-oil-of-abadan) | Iran, Britain | Spring 1951 |
| [The Fourth Republic](#the-fourth-republic) | France | October 1946 |
| [The Program of 1945](#the-program-of-1945) | Britain | January 1947 |
| [The Red Scare](#the-red-scare) | United States | March 1947 |
| [The Occupation of Japan](#the-occupation-of-japan) | United States, Japan | Early 1946 |
| [Kashmir](#kashmir) | India, Pakistan | September 1947 |
| [The Malayan Emergency](#the-malayan-emergency) | Britain, then Malaya | June 1948 |
| [The War for Palestine](#the-war-for-palestine) | Israel and the Arab states fighting it | May 1948 |
| [Beside the Canal](#beside-the-canal) | Egypt, Britain | October 1951 |
| [The Two Protectorates](#the-two-protectorates) | France, Morocco, Tunisia | Early 1952 |
| [The Emergency in Kenya](#the-emergency-in-kenya) | Britain | October 1952 |
| [The War in Algeria](#the-war-in-algeria) | France | November 1954 |

### Two Powers

Tension between the United States and the Soviet Union runs from 0 to 100 and
starts at 30. Each month it moves a point toward a level set by the state of the
world:

| What it reads | Effect on the level |
|---|---|
| The starting point | 30 |
| Relations between the two | A quarter of the figure, up when they are bad and down when they are good |
| A blockade of Berlin | +20 |
| War in Korea | +15 |
| NATO stands | +10 |
| Arms for the Greek partisans | +10 |
| Both have the bomb | +5 |
| Moscow was asked to leave Austria and stayed | +5 |

Two buttons move it. Propose Talks takes off 10 points and adds 10 relations.
Show Our Strength adds 5 points, costs 10 relations and raises army costs for two
years. In return it gives you prestige and a happier Armed Forces and, in the
Soviet Union, 5 legitimacy; Moscow's army costs also rise more. Each can be used
once every two years.

Tension below 25 changes what the world offers. NATO isn't proposed, the AI is far
more willing to settle on one neutral Germany, and Austria can go free years
early. After a year at 10 or less the quarrel is settled and the entry ends.
Otherwise it ends in January 1956, with a bonus for the side that did better.
Greece, the recovery of Europe (with eight members or more), Berlin and Korea
count 10 each.

### China: the truce and the war

The truce between the Nationalists and the Communists has a term of six months and
a bar, Strain on the Truce. Strain starts at 30 and rises by 3 a month. Better
relations between the two slow it. It rises faster from July 1946, and again from
January 1947, unless the two armies have begun to merge. At 100 one side is asked
whether to attack or order everyone back.

When the term runs out, about the end of June 1946, the Nationalists choose:
attack, offer another year, offer a line between two countries, or, while strain is
35 or less, offer seats in the government. The Communists answer each offer. An AI
rarely agrees to share a government unless the armies have begun to merge or strain
is below 15. A truce that still holds in January 1951 ends the
story with nothing settled.

| Button | Who | Effect |
|---|---|---|
| Pull the Armies Back | Either side | Strain −15, and the armed forces resent it. Once every six months, shared with the next |
| Move the Armies Up | Either side | Strain +15 |
| Send More Truce Teams | United States | Strain −10 |

Most campaigns see a war. It favors the Communists the longer it runs: the
Nationalists' overstretch grows every four months, and each step costs their army
4% of its strength and their government legitimacy.

The Communists win back 20 war support every month while less than two fifths of
their land is occupied. From the tenth month Peasants at the Front adds 6% a month
to their attack, up to 90%. As the Nationalists, win early or settle. As the
Communists, hold your ground for the first year.

The United States can ship arms to the Nationalists and the Soviet Union to the
Communists. Either side can offer a line once every ten months. The war ends with
one side holding all of China (the Nationalists keep Formosa if they lose), with
two countries along the front, or with no winner. An AI side that is losing and
has little war support left gives up after six months or more. You are never made
to.

### Vietnam: the talks and the war

The Talks on Vietnam runs a bar from 0 to 100, starting at 40. It drifts down
while the high commissioner in Saigon has a free hand, the militias are armed and
generals sit in the French government. The left in the French government and
good relations push it up.

- At 70 or more, from October 1946, France is offered a treaty to put to Hanoi.
- At 35 or less, from November 1946, a clash over the customs at Haiphong brings
  the two close to war.
- After 21 months without either, the talks close with a two-year truce and no
  borders move.

France can Recall the High Commissioner or Send Rice to Tonkin, for 5
points each. Vietnam can Restrain the Militias for 5 or Go to Paris in
Person for 10. Each has a price at home.

The War in Indochina begins the day after Vietnam chooses to fight, and
occupation doesn't decide it. One side has to give up or the two have to agree.
Vietnam wins back war support every month while less than a quarter of its land is
occupied, or three fifths if it fights from the hills. France's doesn't stay below
40 for long in the first four years, or six if the Americans pay, while it holds the south.

After a year of war, either can Propose a Conference, once a year. After a year
and a half France may set up a State of Vietnam under the former emperor, after
two years the Communist powers may arm Hanoi, and from the third year the United
States may pay part of the French bill. After four years, or sooner if its war
support falls to 25, France is asked whether to go on.

At a conference France can offer everything north of the 17th parallel, leave
altogether, or walk out. If Vietnam is divided, the south decides two years later
whether to hold elections with the north.

### Countries with a promised date

The Philippines, Transjordan, Burma and Ceylon have been promised governments of
their own. The overlord is asked about each on its date and can free it, put it off
or keep it.

| Country | Overlord | Asked |
|---|---|---|
| Transjordan | Britain | March 1946 |
| Philippines | United States | July 4, 1946 |
| Burma | Britain | January 1947 |
| Ceylon | Britain | February 1948 |

Putting a country off works once, for two years. It costs 30 relations, turns
people there radical and raises its liberty desire by 20. Refusing outright costs 5
infamy and 60 relations, and raises liberty desire by 40. As the overlord you can
settle any of them early with a button in Promised Dates. As one of the four, you can
Press for an Earlier Date once a year, and a refusal costs you 10 relations
with your overlord.

### War in the Mountains

Greece fights a Communist army in its mountains. The Government's Hold on Greece
starts at 50, or 40 if you offer an amnesty first. At 100 the government has won,
and at 0 Athens falls.

| What moves it | Each month |
|---|---|
| The war itself | −1 |
| British help | +1.5 |
| American help | +4, and +6 after a year |
| Paying for it alone | +1 |
| Arms from Yugoslavia | −1.5 |
| Arms from Albania or Bulgaria | −0.5 each |
| No arms from any neighbor | +2 |
| A fair vote on the king, or open prisons when he comes home | +0.5 |
| After five years of war | +4 |

If Britain stops paying it also withdraws its guarantee. The Truman Doctrine brings an
American one for Greece, and for Turkey if it takes the grant.

With no help you lose slowly, so an ally matters more than any battle. Clear a
Range adds 6 once a year and makes military goods dearer for six months. Offer
Talks opens after a year, while your hold is between 30 and 70. If Athens falls
you choose between a Communist Greece in Moscow's bloc, one that answers to nobody, and
fighting on from Crete with your hold at 20. Crete works once.

### American Aid

If the United States offers a recovery program in 1947, each country in Europe
decides whether to join. The money starts ten months later and runs for 46 months.
A member gets 0.22% of its GDP a month, or half that if the offer was half, and
the United States pays. You choose whether it goes to industry, homes or debts. You
have recovered when your output per person is 30% above where it stood.

The United States votes on the program in its second winter, and can halve it or turn it
into arms. Near the end it can add two more years at half the sum.
Moscow can forbid its friends to join, and a friend who joins anyway leaves the
Eastern Bloc.

### The blockade of Berlin

If the Soviet Union closes the roads to Berlin and the United States supplies the
city by air, both get an entry with the same bar: the city's stocks, starting at
45.

| What moves the stocks | Each month |
|---|---|
| What the city uses | −10 |
| Each step of the airlift, up to four | +4 |
| The Royal Air Force | +3 |
| Winter, November to February | −4 |
| Soviet fighters in the corridors | −2 |

At 80 the Soviet Union is asked to open the roads, and at 0 the western powers
leave the city. As the United States, use Send More Aircraft whenever it is
ready, every 75 days: one step alone can't feed the city. Stop Goods for the
East lowers the 80 to 65. As the Soviet Union, you can Send Fighters Into the
Corridors once every nine months and Lift the Blockade at any time.

What the Soviet Union can win is a closed door. If the western powers bring their
mark into Berlin and stay, people leave East Germany through the city: it has 5 less
legitimacy and builds 3% slower for five years. That happens if you never close the roads,
and also if you open them again. If the stocks run out, the way through Berlin is shut.

### The Korean War

Once both Koreas are independent, the north asks itself each spring from 1950 to
1953 whether to attack. It usually asks Moscow first. An American defensive pact
with the south makes an attack much less likely.

The war is fought on the map, with all of Korea as the prize. The United States is
asked to join within days. Britain, the Soviet Union, Japan and China are told when
the war begins and how it ends. A Communist China on the Yalu is asked after four
months, or as soon as the north has lost 30% of its land. Britain, France
and Turkey can send a brigade without entering the war.

Any other China on the Yalu is asked after three months, or sooner if a side is losing,
whether or not the Americans came. It can fight for the south, stay out, or ask the Korea
that is losing whether it wants an armistice. It can also arm the north or fight beside it if it
has a reason to: relations below -20 with the United States or South Korea, a rivalry
with either, relations of 50 or more with North Korea or Moscow while those with the
United States are below 50, or a defensive pact or a power bloc with Moscow.

A Communist China that has fallen out with Moscow is asked at that time too, with other
answers. It has fallen out if its relations with Moscow are below -20 or the two are rivals, and it
is outside Moscow's bloc and has no defensive pact with it. It can fight for the north, stay out, or offer
the north guns if it breaks with Moscow. It can even fight for the south, unless its relations
with the United States or South Korea are below -20, it is a rival of either, or a pact or
a truce ties it to the north.

The Nationalists on Formosa, if the Communists have won China, can offer three divisions days after the war
begins. The United States answers if it is fighting, and otherwise South Korea does. The AI usually says no,
since their coming makes the Communists likelier to join the north. They can keep every man on the island
instead, or raid the mainland's coast, which makes that less likely. With the same quarrels or friends that let
China help the north, they can blame the Americans and take Moscow's money.

Four months in, the Americans ask Japan for minesweepers. Japan can send them in secret, send them
openly, or refuse. A Japan that is free of the occupation can also fight for the south, if its relations
with the United States are at least 20, or close its ports to the war, if it has one of those
quarrels or friends. Without them the American army attacks 5% worse and its goods cost 10% more for two years.
After six months you can Offer an Armistice, once every 200 days. Each side
then keeps the land it holds, with a truce of five years. Whoever wins outright
takes in the other half and becomes Korea. If you play the losing half, you carry on
as Korea.

### The Oil of Abadan

In 1951 Iran is asked whether to take over the British company's oilfields. If it
does, Britain can refuse to let anyone buy the oil. The boycott cuts Iran's oil
output by 70% until the quarrel is settled. After six months Iran can Settle for
Half and Britain can Let Abadan Go. A boycott that lasts 54 months ends in
Iran's favor. Before that, the United States may be asked to back a coup in Tehran,
which works three times in five. If a Soviet company works in Iran's north, the
United States is likelier to agree, and a shah who takes power can close it.

### The Fourth Republic

France's constitution lets the Assembly dismiss a government at will. A new
government's majority starts at 55, or at 70 if you made governments harder to
overthrow. It falls by 2 a month, and by 1 more each for a war and for de Gaulle's
Rally. Legitimacy of 60 or more gives 1 back. At 20 the government falls and you
choose who forms the next one, which changes your cabinet. Expect that every one to
two years.

You can call de Gaulle back at any fall. He writes a constitution of his own and the
entry ends. Otherwise it ends in February 1956.

### The Program of 1945

Britain's Labour government has four measures to pass: coal, transport and power, a
health service, and steel. Each comes up in an event between the end of 1946 and the
end of 1949, and passing all four earns a bonus for ten years. The entry closes if
the Trade Unions leave the government, or in 1952. The buildings keep their owners.

### The Red Scare

If the United States and the Soviet Union are at odds in March 1947, the question of
loyalty checks opens a bar of fear. It starts at 30, or 40 if you check
everyone, and moves a point a month toward a level
set by the news: half of the tension in Two Powers, and more for a Soviet bomb, a
Communist China and a war in Korea. From 60 up it costs you innovation and
influence and weakens the Trade Unions and the Intelligentsia.

Once a year you can Defend the Accused, for 10 less and some legitimacy, or Publish a
List, for 10 more and a gain in legitimacy. The surest cure is a calmer world. The scare ends
once fear is at 20 or less, from 1950 on, or in 1957.

From February 1950, if fear is at 30 or more, Senator McCarthy speaks in Wheeling. Unless you
answer him the same night, he becomes an agitator. He stays until the Senate has dealt
with him, late in 1954 if you let the country watch the hearings, or until the scare ends.

### The Occupation of Japan

Japan stays an American subject until a peace treaty takes effect, about seven months
after it is signed. The United States is asked in August 1951, or from September 1948
if it chose in March 1948 to make peace soon. From March 1947 the United
States can Start on a Peace Treaty and Japan can Ask Washington for a Date. The AI
uses neither button.

The treaty can leave American bases in Japan with a defensive pact, or make Japan
neutral. Japan can sign it all, sign without the bases, or hold out for a year.

### Kashmir

If India is divided, Pakistan is asked about Kashmir some three months later. If it lets the
tribesmen through and India answers, the two fight in the hills without being at war. The bar is
India's hold, from 45. Each month it moves by 2 for every step of effort one side has
over the other, and by half that from November to February.

Each side can change its effort by a step, up to 4, every five months. A step
costs India 0.03% of its yearly GDP a month and Pakistan 0.06%. After six months
either can Offer a Cease-Fire, and a letter to the United Nations brings one after
thirteen months. The line depends on the bar:

| India's hold | What Pakistan gets |
|---|---|
| 75 or more | The far north |
| 35 to 74 | The far north, the west and Skardu, about the real line |
| Below 35 | The Valley as well |

Either side can also attack in the open. That is a real war, and the winner takes all of
Kashmir.

### The Malayan Emergency

Guerrillas take to the jungle in June 1948. The government's hold on Malaya starts at
40. It falls by 2 a month and rises by 1 for each step of effort, from one to
three. Guarded villages add 1, or 1.5 if you build them well. Citizenship for
everyone born there, good government and a promise of independence add 0.5 each. A Communist China
takes off 1. At 95 the government has won, and at 5 it is close to losing the
country to the Communists.

You can change your effort every eight months, Offer an Amnesty after the first year, and
Promise Independence at any time. After the election of 1955 Britain chooses when
Malaya goes free, with Singapore in it. If you make it wait for the end of the fighting, you
are asked again once it's over. A free Malaya takes over a fight that is still going on.

### The War for Palestine

If Britain gave up the mandate and Israel exists, Egypt decides in May 1948 whether to
invade. Then Syria, Lebanon, Iraq, Saudi Arabia and Transjordan each decide whether to
join. Until it is settled, the Arab armies have 15% less offense and Israel has 35%
more defense and half as many conscripts again. Israel wins back 20 war support every
month while less than a quarter of its land is occupied.

From the fourth month Egypt or Israel can Offer an Armistice. Each side then keeps
what its army holds in the state of Palestine, and Gaza goes to Egypt. If the
fighting simply stops, only Gaza changes hands. An Egypt that wins decides what
becomes of the country. An Israel that wins chooses recognition, the west bank or a
payment. Everyone who fought Israel then has a five-year truce with it.

The war moves people. Some 53,000 Arabs a month leave Israel for its neighbors while
it lasts and for most of a year after, and Israel's answers can raise that or cut it.

### Beside the Canal

This opens if Egypt tears up its treaty of 1936 with Britain. Egypt can Raid the
Base, at a cost of 0.1% of its GDP, once every eight months. Britain can Talk about
the Base at any time, and is asked in October 1954 or once Egypt has raided it twice.
It can leave in twenty months, leave now or stay. If it stays, the question returns once,
after two years or two more raids.

A British army in Egypt is one of five grievances that bring out the Free Officers in
July 1952. The others are a lost war, the fight at Ismailia, estates worked by tenants and a
garrison kept in Cairo. Any two are enough.

### Suez

From July 1956 Egypt decides whether to take over the Suez Canal, or a year later if the
British never agreed to leave. If it does, France may draw up a plan with Israel in
October, and Britain decides whether to land at Port Said. No war appears on the map. The United
States and the Soviet Union answer within two weeks, and then Britain stops or goes on.

| How it ends | What it costs |
|---|---|
| Britain lands and withdraws | Britain 20% of its prestige, and France 10% if it took part |
| Britain goes on although the United States has cut off its loans | 10% of its prestige, 3% of its GDP, 15 infamy and a costly garrison for five years |
| Britain goes on and the United States doesn't object | 15 infamy and the garrison |
| Britain lets Egypt keep the canal | 8% of its prestige, but better relations with Egypt |
| Britain founds an association of users | 5% of its prestige, and 10% less influence for two years |

Britain can't escape the crisis by leaving Egypt in 1946. Egypt is still likely to take the canal, and
a landing without a base there costs Britain twice as much and brings 15 infamy instead of 10.
Going on then costs 1% of its GDP more. The AI then lands about one time in two instead of six in seven.

One percentage point of prestige comes back each year. Egypt gains prestige for ten years by
keeping the canal, and more if the British withdraw. If you play Britain, look at what the
Americans have done before you decide to go on.

### After 1955

**Poland, 1956.** Five days before Hungary's turn, and on the same terms, Poland wants to choose its own government and send the Soviet officers in
its army home. Moscow answers the next day:

| Moscow's answer | What follows |
|---|---|
| Turn the tanks around | Poland stays in the bloc under its own government, and the bloc loses 3 cohesion. Hungary may still rise |
| The same, and cancel its debts | The bloc loses 1 cohesion, and Moscow pays 3% of Poland's GDP |
| Tanks | Poland becomes a one-party state with 20 less legitimacy for five years, and nobody rises in Hungary for a year. Moscow pays 12 infamy and much influence |
| Let Poland go | Only if Poland asked to leave. It is neutral for ten years, and the bloc loses 15 cohesion. Hungary is likelier to follow |

As Poland, ask for your own government and the AI gives way about six times in seven. Ask to leave the bloc, and it sends its tanks about four times in five.
**Hungary, 1956.** If the Soviet Union's leaders hear the truth about Stalin in February, Hungary rises in October, whoever
governs it, as long as it is in the Eastern Bloc and at peace. If they don't, it may still rise by the end of 1959. Hungary
then chooses between leaving the bloc and a government of its own inside it, and Moscow answers within days:

| Moscow's answer | What follows |
|---|---|
| Tanks | Hungary becomes a one-party state with a planned economy under János Kádár, and refugees cross into Austria. Moscow pays 8 infamy and influence for five years, but its bloc holds together better |
| Let Hungary go | Hungary is neutral for ten years and has a truce with Moscow for five. The bloc loses 12 cohesion |
| Let Hungary vote | Only if Hungary stayed in the bloc. It keeps its government, and the bloc loses 4 cohesion |

As Hungary you have the better chance if you stay in the bloc: the AI then sends its army about one time in three, and nine times in ten if you leave.

**Berlin, 1958 to 1961.** If Germany is still two camps and the western powers are still in Berlin, Moscow may give them six months to leave. In
August 1961 East Germany chooses between closing the city, filling its shops for 2% of GDP, and arrests. Only Moscow can allow
the wall. Behind it nobody can leave East Germany, which builds 5% faster with 5 less legitimacy and 15% less influence. The wall stands until East Germany
is no longer Communist or leaves Moscow's camp, and then East Germany is asked about the gate.

**Cuba, 1956 to 1962.** If Batista took power in 1952 and is still there, Castro lands in December 1956. What Cuba and the United States do about
the rebels decides how strong they are on New Year's Eve of 1958, when Batista leaves, hands over to his generals or fights on. He survives one
time in five if the rebels hold the middle of the island, and three times in four if they are still in the mountains.

With Castro in office, Cuba chooses in June 1960 between Moscow's oil and a place on neither side. If it turns to Moscow, it becomes a one-party state
with a planned economy, and the United States may land the exiles in April 1961: one chance in ten, or four in five with the marines and 20 infamy.
A Cuba on neither side is left alone by both.

In June 1962 Moscow may offer rockets, if both powers have nuclear weapons, and Cuba has to agree. The rockets are a real treaty of nuclear basing with
a defensive pact. In October the United States finds them:

| America's answer | What follows |
|---|---|
| A quarantine | Moscow answers in six days. It usually takes the rockets home, and may run the line or keep them there |
| Turkey's rockets for Cuba's, in private | Only if Turkey is in your bloc. Moscow usually agrees, and Turkey hears of it at once |
| An ultimatum | A nuclear crisis, as in the main guide |
| Live with it | The rockets stay. You have 8% less prestige until they leave, for ten years at most |
If Moscow takes its rockets home and Turkey is in the American bloc, the American ones leave Turkey in January 1963. Turkey can take aircraft and
aid for them, or ask for more, which the United States usually sends. It can also tell the newspapers, which costs the United States 5% of its
prestige and influence for three years. Unless its relations with Moscow are below -50 or the two are rivals, it can take Soviet aid
and stay in the bloc. If its relations with the United States are below 20, it can leave.

### The Two Protectorates

Morocco and Tunisia ask France for independence. France decides about both in March
1956, or sooner with Settle It Now. It can free them, put them off for about a year, or
keep them. Either protectorate can Go to the United Nations once a year, which costs
it 15 relations with France.

### The Emergency in Kenya

In October 1952 Britain decides how to meet the Mau Mau. Their strength starts at 60
under an emergency, 40 if you send a land commission, or 70 if you leave it to the
police. It grows by a point a month. A land commission, a home guard, a
sweep of Nairobi and guarded villages each take a point off that, and arresting
Kenyatta takes off half. At 0 the emergency ends. At 90 you choose between terms and more
brigades.

Once a year you can Offer an Amnesty, for 5 less, or Send Another Battalion, for 6
less.

### The War in Algeria

If the election of 1948 is rigged, or Algeria gets no assembly at all, the FLN rises in
November 1954. After honest elections its deputies ask for home rule instead, and there is
only a war if you refuse.

Two bars run through it. The FLN's strength starts between 12 and 20 and grows by about a
point a month, faster with camps in Tunisia and Morocco or rifles from Egypt, and slower
with reforms, conscripts or a fence along the frontier. At 0 you have won. At 95 the
countryside is lost. France's patience starts at 100, or 85 if the war in Indochina is
still on, and only falls: faster while the FLN is strong or conscripts serve.

With patience at 50 or less in May 1958, or at 25 or less from June 1956, the generals in
Algiers turn against Paris, and you can call de Gaulle back. At 5 talks begin. They also
begin in 1962 if you have promised the Algerians the choice.

Once a year you can Offer the Peace of the Braves, for 5 less strength, or Launch a Sweep,
for 8 less strength and 4 less patience. After a year of war you can Send for the FLN and
talk at once. If the war ends in independence, most of the settlers leave for France.

## Country by country

Each table lists the main events a country is asked about, in order, with the month they
come up in if history has gone its usual way. An event with no date follows from
another country's choice, and smaller follow-ups are left out. Countries that aren't here play the 1946 setup and the
main mod's systems without dated events of their own, apart from the ones
[many countries share](#events-many-countries-share).

### United States

You are the richest country in the world, with the only bomb, and most of the
decade's questions reach you sooner or later. Your answers decide whether there is
a recovery program, an airlift, a NATO and a West Germany.

| When | Event | What you decide |
|---|---|---|
| February 1946 | A Constitution for Japan | Your draft, Japan's own, or an end to the throne |
| March 1946 | A Long Telegram | How firmly to meet Moscow |
| March 1946 | What the Wartime Desks Do Now | Whether to go on sharing intelligence with Britain |
| June 1946 | A Letter from China | Arms, truce teams, or bringing the envoy home |
| July 1946 | The Fourth of July | Independence for the Philippines, and on what terms |
| July 1946 | A Loan to Britain | Whether to lend 9% of Britain's GDP |
| August 1946 | A Battleship to Istanbul | How far to back Turkey, if Moscow asks for bases and Turkey refuses |
| December 1946 | The Trains in Winter | Whether your zone takes more expelled Germans |
| April 1947 | Two Countries on a Map | Help for Greece and Turkey, only if Britain has stopped paying |
| June 1947 | Commencement Day | A recovery program for all of Europe, for the west, at half price, or none |
| August 1947 | A Treaty at Petrópolis | A treaty of defense for the Americas, the same with your weapons, or another delay |
| September 1947 | Copper, Tin and Rubber | A fund for Latin America, private companies, or talks next year, if the treaty is signed |
| January 1948 | Forty-Five Thousand Tariffs | Whether to found GATT, or protect your wool growers |
| February 1948 | The News from Prague | How to answer a Communist takeover in Czechoslovakia |
| March 1948 | Letters to Calabria | Whether to meddle in the Italian vote |
| March 1948 | What the Occupation Is For | Rebuild Japan, finish the reforms, or make peace soon |
| April 1948 | The Thirty-Eighth Parallel | A state in South Korea, an offer of one neutral Korea, or neither |
| April 1948 | For Any Reason Whatever | Whether to found the Organization of American States, lend to the republics as well, or keep a free hand |
| June 1948 | Senator Vandenberg's Paragraph | How far to back the countries that signed at Brussels |
| July 1948 | The New Mark, then Two Million People | A new currency for western Germany, and an airlift if Berlin is cut off |
| Late summer 1948 | A Communist We Can Use | Money for Tito, if he has broken with Moscow |
| April 1949 | An Attack on One | NATO, pacts with Britain and France, or neither |
| May 1949 | West Germany or One Germany | West Germany, on your allies' terms if they set any or on none, or an offer of one neutral Germany |
| When a member turns Communist | Milk for the Comrades | Whether the recovery program still pays it. Asked once |
| Spring 1949 | The Last Regiment | Leaving South Korea, with or without a pact |
| After the Soviet bomb | Dust over the Pacific | A bigger bomb, a bigger army, or inspections |
| If the north attacks | War in Korea | Fight, send arms, or stay out |
| If the north attacks and the Communists have won China | An Offer From Formosa | Turn the Nationalists' divisions down, bring them to Korea, or arm Formosa instead. South Korea answers if you aren't in the war |
| April 1951 | There Is No Substitute for Victory | Whether to dismiss MacArthur, if you and China are fighting in Korea |
| Summer 1951 | Three for the Pacific | A treaty with Australia and New Zealand, one with the Philippines too, or a statement, if Australia asks |
| August 1951 | A Treaty with Japan | Peace with bases, a neutral Japan, two more years, or no treaty |
| Third year of the war in Indochina | The Bill for Indochina | Pay France, press for a conference, or stay out |
| During China's war | The China Bill | Whether to go on arming the Nationalists |
| Summer 1952, May 1954 | Three Dollars an Acre, then A Cargo of Czech Rifles | How far to go against Guatemala, if it has taken an American company's land |
| 1953 | A Plan for Tehran | A coup in Iran, if the boycott still runs |
| After Stalin's death | The Morning Bulletin from Moscow | How to treat his successors |
| Summer 1953 | Tanks in the Leipziger Strasse | How to answer the rising in East Germany |
| October 1954 | Twelve Divisions | A sovereign West Germany, in NATO or outside it |
| November 1956 | The Pound on Monday | Whether to stop a British landing in Egypt |
| November 1956, if Moscow's army put Hungary down | Budapest Is Calling | Visas for refugees, a promise of help, or silence |
| December 1958 | The Note About Berlin | Talks at Camp David, a bigger garrison, or leave the city |
| August 1961, if the wall goes up | The Sector Line | The vice president and a battle group, a note, or bulldozers |
| March 1958, if Batista is fighting rebels | Rifles for Havana | Stop the arms, send them, or ask Batista to leave |
| April 1961, if Cuba has turned to Moscow | The Brigade at Puerto Cabezas | Land the exiles, land the marines too, or send them home |
| October 1962, if there are rockets on Cuba | Two Photographs of a Field | A quarantine, a private offer over Turkey, an ultimatum, or live with it |
| January 1963, if Turkey wants more for the rockets you traded | Something They Can See | Fighters and aid, nuclear weapons by treaty, or nothing |

Questions at home come up beside these. These are the ones with the longest reach.

| When | Event | What you decide |
|---|---|---|
| March 1947 | The Loyalty Program | How many civil servants to check. Any answer opens [The Red Scare](#the-red-scare) |
| June 1947 | The Slave Labor Bill | Veto, sign or soften a law against the unions |
| July 1948 | Executive Order 9981 | Whether to desegregate the army |
| July 1948 | The Delegates from Alabama | A civil rights plank, or a party that stays whole |
| May 1954 | Separate Schools | Leave the ruling to the courts, enforce it, or defy it |

The ruling on schools doesn't change your segregation law unless you enforce it.

If you leave the German zones, South Korea or West Germany as they are, or found no
alliance and make no pacts in An Attack on One, you're asked once more two years later,
and a second refusal is final.

Founding NATO dissolves the Pan-American Union. NATO is a military bloc whose members
can call each other to war when they are attacked, and it opens with two free
mandates. It is offered from April 1949 to the end of 1955, and only while the
Soviet Union leads a bloc, tension is 25 or more and your relations with Moscow
are below cordial. If you set interest rates yourself and your price controls run
out in 1951 with inflation still high, the
[Banking](../../../docs/player_guide/04-banking.md) tools are yours to use.

### Soviet Union

You hold the east of Europe with an army that wants to go home, and you're a few
years from a bomb. Stalin steadies the country while he rules: +25 legitimacy and
calmer political movements. Both fade over five years once he is gone. Your shops
are few and your towns still damaged.

| When | Event | What you decide |
|---|---|---|
| March 1946 | The Date in the Iran Treaty | Leave northern Iran, with or without a promise of its oil, or take its two breakaway governments as protectorates |
| March 1946 | A Speech in Missouri | How to answer Churchill |
| April 1946 | The Red Army Goes Home | Who gets Manchuria's cities, villages and arms depots |
| August 1946 | Bases on the Bosporus | Whether to press Turkey over the Straits |
| June 1947 | Invited to Paris | Whether you and your allies may take American money |
| November 1947 | Null and Void, or Engineers for the Caspian | How to take a broken promise of oil, or whom to send if Iran keeps it |
| Three months into China's war | What the Comrades Ask For | Arms for the Chinese Communists |
| February 1948 | The President in Prague | What to do if Czechoslovakia turns its Communists out |
| March 1948 | The Comrades in Rome | Money for the Italian left |
| March 1948 | The Marshal in Belgrade | Whether to discipline Tito |
| July 1948 | The Road to Berlin | Whether to close the roads |
| Summer 1948 | One Korea, or The Other Half | One neutral Korea if the Americans offer it, or a state in the north |
| January 1949 | One Vote for Each | Whether to found Comecon with your Communist friends |
| May 1949 | An Offer About Germany | One neutral Germany, if the Americans offer it |
| Month after your first device | First Lightning | Hide the bomb, announce it, or offer controls |
| Springs of 1950 to 1953 | Leave to Attack | Whether North Korea may attack |
| When the Americans fight in Korea | The Americans Are In | Pilots, nothing, or your own army |
| Autumn 1951 | The Conference on Japan | Walk out, sign, or speak for a neutral Japan |
| March 1953 | The Dacha at Kuntsevo | Whether to send for doctors |
| After Stalin's death | The Hall of Columns | Malenkov, Khrushchev or Beria |
| A hundred days later | The Stalinallee Walks Out | How to meet the rising in East Germany |
| April 1955, and every two years while you stay | A Chancellor in Moscow | Whether to leave Austria, and at what price |
| May 1955 | The Treaty in Warsaw | How to answer West Germany's sovereignty |
| February 1956, if Stalin is dead | The Closed Session | Read out what Stalin did, say half of it, or burn the files |
| October 1956, if Poland wants its own way | The Road to Warsaw | Turn the tanks around, cancel its debts too, take Warsaw, or let it leave if it asked to |
| November 1956, if Hungary rose | The Hungarian Question | Send the army, let Hungary go, or let it vote if it stays in your bloc |
| November 1956 | A Letter to London | Whether to threaten Britain with rockets over Egypt |
| November 1958 | Six Months for Berlin | An ultimatum, letters to Bonn, or goods for East Germany |
| August 1961, if East Germany asks | Wire First | Let it close the city, refuse and pay, or sign its peace too |
| June 1962, if Cuba is with you and both powers are armed | Agricultural Specialists | Offer Cuba rockets in secret or in the open, or send tractors |
| October 1962, if America has found them | The Ships in Mid-Ocean | Take the rockets home, run the line, or keep what is there |

First Lightning follows your nuclear program, not the calendar. Fund the design, and order a Plutonium Works as soon as
you can: the bomb needs both. With the funding you start with and an early Works it comes about the middle of 1949.

The party picks who leads your interest groups until 1966, except the Devout and the Landowners:
most are Vanguardists, who want single-party rule, and about one in seven is a Communist, who would
rather have Labour Suffrage. Yugoslavia, Albania, Mongolia and Communist China work the same way.

Of Stalin's heirs, Malenkov and Khrushchev are Vanguardists and Beria is a Communist. Doctors save
Stalin three times in ten, and the question comes back each March while he lives. Until March 1953
he returns to office if an election unseats him, as long as you keep the council republic and
single-party rule.

The quarrel with Tito needs both men in power and Yugoslavia in your bloc. If he defies you and you
cut off his trade, you also renounce your pact with Yugoslavia, and the two of you have a truce of
six years. If you spare him instead, your bloc loses 15 cohesion. Giving way to the strikers in
East Germany costs it 10.

Comecon is an international organization for trade, and its members trade better with every country. The
bonus follows the members' share of the world's economy, about 9% more trade advantage and trade capacity
at first. A seat costs 25 influence. You and each independent member also
grant each other Trade Privileges for ten years, at no cost in influence. Albania may join from
February 1949 and East Germany from September 1950. Without it you name your own prices: 5%
more trade advantage for three years, and 10 relations lost with each friend.

If you keep your officers in North Korea, you're asked once more two years later. Until it has a state of its own it
can't start a war.

A North Korea that you make independent leaves your market. It then sells you its spare ore, coal,
timber, fish and other raw goods by treaty, for ten years.

Your zone in Austria is worth keeping for a while. As long as your troops are there you have
3% more output from your oil wells, 5 points of cohesion in your bloc and 0.1% of Austria's yearly GDP each month, and
Austria can't join NATO. The garrison costs you 1% on military goods. When you are asked to leave
you have three answers.

| Answer | What follows |
|---|---|
| Leave free | You lose all of that. Tension falls by 10, relations with Austria and the United States improve, and for two years you have 8% more influence and cheaper military goods |
| Leave for oil | The same loss. Tension falls by 5, and you have a small trade bonus for ten years |
| Stay | You keep all of it. Tension rises by 5 at once and settles 5 higher for as long as you stay, and Austria and the United States like you less. You are asked again two years later, as often as you refuse |

Tension is what the choice turns on. If you want one neutral Germany or no NATO, leave early.
If NATO already stands and your bloc is loose, staying costs you little. The AI usually leaves
once Stalin is dead.

### Britain

You won the war and can't pay for it. The American loan buys time at a price: from
July 1947 anyone may change pounds for dollars, and in August the dollars run out.
Meanwhile the empire asks its questions one after another.

| When | Event | What you decide |
|---|---|---|
| March 1946 | The Emir Asks Again | Independence for Transjordan |
| March 1946 | One Signature for London | Whether to share intelligence with the United States, if it wants to |
| May 1946 | White Armbands | A union or a federation in Malaya |
| July 1946 | The American Loan | Borrow 9% of your GDP and repay 3.7% of it a year for 50 years from December 1951 |
| October 1946 | The Citadel Above Cairo | Pull back to the canal, leave Egypt, or stay in Cairo |
| December 1946 | The Trains in Winter | Whether your zone takes more expelled Germans |
| January 1947 | A Visitor from Rangoon | Independence for Burma |
| February 1947 | Whose City Is Trieste? | A free territory under your troops, Italy or Yugoslavia |
| February 1947 | Fifty Years with France | An alliance against Germany, one against anyone, or neither |
| March 1947 | A Note for Washington | Whether to go on paying for Greece's war |
| June 1947 | A Date for India | Two countries, one dominion, or not yet; one free India in three groups of provinces, if India's leaders agreed to it |
| August 1947 | The Dollars Run Out | Suspend, keep paying, or devalue, only if you took the loan |
| November 1947 | The Mandate Comes Up for a Vote | Partition of Palestine, one state, or staying |
| Early 1948 | What Burma Owes | Burma's debts, if it is a republic |
| February 1948 | Ceylon Has Waited Politely | A dominion, independence, or neither |
| February 1948 | Western Union | One treaty with France and the Low Countries, a promise of your own to the three, or neither |
| March 1948 | The Crossroads at Christiansborg | Arrests, reforms or troops after riots in the Gold Coast |
| July 1948 | Dakotas to Gatow | Whether the RAF joins the airlift |
| April 1949 | Hamburg, Hanover and the Ruhr | What you want for your zone: nothing, its plants, or to keep it |
| April 1949 | Our Own Bloc or Theirs | Join NATO and wind up your bloc, take a pact, or decline |
| May 1949 | An Assembly at Strasbourg | Whether to found the Council of Europe, or leave it to the others and stay with the Commonwealth |
| November 1949 | Half a Vote from Haiti | One free Libya, a divided one, or none |
| December 1949 | A Letter from Ottawa | Independence for Canada, if it asks: now, in two years, or never |
| When Communists hold the coast around Hong Kong, late 1949 at the real pace | The Other Bank of the River | Recognize them and stay, send every battalion, offer it back, or a dominion |
| If China demands it | The Note About Hong Kong | Keep it, which gives China a claim, or give it up |
| April 1950 | General Briggs's Plan | Guarded villages or more patrols in Malaya |
| May 1950 | The French Plan | Whether to join the coal and steel pool |
| If the Americans fight in Korea | A Brigade for Korea | Soldiers, a hospital, or nothing |
| February 1951 | The Member for Accra Central | Who governs the Gold Coast, if you called an election there |
| Spring 1951 | The Flag over Abadan | A boycott, a payment, or half the profits, if Iran takes the oil |
| Late 1951 | Not Invited | How to take Australia's treaty with the United States |
| December 1951 | Christmas Eve in Benghazi | Whether to free Libya |
| January 1952 | The Governor's Telephone | Whether to storm the barracks at Ismailia |
| October 1952 | The Oath | How to meet the Mau Mau in Kenya |
| February 1953 | The Governor's Successor | A date for the Sudan, freedom now, or neither |
| October 1954 | The Largest Base in the World | Whether to leave the Suez Canal |
| October 1954 | The Memorandum of London | Italy, independence or your troops for Trieste, if it is still yours |
| Late 1954 | Four Divisions on the Rhine | Whether your army stays in Germany, if France asks for it |
| July 1955 | Fifty-One Seats of Fifty-Two | When Malaya goes free |
| October 1956 | Before the Winter Storms | Whether to land at Port Said, if Egypt has taken the canal |
| November 1956 | Midnight, London Time | Whether to stop there |
| March 1957 | A Name from an Older Empire | Whether the Gold Coast becomes Ghana |

Partition gives Pakistan Sindh, the northwest frontier, Baluchistan, the western
Punjab and eastern Bengal. If you answer "not yet", much of India turns against you
and the question returns in a year. If you stay in Palestine or on the canal, or suspend the
Gold Coast's constitution, the question returns once, after two years. If you join NATO, your subjects join with you.

**Building Licenses** halve what goes into your investment pool until the end of 1950, and fade away by November 1954. Your
investors build about half as much meanwhile, so what you want early your government has to build. Laissez-Faire ends them at once.

### France

Your government spans Communists, Socialists and Christian Democrats. Who sits in
it matters abroad too: the left keeps the talks with Hanoi alive, and the generals
wear them down. If de Gaulle goes in January, as he did, the Socialist Félix Gouin leads the
government.

| When | Event | What you decide |
|---|---|---|
| January 1946 | The Armor Room | Let de Gaulle go, call him back, or let him write the constitution |
| March 1946 | The Fleet Off Haiphong | A free state in the French Union, recognition, or neither |
| May 1946 | One Chamber or Two | What constitution to ask the country for |
| June 1946 | A Republic in Saigon | Whether the south becomes a republic of its own |
| September 1946 | The Conference at Fontainebleau | What to sign with Hanoi |
| Winter 1946 | The Customs Boat, or The Treaty Is Ready | A war or a treaty, by how the talks stand |
| March 1947 | The Draft from London | Whether to sign an alliance with Britain, and at what price |
| May 1947 | A Vote of Confidence | Whether to dismiss the Communist ministers |
| Eighteen months into the war | The Emperor Abroad | A State of Vietnam, a conference, or neither |
| Fourth year of the war | The Dirty War | A conference, one more plan, or Saigon's own army |
| September 1947 | The Statute of Algeria | Who votes for Algeria's assembly |
| March 1948 | The Table at Brussels | Sign with Britain and the Low Countries, ask for American divisions as well, or refuse |
| April 1948 | An Algerian Election | Whether to rig it |
| April 1949 | An Invitation to Washington | Whether to join NATO |
| April 1949 | What Paris Wants for Its Zone | Your zone for a say over the Ruhr, for nothing, or not at all |
| May 1949, if Britain declines | London Stays Outside | Whether to found the Council of Europe without Britain |
| May 1950 | An Authority for Coal and Steel | Whether to pool coal and steel with Germany |
| Spring 1951 | A Treaty Without a Text | What kind of pool to sign |
| December 1951 | A Note for the Bey | Home rule for Tunisia, or a refusal |
| August 1953 | The Pasha's Petition | Whether to exile the Sultan of Morocco |
| July 1954 | A Flight to Carthage | Home rule, troops or freedom for Tunisia, if you refused before |
| November 1954 | All Saints' Day, or The Deputies from Algiers | A war in Algeria, or an offer of home rule |
| Late 1954 | Germans in Uniform | Whether West Germany may join NATO |
| February 1956 | Tomatoes in Algiers | Whether to send conscripts to Algeria |
| March 1956 | Two Protectorates | Freedom for Morocco and Tunisia, a delay, or neither |
| October 1956 | The General's Plan | Whether to go to war for the Suez Canal with Israel and Britain |
| January 1957 | The Casbah | Paratroops, police or a truce in Algiers |
| May 1958 | The Balcony in Algiers | De Gaulle, the parliament, the generals, or leave Algeria |
| September 1959 | Three Choices | Whether the Algerians may choose |
| March 1962 | Évian | Independence, a division, or more war |

If you answer "never" to Germans in Uniform, West Germany stays out of NATO.

### The rest of western Europe

These countries mostly answer for themselves in stories that others begin.

| Country | When | Event | What you decide |
|---|---|---|---|
| Netherlands | November 1946 | Talks With the Republic | A treaty and a truce with Indonesia, or preparing for war. If Indonesia won't sign, a shorter truce, or giving up all of the Indies if that is what it asked for |
| Netherlands | November 1949 | The Last Flag in the Indies | Hand over the islands, with or without New Guinea, or stay |
| Belgium | February 1948 | Not Another Dunkirk | Sign a treaty of five for the Low Countries, take Britain's promise alone, or stay neutral |
| Italy | May 1946 | The May King | Keep the government out of the vote on the king, or speak for one side |
| Italy | June 1946 | The Hall of the Wolf, or The House of Savoy Stays | Let the vote stand, and how fast. The republic wins seven times in ten if you kept out of it |
| Italy | March 1948 | The Eighteenth of April | How to fight the election |
| Italy | April 1948 | The Center Holds, or Garibaldi's List | What to do with the result |
| Austria | 1955, or whenever Moscow leaves | Austria Is Free | Neutrality, NATO, or no promise |
| Austria | November 1956, if Moscow's army put Hungary down | The Bridge at Andau | Let about 150,000 Hungarians in, take some, or close the border |
| Newfoundland | July 1948 | The Second Ballot | Join Canada, govern yourselves, or stay a colony |
| Canada | January 1949 | A Place in the Exchange | Whether to join the agreement on intelligence. Taking the seat sets up the ministry it needs |
| Canada | Spring 1949 | A Tenth Province | Whether to take Newfoundland |
| Canada | December 1949 | The Judges in London | Ask for full independence with an alliance, ask for it without one, or stay a dominion |

A Canada that Britain sets free leaves Britain's market. Its oil, grain and metals lose their
British buyers, and Britain has to find them elsewhere. For ten years Canada sells the United
States by treaty most of the oil, grain and metals it can't use. Its government also opens 24
levels of Trade Centers, mainly to find new buyers for its cars. With an alliance, Canada and
Britain sign a defensive pact for 20 years. If Britain is in NATO, Canada takes a seat of its own there.

The Popular Front in Italy wins about once in fifteen campaigns if everyone does
what they did, and three times in five if nobody interferes. If it governs, Italy
isn't asked into NATO.

Austria is one country with its own government, and American, British, French and Soviet troops
occupy it. Until they leave it has 5 less legitimacy and 5% less trade capacity, pays the Soviet
Union 0.1% of its yearly GDP each month, and can't start a diplomatic play, form an alliance or join
a power bloc. All four powers may move troops through it, and all four guarantee it. The occupation
ends when Moscow agrees to a treaty: in 1955, from June 1947 if tension is below 25, or
years later if it refuses. It also ends, without a treaty, if Austria turns Communist, loses its independence or is
at war with the United States or the Soviet Union.

### Germany

You can play any of the four zones. Until 1949 the occupying power makes the big
decisions and your work is recovery: ruined cities, and trains of people expelled
from the east.

| Country | When | Event | What you decide |
|---|---|---|---|
| American and British Zones | June 1946 | A Room in Every House | Where to put the people arriving |
| Soviet Zone | October 1946 | A Room in Every House | The same |
| West Germany | November 1949 | On the Petersberg | Accept foreign controls over the Ruhr for a vote in them and an end to dismantling, or refuse, if your industry is under either |
| West Germany | Late May 1950 | A Letter from Paris | Whether to pool coal and steel with France |
| East Germany | August 1961 | One Fare to the West | Ask Moscow for a wall, fill the shops, or arrest people on the trains |
| West Germany | August 1961, if the wall goes up | Sunday at the Wire | Stand at the wire, stop the trade with the East, or carry on |
| East Germany | When you are no longer Communist or no longer in Moscow's camp | The Gate | Open it, let people through for a day, or keep it shut |

In April 1949 Britain and France say what they want for their zones. If one keeps its zone,
West Germany is founded without it, nobody can agree on one neutral Germany, and the
question comes back once, after two years.

In May 1949 the United States usually joins the three western zones into West
Germany, which grows out of the American Zone, and the Soviet Zone becomes East
Germany. If you play any of the western zones, you go on as West Germany. An event tells
both Germanys, Britain, France and the superpower that didn't decide what has changed for
them. West Germany is its own country under Adenauer, but the Occupation Statute
binds it: it can't start a diplomatic play, join a power bloc or build atomic bombs. The
United States, Britain and France each guarantee its independence and may station troops
there. If the Americans agree in October 1954, the statute ends the next spring, and NATO
invites West Germany the day after unless France objected. Without NATO, they may leave it
unarmed or sign a defensive pact of their own with it.

### Eastern Europe and the Balkans

Most of these countries start in the Eastern Bloc or under its pressure. Poland,
Czechoslovakia and Hungary also decide the fate of the Germans who still live there.

| Country | When | Event | What you decide |
|---|---|---|---|
| Czechoslovakia | February 1946 | Trains to Bavaria | How many of about two million Germans to expel |
| Hungary | February 1946 | The Empty Throne | Become a republic under Tildy, ask the voters in June, or stay a kingdom without a king |
| Hungary | June 1946 | The Republic Has It, or The Crown Has It | What to do with the answer, if you asked |
| Hungary | From July 1946, as a kingdom at peace and outside the Eastern Bloc | The Last King's Son | Leave the throne empty, invite Otto von Habsburg, who angers Moscow and three neighbors, or look for a prince in the north |
| Hungary | Two months after that | A King Without a Crown | Wait for the crown from the Americans, or let Otto swear an oath without it |
| Hungary | Four months after that | A Prince From the North | Crown the prince, whom the Church dislikes, or write to Otto after all |
| Hungary | February 1946 | Who Counts as German? | The same, for a smaller number |
| Poland | March 1946 | The Germans East of the Oder | The same, for about two million |
| Greece | August 1946 | The King in London | Vote on the king now, vote without the royalist bands, or wait for March 1948. A fair vote helps in the war that follows, and the king may lose it |
| Greece | September 1946 | The King Comes Home, or No King for Athens | Bring him back, with or without an amnesty, or become a republic |
| Greece | April 1947 | The King's Study | George II dies, if he reigns, and his brother Paul follows. A state funeral or a small one |
| Greece | November 1946 | The Mountains Again | Who pays for the war against the partisans |
| Yugoslavia, Albania, Bulgaria | December 1946 | Mules at the Border | Whether to arm the Greek partisans |
| Czechoslovakia | February 1948 | Twelve Resignations | Let the Communists take over, turn them out, or bargain |
| Yugoslavia | Spring 1948 | The First Letter | Defy Stalin, submit, or play for time |
| Yugoslavia | Autumn 1948 | An Offer Without Conditions | Whether to take American wheat |
| Bulgaria, Czechoslovakia, Hungary, Poland, Romania; later Albania and East Germany | January 1949 or later | An Invitation to Join | Whether to take a seat in Comecon, if Moscow founds it |
| Yugoslavia | January 1953 | The Roads to Athens and Ankara | A treaty of friendship with Greece and Turkey, weapons without one, or neither |
| Turkey, Greece | February 1953 | A Communist at the Table, Old Neighbors | Whether to sign it |
| Yugoslavia, then Greece and Turkey | Summer 1954 | From Friends to Allies, The Treaty of Bled | Whether to turn it into a defensive pact |
| Yugoslavia | May 1955 | Visitors from Moscow | Whether to let the treaty sleep, if you signed it |
| Poland | October 1956, if you are in the Eastern Bloc | An Uninvited Plane | Choose your own government, ask Moscow first, or leave the bloc |
| Poland | Within two weeks of Moscow's answer | What October Was For, or Warsaw Is Quiet | What to do with your freedom, or how to rule after the tanks |
| Poland | November 1956, if Moscow's army put Hungary down | Blood for Budapest | Abstain at the United Nations, vote with Moscow, or condemn it |
| Hungary | October 1956, if you are in the Eastern Bloc | Sixteen Points | A new government, a call for Soviet tanks, or nothing |
| Hungary | November 1956 | A Small Neutral Country | Leave the bloc, stay in it with a government of your own, or send the councils home |
| Hungary | Two weeks after Moscow's answer | Whoever Isn't Against Us, or The Last Train East | How to rule after the tanks, or what to do with your freedom |

Expelling everyone empties farms and workshops, and other people move in over time.
Stopping the trains keeps your workers. If you stay in the recovery program against
Moscow's word, you get Summoned to Moscow, and refusing it means leaving the bloc.

### The Middle East

Four questions run through the region: the Straits, the oil, Palestine and the British in
Egypt. The war of 1948 and the canal have [journal entries](#the-war-for-palestine).

| Country | When | Event | What you decide |
|---|---|---|---|
| Transjordan | May 1946 | A Crown in Amman | What sort of king the emir will be |
| Turkey | February 1946 | A Second Party in Ankara | Let other parties stand with a free vote in 1950, in five months, or never |
| Turkey | August 1946 | A Note from Moscow | Refuse Soviet bases, accept them, or offer talks |
| Iran | December 1946 | The Road to Tabriz | Retake the northwest, or let it govern itself |
| Iran | October 1947 | Fifty-One Shares in a Hundred | Whether the Soviet Union gets the northern oil it was promised for leaving |
| Turkey | Spring 1947 | Money for the Straits | Whether to take an American grant |
| Turkey | January 1963, if your American rockets were traded for Cuba's | Fifteen Rockets at Izmir | Take aircraft and aid, ask for more, tell the newspapers, write to Moscow, or leave the bloc |
| Egypt | May 1948 | The Mandate Ends | Invade Israel, send volunteers, or stay out |
| Syria, Lebanon, Iraq, Saudi Arabia | May 1948 | The Border Tonight | Whether to join Egypt's war |
| Transjordan | May 1948 | The King and the Legion | Hold the hills, go to the sea, or stay out |
| Syria | March 1949 | Half Past Two in Damascus | How to meet a coup, after a lost war |
| Iraq | March 1950 | The Jews of Baghdad | Whether they may leave, and with what |
| Transjordan | April 1950 | Both Banks of the River | Annex the west bank, or hold it in trust |
| Iran | March 1951 | The Refinery at Abadan | Take the oilfields, ask for half, or leave them |
| Transjordan | July 1951 | Friday at Al-Aqsa | How well to guard King Abdullah |
| Egypt | October 1951 | Eighteen Articles | Tear up the treaty with Britain, keep talking, or join a Western command |
| Iran | Early 1952 | Abadan Stands Idle, or An Offer from London | Hold out, settle, or let the prime minister rule by decree |
| Egypt | July 1952 | Tanks at the Broadcasting House | Exile the king, end the throne, or stop the Free Officers |
| Iran | 1953 | The Second Attempt, or A Colonel at Midnight | What follows a coup that worked, or one that failed |
| Egypt | June 1953 | The Child King | A republic, or the officers back in barracks |
| Egypt | March 1954 | A General with a Pipe | Nasser, Naguib and parliament, or both |
| Egypt | July 1956 | The Frenchman's Canal | Take the Suez Canal, ask for half of its tolls, or give it to a board |
| Israel | October 1956 | Across the Sinai Desert | Whether to attack Egypt with France and Britain |
| Egypt | November 1956 | Parachutes over Port Said | Arm the town and block the canal, or save the army |

If Britain accepts the partition of Palestine, Israel becomes independent in most of
it. Transjordan takes the hill country west of the Jordan, and the Arab states turn
hostile. If Abdullah goes to pray as always he is shot three times in four, and one time in
four under guard. Israel starts with twelve battalions and ten years of gifts from abroad.

### South and Southeast Asia

Three countries here have been promised a date, Vietnam has to win one, and India and
Pakistan have to live with theirs. The last two have [Kashmir](#kashmir) between them.

| Country | When | Event | What you decide |
|---|---|---|---|
| Vietnam | March 1946 | The Fifteen Thousand | Whether French troops may land in the north |
| Vietnam | From October 1946 | The French Treaty, or The Ultimatum | Sign, fight, or write to Washington |
| Vietnam | In a war | The Road to the Hills | Fight from the hills, or hold Hanoi |
| Vietnam | At a conference | The Seventeenth Parallel | Take the north, or fight on |
| Philippines | From September 1946 | The Huks Keep Their Rifles | Fight them, pardon them, or change the tenants' share |
| Philippines | From March 1947 | Equal Rights | American bases and business rights |
| Burma | February 1947 | The Hill Leaders at Panglong | A union, one country, or let the Shan states stay British |
| Burma | July 1947 | Two Hundred Bren Guns | How well to guard Aung San |
| Burma | August 1947 | The Soldiers on the Gate | What to do with U Saw, if a guard stopped his men |
| Burma | January 1948 | Before Sunrise | A republic or a dominion |
| Burma | January 1949 | The Karen Want a State | Fight, share power, or let them go |
| Ceylon | August 1948 | Who Is a Citizen | The status of the Tamils who work the estates |
| Pakistan | September 1947 | Trucks on the Abbottabad Road | Let the tribesmen into Kashmir, ask for a vote, or send the army |
| Indonesia | October 1946 | What Will We Sign? | Tell the Dutch: a union for Java and Sumatra, all of the Indies or nothing, or only a truce |
| Indonesia | August 1949 | The Price of the Islands | Carry the colonial debt, carry it only for New Guinea, or pay nothing |
| Indonesia | If the Dutch keep the Indies | The Dutch Stay | Wait two years, or send envoys and have them asked again in six months |
| British India | May 1947 | What Will India Accept? | Tell London: two countries, one India in three groups of provinces, or one India with a strong center |
| British India | If London puts it off | London Names No Date | Wait a year, or strike and be asked again in four months |
| India | September 1947 | The Maharaja's Letter | Fly in troops, ask the people first, or attack Pakistan |
| India | October 1947 | His Exalted Highness | A year for Hyderabad, accession now, or its own country |
| India | January 1948 | A Bomb in the Garden | How to guard Gandhi |
| India | September 1948 | The Year Runs Out | Take Hyderabad, close its roads, or let it vote |

British India can be played, as Britain's colony. What you tell London in May 1947 isn't
binding, but the AI weighs it: three groups of provinces usually get you one free India,
with less authority and 10% less in taxes for ten years. A strong center gets you one India
about one time in three, as a dominion, and radicals at once.

As Indonesia, you can't make the Dutch agree, but what you ask for changes what they can
answer. Without a treaty in 1946 their navy stops your ships, for 25% less trade capacity,
for one or two years. In 1949 the debt takes 7% of your taxes for six years. Refuse it and
they are about as likely to stay as to go, and a second refusal to leave is final.

If you do nothing about the stolen guns in Burma, nothing stops the men who come for
the council. A guard stops them half the time, and arresting U Saw settles it.

### China, Japan and Korea

China's story is in [its own section](#china-the-truce-and-the-war), and Korea's in
[The Korean War](#the-korean-war). Japan's way out of the occupation is in
[The Occupation of Japan](#the-occupation-of-japan). These are the events that set the terms.

| Country | When | Event | What you decide |
|---|---|---|---|
| China | February 1946 | A Council of Forty | Whether to share power on paper |
| Communist China | March 1946 | Sixty Divisions | Whether to begin merging the armies |
| China | May 1946 | North of Siping | How far to push into the Northeast |
| Communist China | May 1946 | Settling Accounts | Whether to divide the land now |
| China | June 1946 | The Term Runs Out | War, another year, a line, or one government |
| China | December 1946 | The End of Tutelage | Adopt the constitution and vote 13 months later, or keep one-party rule. While the truce holds, a third answer takes in the Communists' clauses and eases the strain |
| China and Communist China | During their war | What Can Still Be Held, or At the River | Whether to offer or accept a line |
| North Korea | August 1946 | What the Japanese Left | Nothing: Moscow gives you Command Economy, unless you have left it |
| South Korea | February 1949 | Whose Rice Fields | Land reform |
| North Korea | April, 1950 to 1953 | South of the Parallel, then Four in the Morning | Whether to attack |
| Communist China | When the Americans fight in Korea | Across the Yalu | Volunteers for the north, guns, or nothing |
| Communist China, fallen out with Moscow | Three months into the war in Korea | Another Party's War | Fight for the north, stay out, offer it guns if it leaves Moscow, or fight for the south |
| North Korea | If that China offers guns | Guns From the Other Neighbor | Whether to leave Moscow's camp for them |
| China, if it isn't Communist | Three months into the war in Korea | The Far Bank of the Yalu | Fight for the south, stay out, ask for an armistice, or help the north |
| The Nationalists, if they have only Formosa left | When the war in Korea begins | Three Divisions on the Dock | Offer troops, keep them, raid the coast, or turn to Moscow |
| A Communist China | When it holds the coast around Hong Kong | The Lights Across the River | Leave Hong Kong alone, close the border, or demand it back |
| A Communist China | If Britain offers Hong Kong | London's Offer | Take it, or leave it British for now |
| Japan | February 1946 | The Garden of the Foreign Minister | Take the American constitution, bargain, or refuse |
| Japan | March 1949 | The Banker from Detroit | A harsh budget, if the Americans chose to rebuild |
| Japan | July 1950 | Seventy-Five Thousand Policemen | A police reserve, an army or neither, in a tense world |
| Japan | Four months into the war in Korea, if the Americans fight | Mines off Wonsan | Send minesweepers in secret or openly, refuse, or, once the occupation is over, fight or close your ports |
| Japan | Nine days later, if you sent them in secret | The MS-14 | Hide the loss, admit it, or call the boats home |
| Japan | Autumn 1951 | Two Treaties | Sign, sign without the bases, or wait |

Beginning to merge the armies is the surest way to a long truce. Strain then rises
2 less a month, and the Communists are readier to join one government.

### Africa

Most of Africa is still owned from Europe, so its questions go first to Britain and
France. These are the ones African governments answer.

| Country | When | Event | What you decide |
|---|---|---|---|
| South Africa | March 1948 | Two Reports | What to promise before the election |
| South Africa | June 1948 | The Country Seats, or Smuts Holds On | How the winner governs |
| South Africa | April 1950 | A Card for Everyone | All of apartheid, the pass books only, or neither, if the National Party governs |
| South Africa | June 1952 | Europeans Only | How to answer the Defiance Campaign |
| Libya | After independence | Two Capitals and a King | A federation, one kingdom, or a republic |
| Tunisia | June 1955 | The Boat from Marseille | Who leads home rule |
| Tunisia, Morocco | Spring 1956, once independent | Guests with Rifles | Whether the FLN gets camps on your soil |
| Algeria | After independence by agreement | Enough | Who governs |
| The Sudan | December 1955 | Neither the One nor the Other | Independence, union with Egypt, or a dominion |

The National Party wins in 1948 about 65 times in 100 if Smuts stands by Judge
Fagan's report, 58 if he promises no change and 47 if he works on the country seats. The Gold Coast
becomes a colony with its own government in 1951, and you can play it from then on.

### Latin America

Officers are the danger here. Several elected governments face a coup, and each has an
answer that may stop it. The United States then decides whether to recognize whoever
wins.

| Country | When | Event | What you decide |
|---|---|---|---|
| Argentina | February 1946 | Braden or Perón | A fair count, a helping hand for Perón, or no vote |
| Argentina | August 1947 | The Rule of Two Thirds | Whether to join the treaty of defense |
| Argentina | November 1954 | The Bishops' Party | Whether Perón breaks with the Church |
| Bolivia | July 1946 | A Teachers' Strike | Whether Villarroel stands, flies or gives way |
| Bolivia | May 1951 | Elected from Buenos Aires | Honor the vote, or a junta |
| Bolivia | April 1952 | Three Days in April | Give way to the revolution, fight it, or share power |
| Bolivia | October 1952 | Patiño, Hochschild and Aramayo | Whether to take the tin mines |
| Brazil | August 1954 | Tonelero Street | How Vargas leaves, or whether he stays |
| Colombia | February 1948 | The March of Silence | Whether to protect Gaitán |
| Colombia | June 1953 | The General Is Sent For | A general, another officer, or both parties |
| Costa Rica | March 1948 | A Fire in the Ballot Room | Honor the vote, repeat it, or annul it and face a war |
| Cuba | March 1952 | Camp Columbia, 2:43 a.m. | Give way to Batista, arm the students, or bargain |
| Cuba | December 1956, if Batista rules | Eighty-Two Men on a Boat for Twelve | Bomb the mountains, ring them with the army, or hold a vote |
| Cuba | December 1958 | New Year's Eve at Camp Columbia | Whether Batista leaves, hands over to the generals, or fights on |
| Cuba | June 1960, under Castro | Sugar for Oil | Take the refineries and turn to Moscow, or stand on neither side |
| Cuba | April 1961, if exiles landed | Twelve Hundred Prisoners, or The Brigade in Havana | What to do with the prisoners, or with the land if the exiles won |
| Cuba | June 1962, if Moscow offers | Forty Rockets for the Island | Take the rockets in secret or openly, or refuse |
| Cuba | November 1962, if the rockets left | Nobody Asked Havana | Five demands, a better price for sugar, or a letter to Washington |
| Guatemala | June 1952 | Decree 900 | A land reform, with or without a fair price for the company |
| Guatemala | June 1954 | The Voice of Liberation | Resign, arm the unions, or give the land back |
| Venezuela | November 1948 | The Officers' List | Refuse the officers, call a strike, or share power |

Perón falls in 1955 only if he has quarreled with the Church. Gaitán is shot 70 times
in 100, or 25 with a guard and an inquiry. Paying Guatemala's biggest landowner in full keeps
the Americans from backing an invasion.

### Australia and New Zealand

You can play them, though Britain is above them. In February 1951 Australia is asked, in The
Price of a Soft Peace, whether it wants a treaty with the United States, the president's
word, or the Royal Navy as before. If it wants the treaty, New Zealand answers next, in
Across the Tasman. In January 1956 A Place in the Exchange offers both a seat in the UKUSA
Agreement, and taking it sets up the intelligence ministry it needs.

### Events many countries share

Some questions go to a group of countries at once.

| When | Event | Who is asked |
|---|---|---|
| December 1946 | A Price for Our Money | Britain, France, Belgium, Luxembourg, the Netherlands, Norway, Denmark, Czechoslovakia, Ethiopia, Iran, Chile, Peru and Paraguay |
| April 1947 | A Price for Our Money | Turkey, Syria and Lebanon |
| Summer 1947 | Washington's Offer | Countries of Europe the recovery program covers |
| Spring 1948 | What the Money Is For | Members of the program |
| April 1949 | An Invitation to Washington | Belgium, Canada, Denmark, France, Iceland, Italy, Luxembourg, the Netherlands, Norway and Portugal |
| June 1950 | Room for More | Italy, Belgium, the Netherlands and Luxembourg |

A Price for Our Money is about joining the Monetary Fund. Fixing your money to the
dollar ties your interest rate to America's. You can also join and set your own rate, or
stay out.

## What the AI may not do

Left alone, the AI remakes this world within a few years: it conquers neighbors,
frees whole empires and founds continental unions. So the 1946 start holds it back
until fixed dates. **None of these limits apply to you.** You can conquer, free,
unite and federate from the first day.

### Until 1956

These limits end on January 1, 1956.

| The AI may not | What can still happen |
|---|---|
| Plan the conquest of a neighbor | It drops such plans each month, but still fights over other quarrels and joins its allies' wars. Some countries may plan to conquer each other: the two Chinas, the two Koreas, India and Pakistan, Iran and its breakaway governments, the Dutch or the Dutch East Indies and Indonesia, France or French Indochina and Vietnam, and Israel and anyone |
| Set out to free its whole empire | It doesn't use the Colonial Empire entry's buttons for that and seldom gives up a colony in an event. Monthly drift doesn't take its Colonial Stability below 20. A colony can still break away, and the dated events still free countries |
| Fight the other superpower over somebody else's civil war | Where the AI plays both the United States and the Soviet Union and they back opposite sides, the backers go home and Cold War tension rises by 5. A side whose superpower shares a power bloc with the country it helps, or is its overlord, stays |
| Merge its power bloc into a regional union, such as an Atlantic or European one | From 1956 it needs ten years in the bloc and 75% cohesion first |

### Six years from joining NATO

A country in NATO has a truce of six years with the Soviet Union and with the countries of
its bloc in Europe, counted from the day it joined, wherever the AI plays both sides. So
neither camp opens a war in Europe against the other before about 1955. A player on
either side has no such truce.

### Until the nuclear taboo is established

The AI doesn't threaten a country over its nuclear program, or demand by treaty or in a war
that it stop, while the nuclear taboo is below 50. It starts near 20 and is unlikely to get
there before the 1970s, so no AI stops the Soviet or the British bomb that way. You can.

### Until 1966

Until January 1, 1966, the AI may not form these countries, although some
already have the technology for them:

- China, for the side of the civil war that isn't China already
- the Balkan Federation
- Germany, Italy and Yugoslavia

Nor does it take Cooperative Ownership in a Communist one-party state while a Vanguardist rules
it. Yugoslavia may from June 1950, if it has left the Soviet bloc. Under such a ruler the AI doesn't
take Protected Speech, Right of Assembly or a voting law such as Labour Suffrage either. While
Stalin rules, the Soviet AI doesn't take Communal Child-Rearing.

The AI of a Communist country never takes State Eugenics Program or Traditional Vassalage, before
1966 or after.

It may not give its power bloc Market Unification either, which would put all of NATO in one
market.

Nor may it take in a whole country of its own nation, by a voluntary union or by a war
to reunify the two. West Germany leaves Austria alone, for example.

A player can do all of this at any time, but the powers that won the war watch Germany. For
20 years both Germanys gain 50% more infamy and lose it 25% more slowly. If a German state
takes any of Austria, the United States, Britain, France and the Soviet Union each decide
whether to demand it back. Germany can free Austria, keep it as a protectorate for 10
infamy, or refuse for 30.

West Germany and East Germany still appear in 1949, because an event makes them. One
neutral Germany can still come from an event too. East Germany gets Command Economy as it
appears, if it still belongs to a Soviet Union with a planned economy. While it does, its AI
doesn't go back to Interventionism or Laissez-Faire, and nor does North Korea's.

### Until the question is asked

The AI doesn't free a country in its own review of its colonies while a dated event
about that country is still to come.

| Overlord | Countries that wait |
|---|---|
| Britain | British India, Trieste, Newfoundland, Transjordan, Burma, Ceylon, the Sudan, the Gold Coast |
| France | French Indochina, until the matter of Vietnam is settled, and Morocco and Tunisia |
| Netherlands | Dutch East Indies |
| United States | Philippines |

A war, the United Nations or a player can still free any of them sooner. For
Transjordan, the Philippines, Burma and Ceylon the wait ends in 1955 at the latest, for
the Sudan and the Gold Coast in 1958, and for Morocco and Tunisia in 1959.

Algeria, Kenya, the Gold Coast and Libya don't start a war of independence by the main
mod's rules while their own events are still to come.

### Never

The AI never forms Scandinavia. You still can.

### What a planned economy does

An AI country with a Command Economy, such as the Soviet Union, spends money it can't
use otherwise on Construction Sectors and on its best-earning factories and mines. In a country
of yours nobody does that for you: watch the treasury and keep your queue full.

### Reserves go home

An AI country that is at peace sends its reserves home after six months. Yours stay called
up until you stand them down.

### Nations nobody can form

These limits apply to you too. The Nation Formation tab leaves out what made no sense in
1946:

- **The nation you already are.** India, Indonesia and China have no nation of their own
  name to form. The Communists can form China until they win the civil war, and the
  Nationalists once only Formosa is left to them.
- **Somebody else's nation.** New Zealand can't form Australia, for example, or
  Afghanistan Pakistan.
- **States of the distant past.** The Roman and Frankish empires, Byzantium, the
  Confederation of the Rhine, the North and South German Federations, Central Europe
  and the Celtic Union are gone.

### What this means for your plans

Before 1956 your neighbors are safer company than usual, and a weak empire under the
AI doesn't collapse by itself. If you want its colonies free, back their independence
yourself. From 1956 expect faster decolonization, more wars of conquest and blocs that
start to merge. From 1966 a divided Germany under the AI may try to unite by force.
A player's own empire has no floor under its stability and can fall at any time.

## Rough edges

The AI has played more than a dozen test games to January 1956 or later. The newest three
reached January 1966. None crashed, and none has gone further. These things were off in
one or more of them:

- The United States grows faster than it did in fact. It can run a deficit from the
  mid-1950s on, and owed a very large sum by 1961 in one game.
- The United States and the Soviet Union fought over Xinjiang from 1957 to 1961 in one game,
  and both went bankrupt. Nuclear powers now keep out of each other's wars more often, but no
  game from 1946 has shown it yet.
- Luxembourg and Iceland grow poor within two years and may go bankrupt.
- Sweden, Denmark and Finland fall behind the United States during the 1950s. Most other
  countries of Western Europe keep up with it.
- France still held its African colonies in January 1966 in one game. The rules for colonial
  stability have changed since.
- Canada loses about a third of its output when it becomes independent, and needs about a
  year to win it back. Its new Trade Centers hire slowly.
- East Germany wanted to leave Moscow for ten years and never rose.
- Israel's army shrinks within months if the AI plays it.
- Many ports stand empty, because every coastal state has one and trade needs fewer.
- Many people are out of work in the first weeks of 1946, and hardly anybody is from 1948 on.
  In the United States and Italy that is fewer than there should be.
- The economies of both Chinas hardly grew after 1948.

China's civil war has ended every way: in some games the Communists won it, in others the
Nationalists did or it stopped at a line. The newest parts have had little or no testing.
These are the organizations, the votes on the kings of Italy and Greece, Hungary's republic
and its empty throne, and the hydrogen bomb.
