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

Not chosen, and not in this spec: media-era resets of old pull, fading art and monument pull, bloc-pooled culture,
backlash against a dominant power, the hypocrisy penalty, network-era blowback and the cultural cold war. Section 11
says which of them this design leaves room for.

## 3. The design in one page

- A country fills a few **slots** from a catalog of eighteen **specialties** (Cuisine, Cinema, Science, Finance and so on).
  A specialty pays by how well the country's economy **fits** it, mostly its share of the world in that field, so
  different countries are good at different ones and a rich country dominates the few it chooses. Each new medium
  opens a slot.
- A small country can instead declare one specialty its **Signature**: one slot, three times the yield, judged on how
  specialized the country is and not on its size. The panel says plainly when declaring one would lose pull.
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
| No reason to look again | A new medium opens a slot; fit moves as the economy changes; a focus country changes side; a bid comes up; a rival's reach overtakes yours somewhere |
| The same play every game | Fit depends on what the country's economy is specialized in |
| The player always leads | Exports and reach reward being heard abroad, not only being rich; a rich country dominates its six specialties and leaves twelve to others; regional leaders hold their own language sphere |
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

### 4.2 Fit, establishment and yield

A slotted specialty pays `yield = fit × establishment`, both from 0 to 1.

- **Fit** is read from the economy at each cultural recount. **Scale** sets it and **specialization** adjusts it:
  `fit = scale × (0.75 + 0.5 × specialization)`, so from 0 to 1.25.
  - *Scale* is the country's share of the world's output in the specialty's field. A tenth of the world or more is
    full marks.
  - *Specialization* is a location quotient: the field as a share of the country's own output, against the same share
    for the world. The world's average scores a half; twice it or more scores 1.

  A rich country with a tenth of the world's output in a field gets full fit there without being specialized in it,
  and a quarter more if it is. What holds it back is the slots: it dominates six fields and leaves twelve. A small
  specialized country scores little on scale, and the Signature (§ 4.4) is for it. Specialties with no field of
  output (Faith, Ideology, Arms) define the two parts in the table's terms.
- **Foremost.** Among the countries that have a specialty slotted, the one with the largest share of the world in its
  field is the world's foremost in it and gets a quarter more yield. The picker and the leaderboard's hover name each
  specialty's foremost country and how far behind we are. Being overtaken is a reason to look again (designer's
  addition, to give "dominate" a visible form; drop it if it is one thing too many).
