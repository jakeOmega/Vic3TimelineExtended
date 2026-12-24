# Political violence and counterterrorism: design

**Status:** reviewed 2026-12-24 by two independent reviewers (balance, by simulation; engine and codebase); their findings are folded in, § 12 lists what changed. Asked for by the owner that day ("Terrorism and counter terrorism, likely with strong ties to private actors (extremist groups)"), to be built overnight without him, behind one switch that is off (`te_ct_on`). Choices here are the thread's, not his, until he rules. § 11 lists the ones he is most likely to want to change.

## 1. What the mod has, and what is missing

Private Actors already has the groups. Every sizable political movement founds an organization that climbs Moderate, Militant, Underground, Armed on its militancy, and an Armed one bombs, sabotages and assassinates out of its own Funds (`private_actors.md` § Organizations). The state answers one organization at a time: Inquiry, Ban, Prosecute, Sweep, Emergency Measures, Offer Terms, Protect the State.

What is missing is the country's side of the problem:

1. **The public.** An attack costs the struck state some taxes for a year. Nobody is afraid, and nobody demands anything. Terrorism works through the reaction to it, and there is no reaction.
2. **A standing policy.** The answers are one-off acts against one group. There is no choice of how a state fights political violence, and no price for choosing badly.
3. **Overreach.** Repressing an organization raises that organization's militancy. Heavy-handed policy costs nothing among everyone else.
4. **The world.** Causes cross borders. An Armed revolutionary left in one country does nothing for its fellows in another.
5. **Two old random events** (`social_tensions_events.1`, `society_technology_events.11`) strike with no group behind them, whatever the country is like.

This system adds those and leaves the groups to Private Actors. It never founds a group, sets a militancy or picks a victim.

## 2. Three meters

Country variables, 0 to 100, moved once a month from the journal entry's pulse. Each has a job the others do not.

| Meter | Is | Rises from | Falls by | Does |
|---|---|---|---|---|
| **Threat** (`te_ct_threat`) | How much violence is being prepared | Moves 10% of the way each month to a target (§ 3) | The same | Sets the chance of an attack by a small cell (§ 4) |
| **Public Fear** (`te_ct_fear`) | How frightened people are | Attacks (§ 4) | 6% of itself a month | At 100: Legitimacy −15, tourism −40%, and harsh policy causes less Resentment |
| **Resentment** (`te_ct_resent`) | How many feel policed rather than protected | Harsh policy (§ 5) | 3% of itself a month | At 100: movement activism +0.05, 25 points on the Threat target |

