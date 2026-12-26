# Cultural Hegemony: specialties, reach, soft power and bids

Owner's request, 2026-12-18, from a brainstorm. A design: why, what the owner decided, the design by pillar, the build
order, and the calls the designer (Claude) made, each marked as such. Nothing here is built. Every figure is a first
guess to be tuned. The system's reference is `docs/systems/mod_systems/cultural_hegemony.md`; the player's account is
`docs/player_guide/11-influence.md`.

## 1. Why

The owner, on how the system plays today: "I like it in principle, but I usually don't interact with it much. It's more
set and forget." Some of that is wanted ("I don't particularly want players to have to micromanage"), but "it is very
rare to want to reevaluate your policies or strategy as circumstances change", "I usually do more or less the same
thing no matter what", and the player "typically is the number one cultural power by the time the system activates".

What the system doc shows behind each complaint:

- **Every lever is "more is better".** Program Funding and the five programs have a price and no opportunity cost. The
  one either/or is Global Media Campaign against Cultural Protectionism. A country that can pay runs everything.
- **One number and one leader.** Share is a single world figure, and only the leading power presses on anyone (the
  Foreign Cultural Benchmark, the model's movement pressure). Nothing about a particular neighbor changes what a
  country should do.
- **The inputs follow from a strong economy.** Art output, standard of living, prestige, technology firsts and
  monuments all come with being the richest country, so the richest country leads without choosing to.
- **The decisions are on the trailing side.** The embrace-or-resist events and Pressure to Conform are the system's
  real dilemmas, and a player who leads never meets them.

## 2. What the owner decided

From the brainstorm's list, the owner's words on each idea kept:

1. **Specialties in slots**, in place of the designer's four broad postures: "have a bunch of options, more specific
   than your ideas, and you get a handful of 'slots' to fill. So France might choose some that emphasize art and
   language, Italy chooses food and tourism, and Britain chooses science and finance focused ones. Maybe each new
   medium opens a slot."
2. **Focus countries**: approved with the above ("Awesome idea").
3. **Soft power as a currency**: "Cool!"
4. **Art exports**: "Good idea, but maybe both (with different coefficients)?" Production stays; exports are added.
5. **Reach by kinship**: "Good idea - language especially."
6. **Bids** for world events: "Love it!"
7. **Niche specialization** for small countries: "Love it!"

After reading the first draft, the same day:

8. **A rich country should dominate what it chooses.** "Does a super rich country still dominate in the things that
   they choose as their specialties? I think they probably should." Fit is now led by scale (§ 4.2).
9. **Art coefficients**: production ×0.5, exports ×1 (§ 9).
10. **A clear warning** wherever a choice would do nothing, the Signature above all: "so that players don't
    accidentally choose specialization when it won't help them" (§ 4.4, § 4.5).
11. **One-word names**, splitting where a pair is really two things: "given how important economics are, probably
    finance and commerce could be legitimately just split into those two" (§ 4.3).
12. **No fine art trade advantage** from the system, "since exports are feeding into cultural hegemony" (§ 9, § 10).

A third round, the same day:

13. **Names.** Two words are fine; it was "thing and thing" that jarred. Martial (not Arms), Prosperity kept, Digital
    Culture back to two words.
14. **The interface** needs its own section: "A critical aspect for this is making sure the information is properly
    conveyed to the player, ideally in a concise and crisp form" (§ 11).
15. **The largest economy.** "I am a little bit worried about removing the main thing that you had holding the largest
    economy back ... a 25% increase or decrease is not that much." The worry was right, and § 4.2 is rebuilt around a
    contested prize for each specialty.

Not chosen, and not in this spec: media-era resets of old pull, fading art and monument pull, bloc-pooled culture,
backlash against a dominant power, the hypocrisy penalty, network-era blowback and the cultural cold war. Section 12
says which of them this design leaves room for.

## 3. The design in one page

- A country fills a few **slots** from a catalog of eighteen **specialties** (Cuisine, Cinema, Science, Finance and so on).
  Each specialty carries a fixed world **prize** of cultural pull, split among the countries that slot it by their
  share of the world in that field. A rich country takes most of the prize in the few it chooses and none of the
  rest. Each new medium opens a slot.
- A small country can instead declare one specialty its **Signature**: one slot, counted as a mid-sized producer whatever
  its real size, judged on how specialized it is. The panel says plainly when declaring one would lose pull.
- Cultural pull lands unevenly. **Reach** from one country to another rises with a shared language above all, then
  shared heritage and religion, bloc and subject ties, and a Cultural Institute. The power that presses on a country is
  the one with the most pull *there*, which need not be the world's leader.
- **Cultural Institutes** stop being one world-wide switch and become a few placed in chosen **focus countries**.
- Share earns **Soft Power**, a stock spent on a short list of large, timed actions and on bids.
- Every few years the world awards a **World's Fair, an Olympic Games or a World Cup**. Countries bid Soft Power and
  money; the host gets a pull spike that fades.
- The art term counts **production and exports**, with exports weighted double.

What each pillar answers:

| Complaint | Answered by |
|---|---|
| Nothing to choose between | Slots are scarce against the catalog; Soft Power is scarce against its uses; institutes are scarce against countries |
| No reason to look again | A new medium opens a slot; a rival moves into our specialty and our cut shrinks, or leaves one open; a focus country changes side; a bid comes up; a rival's reach overtakes yours somewhere |
| The same play every game | Fit depends on what the country's economy is specialized in |
| The player always leads | Exports and reach reward being heard abroad, not only being rich; a rich country can win at most six of the eighteen specialty prizes, a third of that pull, however rich it is; regional leaders hold their own language sphere |
| Nothing to do when small | The Signature, and a regional benchmark a mid-sized power can hold |

## 4. Specialties and slots

### 4.1 Slots

A country with the Ministry of Culture has one slot. Each medium it has researched adds one:

| Slot | Opens with |
|---|---|
| 1 | Ministry of Culture Established |
| 2 | Film |
| 3 | Mass Media (the Electric Telegraph under *Early Unlock*) |
| 4 | Television |
| 5 | Wireless Internet |
| 6 | Social Media |

Six slots against eighteen specialties (designer's call; the owner said "a handful"). Program Funding's cap
keeps its own sources. Repealing the Ministry empties the slots at the next monthly update, as it stops the programs
today, but establishment (below) is kept.

### 4.2 Prizes, weight and establishment

**Why a prize.** The first draft paid each specialty a flat amount by fit, half of it specialization. The owner asked
that a rich country dominate what it chooses, and the second draft let scale lead. That removed the check on the
largest economy and did worse: every country has six slots, the richest has the best fit in all six, so specialties
widened its lead. Slots hold a country back only if what a slot can win is contested. So:

- **Each specialty has a world prize**, the same for all eighteen: 3% of the world's raw pull before specialties (first guess). It was a fixed 30 here until the owner's save showed a leader at a raw score of 1,642 (2026-12-18); the worked figures below still use 30 as the prize. A cut is added after the Pull Multiplier, so the prize is worth the same to whoever wins it.
- **Weight.** A country that slots a specialty has a weight in it, read at each cultural recount:
  `weight = scale × (0.5 + specialization) × establishment`.
  - *Scale* is the country's share of the world's output in the specialty's field, uncapped.
  - *Specialization* is a location quotient from 0 to 1: the field as a share of the country's own output, against
    the same share for the world. The world's average scores a half (so ×1); twice it or more scores 1 (×1.5); a
    field the country barely touches scores near 0 (×0.5).
- **The cut.** A country's pull from a specialty is `prize × weight / total weight` of the countries that slot it. The
  total counts as at least 0.10, so a lone small producer does not take a whole prize.
- **Fit**, from 0 to 1, is `weight / 0.10`, capped at 1: a tenth of the world's output at average specialization is
  full fit. The specialty's own modifier scales with fit, not with the cut, so rivals contest a country's pull and
  never its perk.
- **Foremost.** The country with the largest cut of a specialty is the world's foremost in it. It is a title the
  panel shows, with no bonus of its own; the cut is the reward.
- **Establishment** is per specialty and per country. It rises while the specialty is slotted, to full in about five
  years, and falls at a third of that speed while it is not. It is never reset, so swapping a specialty out and back
  loses little, and nothing is gained by toggling (the owner's micromanagement default, CLAUDE.md § Design defaults).

Worked through, with the leader holding 30% of the world's film output at average specialization:

| Who slots Cinema | The leader's cut | The others' |
|---|---|---|
| The leader alone | 30 of 30 | |
| The leader, a rival with 10% and one with 5% | 20 | 6.7 and 3.3 |
| Not the leader; powers with 6% and 4% | 0 | 18 and 12 |

What this does:

- **A rich country dominates what it chooses.** It takes most of each prize it enters.
- **It cannot dominate everything.** Six slots are six prizes of eighteen. However rich the leader, two thirds of the
  world's specialty pull is out of its reach, and what it does not slot counts for nothing there.
- **Where to compete is a decision.** A mid-sized power does better in a field the giants ignored than as third in a
  crowded one, and should look again when a giant moves in or out. That is the reason to reopen the panel.
- **The size of the check is one number.** The eighteen prizes together (540) against the rest of the world's raw
  pull set how far specialties level the table. If the leader holds 30% of the rest, specialties pull it toward a
  third at most, and lower when rivals contest its six. The prize is tuned from the observer run (§ 12).

Specialties with no field of output (Faith, Ideology, Martial) define scale and specialization in the table's terms.

### 4.3 The catalog

A draft. The final list, each fit's exact inputs and each modifier's figures are settled at build, where the inputs
can be checked against the goods and buildings the mod has.

| Specialty | Needs | Weight is read from | At full fit, beyond pull |
|---|---|---|---|
| Art | | Fine art output | Prestige; Soft Power income |
| Language | | Literacy, universities, the language's audience abroad (§ 5.1) | Stronger reach to countries that share the language; assimilation; faster lingua franca progress (§ 5.3) |
| Cuisine | | Wine, liquor, groceries, coffee, tea and other food output | Tourism output; trade advantage in those goods |
| Tourism | | Tourism output, monuments | Tourism output; Soft Power from visitors |
| Faith | A state religion | The share of the world's people who share it | Reach to coreligionists; loyalists |
| Science | | Universities, technology firsts | Technology spread; qualifications; migration attraction for the educated |
| Finance | | Financial districts, investment held abroad | Power bloc leverage; reach into countries we invest in |
| Commerce | | Trade volume | Soft Power actions cost less in trade partners; reach into them |
| Fashion | | Luxury clothes, luxury furniture, porcelain | Trade advantage in them; prestige |
| Industry | | Tools, engines, automobiles and other manufactured exports | Trade advantage in them; company prestige |
| Martial | | Power projection, wars won in the last generation | Prestige; reach to subjects and allies. The infamy term counts double |
| Ideology | | Our political model's share of world culture; legitimacy at home | The model's movement pressure abroad is stronger, and so is the resistance it meets |
| Prosperity | | The standard-of-living lead, welfare institutions | Mass migration attraction; a heavier benchmark on those who trail |
| Sport | | Population, standard of living, past hosts | Better odds and medals in the Games and the Cup (§ 8); loyalists |
| Cinema | Film | Film output | Reach, less dependent on language |
| Music | Mass Media | Broadcast output | Reach; mass migration attraction |
| Digital Culture | Video Games | Digital asset and digital access output | Reach that ignores half the language gap |
| Space | The Space Race rule, a first | Space Race firsts | Prestige; military and society research |

No name joins two things with "and" (the owner's call; two-word names are fine). Finance and Commerce are two
specialties, since a country can be the world's banker without being its trader. The other pairs were one thing under
two names and took the plainer one.

The owner's examples fall out of fit: France slots Art with Language, Italy Cuisine with Tourism, Britain Science
with Finance.

### 4.4 The Signature

A country may declare one slotted specialty its Signature. It then uses that one slot only.

- **A seat at the table.** Its scale counts as 5% of the world's output in the field where its real share is lower,
  so its weight rests on specialization: a small country that makes one thing well takes a real cut (22 of 30 alone
  at full specialization, less against rivals).
- The stand-in scale applies in full while the country's cultural share is under 2% and falls in a straight line to
  nothing at 10%, where only real scale counts. This is a soft cap, not a gate: a large power may declare one, and
  § 4.5 makes sure it knows it would lose by it.
- **Dependence.** A niche travels on the leading power's channels. The Signature's cut is scaled by the reach of the
  country's benchmark power into it (half at no reach, full at full reach), the country's own benchmark penalty is a
  quarter heavier, and Cultural Protectionism and a Signature exclude each other. The player's choice is whether to
  ride the leader or resist it.
- Changing the Signature is a slot change like any other: the new one's establishment starts where it stood.

### 4.5 Warnings

No choice in this section should be able to do nothing, or do harm, without the panel saying so first.

- **Declaring a Signature** always shows the comparison: "Specialty pull now: +X from N specialties. With a Signature:
  +Y." When Y is lower the line is red, the button's label becomes "Declare Anyway" and a confirmation repeats the
  figures. The AI never declares one that loses.
- **An outgrown Signature.** When a country's share has risen until its Signature wins less than its slots would,
  the overview shows an alert, "Signature outgrown", with the same comparison. Nothing is revoked for the player.
- **A poor fit.** The picker lists candidates by the pull they would win here, each with the reason ("3% of world
  output; three rivals hold 40%"). A candidate under a quarter fit is marked Poor Fit in red, and a slotted specialty
  that falls under it raises an alert.
- **A specialty that can't work**, such as Faith without a state religion or Space with the rule off, is grayed with
  what is missing, not offered at zero.

## 5. Reach

### 5.1 The audience

A country's raw pull is multiplied by its **Audience**: the population of other countries whose primary culture shares
its language, as a share of the world outside it (a shared language group counts a third). A tenth of the world or
more gives the full +25%, added beside the pull multiplier. It is counted at the recount for every country, one pass
over the country list each.

As built (2026-12-18) it is a multiplier, not the flat +20 of the first draft: a flat term would hand a small country
that shares a large neighbor's language as much pull as the neighbor's whole art output.

### 5.2 Reach between two countries

`reach(A → B)` multiplies what A's culture does in B. It starts at 0.6 and adds:

| Tie | Adds |
|---|---|
| B's primary culture shares A's language | +0.5 |
| Shares the language group only | +0.2 |
| Shared heritage | +0.1 |
| Shared state religion | +0.1 |
| Same power bloc | +0.15 |
| B is A's subject | +0.25 |
| A's lingua franca (§ 5.3) | up to +0.3, for every B |
| A has a Cultural Institute in B (§ 6) | +0.4 |
| B runs Cultural Protectionism | −0.3 |

Language is the largest tie, as the owner asked. `shares_language_trait_with_any_primary_culture` and its group form
are already used in the mod's triggers.

### 5.3 The lingua franca

While a country ranks first, its language gains lingua franca progress, a world variable per language that rises about
a point a year (faster with Language slotted) and falls at half that speed once another language leads.
Every country whose primary culture has that language gets the reach bonus, not only the one that earned it, so a
successor that shares the language inherits it.

### 5.4 The benchmark becomes local

Today every trailing country is pressed by the world's leading power. With reach, country B's **benchmark power** is
whichever of the top five has the largest `share × reach(→ B)`. The Foreign Cultural Benchmark, the model's movement
pressure, the events that name "the hegemon" and Sponsor Kindred Organizations all read B's benchmark power.

This is the change that makes second place matter: a power with 12% of the world and a shared language can be the
benchmark across its own sphere while another leads the world. It costs five reach evaluations per country per recount.
The overview's Leading Powers row gains "Your benchmark: X" when that is not the world's leader.

Fallback if the cost or the event rewrites prove too much: keep the world's leader as the only benchmark power and
scale its effects in B by its reach into B.

## 6. Focus countries and Cultural Institutes

Cultural Institutes become placed. A country opens an institute **in** another country, from that country's diplomatic
actions ("Culture: Open a Cultural Institute"), as covert operations are launched today.

- **How many.** Two, plus one each at institution levels 3 and 5 of the Ministry of Culture. Each costs 50 influence
  while it stands (three match today's 150) and 100 Soft Power to open.
- **What it does there.** +0.4 reach into the host. The opener's Soft Power actions aimed at the host cost a quarter
  less. A little tourism and migration flows from host to opener. Relations drift up.
- **Why move one.** The host changes model, joins a rival's bloc, enacts Cultural Protectionism, goes to war with the
  opener, or a rival's institute arrives. Two powers with institutes in one host each get +0.25, not +0.4.
- **The host's say.** The AI accepts by relations and by its own posture; a host under Cultural Protectionism refuses.
  A host may close a foreign institute, at a cost in relations. War closes it.
- **No toggling.** An institute's effect builds over two years and that progress is kept for five years after it
  closes, so reopening in the same host doesn't start from nothing.
- **Today's program.** The world-wide +10% pull of Cultural Institutes goes. In its place the opener's pull multiplier
  gains +3% for each institute standing.

## 7. Soft Power

A country stock, shown in the overview beside Programs.

- **Income**, monthly: `2 + share`, so a 10% power earns 12 a month. Art, Tourism, a Signature (×2) and hosting
  a world event add to it. Infamy above 25 cuts it.
- **Cap**: three years of income, and never under 100. A full stock earns nothing, which is the pressure to spend.
- **It is not influence.** Influence is capacity and pays for standing things (programs, institutes). Soft Power is a
  stock and pays for acts (designer's call; the alternative, moving the programs onto Soft Power upkeep, would make it
  one more "always on" bill).

The actions are few, large and timed. Each lasts five years and cannot be repeated on the same target while it runs,
so a player uses one every year or two, not every month. Costs are multiplied by `1 / reach` into the target.

| Action | On | Cost | Effect |
|---|---|---|---|
| Open a Cultural Institute | A country | 100 | § 6 |
| Charm Offensive | A country | 150 | Relations and treaty acceptance up; our infamy counts less with them |
| Champion a Movement | A country | 200 | The movement our model raises there gains support, openly (Covert Ideological Subversion without the agency or the denial) |
| Scholarships | A country | 150 | Educated migrants from there to us; a little technology spread to them; reach +0.1 while it runs |
| Rally the Assembly | The UN | 150 | Sway on one vote, if the United Nations rule is on |
| Bid for a world event | The world | § 8 | § 8 |
| Call a Boycott | A world event | 200 | § 8 |
| Cultural Renaissance | Ourselves | 250 | Halves our benchmark penalty; establishment rises twice as fast |
| Rehabilitation | Ourselves | 300 | Up to 10 infamy goes at once (a tenth of it until 2026-12-26) and infamy decays faster while it runs. Not while we are at war |
| Offer Mediation | A war we are not in | 200 | Both sides lose war support each month we mediate; prestige and Soft Power for us if they make peace while it runs. Shown only while such a war is on |
| Court a Bloc Member | A country in another's power bloc, or in none | 200 | Our leverage there rises at once and generates faster while it runs |
| World Heritage | One of our monuments | 250 | That monument counts double toward pull and raises tourism in its state, for good. One nomination every ten years; needs the United Nations rule |
| Institute as Cover | One of our institutes | 100 | Our covert operations in the host cost less and are harder to detect while it runs. If one is caught, the institute closes, relations fall and we lose 200 Soft Power. Needs the Covert Warfare rule |

The AI spends on the same table from weights, as it runs the programs today.

## 8. Bids

Three recurring world events, awarded by bid and held four years after the award:

| Event | First awarded | Every | Suits |
|---|---|---|---|
| World's Fair | When the journal entry opens | 5 years | Industry, Science, Art |
| Olympic Games | Once Mass Media (or its early stand-in) is known | 4 years | Sport, Prosperity |
| World Cup | Television | 4 years, two years off the Games | Sport, Music |

- **The call.** An event to every country with the journal entry: no bid, a modest bid, a serious one or a lavish one
  (100, 250 or 500 Soft Power, with a sum of money that grows with GDP). A **standing instruction** in the panel
  (never, modest when affordable, ask me) answers the call without the event, for players who don't want the prompt.
- **The award.** A weighted draw among bidders. Weight comes from the bid, cultural share, the suited specialties'
  fit, infrastructure in the host state and relations with the world; it falls with infamy and with having hosted
  that event in the last twenty years, so the same country does not host every time. Anyone may bid: a small country's
  bid is a long shot, not a forbidden one.
- **Losing.** Half the Soft Power and all the money come back.
- **Building.** For four years the host pays a weekly cost. About half of builds pass without incident. The rest
  draw one event from a pool of five or so, weighted by the host's circumstances: overruns (likelier with little
  spare construction), a labor dispute (likelier with weak labor laws), a corruption scandal, residents displaced, or
  a design the world admires (a larger spike). Each offers a choice with a cost, such as paying, cutting corners for
  a smaller spike, or leaning on the workers. No host sees the same build event twice running.
- **Hosting.** In the year itself: a raw pull bonus of +15 that fades over eight years, tourism output in the host
  state, prestige, and Soft Power income for a year. One event during it, drawn from triumph, scandal, protest and, if
  it was boycotted, empty stands.
- **Boycotts.** A country with a truce, a rivalry or a war against the host may Call a Boycott. Countries in its bloc
  and its sphere of reach follow by relations. Each boycotter cuts the host's spike a little and loses a little itself.
- **Taking part.** Countries that attend the Games or the Cup get a small prestige result from population, standard of
  living and Sport's fit.

The panel gains a World Events section: the next three events, their hosts or the date of their call, our standing
instruction, and past hosts.

Name clash to settle at build: International Cultural Outreach is `ch_world_exposition` in script. The World's Fair
needs a different stem.

## 9. Art: production and exports

`cultural_pull_from_art` becomes the sum of two terms on the same min-of-absolute-and-world-share pattern it uses now:

- **Production**, as today, at ×0.5.
- **Exports**, the country's fine art exports against the world's, at ×1.

A country that exports none of its art keeps half of today's term; one that exports all of it gets one and a half
times it (the owner's coefficients). `market_goods_exports` is a market figure, so in a shared market it is divided
among members by their share of the market's fine art production, as production itself is counted by state to avoid
the same overcount.

Because exports now feed pull, nothing in the system grants **fine art trade advantage** (the owner's call): the
Cultural Hegemony modifier loses that line and no specialty carries it, so pull cannot raise the exports that raise
pull. A country can still push its art abroad with the ordinary trade tools, which is a choice with a cost.

To measure from a late observer save before the weights are final: how much fine art crosses borders at all. If very
little does, the export term needs a floor or a lower bar for full marks.

## 10. What changes in what exists

- **Programs.** Funding, Outreach, Global Media Campaign, Cultural Protectionism and Sponsor Kindred Organizations
  stay. Cultural Institutes changes as in § 6.
- **The Cultural Hegemony modifier** (the share-scaled bonus list) stays, but changes. Fine art trade advantage goes
  (§ 9, the owner's call). Tourism output and leverage, which specialties now grant, give half what they did, so the
  specialties are where a country's character comes from (designer's call). Both are balance changes for existing
  leaders.
- **Events.** The trailing-side events read the benchmark power (§ 5.4). New events are the bid chain's.
- **Panels.** § 11.
- **State.** Slots, establishment, institutes, Soft Power and standing instructions are country variables, so a civil
  war's winner keeps them. The new standing modifiers are declared on the journal entry, as the current ones are.
- **AI.** Picks the specialties with the largest expected cut, re-picking only when a slot opens or another's expected
  cut passes a slotted one's by a margin; places institutes by reach gained; bids by a standing weight; declares a Signature under 2% share.
- **Game rule.** All of it sits under the existing Cultural Hegemony rule; no new rule (designer's call).
- **Player guide.** `11-influence.md` gains Specialties, Reach, Focus Countries, Soft Power and World Events, each a
  system the player works through. The catalog is one table; the bid events go in the events appendix.

## 11. The interface

The design adds four things to watch and a dozen things to decide. It only works if the panel shows, at a glance, what
needs the player and what each choice would win. This section follows `docs/guides/gui_style_guide.md`; the rule
numbers are that guide's.

### 11.1 Principles

1. **The panel tells the player when to look.** The whole design rests on choices that are worth revisiting only now
   and then, so the panel has to say when "now" is. An **Attention** strip under the overview lists what waits, one
   line each, and is absent when nothing does (§ 11.3).
2. **Every choice shows its result before it is made**, as a figure: the pull a specialty would win here, our odds at
   each bid, what an action costs in this country. No choice is made on a description alone.
3. **One line, one figure, the working on hover** (rules 2 and 3). A row says "Cinema: +20"; its hover gives the five
   lines that make 20.
4. **Rivals are flags.** Who else slots a specialty, who is foremost, who a country's benchmark power is, who hosts:
   each is a flag that names itself on hover and opens the country on click (rule 4).
5. **Calls to action read live** (rule 5): an empty slot, an open bid, a full Soft Power stock. Weights and cuts are
   stored at the recount, and their hover says "as of the last recount".
6. **How it works is on the Help page** (rule 1), under new subheadings: Specialties and Prizes, The Signature, Reach,
   Soft Power, World Events. The live sections carry no explanatory notes.
7. **Each coined term is a concept**: Specialty, Prize, Fit, Foremost, Signature, Reach, Benchmark Power, Audience,
   Soft Power.

From `docs/guides/gui_review_lessons.md` (the December 2026 review of every tab, #2705), the points this design
runs into:

- **The choice in force is drawn pressed, never grayed** (`down`, not `enabled`): the standing instruction's
  three-way switch, the Ours and The World toggle if it comes to that, and the specialty a tile already holds in the
  picker.
- **Dim what cannot be used, not what is merely not in use.** A locked slot is dimmed; an empty one is bright and
  reads "Choose". A specialty we could slot but have not is at full color in the picker and in World Specialties.
- **One "Label: value" per line, the word said once in a column head.** The picker's columns carry "Our share",
  "Rivals" and "Would win" in the head, and a row prints figures only.
- **Counts read "Label: N"** ("Rivals: 1", "Institutes: 2 of 3"), so nothing needs a plural.
- **A figure the player wants to fall is colored for that** (`|=-`): a rival's weight, the benchmark penalty.
- **A right-aligned cell beside a left-aligned one gets a fixed gap**, and a row in a scrollbox is about 20 narrower
  than the box; the picker is a popup with a scrolling table, so both apply.

### 11.2 The tab, top to bottom

The Hegemony tab of the Society panel and the journal entry keep composing the same section types.

| Section | Starts | Shows |
|---|---|---|
| Overview | Always shown | Today's readings, plus three boxes (§ 11.3) |
| Attention | Shown only when something waits | One line per call to action (§ 11.3) |
| Specialties | Open | The slot row and, under it, World Specialties (§ 11.4) |
| Soft Power and Programs | Open | The stock, the actions running, and today's Cultural Programs rows (§ 11.6) |
| Focus Countries | Open | Our institutes and our sphere (§ 11.5) |
| World Events | Open | The three events (§ 11.7) |
| Top Cultural Powers | Open | As today, with each power's specialties as a row of small icons |
| Where Our Pull Comes From | Open | As today, with new bars: Audience, Specialties (hover: each specialty's cut), and Art as two rows, Production and Exports |
| Political Models of the World | Open | As today |
| History | Open | As today |

That is ten sections where there are five. Cultural Programs joins Soft Power so that everything the country spends on
is in one place (designer's call). If the tab still scrolls too far in game, the fallback is two views behind a
toggle in the header, Ours (through World Events) and The World (the rest).

**As built, 2026-12-18 (owner's split).** The tab runs: Overview, Top Cultural Powers, Where Our Pull Comes From,
Specialties, Soft Power, Cultural Programs, World Events, and Political Models of the World with the history folded
into it. Attention and Focus Countries are not built. In the Timeline Extended window's full screen the same sections
stand in three columns by question: where we stand (the first three), what we choose (Specialties, Soft Power,
Cultural Programs) and the world stage (World Events, Political Models). `test_cultural_hegemony_layout.WIDE_COLUMNS`
holds both orders.

### 11.3 The overview and the Attention strip

Three boxes join the overview's grid, each an icon with three short lines (rule 4):

| Box | Lines | Hover |
|---|---|---|
| Specialties | Six small slot icons, lit, empty or locked; "+74 pull"; "Foremost in 2" | Each specialty's cut |
| Soft Power | A bar of the stock against its cap, with next year's income as a pale segment; "212 / 430"; "+12 a month" | Where the income comes from |
| Benchmark | The benchmark power's flag; "Reach into us: ×1.3"; the penalty | The ties that make the reach. Replaces today's red Benchmark icon, and shows "None" for a country with no benchmark power |

The Attention strip's lines, each a click that opens its section:

| Line | When |
|---|---|
| "A specialty slot is empty" | A slot is open and unfilled, including a new one from a medium just researched |
| "Soft Power is nearly full" | The stock is within six months of its cap |
| "The Olympic Games are open for bids" | A call is open and the standing instruction is Ask Me |
| "Signature outgrown" | § 4.5 |
| "Poor fit: Fashion" | § 4.5 |
| "Italy has overtaken us in Cuisine" | We lost Foremost at the last recount; cleared at the next |
| "Our institute in Brazil is closed" | Closed by the host or by war; cleared when the slot is used again |
| "France is now our benchmark power" | It changed at the last recount |

A new slot, a bid call and a lost Foremost also raise the mod's ordinary notification, so a player who never opens
the tab still hears of them. Nothing else in the system interrupts.

### 11.4 Specialties

**The slot row.** Six tiles in a row of fixed width. A filled tile shows the specialty's icon, its name beneath, the
cut as a figure ("+20"), a thin bar of establishment under the icon while it is below full, and a small laurel when we
are Foremost. An empty tile reads "Choose". A locked tile shows its medium's technology icon, dimmed, and its hover
says "Opens with Television". The Signature's tile is drawn larger with the other tiles dimmed behind it.

**A filled tile's hover**, one "Label: value" line each (rule 3, the Workshop note on plain tooltips):

- Our share of world film output: 30%
- Specialization: ×1.0
- Establishment: 80%
- Also competing: France, Italy (flags)
- Prize: 30
- Our cut: 20
- Then the specialty's modifier at our fit.

**The picker** opens from a tile, as a popup. It is a table of the eighteen, sorted by the pull each would win here:

| Column | Shows |
|---|---|
| Specialty | Icon and name; hover for its modifier at our fit |
| Our share | A bar of our share of the world in its field, with a thin line at a tenth |
| Rivals | The flags of the three largest weights among those who slot it, and "+4" for the rest |
| Would win | The cut we would take at full establishment, and in brackets what we would take today from where our establishment stands |
| | The Choose button, or Replace when the tile is filled. A specialty that cannot work is grayed with what is missing (rule 6); Poor Fit is a red tag |

Under the table: Declare a Signature, with the comparison line from § 4.5 always shown.

**World Specialties.** A grid of the eighteen icons, three rows of six, each with the flag of its Foremost country
beneath and ours ringed. Hover one for its top three cuts and how much of the prize is unclaimed. This is the one
place that shows which fields are crowded and which are open, in the space of a few lines.

### 11.5 Focus Countries and reach

**Our institutes**, a table: the host's flag and name; a reach bar from 0 to 2 with a thin line at 1; the ties as a
row of small icons, each lit or dimmed (language, heritage, religion, bloc, subject, institute); the host's benchmark
power as a flag; a status word (Building 60%, Standing, Shared with France); a Close button beside the row. A free
slot is a row that reads "Institute available" and says on hover where to open one.

**Our sphere**, one line: "We are the benchmark power of 14 countries", with the list on hover, and the change since
the last recount as an arrow. If the mod's journal map coloring can carry it, a map mode colors each country by its
benchmark power; that would be the clearest picture of the spheres, and is to be tried at build, not promised.

**On another country.** Its National Info Cultural Hegemony tab gains one block: our reach into it with the ties,
its benchmark power, the institutes it hosts, and its specialties. Each "Culture: ..." diplomatic action's tooltip
gives the cost here and why ("150, less a quarter for our institute, ×0.8 for reach").

### 11.6 Soft Power and Programs

The stock as a bar against its cap, with next year's income as a pale segment (rule 5's translucent segment). Under
it, **Running**: one row per action in force, with its target's flag and the date it ends. Then the actions aimed at
ourselves or the world (Cultural Renaissance, Rally the Assembly), each with its cost and button. Actions aimed at a
country are launched from that country and only listed here while they run. "Not enough Soft Power" is said once
above the rows, not on each (rule 6). Today's Program Funding and program rows follow unchanged.

### 11.7 World Events

Three rows, one per event: its icon; the host's flag and the year, or "Call in 14 months"; our standing instruction
as a three-way switch (Never, Modest, Ask Me); and, while a call is open, our chance as a bar. Past hosts are on the
row's hover. The bid event itself lists each tier with its cost and our chance at that tier ("Serious: 250 Soft
Power, about 18%"), so the choice is between figures.

### 11.8 Art

About thirty placeholders to start (rule 10): eighteen specialty icons, the slot tile's three states, three event
icons, Soft Power, Foremost's laurel and the six tie icons. They are listed in a `cultural_hegemony_gui_icons.md` when
the first of them is used.

## 12. Build order

**Status, 2026-12-18.** Slice 1 is built and not yet seen in game: art exports, the Audience, reach on the world
leader's benchmark, the lingua franca. Its additions to the panel are hovers only (the Art row, the Pull Multiplier
row, the Benchmark icon); Art stays one row with production and exports in its hover, since each row reads its
value every frame and a second row would double the walk. Reach does not yet scale movement pressure. The owner's
save showed the Art hover and the Audience reading in game the same day.

Slice 2 is built and not yet seen in game: the eighteen specialties, six slots, the prize as 3% of the world's raw
pull, establishment, Fit and the modifiers, Foremost, the Signature, the AI's choices and the panel's Specialties
section. § 11.4's panel followed the same day: the six slot tiles, the picker popup and the World Specialties
grid. It differs from § 11.4 in two ways. The Signature's tile is tinted gold rather than drawn larger, with the
held slots dimmed beside it. Declaring a Signature that would win less than the slots asks no confirmation; its button
reads Declare Anyway and its tooltip repeats the two figures. The eighteen icons and the laurel are placeholders,
listed with their subjects in `docs/systems/cultural_hegemony_gui_icons.md` § Specialties. How it works and the play-test checks:
`docs/systems/mod_systems/cultural_hegemony.md` § Specialties, `docs/testing/cultural-hegemony-playtest.md`.

Slice 3 is built in part and not yet seen in game: the Soft Power stock, Cultural Institutes as pacts in other
countries (the old program is gone), four acts abroad (Charm Offensive, Champion a Movement, Scholarships, Court a
Bloc Member) and three at home (Cultural Renaissance, Rehabilitation, Rally the Assembly), with the panel's Soft
Power section. One of each act runs at a time per country, which is narrower than § 7's "not on the same target".
Still to build from §§ 6 and 7: Offer Mediation, World Heritage, Institute as Cover, the host's say over an
institute, an institute's two-year build-up, and § 11.5's institute table and block on another country's tab.
`docs/systems/mod_systems/cultural_hegemony.md` has the as-built detail.

Slice 4 is built and not yet seen in game: each census picks every country's benchmark power among the top five
(the one ahead of it whose share times reach is largest), and the Foreign Cultural Benchmark, a Signature's
dependence and the model pressure read it. A country measured against a power other than the world's leader gets
that power's model at the weaker, fixed strength. Left as they were: the trailing-side events' own pick of a strong
power, the events about the world leader's model, and Sponsor Kindred Organizations, which still keys on the
world's leader. The hover names the benchmark power; there is no separate overview line.

Slice 5 is built and not yet seen in game: the World's Fair, the Olympic Games and the World Cup from one monthly
tick, bids in Soft Power with a standing instruction, the weighted draw, the build with five incidents, the host's
year, taking part, boycotts and the panel's World Events section. The money is paid by the winner alone, which is
what "all the money comes back to a loser" amounts to. Not built from § 8: infrastructure and relations with the
world in the draw, tourism in the host state alone, a list of past hosts (the last one is on the hover), and the
chance as a bar. As-built detail: `docs/systems/mod_systems/cultural_hegemony.md` § World Events.

Each slice ships on its own and leaves the system working.

1. **Measurement.** Art exports (§ 9), the Audience term (§ 5.1), reach as a multiplier on the world leader's effects
   (§ 5.4's fallback), the lingua franca. No new controls. It changes who leads, so it goes first and gets an observer
   run before anything is tuned on top of it.
2. **Specialties.** Slots, fit, establishment, the catalog, the Signature, the picker.
3. **Soft Power and focus countries.** The stock, the placed institutes, the action table.
4. **The local benchmark.** § 5.4 in full, with the event rewrites.
5. **Bids.** The three events, boycotts, the World Events section.

What to check in observer runs after slices 1 and 2: the leading share at 1936 is usually under 30%; at least three
countries hold 10% or more; the largest economy leads in fewer than about two games in three; no specialty is slotted
by more than half the powers or by none.

Left for later, with room kept for them: media-era resets (a slot's medium could give the first countries to research
it a fading bonus), backlash (a term in reach that falls as a power's share passes some level), bloc-pooled culture
(an Audience bonus within a bloc), and the cultural cold war (two benchmark powers of different models contesting the
same countries, which § 5.4 already produces).

## 13. The designer's calls, for the owner to confirm or change

1. Six slots: the Ministry and five media (§ 4.1). Fewer makes the choice sharper; the Television slot is the one to
   drop.
2. Each specialty is a contested world prize, split by weight; specialization moves weight from ×0.5 to ×1.5; the
   modifier follows fit and is not contested; Foremost is a title with no bonus (§ 4.2).
3. A Signature uses one slot only and excludes Cultural Protectionism (§ 4.4).
4. The benchmark becomes local to each country (§ 5.4), with the world-leader fallback.
5. Soft Power is separate from influence, and the programs stay on influence and money (§ 7).
6. Losing a bid returns half the Soft Power and all the money (§ 8).
7. The Cultural Hegemony modifier's tourism output and leverage are halved (§ 10).
8. No new game rule (§ 10).
9. Names: specialties, prize, cut, Signature, Foremost, Soft Power, benchmark power, Audience, and the catalog's
   names where the owner did not give one (§ 4.3).
10. A losing Signature stays allowed behind a warning and a confirmation, not grayed out (§ 4.5).
11. The tab's order, with Cultural Programs folded into one section with the Soft Power actions (§ 11.2).