- **Establishment** is per specialty and per country. It rises while the specialty is slotted, to full in about five
  years, and falls at a third of that speed while it is not. It is never reset, so swapping a specialty out and back
  loses little, and nothing is gained by toggling (the owner's micromanagement default, CLAUDE.md § Design defaults).

At full yield a specialty gives +8 raw cultural pull (first guess: more than two monuments, less than the technology
term's ceiling) and its own modifier, scaled the same way.

### 4.3 The catalog

A draft. The final list, each fit's exact inputs and each modifier's figures are settled at build, where the inputs
can be checked against the goods and buildings the mod has.

| Specialty | Needs | Fit is read from | At full yield, beyond pull |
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
| Arms | | Power projection, wars won in the last generation | Prestige; reach to subjects and allies. The infamy term counts double |
| Ideology | | Our political model's share of world culture; legitimacy at home | The model's movement pressure abroad is stronger, and so is the resistance it meets |
| Prosperity | | The standard-of-living lead, welfare institutions | Mass migration attraction; a heavier benchmark on those who trail |
| Sport | | Population, standard of living, past hosts | Better odds and medals in the Games and the Cup (§ 8); loyalists |
| Cinema | Film | Film output | Reach, less dependent on language |
| Music | Mass Media | Broadcast output | Reach; mass migration attraction |
| Games | Video Games | Digital asset and digital access output | Reach that ignores half the language gap |
| Space | The Space Race rule, a first | Space Race firsts | Prestige; military and society research |

Every name is one word (the owner's call). Finance and Commerce are two specialties, since a country can be the
world's banker without being its trader. Other pairs were one thing under two names and took the plainer one. Games
could be Networks if it should cover platforms as much as play.

The owner's examples fall out of fit: France slots Art with Language, Italy Cuisine with Tourism, Britain Science
with Finance.

### 4.4 The Signature

A country may declare one slotted specialty its Signature. It then uses that one slot only.

- Its fit is **specialization alone**, from 0 to 1; scale is ignored. A small country that makes one thing well scores
  full marks.
- Its yield is multiplied: ×3 while the country's share is under 2%, falling in a straight line to ×1 at 10%. This is a
  soft cap, not a gate: a large power may declare one, and § 4.5 makes sure it knows it would lose by it.
- **Dependence.** A niche travels on the leading power's channels. The Signature's yield is scaled by the reach of the
  country's benchmark power into it (half at no reach, full at full reach), the country's own benchmark penalty is a
  quarter heavier, and Cultural Protectionism and a Signature exclude each other. The player's choice is whether to
  ride the leader or resist it.
- Changing the Signature is a slot change like any other: the new one's establishment starts where it stood.

### 4.5 Warnings

No choice in this section should be able to do nothing, or do harm, without the panel saying so first.

- **Declaring a Signature** always shows the comparison: "Specialty pull now: +X from N specialties. With a Signature:
  +Y." When Y is lower the line is red, the button's label becomes "Declare Anyway" and a confirmation repeats the
  figures. The AI never declares one that loses.
- **An outgrown Signature.** When a country's share has risen until its Signature yields less than its slots would,
  the overview shows an alert, "Signature outgrown", with the same comparison. Nothing is revoked for the player.
- **A poor fit.** The picker lists candidates by the yield they would give here, each with its fit and the reason for
  it ("3% of world output; a tenth is full marks"). A candidate under a quarter fit is marked Poor Fit in red, and a
  slotted specialty that falls under it raises an alert.
- **A specialty that can't work**, such as Faith without a state religion or Space with the rule off, is grayed with
  what is missing, not offered at zero.

## 5. Reach

### 5.1 A new pull term: the audience

A country's raw pull gains an **Audience** term: the population of other countries whose primary culture shares its
language, as a share of the world outside it, worth up to +20 (a shared language group counts a third). It is counted
at the recount, for the countries on the leaderboard and those at 2% share or more, so the cost is a few dozen passes
over the country list twice a year.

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
  yield, infrastructure in the host state and relations with the world; it falls with infamy and with having hosted
  that event in the last twenty years, so the same country does not host every time. Anyone may bid: a small country's
  bid is a long shot, not a forbidden one.
- **Losing.** Half the Soft Power and all the money come back.
- **Building.** For four years the host pays a weekly cost. One event halfway: overruns, with a choice between paying,
  cutting corners (a smaller spike) or leaning on the workers (interest group and movement effects).
- **Hosting.** In the year itself: a raw pull bonus of +15 that fades over eight years, tourism output in the host
  state, prestige, and Soft Power income for a year. One event during it, drawn from triumph, scandal, protest and, if
  it was boycotted, empty stands.
- **Boycotts.** A country with a truce, a rivalry or a war against the host may Call a Boycott. Countries in its bloc
  and its sphere of reach follow by relations. Each boycotter cuts the host's spike a little and loses a little itself.
- **Taking part.** Countries that attend the Games or the Cup get a small prestige result from population, standard of
  living and Sport's yield.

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
- **Panels.** Overview: Soft Power, and the benchmark power when it is not the leader. New sections: Specialties (the
  slot row, a picker with each candidate's fit and what it would yield, and § 4.5's warnings), Focus Countries, World Events. Where Our Pull
  Comes From gains Audience, Specialties and Art Exports rows. Another country's National Info tab shows its
  specialties, its institutes and our reach into it.
- **State.** Slots, establishment, institutes, Soft Power and standing instructions are country variables, so a civil
  war's winner keeps them. The new standing modifiers are declared on the journal entry, as the current ones are.
- **AI.** Picks the specialties with the best fit, re-picking only when a slot opens or another's fit passes a slotted
  one by a margin; places institutes by reach gained; bids by a standing weight; declares a Signature under 2% share.
- **Game rule.** All of it sits under the existing Cultural Hegemony rule; no new rule (designer's call).
- **Player guide.** `11-influence.md` gains Specialties, Reach, Focus Countries, Soft Power and World Events, each a
  system the player works through. The catalog is one table; the bid events go in the events appendix.

## 11. Build order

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

## 12. The designer's calls, for the owner to confirm or change

1. Six slots: the Ministry and five media (§ 4.1). Fewer makes the choice sharper; the Television slot is the one to
   drop.
2. Fit is scale adjusted by specialization, from ×0.75 to ×1.25, and the foremost country in a specialty gets a
   quarter more (§ 4.2). Scale leading is the owner's; the two figures and Foremost are the designer's.
3. A Signature uses one slot only and excludes Cultural Protectionism (§ 4.4).
4. The benchmark becomes local to each country (§ 5.4), with the world-leader fallback.
5. Soft Power is separate from influence, and the programs stay on influence and money (§ 7).
6. Losing a bid returns half the Soft Power and all the money (§ 8).
7. The Cultural Hegemony modifier's tourism output and leverage are halved (§ 10).
8. No new game rule (§ 10).
9. Names: specialties, Signature, Foremost, Soft Power, benchmark power, Audience, and the catalog's one-word names
   where the owner did not give one (§ 4.3).
10. A losing Signature stays allowed behind a warning and a confirmation, not grayed out (§ 4.5).
