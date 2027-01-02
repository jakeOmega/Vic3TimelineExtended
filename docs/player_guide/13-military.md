# Military and war

The mod carries the army and navy through to era 13. It adds 25 battalion
types, two new unit groups (Heavy Tanks and Aircraft) and 19 ship types, and it
rewards armies that mix their arms. Military Bases fortify states against
invasion and missiles, several of the mod's systems feed war support, and
mobilization drives a sharp rise in ammunition demand. You can also bomb an
enemy from the air, arm the wars of other countries, and resist an occupier or
hold down occupied land.

Three game rules switch parts of this off. Strategic Air War covers the
bombing, and Rebellions and Proxy Warfare covers arms for other countries' wars
and Resistance in occupied land; both are on by default. The World War game
rule is off by default. With it on, great powers of opposed ideologies drift
into a global war and then settle the peace.

## Combined arms bonuses

Combined arms rewards army formations that field several kinds of battalion. It
starts when you research the Combined Arms technology (era 6, after Mobile
Armor), which also unlocks Armored Infantry and Combined Arms Marines.

Each month, and whenever you create a formation, recruit a general or finish
barracks, the game sorts each army formation's battalions into five groups:
Infantry (marines count as infantry), Artillery, Cavalry (including Light Tanks
and the mod's reconnaissance vehicles), Heavy Tanks and Aircraft. A group counts
as present when it makes up at least 5% of the formation. With two or more
groups present, the formation's general gets a trait for each group present, and
a sixth trait when all five are. The traits apply to the troops the general
commands.

| Trait | Earned by | Effect |
|---|---|---|
| Combined Arms: Infantry Screen | Infantry | +5% unit defense |
| Combined Arms: Fire Support | Artillery | +5% unit offense |
| Combined Arms: Reconnaissance | Cavalry | +1 maximum offensive battles |
| Combined Arms: Armored Spearhead | Heavy Tanks | +5% offense, +3% defense, −5% morale loss |
| Combined Arms: Air Superiority | Aircraft | +5% offense, +100% advancement speed |
| Combined Arms: Full Spectrum Dominance | All five groups | +5% offense, +5% defense, +1 maximum offensive battles |

The bar is low: a formation of 19 infantry and one artillery earns Infantry
Screen and Fire Support. A formation of a single group earns nothing however
large it is, and a formation without a general earns nothing at all.

![A general's traits with all six Combined Arms traits. The formation fields all five groups, so the general has Full Spectrum Dominance as well as one trait for each group.](images/combined_arms_full_spectrum.png)

## How much infantry an army needs

As in the base game, an army loses organization once its special battalions
outnumber its default ones. Infantry and marines are default units, and so are
the mod's Heavy Tanks, so the more armor you field, the less infantry you need.
Artillery, cavalry and aircraft are special.

From Combined Arms on, infantry and marines alone must also make up a minimum
share of the army, which falls as you research:

| Technology (era) | Infantry and marines, at least |
|---|---|
| Combined Arms (6) | 40% |
| Guided Missiles (7) | 30% |
| Network Centric Warfare (9) | 25% |
| Autonomous Weapons (11) | 20% |

Below the minimum, the army's general gets Too Little Infantry, which cuts
offense, defense and recovery. The penalty grows with the shortfall, up to −37.5%
offense and defense with no infantry at all, and is updated every month. The army
panel shows both shares above the list of battalions, in red when one is too low.

## Modern wars

Five base-game technologies double the draft by War Propaganda. Modern weapons take most of that away, because they need
fewer, longer trained soldiers, and they change how a front moves.

| Technology (era) | Conscription rate | Other effects |
|---|---|---|
| Precision Guided Munitions (8) | −40% | Won battles take 25% more ground |
| Network Centric Warfare (9) | −50% | Won battles take 25% more ground |
| Unmanned Aerial Vehicles (9) | −50% | +50% army defense |
| Autonomous Weapons (11) | −20% | +20% army offense |
| Swarm Technology (11) | none | +20% army offense |

The percentages add up with the base game's, so with the first three you draft
about 30% of what you could before them.

Drones favor whoever holds the ground, but only a country that has them. An
attacker with the same technology needs about a fifth more soldiers to win.

**Overwhelming force.** When your side's armies are more than five times as
strong as all your enemies' together and you have Precision Guided Munitions,
won battles take more ground, up to +300% at ten times their strength: enough
to win a whole state in one battle. The same
odds wear away what defending their own soil gives the other side.

**General Mobilization** calls up the rest. It is a decision while you are at
war, from Network Centric Warfare or Unmanned Aerial Vehicles, under
Professional Army, National Militia, Mass Conscription or Revolutionary Guard.
It adds an amendment to that law: +100% conscription rate, −10 legitimacy, −25%
migration attraction, and a weekly loss of war support. More conscripts also
means fewer workers. It ends with the war. You can end it sooner, but then you
can't call another for a year.

**AI defenders keep their armies.** An AI country fighting on its own soil
doesn't close barracks to save money, as it does in other wars, until peace or
until it goes bankrupt. Running it out of money is one way to shrink its army.

**AI armies shrink to what they can pay for.** An AI country that is deep in
debt and at peace closes the barracks it can't equip with its newest units. AI
countries also stop training early infantry, cannons and cavalry once they have
types three or more eras newer.

## New combat units

Every unit line runs past the base game's last tier, and the new units appear
in the upgrade options of the older units in their line, so you can upgrade
battalions in place. The base game's Heavy Tanks (Mobile Armor, era 5) move
from the artillery group to the new Heavy Tanks group, with lower stats than in
the base game, and aircraft form a group of their own.

Each group gains three to five units, from Armored Infantry and Propeller
Aircraft in era 6 to the Orbital Weapons Platforms of era 12 and the Utility
Fog Phalanx of era 13, and later units come in smaller battalions, down to 100
for the orbital ones. [Combat unit
list](20-appendix-reference-lists.md#combat-unit-list) gives each unit's
technology, era and battalion size.

Offense and defense climb steeply with each tier, but read them with the
battalion size. A battle weighs each battalion by its manpower as well as its
stats, so a 100-man orbital battalion carries less weight than its unit card
suggests. The reconnaissance vehicles occupy territory fast (+100% to +200%
occupation), and the new infantry and marines lose fewer provinces when pushed
back.

Their upkeep runs to tanks, aeroplanes, radios, electronic components and
industrial robotics, and launch capacity for the orbital units. Tanks, aircraft,
and the new artillery, cavalry and marines after Combined Arms Marines can't be
built under the Peasant Levies law.

**Conscripts are infantry.** From Guided Missiles on,
conscription centers raise only infantry or marines, and nothing more modern
than Armored Infantry and Combined Arms Marines. Artillery, reconnaissance
vehicles, tanks, aircraft and later infantry come from Barracks.

AI countries don't upgrade the conscript battalions they already have. Once a
year an AI country at peace removes each conscription center holding a
battalion three or more eras behind its own technology, and builds it again
with its current units. Your own conscripts are never touched.

## Barracks training methods

The Barracks' training methods go on past Mobile Warfare Tactics. Two raise the
training rate further, and three train more slowly in return for something else.
Training rate only matters while a battalion is below strength, so a slower
method costs little in peacetime. Switch back to a fast one before a long war.

| Method | Unlocked by | Training per level | What else it does |
|---|---|---|---|
| Officer Academies | Combined Arms (era 6) | 26 | 30% of the staff are officers. Academy Officer Corps raises the Armed Forces' political strength by up to 20% and their attraction by up to 10%, in proportion to the share of your regular battalions trained this way |
| Expeditionary Logistics | Predictive Logistics (era 8) | 10 | Cuts the base goods surcharge while the battalion is mobilized by a tenth. Mobilization options' own goods are unchanged |
| Neural Grafting | Bioenhanced Soldiers (era 12) and the Regulated Augmentation Market, Unrestricted Augmentation or Mandatory Augmentation law | 120 | Buys Drugs and Electronic Components, and raises its servicemen's mortality by 25% |
| Reserve Cadre | Public Works Programs (era 6) and the National Militia or Mass Conscription law | 12 | Each staffed level gives the state two reserve battalions. Each one raises the state's conscription rate and its conscription-center limit by enough for one more conscript battalion, so it still counts in a state already at the limit |
| Political Commissars | Mass Media (era 6) and the Single-Party State or Council Republic law | 20 | 5% of the staff are officers. Commissar Indoctrination raises attraction to the interest groups in government by up to 15%, in proportion to the share of your regular battalions trained this way |
| Regimental Chaplains | The Ministry of Religion, with State Religion or one of its variants | 20 | Chaplains in the Ranks raises attraction to the Devout by up to 10% and cuts morale loss by up to 5%, in proportion to the share of your regular battalions trained this way |

The national bonuses and the reserve battalions update once a month.
Expeditionary Logistics makes a short war you are winning a little cheaper, and
its slow reinforcement tells in a long one. Reserve Cadre suits a militia: its
conscripts cost nothing until you call them up. Few officers under Political
Commissars also means a weaker Armed Forces.

The AI mostly picks the method with the highest training rate it can use, so AI
armies move to Officer Academies and later Neural Grafting. A Single-Party
State or Council Republic AI prefers Political Commissars to Officer Academies,
and one with an established church and a Ministry of Religion prefers
Regimental Chaplains. The AI never picks Expeditionary Logistics or Reserve
Cadre.

### Logistics and naval staff

The base game gives an Army Logistics Center one level for every 10 supply your
battalions use, and a late battalion uses far more than the base game's: a DEW
Tank battalion's upkeep is about 50 times a Heavy Tank's. Four methods cut the
center's staff a level so that a late army needs about as many logistics workers
as a base-game one.

| Method | Unlocked by | Staff per level |
|---|---|---|
| Basic Logistics Center (base game) | | 100 |
| Computerized Logistics | Guided Missiles (era 7) | 15 |
| Predictive Logistics | Predictive Logistics (era 8) | 8 |
| Automated Supply Depots | Hypersonic Weapons (era 10) | 3 |
| Autonomous Supply Chains | Compact Fusion Reactors (era 12) | 2 |

A Naval Administration's staff are your sailors, so its one new method comes
late: Autonomous Ship Crews (Artificial Intelligence, era 12) runs ships largely
by machine, with 300 staff a level against 1,000. A fully staffed level still
gives 1,000 sailors. None of these methods buys goods, so the newest one is
always the cheapest. AI countries also remove Naval Administrations their fleets
no longer need, and from Battleships on they plan smaller fleets for their income
than in the base game, at most about twice the fleet they have.

## Ships and ship modifications

Nineteen ship types extend the navy from era 6, with escorts, submarines,
carriers, battle-line ships and troop transports in most eras: from the Fleet
Carrier and ASW Destroyer of era 6 to the Orbital Support Mothership of era 12
and the Antimatter Battleship of era 13. [Ship
list](20-appendix-reference-lists.md#ship-list) gives each ship's class, role
and technology, and the technology that makes it obsolete. The larger navies
name these ships from their own lists.

The Expeditionary Fast Transport is quick and carries little; the Expeditionary
Sea Base is slow and carries four times as much. The base game's late ships go
obsolete as their successors arrive: the Super Dreadnought with Bombing
Aircraft, the Troopship with Combined Arms, the Destroyer and Light Cruiser with
Sonar, the Submarine with Advanced Submarine Technology and the Aircraft Carrier
with Nuclear Energy.

The new battle-line ships and carriers need escorts. Their vulnerability is
high (Arsenal Ship 575, Hypersonic Missile Platform 680, Antimatter Battleship
800, Stealth Battlecruiser 290, Fleet Carrier 280, Nuclear Supercarrier 320 with
medium modules), and a fleet's screening must match its vulnerability before
the enemy stops singling them out and hitting them for extra damage. Plan on
about three escorts of the same era for each battle-line ship and two cruisers
for each carrier, or about two each once the screening technologies are in. The
screening utilities (Aegis Air Defense, Drone Complement) fit only escorts, and
DEW Point Defense cuts the carrying ship's own vulnerability without adding
screening.

In the ship designer, each new ship has its own armor, guns, propulsion and
range modifications in three tiers, sized to the ship as the base game sizes
its own: going from light to heavy modules buys about two-thirds more hull
damage, two and a half times the armor and a third more hit points, as it does
on a base-game ship of the same class.

As on base-game ships, each heavy modification needs a second technology, of
the ship's era or the next, mostly one that fits the slot: materials for armor,
engines or power for propulsion, supply for range, weapons for guns. [Heavy
ship modification
list](20-appendix-reference-lists.md#heavy-ship-modification-list) gives each
one.

Thirteen new utility modifications join the base game's. All but the Sonar
Suite and Underway Replenishment succeed an earlier utility on the same stat,
as Damage Control Teams succeed Fire Suppression and Composite Armor Plating
succeeds both: a successor arrives later, does more, costs more and can't be
fitted alongside what it succeeds.

The new ships don't offer Torpedo Nets or Searchlights. On a new ship with two
or three utility slots, protection (against hull and crew damage) and
countermeasures (against being hit) each keep to one slot, so two of either
can't be stacked. The four battle-line ships have three utility slots. [Ship
utility modification
list](20-appendix-reference-lists.md#ship-utility-modification-list) gives each
one's technology and effect, what it succeeds and the ships that mount it.

Hit chances in a late war depend on what is shooting at what. Battle-line ships
fire poorly at the new destroyers and submarines, as the base game's capital
ships do at torpedo craft, and the cruiser escorts carry point defense that
lowers the accuracy of every ship firing at them.

A countermeasure lowers accuracy further: an Antimatter Battleship hits a
Pulsed Laser Escort with nearly every shot, and misses a quarter to over half
of them once the escort mounts DEW Point Defense. Anti-Submarine Warfare takes
back most of the penalty against submarines, which then rely on Camouflage. The
new ships' own accuracy is close to the base game's, and naval technologies add
to it, so they still hit base-game ships with almost every shot.

Shipyards gain a Production Focus group that trades civilian hulls for naval
construction; its strongest setting, Wartime Mobilization, needs the Total War
law.

Naval Convoy Defense, an era 6 technology, has supply ships built in one week
instead of the base game's five. Their cost is unchanged, and so is the share of
ship construction your supply ship setting gives them, so you get as many a week
as before, each one sooner.

## Mobilization options

The mod adds 27 mobilization options, some in a new Training group. The new
transport and medical options join the base game's exclusive sets: a formation
picks one of Forced March, Truck Transport, Rail Transport, Air Transport and
Space Transport, and one of First Aid, Field Hospitals and Medevac Helicopters.
Many options can be chosen only while your market has the goods they consume for
sale.

Beyond transport and medicine, the options run from logistics that cut
attrition, through morale and combat gear such as Radar Equipment, Night Vision
Gear and Exoskeleton Suits, to terrain training from your power bloc's
principles and bioenhancement under the augmentation laws. [Mobilization option
list](20-appendix-reference-lists.md#mobilization-option-list) gives each
option's unlock and effect.

Entrenchment, the three terrain trainings, Missile Defense System and
Exoskeleton Suits add ammunition to a mobilized battalion's upkeep, on top of
the fourfold rise that mobilization already brings ([Wartime demand for
munitions](03-economy.md#wartime-demand-for-munitions)).

## Military bases

The Military Base is a government building that fortifies a state. It unlocks
with Trench Works and grows to five levels, one each from Trench Works, Defense
in Depth, Concrete Fortifications, Guided Missiles and Precision Guided
Munitions. Each level employs 200 soldiers and 50 officers, buys small arms and
ammunition, and adds +5 infrastructure.

Three production method groups set what it does. The Fortification Type and
Base Purpose methods decide the state's fortification level, 1 to 4 for each
level of the base. The purpose can instead calm turmoil and add war support
(Garrison Duty), or add infrastructure and cut your whole army's supply use
(Logistics Hub). A Missile Defense method, from Missile Defense Systems, raises
the state's chance of stopping a nuclear strike. [Military base production
method
list](20-appendix-reference-lists.md#military-base-production-method-list)
gives each method's unlock and its effect per fully staffed level. It also
strengthens your defense against [bombers](#strategic-air-war). The AI
values bases far more at war or when committed to a diplomatic play.

<!-- screenshot: a Military Base building panel at level 5 with Hardened Positions, Territorial Defense and Missile Defense Battery selected -->

### Fortification levels and battle conditions

A state's fortification level adds up across its base's production methods, so
five levels of Hardened Positions with Territorial Defense give 20. When your
general defends a state with a Military Base, one of four battle conditions can
apply, set by that level. Each tier replaces the one below it.

| Battle condition | Fortification level | Effect for the defender |
|---|---|---|
| Fortified Position | Any base | +20% defense, −10% morale loss, −20% combat width |
| Fortified Stronghold | 5 or more | +35% defense, −20% morale loss, +10% kill rate, −40% combat width |
| Fortified Bastion | 10 or more | +50% defense, −30% morale loss, +15% kill rate, +5% recovery, −60% combat width |
| Impregnable Fortress | 15 or more | +70% defense, −40% morale loss, +20% kill rate, +5% recovery, −80% combat width |

The base game's Naval Fortification also gains two late production methods,
Coastal Missile Battery (Guided Missiles) and Integrated Coastal Defense
(Missile Defense Systems), which raise its resistance to invasion, bombardment
and blockade.

### Bases under nuclear attack

A base's missile defense covers its own state, on top of the defense your
technologies give every state. AI strike planners weigh target states by the
chance a warhead gets through, so defended states draw fewer strikes.

A tactical nuclear strike halves every Naval Fortification and Military Base in
the state, and what survives keeps its production methods; see [What a nuclear
strike does](14-nuclear.md#what-a-nuclear-strike-does).

### Demilitarized zones and forced disarmament

Two treaty articles, Demilitarized Zone and Forced Disarmament, dismantle
military buildings, Military Bases included, and both can be war goals; see
[Treaty articles by purpose](09-diplomacy.md#treaty-articles-by-purpose).

## War support from mod systems

The mod adds weekly lines to the war support breakdown.

| Line | When it applies | Per week |
|---|---|---|
| Home front strain (World War) | Your world war is 2 years old | −0.5 |
| Prolonged World War | Your world war is 4 years old (adds to the line above) | −0.5 |
| Condemned by the United Nations | The UN condemned you | −0.5 |
| Rebuked by the United Nations | The UN rebuked you and did not condemn you | −0.25 |
| Fighting a UN-condemned enemy | An enemy in this war is condemned | +0.25 |
| Enemy communications disruption | An enemy in this war runs a communications-disruption operation against you | −0.25 |
| Enemy nuclear arsenal | An enemy has nuclear weapons, you don't, and neither a nuclear-armed guarantor nor your overlord's nuclear umbrella covers you (neither does in a war you chose) | −0.25 |
| Shelters and civil defense | Enemy nuclear arsenal applies and you have Civil Defense, from a [nuclear taboo event](14-nuclear.md#nuclear-taboo-events) | +0.125 |
| Defending our own soil | You know War Propaganda, an enemy who attacked you wants your incorporated land or your country, and less than half of it is occupied | +1.5, falling to 0 as half the country is lost, or as the enemies' armies grow from five to ten times as strong as your side's |
| Most of the country is lost | You know War Propaganda and more than half your country is occupied | Up to −4 |
| Invaded against overwhelming odds | You know War Propaganda, enemies hold some of your land, and their armies are more than five times as strong as your side's | Up to −10, at ten times as strong |
| General Mobilization | You called one ([Modern wars](#modern-wars)) | −0.75, or −0.25 while you defend your own soil |
| Our cities are bombed | An enemy's bombers damage your [cities](#strategic-air-war) | Up to −3 at first, easing to −1 over a year |
| War in the News | Your people see you behave [worse than the enemy](#war-in-the-news) | Up to −0.5 |
| Resistance in the land we occupy | You occupy an enemy's land and its people [resist](#resistance-in-occupied-land) | Up to −0.5 |
| Fighting on under occupation | An enemy occupies your land and your people resist | Up to +1 |
| Foreign interference | A country arming your enemy refused your demand to stop, in the last six months | +0.25 |
| Foreign mediation | A third country [offered mediation](11-influence.md#soft-power) between you and an enemy, in the last two years | −0.5 |

Most of these lines come from systems with their own game rules, and appear
only when those systems are on. Wars of independence have lines of their own
(see [Fighting a war of
independence](12-decolonization.md#fighting-a-war-of-independence)), and so
does fighting in space (see [Battles in space](16-space.md#battles-in-space)).

At war, states also add war support each month, scaled by their share of your
population. The War Propaganda decree is worth 5 a month in its state, and a
Military Base 0.25 per level on Garrison Duty (half that on Territorial
Defense), each times that state's share. The Private Military Contractors law
adds 0.25 across the country. **Fervor** is the religious kind, from the Sacred
Civics power bloc principle at tier II and up: 5 a month times the Devout
interest group's clout.

Laws and technologies also change how far battles move war support.

| Source | Victories | Defeats |
|---|---|---|
| Total War law | +25% | +25% |
| Limited War law | −20% | −20% |
| Ministry of Propaganda Established law | +15% | −15% |
| Unregulated Internet / Net Neutrality laws | +20% / +15% | +20% / +15% |
| State-Controlled Internet law | −10% | −20% |
| State Secrets / Freedom of Information / Open Government laws | −5% / +5% / +10% | the same |
| Television Broadcasting / Satellite Communications / Social Media technologies | +10% / +5% / +15% | +15% / +10% / +20% |

Total War and Limited War belong to the Rules of War law group; see [The rules
of war](06-politics.md#the-rules-of-war). Total War also halves the war support
that casualties cost.

## Strategic air war

The strategic air war is fought by air wings from Air Bases, a government
building from Bombing Aircraft. Aircraft in your armies take no part in it:
they support battles. The Strategic Air War game rule switches it off.

Each level of an Air Base forms one wing in three months, out of aeroplanes,
radios, ammunition, fuel and people, and then keeps it supplied. A base short of
people or goods forms its wings more slowly, and wings that go without waste
away over two years. Better aircraft make every wing count for more, but
cost more. In any era a wing's goods cost as much as those of two to five
battalions, and up to two and a half times that while it bombs.

The Military panel's Air War tab opens once you have an Air Base, or once an
enemy's bombers reach you. There you divide your wings between four missions, in
steps of 5%.

| Mission | At full damage |
|---|---|
| Home Defense | None. Every wing without another mission stays home and intercepts bombers. |
| Industry | A state's manufacturing loses 100% throughput. |
| Infrastructure | A state loses 80% of its infrastructure, and its railways and power plants 50% throughput. Its lines carry 80% less power to and from its [grid](03-economy.md#power-grids). States that make much Electricity are hit first. |
| Cities | A state loses 4 standard of living and 25% of its taxes. Raids kill civilians, leave devastation, lower the enemy's war support and cost infamy. |

The split stays in peace, so your raids start with the first month of a war.
Cities go back to 0% after each war, and the Limited War, Humanitarian
Regulations and War Crimes Forbidden laws forbid that mission.

All your bombers raid one country a month, the best target in reach unless you
switch Auto off and choose one. Wings with nothing left to hit there go on to a
second enemy in the same month, if at least half would get through.

Before jets your bombers reach only the regions around your side's Air Bases.
The larger your force beside the enemy's air defense, the more bombers get
through, and the damage to a state can't pass that share.

Interceptors, Military Bases and Radar stop bombers. A Missile Defense Battery
doubles what its base adds, Directed Energy Point Defense triples it, and either
halves the damage in its state. Damage takes about eight months of full
raids to build up, and a state at war repairs 4% of it a month.

A raid on a state with a Nuclear Plant or Plutonium Works may break a reactor
open, which poisons the state for years and costs the attacker 5 infamy. A full month of raids on
infrastructure does so in 3% to 5% of cases, other missions half as often. The
Air War tab can shut down every reactor within the enemy's reach: they make no
power or plutonium, and can't melt down. Lost factories also slow a nuclear program, by up to
half.

Under the Specialized doctrine, wings take a year to change between bombing and
defending. Multirole wings change in a month but buy more goods. Changing
doctrine lowers your wings' effectiveness for a year. A [Satellite
Network](16-space.md#the-satellite-network) multiplies it, by up to 1.5, and
spares the cities around your targets.

## War in the News

From Mass Media on, your people see how you fight. When you behave worse than
the enemy, you lose war support, up to 0.5 a week, and the peace movement gains
up to 40% attraction.

Your **Conduct**, from 0 to 100, rises with the civilians your raids kill, the
people you hold under Reprisals and a reactor broken open. Two thirds of the
worst enemy's score is taken off it. An enemy's score also counts nuclear
strikes, infamy, a UN condemnation, the share of your country it occupies, and
having started the war. If both sides do the same, a third of the objection is
left. Against a clearly worse enemy there is none.

**War Reporting** is how much of it people see.

| Source | War Reporting |
|---|---|
| Mass Media / Television Broadcasting technologies | +20% / +40% |
| Satellite Communications / Social Media technologies | +10% / +30% |
| Outlawed Dissent / Censorship / Protected Speech laws | 80% less / 50% less / 25% more |
| Ministry of Propaganda / State-Controlled Internet / State Secrets laws | 25% / 20% / 15% less |
| Freedom of Information / Open Government laws | 10% more |

The laws change what the technologies give, and always leave at least a tenth of
it. In the Nation tab, under Governance, you give the order for the cameras at
the front. It costs something only while you are at war.

| Order | War Reporting | Cost |
|---|---|---|
| Ask in Each War | | You are asked once a war, when people begin to object |
| Let Them Film | | |
| Send Reporters with the Troops | 25% less | 50 authority |
| Keep the Cameras Away | 50% less | 100 authority, 5 legitimacy |

The Air War tab and the occupation entry show what it costs you now. The hover
on Cities and on Reprisals shows what they would cost.

## Arming other countries' wars

With the Rebellions and Proxy Warfare game rule on, **Send Arms** is a
diplomatic action toward a country at war. You must be outside that war and no
friend of its enemies, and the country has to accept: it usually does when the
enemy's army is stronger or you are on good terms. It costs 50 influence and
everyone can see it. You can arm one country or one rebellion at a time, and
the action's tooltip lists each condition that isn't met.

- The country you arm gets Foreign Arms: +10% offense and defense when your GDP
  equals its largest enemy's, and at most +20% however many countries help. The
  arms count half when supplies can't reach it. It also receives 0.05% of your
  GDP each month. Where goods can reach it, weapons worth up to that much are
  shipped from your market to its own, and what they sell for comes back to you.
- Your relations with its largest enemy fall by 6 a month, down to −40. That
  enemy can protest, demand that you stop, or hunt your shipments, which cuts
  the arms to 60% for a year. If you break off yourself, you can arm nobody for
  a year.
- After the war, a country that is still independent of its enemy is grateful.
  A full year of arms is worth +40 relations, or +15 if your politics are
  opposed, and from six months on it owes you an obligation. The weapons stay
  whoever wins: the capital state and the states beside it collect less tax and
  suffer more from turmoil for ten years.

**Arm the Rebels** does the same for a [rebellion](06-politics.md#rebellions) in
another country, without asking its government. It raises the Ground Held and
slows the rebels' losses. The government can protest, demand that you stop or
close the roads. If the rebellion becomes a civil war, you are asked whether to
arm the uprising, and the months you paid count toward its gratitude.

A month into another country's civil war, great powers that are its rival or its
friend, or that armed the rebels before, are asked whom to arm. The AI arms the
enemies of countries it is hostile to when it is at peace and can afford a year of
payments.

### War Aid

A country attacked for its own land doesn't have to pay for the war alone. Once it
has less than two years of credit left, its friends send it money each week, more as
the credit runs down. AI countries do this by themselves.

- At half a year of credit, the aid covers everything the country would borrow.
  All foreign money together pays at most two thirds of its military spending.
- A friend gives up to 4% of its income. How much depends on its relations with the
  defender, on an alliance, a shared power bloc or a border with a hostile attacker, and on
  how it gets on with the attacker. Countries with weak ties to it give nothing. Money it already sends counts toward the limit,
  and a country short of credit itself gives less or nothing.
- The money fades when the war looks lost: against five to ten times the army
  strength, or with 25% to 50% of the country occupied. Friends also tire, by 10% a
  year, down to half.
- Civil wars and wars of independence get none. Neither does whoever started the
  war, nor a country that claims its enemy's capital.

If you are attacked, your friends ask once whether you want it. Saying yes gives
them leverage over you, and after the war you owe an obligation to any that paid a
tenth of the aid for six months or more. If you are the friend, you are asked when
the defender has under a year of credit left and your money would make a
difference. Your answer is a **War Aid** treaty holding the most you will pay a
week, which you can also sign, change or end yourself. Paying costs you relations
with the attacker, a little each month. If you are the attacker, you get a message
when the money starts and when it has grown by half.

## Resistance in occupied land

A state is occupied once enemies hold half of it, and its people then resist,
from 0 to 100. The Rebellions and Proxy Warfare game rule switches this off
along with Send Arms.

The occupied nation's own people, mountains and forests, a stronger occupier, a
legitimate government, National Militia and foreign arms raise it. The
occupier's own people living there lower it.

The occupier's culture lowers it too, by up to 15: its cultural share times its
[Reach](11-influence.md#legitimacy-pressure-on-trailing-countries) into the
country, and 5 more for a Cultural Institute it kept there until the war. Bombing
its cities and reprisals use that goodwill up.

The occupied country sees it in The Resistance journal entry. It loses fewer
provinces, defends its own land better and keeps up its war support by itself,
more so the higher its Resistance and the more of its people are under
occupation. The **Arm Guerrillas** decree adds 15 in a state for 100 authority,
before the enemy arrives or behind its lines. Its rifles stay there for ten years
and trouble whoever holds the state.

The occupier sees Resistance to Occupation. It costs war support, supplies and
morale recovery, and you choose a posture, which waits six months for the next
change.

| Posture | Resistance | Cost |
|---|---|---|
| Front First | No change | None |
| Pacification | 25 to 40 lower, most among people their own country neglects | 5% a year of the GDP of the states under it, paid to the occupied government as relief, and up to 100 authority |
| Reprisals | 35 lower, 5 higher next door, and the lowest level it can reach rises by 5 every six months | Up to 1 infamy a month, or 2 under Humanitarian Regulations or Limited War |
| Harsh When Provoked | Reprisals only in states from 60, until they are under 40 | As Reprisals, for those states |
| Win Over the Neglected | Pacification only where half the people are under 60 acceptance in their own country | As Pacification, for those states |

Reprisals suit a war you expect to end soon, and Pacification one that will last
or land you mean to keep. Spare soldiers from your
[garrisons](06-politics.md#garrisons-for-unwilling-land) work as military police
beside any posture, for up to 30 less, and Raise Military Police builds more of
them.

A state you keep remembers. Its garrison need is half the usual at Resistance 0
and all of it at 100. From 40 it carries Bitter Peace, less tax and worse turmoil
fading over five years, and from 60 it is twice as likely to rebel for a year.

## Ammunition and mobilization

Mobilization quadruples a battalion's ammunition use, even for a diplomatic play
that never becomes a war; see [Wartime demand for
munitions](03-economy.md#wartime-demand-for-munitions).

## The World War journal entry

The Gathering Storm is a journal entry for great powers that have researched
Combined Arms, present only when the World War game rule is enabled. It follows
the hostility between great powers of opposed ideologies through a leadup, a
world war and three post-war years, and it fails if you drop below great power.

With the game rule set to *Early Unlock*, it opens with Trench Works (era 4)
instead, and until Combined Arms a democratic great power and an authoritarian
one also count as opposed, as the powers of 1914 did. A world war that breaks
out while neither of the two powers that start it has Combined Arms is the
first of two: once it is over, every great power gets the entry again when it
has Combined Arms, for a second one. Switching the rule from early to late
closes the entry of a great power without Combined Arms until it researches it.

<!-- screenshot: The Gathering Storm journal entry at high tension, with the Begin Rearmament button -->

### Ideological camps

The entry sorts countries into camps by their laws, and its status shows your
own camp and the camps it opposes (Non-Aligned when you are in none); hover the
camp for the laws of each. Democratic opposes communist and fascist, and
communist opposes fascist. Authoritarian countries, and those in no camp, oppose
nobody, so their entry stays inactive, and its list of activation conditions
says which camp you count as. The exception is *Early Unlock*, where democratic
and authoritarian oppose each other while neither has Combined Arms.

| Camp | Laws |
|---|---|
| Democratic | Census Suffrage, Universal Suffrage, Liquid Democracy, Wealth Voting or Landed Voting; Presidential Republic, Parliamentary Republic, Monarchy, Social Monarchy or Collective Governance; neither Single-Party State nor Autocracy |
| Communist | Council Republic, with Command Economy or Cooperative Ownership; or Single-Party State with Command Economy when a Communist or Vanguardist group runs the government, unless the country is fascist |
| Fascist | Corporate State with Single-Party State; or Autocracy or Single-Party State with Ancestral Citizenship; or Single-Party State with Cultural Citizenship; or Autocracy with Cultural Citizenship (the last two with the conditions below). Never under a Council Republic |
| Authoritarian | Autocracy, Single-Party State or Oligarchy, when not communist or fascist |

A one-party state with Command Economy that any other group runs is
authoritarian, not communist, until it also enacts Council Republic.

Cultural Citizenship is a common starting law, so it needs a condition. In a
Single-Party State it makes a country fascist unless a left-wing group runs the
government, and under Autocracy only when a Fascist or Ethno-Nationalist group
does. "Runs the government" means the strongest interest group in it, by its
leader's ideology. An autocracy that keeps Cultural Citizenship under any other
group is authoritarian, and so is one with Racialized Citizenship. These are
the tests of the Fascist model in [Political models of the
world](11-influence.md#political-models-of-the-world), applied to one-party
states and autocracies only, so a democracy with Ancestral Citizenship stays
democratic.

### Ideological tension

Each great power has its own tension, from 0 to 100: +20 when one of your rivals
is an opposed great power, +10 for each opposed great power, +15 if you are
fascist, +10 if communist, +20 while you are at war, and −30 if you have nuclear
weapons. The entry shows the number below its status text, and hovering it
shows what each of these adds now.

| Tension | Status text | What opens |
|---|---|---|
| 20 | The great powers watch each other warily | Pursue Appeasement |
| 30 | Tensions are rising | Begin Rearmament, the event The Strong Note, and Rising Global Tensions (+25 maneuvers in your plays, faster escalation as aggressor, +5% military goods cost, +10% prestige from army power projection) |
| 40 | Tensions are rising | The event Shots at the Frontier |
| 50 | High tension | The event A Friend Under Pressure |
| 70 | Crisis: war is imminent | The Brink of War event can come |

### Preparing for the world war

Two leadup policies sit on the entry as buttons, each with a matching button to
end it.

| Button | Needs | Modifier while active |
|---|---|---|
| Begin Rearmament | Tension 30, not appeasing | +10% army offense and defense, +20% prestige from army power projection, +15% military goods cost. Armed Forces approve. |
| Pursue Appeasement | Democracy, tension 20, not rearming | +50 influence, +10% relations improvement speed, −5% military goods cost. Intelligentsia approve, Armed Forces disapprove. |

The AI rearms when it is fascist or authoritarian and tension is high; AI
democracies appease between 30 and 70.

Leadup events come at random, each over an opposed great-power rival: demands
that it renounce its system, a border incident, or a diplomatic crisis when it
opens a play against a smaller country in your power bloc or under your
protection. Their options are in [World War event
list](19-appendix-events.md#world-war-event-list).

### The brink of war

The Brink of War can come once all of these hold: your tension is 70 or more, a
great power of an opposed camp that you have declared your rival holds the
entry too, at least three great powers exist, no world war is under way, in its
aftermath or being decided by another great power, no [Renunciation of
War](09-diplomacy.md#treaty-articles-by-purpose) binds you, and ten years have
passed since the event last came to you.

Even then it is a chance each month, about 20%, so it usually comes within a
year.

Until you are in a world war, the entry lists each condition with a tick or a
cross and names the rival that qualifies.

Launching makes you the aggressor and your rival the defender, and opens a Cut
Down to Size diplomatic play against it at escalation 90. Standing down angers
the Armed Forces and keeps the event away for ten years. The AI usually
launches.

At launch only those two powers are belligerents; allies who join the play fight
beside them but take no side in the entry. If the play ends without a war, the
crisis is defused and a later one can start another.

### Fighting the world war

Belligerents at war get three wartime policies, each with a button to end it.
All three lift when the war ends.

| Button | Needs | Modifier while active |
|---|---|---|
| Total War Economy | Combined Arms | −15% military goods cost, +15% army offense and defense, +10% morale recovery, +25% conscription, +25% construction goods cost, −2 standard of living. Armed Forces approve, Trade Unions disapprove. |
| Launch War Propaganda | Mass Media | −10% morale loss, +100 authority, −30% radicalism of political movements. Intelligentsia disapprove. |
| Impose Rationing | Nothing extra | −3 standard of living, +10% agriculture throughput, −10% bureaucracy |

A long war wears the home front down. After two years Home Front Strain gives
−10% bureaucracy and −0.5 war support a week, and plays you start escalate 2 a
week faster. After four, Prolonged War Weariness adds −4 standard of living, +3%
mortality, +100% radicals from political movements, +25% war support lost to
casualties and a further −0.5 war support a week. The war support breakdown
shows the two weekly losses as Home front strain (World War) and Prolonged World
War.

Wartime events test the home front, from rallies and strategic bombing to
resistance in occupied land, and from two years on they ask whether to push on
or seek terms. They are listed in [World War event
list](19-appendix-events.md#world-war-event-list).

Great powers that stayed out receive The Hour of Decision. Entering joins the
defender's side with Fresh Forces for five years (+20% army offense, +10%
defense, +20% morale recovery), plus Arsenal of Democracy for a democracy. You
can instead send material support, which is Lend-Lease to the defender and its
side, or stay neutral. AI democracies and communists join readily against a fascist aggressor.

A player great power outside the war need not wait for the event. While a great
power still fights on each side, the entry's Enter the War button joins the
defender's wars against the aggressor at once, with the same Fresh Forces and
Arsenal of Democracy. Entering by either route, and every answer to The Hour of
Decision, brings Recent Intervention Decision, which keeps the button
unavailable for a year. A power that has already made its peace in the war
can't enter again, and AI powers enter only through The Hour of Decision.

### Lend-Lease

A major power outside the world war can arm a country that is fighting it.
**Lend-Lease** is a treaty article, so you choose the country and it has to
accept. The entry's Provide Lend-Lease button signs with up to three
belligerents at once: countries that fight your rival or an opposed ideology and
are on terms with you, the largest economies first. The Industrialists approve.

- Small arms, ammunition, artillery, tanks and aeroplanes leave your market for
  theirs. A country gets about a third of what its market uses of each at most, and you
  part with at most a fifth of what yours makes. The amounts change with the war,
  a month at a time.
- You pay for the goods at home and the country you help gets them free, up to 1%
  of your GDP a year in all. Your own army's weapons cost more as the goods leave.
- You gain 5% prestige for each country, three at most, and leverage over it.
- Goods need a way there: a port on each side, or a common border. A country that
  shares your market gets nothing.

It ends when that country's war does, when you join the war, or when either side
leaves the treaty. An AI great power that stays out usually lends to whoever
fights its enemies, and stops when it is deep in debt. If you are the one
fighting, it asks you first.

### Winning and losing the world war

The mod records a concession whenever a belligerent enforces a war goal on a
belligerent of the other side, by capitulation or negotiated peace. You **won**
if you fought, conceded nothing, and at least one enemy belligerent conceded;
you **lost** if you conceded and enforced nothing. A white peace, or one that
enforced goals both ways, is neither. Outcomes are per country, so one member of
a coalition can win while an ally loses.

The Peace Conference fires when your war ends. A victor picks the peace, which
decides what the powers it beat receive.

| Victor's choice | Victor gets | Each power it beat receives |
|---|---|---|
| Impose a harsh peace | Victor's Peace and Occupation Duties, 10 years | A Constitution Delivered: accept for Defeated Power and Imposed Regime Change, or resist for Defeated Power and heavy radicalism |
| Seek a just and lasting peace | Victor's Peace for 5 years, Post-War Reconstruction for 10 | Help with Conditions: accept for Post-War Reconstruction and a shorter Defeated Power, or refuse for Defeated Power for 10 years |
| Establish a new world order | Victor's Peace for 10 years, Liberation Hero for 5 | Nothing |

Victor's Peace gives +30% prestige, +200 influence, +500 authority and +10%
leverage generation. Defeated Power gives −30% prestige, −200 influence, −3
standard of living and −25% army offense and defense. These modifiers fade over
their duration. A power that lost or drew chooses between bringing the soldiers
home and keeping the army ready.

### The post-war years

The entry stays open for 36 months after peace, and three events can reach
great powers: a war crimes tribunal, a choice about the post-war order, and
Yesterday's Ally, when a great power you fought beside now holds an opposed
ideology. Either answer to Yesterday's Ally closes the entry at once. Otherwise
it completes after the 36 months. The events are in [World War event
list](19-appendix-events.md#world-war-event-list).
