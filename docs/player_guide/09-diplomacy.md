# Diplomacy

The mod adds more than fifty treaty articles, extra escalation in diplomatic
plays, a war goal that takes a strait's shore, events between rival powers, a
reunification system for divided nations, three power bloc identities and two
more tiers of power bloc principles, international organizations, thirty
formable countries, and 22 city-states you can release. None of it has a
journal entry: it works through the base game's treaty screen, diplomatic
plays, power bloc panel, formation panel and releasable countries list.

Two parts have a game rule of their own, International Organizations and Power
Bloc Principle Slots, and some pieces depend on other systems' rules. Much of
it opens up in era 6, with Decolonization and Intergovernmental Organizations.

## Treaty articles

The new articles appear in the treaty draft beside the base-game ones. Most have
a technology gate (listed in the tables), a power bloc principle (see
[principles that unlock articles and
actions](#principles-that-unlock-articles-and-actions)), or another system's
game rule. A directed article binds one side, the conceding country, and gives
something to the other. An enforceable article can also be demanded as a war
goal. The draft shows each article's influence cost and who pays it. A demand
is paid for by the country making it, so Seize Company, Disband Company, Return
Cultural Property, Surrender a Monument and the Lease Seabed Claims articles
cost the conceding country no influence. The country that receives a company, a
monument or its returned property pays 5 infamy and 5 relations for each year
left if it breaks the treaty inside its binding period.

Most articles that stay in force also build Involvement, as the base game's
alliances, investment rights and embassies do.

The side that gains a presence through the article (the donor of aid, the bloc
leader extending its influence, the anchor of a currency peg, the power
protecting a minority) gains up to a fixed amount of Involvement in every
strategic region where the other country is local, scaled by how much of that
region the other country holds. The mutual articles build it for both sides.

Most give up to 1,000. Extend Influence, Request Influence, both currency pegs,
Debt Receivership and Nuclear Basing give up to 2,000, and UN Mission Support
and the two excavation articles 500. All treaties and pacts together add at
most 5,000 in a region, the threshold of Pervasive.

Articles that act once (Seize Company, Return Cultural Property, Population
Transfer and the like), articles that only restrict the conceding country
(Demilitarized Zone, Forced Disarmament, Renunciation of War and the like), the
seabed leases and Reduce Subject Liberty build none. The article's tooltip in
the draft gives its figure.

As with the base game's alliances and guarantees, the AI asks more for a longer
treaty: past five years, each further year of a commitment the AI gives or
shares counts against the treaty, and each further year of one it receives
counts slightly in its favor. A Grid Interconnection Agreement is the
exception. Ending one can upset power prices, so the AI counts each further
year of it slightly in the treaty's favor, whichever side the AI is on.

### Choosing a company or state for an article

Ten articles ask you to name something. Seize Company, Disband Company and
Corporate Concessions take a company. Minority Protection, Free Port
Concession, Religious Mission Rights, Demilitarized Zone, Surrender a Monument,
Excavation Concession and Excavation Permit take a state. When you add one to a
draft, the article shows a button with its current choice; click it to pick
from a list.

The state or company belongs to the conceding country, so only a country that
owns at least one company can be asked for Seize Company or Disband Company;
Corporate Concessions instead names a firm of the receiving country, the one it
licenses. Free Port Concession needs a coastal state, and a demilitarized zone
can't be the capital.

A country can concede each of the four state articles to the same partner only
once at a time, across all their treaties, so a second demilitarized zone
against the same country waits until the first ends. The company articles can
be repeated for different companies, and a Corporate Concessions article breaks
once the firm it names is gone or belongs to another country.

The four state articles act on the state itself, and only while the conceding
country owns it under a treaty in force. They end with the treaty, and they
leave the state at once if it passes to another country, which includes the
conceding country being annexed. If the other party is annexed instead, they
end within a month. A state taken by rebels in a civil war keeps them, and one
that returns to the conceding country while the treaty still stands gets them
back.

Excavation Concession and Excavation Permit leave nothing on the state. They
let the other side dig there only while the treaty is in force and the conceding
country owns the state, so a dig under one stops as soon as either ends.

The four Grand Monument articles appear in a draft only where they have
something to act on. Surrender a Monument is listed for a conceding country
that owns a monument it could give up, Return Cultural Property for one that
holds a trophy from the other side's lands, and the two excavation articles for
one with a buried site open to the other side.

![Choosing the company for a Disband Company article. The list holds the conceding country's companies.](images/disband_company.png)

### Treaty articles by purpose

The corporate articles let a winner, or a patron, reach into another country's
economy.

| Article | Unlocked by | Enforceable | What it does |
|---|---|---|---|
| Seize Company | Always available | Yes | The conceding country hands one of its companies to the other, unless the receiver already has a company of that type. |
| Disband Company | Always available | Yes | The conceding country dissolves one of its companies. |
| Privatization | Stock Exchange | Yes | The conceding country must privatize its government-owned buildings while the treaty stands. The demanding country needs Laissez-Faire or Interventionism, in a war goal too, and the conceding country Cooperative Ownership, Agrarianism or Traditionalism. The AI demands it only where the government owns at least 10 levels of enterprise, not counting the buildings it funds, and seldom of a country outside the world's 20 largest economies. |
| Free Port Concession | International Trade | Yes | The chosen state drops its tariffs (within a year) and gets +50% trade capacity, +25% trade advantage and more migration pull, but collects half the tax and assimilates more slowly. The other side gains prestige. Blocked by Isolationism on either side. |

The humanitarian and cultural articles move people, faiths and cultures.

| Article | Unlocked by | Enforceable | What it does |
|---|---|---|---|
| Minority Protection | International Relations | Yes | Halves assimilation and conversion in the chosen state. The conceder loses legitimacy and pays authority; the other side gains prestige. The protecting side must be in a Cultural Commonwealth or Religious Convocation bloc. |
| Religious Mission Rights | Colonization | Yes | Each year 5% of the chosen state's pops of other faiths convert to the other side's religion. The side sending the missionaries must be in a Religious Convocation bloc. The two countries must have different religions, and neither can have State Atheism, and the treaty freezes if the conceding country adopts it later. |
| Cultural Exchange Program | Pan-nationalism | No | Mutual: up to +3 yearly cultural acceptance, +10% prestige and +5 cultural pull, and up to −15 ideological covert defense, by [your partners' share](#articles-that-scale-with-your-partners) of world prestige; better relations. |
| Visa Waiver | International Relations | No | Mutual: better relations (at most +40) and up to +20% [tourism throughput](08-states.md#tourism-throughput) in every state of both. No effect on migration. It ends if the two go to war or either enacts Closed Borders. |
| Population Transfer | Pan-nationalism | Yes | Moves pops of the receiving country's primary cultures out of the conceding country, once. See [population transfers by treaty](#population-transfers-by-treaty). |
| Return Cultural Property | The Grand Monuments rule | Yes | The conceding country returns every [Grand Monument trophy](02-timeline.md#monument-trophies) taken from the other's lands, once. Each is rebuilt where it stood. |
| Surrender a Monument | The Grand Monuments rule | Yes | The conceding country gives up the Grand Monument in the chosen state as a trophy, once: the whole of it, a quarter or a tenth, by its form. Never a Grand Shrine. |
| Excavation Concession | The Grand Monuments rule; the digging side needs Romanticism | Yes | The other side may [dig the buried sites](02-timeline.md#digging-abroad) around the chosen state, and half of what each dig finds goes to its capital as a trophy. It pays 75 influence. |
| Excavation Permit | The Grand Monuments rule; the digging side needs Empiricism | No | The other side may dig the buried sites around the chosen state; the finds stay, and it gains Foreign Scholarship. It pays 40 influence. |

The military and security articles cover disarmament and cooperation between
armed forces.

| Article | Unlocked by | Enforceable | What it does |
|---|---|---|---|
| Demilitarized Zone | International Relations | Yes | No conscription, Barracks, Naval Fortifications or Military Bases in the chosen state; an existing Military Base is dismantled. While it stands the conceding country uses 25 authority and loses 5 prestige. |
| Forced Disarmament | Intergovernmental Organizations | Yes | Military wages −25%, conscription halved, military industry throughput −25% and −10 prestige. Every Arms Industry, Artillery Foundry, Munition Plant, Naval Administration, Naval Fortification, Naval Logistics Center and Military Base in the conceding country is dismantled. Shipyards and Military Shipyards are spared, but while the article stands the country can build no warships, only supply ships. The draft also sets a [battalion limit](#the-battalion-limit-of-a-forced-disarmament). |
| Renunciation of War | International Relations | Yes | The conceding country can't start a diplomatic play, except for independence from its overlord, or join the side that started one, unless its overlord did. It keeps its alliances and pacts, and can defend itself and join a defender. Breaking the treaty early costs it 5 to 20 infamy. The AI demands it only of a country that threatens it. |
| Intelligence Sharing Pact | Intergovernmental Organizations | No | Mutual, between two major powers or greater that have both established a Ministry of Intelligence and Security: up to +12 intelligence capacity and an intelligence ministry up to 20% stronger and 20% costlier, by [your partners' intelligence capacity](#articles-that-scale-with-your-partners), and a [defense shield](#the-intelligence-sharing-pacts-defense-shield). Costs each side 1 infamy. With the International Organizations and Covert Warfare rules on, no new one can be signed: [shared intelligence](#shared-intelligence) takes its place. |
| Neutrality | International Relations | Yes | The conceding country can't be in an alliance, a defense organization or a defensive pact with anyone but the country it promised. By agreement it must leave its alliances first; a war can end them for it. Anyone can still guarantee its independence. It costs the other side 100 influence, and breaking it early 5 to 20 infamy. |
| Support for Entry | Membership of an [international organization](#international-organizations) | No | The conceding country's vote is cast for the other whenever its entry into an organization is put to the vote. The country that wants in pays 50 influence. The treaty ends once it sits in all of them. To the AI it is worth more the larger the promised share of the votes, so one vote among dozens buys little. |
| Joint Military Exercises | Combined Arms | No | Mutual: up to +75% army experience gain and admiral rank impact, and military goods up to 15% costlier, by [your partners' share](#articles-that-scale-with-your-partners) of the world's battalions. Needs an alliance or defensive pact, already in force or in the same treaty, a subject relation between the two, or a shared Military Treaty bloc. Each country can hold it in at most three treaties. |

The requirements on Minority Protection, Religious Mission Rights and Joint
Military Exercises apply when a treaty is signed or renegotiated. An article
already in force stays if they stop being met, but renegotiating its treaty
means meeting them again or dropping it.

Arms control between nuclear powers belongs to the nuclear system: Nuclear Arms
Limitation holds two countries to the same ceiling on warheads, and leaving it
weakens the nuclear taboo unless another such treaty still binds you as tightly
(see [The Nuclear Arms Limitation
treaty](14-nuclear.md#the-nuclear-arms-limitation-treaty)).

The aid and influence articles are how power blocs extend their reach. All but
Request Influence and Reduce Subject Liberty need a principle in your bloc. In
the aid articles the donor must outrank the recipient, pays a running cost and
gains leverage over it, and relations improve. Where the draft sets an amount,
the leverage and the relations are the same whatever it is.

An AI donor doesn't pay for aid forever. Once a treaty's binding period is
over, it may withdraw from a treaty whose aid has done its job (the recipient's
need in the table below has gone), whose recipient it has fallen out with, or
that it can no longer afford in influence.

It does the same with a Swap Line or Lender of Last Resort once the recipient
has left its bloc and its market. Aid to a member of its own bloc, to a friend
or to its subject lasts longer, and so does a treaty that also gives the donor
something in return. An AI never leaves a treaty that holds an alliance or a
defensive pact this way, and it leaves at most one treaty a year.

When you are the recipient, a year or more before it can leave you hear of it
in "A Donor's Second Thoughts": you can pay 0.5% of your GDP for better
relations with the donor, or let it decide.

| Article | Offered by | What it does |
|---|---|---|
| Request Influence | A country outside any bloc, to a bloc leader | The leader gains leverage over you very fast, so it can soon invite you into its bloc. It is the way for a player to join a bloc: an AI leader accepts readily, but an AI country essentially never agrees to be the one asking. |
| Extend Influence | Bloc leader | The leader gains leverage over the other country. |
| Crisis Resolution | Bloc leader | The recipient gets +40 minimum legitimacy, lower liberty desire and half the radicalism from enacting unpopular laws. |
| Education Aid | A more literate member | +10% to +30% education access, by aid level, for a recipient with a weak Ministry of Education or none. |
| Healthcare Aid | A member with a Ministry of Health at level 3+ | For a recipient with a weak health system, by aid level: +1 to +3 standard of living and, under Demographics' Full setting, 10 to 30 points of health care access, faster spread of medicine and some treatment of infection even without the technologies; without it, −5% to −15% mortality. |
| Security Aid | A member with a Ministry of Public Safety at level 3+ | −20% to −60% turmoil effects, by aid level, and lower liberty desire for a recipient with weak policing. |
| Development Assistance | A member | At an aid level of 1 to 5 set in the draft, +2 to +6 standard of living for the lower strata of a recipient whose primary cultures average below 15. Each level above 1 costs the donor 50 influence a week. |
| Modernization Aid | A member with more technologies and a Ministry of Science at level 2+ | The donor gives 25 to 100 weekly innovation, set in the draft, and the recipient gains as much technology spread. |
| Extensive Modernization Aid | A member with a Ministry of Science at level 4+ | The same at 100 to 400. It requires Modernization Aid. |
| Reduce Subject Liberty | A subject, to its overlord | Lowers the subject's liberty desire. The overlord pays its influence. |

Education, Healthcare and Security Aid take an aid level of 1 to 5, set in the
draft. Each level costs the donor 10% more for its own ministry of that kind.

The remaining articles belong to systems with chapters of their own.

| Article | Game rule | Chapter |
|---|---|---|
| Currency Peg, Imposed Currency Peg, Swap Line, Lender of Last Resort, Debt Receivership | Banking System set to Enabled | [Banking and monetary policy](04-banking.md) |
| Nuclear Disarmament, Nuclear Program Freeze, Nuclear Program Aid, Nuclear Guarantee, Nuclear Security Assistance, Nuclear Arms Limitation, Nuclear Basing | Nuclear Weapons | [Nuclear weapons](14-nuclear.md) |
| Require UN Membership, UN Mission Support | United Nations | [The United Nations](10-united-nations.md) |
| Emissions Reduction | Global Warming | [Climate and pollution](15-climate.md) |
| Lease Pacific, Atlantic, Indian, Arctic and Southern Seabed Claims | Global Commons | [The extended timeline](02-timeline.md#leasing-seabed-claims) |
| Cede Colony | Space Race set to Simple Colonies or Full Colonies | [The space race](16-space.md#ceding-a-colony) |
| Grid Interconnection Agreement | None | [Economy and construction](03-economy.md#power-grids) |
| Corporate Concessions | Private Actors | [Economy and construction](03-economy.md#concessions-abroad) |

### The battalion limit of a Forced Disarmament

The draft of a Forced Disarmament sets how many battalions the disarmed country
may keep, from a tenth of its army to all of it. After a year's grace, an army
over the limit adds infamy every month of peace: 1 a month at twice the limit,
at most 1.5, until infamy reaches 50. Downsize barracks to comply. As a war
goal, a stricter limit costs more infamy.

### Treaty article events

Some articles have events that can fire in any year the treaty stands.
Intelligence Sharing Pact, Minority Protection and Cultural Exchange Program
each have a good and a bad one, such as a foiled plot or a nationalist
backlash. A seat in [shared intelligence](#shared-intelligence) brings the same
two as the pact. Joint Military Exercises, Education Aid, Security Aid, Nuclear
Disarmament and Nuclear Program Freeze have one each, and Population Transfer
has one that can fire while its disruption lasts. The country that conceded a
Free Port, a Demilitarized Zone, a Debt Receivership, Corporate Concessions or
a dig (Excavation Concession or Excavation Permit) gets one each too, a choice
between the partner's goodwill and its own interest groups.

### Dynamic treaty names

A treaty containing one of the mod's articles gets a fitting name instead of
"Treaty of" plus the signing city: a Nationalization Accord for a seized
company, a Convention on Minority Rights, a Demilitarization Agreement, and so
on for about half of the new articles and for money transfers. The draft's
randomize button draws from the names that fit.

### Articles that scale with your partners

Cultural Exchange, Joint Military Exercises and, for its anchor, the Currency Peg
give more the larger your partners are. All your partners under an article are
added together: 10% of the world gives half of the most it can give, and 30%
three quarters. One great power is worth many small partners. The Intelligence
Sharing Pact measures each partner against the world's best intelligence
capacity instead, and one partner as good as the best gives half.

The provider of Swap Lines and Lender of Last Resort guarantees gains prestige
the same way, up to +15%. Free ports, missions and protected minorities share
one prestige bonus: about +3% for a first port or mission and +5% for a first
protected minority, less for each further one, and never more than +12%.

### The Intelligence Sharing Pact's defense shield

Once a year, each partner in an Intelligence Sharing Pact compares its own
covert defense with its partners'. If a partner's is higher, you gain half the
gap between your combined economic, military and ideological defense and your
strongest partner's, spread evenly over the three: a sixth of the gap on each.
The stronger partner gains nothing from the shield, so the pact lets a great
power cover a weaker partner against [covert
operations](11-influence.md#covert-defense), and partners can't run covert
operations against each other. The AI signs readily with a country that shares
one of its rivals, and almost never with a rival.

### Population transfers by treaty

Population Transfer takes effect once, on ratification. Every pop in the
conceding country whose culture is primary for the receiving country, and not
for the conceding one, moves to the receiving country, mostly to its most
populous states. The draft sets how many of them go, from 10% to 100%, and at
most as many people move as already live in the receiving country. If not
everyone goes, every pop sends the same share and slaves stay behind. Both countries
then take a five-year Population Transfer Disruption to bureaucracy and
legitimacy, with more radicals from conquest. It fades over time, and its
strength grows with the share of each country's population that moved, never
falling below a quarter.

The draft blocks the article when the receiving (demanding) country has
Universal Citizenship. It also needs at least one community of the receiving
country's primary cultures inside the conceding country with acceptance
below 60. The transfer then draws on every such pop, well-accepted communities
included.

The AI demands a Population Transfer, in a treaty or as a war goal, only when
it would move at least 100,000 people. You can still demand smaller ones. An AI
asked to give up people grows less willing as the share of its own population
that would leave rises, and all but refuses above 20%.

## Diplomatic play escalation

In the base game a play escalates by one point a day. The mod adds extra
escalation about once a week from the countries in the play, each for its own
role as initiator, target or committed participant. No country adds more than 10
a week, each country's weekly figure is rounded to a whole point, and nothing
slows a play below the base rate: laws and seats that slow plays only cancel
extra escalation. The extra stops while the play's escalation is paused: a week
paused after demands or sways adds none of it, and a week paused for three days
adds four-sevenths.

| Source | Effect |
|---|---|
| Fourteen technologies of eras 6–12, mostly military, from Bombing Aircraft and Mass Media to Orbital Weapon Platforms | +0.5 to +2 a week each in plays you start; three also add 10% |
| Total War (Rules of War law) | +25% in plays you start and plays against you |
| War Crimes Forbidden, Humanitarian Regulations, Limited War (Rules of War laws) | −10%, −10%, −30% in plays you start and plays against you |
| Vassalization V and Aggressive Coordination V principles | +0.5 and +1 a week in plays you start |
| Defensive Cooperation V principle | −20% in plays against you |
| UN membership, a Security Council seat, permanent membership | Small reductions; see [The United Nations](10-united-nations.md) |
| Rising Global Tensions and Home Front Strain | +1 and +2 a week in plays you start, in the run-up to and during a world war; see [Ideological tension](13-military.md#ideological-tension) |

A country with all of these technologies reaches the cap, so plays it starts
escalate about two and a half times as fast as in the base game, leaving the
defender little time to gather support. The mod adds no escalation events of its
own; Nuclear Brinkmanship, below, fires during plays between nuclear-armed
countries.

## Sanctions with a cause

An embargo on a country that has given cause for one counts as sanctions. A
country gives cause when it:

- holds land it took by war from a recognized country that still claims it, or
  took such a country whole in the last ten years, other than by unifying a
  region or winning a civil war;
- opened a war of aggression against a recognized country, until two years after
  that war ends;
- ran a nuclear weapons program in the last year, unless a freeze or a
  disarmament has ended it, or holds a bomb in breach of the Non-Proliferation
  Treaty (nuclear powers that are party to the treaty and didn't break it are
  exempt);
- owes you for property it seized;
- reached Pariah by its infamy and hasn't fallen below Infamous since.

Only the country that opened the diplomatic play counts as the aggressor. Nobody
who defends themselves or joins either side does. It is no aggression to unify a
region, fight for independence, liberate a country, contain a threat, carry out
a UN mandate, take back land the enemy took from you by war, or go to war on a
country that is waging a war of aggression itself. A claim alone doesn't excuse
a war, though AI countries sanction a war for claimed land only a third as
often, unless they were the one attacked.

Most AI countries act only for themselves, a friend or an ally. Taking a whole
country draws more of them: its former friends, neighbors on Poor terms with
you, and, while the United Nations stands, any member that isn't undermining it.
Members that border you or champion the UN are the quickest to act.

Sanctions cost a quarter of an embargo's influence. You can lay them without
bad relations or diplomatic relevance, and they stay while the cause does,
however relations change. The target is told how many keep them and why. The
larger the share of the world's economy behind them, the more they hurt: with
half of it closed, the target has 30% less trade advantage, 15% less trade
capacity and pays 20% more interest. A rival acting alone does little, so bring
your organization (see [Acting against or embargoing a
country](#acting-against-or-embargoing-a-country)).

While either country sanctions the other, they can't sign trade privileges or
investment rights with each other. If you already have such a treaty with a
country, end it before you lay sanctions.

A member of a customs union can't keep an embargo of its own, so joining one ends
your sanctions. The union's leader lays them for everyone once members with
half of the union's economy want them, and those members pay part of the
influence cost. You are asked when you lead the union, and when joining one ends
your own.

When the cause is gone, AI countries lift theirs, and you are asked. Once you
have kept sanctions for five years, a petition may offer the Sanctions Act, an
amendment to your trade law. Under it they cost no influence and outlast their
cause, but you can't lift them without repealing it.

To be rid of sanctions, remove the cause: end the war and wait two years, give
the land back, agree to a freeze, settle the claim or let your infamy fall.

## Seizing a strait

The Seize Strait war goal takes only the shore of a strait from an enemy state
and leaves the rest of the state with its owner. Holding a shore makes you a
controller of that strait, so you can charge tolls or close it. You can open a
play with it or add it to one, against any state that holds a shore of one of
the twelve straits: the Panama, Suez and Kiel canals, Gibraltar, the Bosporus,
Bab-el-Mandeb, the Øresund, Malacca, Tsugaru, Sunda, Lombok and Hormuz.

Each goal takes the shore of one state. Most straits have one shore in each of
two states, often owned by different countries: Singapore lies in Malaya and the
far side of the Strait of Malacca in North Sumatra, so taking both is two war
goals. The canals and Lombok have both shores in one state, and one goal takes
both. A canal can be seized only once it is built, since a canal zone cut off
from the rest of its state could never build one. At Gibraltar one shore is not
enough to close the strait, bar warships or charge tolls; you need both.

The goal costs a quarter of the infamy of conquering the whole state, or the
share of the state's provinces it takes if that is more. A state that is only
the shore, such as Britain's Gibraltar at the start, costs as much as conquering
it. Occupy the state for long enough and the goal enforces itself mid-war, as
conquering a state does, but the loser gets no war goal to take the shore back.

## International relations events

Major and great powers roll monthly for a pool of Cold War events. The more of
them a country qualifies for, the likelier one fires, up to about one chance in
ten a month. Most offer a move against a rival of major power rank or greater (a
buildup, a proxy insurgency, propaganda, an embargo or a planted agent) or
restraint. The others are a great-power summit, a space milestone to celebrate,
and Nuclear Brinkmanship when both sides of a play hold nuclear weapons. With
Covert Warfare on, its operations replace the proxy war, propaganda and
espionage events (see [The covert
operations](11-influence.md#the-covert-operations)). Each event, what it needs
and its choices are in [International relations event
list](19-appendix-events.md#international-relations-event-list).

### Rival-choice event chains

When an event says a rival has acted against you, the rival chose to. Plans on
the Table, The War of Words and An Agent in Place go to the rival first, and you
hear only if it acts; your answer goes back to it. The chains are in
[Rival-choice chain list](19-appendix-events.md#rival-choice-chain-list).

## Irredentism and reunification

After Decolonization, countries that share a people but not a flag can press for
reunion, by war or by consent. The AI does this through its Irredentist Pressure
strategy.

### Reunification candidates and drivers

A country is a candidate for you when it shares one of your primary cultures,
holds no homeland of a culture you lack, owns a homeland state of yours that you
claim and where your people still live, and either borders you or is within
your reach: an army of yours could get there by land or by a sea route to its
coast. You can't both be subjects of the same overlord.

Your government must also give the cause a voice: Ancestral Citizenship,
Cultural Citizenship, Universal Citizenship or Council Republic, a governing
interest group whose leader's ideology takes up the cause (jingoist, fascist,
communist, market liberal, humanitarian, pacifist and several more), or the base
game's Warlord Era journal entry. The ideology sets whether the AI prefers war
or union; it never locks either path.

The Reunify the Nation war goal annexes a candidate outright. It needs enough
irredentist pressure, which comes mostly from claims on the target's homeland
states: several of them, or fewer when your government leans hard toward war or
union, and more when you share a bloc with the target. Its infamy is what the
base game charges for annexing that country: it grows with the size and wealth of
the states taken, and it falls for states that are homeland to your culture, states
you hold claims on and states you border. It isn't offered against countries with
the base game's German, Italian or Chinese unification entries.

### Irredentist events

Two events come with a reunification candidate. "The Diaspora Calls" offers a
claim, cultural ties that make a later union likelier, or a demand that the
target cede a state or face your diplomatic play. "An Opportunity for Union"
comes when relations are warm with a candidate that could accept a Voluntary
Union: one that is independent or your own subject, and of lower rank than you.
Their options and costs are in [Irredentist event
list](19-appendix-events.md#irredentist-event-list).

### Demands and plays against a subject

When a demand is made of another country's subject, the subject still answers
it. If the subject agrees to cede the state, its overlord must agree as well.
The overlord can allow the cession, which earns 10 relations with the demander,
or forbid it. Forbidding costs 20 relations, raises the subject's liberty desire
for five years as the resentment fades, and brings the demander's diplomatic
play against the subject. If the demander or the subject is already in another
play, no play opens, and forbidding costs twice as much.

A demand on your own subject brings no play. If the subject refuses, its liberty
desire rises by 10, and you choose whether to let the refusal stand or to compel
the cession. Compelling takes the state at once, adds 25 to the subject's
liberty desire, costs 20 relations with it and 2 infamy. You can't compel a
subject to give up its last state.

When an irredentist opens a play against a subject that conducts its own foreign
affairs, such as a dominion or a protectorate, the overlord is asked whether to
stand by the subject and join the play on its side, or to leave the subject to
answer alone. An overlord already in another play is only told. A subject that
backs down from a play for Reunify the Nation becomes part of the country that
opened it.

### A bloc leader's blessing

A bloc member that doesn't lead its bloc can't use the reunification war goal
without its leader's blessing. Ask with the Seek Blessing for Reunification
action, taken on the country you would fight. A blessing lasts five years and
covers that one target. A refusal costs 10 relations with the leader and stirs
radicals at home for five years, during which you can't ask again. A war on the
bloc leader can't be blessed. AI members with warlike governments ask on their
own.

### Voluntary union

Voluntary Union is a diplomatic action that merges one of your reunification
candidates into your country. You need Decolonization, amicable relations, no
truce and a higher rank than the target, which can't be another country's
subject. Each side must be outside a bloc, lead one, sit in a bloc the other
leads or in a Diplomatic Framework, or have its leader's blessing. The AI starts
from a strong no and wants friendly relations, cultural ties or a powerful
kinsman's protection before it accepts.

Integrate Decentralized Power, also from Decolonization, absorbs a decentralized
nation without consent, if it borders you or is within your reach. Until
Globalization it works only on your own peoples; after it, on any. The AI
absorbs at most one such nation a year.

## Power bloc principles and identities

The mod adds three identities, thirty-one principle groups, and tiers IV and V to
every base-game group. A bloc can hold five mandates instead of three.

Each tier's effects are the complete list for that tier: tier V replaces tier IV
rather than adding to it. Compare tiers by their tooltips, not by summing them.

### Principle slots

A bloc can hold up to eight principles instead of four. As in the base game it
starts with two slots, gains a third at rank 5 or better with five members and
a fourth at rank 3 or better with ten.

On top of those, each of four technologies the leader has researched adds a
slot: Intergovernmental Organizations (era 6), Containerization (era 8),
Globalization (era 9) and Universal Digital Identity (era 11). The slots are
counted, not tied to positions, so a small bloc whose leader has two of the
technologies fills its third and fourth slots with them.

A country founding a bloc can spend one more mandate on principles at formation
for each of the four it has researched. The panel shows all eight slots from
the start and locks the ones above the bloc's count. Hover a locked slot to see
the count it needs, the count the bloc has, and a tick or a cross for each rank
condition and each slot technology. The Power Bloc Principle Slots game rule is
Up to Eight by default; set to Four, the technologies add nothing, a bloc keeps
the base game's two to four slots and the panel shows four.

A filled slot stays filled if the count drops, when the bloc loses rank or a
leader without the technologies takes over, but the bloc can't add a principle
until it is back under its count. Upgrading a principle, or changing a slot to
another principle, never needs a free slot. The leader can remove a principle
with the cross on its slot; the mandates spent on it are not refunded. AI
leaders keep to the same count.

### The Diplomatic Framework identity

Diplomatic Framework is a union by treaty, built on consent rather than control.
Members get +10% influence; the leader gets +50% pact leverage generation and
+25% infamy generation. Every member adds mandate progress, great powers most.
A country joins with the consent of two thirds of the members, whatever the
leader's leverage over it, and no war can force it in. A member votes by its
relations with the candidate, and grows more reluctant with each country let in
over the last three years. A country already in an ordinary bloc can't come over
until it is free to leave, which in most blocs takes a Leverage Advantage over it
of 30 or less. As a member you can settle your own vote beforehand with
Oppose Its Entry or Back Its Entry.

Cohesion starts low, near 25 for a new union of six, and grows slowly: with the
years the members have spent together (up to 30), with the share of them on a
common currency, and with the average legitimacy of all their governments. Each
member costs half a point. A Shared Threat adds up to 20: a strong outsider that
fights a member or attacks a member's neighbor, or that several members have as
a rival. It fades over five years once the danger is past. The bloc also
outlives a weak leader. It stands while the members' combined prestige is that
of a major power, and escapes the penalty of a weak bloc while it is that of a
great power.

The leader can use Diplomatic
Alignment, a pact that slowly aligns a country's relations with third parties to
its own and builds the leader up to 1,000 Involvement where that country is
local, and a Diplomatic Framework never blocks a member's voluntary union.

### The Creditors' Consortium identity

A Creditors' Consortium binds its members by credit. It appears only with the
Banking System game rule set to Enabled, and its founder needs a National Bank,
no Command Economy and no default. Its leader can't then enact Command Economy
or abolish the bank.

The leader stands behind every other member's debts, as a Lender of Last Resort
treaty would: each member's risk premium from debt load falls, and the leader
pays part of that in premium of its own. A member with Command Economy, or one
already guaranteed by a treaty, gets nothing from it. A member its currency
union backs takes the premium relief from the union, and the consortium still
answers its default.

When a member defaults, its leader chooses: pay the member's creditors on
terms, or refuse. A rescue puts the member in a debt receivership (once the
leader has International Exchange Standards) and carries one further term of
the leader's choosing, or more with the Conditionality principle: its own
economic, trade and tax laws imposed on the member while the receivership
lasts, investment rights, or privatization.

With Conditionality the investment rights come with monopolies for the leader's
companies in the member's largest industries, and the leader can spend more
than one term on them for more monopolies.

A refusal costs a fifth of the bloc's cohesion at once and ends the guarantee
of every member for five years. The member may refuse the terms in turn: it
stays in default, loses the guarantee for ten years, and may leave the bloc at
once. A member in the leader's receivership can't leave.

Cohesion rests on the leader's share of the bloc's GDP, falls with the leader's
debt, members in receivership and members with Command Economy, and drops by 50
while the leader is in default.

### The Research Commons identity

A Research Commons pools its members' science in the leader. It opens with
Intergovernmental Organizations, and founding one needs the Ministry of Science
law. Members other than the leader research nothing themselves (−1000% research
speed). Each sends the leader 75% of its weekly innovation, counted after what
its own programs spend and before its multipliers. The leader's innovation
rises by what the members send and its innovation cap by a tenth of it.

Every member is given each technology another member knows, at the leader's
monthly review and on the day one of them acquires a new one. A newcomer gets
them all at the first review after it joins, and the bloc gets what the
newcomer alone knew.

The Research Commons journal entry shows a member what it sends and what it has
received, and the leader the pool, the cap rise and its own share.

Cohesion rests on the innovation the leader produces itself, before what the
members send and what its programs spend, as a share of what the whole bloc
produces, so a leader that closes its universities and lives on the pool loses
its bloc, while one that spends the pool on its own space or nuclear program
doesn't. The worst relations between the leader and a member lower it, and so
does each member. The leader can't abolish its Ministry of Science.

A member can leave only when the bloc's leverage advantage over it is 10 or
less (30 for the base game's identities), and a country that leaves keeps what
it learned but carries Institutes Left Behind: −50% research speed, falling to
nothing over ten years, and ending at the next monthly review if it joins
another country's Research Commons (founding its own doesn't end it). The penalty falls only on a country that left a Commons
that still stands: a bloc that dissolves, changes identity or loses its leader
puts none on its former members.

### New principle groups

Foreign Service and Multilateral Institutions are open only to a Diplomatic
Framework, Artistic Expression only to a Cultural Commonwealth, Conditionality
and Development Lending only to a Creditors' Consortium, and Technology Controls
only to a Research Commons. Vassalization, Colonial Offices and Sacred Civics
are closed to a Diplomatic Framework and a Research Commons, and Sacred Civics
to a Creditors' Consortium. Urban Planning and Rural Development exclude each
other.

| Group | First tiers need | What it does |
|---|---|---|
| Foreign Service | Nothing | Influence, faster relations, cheaper sway. |
| Multilateral Institutions | Intergovernmental Organizations | Diplomatic reputation and UN alignment; at tiers IV and V members can't fight each other. |
| Global Security | Nuclear Weapons | Less radicalism and turmoil in members, more maneuvers for the leader. |
| Education | Nothing | Cheaper schools, education access, technology spread. |
| Healthcare | Pharmaceuticals | Cheaper health ministries and unit recovery. With each Ministry of Health level, more health care access under Demographics' Full setting and lower mortality without it. Higher tiers add faster spread of medicine, malaria control, cheaper family policy measures and, at tier V, a faster fall in the price of longevity care. |
| Welfare | Nothing | Welfare payments, lower living-standard expectations. |
| Cultural Unity | Nothing | Faster assimilation and homeland change. |
| Cultural Plurality | Nothing | Cultural acceptance, migration, technology spread. |
| Artistic Expression | Nothing | Fine art, arts services, professionals' clout. |
| Military Training | Nothing | Army experience, mobilization speed. |
| Engineering and Logistics | Nothing | Supply, entrenchment, convoy protection. |
| Environmental Sustainability | Environmental Movement | Less coal and oil use, fewer emissions. |
| Urban Planning | Urbanization | More room in crowded cities, better urban services. |
| Rural Development | Nothing | Arable land, farm throughput. |
| Monetary Union | Central Banking | A shared currency. Once members adopt it the leader earns seigniorage, borrows more cheaply and can run more banking interventions at once; see [Banking and monetary policy](04-banking.md). |
| Tianxia | A Confucian leader with three protectorates and no colonies | The leader's influence and prestige, calmer subjects. |
| Conditionality | Central Banking | A Creditors' Consortium's rescue terms: more terms per rescue (two to four, where a bloc without it sets one), a larger monthly remittance from a member in receivership (0.1% to 0.25% of its GDP), one to three monopolies for each term spent on concessions, and a longer receivership (12 to 36 months out of default). |
| Development Lending | Central Banking | Each month members above the bloc's GDP per head pay 5% to 15% of their investment pool's income to the members below it, by population; from tier II the poorer members also build 5% to 20% faster. In return the bloc gains 5 to 40 cohesion, the leader 10% to 30% more influence, and countries poorer than its average accept its invitations more readily. |
| Technology Controls | Nuclear Weapons | No Modernization Aid to countries outside the bloc, and members' research better guarded against espionage. From tier III the leader can place a Technology Embargo. |

### Regime principles

Nine more groups stand for the kind of government the bloc's leader runs, where
Ideological Truth and Creative Legislature are about unity and passing laws.
They are primary groups for an Ideological Union, and every other identity can
adopt them too.

A bloc can adopt only the group that fits its leader's political model, the
classification the Cultural Hegemony panel shows (see [Political models of the
world](11-influence.md#political-models-of-the-world)). When the leader's model
changes to another group's, by reform or by revolution, the bloc swaps its
regime principle for the new group's at the same tier within a month, at no
cost in mandates. A leader whose model is Mixed / Other keeps the group it has.

| Group | Leader's political model | What it does for members | What it adds for the leader |
|---|---|---|---|
| World Revolution | Communist / Vanguardist | Trade unions' clout, heavy industry throughput, faster construction of each building, fewer radicals from movements. | Bloc leverage. |
| Cooperative Commonwealth | Socialist / Cooperative, Anarchist | Laborers and machinists invest more of their income, light industry throughput, loyalists from legitimacy, cheaper Social Security and Workplace Safety, safer work, education. | Trade unions' approval, one per tier. |
| National Rebirth | Fascist / Ethnonationalist, Corporatist | Support for the fascist movement, conscription, armed forces' clout, cheaper military goods, authority. | Faster mobilization and organization. |
| Rule of Experts | Technocratic | Intelligentsia's clout, bureaucracy, production research, law enactment, Legislative Override Capacity. | Less tax waste, faster institution changes, legitimacy, captured regulators exposed more often, less backlash to moves against firms, slightly cheaper Special Oversight. |
| Community of the Faithful | Theocratic / Religious | The devout's clout, conversion, acceptance of the state religion's followers, authority. | At tier V, the right to force its state religion on members. |
| Concert of Crowns | Absolutist or Constitutional Monarchist | Legitimacy, a legitimacy floor, prestige, influence. | Prestige. |
| Liberal Order | Liberal / Progressive Democratic, Republican | Migration pull, more loyalists and fewer radicals, technology spread. | Influence. |
| Order and Stability | Reactionary / Authoritarian, either junta | Milder turmoil, cheaper suppression, fewer radicals and agitators, a legitimacy floor. | Extra bloc cohesion. |
| Shareholder Compact | Corpocratic | Industrialists' clout, capitalists invest a little more of their income, trade advantage. People gain and lose loyalty faster as living standards change. | Company throughput, slightly cheaper Favor requests to firms. |

Three rare leaders get a special form of their group instead. The bloc moves
to it, and back, by itself.

| Special group | In place of | Leader | What differs |
|---|---|---|---|
| The Universal See | Community of the Faithful | A Catholic theocracy that holds Lazio | No clout for the devout; countries of the same faith accept proposals more readily and its subjects of that faith are calmer. |
| Mandate of Heaven | Concert of Crowns | A Confucian monarchy that holds Beijing or is China | More legitimacy but no floor under it; bureaucracy and authority from subjects in place of influence. |
| House of Wisdom | Rule of Experts | A Muslim technocracy that holds Baghdad | Society research and technology spread in place of production research, approval from the devout, half the clout and bureaucracy, nothing extra for the leader. |

From tier III every group also adds bloc cohesion, and the leader can impose
its Governance Principles on members, and at tier V its Distribution of Power,
rights an Ideological Union already has. National Rebirth and Shareholder
Compact add Citizenship and Community of the Faithful adds Church and State.
National Rebirth's support for the fascist movement reaches every member, so it
pulls members that are not yet fascist toward it.

### Principle tiers IV and V

Every base-game group, from Construction to Maritime Supremacy, gains tiers IV
and V, and the new groups' last tiers work the same way. Each needs the bloc
leader to have researched a particular technology, almost always one from the
mod's eras. Mass Media opens tier IV of most groups about politics and culture,
the regime groups included, and Combined Arms that of the four military ones.
Globalization opens tier V of several economic groups, such as Companies. The
principle's tooltip names its technology.

![The Change or Upgrade Companies V window: every principle group laid out in tiers I to V, with Companies V selected and five mandates available.](images/principle_picker_tier_v.png)

### Principles that unlock articles and actions

Several principles give your bloc an article, action or decree, or do what an
article would.

| Principle | Unlocks |
|---|---|
| Global Security, any tier | Crisis Resolution |
| Multilateral Institutions I+ | Require UN Membership |
| Multilateral Institutions III+ | Development Assistance |
| Foreign Service IV and V | Extend Influence |
| Education IV and V | Education Aid |
| Healthcare IV and V | Healthcare Aid |
| Police Coordination IV and V | Security Aid |
| Advanced Research IV and V | Modernization Aid; V adds Extensive Modernization Aid |
| Welfare IV and V | Humanitarian Aid, a pact that sends part of your income to another country's poor in return for leverage, better relations and up to 1,000 Involvement where the recipient is local |
| Vassalization IV and V | Peaceful Integration, for any member: annex one of your puppets or colonies with under 25 liberty desire, cordial relations and under a tenth of your GDP, without a play |
| Cultural Unity II+ | Enforce Cultural Acceptance: a member of five years or more adds your primary cultures to its own, if the bloc has 50% cohesion and you have three times its prestige |
| Cultural Unity V | Enforce Cultural Adoption: a subject replaces its primary cultures with yours |
| Cultural Unity, any tier | Cultural Emigration Initiative decree |
| Freedom of Movement IV and V | Greenest Grass Campaign decree |
| Market Unification IV and V, Internal Trade IV and V | Members' power grids join as under a Grid Interconnection Agreement; see [Power grids](03-economy.md#power-grids) |
| Technology Controls III+ | Technology Embargo: a hostile pact on one country outside the bloc at a time that cuts its technology spread by the bloc's share of the world's innovation times 50% (III), 75% (IV) or 100% (V), to at most 50% |

### Bloc summits

A bloc leader can spend a mandate on something other than a principle. The
Convene a Summit button sits beside your mandate count on the power bloc panel,
grayed while the bloc holds none. It opens a summit where each initiative costs
one mandate and lasts ten years; adjourning costs nothing.

| Initiative | What it gives |
|---|---|
| Common Purpose | Cohesion rises at once by a fifth of its maximum, and its target is 10 higher. Cohesion moves toward its target by at most 1 a week |
| Recruitment Drive | +25 to the chance a country accepts the bloc's invitation |
| Leverage Campaign | +25% leverage generation on every country |
| Open Borders Accord | Port access and migration between members, as Navy III and Freedom of Movement III give |
| Mandate at Home | +10 legitimacy and +200 authority for the leader |

Each bloc identity adds one initiative of its own. Those marked "members" go to
every country in the bloc at the time of the summit, you included; a country
that joins later doesn't get them. When another country leads your bloc, an
event, The Summit's Communiqué, tells you which of these its summit gave you.
Some empires call their Imperial Conference by another name, such as the Imperial
Durbar; the effect is the same.

| Identity | Initiative | What it gives |
|---|---|---|
| Military Treaty | Joint Exercises | Members: +25% army experience gain. Relations between every two members +20 |
| Religious Convocation | A council of your faith | Members: +25% conversion, +5 acceptance for the state religion, Devout approval +2 |
| Trade League | Customs Harmonization | The bloc: +100 trade advantage. Members: +10% trade advantage |
| Sovereign Empire | Imperial Conference | You: −0.1 weekly liberty desire for all your subjects. Your relations with every other member +20 |
| Ideological Union | Congress of the Movement | Members: +25% chance for laws you impose on them to pass, +5% for their own enactments, −25% radicals from political movements |
| Cultural Commonwealth | Cultural Congress | Members: +5 acceptance for cultures sharing a heritage or language trait with theirs, +5% prestige, +15% cultural pull. Relations between every two members +20 |
| Diplomatic Framework | Conference of Ambassadors | Members: +10% influence, +25% infamy decay. Relations between every two members +20 |
| Creditors' Consortium | Debt Conference | Members: −0.5 percentage points of risk premium. Relations between every two members +20 |
| Research Commons | Scientific Congress | Members, you included: +10% weekly innovation, which also lifts what the pool brings you |

The religious council takes its name from your state religion: an ecumenical
council, a synod, the ulama in council, a rabbinical council, a Sangiti, a
Dharma Sansad, a Sarbat Khalsa, or a plain council of the faith for any other.
Cultural pull counts only under [Cultural
Hegemony](11-influence.md#the-cultural-hegemony-journal-entry).

An initiative already running isn't offered again until it ends, except Common
Purpose, whose immediate cohesion can be worth a second mandate. The Open
Borders Accord isn't offered when the bloc's principles already give both of
its abilities. A summit is for the mandates left once your slots are full and
upgraded: a principle tier is permanent, an initiative lasts ten years.

An AI bloc leader holding two or more mandates may convene a summit in any
month, and more often the more it holds: about one year in three with two, and
almost every year at the cap of five. It prefers its identity's initiative, and
favors Common Purpose when cohesion is low and the Recruitment Drive while the
bloc has fewer than five members.

### Other power bloc changes

New bloc names include the Global Accord for a Diplomatic Framework, the
Anglosphere for a cultural bloc and the Concert of Arms for a Military Treaty.
Any bloc can take the name of a historical league or standing body, such as the
Congress System or the Central Commission, or a name from its founder's capital
city, such as the Berlin Pact or the League of Vienna.

An AI country never gives its bloc one of the base game's names that fit any
country, such as the Grand Coalition or the United Front; it picks from these,
its bloc identity's names and those tied to its own region, culture or
government. You can still choose those names for your own bloc, but a bloc that
passes to an AI leader loses one when it is renamed for its new leader.

Joining a bloc gets easier with technology. In the base game a leader needs a
Leverage Advantage of 200 over a country to invite it, and the same to accept
its request to join. The mod lowers that with the bloc leader's technology: to
100 with Intergovernmental Organizations and to 50 with Globalization. The
Request Influence article and the mod's monetary articles (see [Monetary treaty
articles](04-banking.md#monetary-treaty-articles)) build leverage toward it.

With Intergovernmental Organizations, a bloc leader can build one Power Bloc
Headquarters, a government building with a very high construction cost. What it
does depends on the bloc's identity: authority and cheaper decrees for a
Sovereign Empire, military industry throughput and faster training for a
Military Treaty bloc, trade advantage and capacity for a Trade League, and so
on. Its production method lists the effects.

Subjugate, the leader's action that makes a bloc member a protectorate, is open
to every identity. It needs a Subjugation Strength of at least 1.0, which means
roughly that your prestige is twenty times the target's: ten times if your bloc
is a Sovereign Empire, and about twelve times when your identity's bond applies
(shared religion, governance principle or culture, economic dependence, or an
army five times the target's that can get to it).

Its infamy is a fifth of what annexing the target would cost, up to 25, so the
cap decides for all but small targets. A Sovereign Empire's figure is halved
before the cap, so it reaches 25 only against larger targets.

## International organizations

A power bloc is one leader's sphere, and a country can be in only one. An
international organization is a standing group whose members each have one
vote, and a country can join several, whatever bloc it is in. The International
Organizations game rule turns them off; it is on by default.

The International section of the Nation tab shows how many you belong to, and
the Diplomacy tab of any country's panel lists the ones it is in.

The button there, or the one at the foot of the Diplomacy panel's Overview,
opens the International Organizations window, which lists the world's
organizations. The chosen one's page opens with the motion before it, then
shows its terms, its members, the countries that could join and those its
members are at odds with. A long list opens on its first rows: the largest
economies, or those that most want in.

| Purpose | Founding needs | A seat takes | What members get |
|---|---|---|---|
| Defense | Multilateral Alliances | 100 influence, and 5 for each member past the third | Units that train and gain experience faster, and more maneuvers. When a member is the target of a diplomatic play, the others are asked to stand with it |
| Trade | International Exchange Standards | 75 influence, and 25 for each 100% of strength past the first | Trade advantage and trade capacity, growing with the members' share of the world's GDP |
| Consultation | Multilateral Alliances | 50 influence, and 1 for every 2 members past the tenth, up to 75 | Prestige, faster infamy decay and faster improvement of relations, growing with the number of members. Members' relations rise every year, up to 50 |
| Standards | Railways | No influence, but bureaucracy while you change over | Infrastructure and trade capacity, growing with the standards adopted and the members' share of the world's GDP |
| A cause | The law itself; Democracy for the republic, Rationalism for separation of faith and state | No influence | Legitimacy, and the rival cause's laws are less likely to pass, growing with the number of members |
| Relief | Modern Nursing | No influence, but a share of each appeal | Units recover faster for each convention on war you keep |
| A joint project | The technology of the work | No influence, but a share of the bill | What the finished work gives, by how much of your part you paid |
| Shared intelligence | Intergovernmental Organizations | 60 influence, and the Ministry of Intelligence and Security | Up to +12 intelligence capacity and a stronger intelligence ministry at the usual rules |
| A space agency | Guided Missiles | No influence, but a share of the bill | A part of what one space program earns, by what you paid |
| A monetary fund | International Exchange Standards | No influence, but dues | A loan when you are deep in debt, and slightly cheaper credit |

A major power pays twice the influence and a great power four times. You can
belong to several organizations for the same purpose, if their rules allow it.
Only the best one's bonus counts, but every duty does: two defense organizations
mean two groups to stand with. A new seat also costs 50% more for each one you
already hold for that purpose, and all of them then share the rise: with two,
each costs 25% more.

### Founding an organization

Found an Organization asks what the body is for and whom it is for. It can have
several purposes, and members then get every bonus and pay every price; only a
league for a cause, the Red Cross, a joint project, shared intelligence, a
space agency and a monetary fund have no other. It can be
for a region, your heritage, your former empire, the countries outside any
bloc, or anyone. The page lists the countries that would join today, and you
need at least two, except for a joint project, which you can build alone.

Founding one uses 500 influence if it is for defense, trade or consultation, and
250 for any other purpose. The cost fades over five years, even if the
organization ends. You need that much available, and the influence your own seat
takes too. Countries that join don't pay it, and organizations a start date
begins with cost nothing.

A region is your whole continent at first. Press one of its parts, such as
Western Europe or the Balkans, to narrow it, and add any other continents or
parts you like; your own part is always in.

Leave out any you don't want as first members; below them, hover the ones that
wouldn't come to see what they lack. Relations count most. For defense, a
country also looks at its rivals: one it shares with you draws it in, and one
already in the group keeps it out. A country joining for defense must also be
ready to defend every member, so poor or cool relations with the one it likes
least count heavily against joining. An AI member that comes to dislike one of
the others enough may leave. An outsider to the circle can still apply, but the
members are much less likely to have it.

Two countries can't join the same organization while one has an embargo on the
other. If the embargo comes later, an AI member under it soon leaves a defense
organization. It leaves another kind only if the members embargoing it make up
enough of the others' economy. The AI embargoes no fellow member for a Council
Republic, Command Economy or Cooperative Ownership alone. The Red
Cross, the collider and the fusion reactor are open to both all the same. An
organization's page lists the members an embargo stands between you and.

### Rules of an organization

On the founding page you also pick the rules, which the members can later
change by a vote. Six ready-made sets each fill in all of them at once, and
Show Each Rule lets you change any by hand.

| Set | What it changes from the usual rules |
|---|---|
| Loose Forum | Every member must agree to a big decision, and staying out and leaving are free |
| Alliance of Equals | Nothing |
| Great Power's Alliance | Votes by rank, prestige lost for staying out, and only the leading member proposes |
| Concert | A great-power veto, votes by rank and a rotating chair |
| Common Market | Votes by GDP, and tariffs halved |
| Close Union | An elected chair, 25 authority from each member, and dues of 0.1% of GDP for the poorer members |

Until you choose otherwise, an organization works as described below.

| Rule | You can choose |
|---|---|
| Admission | Open to the countries it is for, a majority, two votes for each one against, every member, the founder's invitation, or closed |
| Big decisions | A majority, two votes for each one against, every member, or two for each one against with a veto for great powers |
| Weight of a vote | One each, by rank, by population, by GDP, or only the member with the most prestige |
| When members are called | Any attack, one that demands land or independence, or one on home soil |
| Staying out of a call | Free, or a loss of relations, then of prestige, then a vote on expelling the member |
| Attacking a member | Nothing, the seat, infamy, or both |
| Embargoing a member | Nothing, a vote on expelling it, or the seat |
| Leaving | Free, or a loss of relations, then infamy too |
| Who proposes | Any member, the one with the most prestige, a chair that rotates every year, or a chair elected for three years |
| Subjects | None, self-governing ones (dominions, protectorates and tributaries), any, or any and a member's own come in with it |
| Shared authority | None, 25 authority from every member, or 50 |
| Tariffs (trade) | Each member its own, halved, or none |
| Keeping the peace (consultation) | Not asked, or members gain 15% or 30% more infamy |
| Other memberships | Allowed, none for defense (usual for a defense organization), or none for any purpose the organization has. A country already in both keeps both |
| Dues | None, 0.1% of GDP a year, or 0.25% |
| What dues pay for | Poorer members, members under attack (usual for a defense organization), or strength |

When another country founds an organization you fit, and your relations with it
aren't negative, you are invited. The Invitation to Join alert opens the
organization's page with its rules shown, and you Accept or Decline there.
Accepting takes no vote. An invitation lapses after three months, and you can
still apply later.

Show Rules on an organization's page lists the rules it has, whether or not you
are in it. Hover one to see what it does. A motion to change a rule names it,
with the setting it has, the one proposed and the change in strength.

### Strength of an organization

The rules set how strong an organization is, and its bonuses grow with it. The
usual rules give 100%, and it never falls below 50%. Hover a choice to see what
it adds or takes away. Past 200% each addition counts for less: rules that add
up to 300% give 275%, and 350% gives 300%. The founding page shows the result.

| Rule | Weaker | Stronger |
|---|---|---|
| Shared authority | | 25 authority +50%, 50 authority +100% |
| Leaving | Free −25% | Infamy too +25% |
| Attacking a member | | The seat or infamy +25%, both +50% |
| Embargoing a member | | A vote +25%, the seat +50% |
| Other memberships | Allowed, for defense −25% | None alike +25% |
| Staying out of a call | Free −25% | 25 relations +10%, prestige too +25%, a vote too +50% |
| When members are called | Land or independence −25%, an attack on home soil −25% | |
| Tariffs | | Halved +25%, none +50% |
| Keeping the peace | | 15% infamy +25%, 30% infamy +50% |
| Dues that pay for strength | | 0.1% of GDP +25%, 0.25% +50% |

The tariff rule lowers a member's highest rates by itself, toward every
country. A free trader gives nothing up. Sharing authority takes the technology
for it: Multilateral Alliances or International Exchange Standards for 25,
Intergovernmental Organizations for 50.

Strict rules cost you members. A country with little say under your weighting
is much less willing to join, and so is one facing a high price for staying out
or leaving. Admission works both ways: a country is readier to join if the rule
can keep out countries it dislikes, and less ready if it has no say, because
the door is open or the founder alone invites. An organization for your part of
the world that answers only an attack on home soil doesn't answer for a
member's distant colonies. If a member has land elsewhere too, the others may be
called only when the war begins, once it is clear which states it is about.

Subjects that come in with their overlord get the bonus but no vote. The overlord
pays 5 influence for each, doubled for a major power and four times for a great
one, and they leave when it does.

### Chair and dues

With a rotating or elected chair, only the member in the chair puts motions to
the vote, and its vote breaks a tie. The rotating chair starts with the member
with the most prestige and passes on each year until all have had a turn. An
election is between the three with the most prestige, and you are asked whom
you back a month before.

If an AI holds the chair, it also proposes what you ask, as long as your
relations are 20 or better and you owe it no obligation. You then owe it one.

Every member pays dues, except one in default. What you pay and what you get are
in your weekly budget, under International Organizations in the Breakdown tab,
and are set anew each month. What dues do depends on what the members chose:

| Dues pay for | What happens to the money |
|---|---|
| Poorer members | It goes to those with less GDP per person than the members have together, up to 2% of a member's GDP a year. An unrecognized member gets a tenth of its share, and the recognized ones divide the rest |
| Members under attack | It builds up a fund of up to five years of dues, and an attacked member draws 5% of its GDP a year while the money lasts. The fund is shared out again if the members drop it |
| Strength | The organization spends it on itself, and nobody gets it back |

### Name and emblem

The founding page suggests a name. To build your own, pick a form (the buttons
show the name each gives), a body such as Union or League, and a place: your
country, capital, region, culture or the world. Then pick an emblem: the
page offers those of the organization's purposes and of the parts of the
world, and suggests one that no other organization has.

### Votes in an organization

One motion stands at a time, for up to three months, and an alert tells you
when your vote is awaited. Admitting a country, or a change that makes the
organization weaker, needs more votes for than against. Expelling a member,
acting against a country, embargoing one and any other change of a rule need
two votes for each one against.

Where great powers have a veto, one that votes against can stop any motion that
needs two votes for each one against. That costs it 10 relations with each
member that voted for. The page warns you when a great power that leans against
could veto.

The other members vote in the motion's last month. Until then the page shows
how each leans. A bar adds it up: bright for votes cast, dark for how the rest
lean, and a mark at what the motion needs. Hover it for the numbers. Hovering a
member lists what moves it: relations with the country concerned, its needs,
wars and rivalries, and the cost. You have that time to improve relations with
the undecided. Before you propose anything, hover the country to see how the
vote would go today.

You can leave votes on admitting a country to your relations with it. Under
Newcomers, at the top of the Organizations window's list, *Friends In, Foes Out*
votes for a country at Cordial or better and asks you about those in between.
*All but Foes* votes for everyone else. Both vote against a foe: a country at
Poor or worse, a rival, or one you are at war with. *Still Ask Us About* keeps
great powers, or great and major powers, for you to decide. An organization's
page can have a choice of its own. An automatic vote is cast in the last month,
with the other members' votes, so you can still vote by hand or sell your vote
before then.

A country remembers a vote about itself: 5 better relations with each member
that voted its way, 5 worse with the rest. Expelling a member costs more: whoever
proposes it loses 25 relations with that member at once, even if the motion
fails, and each other member that votes for it loses 10. A vote that the rules
call for has no proposer.

A country that loses its seat against its will can't use an open door for ten
years. It can still apply, but needs more votes for than against.

You can also buy votes. Ask for a Vote, in a fellow member's diplomatic actions
or on its row of the page, has it vote your way at once, and you owe it an
obligation. Each member can be asked once in a vote. To get into an
organization, sign a treaty with Support for Entry with its members first:
their votes are then yours when the motion opens. Where only the founder
invites, the founder's promise is enough to join.

### Standards of a union

The members of a standards union can keep one railway gauge, telegraph code,
prime meridian, broadcasting standard and set of network protocols. Each is
some member's own: once you have the technology for one, press Propose Ours on
the organization's page. The others weigh their relations with you and the size
of your economy, and a member with a standard to offer and an economy near
yours is harder to win over.

If yours is adopted you have 5% more prestige for ten years, once for each
standard however many unions adopt it. Every other member
has 5% less bureaucracy for two years while it changes over. An adopted
standard stays, and a country that joins later changes over to all of them at
once.

### Acting against or embargoing a country

Acting against a country is what a group can do that you can't do alone. The
target is an outsider that some member has as a rival or is at war with. For
five years it loses maneuvers and faces members readier to fight it (defense),
trade advantage (trade) or prestige (consultation), and every member's
relations with it fall by 15. Weigh that before you vote for it against a
friend, and expect the same if you make rivals inside a strong organization.

Embargoing a country together is open to trade and defense organizations,
against the same targets. Each member that votes for it loses 30 relations with
the target and embargoes it, if relations are then Poor or worse. Its seat
costs less influence, by half of what the embargo costs. Members that vote
against stay out, and lose 10 relations with each that takes part, as does
anyone who drops out later. A majority can lift it, and AI members tire of it
over the years. If the target has given cause for
[sanctions](#sanctions-with-a-cause), the vote is easier to win, relations don't
matter, and the embargo ends when the cause does.

### Duties and deals between members

In a defense organization, a member that stays out of another's defense loses 5
relations with it, unless the rules set another price. You aren't asked to
fight your own ally, bloc partner or subject, or a country you have a truce
with.

Loyalty grows with time. Each year a member has sat in an organization, up to
30, makes it keener to stay and harder to expel. In a defense organization it
also adds 1% to the chance that another member answers a call for it, counting
only the years the two have sat there together. Leaving loses those years, and
staying out of a call takes five of them where the rules set a price of 25
relations or more. A danger the members share counts too: when many of them fear
the same strong country, they hold together better and are up to 20% likelier to
answer a call against it. The organization's page names that country.

Members can also sign cheaper treaties with each other, under names of their
own. They work like the ordinary ones, and end if either country leaves. While
one stands, the ordinary treaty isn't offered, and the reverse.

| Between members | Works like | Influence | Organization for |
|---|---|---|---|
| Most Favored Nation | Trade Privileges | 25, not 50 | Trade |
| Freedom of Establishment | Investment Rights, with no interest needed in the region | 10, not 25 | Trade |
| Status of Forces Agreement | Military Access | 10, not 25 | Defense |
| Stationed Forces | Guarantee Independence, between countries of the same rank too | 10, not 50 | Defense |

Fellow members count elsewhere too. They lean toward each other's proposals at
the [United Nations](10-united-nations.md). Members of a defense organization
can sign a Nuclear Guarantee or Joint Military Exercises without an alliance. A
trade or consultation organization that shares 50 authority and is ten years old
is close enough for the [regional unions](#formable-countries), so an economic
community can become a union without a shared bloc.

Where the rules say so, a member that opens a diplomatic play against another
loses its seat before the others are called, and so does one that goes to war on
the attacker's side. An organization with one member left ends. AI
countries found, join, vote and leave by the same rules, and great powers found
the most.

### Leagues for a cause

Leagues for a cause gather countries that share a law and work to spread it.
Some causes have a rival:

| Cause | The law its members keep | Rival |
|---|---|---|
| The Old Order | Monarchy | The Republic |
| The Republic | Presidential or Parliamentary Republic | The Old Order |
| A Godly State | Theocracy, or State Religion with Religious Schools, for one faith | Separation |
| Separation of Faith and State | Freedom of Conscience or Total Separation | A Godly State |
| Socialism | Council Republic, Command Economy or Cooperative Ownership | Free Enterprise |
| Free Enterprise | 3 points of free-market laws (below) | Socialism |
| Abolition | Slavery Banned | None |
| The Vote | Universal Suffrage or Liquid Democracy, with Women's Suffrage or Protected Class | None |
| Free Trade | Free Trade | None |
| Peace | None: they have opened no war for ten years | None |

Free Enterprise counts 2 points for Laissez-Faire and 1 each for Interventionism,
Free Trade, Commercialized Agriculture, Freedom of Contract or Trust Busting,
and Private Health Insurance. A country with one of the socialist laws has none.
So Interventionism can qualify with two of the others.

Founding needs Socialism for that cause, and International Trade for Free
Enterprise or Free Trade. A country that gives up the law loses its seat. A
country in several leagues has the legitimacy of the strongest alone. The Holy Alliance of Russia,
Austria and Prussia stands from the start of an 1836 game.

Instead of acting against a country, a league campaigns in one that lacks its
law, for five years or until it takes the law. Movements there that want the
law gain about 25% support, the law is about 10% likelier to pass, and the
government loses prestige. All three grow with strict rules and shrink where
the target's economy is large beside the members'. Each member pays 0.1% of its
GDP a year.

While a league stands, every 5% of the world under its law makes the law 1%
likelier to pass everywhere else, up to 15%. At 90% the cause is won: the
league closes, and for ten years its members have 10% more prestige, or up to
30% for the longest seated. A league that began with over 60% of the world only
guards what it has. Abolition is won at 95%, if it began at 80% or less.

The league for peace works differently. Its members can't start a diplomatic
play or join the side that started one, though they may defend themselves and
others. Leave it before you attack; once you open a war you can't return until
ten years after it ends. At home the Intelligentsia approve, the Armed Forces
resent the seat, and losses in a war cost you more war support.

- **Congresses.** When one country makes demands of another, a league of three
  or more members can invite both to a congress, once a year at most. If both
  come, the crisis ends with nothing gained and a five-year truce. Whoever stays
  away loses prestige and war support. You may be asked to host, which earns 10%
  prestige if it works and costs 5% if it doesn't.
- **Campaigns.** The league campaigns only in a country fighting a war it
  opened, whose people tire of that war sooner, or in one that has nuclear
  warheads, for five years or until they are gone.
- **The nuclear taboo.** Members without warheads raise the
  [taboo's](14-nuclear.md#the-nuclear-taboo) target by up to 5.
- **The long peace.** After ten years without a war between great powers, each
  member has 1% more prestige, rising by 1% a year to 15%. Such a war starts the
  count again.

### The Red Cross

The Red Cross is for everyone, and the world has only one. Rivals and countries
at war with each other sit in it side by side, and a seat takes no influence.
Once a country has Modern Nursing it can found it.

When famine, disease, an earthquake, a flood or bombing strikes a country, the
members appeal for the one worst hit, for a year. Each member pays its share,
at most 0.05% of its GDP a year, or chooses to give nothing or double. Deaths
in the struck states fall by up to 30% as the money nears the need. Givers gain
prestige, and better relations with the country they help.

Generosity also earns forgiveness. Your infamy decays 10% faster while you are
set to give your share and 20% faster for double, or half that under Total War.
It works between appeals too, but there it is limited to what your average
giving during the last appeal would earn.

Members also agree on three conventions for war, one after the other, and your
Rules of War law decides how many you keep:

| Law | The wounded | Prisoners | Civilians |
|---|---|---|---|
| Total War | no | no | no |
| Traditional Rules of War | yes | no | no |
| War Crimes Forbidden | yes | yes | no |
| Humanitarian Regulations, Limited War | yes | yes | yes |

Each convention you keep makes your units recover about 3% faster, and with two
you lose 10% less war support in battles. If you fall short, better laws are
10% likelier to pass, and after five years you lose 2% prestige for each
convention you lack. Under Total War you make 25% more infamy, and while you
are at war the members vote each year on your seat. Bombing cities brings the
same vote and half as much infamy again.

The founder hosts the Red Cross, for 15 prestige. A host that goes to war hands
the seat to a member at peace, usually a small one.

### Joint projects

A joint project builds one great work that its members pay for together. Each
work is built once in the world, and its organization is for anyone.

| Work | Technology | Where it stands | A full reward |
|---|---|---|---|
| Suez Canal | Colonization | Sinai | +10% trade capacity |
| Panama Canal | Civilizing Mission | Panama | +10% trade capacity |
| Channel Tunnel | Globalization | Home Counties | +10% trade advantage |
| International Space Station | Satellite Communications | The founder's capital | +0.3 Space Race progress a month |
| Large Hadron Collider | World Wide Web | The host's state with the most universities | +10% innovation |
| ITER Fusion Reactor | Fusion Power | The host's state with the most nuclear plants | +5% innovation |

Each also gives 2% prestige. The host is the country that holds the land: all of
Sinai, Panama or the Home Counties, or for a canal a treaty port there. Work
begins once it has joined, and pauses while it is out. If ten years pass
without a host, the members give up.

The bill is the building's own cost, and double for the last three, spread over
at least four years by the size of each payer's economy. No share is more than
0.5% of GDP a year, and you can pay nothing, your share or double. The reward is
weighed when the work is finished: pay half your part and you have half of it,
pay more and you have up to 150%. A country that joins later gets nothing.

The host keeps the building, but the members have their rewards only while it is
a member. A host that walks out loses 50 relations with each of them and gains
10 infamy.

**A canal's owner** is asked to join on terms that are among the founding rules,
and until it joins, the members can vote to offer it more. You can build on a
rival's land if the offer is good enough, and if the land is yours you are asked
whoever founds the project.

| Canal Owner Gets | What it means |
|---|---|
| Nothing Extra | It pays its share and is rewarded like any member |
| Land as Its Share (default) | It pays nothing and has the full reward; the others pay the whole bill |
| Payment on Top | As above, and the others pay it 15% of the bill during the building |
| Rent on Top | As above, and the others pay it 2% of the bill a year once the canal is open |

The second rule, Canal Tolls, lets the owner charge what it likes, lets members
pass free (the default), or frees everybody. Members pass free through every
strait the owner controls, the canal among them. Where nobody pays, the owner
can have no Naval Fortification beside the canal once it opens, and loses any
that stands there, so it can neither charge tolls nor close it. An AI owner weighs both against its relations with
the members: on the default terms it joins at about +10, with a payment or rent
at about -30. Once it is a member, only the owner can ask to change either rule.

**The collider and the reactor can begin early**, once you have every technology
that leads to theirs: Fiber Optics and Computer Networks for the collider,
Directed Energy Defenses for the reactor. A member without the technology then
gains 2.5% of its research at each quarter of the bill for paying its share,
10% in all and 15% at most. Paid in full, the work waits at no cost until its
host has the technology.

The founder hosts these two unless the members vote for another that asks,
which each can do once, before a quarter of the bill is paid. The host pays
double its share.

With the International Organizations rule on, the four wonders in the table can
only be built this way. The canals can still be built through their own
decisions.

### Shared intelligence

Members pool what their agencies know. It replaces the Intelligence Sharing
Pact, takes as many members as you like, and is open to any country with a
Ministry of Intelligence and Security. It needs the Covert Warfare rule.

- **What you have.** Up to 12 intelligence capacity and a ministry up to 20%
  stronger and 20% costlier at the usual rules, by the other members'
  intelligence capacity. One fellow member as good as the world's best gives
  half of it.
- **Networks.** A member's [network](11-influence.md#agent-networks) in a country
  outside serves every member, at half its strength.
- **Watch.** An outsider caught running an operation in one member faces 4 more
  points of detection in all of them for two years. The members can also vote to
  act against a country, which puts it on watch for five.
- **The weak link.** A hostile network in one member works against all the
  others at half its strength. Each month the members may find the strongest one,
  if it has at least 50 strength: a chance of 10% to 15%. It loses 50, and the
  page names the member it was in for two years. The AI then votes more readily
  to expel that member.
- **How much you share.** Share half and you have half of the gain, and a
  network in another member harms you half as much.
- **The yearly shield** works as [the pact's
  does](#the-intelligence-sharing-pacts-defense-shield), between members that
  share everything.

You can spy on a fellow member, but if you are caught you lose your seat.

### Space agencies

Members of a space agency run one [Space Program](16-space.md#the-space-program-building)
together, as far as Mars. You need to be a recognized country, and you can sit in
only one.

- **The host** has the building and flies the missions: it picks the approach and
  the funding, and setbacks are its own. The founder hosts first. If it leaves
  or falls, the member with the largest economy that has Guided Missiles takes
  over with the same progress, and the members can vote to move the program.
- **The bill** for Launch Capacity is the real one, split by the size of your
  economies, and so is the innovation the missions take. The host pays the
  staff. You can pay nothing, your share or double. The others then cover what
  is missing, up to twice their usual share, and the host pays any rest.
- **The missions.** Pick at the founding, or change by vote: a vote before each
  costlier mission, or always the most advanced one the host can fly. Fewer
  countries join under the second.
- **What you get** follows what you paid: a part of the program's prestige,
  innovation and innovation cap, and of each milestone's reward. Research speed
  comes in full if you paid your share. Pay at least half your share toward a
  milestone and it counts as yours. A world first is won once, and shared.
- **Your own program** closes when you join, and where it was further along the
  agency takes over its progress. Once you have been to Mars you can run your
  own again beside the agency's, for the colonies, but then you have no part of
  what the agency's running program gives.

If you leave, you keep the milestones you have and nothing of the running
program. A host that leaves keeps the building and the part of each unfinished
milestone it paid for. Attack a fellow member and you lose your seat.

### Monetary funds

Members pay [dues](#chair-and-dues) into one fund, which lends to a member that is deep in
debt. The more you have paid in, the more votes you have.

- **Asking.** After a year as a member you can ask for a rescue if you are in
  default or owe 75% of your credit limit. You get 1% of your GDP at once. The
  members then vote on six more parts, half a year apart. From the third on, a
  part comes only if you borrowed in no more than three of the last six months.
  Miss one and it waits half a year; miss a second and the program ends.
- **The terms.** You accept two of your choice, or three within ten years of
  another rescue: lower government pay, no subsidies, half the welfare, lower
  military pay, selling state firms, foreign officials in your customs house, or
  investment rights for the three largest contributors. One has to be among the
  first five. They end with the program, except investment rights, which last
  until you have repaid.
- **Repaying** takes ten years at 3% interest, and waits while you are in
  default. If you break off the program or fail it, you pay 3 percentage points
  more interest for five years.
- **Lending.** What you have paid in earns the interest and bears the losses. If
  you leave, you get your part of the cash, but not of what is still on loan.
  The largest contributor has 3% more prestige.

### The Catholic Church

The Catholic Church is an organization of its own kind, there from the start of
the game. Every country whose state religion is Catholic sits in it, and its
vote weighs as much as the Catholics who live there. It costs no influence, and
nobody applies, leaves or is expelled.

What matters is your Standing with Rome, from 0 to 100, on the Church's page. A
country of another faith has one too if a tenth of its people are Catholic.
Above 50 it gives a Catholic country legitimacy and Devout approval, below 50
it takes them away, up to 5 and 3 at the ends. It also calms Catholic and
monarchist movements, or stirs them up. Standing moves by a point a month:

| Raises it | Lowers it |
|---|---|
| In a Catholic country, State Religion and Religious Schools, 10 each; in any other, Freedom of Conscience, 5 | Total Separation in a Catholic country 15; State Atheism 40; another faith's State Religion 10 |
| Being the pope's own country, a Catholic theocracy that holds Lazio, 20 | Holding Lazio without being the pope's country or having a concordat, 20 |
| Good relations with that country, up to 10 | Poor relations with it, up to 10 |
| Supporting the missions, for 0.1% of GDP a year, 10 | Attacking a Catholic country, 15, fading over five years |
| A concordat, 10, and never below 50 | Being condemned by the Church, 20 |

A concordat takes 50 authority and your promise to keep State Religion or
Religious Schools. It also settles Rome if you took it, so a united Italy will
want one. Ending it within ten years costs 15 Standing, and giving up both laws
20.

The members can condemn a country that attacked a Catholic one in the last two
years, even one of their own. For five years it has less prestige, and lost
battles cost it 20% more war support.

#### The pope and his cardinals

The Church's page also shows the pope and up to twenty cardinals, a flag for
each one's country. While the pope's own country holds Rome, he is its ruler.

**Tempers.** Every pope and cardinal has a temper, and the pope's adds to or
takes from every country's Standing:

| Temper | Earns | Costs |
|---|---|---|
| Conservative | Monarchy and a Catholic state religion, 5 each | Council Republic, 10 |
| Reformer | Relief for the poor or old, and laws that protect workers, 5 each | Slavery, 10 |
| Diplomat | A concordat and being at peace, 5 each | Having attacked a Catholic country, 5 |

About one cardinal in six has a rare temper, some only once the age knows them:
Ultramontane, Liberal Catholic, Scholar, Missionary, Mystic, Christian Democrat,
Liberationist or Steward of Creation. Hover over the pope's line to read what he
asks.

**Cardinals** serve for life. The pope names the new ones, half of them of his
own temper. More of them come from countries with many Catholics and a high
Standing. If the pope rules your country, you pick from three.

**The conclave.** When a pope dies three candidates stand, and the cardinals vote
once a week until one has two thirds. Back a candidate and most of your own
cardinals follow you; you can tell them once a month. For 100 Soft Power a month
you can court the others. Most
conclaves end within a month or two. Until then the Church condemns nobody.

About one conclave in thirteen locks. Whoever holds Rome may then shut the doors
and, later, take off the roof, which hurries the vote and costs Standing.
Countries with cardinals may ask for somebody new, press their own candidate or
smuggle in a message. From the fifth month Catholics grow restless, and by the
sixth the cardinals settle on somebody neither side wanted.

If your country loses Rome or stops being a theocracy, the pope stays pope but
no longer rules you.

#### Questions of the age

Now and then a pope calls a council to settle one question, yes or no. The
cardinals argue for a year and vote, and the answer holds in every Catholic
country until a later pope's council gives another. It changes which laws the
Devout want, what Rome holds against you, and a few interest groups' approval.

| Question | Comes up with | Yes | No |
|---|---|---|---|
| Is slavery a sin? | A Catholic country with slavery | The Devout want it banned; keeping it costs 15 Standing | The Devout accept Legacy Slavery |
| Can a state be separate from the Church? | Nationalism | Total Separation stops costing Standing; a concordat takes 10 authority, earns 5 Standing and allows any law but State Atheism | Freedom of Conscience costs 5 Standing, Total Separation 10 more; the Devout grow stronger |
| Do workers have rights the Church defends? | Socialism | The Devout back unions and relief, and draw people from the Trade Unions; No Workers' Rights costs 10 Standing | The Devout oppose both, and the Trade Unions draw people from them |
| May a couple plan its family? | Contraceptive Pill | Births fall about 5%; the Intelligentsia are pleased | Births rise about 5%; family planning laws cost 10 Standing |
| Can a nuclear war be just? | Nuclear Weapons | The [nuclear taboo](14-nuclear.md#what-moves-the-nuclear-taboo) weakens a little | The taboo strengthens; Compellence or Warfighting costs an armed country 10 Standing |
| May we remake the human body? | Human Augmentation | The Devout stop fighting augmentation | The Devout want Human Purity; augmentation beyond healing costs 10 Standing |

Cardinals of an old temper tend to say no and those of a new one yes, except
about nuclear war. Your laws sway your own cardinals. Argue for an answer on the
Church's page, once a month at most, and most of them follow you; 100 Soft Power a month wins over
some of the others. If the pope rules your country, you decide when to call a
council and on what, at most once in about nine years, and the first time
he changes his answer some of the rest follow him.

## Formable countries

The mod adds thirty formable countries. Thirteen form the ordinary way, and are
under [historical formables](#historical-formables). The other seventeen form
through the base game's leadership and unification plays, with up to three
candidates. All of those but the Balkan Federation need Decolonization, and a
candidate needs major power rank and, except for United Earth, a capital in the
region.

The regional unions also need a world that pushes them together:

- A top-three great power lies outside the region.
- Every major power and independent minor power of the region is your subject,
  has been in a power bloc with you for ten years, or is beside you in a trade
  or consultation [organization](#international-organizations) at least ten
  years old with Shared Authority at 50 Each. An alliance or a defensive pact
  isn't enough. This holds for unification plays too.
- You have no rivalry or war with any of them.

An AI country also waits until a great power from outside the region has more
prestige than it does. All those powers, its own subjects aside, must also be in
one power bloc with at least 75% cohesion or in one such organization, not some
in each.

| Country | States needed | Also needs |
|---|---|---|
| African Union | 50% | Pan-nationalism |
| East African Federation | 65% | |
| European Union | 50% | Pan-nationalism |
| Intermarium | 65% | |
| North American Union | 80%: more than the United States, Mexico and Central America hold together | |
| South American Union | 50% | |
| Southeast Asian Union | 65% | |
| Latin Union | 60% of the French, Iberian and Italian homelands in Europe | |
| West African Federation | 65% | |
| East Asian Union | 80% of China, Korea and Japan | |
| Atlantic Union | 70% of the United States, Canada and western Europe's Atlantic countries | |
| Dar-Al-Islam | 50% | Pan-nationalism; a Sunni, Shiite or Ibadi state religion, without Total Separation or State Atheism |
| United Earth | 75% | Quantum Communications and Space Colonization; the United Nations at the Supranational tier (with the United Nations game rule off, no great power outside your bloc instead); you lead a bloc holding every great power but at most one, which must be aligned with you; no rivalry or war with any great power |
| India | 65% of its core | |
| Indonesia | 65% of its core | |
| China | 65% | |
| Balkan Federation | 75% | Pan-nationalism instead of Decolonization; candidates need only minor power rank, and none of the unions' world conditions apply. Turkish isn't one of its cultures |

India, Indonesia and China are nations the base game can already form, but
there one country forms each by holding enough of its states. From
Decolonization on, the mod's versions are major formations like the unions:
major powers with a capital in the region can be candidates and compete
through leadership and unification plays. They need none of the unions' world
conditions, so in a world of former colonies these three come together far more
often. Once Decolonization is researched, the base game's India and Indonesia
formations leave the list and these replace them. While a base-game India or
Indonesia exists, the new one can't be unified.

### Historical formables

These form like the base game's smaller formations: one country of the right
culture, with its capital in the region and a lower tier than the new country's,
holds enough of the states itself or through subjects. Subjects count except
tributaries and protectorates.

| Country | Cultures | States needed | Also needs |
|---|---|---|---|
| Roman Empire | North or South Italian, Greek | 31 of 38 around the Mediterranean | Pan-nationalism; independence; Rome and Constantinople |
| Frankish Empire | French, Flemish, Walloon | 28 of 35 from the Pyrenees to the Elbe | Pan-nationalism |
| Persian Empire | Persian | 22 of 27 in Iran, Mesopotamia, the Caucasus and Afghanistan | Nationalism |
| Durrani Empire | Pashtun, Tajik | All 13 from Khorasan to Kashmir | Nationalism; not Pakistan |
| Turan | Turkic peoples from Turkish to Uighur | 21 of 29 from Thrace to the Tian Shan | Pan-nationalism |
| Suvarnabhumi | Thai, Burmese, Khmer, Vietnamese, Lao, Shan, Mon | 12 of 15 in mainland Southeast Asia | Nationalism |
| Greater Korea | Korean | Korea and all four Manchurian states | Pan-nationalism |
| Himalayan Federation | Nepali, Tibetan | All 5: the Himalayas, Tibet and Kashmir | Nationalism |
| Greater Armenia | Armenian | All 7 from Yerevan to Adana | Nationalism |
| Celtic Union | Irish, Scottish, Gaelic, Welsh, Breton | All 8 in Ireland, Scotland, Wales and Brittany | Nationalism; not Britain, England or France |
| Fulani Empire | Fulbe, Hausa | 12 of 13 across the Sahel | Nationalism |
| Kongo Empire | Bakongo | All 4 Kongo homelands | Nationalism |
| Azania | Zulu, Xhosa, Sotho, Tswana, Nguni | All 6 in South Africa | Nationalism; not South Africa |

The Roman and Frankish Empires don't appear while the base game's Formable
Nations rule is set to Historically Plausible.

### Government-flavored country names

Each formable renames itself with its government. The African Union becomes the
Pan-African Socialist Federation under communism, the African Imperium under
fascism, the African Empire as a monarchy, and a theocracy or technate
otherwise.

Some names follow the ruler's culture or the country that formed it: the Empire
of the Great Qing for a China with a Manchu monarch, the Ottoman or Safavid
Caliphate, or Pax Americana for a United Earth formed by the United States. A
United Earth with a colony beyond the Moon becomes the Solar Federation, or a
Solar Empire under a monarchy or fascism.

A Caliphate that is no longer officially Islamic, under Total Separation, State
Atheism or another state religion, takes a secular name: the Ottoman
Commonwealth, the Sublime Union or the Crescent Federation. A religious power
bloc founded as Dar al-Islam can be renamed the same way by its leader through
the Secularize the Bloc's Name decision.

Byzantium takes Roman names, and its rulers Byzantine titles: the Empire of the
Romans under a Basileus, the Politeia of the Romans as a republic, the
Patriarchate of New Rome under the Ecumenical Patriarch. A monarchy that loses
Constantinople and rules from the lands of a 1204 successor state can take its
name, such as the Empire of Nicaea or Trebizond, and an independent one holding
both Constantinople and Rome becomes the Roman Empire.

For the base game's Country Names on Map rule, which labels countries by their
formal names, India is the Union of India, Indonesia the State of Indonesia,
China the State of China, Intermarium the Intermarium Federation and
Dar-Al-Islam the Union of Dar-Al-Islam; the other unions keep their names.

### India, Indonesia and Operation Polo <!-- style: allow title-case-heading -->

Forming India claims the Pakistani, Bangladeshi, Himalayan and Ceylonese
periphery; forming Indonesia claims Malaya, northern Borneo and eastern New
Guinea. A Muslim-ruled state inside India's core isn't swept up in unification.
While such a holdout stays independent and an insignificant power, with its
capital in one of India's core states, "The Holdout" can fire and lets India
annex it by police action (20 infamy), pressure it into accession as a major
power or greater (8 infamy), or leave it be. Muslim neighbors outside the core,
such as Persia or Afghanistan, never get it.

<!-- screenshot: the formation panel showing the European Union with its requirements tooltip -->

## Releasable city-states

The mod adds 22 city-states you can release, from New York and Singapore to
Constantinople, Lagos and Guayaquil. Each is a port city carved out of a larger
state. They work like the base game's free cities, such as Hamburg and Danzig:
releasing one hands over only the city's own province (New York also takes Long
Island), so the state splits and you keep the rest of the region as a smaller
state. Whoever holds the city releases it from the Releasable Countries list on
the Diplomacy panel, and another country can demand it in a diplomatic play with
a Liberate Country war goal. The AI never releases one on its own.

Most of these cities sit on one of their state's hub provinces. A split state
shares the region's arable land and resources out by province, with hub
provinces counting for more, so a city-state takes a larger share than its one
province suggests.

Some start in a colonial power's hands: Britain holds Singapore, Portugal holds
Macau and Goa, and France holds Pondicherry, each as a small holding of its own,
so they can be released from the first day. Hong Kong is the province a treaty
port in Eastern Guangdong takes, so a power that wins it as a treaty port can
later release it. Constantinople holds the European end of the Bosphorus strait.
San Francisco appears only while the Releasable Nations game rule is set to All,
the default, as with the base game's less plausible releasables.

The full list, with the state each city-state comes from and who holds it at the
start, is in the [appendix](20-appendix-reference-lists.md#city-state-list).

## Country ranks and other diplomatic actions

The mod doesn't change rank thresholds. Great powers gain +25% cultural pull,
two covert operation slots and +10 intelligence capacity; major powers +10%, one
slot and +5. Each rank also sets part of your credit standing, and so what you
pay to borrow (see [What your government pays to
borrow](04-banking.md#what-your-government-pays-to-borrow)).

Colonial Culture Change lets an overlord with three times a colonial subject's
prestige replace the subject's primary cultures and religion with its own, at
+20 liberty desire. Administer Seabed Claims lets an overlord take its
subject's unused seabed claims while it stands (see [Leasing seabed
claims](02-timeline.md#leasing-seabed-claims)). Covert operations are in [Cultural hegemony and covert
warfare](11-influence.md), nuclear warnings and strikes in [Nuclear
weapons](14-nuclear.md), and UN lobbying in [The United
Nations](10-united-nations.md).

A country's panel and its right-click menu list the mod's actions in groups of
their own: Covert Operations, Soft Power, Nuclear and Strategic, and United
Nations. The rest stay under Diplomatic Actions, and a group with nothing to
offer against that country isn't shown.
