# Colonial empires and decolonization

Once the Decolonization technology is researched, holding colonies stops being
free. A country with overseas colonies or colonial subjects gets the Colonial
Empire journal entry, whose Colonial Stability bar drifts downward unless your
prestige, laws and programs hold it up. You can spend money, authority and
bureaucracy to slow the drift, integrate colonies into the nation, or let them
go on your own terms before they break away. The Decolonization game rule
controls the system; with it off, the journal entry and its events never appear,
and tiny countries never [collapse](#colonial-collapse-of-tiny-countries).

Decolonization also ends your claims on decentralized nations. Within a month of
researching it, you lose every claim you hold on a state of a decentralized
nation, and a Colonial Claims Renounced notice tells you so. Stake Colonial
Claim is no longer open to you, and a claim that reaches you some other way is
dropped within the month. AI countries lose their claims and stop staking them
too. Claims on other countries' states, such as the ones a conquest leaves you
with or the ones behind
[reunification](09-diplomacy.md#irredentism-and-reunification), stay.

Colonizing itself works as in the base game, half again as fast: the colonial
growth your population generates, its floor and cap, and the most one colony
can grow in a day are all 1.5 times the base game's. AI colonial powers fund
Colonial Affairs while a colony is growing, and let it go once they have
Decolonization and none left to grow.

## The Colonial Empire journal entry

Decolonization is a society technology in era 6, the first of the mod's eras.
After you research it, the Colonial Empire entry activates as soon as you hold
either of these:

- An overseas colony: a state that is not a homeland of your cultures and has
  at least 100,000 people, which is separated from your capital, has a distinct
  people and is held down.
- A colonial subject: a Colony or Chartered Company subject, or a Protectorate
  separated from your capital in the same way, none of whose primary cultures
  shares a heritage trait with yours.

A state has a distinct people when a culture that shares no heritage trait with
any of your primary cultures is more than a tenth of it. It is held down when
it is unincorporated, when that people's average acceptance there is below 60,
or when its average standard of living is below 80% of your national average. A
state where more than half the people are of your primary cultures is settled
land, not a colony.

A state is separated when it isn't joined to your capital over land through
your own states. The states of your direct subjects count as your own here, and
so, if you are a subject, do your overlord's and its other direct subjects'. A
strait joins two states only when both are homelands of your primary cultures.
Two kinds of state can count as joined, and how far they reach depends on how
close the state's people are to yours:

| The state's people | An island counts | States of another country in the way |
|---|---|---|
| Share no heritage group and no language group with yours | If it lies in your capital's strategic region | None |
| Share a heritage group or a language group | From any region | One |
| Share a heritage or a language | From any region, also past another such island | Two |

An island here is a state with no land border that shares a Sea Node with your
joined land. A state counts as close as the least close people that make up
more than a tenth of it, leaving out newcomers where people at home there do.

So Italy keeps Corsica and the Balearics, and France keeps Corsica, whose
people speak a Romance language, as the French do. Arabia keeps Morocco when
one Algerian state is in other hands, since Berbers and Arabs share a heritage
group, but France's Algeria stays apart.

The entry waits while you fight a civil war of your own, which can cut a state
off from your capital for a while; a war with another country doesn't hold it
back.

This is the test the United Nations used in 1960. France's Algeria and its
Tunisian and Moroccan protectorates, Japan's Korea and Taiwan, and Italy's Libya
are colonies, across the sea from their capitals. Land empires are not: Russia's
Central Asia and China's Tibet are joined to their capitals by land, and leave,
if they leave, by the base game's secessions. Heritage traits are narrow, so a
people you share one with doesn't make a state a colony: Ireland under Britain,
Iceland under Denmark, Ryukyu under Japan, or a country's own islands.

The country with the most prestige in the world can usually hold on. One with
less than half its prestige loses stability for that alone, and a weak power
almost always loses its empire in the end. Two era 9 technologies, Knowledge
Economy and Globalization, add −0.75 and −1.5 a month to the drift, so holding
on gets harder as the game goes on. Six other era 9 technologies make the
colonial programs stronger, so an empire that pays for all three at level 3 can
still hold on (see [The three colonial
programs](#the-three-colonial-programs)).

### The Colonial Empire panels

The journal entry opens with an overview, and the sections below it hold the
detail. While the entry runs it has no status line, because the overview shows
where you stand. An entry that isn't running says why: the empire is secured,
it collapsed less than ten years ago, or you hold no colony or colonial subject.

The same panels appear on the Colonial Empire tab of the Timeline Extended
window, which the button under the sidebar's Map List opens, and a change made
in one shows in the other. It ends with an Open Journal Entry button. The tab
opens once you have researched Decolonization, whether or not the journal entry
runs. Without the entry it shows only Our Stance on Colonialism and The
Colonial Powers, under a line saying why the entry isn't running; hover that
line for what would start it. So the tab stays open after your empire is
secured, collapses or lets its last colony go.

National Info shows another country's Colonial Empire tab with its holdings,
stability, programs, pressure, stance and history, and no buttons. International
Pressure lists the great powers that condemn or support that country, as on
your own tab. It counts that country's territories and colonial subjects but
doesn't list them one by one, because the mod builds those lists only for the
country you play. The Colonial Powers rows are the same as on your own tab,
without their hover.

![The Colonial Empire overview: the Stability bar with a red stretch for the year ahead, and Colonial Holdings listing the territories, each with its Release button.](images/colonial_empire_overview.png)

The overview starts with the Stability bar. Its solid part and a lighter
stretch show today's value and where the bar will be in 12 months at this
month's rate. The stretch is green while stability rises and red while it
falls, so red is what the next year would cost you. A thin cream line marks
where the next band begins; hover it for how many months away that is. Beside
the bar are the value and this month's change, such as "62% (+0.42/mo)", and an
arrow for its direction. Hover the bar for every term behind the change, and
the value for the projection. Four boxes sit under it:

| Box | Shows |
|---|---|
| Band | Your [band](#colonial-stability-bands) as an icon and a name, and where the next one begins, such as "Stable at 65". Hover it for the band's modifier. |
| Great Powers | Isolated or Consensus while one of [the two escalations](#great-power-stances-on-colonialism) applies, otherwise No escalation, and what the great powers do to your stability a month. Hover it for how many condemn and support you. |
| Holdings | Your colonies and colonial subjects, what keeps the entry running. Hover it for what each one is. |
| Programs | How many of the three programs run, their icons lit while they do, and what they add a month. Hover it for each one's level. |

In the Solidified band, two more bars count toward winning: "Months at 100"
against 60 and, for a great power, "Months Solidified" against 36, the
requirement of the Imperial Federation Act and the Civilizing Mission Compact.
Last comes a pie of great-power prestige, yours included: the condemning powers'
share in red, the supporters' share in green, the rest in gray. Only the
condemning share counts toward the two escalations; hover each line of the
legend for what its share does.

Every section starts open:

| Section | Starts | Shows |
|---|---|---|
| Colonial Holdings | Open | Your wars of independence, your territories and your colonial subjects, with buttons beside each, then Planned Full Decolonization (see below). |
| Why Stability Is Moving | Open | A bar for each term that moves the bar: red to the left of the center line for a drain, green to the right for a gain, each on its own scale. Then Monthly limit and Projected change. Hover a row for what it holds and its bar's scale. Below them, Acceptance by State lists the states behind the Colonial Acceptance row. |
| International Pressure | Open | Every great power that condemns or supports you, with its share of great-power prestige and what it does to your stability a month (hover a row for its prestige), then any escalation in force. |
| Colonial Programs | Open | The three programs, each with its level out of 3, what it adds a month, and a minus and a plus button to lower or raise it. Hover a row for its costs. |
| Our Stance on Colonialism | Open | Your [stance](#great-power-stances-on-colonialism), whether it is in force, your share of great-power prestige, when it can next change, and the Condemn, Stay Neutral and Support buttons. |
| The Colonial Powers | Open | The eight countries with the most people in their colonies and colonial subjects, yours among them if you are one: their people, their status and their stability (see below). |
| History | Open | Charts of Colonial Stability and the Monthly Stability Change. |

The "?" at the right of the tab's header, and at the top of the journal entry,
opens the Help page, How the Colonial Empire Works, which explains the system.

Colonial Holdings shows what keeps the entry running and what you can let go.
Its Territories list holds every territory you could
[release](#releasing-colonies), one row each, largest GDP first. A release
takes the neighboring states where the same people are at home, so those states
share one row: "Henan +1" is Henan and one more state that would leave with it.

Each row gives the share of its people of your primary cultures (Ours), its
standard of living (SoL) and its GDP, across all its states; hover the name for
the states, the people who would form the new country and the row's weight on
stability.

The colony icon at the start of the row is lit when a state in it counts as a
colony, which keeps the entry running and weighs on the bar through Imperial
Overreach and Colonial Acceptance, and dim when none does.

A red figure is the test that makes one a colony: a red Ours share means a
people sharing no heritage with yours is more than a tenth of a state and
accepted below 60, and a red SoL means a state's standard of living is below
80% of your national average while some of its people are of other cultures. An
unincorporated state counts too; hover the icon for how many of the row's
states are. Hover a figure for its threshold. A row with a dim icon can still
be released, with the Release button at the end of the row.

While you fight a [war of independence](#wars-of-independence), a Wars of
Independence list sits above the territories: the country fighting you, the
months the war has run (red while your war support in it is 25 or below), the
great powers arming it, and an Open Talks button.

The Colonial Subjects list shows your colonial subjects the same way: the flag,
the name, the kind of subject (hover it for why it counts as colonial), its
liberty desire and its GDP, then a Release and a Dominion button (see [Freeing
colonial subjects](#freeing-colonial-subjects)). Under The Whole Empire is
Planned Full Decolonization. Both lists update monthly, and at once after a
release.

### Colonial stability bands

The Colonial Stability bar runs from 0 to 100 and starts at 50. Once a month it
moves by the sum of everything acting on it, but never by more than 1 up or
down, so crossing the whole bar takes over eight years. Where the bar sits puts
you in one of five bands. Each band applies a modifier to the journal
entry, which follows the bar into a new band within a few days, and the lower
three also raise your colonial subjects' liberty desire.

| Band | Bar | While in this band |
|---|---|---|
| Solidified | 90 and above | +15% prestige, +15 acceptance for pops living outside their homeland, more loyalists from movements |
| Stable | 65–90 | +75 prestige, +5 acceptance for pops outside their homeland, more loyalists from movements |
| Strained | 40–65 | −25 prestige, a little bureaucracy lost; colonial subjects gain liberty desire |
| Crumbling | 20–40 | −50 prestige, −3% bureaucracy; subjects gain more liberty desire; civil rights movements radicalize |
| Collapsing | below 20 | −100 prestige, −6% bureaucracy, more radicals from movements; subjects gain severe liberty desire; civil rights movements radicalize further |

### What moves colonial stability

Why Stability Is Moving shows the projected change for the month and where it
comes from, in the rows below. Hover the bar itself for every term with its
current value. While the bar is below 30 and the projected change is below
zero, a red Colonial Stability Falling alert shows at the top of the screen.

| Row | What it contains |
|---|---|
| Laws and events | Your Colonization, Minority Rights, Citizenship, Distribution of Power, State Power, Free Speech and Internal Security laws; Knowledge Economy and Globalization; event modifiers such as Positive Colonial Development (+1 a month) and Colonial Crisis (−1 a month) while they last. |
| Interest Groups | Powerful Landowners +0.3 and Armed Forces +0.2; powerful Intelligentsia −0.4 and Trade Unions −0.3. |
| Prestige | Your prestige against that of the country with the most: +2 a month if that is you, nothing at half of it, −2 with next to none, and in proportion between. |
| Programs | Whatever your running colonial programs are worth. |
| War and Turmoil | −0.5 while at war, a further −0.5 for each war of independence (−0.25 once its accords are signed), −1 during a revolution, and a penalty that grows with national turmoil. |
| Overlord support | Up to +0.5 from your overlord's Support Colonial Empire, and −0.2 for each subject's empire you support (see [Freeing colonial subjects](#freeing-colonial-subjects)). |
| Private actors | Under the Private Actors rule: National organizations whose people's homeland takes in one of your colonies drain it by stage (Militant 0.1, Underground 0.2, Armed 0.4 a month at full strength, half that when weak), at most 1 together; organizations whose cause backs the empire and firms based in a colony add to it, by strength and Market Power, at most 0.5 together. Each one's page shows its part (see [The National organization](07-social-movements.md#the-national-organization)). |
| World campaigns | Countries that spend Soft Power on a World Campaign against colonialism drain every empire alike, and those that defend it add to it, at most 0.75 a month either way (see [Soft Power](11-influence.md#soft-power)). |
| Imperial Overreach | A penalty once more people live in your colonies than at home: −0.75 at twice as many, −1 at three times, never more than −1.5. Colonial subjects count for less: a quarter of the people in a subject colony, or in an overseas puppet or vassal, a tenth in a protectorate or chartered company, none in a dominion. A colony counts as home once it is incorporated, accepted and about as well off as the rest. This is where an empire's size counts. |
| Great Power pressure | Condemnation and support from great powers (see below). |
| Colonial Acceptance | An average over everyone in your overseas states, so a big one counts for more and the number of them doesn't matter. Up to −2 for the colonies' people accepted below 40, by how far below: −2 if everyone were at 0, −1 at 20. Up to +1 for the people of states where everyone is accepted above 60, by how far above: +1 if all were at 80 or more. |
| Monthly limit | What the ±1 cap removed, if anything. The row reads Held steady while the bar would fall but can't: when no territory is left to free, or, in the first years of the 1946 and 2026 starts, for an AI empire whose stability is under 20. |

Under the rows, Acceptance by State shows which states make up the Colonial
Acceptance row: how many lower stability and how many raise it, then a row for
each with its least accepted people, their acceptance and its effect a month.
The least accepted come first, and Show More lists those past the first eight.
A colony lowers stability by how far its people are accepted below 40; hover the
row for their number. An overseas state raises it once everyone there is
accepted above 60. States between the two, and those too small to matter, aren't
listed. Another well-accepted colony helps only if its people are better accepted
than the average of the rest.

Colonial Exploitation and Colonial Resettlement raise the bar; No Colonial
Affairs and Neocolonialism lower it. The harshest minority-rights laws drain it
heavily, even though they make a garrison far stronger. Being a nuclear power
helps a little; the UN's Decolonization Resolution ([UN conventions and
agencies](10-united-nations.md#un-conventions-and-agencies)) and foreign
destabilization ([The covert operations](11-influence.md#the-covert-operations))
hurt.

### Great power stances on colonialism

Each country can hold an anti-colonial stance, a pro-colonial stance, or none,
but only a great power's stance weighs on the colonial empires. The first time
you are a great power that has researched Decolonization while another country
holds an overseas colony, the event The Colonial Question asks you to declare
one. That includes a power with no colonies of its own and one whose own
Colonial Empire entry has ended. After that you change it from Our Stance on
Colonialism, on the Colonial Empire tab, which stays open once your own entry
ends:

| Stance | While you are a great power | Button |
|---|---|---|
| Condemns colonialism | Anti-Colonial Policy: +5% prestige, 150 influence. If you hold colonies yourself, −0.2 stability a month and weaker programs. | Condemn |
| Neutral | Nothing, and no cost. | Stay Neutral |
| Backs the colonial powers | Pro-Colonial Policy: +2% prestige, 150 influence. | Support |

A stance can change once every 24 months, whichever way it changes. Taking a
side needs 150 influence available, unless you already pay for the other side.
Condemning pleases the Intelligentsia and Trade Unions and angers the Landowners
and Industrialists; backing the colonial powers does the reverse and radicalizes
some professionals. Below great-power rank a stance lies dormant: it costs nothing
and moves no one until you are a great power again. Stay Neutral needs no rank,
so you can always drop a dormant stance. Our Stance on Colonialism also gives
your share of the prestige of all great powers, which is how much your
condemnation counts toward the escalations below; below great-power rank it is
None.

The AI is asked in The Colonial Question every three years instead. An AI power
with colonies or colonial subjects of its own never chooses to condemn
colonialism and leans toward backing the colonial powers; if it condemns
anyway, after a vote at the United Nations for instance, it drops the stance as
soon as the stance can change.

An AI power without colonies usually condemns, but less often if it is
regressive (Colonial Exploitation, Ancestral or Racialized Citizenship, legal
slavery, a Jingoist ruler or, rarely, a Colonialist interest group in
government), less often still if it allows slavery, and less often again if an
ally, defensive-pact or power bloc partner, subject or overlord holds colonies.
Racialized Citizenship and slavery are common starting laws: the USA, Brazil
and Belgium start on Racialized Citizenship, so they condemn less often until
they reform it.

An AI power is more likely to back the colonial powers when it holds colonies,
when a partner does, when it has Colonial Resettlement or Colonial
Exploitation, and when it is illiberal: an Autocracy, Oligarchy, Elder Council,
Technocracy or Single-Party State, or a country with Outlawed Dissent, though a
Council Republic never counts as illiberal. An illiberal AI power without
colonies supports about as often as it condemns once it also has Colonial
Exploitation or an ally that holds colonies.

An AI takes a side only with 150 influence and 100 more to spare, and drops its
stance when its influence runs negative.

When a Decolonization Resolution passes at the United Nations, every great
power that voted for it takes the anti-colonial stance automatically, and can't
change it for 24 months; one that voted against it is bound by the resolution
but takes no stance. An AI power with colonies or colonial subjects leans
against the resolution.

Each condemning great power costs you about 0.45 a month and each supporter
adds about 0.3, scaled by its prestige against yours: from a quarter as much,
for a power with a quarter of your prestige, up to double.

If the condemners together hold a third of the prestige of all great powers
plus you, you lose a further 0.75 a month; if they hold two thirds, another
1.5. Two condemning peers that together hold a third already cost about 1.65 a
month, so the rest of your terms must add more than +0.65 to keep the bar off
its fastest monthly fall. A dominant empire is hard to isolate; a small one
reaches both thresholds as soon as a few large powers turn on it.

The International Pressure section lists who condemns and who supports you,
each one's share of that prestige (the condemners' shares add up to the red
slice of the overview's pie), and what each one costs or gives you a month.

The Colonial Powers lists the eight countries with the most people in their
colonies and colonial subjects, largest first, read each month and again when
you change your stance. Each row gives the people of its colonies and
subjects, its status and its stability to the nearest 5 while its entry runs.
The status is Not begun before its Colonial Empire entry starts, its
[band](#colonial-stability-bands) while the entry runs, Secured once it has won,
and Collapsed for ten years after its colonial system falls apart. Hover a row
for what your stance does to its stability a month.

## Colonial programs and decolonization decisions

The Colonial Empire panels are where you act: three programs you run at a level
from 0 to 3, a button beside each territory and each colonial subject to let it
go, and Planned Full Decolonization to let them all go. Two decisions offer the
routes to a permanent empire.

### The three colonial programs

Each program runs at a level from 0 (off) to 3, set with the minus and plus
buttons on its row. Level 3 is the full program and each level is a third of
it: a third of its value to the bar every month, a third of its effects and a
third of its running cost. The bar values below are the base at level 3; your
laws and some technologies change them, and the row shows what the program adds
now; hover it for what one more level would add and for its costs.

| Program | Requirement | Bar, per month at level 3 | Costs and side effects at level 3 |
|---|---|---|---|
| Colonial Development Investment | none | about +0.5 | Colonial Development Spending, a weekly cost of 5% a year of your colonies' GDP for each level, counted as at least 1% of your own GDP. Each step up also costs a one-off half a year of one level's spending. Your lower and middle strata expect a higher standard of living. Industrialists and Petite Bourgeoisie disapprove when you start it. Unincorporated states attract more migrants. |
| Military Garrison | more than 100 authority for each step up | about +1.0 | 100 authority a level for as long as it runs, and 5 infamy when you start it. Infamy decays 20% slower. Small losses of bureaucracy and prestige from army projection, higher borrowing costs, and less political strength for every interest group that disapproves of Colonial Exploitation, judged by its stance now, so a new leader can change who pays. |
| Cultural Assimilation Program | none | about +0.7 | Each step up costs a one-off quarter of a year of one Investment level's spending. −15% bureaucracy and 100 authority while running. Assimilation and conversion speed up, but movements radicalize more, and colonial states lose some qualifications while it runs. |

Investment's cost follows the size of what you develop, not of your whole
economy. If your colonies produce a tenth of your GDP, each level costs about
0.5% of your GDP a year; a great power with a couple of small colonies pays
little. Raise a program only while the bar can still use it: the bar's change
is capped at 1 a month, and the bar stops at 100, so a level that pushes the
change past the cap, or adds to a full bar that is not falling, is paid for and
does nothing. The Monthly limit row in Why Stability Is Moving shows how much
of the change the cap is cutting off.

Laws pull the programs apart. Outlawed Dissent and the harshest minority-rights
laws strengthen the garrison, while Protected Speech and the Protection and
Affirmative Action minority-rights laws weaken it. Voting franchises strengthen
investment. Assimilatory, Ancestral and Cultural Citizenship and the Cultural
Assimilation minority-rights law strengthen assimilation, and Universal
Citizenship weakens it. The program you run longest also decides how the empire
ends (see [How a colonial empire ends](#how-a-colonial-empire-ends)); a month at
a lower level counts as a third of a month for each level.

Under the Private Actors rule the programs are also your standing policy
toward the actors with a stake in the colonies, at a third of the effect for
each level:

| Program | The actors' side, per level as a third of it |
|---|---|
| Development Investment | Firms based in a colony support it (+2). An independence organization's Grievance fades faster, about 1.7% more a year for each level. |
| Military Garrison | Colonial firms support it (+1) while an independence organization is Underground or Armed and oppose it (−1) otherwise. Independence organizations resent it (−1), and each level adds 5 to an independence organization's chance of Exposure. |
| Cultural Assimilation | Independence organizations oppose it (−2), so it slowly adds to their Grievance. Firms don't care. |

Firms based in a colony also take sides on the Colonization laws, as other
firms do on economic laws: for Colonial Exploitation (+2), Colonial
Resettlement and Neocolonialism (+1), and against No Colonial Affairs (−1).
They can petition and spend campaign money for them.

When you let a colony go peacefully (a release, a Round Table or a war that
never began, but not a war of independence you lose), each of your firms keeps
its property there: a headquarters, seat, foundation or company town in a state
the new country takes becomes a concession abroad at strength 30, one a state.
Under Neocolonialism the new country also grants you investment rights and
trade privileges for 25 years, so the concessions stand on that treaty.
Otherwise they wear down unless you hold another legal basis there (see
[Concessions abroad](03-economy.md#concessions-abroad)).

Each program's tooltip names who is for and against it, and the actor's page
shows its side on its Policies line (see [Favor](03-economy.md#favor)).

Six era 9 technologies each make one program worth +0.25 a month more at level
3: Globalization and Digital Telecommunications strengthen investment,
Terrorism and Antiterrorism and Automated Surveillance the garrison, and
Digital Education and Digital Entertainment assimilation.

With all three programs at level 3 that is +1.5 a month, against the −2.25 that
Knowledge Economy and Globalization take. So late in the game a great power
with a colony or two and little condemnation can still hold them if it pays for
every program, and an empire that doesn't pay can't. The laws that weaken the
garrison and assimilation still do: under Protected Speech, the Protection or
Affirmative Action minority-rights law and Universal Citizenship, the two are
worth only about +0.4 and +0.2 a month at level 3, even with all four of their
technologies.

### Releasing colonies

Every territory in Colonial Holdings has a Release button. It opens a popup
about that territory alone, which names the people who would form the new
country and how many of your states go with it.

The new country is formed by the most numerous culture whose homeland the
territory is or, if none of them lives there, by its most numerous culture that
isn't one of yours, and it leaves with every connected state of yours that is a
homeland of that culture. Choose how it goes, or reconsider. Reconsider
releases nothing, and it is what the popup does if you leave it unanswered.

A territory can be released if it isn't a homeland of your cultures, has at
least 100,000 people, is separated from your capital, has a distinct people and
isn't settled land (more than half its people of your primary cultures); it
doesn't have to be held down. A land of your own heritage, such as an Australia
you rule directly, leaves by the base game's release or as a dominion instead.
Hover Release to see whether a Round Table is open to it.

| Choice | Needs | What you get |
|---|---|---|
| Grant it independence | nothing | +1 stability a month for 8 months; the new country starts slightly less friendly. |
| Round Table Conference | none of the territory's people severely unaccepted, and more than 200 authority; grayed with the reason otherwise | +1 stability a month for 12 months; Intelligentsia approve, Landowners disapprove; the new country starts friendlier. |
| Home rule | you are no one's subject | The territory becomes a country under your protection, a protectorate: it counts as a colonial subject, so the entry runs on and the subject feels its pressure. +1 stability a month for 4 months; relations start 20 higher; your own people there stay. |
| Planned Full Decolonization, under The Whole Empire | not already under way | Every territory goes, one every three months, the least loyal first, after a popup that lists them; a territory that has left your hands or can no longer be released by its turn is passed over. The new countries start resentful. |

<!-- screenshot: the popup for one territory, with Grant it independence, the Round Table Conference grayed with its reason, and Reconsider -->

One of these popups can wait for an answer at a time; until you answer it, the
other buttons are grayed. A release also grants Peaceful Decolonization, a
decaying +15% prestige, +50 influence and −200 authority for five years (ten
after Planned Full Decolonization). A territory or subject you free while it
lasts doesn't add a second one.

Each new country also shakes every other empire: all other countries running
the Colonial Empire entry take a year of Colonial Crisis, −1 stability a month.
An empire carries one such year at a time: new countries formed before it runs
out add nothing to it. A new country formed from one of your own subjects gives
you no such year, and neither does a territory given home rule anywhere, since it
stays in its empire.

Your own people living in a territory don't all stay when it goes. A quarter of
them come home to your capital, half after a war of independence you lose, and
half of those who arrive come as radicals. A month later the new country
decides what becomes of the rest, if 10,000 or more stayed: it can guarantee
their place (relations with you rise by 20), push about half of them out
(relations fall by 25) or let each family choose, which sends about one in five
more home. Those it pushes out arrive as radicals too. Under home rule they
all stay.

### Freeing colonial subjects

Every colonial subject in Colonial Holdings has a Release and a Dominion button.
Each opens a popup about that subject first, with Reconsider as its default. Both
need it to be your own subject, not one of your subjects' subjects, and not your
enemy in a diplomatic play.

| Button | Needs | What happens |
|---|---|---|
| Release | nothing more | The subject becomes independent, a former colony of yours. Relations rise by 30, the Landowners strongly disapprove, and you gain +1 stability a month for 8 months and ten years of Peaceful Decolonization (+15% prestige, +50 influence and 200 authority used, all fading). Only one Peaceful Decolonization is held at a time, and each release renews it. With the Neocolonialism law you can instead free it on your terms: it takes Neocolonial Dependency, you take Neocolonial Economic Concessions, and relations fall by 10. Only one Concessions is held at a time too, and each release on your terms renews it. |
| Dominion | a Colony that can become a dominion, and no change of its autonomy by you lately | It becomes a Dominion, as with the base game's Increase Autonomy: its liberty desire falls by 30 and you take a five-year truce with it. A dominion isn't a colonial subject, so it stops keeping the entry running and your band no longer raises its liberty desire. It still joins your wars, and it may start diplomatic plays of its own. |

A chartered company or a protectorate has no looser kind of subject to become,
so its way out is independence. Letting go of your last colony or colonial
subject ends the entry (see [How a colonial empire
ends](#how-a-colonial-empire-ends)).

#### Your subjects' own colonies

A subject with colonies of its own runs its own Colonial Empire entry. While
you are its overlord and the AI plays it, it lets no colony go without your
word. When it would release a territory, plan full decolonization or call a
Round Table, you get A Subject Asks Leave. Allow it, the default, and the
subject goes ahead and chooses for itself. Forbid it, and its liberty desire
rises by 10, easing over five years, its colonial stability falls 1 a month for
five months, and it does not ask again for two years. A second refusal starts
the five years again rather than adding another 10.

The subject takes no release in its own colonial events either.

When one of its colonies declares independence, Our Subject's Colony Declares
comes to you with the three choices of a declaration in your own colonies, made
for the subject; an unanswered popup lets the colony go. If you choose to
fight, the subject fights on until the war ends or stalls, and you hear how it
ended. A subject of an AI overlord, or one a person plays, decides for itself.

#### Supporting a subject's empire

As the overlord of a subject that runs its own Colonial Empire entry, you can
offer it Support Colonial Empire from its diplomatic actions, for 50 influence,
and the subject must accept. While the pact lasts, the subject's colonial
stability rises by up to 0.5 a month, reached over six months: a great power
gives the full 0.5, a major power three quarters of it and any other overlord
half. The subject's liberty desire also falls by 0.1 a week, from any overlord,
as under vanilla's Support Regime. You pay for it:

| Cost | For each empire you support |
|---|---|
| Money | 10% a year of the GDP of the subject's colonies, on the Colonial Development line of your budget. |
| Infamy | Your infamy decays 25% more slowly, up to 75% more slowly with three or more empires. At 60 infamy, falling below Notorious takes 2.7 years instead of 2. |
| Your own stability | −0.2 a month, while your own Colonial Empire entry runs. |

Neither side can break the pact in its first year, a broken pact can't be
signed again for a year, and a new pact starts its six months again. The pact
gives nothing and costs only its influence while the Decolonization rule is
off, while you are at war with the subject or once its entry ends. A supported
AI subject asks to release colonies half as often.

An AI overlord offers support when its subject's stability is below 50 and it
can afford the cost, and ends it once that stability is back at 80 or its own
falls below 25. An AI subject accepts unless its liberty desire is high, and
ends the pact once its liberty desire reaches 75.

Once the UN charter carries Charter Reform II and the Decolonization Resolution
is in force, the General Assembly can order a referendum in a direct subject
whose liberty desire is 50 or more, unless a war is already set to free it. You
hold it, and the subject leaves with a chance equal to its liberty desire, or
you refuse and pay in standing, prestige and the loyalty of every subject (see
[Supervised referendums](10-united-nations.md#supervised-referendums)).

### Integrating colonies instead

Common Bonds and two decisions keep colonies for good. The event Common Bonds
fires when an overseas state's whole population is well accepted, and lets you
make it a homeland of your primary cultures; it then stops counting as a colony.

The Imperial Federation Act and the Civilizing Mission Compact are decisions
that complete the journal entry at once. Both need a great power that owns at
least four overseas colonies itself (colonial subjects don't count), Colonial
Exploitation or Colonial Resettlement, 36 consecutive months in the Solidified
band, more than 300 authority and 100 prestige. The Act also wants repressive
minority-rights, citizenship, speech and power laws; the Compact wants liberal
ones and a voting franchise. The decision tooltip lists the accepted laws.

The Mandate System Decision suits a liberal empire in managed decline. It needs
the bar at 65 or more, the Neocolonialism law, a voting franchise, no Outlawed
Dissent and more than 100 authority. It costs 100 authority, easing over five
years (Mandate System Transition), and can be taken only once. It gives a
permanent diplomatic-reputation bonus at a small cost in acceptance, and a year
of Positive Colonial Development.

## Wars of independence

A colony can declare its independence, and you can let it go, negotiate, or
fight to keep it. Fighting is hard to win, and winning buys years, not a
settlement: the people are as unaccepted as they were.

### When a colony declares independence

Once your bar is below 40, a colony with severely unaccepted people (acceptance
below 20) may declare independence in Declaration in (the territory), twice as
often below 20. The one most likely to rise goes first: the colony with the
largest share of severely unaccepted people, then the largest. Outside a
collapse, you face at most one declaration every two years, and a territory
that declared, or that you won back, waits ten years before it declares again.
Below 40, Blood in the Colonies also turns its suppression into a war of
independence; at 40 or above it stays a police action.

Under the Private Actors rule, each Armed independence organization makes a
declaration more likely (two of them double the chance), and a colony in its
people's homeland is the first to rise. When its people's rebels fight you, it
joins them: its stage holds while the war lasts, and the rebels' units fight
up to 10% harder (Armed Wings at Our Side). If you win, it is driven
underground; if its people go free, it stands down.

The popup names the territory, the people who would form the new country and,
when your own people are a tenth or more of the territory, its settlers.

| Choice | What happens |
|---|---|
| Let them go | The country forms now, as in Blood in the Colonies' release: Colonial War Weariness, the Armed Forces disapprove, the Intelligentsia approve, five months of +1 stability. |
| Negotiate the handover | A Round Table release with the declared government as your partner, whatever its acceptance: +1 stability a month for 12 months and friendlier relations. It costs 100 authority, easing over a year. Under Neocolonialism it goes on your economic terms instead. |
| Home rule | As the Home rule release above: the declared government rules the territory as your protectorate. Not open if you are yourself a subject. |
| Send the army | The rebels form as a country with the territory and the neighboring states where its people are at home. They raise an army, and the next day you are at war. You can fight three such wars at once; with three running the option is grayed until one ends. |

### Fighting a war of independence

The rebels start the war, a War of Independence. Their goal is Colonial
Independence; yours, Reconquer, annexes them back. Neither costs infamy, and
neither side can add goals. Holding their land doesn't end it: only a
capitulation or a peace does, so a war can drag on long after your army holds
every province.

The rebels fight like guerrillas. They lose less morale and fewer provinces
after a defeat, defend their own provinces better, raise twice the conscripts
and train them faster, and their war support gains "Fighting for independence"
(+0.5 a week), or more with foreign arms.

Yours loses "A war to keep a colony" (−0.25 a week) and "The world condemns it"
(−0.25, or −0.5 once the condemning great powers hold two thirds of great-power
prestige), and gains "Settlers to defend" (+0.25) when your own people are a
tenth of the territory. Each war drains the bar by 0.5 a month on top of the
at-war term.

Every year of war, summed over all your wars of independence, costs 2
legitimacy, up to 10. Each year the Intelligentsia and the Trade Unions
disapprove; the Armed Forces approve for two years, then turn on the
government.

A colonial subject's independence war against you, and the secession of a
colony, count as wars of independence too: they appear in the list, the subject
or the secessionists fight with the same advantages, and they end the same way.
Talks are only for a territory's rebels; you make peace with a subject or with
secessionists from the peace screen.

### How a war of independence ends

| Ending | When | You get | The territory |
|---|---|---|---|
| Order Restored | The rebels capitulate or are annexed, or a subject that fought you is still yours when its war ends | 12 months of +1 stability, 12 months on Military Garrison's record (your ending leans toward The Iron Fist), the Armed Forces approve, the Intelligentsia disapprove | Yours again, with large radicals, and no declaration from it for ten years |
| The Flag Comes Down | The war ends and the rebels are free | The Flag Came Down: −15% prestige and −10 legitimacy, decaying over five years; the Armed Forces strongly disapprove for three years and The Veterans' Protest can follow; 12 months of −1 stability | A former colony with Bloody Decolonization's legacy, whatever program you ran: autocracy, outlawed dissent and relations −50 |
| The Accords | Talks dropped your claim and the war ended in a peace | The Accords: −15% prestige and −5 legitimacy, decaying over five years (no legitimacy under the general's mandate); the Armed Forces disapprove for a year | A former colony with your longest program's legacy and a Round Table's friendlier relations |

### Talks and the home front

Open Talks on a war's row asks for a popup first. Talks take six months while
the fighting goes on. When the accords are signed, your claim is dropped and
the rebels accept a peace: offer one from the peace screen, conceding their
independence if they refuse a white peace. An AI opens talks after half a year
of war support in the red, after four years, or once the war is counting down
to a stalemate.

A war that has run four years, with your war support in it at 25 or below for a
year running, breaks the home front.

Without a voting franchise, junior officers rise in The Captains' Revolt: step
aside, and talks open on every war, every territory you could release goes, and
the country gets universal suffrage and a parliamentary republic (a monarchy
keeps its crown); or crush the officers, at −20 legitimacy for two years, and
face them again a year later. With one, it is Committee of Public Safety: call
the general, who brings a presidential republic, +100 authority for three years
and a peace by the accords that costs no legitimacy; or hold the line at −15
legitimacy.

### The world takes sides

When a war of independence starts, every great power hears of it. One that
condemns colonialism decides in War in (the territory): condemn it (relations
−20), arm the rebels (they fight harder and keep their resolve, it pays them a
monthly sum, and relations fall by 6 a month down to −40; see [Arming other
countries' wars](13-military.md#arming-other-countries-wars)), intervene, or
stay out.

Intervening joins the war on the rebels' side and is rare: it is open only to a
great power at peace that is your rival with the larger army and the reach to
get it to the rebels, and never to your ally, defensive-pact partner, power
bloc partner, subject or overlord, or one under a truce with you.

A great power that backs colonial rule may send you arms instead, for two
years, but never joins the war.

A great power that armed the rebels keeps a stake once the war ends, and the
more it sent, the larger the stake. Whoever wins, the arms stay behind. The
rebels' capital and the states next to it get Arms Left by the War, up to −10%
tax collection and +10% turmoil effects, fading over ten years. Under the
Private Actors rule, the countries holding those states also have more
Opportunity for crime for ten years, up to 15.

If the rebels win, they owe their backer a favor, and relations rise by 40, or
by 15 if their politics are opposed to the backer's. Up to half the time, five,
ten or fifteen years later, if their politics are then opposed to the backer's,
they face The Patron's Price. They can renounce the debt, carry the fight into
the backer's own colonies, or keep the friendship.

## How a colonial empire ends

The journal entry ends in one of four ways. The event you get when the empire
holds or collapses depends on the program you ran longest, counting a month at
level 1 or 2 as a third or two thirds of a month, and only a program with more
than 24 months. On a tie, Military Garrison counts as the longest, then
Colonial Development Investment. The journal panel lists each of the nine
endings (the two federations, the four ways the empire holds, the voluntary end
and the two collapses) with its conditions and the months each program has
run, so you can see which one the empire is heading for.

| Ending | Condition | Result |
|---|---|---|
| The empire holds | The bar stays at 100 for 60 consecutive months | Permanent Colonial Empire Solidified, plus a permanent modifier for your path if one program dominated. Overseas states where everyone is well accepted become homelands. After Quiet Assimilation every overseas state of 75,000 people or more does, whatever its acceptance; after The Iron Fist Holds none do, and you gain 25 infamy. You can never get the entry again. |
| Federation | You take the Imperial Federation Act or the Civilizing Mission Compact | Imperial Federation from the decision, plus a permanent The Iron Fist (Act) or The Commonwealth Path (Compact). Well-accepted overseas states become homelands. You can never get the entry again. |
| Collapse | The bar reaches 0 | Up to three of your territories declare independence, the one most likely to rise first, two months apart, with the same choices as [any declaration](#wars-of-independence), fighting included. Then one more declares every three months for as long as your stability would still be falling (below). A territory that declared or that you won back in the last ten years is passed over. Those that go inherit the legacy of your longest program (below). Every colonial subject gains Imperial Collapse Aftershock, a large liberty-desire increase for 20 years, and its relations with you drop by 50. The entry can't return for ten years. |
| Voluntary end | You no longer hold any colony or colonial subject while the bar is above 0 | A decaying boost to diplomatic reputation; the event's wording depends on whether you freed colonies by choice. There is no ten-year lockout: after a year, the entry starts again within two months of your holding a colony or colonial subject. |

A collapsed empire's entry starts again within two months of the ten years' end
if you still hold a colony or colonial subject. From two years after the last
of the collapse's declarations, a territory with severely unaccepted people can
still declare independence, at most once every four years.

After its first three territories, a collapse stops as soon as you could hold
what is left. What counts is the monthly change your stability would have
without the three programs, which end with the entry: your prestige against the
first country's, laws, interest groups, condemnation, unaccepted people, wars
and how many colonies you hold for each state at home. Each territory that goes
eases some of these, so a strong empire keeps a core while a weak one loses
everything.

The Colonial Empire tab shows the figure while territories are leaving, and a
notice tells you when it stops. Changing a law or ending a war can stop it
sooner, and each war of independence you fight keeps it going longer. The
releases themselves give no stability during a collapse.

Once you hold no territory that a collapse could free, only colonial subjects,
the bar no longer falls: it can still rise, but it can't reach a collapse that
would free nothing.

As when it first starts, the entry doesn't start again during a civil war of
your own. If you still hold a colony or colonial subject when the war ends, the
two months count from then.

| Longest program | If the empire holds | If it collapses | The countries you free |
|---|---|---|---|
| Military Garrison | The Iron Fist Holds | The Empire Crumbles | Bloody Decolonization Legacy; they start under autocracy with outlawed dissent, and their relations with you fall by 50 |
| Colonial Development Investment | The Commonwealth Path | Negotiated Withdrawal | Commonwealth Legacy; they start as parliamentary republics with protected speech, and relations rise by 30 |
| Cultural Assimilation Program | Quiet Assimilation | Negotiated Withdrawal | Cultural Assimilation Legacy; they start with Assimilatory Citizenship, and relations rise by 15 |
| none | The Empire Endures | The Empire Crumbles | no legacy |

The legacy applies to every country the system creates: those you release from
Colonial Holdings, those an event frees as a new country, and those that go in
a collapse. A colony that wins a war of independence takes Bloody
Decolonization's legacy instead, whatever program you ran.

On top of the legacy, a Round Table adds 25 to relations, a single release
subtracts 10 and Planned Full Decolonization subtracts 25. The Empire Crumbles
also leaves you with Colonial Empire Collapsed, a decaying loss of prestige and
standard of living; Negotiated Withdrawal instead gives the same decaying
diplomatic-reputation boost as a voluntary end.

When a revolution wins, the new government carries the empire on. It keeps the
programs you were running, Colonial Empire Solidified and the path rewards of a
finished empire, the Imperial Federation and Mandate System modifiers, and any
war of independence it is still fighting (see [After a
revolution](06-politics.md#after-a-revolution)).

## Decolonization events

Most decolonization events fire for the colonial power while the journal entry
runs: as a subject's liberty desire climbs, when great powers condemn or back
you, when colonies resist, and as the cost of empire tells at home. Repressive
options usually add Colonial Crackdown, which strengthens your garrison but
costs prestige and bureaucracy and gives the Intelligentsia more clout; a war
fought while it lasts can bring on a conscription crisis, Not Enough Men.
Conciliatory options add Decolonization Negotiations or free the colony. With
the Neocolonialism law, four events offer independence on your terms and give
you Neocolonial Economic Concessions. Each event and what triggers it is in
[Colonial power event list](19-appendix-events.md#colonial-power-event-list).

### Former colonies

Every colony freed through this system, through an event, or through the base
game's release actions is marked as a former colony of its old ruler. While
that ruler still runs the Colonial Empire entry and is at least a major power,
the former colony may propose closer ties or demand reparations of a tenth of
the old ruler's yearly revenue, capped at a tenth of its own GDP.

For its first 20 years it also faces the questions of a young state:
development, borders, government, alignment and identity. A newly independent
country in which one foreign country owns more than 5% of its GDP faces the
Nationalization Question, and seizing everything can bring a great-power old
ruler's fleet.

The events are in [Former colony event
list](19-appendix-events.md#former-colony-event-list).

## Colonial collapse of tiny countries

Once any country has researched Decolonization, a tiny, poor AI country can
collapse. The check runs once a year, and a country qualifies when its
population and its average standard of living are both below one of these
pairs:

| Population under | Standard of living under |
|---|---|
| 100,000 | 6 |
| 200,000 | 5 |
| 300,000 | 4 |
| 500,000 | 3 |
| 1,000,000 | 2 |

It must also be independent, at peace, outside any diplomatic play and not on
the verge of a civil war, and it must hold no subjects, belong to no power bloc
and be bound by no treaty. A country that became independent in the last 20
years, by a release, an independence war or a secession, is exempt, and so is
every player's country.

A collapsing country is annexed by an AI neighbor of its most populous state
whose primary cultures share its heritage, provided that neighbor is at peace
and not a subject. A player's country never absorbs one. With no such neighbor,
the country reverts to decentralized land, unless it owns a company or holds
nuclear warheads, in which case nothing happens that year. Players with a state
in the same strategic region, and player great powers, get a notification.

## How the AI runs its colonies

The AI plays by the same rules and uses the same programs. It releases a
territory through decisions that offer it the most populous candidates, by
grant or at a Round Table; the buttons beside each territory and subject are
yours.

Besides the events that offer it a subject's freedom, the AI reviews its
colonial subjects every month. It frees one at 75 liberty desire or more.
Otherwise, an elected government without Colonial Exploitation or Outlawed
Dissent raises a Colony at 50 or more to a Dominion. After either, it waits six
months, or a year while its overlord supports its empire.

The AI also reviews its programs once a month. It lowers a program by a level
when that level is wasted, or when it can no longer pay for it: in default, or
with weekly income below its expenses, for Investment; short of authority or
bureaucracy for the other two.

A level is wasted when, without it, the bar's monthly change would still reach
the monthly limit, or, with the bar full, would still be +0.5 or more. That
margin keeps a full bar full through a new war. A program cut for cost stays
down for a year. If it lowered nothing, the AI raises one program a level while
the change is below the limit (below +0.5 with the bar full) and it can afford
the step, preferring the garrison when several colonies are badly unaccepted.

At a declaration, an AI weighs its rank, the condemning great powers and its
other wars. A great power with settlers in the territory, a powerful army lobby
and no voting franchise fights about two times in three; a democratic great
power with no settlers and two condemners about one time in four. A country
that isn't a great power is much less likely to fight, and one in default or
already at war with a great power never does.

An AI leans toward Planned Full Decolonization when three great powers condemn
it or three of its colonies are badly unaccepted, though a great power under
that pressure would rather release one territory at a time. Rank and a low bar
alone never make it do so. No AI plans full decolonization while two of its
colonies are well accepted.

No AI lets a colony go, by decision or in an event, during a civil war of its
own while its bar is 40 or more: a civil war is often short, and it can cut a
state off from the capital long enough to make it look like a colony. A
colony's own secession doesn't count; it is a war of independence.

An AI subject of a player lets no colony go on its own: it asks its overlord
first, and sends its colonies' declarations to the overlord (see [Freeing
colonial subjects](#freeing-colonial-subjects)). An AI that may not let a
colony go and can't afford a war over it puts a violent independence struggle
off by two years, once.

In events, AI empires lean toward negotiation and release, and an AI takes the
Imperial Federation Act or Civilizing Mission Compact whenever it qualifies.