# The United Nations

One great power founds the United Nations; the rest of the world joins, ignores
or works against it. The journal entry appears once you research
Intergovernmental Organizations, an era 6 society technology, and for every
country once a UN exists. It shows UN Authority (how seriously the world takes
the organization), the Security Council of five permanent members with a veto,
the conventions in force, missions in individual states and the dues members
pay. It also holds the General Assembly, where you vote and table resolutions.
The same panels appear as a UN tab in the Diplomacy panel (see [The UN
panels](#the-un-panels)). The United Nations game rule turns the system off.

With the game rule set to *Early Unlock*, a great power can found it with
Multilateral Alliances (era 4) instead, as the League of Nations was founded,
and the entry appears with that technology. Until some country has researched
Intergovernmental Organizations, its charter can't be reformed (see [UN charter
reforms](#un-charter-reforms)), so it stays at Established or below; the months
toward a reform still count.

Until then the journal entry, its Timeline Extended tab, the UN panels' header
and the founding control call it the League of Nations; the month the
technology arrives it takes the name United Nations, and its members are told.
Everything else is unchanged. Switching the rule from early to late leaves a
founded organization standing.

## Founding the United Nations

A great power that has researched Intergovernmental Organizations and is not a
subject can press Found the United Nations, under the overview's grid of cells,
while no UN exists. Founding uses 500 influence, fading over five years, and
needs that much available. The founder becomes the first member, a founding
member, the headquarters host and the first permanent member of the Security
Council, and UN Authority starts at 50.

Every other country that conducts its own foreign policy then receives The
United Nations Charter:

| Option | Result |
|---|---|
| Sign the Charter | You join as a founding member (UN Founding Member: prestige and leverage generation). A signer without Intergovernmental Organizations is a founding member too, from the moment its UN journal entry opens. |
| We shall observe, but not yet commit | UN Observer Status for ten years (+5% relations improvement speed). You can join later. |
| This undermines our sovereignty | UN Rejectionist for five years (−10% relations improvement speed, +50 Authority, the government resource rather than UN Authority). |

Signing seats nobody on the Security Council; seats go by prestige (see [The UN
Security Council](#the-un-security-council)). The host may build one United
Nations Headquarters, which raises influence, prestige and society research
speed and adds +1 to the UN Authority Target (see [What counts toward
Policy](#what-counts-toward-policy)), but adds 10% infamy generation. While the
UN is above Moribund, the host's covert networks in other members grow 25%
faster. If the host leaves or loses its representation, the headquarters passes
to another member and the old building is demolished.

### Joining and leaving the UN

Any country that conducts its own foreign policy may press Join the United
Nations, under the overview's grid of cells: an independent country, or a
dominion, protectorate or tributary. Puppets, vassals, colonies, personal
unions, crown lands, chartered companies and decentralized nations cannot, nor
can an uprising while it fights (it can't found one either). No technology is
needed.

Members get UN Membership Privileges at once: +10% relations improvement speed,
+5 leverage generation, +3% prestige, +3% influence and slower escalation when
defending in a diplomatic play. From the Contested tier they also get UN
Membership Benefits, scaled by authority ÷ 50 (at 50: +10% relations improvement
speed, +1% research speed, +3% prestige). Joining binds you, without a choice,
to every convention already in force, and makes you pay [UN
dues](#un-dues-and-article-19).

Leave the UN, which asks you to confirm, ends your membership, seat, programs
and conventions. It costs 5 [standing](#international-standing) and gives
Estranged from the United Nations for five years (−25% relations improvement
speed, −5% prestige), during which you cannot rejoin. Sanctions against you
stay in force, and so do unpaid dues. Sanctions you enforce lapse the month
after you leave. A permanent member walking out knocks authority down at once
(4 points for a typical great power, up to 8).

When a revolution wins, the mod carries the nation's membership, seat,
conventions and any UN sanctions on it over to the winner. The conventions and
sanctions apply again within days, and the membership and seat in the following
months (see [After a revolution](06-politics.md#after-a-revolution)).

### Subjects and suspended representation

A member that stops conducting its own foreign policy, for example by being
made a puppet, keeps its membership but has its **representation suspended**.
It casts no vote, tables nothing, holds no permanent seat, cannot host the
headquarters and runs no UN programs. It pays no dues itself: if its direct
overlord is a represented member, the overlord is assessed on the subject's GDP
too, and while the overlord pays, the subject keeps its membership benefits.

Representation returns as soon as the country conducts its own foreign policy
again, and Conventions Passed in Our Absence then offers it the conventions
adopted meanwhile, all or none (the nuclear ban only to a member holding no
warheads). Countries that cannot join are never treated as pariahs, and an
annexed member's seat simply ends.

### The Require UN Membership treaty article

A power bloc leader that is a UN member, and whose bloc holds a Multilateral
Institutions principle, can add Require UN Membership to a treaty with a
non-member that has researched Intergovernmental Organizations. The target joins
at its next monthly update if it conducts its own foreign policy. The AI resists
it under Isolationism and refuses it under Total War. See
[Diplomacy](09-diplomacy.md).

## UN Authority

UN Authority runs from 0 to 100 and is the bar at the top of the UN panels.
Each month it closes a 48th of the gap to a target, at most 1 point, so a
change in the world shows over years. The target is the sum of eight pillars:

| Pillar | Range | What moves it |
|---|---|---|
| Base | 15 | Constant. |
| Participation | 0 to +25 | The share of world prestige held by members. |
| Commitment | −25 to +25 | Members championing (+1) or undermining (−1) the order, weighted by their share of world power. Members of a bloc with Multilateral Institutions count a little in favor. |
| Credibility | −25 to +25 | Resolutions carried (aid, peacekeeping and observer requests among them) or failing, vetoes, members backing or defying the UN in events, lifted sanctions, abused mandates, World Court rulings obeyed or defied, ceasefire orders and referendums defied. |
| Funding | −10 to +10 | The power-weighted share of major and great power members running peacekeeping, human rights and arms control programs, plus the money members give the World Development Fund (0.7% of the members' GDP a year counts in full), minus up to 15 for dues withheld. |
| Peace and order | −20 to 0 | Members at war with fellow members, nuclear use, and aggressors fighting on under a ceasefire order. |
| Delivery | −10 to +10 | Aid and peacekeepers delivered, emergency loans, mandates discharged, missions accomplished less missions failed, ceasefires kept, referendums held and grain the World Food Reserve sends: 0 to +10. While the [World Food Reserve](#the-world-food-reserve-and-hunger) stands, hunger among members adds −10 to +3. |
| Policy | −25 to +25 | The UN Authority Target modifier carried by laws and institutions, with each country's total scaled by its weight. A member that is not undermining the UN counts for or against; any other country counts only against. A negative total pulls authority down. See [What counts toward Policy](#what-counts-toward-policy). |

Credibility, delivery and the nuclear half of peace and order are kept as
ledgers: each act adds or subtracts points. Credibility records votes and
whether the UN is obeyed; delivery records what it gets done, so a failed
mission takes delivery away. Credibility entries halve every ten years;
delivery entries and nuclear use halve every four. The delivery ledger holds no
more than its pillar shows, 0 to 10, so points past +10 are not banked for
later. Acts by powerful countries count for more.

Each entry is multiplied by the actor's **weight**, its share of world prestige
against a typical great power's 10% (×1), up to ×5; the Policy row scales each
country's modifier the same way. A permanent member walking out and a nuclear
first strike also knock authority down directly. A new UN starts at 50, but
with empty ledgers, no champions and no programs its target sits well below
that, so expect authority to fall in its first years unless great powers
champion it and run programs.

Policy counts a country's UN Authority Target in full only while the country is
a member and is not undermining the UN. A non-member, or a member undermining
it, counts only when its total is negative: its harmful policies pull authority
down, and its good ones can only offset them. Leaving the UN, or pressing
Undermine the Order, stops a positive total from counting. Hover the
Policy row to see your own figure, your weight and what you count for.

### What counts toward Policy

These carry the UN Authority Target modifier. Your total is multiplied by your
weight, so for a typical great power each point is one point of target.

| Source | UN Authority Target |
|---|---|
| Rules of War law | Total War −2, Traditional Rules of War 0, War Crimes Forbidden +0.5, Humanitarian Regulations +1, Limited War +1.5 |
| Isolationism, or its Canton System and Sakoku variants (trade policy) | −1.5 |
| International Oversight (Frontier AI Control law, members only; see [Laws on state power and information](06-politics.md#laws-on-state-power-and-information)) | +0.5 |
| Ministry of International Aid | +0.15 for each level of investment (+1.35 at the cap of 9) |
| Nuclear doctrine | No First Use +0.5, Existential Deterrence 0, Flexible First Use −0.5, Nuclear Compellence −1, Nuclear Warfighting −1.5 |
| The Burden of the Bomb | Up to −1, in step with your arsenal's burden |
| United Nations Headquarters (the host) | +1 |
| Peace Palace | +0.5 |
| Palais des Nations | +0.5 |
| Party to the Antarctic Treaty | +0.25 |

The positive entries count only while you are a member and are not undermining
the UN; the negative ones count whatever you do. A member great power under
Limited War, with a funded Ministry of International Aid and a No First Use
doctrine, holds about +2.5 to +3.4. A great power under Total War and
Isolationism holds −3.5 before its nuclear posture. The AI does not weigh this
modifier when it chooses laws or doctrine.

![The Why UN Authority Is Moving section in the UN tab of the Diplomacy panel: the pillars whose sum sets the target authority drifts toward, then the tier and the charter and the champions and underminers, with Recent Entries collapsed, and the start of Missions in the Field.](images/un_authority_moving.png)

### UN authority tiers

Authority sets the tier, and the tier sets the UN's **enforcement**: the
multiplier on every penalty the Assembly imposes and on every convention's
effects. A tier is entered at its floor and left 4 points below it.

| Tier | Authority | Enforcement | Dues (GDP a year) | What changes |
|---|---|---|---|---|
| Moribund | below 20 | ×0 | none | Resolutions are recommendations, vetoes cost only relations, members lose UN Membership Benefits, and power blocs gain cohesion and leverage (Vacuum of World Order). |
| Contested | 20–45 | ×0.5 | 0.1% | Membership benefits are paid. |
| Established | 45–70 | ×1 | 0.2% | Countries that could join but stay out become International Pariahs. Each war goal a play's initiator adds costs 2 extra infamy, except in the play a mandate is used in. Peacekeeping requests send full deployments. |
| Strong (needs Charter Reform I) | 70–85 | ×1.5 | 0.4% | Outsiders also lose trade advantage and leverage. Sanctions become embargoes, condemned countries are Shunned, the surcharge rises to 4, members share intelligence, and nationalist interest groups resent the UN. With the IAEA, members without the bomb are held to disarmament. |
| Supranational (needs Charter Reform II) | 85+ | ×2.5 | 1% | The surcharge rises to 10, condemned countries are also Restrained, and outsiders of major rank or with a nuclear program carry a standing case of 50, as does a member outside the Non-Proliferation Treaty with a nuclear program and no bomb, or a bomb built outside it. Forming United Earth requires this tier. |

From Strong, the surcharge doubles against a country hosting UN peacekeepers,
your patriotic, jingoist, isolationist and sovereignist interest groups lose
approval, and those led by humanitarians or pacifists gain it (twice as much at
Supranational). If a resentful group is powerful and in government, or two are
powerful, a yearly check can send Sovereignty First, at most once a decade:
leave, buy their patience with concessions, or stay and anger them.

### UN charter reforms

The charter caps the target at 70, so the founding charter allows no more than
Established. Charter Reform I, Standing Mandate Force and Compulsory
Jurisdiction, raises the ceiling to 85. Charter Reform II, Veto Restraint and
the UN Levy, raises it to 100 and restrains the veto: a binding resolution
other than a charter reform that two thirds of the members with a vote carry is
no longer stopped by a veto. Each reform also opens new business before the
Assembly and strengthens the World Development Fund (see [Business the reformed
charter opens](#business-the-reformed-charter-opens)).

Under the *Early Unlock* rule, no reform can be tabled until some country has
researched Intergovernmental Organizations.

A reform is ripe once authority has held within 5 points of the ceiling for 24
months running; Why UN Authority Is Moving counts the months. A member of
major-power rank may then table it, and the docket may offer it to a great
power (The Charter Has Been Outgrown). It needs two thirds of all members with
a vote, any permanent member can veto it outright, and the next reform cannot
be tabled for five years.

### The UN crisis and dissolution

Below authority 10 the UN is in crisis until authority climbs above 20. Every
great power then receives The United Nations in Crisis: members can stand by the
organization (−10% influence for five years, credibility +2 × weight), outsiders
can join to save it, and anyone can wait and see or let it go (+5% influence for
five years, credibility −2 × weight). Why UN Authority Is Moving lists every
great power that could lift the target, and by how much. If the target falls below 5
during the crisis, authority falls at least a quarter point a month, and at 0
the UN dissolves.

Dissolution ends every membership, seat, program, convention, agency, sanctions
regime, mandate and mission, demolishes the headquarters and writes off unpaid
dues. Every power bloc gains The UN Has Fallen (+20 cohesion, +20% leverage
generation, fading over ten years).

Twenty years later any great power with Intergovernmental Organizations (or
Multilateral Alliances, under *Early Unlock*) can convene a founding conference
with Convene a Conference, in the same place, at the founder's influence cost.
The great power with the most prestige, if it is not the convener, receives A
Founding Conference and may join, stay out or oppose; opposing wrecks it and
blocks another for ten years. Otherwise the UN is refounded after twelve months
at authority 25, under the founding charter and with no agencies.

## The UN Security Council

The Security Council has five permanent seats. The founder takes one. The other
four stay open for a twelve-month signing period, then go to the great-power
members with the most prestige, never to whoever joined first. A seat no great
power stands for goes to the major power with the most prestige. A seat that
falls vacant later is filled the same way the next month. The overview shows the
permanent members' flags; hover Security Council for the candidates in line.

A seat brings leverage generation, +250 Authority, prestige, influence and
slower escalation in diplomatic plays. It is lost by leaving the UN, by ten
continuous years below great-power rank, by a motion to expel, or by suspended
representation. After those ten years a major power still keeps its seat until a
great power without one stands for it. A member two years behind on its dues cannot be seated.

### Vetoes in the Security Council

A permanent member may veto one of the twelve binding topics, from the vote event
or the chamber. The veto kills the binding form; if the Assembly still carried
the resolution, a weaker form applies:

| Binding topic | If vetoed but carried |
|---|---|
| Condemnation of Aggression | A non-binding rebuke. |
| International Sanctions | Voluntary partial sanctions, with no enforcer. |
| Request a Peacekeeping Deployment | Observers only: five years of faster relations improvement and some prestige for the requester, not a mission. |
| International Criminal Court | A symbolic censure of the vetoer; no court. |
| Charter Reform | Blocked outright. |
| Authorized Military Mandate | Blocked outright. |
| Refer a Dispute to the World Court | An advisory opinion: the court rules, but nothing changes hands; an opinion against the holder costs it 2 standing. |
| Arms Embargo | A voluntary embargo at half strength, for five years. |
| Establish the Standing UN Force | Blocked outright. |
| Binding Ceasefire | A call for a ceasefire: one drop in the aggressor's war support. |
| Supervised Self-Determination Referendum | Blocked outright. |
| Lift the Sanctions Against Us | Blocked outright. |

After Charter Reform II, a resolution that two thirds of the members with a vote
carry overrides the veto and takes its full form. This covers every binding
topic, military mandates included, except Charter Reform itself.

A veto costs credibility (1.5 × your weight), Diplomatic Isolation After Veto
for five years, −5% influence for ten, 25 relations with the proposer, and 3
infamy when it blocks a condemnation, the ICC or a peacekeeping request. At
Moribund it costs only the relations. While you carry the isolation, any member
may table a Motion to Expel a Permanent Member against you: it needs two thirds
of the members with a vote and cannot be vetoed. If it carries you lose the seat
and 5 standing, stay a member, carry Estranged from the United Nations for ten
years, and lose your standing benefits for five.

Each veto outside Moribund also adds 5 to your **veto record**, which fades by
5% a year. A motion to expel is weighed on its own case, not the case that
decides condemnations and sanctions: your veto record, −10 for Exemplary
standing or −5 for Respected (+5 for Poor, +10 for Disgraced), and −5 each for
hosting the headquarters, running the development program, and running the
peacekeeping program or serving in a mission (−10 at most).

Every other member adds that case to its lean, and the habit of consensus does
not apply. The seat goes to the next member in line, which can be the proposer; members lean 5 against a proposer that would
take it. Once you have vetoed, Our Record shows your veto record and the case
for expelling you.

## Resolutions in the General Assembly

The floor takes one resolution at a time, and each is open for a year. The
proposer's own vote counts in favor. Human members can vote in the chamber at
any time.

Those that haven't voted yet receive a vote event named for the resolution
(Climate Accord Vote, for example) once, in the ninth month of the session. Its
default option, "We will decide later.", closes the event without voting, so an
event left to time out casts no vote. After that, the chamber's buttons are the
only way to vote, and a member that never uses them abstains.

AI members vote late too: each votes in the ninth, tenth or eleventh month,
drawn at random, by its lean at that time. An AI member that still has not
voted (one that joined late, for example) votes in the last month of the
session. After a year, The Count Is In applies the outcome for the proposer,
and the other members learn it in The Assembly Has Voted (a country a verdict
names hears its own news instead).

Most topics pass by **Majority**: the votes in favor outnumber those against.
Charter reforms, motions to expel and a suspension of credentials need
**Two-Thirds**: two thirds of all members with a vote, so abstaining counts
against them. A vote in favor gives +15 relations with the proposer, a vote
against −15.

On a resolution that accuses a country (a condemnation, sanctions, a mandate, a
motion to expel, an arms embargo, a ceasefire, a suspension of credentials, a
referral to the World Court or a referendum), voting in favor also costs 15
relations with the target and voting against gains 15.

When a power bloc leader's resolution carries, its bloc gains 3 leverage in
each of its other members that sits in the Assembly; when it falls, the bloc
loses 3.

![The General Assembly with a resolution in session: the tally and the passage rule, the vote buttons, what happens if it carries or falls, and the start of Delegations.](images/un_general_assembly.png)

### General Assembly topics

There are thirty-five topics. Twelve are binding and can be vetoed:
Condemnation of Aggression, International Sanctions, Lift the Sanctions Against
Us, Request a Peacekeeping Deployment, the International Criminal Court,
Charter Reform, Authorized Military Mandate, Refer a Dispute to the World
Court, Arms Embargo, Establish the Standing UN Force, Binding Ceasefire and
Supervised Self-Determination Referendum. The other twenty-three are
recommendatory. Eighteen topics, the ICC among them, are conventions (see [UN
conventions and agencies](#un-conventions-and-agencies)). Nine more are newer
business, most of it opened by the charter reforms (see [Business the reformed
charter opens](#business-the-reformed-charter-opens)). The other eight are:

| Topic | Who may table it | If it carries |
|---|---|---|
| Condemnation of Aggression | A member with a rival that started a war it is still fighting and has a [case](#grounds-for-un-censure) of 30+ | Condemned for ten years: prestige, relations improvement speed and infamy decay, × enforcement. |
| International Sanctions | A major power, against a rival with a case of 50+ | Sanctioned: trade advantage, influence and prestige, × enforcement. The proposer enforces them until it presses Lift Sanctions or the Assembly lifts them; if the target voted for them, none apply and nobody enforces them. Sanctions whose enforcer leaves the UN or is gone lapse the next month. |
| Lift the Sanctions Against Us | A member under sanctions, for itself | The sanctions end, with the embargoes the Assembly imposed, and the enforcer may table sanctions again. |
| Authorized Military Mandate | See [UN military mandates](#un-military-mandates) | A mandate for the proposer. |
| Request a Peacekeeping Deployment | A member at war or with a devastated state, for its own territory | A peacekeeping mission. Major-power members that voted and take part (a yes vote, or a no vote they then accept) contribute and pay for it, and cannot leave the Peacekeeping program for ten years; nobody else is asked. |
| Request Humanitarian Aid | A member with a state below 8 standard of living or devastated | An aid mission; major-power members that voted and take part pay for ten years. |
| Charter Reform | A major power, once the charter is ripe | The next reform. |
| Motion to Expel a Permanent Member | Any member, against a permanent member that vetoed within five years and is not its ally, overlord or subject | The seat is stripped. |

From Strong, sanctions also become embargoes: each major-power member with
diplomatic relevance to the target that voted for them (at Supranational, every
such member) loses 30 relations with it and, if relations are then Poor or worse
and the pact can be made, embargoes it at its own influence cost. Dropping such
an embargo by choice once its first year is out counts as busting the sanctions.
A condemnation adds Shunned by the United Nations (−6 diplomatic reputation ×
enforcement) from Strong, and Restrained by the United Nations (fewer play
maneuvers, more infamy) at Supranational.

Members weigh a petition to lift sanctions by how far your case strength has
fallen below the 50 that supports them, and are slow to lift sanctions that
have stood less than five years. The members embargoing you vote against it,
and so does the enforcer while it is still your rival or its relations with you
are Cold or worse; only then will an AI permanent member veto it. Your allies
and bloc partners lean for it and your rivals against. The Propose a Resolution
row names the enforcer and how many months the sanctions have stood. A failed
petition bars your next motion as any other does, so wait until your record has
cleared.

### Grounds for UN censure

Punitive topics need grounds. Every country has a **case strength** from 0 to
100 built from its record:

| Record | Case |
|---|---|
| War begun, other than a mandate's own | 10 to 30 (more against a greater power) |
| Binding resolution refused | 10 |
| Sanctions busted | 8 |
| Court ruling defied | 6 |
| Mandate abused | 20 |
| Severe covert operation exposed | 15 |
| Other covert operation exposed, if the target brings the evidence | 8 |
| Nuclear first strike | 40 |
| Tactical nuclear strike | 20 |
| Nuclear retaliation | 10 |
| Nuclear program referred under the Non-Proliferation Treaty | 20, or 30 for a signatory |
| Destructive anti-satellite strike | 15, or 30 for a party to the Moratorium on Destructive Anti-Satellite Tests |
| Hostile act in space (see [Space fleets](16-space.md#space-fleets)) | A colony destroyed 20, a free colony attacked 10 (twice each for a party to the Convention on the Settlement of Outer Space); an interdiction begun 10 |
| Unilateral Licensing as a party to a Law of the Sea that governs the seabed | 10 |
| Antarctic Treaty denounced | 10 |
| Infamy | 0.8 per point, up to 50 |

Each entry halves every five years. A condemnation needs 30, an arms embargo or a
binding ceasefire 40, sanctions or a suspension of credentials 50, and a
military mandate 60, so a clean record cannot be censured. The Our Record
section shows your own case, each part of it, and whether it would support a
condemnation, sanctions or a mandate against you today.

### How members decide their UN votes

Every ballot comes from one number, the member's **lean** on that resolution.
The General Assembly prints your lean term by term under the resolution, and
the Recorded Ballot shows every voter's lean and why the members voted as they did.

| Term | Value |
|---|---|
| The habit of consensus | +10 (0 on a motion to expel) |
| The case against the target | Half of how far the target's case clears the threshold, −20 to +30; on a motion to expel, the case for expulsion, whole |
| It is our own censure | −50 (−30 from Strong) |
| Our ties to the proposer | Alliance +20, same bloc +20, a shared [international organization](09-diplomacy.md#international-organizations) +15, rivalry −30, diplomatic relevance +5, relations up to ±10; −5 on a motion to expel that would seat the proposer |
| Our ties to the target, on accusing topics | Alliance −60, same bloc −35, a shared international organization −25, rivalry +30, relations up to ±10 |
| Our own record (glass houses) | −10 with a case of 30, −20 at 50 |
| The proposer's standing | Exemplary +5, Respected +2, Poor −2, Disgraced −5 |
| A pledged vote | +100 for, −100 against |
| The target accepted the verdict | +15 |
| The cost to us, on aid and peacekeeping requests | −15 per earlier contribution, up to three; more for aid to a great, major or richer country; −30 for a major power in default or near its debt ceiling, which a carried request would bill |
| Our interests on this topic | Laws, technologies and what the convention's terms would do to us. On the World Development Fund: +30 below its line and up to +30 more for the grant it would pay us; the richest −5 and laissez-faire governments −5 under the founding charter, when it takes nothing from the budget; once a charter reform gives it a share, the richest −25, those above the average −10, laissez-faire −15 |
| Our private actors at home (Private Actors rule) | Our firms' and organizations' stance on the topic, up to ±20; on sanctions, −5 for each of our firms' concessions in the target, up to −20 |
| Lobbying campaigns on us (AI members only) | 3 a month per campaign, up to 15, more from a lobbyist with UN Lobbying Effectiveness; at most 20 each way |

With the Private Actors rule on, your ballot also moves your own firms and
organizations once, at the vote: those that wanted your vote gain Favor, those
that opposed it gain Grievance. The Anti-War Movement cares about ceasefires,
embargoes, mandates and the nuclear conventions; arms firms about embargoes and
mandates; civil and minority rights organizations about human rights,
credentials, refugees and referendums; independence organizations and colonial
firms about decolonization; environmental organizations and fossil-fuel firms
about climate. The ballot's tooltip names who is on each side.

An AI member votes in favor when its lean, plus a random −20 to +20, is
above 0. An AI permanent member vetoes a binding resolution at a lean of −30 or
below (−50 if it vetoed recently, −10 at Moribund), leaving any pledge out of
the count, and never when it pledged to vote for. A pledge against therefore
never makes a member veto, and never stops one that would have. Lobbying
campaigns do count, so a campaign can push a permanent member toward a veto or
away from one.

### Reading how the members lean

The Delegations list under the General Assembly shows each AI member's lean as
a band, not a number:

| Band | Lean |
|---|---|
| Firmly for | +30 or more |
| Leaning for | +10 to +29 |
| Undecided | −9 to +9 |
| Leaning against | −10 to −29 |
| Firmly against | −30 or less |

The band is the Assembly's estimate. Each member's reading is off by −10, 0 or
+10, fixed for the whole session, so a member shown as undecided may lean either
way. While you run a campaign on a member, you see its true band. Votes still
carry the random −20 to +20, so a close vote can turn on the day it is cast.

### Complying with a UN resolution

When a resolution carries, a member that voted against it may accept it or
refuse, wherever refusing would change something.

Refusing a convention (Refuse to ratify it) keeps you outside it, with neither
its party terms nor its benefits, though any term that reaches every country
still reaches you. Refusing an aid request or a full peacekeeping deployment
(Refuse to take part) means you contribute nothing; only major powers and above
are asked. Refusing a decision that accuses another country, such as a
condemnation, sanctions or a military mandate (Denounce it and stand with the
accused), doesn't stop the decision but earns you 25 relations with that
country.

Anything else you only acknowledge: a charter reform, a request that asks
nothing of your rank, or a verdict on yourself, which your ballot already
answered.

Refusing costs 20 relations with the proposer and 3 infamy, and for a binding
resolution also 5 standing and 10 case strength. Accepting a binding resolution
you could have refused earns 2 standing, except a peacekeeping request, whose
contribution is its own reward.

A resolution that a veto blocked or softened binds no one, so accepting or
refusing it moves no standing or case strength. A referral to the World Court
and a supervised referendum bind only the country they name, which answers in
its own event, so accepting or refusing these moves no standing or case
strength either.

A member that voted in favor, or did not vote, ratifies a carried convention
without being asked, except that a member holding warheads that did not vote
stays outside the nuclear ban.

### Tabling UN business

You table the eight topics above, the nine the reformed charter opens and any
convention from the Propose a Resolution rows, which sit under the General
Assembly while no resolution is in session. Its heading says how many topics
are ready, and its first line when your next motion may come. The topics with a
case come first, under Ready to Table; the rest are under No Case Now,
collapsed; a convention in force or an institution already founded is not
listed, only counted.

Each row gives the topic, whether it is a Binding Resolution (which can be
vetoed) or a Recommendatory one, its passage rule and its target. "Target:
None" means no country gives grounds right now; hover it for why. On a topic
aimed at a country, Nearest names the candidate with the strongest case and the
case strength it needs.

Hover a topic's name for everything it would do, to its target, its proposer,
the members and other systems, and for a convention the agency it founds and
when the docket raises it. On the resolution in session, Its Terms after "If it
carries" shows the same. A grayed Propose button lists in its tooltip what
stops you.

Tabling on your own motion uses influence for two years, and you need that much
available to table:

| Topics | Influence |
|---|---|
| International Sanctions, Authorized Military Mandate, Motion to Expel a Permanent Member, Refer a Dispute to the World Court, Arms Embargo, Suspension of Credentials | 300 |
| Every other topic and convention | 150 |
| Request a Peacekeeping Deployment, Request Humanitarian Aid, Request Electoral Observers | None |

Tabling on your own motion also puts UN Request Cooldown on you, during which
you can table nothing else yourself. It lasts ten years for an ordinary member.
A great power waits half as long, and [standing](#international-standing)
stretches or shortens the wait: 15% shorter at Respected, 30% shorter at
Exemplary, 25% longer at Poor and 50% longer at Disgraced (never under one
year). Suspended standing benefits count as Neutral.

The sponsor mark that also bars a second proposal shortens the same way, from
five years. A convention or charter reform the docket offers you is free, so
the docket's offer is the cheap way to bring one to the floor.

A topic cannot return to the floor for five years after a resolution on it
closes (ten for a motion to expel), except that an appeal over a nuclear strike
can table a condemnation despite that cooldown (see [The UN
docket](#the-un-docket)), and mandates have a five-year cooldown per proposer.

After every vote the floor is in recess for three months, when only human
members may table, and you are told when it reopens.

### The UN docket

Most business reaches the floor through the docket. Once a month the UN takes
stock of the world and, at most once every three months, takes up the gravest
situation and offers it to the countries it concerns. Roughly from gravest down:

| Situation | Offered to | Event |
|---|---|---|
| A nuclear strike | The struck country first | An Appeal to the Assembly |
| The end of a year-long war between great powers | A proposer | Free and Equal, or International Criminal Court |
| A war of aggression on a member, six months or more, with heavy devastation or a quarter of the member occupied | The attacked member first | An Appeal to the Assembly |
| A warming threshold (0.5, 1, 2 and 3 °C) | A proposer | Binding Targets |
| A country's first nuclear bomb | A proposer | Nuclear Non-Proliferation Treaty |
| A severe covert operation exposed | The target first | An Appeal to the Assembly |
| A destructive anti-satellite strike | A proposer, never the striker | A Moratorium on Anti-Satellite Tests |
| A colony in space seized or destroyed | A proposer that holds a colony, never the country that did it | A Convention on the Settlement of Outer Space |
| A seabed basin's fishing cost passing 5% | A coastal proposer | A Convention on the Deep Seabed |
| A state collapse | Up to three peacekeeping powers | A State Has Collapsed |
| The charter outgrown | A great power | The Charter Has Been Outgrown |
| A famine | Up to three donor powers | An Appeal for Relief |
| A banking panic or default in a contagion wave | The member in trouble | An Emergency Lending Facility |
| A colonial empire's collapse | A proposer | An End to Empire |
| The first Moon landing or colony | A proposer | Together in Orbit |
| A country's first Antarctic research station | A proposer | The Antarctic Treaty |
| A trade embargo between members | The weaker party | A Quarrel Over Trade |
| Nothing graver, at most once in 24 months (12 while a great power member is Respected or better) | A proposer | A convention no situation raises |

An appeal lets the wronged party table a condemnation or sanctions, ask for
peacekeepers, take the accused to the World Court, or pass the matter to a
member with a stake, never one on the accused's side. It only reaches a country
that can do at least one of these: a weak case against a country outside the UN
may be offered to nobody.

An appeal over a nuclear strike can table a condemnation even while that topic
is on its five-year cooldown, as long as the striker's case gives grounds. That
vote is the Assembly's verdict on the use: a condemnation that carries
strengthens the nuclear taboo, and one that fails, or that a veto cuts to a
rebuke, weakens it. Sanctions or a World Court case over the same strike give
no verdict (see [The United Nations and the
taboo](14-nuclear.md#the-united-nations-and-the-taboo)).

Business with no wronged party goes first to a human member that qualifies.
Every proposer event has "Leave it to another delegation", which passes the
item on and earns nothing; refusing a convention outright costs credibility and
bars you from tabling it for five years. A major power that refuses a famine
appeal while UN authority is 40 or more loses prestige and relations
improvement speed for five years.

Sending aid to a famine, or a full peacekeeping force to a collapsed state,
costs 0.5% of GDP a year, fading over five years; a country already running
Contribute to Peacekeeping pays nothing extra for the force. The force earns
leverage, prestige and +10% army experience gain, fading over ten years.
Observers or a token gesture cost a quarter of that.

The lending facility's loan and conditions are covered in [The UN emergency
loan](04-banking.md#the-un-emergency-loan).

A trade dispute goes to the weaker side of an embargo between two members. It
can accept the UN's arbitration, settle outside the UN by offering the other
side trade concessions, or impose unilateral tariffs on it. Tariffs lower the
other side's trade advantage, fading over five years, and sour relations
between the two. The other side never sees the event: a notification names the
country and says what its choice costs or gains you. None of the three ends the
embargo.

### Lobbying for UN votes

Any member can try to move an AI member's vote, for or against the resolution in
session, in two ways: a campaign, which costs influence and builds up over
months, or a pledge, which costs an obligation and works at once. Because AI
members vote only in the ninth to eleventh month, you have most of the session
to work on them.

A campaign is a diplomatic pact, Lobby For the Resolution or Lobby Against the
Resolution, started from the diplomacy panel or the Delegations rows. It uses
100 influence while it runs. Each full month it runs moves the member's lean 3
points its way, up to 15, so it needs five months to reach its full effect.
Campaigns on the same side stack to 20, and campaigns on opposite sides cancel
out.

A campaign ends when the member votes or the resolution closes, and you can
stop it at any time, which frees the influence and loses what it had gained.
Each Delegations row carries the member's flag and its band, marked (est.) for
the Assembly's estimate or (true) for a member you lobby. While you lobby a
member, its row shows Stop Lobbying in place of its two Lobby buttons, and a
campaign you are running never starts over.

Only AI members can be lobbied, never the resolution's target, and you need a
vote yourself.

Lobby Top Members For and Lobby Top Members Against, above the Delegations rows,
start campaigns in bulk. One press puts a campaign on each listed member the
Assembly doesn't yet read as leaning your way, from the top of the list down,
until your influence runs out. Members you already lobby are skipped. The
tooltip says how many campaigns your influence covers. A button is grayed if you
have no vote, less than 100 influence, or no member on the list left to lobby.

Seek a Vote Commitment: For and Seek a Vote Commitment: Against ask a member to
pledge its vote. If it accepts, you owe it an obligation and its lean moves 100
points your way. A member pledges once per resolution, and the first pledge it
accepts stands. You can ask each member once per resolution and collect two
pledges per resolution, and you cannot ask the target or a member that has
voted. From the Delegations rows (Pledge For or Against) an AI member answers
at once; a human member answers a request from the diplomacy panel.

A kept pledge gives the member +1 standing and +10 relations with you; a broken
one costs it 4 standing and 20 relations and cancels your obligation. A
permanent member that pledged against and then vetoes has kept its word.

UN Lobbying Effectiveness makes your campaigns move a member further and faster
(+25% turns 3 a month up to 15 into 3.75 up to 18.75), and a member weighing your
request for a pledge counts it in your favor, +20 for every 25%. Its acceptance
tooltip shows the line. The members the World Development Fund pays give it to
those who [fund it](#development-programs-sizes).

![The chamber's Delegations section. Each row shows a member's band as the Assembly estimates it and any campaign on it, with buttons to start a campaign or ask for a pledge.](images/UN_lobbying.png)

## Business the reformed charter opens

Nine topics beyond the eight above come before the General Assembly. Seven wait
for a charter reform; the World Food Reserve and the World Development Fund
need none, and the Fund grows with each reform. The Propose a Resolution list
shows the business of the next reform before it is adopted, and says which
reform each row waits for. Charter Reform II's rows only appear once Reform I
has carried. The AI tables these topics through the journal entry's buttons, as
it does the older ones.

| Topic | Needs | Binding | Passes by | If it carries |
|---|---|---|---|---|
| Refer a Dispute to the World Court | Charter Reform I | Yes | Majority | The [World Court](#referring-a-dispute-to-the-world-court) rules on a state you claim. |
| Arms Embargo | Charter Reform I | Yes | Majority | A [UN Arms Embargo](#un-arms-embargoes) for ten years. |
| Suspension of Credentials | Charter Reform I | No | Two-Thirds | The member's [credentials](#suspension-of-credentials) are rejected for five years. |
| Establish the Standing UN Force | Charter Reform I | Yes | Majority | The [Standing UN Force](#the-standing-un-force) is founded. |
| Request Electoral Observers | Charter Reform I | No | Majority | An [Electoral Observer Mission](#electoral-observers) goes to your capital. |
| World Food Reserve | Nothing | No | Majority | The [World Food Reserve](#the-world-food-reserve-and-hunger) is founded. |
| Binding Ceasefire | Charter Reform II | Yes | Majority | A [ceasefire order](#binding-ceasefires) against the aggressor for two years. |
| World Development Fund | Nothing (stronger after each reform) | No | Majority | The [World Development Fund](#the-world-development-funds-grants) is founded. |
| Supervised Self-Determination Referendum | Charter Reform II and the Decolonization Resolution in force | Yes | Majority | The overlord must [hold a referendum or refuse](#supervised-referendums). |

Effects scale with the UN's enforcement like everything else the Assembly
does, so a UN that slips back to Contested keeps this business but enforces it
weakly. The charter only goes back to the founding one if the UN dissolves.

### Referring a dispute to the World Court

Any member with 20 standing or more can refer a state it claims to the World
Court, if the state's holder is a member that is not its overlord, its subject
or at war with it, and the state is not the holder's capital. The row picks
your best case and shows the odds that the court finds for you, between 10% and
90%. Hover them for the terms:

| Term | Effect on your odds |
|---|---|
| Your primary cultures are half the state's people (a quarter) | +20 (+10) |
| The holder's primary cultures are half (a quarter) | −20 (−10) |
| The state is a homeland of yours, or of the holder's | +10, or −10 |
| The holder has incorporated it | −10 |
| Your standing against the holder's | ±0.3 per point of difference, up to ±15 |
| The holder's case strength, or yours | Up to +15, or up to −15 |

The court rules a month after the vote carries, on the odds as they stand
then, so a court is less likely to hand a paragon's land to a pariah. If it
finds for you, the holder chooses in The World Court Rules Against Us:

| Choice | Result |
|---|---|
| We abide by the ruling. | The state is yours. The holder gains 2 standing and the UN gains credibility. |
| The court has no say over our soil. | The holder keeps the state, loses 5 standing, takes a defiance record of 6 and International Court Defied, and the UN loses credibility. For ten years you may table a military mandate over that region against it without the case of 60. |

A holder that voted for the referral accepted the verdict in advance: it may
only abide by the ruling.

A holder that is another country's subject still makes this choice itself, but
it cannot cede the state without its overlord's consent. If it abides, its
overlord is asked, in a window titled with the subject's name and Accepts the
Court's Ruling, whether to let the ruling be carried out or forbid it. An
overlord that forbids it takes the costs of defiance in the holder's place. The
holder keeps the state, and the ten-year mandate opening is against the holder.

If the court finds for the holder, your claim on the region is withdrawn, and
for twenty years each diplomatic play in which you take a war goal there costs
you 10 × enforcement extra infamy, once per play. The case is struck off as
moot, and nothing changes hands, if by the time the court rules or the holder
answers the holder no longer holds the state, has made it its capital, or
either party no longer exists. A veto turns the ruling into an advisory
opinion: the court still rules, nothing changes hands, and a holder it rules
against loses 2 standing. The AI refers a case only when its odds are 60% or
better.

### UN arms embargoes

An Arms Embargo can name a rival of yours, or a country at war with a member,
whose case strength is 40 or more and that is not your ally, overlord or
subject. If it carries, the target has a UN Arms Embargo for ten years: −30%
trade advantage in small arms, ammunition, artillery, tanks, aeroplanes,
man-o'-wars and ironclads, for imports and exports alike, and military goods 5%
costlier, all × enforcement. It loses 6 standing. A vetoed embargo, or one the
target voted for itself, or both, is a Voluntary UN Arms Embargo at half
strength for five years and costs 3 standing. A country under an embargo cannot
propose one.

### Suspension of credentials

The Assembly can reject the credentials of a member whose case strength is 50
or more and that breaks the Declaration of Human Rights' terms or has a
defiance record of 10 or more, other than your ally, overlord or subject. A
permanent member can be named only after Charter Reform II. It needs two thirds
of the members with a vote, and no veto can stop it.

For five years, or until its case strength falls below 30, the member is
treated like a subject with suspended representation: no vote, no tabling, no
benefits, no UN programs, no headquarters, and its permanent seat is gone for
good. Unlike a subject, it still pays its own dues. It loses 8 standing, or 4
if it voted for its own suspension.

If, when the vote closes, the member has left the UN or its case strength has
fallen below 30, the motion is moot and nothing happens to it.

### Binding ceasefires

A Binding Ceasefire names a country with a case strength of 40 or more that
started a war it is fighting against a member, and the member it attacked. If
it carries, the aggressor is under a ceasefire order for 24 months. Nobody
imposes a peace. Each month it fights on against a member:

- its war support in that war falls by 2.5 × enforcement;
- its aggression record grows;
- the UN's peace and order suffers, booked every six months.

After three months of fighting on it loses 5 standing (2 if it voted for its own
censure). How the order ends decides what follows:

| Ending | Result |
|---|---|
| The war with the victim ends and the aggressor gained nothing from it | The order is kept. UN delivery rises, peacekeepers deploy to the victim's most devastated state, and an aggressor that stopped within three months gains standing for complying. |
| The war ends with the victim losing a state, becoming the aggressor's subject or losing its capital region to it | The order is defied. UN credibility falls and the aggressor earns nothing. |
| The order runs out with the war still on | The order is defied. UN credibility falls. |
| The victim stops being represented in the Assembly while the war goes on | The order has no effect and lapses quietly. |
| The victim is destroyed by someone else | The order ends with no penalty. |

A veto makes it a call for a ceasefire: one drop of 10 × enforcement in war
support. Our Obligations shows an order against you, or against your enemy.

### Supervised referendums

With the Decolonization Resolution in force, a member can ask the Assembly to
order a referendum in another member's direct subject whose liberty desire is
50 or more and that no war goal is already freeing; a subject can ask for its
own. A veto blocks it. If it carries, the overlord receives A Referendum
Ordered:

| Choice | Result |
|---|---|
| Open the polling stations. | The subject becomes independent with a chance equal to its liberty desire, rounded down to 5, between 20% and 90%. Otherwise its liberty desire falls by 20. Either way, if the subject is still yours when you choose, you gain 4 standing and UN delivery rises. |
| We will not put our union to a vote. | The subject's liberty desire rises by 15. For five years you have Referendum Refused (less prestige, and every subject's liberty desire grows faster, × enforcement), you cannot ask for a referendum yourself, and you lose 5 standing and take a defiance record of 10. UN credibility falls. |

An overlord that voted for the referendum must hold it.

### The Standing UN Force

A major-power member can propose the Standing UN Force once. While it stands it
serves in every peacekeeping and Stabilization mission as one more contributor,
and those missions no longer lapse unstaffed or fail when the last contingent
goes home. It costs a tenth of the UN's budget.

At Supranational, a war goal a member adds against a country hosting such a
mission, in a play it started, is struck as soon as it is added, and so is one
to free or take one of that country's subjects. A goal of the same kind that
the member holds against another country in that play may be struck with it,
and the infamy surcharge paid for that goal is given back.

Three kinds of goal are not struck but pay the doubled surcharge instead: the
goal the play opens with, another goal of that same kind, and a unification
goal. Countries outside the UN, and members whose credentials are suspended,
pay that surcharge on every such goal. Nothing is struck or charged in the play
a mandate is used in.

### Electoral observers

A member that holds elections (a voting law, or Anarchy) and is at peace can
Request Electoral Observers. It is a request: no veto, and it shares the
request cooldown. If it carries while you are still at peace and holding
elections, an Electoral Observer Mission goes to your capital, paid from the
UN's budget, so nobody sends a contingent.

At strength 1 the mission gives you +5 legitimacy and makes Election
Interference against you easier to catch, and its state −10% turmoil effects
and −10% radicals from political movements. While it is there, unless the UN is
Moribund, Election Interference cuts your electoral confidence by half as much.

It succeeds when an election campaign ends while it is there and you still hold
its state and your seat (UN delivery and 3 standing for you), fails if you are
attacked or stop holding elections (which also costs 2 standing), and lapses
after five years without an election.

### The World Development Fund's grants

Any member can propose the World Development Fund while the UN assesses dues.
While it stands, it pays out every week to the members whose GDP per head is
below a line, shared by population. What it pays and where the line sits grow
with the charter:

| Charter | Paid out each week | Members paid |
|---|---|---|
| Founding charter | The donations alone | Below a tenth of the members' average GDP per head |
| Charter Reform I | 5% of the UN's budget, plus the donations | Below a quarter of the average |
| Charter Reform II | A quarter of the UN's budget, plus the donations | Below half the average |

The line never falls below the GDP per head of the poorest member that holds
its seat and pays its dues. When no such member is under the charter's share of
the average, the line rises to that member's figure, so the Fund always pays at
least one member.

A reform strengthens a Fund that already stands; nobody votes on it again. The
donations are the [Development Programs](#development-programs-sizes)
contributions, which open only once the Fund stands, to any member that holds
its seat, pays its dues and draws no grant. A contributor's money pays the
grants, as long as it holds its seat and pays its dues.

You receive a grant only with a seat in the Assembly and your own dues paid. It
goes into your investment pool, or into your treasury if your laws allow no
investment pool or the Banking System game rule is Disabled. The line and the
grants are worked out each month.

The World Development Fund section of the UN panel shows your grant, or why you
get none (hover it), and a table of your GDP per head, the cutoff, the members'
average and what the Fund pays out a week; Our Obligations' budget table shows
what the Fund and the Standing UN Force take.

Under them the section lists the members the Fund pays this month, largest
grant first, with each one's weekly grant and GDP per head: the ten largest,
and the rest under Show All. Hover the cutoff to see how it was set.

### The World Food Reserve and hunger

The World Food Reserve needs no charter reform. While it stands, a member with
a Strategic Reserve Hub can press Pledge Grain, under the World Food Reserve
heading in Our Obligations, and Withdraw Our Pledge at any time. When a UN aid
mission opens, the Reserve takes grain from the pledgers, other than the
mission's host, holding at least 500: up to a quarter of each one's grain and
no more than 2,500 units from any one, 5,000 in all. The mission's state gets
up to +0.15 food security and −5% mortality for a year, scaled by the grain
sent. Each pledger drawn on gains 2 standing, and UN delivery rises.

Founding the Reserve makes the UN answer for hunger. While it stands, the
Delivery pillar loses up to 10 points as the share of the members' people
living in famine-struck states rises to 5%, and gains 3 while that share stays
below half a percent.

## UN conventions and agencies

A convention is a standing regime. When it carries it founds its agency (the
decolonization declaration founds none), and every member that ratifies it
carries its member modifier. Its effects are multiplied by the UN's enforcement
and follow it within a few days. A Moribund UN enforces nothing, so its
conventions do nothing, but your ratifications stand and the effects return
when the UN recovers. Most also name winners and losers among the parties.

Our Obligations lists each convention you are party to, with your terms under
it; hover a convention for all its terms, or a term for its modifier. An
agency's hover in the overview says whether it is founded, with its
convention's terms one hover further, on Its terms.

Your terms start within a few days of ratifying a convention or joining. They
are re-read when the tier changes and once a year, and their strength follows
enforcement as it moves.

| Convention (agency) | Can come to the floor with | Parties gain | Winners and losers |
|---|---|---|---|
| Universal Declaration of Human Rights (UNHRC) | Authority 40; a proposer with Human Rights | Acceptance of other cultures, prestige | Countries with Ancestral Citizenship, Outlawed Dissent, Penal Labor Camps or slavery lose legitimacy and prestige. |
| International Criminal Court (ICC), binding | Authority 40; the Declaration in force (a great-power war's end can raise it sooner); a major-power proposer with Human Rights | Less infamy generation, faster relations | The court indicts rulers. |
| Nuclear Non-Proliferation Treaty (IAEA) | Authority 40; a proposer with Nuclear Weapons | Faster infamy decay, prestige | Programs without a bomb run 25% slower; countries with neither a bomb nor a program defend better against strikes. |
| Climate Accord (UNEP) | Authority 30; Environmental Movement; the Global Warming rule | Environment ministry impact, prestige | Market leaders with 10%+ of world emissions cut emissions and heavy industry; low emitters get adaptation aid. |
| Global Pandemic Response (WHO) | Authority 20; a major-power proposer with Antibiotics | Cheaper health system, prestige, faster spread of medicine | None. |
| International Refugee Resolution (UNHCR) | Authority 20; a country at war or with a state below 6 standard of living | Refugee ministry impact, prestige, migration pull | The 20 richest countries per head take in migrants and turmoil; the poorest gain standard of living. |
| Cultural Heritage Program (UNESCO) | Authority 40 | Prestige, research speed | Countries with a monument (any building in the Monuments group, the Space Program included, but not a Grand Monument) gain cultural pull and tourism, and build slower in every state. |
| Decolonization Resolution | Authority 30; Decolonization; a country holding a subject | Binds every member | Colonial powers lose colonial stability; members' colonies gain liberty desire. |
| International Space Cooperation (UNOOSA) | Authority 40; a major-power proposer with Space Exploration | Science ministry impact, space race progress | The space race leader slows and laggards speed up; orbital battlestation holders lose prestige. |
| Convention on the Law of the Sea (ITLOS) | Authority 30; International Trade | Cheaper port connections, prestige | Great powers gain less prestige from their navies. Once anyone has Abyssal Plain Mining it also regulates the seabed (see [The Law of the Sea and the seabed](#the-law-of-the-sea-and-the-seabed)). |
| Convention on the Physical Protection of Nuclear Material (CPPNM) | Authority 30; warheads missing; a proposer with Nuclear Weapons; the Nuclear Weapons rule | Prestige | Half as many of the parties' warheads go missing, and they may recover lost ones. |
| Single Convention on Narcotic Drugs (INCB) | Authority 20; a member with Antibiotic Mass Production; a major-power proposer with Pharmaceuticals | Pharmaceutical Industries throughput +5%, prestige +3% | Opium Plantation throughput −15%; no additional exporter penalty. |
| Convention on Cultural Diversity | Charter Reform I; authority 40; UNESCO in force; a proposer with Mass Media that is not the cultural hegemon | Prestige; half the Foreign Cultural Benchmark (none at Supranational); minorities assimilate 20% more slowly and their homelands fade 30% more slowly | A cultural hegemon that is a party projects 10% less cultural pull. |
| Treaty on the Prohibition of Nuclear Weapons (TPNW) | Charter Reform II; authority 40; the NPT in force; a proposer with Nuclear Weapons and no warheads; the Nuclear Weapons rule | Prestige | An armed party is held to its arsenal at ratification, a fifth fewer every five years, none after 25; an unarmed party may build none. An armed member that cast no ballot on it, or joins later, is not bound. |
| Antarctic Treaty (ATS) | Authority 30; a country running an Antarctic research station; a proposer with Space Exploration; the Global Commons rule | Prestige +2%; +0.25 toward UN Authority's target, not scaled | Parties hold no new Southern seabed licenses. A party with a research station gains +3% research speed. |
| Moratorium on Destructive Anti-Satellite Tests (UNODA) | Authority 30; a destructive anti-satellite strike somewhere; a proposer with Space Exploration that has not struck in two years; the Space Race rule | Prestige +5% | A party's own strike costs twice the infamy and twice the case strength. A party running a debris-removal method counts toward the Delivery pillar each year. |
| Convention on the Settlement of Outer Space (COPUOS) | Authority 30; a colony held somewhere; a proposer that holds a colony and has not seized or destroyed one in two years; the Space Race rule's Full Colonies | Prestige +2% | A party that destroys a colony, or closes in on a free one, pays twice the infamy and twice the case strength. It forbids nothing. |
| Deep Seabed Conservation Convention (ISA) | Authority 30; a seabed basin whose fishing cost is 5% or more; a coastal proposer; the Global Commons rule | Prestige +3% | A party takes no new seabed licenses in a basin whose fishing cost is 5% or more. |

Four member modifiers also carry a cost: the NPT raises infamy generation and
lowers your units' kill rate, the Climate Accord lowers bureaucracy, the ICC
makes casualties cost more war support, and the Convention on Cultural
Diversity slows the assimilation of your minorities. While in force, the NPT,
the CPPNM and the TPNW also raise the target of the [nuclear
taboo](14-nuclear.md#what-moves-the-nuclear-taboo), by up to 8, 4 and 6 points,
in proportion to UN authority. While UNESCO stands, carrying off a Grand
Monument or a trophy in a war costs every country twice the infamy, party or
not, and the AI loots a quarter as often (see [Monument
trophies](02-timeline.md#monument-trophies)).

The narcotics convention shifts Drugs production toward medicine. Its figures
above are at ×1 enforcement and scale with the UN's enforcement. Countries with
Pharmaceutical Industries and no Opium Plantations favor it; governments with
10 or more plantation levels resist, and those with 30 or more resist more
strongly. Public Health Insurance favors quotas; Laissez-Faire opposes them.
A powerful Landowners group makes a country that voted against the convention
more likely to refuse ratification.

The overview shows eighteen specialized agencies, each lit once founded.
Seventeen come from the conventions in the table: WHO, UNESCO, UNHRC, IAEA,
UNEP, UNHCR, UNOOSA, ITLOS, the ICC, the CPPNM, Cultural Diversity, the TPNW,
the INCB, the Antarctic Treaty Secretariat, the Office for Disarmament Affairs,
the Committee on the Peaceful Uses of Outer Space and the International Seabed
Authority. The eighteenth, the International Court of Justice, is founded the
first time a country accepts a World Court ruling against it, and has no
effects of its own. An agency's hover leads to its convention's terms (Its
terms).

Once the International Criminal Court convention is in force, the court indicts
the ruler of a country that ratified it (from Established) or of any country
(at Supranational) for a nuclear first or tactical strike or an exposed
regime-change operation, at most once a decade. Handing the ruler over sends
them into exile, and your heir, if you have one, succeeds them. Defying the
court costs 5 standing, 10 case strength and credibility, and brings
International Court Defied (−25% infamy decay, −5% prestige, fading over five
years, × enforcement); defying a World Court ruling brings the same modifier at
full strength.

A party to the Declaration that runs a coercive resettlement program is
penalized (see [Costs and consequences of
resettlement](08-states.md#costs-and-consequences-of-resettlement)).

### The Law of the Sea and the seabed

Under the Global Commons rule, the Convention on the Law of the Sea has seabed
terms that sleep until some country researches Abyssal Plain Mining. From then
on the seabed has one regime for the whole world, and the Timeline Extended
window's Seabed tab and Our Obligations show it. It is read once a year, when
the basins' licenses are shared out (see [Seabed
licenses](02-timeline.md#seabed-licenses) for the basins, the claim weights and
the seabed policies).

| Regime | When | How each basin's licenses are shared |
|---|---|---|
| Open | The convention is not in force, or the United Nations rule is off | By weight among all coastal countries. |
| Regulated | The convention is in force | Half of each basin, the reserved half, by weight among the parties whose GDP per head is below the members' average (the World Development Fund's yardstick), with or without Abyssal Plain Mining: the share of a party without it waits for it. The other half by weight among all coastal countries. While no such party has any claim weight in a basin, its reserved half is shared with the open half. |
| Scramble | Two or more great powers on Unilateral Licensing while Regulated | The whole basin among all coastal countries, every navy counting double, and Sponsor Contractors protects no one's claims. It is Regulated again two years after fewer than two great powers remain on Unilateral Licensing. |

While the seabed is Regulated, a party pays royalties each week: 4% of its
Deep-Sea Mines' base output value, about 1,500 a level. The money goes to the
World Development Fund while it stands, otherwise to the UN budget.

A party that switches to Unilateral Licensing while the convention governs the
seabed defects: 10 infamy once, 5 standing and 10 case strength. It loses its
place in the reserved half and pays no royalties. It becomes a party again five
years after it defected, once it has left Unilateral Licensing for Sponsor
Contractors or Measured Claims. A member that refused the convention, or a
country outside the UN, claims in the open half only and pays nothing.
Unilateral Licensing costs it nothing extra.

The AI weighs the seabed terms when it votes on the convention: poorer coastal
members lean for it, great powers with Deep-Sea Mines against.

### The Antarctic Treaty and research stations

Any country with Space Exploration can take the decision Open an Antarctic
Research Station. A station gives +2% research speed and +25 innovation cap for
oil, engines, tools and electronic components worth about £10,000 a week, the
same for every country. The first station in the world, or one opened by a country with a
Norwegian, British, Argentine, Chilean, Australian or Japanese primary culture,
is a Heroic-Age Station instead: +1% research speed, +15 innovation cap and +2%
prestige.

Otherwise a country with ten or more levels of Whaling Stations opens a
Whalers' Station: +1% research speed, +10 innovation cap and +10% whaling
throughput. The kind is settled when you open it. A station also adds to your
claim weight in the Southern basin, coastline or not. The decision Close the
Antarctic Research Station ends both.

The AI opens a station when its weekly surplus covers ten times the upkeep:
great and major powers, and smaller powers with a coast south of the tropics or
a place in the Antarctic Treaty.

A country's first station puts the Antarctic Treaty on the docket. Its parties
hold no new Southern seabed licenses; levels built before they ratified keep
theirs. A party running a station gains +3% research speed (scaled by
enforcement), and every party adds 0.25 to UN Authority's target, times its
weight.

A party can take the decision Denounce the Antarctic Treaty, for 10 infamy, 5
standing and 10 case strength. It is then outside the treaty and free to claim
the Southern seabed; rejoining the UN does not bring it back in, but a new
treaty does. When two or more great powers outside the treaty hold Southern
licenses, the treaty lapses for everyone and the Southern basin opens to all.
The docket does not raise it again while that holds.

### The anti-satellite moratorium

A destructive anti-satellite strike (see [The space
race](16-space.md#the-anti-satellite-strike)) puts the Moratorium on
Destructive Anti-Satellite Tests on the docket, offered to a proposer other
than the striker. A party's own strike then costs twice the infamy and twice
the case strength. Parties gain prestige, and once a year each party running a
debris-removal method on its Space Program adds 0.25 times its weight to the
Delivery pillar, as aid delivered does. A country that struck in the last two
years leans hard against it, and a space power leans for it.

### The outer-space convention

Under the Space Race rule's Full Colonies, where fleets can take and destroy
colonies (see [Space fleets](16-space.md#space-fleets)), the Convention on the
Settlement of Outer Space can come to the floor once any country holds a
colony. The docket offers it to a member that holds a colony when a colony has
been seized, destroyed or taken from its free settlers, never to the country
that did it, and as Assembly business; a member holding a colony may also table
it from the chamber.

A party pays twice the infamy and twice the case strength for destroying a
colony or closing in on a free one, and gains prestige. It forbids nothing, so
seizing an enemy's colony at war and interdicting one cost a party what they
cost anyone.

A colony holder leans for it, and every member leans further for it while a
seizure or destruction is on the docket; a power whose fleets have just seized
or destroyed a colony leans hard against it, and one with a large fleet leans a
little against it.

### The seabed conservation convention

Deep-sea mining costs a basin's fisheries up to 10% (15% in the Pacific) as its
pool fills (see [Seabed licenses](02-timeline.md#seabed-licenses)). When a
basin's fishing cost first reaches 5%, judged once a year at the sharing, the
docket offers the Deep Seabed Conservation Convention to a coastal member; a
coastal member may also table it from the chamber while any basin is over 5%.

From the next sharing, a party has no claim weight in a basin over 5% and no
floor keeps its unused claims there, so it takes no new licenses in that basin.
The levels it has built keep their licenses, and it can still claim in the
other basins. Neither side of a seabed lease or a subject's claims pact may be
a party in such a basin. Countries outside the convention are not bound.

A basin that falls back under 5% opens to the parties again. A member whose
fisheries pay leans for it, and so does one with no licenses; one with licenses
leans against it.

## UN military mandates

A mandate licenses one member to recover one state region from one country. To
move for one you need authority 40, no mandate in force and none proposed in the
last five years, standing above Disgraced, and a target that is not a subject,
has a case of 60 or more and holds a state in a region you claim. The button
picks the case (a condemned or sanctioned target first, a rival before a
stranger, a weaker country before a stronger). Mandates in Force previews it
under Our Case, with a Propose the Mandate button, and so does the Propose a
Resolution row.

A carried mandate lasts five years and makes the Authorized Restoration war
goal available against that country, for that state, at no infamy, in one
diplomatic play. Enforcing the goal adds delivery and 6 standing.

Adding any other demand against that country in that play for territory,
subjugation (taking one of its subjects included), regime change or humiliation
abuses the mandate, and so does backing down; reparations and similar demands
are allowed at their normal price. Demands against that country in another play
or war do not touch the mandate. The mandate covers its own war and no other:
any other war you begin pays the surcharge, goes on your record and can come
before the Assembly as usual.

Abuse ends the mandate, brings a condemnation, costs 12 standing, suspends your
standing benefits for ten years and adds 20 to your case. From Strong, a holder
at war under the mandate loses less war support to casualties and defeats.

## UN missions in the field

A mission puts the UN's work in one state.

Hover the name of a mission (on the state panel, in Missions in the Field or in
a tooltip) for its Peacekeeping Mission, Aid Mission, Stabilization Mission or
Electoral Observer Mission entry, which sets out how that kind opens, what it
does, what its progress means and when it succeeds, fails or lapses.

| Mission | Opened by | Effect on its state | Succeeds when |
|---|---|---|---|
| Peacekeeping | A peacekeeping request carried in full | Turmoil effects −20%, devastation recovery +50% | The host has 24 months of peace. |
| Aid | A carried aid request, or a full answer to a famine | Standard of living +1.5, food security +0.2, mortality −5% | After six months, no famine and, without the mission's help, a standard of living of 10 or 1 above where it started, whichever is higher. |
| Stabilization | A full answer to a state collapse | Turmoil effects −30%, standard of living +0.5 | About a year after the collapse ends, sooner if the mission served through it (it progresses slowly during the collapse). |
| Electoral observer | A carried request for [electoral observers](#electoral-observers) | Turmoil effects −10%, radicals from political movements −10%; the host also gains legitimacy and covert defense | An election campaign in the host ends while it is there. |

Effects scale with the UN's enforcement, fall by up to half when members
withhold dues, and rise with each contributor up to three; the [Standing UN
Force](#the-standing-un-force) counts as one in every peacekeeping and
Stabilization mission, and an electoral mission's paid observers count as one.

A mission fails if its host is attacked after it arrived, if every contributor
leaves a peacekeeping or Stabilization mission while the Standing UN Force does
not serve in it, if the host expels a Stabilization mission, or if an electoral
mission's host stops holding elections. It lapses after six months if nobody
has joined a peacekeeping or Stabilization mission (never while the Standing UN
Force stands), after five years without an election for an electoral mission,
or if its host or state is gone.

A mission has no time limit: one that is not done goes on for as long as it
keeps contributors, so a member that keeps paying for its contingent can keep
it in the field. Time works on the AI instead, which grows less willing to send
a contingent to a mission the longer it has run, and is much less willing to
send one to a peacekeeping or Stabilization mission its army can't reach.

Success adds delivery and gives each contributor 3 standing and 15 relations
with the host; failure takes delivery away. The state panel shows a UN Mission
tile, and contributors build covert networks in the host faster.

Each row in Missions in the Field shows the mission's progress as a bar, with
its month and strength beside it, and its contributors' flags, the largest
economies first. Any major-power member not under sanctions can press Send a
Contingent on a mission's row, if it is not the host, not at war with it and
has not left that mission before; a country that can send none anywhere sees
one line saying why, and electoral missions take no contingents.

Each mission joined this way costs a quarter of a percent of GDP a year, free
for peacekeeping and Stabilization if you run the peacekeeping program.
Withdraw Contingent costs 2 standing and 10 relations with the host, and a
peacekeeping or Stabilization mission left empty fails.

A member of any rank can pay for a mission instead, with the UN Mission Support
article (Intergovernmental Organizations) in a treaty with its host: at least
£500 a week, at most half a percent of the donor's GDP a year. A sum equal to
the mission's cost (5% a year of the state's share of its country's GDP, at
least £5,000 a week) adds as much strength as one contributor, and all donors
together less than two.

Money doesn't count as a contributor, so it can't save a mission left empty. If
the mission succeeds, a donor that paid at least a quarter of the cost for a
year gains 2 standing and 10 relations with the host. The agreement ends with
the mission, and electoral missions take no money.

![The UN Mission tile on a state panel: an aid mission three months in, working at ×1.31 strength, with no progress yet.](images/UN_mission.png)

## UN programs and great-power stances

A major power's peacekeeping, human rights and arms control programs count
toward the funding pillar while they run (two count in full); Development
Programs counts by its money, whoever gives it. Every program earns standing
after 24 months.

You join or leave a program with Join and Leave in its Ours column under
Programs and Conventions, and fund Development Programs from the World
Development Fund section.

| Program | Requires | Cost | Gives |
|---|---|---|---|
| Peacekeeping | Major power | 0.5% of GDP a year, 100 influence, +5% military goods cost; cannot be ended for ten years | Leverage generation, prestige and +10% army experience gain; covers peacekeeping contingents |
| Development Programs | The World Development Fund founded; you pay your dues and draw no grant | 0.0625% to 1% of GDP a year, by [size](#development-programs-sizes) | Faster infamy decay, prestige, lobbying with the Fund's recipients; the money pays the Fund's grants |
| Human rights champions | Universal Citizenship, Universal Suffrage, Liquid Democracy or Protected Speech | 100 influence | Prestige, refugee ministry impact |
| Arms control | War Crimes Forbidden, Humanitarian Regulations or Limited War | 100 influence, +5% infamy generation | Faster infamy decay, less devastation, cheaper military goods; lower kill rate |

Great powers can also Champion the Order or Undermine the Order, under the
champions in Why UN Authority Is Moving, each using 500 influence while it
holds (as much as leading a power bloc), which count +1 or −1 in the commitment
pillar. Undermining also drains standing, and after 24 months it suspends your
standing benefits until you stop. A program or stance that uses influence needs
that much available to start.

### Development Programs sizes

Fund Development, under your position at the top of the World Development Fund
section, starts a Token contribution. Raise and Reduce move it one size at a
time, and Withdraw ends it; changing size doesn't restart the 24 months before
it earns standing.

| Size | Cost (share of GDP a year) | Infamy decay | Prestige | Standing a month after 24 months | Lobbying with the Fund's recipients |
|---|---|---|---|---|---|
| Token | 0.0625% | +2% | +1% | 0.075 | up to +5% |
| Small | 0.125% | +4% | +2% | 0.15 | up to +10% |
| Modest | 0.25% | +6% | +3% | 0.225 | up to +15% |
| Substantial | 0.5% | +8% | +4% | 0.3 | up to +20% |
| Generous | 1% | +10% | +5% | 0.375 | up to +25% |

Each size doubles the money but adds only a quarter of Substantial's benefits,
so Token and Small buy them most cheaply. The larger sizes pay the Fund's
recipients more and count for more in the funding pillar, which weighs the
money, not the number of contributors.

The lobbying bonus is Grateful Aid Recipients on the UN journal entry: UN
Lobbying Effectiveness with the members the Fund pays. It builds toward the
figure for your size, about two thirds of the way in a year, and fades over a
few years after you stop or cut back, so raising your contribution just before
a vote buys little. The World Development Fund section shows your size, its
share of GDP, its weekly cost and the bonus (Lobbying with recipients) at its
top.

## UN dues and Article 19

Every member that conducts its own foreign policy pays dues, the share of GDP
set by the tier, as a weekly expense; that includes a member whose credentials
the Assembly has rejected. Withhold Our Dues, under the dues in Our
Obligations, saves the money but costs 3 standing, lowers the funding pillar
and weakens every mission. Each month you withhold while dues are assessed is a
month in arrears. After 24 months you lose your vote (Article 19): you cast no
ballot, table nothing, cannot be given a permanent seat, and lose 5 more
standing. Pay Our Dues settles everything owed at once and restores the vote.
Arrears survive leaving and rejoining; only a dissolution writes them off.

The dues paid are the UN's budget. While they stand, the Standing UN Force takes
a tenth of it and the World Development Fund 5% after Charter Reform I or a
quarter after Charter Reform II, and the emergency lending facility lends only
from what is left. Our Obligations shows the split as a table.

## International standing

Standing is your own record in the organization, from 0 to 100, separate from UN
Authority. It starts at 50 when you join.

| Tier | Standing | Effect |
|---|---|---|
| Exemplary | 80+ | +4 diplomatic reputation, faster infamy decay and relations |
| Respected | 60–79 | +2 diplomatic reputation, faster infamy decay |
| Neutral | 40–59 | None |
| Poor | 20–39 | −2 diplomatic reputation |
| Disgraced | below 20 | −4 diplomatic reputation, slower infamy decay; no mandates |

Standing also sways votes on your resolutions and sets how soon you may table
business again (see Tabling UN business).

When the docket offers a convention, it goes to the strongest member with a
claim, ranked by power share and stretched the same way: a great power in good
standing first, a member with a ruined record last.

You earn it by delivering: programs kept for two years, aid and peacekeepers
sent, missions accomplished, mandates discharged, binding resolutions accepted
at a cost, World Court rulings obeyed, referendums held, ceasefire orders
heeded within three months and grain sent through the World Food Reserve. Gains
shrink as standing rises, and voting earns none apart from a kept vote pledge.

Censure, sanctions, arms embargoes, suspended credentials, defiance (of the
Assembly, the court, a ceasefire order or a referendum), abused mandates,
leaving and withheld dues cost it. The World Court and the suspension of
credentials need 20 standing to table.

## The UN panels

The United Nations journal entry and the UN tab in the Diplomacy panel show the
same panels, and a change made in one shows in the other. The tab is grayed
until the journal entry is active; hover it for what is still missing. Every
action is a button beside the figure it acts on, in the panels; the journal
entry's own buttons are the AI's. The tab adds the entry's status text, while a
founding conference sits or after the UN has dissolved, and ends with an Open
Journal Entry button.

![The UN tab of the Diplomacy panel: the overview (membership, tier, standing, the authority bar, the countries, GDP and population pies, the Security Council, the agencies and the headquarters) and the start of the General Assembly.](images/un_tab_overview.png)

The overview at the top is always shown. Its first rows are cells, two to a
row: your membership (with Found, Join or Leave under it), the UN's tier and
enforcement, the General Assembly (what is in session and how you voted, or
that your vote is due), your motions (how many topics are ready, or how long
until you may table again), your dues, your standing, the case against you and,
while it runs, the crisis. Hover a cell for its detail.

Below them are the authority bar, solid to the lower of authority and its
target and pale to the higher (hover it for why the target is where it is),
three pies of the members' share of the world's countries, GDP and population
with the Assembly's membership under them, then the Security Council's five
flags (hover one for the country, click it to open the country), the eighteen
agencies, lit once founded, and the headquarters.

The sections below are open by default when they change month to month, and
collapsed when they are reference:

| Section | Starts | Shows |
|---|---|---|
| General Assembly | Open | The resolution in session: a tally bar (green for, gray not yet voted, red against, with a line at two thirds for the topics that need it) and how many of its twelve months have run, then your vote or the vote buttons and your lean (hover it for its terms), then the topic, the parties, what it does if it carries and the grounds. Delegations and Recorded Ballot sit under it while a resolution is in session; Propose a Resolution takes their place when none is. |
| Why UN Authority Is Moving | Open | A bar for each pillar, with its trend since last month (hover a pillar for how it is computed), then your weight, the tier and the authority cap, the champions and underminers with Champion the Order or Undermine the Order, and the newest ledger entries (collapsed). |
| Missions in the Field | Open | A row for each mission, with its progress bar, its contributors' flags and Send a Contingent or Withdraw Contingent; ended missions below, collapsed. |
| Programs and Conventions | Open | How many countries take part in each program and convention, whether you do, with Join or Leave for a program, and how many are under sanctions. |
| Mandates in Force | Open | The mandates in force, and the case a mandate of yours would take, with Propose the Mandate. |
| Our Obligations | Open | Your dues as a table (paid or withheld, the share of GDP, a week's amount, any arrears, and Seats we carry for subjects with suspended representation), with Withhold Our Dues or Pay Our Dues under them, beside the budget (all members' dues and what the Standing UN Force, the World Development Fund and the lending facility take); any ceasefire order against you or your enemy; under its own World Food Reserve heading, your pledge, the grain in your Strategic Reserve, the most the next aid mission can draw and what has been drawn from you, with Pledge Grain or Withdraw Our Pledge; then each convention you are party to, with your terms under it, and from Strong the UN's reach (shared intelligence, your interest groups' reaction). |
| World Development Fund | Open | While the Fund stands: your position first (what you receive, hover it for why; your contribution's size, share of GDP and weekly cost, and Lobbying with recipients), with Fund Development, or Raise, Reduce and Withdraw, under it; then your GDP per head, the cutoff (hover it for how it was set), the members' average, how many members qualify (at or below the cutoff, seated and paying their dues) and what the Fund pays out a week; then the members it pays this month and how much, the ten largest first and the rest under Show All, or why nobody is paid. |
| Our Record | Open | Your case strength and its parts, and whether it would support a condemnation, sanctions or a mandate. |
| UN Authority History | Open | A chart of authority over time, one bar a year, up to 100 years. |
| Resolutions on the Record | Collapsed | A row for each closed resolution, its title and how it ended, with the rest of its card on hover; Voting Details adds how each member voted. |

The "?" at the right of the tab's header, and at the top of the journal entry,
opens the Help page, How the UN Works. It explains authority, standing,
missions, delegations, dues and the record.

## How the AI uses the UN

AI countries play by the same rules and numbers you do:

- They vote by the same lean and veto rule, in the ninth, tenth or eleventh month
of the session.
- A proposer lobbies for its resolution. On a resolution that accuses a
  country, that country, its allies and its bloc leader lobby against it. Each
  runs up to three campaigns at once on AI members close to the line, starts at
  most one a month and only with influence to spare, and asks for pledges now
  and then, humans included.
- On a resolution that accuses no one, up to two AI members a side with a
  strong stake in the topic (interests of +35, or −35 or less) run one campaign
  each, when they have 300 influence to spare: a nuclear power against the
  prohibition treaty, poor members for a World Development Fund that would pay
  them well. They never run campaigns on human members.
- They table the seventeen non-convention topics through the journal entry's
buttons when their situation calls for it, and reach conventions only through
the docket, so a qualifying human is offered convention business first. They
refer a dispute to the World Court only on odds of 60% or better, and petition
to lift sanctions on themselves only once their case is below 50 and the
sanctions have stood two years.
- They pledge grain to the World Food Reserve when they hold 500 units or more
and grain isn't expensive at home, and withdraw the pledge when it becomes very
expensive or famine strikes.
- They join or leave by what a seat is worth to them: their laws and rank, the
  dues against the grant the World Development Fund would pay them (both as a
  share of their GDP, so a poor country that would draw a large grant wants in
  most), what staying out costs at the UN's tier, the aid and peacekeepers only
  members can ask for, and the conventions they would have to keep. A country
  whose case is close to the line neither joins nor leaves, so it doesn't walk
  out and back.
- Below UN Authority 30 a seat is worth less to a member with every point lost,
  so members leave a failing UN a few at a time as the crisis deepens, those
  with the weakest reasons first.
- They stop paying their dues when their treasury defaults or they undermine
the order. Debt near the ceiling, isolationism and a high levy count against
paying and can add up to it. A member the Fund pays more than its dues keeps
paying even in default, and one that has lost its vote under Article 19 pays
sooner. A healthy member doesn't withhold to save the levy and then pay again.
- Members whose GDP per head is above the members' average often fund
  Development Programs, usually at Small size. So do members with Humanitarian
  Regulations, champions of the order, members with notorious infamy, and
  members with Fund recipients among their subjects, bloc partners and allies.
  Only Humanitarian Regulations and championing make them give more, a size for
  each, and recipients among their own half a size. A member whose GDP per head
  is below the great powers' average, or that borrows, gives less and often
  stays at Token.
- Major powers contribute to peacekeeping for the same kinds of reasons, more
  when missions are in the field. They stop either program when their treasury
  fails or their laws turn against it, and stop peacekeeping at war too, though
  never before its ten years have run.
- They start a program or stance that uses influence only with 200 influence
to spare beyond its cost, and give it up when their influence runs into
deficit.
- Great powers champion or undermine the order for their own reasons:
Humanitarian Regulations or Limited War, a permanent seat and their bloc's
Multilateral Institutions principle pull toward championing; isolationism,
Total War, conventions that cost them, UN sanctions and a heavy record toward
undermining. UN Authority adds only a small pull (a weak UN draws champions, a
strong one makes powers wary), never enough to turn a power on its own.
- They send contingents to missions hosted by allies, bloc partners and
subjects, and bring them home when attacked or short of money. A country holding
a mandate is steered toward the target and the authorized goal.

## How the UN connects to other systems

Nuclear strikes lower peace and order and add to the striker's case, the NPT
reaches threshold states, at authority 60 with the IAEA in place the Nuclear
Program Aid treaty article is forbidden, the TPNW holds its armed parties to a
falling arsenal ceiling, and the NPT, the CPPNM, the TPNW and the Assembly's
verdict on a nuclear use move the nuclear taboo ([Nuclear
weapons](14-nuclear.md)).

The Climate Accord exists only under the Global Warming rule ([Climate and
pollution](15-climate.md)). The decolonization declaration presses colonial
powers and opens supervised referendums ([Colonial empires and
decolonization](12-decolonization.md)), and the space treaty slows the leader
([The space race](16-space.md)).

Exposed covert operations feed appeals, cases and indictments, the headquarters
host and mission contributors build networks faster, electoral observers halve
Election Interference's cut to electoral confidence, and the Convention on
Cultural Diversity eases the Foreign Cultural Benchmark ([Cultural hegemony and
covert warfare](11-influence.md)). The same convention slows homeland loss
([States and population](08-states.md)).

The World Food Reserve draws on Strategic Reserves, and the World Development
Fund pays into the investment pool ([Economy and construction](03-economy.md)).
Power blocs gain cohesion when the UN is Moribund or gone, and the Multilateral
Institutions principle strengthens membership benefits
([Diplomacy](09-diplomacy.md)).