# Government, laws and characters

The mod adds 174 laws, most of them in 39 new law groups, with the institutions,
amendments, government types, ideologies, parties and movements that go with
them, and [rebellions](#rebellions) by movements too weak for a civil war. The
new law groups exist from 1836: every country starts with a law in
each, and most of the others unlock with technology. The chapter also covers
three systems for rulers and states: Heir Education and aptitude traits (the
Heir Education and Universal Aptitude Traits rules, both disabled by default),
the custom religion creator (the Custom Religion Allowed rule, not allowed by
default) and State Collapse, which has no rule.

## The mod's new laws

The new law groups sit beside the base game's in the laws panel. Sixteen of them
are ministries, covered in [Ministries](#ministries). The other twenty-three are
grouped here by theme, and twenty-four further laws join base-game law groups.

Many laws need another law in force, and some can't stand beside one. Anarchy
needs Cooperative Ownership, for example, and Cooperative Ownership needs a
Council Republic, Corporate State or Collective Governance. The base game checks
this only when you enact a law. The mod checks again whenever a law changes and
once a month: a law left without what it needs, or beside a law that rules it
out, is replaced at once by the nearest law in its group that you can hold. Each
replacement can set off more, but the law you enacted stays.

Its tooltip doesn't list these replacements, so before you change your
Governance Principles or Economic System, check which of your laws depend on
them. An anarchist Council Republic that enacts a Presidential Republic loses
Cooperative Ownership, and with it Anarchy, Collectivized Agriculture and
Possession by Use.

### Rights and society laws

| Law group | Laws | What it governs |
|---|---|---|
| Minority Rights | Violent Hostility, Ghettoization, Discrimination, Cultural Assimilation, Indifference, Protection, Affirmative Action | How the state treats cultural and religious minorities. |
| LGBTQ+ Rights | Active Persecution, Legal Limbo, Basic Protections, Anti-Discrimination Laws, Full Equality and Protection | Legal status of LGBTQ+ people. |
| Criminal Justice | Penal Labor Camps, Punishment-Focused Criminal Justice, Restorative Justice, Rehabilitation-Focused Criminal Justice | Prisons, sentencing and reintegration; who polices is the base-game Policing group (see [Who polices](#who-polices)). |
| Privacy Rights | Intrusive Surveillance System, Minimal Privacy Protection, Moderate Data Privacy, Strong Privacy Rights | Surveillance against technology spread and tourism. Intrusive Surveillance System needs Social Media or Automated Surveillance. |
| Family & Reproductive Policy | Traditional Family Structure, Pro-Natalist Policy, State-Sponsored Family Planning, Population Control Measures, Communal Child-Rearing | Birth rates, dependents and the working-age share. |
| Language Policy | Local Vernacular, Civic Monolingualism, Multilingual Federalism, Linguistic Purity, State-Led Language Reform, Ubiquitous Translation | Assimilation, separatism and acceptance by language. Multilingual Federalism halves what other cultures add to [Regional Diversity](03-economy.md#regional-blocs) and slows [culture merges](08-states.md#culture-merges) by 35%. |
| Human Augmentation | No Augmentation, Human Purity, Medical Augmentation Only, Unrestricted Augmentation, Regulated Augmentation Market, Mandatory Augmentation | Cybernetic and genetic implants, from Brain-Computer Interfaces on. |
| Bodily Autonomy | Natural Form, Licensed Modification, Morphological Freedom, Clade Citizenship, Prescribed Form | Changing how your body looks (skin, sex characteristics, fur, tails), from Morphological Freedom (era 12) on, and from Self-Directed Evolution (era 13) whether a change may be passed on to children who are born citizens; or a standard body the state imposes on everyone. |

The mod renames the base game's six Citizenship laws and changes their effects.
This guide, like the game, uses the new names:

| Base-game name | Name in the mod |
|---|---|
| Subjecthood | Sovereign Subjecthood |
| Ethnostate | Ancestral Citizenship |
| National Supremacy | Cultural Citizenship |
| Racial Segregation | Racialized Citizenship |
| Cultural Exclusion | Assimilatory Citizenship |
| Multiculturalism | Universal Citizenship |

Minority Rights pairs with Citizenship: most rungs need a compatible Citizenship
law. Violent Hostility needs Ancestral, Cultural, Racialized or Confessional
Citizenship, and Affirmative Action needs any Citizenship law but Ancestral,
Racialized or Confessional and the Civil Rights Movement technology. Violent
Hostility turns on violence against minorities, and the harsh end lets
primary-culture homelands form more easily but wrecks colonial stability.
Affirmative Action raises minimum local acceptance by 20, pulls migrants and
steadies colonies, but institutions cost 20% more bureaucracy. It also raises
acceptance by 15 for pops that share no heritage with you and by 5 for those
that share only a heritage group. With Social Justice Movements (era 9), which
adds 5 to both, heritage stops mattering to acceptance.

Universal Citizenship needs the Ministry of Refugee Affairs, which in turn rules
out Closed Borders. Adopting Closed Borders abolishes the ministry at once, and
Universal Citizenship falls to Assimilatory Citizenship the same day.

Confessional Citizenship, the mod's own addition to the group, asks what a pop
believes instead of where it comes from. A primary culture starts at 60
acceptance instead of 100 and every other culture at 40; the state religion adds
40, and an unrelated faith takes 20. Your Church and State law's figures come on
top. Foreigners of your faith are full citizens, and your own people of another
faith aren't, even in their homeland: under State Religion, a primary culture's
pops of an unrelated faith fall to about 10. It suits a country whose conquered
or arriving peoples share its religion.

Few want it: theocrat, Carlist, Miguelist and integralist leaders and their
movements, and the churches of the Papal States, Montenegro and Oman. The Devout
otherwise disapprove, as do the Landowners, Rural Folk and Petite Bourgeoisie,
and liberals and socialists oppose it hardest. Total Separation and State
Atheism rule it out.

Service and Proprietary Citizenship judge a pop by its profession. Both start
from Assimilatory Citizenship's acceptance and then hold each class above or
below a line, your own people included. Under Service Citizenship, soldiers and
officers of any culture stand at 80 or more and everyone else at 79 or less, one
short of full acceptance. Under Proprietary Citizenship, aristocrats and
capitalists stand at 80 or more, the middle class at 60 or more and the lower
class at 59 or less.

How much a worker loses at 59 depends on Minority Rights: a good deal under
Discrimination, almost nothing under Protection. A pop that leaves the army or
loses its property loses the standing with it. Neither law works with Violent
Hostility or Ghettoization, which move to Discrimination when you enact one, nor
with the enforced or codified caste system or Japan's Edo system.

State-Led Language Reform starts a chain of choices. On enactment an event asks
whether to revive a classical language, build a constructed one or simplify the
existing tongue. Revival offers the classical language that fits your primary
culture or state religion (Latin for Romance speakers, Sanskrit for Indo-Aryan
ones and so on, 22 in all), each with a small bonus of its own. A country with a
Turkic, Sinitic, Korean or Vietic primary culture, or one that has spent ten
years under Civic Monolingualism, can also adopt a national script: cheaper
schools, better access to education and faster assimilation, resented by the
Devout.

Later events ask whether an academy or an advisory panel governs the standard,
and whether minority languages are protected. Each answer becomes an amendment
on the law; repeal one and its event can fire again.

Three Human Augmentation laws need another law as well: Medical Augmentation
Only needs Charity Hospitals, Private Health Insurance or Public Health
Insurance; Regulated Augmentation Market needs a Ministry of Consumer
Protection; Mandatory Augmentation needs a Ministry of War. The group's laws
also drive a movement journal entry, described in [The augmentation
debate](07-social-movements.md#the-augmentation-debate).

Bodily Autonomy is about how a body looks; what it can do is Human
Augmentation's. Every country holds Natural Form until Morphological Freedom
opens Licensed Modification, Morphological Freedom and Prescribed Form, and
Self-Directed Evolution (era 13) opens Clade Citizenship. The three freer laws
are different answers, not steps of one ladder: each gains something the
others lack and pays for it.

| Law | What it allows | You gain | You pay |
|---|---|---|---|
| Licensed Modification | Adults may change their bodies with a licensing board's approval | 200 authority, half the radicals from political movements, 25% more migration pull | 10% more institution bureaucracy cost |
| Morphological Freedom | Adults may change their own bodies as they choose; nothing is passed on to a child, and public life stays built for the body people are born with | 75% more migration pull, 10% more services output, 15% more Cultural Pull from Art | −100% assimilation, and 25% more attraction to the Devout, who strongly oppose the law |
| Clade Citizenship | A change may be passed to children, who are born citizens, and the state builds its schools, workplaces and housing for them too | Half the remaining deaths at work and three in ten of those from accidents and violence prevented, 50% more migration pull, space colonies that grow 0.3% a month instead of 0.2%, heritage taken out of acceptance | −300% assimilation, and about 9% more bureaucracy for each state's population |

These figures are large because by era 12 each adds to a sum of several
hundred percent from your institutions, technologies and other laws. With
+700% assimilation from elsewhere, Morphological Freedom takes away an eighth
of it and Clade Citizenship three eighths; a country with little from
elsewhere loses most or all of its assimilation. Choose Licensed Modification
for a quiet country and spare authority, Morphological Freedom to draw people
and for cultural hegemony, and Clade Citizenship for longer lives and space
colonies, if you can do without assimilation.

Licensed Modification and Morphological Freedom also raise the acceptance of
pops whose culture shares no heritage trait with your primary cultures, by 5
and 10, on top of your Citizenship law. The Devout and the Rural Folk oppose
all three laws and the Intelligentsia support them. The group drives [the
morphological freedom
debate](07-social-movements.md#the-morphological-freedom-debate), which
Licensed Modification settles as well as Morphological Freedom does.

Clade Citizenship can't be enacted under Ban on Genetic Modification, and that
law can't be enacted under it. The safety it gives works through the
Demographics census: with aging slowed or ended, deaths at work and from
accidents and violence are most of what still kills people.

It also takes heritage out of acceptance. Each month it raises the acceptance
from a shared heritage trait, a shared heritage trait group and no shared
heritage to the highest of the three, so your Citizenship law's heritage figures
rank no pop above another (language, religion and homeland still count). Every
pop gets at least what a shared heritage trait gives, 60 under Racialized
Citizenship, and pops with no shared heritage at least Morphological Freedom's
10 more than your Citizenship law gives them.

The Devout, the Rural Folk and most groups that only tolerate Licensed
Modification strongly oppose it. The groups that strongly support Morphological
Freedom are content with either law, so the push from Morphological Freedom to
Clade Citizenship comes from transhumanist leaders, the Transhumanist movement,
and technocratic, positivist, meritocratic and modernizer leaders.

Prescribed Form, also from Morphological Freedom, is the state's answer: it sets
a standard body and requires it, so no one can be told apart by looks. Each
month it raises the three heritage figures to the highest of them, as Clade
Citizenship does but with nothing added. Under the inclusive Citizenship laws
that changes little; under Racialized Citizenship every pop gets the 60 a shared
heritage trait gives.

The law also gives 400 authority, raises the bureaucracy each state's population
costs (about 9% more at era 12), adds 200% to assimilation, and takes 25% off
Cultural Pull from Art and 50% off migration pull. Enacting it ends the
morphological freedom debate as a failure. The fascist and ethno-nationalist
ideologies strongly support it and the statist ones support it; the Devout and
every group that values self-expression oppose it.

Under the Hybrid Cultures and None settings of the Assimilation Across Heritages
rule, the group also decides whether pops of another heritage group can join
your majority culture: never under Natural Form, at half the usual rate under
Licensed Modification, and at the full rate under Morphological Freedom, Clade
Citizenship and Prescribed Form, each law's own assimilation figure applying on
top. The New Tongue, a form of the Language cultural specialty, adds up to a
quarter of the usual rate under any of them.

Neighboring peoples that share a homeland you hold with one of your primary
cultures, such as Greeks under Turkey, need no such law. Under Unrestricted this
changes nothing. Ancestral Citizenship stops it under every law.
See [Assimilation across heritage
groups](08-states.md#assimilation-across-heritage-groups).

### Laws on state power and information

| Law group | Laws | What it governs |
|---|---|---|
| State Power | Traditional Vassalage, Unitary State, Federal System, Devolved Administration | Centralization: authority, incorporation, decree costs, separatism. |
| Judiciary | Executive Tribunals, Religious Courts, Statutory Courts, Constitutional Review, Judicial Supremacy, Algorithmic Jurisprudence | Who checks the government: authority and override capacity against legitimacy and credit. Stronger courts earn their benefits through Judicial Independence, which grows over decades. |
| Inheritance Laws | Primogeniture & Entail, Customary Inheritance, Forced Heirship, Freedom of Testation, State as Universal Heir, Possession by Use | Who inherits an estate: the concentration of wealth, and birth rates and migration on the land. See [Who inherits](#who-inherits). |
| Electoral Finance | No Campaign Finance Laws, Unregulated Donations, Donation Limits, Publicly Funded Elections | Money in elections. The first is only for countries without a voting franchise; the other three need one. |
| Right to Information | State Secrets, Informal Government Secrecy, Freedom of Information, Open Government | Authority against legitimacy and cultural pull. |
| Rules of War | Total War, Traditional Rules of War, War Crimes Forbidden, Humanitarian Regulations, Limited War | How you fight and what you promise the world: combat strength, occupation, war support, diplomatic standing and nuclear strikes. See [The rules of war](#the-rules-of-war). |
| Internet Governance | No Internet Policy, Unregulated Internet, State-Controlled Internet, Net Neutrality | From the World Wide Web on: technology spread, radicalism, covert defense. |
| Frontier AI Control | No Frontier AI Policy, Private Labs, National Licensing, State Monopoly, International Oversight, Open Weights | Who builds the most capable AI, from AI Agents on: research speed against covert defense, authority and intelligence capacity. See [Who builds frontier AI](#who-builds-frontier-ai). |

In State Power, Unitary State gives 200 authority and faster incorporation.
Federal System makes decrees 25% cheaper and calms movements but lowers tax
capacity by 10%. Devolved Administration cuts the bureaucracy cost of
institutions by 20%, slows assimilation and resists separatism and coups. Both
slow [culture merges](08-states.md#culture-merges), Federal System by 20% and
Devolved Administration by 40%. Traditional Vassalage strengthens the
aristocrats and costs authority.

With Private Actors on, the State Power law also sets how much of your
**Regional Diversity**'s effect you take, its drag above 50 or its cohesion
below: all of it under Unitary State, half under Federal System, 35% under
Devolved Administration and none under Traditional Vassalage. Under the middle
two, cooperative regional blocs can relieve most of a drag (see [Regional
blocs](03-economy.md#regional-blocs)).

In Judiciary, each law sets a ceiling for **Judicial Independence**, a score
from 0 to 100: 10 for Executive Tribunals, 40 for Religious Courts, 60 for
Algorithmic Jurisprudence, 70 for Statutory Courts and 100 for Constitutional
Review and Judicial Supremacy, halved under Autocracy or its variants,
Single-Party State and Algorithmic Governance. Each year the score rises toward
the ceiling by its growth and falls 10 above it. Every court law gives a growth
of 4; a free press, a voting law, Guaranteed Liberties and a literate public add
to it, while censorship, a secret police and war take from it. Below zero growth
the score falls even under its ceiling.

At 100 it gives +10 legitimacy, half a point off the interest rate your credit
standing sets, 10% more Capitalist investment and calmer losers of law changes.

Executive Tribunals give authority and override capacity. Statutory Courts give
an elected government legitimacy from votes and an unelected one authority.
Constitutional Review and Judicial Supremacy cost override capacity and lower
the enactment success of the constitutional law groups by 10% and 15%, and
Judicial Supremacy that of the rights laws too; each law's tooltip lists what it
does.

Cutting the courts to a ceiling 20 or more below the score raises your risk
premium and costs legitimacy for five years, and from a gap of 40 lawyers take
to the streets. Religious Courts need an established religion. The [National
Politics tab](01-introduction.md#the-national-politics-tab) of the Politics
panel shows the score heading for its ceiling, and what the courts give you now.

Under Constitutional Review and Judicial Supremacy a law you force through goes
to the courts once it passes (see [Forceful
Legislation](#forceful-legislation)), and they rule six months later. They
strike it down if Judicial Independence is at least 90 when you only expedited
it, 60 when you pushed it forward decisively, or 30 when you forced it through,
and otherwise uphold it. A tax bill you force through the tax code goes to them
too, struck down at 80.

The courts also take up cases of their own: a law passed by an ordinary vote
that cuts rights (free speech, citizenship, women's rights, slavery, minority,
LGBTQ or privacy rights, or leaving Guaranteed Liberties) goes to them when
Judicial Independence is at least 50, at most once every five years, and they
strike it down at 70.

Against a ruling you can comply, which puts the old law back and earns
legitimacy and 5 points of the score; defy the court, which costs 20 points and
raises your risk premium for five years; or pack it, which costs 15 points and
authority, and leaves a court that challenges nothing for ten years. A year
after packing you may turn the courts into Statutory Courts.

Seven amendments change what the courts do (see [Amendments to the mod's
laws](#amendments-to-the-mods-laws)), and landmark cases come once each when the
country's situation calls for them: a ruling on slavery while abolitionists
organize, a foreign power demanding an execution, a labor law struck down under
Judicial Supremacy, an election voided, a new regime asking its courts to call
it lawful, and two paths out of Religious Courts toward Statutory Courts.

### Who builds frontier AI

Every country holds No Frontier AI Policy until it researches AI Agents, and
then moves to Private Labs on its own. The other four laws need AI Agents too.
Economic Covert Defense raises the Detection Risk of a rival's Industrial
Espionage, the operation that steals production technologies (see [Covert
defense](11-influence.md#covert-defense)), so the group trades your research
against what you keep from rivals and how firmly the state holds the
technology. The research lines are research speed, not innovation, so they
still count when your innovation is at its cap.

| Law | Gives | Costs |
|---|---|---|
| Private Labs | +10% production research speed; the Industrialists gain political strength | −10 Economic Covert Defense |
| National Licensing | +5% production research speed, +5 Economic Covert Defense, +1 intelligence capacity | |
| State Monopoly | +10% military research speed, 100 authority, +3 intelligence capacity, +10 Economic Covert Defense; the Armed Forces gain political strength | −5% production research speed |
| International Oversight | +5% society research speed, +2 diplomatic reputation, +0.5 UN Authority Target | Needs membership of the United Nations |
| Open Weights | +10% technology spread; more Global Technological Development for every country; the Intelligentsia attract more pops | −10 Economic Covert Defense |

Leaving the United Nations, or its dissolution, drops International Oversight
to National Licensing at once. While you are a major power or greater, Open
Weights adds 100 technology spread to [Global Technological
Development](02-timeline.md#global-technological-development) for every
country, up to 300 from all the countries that hold it, so it helps the world
catch up on what you and the other leaders have researched. The Industrialists
back Private Labs, the Armed Forces State Monopoly and the Intelligentsia Open
Weights; most other interest groups prefer National Licensing.

### The rules of war

Each Rules of War law is best at one thing, so the choice follows what you are
doing rather than your research. Every country starts on Traditional Rules of
War.

| Law | From | Best for | What you give up |
|---|---|---|---|
| Total War | Chemical Warfare | A war you must win. Kill rate +0.1, double devastation (it drains the enemy's war support but ruins land you mean to keep), casualties cost half the usual war support, and armies mobilize 25% faster. | 10 diplomatic reputation, a stronger anti-war movement, 25% faster escalation in every play you are part of, one level of Ministry of Foreign Affairs |
| Traditional Rules of War | Start | A free hand. Armies lose 5% less morale and gain experience 25% faster, and nothing is forbidden. | What the other four offer |
| War Crimes Forbidden | Wargaming | Conquest you mean to keep. 25% fewer radicals in the states you conquer and 25% less devastation. | Kill rate −0.05 |
| Humanitarian Regulations | Nuclear Weapons | Allies and treaties. +6 diplomatic reputation, the most of any law, so other countries sign treaties with you and back your plays more readily; 10% more of your wounded survive; half the devastation. | Kill rate −0.05; no strategic nuclear strikes |
| Limited War | Intercontinental Ballistic Missiles | Small wars for limited aims. You gain 25% less infamy, plays escalate 30% slower, battles move war support 20% less either way, the anti-war movement is weaker and devastation falls by three quarters. | War goals in plays you start cost twice the maneuvers, so each play takes fewer states; kill rate −0.05; no nuclear strikes at all |

A monarchy with powerful Landowners or Warrior Caste, and a culture whose warriors
kept a code, fights by it under Traditional Rules of War: Bushidō (Japanese),
Kshatriya Dharma (Rajput, Marathi or Nepali), Furusiyya (Turkish, Misri, Mashriqi or
Bedouin), Pashtunwali (Pashtun) or Adyghe Khabze (Circassian). Armies then lose 10%
less morale and gain experience only 10% faster, and conquest makes 5% fewer
radicals. The amendment comes and goes by itself.

Patriotic, Militarist, Fascist and Vanguardist groups and Jingoist leaders favor
Total War, Traditionalists and Theocrats Traditional Rules of War, Reformers and
the Pious War Crimes Forbidden, Liberals, Market Liberals and Humanitarians both
Humanitarian Regulations and Limited War, and Pacifists and Anarchists Limited
War.

Humanitarian Regulations and Limited War show their ban in the law's tooltip, as
Strategic Nuclear Strikes Forbidden and Tactical Nuclear Strikes Forbidden. The
ban lifts once you or a country you protect has been struck, or when an enemy's
war goal would annex or subjugate you; see [Strategic and tactical strike
actions](14-nuclear.md#strategic-and-tactical-strike-actions). The laws also
count toward UN Authority: Total War −2, War Crimes Forbidden +0.5,
Humanitarian Regulations +1 and Limited War +1.5 on the UN Authority Target. A
positive figure counts only while you are a UN member not undermining it; see
[What counts toward Policy](10-united-nations.md#what-counts-toward-policy).

Each law also carries an infamy standing, charged once when the law takes
effect: Total War +25, Traditional Rules of War 0, War Crimes Forbidden −10,
Humanitarian Regulations −15 and Limited War −20. Moving to a looser law adds
the full difference between the two standings to your infamy. Moving to a
stricter law takes off 90% of it, rounded down.

So moving from Traditional Rules of War to Total War adds 25 infamy, moving back
takes 22 off, and moving from Total War to Limited War takes 40 off. A move
there and back costs you 1 to 5 infamy. Infamy can't fall below 0, so a cut made
while you have little infamy is partly lost. The enactment preview shows the
change.

A change of law takes the usual enactment time, so moving to Total War when a
war breaks out costs months and holds up your other laws. The AI moves to Total
War in a war against a major or great power, or one whose war goals would annex
or subjugate it, and back to another law once it is at peace.

### Economic law groups

| Law group | Laws | What it governs |
|---|---|---|
| Antitrust & Market Structure | Guilds and Chartered Monopolies, Freedom of Contract, Antitrust Enforcement, Regulated Utilities, Dirigiste Policy, Command/Cooperative Economy | Companies and monopolies. |
| Intellectual Property | Minimal IP Protection, Creative Commons, Traditional IP Protection, Strict IP Protection, Open Source Innovation, State Intellectual Property | Innovation and technology spread against capitalist investment. Creative Commons opens copyright, Open Source Innovation opens patents. |
| Genetic Rights | Traditional Heredity, Ban on Genetic Modification, Corporate Genetic Licensing, Open-Source Genetics, State Eugenics Program | Biotechnology output and companies ([Companies added by the mod](02-timeline.md#companies-added-by-the-mod)), birth rate, authority and minority acceptance. |
| Monetary Policy | Commodity Money, Gold Standard, Fiat Money, Digital Currency, Decentralized Cryptocurrency | Currency regime. |
| Financial Regulation | Unregulated Banking, Free & Mutual Banking, Universal Banking (Light Prudence), Prudential / Narrow Banking, Directed Credit & Development Banks, State-Owned Banking, Central Bank Independence | How banks are supervised. |
| Resource Transition | Unrestricted Extraction, Fossil Expansion Moratorium, Managed Fossil Phaseout | Whether coal mines, oil rigs and power plants may be built, and retiring them ([The fossil transition](15-climate.md#the-fossil-transition)). |
| Automation Policy | Unrestricted Automation, Robot Tax, Human Labor Quotas, Automation Dividend | Robots and AI doing the work of people, from Industrial Robotics on ([Automation policy](#automation-policy)). |

Monetary Policy and Financial Regulation are explained in [Banking and monetary
policy](04-banking.md).

### Automation policy

Every country starts with Unrestricted Automation. Industrial Robotics (era 8)
unlocks the other three laws, along with Robotic Assembly Lines, the first of
the methods they act on. Two of them scale with your automated share: the part
of your building levels that run a robotic or AI-managed production method, out
of all levels of the buildings that have one. The tooltips of the law group and
of those two laws show the share, counted once a month.

The methods are factory automation from robotic assembly up and the AI-managed
tier, AI-managed power plants and networks, Fully Automated Content Creation,
Automated Labs, the automated Deep-Sea Mine, robot and drone services in Urban
Centers, Autonomous Logistics in Trade Centers, self-driving trains, highways
and harvesters, and Robotic Barns on ranches. Each one says Robotic or
AI-Managed in its tooltip.

| Law | At an automated share of 100% | You pay |
|---|---|---|
| Unrestricted Automation | Nothing changes. | Displaced Workers when buildings automate (below) |
| Robot Tax | +10% taxes collected from pops | Capitalists invest 5% less of their profits; half as many Displaced Workers |
| Human Labor Quotas | The Trade Unions gain 10% political strength and movements create 10% fewer radicals; the methods above can't be used, so the buildings on them keep their workers; the event The New Luddites can't fire | The output those methods add |
| Automation Dividend | +2 standard of living for the lower strata and +1 for the middle strata, or +3 and +1.5 with Universal Basic Income or Post-Scarcity Economy | Capitalists invest 10% less of their profits, or 15% less with either of those laws |

At a share of 40%, Robot Tax gives +4% taxes. Its effect and the Dividend's
follow the share each month and start at the first count after the law passes.
Under the quotas, buildings on a withdrawn method change to one still allowed.
The Trade Unions back Human Labor Quotas and the Industrialists Unrestricted
Automation.

Displaced Workers is the cost of automating while people need work. Each month,
the building levels that switched to a robotic or AI-managed method join a pool
of displaced workers, as points of your automated share. A switch counts in full
at 10% unemployment and in proportion below it, so a country short of workers
barely pays. New buildings and conquered states displace nobody.

Each month about 6% of the pool finds other work, 8% under Public Schools and 7%
under the other schools laws, and 2 points more for each of a retraining
program, Adult Education, Worker Board Seats and a wage pact. A pool of 10
points gives −3 Trade Unions approval and +10% radicals from movements, and a
larger pool more, up to three times as much.

Robot Tax halves what each switch adds, and under the Dividend or the quotas a
switch adds nothing, while workers already displaced drain away at the usual
pace. The Displaced Workers card on the [National Politics
tab](01-introduction.md#the-national-politics-tab) shows the pool, the rise so
far this year and what moves it.

### New laws in base-game law groups

| Law | Law group | Unlocked by | What it does |
|---|---|---|---|
| Universal Basic Income | Welfare | Universal Basic Income | Large welfare payments and higher living-standard expectations. |
| Post-Scarcity Economy | Welfare | Post-Scarcity Economy | The largest welfare payments; expectations rise further. |
| Protected Class | Rights of Women | Sexual Revolution | Gender discrimination is illegal: more workers and political participation, lower birth rate. As under Women's Suffrage, women can lead interest groups and command armies. |
| Neocameralism | Governance Principles | Marketing Research, with Laissez-Faire or Interventionism | The state run as a corporation: industrialists and wealth hold power. |
| Collective Governance | Governance Principles | Political Agitation | No single head of state; see [Collective Governance](#collective-governance). |
| Contracted Administration | Bureaucracy | Supply Chain Management, with Laissez-Faire or Interventionism | Private firms run the administration under contract; see [Who staffs the administration](#who-staffs-the-administration). |
| Automated Bureaucracy | Bureaucracy | AI Agents | Machines run the administration under your government: institutions cost less bureaucracy and change size faster. |
| Algorithmic Governance | Distribution of Power | Artificial General Intelligence | Machines hold supreme authority and run the administration too. |
| Liquid Democracy | Distribution of Power | Liquid Democracy | Everyone votes on every question or lends the vote to someone they trust, and can take it back at any time. A voting law with Universal Suffrage's franchise: ideological incoherence costs less legitimacy and enacted laws stir their opponents less, but laws pass more slowly. With Neural Lace you also gain the Continuous Vote, checked once a year: more enactment success and fewer radicals from movements, but the groups in government draw less support. Women's Suffrage, Elected Bureaucrats, the campaign finance laws and the Tradition of Free Elections work with it as with any voting law; First Past the Post and the voting-age amendments don't. |
| Neocolonialism | Colonization | Decolonization | See [Colonial empires and decolonization](12-decolonization.md). |
| Confessional Citizenship | Citizenship | From the start, except under Total Separation or State Atheism | Acceptance follows faith, not culture. +100 authority, +50% religious conversion, −25% assimilation |
| Service Citizenship | Citizenship | General Staff | Soldiers and officers have at least 80 acceptance, everyone else at most 79. +100 authority, +25% political strength for soldiers and officers, soldiers' jobs 25% more attractive |
| Proprietary Citizenship | Citizenship | Corporate Charters | Aristocrats and capitalists have at least 80 acceptance, the middle class at least 60, the lower class at most 59. +50 authority, capitalists' investment 10% more efficient. Not with Colonial Slavery |
| Compulsory Secondary Education | Children's Rights | Public Works Programs, not with No Schools or Terakoya | People start work at 17 instead of 15. Schools can reach three more levels, against two under Compulsory Primary School, and each level trains 8% more Science and a little more Letters and Mechanics, but schools cost 25% more. Lower dependents' income and a slightly lower birth rate; see [Demographics](08-states.md#demographics) |
| Border Inspection | Migration | From the start | A pop needs 40 acceptance to move in, against 60 under Migration Controls. 10% less mass migration attraction |
| National Quotas | Migration | Identification Documents | A pop needs 80 acceptance to move in. 50% less mass migration attraction and 20% more resistance to foreign leverage |
| Guest Workers | Migration | Keynesian Economics | A pop needs 40 acceptance to move in. 25% more mass migration attraction and 10% more migration pull; −25% assimilation. Arrivals are less skilled and few bring families; see [Demographics](08-states.md#demographics) |
| Selective Immigration | Migration | Civil Rights Movement | A pop needs 50 acceptance to move in. 40% less mass migration attraction and 5% more institution bureaucracy cost. Takes the best trained of the world's migrants; see [Demographics](08-states.md#demographics) |
| Sectoral Bargaining | Labor Associations | Political Agitation | One agreement on pay binds a whole industry. Trade Unions +15% political strength, 15% fewer radicals from movements and a minimum wage 10% higher, but more wage pressure on prices |
| Private Policing | Policing | Computer Networks, with Laissez-Faire or Interventionism | Licensed private firms do most police work for whoever pays them; see [Who polices](#who-polices). |
| Private Military Contractors | Army Model | Guided Missiles | Deniable force: 20% less infamy, faster infamy decay, fewer radicals from conquest and +0.25 war support a month, but casualties cost 30% more war support; −10% authority, 30% less conscription, 20% costlier military goods and −10% unit offense and defense. |
| Littoral Defense | Navy Model | Naval Convoy Defense | A coastal navy: ships operate only half as far from port, torpedo craft build faster and capital ships slower, navy goods cost 20% less, and Naval Fortifications get two more levels and resist invasion better. Coastal countries only. |
| Auxiliary Fleet | Navy Model | Predictive Logistics | A navy that carries the army: ships reach 50% farther from port, naval invasions go better, ships carry 30% more marines and supply ships 30% more supply, supply ships build faster and capital ships slower. Coastal countries only. |
| Legislated Tax Code | Taxation | The Legislated Tax Code game rule (off by default), except under its Light Tax Code setting | Replaces the five taxation laws: every rate is set by a tax bill. See [Taxation (experimental)](05-tax-code.md). |

The base game's Collectivized Agriculture has one line from the mod: peasants buy
15% of what they need on the market instead of 5%. The law closes the manor
houses and pays the farms' profits to the peasants, so your shops lose their
richest customers, and prices for services and luxuries drop. The extra buying
makes up for part of that.

Under Sectoral Bargaining, inflation of 8% or a banking-cycle panic or downturn
can bring the employers to you for a wage pact, at most once in ten years. Broker
it, and for five years wages hold prices down slightly instead of pushing them up,
the minimum wage loses the law's 10% and displaced workers find other work
faster, at 2 approval from the Trade Unions. Refuse, and the Industrialists lose 2
instead.

### Who staffs the administration

Three Bureaucracy laws decide who does the work of your Government
Administrations in ways this chapter covers: the mod's Contracted Administration
and Automated Bureaucracy, and the base game's Communal Administration, which
the mod opens to more governments. Each replaces Professional Bureaucrats there
with its own staffing. The mod's two also hold the bureaucrats' political
strength below what the other administrations give them. Automated Bureaucracy
is covered further in [Machine administration and machine
rule](#machine-administration-and-machine-rule).

| | Contracted Administration | Communal Administration | Automated Bureaucracy |
|---|---|---|---|
| Available | From Supply Chain Management, with Laissez-Faire or Interventionism; not in a Council Republic | From Socialism; in a Council Republic or with Factory Councils (the base game's rule), or under Anarchy or Collective Governance; not with Technocracy, Elder Council or Algorithmic Governance | From AI Agents |
| Staffing | Service Contractors: 250 bureaucrats a level, buying 20 Services | Communal Representatives: 250 bureaucrats and 500 clerks a level | Automated Casework: 150 bureaucrats and 100 engineers a level, buying Digital Access and Software |
| You gain | Institutions change size 25% faster; capitalists +15% political strength | Bureaucracy cost from population −25%; government wages −15% | Institutions cost 20% less bureaucracy and change size 50% faster; engineers +15% political strength; Legislative Override Capacity +1 |
| You pay | Institutions cost 5% more bureaucracy | Legislative Override Capacity −2 | Nothing beyond the staffing |
| Political strength | Aristocrats and bureaucrats +5 base; bureaucrats −25% | Aristocrats +5 base, bureaucrats +10 base | Aristocrats and bureaucrats +5 base; bureaucrats −25% |

Contracted Administration suits a market economy with high wages. Each
Government Administration level employs half the bureaucrats and buys Services
from its state in their place, so the switch saves money where wages are high,
and the bureaucrats it frees can take other jobs. Services are a local good: in
a state whose Urban Centers make few of them, the price rises and the saving
shrinks or disappears, and a shortage cuts the building's output. Contracts also
run over budget, so every institution costs more bureaucracy.

Communal Administration is the bureaucracy for a council republic or an
anarchist society. Two thirds of its representatives work as clerks, who earn
less than bureaucrats and qualify at lower literacy, so Government
Administrations fill faster, though each level employs 750 people rather than
500. Representatives answer to the assemblies that elected them, which costs
override capacity. If a Council Republic or a country under Collective
Governance loses Elected Bureaucrats because its Distribution of Power stops
being a voting law, it moves to Communal Administration rather than Appointed
Bureaucrats, once it has Socialism. A country that can no longer hold Contracted
Administration moves to Appointed Bureaucrats (Automated Bureaucracy under
Algorithmic Governance), and one that can no longer hold
Communal Administration moves to Elected Bureaucrats where it can, otherwise to
Appointed.

### Machine administration and machine rule

Automated Bureaucracy and Algorithmic Governance are two steps. With Automated
Bureaucracy, machines run your offices while your government keeps the
authority, so any Distribution of Power can hold it. With Algorithmic
Governance, the machines rule as well.

Under Automated Bureaucracy your institutions cost 20% less bureaucracy and
change size 50% faster, and Legislative Override Capacity rises by 1 (see
[Forceful Legislation](#forceful-legislation)). Bureaucrats lose a quarter of
their political strength and engineers gain 15%. Government Administrations
staff Automated Casework in place of Professional Bureaucrats: 150 bureaucrats
and 100 engineers a level instead of 500 bureaucrats, buying Digital Access and
Software. Bureaucrats earn the higher wage, so the switch saves money where
wages are high and costs money where they are low, and a shortage of either good
cuts the buildings' output.

Algorithmic Governance enacts Automated Bureaucracy, and while it holds you can
enact no other Bureaucracy law. It dissolves your parties and makes a republic
an Algorithmic Directorate, or an Algorithmic Commons under [Collective
Governance](#collective-governance). A theocracy, or a republic that founded the
Church of the Sacred Machine, becomes a Machine Oracle; a monarchy keeps its own
government type and succession, and its crown halves both the Algorithmic
Mandate and the extra radicals and loyalists described below (Crown and
Algorithm).

Laws pass 50% faster, research runs 10% faster, decrees cost a quarter less and
you can run two more companies.

It has no clout or votes to draw legitimacy from, so it gives 70 legitimacy flat
and the rest comes from results: the Algorithmic Mandate adds legitimacy while
living standards run ahead of what people expect and takes it away while they
fall behind, up to 40 either way, and it shrinks as expectations catch up.

Taxes, your head of state's interest group and timed modifiers count as usual,
so with a steady standard of living you sit near 70 plus those, a boom takes you
to or near 100 even under heavier taxes, and a deep slump drops you toward
Unstable Government. Radicals and loyalists from changes in living standards
double as well, so a falling standard of living turns on you fast.

### Who polices

The base-game Policing group decides who provides ordinary law enforcement, who
pays for it and whom it answers to. Local Police Force is town and county
constables under local notables, Dedicated Police Force a national
professional force, and Militarized Police Force a national police run along
military lines. The mod adds Private Policing, where licensed firms do most of
the work, hired and directed by property owners, businesses and residents'
associations. All four police laws keep the Ministry of Public Safety, so
switching between them keeps its investment.

| | Private Policing |
|---|---|
| Available | From Computer Networks, with Laissez-Faire or Interventionism; not in a Council Republic |
| Ministry of Public Safety | Costs 40% less bureaucracy, as base-game Private Schools and Private Health Insurance do for theirs |
| Each Ministry level | Upper strata +0.25 standard of living, middle strata +0.15; the Ministry's turmoil reduction is halved, to 5% a level; under the Full Demographics rule deaths from accidents and violence −2% a level, against a Dedicated Police Force's 3%; Services output −1% |
| Also | Trade Unions −10% political strength; Labor Movement pop attraction +15%; Legislative Override Capacity −0.5 |

Protection follows money. In every state the wealthy districts are guarded
and the poor ones are not, so the upper and middle strata live better while
turmoil, which comes from the poor, is held back only half as well. Owners pay
for their guards: each Ministry level takes 1% of the country's Services
output, so Services cost more for the Urban Centers' customers, mostly the
better-off. Guards break strikes, which costs the Trade Unions strength and
feeds the Labor Movement, and a force that answers to its clients is harder
to turn on the legislature (see [Forceful Legislation](#forceful-legislation)).

Only Corpocrat leaders, the pro-slavery movements and a custom religion's
Corporate Rule favor Private Policing. Market liberals and plutocrats are
indifferent. Socialists, social democrats, radicals, humanitarians,
egalitarians, paternalists, patriots, jingoists, fascists, integralists and
authoritarians oppose it, and anarchists and communists strongly oppose it. The
AI enacts it only under a Corpocrat ruler. A country that loses its market
economy or becomes a Council Republic moves to Dedicated Police Force, keeping
its Ministry's investment.

Two amendments adjust a police law without replacing it (see [Amendments to the
mod's laws](#amendments-to-the-mods-laws)). Corporate Security Powers gives
companies police powers in their own mines, mills and company towns beside a
public force, from Corporate Charters on. Interest groups take the same stance
on it as on Private Policing, so until Corpocrats appear (Mutual Funds) it
depends on the Industrialists, who sponsor it whatever their leader; the Guards
at the Mill Gate event offers it during the debate.

Civilian Oversight sets up review boards for complaints against police officers
and licensed firms, from the Civil Rights Movement technology on, and interest
groups judge it as they judge Guaranteed Liberties; the Who Watches the Watchmen
event offers it during the debate. It pays most where many pops are Second-Rate
Citizens or face Open Prejudice.

### Who inherits

The Inheritance group decides who inherits an estate. Interest groups judge
the inheritance law in force for as long as it stands, so a group that dislikes
yours loses approval the whole time. Every reform movement (liberal, radical,
socialist and land reform) opposes Primogeniture & Entail and grows more radical
while it stands, and the traditionalist movements defend it.

| Law | Available | Dynastic Wealth target | Also |
|---|---|---|---|
| Primogeniture & Entail | From the start | +30 | In farming states, birth rate (outside the Demographics rule's Full setting) and migration up; tax capacity −10%; local administration costs 10% less bureaucracy |
| Customary Inheritance | From the start | 0 | Tax capacity −5%; local administration costs 5% less bureaucracy |
| Forced Heirship | Egalitarianism | −25 | In farming states, birth rate and migration down; tax capacity +10%, Rural Folk +10% political strength |
| Freedom of Testation | From the start | +10 | Capitalists invest 10% more |
| State as Universal Heir | Command Economy | −50 | +200 authority, Bureaucrats +10% political strength; the upper and middle strata invest less |
| Possession by Use | Cooperative Ownership | −50 | Rural Folk and Trade Unions +10% political strength; the upper and middle strata invest less |

France starts with Forced Heirship, Britain and Japan with Primogeniture &
Entail, the United States with Freedom of Testation and every other country
with Customary Inheritance. A country that leaves Command Economy loses State
as Universal Heir and moves to Possession by Use if it now has Cooperative
Ownership, else to Forced Heirship if you have Egalitarianism, else to
Customary Inheritance; Possession by Use falls the same way.

**Dynastic Wealth** measures, from 0 to 100, how much of your wealth sits in
great family fortunes that pass down whole. It is not the Gini coefficient,
which measures how unequally this year's income is spread: a country can have
very unequal incomes and few great fortunes, or the reverse.

Each state keeps its own score, which moves 3% of the way to its own target each
year, and your country's figure is the states' average, weighted by where
property is held. A new law therefore takes about a generation to show: a
country that abolishes entail still has great houses twenty years later.

A state's target starts at 50. The inheritance law (the table above) and its
amendments move it by at most 50 either way together, and these laws move it
too, each listing its part among its modifiers:

| Laws | Raise the target | Lower the target |
|---|---|---|
| Economic System | Laissez-Faire +10, Extraction Economy +5 | Interventionism −5 |
| Antitrust & Market Structure | Freedom of Contract +5, Guilds and Chartered Monopolies +5 | Antitrust Enforcement −5, Regulated Utilities −5 |
| Health and schools | Private Health Insurance +5, Private Schools +5, Terakoya +5 | Public Health Insurance −5, Public Schools −5 |
| Intellectual property | Strict IP Protection +10, Traditional IP Protection +5 | None |
| Slavery | Colonial, Legacy and Debt Slavery +10 each, Slave Trade +5, whatever the number of slaves | None |

Land tenure, taxes on wealth, who owns the state's capital, how unequal incomes
are and how large its fortunes are also count. Financial Districts and company
headquarters employ their owners as a fixed partnership plus a few more a level,
so the larger a district or company grows, the fewer people own each level and
the richer each one is. Scale of Fortunes compares the property each owner in a
state's districts and private headquarters holds with the world's figure at the
start of the game: +4 for each doubling, at most +10, and −4 for each halving,
at most −5.

Once your banking cycle has started, the return on capital against growth moves
the target as well: twice the gap between your policy rate less inflation and
your economy's growth over about five years, at most 5 either way.

Some events move the score itself at once:

| Event | Change |
|---|---|
| War losses, a lost war that cost you a war goal, a winning revolution of the left or a banking crash | Down |
| A hyperinflation crisis | −5 each time it fires, and −5 more if you reform the currency |
| Land reform: Peasant Proprietorship or Collectivized Agriculture replaces Serfdom or Tenant Farmers | Up to −10 in a farming state |
| A banking cycle's Frenzy | +5 in every state, once a cycle |
| The state-owned share of a state's capital rises 10 points or more in a year, by takeovers or by building faster than private owners | Half a point down for each point, at most −10; the same gain when the share falls as far |
| Devastation | Down every year it lasts |

Your country's figure sets the political weight of great fortunes and how fast
speculation builds. Above 50, Great Family Fortunes strengthens the Aristocrats
and Capitalists and adds bubble pressure to the banking cycle, by 20% and 0.3 a
month at 80; below 50, Dispersed Wealth weakens both and takes bubble pressure
off, by 20% and 0.4 a month at 20. Concentrated wealth grows faster but crashes
more often; dispersed wealth grows slower but steadier. Each state's own score
does the rest in that state:

| A state's score | Modifier | Effect at 80 (or 20) |
|---|---|---|
| Above 50 | Concentrated Property | Aristocrats and Capitalists invest 20% more; political strength from wealth +20%; qualifications −20%; education access −10% |
| Above 50, in farming states | Land Hunger | Migration +30%, Land Reform movement support +25%, radicals +10%, scaled by the state's share of Peasants and Farmers |
| Below 50 | Dispersed Property | Political strength from wealth −10%; qualifications +10%; education access +10%; radicals −10% |

Every effect starts at 50 and grows with the distance from it, so a state at 65
gets half the table's figure. Past 80 or 20 it keeps growing: the concentrated
side to two thirds more at 100, the dispersed side, more slowly, to a third more
at 0. A state's modifiers update with its yearly count, so a war loss or an
event that moves the scores reaches them within a year. A capital full of
Financial Districts can carry Concentrated Property while your country as a
whole sits below 50.

The Inheritance group's description shows the score and where it is heading, and
the Wealth section of the [Demographics tab](08-states.md#demographics) shows
what sets the target. A state's Dynastic Wealth tile, on the state panel, shows
its own score and the modifiers it carries from it and from the inheritance law.
With the census off (the rule's Disabled setting) the tab is gone, but Dynastic
Wealth and all its effects still run and the group's description still shows the
score.

The farming effects follow the share of Peasants and Farmers in each state.
Under Forced Heirship, smallholders have fewer children so the farm is not split
again, and stay on their plots; under Primogeniture & Entail families are large
and the younger sons leave the land. Industrial states are hardly touched, so
the effect fades as you urbanize. Under the Demographics rule's Full setting the
census carries the birth effects instead: Forced Heirship's through family
limitation and Primogeniture's through late marriage (see [Reading the
figures](08-states.md#reading-the-figures)). States update once a year, so a new
law takes up to a year to reach them.

Four amendments adjust the inheritance laws (see [Amendments to the mod's
laws](#amendments-to-the-mods-laws)). Estate Duties and the Birthright
Endowment tax estates and pull the score down; Perpetual Dynastic Trusts push it
up; Undivided Farm Succession lets one heir take the family farm whole, which
switches off Forced Heirship's farming effects and sends the other siblings off
the land. A law's amendments leave with it. When you enact another law with
private estates, the debate events offer to carry an estate duty, the
Endowment or the farm rule over.

Once you have held a law for 20 years, its generation event can come, at most
once every 25 years: The Cadet Sons under Primogeniture & Entail, The Last
Division under Forced Heirship (one answer attaches Undivided Farm Succession),
The Founder's Will under Freedom of Testation, The Hidden Estates under State as
Universal Heir and The Empty Holding under Possession by Use. The Great Estates
for Sale comes after 15 years of an estate duty, and The First Cohort once, five
years after you attach the Birthright Endowment. At most one of them comes in a
year. Their answers move the score, a pop group or a modifier for up to ten
years.

With Biological Immortality, Posthumous Title asks whether a
person can outlive their estate. Recognizing continuity of title freezes
Dynastic Wealth where it stands, at a cost of 10% innovation and 10%
qualifications, and five years later the young who will never inherit
organize. Declaring legal death lets estates pass and strengthens the
Transhumanist movement for ten years.

Traditionalists, paternalists and the patriarchs favor Primogeniture & Entail.
Liberals and individualists favor Freedom of Testation. Reformers, social
democrats and agrarians favor Customary Inheritance and Forced Heirship, and
Bonapartists strongly favor Forced Heirship. Communists favor State as
Universal Heir, and anarchists Possession by Use.

### Law enactment events

The mod's laws have their own events at the enactment checkpoints, such as a
banking scare that helps financial reform or a new ministry struggling to find
staff. Several offer an amendment as the price of passage (see [Amendments to
the mod's laws](#amendments-to-the-mods-laws)).

The checkpoint decides what the choices can do. At an advance, every choice
helps the law. At a debate, one choice pushes the law and another gives ground
to its critics: the law loses 5% enactment success, and you gain something in
return, such as an interest group's approval or a few loyalists.
Turning an amendment down is that kind of choice. At a stall, every choice slows
the law, and you pick between a setback and a longer drag on its success.

### Forceful Legislation

When you start enacting any law, the **Forceful Legislation** event offers to
bypass the legislature, if your authority income covers the cheapest option.
What it allows depends on your **Legislative Override Capacity**, summed from
your laws, your institutions and a few technologies and power bloc principles.
The [Nation tab](01-introduction.md#the-nation-tab) shows it with every source.

Among the laws, Autocracy and Single-Party State give 3, Algorithmic Governance
2 and Unitary State 1; Universal Suffrage, Liquid Democracy, Anarchy and
Traditional Vassalage take away 3, and Guaranteed Liberties, Devolved
Administration and Communal Administration 2. Among the courts, Executive
Tribunals give 1 and Algorithmic Jurisprudence 2 under Algorithmic Governance;
Constitutional Review takes away 2 and Judicial Supremacy 3.

Establishing the Ministry of Thought Control adds 2, and the ministries of
Propaganda and of Intelligence and Security 1 each. The Policing laws count too,
from −0.5 for No Police and Private Policing to +1 for a Militarized Police
Force, and the Civilian Oversight amendment takes away 0.5. Each level of
investment adds a fraction more: 0.4 in Thought Control, 0.2 in Propaganda and
0.1 in the Ministry of Public Safety, the base game's Law Enforcement
institution under its new name.

Below 0, the event never appears, and each stronger option also needs authority
income above its own cost.

<!-- screenshot: the Forceful Legislation event with all three bypass options available -->

| Option | Needs capacity | Authority cost | Effect on the law | Lasting cost (fades over 5 years) |
|---|---|---|---|---|
| Expedite the process with minimal intervention | 0 | 250 | +10 amenability, +5% enactment success, a quarter fewer stalls | Interest groups in opposition −1 approval, capacity −1 |
| Push the law forward decisively | 2 | 500 | +25 amenability, +15% success, half the stalls, one more setback allowed, 20% faster | Opposition −3 approval, −5 legitimacy, movements radicalize more, capacity −2 |
| Force the law through, consequences be damned | 4 | 750 | +50 amenability, +25% success, three quarters fewer stalls, two more setbacks, 35% faster, jumps one enactment phase | Opposition −5 approval, −10 legitimacy, more radicals, some upper-strata radicals at once, capacity −3 |

Each option also lowers Judicial Independence by 5, 10 or 20. That loss doesn't
fade: the score climbs back at its usual yearly growth. Under Constitutional
Review or Judicial Supremacy the law then goes to the courts, which may strike
it down (see [Laws on state power and
information](#laws-on-state-power-and-information)).

The authority cost fades out over five years too. More capacity makes it
cheaper: a few percent off from 2 (about 9% at 4), then 20% at 5 and half at 8.
Each use lowers your capacity for a while, so a country exactly on a tier's
threshold can use that tier once and must then wait.

## Ministries

Sixteen law groups each decide whether a ministry exists. A ministry is an
institution you invest in like schools or police. Its law sets a starting cap of
one to three levels, and later-era technologies raise the cap, most of them by
one level. The mod raises the ceiling on every institution, the base game's
included, from 5 levels to 9. A level costs 1 bureaucracy for each 100,000
people in your incorporated states, and at least 1. The base game charges at
least 10, so countries of under a million people pay less here.

| Ministry | Technology | Also needs | Each level of investment |
|---|---|---|---|
| Ministry of Foreign Affairs | International Relations | | +100 influence and +10% influence, faster relations changes, more leverage |
| Ministry of War | Wargaming | | More army experience and military research, +2% offense and defense, costlier military wages and goods, +5% training in the Command [skill](08-states.md#demographics) |
| Ministry of Commerce | International Exchange Standards | | +5% trade advantage, trade capacity and training in the Commerce skill |
| National Bank | Central Banking | not Traditionalism | Lower borrowing premium, larger gold reserves, better investment efficiency; see [Financial regulation laws](04-banking.md#financial-regulation-laws) |
| Ministry of Culture | Mass Propaganda | | +10% assimilation and conversion, cultural pull, cultural program funding; see [Cultural programs](11-influence.md#cultural-programs) |
| Ministry of Labor | Public Works Programs (pro-labor) or Marketing Research (pro-capital) | | Both raise the workforce ratio, pro-capital twice as much. Pro-labor weakens the political power of wealth and adds company workforce dividends; pro-capital strengthens it, lowers minimum wages and radicalizes movements slightly. The law itself moves attraction: pro-labor −15% Petite Bourgeoisie and +15% Trade Unions, pro-capital +10% Petite Bourgeoisie and Industrialists ([Expectations and interest groups](03-economy.md#expectations-and-interest-groups)) |
| Ministry of the Environment | Pollution Control | | −5% pollution and emissions, larger national parks, slightly lower extraction output |
| Ministry of Intelligence and Security | Mass Surveillance | | +4 intelligence capacity and one more covert operation slot |
| Ministry of Refugee Affairs | Civil Rights Movement | Any migration law except Closed Borders | Faster cultural acceptance, more mass migration |
| Ministry of Propaganda | Mass Media | Single-Party State, Secret Police (or a variant) or Outlawed Dissent | +100 authority and primary-culture fervor; the law also steadies war support through battles |
| Ministry of Science | Nuclear Weapons | | +5% research speed and training in the Science skill, professionals' political strength |
| Ministry of Thought Control | Television Broadcasting | Single-Party State, Secret Police (or a variant) or Outlawed Dissent | Loyalists every month; low electoral confidence hurts less |
| Ministry of Consumer Protection | Consumer Credit | Regulatory Bodies or Workers' Protections | +0.5 standard of living, lower mortality, production research, −10% opium plantation throughput a level |
| Ministry of Urban Planning | Urbanization | | Urban centers produce more and need less urbanization per level; +10% [migration crowding tolerance](08-states.md#raising-crowding-tolerance); faster recovery from devastation |
| Ministry of Religion | Mass Media | State Religion (or a variant) or Freedom of Conscience | +20% conversion, clergy political strength, acceptance of the state religion |
| Ministry of International Aid | Intergovernmental Organizations | | Strengthens the Ministry of Foreign Affairs, which also costs more; +0.15 UN Authority Target a level (see [What counts toward Policy](10-united-nations.md#what-counts-toward-policy)) |

Ministries take another name where it fits. The Ministry of War becomes the
Ministry of Defense once you have Combined Arms, and a Department of War or of
Defense in a presidential republic. The National Bank is a State Bank under
State-Owned Banking, and otherwise the Bank of England, the Bank of France, the
Bank of Japan, or in America the Bank of the United States (the Federal Reserve
from 1913).

Labor, Intelligence and Security, and Propaganda follow the form of government:
a council republic has a People's Commissariat of Labor, a Committee for State
Security and a Department of Agitation and Propaganda; a corporate state a
Ministry of Corporations, a Directorate of State Security and a Ministry of
Popular Culture; a presidential republic a Department of Labor and a National
Intelligence Agency. Propaganda is the Ministry of Guidance in a theocracy and
the Ministry of Information in a parliamentary or presidential republic.

The other ministries do the same by government, faith or country: a council
republic's Ministry of Science is an Academy of Sciences, an Orthodox monarchy's
Ministry of Religion a Holy Synod, and Britain's Ministry of Foreign Affairs the
Foreign Office. The laws keep their names, and a name changes no figure.

The Environmental Movement radicalizes while your Ministry of the Environment is
funded below its cap, or missing once you have researched the Environmental
Movement technology. The Anti-War Movement does the same over the foreign
affairs, international aid and refugee ministries (see [New political
movements](#new-political-movements)).

## Amendments to the mod's laws

Interest groups sponsor amendments to the mod's laws as they do for base-game
laws, and every one of them also comes with an event or another way into the
game: most are offered by enactment events as the price of passage, and most can
also be asked for later, on a law already in force (see [Amendment
petitions](#amendment-petitions)).

Fourteen amendments attach to base-game laws: the Spoils System, Corporate
Security Powers, Civilian Oversight, First Past the Post, Worker Board Seats,
Party-Led Unions, the Sanctions Act, the Common Currency Opt-Out, the three on citizenship (Naturalization by
Residence, Citizenship Through Service and Citizenship by Investment) and the three on schools (Tuition-Free
Higher Education, Guaranteed Places and Adult Education), and General
Mobilization, which you call with a decision in wartime (see [Modern
wars](13-military.md#modern-wars)). Under the Legislated
Tax Code rule's legislated settings the tax rates are amendments to the
Legislated Tax Code law, and only tax bills change them (see [Taxation
(experimental)](05-tax-code.md)).

| Amendment | Attaches to | Effect |
|---|---|---|
| Minority Script Preservation | Civic Monolingualism, State-Led Language Reform | Slower assimilation, less separatism |
| Language Requirement for Naturalization | Cultural, Assimilatory or Universal Citizenship, alongside Civic Monolingualism, State-Led Language Reform or Linguistic Purity | Faster assimilation, tighter migration. The A Test of the Tongue event offers it while one of those citizenship laws is enacted, sponsored by the Petite Bourgeoisie (or the Rural Folk) |
| Naturalization by Residence | Cultural, Assimilatory, Universal or Service Citizenship | A culture new to a state recovers its lost acceptance in about 20 years instead of 40. The Five Years at the Same Address event offers it while one of those laws is enacted, sponsored by the Intelligentsia (or the Trade Unions) |
| Citizenship Through Service | Sovereign Subjecthood, Racialized, Cultural, Assimilatory or Confessional Citizenship | Soldiers and officers have at least 60 acceptance. The Third Line of the Oath event offers it while one of those laws is enacted, sponsored by the Armed Forces |
| Citizenship by Investment | Racialized, Cultural, Assimilatory or Confessional Citizenship | Aristocrats and capitalists have at least 60 acceptance. The A Schedule of Qualifying Property event offers it while one of those laws is enacted, sponsored by the Industrialists |
| Sanctions Act | Mercantilism, Protectionism, Free Trade | Your [sanctions](09-diplomacy.md#sanctions-with-a-cause) cost no influence and stay in force until it is repealed |
| Common Currency Opt-Out | Fiat Money, Digital Currency | Your bloc's leader can't press you to adopt the [common currency](04-banking.md#the-monetary-union-principle-group); −5% influence. Only the leader grants it |
| Official Bilingualism | Multilingual Federalism, State-Led Language Reform | Weaker separatism, higher bureaucracy cost |
| National Champion Exemption | Antitrust Enforcement, Regulated Utilities | Company output up, general output slightly down |
| Worker Cooperative Preference | Antitrust Enforcement, Regulated Utilities | Trade Unions gain political strength, Industrialists lose it |
| Mandatory Minimum Sentences | Restorative or Rehabilitation-Focused Criminal Justice | Petite Bourgeoisie and Devout approval, fewer workers |
| Community Service Alternative | Punishment-Focused Criminal Justice | Intelligentsia approval, more workers |
| Corporate Data Access Exemption | Moderate Data Privacy, Strong Privacy Rights | Industrialists gain strength, technology spreads faster |
| Whistleblower Protection Act | Moderate Data Privacy, Strong Privacy Rights | +5 legitimacy, less authority |
| No-First-Strike Pledge | Humanitarian Regulations, Limited War | +5 diplomatic reputation; holds your nuclear doctrine at No First Use |
| Military Necessity Clause | War Crimes Forbidden, Humanitarian Regulations | Armed Forces approval, −5 diplomatic reputation |
| Small Donor Matching | Donation Limits, Publicly Funded Elections | +5 legitimacy, higher bureaucracy cost |
| Religious Exemption Clause | Any LGBTQ+ protection law | Devout approval |
| Environmental Grandfather Clause | Ministry of the Environment Established | Industrialist approval, 5% more pollution and emissions |
| Inflation Targeting Act | Central Bank Independence | Sets the central bank's mandate to Inflation Targeting, 12 months after it passes. The What the Bank Is For event asks for it or the Dual Mandate Act while the law has neither; the Industrialists sponsor it. See [Rate target, delegation and mandates](04-banking.md#rate-target-delegation-and-mandates) |
| Dual Mandate Act | Central Bank Independence | Sets the mandate to the Dual Mandate, 12 months after it passes. Offered by the same event and by the Central Bank Independence Debate; the Trade Unions sponsor it |
| Corporate Security Powers | Local, Dedicated or Militarized Police Force | Ministry of Public Safety costs 10% less bureaucracy; Trade Unions −10% political strength; Labor Movement pop attraction +15%; the sponsoring group gains 10% political strength. Not under Command Economy, Cooperative Ownership or Industry Banned. The Industrialists sponsor it, and so does any group that approves of Private Policing; the Guards at the Mill Gate event offers it |
| Civilian Oversight | Local or Dedicated Police Force, Private Policing | Ministry of Public Safety costs 10% more bureaucracy; Legislative Override Capacity −0.5; radicalism rises 10% slower for Second-Rate Citizen and Open Prejudice pops; −5% turmoil penalties; the sponsoring group gains 10% political strength. The Intelligentsia sponsor it, and so does any group that approves of Guaranteed Liberties; the Who Watches the Watchmen event offers it |
| Spoils System | Appointed or Elected Bureaucrats | The sponsoring group gains 15% political strength; tax capacity −10%. Groups in government sponsor it, and so does any group led by a Jacksonian Democrat. The To the Victor Belong the Spoils event offers it while either law is enacted, sponsored by the strongest group in government |
| First Past the Post | Landed, Wealth or Census Voting, Universal Suffrage, Anarchy | Interest groups join the two largest parties far more readily than any other (see [Two-party politics](#two-party-politics)); 25% less legitimacy lost to disagreement inside the government; −5 legitimacy. Members of the two largest parties sponsor it once those parties hold most of the clout, and on the same condition The Winner Takes All event offers it while a voting law is enacted |
| Worker Board Seats | Right to Associate, Sectoral Bargaining | Trade Unions +5% political strength; 5% fewer radicals from movements; companies build 5% less efficiently. No firm breaks a strike, and displaced workers find other work faster. From Modern Management Techniques; not under Command Economy, Cooperative Ownership or Industry Banned. Judged as Sectoral Bargaining; the Trade Unions sponsor it, and the A Chair for the Workers event offers it |
| Party-Led Unions | State-Controlled Unions under a Single-Party State | The Trade Unions' approval moves each month to the average of the other groups in government, by up to 10 points, up or down, so an unhappy ruling party has unhappy unions; 10% more radicals from movements. It lapses without the Single-Party State. Judged as Single-Party State; groups in government sponsor it, and The Names on the List event offers it while State-Controlled Unions is enacted |
| Estate Duties | Primogeniture & Entail, Customary Inheritance, Forced Heirship, Freedom of Testation | Dynastic Wealth target −30; no standing revenue. From Political Agitation; not with the Birthright Endowment. Interest groups judge it as they judge Graduated Taxation; the Death Duties event offers it |
| Perpetual Dynastic Trusts | Freedom of Testation | Dynastic Wealth target +30; Capitalists invest 10% more. From Globalization. Judged as Laissez-Faire; the Industrialists sponsor it, and The Trust That Never Ends event offers it |
| Birthright Endowment | Primogeniture & Entail, Customary Inheritance, Forced Heirship, Freedom of Testation | Dynastic Wealth target −20, since its duty pays the stakes; qualifications +10%, education access +5%, Laborers, Farmers and Shopkeepers invest 10% more; institutions cost 5% more bureaucracy. From Universal Basic Income. It levies the estate duty itself, so it replaces Estate Duties. Judged as Old Age Pension; the A Stake at Twenty-One event offers it |
| Undivided Farm Succession | Forced Heirship, Customary Inheritance | Dynastic Wealth target +10; ends Forced Heirship's farming effects, and in farming states the siblings who don't inherit leave the land. Judged as Peasant Proprietorship; the Rural Folk sponsor it, and the One Heir to the Farm event offers it |
| Suspension of Habeas Corpus | Statutory Courts, Constitutional Review | Suppression 25% cheaper; Judicial Independence ceiling −20%; −5 legitimacy. Only at war, and it lapses when the war ends. Judged as Secret Police; the Armed Forces ask for it |
| Judicial Elections | Statutory Courts, Constitutional Review | +5 legitimacy; Judicial Independence ceiling −20. Under an elected government. Judged as Universal Suffrage; offered while either law is enacted |
| Mixed Commercial Courts | Religious Courts, Executive Tribunals | Borrowing costs half a point less; ceiling +10; Devout −5% political strength. Judged as Free Trade; the Industrialists or Petite Bourgeoisie ask for it |
| Jury Trials | Statutory Courts, Constitutional Review | Ceiling +10; +3 legitimacy; suppression 10% costlier. Judged as Guaranteed Liberties; offered while either law is enacted |
| Military Tribunals for Civilians | Executive Tribunals, Statutory Courts | Suppression 15% cheaper; Armed Forces +10% political strength; ceiling −20%. Judged as Outlawed Dissent; the Armed Forces ask for it in unrest |
| People's Tribunals | Executive Tribunals under a Single-Party State | Suppression 20% cheaper; movements give 10% more loyalists; borrowing costs half a point more. It lapses without the Single-Party State. Judged as Single-Party State |
| Human-in-the-Loop Appeals | Algorithmic Jurisprudence | +5 legitimacy; ceiling +10; local administration costs 5% more; ends the override a captured court gives under Algorithmic Governance. Judged as Strong Privacy Rights; offered while the law is enacted |
| Tuition-Free Higher Education | Religious Schools, Public Schools | Universities +15% throughput; Wealth Concentration target −5; Schools cost 15% more bureaucracy, and some of the young start work later. From Civil Rights Movement. Judged as Public Schools |
| Guaranteed Places | Religious, Private or Public Schools, alongside Compulsory Secondary Education | 20% more Letters, Science and Mechanics training; people start work a year later; Schools cost 30% more. From Knowledge Economy, with Demographics on Full. Judged as Compulsory Secondary Education, and it ends with that law |
| Adult Education | Public Schools | Adults close 4% of each skill's gap a year instead of 2%, and more displaced workers find other work each month; Schools cost 10% more. From Television Broadcasting. Judged as Public Schools |

The mod also changes one base-game amendment. Anarchy holds elections, so the
Tradition of Free Elections attaches to it as to the voting laws. Keeping
elections free under Anarchy builds toward the tradition, enacting Anarchy keeps
one you already hold, and the tradition no longer makes Anarchy harder to enact.

### Amendment petitions

Once a law has passed, an interest group can still ask you to amend it when your
situation gives it a case: the Armed Forces want the Military Necessity Clause
in wartime, the Industrialists the National Champion Exemption in a recession.
Attaching the amendment pleases the petitioners and angers its opponents, and
you can't repeal it for five years; refusing angers the petitioners. Each
petition has a yearly chance of 2.5% to 25% while you qualify, and after any
petition no other comes for five years.

With a few exceptions, an AI country repeals one of these, once it can, only if
the groups that dislike it hold more than half of its government's clout.

The three schools amendments don't wait for a roll: each is offered once as soon
as you have its technology and a law that takes it, and again after you change
your schools law. If you refuse, it comes back only as a petition. [Amendment
petition list](20-appendix-reference-lists.md#amendment-petition-list) gives
each one, what brings it on and its chance.

### Sunset clauses

Three enactment events can attach an amendment for a fixed term. When the term
runs out, the amendment lapses and a follow-up event asks what to do next.

| Amendment | Offered while enacting | Term | Expiry event |
|---|---|---|---|
| National Champion Exemption | Antitrust Enforcement or Regulated Utilities ("The Trust Question") | 10 years | The Champion's Decade Ends |
| Corporate Data Access Exemption | Moderate Data Privacy or Strong Privacy Rights ("The Privacy Bargain") | 3 years | The Grace Period Closes |
| Environmental Grandfather Clause | Ministry of the Environment Established ("The Grandfather Clause") | 10 years | The Phase-In Ends |

At the end of the term you make the clause permanent, costing legitimacy for a
few years and radicalizing some shopkeepers (for the National Champion
Exemption) or professionals (for the other two), or let it lapse, angering the
Industrialists. While the Environmental Grandfather Clause applies, its extra
pollution and emissions cancel one level of the new ministry's reductions.

## Collective Governance

Collective Governance is a governance principle in which nobody holds supreme
executive power: a body of equals governs, and its chair is first among equals.
It unlocks with Political Agitation and needs one of these Distribution of Power
laws: Landed Voting, Wealth Voting, Census Suffrage, Universal Suffrage, Liquid
Democracy, Single-Party State, Technocracy, Oligarchy, Organic Regulation,
Anarchy or Algorithmic Governance. Cooperative Ownership, which Anarchy needs,
is open to it as to a Council Republic. Under it you have 15% less authority and
laws pass 10% more slowly, but broad coalitions earn more legitimacy and
ideological incoherence costs less. The chair's interest group gets no
head-of-state legitimacy bonus.

What the body is depends on your Distribution of Power, expressed as an
amendment the game attaches and swaps whenever that law changes. You can't
repeal it, and the law's tooltip names it before you enact.

| Distribution of Power | Amendment | Effect |
|---|---|---|
| Any voting franchise | Direct Democracy | −10% enactment success; movements draw more support and are 50% more active, but enacting a law stirs its opponents and calms its supporters 75% less; wealth brings 25% less political strength; votes add legitimacy; one more agitator slot |
| Single-Party State | Collective Leadership | +25% coup resistance, which its modifier list doesn't show |
| Technocracy | Collegial Administration | Institutions change size 50% faster; decrees cost 25% more |
| Anarchy | Free Federation | −10% enactment success; movements draw 50% more support; passing a law a movement backs turns 50% more of its supporters loyal; bolstering a movement costs half | <!-- style: allow ai-vocab -->
| Oligarchy or Organic Regulation | Patrician Council | Aristocrats and capitalists gain 15% political strength |
| The same, holding Lazio with Latin revived by State-Led Language Reform | Senatorial Republic | Aristocrats gain 20% political strength and officers 10%; 5% more prestige |
| The same, with your capital in Venetia, or on a coast with a level 5 Ministry of Commerce | Serene Republic | Capitalists gain 20% political strength and aristocrats 5%; 5% more trade advantage |
| Oligarchy with Traditional Vassalage, Polish or Lithuanian or holding Mazovia and Lithuania | Golden Liberty | Aristocrats gain 30% political strength; 5 more legitimacy; −5% enactment success |
| Any voting franchise, with a Federal System or Devolved Administration and Multilingual Federalism | Cantonal Assembly | As Direct Democracy, but movements draw half as much extra support and activity, with no agitator slot; −15% enactment success; 10% more resistance to foreign support for separatists |
| Algorithmic Governance | Algorithmic Commons | Wealth brings 25% less political strength; political movements are 10% less active |

Under Direct Democracy and Free Federation, a law needs a political movement
behind it to pass at a normal pace. A movement adds its support to the
enactment success chance of the laws it backs, so a law a large movement carries
more than makes up the 10%, and a law no movement cares about passes slowly. If
it has little support among the interest groups in government, it can't start
at all.

## New government types

These follow from the governance laws above. Each Collective Governance
amendment brings a government type of the same name, from a Direct Democracy led
by a Speaker to an Algorithmic Commons led by a Steward. Neocameralism makes you
a Corporate Democracy, Corporate Syndicalism or Corporate Autocracy, led by a
Director, and Algorithmic Governance on its own makes you an Algorithmic
Directorate. [Government type
list](20-appendix-reference-lists.md#government-type-list) gives every type with
its conditions and ruler title.

## Ideologies, parties and movements

The mod adds ideologies, three parties and seven political movements, and gives
many base-game ideologies stances on the new law groups. Every ideology with a
view on a law group also states one on each law the mod adds to that group, so a
group that dislikes the current law doesn't back a new law it has no view on.

### Who backs whom

Base-game interest groups pull on a pop by its job, wealth and literacy. The mod
adds where the pop lives and how it is treated:

- **Education.** Once Letters and Science (see [Demographics](08-states.md)) pass
  1, clerks, officials, engineers, academics and clergy lean to the Intelligentsia,
  more in better schooled states. Workers in other jobs lean to the Petite
  Bourgeoisie, most in the states schooling has passed by.
- **Equal rights.** After Human Rights, pops short of full acceptance flock to
  any group that approves of Minority Rights Protection, up to four times as
  strongly. That is usually the Trade Unions and the Intelligentsia. The pull
  fades as their acceptance rises.
- **Clergy.** Literate pops back the Devout more in states with more clergy for
  their workers than the country has as a whole, and less in states with fewer.
  Clergy employed by manor houses don't count.
- **Church and state.** Under Total Separation the Devout draws followers of every
  faith, where other countries limit it to the state religion's. A colonial administration
  keeps the base game's rule.

### New ideologies

| Ideology | Held by | Appears |
|---|---|---|
| Environmentalist | Leaders | From Pollution Control; strongly wants a Ministry of the Environment |
| Multiculturalist | Leaders; also added to the Intelligentsia | Leaders once a Civil Rights Movement exists; the group ideology with the Civil Rights Movement technology |
| Inclusive Multiculturalist | Leaders | As Multiculturalist, after the Sexual Revolution; adds LGBTQ+ rights |
| Anti-Colonialist | Leaders; also added to the Trade Unions and Intelligentsia | With the Decolonization technology; opposes colonial laws |
| Optimist Transhumanist | Leaders | From Brain-Computer Interfaces; favors augmentation, open genetics, Automated Bureaucracy, Algorithmic Governance and Liquid Democracy |
| Corpocrat | Leaders | From Mutual Funds, mostly Industrialists; favors Neocameralism, Contracted Administration and Private Policing |
| Islamic Inheritance | The Devout in Sunni and Shiite countries | From the start; favors Customary Inheritance and Forced Heirship |

Interest-group leaders, commanders and politicians are more often women under
Protected Class, the higher LGBTQ+ Rights laws and related technologies.

### The three new parties

| Party | Technology | Draws |
|---|---|---|
| Green Party | Environmental Movement | Intelligentsia and Rural Folk, environmentalist, pacifist and reformist leaders; not the Industrialists or the far right |
| Populist Party | Social Media | Rural Folk, Petite Bourgeoisie and Devout, nationalist and reactionary leaders; not the left |
| Technocratic Party | Machine Learning | Industrialists and Intelligentsia, Corpocrat, transhumanist and market-liberal leaders |

All three need a voting franchise and take national names in some countries,
such as Die Grünen or Movimento 5 Stelle. Enacting a Single-Party State while
one of them is in the government lets you name it the one legal party, as you
can one of the base game's parties.

The base game's parties change their names as time goes on: Britain's Tories
and Whigs become the Conservatives and the Liberals, and Italy's Catholics the
Christian Democrats. Some names wait for more than the date. Australia's
socialists are the Labor Party once the Trade Unions join them. America's two
old parties trade names at the first election from 1932 on with the Trade
Unions on the liberal side, or from 1964 in any case. A name changes nothing
else about the party.

### What draws a group to a party

Every party has positions on some of fifteen issues, such as the franchise, church
and state, workers' rights, immigration and the environment. A group is drawn to
the parties that agree with it, by up to 15 affiliation either way. Its leader's
views count three times as much as the group's own, so a new leader can take the
group to another party: the Petite Bourgeoisie is Conservative by habit, but goes
Liberal under a Liberal leader and Socialist under a State Socialist. A Moderate has
no views, and leaves it to the group's.

The issue of the day is the one your political movements care about most. For a
year it counts extra, so a strong movement can turn a group near the line, the way
an environmental movement brings an Environmentalist's Petite Bourgeoisie to the
Greens. The party affiliation tooltip shows both lines and names the issue.

Members who disagree with their leader don't all follow. In each election campaign, a
group with at least 10% clout whose members prefer another party's positions lends that
party momentum, up to 0.2: more the larger the group and the wider the gap. A
Liberal leader may take the Petite Bourgeoisie to the Liberals, but its members still
help the Conservatives. A notice names the group and the party, and nothing moves
for good. A leader closer to the members ends it.

The more people vote, the more this matters: not at all under Landed Voting, a
quarter under Wealth Voting, half under Census Voting, and in full under wider
suffrage.

### Two-party politics

The First Past the Post amendment gives each seat to whoever tops the poll, so a
vote for a small party is wasted. While it is on your voting law, the two
parties whose members hold the most clout are big tents: +10 affiliation, less 1
for each group joining ahead, and the base game's party-size limit (about three
groups to a party) doesn't apply to them. Every other party gets −20. So every
interest group joins one of the two unless it dislikes both, taking the one it
fits better, and groups with no preference split between them.

A third party forms only around a group that fits it strongly. The party
affiliation tooltips show these lines. The two are re-ranked every month, so a
party that gains clout can take a major party's place at the next campaign.
Until two parties exist the amendment does nothing to parties.

Each major party is a broad coalition, so the government loses 25% less
legitimacy to disagreement inside it, and 5 legitimacy for the voters left
without a winning party. The United States starts with the amendment, and the
Confederacy gains it if the Civil War breaks out; it replaces the base game's
fixed two-party rule for American countries.

A law's amendments leave with it, so while you hold first past the post, a
change of voting law brings the Counting the Votes event, asking whether to keep
it. Keeping it puts it on the new law; declining adopts proportional
representation, and a later change of voting law won't bring it back. If you
move to a law without elections, the question comes when elections return, and
the same holds for a revolution that wins on a new voting law.

Once two parties hold most of the clout, other countries can adopt it through
The Winner Takes All event while a voting law is enacted, or the Two Parties Are
Enough petition. You can repeal it when legitimacy is high enough, as with other
amendments; the AI keeps it.

### New political movements

| Movement | Forms when | Wants | Notes |
|---|---|---|---|
| Environmental Movement | Pollution Control researched and no Ministry of the Environment | A fully funded Ministry of the Environment | See [The Environmental Movement](15-climate.md#the-environmental-movement) |
| Civil Rights Movement | Civil Rights Movement technology, or Cultural Unity at tier III or higher in your power bloc | Universal Citizenship and Affirmative Action | Strongest among discriminated pops |
| Anti-War Movement | Anti-War Movement technology | Pacifist policy; its leaders may be Anti-Colonialist | Grows with casualties and while at war; never starts a revolution or secession, and never disbands |
| Transhumanist Movement | Brain-Computer Interfaces researched, without Unrestricted Augmentation | Unrestricted Augmentation | Radicalized by Human Purity and bans on genetic modification; never disbands |
| Technocratic Movement | Central Archives researched, without Technocracy or Algorithmic Governance | Technocracy | Less likely to form unless the Technocratic political model holds a large share of world culture or the leading cultural power runs it (see [Political models of the world](11-influence.md#political-models-of-the-world)); disbands once either law passes |
| Corpocratic Movement | Corporate Charters researched, without both laws it wants | Neocameralism and Proprietary Citizenship | Strongest among capitalists; less likely to form unless the Corpocratic political model is strong, as with the Technocratic Movement; disbands once both laws pass |
| Pan-Religious Movement | Pan-Nationalism researched, and a faith is at least a tenth of your people and of two other countries' people (one movement for each such faith, the state religion included) | State Religion, Religious Schools and Theocracy | Grows among the faith's poor and clergy and where the faith is discriminated against, and by half again while a country with the faith as its state religion is at war with you or is your subject; disbands below 5% of your people or once the faith is no longer spread. Its organization is described in [The National organization](07-social-movements.md#the-national-organization) |

The Anti-War and Transhumanist Movements bring events of their own. The Anti-War
Movement's come mostly in wartime: Draft Resistance, Veterans Speak Against the
War, Peace Rally Fills the Capital, and War Profiteering Exposed, which needs a
military industry building of level 3 or more. The Transhumanist Movement's
arrive with augmentation technology: Neural Implant Human Trials, The
Augmentation Divide, The Biohacker Underground and The Digital Consciousness
Debate.

The social-movement journal entries (civil rights, digital rights and others)
are separate systems, described in [Movement journal entries at a
glance](07-social-movements.md#movement-journal-entries-at-a-glance).

## Rebellions

A political movement that is angry enough to fight, but not strong enough for a
civil war, can start a rebellion in the countryside where its people live,
unless the Rebellions and Proxy Warfare game rule is off. Peoples, faiths,
national causes, farmers and the radical left and right do so; reform movements
don't.

The movement needs 60% Activism, or 50% and an organization at the [Armed
stage](07-social-movements.md#militancy-and-the-four-stages). An organization
that isn't Armed keeps its movement from rebelling. Each half year is one
chance, higher with more Activism and in mountains and forests. A country has at
most two rebellions at a time.

The Rebellion journal entry shows the **Ground Held** by each, from 0 to 100, and
where it is heading. Activism, the organization's armed wing, hard ground and
help from abroad raise it. Its states build and produce less, and from 40 it can
spread to a neighboring state and cut its states off their
[power grids](03-economy.md#power-grids). You choose one of four answers for each
rebellion, and the entry forecasts under each where things stand in two years:
Goes on, Calms down, Beaten or Civil war.

| Answer | What it does to the rebels | The movement's Activism over two years | Yearly cost |
|---|---|---|---|
| Hold the Towns | Waits for them to tire, which starts after the third year | No change | None |
| Columns | Takes ground back at once, by the Army's Reach | +18% | Up to 2% of GDP |
| Guarded Villages | Takes ten months to build, then pushes hardest and stops half the help from abroad | +10% | Up to 4% of GDP, and farms and plantations there make 20% less |
| Relief | Leaves the fighters alone and takes away their cause | −25% | Up to 3% of GDP, and 50 authority |

The money is in proportion to the share of your people living in the rebel
states. The **Army's Reach** compares your army with the people there, and a war
elsewhere halves it. Columns suit a small rebellion or a large army, and Guarded
Villages one that Columns can't beat. Relief suits a movement you can still calm.
Since the fighters come from the movement's organization, a Sweep or terms for it
weaken the rebellion too.

A rebellion ends beaten when it holds 10 or less for three months after its
first year. Its people go home when Activism stays under 40% for six months. At
100% Activism the movement starts its civil war, with better fighters the more
ground it held. After any end, its states and its movement rest for five years.

Columns and Guarded Villages also bring a Long Campaign: each point costs 1
legitimacy and helps the peace movement. It starts at 3 points and grows by 2 a
year, up to 12, and by half more when the rebels are overseas. How much people
see of the fighting halves it or adds up to half ([War in the
News](13-military.md#war-in-the-news)).

### Garrisons for unwilling land

A state that rebelled, or that you took in a war, needs a **garrison**: a
government building of 1,000 soldiers and officers a level, whose wages,
weapons, food and clothes you pay for as long as it stands. Land bought or
released into your hands needs none. The Rebellion entry lists each state's need
and has a Standing Order, on by default, that builds what is needed and takes
down what isn't.

A new conquest needs up to 10 soldiers for every 1,000 **unwilling people**,
those with less than 60 acceptance, counted by how far short they fall. The need
fades over twenty years to a fifth or less and then stays, until fewer than
10,000 are unwilling. Raising acceptance ends it sooner. How hard the state
[resisted](13-military.md#resistance-in-occupied-land) sets where in that range
a conquest begins.

Garrisons take up your newest infantry weapons by themselves. Better weapons cost
more and hold more people, four times as many with Robotic Soldiers as with none.
What counts is your weapons against those of the country that lost the state, so
an equal's land needs the full number in any era and a backward country's far
fewer.

A state without the garrison it needs is more likely to rebel, its movement
rises at a lower Activism, and the rebels start with more ground. A full one does
the opposite, and its soldiers count double for the Army's Reach. You can also
build garrisons ahead of trouble in any state.

## Modern election events

During an election campaign, countries with elections draw from 35 extra events,
from radio broadcasts and war heroes through televised debates to deepfakes,
microtargeting and space-colony voters. Each needs its own technology, from Mass
Propaganda for the earliest through Television Broadcasting and Social Media to
Generative AI and Space Colonization for the last. Single-party states never get
them. They share the base game's pacing (one election event every three months
at most), and each fires at most once every 20 years. Most options shift
momentum between the governing and opposition parties or trade loyalists,
radicals or a temporary modifier. Your laws, such as an unregulated internet or
strong privacy rights, decide which option the AI favors.

## Heir Education

With the Heir Education rule on, a monarchy with an heir gets the Heir Education
journal entry. Each month every focus you set has a 3% chance of advancing its
track, and when the heir comes of age the tracks become traits, an ideology and
an interest group.

<!-- screenshot: the Heir Education journal entry with one trait focus, one ideology focus and one mentor focus active -->

### Heir Education focuses

You can run one focus from each track at once, and each running focus costs 100
authority.

| Track | Choices | Who approves and who objects |
|---|---|---|
| Skills | Administrative Focus, Diplomatic Focus, Military Focus | Industrialists, Intelligentsia or Armed Forces approve their own focus; another group objects |
| Ideology | Progressive Tutors, Conservative Tutors | Intelligentsia and Trade Unions against Devout and Landowners |
| Faction | Radical Mentors, Moderate Mentors, Regressive Mentors | Radical: Intelligentsia, Rural Folk and Trade Unions against Landowners and Devout; Regressive: Landowners, Devout and Rural Folk against Intelligentsia and Trade Unions; Moderate: Industrialists, Petite Bourgeoisie and Armed Forces, and nobody objects |

Three special courses open to a few monarchies, in place of a skill focus:

| Course | Needs | What differs |
|---|---|---|
| Grand Tour (diplomacy) | Ministry of Foreign Affairs, amicable relations with two great powers | Lessons cost no innovation, but the tour takes 50 influence while it lasts |
| Cadet Corps (command) | Professional Army and the Ministry of War | After one lesson, an even chance that the heir joins the Armed Forces |
| Classical Examiners (administration) | Confucian state religion or a Sinosphere culture | A slow heir never wastes a lesson; the Intelligentsia approve |

Each successful skill lesson also lowers innovation by 10% for 30 days. Every
heir has a hidden intelligence from 1 to 5: a bright heir sometimes gains two
points from one lesson, a slow one sometimes nothing, and the status line says
"a quick study" or "struggles to grasp concepts". An heir of 15 or older starts
with one to three points in each skill. Three events can interrupt: A Promising
Pupil, A Difficult Student and Foreign Correspondence, which needs an ally.

### How the education resolves

The education ends when the heir is an adult and at least a year has passed
since the journal entry began, or after 18 years. If the heir dies or changes,
the tracks reset at the next monthly check, and the focuses switch off along
with their Authority cost; set them again for the new heir.

| Points in a skill | Terrible | Poor | Average | Skilled | Exceptional |
|---|---|---|---|---|---|
| 0 | 35% | 30% | 25% | 8% | 2% |
| 1–2 | 15% | 25% | 35% | 20% | 5% |
| 3–4 | 5% | 15% | 30% | 35% | 15% |
| 5–7 | 2% | 5% | 18% | 45% | 30% |
| 8 or more | 0% | 2% | 10% | 38% | 50% |

The tutors' net lean sets the heir's ideology.

| Tutors' net lean | Possible ideologies, likeliest first |
|---|---|
| Strong progressive (4 points or more) | Reformer, Liberal, State Socialist, Humanitarian, Radical, Communist or Vanguardist; rarely Moderate |
| Light progressive | Reformer, Liberal, Humanitarian or State Socialist; often Moderate |
| None | Usually Moderate, sometimes Reformer, Traditionalist or Liberal |
| Light conservative | Royalist, Traditionalist, Authoritarian or Theocrat; often Moderate |
| Strong conservative (4 points or more) | Royalist, Traditionalist, Authoritarian, Theocrat, Ethno-Nationalist or Jingoist; rarely Moderate |

Strong progressive tutoring can raise a Radical, Communist or Vanguardist, an
heir who may want to abolish the monarchy they inherit. Each heir has an 8%
chance to rebel and take the opposite lean.

Only ideologies your country can have are rolled. Reformer needs Egalitarianism
and is no longer possible once you have Feminism; Radical also needs
Egalitarianism, Liberal needs Democracy, State Socialist and Communist need
Socialism, Vanguardist needs Political Agitation, Humanitarian needs Feminism
and Ethno-Nationalist needs Pan-nationalism. France never gets a Royalist or
Traditionalist heir, and countries with a strong republican tradition never get
a Royalist. Until you have Democracy or one of those other technologies,
progressive tutoring can only produce a Moderate, at the full Authority cost.
Conservative tutoring always has outcomes, since Authoritarian, Theocrat and
Jingoist need nothing.

The strongest mentor faction picks the heir's interest group.

| Strongest mentors | Interest group |
|---|---|
| Radical | Trade Unions, Intelligentsia or Rural Folk |
| Moderate | Industrialists, Petite Bourgeoisie or Armed Forces |
| Regressive | Landowners, Devout or Rural Folk |
| None | Random |

The first group listed is the likeliest, at 35–40%; the other two are about
30% each.

### Aptitude traits

Aptitude traits rate a character's administration, diplomacy and command on five
tiers each. A good administrator as ruler raises bureaucracy, tax capacity and
legitimacy, a good diplomat prestige, influence and reputation, a good commander
army morale, experience and Armed Forces support; a poor one does the reverse.
Every tier except the middle one also changes the character's popularity. The
middle tier has no effect.

| Tier | Administration | Diplomacy | Command |
|---|---|---|---|
| 1 | Terrible Administrator | Terrible Diplomat | Terrible Commander |
| 2 | Poor Administrator | Inept Diplomat | Inept Commander |
| 3 | Average Administrator | Average Diplomat | Adequate Commander |
| 4 | Skilled Administrator | Skilled Diplomat | Skilled Commander |
| 5 | Exceptional Administrator | Master Diplomat | Military Genius |

With Heir Education on, rulers and heirs have aptitude traits. Heirs in
education earn theirs; any other ruler or heir without them is rolled once a
year, usually at the middle tier or below, with generals and admirals rolled
higher for command. A ruler who leaves power loses the traits and gets the same
ones back on returning. The Universal Aptitude Traits rule gives them to every
adult character instead, with or without Heir Education.

## Custom religion creator

With the Custom Religion Allowed rule, a player country (never the AI) gets the
Create New Religion journal entry. A founding takes about 10 to 20 years, and a
country can found one faith a game. Choices are free to change until you commit.

First choose where the faith comes from, then the tradition it belongs to:
Christian, Muslim, Judaism, Eastern, Animist, Buddhist or Custom.

| Origin | Gives | Costs |
|---|---|---|
| The Ruler's Revelation | 15% more authority from the break, while this ruler reigns. A popular ruler speeds preaching. | 10 legitimacy until settled. Readiness drops by 25 if the ruler is gone before the break. |
| A Prophet | A character who speeds preaching, then leads the Devout. | The Devout have 25% more political strength, and the prophet has an ideology of their own. |
| A Popular Movement | Conversion is 50% faster, and legitimacy is 5 higher once settled. | 10% of authority until settled. |
| A Reform from Within | No exiles, and half the radicals at the break. | You must keep the old tradition, and the Devout keep one old ideology. |
| A Learned Society | 2 approval from the Intelligentsia until settled, and half the loss of relations abroad. | Preaching is slower, and conversion is 25% slower. |

A monarch who founds a faith by revelation within the old tradition gets Royal
Supremacy instead: 8% more authority, which heirs keep while the monarchy lasts,
but twice the loss of relations with the old faith's protector.

Next commit to three doctrines, at most one per category (economy, society,
governance, outlook), such as Divine Wealth, Imperial Cult or Pacifism. Until the
faith is settled, each pleases one interest group, angers another and helps a
political movement. Each origin favors some doctrines and sits awkwardly with
others, as the buttons show.

Readiness then grows from 0 to 100. It measures how prepared the government is
to make the new faith official. It gains 3 a month before adjustments, and always
between 1 and 8. Freedom of Conscience, doctrines an active movement shares and
favored doctrines speed it. A state church, State Atheism, unhappy Devout out of
government, awkward doctrines and leaving the old tradition slow it.

From 50 Readiness you can prepare the break: choose three traits for the Devout,
one each for the loyal, happy and unhappy approval levels and each matching one of
your doctrines, and one of 32 names, such as Neohellenism, Religio Romana or
Church of the Sacred Machine. Create New Religion then makes the faith your state
religion. Your ruler and heir convert, with a tenth of your capital's population
and 3% of every other incorporated state's. The Devout take the faith's name,
doctrines and traits, and their leader and agitators are exiled, except your
ruler, heir, generals and admirals. Below 100 Readiness, 1% of old believers
become radicals for every 5 points short.

The last choice before the break is what happens to the old faith's property. The
money scales with GDP and the old faith's share of the population. It is halved
under Freedom of Conscience and quartered under Total Separation or State Atheism.

| Property | Gives | Costs |
|---|---|---|
| Sell it to the gentry | 3% of GDP at once. For ten years the Landowners have 3 more approval and a fading 25% of political strength. | 10% of old believers become radicals. Reconciling costs double. |
| Keep it for the state | 1% of GDP at once and 0.25% a year for ten years, with 5% more authority. | 10% of old believers become radicals. The Landowners lose 2 approval. |
| Give it to the new faith | Conversion is 50% faster, and the Devout have 5 more approval for ten years. | 7% of old believers become radicals. |
| Leave it alone | Half the loss of relations abroad. | Conversion is 50% slower. 2% of old believers become radicals. |

Countries that share the old faith lose up to 40 relations with you, and those that
share only its tradition up to 25. Staying within the tradition costs less than
leaving it, and countries with Freedom of Conscience or a separated church mind
least. The old faith's protector (the Papal States for Catholics, otherwise its most
prestigious country with a state church) then asks for an accord. Signing returns
half the lost relations and halves conversion. Refusing gives 5% prestige for five
years, but the protector backs your old believers and conversion slows by 25%. A
member of a Religious power bloc led by the old faith leaves the bloc if it refuses.

Each origin has its own events, one while you preach and usually one after the
break. A prophet asks for the Devout in government or for a state church law: a
promise kept within two years speeds the founding, and a broken one costs the
Devout's approval. The old clergy may offer a reform a compromise that ends the
founding for a smaller reward, and a learned society's faith converts slowly until
you pay for schools or officials to spread it.

After the break, about 0.5% of everyone still outside the faith converts each
month, faster under a state church and slower under laws that separate church and
state. The founding ends in one of three ways:

- **National faith**, when half the country follows: 10% more prestige and
authority. On Hallowed Ground it gives 12% more prestige, 5% more authority and
10% more cultural pull instead, while you hold the land the faith is named for:
Lazio for Religio Romana, Attica for Neohellenism, Lower Egypt for the Kemetic
Revival, Fars for the Mazdaist Restoration and Uliastai for the Eternal Blue Sky.
- **Plural settlement**, your choice from a quarter of the country: 5% more
prestige and fewer radicals from political movements, and the conversions stop.
- **Reconciliation**, your choice at any time: the old state religion returns, the
Devout get their old ideologies and traits back, half the lost relations return,
you repay what you took from the old faith, and you lose 20 legitimacy for five
years.

## State Collapse

The State Collapse journal entry appears when your average standard of living
falls below 5 and starts counting 52 weeks below 4. If the count runs out, the
state fails:

- Every state loses its barracks, naval administrations, naval fortifications,
naval logistics centers, military bases, ports, railways, universities and
government administrations.
- Every institution and ministry is abolished, and your migration law becomes No
  Migration Controls.
- You get Failed State for ten years, fading as it goes: no resistance to
foreign leverage, the governing interest groups lose half their attraction, and
subsistence farms produce twice as much.

An event, The State Collapses, reports each collapse and lists what was lost.
The count then starts again. A second collapse restarts Failed State's ten
years; it does not add a second one. Raising the average standard of living to
4 or more stops the count, and it restarts from zero if living standards fall
again. Decentralized countries are exempt.

## New decrees

The mod adds 17 decrees, one of them only under the Demographics rule's Full
setting. They cost authority like the base game's, 100 unless noted,
scaled by your rank.

| Decree | Unlocked by | Effect in the state |
|---|---|---|
| War Propaganda | War Propaganda | +5 war support a month |
| Political Patronage | Mass Media | Pops' political strength doubled |
| Bureaucratic Reform | Intergovernmental Organizations | Government administrations +25% throughput |
| Greenest Grass Campaign | Freedom of Movement power bloc principle, tier IV or higher | Large migration pull |
| Cultural Emigration Initiative | Cultural Unity power bloc principle | Violence against minorities |
| Pollution Control | Pollution Control | −50% pollution |
| Cultural Integration | | +5 cultural acceptance a year |
| Natalism Initiative | Mass Media | +15% birth rate |
| Medical Outreach (Demographics, Full only) | Medical Degrees | New medicine reaches the state faster; see [States and population](08-states.md#demographics) |
| Tax Breaks (50) | Keynesian Economics | −50% taxes, fewer radicals, more migration |
| Trade Reform | Containerization | +25% trade advantage and capacity, lower tariffs |
| Anti-Terrorism Campaign | Terrorism and Antiterrorism | Fewer radicals from movements, less turmoil |
| Promote Tourism | | Tourism industry +50% throughput |
| Encourage Emigration | Social Media | −50% migration pull |
| Subsidize Immigration | Public Works Programs | +50% migration pull, welfare payments |
| Arm Guerrillas | The Rebellions and Proxy Warfare game rule | +15 resistance when an enemy occupies the state; see [Resistance in occupied land](13-military.md#resistance-in-occupied-land) |
| Resettlement Recruitment Drive | A Settlement Authority | Resettlement draws settlers here first; see [States and population](08-states.md) |

War Propaganda works only while you are at war, and its +5 is multiplied by the
state's share of your population: in a state holding a fifth of your people it
adds 1 war support a month. Issue it in your most populous state.

## After a revolution

When a revolution wins, the winner carries on as the same nation and keeps what
the old government built. It keeps UN membership, seat and programs, the central
bank's gold and monetary settings, the banking cycle's position, nuclear
arsenals, space-race rewards and milestone progress, the arable-land bonuses
from farming breakthroughs, and under the Legislated Tax Code rule the tax code
with its passed bills and promises (under the Light Tax Code, its rates), and
the national climate policies in force. UN sanctions on the nation carry over
too. A Civil Rights Movement, Human Augmentation Debate, Morphological Freedom
Debate or Mental Health Crisis journal entry you already finished does not start
over.

Some things are still lost: policies switched on from journal-entry buttons,
such as banking tools, have to be switched on again, and history charts start
empty.

The colonial empire is the exception: the winner keeps the colonial programs you
were running while the Colonial Empire entry is open, Colonial Empire Solidified
and the path rewards of a finished empire, and the Imperial Federation and
Mandate System modifiers (see [Colonial empires and
decolonization](12-decolonization.md)).