The loop: groups raise Threat, Threat makes attacks, attacks make Fear, Fear makes harshness cheap, harshness makes Resentment, and Resentment raises Threat (and, through activism, the organizations' own militancy). A state that reacts in proportion to its Fear pays for it a few years later, when Fear has gone and Resentment has not: Fear halves in 11 months, Resentment in 23.

## 3. The Threat target

| Term | Points |
|---|---|
| Each organization at Militant / Underground / Armed (Private Actors on) | 2 / 7 / 15, at most 55 together |
| Money from abroad: the foreign backing of its organizations (Private Actors' Foreign Backing) | at most 10 |
| Arms left over from a war (`decol_arms_leak`) | at most 10 |
| Private Actors off: each movement at activism 0.5 / 0.75 | 7 / 15, at most 55 |
| Radicals' share of the people | 0.5 a percent, at most 15 |
| Networks abroad (§ 6) | at most 20 |
| Resentment | a quarter of it, at most 25 |
| The doctrine's suppression or prevention (§ 5) | negative |

Every read of Private Actors sits behind its rule: its marks outlive the rule. An organization in an open uprising is not counted (that is a war). Held to 0 to 100. The hover lists the terms, as a militancy hover does.

## 4. Attacks

**Organizations' attacks** stay as they are (their verbs, Funds, ledger lines, state marks). The pulse counts those that struck in the months since the one it last read (`te_pa_org_attack_month` from `te_ct_seen_month` to last month, since a country's pulse is 30 days and a month can hold none or two) and adds 10 Fear for each.

**Cells.** Splinters and loners the organizations do not control. Each month the chance of a cell attempt is Threat × 0.12%: 3% at Threat 25, 12% at 100, or one attempt in 33 months and one in 8. A country with nobody at Underground or Armed at home and no networks abroad has no cells.

- **Foiled** at the Foil Chance (§ 5), at most 80%. A foiled attempt adds 2 Fear.
- Otherwise it **strikes** an incorporated state, drawn by population and turmoil (never by who lives there). Minor 60%, serious 30%, major 10%; before Dynamite, minor 90%, serious 10%, and none major (Private Actors' own gate on bombings). Fear +6, +15, +30. Each level of Protection moves 5 points from major and serious to minor.
- The state is marked for a year (`te_ct_struck`: tax collection −5/−10/−15%, migration pull −10/−20/−30%, tourism throughput −10/−20/−30%).
- A cell is attributed to a **cause** (§ 6), chosen by the strength of the causes at home, and the text names the cause only ("a cell of the revolutionary left"). No people, faith or culture is ever named, stored or selected by this system.

A minor strike or a foiled attempt is a feed notice. A serious or major one is an event for a player (§ 7), at most once a year; within the year it is a notice.

The two old events do not fire while `te_ct_on`.

## 5. Doctrine

One choice of four, and an **Effort** of 0 to 3. Nothing else to manage.

| Doctrine | Per point of strength | Resentment a month | Cost per level |
|---|---|---|---|
| **Protection**: guard likely targets | Foil +8, Fear from every attack −15%, milder strikes | none | 0.10% of GDP a year |
| **Intelligence**: infiltrate and warn | Foil +12, Fear from every attack −5%, organizations' Exposure Chance +4 | +0.3 (×2 under Guaranteed Liberties or Strong Privacy Rights, ×0.5 under Intrusive Surveillance) | 0.10% of GDP a year, authority 15 |
| **Extraordinary Powers**: detention, raids, special courts | Foil +6, Threat target −10, Fear falls 2% a month faster | +1.0 × (1 − Fear/150) | Authority 40; Legitimacy −3 under Right of Assembly or Protected Speech |
| **Reconciliation**: grievances, disengagement, dialogue | Threat target −6, Resentment falls 1% a month faster | −0.3 | 0.15% of GDP a year; Armed Forces, Landowners and Petite Bourgeoisie approval −1 while Fear is 30 or more |

- **Readiness** (0 to 100) is what counts. It moves toward Effort × 33 at 4 a month, 10 a month upward for Extraordinary Powers, which are the quick answer. **Strength** is Readiness ÷ 33, 0 to 3, and scales the first two columns. The bill is charged on the higher of Effort and strength, so neither keeping an idle doctrine ready nor dropping Effort after an attack is free. A change of doctrine keeps a quarter of Readiness.
- Every country starts at Protection, Effort 0, which costs and does nothing. No doctrine is locked by law. A law that fits badly makes the doctrine dearer (soft caps, `CLAUDE.md`).
- **Base Foil Chance** without a doctrine: 10, plus the country's Exposure figure from laws, institutions and technologies (`te_pa_osa_expose_laws`, which already ranks the police, security, speech and privacy laws), held to 0 to 30 in all. With Intelligence's own points the Foil Chance never passes 80. Intelligence's Exposure is a term of its own in `te_pa_org_expose_value`, not a `country_org_exposure_add`, so it is not counted twice.
- **The answers Private Actors already has count as harshness**: Emergency Measures +0.8 Resentment a month, each Sweep running +0.4. They are not duplicated here.
- **Negotiation** stays Offer Terms. An organization that lays down its arms lowers Threat by itself.

Why each has a place: Protection never backfires but never lowers Threat. Intelligence is the best shield and helps Private Actors' Prosecute and Sweep, at a price a liberal country feels. Extraordinary Powers work at once when Fear is high and rot when it is not: kept at Effort 3 for decades, Resentment settles near 90 and gives back 22 of the 30 points of Threat the powers take away, and the organizations' militancy rises with activism. Reconciliation is the only one that lowers Threat and Resentment together, is slow, and looks weak when people are afraid.

## 6. Networks abroad

Five **causes**, from an organization's kind: the revolutionary left (the Vanguard flavor and the Union), the radical right (the Paramilitary and the Legitimists), nationalists (the National organization of a people or a national cause), religious militants (an organization that speaks for a faith, `te_pa_gen_org_people` 2), single causes (the Reform league). A slave revolt has no cause here: it is an uprising of the enslaved, it makes no cells and no networks. The text names a cause in the plural and in general, never whose. With Private Actors off, from the movement's type by the same table.

Once a month a global pass sums each cause's strength over the world: 1 for each Underground organization, 3 for each Armed. A country feels a cause only where it has its own organization of it at Militant or above:

points = min(20, sum over those causes of (world strength − our own, a neighbor's counted twice) × 0.25 × connection)

The neighbor's double weight is the **safe haven**: a group armed across the border is worth two far away.

**Connection** runs 0.25 to 1: 0.25 at the start, +0.25 each for Mass Communication, Television Broadcasting and Social Media. So waves rise out of the world's own condition (several countries with an armed left feed the others), and no wave has a date.

**Security Cooperation** (treaty article, mutual): each partner takes 25% off the other's network points, at most 75% with three, and +3 Foil each, at most 9. It costs influence like its peers. An organization can't be handed over by it: that needs identities this system does not keep.

**Foreign sponsors.** The boundary with the proxy warfare system: theirs is countries at war, state to state (`te_px_`, `te_ins_`); armed groups inside a country, their sponsors and their havens in peacetime are this one's. Paying such a group already exists twice (Private Actors' Foreign Backing, and Covert Warfare's operations), so no third way is added: the money shows in Threat, and arms a proxy war leaves behind show as their own term.

## 7. Events (a player's)

1. **The attack** (serious or major). Four answers, each with a price: *Stand firm* (Fear falls by a fifth, 5% less Legitimacy effect for a year; cut in proportion to Legitimacy), *Extraordinary Powers now* (switches doctrine at Readiness 35, Resentment +10), *Hunt the cell* (money and authority for a year, Foil +10 for a year), *Ask why* (Resentment −10, hardliners' approval down). The AI takes the one its doctrine suggests.
2. **The plot foiled**: publish it (Fear +5, Legitimacy) or keep it quiet (Foil +5 for two years; may come out).
3. **Held without charge** (Extraordinary Powers, Fear under 20, Resentment 40+): release and inquire, or hold the line.
4. **The informant** (Intelligence, under liberal laws): an informant took part in what they reported. Disclose or bury.
5. **The former members** (Reconciliation at Readiness 75+): public meeting with former members; back it or keep a distance.
6. **Calls for action** (Fear 50+, Effort 0 or 1): interest groups demand a law or a doctrine.
7. **The quiet year** (Fear and Threat fell below 10 after Threat had passed 40): wind the powers down or keep them. Keeping is the trap.

Text stays at the level of newspapers and cabinets: what was hit, what people felt, what the government is asked. No means, materials or method, ever.

## 8. Interface

A journal entry, "Political Violence", in the systems group, opening for a country (not decentralized, not a running revolution's rebels) once it holds an organization at Underground or Armed, or, with Private Actors off, a movement at activism 0.5. It stays open after that. A custom widget: the three meters with breakdown hovers, the four doctrines as buttons (the one in force pressed), an Effort stepper with its bill, the causes at home and abroad, and a link to the Private Actors tab, where the groups are. Before the widget ships, the first PR uses the engine's own bars and buttons.

The meters of a country with no entry are not computed. The opening test is one trigger, read by `possible` and by the net that adds the entry to a save older than it (`te_entry_net`).

## 9. The AI

Twice a year. Effort: 0 below Threat 15, 1 to 35, 2 to 60, 3 above, one lower when in debt or short of authority, and none in default. Doctrine, with a two-year wait between changes:

- Resentment above 50 under Extraordinary Powers: Reconciliation, or Intelligence where the government is autocratic.
- Secret Police, Outlawed Dissent or Autocracy: Extraordinary Powers when Fear is 30 and Threat 35 or more, else Intelligence.
- Protected Speech or Guaranteed Liberties: Protection when Fear is 30 or more, else Reconciliation.
- Others: Extraordinary Powers when Fear is 50 or more, else Intelligence.

## 10. Build

| PR | Holds |
|---|---|
| 1 | The switch, meters, cells, doctrines, entry on engine bars and buttons, AI, the old events off, tests, system doc, guide patch |
| 2 | The events of § 7 |
| 3 | Networks, the treaty article, the sponsor hook |
| 4 | The widget |

`te_ct_on` (`common/scripted_triggers/te_ct_triggers.txt`) is `always = no`. While it is off, no entry opens, no pulse computes, the old events fire as today and the article is hidden. Turning it on is that one line, plus a game rule if the owner wants one. All standing modifiers are the entry's own `scaling_modifiers_while_active`, so an entry that ends takes them along.

**A revolution's winner** keeps the variables, so its meters continue the nation's. What an event grants for a time is a month stamp the values read, never a timed modifier.

**Self-check:** one, `te_ct_entry_return`, the net's own (`te_entry_net`). Two more were planned (the target against the sum of its terms, a marker on the Fear modifier) and dropped: a test holds the first, and the entry's own hover shows the second.

## 11. For the owner

1. Whether to turn it on, and whether it wants a game rule.
2. The strength of Fear on Legitimacy (−15 at 100), beside Private Actors' own −2 an attacker.
3. Cells on top of organizations' attacks, rather than organizations alone.
4. No deaths are taken from the population: the text speaks of victims, the census does not move.

## 12. What the reviews changed

- The first figures made doing nothing the best play: cells were half as common, and only Extraordinary Powers touched the Fear that organizations' attacks make. Money cost five times as much as meant (GDP is yearly, expenses weekly).
- Strength followed Effort at once, so a player could hold a doctrine ready for free and spend only after an attack. Readiness now follows Effort.
- Extraordinary Powers never lowered Threat at any Effort. Now they do, at first by a lot and in the long run by a little.
- Resentment's activism was four times stronger, enough to start revolutions by itself.

Averages over 80 runs of 40 years (after year 10), at the figures above:

| Country | Doctrine and Effort | Threat | Fear | Resentment | Cell strikes per 10 years |
|---|---|---|---|---|---|
| Troubled (1 Armed, 2 Underground) | none | 37 | 14 | 0 | 4.4 |
| | Protection 3 | 37 | 6 | 0 | 3.1 |
| | Intelligence 3 | 44 | 11 | 30 | 3.0 |
| | Extraordinary Powers 3 | 31 | 6 | 96 | 2.8 |
| | Reconciliation 3 | 19 | 10 | 0 | 2.2 |
| Very troubled (4 Armed) | none | 70 | 41 | 0 | 8.3 |
| | Protection 3 | 70 | 20 | 0 | 6.1 |
| | Intelligence 3 | 78 | 32 | 30 | 5.3 |
| | Extraordinary Powers 3 | 62 | 19 | 89 | 5.8 |
| | Reconciliation 3 | 52 | 38 | 0 | 6.1 |
